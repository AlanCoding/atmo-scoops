"""Matched collection-capacity control with the existing valve architecture."""
import argparse,json,time,signal
from pathlib import Path
import numpy as np
from .coupled import build,REF,LOCAL
from atmo_scoops.transient.ammonia_fins import AmmoniaFins
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.ammonia_fins.layout import check
from investigations.ammonia_fins.run import initial_cooling_state

def main():
 p=argparse.ArgumentParser();p.add_argument('--suction',type=float,default=.9);p.add_argument('--mass-factor',type=float,default=1.);p.add_argument('--temperature',type=float,default=REF['config']['design']['gas_initial_K']);p.add_argument('--label',default='valve_suction90');p.add_argument('--tight',action='store_true');p.add_argument('--solar',type=float,default=1.);p.add_argument('--warm',type=float,default=1.);p.add_argument('--cold',type=float,default=1.);p.add_argument('--coast',type=float,default=1.);p.add_argument('--offset',type=float,default=REF['x'][7]);a=p.parse_args()
 x=[1.,a.suction,a.coast,a.solar,a.warm,a.temperature,a.offset,a.cold,1.,1.]
 cfg,h,cooling,_=build(x,tight=a.tight,gas=False)
 if a.coast!=1.:
  for name in ["coast_suction_m3_s","coast_motor_MW","precool_UA_W_K"]:cfg["design"][name]*=a.coast
  cooling=AmmoniaFins(cooling.spec,nodes=10 if a.tight else 6)
  h=cooling.prepare(*read_config(cfg),compile_hardware(*read_config(cfg)))
 base=build([1,1,1,1,1,REF['config']['design']['gas_initial_K'],REF['x'][7],1,1,1],gas=False)[1]
 ratio=base['geometry'][4]['gas_m3']/h['geometry'][4]['gas_m3']
 cfg['design']['gas_reserve_kg']*=ratio*a.mass_factor;cfg['design']['receiver_fill_Pa']*=ratio
 initial_x=list(REF["x"]);initial_x[7]=x[6]
 init=initial_cooling_state(cfg,h,cooling,initial_x);packing=check(cfg,h)
 out=LOCAL/a.label;out.mkdir(exist_ok=True)
 if (out/'result.json').exists():raise ValueError('Existing control label')
 (out/'input.json').write_text(json.dumps(dict(inputs=cfg,x=x,volume_ratio=ratio,mass_factor=a.mass_factor),indent=2)+'\n')
 start=time.monotonic()
 def timeout(*_):raise TimeoutError('600 s forward cap')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(600)
 try:
  r=simulate(cfg,samples=401,cooling=cooling,initial_cooling_state=init);write_trajectory(out/'cycle.json',r)
  z={k:r[k] for k in ['feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','closure','margins','audits']}
  z.update(inputs=cfg,x=x,packing=packing,hardware=r['hardware'],cooling=r['cooling']['assessment'])
 except Exception as exc:z=dict(feasible=False,error=repr(exc))
 finally:signal.alarm(0)
 z['seconds']=time.monotonic()-start;(out/'result.json').write_text(json.dumps(z,indent=2)+'\n');print(json.dumps({k:v for k,v in z.items() if k not in ['inputs','hardware','packing','cooling']},indent=2))
if __name__=='__main__':main()
