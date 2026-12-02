"""Staged allocation followed by bounded full-cycle constrained optimization.

Only proposal models are cheap; every reported candidate runs one actual cycle.
Finite-difference response derivatives are measured once near the current seed.
"""
import argparse,json,time
from dataclasses import asdict
import numpy as np
from scipy.optimize import minimize
from .run import HERE,EVIDENCE,SOURCE,evaluate,build
from atmo_scoops.transient.ammonia_fins import FinLoop
from investigations.packing_9m.optimize import vector as prior_vector
from atmo_scoops.transient.plate_optimize import constraint_vector
STEPS=np.array([-.1,.003,.01,.01,.003,.2,.02,.05])
BOUNDS=np.array([[45,60],[4,7],[.5,1.5],[.35,2],[.7,1.5],[298,400],[.5,4.],[-3.,3.]])
NAMES=['L/D','batch scale','SiC mass factor','downstream mass factor','reserve mass factor','reserve initial K','cold radiator factor','receiver thermal initial offset K']


def configuration():
    p=HERE/'allocation.json'
    if p.exists():return json.loads(p.read_text())
    local=json.loads((HERE/'subsystem.json').read_text())['results']
    if not all(r['success'] and min(r['constraints'])>-1e-5 for r in local):raise ValueError('Subsystem sizing failed')
    old=json.loads(SOURCE.read_text())['x'];x=old[:3]+[3.]+old[3:]
    cfg,h,_=build(x)
    allocation=[r['M']/g['mass_kg']*3 for r,g in zip(local,h['geometry'][1:])]
    spec=FinLoop(inventory_per_metal=1.,inventory_factors=tuple(r['inventory'] for r in local),radiator_factors=tuple(r['rad']/.4 for r in local))
    result=dict(allocation=allocation,spec=asdict(spec),x=old[:3]+[1.]+old[3:]+[1.25,0.],variables=NAMES,
      scope='Independent thermal bank sizing fixes mass/radiator proportions; total downstream metal and radiator factors remain coupled variables')
    p.write_text(json.dumps(result,indent=2)+'\n');return result


def run(x,name,tight=False,nodes=6):
    a=configuration();return evaluate(x,name,spec=FinLoop(**a['spec']),allocation=a['allocation'],tight=tight,nodes=nodes)


def balanced_objective(r):
    liquid=r['net_liquid_kg'];retained=liquid+sum(r['closure']['gas_reserve_species_kg'])
    if retained<=0:raise ValueError('Nonpositive balanced inventory yield')
    return r['diagnostic_payoff_days']*liquid/retained


