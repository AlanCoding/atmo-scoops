"""Finite-response component maps with held-out error and no universal multiplier."""
import argparse,json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.map_validation.components import metrics,BOUNDARIES

ROOT=Path('results/transient/coupled_sizing/pressure1025')
def trajectory(row,regenerate=False):
    p=ROOT/f'trajectory_{row["key"]}.json.gz'
    if not p.exists() and row['key']==json.loads((ROOT/'base.json').read_text())['key']:p=ROOT/'seed/cycle.json.gz'
    if not p.exists() and regenerate:
        from investigations.coupled_sizing.evaluate import evaluate,model_hash
        from investigations.coupled_sizing.compiler import SOURCE
        if row['model_sha256']!=model_hash():raise ValueError('Historical calibration requires its original physical model')
        family=json.loads((ROOT/'family.json').read_text())
        actual=evaluate(read_result(SOURCE),family,row['x'],ROOT)
        if 'error' in actual:raise RuntimeError(actual['error'])
        if actual['inputs']!=row['inputs']:raise ValueError('Recompiled calibration inputs changed')
        p=ROOT/f'trajectory_{actual["key"]}.json.gz'
    return read_result(p)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--regenerate-missing',action='store_true');args=parser.parse_args()
    get=lambda row:trajectory(row,args.regenerate_missing)
    load=lambda name:json.loads((ROOT/(name+'.json')).read_text())
    base=load('base');probes=[load('derivative_'+n) for n in ('batch','rack','mass','temperature')];hold=load('local_evaluations')
    m0=metrics(get(base));names=list(m0);y0=np.array(list(m0.values()));x0=np.array(base['x']);columns=[]
    for i,p in enumerate(probes):
        v=np.array(list(metrics(get(p)).values()))
        columns.append((v-y0)/(p['x'][i]-x0[i]))
    J=np.column_stack(columns);validation=[]
    for row in hold:
        actual=np.array(list(metrics(get(row)).values()));pred=y0+J@(np.array(row['x'])-x0)
        validation.append(dict(x=row['x'],errors={k:float(a-b) for k,a,b in zip(names,actual,pred)},actual={k:float(v) for k,v in zip(names,actual)},
             cycle_feasible=row['feasible'],used_in_fit=False))
    x=np.array([base['x'],*[r['x'] for r in probes],*[r['x'] for r in hold]])
    out=dict(model_sha256=base['model_sha256'],boundaries=BOUNDARIES,coordinates=load('family')['coords'],source_family=str(ROOT),x0=x0.tolist(),outputs=names,y0=y0.tolist(),jacobian=J.tolist(),
      sampled_bounding_box=np.column_stack([x.min(axis=0),x.max(axis=0)]).tolist(),validation=validation,
      errors_are='observed local discrepancies, not statistical or rigorous bounds',
      scope='Small pressure-family response tables with coupled boundary histories; no independent greedy stage sizing',
      acceptance='Use only to propose/rank candidates. Full transient constraints and tighter replay remain mandatory, including inside the sampled box.')
    p=Path('results/transient/map_validation');p.mkdir(parents=True,exist_ok=True);(p/'component_maps.json').write_text(json.dumps(out,indent=2)+'\n')
    for v in validation:print(v['x'],{k:v['errors'][k] for k in ['physical_payoff_days','receiver_fill_error_Pa','reserve_periodic_mass_kg','reserve_periodic_MJ']})
if __name__=='__main__':main()
