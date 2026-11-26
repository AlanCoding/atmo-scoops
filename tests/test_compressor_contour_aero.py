import json
from pathlib import Path
import pytest
from investigations.compressor_map.contour_aero import minimum_speed


def test_capacity_inversion_and_zero_head_limit():
    # Choose density factor p/(RT)=1 and no pressure-floor ambiguity.
    p=1000.03;R=1.;T=1000.;S=10.;w=100.;H=1000.
    speed=.8;q=S*(speed-(w/H)**2/speed**3)
    assert minimum_speed(q,p,T,R,S,w,H)==pytest.approx(speed)
    assert minimum_speed(5.,p,T,R,S,0.,H)==pytest.approx(.5)
    with pytest.raises(ValueError):minimum_speed(50.,p,T,R,S,w,H)


def test_geometry_credit_does_not_silently_grant_aerodynamic_credit():
    from investigations.model_evidence.archive import historical_check
    check=historical_check('investigations/compressor_map/contour_aero',manifest_path='investigations/compressor_map/contour_aero_evidence.json')
    assert check['completed'] and not check['qualified']
    r=json.loads(Path('investigations/compressor_map/contour_aero_results.json').read_text())
    assert not r['qualified'] and r['payoff_days'] is None
    for b in r['banks']:
        assert .99<b['necessary_speed_fraction_in_existing_map']<=1
    for b in r['banks'][:3]:
        assert b['cases']['contour']['min_rotor_Re']<b['cases']['constant']['min_rotor_Re']
        assert b['cases']['contour']['attached_face_loss_J_kg']>b['cases']['constant']['attached_face_loss_J_kg']
    last=r['banks'][3]
    assert last['saved_shaft_J_kg']==0 and last['cases']['contour']['loss_power_MW']>2
