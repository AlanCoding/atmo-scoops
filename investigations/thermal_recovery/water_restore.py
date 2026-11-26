"""One external inventory correction measured at fixed water-store hardware."""
import hashlib,json
from pathlib import Path

ROOT=Path('results/transient/water_store')


def main():
    paths=[ROOT/n/'summary.json' for n in ('smaller','smaller_probe')]
    rows=[json.loads(p.read_text()) for p in paths]
    if any('error' in r for r in rows):raise ValueError('Unresolved probe cannot define a correction')
    f=[sum(r['closure']['gas_reserve_species_kg']) for r in rows]
    derivative=f[1]-f[0]  # exactly +1 kg initial reserve, declared in input files
    for name,delta in [('smaller',0.),('smaller_probe',1.)]:
        inp=json.loads((ROOT/name/'input.json').read_text())
        if inp['worksheet']['initial_reserve_correction_kg']!=delta:raise ValueError('Probe step mismatch')
    if abs(derivative)<.01:raise ValueError('Inventory response is too weak for this local correction')
    correction=-f[0]/derivative
    if abs(correction)>10:raise ValueError('Correction leaves the ten-kilogram trust region')
    rpt=dict(residual_kg=f[0],derivative_kg_per_kg=derivative,reserve_delta_kg=correction,
             source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
             method='Measured one-coordinate external Newton correction. All original energy/species/path tolerances remain active; no nested cycle iteration.',
             command=['.venv/bin/python','-m','investigations.thermal_recovery.water_cycle','--water-fraction','.4','--reserve-delta-kg',str(correction),'--output',str(ROOT/'smaller_restored')])
    p=ROOT/'restoration.json'
    if p.exists():raise FileExistsError('Preserve completed response measurement')
    p.write_text(json.dumps(rpt,indent=2)+'\n');print(json.dumps(rpt,indent=2))

if __name__=='__main__':main()
