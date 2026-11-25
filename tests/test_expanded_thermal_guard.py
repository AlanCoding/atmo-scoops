import json
from copy import deepcopy
from pathlib import Path
import pytest
import numpy as np
from investigations.coupled_sizing.local import response,vector
from investigations.front_rack_tip.guard import Boundary

def test_expanded_checkpoints_keep_policy_and_payoff_distinct():
    data=json.loads(Path('results/transient/expanded_guard/screen.json').read_text())
    for name in ('pressure','length','apogee'):
        a,b,c=data[name]['cases']
        assert a['physical_payoff_days']==b['physical_payoff_days']==c['physical_payoff_days']
        assert a['temperature_penalty_days']==0
        assert b['objective_days']>b['physical_payoff_days']
        assert b['conditional_candidate_feasible']
        assert not c['conditional_candidate_feasible']
        assert c['cycle_feasible'] and not c['flight_qualified']
        assert not any(x['design_version_promoted'] for x in (a,b,c))
        assert max(x['maximum_energy_residual_J'] for x in (a,b,c))<.1
    a,b=data['resolution']
    assert abs(a['temperature_margin_K']-b['temperature_margin_K'])<.03

def test_guard_requires_explicit_boundary_and_response_provenance():
    with pytest.raises(ValueError):Boundary(.1,'').validate()
    folder=Path('results/transient/map_validation/pressure1025')
    base=json.loads((folder/'base.json').read_text())
    probes=[json.loads((folder/f'derivative_{n}.json').read_text()) for n in ('batch','rack','mass','temperature')]
    scored=deepcopy(base);scored.update(objective_days=base['days']+5,objective_signature='conditional')
    assert vector(scored)[0]==base['days']+5
    with pytest.raises(ValueError,match='provenance'):response(scored,probes)

def test_steep_thermal_objective_has_a_feasible_linear_proposal():
    from investigations.coupled_sizing.local import affine_proposal,signed_fill_map,signed_fill
    p=Path('results/transient/expanded_guard/optimization')
    base=json.loads((p/'base.json').read_text());mapping=json.loads((p/'response.json').read_text());family=json.loads((p/'family.json').read_text())
    x=np.array(mapping['x0']);f=np.r_[base['objective_days'],base['eq'],signed_fill(base)]
    J=signed_fill_map(base,np.array(mapping['jacobian']))
    a=affine_proposal(x,f,J,family['bounds'])
    assert a.success
    pred=f+J@(a.x-x)
    assert max(abs(pred[1:4]))<1e-7
    assert min(pred[4:])>-1e-7
    # Scaling all objective coefficients cannot alter the feasible solution.
    J[0]*=1e6;b=affine_proposal(x,f,J,family['bounds'])
    assert b.success and a.x==pytest.approx(b.x,abs=1e-8)

def test_trust_box_scaling_preserves_linear_response():
    from investigations.coupled_sizing.local import scaled_problem
    bounds=np.array([[1.,1.02],[.99,1.01],[-.04,.03],[-.01,.02]])
    J=np.arange(20.).reshape(5,4)*300
    center,width,scale=scaled_problem(bounds,J)
    z=np.array([.3,-.2,.9,-.5]);x=center+width*z
    assert J@(x-center)==pytest.approx((J*width)@z)
    assert scale>0 and np.all(x>=bounds[:,0]) and np.all(x<=bounds[:,1])
    with pytest.raises(ValueError):scaled_problem([[0,0]]*4,J)

def test_guarded_checkpoint_has_independent_cycle_and_spatial_replays():
    from investigations.model_evidence.archive import historical_check
    p=Path('results/transient/expanded_guard/refreshed')
    verified=historical_check(str(p),manifest_path='investigations/front_rack_tip/checkpoint_manifest.json')
    assert verified['status']=='passed' and not verified['current_equation_replay']
    v=json.loads((p/'validation.json').read_text())
    assert abs(v['physical']['replay_difference_days'])<.001
    assert abs(v['fine_grid_edge_change_K'])<.05
    assert all(x['conditional_candidate_feasible'] for x in v['thermal_resolution'])
