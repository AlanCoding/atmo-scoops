import argparse,json,hashlib,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.transient.environment import apply
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from .model import march
from .table import EquilibriumTable
SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz')
def main():
 p=argparse.ArgumentParser();p.add_argument('--nodes',type=int,default=64);p.add_argument('--dt',type=float,default=.1);p.add_argument('--thermal',choices=['physical','equivalent'],default='physical');p.add_argument('--factor',type=float,default=1.);p.add_argument('--output-root',type=Path,default=Path('results/transient/thermal_wave'));a=p.parse_args()
 out=a.output_root;out.mkdir(exist_ok=True,parents=True)
 name=f'{a.thermal}_{a.factor:g}_{a.nodes}_{a.dt:g}';dest=out/(name+'.json')
 if dest.exists():raise FileExistsError('Preserve completed result')
 src=read_result(SOURCE);d,c=read_config(src['inputs']);_,f,_=apply(compile_hardware(d,c),c,None)
 t=np.arange(-300.,301.,1.);m=np.interp(t,src['time_s'],src['history']['admitted_kg_s']);pressure=np.maximum(1e-4,np.interp(t,src['time_s'],np.array(src['history']['pressure_Pa'])[:,0]))
 speed=np.interp(t,f['time'],f['speed']);ambient=np.interp(t,f['time'],f['temperature']);th=properties();hin=np.array([Y@th.at(T)[0]+v*v/2 for T,v in zip(ambient,speed)])
 g=src['hardware']['geometry'][0];tables=EquilibriumTable(out/'equilibrium.npz');start=time.monotonic()
 r=march(t,m,hin,pressure,g,tables,d.rack_initial_K[0],nodes=a.nodes,dt=a.dt,thermal=a.thermal,factor=a.factor)
 r.update(seconds=time.monotonic()-start,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),geometry=g,initial_K=d.rack_initial_K[0],cap_K=1000.,
   property_table_sha256=hashlib.sha256(tables.path.read_bytes()).hexdigest(),
   scope='Prescribed saved pressure and admitted-flow history, quasi-steady equilibrium gas, approximate frozen transport, spatial SiC with optimistic continuous axial conduction. Stop at provisional 1000 K cap; no inlet/pressure/kinetic closure or new payoff.')
 dest.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('records','final_solid_K','geometry')},indent=2))
if __name__=='__main__':main()
