"""Install modest inventory/volume margins, then independently resolve recurrence."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from .trade import HERE,LOCAL,forcing,budget
from .storage import StorageProblem

def main():
 LOCAL.mkdir(parents=True,exist_ok=True)
 r,f=forcing();out=[]
 for mode in ['product','reserve','shared']:
  cases=json.loads((HERE/f'{mode}_results.json').read_text())['cases']
  chosen=min((v for v in cases if v['accepted']),key=lambda v:v['budget']['conditional_payoff_days'])
  P=chosen['pressure_bar'];old=chosen['result']['variables']
  prob=StorageProblem(**f,mode=mode,pressure_bar=P,steps_s=2.5).prepare()
  z=np.r_[np.log([old['volume_m3']*1.02,old['UA_W_K']*1.02,old['heel_kg']*1.05]),old['initial_K']]
  probes=[]
  def residual(T):
   z[-1]=T;v=prob.evaluate(z)
   if not v['valid']:raise ValueError('Invalid recurrence trial')
   probes.append(dict(initial_K=T,residual_K=v['tank']['closure_K']));return v['tank']['closure_K']
  z[-1]=brentq(residual,old['initial_K']-5,old['initial_K']+5,xtol=1e-8)
  final=prob.evaluate(z,histories=True);history=final['tank'].pop('history')
  if min(final['constraints'])<0 or abs(final['tank']['closure_K'])>1e-6:raise ValueError('Padded design failed strict subsystem gates')
  check=StorageProblem(**f,mode=mode,pressure_bar=P,steps_s=5.).prepare().evaluate(z)
  result=dict(mode=mode,pressure_bar=P,grid_optimum=chosen['result']['variables'],
   margins=dict(volume_factor=1.02,UA_factor=1.02,heel_factor=1.05),result=final,budget=budget(r,prob,final),recurrence_root_probes=probes,
   refinement=dict(coarse_step_s=5.,fine_step_s=2.5,same_hardware=True,
    maximum_pressure_change_relative=final['tank']['maximum_Pa']/check['tank']['maximum_Pa']-1,
    minimum_feed_pressure_change_relative=final['tank']['minimum_feed_Pa']/check['tank']['minimum_feed_Pa']-1,
    terminal_temperature_change_K=final['tank']['final_K']-check['tank']['final_K'],
    heat_change_relative=final['tank']['heat_J_per_cycle']/check['tank']['heat_J_per_cycle']-1))
  out.append(result);np.savez_compressed(LOCAL/f'{mode}_selected_history.npz',history=np.asarray(history))
  print(mode,P,result['budget']['conditional_payoff_days'],result['refinement'],flush=True)
 (HERE/'storage_selected.json').write_text(json.dumps(dict(scope='Five-pass subsystem closure; whole-craft budgets remain conditional on fixed upstream operation and power/thermal sizing assumptions',cases=out),indent=2)+'\n')
if __name__=='__main__':main()
