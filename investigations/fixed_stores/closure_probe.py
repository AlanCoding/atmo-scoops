"""One forward probe of reserve closure after finite thermal settling.

Same perigee and hardware, no added gas demand. Receiver target is explicitly
re-based to the fifth carried pass's achieved pressure, a matching datum rather
than a material rating. Capture, pressure limits and full closure remain checked.
"""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.thermo import properties
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from .coupled_model import RoutedCooling

SEED=Path('results/transient/fixed_stores/coupled_sequence/fast_n8')


def prepare(delta_mass=0.,delta_T=0.,rtol=1e-8):
    request=json.loads((SEED/'input.json').read_text());seed=json.loads((SEED/'pass_5/summary.json').read_text())
    cfg=copy.deepcopy(request['config']);base=np.asarray(seed['physical_state']['terminal_after_offload']).copy()
    thermal=np.asarray(seed['cooling_terminal_state_MJ']).copy();th=properties()
    m=sum(base[35:38]);y=base[35:38]/m;T=th.temperature(base[38]*1e6,base[35:38])
    if m+delta_mass<=0 or not 200<=T+delta_T<=2000:raise ValueError('Invalid reserve probe')
    h,_,R=th.at(T+delta_T,y);base[35:38]=(m+delta_mass)*y
    base[38]=(m+delta_mass)*(y@h-R*(T+delta_T))/1e6
    old_target=cfg['design']['receiver_fill_Pa']
    cfg['design']['receiver_fill_Pa']=old_target+seed['closure']['receiver_fill_Pa'];cfg['design']['rtol']=rtol
    return cfg,base,thermal,dict(old_receiver_target_Pa=old_target,
        new_receiver_target_Pa=cfg['design']['receiver_fill_Pa'],rule='Achieved fifth-pass pressure, same orbit/capture/hardware; no extra gas demanded',
        source_mass_kg=float(m),source_temperature_K=float(T),mass_delta_kg=delta_mass,temperature_delta_K=delta_T)


def main():
    p=argparse.ArgumentParser();p.add_argument('--mass',type=float,default=0.);p.add_argument('--temperature',type=float,default=0.)
    p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if (a.output/'input.json').exists():raise FileExistsError('Preserve probe evidence')
    a.output.mkdir(parents=True,exist_ok=True);cfg,base,thermal,algebra=prepare(a.mass,a.temperature,a.rtol)
    request=dict(config=cfg,initial_state=base.tolist(),initial_cooling_state_MJ=thermal.tolist(),algebra=algebra,
        primary_sha256=model_hash(),source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (SEED/'input.json',SEED/'pass_5/summary.json')},
        component_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')})
    (a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def deadline(*_):raise TimeoutError('300-second forward probe cap')
    signal.signal(signal.SIGALRM,deadline);signal.alarm(300);start=time.monotonic()
    try:
        r=simulate(cfg,samples=301,cooling=RoutedCooling(nodes=8,speed=1.),initial_state=base,initial_cooling_state=thermal)
        write_trajectory(a.output/'cycle.json',r)
        summary={k:r[k] for k in ('dry_kg','net_liquid_kg','diagnostic_payoff_days','closure','margins','audits','physical_state')}
        summary.update(cooling_assessment=r['cooling']['assessment'],qualified=False,operating_payoff_days=None,
            equation_constraints_passed=all(v>=-1e-6 for v in r['margins'].values()),
            cooling_terminal_state_MJ=r['cooling']['terminal_state_MJ'])
    except Exception as exc:summary=dict(error=repr(exc),qualified=False,operating_payoff_days=None)
    finally:signal.alarm(0)
    summary['seconds']=time.monotonic()-start
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('physical_state','cooling_terminal_state_MJ')},indent=2),flush=True)


if __name__=='__main__':main()
