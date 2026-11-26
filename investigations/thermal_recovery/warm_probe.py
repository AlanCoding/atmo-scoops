"""One external reserve-preload trial with every warm-loop state held fixed."""
import argparse,copy,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.thermo import properties
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import digest
from .warm_coupled import WarmLoop

BASIS=Path('results/transient/warm_coupled/pass3/input.json')


def initial(request,dm,dT):
    cfg=copy.deepcopy(request['config']);base=np.asarray(request['initial_state'],float).copy()
    if base.shape!=(40,) or request['initial_warm_state'] is None:raise ValueError('Complete baseline state required')
    th=properties();mass=float(sum(base[35:38]));Y=base[35:38]/mass
    T=th.temperature(base[38]*1e6,base[35:38]);newmass=mass+dm;newT=T+dT
    if min(newmass,newT)<=0:raise ValueError('Nonpositive selected reserve state')
    h,_,R=th.at(newT,Y);base[35:38]=newmass*Y;base[38]=newmass*(Y@h-R*newT)/1e6
    return cfg,base,dict(original_kg=mass,original_K=T,selected_kg=newmass,selected_K=newT,delta_kg=dm,delta_K=dT)


def main():
    p=argparse.ArgumentParser();p.add_argument('--delta-kg',type=float,default=0.);p.add_argument('--delta-K',type=float,default=0.)
    p.add_argument('--rtol',type=float,default=2e-9);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve external trial')
    req=json.loads(BASIS.read_text());cfg,base,change=initial(req,a.delta_kg,a.delta_K);cfg['design']['rtol']=a.rtol
    seed=req['initial_warm_state'];warm=WarmLoop(axial=req['axial'],transverse=req['transverse'],seed=seed)
    request=dict(config=cfg,initial_state=base.tolist(),initial_warm_state=seed,model_sha256=model_hash(),
        axial=req['axial'],transverse=req['transverse'],basis=str(BASIS),basis_sha256=digest(BASIS),reserve_selection=change,
        component_sha256={str(f):digest(f) for f in Path(__file__).parent.glob('*.py')},
        scope='New selected initial condition for external periodic closure; not an unmodified physical handoff. Installed hardware and warm initial state unchanged.')
    a.output.mkdir(parents=True);(a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def deadline(*_):raise TimeoutError('300-second external warm-loop trial cap')
    previous=signal.signal(signal.SIGALRM,deadline);signal.alarm(300);tic=time.monotonic()
    try:
        r=simulate(cfg,samples=301,initial_state=base,initial_warm_state=seed,warm_network=warm)
        write_trajectory(a.output/'cycle.json',r)
        summary={k:r[k] for k in ('dry_kg','net_liquid_kg','diagnostic_payoff_days','closure','margins','audits')}
        summary.update(qualified=False,operating_payoff_days=None,equation_constraints_passed=all(v>=-1e-6 for v in r['margins'].values()),
            peak_warm_K=max(r['history']['warm_K']),warm_network=r['warm_network']['assessment'],
            receiver_peak_Pa=float(np.max(np.asarray(r['history']['pressure_Pa'])[:,4])),
            masses_kg=r['hardware']['masses_kg'],packages_m3=r['hardware']['packages_m3'],hardware=r['hardware']['warm_network'])
        (a.output/'final_state.json').write_text(json.dumps(dict(base=r['physical_state']['terminal_after_offload'],warm=r['warm_network']['terminal_state']),indent=2)+'\n')
    except Exception as exc:summary=dict(error=repr(exc),qualified=False,operating_payoff_days=None)
    finally:signal.alarm(0);signal.signal(signal.SIGALRM,previous)
    summary['seconds']=time.monotonic()-tic;(a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:summary[k] for k in ('error','diagnostic_payoff_days','closure','audits','equation_constraints_passed','seconds') if k in summary},indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)

if __name__=='__main__':main()
