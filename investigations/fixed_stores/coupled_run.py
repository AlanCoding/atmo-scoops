"""Bounded one-forward-cycle comparison; no hidden closure restoration."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import signal
import time
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.robustness.run import compact

BASIS=Path('investigations/propulsion_calibration/coupled_basis.json')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--cooling',choices=('none','routed'),default='none')
    p.add_argument('--nodes',type=int,default=8)
    p.add_argument('--rtol',type=float,default=1e-8)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if (a.output/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    a.output.mkdir(parents=True,exist_ok=True)
    cfg=copy.deepcopy(json.loads(BASIS.read_text())['inputs'])
    cfg['design'].update(rtol=a.rtol,integrator='BDF_adaptive',compression_model='HEOS_table',
        state_coordinates='fixed_air',max_rhs_evaluations=250000)
    cooling=None
    if a.cooling=='routed':
        from .coupled_model import RoutedCooling
        cooling=RoutedCooling(nodes=a.nodes)
    request=dict(config=cfg,cooling=a.cooling,nodes=a.nodes,primary_sha256=model_hash(),
        source=str(BASIS),source_sha256=hashlib.sha256(BASIS.read_bytes()).hexdigest(),
        component_sha256={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in Path(__file__).parent.glob('*.py')})
    (a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def limit(*_):raise TimeoutError('300-second one-cycle cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300);started=time.monotonic()
    try:
        r=simulate(cfg,samples=301,cooling=cooling)
        write_trajectory(a.output/'cycle.json',r);compact(r,a.output)
        keys=('dry_kg','net_liquid_kg','diagnostic_payoff_days','feasible','closure','margins','audits','coordinates')
        summary={k:r[k] for k in keys}
        summary.update(operating_payoff_days=None,qualified=False,
            source_operating_equation_payoff_days=r['operating_payoff_days'],
            cooling_assessment=r.get('cooling',{}).get('assessment'),
            description=r.get('cooling',{}).get('description'),
            scope='One coupled forward trajectory; hardware/control qualification and periodic state restoration are separate.')
        h=r['history'];t=np.array(r['time_s']);pick=np.unique(np.linspace(0,len(t)-1,801,dtype=int))
        names=['pressure_Pa','gas_K','rack_K','rack_exposure','heat_MW','buffer_Pa','SOC','load_MW','liquefaction_kg_s']
        names.extend(k for k in h if k.startswith('cooling_'))
        np.savez_compressed(a.output/'profiles.npz',time_s=t[pick],**{k:np.asarray(h[k])[pick] for k in names})
    except Exception as exc:
        summary=dict(error=repr(exc),qualified=False,operating_payoff_days=None)
    finally:signal.alarm(0)
    summary['seconds']=time.monotonic()-started
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='description'},indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)


if __name__=='__main__':main()
