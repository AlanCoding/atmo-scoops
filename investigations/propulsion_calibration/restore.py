"""External three-coordinate reserve/pressure correction from measured cycles."""
import json,hashlib
from pathlib import Path
import numpy as np

ROOT=Path('results/transient/propulsion_coupled')


def residual(r):
    return np.array([sum(r['closure']['gas_reserve_species_kg']),r['closure']['gas_reserve_MJ'],r['closure']['receiver_fill_Pa']])


def main():
    names=('eta04_thermal','eta04_mass_probe','eta04_temperature_probe','eta04_perigee_probe')
    paths=[ROOT/n/'summary.json' for n in names];reports=[json.loads(p.read_text()) for p in paths]
    if any('error' in r for r in reports):raise ValueError('Failed probe; no correction inferred')
    f=residual(reports[0]);J=np.column_stack([(residual(r)-f)/step for r,step in zip(reports[1:],(2.,1.,-.05))])
    scaled=np.diag(1/np.array([10.,10.,100.]))@J@np.diag([50.,5.,.2])
    condition=float(np.linalg.cond(scaled));delta=np.linalg.solve(J,-f)
    if condition>100 or max(abs(delta)/np.array([200.,10.,.25]))>1:
        raise ValueError(f'Correction outside conditioned trust region: {condition}, {delta}')
    result=dict(method='One external Newton correction after explicit warm-capacity resizing; no cycle shooting',
                residual_mass_kg_energy_MJ_fill_Pa=f.tolist(),jacobian=J.tolist(),scaled_condition=condition,
                reserve_delta_kg=float(delta[0]),temperature_delta_K=float(delta[1]),perigee_delta_km=float(delta[2]),
                source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
                command=['.venv/bin/python','-m','investigations.propulsion_calibration.coupled','--eta','.4','--warm-capacity-multiplier','1.10',
                         '--reserve-delta-kg',str(delta[0]),'--temperature-delta-K',str(delta[1]),'--perigee-delta-km',str(delta[2]),
                         '--output',str(ROOT/'eta04_restored')])
    p=ROOT/'restoration.json'
    if p.exists():raise FileExistsError('Preserve completed correction')
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
