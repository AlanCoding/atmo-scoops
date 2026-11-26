"""One measured external reserve-state Newton correction, not a cycle loop."""
import hashlib,json
from pathlib import Path
import numpy as np

ROOT=Path('results/transient/fixed_stores/closure')


def residual(row):
    c=row['closure'];return np.array([sum(c['gas_reserve_species_kg']),c['gas_reserve_MJ']])


def main():
    target=ROOT/'correction.json'
    if target.exists():raise FileExistsError('Preserve completed correction')
    paths=[ROOT/n/'summary.json' for n in ('base','mass','temperature')]
    rows=[json.loads(p.read_text()) for p in paths]
    if any('error' in r for r in rows):raise ValueError('Unresolved probe; no derivative inferred')
    if max(r['dry_kg'] for r in rows)-min(r['dry_kg'] for r in rows)>1e-6:
        raise ValueError('Hardware changed between inventory probes')
    f=residual(rows[0]);J=np.column_stack(((residual(rows[1])-f)/2.,residual(rows[2])-f))
    scaled=np.diag([10.,1.])@J@np.diag([2.,1.])
    condition=float(np.linalg.cond(scaled))
    if condition>100:raise ValueError('Ill-conditioned closure derivatives')
    delta=np.linalg.solve(J,-f)
    if abs(delta[0])>5 or abs(delta[1])>2:raise ValueError('Outside declared 5 kg / 2 K trust region')
    result=dict(method='One external Newton correction from base, +2kg and +1K full-cycle probes',
        source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        jacobian=J.tolist(),scaled_jacobian=scaled.tolist(),scaled_condition=condition,
        residual_mass_kg_energy_MJ=f.tolist(),delta_mass_kg=float(delta[0]),delta_temperature_K=float(delta[1]),
        receiver_target_policy='Same orbit and capture objective; matching target derived from fifth cooled pass, not forced to old warm-state pressure',
        command=['.venv/bin/python','-m','investigations.fixed_stores.closure_probe','--mass',str(delta[0]),
            '--temperature',str(delta[1]),'--output',str(ROOT/'restored')],
        qualified=False,operating_payoff_days=None)
    target.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
