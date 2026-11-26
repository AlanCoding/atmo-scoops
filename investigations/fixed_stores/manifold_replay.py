"""One bounded forward cycle with a declared manifold power surcharge."""
import argparse,copy,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.model_evidence.archive import digest
from investigations.coupled_sizing.evaluate import model_hash
from .coupled_model import RoutedCooling
from .manifold_gas import resistance,obstruction

SEED=Path('results/transient/fixed_stores/closure/restored/input.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('--multiplier',type=float,required=True)
    p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if (a.output/'input.json').exists():raise FileExistsError('Preserve completed experiment')
    original=json.loads(SEED.read_text());cfg=copy.deepcopy(original['config']);cfg['design']['rtol']=a.rtol
    request=dict(config=cfg,initial_state=original['initial_state'],initial_cooling_state_MJ=original['initial_cooling_state_MJ'],
        multiplier=a.multiplier,primary_sha256=model_hash(),seed_sha256=digest(SEED),
        component_sha256={str(f):digest(f) for f in Path(__file__).parent.glob('*.py')})
    a.output.mkdir(parents=True,exist_ok=True);(a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def deadline(*_):raise TimeoutError('300-second one-cycle limit')
    signal.signal(signal.SIGALRM,deadline);signal.alarm(300);start=time.monotonic()
    try:
        net=RoutedCooling(nodes=8,speed=1.,manifold_loss_multiplier=a.multiplier)
        r=simulate(cfg,samples=301,cooling=net,initial_state=request['initial_state'],initial_cooling_state=request['initial_cooling_state_MJ'])
        write_trajectory(a.output/'cycle.json',r)
        keys=('dry_kg','net_liquid_kg','diagnostic_payoff_days','closure','margins','audits','physical_state')
        summary={k:r[k] for k in keys};h=r['history'];t=np.array(r['time_s'])
        flow=np.column_stack([h['pump_kg_s'],h['coast_kg_s']]);rho=np.maximum(r['gas_species_kg'],0).sum(axis=2)/np.array([g['gas_m3'] for g in r['hardware']['geometry']])
        added=[]
        for i,shape in enumerate(r['cooling']['description']['hardware']['geometry'],start=1):
            g=obstruction(r['hardware']['geometry'][i],shape['routing'])
            loss=resistance(flow[:,i],np.maximum(np.array(h['pressure_Pa'])[:,i],1e-20),np.maximum(np.array(h['gas_K'])[:,i],200),np.maximum(rho[:,i],1e-30),g)
            cap=cfg['capabilities'];added.append(float(a.multiplier*np.trapezoid(loss['power_W'],t)/(cap['eta_motor']*cap['eta_compressor'])/1e6))
        summary.update(cooling_assessment=r['cooling']['assessment'],cooling_terminal_state_MJ=r['cooling']['terminal_state_MJ'],
            equation_constraints_passed=all(v>=-1e-6 for v in r['margins'].values()),qualified=False,operating_payoff_days=None,
            added_obstacle_electric_MJ=added,hydraulic_cache=net.hydraulic_cache_info(),
            ledger_final={k:float(v[-1]) for k,v in r['ledger'].items()})
    except Exception as exc:summary=dict(error=repr(exc),qualified=False,operating_payoff_days=None)
    finally:signal.alarm(0)
    summary['seconds']=time.monotonic()-start
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('physical_state','cooling_terminal_state_MJ','ledger_final')},indent=2),flush=True)


if __name__=='__main__':main()
