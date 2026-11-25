import json,math
from pathlib import Path
import numpy as np
import pytest
from investigations.attitude_flux.model import capture_event,error_response


def test_inelastic_particle_capture_conserves_new_cm_angular_momentum():
    M,I,arm,V,theta,omega,dm=1000.,20000.,5.,8000.,.02,.01,.003
    r=np.array([-arm,0.]);v=np.array([V*math.cos(theta),-V*math.sin(theta)])
    center=dm*r/(M+dm);velocity=dm*v/(M+dm)
    cross=lambda a,b:a[0]*b[1]-a[1]*b[0]
    H=I*omega+cross(-center,-M*velocity)+cross(r-center,dm*(v-velocity))
    J=I+M*np.dot(center,center)+dm*np.dot(r-center,r-center)
    out=capture_event(M,I,arm,V,theta,omega,dm)
    assert out['inertia']==pytest.approx(J)
    assert out['omega']*J==pytest.approx(H)
    assert out['omega']>omega
    assert capture_event(M,I,arm,V,-theta,0.,dm)['omega']<0
    assert capture_event(M,I,0.,V,theta,omega,dm)['omega']==omega
    assert capture_event(M,I,arm,V,theta,omega,0.)['omega']==omega
    # Differential event reproduces the inlet flux and captured inertia term.
    predicted=(arm*V*math.sin(theta)-arm**2*omega)/I
    assert (out['omega']-omega)/dm==pytest.approx(predicted,rel=1e-5)


def test_constant_flux_matches_exact_hyperbolic_solution_and_zero_limit():
    T=np.array([0.,50.]);I=1e6;K=np.full(2,400.)
    r=error_response(T,K,I,initial_theta=.01,step=1.)
    assert r['final_angle']==pytest.approx(.01*math.cosh(math.sqrt(400/I)*50),rel=1e-10)
    zero=error_response(T,[0.,0.],I,initial_theta=.01,initial_rate=.001)
    assert zero['final_angle']==pytest.approx(.06)
    cancel=error_response(T,K,I,initial_theta=.01,restoring=400.)
    assert cancel['final_angle']==pytest.approx(.01)


def test_saved_flux_screen_remains_an_incomplete_stability_result():
    r=json.loads(Path('investigations/attitude_flux/results.json').read_text())
    assert not r['qualified'] and len(r['exclusions'])>=5
    assert 60<r['peak_efold_s']<70
    assert 70<r['nominal']['final_angle']<90
    assert abs(r['relative_final_angle_difference'])<1e-5
    assert r['retained_fluid_inertia_upper_fraction']<.01
    assert r['equivalent_gimbal_deflection_deg']<5
