"""Auditable one-pass worksheet: compile, column inversion, optional cycle audit.

No forward integration, optimizer, cycle shooting or automatic closure repair.
"""
import argparse
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.plate_optimize import constraint_vector
from investigations.pressure_coordinates.column import perigee_for_batch

NUMERICAL=set('integrator atol max_step_s integration_segment_s rtol early_reject max_rhs_evaluations jacobian_relative_step jacobian_absolute_step'.split())
INITIAL=set('rack_initial_K chamber_initial_pressure_Pa gas_reserve_kg gas_initial_K gas_initial_fractions warm_initial_K battery_initial_soc reserve_kg'.split())
CONTROL=set('inlet_ceiling_km inlet_taper_km pump_stop_s plant_start_s plant_stop_s vent_duration_s cutoff_Pa mixing_ratio feed_downstream_Pa'.split())
TOLERANCE={'receiver_fill_tolerance_Pa','capture_tolerance'}
REQUIREMENT={'bore_m','clearance_m','length_diameter'}

def register(config):
    rows=[]
    for section,values in config.items():
        for name,value in values.items():
            role=('capability assumption' if section=='capabilities' else
                  'numerical setting' if name in NUMERICAL else
                  'initial state' if name in INITIAL else
                  'control setting' if name in CONTROL else
                  'acceptance tolerance' if name in TOLERANCE else
                  'fixed geometry scope' if name in REQUIREMENT else
                  'acceptance target, not a gas-path command' if name=='receiver_fill_Pa' else
                  'conditional orbit input' if name=='perigee_km' else
                  'internal partition, provisional' if name=='reserve_depth_m' else
                  'installed design input')
            if section=='design' and config['design']['propellant_storage']=='valve' and name in {'gas_volume_m3','gas_rated_Pa','gas_feed_min_Pa','gas_feed_max_kg_s','gas_tank_count','gas_fill_suction_m3_s','gas_fill_head_J_kg','gas_fill_motor_MW','gas_fill_UA_W_K'}:role='inactive legacy boosted-reserve input'
            values_to_emit=list(enumerate(value)) if isinstance(value,(list,tuple)) and value else [(None,value)]
            for i,scalar in values_to_emit:
                rows.append(dict(name=f'{section}.{name}'+(f'[{i}]' if i is not None else ''),value=scalar,role=role))
    return rows

def volume_ledger(d,c,h):
    if d.propellant_storage!='valve' or not d.explicit_stage_packing:raise ValueError('Worksheet requires explicit valve-only layout')
    A=math.pi*d.bore_m**2/4;p=h['stage_packing'];rows=[]
    def add(name,value,location):
        if value < -1e-6:raise ValueError(f'Negative volume: {name}')
        rows.append(dict(component=name,volume_m3=value,location=location))
    for i,(g,s,b) in enumerate(zip(h['geometry'][:4],p['stages'],h['banks'])):
        loc=[s['gas_start_m'],s['gas_end_m']]
        add(f'Chamber {i+1} gas',g['gas_m3'],loc)
        add(f'Rack {i+1} solid',g['solid_m3'],loc)
        add(f'Chamber {i+1} head/shape allowance',A*g['depth_m']-g['gross_m3'],loc)
        add(f'Compressor {i+1}',A*b['bank_length_m'],[s['compressor_start_m'],s['compressor_end_m']])
        add(f'Hatch {i+1}',A*d.stage_hatch_buffer_m,[s['hatch_start_m'],s['hatch_end_m']])
    g=h['geometry'][-1];loc=[p['receiver_start_m'],p['receiver_end_m']]
    add('Receiver gas',g['gas_m3'],loc);add('Receiver rack solid',g['solid_m3'],loc)
    for k,v in p['aft_packages_m3'].items():add('Aft package: '+k,v,loc)
    add('Aft packing clearance',p['aft_displacement_m3']-sum(p['aft_packages_m3'].values()),loc)
    add('Receiver head/shape allowance',A*g['depth_m']-g['gross_m3']-p['aft_displacement_m3'],loc)
    loc=[p['reserve_start_m'],p['reserve_end_m']];V=h['gas_system']['usable_internal_m3']
    add('Reserve gas',V,loc);add('Reserve head/shape allowance',A*d.reserve_depth_m-V,loc)
    residual=sum(x['volume_m3'] for x in rows)-A*h['length_m']
    if abs(residual)>1e-6:raise ValueError(f'Non-additive volume ledger: {residual}')
    return dict(rows=rows,bore_envelope_m3=A*h['length_m'],sum_residual_m3=residual,
                limitation='Shell displacement not separately resolved; rack pore gas is counted once, not added again as a rack envelope')

