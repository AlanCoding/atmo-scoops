"""Fresh constrained forward-cycle search; exact inputs cached, no stale Jacobian."""
import argparse,json,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import minimize
from .coupled import evaluate,SEED,LOCAL,HERE
ACTIVE=[1,2,3,4,6,7,8,9]
NAMES=['collection displacement factor','coast capacity factor','solar factor','warm radiator factor','receiver initial temperature offset K','cold radiator factor','tank pressure factor','reserve heel factor']
BOUNDS=np.array([[.4,1.1],[.6,1.6],[.9,1.08],[.4,1.08],[-.5,.5],[.85,2.5],[.3,6.],[.1,5.]])
STEP=np.array([.002,.01,.0005,.002,.01,.01,.02,.02])
SCALE=np.array([.1,.3,.01,.1,.1,.3,1.,1.])

def values(r):
 if 'error' in r:raise RuntimeError(r['error'])
 cl=r['closure'];m=r['margins'];v=[];names=[]
 def add(name,val):names.append(name);v.append(float(val))
 def band(name,vals,scale):
  for i,val in enumerate(np.atleast_1d(vals)):
   add(f'{name}:{i}:upper',1-val/scale);add(f'{name}:{i}:lower',1+val/scale)
 scale={'full_capture':.001,'pressure_Pa':8000.,'warm_K':100.,'gas_buffer_Pa':1e6,'gas_buffer_K':100.,'material_K':1000.,'gas_K':1000.,'product_kg':400.,'reserve_kg':400.,'liquid_kg':400.,'gas_buffer_inventory_kg':400.,'cooling_material_K':100.,'cooling_liquid_K':50.,'cooling_boiling_K':50.,'cooling_pump_W':1e4,'cooling_property_MJ':100.}
 for name,val in m.items():
  if name=='periodic':continue
  buffer=.5 if name=='material_K' else 1000. if name=='gas_buffer_Pa' else 0.
  add(name,(val-buffer)/scale.get(name,1.))
 for name,tol in [('rack_enthalpy_J_kg',500.),('battery_MJ',95.),('warm_MJ',95.),('gas_kg',.1),('gas_MJ',.01),('rotor_MJ',.01),('thrust_relative',1e-4),('gas_reserve_species_kg',.1),('gas_reserve_MJ',1.)]:band(name,cl[name],tol)
 for j,z in enumerate(r['cooling']['drift']):
  band(f'solid{j}',z['solid_cell_K'],.45);band(f'local{j}',z['local_K'],.09);band(f'remote{j}',z['remote_K'],.09)
 add('packing',1. if not r['packing_error'] else -1.)
 retained=r['net_liquid_kg']+sum(cl['gas_reserve_species_kg'])
 objective=r['diagnostic_payoff_days']*r['net_liquid_kg']/retained
 return np.r_[objective/10,v],['days/10',*names]

def worker(x):return evaluate(x,save=False)

class Search:
 def __init__(self,x,budget,workers,path):
  self.x=np.array(x);self.budget=budget;self.cache={};self.trace=[];self.path=path;self.pool=ProcessPoolExecutor(max_workers=workers);self.Jkey=None;self.jacobians=[];self.start=time.monotonic()
 def records(self,ys):
  missing={tuple(y) for y in ys if tuple(y) not in self.cache}
  if len(self.cache)+len(missing)>self.budget:raise RuntimeError('Forward budget exhausted')
  jobs=[]
  for key in missing:
   x=self.x.copy();x[ACTIVE]=key
   print(json.dumps(dict(event='start',x=x.tolist())),flush=True)
   jobs.append((key,self.pool.submit(worker,x.tolist())))
  for key,future in jobs:
   r=future.result();v,names=values(r);self.cache[key]=(r,v)
   self.trace.append(dict(key=r['key'],x=r['x'],feasible=r['feasible'],days=r['diagnostic_payoff_days'],min_margin=float(min(v[1:])),seconds=r['seconds'],failed={k:float(z) for k,z in zip(names[1:],v[1:]) if z< -1e-6}))
   (self.path/'trace.json').write_text(json.dumps(self.trace,indent=2)+'\n');print(json.dumps(self.trace[-1]),flush=True)
  return [self.cache[tuple(y)][1] for y in ys]
 def fun(self,y):return self.records([y])[0]
 def jac(self,y):
  key=tuple(y)
  if key==self.Jkey:return self.J
  pts=[];steps=STEP.copy()
  for i,s in enumerate(steps):
   if y[i]+s>BOUNDS[i,1]:steps[i]=-s
   z=y.copy();z[i]+=steps[i];pts.append(z)
  f=self.fun(y);fs=self.records(pts);self.J=np.column_stack([(v-f)/s for v,s in zip(fs,steps)]);self.Jkey=key
  self.jacobians.append(dict(x=list(key),steps=steps.tolist(),values=f.tolist(),jacobian=self.J.tolist()))
  (self.path/'jacobians.json').write_text(json.dumps(self.jacobians,indent=2)+'\n')
  return self.J

