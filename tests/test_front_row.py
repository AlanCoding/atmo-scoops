from copy import deepcopy
import pytest
from atmo_scoops.transient.plates import geometry
from atmo_scoops.transient.front_row import row_geometry,heat_rate


def bank():
    g=geometry(20.,4.,.001,.02,3210.)
    g.update(row_count=4,thermal_model='offset_equivalent')
    return g


def test_first_row_has_physical_mass_area_and_gap():
    g=bank();before=deepcopy(g);r=row_geometry(g)
    assert r['mass_kg']==g['mass_kg']/4
    assert r['wetted_m2']==g['wetted_m2']/4
    assert r['rack_depth_m']==1
    assert r['gap_m']==g['gap_m']
    assert r['row_count']==1
    assert g==before


def test_convection_is_bounded_by_incoming_enthalpy_and_vanishes_without_flow():
    g=row_geometry(bank())
    assert heat_rate(300,0,5500,31e6,1500,400,200,g)[0]==0
    q,e,h=heat_rate(300,1,5500,31e6,1500,400,200,g)
    assert 0<q<31e6
    assert 0<e<1 and h>0
    larger=deepcopy(g);larger['wetted_m2']*=2
    assert heat_rate(300,1,5500,31e6,1500,400,200,larger)[0]>q
    assert heat_rate(5500,1,5500,31e6,1500,400,200,g)[0]==0


def test_pressure_changes_heat_transfer_not_an_assigned_heat_fraction():
    g=row_geometry(bank())
    low=heat_rate(300,1,5500,31e6,1500,400,.01,g)
    high=heat_rate(300,1,5500,31e6,1500,400,200,g)
    assert high[0]>low[0]
    assert high[2]>low[2]


def test_diagnostic_is_independent_and_time_resolved():
    import hashlib,json
    from investigations.model_evidence.fixtures import read_regression
    from atmo_scoops.transient.front_row import evaluate
    r=read_regression('investigations/diameter_length/source.fixture.json.gz')
    before=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
    a=evaluate(r,1.);b=evaluate(r,.5)
    assert not a['thermal_feasible']
    assert a['row_mass_kg']==pytest.approx(r['hardware']['geometry'][0]['mass_kg']/4)
    assert a['equilibrium_enthalpy_error_J_kg']<1
    assert abs(a['temperature_margin_K']-b['temperature_margin_K'])<.1
    assert before==hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
