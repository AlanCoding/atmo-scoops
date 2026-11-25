"""Retained coupled evidence, including failed candidates and outer closure."""
import json
from pathlib import Path
import numpy as np
import pytest
from investigations.model_evidence.archive import historical_check
from investigations.compressor_map.restore_resized import residual

ROOT = Path('results/transient/compressor_resized')


def read(name, file='summary.json'):
    return json.loads((ROOT / name / file).read_text())


def test_resized_history_is_intact_and_tighter_replay_agrees():
    names = ('full', '240', 'full_mass_probe', 'full_temperature_probe',
             'full_restored', 'full_restored_tight')
    for name in names:
        check = historical_check(str(ROOT / name),
            manifest_path='investigations/compressor_map/resized_evidence.json')
        assert check['forward_integrations'] == 1
        assert not check['qualified']  # Historical closure is not a calibrated machine.
        assert 'error' not in read(name)
    nominal, tight = (read(n) for n in names[-2:])
    assert nominal['feasible'] and tight['feasible']
    assert abs(nominal['operating_payoff_days'] - tight['operating_payoff_days']) < .001
    assert tight['capture_fraction'] > .999
    assert abs(tight['audits']['species_kg']) < 1e-7
    assert abs(tight['audits']['energy_MJ']) < 1e-5
    assert tight['bank_rows'] == [25, 45, 34, 30]
    assert abs(sum(tight['closure']['gas_reserve_species_kg'])) < .001


def test_outer_correction_reproduces_measured_jacobian_and_changes_only_initial_state():
    base, mass, temperature = (read(n) for n in ('full', 'full_mass_probe', 'full_temperature_probe'))
    correction = json.loads((ROOT / 'restoration.json').read_text())
    jac = np.column_stack(((residual(mass)-residual(base))/2,
                           residual(temperature)-residual(base)))
    assert jac == pytest.approx(np.asarray(correction['jacobian']))
    delta = np.linalg.solve(jac, -residual(base))
    assert delta == pytest.approx([correction['reserve_delta_kg'], correction['temperature_delta_K']])
    assert abs(delta[0]) < 5 and abs(delta[1]) < 2
    before, after = (read(n, 'input.json')['config'] for n in ('full', 'full_restored'))
    for key in ('gas_reserve_kg', 'gas_initial_K'):
        before['design'].pop(key); after['design'].pop(key)
    assert before == after
    assert not base['feasible'] and base['operating_payoff_days'] is None


def test_early_cutoff_failure_is_gas_feed_not_numerical_or_energy_shortage():
    r = read('240'); feed = read('240', 'feed_loss.json')
    assert r['capture_fraction'] > .999
    assert not r['feasible'] and r['operating_payoff_days'] is None
    assert r['closure']['receiver_fill_Pa'] < -50
    assert feed['minimum_feed_kg_s'] < feed['required_feed_kg_s']
    assert feed['SOC_at_shortfall_min'] > .6
    assert feed['unmet_energy_MJ'] > 200
    assert feed['thrust_relative'] < -1e-4
