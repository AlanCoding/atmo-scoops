"""Independent geometry, orbit and encounter checks for the isolated study."""
import json
from pathlib import Path

import numpy as np
import pytest

from investigations.v2_reel_capture.model import (
    ReleaseStudy, kepler_state, propagate_mother, minimum_altitude, R_EARTH)
from atmo_scoops.orbit import Orbit


def test_unforced_orbit_matches_kepler_and_resolves_perigee_between_samples():
    orbit=Orbit(83.906041628,1314.325881)
    sol=propagate_mother(kepler_state(orbit,-300),-300,900,tight=True)
    assert np.linalg.norm(sol.y[:2,-1]-kepler_state(orbit,900)[:2])<1e-4
    altitude,time=minimum_altitude(sol,-300,900)
    assert altitude==pytest.approx(orbit.perigee_km,abs=1e-6)
    assert time==pytest.approx(0,abs=1e-5)


@pytest.fixture(scope='module')
def study():
    return ReleaseStudy()


def test_reel_and_rotation_are_separate_velocity_components(study):
    length=300000.;angle=15.;spin=-.00012;ldot=-490.
    y=study.initial(length,angle,spin,ldot)
    dr=y[:2]-study.base[:2];dv=y[2:]-study.base[2:]
    assert np.linalg.norm(dr)==pytest.approx(length)
    assert dr@dv/np.linalg.norm(dr)==pytest.approx(ldot)
    assert (dr[0]*dv[1]-dr[1]*dv[0])/(dr@dr)==pytest.approx(spin)


def test_real_shooting_hits_a_closest_pass_not_just_a_position(study):
    r=study.shoot(300000,15,900)
    study.verify(r)
    assert r['reel_in_m_s']>400 and r['spin_deg_min']<0
    assert r['checks']['tight_mother_min_altitude_km']>200
    assert abs(r['checks']['closest_time_s']-900)<.01
    assert abs(r['checks']['closest_distance_m']-1000)<.1
    dv=np.array(r['mother_encounter_state'])[2:]-np.array(r['collector_encounter_state'])[2:]
    dr=np.array(r['mother_encounter_state'])[:2]-np.array(r['collector_encounter_state'])[:2]
    assert abs(dr@dv)/(np.linalg.norm(dr)*np.linalg.norm(dv))<1e-7
    assert r['checks']['mother_energy_fraction_error']<1e-10
    assert r['checks']['mother_angular_momentum_fraction_error']<1e-10


def test_report_keeps_failed_length_and_prograde_alternatives_distinct():
    path=Path(__file__).resolve().parents[1]/'investigations/v2_reel_capture/results.json'
    r=json.loads(path.read_text())
    assert len(r['fixed_216km_screens'])==2
    assert all(z['best']['mother_min_altitude_km']<200 for z in r['fixed_216km_screens'])
    for z in r['cases']:
        assert z['checks']['tight_mother_min_altitude_km']>=200
        assert (z['spin_deg_min']<0)==z['name'].startswith('counter_')
        assert z['disconnected_s']==z['encounter_s']+300
    assert not r['assumptions']['connected_history_solved']


def test_invalid_encounter_is_not_extrapolated(study):
    with pytest.raises(ValueError):
        study.shoot(300000,15,5000)


@pytest.mark.parametrize('case_index,capture_g', [(1,.03),(3,.02)])
def test_payout_conserves_angular_momentum_and_accounts_for_extracted_work(case_index,capture_g):
    from investigations.v2_reel_capture.loads import payout
    path=Path(__file__).resolve().parents[1]/'investigations/v2_reel_capture/results.json'
    source=json.loads(path.read_text()); case=source['cases'][case_index]
    args=(case['collector_encounter_state'],case['mother_encounter_state'],
          source['provenance']['collector_mass_kg'],capture_g)
    normal=payout(*args)
    tight=payout(*args,max_step=1.,rtol=1e-12)
    assert normal['payout_stopped'] and not normal['altitude_floor_reached']
    assert normal['elapsed_min']==pytest.approx(tight['elapsed_min'],abs=1e-6)
    assert normal['final_separation_km']==pytest.approx(tight['final_separation_km'],abs=1e-5)
    assert normal['angular_momentum_relative_error']<1e-10
    assert normal['energy_plus_work_error_J']<100
    assert normal['work_length_error_J']<100
    # A maximum separation is not a rendezvous: rotation remains.
    assert normal['final_relative_speed_m_s']>(1 if case_index==1 else .1)
