import copy
import json
from pathlib import Path
import pytest
from investigations.reduced_optimization.run import config_at
from atmo_scoops.transient.reduced_coordinates import rack_allocation
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config

@pytest.fixture
def base():
 return json.loads(Path('results/transient/pressure_continuation/p105/selected_config.json').read_text())

def test_rack_coordinate_fixes_distribution_and_other_geometry(base):
 original=copy.deepcopy(base);c=config_at(base,[.95,0,0,0]);a=rack_allocation(base);b=rack_allocation(c)
 assert base==original
 assert b['total_kg']==pytest.approx(.95*a['total_kg'])
 assert b['fractions']==pytest.approx(a['fractions'])
 for key in ['plate_gap_m','plate_thickness_m','materials','rack_initial_K','receiver_fill_Pa','solar_area_m2']:
  assert c['design'][key]==base['design'][key]

def test_pressure_coordinate_charges_receiver_and_reserve_structure(base):
 low=config_at(base,[1,0,0,0,1]);high=config_at(base,[1,0,0,0,1.1])
 assert high['design']['receiver_fill_Pa']==pytest.approx(low['design']['receiver_fill_Pa']*1.1)
 assert high['design']['rated_pressure_Pa'][:-1]==low['design']['rated_pressure_Pa'][:-1]
 assert high['design']['rated_pressure_Pa'][-1]==pytest.approx(low['design']['rated_pressure_Pa'][-1]*1.1)
 hl=compile_hardware(*read_config(low));hh=compile_hardware(*read_config(high))
 assert hh['masses_kg']['pressure_vessels']>hl['masses_kg']['pressure_vessels']
 assert hh['gas_system']['shell_and_support_kg']>hl['gas_system']['shell_and_support_kg']
 assert hh['masses_kg']['racks']==hl['masses_kg']['racks']

def test_slsqp_uses_contiguous_objective_gradient():
 # A transposed finite-difference table has strided rows. The installed SLSQP
 # bridge reads such a gradient incorrectly; exercise the actual optimizer.
 import numpy as np
 from scipy.optimize import minimize
 from investigations.reduced_optimization.run import solver_jacobian
 j=solver_jacobian([[1., 2., 3.], [-2., 4., 5.]])
 assert j[0].flags.c_contiguous
 assert np.array_equal(j[0], [1., -2.])
 result=minimize(lambda x:x[0]-2*x[1], [0.,0.], jac=lambda x:j[0],
  method='SLSQP', bounds=[(-1.,1.),(-1.,1.)], options={'ftol':1e-10})
 assert result.success
 assert result.x==pytest.approx([-1.,1.])

def test_explicit_bounds_keep_warm_start_and_only_expand_requested_coordinates():
 from investigations.reduced_optimization.run import checked_bounds
 b=json.loads(Path('investigations/reduced_optimization/widened_bounds.json').read_text())
 old=json.loads(Path('results/transient/reduced_optimization/pressure/manifest.json').read_text())['bounds']
 x=json.loads(Path('results/transient/reduced_optimization/pressure/selected_summary.json').read_text())['x']
 assert checked_bounds(b,x)==b
 for i in (1,3,4):assert b[i]==old[i]
 for i in (0,2):assert b[i][0]<old[i][0] and b[i][1]>old[i][1]

@pytest.mark.parametrize('bounds,start', [([[1,0]],[.5]), ([[0,2]],[1]), ([[.5,2]],[3]), ([[.5,float('inf')]],[1])])
def test_invalid_search_bounds_fail_before_simulating(bounds,start):
 from investigations.reduced_optimization.run import checked_bounds
 with pytest.raises(ValueError):checked_bounds(bounds,start)

def test_propulsion_minimum_is_total_gas_not_smallest_species_or_liquid_surplus():
 from investigations.reduced_optimization.replay import propellant_inventory_metrics
 r=dict(time_s=[-100.,0.,100.],gas_reserve_species_kg=[[80,20,1],[60,30,2],[70,10,3]],margins={'reserve_kg':4})
 assert propellant_inventory_metrics(r)==dict(minimum_reserve_total_kg=83,minimum_reserve_time_s=100.)


