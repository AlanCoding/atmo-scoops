"""Measured one-coordinate external reserve closure; no nested trajectory solve."""
import json,math
from pathlib import Path
from investigations.model_evidence.archive import digest

ROOT=Path('results/transient/warm_coupled')


def main():
    folders=[ROOT/'pass3',ROOT/'reserve_probe'];req=[json.loads((p/'input.json').read_text()) for p in folders]
    rows=[json.loads((p/'summary.json').read_text()) for p in folders]
    if any('error' in r or r['audits']['energy_MJ']>=.01 for r in rows):raise ValueError('Both response measurements must be resolved and conserved')
    if req[0]['config']!=req[1]['config'] or req[0]['initial_warm_state']!=req[1]['initial_warm_state'] or req[0]['model_sha256']!=req[1]['model_sha256']:
        raise ValueError('Probe changed hardware, thermal initial condition or equations')
    if req[1]['reserve_selection']['delta_kg']!=2. or req[1]['reserve_selection']['delta_K']!=0.:raise ValueError('Unexpected reserve probe')
    f=[sum(r['closure']['gas_reserve_species_kg']) for r in rows];slope=(f[1]-f[0])/2
    if not math.isfinite(slope) or abs(slope)<.05:raise ValueError('Weak or nonfinite inventory response')
    dx=-f[0]/slope
    if abs(dx)>10:raise ValueError('Correction leaves the 10 kg trust region')
    prediction={key:rows[0]['closure'][key]+dx*(rows[1]['closure'][key]-rows[0]['closure'][key])/2 for key in ('gas_reserve_MJ','warm_MJ')}
    if abs(prediction['gas_reserve_MJ'])>=1 or abs(prediction['warm_MJ'])>=100:raise ValueError('One-coordinate correction would not preserve energy recurrence; a separate measured coordinate is required')
    r=dict(baseline_residual_kg=f[0],probe_residual_kg=f[1],derivative_kg_per_kg=slope,delta_kg=dx,
        predicted_energy_residuals_MJ=prediction,initial_warm_state_unchanged=True,hardware_unchanged=True,
        source_sha256={str(p/'summary.json'):digest(p/'summary.json') for p in folders},
        method='One measured external Newton step for initial reserve mass at fixed initial gas temperature and complete warm thermal state; actual final constraints still require a forward replay.',
        command=['.venv/bin/python','-m','investigations.thermal_recovery.warm_probe','--delta-kg',str(dx),'--output',str(ROOT/'restored')])
    path=ROOT/'correction.json'
    if path.exists():raise FileExistsError('Preserve measured correction')
    path.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
