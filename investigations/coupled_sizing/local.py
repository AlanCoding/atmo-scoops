"""Small SLSQP coordinator; finite-difference response map is explicit.

Each callback evaluates the real transient, not a surrogate payoff. The frozen
local Jacobian is an approximation whose prediction errors are saved. A bounded
failure leaves evidence and does not become a feasible/optimal result.
"""
import argparse,json,time,shutil,signal,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import minimize,linprog
from investigations.coupled_sizing.evaluate import evaluate,model_hash
from investigations.coupled_sizing.compiler import SOURCE
from atmo_scoops.transient.io import read_result

def constraints(row):
    values=np.array(row['ineq'],float)
    for i,n in enumerate(row['inequality_names']):
        if n=='full_capture':values[i]/=.001
        elif n.startswith(('gas_reserve_species_kg:','gas_reserve_MJ:')):values[i]-=.5
        elif n=='receiver_fill_Pa':values[i]=1-abs(row['closure']['receiver_fill_Pa'])/25.
    return values

def vector(row):return np.r_[row.get('objective_days',row['days']),row['eq'],constraints(row)]
def objective(row):return row.get('objective_days',row['days'])

def scaled_problem(bounds,J):
    """Dimensionless trust-box coordinates; positive objective scaling only."""
    bounds=np.asarray(bounds,float)
    center=bounds.mean(axis=1);width=(bounds[:,1]-bounds[:,0])/2
    if np.any(width<=0):raise ValueError('Search coordinates require nonzero bounds')
    # Keep objective in days: SLSQP uses one ftol for objective and constraint
    # stopping tests. Rescaling only the objective would silently tighten the
    # independent constraint stopping tests when compensating its ftol.
    score_scale=1.
    return center,width,score_scale

def affine_proposal(x0,f0,J,bounds):
    """Solve the genuinely linear initialization problem as an LP.

    SLSQP's line search can fail on a feasible polytope when a thermal preference
    makes objective derivatives large. Positive rescaling preserves this LP's
    minimizer; neither physical constraints nor feasibility tolerances change.
    """
    scale=max(1.,float(np.max(np.abs(J[0]))))
    return linprog(J[0]/scale,A_ub=-J[4:],b_ub=f0[4:]-J[4:]@x0,
        A_eq=J[1:4],b_eq=J[1:4]@x0-f0[1:4],bounds=bounds,method='highs-ds',
        options=dict(primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9))

def signed_fill(row):
    """Equivalent receiver tolerance without an absolute-value kink.

    All other periodic constraints already have signed upper/lower rows. A
    frozen derivative of abs(fill error) changes meaning across zero; use the
    measured signed fill derivative for both sides instead.
    """
    values=constraints(row)
    i=row['inequality_names'].index('receiver_fill_Pa')
    residual=row['closure']['receiver_fill_Pa']/25.
    values[i]=1-residual
    return np.r_[values,1+residual]

def signed_fill_map(base,J):
    J=J.copy()
    i=4+base['inequality_names'].index('receiver_fill_Pa')
    J[i]=-4*J[1]  # signed root is expressed in 100 Pa units
    return np.vstack([J,4*J[1]])

def response(base,probes,closure_columns=(0,2,3)):
    x0=np.array(base['x']);f=vector(base);columns=[];steps=[]
    for i,row in enumerate(probes):
        if row.get('objective_signature','physical')!=base.get('objective_signature','physical'):raise ValueError('Objective/thermal-boundary provenance mismatch')
        dx=np.array(row['x'])-x0
        if np.count_nonzero(abs(dx)>1e-12)!=1 or abs(dx[i])<1e-12:raise ValueError('Expected one independent probe per coordinate')
        columns.append((vector(row)-f)/dx[i]);steps.append(dx[i])
    J=np.array(columns).T.copy(order='C')
    return dict(x0=x0.tolist(),f0=f.tolist(),jacobian=J.tolist(),steps=steps,
        closure_condition_number=float(np.linalg.cond(J[1:4,list(closure_columns)])),
        model_sha256=base['model_sha256'],objective_signature=base.get('objective_signature','physical'))

