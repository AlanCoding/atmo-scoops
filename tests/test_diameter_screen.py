import json
from pathlib import Path
import numpy as np
import pytest
from scipy.integrate import solve_ivp
from investigations.diameter_length.screen import spin_power
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware


def test_startup_power_matches_the_existing_rotor_controller():
    energy=2.4e9;lead=1150.;tau=120.;eta=.95
    p=spin_power(energy,lead,tau,eta)
    r=solve_ivp(lambda t,y:[min(p*eta,max(0,energy-y[0])/tau)],(0,lead-120),[0.],rtol=1e-10,atol=.001,max_step=1)
    assert np.sqrt(r.y[0,-1]/energy)==pytest.approx(.99,abs=1e-7)
    with pytest.raises(ValueError):spin_power(energy,400,tau,eta)


def test_small_hull_still_pays_compressor_packages_and_reserve():
    p=Path('investigations/diameter_length/d9_ld15.inputs.json')
    cfg=json.loads(p.read_text());h=compile_hardware(*read_config(cfg))
    assert h['outside_m']==pytest.approx(9.)
    assert h['length_m']==pytest.approx(135.)
    assert h['stage_packing']['receiver_radius_m']<cfg['design']['bore_m']/2
    assert h['geometry'][4]['gas_m3']>0
    assert h['gas_system']['start_m']==pytest.approx(135-cfg['design']['reserve_depth_m'])
    assert h['skin_friction']['impulse_Ns']>0
