import numpy as np
import pytest
from scipy.optimize import minimize_scalar
from investigations.compressor_map.envelope import required_displacement


def test_single_state_continuous_material_minimum_has_analytic_solution():
    # For structural mass proportional to displacement times head, dM/dH=0
    # gives H=sqrt(3)w and S=1.5Q. This independent result checks the trade.
    q, w = 12., 170000.
    f = lambda head: head * required_displacement(q, w, head)
    r = minimize_scalar(f, bounds=(1.001*w, 10*w), method='bounded')
    assert r.success
    assert r.x == pytest.approx(np.sqrt(3)*w, rel=1e-6)
    assert required_displacement(q, w, r.x) == pytest.approx(1.5*q, rel=1e-6)


def test_full_envelope_respects_different_flow_and_work_peak_times():
    q = np.array([0., 3., 17., 5.]); w = np.array([1e9, 9., 2., 4.])
    S = required_displacement(q, w, 10.)
    assert np.all(S * (1 - (w[1:]/10)**2) >= q[1:]-1e-12)
    assert np.isinf(required_displacement(q, w, 9.))
    assert required_displacement([0], [1e9], 1.) == 0


def test_cutoff_evidence_keeps_failed_periodicity_separate_from_capture():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    folder='results/transient/compressor_cutoff/240s'
    v=historical_check(folder,manifest_path='investigations/compressor_map/cutoff_evidence.json')
    assert not v['feasible'] and v['forward_integrations']==1
    r=json.loads(Path(folder,'summary.json').read_text())
    assert r['hardware_equal'] and r['capture_fraction']>.999
    assert r['margins']['periodic']<0 and r['operating_payoff_days'] is None
