import numpy as np
import pytest
from investigations.model_evidence.fixtures import read_regression as read_result
from investigations.reserve_sizing.reduced import predict,SOURCE

@pytest.fixture(scope='module')
def source():return read_result(SOURCE)

def test_equalization_reconstructs_reference_preload(source):
    import json
    from investigations.model_evidence.command import run
    r=json.loads(run('investigations.reserve_sizing.identity',capture=True,regression_fixtures=True).stdout)
    assert r['initial_kg']==pytest.approx(r['source_initial_kg'],rel=3e-4)
    assert abs(r['predicted_catch_s']-r['source_catch_s'])<.1
    assert source['inputs']['design']['reserve_depth_m']==125.

def test_reserve_volume_trade_and_feed_failure_are_explicit(source):
    small=predict(source,100.);large=predict(source,110.)
    assert small['min_feed_ratio']<1<large['min_feed_ratio']
    assert small['initial_kg']<large['initial_kg']
    assert small['reserve_volume_m3']<large['reserve_volume_m3']
    assert small['receiver_volume_m3']>large['receiver_volume_m3']
    assert small['reserve_volume_m3']+small['receiver_volume_m3']==pytest.approx(large['reserve_volume_m3']+large['receiver_volume_m3'],rel=1e-10)

def test_saved_derived_point_passes_independent_tighter_replay():
    from investigations.model_evidence.archive import historical_check
    report=historical_check('results/transient/reserve_sizing')
    assert report['status']=='passed' and report['minimum_feed_ratio']>1
