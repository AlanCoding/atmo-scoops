"""Release search: fresh Jacobians, immutable line-search derivatives, fixed length.

Actual cycle values govern every objective and constraint. Probe cycles are
independent processes. Scratch trajectories/records stay outside version control.
"""
import argparse,hashlib,json,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import minimize
from atmo_scoops.transient.ammonia_fins import FinLoop
from .run import HERE,build,equation_hash
from .search import vector,NAMES,BOUNDS
from .layout import check

LOCAL=Path('.local-artifacts/ammonia_fins/release')
STEPS=np.array([.003,.005,.005,.003,.05,.01,.01])
SCALE=np.array([.1,.05,.3,.1,15.,.4,.3])
TRUST=np.array([.03,.02,.15,.03,5.,.15,.1])
RESIDUAL_WEIGHT=.1


def objective(v):
    """Same payoff and gradient on the feasible set; restore feasibility off it."""
    residual=np.r_[v[1:4],np.minimum(v[4:],0.)]
    return v[0]/10+RESIDUAL_WEIGHT*np.dot(residual,residual)


def objective_gradient(v,J):
    residual=np.r_[v[1:4],np.minimum(v[4:],0.)]
    return J[0]/10+2*RESIDUAL_WEIGHT*residual@J[1:]


def worker(job):
    x,name,loop,allocation,local,integrator=job
    from . import run as runner
    runner.EVIDENCE=Path(local)/'cycles';runner.EVIDENCE.mkdir(parents=True,exist_ok=True)
    return runner.evaluate([60.,*x],name,spec=FinLoop(**loop),allocation=allocation,integrator=integrator,save_history=False)


