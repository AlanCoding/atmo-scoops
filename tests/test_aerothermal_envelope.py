import numpy as np
import pytest
from investigations.aerothermal_envelope.model import surface,grazing_free_molecular
from atmo_scoops.transient.drag import flat_plate_laminar

def sample(**kwargs):
    t=np.linspace(-30,30,101);rho=1e-4*np.exp(-(t/20)**2)
    return surface(t,rho,np.full_like(t,1000.),np.full_like(t,250.),30.,300.,**kwargs)

def test_laminar_limit_exactly_matches_existing_shear():
    t=np.linspace(-30,30,101);rho=1e-4*np.exp(-(t/20)**2)
    a=sample();b=flat_plate_laminar(t,rho,np.full_like(t,1000.),np.full_like(t,250.),30.,300.)
    assert a['impulse_Ns']==pytest.approx(b['impulse_Ns'],rel=1e-12)

def test_transition_and_heat_ledgers_not_duplicate_drag_work():
    a=sample(transition=0);b=sample(transition=1);c=sample(transition=.5)
    assert min(a['impulse_Ns'],b['impulse_Ns'])<c['impulse_Ns']<max(a['impulse_Ns'],b['impulse_Ns'])
    assert a['wall_heat_J']!=pytest.approx(a['mechanical_work_J'])
    assert np.trapezoid(a['wall_heat_W'],a['time_s'])==pytest.approx(a['wall_heat_J'])

def test_roughness_diagnostic_not_invented_coefficient():
    a=sample(roughness_m=.001);b=sample(roughness_m=.002)
    assert b['peak_kplus']==pytest.approx(2*a['peak_kplus'])
    assert a['impulse_Ns']==b['impulse_Ns']
    assert not a['qualified']

def test_collisionless_accommodation_limit():
    assert grazing_free_molecular(1e-6,8000.,200.,30.,300.,0)==0
    assert grazing_free_molecular(1e-6,8000.,200.,30.,300.,.5)==pytest.approx(.5*grazing_free_molecular(1e-6,8000.,200.,30.,300.,1))
