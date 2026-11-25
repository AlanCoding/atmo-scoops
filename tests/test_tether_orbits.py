import numpy as np
import pytest
from atmo_scoops.orbit import MU,R_EARTH
from investigations.tether_orbits.families import solve,descent,ellipse

def test_zero_drag_resonance_matches_analytic_period_relation():
 for n in range(3,11):
  r=solve(n,batch_kg=0,extra_impulse_Ns=0)
  rp=R_EARTH+85e3;ra=R_EARTH+r['release_altitude_km']*1000;x=rp/ra
  assert x*(1+x)**2/4==pytest.approx(((n-1)/n)**2,rel=1e-11)
  assert abs(r['release_delta_v_m_s'])<1e-8
  assert abs(r['phase_error_rad'])<1e-9
  assert abs(r['capture_speed_error_m_s'])<1e-9

def test_capture_momentum_epoch_and_finite_recoil_are_not_free():
 r=solve(5,dry_kg=10e6,mother_mass_kg=5e6)
 assert abs(r['phase_error_rad'])<1e-9
 assert all(abs(s['momentum_residual_Ns'])<1e-4 for s in r['trajectory']['passes'])
 assert all(s['kinetic_loss_J']>0 for s in r['trajectory']['passes'])
 assert r['release_delta_v_m_s']<0
 assert r['mother_uncompensated_delta_v_m_s']>0
 assert r['retrieval_energy_J']>r['relative_release_kinetic_J']
 assert r['retrieval_angular_momentum_kg_m2_s']>0
 assert abs(r['energy_balance_J'])<1e-10*r['net_control_energy_J']
 assert abs(r['angular_balance_kg_m2_s'])<1e-10*r['net_control_angular_momentum_kg_m2_s']
 assert r['net_control_energy_J']<r['retrieval_energy_J']
 assert r['orbital_control_work_J']+r['net_mechanical_work_J']==pytest.approx(r['net_control_energy_J'])
 assert r['trajectory']['final_mass_kg']==10e6+5*7000
 r2=solve(5,dry_kg=10e6,mother_mass_kg=10e6)
 assert r2['mother_uncompensated_delta_v_m_s']==pytest.approx(r['mother_uncompensated_delta_v_m_s']/2)
 assert r2['retrieval_energy_J']==pytest.approx(r['retrieval_energy_J'])

def test_impulse_limit_family_rejects_circularized_orbit():
 with pytest.raises(ValueError,match='Perigee becomes apogee'):
  descent(R_EARTH+85e3,R_EARTH+400e3,10,1e5,0,1e4,1e7)


def test_finite_mother_epoch_velocity_and_large_mass_limit():
 from investigations.tether_orbits.families import solve_recoiling
 r=solve_recoiling(5,dry_kg=10e6,mother_mass_kg=10e6)
 assert r['release_below_mother']
 assert abs(r['epoch_error_s'])<1e-5
 assert abs(r['capture_speed_error_m_s'])<1e-5
 assert r['mother_other_apsis_km']>r['mother_release_altitude_km']
 assert r['mother_recoil_delta_v_m_s']>0
 assert r['postcapture_combined_CM_altitude_km']<r['mother_release_altitude_km']
 a=solve(5,dry_kg=10e6,mother_mass_kg=1e14)
 b=solve_recoiling(5,dry_kg=10e6,mother_mass_kg=1e14)
 assert b['release_altitude_km']==pytest.approx(a['release_altitude_km'],abs=.001)
 assert b['mother_release_altitude_km']==pytest.approx(a['mother_altitude_km'],abs=.001)


def test_capture_miss_uses_frozen_design_without_hidden_retargeting():
 from investigations.tether_orbits.families import solve_recoiling,capture_miss
 r=solve_recoiling(5,dry_kg=10e6,mother_mass_kg=10e6)
 nominal=capture_miss(r);changed=capture_miss(r,batch_multiplier=1.01)
 assert nominal['position_miss_m']<.01
 assert nominal['velocity_miss_m_s']<1e-5
 assert changed['position_miss_m']>1000
 assert capture_miss(r,timing_error_s=1)['position_miss_m']>5000
