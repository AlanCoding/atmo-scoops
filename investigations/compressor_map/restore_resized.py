"""One external two-state correction; never iterate inside a forward cycle."""
import hashlib,json
from pathlib import Path
import numpy as np

ROOT=Path('results/transient/compressor_resized')


def residual(r):
    return np.array([sum(r['closure']['gas_reserve_species_kg']),r['closure']['gas_reserve_MJ']])


def main():
    names=('full','full_mass_probe','full_temperature_probe')
    paths=[ROOT/n/'summary.json' for n in names]
    cases=[json.loads(p.read_text()) for p in paths]
    if any('error' in r for r in cases):raise ValueError('A probe failed; no correction inferred')
    f=residual(cases[0]);J=np.column_stack([(residual(cases[1])-f)/2.,residual(cases[2])-f])
    condition=float(np.linalg.cond(J@np.diag([2.,1.])))
    if condition>100:raise ValueError('Ill-conditioned inventory correction')
    delta=np.linalg.solve(J,-f)
    if abs(delta[0])>5 or abs(delta[1])>2:raise ValueError('Correction exceeds 5 kg / 2 K trust region')
    result=dict(method='One external Newton correction from three measured full cycles',
                source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
                residual_mass_kg_energy_MJ=f.tolist(),jacobian=J.tolist(),scaled_condition=condition,
                reserve_delta_kg=float(delta[0]),temperature_delta_K=float(delta[1]),
                command=['.venv/bin/python','-m','investigations.compressor_map.resized','full',
                         '--reserve-delta-kg',str(delta[0]),'--temperature-delta-K',str(delta[1]),
                         '--output',str(ROOT/'full_restored')])
    out=ROOT/'restoration.json'
    if out.exists():raise FileExistsError('Preserve completed correction')
    out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
