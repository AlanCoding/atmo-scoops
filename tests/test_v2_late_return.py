"""Independent orbital identities and acceptance checks for late encounters."""
import json
from pathlib import Path

import numpy as np
import pytest

from atmo_scoops.orbit import Orbit
from investigations.v2_reel_capture.model import MU, R_EARTH, kepler_state
from investigations.v2_reel_capture.late_return import perigee_radius


def test_perigee_invariant_at_different_phases():
    orbit = Orbit(200., 1300.)
    for t in [-2000., 0., 1500., 3000.]:
        assert perigee_radius(kepler_state(orbit, t)) == pytest.approx(
            R_EARTH + 200000., abs=1e-7)


def results():
    return json.loads((Path(__file__).resolve().parents[1] /
        'investigations/v2_reel_capture/late_return_results.json').read_text())


def test_apogee_minimum_matches_vis_viva_not_just_optimizer_status():
    r = results()
    case = next(c for c in r['cases'] if c['encounter_min'] > 45 and
                c['length_cap_km'] is None)
    collector = np.array(case['collector_encounter_state'])
    ra = np.linalg.norm(collector[:2]); rp = R_EARTH + 200000.
    expected = np.sqrt(2 * MU * rp / (ra * (ra + rp))) - np.linalg.norm(collector[2:])
    assert case['capture_speed_m_s'] == pytest.approx(expected, abs=1e-5)
    assert abs(case['encounter_radial_delta_v_m_s']) < .001
    assert r['collector_tight_position_shift_m'] < .1


def test_only_accepted_targets_meet_altitude_and_return_constraints():
    r = results()
    good = [c for c in r['cases'] if c['feasible']]
    assert len(good) >= 5
    for c in good:
        assert c['mother_perigee_km'] >= 200 - 1e-5
        assert c['checks']['forward_position_error_m'] < .001
        assert c['checks']['energy_relative_error'] < 1e-10
        assert c['checks']['angular_momentum_relative_error'] < 1e-10
        if c['length_cap_km'] is not None:
            assert c['departure']['length_km'] <= c['length_cap_km'] + 1e-5
    assert not r['assumptions']['connected_cycle_solved']
    # Rest at a distance is not an equilibrium: differential gravity remains.
    assert r['lasso']['relative_speed_m_s'] == 0
    assert r['lasso']['separation_km'] > 40
    assert r['lasso']['initial_relative_gravity_m_s2'] > .08
