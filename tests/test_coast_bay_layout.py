import json,math
from pathlib import Path
from copy import deepcopy
import pytest
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.packing_9m.layout import construct


def configs():
    cfg=json.loads(Path('investigations/turbulent_skin/comparison_selected.json').read_text())['inputs']
    new=deepcopy(cfg);new['design']['coast_machinery_bay']=1
    return cfg,new


def test_bay_charges_displacement_without_double_charging_machines():
    old,new=configs();a=compile_hardware(*read_config(old));b=compile_hardware(*read_config(new))
    p=b['stage_packing'];bay=p['coast_machinery_bay'];area=math.pi*new['design']['bore_m']**2/4
    assert b['geometry'][-1]['gas_m3']-a['geometry'][-1]['gas_m3']==pytest.approx(-area*bay['length_m']+bay['duct_gas_m3'])
    assert p['receiver_start_m']==pytest.approx(a['stage_packing']['receiver_start_m']+bay['length_m'])
    assert a['stage_packing']['aft_packages_m3']['machines']-p['aft_packages_m3']['machines']==pytest.approx(b['masses_kg']['coast_compressors']/new['capabilities']['machinery_kg_m3'])
    assert b['masses_kg']['coast_compressors']==a['masses_kg']['coast_compressors']
    layout=construct(new,b)
    assert not layout['collision']['collisions']
    assert layout['sector_margin_rad']>0
    assert sum(z['mass_kg'] for z in layout['boxes'] if z['component']=='coast_compressors')==pytest.approx(b['masses_kg']['coast_compressors'])


def test_indivisible_modules_do_not_fit_original_annulus():
    old,_=configs();h=compile_hardware(*read_config(old))
    radial=old['design']['bore_m']/2-h['stage_packing']['receiver_radius_m']
    for bank in h['coast_banks']:
        width=math.sqrt(bank['total_kg']/bank['modules']/old['capabilities']['machinery_kg_m3']/bank['bank_length_m'])
        assert width>radial


def test_endpoint_travel_is_paid_before_radiator_exposure():
    from investigations.packing_9m.deployment import endpoints
    _,new=configs();new['design']['radiator_clearance_m']=400.
    h=compile_hardware(*read_config(new));layout=construct(new,h)
    plan=endpoints(new,h,layout['boxes'])
    assert plan['radiator_max_carrier_travel_m']<400
    assert h['radiator_clearance_s']==40
    sweep=math.sqrt(new['design']['warm_radiator_m2'])/new['capabilities']['deployment_m_s']
    assert h['radiator_motion_s']==pytest.approx(40+sweep)
    new['design']['radiator_clearance_m']=0.
    with pytest.raises(ValueError,match='Radiator carriers exceed'):endpoints(new,h,layout['boxes'])
