import json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.thermo import properties,Y
from investigations.front_rack_tip.axial import enthalpy,temperature
from investigations.reacting_inlet.equilibrium import mixture,Y as SPECIES_Y
from .model import gas_heat
from .table import EquilibriumTable
from .run import SOURCE
from investigations.model_evidence.archive import environment
HERE=Path('investigations/thermal_wave');FOLDER=Path('results/transient/thermal_wave')
def main():
 src=read_result(SOURCE);f=compile_hardware(*read_config(src['inputs']))['forcing'];props=properties();table=EquilibriumTable(FOLDER/'equilibrium.npz')
 rows={};fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
 cases=sorted(FOLDER.glob('*.json'))
 for path in cases:
  r=json.loads(path.read_text());g=r['geometry'];t=r['time_s'];p=float(np.interp(t,src['time_s'],np.array(src['history']['pressure_Pa'])[:,0]));m=float(np.interp(t,src['time_s'],src['history']['admitted_kg_s']))
  v=np.interp(t,f['time'],f['speed']);ambient=np.interp(t,f['time'],f['temperature']);hin=float(Y@props.at(ambient)[0]+v*v/2);tab=table(p)
  q,hout,screen=gas_heat(r['final_solid_K'],m,hin,p,g,tab,r['thermal'],r['factor'])
  blended=float(temperature(np.mean(enthalpy(r['final_solid_K']))))
  rows[path.stem]=dict(time_at_cap_s=t,maximum_solid_K=r['maximum_K'],arithmetic_mean_K=r['mean_K'],enthalpy_equivalent_K=blended,absorbed_GJ=r['energy_J']/1e9,
    pressure_Pa=p,mass_flow_kg_s=m,inlet_equilibrium_K=float(np.interp(hin,tab[1],tab[0])),outlet_K=float(np.interp(hout,tab[1],tab[0])),
    local_screen_at_cap=screen,energy_residual_J=r['energy_residual_J'],nodes=r['nodes'],dt_s=r['dt'],thermal=r['thermal'],factor=r['factor'],seconds=r['seconds'])
  if r['nodes'] not in (128,512) or r['nodes']==128 and r['dt']!=.05:continue
  label=f"{r['thermal']}, h×{r['factor']:g}, {r['nodes']} cells";x=(np.arange(r['nodes'])+.5)*g['rack_depth_m']/r['nodes'];rec=np.asarray(r['records'])
  axes[0,0].plot(rec[:,0],rec[:,1],label=label);axes[0,1].plot(x,r['final_solid_K'],label=label)
  axes[1,0].plot(rec[:,0],rec[:,3],label=label)
  pp=np.interp(rec[:,0],src['time_s'],np.array(src['history']['pressure_Pa'])[:,0]);tout=[float(np.interp(h,table(p)[1],table(p)[0])) for h,p in zip(rec[:,4],pp)]
  axes[1,1].plot(rec[:,0],tout,label=label)
 axes[0,0].set(title='Leading cell reaches the declared cap',xlabel='Seconds from perigee',ylabel='SiC temperature (K)');axes[0,0].axhline(1000,color='gray',ls=':')
 axes[0,1].set(title='Large unused downstream thermal capacity',xlabel='Position through rack (m)',ylabel='SiC temperature at stop (K)')
 axes[1,0].set(title='Arithmetic mean remains much colder',xlabel='Seconds from perigee',ylabel='Mean SiC temperature (K)')
 axes[1,1].set(title='Cold outlet does not imply a cold leading solid',xlabel='Seconds from perigee',ylabel='Outlet temperature (K)',ylim=(290,600))
 for ax in axes.flat:ax.grid(alpha=.2)
 axes[0,0].legend(fontsize=8);fig.suptitle('One-through thermal-wave hypothesis — prescribed flow, unqualified hot transport',fontsize=13);fig.savefig(HERE/'thermal_wave.png',dpi=150);plt.close(fig)
 gas=mixture();rng=np.random.default_rng(501);error=[]
 for _ in range(100):
  p=10**rng.uniform(-3,np.log10(500));T=rng.uniform(250,5900);gas.TPY=T,p,SPECIES_Y;gas.equilibrate('TP',rtol=1e-10,max_steps=3000);tab=table(p)
  error.append([abs(float(np.interp(gas.enthalpy_mass,tab[1],tab[0]))-T),abs(float(np.interp(T,tab[0],tab[1]))-gas.enthalpy_mass)])
 result=dict(cases=rows,environment=environment(),property_holdout=dict(seed=501,points=100,max_temperature_inversion_error_K=float(np.max(error,axis=0)[0]),max_enthalpy_error_J_kg=float(np.max(error,axis=0)[1])),
  scope='Conditional one-through equilibrium-gas screen. Hot entrance Kn/Mach and unknown accommodation/kinetics prevent a flight-temperature prediction. No new payoff or inlet constraint.',
  source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted([*FOLDER.glob('*'),*HERE.glob('*.py')]) if p.is_file()})
 (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result['property_holdout']));print({k:round(v['time_at_cap_s'],3) for k,v in rows.items()})
if __name__=='__main__':main()
