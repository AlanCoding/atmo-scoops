"""Explicit outer three-equality restoration for fixed length/rack comparisons."""
import argparse,json
import numpy as np
from .run import EVIDENCE,evaluate
from .optimize import vector,STEPS


def main():
    p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--jac-base',default='seed30_r2')
    p.add_argument('--prefix',default='p30');p.add_argument('--label',required=True);a=p.parse_args()
    read=lambda name:json.loads((EVIDENCE/(name+'.json')).read_text())
    b=read(a.jac_base);r=read(a.base);indices=[1,3,4]
    J=np.column_stack([(vector(read(f'{a.prefix}_{i}'))[1:4]-vector(b)[1:4])/STEPS[i] for i in indices])
    for k in range(4):
        if r['feasible'] and max(abs(vector(r)[1:4]))<.005:break
        x=np.array(r['x']);f=vector(r)[1:4];dx=-np.linalg.solve(J,f)
        if max(abs(dx)/np.array([1.,.2,60.]))>1:raise ValueError('Restoration step exceeds explicit trust budget')
        x[indices]+=dx;trial=evaluate(x,f'{a.label}_{k}')
        delta=vector(trial)[1:4]-f
        if dx@dx>1e-20:J+=np.outer(delta-J@dx,dx)/(dx@dx)
        r=trial
    if not r['feasible']:raise ValueError('Restoration did not yield a feasible cycle')
    (EVIDENCE/(a.label+'.json')).write_text(json.dumps(r,indent=2)+'\n')


if __name__=='__main__':main()
