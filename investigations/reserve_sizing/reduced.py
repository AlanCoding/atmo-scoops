"""Internal reserve sizing from a declared saved-cycle boundary contract.

No forward-cycle iteration. Derive preload from equalization and choose depth
from the pre-catch feed bottleneck; the full cycle must validate the result.
"""
import json
from pathlib import Path
from copy import deepcopy
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.transient.gas_feed import valve_flow
SOURCE='results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz'

def predict(result,depth_m):
    cfg=deepcopy(result['inputs']);d=cfg['design'];d['reserve_depth_m']=float(depth_m)
    hw=compile_hardware(*read_config(cfg));V=hw['gas_system']['usable_internal_m3'];Vm=hw['geometry'][4]['gas_m3']
    t=np.asarray(result['time_s']);hist=result['history'];th=properties();R=float(Y@th.R)
    main_mass=np.asarray(result['gas_species_kg'])[:,4,:].sum(axis=1);res_mass=np.asarray(hist['buffer_kg'])
    prop=sum(np.asarray(result['ledger'][f'prop_{s}']) for s in ('N2','O2','Ar'))
    valve_cumulative=res_mass-res_mass[0]+prop
    isolate=max(d['pump_stop_s'],d['burn_s']/2)
    sample=lambda a:float(np.interp(isolate,t,a))
    Tmain=sample(np.asarray(hist['gas_K'])[:,4]);Tres=sample(hist['buffer_K'])
    pressure_ratio=sample(hist['buffer_Pa'])/sample(np.asarray(hist['pressure_Pa'])[:,4])
    fresh_at_isolation=sample(main_mass)+sample(res_mass)-res_mass[0]
    initial=fresh_at_isolation*V/Vm*Tmain/Tres*pressure_ratio
    # Adiabatic, well-mixed gas withdrawal before the valve catches: conserved
    # ideal-mixture specific entropy, using the same temperature-dependent cp.
    times=np.linspace(-d['burn_s']/2,0.,2001);demand=hw['propellant_reference_kg']/d['burn_s']
    masses=initial-demand*(times+d['burn_s']/2)
    if np.any(masses<=0):return dict(depth_m=depth_m,min_feed_ratio=0.,reason='Pre-catch inventory exhausted')
    _,s,_=th.mixture(tuple(Y));entropy_volume=s-R*np.log(th.T)
    target=np.interp(Tres,th.T,entropy_volume)+R*np.log(masses/initial)
    temperature=np.interp(target,entropy_volume,th.T);pressure=masses*R*temperature/V
    hypothetical_main=np.interp(times,t,main_mass+valve_cumulative)*R*np.interp(times,t,np.asarray(hist['gas_K'])[:,4])/Vm
    caught=np.flatnonzero(hypothetical_main>=pressure)
    if not len(caught):return dict(depth_m=depth_m,min_feed_ratio=0.,reason='No catch by perigee')
    j=int(caught[0]);fraction=(pressure[j-1]-hypothetical_main[j-1])/((hypothetical_main[j]-pressure[j])-(hypothetical_main[j-1]-pressure[j-1])) if j else 0.
    catch=float(times[j-1]+fraction*(times[j]-times[j-1])) if j else float(times[0])
    feed=[]
    for P,T in zip(pressure[:j+1],temperature[:j+1]):
        _,cp,Rmix=th.at(T,Y);feed.append(valve_flow(P,d['feed_downstream_Pa'],T,d['feed_area_m2'],Rmix,cp))
    catch_P=float(np.interp(catch,times,pressure));catch_T=float(np.interp(catch,times,temperature))
    _,cp,Rmix=th.at(catch_T,Y)
    feed=feed[:-1]+[valve_flow(catch_P,d['feed_downstream_Pa'],catch_T,d['feed_area_m2'],Rmix,cp)]
    d['gas_reserve_kg']=initial;d['gas_initial_K']=Tres;d['rtol']=1e-8;d['max_step_s']=5.
    return dict(depth_m=depth_m,initial_kg=initial,initial_K=Tres,min_feed_ratio=min(feed)/demand,
        predicted_catch_s=catch,pressure_at_catch_Pa=float(np.interp(catch,times,pressure)),
        reserve_volume_m3=V,receiver_volume_m3=Vm,propellant_demand_kg_s=demand,inputs=cfg)

def main():
    r=read_result(SOURCE);evaluations=[]
    def residual(L):
        p=predict(r,L);evaluations.append({k:v for k,v in p.items() if k!='inputs'});return p['min_feed_ratio']-1.05
    # Explicit internal engineering choice: 5% feed-flow margin. Not lifetime/
    # atmosphere robustness, and not an externally specified reserve length.
    depth=brentq(residual,80,140,xtol=.001,maxiter=30);p=predict(r,depth)
    out=Path('results/transient/reserve_sizing/reduced');out.mkdir(parents=True,exist_ok=True)
    (out/'config.json').write_text(json.dumps(p.pop('inputs'),indent=2)+'\n')
    report=dict(source=SOURCE,feed_margin_fraction=.05,selected=p,evaluations=evaluations,
        qualification='Fixed receiver boundary/thermal contract; requires full coupled validation')
    (out/'sizing.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(p,indent=2))
if __name__=='__main__':main()
