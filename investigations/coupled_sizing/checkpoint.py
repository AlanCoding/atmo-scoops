"""Acceptance gate for a new pressure family, independent of solver rhetoric."""
import argparse,json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.plate_optimize import constraint_vector
from investigations.coupled_sizing.evaluate import model_hash

def check(folder):
    p=Path(folder);load=lambda name:json.loads((p/name).read_text())
    done=load('termination.json');selected=load('selected_summary.json')
    assert done['success'] and done['solver_success'] and done['status']==0
    assert done['model_sha256']==model_hash(), 'Different physical model'
    r=read_result(p/'replay.json.gz')
    if '_regression_fixture' in r:raise ValueError('A compact historical fixture cannot certify a fresh cycle')
    names,v=constraint_vector(r)
    assert r['feasible'] and min(v)>=-1e-7,dict(zip(names,v))
    assert r['audits']['forward_integrations']==1
    for sec in selected['inputs']:
        for k,value in selected['inputs'][sec].items():
            if sec=='design' and k in ('rtol','max_step_s'):continue
            assert r['inputs'][sec][k]==value,(sec,k)
    assert r['inputs']['design']['rtol']<selected['inputs']['design']['rtol']
    delta=r['operating_payoff_days']-selected['days']
    assert abs(delta)<.001,'Replay exceeds predeclared 0.001-day difference'
    h=r['history'];t=np.array(r['time_s']);d=r['inputs']['design'];burn=np.abs(t)<d['burn_s']/2
    feed=np.asarray(h['feed_capacity_kg_s'])[burn].min()/(r['hardware']['propellant_reference_kg']/d['burn_s'])
    assert feed>1
    return dict(status='passed',payoff_days=r['operating_payoff_days'],replay_difference_days=delta,min_feed_ratio=float(feed),
         capture_fraction=1-r['closure']['missed_capture_kg']/float(sum(r['ledger'][f'in_{s}'][-1] for s in ('N2','O2','Ar'))+r['closure']['missed_capture_kg']),
         numerical_solver_success=True,engineering_optimum=False,bound_hits=done['bound_hits'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);a=p.parse_args();print(json.dumps(check(a.folder),indent=2))
