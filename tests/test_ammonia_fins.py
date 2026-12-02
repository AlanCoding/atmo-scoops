import json
import numpy as np
import pytest
from dataclasses import replace
from investigations.ammonia_fins.run import build,SOURCE
from atmo_scoops.transient.ammonia_fins import FinLoop,tube
from atmo_scoops.transient.thermal_ports import validate_ports

@pytest.fixture(scope='module')
def compiled():
    old=json.load(open(SOURCE))['x']
    return build(old[:3]+[3.]+old[3:])


def test_accounting_and_gas_geometry(compiled):
    cfg,h,c=compiled
    assert c.fixed_racks==(1,2,3,4)
    assert h['masses_kg']['rack_mechanisms']==pytest.approx(h['geometry'][0]['deployed_physical_m2']*cfg['capabilities']['rack_mechanism_kg_m2'])
    assert h['stage_packing']['aft_utilization']<1
    for g,z in zip(h['geometry'][1:],c.shapes):
        assert z['depth_m']>=4*.25
        assert g['wetted_m2']==pytest.approx(2*g['mass_kg']/2700/g['thickness_m'])
        assert z['fin_count']*z['pitch_m']==pytest.approx(z['tube_length_m'])
        assert g['crossflow_obstruction']['face_blockage']==pytest.approx(.04)
        duct=h['stage_packing']['coast_machinery_bay']['duct_gas_m3'] if g is h['geometry'][-1] else 0.
        assert g['gas_m3']==pytest.approx(g['gross_m3']-g['solid_m3']-z['local_displacement_m3']+duct)


def test_spatial_and_fluid_ports_conserve_energy(compiled):
    cfg,h,c=compiled
    E=np.array([c.al.energy(320)*g['mass_kg']/1e6 for g in h['geometry']])
    state=c.initial_state(E)
    power=c.power_request_W(0,E,state)
    gas=np.array([400.,600.,500.,450.,400.]);UA=np.array([0.,1000,1500,2000,1000])
    mean=c.rack_temperatures(E,state,np.full(5,320.));heat=UA*(gas-mean)
    rates=c.rates(0,E,state,gas,heat,power,gas_UA_W_K=UA)
    assert abs(validate_ports(c,rates,power))<1e-6
    assert rates.radiation_W==0
    assert rates.rack_removed_W[0]==0
    assert min(rates.rack_removed_W[1:])>0
    assert all(t>=320-1e-8 for t in rates.details['cooling_solid_peak_K'])


def test_pipe_correlation_has_correct_laminar_and_turbulent_limits():
    a=tube(1e-4,600,1e-4,.5,5000,.008,8)
    b=tube(.09,600,1e-4,.5,5000,.008,8)
    assert a['Re']<2300 and a['h']==pytest.approx(3.66*.5/.008)
    assert b['Re']>4000 and b['h']>a['h'] and b['drop']>a['drop']


def test_idle_state_includes_pump_heat(compiled):
    _,_,c=compiled
    for j,(local,remote) in enumerate(c.idle_states):
        z=c.shapes[j];power=c.hydraulics(j,local)[2]
        assert local>remote>c.spec.initial_K
        assert z['flow_kg_s']*(c.value('H',local)-c.value('H',remote))==pytest.approx(power,rel=1e-7)
        assert c.emission(remote,z['radiator_m2'],1.)==pytest.approx(power,rel=1e-7)


def test_no_extra_reservoir_does_not_delete_coolant():
    old=json.load(open(SOURCE))['x'];cfg,h,c=build(old[:3]+[1.]+old[3:],replace(FinLoop(),inventory_per_metal=0.))
    for z in c.shapes:
        assert z['inventory_kg']>0 and z['reservoir_m3']>0 and z['reservoir_kg']>0
        assert z['local_liquid_kg']>0 and z['remote_liquid_kg']>0
        assert z['reservoir_m3']==pytest.approx(2*z['stroke_m3'])


def test_off_closure_objective_does_not_reward_borrowed_propellant():
    from investigations.ammonia_fins.search import balanced_objective
    # Equal captured yield and dry mass, but different initial reserve loans.
    for loan in (-10.,0.,10.):
        liquid=100.+loan
        r=dict(net_liquid_kg=liquid,diagnostic_payoff_days=10000./liquid,
               closure=dict(gas_reserve_species_kg=[-loan,0.,0.]))
        assert balanced_objective(r)==pytest.approx(100.)
    closed=dict(net_liquid_kg=80.,diagnostic_payoff_days=125.,
                closure=dict(gas_reserve_species_kg=[0.,0.,0.]))
    assert balanced_objective(closed)==closed['diagnostic_payoff_days']


def test_shared_assembly_keeps_area_and_inventory_but_synchronizes_exposure():
    from pathlib import Path
    r=json.loads(Path('investigations/ammonia_fins/restore_balanced_selected.json').read_text())
    spec=FinLoop(**r['loop'])
    cfg,old,_=build(r['x'],spec,allocation=r['allocation'])
    cfg,new,c=build(r['x'],replace(spec,shared_radiator=True,radiator_clearance_m=250.),allocation=r['allocation'])
    assert new['dry_kg']==pytest.approx(old['dry_kg'])
    assert new['stage_packing']['aft_required_m3']==pytest.approx(old['stage_packing']['aft_required_m3'])
    assert new['shared_radiator']['physical_m2']==pytest.approx(cfg['design']['warm_radiator_m2']+sum(z['radiator_m2'] for z in c.shapes))
    assert new['radiator_motion_s']==pytest.approx(c.motion)
    assert new['radiator_clearance_s']==25.
    E=np.array([c.al.energy(320)*g['mass_kg']/1e6 for g in new['geometry']]);state=c.initial_state(E)
    t=new['safe_s']+25+c.unfold_s/2
    rates=c.rates(t,E,state,np.full(5,320.),np.zeros(5),c.power_request_W(t,E,state))
    assert rates.details['cooling_exposure']==pytest.approx(.5)
    assert abs(validate_ports(c,rates,c.power_request_W(t,E,state)))<1e-6
