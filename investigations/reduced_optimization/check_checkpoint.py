"""Fast audit of a saved constrained solve and its independent physical replay."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.plate_optimize import constraint_vector

ROOT=Path(__file__).resolve().parents[2]

def check(folder):
    folder=Path(folder)
    load=lambda name:json.loads((folder/name).read_text())
    termination=load('termination.json');manifest=load('manifest.json')
    selected=load('selected_config.json');replay=read_result(folder/'replay.json.gz')
    digest=hashlib.sha256(b''.join(p.relative_to(ROOT).as_posix().encode()+p.read_bytes()
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')))).hexdigest()
    assert termination['success'] and termination['status']==0, 'No successful constrained termination'
    assert manifest['model_sha256']==digest, 'Saved solve belongs to different model code'
    names,values=constraint_vector(replay)
    assert replay['feasible'] and np.all(np.asarray(values)>=-1e-7), dict(zip(names,values))
    assert replay['audits']['forward_integrations']==1
    assert replay['inputs']['design']['rtol']<selected['design']['rtol']
    assert replay['inputs']['design']['max_step_s']<selected['design']['max_step_s']
    # The replay may change only numerical resolution, not hardware or controls.
    for section in selected:
        actual=replay['inputs'][section]
        for key,value in selected[section].items():
            if section=='design' and key in ('rtol','max_step_s'):continue
            assert actual[key]==value, (section,key)
    difference=abs(replay['diagnostic_payoff_days']-termination['days'])
    assert difference<manifest['options']['ftol']
    return dict(status='passed',kind='saved successful constrained solve plus tighter replay',
        folder=str(folder),cycles=termination['cycles'],iterations=termination['nit'],
        model_sha256=digest,operating_payoff_days=replay['diagnostic_payoff_days'],
        replay_change_days=difference,failed_constraints=[],bound_hits=termination['bound_hits'],
        scope='Numerical evidence for this local model; not global optimality or hardware qualification')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);a=p.parse_args()
    print(json.dumps(check(a.folder),indent=2))
