"""Small-Stefan-number cylinder benchmark, with bounded execution time."""
import argparse,json,time,signal
from pathlib import Path
from .model import radial,stefan_time


def main():
    p=argparse.ArgumentParser();p.add_argument('--cells',type=int,default=16);a=p.parse_args()
    def limit(*_):raise TimeoutError('60-second radial benchmark cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(60);start=time.monotonic()
    config=dict(radius=.005,density=2055.,latent=108000.,conductivity=.3835,
                cp_s=1.,cp_l=1.,melt=495.15,initial_h=108000.,cells=a.cells)
    exact=stefan_time(config['radius'],config['density'],config['latent'],config['conductivity'],5.)
    result=dict(config=config,quasisteady_freeze_time_s=exact,Ste=5/108000.)
    try:
        r=radial(**config,boundary_temperature=lambda t:490.15,duration=1.5*exact,stop_frozen=True)
        result.update(result=r,relative_time_error=r['freeze_time_s']/exact-1)
    except Exception as exc:result['error']=repr(exc)
    finally:signal.alarm(0)
    result['seconds']=time.monotonic()-start
    out=Path(f'results/transient/pcm_accessibility/benchmark_{a.cells}.json');out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise FileExistsError('Preserve completed benchmark')
    out.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('result','config')})
    if 'error' in result:raise SystemExit(1)


if __name__=='__main__':main()