def vector(r):
    if r.get('error'):raise RuntimeError(r['error'])
    v=prior_vector(r,temperature_buffer_K=2.)
    # Equality-equivalent objective extension: do not reward borrowing
    # preloaded gas while testing off-closure candidates. Published payoff
    # remains actual new LIQUID; at reserve closure these are identical.
    v[0]=balanced_objective(r)
    names,_=constraint_vector(r)
    # Exact equalities already imply these bands. Linearizing both an
    # extensive band and a specific residual away from closure falsely
    # restricts q (product-rule terms differ). Keep composition independently.
    v[4+names.index('receiver_fill_Pa')]=1.
    v[4+len(names)]=1. # redundant opposite receiver-fill band
    residual=np.array(r['closure']['gas_reserve_species_kg'])
    composition=residual-np.array(r['inputs']['design']['gas_initial_fractions'])*sum(residual)
    for i,delta in enumerate(composition):
        v[4+names.index(f'gas_reserve_species_kg:{i}:upper')]=1-delta/.1
        v[4+names.index(f'gas_reserve_species_kg:{i}:lower')]=1+delta/.1
    for suffix in ('upper','lower'):v[4+names.index('gas_reserve_MJ:0:'+suffix)]=1.
    for key,scale in [('cooling_material_K',100),('cooling_liquid_K',50),('cooling_boiling_K',50),('cooling_property_MJ',100),('cooling_pump_W',10000)]:
        v[4+names.index(key)]/=scale
    more=[]
    for z in r['cooling_assessment']['drift']:
        for delta,tol in [*[(x,.45) for x in z['solid_cell_K']],(z['local_K'],.09),(z['remote_K'],.09)]:more.extend([1-delta/tol,1+delta/tol])
    return np.r_[v,more,(545-np.array(r['spatial_peak_K']))/100]


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seed','probe','optimize','tight']);p.add_argument('--base',default='seed');p.add_argument('--prefix',default='p');p.add_argument('--index',type=int);p.add_argument('--label',default='coupled');p.add_argument('--nodes',type=int,default=6);p.add_argument('--max-cycles',type=int,default=12);p.add_argument('--proposal-only',action='store_true');p.add_argument('--anchor');p.add_argument('--secant',action='store_true');p.add_argument('--ftol',type=float,default=.03);p.add_argument('--extra-response');a=p.parse_args()
    if a.action=='seed':run(configuration()['x'],a.base);return
    if a.action=='tight':
        r=json.loads((HERE/(a.label+'_selected.json')).read_text());run(r['x'],a.label+'_tight'+str(a.nodes),tight=True,nodes=a.nodes);return
    base=json.loads((EVIDENCE/(a.base+'.json')).read_text());x0=np.array(list(base['x'])+[0.]*(8-len(base['x'])));v0=vector(base)
    if a.action=='probe':
        saved=EVIDENCE/f'{a.prefix}_{a.index}.json'
        if saved.exists():x=np.array(json.loads(saved.read_text())['x'])
        else:x=x0.copy();x[a.index]+=STEPS[a.index]
        run(x,f'{a.prefix}_{a.index}');return
    probes=[json.loads((EVIDENCE/f'{a.prefix}_{i}.json').read_text()) for i in range(8)]
    if any(r['model_sha256']!=base['model_sha256'] for r in probes):raise ValueError('Mismatched equations')
    X=np.column_stack([np.array(r['x'])-x0 for r in probes]);F=np.column_stack([vector(r)-v0 for r in probes])
    J=np.linalg.solve(X.T,F.T).T
    bounds=BOUNDS.copy()
    if a.label.startswith('restore'):bounds[3]=[.85,1.15];bounds[6]=[1.1,2.5];bounds[7]=[-2,2]
    center=bounds.mean(1);width=np.diff(bounds,axis=1).ravel()/2
    if a.anchor:
        anchored=json.loads((HERE/(a.anchor+'_selected.json')).read_text())
        if not anchored['feasible']:raise ValueError('Anchor must be feasible')
        dx=np.array(anchored['x'])-x0;dv=vector(anchored)-v0;denom=sum((dx/width)**2)
        if denom>1e-20:J+=np.outer(dv-J@dx,dx/width**2)/denom
        base=anchored;x0=np.array(base['x']);v0=vector(base)
    if a.extra_response:
        other=json.loads((EVIDENCE/(a.extra_response+'.json')).read_text());dx=np.array(other['x'])-x0;dv=vector(other)-v0
        denom=sum((dx/width)**2)
        if denom>1e-20:J+=np.outer(dv-J@dx,dx/width**2)/denom
    def proxy(z):return v0+J@(center+width*z-x0)
    jac=J*width
    # All physical packing requirements stay in build(); exact front hatch gate.
    spec=configuration();cfg,h,_=build(x0,FinLoop(**spec['spec']),allocation=spec['allocation'])
    available=cfg['design']['stage_hatch_buffer_m']*np.pi*cfg['design']['bore_m']**2/4*cfg['capabilities']['fill_fraction']
    maximum=x0[1]*x0[2]*available/max(h['stage_packing']['front_mechanisms_m3'])*(1-1e-8)
    def pack(z):
        x=center+width*z;return (maximum-x[1]*x[2])/maximum
    def packjac(z):
        x=center+width*z;return np.array([0,-x[2],-x[1],0,0,0,0,0])*width/maximum
    def constraints(fun):return [dict(type='eq',fun=lambda z:fun(z)[1:4],jac=lambda z:jac[1:4]),dict(type='ineq',fun=lambda z:fun(z)[4:],jac=lambda z:jac[4:]),dict(type='ineq',fun=pack,jac=packjac)]
    proposal=minimize(lambda z:proxy(z)[0]/10,(x0-center)/width,jac=lambda z:jac[0]/10,method='SLSQP',bounds=[(-1,1)]*8,constraints=constraints(proxy),options=dict(maxiter=100,ftol=1e-8))
    singular=np.linalg.svd(jac[1:4],compute_uv=False)
    policy=dict(objective_extension='liquid plus reserve mass drift; equivalent at closure; final payoff credits liquid only',extra_response=a.extra_response,full_cycle_ftol=a.ftol,anchor=a.anchor,secant_updates=a.secant,equality_singular_values=singular.tolist(),equality_condition=float(singular[0]/singular[-1]),variables=NAMES,bounds=bounds.tolist(),steps=STEPS.tolist(),base=a.base,probes=a.prefix,model_sha256=base['model_sha256'],proposal_success=bool(proposal.success),proposal_message=proposal.message,proposal_x=(center+width*proposal.x).tolist(),proposal_eq=proxy(proposal.x)[1:4].tolist(),proposal_min=float(min(proxy(proposal.x)[4:])),method='Full-cycle SLSQP with locally measured derivative matrix',maximum_batch_times_SiC=maximum)
    (HERE/(a.label+'_policy.json')).write_text(json.dumps(policy,indent=2)+'\n')
    (HERE/(a.label+'_response.json')).write_text(json.dumps(dict(x=x0.tolist(),values=v0.tolist(),jacobian=J.tolist()),indent=2)+'\n')
    if not proposal.success:raise RuntimeError(proposal.message)
    if a.proposal_only:print(policy,flush=True);return
    rows=[];cache={tuple(x0):base};started=time.monotonic();last_z=(x0-center)/width;last_v=v0.copy()
    def actual(z):
        nonlocal last_z,last_v
        x=center+width*z;key=tuple(x)
        if key not in cache:
            if len(rows)>=a.max_cycles:raise RuntimeError('Bounded full-cycle budget exhausted')
            r=run(x,f'{a.label}_{len(rows):02d}');rows.append(r);cache[key]=r
        value=vector(cache[key])
        if a.secant:
            dz=z-last_z;denom=dz@dz
            if denom>1e-16:jac[:]+=np.outer(value-last_v-jac@dz,dz)/denom
            last_z=z.copy();last_v=value.copy()
        return value
    sol=minimize(lambda z:actual(z)[0]/10,proposal.x,jac=lambda z:jac[0]/10,method='SLSQP',bounds=[(-1,1)]*8,constraints=constraints(actual),options=dict(maxiter=a.max_cycles,ftol=a.ftol))
    actual(sol.x);r=cache[tuple(center+width*sol.x)];x=np.array(r['x'])
    end=dict(success=bool(sol.success and r['feasible']),solver_success=bool(sol.success),message=sol.message,iterations=sol.nit,cycles=len(rows),seconds=time.monotonic()-started,x=x.tolist(),days=r['diagnostic_payoff_days'],bound_hits=[NAMES[i] for i in range(8) if min(abs(x[i]-bounds[i]))<1e-5],min_inequality=float(min(vector(r)[4:])))
    (HERE/(a.label+'_termination.json')).write_text(json.dumps(end,indent=2)+'\n');(HERE/(a.label+'_selected.json')).write_text(json.dumps(r,indent=2)+'\n');print(end,flush=True)

if __name__=='__main__':main()
