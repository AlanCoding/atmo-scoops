import json,hashlib
from pathlib import Path
import numpy as np
import pytest
from investigations.tether_hardware.static_taper import configuration
from atmo_scoops.orbit import MU


def test_short_tether_limit_and_counterweight_balance():
    rm=8e6;L=100.;m=1e6;s=8.1e5
    r=configuration(rm,rm-L,rm+L,m,specific_allowable_J_kg=s)
    w2=MU/rm**3
    assert r['lower_tip_tension_N']==pytest.approx(3*w2*m*L,rel=2e-5)
    assert r['lower_mass_kg']==pytest.approx(3*w2*m*L**2/s,rel=2e-5)
    assert r['counterweight_kg']==pytest.approx(m,rel=3e-5)
    assert abs(r['whole_configuration_force_residual_N'])<1e-7


def test_specific_strength_sets_mass_density_only_sets_solid_diameter():
    a=configuration(8e6,7.7e6,8.6e6,12e6,density_kg_m3=1400.)
    b=configuration(8e6,7.7e6,8.6e6,12e6,density_kg_m3=2800.)
    c=configuration(8e6,7.7e6,8.6e6,24e6,density_kg_m3=1400.)
    assert a['added_support_mass_kg']==b['added_support_mass_kg']
    assert b['anchor_solid_equivalent_diameter_m']==pytest.approx(a['anchor_solid_equivalent_diameter_m']/np.sqrt(2))
    assert c['added_support_mass_kg']==pytest.approx(2*a['added_support_mass_kg'])
    assert a['max_static_end_force_residual_N']<1e-5


def test_taper_derivatives_match_distributed_body_force():
    r=configuration(8e6,7.7e6,8.6e6,12e6,samples=8001)
    w=r['angular_rate_s'];s=r['inputs']['specific_allowable_J_kg']
    for side,sign in [('lower',1),('upper',-1)]:
        x=r['radius_'+side+'_m'];T=r['tension_'+side+'_N'];g=abs(MU/x**2-w*w*x)
        derivative=np.gradient(T,x);expected=sign*T/s*g
        # Avoid endpoint one-sided truncation; relative to peak force gradient.
        assert max(abs(derivative[1:-1]-expected[1:-1]))/max(abs(expected))<1e-7


def test_retained_static_geometry_never_claims_a_sortie_or_payoff():
    p=Path('investigations/tether_hardware/results.json');r=json.loads(p.read_text())
    assert not r['qualified'] and not r['primary_model_changed']
    assert hashlib.sha256(Path(r['curves']).read_bytes()).hexdigest()==r['curves_sha256']
    for c in r['cases']:
        assert c['max_static_end_force_residual_N']<.001
        assert c['counterweight_kg']>0 and c['cable_mass_kg']>0
        assert c['added_support_mass_kg']==pytest.approx(c['counterweight_kg']+c['lower_mass_kg']+c['upper_mass_kg'])
        assert 'payoff' not in c


def test_rotating_frame_mechanical_work_is_not_gross_orbital_lifting_work():
    from investigations.tether_hardware.work import phases
    source=json.loads(Path('investigations/tether_orbits/results.json').read_text())
    f=next(a for a in source['cases'] if a['ratio']=='5:4');p=phases(f)
    assert sum(a['energy_change_J'] for a in p['phases'])==pytest.approx(f['net_control_energy_J'])
    assert sum(a['angular_momentum_change_kg_m2_s'] for a in p['phases'])==pytest.approx(f['net_control_angular_momentum_kg_m2_s'])
    assert p['phases'][1]['mechanical_work_J']==pytest.approx(f['relative_release_kinetic_J'],rel=1e-10)
    assert p['net_mechanical_J']==pytest.approx(f['net_mechanical_work_J'])
    for e in p['actuator_electrical_cases']:
        assert e['electrical_work_J']-p['net_mechanical_J']==pytest.approx(e['rejected_heat_J'],abs=.002)
