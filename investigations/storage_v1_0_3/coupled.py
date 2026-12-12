"""Coupled reserve conversion with physical receiver-volume recovery."""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
from dataclasses import asdict
import numpy as np
from atmo_scoops.transient.ammonia_fins import AmmoniaFins,FinLoop
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.ammonia_fins.run import initial_cooling_state
from investigations.ammonia_fins.layout import check
from investigations.length_sizing.provenance import equation_hash
HERE=Path(__file__).resolve().parent
LOCAL=Path('.local-artifacts/storage_v1_0_3/coupled')
BANKS=json.loads((HERE/'coupled_bank_seed.json').read_text())
REF=json.loads((HERE/'compressor_replays.json').read_text())['cases'][-1]['request']
# Reference is the tighter verified compressor candidate; explicit coordinates
# replace receiver-volume, shared coast-capacity and closure restrictions.
NAMES=['head factor','suction factor','coast displacement factor','solar factor','warm radiator factor','reserve initial K','receiver initial offset K','cold radiator factor']
SEED=[1.,1.,2.5,1.01,1.04,340.,REF['x'][7],1.]

def build(x,*,tight=False,gas=True):
 cfg=copy.deepcopy(REF['config']);d=cfg['design'];c=cfg['capabilities']
 head,suction,coast,solar,warm,T,offset,cold=map(float,x[:8])
 pressure=float(x[8]) if len(x)>8 else 1.
 heel=float(x[9]) if len(x)>9 else 1.
 reserve_mass=425.71283091035+46.7849314396*heel
 d.update(rtol=1e-9 if tight else 1e-8,max_step_s=2.5 if tight else 5.)
 if gas:
  d['head_J_kg']=[z['head_J_kg']*(1-1e-12) for z in BANKS['choices']]
  d['suction_m3_s']=[z['suction_m3_s'] for z in BANKS['choices']]
 d['head_J_kg']=[h*head for h in d['head_J_kg']];d['suction_m3_s']=[q*suction for q in d['suction_m3_s']]
 d['solar_area_m2']*=solar;d['warm_radiator_m2']*=warm
 if gas:
  d.update(propellant_storage='gas',gas_eos='HEOS_table',gas_volume_m3=50.1122404575/pressure*(reserve_mass/472.49776235),gas_reserve_kg=reserve_mass,
   gas_initial_K=T,gas_rated_Pa=1.1e6*pressure,gas_feed_min_Pa=1e5,gas_feed_max_kg_s=5.,gas_tank_count=1,
   gas_fill_suction_m3_s=1.,gas_fill_head_J_kg=1.2e6,gas_fill_motor_MW=.3,
   gas_fill_UA_W_K=20000.,gas_thermal_UA_W_K=6802.11)
  d['coast_suction_m3_s']*=coast;d['coast_motor_MW']*=coast;d['precool_UA_W_K']*=coast
  # Existing available packaging remains an explicit paid allowance. The
  # longer main receiver receives the former reserve volume, not a free tank.
 else:d['gas_initial_K']=T
 spec=dict(REF['loop']);spec['radiator_m2_per_metal_kg']*=cold
 cooling=AmmoniaFins(FinLoop(**spec),nodes=10 if tight else 6)
 # Flowing gas reserve hardware is behind the receiver, retaining the current
 # full-bore coast machinery bay and the same folded-equipment allowance.
 if gas:
  rough=compile_hardware(*read_config(cfg))
  # Actual rectangular packages require a finite radial annulus, even when
  # their summed volume would fit a thinner continuous ring.
  L=rough['geometry'][4]['depth_m'];rad=d['bore_m']/2
  d['aft_equipment_allowance_m3']=np.pi*(rad**2-3.45**2)*(L-c['head_depth_m'])
 hw=cooling.prepare(*read_config(cfg),compile_hardware(*read_config(cfg)))
 d['rack_initial_K'][1:]=[z[0] for z in cooling.idle_states]
 d['rack_initial_K'][4]+=offset
 xx=list(REF['x']);xx[7]=offset
 initial=initial_cooling_state(cfg,hw,cooling,xx)
 return cfg,hw,cooling,initial

def evaluate(x,*,tight=False,gas=True,save=True):
 key=hashlib.sha256(json.dumps(dict(x=list(x),tight=tight,gas=gas,reference=REF,banks=BANKS,model=equation_hash(),runner=Path(__file__).read_text()),sort_keys=True).encode()).hexdigest()[:20]
 path=LOCAL/key;path.mkdir(parents=True,exist_ok=True)
 if (path/'result.json').exists() and (not save or (path/'cycle.json.gz').exists()):return json.loads((path/'result.json').read_text())
 start=time.monotonic()
 def timeout(*_):raise TimeoutError('600 s forward-cycle cap')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(600)
 try:
  cfg,hw,cooling,initial=build(x,tight=tight,gas=gas)
  # Actual annular fit is checked separately from volume: report violations,
  # never silently remove a physical packing gate.
  try:packing=check(cfg,hw);packing_error=None
  except ValueError as e:packing=None;packing_error=str(e)
  r=simulate(cfg,samples=401,cooling=cooling,initial_cooling_state=initial)
  if save:write_trajectory(path/'cycle.json',r)
  out={k:r[k] for k in ['feasible','dry_kg','net_liquid_kg','diagnostic_payoff_days','operating_payoff_days','closure','margins','audits']}
  out.update(x=list(x),inputs=cfg,loop=asdict(cooling.spec),tight=tight,gas=gas,packing=packing,packing_error=packing_error,
   hardware={k:r['hardware'][k] for k in ['geometry','stage_packing','gas_system','banks','coast_banks','masses_kg','dry_kg']},
   cooling=r['cooling']['assessment'],peak_pressure_Pa=np.max(r['history']['pressure_Pa'],axis=0).tolist(),
   peak_reserve_Pa=max(r['history']['buffer_Pa']),min_reserve_Pa=min(r['history']['buffer_Pa']))
  if packing_error:out['feasible']=False;out['operating_payoff_days']=None
 except Exception as e:out=dict(error=repr(e),feasible=False,x=list(x),tight=tight,gas=gas)
 finally:signal.alarm(0)
 out.update(seconds=time.monotonic()-start,key=key,model_sha256=equation_hash());(path/'result.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:out[k] for k in ['key','x','seconds','feasible','error','diagnostic_payoff_days','packing_error','closure'] if k in out}),flush=True)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--x');p.add_argument('--tight',action='store_true');a=p.parse_args();evaluate(json.loads(a.x) if a.x else SEED,tight=a.tight)
