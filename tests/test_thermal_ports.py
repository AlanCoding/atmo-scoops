from dataclasses import replace
import json
import numpy as np
import pytest
from atmo_scoops.chambers.materials import material
from atmo_scoops.transient.coordinates import Coordinates
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.thermal_ports import validate_ports
from atmo_scoops.transient.thermo import Y
from investigations.fixed_stores.coupled_run import BASIS
from investigations.fixed_stores.coupled_model import RoutedCooling


@pytest.fixture(scope='module')
def prepared():
    d,c=read_config(json.loads(BASIS.read_text())['inputs']);old=compile_hardware(d,c)
    network=RoutedCooling(nodes=4);hw=network.prepare(d,c,old)
    E=np.array([material(n).energy(T)*g['mass_kg']/1e6 for n,T,g in zip(d.materials,d.rack_initial_K,hw['geometry'])])
    return d,c,old,network,hw,E,network.initial_state(E)


def test_cooling_geometry_debits_packages_without_shrinking_reserve(prepared):
    d,c,old,net,hw,E,x=prepared
    assert hw['dry_kg']>old['dry_kg']
    assert hw['masses_kg']['rack_mechanisms']==old['masses_kg']['rack_mechanisms']
    assert hw['gas_system']==old['gas_system']
    assert hw['geometry'][4]['gas_m3']<old['geometry'][4]['gas_m3']
    assert hw['stage_packing']['receiver_radius_m']<old['stage_packing']['receiver_radius_m']
    assert hw['fixed_cooling']['package_root_residual_m3']==pytest.approx(0,abs=.001)
    assert hw['masses_kg']['margin']==pytest.approx(sum(v for k,v in hw['masses_kg'].items() if k!='margin')*c.margin)
    for i in range(1,5):
        g=hw['geometry'][i]
        assert g['gas_m3']==pytest.approx(g['gross_m3']-g['solid_m3']-g['coolant_hardware_displacement_m3'])
        assert g['mass_kg']==old['geometry'][i]['mass_kg']
    lengths=sum(g['depth_m'] for g in hw['geometry'])+hw['bay_m']+d.reserve_depth_m
    assert lengths==pytest.approx(hw['length_m'])


def test_spatial_coordinates_do_not_duplicate_solid_energy(prepared):
    d,c,old,net,hw,E,x=prepared
    y=x.copy();y[0]+=.01
    assert net.energy_MJ(y)==net.energy_MJ(x)
    T0=net.decode(0,E[1],x[:net.nodes+1])[0]
    T1=net.decode(0,E[1],y[:net.nodes+1])[0]
    assert T1[0]>T0[0] and T1[-1]<T0[-1]
    full=np.zeros(40+net.state_size+3)
    for i in (0,3,6,9,12,27,35):full[i:i+3]=Y
    full[40:40+net.state_size]=x
    co=Coordinates('fixed_air',full,Y,0,40+net.state_size)
    np.testing.assert_allclose(co.expand(co.pack(full)),full,atol=1e-12)


def test_paid_electricity_and_rack_heat_have_equal_recipients(prepared):
    d,c,old,net,hw,E,x=prepared
    gas=np.array([1e6,2e6,-3e5,1e5,3e4])
    for t,fraction in ((0,0),(1000,0),(1000,.25),(1000,1)):
        request=net.power_request_W(t,E,x)
        r=net.rates(t,E,x,np.full(5,500),gas,request*fraction)
        assert abs(validate_ports(net,r,request*fraction))<1e-6
        assert r.details['cooling_subcell_residual_W']<1e-6
        assert r.rack_removed_W[0]==0
        # The omitted final cell is reconstructed from the base energy port.
        for j,dx in enumerate(r.state_MW.reshape(4,net.nodes+1)):
            inferred=(gas[j+1]-r.rack_removed_W[j+1])/1e6-sum(dx[:net.nodes-1])
            assert np.isfinite(inferred)
    broken=replace(r,radiation_W=r.radiation_W+1e5)
    with pytest.raises(ValueError,match='balance'):validate_ports(net,broken,request)
    with pytest.raises(ValueError,match='exceeds'):net.rates(1000,E,x,np.full(5,500),gas,request*2)