class Forward:
    steps=STEPS
    bounds=BOUNDS[1:]
    def __init__(self,base,budget,workers,local=LOCAL,jacobian_cache=None):
        self.local=Path(local)
        if len(base['x'])==9:
            self.steps=np.r_[STEPS,5.];self.bounds=np.vstack([BOUNDS[1:],[1000.,10000.]])
        self.base=base;self.budget=budget;self.cache={tuple(base['x'][1:]):base}
        self.cache_names={tuple(base['x'][1:]):'release_start'};self.seen=set();self.validated_keys=set()
        for path in sorted((self.local/'cycles').glob('*.json')):
            old=json.loads(path.read_text())
            if old.get('error') or old.get('model_sha256')!=base['model_sha256'] or old.get('loop')!=base['loop'] or old.get('allocation')!=base['allocation'] or old.get('nodes')!=6 or len(old.get('x',[]))!=len(base['x']):continue
            key=tuple(old['x'][1:]);self.cache[key]=old;self.cache_names[key]=path.stem
        self.trace=[];self.jacobians=[];self.sequence=0;self.pool=ProcessPoolExecutor(max_workers=workers)
        self.start=time.monotonic();self.jac_key=None;self.jac_value=None
        cfg,h,_=build(base['x'],FinLoop(**base['loop']),allocation=base['allocation'])
        available=cfg['design']['stage_hatch_buffer_m']*np.pi*cfg['design']['bore_m']**2/4*cfg['capabilities']['fill_fraction']
        self.max_front=base['x'][1]*base['x'][2]*available/max(h['stage_packing']['front_mechanisms_m3'])*(1-1e-8)
        self.persisted=None
        if jacobian_cache is not None:
            from investigations.jacobian_reuse.cache import ExactJacobians,implementation_identity,output_names
            context=dict(implementation=implementation_identity(),outputs=output_names(base),
                output_units=['day','normalized PV','kg / batch factor','MJ / batch factor']+['normalized margin']*(len(self.values(base))-4),
                normalization='Exact search.vector / packing_9m.optimize.vector / row_thickness.search.values / constraint_vector source identities',
                coordinate_names=NAMES[1:]+(['apogee km'] if len(base['x'])==9 else []),
                coordinate_units=['factor','factor','factor','factor','K','factor','K']+(['km'] if len(base['x'])==9 else []),
                coordinate_scale=(np.r_[SCALE,100.] if len(base['x'])==9 else SCALE).tolist(),
                bounds=self.bounds.tolist(),max_front=self.max_front,nodes=6)
            if len(context['outputs'])!=len(self.values(base)):raise ValueError('Output schema mismatch')
            self.persisted=ExactJacobians(jacobian_cache,context)


    def values(self,r):
        # The last bound checks actual front mechanism capacity, not a stale
        # derivative of a hidden packing penalty.
        x=r['x'];return np.r_[vector(r),(self.max_front-x[1]*x[2])/self.max_front]

    def record(self,key,name,kind,r):
        if key in self.seen:return
        v=self.values(r);self.seen.add(key)
        self.trace.append(dict(name=name,kind=kind,x=r['x'],days=r['diagnostic_payoff_days'],feasible=r['feasible'],seconds=r['seconds'],eq=v[1:4].tolist(),min_inequality=float(min(v[4:]))))
        self.save();print(json.dumps(self.trace[-1]),flush=True)

    def records(self,points,kind):
        unique={tuple(float(v) for v in x):None for x in points};pending=[]
        for key in unique:
            if key in self.cache and key not in self.validated_keys:
                expected,_,_=build([60.,*key],FinLoop(**self.base['loop']),allocation=self.base['allocation'])
                expected['design']['integrator']=self.base['inputs']['design']['integrator']
                if expected!=self.cache[key]['inputs']:del self.cache[key]
                else:self.validated_keys.add(key)
            if key in self.cache:
                self.record(key,self.cache_names[key],'cached-'+kind,self.cache[key]);continue
            if len(self.seen)+len(pending)>=self.budget:raise RuntimeError('Declared forward-point budget exhausted')
            token=json.dumps(dict(x=key,loop=self.base['loop'],allocation=self.base['allocation'],model=self.base['model_sha256'],integrator=self.base['inputs']['design']['integrator']),sort_keys=True)
            name=self.local.name+'_'+hashlib.sha256(token.encode()).hexdigest()[:16];self.sequence+=1
            pending.append((key,name,self.pool.submit(worker,(key,name,self.base['loop'],self.base['allocation'],str(self.local),self.base['inputs']['design']['integrator']))))
        for key,name,future in pending:
            r=future.result()
            if r.get('error'):raise RuntimeError(f'Forward integration failed: {name}: {r["error"]}')
            self.cache[key]=r;self.cache_names[key]=name;self.record(key,name,kind,r)
        return [self.cache[tuple(float(v) for v in x)] for x in points]

    def fun(self,x):return self.values(self.records([x],'trial')[0])

    def jac(self,x):
        key=tuple(float(v) for v in x)
        if key==self.jac_key:return self.jac_value
        base=self.records([x],'jacobian-center')[0];v=self.values(base)
        steps=self.steps.copy();points=[]
        for i,step in enumerate(steps):
            if x[i]+step>self.bounds[i,1]:steps[i]=-step
            y=np.array(x).copy();y[i]+=steps[i];points.append(y)
        J=None;probe_hashes=[]
        if self.persisted is not None:
            from investigations.jacobian_reuse.cache import digest,request
            # Verify the current compiled inputs at every saved probe: catches
            # geometry/data changes even when the anchor happens to be unchanged.
            for y in points:
                cfg,_,_=build([60.,*y],FinLoop(**self.base['loop']),allocation=self.base['allocation'])
                cfg['design']['integrator']=self.base['inputs']['design']['integrator']
                probe_hashes.append(digest(cfg))
            J=self.persisted.load(request(base),x,v,steps,probe_hashes)
        if J is None:
            samples=self.records(points,'fresh-jacobian')
            J=np.column_stack([(self.values(r)-v)/s for r,s in zip(samples,steps)])
            if self.persisted is not None:
                self.persisted.save(request(base),x,v,steps,J,probe_hashes)
        self.jac_key=key;self.jac_value=J
        self.jacobians.append(dict(x=[60.,*key],steps=steps.tolist(),values=v.tolist(),jacobian=J.tolist()))
        self.save();return J

    def save(self):
        self.local.mkdir(parents=True,exist_ok=True)
        (self.local/'trace.json').write_text(json.dumps(self.trace,indent=2)+'\n')
        (self.local/'jacobians.json').write_text(json.dumps(self.jacobians,indent=2)+'\n')
        if self.persisted is not None:(self.local/'derivative_cache_events.json').write_text(json.dumps(self.persisted.events,indent=2)+'\n')

    def close(self):self.pool.shutdown(wait=True,cancel_futures=True)


