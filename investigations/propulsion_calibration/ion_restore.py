"""Measured external inventory correction for a fixed-orbit capability case."""
import argparse,json
from pathlib import Path
import numpy as np
from investigations.model_evidence.archive import digest


def residual(r):
    return np.array([sum(r['closure']['gas_reserve_species_kg']),r['closure']['gas_reserve_MJ']])


def correction(root,path):
    folders=[root/(path+s) for s in ('','_mass','_temperature')]
    rows=[json.loads((p/'summary.json').read_text()) for p in folders]
    inputs=[json.loads((p/'input.json').read_text()) for p in folders]
    if any('error' in r for r in rows):raise ValueError('Incomplete probe')
    if max(r['dry_kg'] for r in rows)-min(r['dry_kg'] for r in rows)>1e-6:raise ValueError('Changed hardware')
    d=[i['config']['design'] for i in inputs]
    dm=d[1]['gas_reserve_kg']-d[0]['gas_reserve_kg'];dt=d[2]['gas_initial_K']-d[0]['gas_initial_K']
    if dm!=2 or dt!=1:raise ValueError('Unexpected probe offsets')
    f=residual(rows[0]);J=np.column_stack(((residual(rows[1])-f)/dm,(residual(rows[2])-f)/dt))
    scaled=np.diag([10.,1.])@J@np.diag([2.,1.]);condition=float(np.linalg.cond(scaled))
    if condition>100:raise ValueError('Ill-conditioned inventory correction')
    delta=np.linalg.solve(J,-f)
    if abs(delta[0])>100 or abs(delta[1])>5:raise ValueError('Outside 100 kg / 5 K trust region')
    # Receiver target is a matching datum, not the independently retained vessel
    # rating. Fix orbit/capture and re-report the changed temperature's pressure.
    # This is an explicit experimental choice, not an atmospheric adjustment.
    target=rows[0]['closure']['receiver_fill_Pa']
    cmd=['.venv/bin/python','-m','investigations.propulsion_calibration.ion_run','--path',path,
         '--reserve-delta-kg',str(delta[0]),'--temperature-delta-K',str(delta[1]),
         '--target-delta-Pa',str(target),'--output',str(root/(path+'_restored'))]
    return dict(source_sha256={str(p/name):digest(p/name) for p in folders for name in ('input.json','summary.json')},
        jacobian=J.tolist(),scaled_condition=condition,delta_mass_kg=float(delta[0]),delta_temperature_K=float(delta[1]),
        target_delta_Pa=target,command=cmd,qualified=False,
        target_policy='Fixed orbit and >=99.9% capture. Match reported receiver pressure to initial changed-thermal-state peak; vessel rating unchanged. This is not restoration to the old pressure target or a new optimized orbit.')


def main():
    p=argparse.ArgumentParser();p.add_argument('--path',choices=('atomic','molecular'),required=True);a=p.parse_args()
    root=Path('results/transient/ion_propulsion');out=root/(a.path+'_correction.json')
    if out.exists():raise FileExistsError('Preserve completed correction')
    r=correction(root,a.path);out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
