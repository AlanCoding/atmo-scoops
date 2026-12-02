"""SLSQP on real cycle values, with a declared measured local response matrix."""
import argparse,json,time
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import PchipInterpolator
from .run import HERE,evaluate
from investigations.length_sizing.provenance import equation_hash
from .probes import STEPS
from investigations.front_rack_tip.penalty import Policy,score


def values(row):
    c=np.array(row['constraints'],float)
    # Match the cycle's existing 1e-6 kg inventory roundoff tolerance. A liquid
    # tank starts empty: unshifted ~-1e-19 kg noise with ~1e-19 derivatives is
    # otherwise presented to SLSQP as an active, falsely directional boundary.
    # Physical inventories and the final full-cycle acceptance remain unchanged.
    c[row['constraint_names'].index('liquid_kg')]+=1e-6/100.
    i=row['constraint_names'].index('receiver_fill_Pa')
    e=row['closure']['receiver_fill_Pa']/50
    c[i]=1-e
    return np.r_[row['diagnostic_payoff_days'],row['eq'],c,1+e,
                  row['front_row']['policy']['limit_K']-row['front_row']['temperature_margin_K']]


def main():
    p=argparse.ArgumentParser();p.add_argument('--base',default='near_solution');p.add_argument('--probe-prefix',default='precise');p.add_argument('--max-evaluations',type=int,default=12);a=p.parse_args()
    base=json.loads((HERE/(a.base+'.json')).read_text())
    if not base['feasible']:raise ValueError('Require feasible cycle and front row before optimization')
    probes=[json.loads((HERE/f'{a.probe_prefix}{i}.json').read_text()) for i in range(5)]
    if any(r['model_sha256']!=equation_hash() for r in [base,*probes]):
        raise ValueError('Response evidence does not match current physical equations')
    for i,r in enumerate(probes):
        changed=np.flatnonzero(np.asarray(r['x'])!=np.asarray(base['x']))
        if list(changed)!=[i]:raise ValueError('Probe is not a single-coordinate perturbation')
    f0=values(base);x0=np.array(base['x']);J=np.column_stack([(values(r)-f0)/(r['x'][i]-x0[i]) for i,r in enumerate(probes)])
    bounds=np.array([[14.,15.],[x0[1]-.07,x0[1]+.07],[3.2,4.2],[x0[3]-.15,x0[3]+.15],[298.,330.]])
    center=bounds.mean(1);width=np.diff(bounds,axis=1).ravel()/2
    # Reuse the already measured thermal response to avoid repeatedly trying a
    # large step into the barrier. This proposes a starting point, never an
    # accepted design. Actual full cycles evaluate all final objective/constraints.
    coarse=[json.loads(p.read_text()) for p in sorted(HERE.glob('coarse_opt[0-9]*.json'))]
    measured={round(r['x'][2],5):1000-r['front_row']['temperature_margin_K'] for r in [base,probes[2],*coarse]}
    rr=np.array(sorted(measured));thermal=PchipInterpolator(rr,[measured[v] for v in rr])
    def tgradient(x):
        g=J[-1].copy();g[2]=thermal.derivative()(x[2]);return g
    row_index=4+base['constraint_names'].index('front_row_K')
    def cjac(z):
        x=center+width*z;B=J[4:-1].copy()
        B[row_index-4]=-tgradient(x)/100
        return B*width
    def proxy(z):
        x=center+width*z;v=f0+J@(x-x0)
        v[-1]=thermal(x[2]);v[row_index]=(1000-v[-1])/100
        return v
    def proxy_objective(z):
        v=proxy(z);return score(v[0],v[-1])['objective_days']/10
    def proxy_gradient(z):
        v=proxy(z);return (J[0]+score(v[0],v[-1])['penalty_derivative_days_K']*tgradient(center+width*z))*width/10
    proposal=minimize(proxy_objective,(x0-center)/width,jac=proxy_gradient,method='SLSQP',bounds=[(-1,1)]*5,
        constraints=[dict(type='eq',fun=lambda z:proxy(z)[1:4],jac=lambda z:J[1:4]*width),
                     dict(type='ineq',fun=lambda z:proxy(z)[4:-1],jac=cjac)],options=dict(maxiter=50,ftol=1e-8))
    if not proposal.success:raise RuntimeError('Cheap starting-point proposal did not converge')
    (HERE/'proposal.json').write_text(json.dumps(dict(scope='Starting-point proposal only; not a simulated design',
        x=(center+width*proposal.x).tolist(),rack_coordinates=rr.tolist(),row_temperatures_K=[measured[v] for v in rr],
        predicted_score_days=float(proposal.fun*10)),indent=2)+'\n')
    cache={tuple(r['x']):r for r in [base,*probes]};rows=[];start=time.monotonic()
    def get(z):
        x=center+width*z;key=tuple(float(v) for v in x)
        if key not in cache:
            if len(rows)>=a.max_evaluations:raise RuntimeError('Explicit full-cycle optimization budget reached')
            r=evaluate(x,f'opt{len(rows):02d}');rows.append(r);cache[key]=r
            if 'error' in r:raise RuntimeError(r['error'])
        return cache[key]
    def objective(z):return get(z)['objective_days']/10
    def gradient(z):
        r=get(z)
        return (J[0]+r['front_row']['penalty_derivative_days_K']*tgradient(center+width*z))*width/10
    def inequalities(z):return values(get(z))[4:-1]
    policy=dict(method='SLSQP; true forward-cycle values, measured local derivatives, measured monotone thermal derivative and analytic penalty chain rule',
                bounds=bounds.tolist(),coordinates=['L/D','batch ratio','total rack factor','reserve initial mass factor','reserve initial K'],
                maximum_new_cycles=a.max_evaluations,ftol_score_days=.02,objective_scale_days=10.,liquid_roundoff_tolerance_kg=1e-6,
                model_sha256=base['model_sha256'])
    (HERE/'optimizer_policy.json').write_text(json.dumps(policy,indent=2)+'\n')
    (HERE/'response.json').write_text(json.dumps(dict(x0=x0.tolist(),f0=f0.tolist(),jacobian=J.tolist()),indent=2)+'\n')
    try:
        sol=minimize(objective,proposal.x,jac=gradient,method='SLSQP',bounds=[(-1,1)]*5,
                     constraints=[dict(type='eq',fun=lambda z:np.array(get(z)['eq']),jac=lambda z:J[1:4]*width),
                                  dict(type='ineq',fun=inequalities,jac=cjac)],
                     options=dict(maxiter=10,ftol=.002))
        r=get(sol.x);x=center+width*sol.x
        done=dict(success=bool(sol.success and r['feasible']),solver_success=bool(sol.success),message=sol.message,
                  x=x.tolist(),iterations=int(sol.nit),cycles=len(rows),seconds=time.monotonic()-start,
                  physical_payoff_days=r['diagnostic_payoff_days'],objective_days=r['objective_days'],
                  front_row_K=1000-r['front_row']['temperature_margin_K'],
                  bound_hits=[policy['coordinates'][i] for i in range(5) if min(abs(x[i]-bounds[i]))<1e-5])
        (HERE/'selected.json').write_text(json.dumps(r,indent=2)+'\n')
    except Exception as exc:done=dict(success=False,error=repr(exc),cycles=len(rows),seconds=time.monotonic()-start)
    (HERE/'termination.json').write_text(json.dumps(done,indent=2)+'\n');print(json.dumps(done),flush=True)
if __name__=='__main__':main()
