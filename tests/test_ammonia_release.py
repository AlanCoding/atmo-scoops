"""Guard the prior line-search derivative regression and publication accounting."""
import json
from pathlib import Path
import numpy as np
import pytest
from investigations.ammonia_fins.release import Forward,STEPS


def synthetic_forward():
    # No integration or multiprocessing: nonlinear response whose local slope
    # is known, plus an unrelated trial that must not mutate the active matrix.
    f=Forward.__new__(Forward);f.jac_key=None;f.jac_value=None;f.jacobians=[];f.persisted=None
    f.save=lambda:None
    f.records=lambda points,kind:[dict(x=np.asarray(x)) for x in points]
    f.values=lambda r:np.r_[np.dot(r['x'],r['x']),np.sin(r['x'])]
    return f


@pytest.mark.parametrize('free_apogee',[False,True])
def test_value_trials_do_not_corrupt_line_search_jacobian(free_apogee):
    f=synthetic_forward();x=np.array([5.,.8,.9,1.,335.,1.1,0.])
    perturb=np.array([.01,0,.15,0,-8.,-.2,.1])
    if free_apogee:
        x=np.r_[x,2000.];perturb=np.r_[perturb,-50.]
        f.steps=np.r_[STEPS,5.];f.bounds=np.vstack([f.bounds,[1000.,10000.]])
    J=f.jac(x).copy()
    f.fun(x+perturb)
    assert np.array_equal(f.jac(x),J)
    assert len(f.jacobians)==1
    y=x.copy();y[2]+=.1;Jnew=f.jac(y)
    assert len(f.jacobians)==2
    assert Jnew[0,2]-J[0,2]==pytest.approx(.2,abs=1e-6)
    assert J[0]==pytest.approx(2*x+f.steps,abs=1e-6)


def test_release_budget_and_mass_register_reconcile():
    r=json.loads(Path('investigations/ammonia_fins/publication.json').read_text())
    assert sum(r['mass_kg'].values())==pytest.approx(r['dry_kg'])
    assert sum(r['volume_m3'].values())==pytest.approx(r['internal_envelope_m3'])
    assert min(r['volume_m3'].values())>=0
    rows=r['axial_mass']['components'];total=sum(z['mass_kg'] for z in rows)
    assert total==pytest.approx(r['dry_kg']-r['mass_kg']['margin'])
    cm=sum(z['mass_kg']*z['center_m'] for z in rows)/total
    assert cm==pytest.approx(r['axial_mass']['dry_center_m'])
    assert abs(r['electrical_balance_error_MWh'])<.1
    assert r['admission_fraction']>=.999
    assert r['areas']['physical_m2']==pytest.approx(r['areas']['plant_m2']+r['areas']['fin_m2'])
    source=json.loads(Path(f"investigations/ammonia_fins/cycles/{r['source']}.json").read_text())
    assert source['feasible']
    assert r['model_sha256']==source['model_sha256']
    assert r['payoff_days']==source['operating_payoff_days']


def test_residual_cost_preserves_feasible_objective_and_gradient():
    from investigations.ammonia_fins.release import objective,objective_gradient
    v=np.array([453.,0.,0.,0.,.2,0.,1.])
    J=np.arange(21,dtype=float).reshape(7,3)/10
    assert objective(v)==pytest.approx(v[0]/10)
    assert objective_gradient(v,J)==pytest.approx(J[0]/10)
    # Off-closure derivatives include the residual cost, verified independently.
    v[1:4]=[.1,-.2,.3];v[4]=-.4;v[5]=.2
    eps=1e-6
    numeric=np.array([(objective(v+eps*J[:,i])-objective(v-eps*J[:,i]))/(2*eps) for i in range(3)])
    assert objective_gradient(v,J)==pytest.approx(numeric,abs=1e-7)
    assert objective(v)>v[0]/10
