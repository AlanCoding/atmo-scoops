"""Bounded external carried passes; one forward integration per pass.

No temperatures, gas reserve, battery or rotors are reset at handoff. Fresh
product is offloaded with its enthalpy by the normal operating-orbit bookkeeping.
Hardware is identical every pass. A declared physical path failure stops the
sequence; periodic closure is an observation, not an internal root solve.
"""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from .coupled_model import RoutedCooling
from .coupled_run import BASIS


def main():
    p=argparse.ArgumentParser();p.add_argument('--nodes',type=int,default=8)
    p.add_argument('--speed',type=float,default=.3);p.add_argument('--cycles',type=int,default=5)
    p.add_argument('--observe-fill-target',action='store_true',help='Record fixed receiver-target misses without stopping; never waive material, phase, pressure, power or capture screens')
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if not 1<=a.cycles<=5:p.error('At most five explicit passes')
    if (a.output/'input.json').exists():raise FileExistsError('Preserve complete and interrupted sequences')
    a.output.mkdir(parents=True,exist_ok=True)
    cfg=copy.deepcopy(json.loads(BASIS.read_text())['inputs'])
    cfg['design'].update(rtol=1e-8,integrator='BDF_adaptive',compression_model='HEOS_table',
        state_coordinates='fixed_air',max_rhs_evaluations=250000)
    req=dict(config=cfg,nodes=a.nodes,speed_m_s=a.speed,cycles=a.cycles,
        observe_fill_target=a.observe_fill_target,
        primary_sha256=model_hash(),source=str(BASIS),source_sha256=hashlib.sha256(BASIS.read_bytes()).hexdigest(),
        component_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')})
    (a.output/'input.json').write_text(json.dumps(req,indent=2)+'\n')
    def limit(*_):raise TimeoutError('300-second forward-pass cap')
    signal.signal(signal.SIGALRM,limit)
    base=None;thermal=None;rows=[];signature=None;stop=None
    for i in range(a.cycles):
        folder=a.output/f'pass_{i+1}';folder.mkdir()
        start=time.monotonic();signal.alarm(300)
        try:
            r=simulate(cfg,samples=301,cooling=RoutedCooling(nodes=a.nodes,speed=a.speed),
                initial_state=base,initial_cooling_state=thermal)
            current=hashlib.sha256(json.dumps([r['hardware']['masses_kg'],r['hardware']['packages_m3']],sort_keys=True).encode()).hexdigest()
            if signature is not None and current!=signature:raise ValueError('Hardware changed during carried sequence')
            signature=current
            if base is not None:
                np.testing.assert_array_equal(base,r['physical_state']['initial'])
                np.testing.assert_array_equal(thermal,r['cooling']['initial_state_MJ'])
            write_trajectory(folder/'cycle.json',r)
            h=r['history'];t=np.array(r['time_s']);take=np.unique(np.linspace(0,len(t)-1,601,dtype=int))
            names=['pressure_Pa','gas_K','rack_K','rack_exposure','buffer_Pa','buffer_kg','SOC','liquefaction_kg_s']
            names.extend(k for k in h if k.startswith('cooling_'))
            np.savez_compressed(folder/'profiles.npz',time_s=t[take],**{k:np.asarray(h[k])[take] for k in names})
            row={k:r[k] for k in ('dry_kg','net_liquid_kg','diagnostic_payoff_days','closure','margins','audits','coordinates')}
            row.update(pass_number=i+1,hardware_signature=signature,qualified=False,operating_payoff_days=None,
                physical_state=r['physical_state'],cooling_initial_state_MJ=r['cooling']['initial_state_MJ'],
                cooling_terminal_state_MJ=r['cooling']['terminal_state_MJ'],cooling_assessment=r['cooling']['assessment'])
            base=r['physical_state']['terminal_after_offload'];thermal=r['cooling']['terminal_state_MJ']
            # Closure drift is allowed to evolve. Invalid material/phase/pressure,
            # power or capture paths are not granted additional unsafe passes.
            observed={'periodic'}|({'receiver_fill_Pa'} if a.observe_fill_target else set())
            failed={k:v for k,v in r['margins'].items() if k not in observed and v < -1e-6}
            row['observed_target_failure']={k:v for k,v in r['margins'].items() if k=='receiver_fill_Pa' and v < -1e-6}
            if failed:stop=dict(reason='physical path or fixed-target failure',failed=failed)
        except Exception as exc:
            row=dict(pass_number=i+1,error=repr(exc),qualified=False,operating_payoff_days=None)
            stop=dict(reason='unresolved forward pass',error=repr(exc))
        finally:signal.alarm(0)
        row['seconds']=time.monotonic()-start
        (folder/'summary.json').write_text(json.dumps(row,indent=2,allow_nan=False)+'\n');rows.append(row)
        print(json.dumps({k:row.get(k) for k in ('pass_number','seconds','net_liquid_kg','diagnostic_payoff_days','error')}),flush=True)
        if stop:break
    report=dict(passes=rows,stop=stop,requested_passes=a.cycles,completed_passes=sum('error' not in r for r in rows),
        receiver_fill_target_observed_only=a.observe_fill_target,
        physical_state_reset=False,hardware_resized=False,qualified=False,operating_payoff_days=None,
        scope='Externally carried operating-orbit passes; all thermal/base states preserved and fresh liquid offloaded. No accepted v1.1 hardware or delivered payoff.')
    (a.output/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(completed_passes=report['completed_passes'],stop=stop)),flush=True)


if __name__=='__main__':main()
