import numpy as np
import pytest
from scipy.integrate import solve_ivp
from atmo_scoops.transient.jacobian import BoundedJacobian


def test_stiff_physical_state_and_passive_ledgers_match_analytic_solution():
    def rhs(t,y):
        assert np.all(np.isfinite(y))
        return np.array([-1e4*(y[0]-np.cos(t))-np.sin(t),0.,y[0],1.])
    jac=BoundedJacobian(rhs,2,1e-10)
    r=solve_ivp(rhs,(0,2),[1.,0.,0.,0.],method='BDF',jac=jac,rtol=1e-8,atol=1e-10)
    assert r.success
    np.testing.assert_allclose(r.y[:,-1],[np.cos(2),0,np.sin(2),2],rtol=1e-7,atol=1e-8)
    assert jac.skipped>0


def test_inactive_factor_is_bounded_and_activation_retains_derivative():
    def rhs(t,y):return np.array([1.,max(0.,y[1]-1),y[0]])
    jac=BoundedJacobian(rhs,2,1e-10);y=np.array([1.,0.,0.])
    for _ in range(400):assert np.all(np.isfinite(jac(0.,y)))
    assert np.max(jac.factor)<=1e-4 and jac.capped>0
    y[1]=2.;j=jac(0.,y)
    assert j[1,1]==pytest.approx(1.,rel=1e-8)
    assert j[2,0]==pytest.approx(1.,rel=1e-8)
    assert np.all(j[:,2]==0.)


def test_archived_pressure_trial_does_not_claim_feasible_payoff():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    check=historical_check('results/transient/slit_tail',
        manifest_path='investigations/slit_tail/evidence.json')
    assert check['pressure_nominal_completed'] and not check['pressure_nominal_feasible']
    assert not check['tight_pressure_completed']
    r=json.loads(Path('investigations/slit_tail/results.json').read_text())['cases']
    assert r['fixed_air_pressure_1e-08']['operating_payoff_days'] is None
    assert 'error' in r['fixed_air_pressure_2e-09']
    assert 'error' in r['fixed_air_pressure_5e-09']
    assert r['fixed_air_power_only_2e-09']['feasible']
