"""Kepler, actuator-work and independent-resolution checks for finite preparation."""
import json
from pathlib import Path
import numpy as np
import pytest
from investigations.v2_reel_capture.model import Orbit,kepler_state,propagate_mother
from investigations.v2_reel_capture.paired_maneuver import Arc,prepare,MASS

HERE=Path(__file__).resolve().parents[1]/'investigations/v2_reel_capture'

def test_analytic_arc_matches_integrated_high_eccentricity_orbit():
    orbit=Orbit(84,10000);y=kepler_state(orbit,-3500);arc=Arc(y)
    integrated=propagate_mother(y,0,9000,tight=True)
    for t in [0.,1700.,3500.,9000.]:
        assert np.linalg.norm(arc.at(t)[:2]-integrated.sol(t)[:2])<.001
    assert arc.perigee_km()==pytest.approx(84,abs=1e-8)


def test_finite_actuator_work_is_force_times_actual_length_change():
    r=json.loads((HERE/'paired_maneuver_results.json').read_text())
    pieces,_,_,_=prepare(r['selected']['inputs']['x'])
    for _,accel,sol in pieces:
        first,last=sol.y[:,0],sol.y[:,-1]
        dl=np.linalg.norm(last[:2]-last[4:6])-np.linalg.norm(first[:2]-first[4:6])
        assert last[8]-first[8]==pytest.approx(MASS/2*accel*dl,abs=10)
    assert pieces[0][1]>0 and pieces[1][1]==0 and pieces[2][1]<0


def test_solved_return_survives_tighter_integration_without_refitting():
    r=json.loads((HERE/'paired_maneuver_results.json').read_text());a,b=r['selected'],r['tight']
    assert r['solve']['success']
    assert b['collector_actual_perigee_km']==pytest.approx(83.906041628,abs=.001)
    assert b['mother_perigee_km']>=219.999
    assert b['encounter_separation_m']==pytest.approx(1000,abs=1)
    assert abs(b['encounter_min']-a['encounter_min'])<1e-4
    assert b['checks']['connected_angular_momentum_relative_error']<1e-10
    assert b['checks']['connected_energy_work_error_J']<10
    assert a['events'][0]['acceleration_each_g']>.1  # Do not silently call this a gentle pusher.
    assert a['events'][2]['end']['length_rate_m_s']<0
    assert r['capture_payout']['payout_stopped']
    assert not r['capture_payout']['altitude_floor_reached']
