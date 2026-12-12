"""Bounded coupled replay of current-reference compressor proposals."""
import argparse,json,time,signal,copy
from pathlib import Path
from dataclasses import asdict
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.io import write_trajectory
from atmo_scoops.transient.ammonia_fins import FinLoop
from investigations.ammonia_fins.run import build,initial_cooling_state
HERE=Path(__file__).resolve().parent
LOCAL=Path('.local-artifacts/storage_v1_0_3')

def main():
 p=argparse.ArgumentParser();p.add_argument('--stop',type=float,default=600.);p.add_argument('--reserve-factor',type=float,default=1.);p.add_argument('--label',default='compressor_full');p.add_argument('--tight',action='store_true');p.add_argument('--coast',action='store_true');a=p.parse_args()
 ref=json.loads(Path('investigations/ammonia_fins/orbit_selected.json').read_text())
 cfg,old,cooling=build(ref['x'],FinLoop(**ref['loop']),nodes=10 if a.tight else 6,allocation=ref['allocation'])
 rows=json.loads((HERE/'compressor_screen.json').read_text())['banks']
 selected=[next(z['choice'] for z in row['cases'] if z['stop_s']==a.stop) for row in rows]
 d=cfg['design'];d['head_J_kg']=[z['head_J_kg']*(1-1e-12) for z in selected];d['suction_m3_s']=[z['suction_m3_s'] for z in selected];d['pump_stop_s']=a.stop
 if a.coast:
  coast=json.loads((HERE/'coast_screen.json').read_text())['cases'][0]['selected']
  d.update(coast_head_J_kg=coast['head_J_kg']*(1-1e-12),coast_suction_m3_s=coast['suction_m3_s'])
 new=cooling.prepare(*read_config(cfg),compile_hardware(*read_config(cfg)))
 ratio=old['geometry'][4]['gas_m3']/new['geometry'][4]['gas_m3']
 d['gas_reserve_kg']*=ratio*a.reserve_factor
 # Fixed incident batch: filling pressure is a predicted output, not the old
 # numerical target associated with the old receiver volume. Ratings unchanged.
 d['receiver_fill_Pa']*=ratio
 if a.tight:d.update(rtol=1e-9,max_step_s=2.5)
 out=LOCAL/a.label;out.mkdir(parents=True,exist_ok=True)
 if (out/'result.json').exists():raise ValueError('Preserve prior replay')
 (out/'input.json').write_text(json.dumps(dict(config=cfg,x=ref['x'],loop=asdict(cooling.spec),allocation=ref['allocation'],initial_volume_ratio=ratio),indent=2))
 initial=initial_cooling_state(cfg,new,cooling,ref['x'])
 def timeout(*_):raise TimeoutError('400 second candidate cap')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(400);start=time.monotonic()
 try:
  r=simulate(cfg,samples=501,cooling=cooling,initial_cooling_state=initial)
  write_trajectory(out/'cycle.json',r)
  summary={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','diagnostic_payoff_days','operating_payoff_days','closure','margins','audits')}
  summary.update(masses_kg=r['hardware']['masses_kg'],receiver_m3=r['hardware']['geometry'][4]['gas_m3'],cooling=r['cooling']['assessment'],failed={k:v for k,v in r['margins'].items() if v< -1e-6},capture_fraction=1-r['closure']['missed_capture_kg']/(r['closure']['missed_capture_kg']+sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))))
 except Exception as e:summary={'error':repr(e),'feasible':False}
 finally:signal.alarm(0)
 summary['seconds']=time.monotonic()-start;(out/'result.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
