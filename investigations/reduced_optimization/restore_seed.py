"""One explicit Newton correction for a feasible optimization seed.

Uses already measured sensitivities; no inner cycle-to-cycle iteration.
The correction is verified by one new forward cycle and all existing constraints.
Defaults reproduce the earlier fixed-Cf initialization.
"""
from pathlib import Path
import argparse,json,shutil
import numpy as np
from investigations.reduced_optimization.run import evaluate,solver_jacobian,checked_bounds,difference_steps
ROOT=Path(__file__).resolve().parents[2]

def correction(manifest,rows,index=0,fill_residual_Pa=20.):
    x=np.array(rows[index]['x']);f=np.array(rows[index]['eq'])
    columns=[];signed_steps=[]
    for i,step in enumerate(difference_steps(x,manifest['steps'],manifest['bounds'])):
        point=x.copy();point[i]+=step
        matches=[r for r in rows if 'eq' in r and np.allclose(r['x'],point,rtol=0,atol=1e-12)]
        if not matches:raise ValueError(f'Missing measured derivative for coordinate {i}')
        columns.append((np.array(matches[-1]['eq'])-f)/step);signed_steps.append(step)
    J=solver_jacobian(columns);controls=[2,3,4]
    target=np.array([fill_residual_Pa/100.,0.,0.])
    condition=float(np.linalg.cond(J[:,controls]))
    if not np.isfinite(condition) or condition>1e8:
        raise ValueError('Closure Jacobian is singular/ill-conditioned; revise coordinates, do not iterate blindly')
    new=x.copy();new[controls]+=np.linalg.solve(J[:,controls],target-f)
    checked_bounds(manifest['bounds'],new)
    return dict(method='one measured-Jacobian Newton seed correction, then one-cycle verification',
        source_evaluation=index+1,before_x=x.tolist(),after_x=new.tolist(),
        before_scaled_residual=f.tolist(),target_scaled_residual=target.tolist(),
        closure_coordinates=[manifest['coordinates'][i] for i in controls],
        signed_steps=signed_steps,scaled_jacobian=J[:,controls].tolist(),
        condition=float(np.linalg.cond(J[:,controls])),bounds=manifest['bounds'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'results/transient/reduced_optimization/pressure_wide_refined')
    p.add_argument('--output',type=Path,default=ROOT/'results/transient/reduced_optimization/pressure_wide_closed')
    p.add_argument('--evaluation',type=int,default=1);p.add_argument('--fill-residual-Pa',type=float,default=20.);p.add_argument('--dry-run',action='store_true');a=p.parse_args()
    if a.evaluation<1 or not 0<=a.fill_residual_Pa<25:raise ValueError('Invalid seed evaluation or interior fill target')
    m=json.loads((a.source/'manifest.json').read_text());rows=json.loads((a.source/'evaluations.json').read_text())
    meta=correction(m,rows,a.evaluation-1,a.fill_residual_Pa);meta['source']=str(a.source.resolve().relative_to(ROOT))
    if a.dry_run:print(json.dumps(meta,indent=2));return
    out=a.output;out.mkdir(exist_ok=True);(out/'seed_restoration.json').write_text(json.dumps(meta,indent=2)+'\n')
    row=evaluate((m['base'],meta['after_x'],str(out)))
    (out/'seed_summary.json').write_text(json.dumps(row,indent=2)+'\n')
    if 'error' in row:raise RuntimeError(row['error'])
    (out/'seed_config.json').write_text(json.dumps(row['inputs'],indent=2)+'\n')
    (out/'start_x.json').write_text(json.dumps(meta['after_x'])+'\n')
    shutil.copyfile(out/f'trajectory_{row["key"]}.json.gz',out/'seed.json.gz')
    print(json.dumps(dict(x=row['x'],days=row['days'],feasible=row['feasible'],scaled_residual=row['eq'],minimum_guarded_margin=min(row['ineq']))),flush=True)
    if not row['feasible'] or min(row['ineq']) < -1e-6:raise SystemExit('Seed correction did not pass; do not claim a restored seed')
if __name__=='__main__':main()
