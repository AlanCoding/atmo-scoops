import pytest
from investigations.thermal_recovery.model import exposure_required,constant_cp_exposure,liquid_phase,transport_duty

def test_radiation_integral_matches_exact_limit_and_area_scaling():
    kw=dict(mass=100,area=20,emissivity=.8,view=.7)
    x=exposure_required(800,300,cp=lambda T:900,absorbed=0,**kw)
    assert x==pytest.approx(constant_cp_exposure(800,300,cp=900,**kw),rel=1e-9)
    kw['area']*=2
    assert exposure_required(800,300,cp=lambda T:900,absorbed=0,**kw)==pytest.approx(x/2)
    assert exposure_required(800,300,cp=lambda T:900,absorbed=1000,**kw) is None

def test_phase_limits_and_enthalpy_pump_accounting():
    assert not liquid_phase('Ammonia',430)['liquid_possible']
    assert liquid_phase('Water',430,1e6)['liquid_at_pressure']
    a=transport_duty(1e8,'Water',340,400,1e6,2e5)
    assert a['flow_kg_s']*a['enthalpy_rise_J_kg']==pytest.approx(1e8)
    b=transport_duty(2e8,'Water',340,400,1e6,2e5)
    assert b['pump_W']==pytest.approx(2*a['pump_W'])
    with pytest.raises(ValueError,match='phase'):transport_duty(1e8,'Ammonia',340,430,2e7,2e5)
