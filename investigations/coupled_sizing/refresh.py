"""Measure a fresh local Jacobian around an explicit saved full-cycle candidate."""
import argparse,json,shutil
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import evaluate

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--origin',type=Path,required=True)
    p.add_argument('--row',default='selected_summary')
    p.add_argument('--folder',type=Path,required=True)
    p.add_argument('--steps',default='[0.001,0.002,0.01,0.005]')
    p.add_argument('--halfwidth',default='[0.004,0.004,0.025,0.01]')
    a=p.parse_args();load=lambda n:json.loads((a.origin/(n+'.json')).read_text())
    family=load('family');row=load(a.row);x=row['x'];a.folder.mkdir(parents=True,exist_ok=True)
    family['bounds']=[[max(lo,v-h),min(hi,v+h)] for v,h,(lo,hi) in zip(x,json.loads(a.halfwidth),family['bounds'])]
    (a.folder/'family.json').write_text(json.dumps(family,indent=2)+'\n')
    key=row['key']
    for prefix,suffix in [('eval_','.json'),('trajectory_','.json.gz')]:
        shutil.copyfile(a.origin/(prefix+key+suffix),a.folder/(prefix+key+suffix))
    source=read_result(family['source']);base=evaluate(source,family,x,a.folder)
    (a.folder/'base.json').write_text(json.dumps(base,indent=2)+'\n')
    for i,(name,step) in enumerate(zip(('batch','rack','mass','temperature'),json.loads(a.steps))):
        v=x.copy();v[i]+=step;r=evaluate(source,family,v,a.folder)
        (a.folder/f'derivative_{name}.json').write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps({k:r[k] for k in ('x','days','objective_days','feasible','eq','seconds','error') if k in r}),flush=True)
        if 'error' in r:raise RuntimeError(r['error'])
if __name__=='__main__':main()
