import numpy as np
import pytest
from atmo_scoops.orbit import Orbit,R_EARTH
from investigations.orbit_audit.lighting import state
from investigations.apogee_departure.model import shape,gradient,integrate,power_acceleration,ideal_apogee_delta_v,linear_perigee_gain

def test_perigee_gradient_matches_independent_impulse_difference():
    o=Orbit(85,2000);r,v=state(o,np.array(.7*o.period));r=r[:2];v=v[:2];g=gradient(r,v)
    for i in range(2):
        delta=np.zeros(2);delta[i]=.001
        numeric=(shape(r,v+delta)['perigee']-shape(r,v-delta)['perigee'])/.002
        assert numeric==pytest.approx(g[i],rel=2e-7)

def test_zero_thrust_kepler_and_work_torque_conservation():
    o=Orbit(85,2000);zero=integrate(o,0);a=integrate(o,.01)
    assert zero['first_perigee_altitude_km']==pytest.approx(85,abs=1e-7)
    assert zero['time_to_perigee_s']==pytest.approx(o.period/2,abs=1e-5)
    assert abs(a['work_residual_J_kg'])<1e-4 and abs(a['torque_residual_m2_s'])<.001
    assert 140<a['first_perigee_altitude_km']<160

def test_specific_power_limit_and_small_perturbation_limit():
    o=Orbit(85,2000);a=power_acceleration(1800,.6,.01)
    assert a==pytest.approx(1.2/(1800*9.80665*.01))
    tiny=1e-5;r=integrate(o,tiny,600)
    gain=(r['first_perigee_altitude_km']-85)*1000
    assert gain==pytest.approx(linear_perigee_gain(o,tiny,600),rel=2e-4)
    assert 40<ideal_apogee_delta_v(o,250)<50
    assert 450<ideal_apogee_delta_v(o,2000)<470
