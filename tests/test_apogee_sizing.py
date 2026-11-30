import numpy as np
import pytest
from investigations.model_evidence.fixtures import read_regression as read_result
from investigations.apogee_sizing.worksheet import resize,availability
from investigations.apogee_sizing.family import definition,candidate,SOURCE

def test_apogee_origin_reproduces_exact_ordinary_input():
    s=read_result(SOURCE);r=read_result('results/transient/coupled_sizing/pressure1025/selected.json.gz')
    cfg,_=candidate(s,definition(s),[0,1,0,0]);assert cfg==r['inputs']

def test_longer_coast_reduces_rated_processing_without_free_energy():
    s=read_result(SOURCE);base=s['inputs']['design'];cfg,r=resize(s,2100)
    d=cfg['design'];ratio=r['coast_duration_ratio']
    assert ratio>1 and d['plant_stop_s']>base['plant_stop_s']
    assert d['plant_flow_kg_s']*(d['plant_stop_s']-d['plant_start_s'])==pytest.approx(base['plant_flow_kg_s']*(base['plant_stop_s']-base['plant_start_s']))
    actual=d['solar_area_m2']*availability(cfg,d['solar_area_m2'])
    previous=base['solar_area_m2']*availability(s['inputs'],base['solar_area_m2'])
    assert actual/previous==pytest.approx(r['energy_factor'],rel=1e-9)
    assert d['solar_area_m2']<base['solar_area_m2']
    assert d['battery_MWh']>=base['battery_MWh']  # higher-speed reboost still paid

def test_folded_array_geometry_is_not_full_time_sunlight():
    s=read_result(SOURCE);d=s['inputs']['design'];a=availability(s['inputs'],d['solar_area_m2']);b=availability(s['inputs'],4*d['solar_area_m2'])
    assert 0<b<a
    assert b==pytest.approx(availability(s['inputs'],4*d['solar_area_m2'],samples=48001),rel=.002)


def test_apogee_checkpoint_retains_original_constraints_and_tighter_replay():
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/apogee_sizing/optimization')
    assert r['status']=='passed'
    assert r['payoff_days']==pytest.approx(276.876195,abs=.00001)
    assert r['bound_hits']==['apogee_delta_100km']
