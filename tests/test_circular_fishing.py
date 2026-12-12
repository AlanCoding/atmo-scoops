"""Conic, force-work and phase checks for the separate circular fishing screen."""
import numpy as np
import pytest

from atmo_scoops.orbit import MU,R_EARTH
from investigations.circular_fishing.model import solve,sortie,elements,kick_at_perigee,apsis_state,finite_sortie
from investigations.v2_reel_capture.loads import payout


def test_direct_release_zero_drag_resonance_has_analytic_radius():
    rp=R_EARTH+84e3
    for n in [4,5]:
        expected=rp/(2*((n-1)/n)**(2/3)-1)
        c=solve(n,rp,0.)
        assert c['mother_radius_m']==pytest.approx(expected,abs=1e-5)
        assert abs(c['phase_error_rad'])<1e-10
        assert c['reach_m']<1e-5


def test_lift_rotation_does_not_create_extra_kinetic_energy():
    radius=R_EARTH+84e3;state=np.array([radius,0.,0.,8500.])
    for ld in [-1,0,1]:
        after=kick_at_perigee(state,3.,ld)
        assert np.linalg.norm(after[2:])==pytest.approx(8497.,abs=1e-10)
        assert after[2]*ld<=0


def test_phase_closure_is_position_alignment_not_tip_velocity_match():
    c=solve(5,R_EARTH+83.906e3,2.865,1.)
    collector=np.array(c['collector_state']);mother=np.array(c['mother_state'])
    assert abs(np.cross(np.r_[collector[:2],0],np.r_[mother[:2],0])[2])<10
    assert abs(c['phase_error_rad'])<1e-10
    assert abs(c['radial_tip_velocity_mismatch_m_s'])>400
    assert c['reach_m']>60e3


def test_unit_lift_does_not_remove_four_pass_phase_miss_at_five_pass_altitude():
    rp=R_EARTH+84e3;base=solve(5,rp,2.865)
    low=sortie(base['mother_radius_m'],4,rp,2.865,0.)
    lift=sortie(base['mother_radius_m'],4,rp,2.865,1.)
    assert np.rad2deg(lift['phase_error_rad'])>70
    assert abs(lift['phase_error_rad']-low['phase_error_rad'])<.01


def test_finite_zero_force_returns_to_release_after_each_period():
    rp=R_EARTH+84e3;rm=R_EARTH+2500e3
    z=finite_sortie(rm,1,rp,np.array([-100.,100.]),np.zeros(2),1.)
    initial=np.array([rm,0.,0.,np.sqrt(MU*(2/rm-2/(rm+rp)))])
    assert np.linalg.norm(np.array(z['collector_state'])[:2]-initial[:2])<.01
    assert z['elapsed_s']==pytest.approx(2*np.pi*np.sqrt(((rp+rm)/2)**3/MU),abs=1e-4)


def test_unequal_mass_capture_conserves_total_angular_momentum_and_work():
    c=solve(5,R_EARTH+84e3,2.865)
    z=payout(c['collector_state'],c['mother_state'],2.4e6,.05,mother_mass=9.6e6)
    assert z['payout_stopped']
    assert z['mother_g']==pytest.approx(.0125)
    assert z['energy_plus_work_error_J']<100
    assert z['angular_momentum_relative_error']<1e-10
    assert z['work_length_error_J']<100


def test_collector_allocation_closes_without_removing_hull():
    import json
    from investigations.circular_fishing.mass_split import allocate,HERE
    result=allocate(json.loads((HERE/'allocation_basis.json').read_text()))
    assert result['propulsion_kg']+result['collection_kg']==pytest.approx(result['source_dry_kg'],abs=1e-6)
    hull=next(r for r in result['allocation'] if r['component']=='hull')
    assert hull['collection_kg']==hull['total_kg']
    assert result['extra_product_machinery_screen_kg']>0


def test_spool_launch_reaches_perigee_with_force_work_and_resolution_closure():
    from investigations.circular_fishing.launch import launch
    radius=R_EARTH+2434.9525649401153e3
    rp=R_EARTH+83.90604162805062e3
    coarse=launch(radius,-100000.,rp,.1,max_step=10.)
    fine=launch(radius,-100000.,rp,.1,max_step=2.)
    assert coarse['target_reached'] and fine['target_reached']
    assert fine['release_perigee_km']==pytest.approx((rp-R_EARTH)/1000,abs=1e-6)
    assert fine['max_line_km']<600 and fine['min_line_km']>5
    assert fine['energy_work_error_J_kg']<1e-3
    assert fine['angular_impulse_error_m2_s']<.1
    assert np.linalg.norm(np.array(coarse['release_state'])[:2]-np.array(fine['release_state'])[:2])<.01


def test_upper_staging_not_reported_as_success_on_line_limit():
    from investigations.circular_fishing.launch import launch
    result=launch(R_EARTH+2434.9525649401153e3,100000.,R_EARTH+83.90604162805062e3,.05)
    assert not result['target_reached']
    assert result['stop']=='600 km line limit'
