"""Record the matched experiment, including a negative reuse result."""
import json
from pathlib import Path
import numpy as np
from investigations.coupled_sizing.checkpoint import check

def main():
 root=Path('results/transient/map_validation');cases={}
 for label,name in [('fresh','pressure1025'),('reused','reused')]:
  p=root/name;load=lambda n:json.loads((p/(n+'.json')).read_text());done=load('termination');rows=load('local_evaluations');mapping=load('response')
  feasible=[r for r in rows if r.get('feasible')]
  cases[label]=dict(termination=done,forward_values=len(rows),new_integrations=sum(not r.get('cache_hit',False) for r in rows),
    numerical_failures=sum('error' in r for r in rows),physical_feasible_values=len(feasible),
    best_returned_feasible_days=min([r['days'] for r in feasible],default=None),
    new_calibration_integrations=4 if label=='fresh' else 0,closure_condition_number=mapping['closure_condition_number'],
    common_seed=load('base')['x'],bounds=load('family')['bounds'])
  if done.get('success'):cases[label]['checkpoint']=check(p)
 assert cases['fresh']['common_seed']==cases['reused']['common_seed']
 assert cases['fresh']['bounds']==cases['reused']['bounds']
 out=dict(cases=cases,interpretation='Fresh local calibration succeeded; transported-Jacobian search exhausted its predeclared budget. No demonstrated reduction in new cycles for reuse. Both use full transient nonlinear values and identical physical constraints.',
   common_constraints='signed guarded bands; original physical acceptance unchanged',held_out_data_used_in_map_fit=False)
 (root/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 for k,c in cases.items():print(k,{n:c[n] for n in ['forward_values','new_integrations','numerical_failures','new_calibration_integrations','closure_condition_number','best_returned_feasible_days']})
if __name__=='__main__':main()
