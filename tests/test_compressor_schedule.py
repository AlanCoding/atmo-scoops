from dataclasses import replace
import pytest
from atmo_scoops.transient.inputs import Design,Capabilities,read_config
from atmo_scoops.transient.hardware import compile_hardware

def test_startup_lead_debits_same_orbit_recovery_window():
    d=Design(plant_stop_s=3500.)
    old=compile_hardware(d,Capabilities())
    earlier=compile_hardware(replace(d,pump_lead_s=1400.),Capabilities())
    assert old['start_s']==-1200.
    assert earlier['start_s']==-1410.
    assert earlier['end_s']-earlier['start_s']==pytest.approx(old['end_s']-old['start_s'])
    assert earlier['end_s']==pytest.approx(old['end_s']-210.)

def test_nonpositive_lead_rejected():
    with pytest.raises(ValueError,match='startup lead'):
        read_config({'design':{'pump_lead_s':0.}})
