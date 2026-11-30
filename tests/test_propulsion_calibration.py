import pytest
from investigations.model_evidence.fixtures import read_regression as read_result
from investigations.propulsion_calibration.run import SOURCE
from investigations.propulsion_calibration.budget import chemistry_floor,screen,footprint

def test_ideal_ionization_floor_and_specific_impulse_trend():
    m=chemistry_floor(1812);a=chemistry_floor(1812,atomic=True)
    assert m['chemical_J_kg']==pytest.approx(49.37e6,rel=.02)
    assert a['chemical_J_kg']>m['chemical_J_kg']
    assert a['ideal_complete_ionization_efficiency_ceiling']<.6<m['ideal_complete_ionization_efficiency_ceiling']
    assert chemistry_floor(4000)['ideal_complete_ionization_efficiency_ceiling']>m['ideal_complete_ionization_efficiency_ceiling']

def test_reference_mass_recovery_and_efficiency_penalty():
    r=read_result(SOURCE);a=screen(r,.6);b=screen(r,.3)
    assert a['paper_dry_kg']==pytest.approx(r['dry_kg'],rel=1e-12)
    assert a['paper_payoff_days']==pytest.approx(r['diagnostic_payoff_days'],rel=1e-12)
    assert b['electric_GJ']==2*a['electric_GJ']
    assert b['propellant_kg']==a['propellant_kg']
    assert b['paper_payoff_days']>a['paper_payoff_days']
    assert not b['accepted_cycle']
    assert screen(r,.3,retained_loss_fraction=0)['retained_heat_GJ']==0

def test_thruster_footprint_counts_modules_and_clearance():
    r=footprint(200000)
    assert r['modules']==3
    assert r['envelope_face_m2']>r['bare_face_m2']
