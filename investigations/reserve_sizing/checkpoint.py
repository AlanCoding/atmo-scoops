"""Audit the saved derived-size point and its tighter independent replay."""
import hashlib,json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.plate_optimize import constraint_vector
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'results/transient/reserve_sizing'

def model_hash():
    return hashlib.sha256(b''.join(p.relative_to(ROOT).as_posix().encode()+p.read_bytes() for p in sorted((ROOT/'atmo_scoops').rglob('*.py')))).hexdigest()

def check():
    manifest=json.loads((FOLDER/'manifest.json').read_text())
    assert manifest['model_sha256']==model_hash(), 'Checkpoint belongs to different physical code'
    result=read_result(FOLDER/'selected_replay.json.gz')
    selected=json.loads((FOLDER/'restored1/config.json').read_text())
    names,values=constraint_vector(result)
    assert result['feasible'] and min(values)>=-1e-7, dict(zip(names,values))
    assert result['audits']['forward_integrations']==1
    for section in selected:
        for key,value in selected[section].items():
            if section=='design' and key in ('rtol','max_step_s'):continue
            assert result['inputs'][section][key]==value,(section,key)
    assert result['inputs']['design']['rtol']<selected['design']['rtol']
    assert result['inputs']['design']['max_step_s']<selected['design']['max_step_s']
    old=json.loads((FOLDER/'restored1/summary.json').read_text())
    change=result['operating_payoff_days']-old['days']
    assert abs(change)<.001,'Resolution shift exceeds predeclared 0.001-day check'
    h=result['history'];t=np.array(result['time_s']);d=result['inputs']['design'];burn=np.abs(t)<d['burn_s']/2
    feed=min(np.asarray(h['feed_capacity_kg_s'])[burn])/(result['hardware']['propellant_reference_kg']/d['burn_s'])
    assert feed>1
    assert d['gas_reserve_kg']<result['hardware']['propellant_reference_kg'],'Must demonstrate refill during thrust'
    return dict(status='passed',sizing_kind='internally derived feasible partition; not a global optimum',depth_m=d['reserve_depth_m'],
        payoff_days=result['operating_payoff_days'],replay_change_days=change,minimum_feed_ratio=float(feed),failed_constraints=[])

if __name__=='__main__':print(json.dumps(check(),indent=2))
