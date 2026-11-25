import math
from dataclasses import replace
import numpy as np
import pytest
import CoolProp.CoolProp as CP
from atmo_scoops.compressor import RealAir,Compressor,bank_mass,evaluate_train_history


def test_isentropic_entropy_and_actual_efficiency():
    gas=RealAir()
    ideal=gas.compress(30.,1000.,300.,1.)
    actual=gas.compress(30.,1000.,300.,.75)
    assert ideal['outlet']['s_J_kg_K']==pytest.approx(ideal['inlet']['s_J_kg_K'],abs=1e-6)
    assert actual['outlet']['s_J_kg_K']>actual['inlet']['s_J_kg_K']
    assert actual['shaft_J_kg']==pytest.approx(ideal['shaft_J_kg']/.75,rel=1e-9)
    assert actual['outlet']['T_K']>ideal['outlet']['T_K']
    # Independently use CoolProp's entropy and enthalpy flash, not our PT root.
    f=gas.fluid;f.update(CP.PSmass_INPUTS,300.,actual['inlet']['s_J_kg_K'])
    assert f.hmass()==pytest.approx(actual['isentropic_h_J_kg'],rel=1e-9)


def test_property_domain_nonideality_and_bypass():
    gas=RealAir()
    assert abs(gas.state(5e6,300.)['Z']-1)>1e-3
    assert gas.compress(30,1000,20,.75)['shaft_J_kg']==0
    with pytest.raises(ValueError,match='domain'):gas.compress(30,1000,1e7,.5)
    with pytest.raises(ValueError):Compressor(blocks=2.5).validate()


def test_blade_geometry_count_solidity_and_motor_accounting():
    s=Compressor();state=RealAir().state(30.,1000.)
    b=bank_mass(10.,10000.,1000.,s,state)
    height=b['module_diameter_m']*(1-s.hub_tip_ratio)/2
    # Independently tile the tip circumference with chord/solidity spacing.
    chord=height/s.blade_aspect_ratio
    count=math.ceil(math.pi*b['module_diameter_m']/(chord/s.tip_solidity))
    mean_thickness=s.blade_volume_factor*chord
    row_volume=count*height*chord*mean_thickness
    assert b['rotor_and_stator_kg']==pytest.approx(2*row_volume*s.material_density_kg_m3*b['rows']*b['modules'])
    assert b['total_kg']==pytest.approx(b['structural_kg']+1.)
    assert b['blades_per_row']==count
    dense=bank_mass(10.,10000.,1000.,replace(s,tip_solidity=2*s.tip_solidity),state)
    assert dense['rotor_and_stator_kg']/b['rotor_and_stator_kg']==pytest.approx(2,rel=.05)
    assert dense['spin_energy_J']>b['spin_energy_J']
    assert dense['disk_gauge_m']>=b['disk_gauge_m']
    assert dense['motor_kg']==b['motor_kg']
    heavy=bank_mass(10.,10000.,1000.,replace(s,mass_multiplier=2),state)
    assert heavy['structural_kg']==pytest.approx(2*b['structural_kg'])
    with pytest.raises(ValueError,match='stress'):
        bank_mass(10.,10000.,1000.,replace(s,tip_speed_m_s=1000),state)

def test_rotor_kinetic_energy_and_additive_mass():
    s=Compressor(module_diameter_m=.5,tip_speed_m_s=350,axial_velocity_m_s=100)
    b=bank_mass(27000,940000,33e6,s,RealAir().state(400,870))
    omega=b['shaft_rpm']*2*math.pi/60
    assert b['spin_energy_J']==pytest.approx(.5*b['row_polar_inertia_kg_m2']*omega**2*b['rows']*b['modules'])
    assert b['structural_kg']==pytest.approx(s.accessory_factor*(b['rotor_and_stator_kg']+b['disk_kg']+b['case_kg']))
    assert b['spin_energy_J']/(.95*b['design_electric_W'])>900


def test_train_energy_contains_spinup_and_idle_exactly_once():
    gas=RealAir();s=Compressor()
    times=np.linspace(0,60,5)
    r=evaluate_train_history(gas,s,np.full(5,30.),1000,np.full(5,3000.),
                            np.ones(5),times,4,600,.95,rated_suction=10000,idle_fraction=.05)
    shaft_electric=float(np.trapezoid(r['bank_power_W'].sum(axis=1),times))
    assert r['electricity_J']==pytest.approx(shaft_electric+r['spinup_electric_J']+60*r['idle_electric_W'])
    assert len(r['banks'])==4


def test_corrected_blade_checkpoint_retains_tighter_cycle_evidence():
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/blade_count',
        manifest_path='investigations/compressor_calibration/checkpoint_manifest.json')
    assert r['status']=='passed' and not r['current_equation_replay']
    assert abs(r['replay_change_days'])<.001
    assert r['minimum_feed_ratio']>1 and r['capture_fraction']>.999
