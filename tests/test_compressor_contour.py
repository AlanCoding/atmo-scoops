import json
from pathlib import Path
import numpy as np
import pytest
from atmo_scoops.compressor import Compressor,bank_mass
from investigations.compressor_map.contour import DiluteAir,envelope,geometry


@pytest.fixture(scope='module')
def air():return DiluteAir()


def test_zero_work_and_real_calorics(air):
    p,T,rho=air.path(400.,800.,0.,.75,np.linspace(0,1,5))
    np.testing.assert_allclose(p,400.);np.testing.assert_allclose(T,800.)
    exact=air.air.compress(400.,800.,1800.,.75)
    p,T,rho=air.path(400.,800.,exact['shaft_J_kg'],.75,1.)
    assert p==pytest.approx(1800.,rel=2e-5)
    assert T==pytest.approx(exact['outlet']['T_K'],abs=.01)
    with pytest.raises(ValueError):air.path(400.,1900.,1e7,.75,1.)


def test_envelope_contains_every_saved_time_and_low_head_can_bind(air):
    p=np.array([400.,400.]);T=np.array([800.,800.]);m=np.array([1.,.95])
    r=envelope(air,p,T,[4e5,0.],m,.75,25,[-30.,30.])
    assert r['binding_time_s'][0]==-30 and r['binding_time_s'][-1]==30
    assert r['area_fraction'][-1]==pytest.approx(.95)
    for f,q in zip(r['fractions'],r['actual_max_volume_m3_s']):
        rho=air.path(p,T,[4e5,0.],.75,f)[2]
        assert np.all(m/rho<=q*(1+1e-12))


def test_contour_recovers_constant_geometry_and_preserves_common_shaft(air):
    spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
    inlet=air.air.state(400,800);b=bank_mass(1000.,6e5,1e6,spec,inlet)
    original=geometry(b,[1.]*(b['rows']+1),spec,inlet)
    assert original['total_kg']==pytest.approx(b['total_kg'],rel=1e-12)
    assert original['spin_energy_J']==pytest.approx(b['spin_energy_J'],rel=1e-12)
    changed=geometry(b,np.linspace(1,.5,b['rows']+1),spec,inlet)
    assert changed['total_kg']<original['total_kg']
    assert changed['max_disk_self_stress_Pa']>original['max_disk_self_stress_Pa']
    for row in changed['rows']:
        assert row['modules']==b['modules'] and row['rows']==1
        assert row['shaft_rpm']==pytest.approx(b['shaft_rpm'],rel=1e-12)


def test_report_is_a_geometry_screen_without_payoff_credit():
    from investigations.model_evidence.archive import historical_check
    check=historical_check('investigations/compressor_map',manifest_path='investigations/compressor_map/contour_evidence.json')
    assert check['completed'] and not check['qualified'] and check['payoff_days'] is None
    r=json.loads(Path('investigations/compressor_map/contour_results.json').read_text())
    assert not r['qualified'] and r['payoff_days'] is None
    assert r['banks'][0]['envelope']['area_fraction'][-1]==pytest.approx(.54676,abs=1e-5)
    assert r['banks'][3]['envelope']['area_fraction'][-1]==pytest.approx(1.,abs=1e-7)
    for b in r['banks']:
        assert b['caloric_checks']['max_relative_density_error']<3e-5
        assert b['caloric_checks']['max_T_error_K']<.01
        assert b['caloric_checks']['max_relative_saved_outlet_pressure_error']<3e-5
        assert b['contoured']['total_kg']<=b['contoured']['total_with_original_accessory_kg']<=b['original']['total_kg']
