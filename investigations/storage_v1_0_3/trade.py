"""Bounded downstream pressure sweep and constrained five-pass tank sizing."""
import argparse,json,hashlib,time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from atmo_scoops.transient.io import read_result
from .storage import StorageProblem,Air
HERE=Path(__file__).resolve().parent
LOCAL=Path('.local-artifacts/storage_v1_0_3')
SOURCE=Path('.local-artifacts/ammonia_fins/orbit_tight10.json.gz')

def forcing():
 r=read_result(SOURCE);h=r['history'];t=np.array(r['time_s']);d=r['inputs']['design'];c=r['inputs']['capabilities'];hw=r['hardware']
 prod=r['net_liquid_kg'];prop=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar'))
 # Use smooth recorded thrust power rather than differentiating its impulse ledger.
 propflow=np.array(h['thrust_MW'])*1e6*2*c['eta_thruster']/(d['isp_s']*9.80665)**2
 low=np.array(h['stage_compression_base_MW'])[:,4]
 totalLP=hw['geometry'][4]['gas_m3']+hw['gas_system']['usable_internal_m3']
 # Worst-case uncooled buffer screen: all retained inflow at 500 K, at the
 # existing rated pressure. This does not validate new rack/transient states.
 R=float(np.array([.755,.232,.013])@np.array([296.803,259.837,208.132]))
 required=(prod+prop)*R*500/d['rated_pressure_Pa'][-1]
 annular=40*4.29975 # 720 slots minus the accepted layout's 680 occupied slots.
 base=dict(burn_s=d['burn_s'],plant_start_s=d['plant_start_s'],plant_stop_s=d['plant_stop_s'],
  annular_spare_m3=annular,buffer_spare_m3=max(0,totalLP-required),buffer_gas_available_m3=totalLP,
  conservative_required_buffer_m3=required,machinery_kg_m3=c['machinery_kg_m3'])
 return r,dict(time=t,warm_K=np.array(h['warm_K']),product_flow=np.array(h['liquefaction_kg_s']),prop_flow=propflow,
  low_compressor_MW=low,old_plant_MW=np.array(h['load_MW'])*0,product_kg=prod,propellant_kg=prop,
  eta_motor=c['eta_motor'],eta_compressor=c['eta_compressor'],exchanger_UA_per_kg=c['exchanger_UA_per_kg'],baseline=base)

def budget(r,problem,z):
 c=r['inputs']['capabilities'];hw=r['hardware'];m=hw['masses_kg'];period=problem.time[-1]-problem.time[0]
 oldplant=r['ledger']['plant_MJ'][-1]*1e6
 low=float(np.trapezoid(problem.low_compressor_MW*1e6,problem.time))
 booster=float(np.trapezoid(problem.booster_W,problem.time))
 ratio_prop=problem.propellant_kg/problem.product_kg if problem.store_prop else 0.
 # Existing low-pressure coast train is retained and uniformly scaled in
 # throughput for the extra propellant gas. No savings from flow/head re-sizing.
 extra_spin=(sum(v['spin_energy_J'] for v in hw['coast_banks'])*ratio_prop+sum(v['spin_energy_J'] for v in problem.banks))/c['eta_motor']
 rack=np.array(r['history']['rack_loss_MW'])[:,4]*1e6
 rack_E=float(np.trapezoid(rack,problem.time))
 extra_rack=rack*((1+ratio_prop)**2-1)
 extra_low_E=low*ratio_prop+extra_spin+float(np.trapezoid(extra_rack,problem.time));extra_low_mass=m['coast_compressors']*ratio_prop
 removed_E=(oldplant-low-rack_E) if problem.store_product else 0.
 delta_E=booster+extra_low_E-removed_E
 proportional_solar=m['solar']*delta_E/(r['ledger']['solar_MJ'][-1]*1e6)
 old_nonlow=np.maximum(0,np.gradient(np.array(r['ledger']['plant_MJ'])*1e6,problem.time)-problem.low_compressor_MW*1e6-rack)
 old_nonlow*=max(0,oldplant-low-rack_E)/max(float(np.trapezoid(old_nonlow,problem.time)),1)
 pulse=np.where((problem.time>=problem.baseline['plant_start_s'])&(problem.time<problem.baseline['plant_stop_s']),np.exp(-np.maximum(problem.time-problem.baseline['plant_start_s'],0)/c['spin_s']),0.)
 pulse*=extra_spin/max(float(np.trapezoid(pulse,problem.time)),1)
 delta_power=problem.booster_W+problem.low_compressor_MW*1e6*ratio_prop+pulse+extra_rack-(old_nonlow if problem.store_product else 0.)
 from .power import PowerReplay
 if not hasattr(problem,'power_replay'):problem.power_replay=PowerReplay(r)
 electrical=problem.power_replay.compare(delta_power/1e6)
 delta_solar=electrical['delta_solar_kg']
 # Existing thermal hardware retained; a positive added heat duty receives
 # additional radiator area at the reference areal duty.
 # Negative duty does not automatically delete the heat store needed at perigee.
 hprod=np.array(problem.product_flow)
 air=problem.air;hgas=np.array([air.state(1e5,T+20)['h_J_kg'] for T in problem.warm_K])
 from atmo_scoops.transient.thermo import properties,Y
 liquid_h=properties().liquid_h
 # Align HEOS enthalpy reference to the primary thermo model at 340 K.
 href=air.state(1e5,340)['h_J_kg'];primary=float(Y@properties().at(340.)[0])
 latent_saved=float(np.trapezoid(hprod*(hgas-href+primary-float(Y@liquid_h)),problem.time)) if problem.store_product else 0.
 extra_heat=float(np.trapezoid(problem.booster_heat,problem.time))+extra_low_E-removed_E-latent_saved+z['tank']['heat_J_per_cycle']
 sigma=5.670374419e-8;T=np.array(problem.warm_K);d=r['inputs']['design']
 phase=np.where(problem.time<=period/2,problem.time,problem.time-period)
 exp=np.clip((abs(phase)-hw['safe_s']-hw['radiator_clearance_s'])/(hw['radiator_motion_s']-hw['radiator_clearance_s']),0,1)
 radE=float(np.trapezoid(exp*(2*c['radiator_emissivity']*sigma*T**4-c['environment_W_m2']),problem.time))
 extra_rad=max(0,extra_heat)/max(radE,1)
 extra_buffer=0. # Existing store is retained; coast duty does not size a new perigee store.
 max_extra_warm_K=max(0,extra_heat)/(m['warm_store']*c['buffer_cp_J_kg_K'])
 changes=dict(storage_and_booster=z['mass_kg'],extra_low_pressure_compressors=extra_low_mass,
  solar=delta_solar,extra_radiator=extra_rad*2*c['radiator_kg_m2'],extra_thermal_buffer=extra_buffer,
  refrigerator= -m['refrigerator'] if problem.store_product else 0.,
  product_exchangers=-m['external_exchangers']*.5 if problem.store_product else 0.,
  separator=-m['separator'] if problem.store_product else 0.,
  liquid_tanks=-m['liquid_tanks'] if problem.store_product else 0.,
  reserve_valves=-m['gas_reserve_system'] if problem.store_prop else 0.)
 # Crucial: do not delete the 31.8 t reserve barrel. Its volume is still needed
 # to buffer gas that was formerly consumed by the thrusters during collection.
 total=sum(changes.values())*(1+c['margin'])
 return dict(changes_before_margin_kg=changes,delta_dry_kg=total,dry_kg=r['dry_kg']+total,
  conditional_payoff_days=(r['dry_kg']+total)/problem.product_kg*period/86400,
  electrical_replay=electrical,discarded_proportional_solar_estimate_kg=proportional_solar,extra_rotor_electric_MJ=extra_spin/1e6,added_heat_if_fully_buffered_K=max_extra_warm_K,delta_electric_MJ=delta_E/1e6,booster_electric_MJ=booster/1e6,extra_low_compression_MJ=extra_low_E/1e6,
  avoided_refrigeration_and_separation_MJ=removed_E/1e6,delta_heat_MJ=extra_heat/1e6,
  product_condition='mixed compressed gas' if problem.store_product else 'cryogenic liquid',
  retained_low_pressure_shell_kg=hw['gas_system']['shell_and_support_kg'],
  scope='Conditional fixed-upstream budget, not a newly closed coupled design; solar is independently resized with the existing battery/deployment laws and added heat receives a cycle-energy radiator allowance with the existing thermal store retained. No battery mass credit.')

