"""Continuous constrained search inside a specified integer-module branch.

Row counts and parallel-module counts are discrete engineering choices. Bounds
here follow their exact count thresholds in bank_mass, not a guessed physical
capture boundary. Adjacent branches remain separate design comparisons.
"""
import argparse,json,math,sys
import numpy as np
from . import coupled_optimize as opt
from .coupled import build,LOCAL,BANKS
from .valve_optimize import evaluate as valve_evaluate
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.compressor import Compressor

def main():
 parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--architecture',choices=['gas','valve'],required=True)
 args,rest=parser.parse_known_args();sys.argv=[sys.argv[0],*rest]
 x=json.loads(rest[rest.index('--x')+1]);label=rest[rest.index('--label')+1];gas=args.architecture=='gas'
 cfg,hw,_,_=build(x,gas=gas)
 if not gas:
  cfg['design']['head_J_kg']=[b['head_J_kg']*(1-1e-12)*x[0] for b in BANKS['choices']]
  cfg['design']['suction_m3_s']=[b['suction_m3_s']*x[1] for b in BANKS['choices']]
  for name in ['coast_suction_m3_s','coast_motor_MW','precool_UA_W_K']:cfg['design'][name]*=x[2]
  hw=compile_hardware(*read_config(cfg))
  opt.ACTIVE=[1,2,3,4,5,6,7,8]
  opt.NAMES=['collection displacement factor','coast capacity factor','solar factor','warm radiator factor','reserve initial temperature K','receiver initial offset K','cold radiator factor','reserve initial mass factor']
  opt.BOUNDS=np.array([[.4,1.1],[.6,1.6],[.9,1.08],[.4,1.08],[330,337],[-.5,.5],[.85,2.5],[.97,1.03]])
  opt.STEP=np.array([.0001,.002,.0003,.001,.03,.005,.005,.0001]);opt.worker=valve_evaluate
 else:opt.STEP=np.array([.0001,.002,.0003,.001,.005,.005,.01,.01])
 spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
 module_Q=math.pi*spec.module_diameter_m**2/4*(1-spec.hub_tip_ratio**2)*spec.axial_velocity_m_s
 branches={}
 for j,(name,group,factor) in enumerate([('collection',hw['banks'],x[1]),('coast',hw['coast_banks'],x[2])]):
  bases=[b['design_suction_m3_s']/factor for b in group];counts=[b['modules'] for b in group]
  low=max((n-1)*module_Q/q for n,q in zip(counts,bases));high=min(n*module_Q/q for n,q in zip(counts,bases))
  opt.BOUNDS[j]=[max(opt.BOUNDS[j,0],low+1e-9),min(opt.BOUNDS[j,1],high-1e-9)]
  if not opt.BOUNDS[j,0]<=factor<=opt.BOUNDS[j,1]:raise ValueError('Seed lies on a module-count boundary')
  branches[name]=dict(modules=counts,rows=[b['rows'] for b in group],bounds=opt.BOUNDS[j].tolist(),base_displacement_m3_s=bases)
 path=LOCAL/label;path.mkdir(exist_ok=True);(path/'module_branch.json').write_text(json.dumps(branches,indent=2)+'\n')
 print(json.dumps(dict(integer_hardware_branch=branches)),flush=True);opt.main()
if __name__=='__main__':main()
