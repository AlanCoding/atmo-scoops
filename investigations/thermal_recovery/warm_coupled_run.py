"""One bounded coupled cycle; any subsequent cycle is an explicit invocation."""
import argparse,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import digest
from .warm_coupled import WarmLoop

SOURCE=Path('results/transient/water_store/smaller_refined/input.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--config',type=Path);p.add_argument('--carry',type=Path)
    p.add_argument('--seed',type=Path,default=Path('results/transient/warm_loop/rated35_pass5/final_state.json'))
    p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--axial',type=int,default=8);p.add_argument('--transverse',type=int,default=6)
    p.add_argument('--reserve-delta-kg',type=float,default=0.);p.add_argument('--reserve-delta-K',type=float,default=0.)
    p.add_argument('--target-Pa',type=float);a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve coupled warm-loop run')
    cfg=json.loads((a.config or SOURCE).read_text())['config']
    cfg['design'].update(warm_initial_Pa=2e6,warm_gas_fraction=.4,warm_rated_Pa=3.5e6,rtol=a.rtol)
    cfg['design']['gas_reserve_kg']+=a.reserve_delta_kg;cfg['design']['gas_initial_K']+=a.reserve_delta_K
    if a.target_Pa is not None:cfg['design']['receiver_fill_Pa']=a.target_Pa
    if a.carry:
        carry=json.loads(a.carry.read_text());initial=carry['base'];seed=carry['warm'];seed_source=a.carry
        previous_input=json.loads((a.carry.parent/'input.json').read_text())
        if previous_input['axial']!=a.axial or previous_input['transverse']!=a.transverse:raise ValueError('Carried thermal mesh mismatch')
        def hardware_inputs(q):
            value=json.loads(json.dumps(q))
            # Integration tolerance and a diagnostic pressure-matching target
            # do not change installed hardware or operating commands.
            for key in ('rtol','receiver_fill_Pa'):value['design'].pop(key,None)
            return value
        if hardware_inputs(cfg)!=hardware_inputs(previous_input['config']):raise ValueError('A carried cycle cannot silently resize or change its hardware/control inputs')
    else:
        carry=json.loads(a.seed.read_text());initial=None;seed=carry['state'][:-1];seed_source=a.seed
        old=json.loads((a.seed.parent/'input.json').read_text())
        if old['axial']!=a.axial or old['transverse']!=a.transverse:raise ValueError('Seed mesh differs from coupled mesh')
    warm=WarmLoop(axial=a.axial,transverse=a.transverse,seed=seed)
    request=dict(config=cfg,initial_state=initial,initial_warm_state=seed,model_sha256=model_hash(),
        axial=a.axial,transverse=a.transverse,seed_source=str(seed_source),seed_sha256=digest(seed_source),
        component_sha256={str(f):digest(f) for f in Path(__file__).parent.glob('*.py')})
    a.output.mkdir(parents=True);(a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def deadline(*_):raise TimeoutError('300-second coupled cycle cap')
    previous=signal.signal(signal.SIGALRM,deadline);signal.alarm(300);tic=time.monotonic()
    try:
        r=simulate(cfg,samples=301,warm_network=warm,initial_state=initial,initial_warm_state=seed)
        write_trajectory(a.output/'cycle.json',r)
        summary={k:r[k] for k in ('dry_kg','net_liquid_kg','diagnostic_payoff_days','closure','margins','audits')}
        summary.update(qualified=False,operating_payoff_days=None,equation_constraints_passed=all(v>=-1e-6 for v in r['margins'].values()),
            peak_warm_K=max(r['history']['warm_K']),warm_network=r['warm_network']['assessment'],
            receiver_peak_Pa=float(np.max(np.asarray(r['history']['pressure_Pa'])[:,4])),
            masses_kg=r['hardware']['masses_kg'],packages_m3=r['hardware']['packages_m3'],hardware=r['hardware']['warm_network'])
        final=dict(base=r['physical_state']['terminal_after_offload'],warm=r['warm_network']['terminal_state'])
        (a.output/'final_state.json').write_text(json.dumps(final,indent=2)+'\n')
    except Exception as exc:summary=dict(error=repr(exc),qualified=False,operating_payoff_days=None)
    finally:signal.alarm(0);signal.signal(signal.SIGALRM,previous)
    summary['seconds']=time.monotonic()-tic
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps(summary,indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)

if __name__=='__main__':main()