def test_handoff_keeps_both_fluid_states_and_does_not_claim_complete_hardware(prepared):
    d,c,old,net,hw,E,x=prepared
    np.testing.assert_array_equal(net.validate_state(x),x)
    with pytest.raises(ValueError):net.validate_state(x[:-1])
    wrong=x.copy();wrong[net.nodes-1]=0
    with pytest.raises(ValueError,match='property'):net.validate_state(wrong)
    wrong=x.copy();wrong[0]=E[1]*2
    with pytest.raises(ValueError,match='solid cell'):
        net.rack_temperatures(E,wrong,np.full(5,300.))
    r=net.rates(0,E,x,np.full(5,500),np.zeros(5),0)
    history={k:[v,v] for k,v in r.details.items()}
    report=net.assess([0,1],np.array([E,E]),np.array([x,x]),history)
    assert report['closure']==0 and not report['hardware_complete']
    assert all(v>=0 for v in report['margins'].values())
    assert net.coast_start in net.event_times_s()
    assert net.end-net.shapes[0]['radiator_motion_s'] in net.event_times_s()


def test_hydraulic_cache_is_exact_bounded_and_invalidated_by_hardware(prepared):
    d,c,old,net,hw,E,x=prepared
    for T in (290.,310.,400.,495.):
        cached=net.hydraulics(0,T,300.)
        direct=net._calculate_hydraulics(0,T,300.)
        assert cached==direct
        assert net.hydraulics(0,T,300.) is cached
        with pytest.raises(TypeError):cached[1]['h']=0
    before=net.hydraulic_cache_info()['misses']
    net.hydraulics(0,np.nextafter(495.,500.),300.)
    assert net.hydraulic_cache_info()['misses']==before+1
    for T in np.linspace(290.,495.,520):net.hydraulics(0,float(T),300.)
    assert net.hydraulic_cache_info()['size']==512
    net.prepare(d,c,old)
    assert net.hydraulic_cache_info()==dict(enabled=True,hits=0,misses=0,size=0,limit=512)
    net.cache_hydraulics=False
    first=net.hydraulics(0,300.,300.);second=net.hydraulics(0,300.,300.)
    assert first==second and first is not second
    assert net.hydraulic_cache_info()['size']==0
    net.cache_hydraulics=True


def test_coupled_evidence_preserves_unclosed_states_and_grid_replay():
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    r=json.loads(Path('investigations/fixed_stores/coupled_results.json').read_text())
    for name,c in r['cases'].items():
        check=historical_check('results/transient/fixed_stores/coupled/'+name,
            manifest_path='investigations/fixed_stores/coupled_evidence.json')
        assert check['completed'] and not check['qualified']
        assert c['audits']['forward_integrations']==1 and c['audits']['rhs_evaluations']<=250000
        assert c['audits']['energy_MJ']<1e-6 and c['audits']['species_kg']<1e-8
        if name!='baseline':
            assert not c['feasible'] and c['operating_payoff_days'] is None
            assert c['capture_fraction']>.999
            assert c['peak_rack_exposure']==[1.,0.,0.,0.,0.]
            assert c['reserve_change_kg']>9
            assert c['cooling_assessment']['closure']>1
    assert abs(r['grid_product_difference_kg'])<.001
    assert abs(r['tight_product_difference_kg'])<.001
    event=historical_check('results/transient/fixed_stores/coupled/event_replay',
        manifest_path='investigations/fixed_stores/coupled_event_evidence.json')
    assert event['completed'] and event['operating_payoff_days'] is None
    assert abs(event['product_difference_kg'])<1e-6
    assert len(event['explicit_event_times_s'])==3
