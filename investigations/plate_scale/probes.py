"""Fresh response measurements; no inherited derivatives across plate changes."""
import argparse,json,shutil
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import evaluate
from investigations.plate_scale.run import SOURCE,definition

def main():
    p=argparse.ArgumentParser();p.add_argument('--scale',type=int,required=True)
    p.add_argument('--x');p.add_argument('--folder');p.add_argument('--reuse-base',type=Path);p.add_argument('--local',action='store_true');a=p.parse_args()
    s=read_result(SOURCE);f=definition(s,a.scale)
    x=json.loads(a.x) if a.x else [1.,float(a.scale*a.scale),0.,0.]
    folder=Path(a.folder or f'results/transient/plate_scale/{a.scale}')
    folder.mkdir(parents=True,exist_ok=True)
    f['bounds']=[[.5,1.2],[.5,24.],[-2.,2.],[-.5,.5]]
    if a.local:
        delta=[.01,.1*x[1],.05,.02]
        f['bounds']=[[v-dv,v+dv] for v,dv in zip(x,delta)]
    if a.reuse_base:
        r=json.loads(a.reuse_base.read_text());key=r['key']
        shutil.copyfile(a.reuse_base.parent/f'eval_{key}.json',folder/f'eval_{key}.json')
        shutil.copyfile(a.reuse_base.parent/f'trajectory_{key}.json.gz',folder/f'trajectory_{key}.json.gz')
    (folder/'family.json').write_text(json.dumps(f,indent=2)+'\n')
    base=evaluate(s,f,x,folder);(folder/'base.json').write_text(json.dumps(base,indent=2)+'\n')
    for i,(name,step) in enumerate(zip(('batch','rack','mass','temperature'),(.002,.02*x[1],.02,.01))):
        v=x.copy();v[i]+=step;r=evaluate(s,f,v,folder)
        (folder/f'derivative_{name}.json').write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps({k:r[k] for k in ('x','days','feasible','eq','seconds','error') if k in r}),flush=True)
        if 'error' in r:raise RuntimeError(r['error'])
if __name__=='__main__':main()
