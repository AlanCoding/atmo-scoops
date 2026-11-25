"""Frozen-history pressure/throughput duty compiler, not a closed-cycle design.

Defines separate Q/head/motor responses and a vessel displacement ledger. It
never changes the original result, assumes unchanged gas temperatures, and
exposes topology changes instead of differentiating through them.
"""
from copy import deepcopy
from pathlib import Path
import json, math
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.compressor import Compressor,bank_mass
from investigations.pressure_coordinates.column import perigee_for_batch,incident_batch

SOURCE='results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz'

def wall_displacement(radius,depth,head_depth,rating):
    """First-order inward thin-wall volume; excludes support and margin mass."""
    if min(radius,head_depth,rating)<=0 or depth<2*head_depth:raise ValueError('Invalid vessel envelope')
    barrel_t=max(.001,1.5*rating*radius/150e6)
    curvature=(radius**2+head_depth**2)/(2*head_depth)
    head_t=max(.001,1.5*rating*curvature/(2*150e6))
    barrel_area=2*math.pi*radius*(depth-2*head_depth)
    head_area=2*math.pi*(radius**2+head_depth**2)
    if max(barrel_t/radius,head_t/head_depth)>.05:raise ValueError('Thin-wall displacement approximation outside scope')
    return dict(barrel_thickness_m=barrel_t,head_thickness_m=head_t,head_thickness_depth_ratio=head_t/head_depth,
        inward_volume_m3=barrel_area*barrel_t+head_area*head_t)

def stage_duties(times,flow,pressure,temperature,batch_factor,pressure_factor,eta=.75,eta_motor=.95):
    if min(batch_factor,pressure_factor)<=0:raise ValueError('Positive factors required')
    th=properties();th.table_enabled=False
    p=np.asarray(pressure);T=np.asarray(temperature);flow=np.asarray(flow)
    # Hold a logarithmic intermediate-pressure allocation; it is not optimized.
    factors=batch_factor*(pressure_factor/batch_factor)**(np.arange(5)/4)
    R=float(Y@th.R);rows=[]
    for i in range(4):
        active=flow[:,i]>1e-8
        if not np.any(active):raise ValueError('Empty compressor duty')
        old=np.array([th.compression(t,a,b,Y,eta) if run else 0. for t,a,b,run in zip(T[:,i],p[:,i],p[:,i+1],active)])
        new=np.array([th.compression(t,a*factors[i],b*factors[i+1],Y,eta) if run else 0. for t,a,b,run in zip(T[:,i],p[:,i],p[:,i+1],active)])
        Q=np.where(active,flow[:,i]*R*T[:,i]/np.maximum(p[:,i],1e-30),0.)
        oldP=flow[:,i]*old/eta_motor;newP=flow[:,i]*batch_factor*new/eta_motor
        if old.max()<=0 or oldP.max()<=0:raise ValueError('Reference has no compression work; choose explicit installed capacities')
        rows.append(dict(block=i+1,suction_factor=batch_factor/factors[i],head_factor=float(new.max()/old.max()),
            motor_factor=float(newP.max()/oldP.max()),required_suction_m3_s=float(Q.max()*batch_factor/factors[i]),
            required_head_J_kg=float(new.max()),peak_compression_MW=float(newP.max()/1e6),
            compression_MJ=float(np.trapezoid(newP,times)/1e6),baseline_compression_MJ=float(np.trapezoid(oldP,times)/1e6)))
    return rows,factors.tolist()

def case(result,batch_factor,pressure_factor,samples=401):
    cfg=deepcopy(result['inputs']);d=cfg['design'];c=cfg['capabilities'];hist=result['history'];tt=np.asarray(result['time_s'])
    # Include every saved event and relevant extrema, not just a uniform grid.
    regular=np.linspace(-300.,d['pump_stop_s'],samples)
    flow=np.asarray(hist['pump_kg_s']);p=np.asarray(hist['pressure_Pa']);T=np.asarray(hist['gas_K'])
    peaks=tt[np.argmax(flow,axis=0)]
    times=np.unique(np.r_[regular,peaks]); interp=lambda a:np.column_stack([np.interp(times,tt,a[:,i]) for i in range(a.shape[1])])
    rows,factors=stage_duties(times,interp(flow),interp(p),interp(T),batch_factor,pressure_factor,c['eta_compressor'],c['eta_motor'])
    spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
    dummy=dict(rho_kg_m3=.001,mu_Pa_s=2e-5,sound_m_s=400.)
    for i,row in enumerate(rows):
        b=bank_mass(d['suction_m3_s'][i]*row['suction_factor'],d['head_J_kg'][i]*row['head_factor'],d['motor_MW'][i]*1e6*row['motor_factor'],spec,dummy)
        row.update(installed_suction_m3_s=b['design_suction_m3_s'],installed_head_J_kg=b['design_head_J_kg'],installed_MW=b['design_electric_W']/1e6,
                   bank_mass_kg=b['total_kg'],bank_length_m=b['bank_length_m'],modules=b['modules'],rows=b['rows'])
    walls=[];hw=result['hardware'];hd=c['head_depth_m']
    for i in range(1,5):
        g=hw['geometry'][i];r=(hw['stage_packing']['receiver_radius_m'] if i==4 else d['bore_m']/2)
        w=wall_displacement(r,g['depth_m'],hd,d['rated_pressure_Pa'][i-1]*factors[i])
        walls.append(dict(component=f'gas_volume_{i+1}',**w,gas_before_wall_m3=g['gas_m3'],gas_after_wall_m3=g['gas_m3']-w['inward_volume_m3']))
    w=wall_displacement(d['bore_m']/2,d['reserve_depth_m'],hd,d['rated_pressure_Pa'][-1]*pressure_factor)
    walls.append(dict(component='reserve',**w,gas_before_wall_m3=hw['gas_system']['usable_internal_m3'],gas_after_wall_m3=hw['gas_system']['usable_internal_m3']-w['inward_volume_m3']))
    _,column=perigee_for_batch(cfg,incident_batch(cfg)*batch_factor)
    return dict(batch_factor=batch_factor,pressure_factor=pressure_factor,nominal_pressure_factors=factors,
        perigee_km=column['perigee_km'],incident_kg=column['target_incident_kg'],stages=rows,walls=walls,
        dive_compressor_kg=sum(r['bank_mass_kg'] for r in rows),compression_MJ=sum(r['compression_MJ'] for r in rows),
        known_missing_couplings=['new gas temperatures/flows','rack-loss motor duty','coast processing and scheduled power sizing','package-volume reconciliation','reserve and fill closure'],
        forward_integrations=0,qualified_payoff_days=None)

def main():
    r=read_result(SOURCE);cases=[case(r,b,p) for b,p in [(1.,1.),(1.,1.1),(1.1,1.1),(1.5,1.5)]]
    fine=case(r,1.1,1.1,samples=801)
    report=dict(source=SOURCE,scope='Frozen-history subsystem sizing only; no replacement full-cycle config or payoff',cases=cases,
        resolution=dict(base_samples=401,fine_samples=801,compression_energy_relative=fine['compression_MJ']/cases[2]['compression_MJ']-1,
                        mass_relative=fine['dive_compressor_kg']/cases[2]['dive_compressor_kg']-1))
    Path(__file__).with_name('duty_sizing.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps([{k:a[k] for k in ['batch_factor','pressure_factor','perigee_km','dive_compressor_kg','compression_MJ']} for a in cases],indent=2))
if __name__=='__main__':main()
