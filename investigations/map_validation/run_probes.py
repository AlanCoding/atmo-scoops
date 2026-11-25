"""Refresh four independent derivatives at the same pressure-family proposal.

This is a matched-freedom numerical comparison, not another design space.
"""
import json,shutil
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.compiler import SOURCE
from investigations.coupled_sizing.evaluate import evaluate

def main():
    src=Path('results/transient/coupled_sizing/pressure1025');out=Path('results/transient/map_validation/pressure1025');out.mkdir(parents=True,exist_ok=True)
    base=json.loads((src/'local_evaluations.json').read_text())[0];family=json.loads((src/'family.json').read_text());family['bounds']=json.loads((src/'termination.json').read_text())['bounds']
    (out/'family.json').write_text(json.dumps(family,indent=2)+'\n');(out/'base.json').write_text(json.dumps(base,indent=2)+'\n')
    (out/f'eval_{base["key"]}.json').write_text(json.dumps(base,indent=2)+'\n')
    previous=src/f'trajectory_{base["key"]}.json.gz'
    if previous.exists():shutil.copyfile(previous,out/previous.name)
    else:
        rebuilt=evaluate(read_result(SOURCE),family,base['x'],out)
        if 'error' in rebuilt:raise RuntimeError(rebuilt['error'])
        if rebuilt['inputs']!=base['inputs']:raise ValueError('Common-seed input mismatch')
    source=read_result(SOURCE);x0=np.array(base['x']);steps=[.0025,.0025,.001,.001]
    for i,name in enumerate(['batch','rack','mass','temperature']):
        x=x0.copy();x[i]+=steps[i];r=evaluate(source,family,x,out)
        (out/f'derivative_{name}.json').write_text(json.dumps(r,indent=2)+'\n')
        print(json.dumps(dict(probe=name,**{k:r[k] for k in ('x','days','feasible','eq','seconds','error') if k in r})),flush=True)
        if 'error' in r:raise RuntimeError(r['error'])
if __name__=='__main__':main()
