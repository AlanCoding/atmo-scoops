"""Isolated 1×/2×/4× full-thickness and clear-gap comparison.

Uses the verified valve-only pressure-family source explicitly, not the retired
case-72 boosted reserve. Dimensions remain fixed within each coordinate family.
"""
import argparse,json,math
from copy import deepcopy
from pathlib import Path
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.coupled_sizing.evaluate import evaluate
SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def definition(source,scale):
    if scale not in (1,2,4):raise ValueError('Declared isolated scale cases are 1, 2 and 4')
    cfg=deepcopy(source['inputs']);d=cfg['design'];d['plate_thickness_m']=[x*scale for x in d['plate_thickness_m']];d['plate_gap_m']=[x*scale for x in d['plate_gap_m']]
    return dict(kind='plate_scale',source=SOURCE,base_config=cfg,receiver_fill_Pa=d['receiver_fill_Pa'],reserve_depth_m=d['reserve_depth_m'],initial_kg=d['gas_reserve_kg'],initial_K=d['gas_initial_K'],
      topology=[(b['modules'],b['rows']) for b in source['hardware']['banks']],coords=['batch_ratio','total_rack_ratio','reserve_delta_1000kg','reserve_temperature_delta_100K'],
      bounds=[[.5,1.2],[.5,32.],[-2.,2.],[-.5,.5]],plate_scale=scale,
      declaration='One-off current valve-only family; fixed row count and rack fractions. Historical case 72 uses the retired boosted reserve and is not revived.')

def candidate(source,family,x):
    """Size actual deployment-mechanism space before compiling larger racks.

    Keeping a one-metre allowance while scaling the mechanism mass would be an
    artificial rejection. The same existing packaging law now sizes that buffer;
    its extra length is deducted from the receiver by ordinary compilation.
    """
    from investigations.coupled_sizing.compiler import candidate as ordinary
    inner=deepcopy(family);inner.pop('kind')
    cfg=inner['base_config'];d,c=read_config(cfg)
    h=compile_hardware(d,c)
    required=max(h['stage_packing']['front_mechanisms_m3'])*float(x[1])/(math.pi*d.bore_m**2/4*c.fill_fraction)
    cfg['design']['stage_hatch_buffer_m']=max(d.stage_hatch_buffer_m,required*(1+1e-12))
    return ordinary(source,inner,x)

def main():
    p=argparse.ArgumentParser();p.add_argument('--scale',type=int,required=True);p.add_argument('--rack',type=float,default=1);p.add_argument('--batch',type=float,default=1);p.add_argument('--name',default='unchanged_inventory');a=p.parse_args()
    source=read_result(SOURCE);family=definition(source,a.scale);folder=Path('results/transient/plate_scale')/str(a.scale);folder.mkdir(parents=True,exist_ok=True)
    (folder/'family.json').write_text(json.dumps(family,indent=2)+'\n')
    r=evaluate(source,family,[a.batch,a.rack,0,0],folder)
    (folder/(a.name+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ['x','days','feasible','error','seconds','failed','closure','margins'] if k in r}),flush=True)
    if 'error' in r:raise SystemExit(1)
if __name__=='__main__':main()