def main(argv=None):
    p=argparse.ArgumentParser();p.add_argument('--budget',type=int,default=80);p.add_argument('--workers',type=int,default=7);p.add_argument('--max-stages',type=int,default=3);p.add_argument('--maxiter',type=int,default=8);p.add_argument('--base',default='release_start.json');p.add_argument('--label',default='release');p.add_argument('--apogee',action='store_true');p.add_argument('--apogee-window-km',type=float,default=100.);p.add_argument('--jacobian-cache',type=Path);p.add_argument('--scratch-dir',type=Path);p.add_argument('--output-dir',type=Path);a=p.parse_args(argv)
    output=a.output_dir or HERE;output.mkdir(parents=True,exist_ok=True)
    if a.apogee_window_km<=0:raise ValueError('Positive numerical apogee step window required')
    base=json.loads((HERE/a.base).read_text())
    if a.apogee and len(base['x'])==8:base['x'].append(base['inputs']['design']['apogee_km'])
    n=len(base['x'])-1
    if n not in (7,8):raise ValueError('Seven fixed-orbit or eight free-apogee coordinates required')
    names=NAMES[1:]+(['apogee km'] if n==8 else [])
    scale=np.r_[SCALE,100.] if n==8 else SCALE
    trust=np.r_[TRUST,a.apogee_window_km] if n==8 else TRUST
    if not base['feasible'] or base['model_sha256']!=equation_hash():raise ValueError('A feasible seed from the current equations is required')
    x=np.array(base['x'][1:]);forward=Forward(base,a.budget,a.workers,a.scratch_dir or Path('.local-artifacts/ammonia_fins')/a.label,jacobian_cache=a.jacobian_cache)
    bounds=forward.bounds;steps=forward.steps
    status=dict(success=False,fixed_length_m=540.,fixed_diameter_m=9.,variables=names,bounds=bounds.tolist(),steps=steps.tolist(),coordinate_scale=scale.tolist(),local_half_width=trust.tolist(),residual_weight=RESIDUAL_WEIGHT,method='Full-cycle SLSQP; fresh finite-difference Jacobian at every requested point; no secant updates',objective_ftol=.002,algorithm_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),stages=[],iterations=[])
    if a.jacobian_cache is not None:status['method']='Full-cycle SLSQP; strictly matching persisted Jacobians; fresh finite differences at every other point'
    (output/(a.label+'_policy.json')).write_text(json.dumps(status,indent=2)+'\n')
    chosen=base
    try:
        J=forward.jac(x)
        # Independent half-step checks in two thermally important directions.
        probes=[]
        check_indices=(2,5,7) if n==8 else (2,5)
        for i in check_indices:
            y=x.copy();y[i]+=steps[i]/2;probes.append(y)
        results=forward.records(probes,'half-step-check');v=forward.values(base);checks=[]
        for i,r in zip(check_indices,results):
            half=(forward.values(r)-v)/(steps[i]/2)
            # Compare thermal cell/phase rows, not roundoff on inactive audit ledgers.
            sl=slice(len(v)-69,len(v)-5)
            relative=float(np.linalg.norm((half-J[:,i])[sl])/max(np.linalg.norm(half[sl]),1e-12))
            checks.append(dict(variable=names[i],thermal_relative_slope_change=relative))
            if relative>.15:raise RuntimeError(f'Finite-difference step sensitivity requires investigation: {checks[-1]}')
        status['derivative_checks']=checks
        for stage in range(a.max_stages):
            center=x.copy();lo=np.maximum(bounds[:,0],center-trust);hi=np.minimum(bounds[:,1],center+trust)
            def decode(z):return center+scale*z
            def fun(z):return forward.fun(decode(z))
            def jac(z):return forward.jac(decode(z))*scale
            def accepted(z):
                xr=decode(z);rr=forward.records([xr],'accepted-iteration')[0];vv=forward.values(rr)
                entry=dict(stage=stage,iteration=len(status['iterations'])+1,days=rr['diagnostic_payoff_days'],feasible=rr['feasible'],eq=vv[1:4].tolist(),min_inequality=float(min(vv[4:])),x=[60.,*xr.tolist()])
                status['iterations'].append(entry);print('MAJOR '+json.dumps(entry),flush=True)
            sol=minimize(lambda z:objective(fun(z)),np.zeros(n),jac=lambda z:objective_gradient(fun(z),jac(z)),method='SLSQP',
                bounds=list(zip((lo-center)/scale,(hi-center)/scale)),
                constraints=[dict(type='eq',fun=lambda z:fun(z)[1:4],jac=lambda z:jac(z)[1:4]),dict(type='ineq',fun=lambda z:fun(z)[4:],jac=lambda z:jac(z)[4:])],
                callback=accepted,options=dict(maxiter=a.maxiter,ftol=.002))
            x=decode(sol.x);chosen=forward.records([x],'final-check')[0];v=forward.values(chosen)
            hits=[names[i] for i in range(n) if ((abs(x[i]-lo[i])<1e-6 and lo[i]>bounds[i,0]+1e-6) or (abs(x[i]-hi[i])<1e-6 and hi[i]<bounds[i,1]-1e-6))]
            entry=dict(solver_success=bool(sol.success),message=sol.message,iterations=int(sol.nit),days=chosen['diagnostic_payoff_days'],feasible=chosen['feasible'],eq=v[1:4].tolist(),min_inequality=float(min(v[4:])),numerical_step_bound_hits=hits,x=[60.,*x.tolist()]);status['stages'].append(entry);print('STAGE '+json.dumps(entry),flush=True)
            if sol.success and chosen['feasible'] and min(v[4:])>=-.002 and max(abs(v[1:4]))<.002 and not hits:
                status['success']=True;break
            if not sol.success:break
        cfg,h,_=build(chosen['x'],FinLoop(**chosen['loop']),allocation=chosen['allocation']);layout=check(cfg,h)
        status['layout']=layout
    except (Exception,KeyboardInterrupt) as exc:
        status['success']=False
        status['error']=repr(exc)
    finally:
        if forward.persisted is not None:status['derivative_cache']=forward.persisted.events
        forward.close();status.update(cycles=len(forward.seen),new_integrations=forward.sequence,seconds=time.monotonic()-forward.start,model_sha256=base['model_sha256'])
        if status['success']:
            (output/(a.label+'_selected.json')).write_text(json.dumps(chosen,indent=2)+'\n')
            (output/(a.label+'_response.json')).write_text(json.dumps(forward.jacobians[-1],indent=2)+'\n')
        else:
            feasible=[r for r in forward.cache.values() if r['feasible']]
            if feasible:status['best_feasible_days']=min(r['operating_payoff_days'] for r in feasible)
        (output/(a.label+'_trace.json')).write_text(json.dumps(forward.trace,indent=2)+'\n')
        (output/(a.label+'_termination.json')).write_text(json.dumps(status,indent=2)+'\n');print(json.dumps(status,indent=2),flush=True)
    if not status['success']:raise SystemExit(1)

if __name__=='__main__':main()
