"""Local constrained refinement at the measured complete-collection boundary."""
import argparse,json,time
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import PchipInterpolator
from .search import HERE,evaluate,values

STEPS=np.array([-.02,.001,.01,.002,.1])


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['probe','optimize','tight']);p.add_argument('--index',type=int)
    p.add_argument('--base',default='bracket_3.0');p.add_argument('--prefix',default='boundary_probe');p.add_argument('--step-scale',type=float,default=1.);p.add_argument('--label',default='final');p.add_argument('--response-curve',action='store_true');a=p.parse_args()
    base=json.loads((HERE/(a.base+'.json')).read_text());x0=np.array(base['x']);steps=STEPS*a.step_scale
    if a.action=='probe':
        x=x0.copy();x[a.index]+=steps[a.index];evaluate(x,f'{a.prefix}{a.index}');return
    if a.action=='tight':
        r=json.loads((HERE/'selected.json').read_text());evaluate(r['x'],'tight',True);return
    probes=[json.loads((HERE/f'{a.prefix}{i}.json').read_text()) for i in range(5)]
    def v(r):
        x=values(r)
        # An additional 0.001 percentage-point admission margin avoids claiming
        # a tighter-replay crossing as an accepted boundary result.
        from atmo_scoops.transient.plate_optimize import constraint_vector
        names,_=constraint_vector(r)
        x[4+names.index('full_capture')]-=.01
        return x
    f0=v(base);J=np.column_stack([(v(r)-f0)/steps[i] for i,r in enumerate(probes)])
    bounds=np.array([[14,15],[.94,1.01],[2.9,3.15],[1.1,1.23],[310,330.]])
    center=bounds.mean(1);width=np.diff(bounds,axis=1).ravel()/2
    curve=None;curve_rows=[]
    if a.response_curve:
        curve_rows=[json.loads((HERE/f'bracket_{n}.json').read_text()) for n in ('2.8','3.0','3.04','3.08')]
        curve_rows.append(json.loads((HERE/'opt01.json').read_text()))
        curve_rows.append(json.loads((HERE/'final02.json').read_text()))
        curve_rows.sort(key=lambda r:r['x'][2])
        correction=[v(r)-f0-J@(np.array(r['x'])-x0) for r in curve_rows]
        curve=PchipInterpolator([r['x'][2] for r in curve_rows],correction,axis=0)
    def proxy(z):
        x=center+width*z
        return f0+J@(x-x0)+(curve(x[2]) if curve is not None else 0)
    def jac(z):
        x=center+width*z;A=J.copy()
        if curve is not None:A[:,2]+=curve.derivative()(x[2])
        return A*width
    proposal=minimize(lambda z:proxy(z)[0]/10,(x0-center)/width,jac=lambda z:jac(z)[0]/10,
        method='SLSQP',bounds=[(-1,1)]*5,
        constraints=[dict(type='eq',fun=lambda z:proxy(z)[1:4],jac=lambda z:jac(z)[1:4]),
                     dict(type='ineq',fun=lambda z:proxy(z)[4:],jac=lambda z:jac(z)[4:])],options=dict(maxiter=30,ftol=1e-8))
    if not proposal.success:raise ValueError('Linear initial proposal failed')
    cache={tuple(r['x']):r for r in [base,*probes]};rows=[];start=time.monotonic()
    def get(z):
        x=center+width*z;key=tuple(x)
        if key not in cache:
            if len(rows)>=8:raise RuntimeError('Eight-cycle local refinement budget reached')
            r=evaluate(x,f'{a.label}{len(rows):02d}');rows.append(r);cache[key]=r
        return cache[key]
    policy=dict(method='SLSQP on actual cycle values with refreshed measured local derivatives',bounds=bounds.tolist(),
        variables=['L/D','batch scale','total rack factor','initial reserve mass factor','initial reserve K'],
        front_row_guard=False,bulk_material_limits=True,minimum_admission_fraction=.99901,
        maximum_new_cycles=8,objective_scale_days=10,ftol_score_days=.02,
        proposal_x=(center+width*proposal.x).tolist(),base=a.base,probe_prefix=a.prefix,step_scale=a.step_scale,
        measured_rack_response=a.response_curve,response_rack_values=[r['x'][2] for r in curve_rows],model_sha256=base['model_sha256'])
    (HERE/(a.label+'_policy.json')).write_text(json.dumps(policy,indent=2)+'\n')
    (HERE/(a.label+'_response.json')).write_text(json.dumps(dict(x=x0.tolist(),values=f0.tolist(),jacobian=J.tolist()),indent=2)+'\n')
    sol=minimize(lambda z:v(get(z))[0]/10,proposal.x,jac=lambda z:jac(z)[0]/10,method='SLSQP',bounds=[(-1,1)]*5,
        constraints=[dict(type='eq',fun=lambda z:v(get(z))[1:4],jac=lambda z:jac(z)[1:4]),
                     dict(type='ineq',fun=lambda z:v(get(z))[4:],jac=lambda z:jac(z)[4:])],options=dict(maxiter=8,ftol=.002))
    r=get(sol.x);x=center+width*sol.x
    done=dict(success=bool(sol.success and r['feasible']),solver_success=bool(sol.success),message=sol.message,
        iterations=int(sol.nit),cycles=len(rows),seconds=time.monotonic()-start,x=x.tolist(),payoff_days=r['diagnostic_payoff_days'],
        bound_hits=[policy['variables'][i] for i in range(5) if min(abs(x[i]-bounds[i]))<1e-5])
    (HERE/'selected.json').write_text(json.dumps(r,indent=2)+'\n')
    (HERE/'termination.json').write_text(json.dumps(done,indent=2)+'\n');print(done,flush=True)


if __name__=='__main__':main()
