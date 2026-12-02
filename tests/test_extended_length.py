"""Bounds and physical-scaling contracts for the wider length study."""
import numpy as np
import pytest
import json
from pathlib import Path
from atmo_scoops.transient import defaults
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.drag import flat_plate_laminar
from investigations.extended_length.run import seed,build


def test_extended_length_is_an_explicit_study_bound():
    cfg=defaults();cfg['design']['length_diameter']=60
    assert read_config(cfg)[0].length_diameter==60
    cfg['design']['length_diameter']=60.01
    with pytest.raises(ValueError):read_config(cfg)


def test_matched_seed_checks_physical_volume_instead_of_domain_discontinuity():
    x=seed(20);cfg,h=build(x)
    assert h['outside_m']==pytest.approx(9)
    assert h['length_m']==pytest.approx(180)
    assert h['stage_packing']['aft_utilization']<1
    with pytest.raises(ValueError,match='No filled-receiver seed'):
        seed(30)


def test_laminar_skin_specific_impulse_is_constant_under_density_length_scaling():
    t=np.linspace(-60,60,41);rho=2e-6*np.exp(-(t/30)**2)
    a=flat_plate_laminar(t,rho,np.full_like(t,7800),np.full_like(t,200),9,135)
    b=flat_plate_laminar(t,rho*2,np.full_like(t,7800),np.full_like(t,200),9,270)
    # Captured column also doubles at the same diameter and velocity.
    assert b['impulse_Ns']==pytest.approx(2*a['impulse_Ns'])


def test_separate_material_constraints_preserve_original_thermal_gate():
    from investigations.extended_length.optimize import vector
    for name in ('closed60','final_00'):
        r=json.loads(Path(f'investigations/extended_length/cycles/{name}.json').read_text())
        separate=vector(r)[-5:]*100
        assert min(separate)==pytest.approx(r['margins']['material_K'])
    assert min(vector(r)[-5:])<0  # The rejected hot candidate stays rejected.
