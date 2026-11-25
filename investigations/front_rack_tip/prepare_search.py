"""Rescore existing exact-input trajectories; never rerun hidden cycles."""
import json,shutil
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import apply_edge_guard

def main():
    origin=Path('results/transient/map_validation/pressure1025')
    folder=Path('results/transient/expanded_guard/optimization');folder.mkdir(parents=True,exist_ok=True)
    family=json.loads((origin/'family.json').read_text())
    family['edge_guard']=dict(boundary=dict(deposition_fraction=.1,
        description='Conditional imposed 0.1 edge deposition; not measured or flight-qualified',nodes=512,step_s=.5))
    family['bounds']=[[1.01,1.04],[1.015,1.035],[-.05,.05],[-.02,.02]]
    (folder/'family.json').write_text(json.dumps(family,indent=2)+'\n')
    for name in ('base','derivative_batch','derivative_rack','derivative_mass','derivative_temperature'):
        row=json.loads((origin/(name+'.json')).read_text());key=row['key'];path=origin/f'trajectory_{key}.json.gz'
        if not path.exists():raise RuntimeError(f'Regenerate exact source trajectory first: {path}')
        result=read_result(path);guarded=apply_edge_guard(row,result,family)
        (folder/(name+'.json')).write_text(json.dumps(guarded,indent=2)+'\n')
        # Reuse physical cache only; guard is applied again for the caller's policy.
        (folder/f'eval_{key}.json').write_text(json.dumps(row,indent=2)+'\n')
        shutil.copyfile(path,folder/path.name)
        print(name,guarded['days'],guarded['objective_days'],guarded['edge_guard']['temperature_margin_K'],flush=True)
if __name__=='__main__':main()
