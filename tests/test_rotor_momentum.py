import math
import numpy as np
import pytest
from investigations.attitude_flux.rotors import bank_momentum,free_body_spin,velocity_heading_rate


def test_opposite_modules_cancel_momentum_without_erasing_energy():
    omega=100.;J=2.;n=10
    a=bank_momentum(dict(modules=n,shaft_rpm=omega*60/(2*math.pi),spin_energy_J=n*.5*J*omega**2))
    assert a['angular_momentum_Nms']==pytest.approx(n*J*omega)
    assert a['paired_residual_Nms']==0
    b=bank_momentum(dict(modules=9,shaft_rpm=omega*60/(2*math.pi),spin_energy_J=9*.5*J*omega**2))
    assert b['paired_residual_Nms']==pytest.approx(J*omega)


def test_motor_reaction_matches_independent_inertial_frame_energy():
    body_I=100.;rotor_I=np.array([3.,4.]);relative_speed=np.array([100.,-30.])
    H=rotor_I*relative_speed;E=.5*rotor_I*relative_speed**2
    r=free_body_spin(H,E,body_I+sum(rotor_I));omega=r['body_rate_rad_s']
    actual_H=body_I*omega+sum(rotor_I*(relative_speed+omega))
    actual_E=.5*body_I*omega**2+sum(.5*rotor_I*(relative_speed+omega)**2)
    assert actual_H==pytest.approx(0,abs=1e-12)
    assert r['total_angular_momentum_Nms']==pytest.approx(0,abs=1e-12)
    assert r['total_inertial_energy_J']==pytest.approx(actual_E)
    assert actual_E < sum(E)  # Rotor/body cross terms cannot be dropped.


def test_circular_velocity_heading_rotates_at_orbital_rate():
    mu=4e14;r=7e6;v=math.sqrt(mu/r)
    for air_omega in (0.,7e-5):
        assert velocity_heading_rate(r,0.,v,mu,air_omega)==pytest.approx(v/r)
