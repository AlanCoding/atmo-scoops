import json
from pathlib import Path
import numpy as np
import pytest
from atmo_scoops.transient.obstacles import screen
from atmo_scoops.transient.plates import geometry,diagnostics,charge
from atmo_scoops.transient.porous import viscosity,suction_pressure
from investigations.fixed_stores.manifold_gas import resistance


@pytest.fixture
def obstruction():
    return json.loads(Path('investigations/fixed_stores/manifold_gas_input.json').read_text())['geometries'][0]


def test_scalar_runtime_matches_independent_vectorized_obstacle_screen(obstruction):
    f=np.array([0.,.1,5.,40.]);p=850.;T=430.;rho=p/(287*T)
    bulk=resistance(f,p,T,rho,obstruction)
    for i,m in enumerate(f):
        r=screen(float(m),p,T,rho,obstruction,viscosity(T))
        assert r['drop_Pa']==pytest.approx(bulk['drop_Pa'][i],rel=1e-13)
    r=screen(40.,p,T,rho,obstruction,viscosity(T))
    assert r['valid'] and r['drop_Pa']<.2
    triple=screen(40.,p,T,rho,dict(obstruction,multiplier=3),viscosity(T))
    assert triple['drop_Pa']==pytest.approx(3*r['drop_Pa'])


def test_power_surcharge_charges_pressure_work_once_without_thermal_credit(obstruction):
    g=geometry(706.858,1,.001,.015,2700);p=850.;T=430.;rho=p/(287*T);m=40.;eta=.7
    baseline=diagnostics(m,p,T,rho,g);original=charge(m,p,T,rho,g,eta)
    g['crossflow_obstruction']=obstruction
    updated=diagnostics(m,p,T,rho,g);extra=updated['obstacle']['drop_Pa']
    assert updated['drop_Pa']==pytest.approx(baseline['drop_Pa']+extra)
    assert charge(m,p,T,rho,g,eta)[0]-original[0]==pytest.approx(extra*m/rho/eta)
    assert charge(0,p,T,rho,g,eta)==(0.,0.)
    with pytest.raises(ValueError,match='power surcharge'):
        suction_pressure(m,p,T,287,g,1.)
    assert suction_pressure(m,p,T,287,g,0.)[0]==p


def test_tail_outside_cylinder_domain_is_reported_not_silently_validated(obstruction):
    r=screen(.01,1.,300.,1/(287*300),obstruction,viscosity(300))
    assert not r['valid'] and r['Kn_max']>.01
    with pytest.raises(ValueError):screen(1.,850.,430.,.01,dict(obstruction,face_blockage=1.),1e-5)


def test_paid_obstacle_cycles_preserve_closure_and_default_behavior():
    from investigations.model_evidence.archive import historical_check
    root=Path('results/transient/fixed_stores/manifold')
    check=historical_check(str(root),manifest_path='investigations/fixed_stores/manifold_evidence.json')
    assert check['default_disabled_exact'] and check['states_and_hardware_fixed']
    assert abs(check['three_times_refinement_difference_days'])<.001
    for name in ('m0','m1','m3','m3_tight'):
        r=json.loads((root/name/'summary.json').read_text())
        assert r['equation_constraints_passed'] and all(x>=-1e-6 for x in r['margins'].values())
        assert r['audits']['forward_integrations']==1 and r['audits']['rhs_evaluations']<250000
        assert r['audits']['energy_MJ']<1e-6 and r['audits']['species_kg']<1e-8
        assert r['seconds']<300 and r['operating_payoff_days'] is None
        assert 358.25<r['diagnostic_payoff_days']<358.27
    assert .22<check['cases']['m1']['added_obstacle_electric_MJ']<.24
    assert .68<check['cases']['m3']['added_obstacle_electric_MJ']<.70
