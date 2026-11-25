"""At most three visible Newton corrections; never hidden inside a candidate."""
import argparse,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import evaluate

def main():
    p=argparse.ArgumentParser();p.add_argument('--scale',type=int,required=True);p.add_argument('--cycles',type=int,default=3);a=p.parse_args()
    folder=Path(f'results/transient/plate_scale/{a.scale}');load=lambda n:json.loads((folder/(n+'.json')).read_text())
    f=load('family');mapping=load('response');source=read_result(f['source']);J=np.array(mapping['jacobian'])[1:4][:,[0,2,3]]
    x=np.array(load('restoration_proposal')['x']);started=time.monotonic();phase={}
    def interrupted(signum,_):
        (folder/'restoration_external_interrupt.json').write_text(json.dumps(dict(signal=signum,phase=phase,seconds=time.monotonic()-started),indent=2)+'\n')
        raise SystemExit(128+signum)
    signal.signal(signal.SIGTERM,interrupted)
    for i in range(a.cycles):
        phase.update(iteration=i,x=x.tolist());print(json.dumps(dict(start=phase)),flush=True)
        r=evaluate(source,f,x,folder);(folder/f'restored_{i}.json').write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps({k:r[k] for k in ('x','days','eq','feasible','failed','seconds','error') if k in r}),flush=True)
        if 'error' in r:return
        if max(abs(np.array(r['eq'])))<.0002:return
        dx=np.linalg.solve(J,-np.array(r['eq']));dx=np.clip(dx,[-.35,-.8,-.5],[.35,.8,.5]);x[[0,2,3]]+=dx
        if any(v<lo or v>hi for v,(lo,hi) in zip(x,f['bounds'])):raise RuntimeError('Restoration left declared bounds')
if __name__=='__main__':main()
