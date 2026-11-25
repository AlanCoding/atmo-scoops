from copy import deepcopy
import json
from pathlib import Path
import pytest
from atmo_scoops.transient.io import read_result
from investigations.design_worksheet.worksheet import build,register

@pytest.fixture(scope='module')
def current():
    return read_result('results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz')

def test_complete_current_ledgers_and_export(current):
    config,report=build(current['inputs'],cycle=current)
    assert config==current['inputs']
    assert report['forward_integrations']==0
    assert sum(report['mass_kg'].values())==pytest.approx(current['dry_kg'])
    assert abs(report['volume']['sum_residual_m3'])<1e-6
    assert report['cycle']['operating_payoff_days']==pytest.approx(current['operating_payoff_days'])
    assert not report['cycle']['failed_constraints']
    assert abs(report['cycle']['energy']['sampled_electrical_residual_MWh'])<.001
    assert report['cycle']['energy']['thrust_boundary_correction_MWh']>.03
    assert report['geometry']['reserve_depth_m']==125  # retained input, never silently resized

def test_published_baseline_reconstructs_without_transient_run():
    r=read_result('results/transient/valve_restore/selected_refined.json.gz')
    _,report=build(r['inputs'],cycle=r)
    assert report['cycle']['operating_payoff_days']==pytest.approx(306.398724113)
    assert abs(report['volume']['sum_residual_m3'])<1e-6
    # Saved-history quadrature is not the integrated conservation test.
    assert report['cycle']['audits']['energy_MJ']<.01
    assert report['cycle']['energy']['sampled_electrical_residual_MWh']==pytest.approx(-.00107416326,abs=1e-8)

def test_mismatched_cycle_cannot_supply_optimistic_budgets(current):
    config=deepcopy(current['inputs']);config['design']['solar_area_m2']*=1.1
    with pytest.raises(ValueError,match='Cycle/config mismatch'):
        build(config,cycle=current)

def test_register_covers_all_inputs_and_marks_inactive_reserve_hardware(current):
    rows=register(current['inputs'])
    expected={f'{section}.{key}' for section,values in current['inputs'].items() for key in values}
    assert {r['name'].split('[')[0] for r in rows}==expected
    assert next(r for r in rows if r['name']=='design.gas_fill_motor_MW')['role'].startswith('inactive')

def test_config_only_export_never_claims_payoff_or_closure(current):
    config,report=build(current['inputs'])
    assert report['cycle'] is None
    assert 'operating_payoff_days' not in report
    assert report['incident_kg']>0
