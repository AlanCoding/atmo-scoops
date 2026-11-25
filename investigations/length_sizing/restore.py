"""Visible outer restoration; reuse a declared measured map, at most once/call."""
import argparse,json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.coupled_sizing.compiler import SOURCE
from investigations.coupled_sizing.evaluate import evaluate,summarize

def make_family(cfg):
    d=cfg['design'];h=compile_hardware(*read_config(cfg))
    return dict(base_config=cfg,receiver_fill_Pa=d['receiver_fill_Pa'],reserve_depth_m=d['reserve_depth_m'],initial_kg=d['gas_reserve_kg'],initial_K=d['gas_initial_K'],
        topology=[(b['modules'],b['rows']) for b in h['banks']],coords=['batch_ratio','total_rack_ratio','reserve_delta_1000kg','reserve_temperature_delta_100K'])

def main():
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--from-name',default='base');p.add_argument('--name',default='restored');p.add_argument('--initialize',action='store_true');a=p.parse_args();folder=a.folder
    if a.initialize:
        cfg=json.loads((folder/'seed/config.json').read_text());fam=make_family(cfg)
        (folder/'family.json').write_text(json.dumps(fam,indent=2)+'\n')
        r=read_result(folder/'seed/cycle.json.gz');old=json.loads((folder/'seed/summary.json').read_text())
        row=summarize(r,cfg,{},[1,1,0,0],'seed',old['seconds']);(folder/'base.json').write_text(json.dumps(row,indent=2)+'\n')
    fam=json.loads((folder/'family.json').read_text());row=json.loads((folder/(a.from_name+'.json')).read_text());mapping=json.loads(Path('results/transient/coupled_sizing/pressure1025/response.json').read_text())
    J=np.array(mapping['jacobian'])[1:4][:,[0,2,3]];delta=np.linalg.solve(J,-np.array(row['eq']))
    if np.any(abs(delta)>np.array([.03,.15,.05])):raise ValueError('Transported-map correction exceeds declared trust box')
    x=np.array(row['x'],float);x[[0,2,3]]+=delta
    (folder/(a.name+'_correction.json')).write_text(json.dumps(dict(source=a.from_name,delta=delta.tolist(),x=x.tolist(),
       jacobian_source='results/transient/coupled_sizing/pressure1025/response.json',qualification='Transported Jacobian, full-cycle validation mandatory'),indent=2)+'\n')
    r=evaluate(read_result(SOURCE),fam,x,folder);(folder/(a.name+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('x','days','feasible','eq','error','seconds') if k in r}),flush=True)
if __name__=='__main__':main()
