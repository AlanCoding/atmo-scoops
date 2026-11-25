"""Internal batch/reserve partition at fixed diameter and receiver pressure.

This worksheet solves two algebraic boundary-contract conditions, not repeated
flight cycles. It exposes its residuals and requires a subsequent full cycle.
"""
from copy import deepcopy
from functools import lru_cache
import numpy as np
from scipy.optimize import root
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.reduced_coordinates import with_total_rack_mass,rack_allocation
from investigations.coupled_sizing.compiler import EXTENSIVE,shell_ledger
from investigations.reserve_sizing.reduced import predict
from investigations.pressure_coordinates.column import incident_batch,perigee_for_batch

def compile_partition(source,length_diameter):
    if not 9<=length_diameter<=12:raise ValueError('Worksheet continuation range is L/D 9–12; not a structural limit')
    base=source['inputs'];b=base['design'];V0=source['hardware']['geometry'][4]['gas_m3'];calls=[]
    incident0=incident_batch(base)
    @lru_cache(maxsize=100)
    def altitude(batch):
        nominal=deepcopy(base);nominal['design']['length_diameter']=length_diameter
        _,column=perigee_for_batch(nominal,incident0*batch)
        return column['perigee_km']
    # Time/temperature boundary is explicitly inherited, not solved here.
    boundary=deepcopy(source)
    def at(x,record=True):
        batch,Lr=map(float,x)
        if not .5<batch<2 or not 60<Lr<180:raise ValueError('Algebraic partition outside initial bracket')
        cfg=with_total_rack_mass(base,rack_allocation(base)['total_kg']*batch);d=cfg['design']
        d['length_diameter']=length_diameter;d['reserve_depth_m']=Lr;d['perigee_km']=altitude(batch)
        for key in EXTENSIVE:d[key]=b[key]*batch
        d['motor_MW']=[p*batch for p in b['motor_MW']]
        hw=compile_hardware(*read_config(cfg))
        peak=hw['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
        d['bus_MW']=d['battery_MW']=peak
        hw=compile_hardware(*read_config(cfg))
        boundary['inputs']=cfg
        for key in ('gas_species_kg','gas_reserve_species_kg'):boundary[key]=(np.asarray(source[key])*batch).tolist()
        for key in ('buffer_kg',):boundary['history'][key]=(np.asarray(source['history'][key])*batch).tolist()
        for key in ('prop_N2','prop_O2','prop_Ar'):boundary['ledger'][key]=(np.asarray(source['ledger'][key])*batch).tolist()
        p=predict(boundary,Lr)
        residual=[hw['geometry'][4]['gas_m3']/V0-batch,p['min_feed_ratio']-1.05]
        if record:calls.append(dict(batch_ratio=batch,reserve_depth_m=Lr,residual=residual))
        return cfg,hw,p,residual
    x0=[length_diameter/b['length_diameter'],b['reserve_depth_m']*length_diameter/b['length_diameter']]
    sol=root(lambda x:at(x)[3],x0,method='hybr',options={'maxfev':40,'xtol':1e-7})
    cfg,hw,p,residual=at(sol.x,False)
    if not sol.success or np.max(np.abs(residual))>1e-5:raise ValueError(f'Partition root did not close: {sol.message}, {residual}')
    batch=float(sol.x[0]);cfg,column=perigee_for_batch(cfg,incident_batch(base)*batch)
    d=cfg['design'];d['gas_reserve_kg']=p['initial_kg'];d['gas_initial_K']=p['initial_K']
    d['rtol']=1e-8;d['max_step_s']=5.
    hw=compile_hardware(*read_config(cfg));peak=hw['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    d['bus_MW']=d['battery_MW']=peak
    return cfg,dict(length_diameter=length_diameter,batch_ratio=batch,reserve_depth_m=float(sol.x[1]),
        residual=residual,root_evaluations=calls,column=column,feed_prediction={k:v for k,v in p.items() if k!='inputs'},shell=shell_ledger(cfg,hw),
        qualification='Constant receiver-temperature / saved-time-history partition; compressor capacities and full cycle require verification')
