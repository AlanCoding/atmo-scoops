import json
from pathlib import Path
import numpy as np
import pytest
from atmo_scoops.orbit import MU
from investigations.apogee_departure.protected import Carrier,orbital,fly


def test_three_dimensional_perigee_gradient():
    r=np.array([7e6,2e6,1e6]);v=np.array([-2000.,6000.,2400.])
    E,H,rp,ra,e=orbital(r,v);g=(-rp*rp*v+np.cross(H,r))/(e*MU)
    for j in range(3):
        dv=np.zeros(3);dv[j]=.001
        numeric=(orbital(r,v+dv)[2]-orbital(r,v-dv)[2])/.002
        assert numeric==pytest.approx(g[j],rel=2e-7)


def test_short_live_arc_conserves_work_torque_and_propellant():
    c=Carrier(max_hours=.05);r=fly(c)
    assert not r['reached_target'] and r['termination']=='time_limit'
    expected=r['initial_acceleration_m_s2']*r['thrust_on_s']/(c.isp_s*9.80665)
    assert r['propellant_fraction_consumed']==pytest.approx(expected,abs=1e-12)
    assert abs(r['work_residual_J_kg'])<1e-5 and abs(r['torque_residual_m2_s'])<.001
    with pytest.raises(ValueError):fly(Carrier(power_mass_fraction=.99))


def test_saved_clearance_is_not_circular_delivery_or_a_protected_hardware_claim():
    from investigations.model_evidence.archive import historical_check
    c=historical_check('investigations/apogee_departure/protected',manifest_path='investigations/apogee_departure/protected_evidence.json')
    assert c['completed'] and not c['qualified'] and c['delivered_payoff_days'] is None
    r=json.loads(Path('investigations/apogee_departure/protected_results.json').read_text())
    assert not r['qualified'] and r['delivered_payoff_days'] is None
    assert abs(r['refinement']['elapsed_difference_s'])<.01
    assert abs(r['refinement']['first_perigee_difference_km'])<1e-5
    for x in r['cases']:
        assert x['reached_target'] and x['deployment_time_screen_passes']
        assert 2<=len(x['perigees'])<=4 and min(p['altitude_km'] for p in x['perigees'])<125
        assert x['final_perigee_km']==pytest.approx(250.,abs=1e-6)
        assert x['final_apogee_km']>1900
        assert x['propellant_fraction_consumed']<x['inputs']['propellant_mass_fraction']
        assert x['peak_incident_kinetic_flux_W_m2']>5000
        assert abs(x['work_residual_J_kg'])<1e-5 and abs(x['torque_residual_m2_s'])<.001
