"""Capture one actual prefix state, then diagnose only a ten-second interval.

The temporary solve_ivp wrapper adds a terminal time event. It does not alter
physical RHS, hardware, controls or initial conditions. No payoff from a prefix.
"""
import inspect,json,time,signal
from pathlib import Path
from unittest.mock import patch
import numpy as np
import scipy.optimize as opt
import atmo_scoops.transient.cycle as cycle
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import properties
from investigations.coupled_sizing.evaluate import model_hash
SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz')
OUT=Path('results/transient/slit_tail')
class Captured(Exception):pass

def main():
 if (OUT/'report.json').exists():raise FileExistsError('Preserve completed evidence')
 OUT.mkdir(parents=True,exist_ok=True);cfg=read_result(SOURCE)['inputs'];cfg['design'].update(state_coordinates='fixed_air',rack_loss_mode='pressure')
 start=time.monotonic();original=cycle.solve_ivp;snapshot={}
 def limit(*_):raise TimeoutError('Bounded diagnostic budget; unresolved')
 signal.signal(signal.SIGALRM,limit);signal.alarm(300)
 def prefix(fun,span,y0,**kw):
  event=lambda t,y:t-220.;event.terminal=True;event.direction=1
  events=list(kw.get('events') or []);events.append(event);kw['events']=events
  sol=original(fun,span,y0,**kw)
  if len(sol.t_events[-1]):
   nonlocal snapshot
   cells=inspect.getclosurevars(fun).nonlocals;rate=cells['rates'];coords=cells['coordinates']
   snapshot=dict(time_s=float(sol.t[-1]),state=sol.y[:,-1].copy(),rate=rate,coordinates=coords)
   raise Captured
  # The production integrator indexes its existing event list. Remove only
  # our diagnostic event so the reserve catch keeps its original position.
  sol.t_events=sol.t_events[:-1];sol.y_events=sol.y_events[:-1]
  return sol
 try:
  with patch.object(cycle,'solve_ivp',prefix):cycle.simulate(cfg,samples=101)
 except Captured:pass
 finally:signal.alarm(0)
 if not snapshot:raise RuntimeError('Prefix did not capture target')
 rate=snapshot['rate'];coords=snapshot['coordinates'];z0=snapshot['state'];full0=coords.expand(z0);prefix_seconds=time.monotonic()-start
 _,diag=rate(220.,full0,True)
 packet=dict(config=cfg,model_sha256=model_hash(),time_s=220.,reduced_state=z0.tolist(),full_state=full0.tolist(),diagnostics=diag,prefix_seconds=prefix_seconds)
 (OUT/'snapshot.json').write_text(json.dumps(packet,indent=2)+'\n')
 result={};original_root=opt.brentq
 for name,jac_step,precise,auto in [('nominal',1e-6,False,False),('larger_jacobian_step',1e-4,False,False),('precise_hydraulic_root',1e-6,True,False),('automatic_jacobian',1e-6,False,True)]:
  calls=[0];start=time.monotonic();signal.alarm(30)
  def rhs(t,z):
   calls[0]+=1
   if calls[0]>30000:raise TimeoutError('30,000 RHS local diagnostic cap')
   return coords.derivative(rate(t,coords.expand(z),True)[0])
  def jac(t,z):
   base=rhs(t,z);j=np.zeros((len(z),len(z)))
   for k in range(coords.physical_size):
    delta=jac_step*max(abs(z[k]),1e-5);v=z.copy();v[k]+=delta;j[:,k]=(rhs(t,v)-base)/delta
   return j
  def tighter_root(*args,**kwargs):
   kwargs.update(xtol=1e-15,rtol=1e-14);return original_root(*args,**kwargs)
  try:
   with patch.object(opt,'brentq',tighter_root if precise else original_root):
    sol=original(rhs,(220.,230.),z0.copy(),method='BDF',jac=None if auto else jac,rtol=1e-8,atol=1e-10,max_step=1.)
   row=dict(success=bool(sol.success),end_time_s=float(sol.t[-1]),message=sol.message,steps=len(sol.t),final_state=coords.expand(sol.y[:,-1]).tolist())
  except Exception as exc:row=dict(success=False,error=repr(exc))
  finally:signal.alarm(0)
  row.update(seconds=time.monotonic()-start,rhs_calls=calls[0],jacobian_relative_step=jac_step,tight_hydraulic_root=precise,automatic_jacobian=auto)
  result[name]=row;(OUT/'report.json').write_text(json.dumps(dict(prefix_seconds=prefix_seconds,model_sha256=model_hash(),cases=result,scope='Actual prefix state, ten-second local integration only; no new cycle or payoff.'),indent=2)+'\n')
  print(name,{k:v for k,v in row.items() if k!='final_state'},flush=True)
if __name__=='__main__':main()