def main():
 p=argparse.ArgumentParser();p.add_argument('--label',default='reserve_search');p.add_argument('--x');p.add_argument('--maxiter',type=int,default=6);p.add_argument('--budget',type=int,default=55);p.add_argument('--workers',type=int,default=4);p.add_argument('--coordinate-scales');p.add_argument('--suction-floor',type=float);p.add_argument('--payoff-tolerance-days',type=float,default=.001);a=p.parse_args()
 if a.payoff_tolerance_days<=0:raise ValueError('Payoff tolerance must be positive')
 if a.suction_floor is not None:BOUNDS[0,0]=a.suction_floor
 scale=np.array(json.loads(a.coordinate_scales)) if a.coordinate_scales else SCALE
 if scale.shape!=(len(ACTIVE),) or np.any(scale<=0):raise ValueError('Invalid coordinate scales')
 x=json.loads(a.x) if a.x else [*SEED,1.,1.];x[2]=1.25 if not a.x else x[2]
 path=LOCAL/a.label;path.mkdir(exist_ok=True);s=Search(x,a.budget,a.workers,path)
 initial=np.array(x)[ACTIVE];result=None;error=None
 try:
  def objective(y):
   v=s.fun(y);negative=np.minimum(v[1:],0.)
   return v[0]+.1*float(negative@negative)
  def gradient(y):
   v=s.fun(y);J=s.jac(y)
   return J[0]+.2*np.minimum(v[1:],0.)@J[1:]
  # Physical-unit preconditioning keeps a one-unit solar or displacement
  # change from being treated like a one-kelvin closure correction.
  result=minimize(lambda z:objective(initial+z*scale),np.zeros_like(initial),jac=lambda z:gradient(initial+z*scale)*scale,method='SLSQP',bounds=(BOUNDS-initial[:,None])/scale[:,None],
   constraints=[dict(type='ineq',fun=lambda z:s.fun(initial+z*scale)[1:],jac=lambda z:s.jac(initial+z*scale)[1:]*scale)],
   options=dict(maxiter=a.maxiter,ftol=a.payoff_tolerance_days/10,disp=True))
 except Exception as exc:error=repr(exc)
 finally:s.pool.shutdown(wait=True,cancel_futures=True)
 accepted=[(r,v) for r,v in s.cache.values() if r['feasible'] and min(v[1:])>=-1e-6]
 best=min(accepted,key=lambda rv:rv[1][0])[0] if accepted else None
 # Report the converged endpoint when it passes every physical gate. The
 # additional search guards have the solver's numerical tolerance; they are
 # deliberately tighter than physical acceptance, checked again on replay.
 endpoint=None
 if result is not None:
  item=s.cache.get(tuple(initial+result.x*scale))
  endpoint=None if item is None else item[0]
  if result.success and endpoint is not None and endpoint['feasible']:best=endpoint
 output=dict(initial_x=x,evaluations=len(s.cache),selected_at_solver_endpoint=best is not None and best is endpoint,endpoint_key=None if endpoint is None else endpoint['key'],payoff_tolerance_days=a.payoff_tolerance_days,variables=NAMES,active=ACTIVE,bounds=BOUNDS.tolist(),coordinate_scales=scale.tolist(),steps=STEP.tolist(),budget=a.budget,seconds=time.monotonic()-s.start,error=error,solver=None if result is None else dict(success=bool(result.success),message=str(result.message),iterations=int(result.nit),x=(initial+result.x*scale).tolist()),selected_key=None if best is None else best['key'],selected=best)
 (path/'summary.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps({k:v for k,v in output.items() if k!='selected'}),flush=True)
if __name__=='__main__':main()
