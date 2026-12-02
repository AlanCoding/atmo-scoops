"""Finite local response from independent, budgeted full cycles."""
import argparse,json
import numpy as np
from .run import HERE,evaluate

STEPS=[-.2,.01,.1,.02,1.]

def main():
 p=argparse.ArgumentParser();p.add_argument('index',type=int);p.add_argument('--base',default='seed');p.add_argument('--prefix',default='probe');p.add_argument('--step-scale',type=float,default=1.);a=p.parse_args()
 base=json.loads((HERE/(a.base+'.json')).read_text());x=np.array(base['x'],float);x[a.index]+=STEPS[a.index]*a.step_scale
 evaluate(x,f'{a.prefix}{a.index}')
if __name__=='__main__':main()
