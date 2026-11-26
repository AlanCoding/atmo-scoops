"""Explicit capability worksheet followed by one bounded forward simulation."""
import argparse,json,signal,time
from pathlib import Path
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.model_evidence.archive import digest
from investigations.coupled_sizing.evaluate import model_hash
from .ion_sizing import prepare,SOURCE
from .ion_budget import point


def main():
    p=argparse.ArgumentParser();p.add_argument('--path',choices=('fixed','molecular','atomic'),required=True)
    p.add_argument('--other-efficiency',type=float,default=.8);p.add_argument('--retained-other-fraction',type=float,default=.2)
    p.add_argument('--reserve-delta-kg',type=float,default=0.);p.add_argument('--temperature-delta-K',type=float,default=0.)
    p.add_argument('--target-delta-Pa',type=float,default=0.);p.add_argument('--rtol',type=float,default=1e-8)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if (a.output/'input.json').exists():raise FileExistsError('Preserve completed ion-budget experiment')
    source=json.loads(SOURCE.read_text());isp=source['inputs']['design']['isp_s']
    capability=None
    if a.path=='fixed':_,cfg,worksheet=prepare(source['inputs']['capabilities']['eta_thruster'])
    else:
        capability=point(isp,a.other_efficiency,a.retained_other_fraction,atomic=a.path=='atomic')
        _,cfg,worksheet=prepare(capability['eta_thruster'],retained_loss_fraction=capability['retained_thruster_loss'])
    cfg['design']['gas_reserve_kg']+=a.reserve_delta_kg;cfg['design']['gas_initial_K']+=a.temperature_delta_K
    cfg['design']['receiver_fill_Pa']+=a.target_delta_Pa;cfg['design']['rtol']=a.rtol
    request=dict(config=cfg,worksheet=worksheet,capability=capability,model_sha256=model_hash(),source_sha256=digest(SOURCE),
        component_sha256={str(f):digest(f) for f in Path(__file__).parent.glob('*.py')})
    a.output.mkdir(parents=True,exist_ok=True);(a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def deadline(*_):raise TimeoutError('300-second one-cycle cap')
    previous_handler=signal.signal(signal.SIGALRM,deadline);signal.alarm(300);start=time.monotonic()
    try:
        r=simulate(cfg,samples=301);write_trajectory(a.output/'cycle.json',r)
        keys=('dry_kg','net_liquid_kg','diagnostic_payoff_days','closure','margins','audits')
        summary={k:r[k] for k in keys}
        summary.update(equation_constraints_passed=all(v>=-1e-6 for v in r['margins'].values()),
            qualified=False,operating_payoff_days=None,masses_kg=r['hardware']['masses_kg'],
            peak_warm_K=max(r['history']['warm_K']),thrust_MW=r['hardware']['thrust_W']/1e6,
            ledger_final={k:float(v[-1]) for k,v in r['ledger'].items()})
    except Exception as exc:summary=dict(error=repr(exc),qualified=False,operating_payoff_days=None)
    finally:
        signal.alarm(0);signal.signal(signal.SIGALRM,previous_handler)
    summary['seconds']=time.monotonic()-start
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='ledger_final'},indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)


if __name__=='__main__':main()
