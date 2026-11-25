"""Independent cycle replay plus thermal-grid checks for the conditional guard."""
import json, shutil
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.checkpoint import check
from .guard import Boundary, evaluate_cycle
from .penalty import Policy

FOLDER=Path('results/transient/expanded_guard/refreshed')

def main():
    p=FOLDER
    replay=json.loads((p/'replay_summary.json').read_text())
    if 'error' in replay:raise RuntimeError(replay['error'])
    shutil.copyfile(p/f"trajectory_{replay['key']}.json.gz",p/'replay.json.gz')
    physical=check(p)
    family=json.loads((p/'family.json').read_text());spec=family['edge_guard']
    r=read_result(p/'replay.json.gz');rows=[]
    for nodes,dt in ((512,.5),(1024,.25),(2048,.125)):
        boundary=dict(spec['boundary'],nodes=nodes,step_s=dt)
        rows.append(evaluate_cycle(r,Boundary(**boundary),Policy(**spec.get('policy',{}))))
    assert all(x['conditional_candidate_feasible'] for x in rows)
    assert abs(rows[-1]['temperature_margin_K']-rows[-2]['temperature_margin_K'])<.05
    result=dict(physical=physical,thermal_resolution=rows,
        fine_grid_edge_change_K=rows[-1]['temperature_margin_K']-rows[-2]['temperature_margin_K'],
        fine_grid_objective_change_days=rows[-1]['objective_days']-rows[-2]['objective_days'],
        qualification='Conditional imposed-flux guard, not a measured inlet map or reusable-flight qualification; no version promotion')
    (p/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='thermal_resolution'},indent=2))

if __name__=='__main__':main()
