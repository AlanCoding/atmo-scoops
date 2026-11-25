"""Small SLSQP coordinator; finite-difference response map is explicit.

Each callback evaluates the real transient, not a surrogate payoff. The frozen
local Jacobian is an approximation whose prediction errors are saved. A bounded
failure leaves evidence and does not become a feasible/optimal result.
"""
import argparse,json,time,shutil,signal
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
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

def vector(row):return np.r_[row['days'],row['eq'],constraints(row)]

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
        dx=np.array(row['x'])-x0
        if np.count_nonzero(abs(dx)>1e-12)!=1 or abs(dx[i])<1e-12:raise ValueError('Expected one independent probe per coordinate')
        columns.append((vector(row)-f)/dx[i]);steps.append(dx[i])
    J=np.array(columns).T.copy(order='C')
    return dict(x0=x0.tolist(),f0=f.tolist(),jacobian=J.tolist(),steps=steps,
        closure_condition_number=float(np.linalg.cond(J[1:4,list(closure_columns)])),
        model_sha256=base['model_sha256'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--max-evaluations',type=int,default=8);p.add_argument('--map-only',action='store_true');p.add_argument('--use-map',action='store_true');p.add_argument('--guarded-closure',action='store_true');a=p.parse_args()
    folder=a.folder;load=lambda n:json.loads((folder/(n+'.json')).read_text())
    phase={'name':'preparation','x':None}
    def interrupted(signum,_):
        (folder/'external_interrupt.json').write_text(json.dumps(dict(signal=signum,phase=phase,kind='external termination; no physical infeasibility inference'),indent=2)+'\n')
        raise SystemExit(128+signum)
    signal.signal(signal.SIGTERM,interrupted)
    family=load('family');base=load('base');probes=[]
    if a.use_map:
        mapping=load('response')
        if mapping['model_sha256']!=model_hash() or mapping['x0']!=base['x'] or not np.allclose(mapping['f0'],vector(base),rtol=0,atol=1e-12):raise ValueError('Response provenance/origin mismatch')
    else:
        probes=[load('derivative_'+n) for n in ('batch','rack','mass','temperature')]
        mapping=response(base,probes,family.get('closure_columns',(0,2,3)));(folder/'response.json').write_text(json.dumps(mapping,indent=2)+'\n')
    if a.map_only:return
    source=read_result(family.get('source',SOURCE));x0=np.array(mapping['x0']);f0=np.array(mapping['f0']);J=np.array(mapping['jacobian']);rows=[]
    constraint_values=constraints
    result_vector=vector
    if a.guarded_closure:
        constraint_values=signed_fill
        result_vector=lambda row:np.r_[row['days'],row['eq'],signed_fill(row)]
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
    proposal=minimize(lambda x:predict(x)[0],x0,jac=lambda x:J[0].copy(),method='SLSQP',bounds=bounds,
        constraints=[dict(type='eq',fun=lambda x:predict(x)[1:4],jac=lambda x:J[1:4].copy()),
                     dict(type='ineq',fun=lambda x:predict(x)[4:],jac=lambda x:J[4:].copy())],options=dict(maxiter=30,ftol=1e-9))
    (folder/'proposal.json').write_text(json.dumps(dict(success=bool(proposal.success),x=proposal.x.tolist(),message=proposal.message,predicted=predict(proposal.x).tolist(),bounds=bounds.tolist()),indent=2)+'\n')
    if not proposal.success:raise RuntimeError('Local response map has no feasible proposal')
    started=time.monotonic()
    try:
        nonlinear_constraints=[dict(type='ineq',fun=lambda x:constraint_values(get(x)),jac=lambda x:J[4:].copy())]
        if not a.guarded_closure:
            nonlinear_constraints.insert(0,dict(type='eq',fun=lambda x:np.array(get(x)['eq']),jac=lambda x:J[1:4].copy()))
        sol=minimize(lambda x:get(x)['days'],proposal.x,jac=lambda x:J[0].copy(),method='SLSQP',bounds=bounds,
          constraints=nonlinear_constraints,
          options=dict(maxiter=6,ftol=.002))
        selected=get(sol.x)
        done=dict(success=bool(sol.success) and selected['feasible'],solver_success=bool(sol.success),status=int(sol.status),message=sol.message,nit=int(sol.nit),nfev=int(sol.nfev),days=selected['days'],x=sol.x.tolist(),bounds=bounds.tolist(),cycles=len(rows),seconds=time.monotonic()-started,
             bound_hits=[family['coords'][i] for i in range(4) if min(abs(sol.x[i]-bounds[i]))<1e-6],
             scope='Local SLSQP with full transient values and fixed measured Jacobian; not global optimality',model_sha256=model_hash())
        (folder/'selected_summary.json').write_text(json.dumps(selected,indent=2)+'\n')
        (folder/'selected_config.json').write_text(json.dumps(selected['inputs'],indent=2)+'\n')
        shutil.copyfile(folder/f'trajectory_{selected["key"]}.json.gz',folder/'selected.json.gz')
        done['prediction_error']=(result_vector(selected)-predict(sol.x)).tolist()
        done['constraint_form']='guarded_bands' if a.guarded_closure else 'exact_equalities_and_guarded_bands'
        done['signed_receiver_bands']=a.guarded_closure
        done['new_integrations']=sum(not r.get('cache_hit',False) for r in rows)
    except Exception as exc:done=dict(success=False,error=repr(exc),cycles=len(rows),seconds=time.monotonic()-started)
    (folder/'termination.json').write_text(json.dumps(done,indent=2)+'\n');print(json.dumps(done),flush=True)
    if not done['success']:raise SystemExit(1)
if __name__=='__main__':main()
