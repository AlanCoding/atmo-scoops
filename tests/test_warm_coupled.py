import json,math
from pathlib import Path
import numpy as np
import pytest
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.thermal_recovery.warm_coupled import WarmLoop

@pytest.fixture(scope='module')
def warm():
    cfg=json.loads(Path('results/transient/water_store/smaller_refined/input.json').read_text())['config']
    cfg['design'].update(warm_initial_Pa=2e6,warm_gas_fraction=.4,warm_rated_Pa=3.5e6)
    d,c=read_config(cfg);old=compile_hardware(d,c);w=WarmLoop(axial=4,transverse=3);new=w.prepare(d,c,old)
    return d,c,w,old,new


def test_replaces_hardware_and_debits_folded_volume_once(warm):
    d,c,w,old,new=warm
    delta=new['packages_m3']['warm_radiator']-old['packages_m3']['warm_radiator']
    assert delta>0
    assert new['geometry'][4]['gas_m3']-old['geometry'][4]['gas_m3']==pytest.approx(-delta/c.fill_fraction,abs=1e-9)
    assert new['gas_system']==old['gas_system']
    assert new['geometry'][:4]==old['geometry'][:4]
    assert new['masses_kg']['warm_store']==old['masses_kg']['warm_store']
    assert new['masses_kg']['warm_radiator']<old['masses_kg']['warm_radiator']
    assert new['masses_kg']['pressure_vessels']<old['masses_kg']['pressure_vessels']
    assert new['dry_kg']==pytest.approx(sum(new['masses_kg'].values()))
    assert new['dry_kg']==pytest.approx((1+c.margin)*sum(v for k,v in new['masses_kg'].items() if k!='margin'))


def test_no_unpaid_fixed_flow_or_free_radiation(warm):
    _,_,w,_,_=warm;y=w.initial_state();power=w.power_request_W(y)
    with pytest.raises(ValueError,match='lacks allocated'):w.rates(y,1e6,1.,power*.99)
    for exposure in (0.,1.):
        row=w.rates(y,1e6,exposure,power);dy=row['derivative'];h=1e-3
        rate=(w.energy_MJ(y+h*dy)-w.energy_MJ(y-h*dy))*1e6/(2*h)
        assert rate==pytest.approx(1e6+power-row['radiated_W'],abs=.1)
        if not exposure:assert row['radiated_W']==0
    assert power>0


def test_complete_carried_inventory_required(warm):
    _,_,w,_,_=warm;y=w.initial_state()
    assert np.array_equal(w.validate_state(y),y)
    with pytest.raises(ValueError):w.validate_state(y[:-1])
    y[w.n.Pidx]+=.1
    with pytest.raises(ValueError,match='water inventory'):w.validate_state(y)


def test_exact_cache_preserves_network_equations_and_nearby_states(warm):
    from investigations.thermal_recovery.warm_cache import CachedNetwork
    from investigations.thermal_recovery.transient_radiator import Network
    _,_,w,_,_=warm
    n=Network(w.n.p,w.n.inv,axial=w.n.nx,transverse=w.n.ny,properties=w.n.prop)
    cache=CachedNetwork(n.p,n.inv,axial=n.nx,transverse=n.ny,properties=n.prop)
    y=n.initial.copy();y[:n.nf]=np.linspace(380,340,n.nf);y[n.solid]=360.
    dy,diag=n.rates(y,25e6,.7);cached,cd=cache.rates(y,25e6,.7)
    np.testing.assert_array_equal(dy,cached)
    for key in diag:np.testing.assert_array_equal(diag[key],cd[key])
    with pytest.raises(TypeError):cache.fluid(y)['rho']=0
    with pytest.raises(ValueError):cache.fluid(y)['rho'][0]=0
    with pytest.raises(TypeError):cache.transport(y)[1]['pump_W']=0
    old=cache.cache_report()['misses'];y[0]=np.nextafter(y[0],500.)
    cache.fluid(y)
    assert cache.cache_report()['misses']==old+1
    for T in np.linspace(340,440,300):
        y[0]=T;cache.fluid(y);cache.transport(y)
    assert cache.cache_report()['fluid_entries']==256
    assert cache.cache_report()['transport_entries']==256


