"""Bounded outer Newton restoration from measured full-cycle derivatives."""
import argparse,json
import numpy as np
from .run import HERE,evaluate
from .probes import STEPS


def main():
 p=argparse.ArgumentParser();p.add_argument('--from-name',default='seed');p.add_argument('--name',default='restored');a=p.parse_args()
 base=json.loads((HERE/'seed.json').read_text());current=json.loads((HERE/(a.from_name+'.json')).read_text())
 columns=(1,3,4);J=np.column_stack([(np.array(json.loads((HERE/f'probe{i}.json').read_text())['eq'])-base['eq'])/STEPS[i] for i in columns])
 if a.from_name!='seed':
  scale=np.array([.05,.1,20.]);dx=(np.array(current['x'])[list(columns)]-np.array(base['x'])[list(columns)])/scale
  B=J*scale;change=np.array(current['eq'])-base['eq']
  if np.dot(dx,dx)>0:B+=np.outer(change-B@dx,dx)/np.dot(dx,dx)
  J=B/scale
 delta=np.linalg.solve(J,-np.array(current['eq']))
 if np.any(abs(delta)>[.15,.3,50]):raise ValueError('Correction exceeds explicit trust box')
 x=np.array(current['x']);x[list(columns)]+=delta
 if not 298<=x[4]<=400:raise ValueError('Reserve temperature proposal outside physical initialization range')
 record=dict(origin=current['x'],residual=current['eq'],jacobian=J.tolist(),columns=columns,delta=delta.tolist(),x=x.tolist(),condition=float(np.linalg.cond(J@np.diag([.05,.1,20]))))
 (HERE/(a.name+'_correction.json')).write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps(record),flush=True);evaluate(x,a.name)
if __name__=='__main__':main()