def test_seed_restoration_uses_signed_bound_probes_and_preserves_design_axes():
    import numpy as np
    from investigations.reduced_optimization.restore_seed import correction
    x=np.array([1.,0.,0.,0.,1.]);f=np.array([.20,.002,.03])
    J=np.array([[0.,0.,5.,3.,-50.],[0.,0.,-4.,-1.,0.],[0.,0.,0.,-20.,0.]])
    bounds=[[.25,1.5],[-.5,.5],[-1.5,2.],[-.15,.15],[.9,1.]]
    manifest=dict(steps=[.0005,.005,.002,.002,.002],bounds=bounds,coordinates=list('abcde'))
    rows=[dict(x=x.tolist(),eq=f.tolist())]
    for i,h in enumerate(manifest['steps']):
        h=h if x[i]+h<=bounds[i][1] else -h
        z=x.copy();z[i]+=h;rows.append(dict(x=z.tolist(),eq=(f+J[:,i]*h).tolist()))
    result=correction(manifest,rows,fill_residual_Pa=22.)
    delta=np.array(result['after_x'])-x
    np.testing.assert_allclose(f+J@delta,[.22,0,0],atol=1e-12)
    np.testing.assert_array_equal(delta[:2],[0,0])
    assert result['signed_steps'][-1]<0


def test_saved_constrained_checkpoint_has_independent_feasible_replay():
    from investigations.model_evidence.archive import historical_check
    report=historical_check('results/transient/reduced_optimization/dynamic_skin_closed')
    assert report['status']=='passed'
    assert report['operating_payoff_days']==pytest.approx(279.0437067296)
    assert report['replay_change_days']<.005


def test_difference_probes_remain_in_narrow_bounds():
    import numpy as np
    from investigations.reduced_optimization.run import difference_steps
    x=np.array([1.,1.00001,0.5]);b=[[1.,1.00001],[1.,1.00001],[0.,1.]]
    h=difference_steps(x,[.1,.1,.1],b)
    assert h[0]>0 and h[1]<0 and h[2]==pytest.approx(.1)
    assert np.all(x+h>=np.array(b)[:,0]) and np.all(x+h<=np.array(b)[:,1])


def test_configuration_errors_are_logged_before_integration(tmp_path):
    from investigations.reduced_optimization.run import evaluate
    result=evaluate(({},[1,0,0,0],str(tmp_path)))
    assert 'error' in result and 'days' not in result
    assert list(tmp_path.glob('failed_*.json'))


def test_phase_deadline_stops_a_hung_process(tmp_path):
    import subprocess,sys,time
    from investigations.reduced_optimization.workflow import bounded_process
    started=time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        bounded_process([sys.executable,'-c','import time; time.sleep(30)'],.15,tmp_path/'timeout.log')
    assert time.monotonic()-started<3


def test_phase_failure_cannot_be_reported_as_success(tmp_path):
    import sys
    from investigations.reduced_optimization.workflow import bounded_process
    with pytest.raises(RuntimeError,match='exit code 3'):
        bounded_process([sys.executable,'-c','raise SystemExit(3)'],3,tmp_path/'failed.log')


def test_singular_restoration_is_diagnosed_without_forward_simulation():
    import numpy as np
    from investigations.reduced_optimization.restore_seed import correction
    x=np.array([1.,0.,0.,0.,1.]);steps=[.001]*5
    m=dict(steps=steps,bounds=[[.5,1.5],[-1,1],[-1,1],[-1,1],[.5,1.5]],coordinates=list('abcde'))
    rows=[dict(x=x.tolist(),eq=[0.,0.,0.])]
    for i,h in enumerate(steps):
        z=x.copy();z[i]+=h;rows.append(dict(x=z.tolist(),eq=[0.,0.,0.]))
    with pytest.raises(ValueError,match='ill-conditioned'):
        correction(m,rows)


def test_search_budget_stops_before_launching_gradient_batch(tmp_path,monkeypatch):
    import sys
    from investigations.reduced_optimization import run
    config=tmp_path/'base.json';config.write_text('{"design":{}}')
    out=tmp_path/'run';calls=[]
    def fake(task):
        _,x,_=task;calls.append(x)
        return dict(x=x,days=10.,eq=[0.,0.,0.],ineq=[1.],feasible=True,seconds=0.)
    monkeypatch.setattr(run,'evaluate',fake)
    monkeypatch.setattr(sys,'argv',['run','--config',str(config),'--output',str(out),'--max-evaluations','1'])
    with pytest.raises(SystemExit):run.main()
    termination=json.loads((out/'termination.json').read_text())
    assert len(calls)==1 and termination['cycles']==1
    assert not termination['success'] and 'evaluation_budget_exhausted' in termination['error']
