"""Matched constrained control: retain the valve reserve and resize hardware."""
import copy,hashlib,json,signal,time
from pathlib import Path
from dataclasses import asdict
import numpy as np
from .coupled import build,REF,LOCAL,BANKS
from . import coupled_optimize as opt
from atmo_scoops.transient.ammonia_fins import AmmoniaFins
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.ammonia_fins.layout import check
from investigations.ammonia_fins.run import initial_cooling_state
from investigations.length_sizing.provenance import equation_hash

def evaluate(x,save=False,tight=False):
 key='valve_'+hashlib.sha256(json.dumps(dict(x=list(x),tight=tight,reference=REF,banks=BANKS,model=equation_hash(),builder=Path(__file__).with_name('coupled.py').read_text(),runner=Path(__file__).read_text()),sort_keys=True).encode()).hexdigest()[:16]
 path=LOCAL/key;path.mkdir(exist_ok=True)
 if (path/'result.json').exists() and (not save or (path/'cycle.json.gz').exists()):return json.loads((path/'result.json').read_text())
 start=time.monotonic()
 def timeout(*_):raise TimeoutError('600 s forward cap')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(600)
 try:
  # The last coordinate is an initial-reserve mass multiplier, not pressure.
  cfg,h,cooling,_=build(x,tight=tight,gas=False)
  # Same redesigned collection hardware in both storage architectures.
  cfg['design']['head_J_kg']=[b['head_J_kg']*(1-1e-12)*x[0] for b in BANKS['choices']]
  cfg['design']['suction_m3_s']=[b['suction_m3_s']*x[1] for b in BANKS['choices']]
  for name in ['coast_suction_m3_s','coast_motor_MW','precool_UA_W_K']:cfg['design'][name]*=x[2]
  cooling=AmmoniaFins(cooling.spec,nodes=10 if tight else 6)
  h=cooling.prepare(*read_config(cfg),compile_hardware(*read_config(cfg)))
  cfg['design']['rack_initial_K'][1:]=[z[0] for z in cooling.idle_states]
  cfg['design']['rack_initial_K'][4]+=x[6]
  base=build([1,1,1,1,1,REF['config']['design']['gas_initial_K'],REF['x'][7],1],gas=False)[1]
  ratio=base['geometry'][4]['gas_m3']/h['geometry'][4]['gas_m3']
  cfg['design']['gas_reserve_kg']*=ratio*x[8];cfg['design']['receiver_fill_Pa']*=ratio
  xx=list(REF['x']);xx[7]=x[6];initial=initial_cooling_state(cfg,h,cooling,xx)
  try:packing=check(cfg,h);packing_error=None
  except ValueError as e:packing=None;packing_error=str(e)
  r=simulate(cfg,samples=401,cooling=cooling,initial_cooling_state=initial)
  if save:write_trajectory(path/'cycle.json',r)
  out={k:r[k] for k in ['feasible','dry_kg','net_liquid_kg','diagnostic_payoff_days','operating_payoff_days','closure','margins','audits']}
  out.update(x=list(x),inputs=cfg,loop=asdict(cooling.spec),tight=tight,gas=False,packing=packing,packing_error=packing_error,hardware={k:r['hardware'][k] for k in ['geometry','stage_packing','gas_system','banks','coast_banks','masses_kg','dry_kg']},cooling=r['cooling']['assessment'])
  if packing_error:out['feasible']=False;out['operating_payoff_days']=None
 except Exception as exc:out=dict(error=repr(exc),feasible=False,x=list(x),tight=tight,gas=False)
 finally:signal.alarm(0)
 out.update(key=key,seconds=time.monotonic()-start,model_sha256=equation_hash());(path/'result.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:out[k] for k in ['key','x','feasible','diagnostic_payoff_days','error','packing_error','seconds'] if k in out}),flush=True)
 return out

def main():
 opt.ACTIVE=[1,2,3,4,5,6,7,8]
 opt.NAMES=['collection displacement factor','coast capacity factor','solar factor','warm radiator factor','reserve initial temperature K','receiver initial offset K','cold radiator factor','reserve initial mass factor']
 opt.BOUNDS=np.array([[.4,1.1],[.6,1.6],[.9,1.08],[.4,1.08],[330,337],[-.5,.5],[.85,2.5],[.97,1.03]])
 opt.STEP=np.array([.002,.01,.0005,.002,.05,.01,.01,.0002])
 opt.worker=evaluate
 opt.main()
if __name__=='__main__':main()
