import numpy as np
import pytest
from investigations.model_evidence.fixtures import read_regression as read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.plate_scale.run import SOURCE,definition,candidate

def test_thickness_and_gap_scale_preserve_material_and_porosity():
    source=read_result(SOURCE);base=compile_hardware(*read_config(source['inputs']))
    for scale in (2,4):
        f=definition(source,scale);h=compile_hardware(*read_config(f['base_config']))
        for old,new in zip(base['geometry'],h['geometry']):
            assert new['mass_kg']==pytest.approx(old['mass_kg'])
            assert new['porosity']==pytest.approx(old['porosity'])
            assert new['wetted_m2']==pytest.approx(old['wetted_m2']/scale)
            assert new['gap_m']==pytest.approx(old['gap_m']*scale)

def test_larger_racks_pay_for_mechanism_space_and_receiver_loss():
    source=read_result(SOURCE);f=definition(source,4)
    base,_=candidate(source,f,[1,1,0,0]);large,_=candidate(source,f,[1,16,0,0])
    a=compile_hardware(*read_config(base));b=compile_hardware(*read_config(large))
    assert large['design']['stage_hatch_buffer_m']>base['design']['stage_hatch_buffer_m']
    assert b['geometry'][4]['gas_m3']<a['geometry'][4]['gas_m3']
    ma=np.array([x['mass_kg'] for x in a['geometry']]);mb=np.array([x['mass_kg'] for x in b['geometry']])
    assert mb==pytest.approx(ma*16)
    assert mb/mb.sum()==pytest.approx(ma/ma.sum())
def test_both_scaled_geometries_have_verified_historical_replays():
    from investigations.model_evidence.archive import historical_check
    for scale in (2,4):
        r=historical_check(f'results/transient/plate_scale/{scale}/optimization',manifest_path=f'investigations/plate_scale/checkpoint_{scale}_manifest.json')
        assert r['status']=='passed' and r['numerical_solver_success']
        assert abs(r['replay_difference_days'])<.001
        assert r['capture_fraction']>.999 and r['min_feed_ratio']>1
        assert not r['current_equation_replay']
