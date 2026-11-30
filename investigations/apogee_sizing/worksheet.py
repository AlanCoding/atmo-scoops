"""Scheduled coast sizing at a chosen apogee; no repeated forward-cycle solve.

Retains the source's capacity margins. This is not independently minimum-mass
hardware. A full cycle must check charge, thermal recovery, flow and inventory.
"""
from copy import deepcopy
import math
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.orbit import Orbit,MU,R_EARTH
from atmo_scoops.reboost import state_at
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.pressure_coordinates.column import incident_batch,perigee_for_batch
from investigations.coupled_sizing.compiler import grouped_inputs
from atmo_scoops.transient.deployment import solar_fraction

def availability(cfg,area_m2,radiator=False,samples=24001):
    d,c=read_config(cfg);o=Orbit(d.perigee_km,d.apogee_km);start=-max(1200.,d.burn_s/2+c.spin_s+10);t=np.linspace(start,start+o.period,samples)
    phase=np.where(t>o.period/2,t-o.period,t);motion=math.sqrt(area_m2)/c.deployment_m_s
    elapsed=abs(phase)-o.time_at_altitude(200.)
    exposed=np.clip(elapsed/motion,0,1) if radiator else solar_fraction(elapsed,area_m2,c.deployment_m_s,c.solar_clearance_lengths)
    if not radiator:
        r,vr,vt=state_at(o,t);f=np.arctan2(vr*o.h/(MU*o.e),(o.h**2/(MU*r)-1)/o.e)
        exposed*=~((r*np.cos(f)<0)&(abs(r*np.sin(f))<R_EARTH))
    return float(np.trapezoid(exposed,t))

def resize(source,apogee_km,batch_ratio=1.):
    if not 1800<=apogee_km<=2400:raise ValueError('Initial apogee continuation scope is 1,800–2,400 km')
    base=source['inputs'];b=base['design']
    cfg,_=grouped_inputs(base,batch_ratio,batch_ratio,1.,b['receiver_fill_Pa']);d=cfg['design'];d['apogee_km']=float(apogee_km)
    # Keep column quantity as the starting contract; closure can subsequently
    # adjust it. Altitude and batch are not two independent choices.
    cfg,column=perigee_for_batch(cfg,incident_batch(base)*batch_ratio);d=cfg['design'];old=Orbit(b['perigee_km'],b['apogee_km']);new=Orbit(d['perigee_km'],d['apogee_km'])
    ratio=(new.period-2*new.time_at_altitude(200.))/(old.period-2*old.time_at_altitude(200.))
    d['plant_stop_s']=d['plant_start_s']+(b['plant_stop_s']-b['plant_start_s'])*ratio
    for key in ('plant_flow_kg_s','plant_electric_MW','coast_suction_m3_s','coast_motor_MW','precool_UA_W_K','condenser_UA_W_K'):
        d[key]=b[key]*batch_ratio/ratio
    hw=compile_hardware(*read_config(cfg));h0=compile_hardware(*read_config(base));prop_factor=hw['thrust_W']/h0['thrust_W']
    t=np.asarray(source['time_s']);h=source['history'];total=float(np.trapezoid(np.asarray(h['load_MW']),t));prop=h0['thrust_W']/1e6*b['burn_s']
    energy_factor=(total*batch_ratio+prop*(prop_factor-batch_ratio))/total
    # Equal gross solar-energy margin, with finite deployment and the SAME
    # eclipse geometry as the current cycle model. No newly assumed SSO credit.
    target_solar=b['solar_area_m2']*availability(base,b['solar_area_m2'])*energy_factor
    d['solar_area_m2']=brentq(lambda A:A*availability(cfg,A)-target_solar,.5*b['solar_area_m2'],2*b['solar_area_m2'],xtol=1e-6)
    # Retain the source's per-cycle buffer margin and scale its dominant duty;
    # preserve integrated exposed radiator area rather than A × full period.
    d['battery_MWh']=b['battery_MWh']*energy_factor;d['warm_store_kg']=b['warm_store_kg']*energy_factor
    target_rad=b['warm_radiator_m2']*availability(base,b['warm_radiator_m2'],True)*energy_factor
    d['warm_radiator_m2']=brentq(lambda A:A*availability(cfg,A,True)-target_rad,.5*b['warm_radiator_m2'],2*b['warm_radiator_m2'],xtol=1e-7)
    hw=compile_hardware(*read_config(cfg));peak=hw['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    d['bus_MW']=d['battery_MW']=peak;d['rtol']=1e-8;d['max_step_s']=5.
    final=compile_hardware(*read_config(cfg))
    return cfg,dict(apogee_km=apogee_km,period_s=new.period,coast_duration_ratio=ratio,energy_factor=energy_factor,propulsion_energy_factor=prop_factor,
        column=column,plant_interval_s=[d['plant_start_s'],d['plant_stop_s']],array_deployment_s=final['array_motion_s'],radiator_deployment_s=final['radiator_motion_s'],
        available_solar_seconds=availability(cfg,d['solar_area_m2']),available_radiator_seconds=availability(cfg,d['warm_radiator_m2'],True),
        dry_kg=final['dry_kg'],topology=[(z['modules'],z['rows']) for z in final['coast_banks']],
        qualification='Retained-margin scheduled worksheet, not minimized independent ratings; all cycle constraints remain required')
