"""Independent sensible-cylinder and moving-front limits, plus retained evidence."""
import json
from pathlib import Path
import numpy as np
import pytest
from scipy.special import jn_zeros
from investigations.pcm_accessibility.model import radial, stefan_elapsed_fraction

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'results/transient/pcm_accessibility'


def test_no_latent_heat_recovers_sensible_cylinder_solution():
    # Volume-mean Fourier/Bessel solution of an initially uniform cylinder.
    p = dict(radius=.01, density=2000., conductivity=.5, cp_s=1000.,
             cp_l=1000., latent=0., melt=400., cells=32)
    r = radial(**p, initial_h=-100000., boundary_temperature=lambda t: 500.,
               duration=80.)
    zeros = jn_zeros(0, 100)
    Fo = p['conductivity'] * 80 / (p['density'] * p['cp_s'] * p['radius']**2)
    exact = 500 - 200 * np.sum(4 / zeros**2 * np.exp(-zeros**2 * Fo))
    assert r['mean_K'][-1] == pytest.approx(exact, abs=.1)
    assert r['energy_error_J'] < 1e-6
    assert min(r['center_K']) >= 300 - 1e-8
    assert max(r['surface_cell_K']) <= 500 + 1e-8


def test_stefan_solution_and_saved_grid_convergence():
    assert stefan_elapsed_fraction(0.) == 0
    assert stefan_elapsed_fraction(1.) == 1
    assert stefan_elapsed_fraction(.8133) == pytest.approx(.5, abs=.001)
    errors = []
    for n in (16, 32, 64):
        r = json.loads((DATA / f'benchmark_{n}.json').read_text())
        errors.append(abs(r['relative_time_error']))
        assert r['result']['energy_error_J'] < 1e-5
    assert errors[2] < errors[1] < errors[0]
    assert errors[2] < .006
    # A resource-limited refinement is retained as such, never physical failure.
    assert 'TimeoutError' in json.loads((DATA / 'benchmark_128.json').read_text())['error']


def test_spatial_melting_and_cooling_preserve_energy():
    a = json.loads((DATA / 'nitrate_eutectic_4.5mm_32_520K.json').read_text())
    b = json.loads((DATA / 'nitrate_eutectic_4.5mm_64_520K.json').read_text())
    assert a['lumped_melt_fraction'] == 0
    assert b['peak_mean_melt_fraction'] == pytest.approx(.489, abs=.002)
    assert a['absorbed_core_J_kg'] == pytest.approx(b['absorbed_core_J_kg'], rel=.001)
    for r in (a, b):
        assert r['final_mean_melt_fraction'] == 0
        assert r['final_center_K'] == pytest.approx(300., abs=.001)
        assert r['hot']['energy_error_J'] < 1e-5
        assert r['cold']['energy_error_J'] < 1e-5
        hot = r['hot']['core_heat_J'][-1]
        cold = r['cold']['core_heat_J'][-1]
        assert hot + cold == pytest.approx(0., abs=.001)


def test_current_mixing_species_and_recycled_product_accounting():
    cases = [json.loads((ROOT / f'results/transient/cooling_options/mixing_{x}/summary.json').read_text())
             for x in ('0', '0.1')]
    for r in cases:
        assert r['hardware_equal']
        assert r['net_product_mass_check_kg'] == pytest.approx(r['net_liquid_kg'], abs=1e-6)
        assert r['audits']['species_kg'] < 1e-6
        assert r['audits']['energy_MJ'] < 1e-5
        assert r['injected_N2_kg'] == pytest.approx(r['ratio'] * r['incoming_kg'], abs=1e-6)
        assert r['minimum_liquid_N2_kg'] > 0
        assert r['audits']['forward_integrations'] == 1
    assert cases[0]['feasible']
    assert not cases[1]['feasible']
    assert cases[1]['operating_payoff_days'] is None
    assert cases[1]['maximum_rack_K'][0] < cases[0]['maximum_rack_K'][0]
    assert cases[1]['maximum_rack_K'][1] > cases[0]['maximum_rack_K'][1]
