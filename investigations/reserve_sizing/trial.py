"""A bounded physical trial; no optimizer or repeated-cycle restoration."""
import argparse,json,time,signal
from pathlib import Path
from copy import deepcopy
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.plate_optimize import constraint_vector
from atmo_scoops.transient.io import write_trajectory

BASE=Path('results/transient/reduced_optimization/dynamic_skin_closed/selected_config.json')
def main():
 p=argparse.ArgumentParser();p.add_argument('--depth',type=float);p.add_argument('--output',type=Path,required=True);p.add_argument('--config',type=Path);p.add_argument('--tight',action='store_true');p.add_argument('--mass-delta',type=float,default=0.);p.add_argument('--temperature-delta',type=float,default=0.);a=p.parse_args()
 base=json.loads((a.config or BASE).read_text());c=deepcopy(base);h0=compile_hardware(*read_config(base));d=c['design']
 if a.depth is None:a.depth=d['reserve_depth_m']
 d['reserve_depth_m']=a.depth;h=compile_hardware(*read_config(c));ratio=h['gas_system']['usable_internal_m3']/h0['gas_system']['usable_internal_m3']
 d['gas_reserve_kg']=d['gas_reserve_kg']*ratio+a.mass_delta
 d['gas_initial_K']+=a.temperature_delta
 # Pressure target is a reporting/acceptance coordinate, not a controller. Scale
 # by receiver volume for an initial estimate; do not silently claim it is met.
 d['receiver_fill_Pa']*=h0['geometry'][-1]['gas_m3']/h['geometry'][-1]['gas_m3']
 d['rtol']=1e-9 if a.tight else 1e-8;d['max_step_s']=2.5 if a.tight else 5.
 out=a.output;out.mkdir(parents=True,exist_ok=True);(out/'config.json').write_text(json.dumps(c,indent=2)+'\n')
 def timeout(*_):raise TimeoutError('300-second trial budget exhausted')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(300);start=time.monotonic()
 try:
  r=simulate(c,samples=501);names,v=constraint_vector(r)
  summary=dict(seconds=time.monotonic()-start,feasible=r['feasible'],days=r['diagnostic_payoff_days'],
   dry_kg=r['dry_kg'],liquid_kg=r['net_liquid_kg'],closure=r['closure'],margins=r['margins'],audits=r['audits'],
   failed={n:float(z) for n,z in zip(names,v) if z < -1e-7},events=r['reserve_events'])
  write_trajectory(out/'cycle.json',r)
 except Exception as exc:summary=dict(seconds=time.monotonic()-start,error=repr(exc))
 finally:signal.alarm(0)
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