def test_analytic_passive_columns_match_independent_network_differences(warm):
    _,_,w,_,_=warm;n=w.n;y=n.initial.copy()
    y[:n.nf]=np.linspace(410,350,n.nf);y[n.solid]=np.linspace(360,400,n.nr)
    for exposure in (0.,.73,1.):
        indices,J,rad=w.passive_jacobian(y,exposure)
        for j,k in enumerate(indices):
            lo=y.copy();hi=y.copy();eps=.001;lo[k]-=eps;hi[k]+=eps
            dl,rl=n.rates(lo,30e6,exposure);dh,rh=n.rates(hi,30e6,exposure)
            np.testing.assert_allclose(J[:,j],(dh-dl)/(2*eps),rtol=2e-7,atol=1e-9)
            assert rad[j]==pytest.approx((rh['radiated_W']-rl['radiated_W'])/(2*eps),rel=1e-7,abs=1e-6)


def test_primary_rejects_ambiguous_thermal_handoffs_before_integration(warm):
    from atmo_scoops.transient.cycle import simulate
    from dataclasses import asdict
    d,c,w,_,_=warm;cfg=dict(design=asdict(d),capabilities=asdict(c))
    with pytest.raises(ValueError,match='without its hardware'):simulate(cfg,initial_warm_state=np.zeros(3))
    with pytest.raises(ValueError,match='Carry all warm-network'):simulate(cfg,warm_network=WarmLoop(axial=4,transverse=3),initial_state=np.zeros(40))
    base=np.zeros(40);base[26]=1.
    with pytest.raises(ValueError,match='lumped warm energy'):simulate(cfg,warm_network=WarmLoop(axial=4,transverse=3),initial_state=base,initial_warm_state=w.initial_state())


def test_external_reserve_trial_changes_only_selected_inventory():
    from investigations.thermal_recovery.warm_probe import initial,BASIS
    from atmo_scoops.transient.thermo import properties
    req=json.loads(BASIS.read_text());before=np.asarray(req['initial_state'])
    cfg,after,selection=initial(req,2.,.1)
    np.testing.assert_array_equal(after[:35],before[:35]);assert after[39]==before[39]
    assert cfg==req['config']
    assert sum(after[35:38])-sum(before[35:38])==pytest.approx(2.)
    th=properties()
    assert th.temperature(after[38]*1e6,after[35:38])-th.temperature(before[38]*1e6,before[35:38])==pytest.approx(.1,abs=1e-6)
    assert selection['delta_kg']==2. and selection['delta_K']==.1


def test_frozen_warm_cycle_keeps_failures_and_conditional_qualification():
    from investigations.model_evidence.archive import historical_check
    here=Path('investigations/thermal_recovery')
    evidence=historical_check('results/transient/warm_coupled',manifest_path=here/'warm_coupled_evidence.json')
    assert evidence['exact_thermal_handoffs']
    assert not evidence['current_equation_replay']
    cases=evidence['cases']
    assert not cases['first']['resolved'] and not cases['cached']['resolved']
    assert not cases['final_refined']['resolved']
    assert cases['analytic']['resolved'] and not cases['analytic']['conditional_cycle_constraints_passed']
    assert cases['restored']['conditional_cycle_constraints_passed']
    assert all(not r['qualified'] and r['operating_payoff_days'] is None for r in cases.values())
    result=json.loads((here/'warm_coupled_results.json').read_text())
    r=result['cases']['restored']
    assert r['diagnostic_days']==pytest.approx(349.4809876,abs=1e-6)
    assert r['audits']['energy_MJ']<.01
    assert r['thermal_endpoint_K']<.1 and abs(r['reserve_mass_drift_kg'])<.001
    assert result['receiver_gas_volume_change_m3']<0