def cycle_audit(config,h,r):
    # Resolution can differ; physical inputs cannot. Never mix designs silently.
    actual=dict(zip(('design','capabilities'),map(asdict,read_config(r['inputs']))))
    for section in config:
        for key,value in config[section].items():
            if section=='design' and key in NUMERICAL:continue
            if json.dumps(actual[section][key])!=json.dumps(value):raise ValueError(f'Cycle/config mismatch: {section}.{key}')
    if not math.isclose(h['dry_kg'],r['dry_kg'],abs_tol=1e-6,rel_tol=1e-12):raise ValueError('Cycle/compiler dry mass mismatch')
    for g,old in zip(h['geometry'],r['hardware']['geometry']):
        if not math.isclose(g['gas_m3'],old['gas_m3'],abs_tol=1e-6,rel_tol=1e-12):raise ValueError('Cycle/compiler gas-volume mismatch')
    d=config['design'];c=config['capabilities'];t=np.asarray(r['time_s']);hist=r['history'];led={k:v[-1] for k,v in r['ledger'].items()}
    stats=r.get('_regression_fixture',{}).get('full_history_statistics')
    def integral(v,key=None):
        if stats is not None:
            if key is None:raise ValueError('Compact fixture requires an explicit full-history integral')
            return float(stats[key]['integral'][0]/3600.)
        return float(np.trapezoid(v,t)/3600.)
    load=np.asarray(hist['load_MW']);sun=np.asarray(hist['solar_MW']);warm=np.asarray(hist['warm_K'])
    E=np.asarray(hist['SOC'])*d['battery_MWh'];delta=np.diff(E)
    discharge=-float(delta[delta<0].sum())*c['discharge_eta'];charge=float(delta[delta>0].sum())/c['charge_eta']
    if stats is not None:
        discharge=-stats['history/SOC']['negative_variation'][0]*d['battery_MWh']*c['discharge_eta']
        charge=stats['history/SOC']['positive_variation'][0]*d['battery_MWh']/c['charge_eta']
    loss=charge-discharge-(E[-1]-E[0]);used=led['solar_MJ']/3600
    hold=c['tank_heat_W']*np.maximum((warm+20)/70-1,0)/c['carnot_fraction']/1e6
    period=h['orbit'].period
    thrust=led['thrust_Ns']*d['isp_s']*9.80665/(2*c['eta_thruster'])/3.6e9
    plant=led['plant_MJ']/3600;aux=c['auxiliary_W']*period/3.6e9
    raw_delivered=integral(load,'history/load_MW')
    thrust_boundary_correction=thrust-integral(hist['thrust_MW'],'history/thrust_MW')
    delivered=raw_delivered+thrust_boundary_correction
    dive=delivered-thrust-plant-integral(hold,'derived/holding_MW')-aux
    energy=dict(thrust_MWh=thrust,dive_motors_spin_idle_losses_MWh=dive,
        coast_processing_MWh=plant,holding_MWh=integral(hold,'derived/holding_MW'),auxiliary_MWh=aux,
        delivered_MWh=delivered,raw_sampled_load_MWh=raw_delivered,
        thrust_boundary_correction_MWh=thrust_boundary_correction,solar_used_MWh=used,solar_available_MWh=integral(sun,'history/solar_MW'),
        battery_charge_input_MWh=charge,battery_discharge_output_MWh=discharge,
        battery_losses_MWh=loss,battery_net_change_MWh=float(E[-1]-E[0]),
        sampled_electrical_residual_MWh=used-delivered-loss-(E[-1]-E[0]),
        total_radiated_MWh=led['radiated_MJ']/3600,
        compression_shaft_MWh=led['shaft_MJ']/3600,
        note='Thrust energy uses integrated impulse, correcting sampled pulse boundaries. Remaining electrical residual is history quadrature error; exact coupled energy residual is reported separately. Shaft work/radiation are not extra electrical loads.')
    names,values=constraint_vector(r);failures={n:float(v) for n,v in zip(names,values) if v < -1e-7}
    supply=float(np.trapezoid(h['forcing']['supply'],h['forcing']['time']))
    reserve=np.asarray(r['gas_reserve_species_kg']).sum(axis=1)
    timings={}
    for key,mode in [('SOC','min'),('warm_K','max'),('load_MW','max')]:
        arr=np.asarray(hist[key]);i=int(np.argmin(arr) if mode=='min' else np.argmax(arr))
        timings[key]=dict(value=float(arr[i]),time_s=float(t[i]))
    i=int(np.argmin(reserve));timings['reserve_kg']=dict(value=float(reserve[i]),time_s=float(t[i]))
    net=r['net_liquid_kg'];payoff=h['dry_kg']*period/(86400*net) if net>0 else None
    return dict(feasible=r['feasible'],failed_constraints=failures,closure=r['closure'],audits=r['audits'],
        supply_kg=supply,admitted_kg=sum(led[k] for k in ('in_N2','in_O2','in_Ar')),
        consumed_propellant_kg=sum(led[k] for k in ('prop_N2','prop_O2','prop_Ar')),
        net_liquid_kg=net,diagnostic_payoff_days=payoff,
        operating_payoff_days=payoff if r['feasible'] and not failures else None,
        energy=energy,limiting_times=timings,valve_events=r['reserve_events'],
        state_register=['five chamber species inventories and energies','five rack enthalpies','battery energy','waste-heat buffer energy','rotor energies','reserve species and energy','liquid product species'],
        disposition='Compact historical regression; full-history integral summaries retained, no new simulation' if stats is not None else 'Observed saved-cycle audit; no state reset, capacity resizing, or new simulation')

