import numpy as np
import pytest
from atmo_scoops.transient.deployment import solar_timing, solar_fraction


def test_square_has_dead_travel_then_equal_exposure_travel():
    t=solar_timing(1e6,10.)
    assert t==dict(clearance_s=100.,exposure_s=100.,total_s=200.)
    assert solar_fraction(np.array([-10,0,99,100,150,200,250]),1e6,10.)==pytest.approx([0,0,0,0,.5,1,1])


def test_folding_reverses_the_same_path_and_pays_integrated_energy():
    x=np.linspace(0,300,3001)
    f=solar_fraction(x,1e6,10.)
    assert solar_fraction(300-x,1e6,10.)==pytest.approx(f[::-1])
    assert np.trapezoid(f,x)==pytest.approx(150.)
    assert np.trapezoid(solar_fraction(x,1e6,10.,0),x)==pytest.approx(250.)


def test_same_distance_rule_is_used_in_hardware():
    from atmo_scoops.transient.inputs import read_config
    from atmo_scoops.transient.hardware import compile_hardware
    d,c=read_config({})
    h=compile_hardware(d,c)
    assert h['array_motion_s']==pytest.approx(2*np.sqrt(d.solar_area_m2)/10)
    assert h['array_clearance_s']==pytest.approx(h['array_motion_s']/2)
