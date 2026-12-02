"""An explicit annulus budget absorbs equipment changes without shrinking tanks."""
from copy import deepcopy
import json
from pathlib import Path
import pytest
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware


def configured():
    cfg=json.loads(Path('configs/transient_valve_seed.json').read_text())
    h=compile_hardware(*read_config(cfg))
    cfg['design']['aft_equipment_allowance_m3']=h['stage_packing']['aft_required_m3']/.8
    return cfg


def test_equipment_growth_uses_spare_not_gas_volume():
    cfg=configured();a=compile_hardware(*read_config(cfg));more=deepcopy(cfg)
    more['design']['solar_area_m2']*=1.1
    more['design']['warm_radiator_m2']*=1.1
    b=compile_hardware(*read_config(more))
    assert a['stage_packing']['aft_utilization']==pytest.approx(.8)
    assert b['stage_packing']['aft_spare_m3']<a['stage_packing']['aft_spare_m3']
    assert b['stage_packing']['aft_utilization']>.8
    assert b['geometry'][-1]['gas_m3']==a['geometry'][-1]['gas_m3']
    assert b['gas_system']['usable_internal_m3']==a['gas_system']['usable_internal_m3']
    assert b['stage_packing']['receiver_radius_m']==a['stage_packing']['receiver_radius_m']
    assert b['dry_kg']>a['dry_kg']
    p=b['stage_packing']
    assert p['aft_required_m3']+p['aft_spare_m3']==pytest.approx(p['aft_displacement_m3'])


def test_budget_overrun_is_explicit_not_silent_tank_resizing():
    cfg=configured();cfg['design']['solar_area_m2']*=2
    with pytest.raises(ValueError,match='allocated equipment volume'):
        compile_hardware(*read_config(cfg))


def test_headroom_is_paid_once_as_storage_displacement():
    cfg=configured();a=compile_hardware(*read_config(cfg))
    cfg['design']['aft_equipment_allowance_m3']=0
    b=compile_hardware(*read_config(cfg))
    spare=a['stage_packing']['aft_spare_m3']
    assert b['geometry'][-1]['gas_m3']-a['geometry'][-1]['gas_m3']==pytest.approx(spare)
    assert a['geometry'][-1]['mass_kg']==b['geometry'][-1]['mass_kg']


def test_allowance_rejects_unsupported_layout():
    cfg=configured();cfg['design']['propellant_storage']='liquid'
    with pytest.raises(ValueError,match='explicit valve-reserve packing'):read_config(cfg)


def test_column_matched_family_keeps_complete_collection_contract():
    from investigations.length_survey.survey import prepare, candidate
    from investigations.pressure_coordinates.column import incident_batch
    family=prepare(10.)
    cfg=candidate(family,[1.,0.,0.]);h=compile_hardware(*read_config(cfg))
    assert incident_batch(cfg)==pytest.approx(family['incident_kg'],rel=1e-8)
    assert h['geometry'][-1]['gas_m3']==pytest.approx(family['source_receiver_gas_m3']*family['batch_scale'],abs=1e-4)
    assert h['stage_packing']['aft_utilization']==pytest.approx(.8)
    corrected=candidate(family,[1.01,0.,0.]);hc=compile_hardware(*read_config(corrected))
    assert incident_batch(corrected)==pytest.approx(family['incident_kg']*1.01,rel=1e-8)
    assert corrected['design']['perigee_km']<cfg['design']['perigee_km']
    assert hc['geometry'][-1]['gas_m3']==h['geometry'][-1]['gas_m3']
    assert hc['stage_packing']['aft_utilization']>h['stage_packing']['aft_utilization']
    assert corrected['design']['capture_tolerance']==cfg['design']['capture_tolerance']==.001


def test_reserve_restoration_accepts_integer_seed_coordinates():
    from investigations.length_survey.restore import propose
    step=propose({'batch_scale':1.}, {'x':[1,0,0], 'closure':{
        'gas_reserve_species_kg':[-.5,-.2,-.01], 'gas_reserve_MJ':.06}})
    assert step['x'][0]==1
    assert 0<abs(step['x'][1])<100
    assert 0<abs(step['x'][2])<10


def test_short_case_capacity_correction_pays_hardware_and_energy():
    from investigations.length_survey.resize_first_bank import resize
    family=json.loads(Path('investigations/length_survey/ld9/family_before_firstbank.json').read_text())
    larger=resize(family)
    a=family['base_config'];b=larger['base_config']
    ha=compile_hardware(*read_config(a));hb=compile_hardware(*read_config(b))
    assert b['design']['perigee_km']==a['design']['perigee_km']
    assert b['design']['aft_equipment_allowance_m3']==a['design']['aft_equipment_allowance_m3']
    assert hb['banks'][0]['total_kg']>ha['banks'][0]['total_kg']
    for key in ('battery_MWh','solar_area_m2','warm_store_kg','warm_radiator_m2'):
        assert b['design'][key]>a['design'][key]
    assert hb['stage_packing']['aft_utilization']<1