def main():
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--max-evaluations',type=int,default=8);p.add_argument('--map-only',action='store_true');p.add_argument('--proposal-only',action='store_true');p.add_argument('--use-map',action='store_true');p.add_argument('--guarded-closure',action='store_true');p.add_argument('--scaled-coordinates',action='store_true');p.add_argument('--ftol-days',type=float,default=.002);a=p.parse_args()
    if a.ftol_days<=0:p.error('--ftol-days must be positive')
    folder=a.folder;load=lambda n:json.loads((folder/(n+'.json')).read_text())
    policy=dict(max_evaluations=a.max_evaluations,ftol_days=a.ftol_days,
        guarded_closure=a.guarded_closure,scaled_coordinates=a.scaled_coordinates,
        physical_acceptance_unchanged=True,coordinator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (folder/'optimizer_policy.json').write_text(json.dumps(policy,indent=2)+'\n')
    phase={'name':'preparation','x':None}
    def interrupted(signum,_):
        (folder/'external_interrupt.json').write_text(json.dumps(dict(signal=signum,phase=phase,kind='external termination; no physical infeasibility inference'),indent=2)+'\n')
        raise SystemExit(128+signum)
    signal.signal(signal.SIGTERM,interrupted)
    family=load('family');base=load('base');probes=[]
    if a.use_map:
        mapping=load('response')
        if mapping['model_sha256']!=model_hash() or mapping.get('objective_signature','physical')!=base.get('objective_signature','physical') or mapping['x0']!=base['x'] or not np.allclose(mapping['f0'],vector(base),rtol=0,atol=1e-12):raise ValueError('Response provenance/origin mismatch')
    else:
        probes=[load('derivative_'+n) for n in ('batch','rack','mass','temperature')]
        mapping=response(base,probes,family.get('closure_columns',(0,2,3)));(folder/'response.json').write_text(json.dumps(mapping,indent=2)+'\n')
    if a.map_only:return
    source=read_result(family.get('source',SOURCE));x0=np.array(mapping['x0']);f0=np.array(mapping['f0']);J=np.array(mapping['jacobian']);rows=[]
    constraint_values=constraints
    result_vector=vector
    if a.guarded_closure:
        constraint_values=signed_fill
        result_vector=lambda row:np.r_[row.get('objective_days',row['days']),row['eq'],signed_fill(row)]
        f0=result_vector(base);J=signed_fill_map(base,J)
    # Declared local continuation box, not an engineering optimum search range.
    halfwidth=np.array([.015,.01,.05,.02]);bounds=np.array(family.get('bounds',np.array([x0-halfwidth,x0+halfwidth]).T.tolist()))
    cache={tuple(r['x']):r for r in [base,*probes]}
    def get(x):
        key=tuple(float(v) for v in x)
        if key not in cache:
            if len(rows)>=a.max_evaluations:raise RuntimeError('Explicit full-cycle evaluation budget reached')
            phase.update(name='forward_cycle',x=list(key))
            r=evaluate(source,family,x,folder)
            phase.update(name='optimizer',x=list(key))
            rows.append(r);cache[key]=r
            (folder/'local_evaluations.json').write_text(json.dumps(rows,indent=2)+'\n')
            print(json.dumps({k:r[k] for k in ('x','days','feasible','eq','seconds','error') if k in r}),flush=True)
            if 'error' in r:raise RuntimeError(r['error'])
        return cache[key]
    # An affine proposal costs no forward cycles and supplies a near-feasible
    # start. It is never reported as the nonlinear constrained result.
    predict=lambda x:f0+J@(x-x0)
    proposal=affine_proposal(x0,f0,J,bounds)
    (folder/'proposal.json').write_text(json.dumps(dict(success=bool(proposal.success),x=None if proposal.x is None else proposal.x.tolist(),message=proposal.message,predicted=None if proposal.x is None else predict(proposal.x).tolist(),bounds=bounds.tolist(),method='HiGHS dual-simplex LP; nonlinear values still require a full-cycle solve'),indent=2)+'\n')
    if not proposal.success:raise RuntimeError('Local response map has no feasible proposal')
    if a.proposal_only:return
    started=time.monotonic()
    try:
        center,width,score_scale=scaled_problem(bounds,J) if a.scaled_coordinates else (np.zeros(4),np.ones(4),1.)
        decode=lambda z:center+width*z
        nonlinear_constraints=[dict(type='ineq',fun=lambda z:constraint_values(get(decode(z))),jac=lambda z:J[4:]*width)]
        if not a.guarded_closure:
            nonlinear_constraints.insert(0,dict(type='eq',fun=lambda z:np.array(get(decode(z))['eq']),jac=lambda z:J[1:4]*width))
        sol=minimize(lambda z:objective(get(decode(z)))/score_scale,(proposal.x-center)/width,jac=lambda z:J[0]*width/score_scale,method='SLSQP',bounds=(bounds-center[:,None])/width[:,None],
          constraints=nonlinear_constraints,
          options=dict(maxiter=6,ftol=a.ftol_days/score_scale))
        sol.x=decode(sol.x)
        selected=get(sol.x)
        done=dict(success=bool(sol.success) and selected['feasible'],solver_success=bool(sol.success),status=int(sol.status),message=sol.message,nit=int(sol.nit),nfev=int(sol.nfev),days=selected['days'],x=sol.x.tolist(),bounds=bounds.tolist(),cycles=len(rows),seconds=time.monotonic()-started,
             bound_hits=[family['coords'][i] for i in range(4) if min(abs(sol.x[i]-bounds[i]))<1e-6],
             scope='Local SLSQP with full transient values and fixed measured Jacobian; not global optimality',model_sha256=model_hash())
        (folder/'selected_summary.json').write_text(json.dumps(selected,indent=2)+'\n')
        done['objective_days']=selected.get('objective_days',selected['days'])
        if 'edge_guard' in selected:done['edge_guard']=selected['edge_guard']
        (folder/'selected_config.json').write_text(json.dumps(selected['inputs'],indent=2)+'\n')
        shutil.copyfile(folder/f'trajectory_{selected["key"]}.json.gz',folder/'selected.json.gz')
        done['prediction_error']=(result_vector(selected)-predict(sol.x)).tolist()
        done['constraint_form']='guarded_bands' if a.guarded_closure else 'exact_equalities_and_guarded_bands'
        done['signed_receiver_bands']=a.guarded_closure
        done['new_integrations']=sum(not r.get('cache_hit',False) for r in rows)
        done['coordinate_scaling']=dict(enabled=a.scaled_coordinates,center=center.tolist(),halfwidth=width.tolist(),objective_scale=score_scale,objective_tolerance_days=a.ftol_days,physical_acceptance_unchanged=True)
    except Exception as exc:done=dict(success=False,error=repr(exc),cycles=len(rows),seconds=time.monotonic()-started)
    done['optimizer_policy']=policy
    (folder/'termination.json').write_text(json.dumps(done,indent=2)+'\n');print(json.dumps(done),flush=True)
    if not done['success']:raise SystemExit(1)
if __name__=='__main__':main()
