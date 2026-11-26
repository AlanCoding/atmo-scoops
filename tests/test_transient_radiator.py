import numpy as np
import pytest
from CoolProp import AbstractState,PT_INPUTS
from investigations.thermal_recovery.transient_radiator import Properties,Network


@pytest.fixture(scope='module')
def prop():return Properties()


def test_table_is_consistent_with_heos_and_has_bounded_domain(prop):
    for name in ('Water','Nitrogen'):
        g=AbstractState('HEOS',name)
        for T,P in ((337.41,2.13),(441.23,2.91),(301.17,1.81)):
            g.update(PT_INPUTS,P*1e6,T);s=prop.at(name,T,P)
            assert s['rho']==pytest.approx(g.rhomass(),rel=1e-7)
            assert s['u']==pytest.approx(g.umass(),rel=1e-7)
            assert s['cp']==pytest.approx(g.cpmass(),rel=1e-5)
    with pytest.raises(ValueError):prop.at('Water',280,2.)


def test_rigid_loop_mass_energy_and_expansion_flow_balance(prop):
    n=Network(properties=prop,axial=3,transverse=3);y=n.initial.copy()
    d,diag=n.fluid_rates(y,np.zeros(n.nf),900.)
    assert np.max(abs(d))<1e-9
    y[:n.nf]=np.linspace(410,340,n.nf);y[n.solid]=380.
    Q=np.linspace(1e6,-2e6,n.nf)
    d,diag=n.fluid_rates(y,Q,900.)
    assert abs(diag['mass_rate_kg_s'])<1e-9
    assert diag['energy_rate_W']==pytest.approx(sum(Q),abs=1e-5)
    assert diag['outflow_kg_s'][-1]==pytest.approx(900.,abs=1e-9)
    assert np.ptp(diag['outflow_kg_s'])>0
    dy,diag=n.rates(y,40e6,.8)
    assert abs(diag['energy_port_residual_W'])<1e-5
    # Independent finite difference of total stored energy, including nitrogen,
    # moving diaphragm, pressure shells, branch water and all fin temperatures.
    eps=1e-4
    rate=(n.energy(y+eps*dy)-n.energy(y-eps*dy))/(2*eps)
    assert rate==pytest.approx(40e6+diag['pump_W']-diag['radiated_W'],rel=1e-6)


def test_transient_solid_equations_recover_independent_steady_fin(prop):
    from investigations.thermal_recovery.radiator import fin
    n=Network(properties=prop,axial=2,transverse=12);y=n.initial.copy();y[:n.nf]=430.
    G,_=n.transport(y);p=n.p
    expected=fin(430.,G[0]/n.length,width=n.width,thickness=p.fin_m,
        conductivity=p.fin_k_W_m_K,root_width=n.rad.outer,
        emissivity_view=p.emissivity*p.view,absorbed=p.absorbed_W_m2,nodes=n.ny)
    y[n.solid]=np.tile(expected['profile_K'],n.nx)
    d,diag=n.rates(y,0.,1.)
    assert max(abs(d[n.solid]))<1e-8
    assert diag['radiated_W']==pytest.approx(expected['q_W_m']*n.length*n.nx,rel=1e-10)


def test_carried_thermal_evidence_preserves_pressure_failure_and_no_resets():
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/warm_loop',manifest_path='investigations/thermal_recovery/transient_radiator_evidence.json')
    assert r['exact_carried_states']
    assert not r['cases']['uncontrolled_replay']['rating_passed']
    assert r['cases']['refined_pass5']['rating_passed']
    assert not r['qualified'] and r['operating_payoff_days'] is None
