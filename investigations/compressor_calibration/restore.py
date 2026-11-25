"""One external, bounded two-state correction from measured forward cycles."""
import json
from pathlib import Path
import numpy as np

def main():
    root=Path('results/transient/blade_count')
    read=lambda name:json.loads((root/name/'summary.json').read_text())
    residual=lambda r:np.array([sum(r['closure']['gas_reserve_species_kg']),r['closure']['gas_reserve_MJ']])
    base=read('early_start');f=residual(base)
    jac=np.column_stack([(residual(read('mass_probe'))-f)/20.,residual(read('temperature_probe'))-f])
    # Scale for 100 kg / 10 K decisions and 10 kg / 1 MJ residuals.
    normalized=np.diag([.1,1.])@jac@np.diag([100.,10.])
    condition=float(np.linalg.cond(normalized))
    if condition>100:raise ValueError('Initial-state correction ill-conditioned')
    delta=np.linalg.solve(jac,-f)
    if abs(delta[0])>30 or abs(delta[1])>2:raise ValueError('Correction exceeds 30 kg / 2 K trust region')
    cfg=json.loads((root/'early_start/config.json').read_text())
    cfg['design']['gas_reserve_kg']+=float(delta[0]);cfg['design']['gas_initial_K']+=float(delta[1])
    out=root/'restored';out.mkdir(exist_ok=True)
    (out/'input.json').write_text(json.dumps(cfg,indent=2)+'\n')
    report=dict(method='External two-state Newton correction; one forward cycle per vector, no internal iteration',
        fixed_hardware=True,jacobian=jac.tolist(),scaled_condition=condition,
        source_residual=f.tolist(),mass_change_kg=float(delta[0]),temperature_change_K=float(delta[1]))
    (out/'correction.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