def warm_capacity_MWh(d,c):
    # Historical reproduction loads its archived primary package, which has only
    # the original constant-cp inventory. Never mix current physics into it.
    if getattr(c,'warm_store_model','generic')=='generic':
        return d.warm_store_kg*c.buffer_cp_J_kg_K*(d.warm_max_K-d.warm_initial_K)/3.6e9
    from atmo_scoops.transient.warm_store import model
    store=model(d,c)
    return (store.energy(d.warm_max_K)-store.energy(d.warm_initial_K))/3.6e9

def build(config,batch_kg=None,cycle=None):
    d,c=read_config(config);config=dict(design=asdict(d),capabilities=asdict(c));root=None
    if batch_kg is not None:config,root=perigee_for_batch(config,batch_kg);d,c=read_config(config)
    h=compile_hardware(d,c);f=h['forcing'];mass_rows=h['masses_kg']
    if abs(sum(mass_rows.values())-h['dry_kg'])>1e-6:raise ValueError('Mass ledger mismatch')
    report=dict(register=register(config),mass_kg=mass_rows,dry_kg=h['dry_kg'],volume=volume_ledger(d,c,h),
        column_root=root,incident_kg=float(np.trapezoid(f['supply'],f['time'])),period_s=h['orbit'].period,
        geometry=dict(outside_m=h['outside_m'],length_m=h['length_m'],stages=h['stage_packing']['stages'],
            receiver_radius_m=h['stage_packing']['receiver_radius_m'],reserve_depth_m=d.reserve_depth_m),
        racks=[{k:g[k] for k in ('mass_kg','solid_m3','envelope_m3','rack_depth_m','gas_m3')} for g in h['geometry']],
        schedule=dict(start_s=h['start_s'],end_s=h['end_s'],burn_interval_s=[-d.burn_s/2,d.burn_s/2],
            pump_stop_s=d.pump_stop_s,processing_interval_s=[d.plant_start_s,d.plant_stop_s],
            array_motion_s=h['array_motion_s'],radiator_motion_s=h['radiator_motion_s'],rack_motion_s=h['rack_motion_s'].tolist()),
        installed=dict(dive_motor_MW=list(d.motor_MW),coast_motor_MW=d.coast_motor_MW,
            plant_MW=d.plant_electric_MW,bus_MW=d.bus_MW,battery_MW=d.battery_MW,battery_MWh=d.battery_MWh,
            solar_nominal_MW=d.solar_area_m2*c.solar_W_m2/1e6,
            warm_storage_usable_MWh=warm_capacity_MWh(d,c)),
        forward_integrations=0,cycle=None,
        fixed_scope='31.7 m outside diameter, L/D=10. Reserve partition is an internal provisional input, not a project requirement.',
        unresolved=['pressure target does not size batch or compressors (#22)',
            'shell thickness is charged in mass but not yet separate fluid displacement (#22)',
            'reserve partition not automatically sized (#4)',
            'component ratings retained as explicit provisional inputs; automatic pressure/coast resizing belongs to #22/#24',
            'numerically matched incident supply does not establish capture or survivability'])
    if cycle is not None:report['cycle']=cycle_audit(config,h,cycle)
    return config,report

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path);p.add_argument('--cycle',type=Path)
    p.add_argument('--batch-kg',type=float);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if not a.config and not a.cycle:p.error('Provide config or saved cycle')
    r=read_result(a.cycle) if a.cycle else None
    source=json.loads(a.config.read_text()) if a.config else r['inputs']
    config,report=build(source,a.batch_kg,r)
    report['sources']={}
    for name,path in [('config',a.config),('cycle',a.cycle)]:
        if path is None:continue
        if path.exists():record=dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        else:
            from investigations.model_evidence.fixtures import entry,verify_replacement
            item=entry(path)
            if item is None:raise FileNotFoundError(path)
            verify_replacement(path,item['original_sha256'])
            record=dict(path=str(path),original_sha256=item['original_sha256'],fixture=item['fixture'],fixture_sha256=item['fixture_sha256'],kind='compact historical fixture')
        report['sources'][name]=record
    a.output.mkdir(parents=True,exist_ok=True)
    (a.output/'config.json').write_text(json.dumps(config,indent=2)+'\n')
    (a.output/'worksheet.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(output=str(a.output),dry_kg=report['dry_kg'],incident_kg=report['incident_kg'],
        volume_residual_m3=report['volume']['sum_residual_m3'],feasible=report['cycle']['feasible'] if r else None)))

if __name__=='__main__':main()
