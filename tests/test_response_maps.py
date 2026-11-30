import numpy as np
import pytest
from investigations.model_evidence.fixtures import read_regression as read_result
from investigations.map_validation.components import metrics,MASS_GROUPS
from investigations.map_validation.map import predict


def test_component_groups_reconcile_mass_without_shared_pool_double_count():
    r=read_result('results/transient/coupled_sizing/pressure1025/replay.json.gz');out=metrics(r)
    assert sum(out[k+'_mass_kg'] for k in MASS_GROUPS)==pytest.approx(r['dry_kg'])
    assert out['bank_1_base_electric_MWh']>0
    assert out['reserve_periodic_mass_kg']==pytest.approx(sum(r['closure']['gas_reserve_species_kg']))
    r['hardware']['masses_kg']['unassigned_new_component']=1
    with pytest.raises(ValueError):metrics(r)


def test_additive_map_refuses_extrapolation_and_stale_equations():
    m=dict(model_sha256='test',x0=[0.,0.],sampled_bounding_box=[[-1,1],[-2,2]],y0=[0,3],jacobian=[[2,1],[0,-1]],outputs=['closure','mass'])
    p=predict(m,[.5,1],equation_hash='test');assert p['values']=={'closure':2,'mass':2}
    assert p['certifies_feasibility'] is False
    with pytest.raises(ValueError):predict(m,[1.1,1],equation_hash='test')
    with pytest.raises(ValueError):predict(m,[0,0],equation_hash='changed')


def test_missing_trajectory_is_recomputed_instead_of_claiming_cache_hit(tmp_path,monkeypatch):
    import hashlib,json
    from investigations.coupled_sizing import evaluate as module
    cfg={'design':{'example':1}};key=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
    (tmp_path/f'eval_{key}.json').write_text(json.dumps(dict(model_sha256='same',seconds=1,key=key)))
    calls=[]
    monkeypatch.setattr(module,'candidate',lambda *a:(cfg,{}))
    monkeypatch.setattr(module,'model_hash',lambda:'same')
    monkeypatch.setattr(module,'simulate',lambda *a,**kw:calls.append(1))
    monkeypatch.setattr(module,'summarize',lambda r,c,s,x,k,sec:dict(model_sha256='same',seconds=sec,key=k))
    monkeypatch.setattr(module,'write_trajectory',lambda p,r:p.with_suffix('.json.gz').write_bytes(b'test'))
    a=module.evaluate({}, {}, [1,2,3,4],tmp_path)
    assert calls==[1] and not a.get('cache_hit',False)
    b=module.evaluate({}, {}, [1,2,3,4],tmp_path)
    assert calls==[1] and b['cache_hit']


def test_fresh_map_checkpoint_and_failed_reuse_are_not_conflated():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/map_validation/pressure1025')
    assert r['numerical_solver_success'] and r['capture_fraction']>.999
    failed=json.loads(Path('results/transient/map_validation/reused/termination.json').read_text())
    assert not failed['success']
    assert 'budget' in failed['error']


def test_measured_closure_error_requires_fresh_derivatives():
    import json
    from pathlib import Path
    from investigations.map_validation.map import calibration_status
    m=json.loads(Path('results/transient/map_validation/component_maps.json').read_text())
    report=calibration_status(m)
    assert report['refresh_local_derivatives']
    assert report['observed_error']['reserve_periodic_mass_kg']>.8
    assert not report['certifies_feasibility']
