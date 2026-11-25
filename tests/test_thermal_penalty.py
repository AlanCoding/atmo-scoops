import numpy as np
import pytest
from investigations.front_rack_tip.penalty import score,Policy

def test_score_keeps_physical_payoff_and_hard_constraint_separate():
    a=score(279.,950.)
    assert a['physical_payoff_days']==279 and a['objective_days']==280
    assert a['temperature_margin_K']==50 and a['thermal_feasible']
    for T in (1000.,1100.,2400.):
        b=score(279.,T)
        assert not b['thermal_feasible'] and np.isfinite(b['objective_days'])

def test_onset_and_near_limit_are_continuous_and_monotonic():
    assert score(279.,899.)['temperature_penalty_days']==0
    assert score(279.,900.)['penalty_derivative_days_K']==0
    values=[score(279.,t)['objective_days'] for t in [900,950,990,999,999.99,1000,1001]]
    assert np.all(np.diff(values)>0)
    cut=999.99
    a=score(279.,cut-1e-8);b=score(279.,cut+1e-8)
    assert a['penalty_derivative_days_K']==pytest.approx(b['penalty_derivative_days_K'],rel=1e-5)

@pytest.mark.parametrize('policy',[Policy(1000,900),Policy(weight_days=0),Policy(limit_K=float('nan'))])
def test_invalid_policy_fails_explicitly(policy):
    with pytest.raises(ValueError):score(279,950,policy)