def main():
 LOCAL.mkdir(parents=True,exist_ok=True)
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['product','reserve','shared'],required=True);p.add_argument('--pressures',nargs='+',type=float,default=[10,30,100,300]);p.add_argument('--dt',type=float,default=20.);p.add_argument('--maxiter',type=int,default=35);a=p.parse_args()
 r,f=forcing();out=[]
 for pressure in a.pressures:
  start=time.monotonic();prob=StorageProblem(**f,mode=a.mode,pressure_bar=pressure,steps_s=a.dt).prepare();air=prob.air
  inventory=prob.maxnew;density=air.state(pressure*1e5,400)['rho_kg_m3'];V=inventory/density*1.2
  heel=max(2.,V*air.state(1.3e5,300)['rho_kg_m3']);UA=max(10000.,max(prob.out)*1000)
  x=np.r_[np.log([V,UA,heel]),330.];cache={}
  def ev(x):
   key=tuple(x)
   if key not in cache:cache[key]=prob.evaluate(x)
   return cache[key]
  sol=minimize(lambda x:ev(x)['objective'],x,method='SLSQP',
   bounds=[(np.log(V*.2),np.log(V*4)),(np.log(10),np.log(1e5)),(np.log(.1),np.log(max(inventory,10))),(230,400)],
   constraints=[{'type':'ineq','fun':lambda x:ev(x)['constraints']},{'type':'eq','fun':lambda x:ev(x)['closure']}],
   options=dict(maxiter=a.maxiter,ftol=1e-7,eps=1e-4))
  z=prob.evaluate(sol.x,histories=True);hist=z['tank'].pop('history',[])
  success=bool(sol.success and z['valid'] and min(z['constraints'])>=-1e-5 and abs(z['closure'])<1e-5)
  row=dict(mode=a.mode,pressure_bar=pressure,solver_success=bool(sol.success),accepted=success,message=sol.message,iterations=int(sol.nit),evaluations=len(cache),seconds=time.monotonic()-start,result=z)
  if z['valid']:row['budget']=budget(r,prob,z)
  out.append(row);print(json.dumps({k:v for k,v in row.items() if k not in ('result',)}),flush=True)
  np.savez_compressed(LOCAL/f'{a.mode}_{pressure:g}bar_{a.dt:g}s_history.npz',history=np.array(hist))
  (HERE/f'{a.mode}_{"tight" if a.dt<20 else "results"}.json').write_text(json.dumps(dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),source_days=r['operating_payoff_days'],fixed_upstream=True,settings=dict(step_s=a.dt,maxiter=a.maxiter,min_usable_pressure_Pa=1e5,product_passes=5,storage_temperature_limit_K=500.,proof_factor=1.5,support_factor=1.5,allowable_Pa=150e6,shell_density_kg_m3=2700.,pressure_rating_margin=1.1),cases=out),indent=2)+'\n')
if __name__=='__main__':main()
