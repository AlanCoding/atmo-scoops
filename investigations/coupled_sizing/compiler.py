"""Grouped physical sizing and explicit outer closure coordinates.

Pressure is an outer family input. Within a family, topology is fixed and a
constrained solve chooses batch, total rack inventory and initial reserve state.
One configuration still means exactly one forward cycle.
"""
from copy import deepcopy
from pathlib import Path
import math
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.reduced_coordinates import rack_allocation,with_total_rack_mass
from investigations.pressure_coordinates.column import incident_batch,perigee_for_batch
from investigations.pressure_coordinates.duty_sizing import wall_displacement
from investigations.reserve_sizing.reduced import predict

SOURCE=Path('results/transient/reserve_sizing/selected_replay.json.gz')
EXTENSIVE=('solar_area_m2','battery_MWh','warm_store_kg','warm_radiator_m2',
 'plant_flow_kg_s','plant_electric_MW','coast_motor_MW','precool_UA_W_K','condenser_UA_W_K','liquid_tank_m3')

def shell_ledger(config,hw):
    """Explicit occupancy of existing radial/head allowances, not a second debit.

    Bore and receiver radii are internal dimensions. Their shell goes outward
    into the previously reserved radial clearance and head-shape space.
    """
    d,c=read_config(config);r=d.bore_m/2;outer=r+d.clearance_m
    radial=math.pi*(outer**2-r**2)*hw['length_m'];barrel_used=0.;heads_used=0.;rows=[]
    for i,g in enumerate(hw['geometry'][1:],1):
        radius=hw['stage_packing']['receiver_radius_m'] if i==4 else r
        w=wall_displacement(radius,g['depth_m'],c.head_depth_m,d.rated_pressure_Pa[i-1])
        barrel=2*math.pi*radius*(g['depth_m']-2*c.head_depth_m)*w['barrel_thickness_m']
        heads=w['inward_volume_m3']-barrel
        allowance=math.pi*radius**2*g['depth_m']-g['gross_m3']
        rows.append(dict(component=f'chamber_{i+1}',barrel_m3=barrel,heads_m3=heads,head_allowance_m3=allowance,head_margin_m3=allowance-heads,
                         radial_margin_m=d.clearance_m-w['barrel_thickness_m']))
        barrel_used+=barrel;heads_used+=heads
    w=wall_displacement(r,d.reserve_depth_m,c.head_depth_m,d.rated_pressure_Pa[-1])
    barrel=2*math.pi*r*(d.reserve_depth_m-2*c.head_depth_m)*w['barrel_thickness_m'];heads=w['inward_volume_m3']-barrel
    allowance=math.pi*r*r*d.reserve_depth_m-hw['gas_system']['usable_internal_m3']
    rows.append(dict(component='reserve',barrel_m3=barrel,heads_m3=heads,head_allowance_m3=allowance,head_margin_m3=allowance-heads,radial_margin_m=d.clearance_m-w['barrel_thickness_m']))
    barrel_used+=barrel;heads_used+=heads
    return dict(rows=rows,radial_clearance_m3=radial,barrel_occupied_m3=barrel_used,head_occupied_m3=heads_used,
                remaining_radial_m3=radial-barrel_used,
                interpretation='First-order shell occupancy in already reserved non-gas space; supports/attachments still unqualified')

def grouped_inputs(inputs,batch_ratio,rack_ratio,pressure_ratio,pressure_target_Pa):
    """Density and throughput scale together: Q and head stay reference-sized.

    Their installed ratios/row counts are retained, NOT optimized or free.
    Motors, thermal and energy capacities pay the extensive load scaling.
    Actual gas states/work and capacity sufficiency are tested by the cycle.
    """
    cfg=with_total_rack_mass(inputs,rack_allocation(inputs)['total_kg']*rack_ratio)
    d=cfg['design'];b=inputs['design']
    for name in EXTENSIVE:d[name]=b[name]*batch_ratio
    d['motor_MW']=[v*batch_ratio for v in b['motor_MW']]
    # Nominal pressure allocation follows density scaling. No extra stages are
    # silently introduced during continuous finite differences.
    d['rated_pressure_Pa']=[v*pressure_ratio for v in b['rated_pressure_Pa']]
    d['receiver_fill_Pa']=pressure_target_Pa
    d['gas_reserve_kg']=b['gas_reserve_kg']*batch_ratio
    cfg,column=perigee_for_batch(cfg,incident_batch(inputs)*batch_ratio)
    h=compile_hardware(*read_config(cfg));peak=h['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    cfg['design']['bus_MW']=peak;cfg['design']['battery_MW']=peak
    return cfg,column

def grouped(source,batch_ratio,rack_ratio,pressure_ratio):
    return grouped_inputs(source['inputs'],batch_ratio,rack_ratio,pressure_ratio,
        float(np.max(np.asarray(source['history']['pressure_Pa'])[:,4]))*pressure_ratio)

def family(source,pressure_ratio):
    if not .9<=pressure_ratio<=1.2:raise ValueError('Initial pressure family scope is 0.9–1.2')
    cfg,_=grouped(source,pressure_ratio,pressure_ratio,pressure_ratio)
    # An explicitly scaled boundary contract, not a purported forward result.
    boundary=deepcopy(source);boundary['inputs']=cfg
    for key in ('gas_species_kg','gas_reserve_species_kg'):boundary[key]=(np.asarray(boundary[key])*pressure_ratio).tolist()
    for key in ('buffer_kg','buffer_Pa','pressure_Pa'):boundary['history'][key]=(np.asarray(boundary['history'][key])*pressure_ratio).tolist()
    for key in ('prop_N2','prop_O2','prop_Ar'):boundary['ledger'][key]=(np.asarray(boundary['ledger'][key])*pressure_ratio).tolist()
    # Current verified source already has 2.18% actual feed margin. Use a 5%
    # nominal pre-catch sizing margin and validate the full finite-valve path.
    root=brentq(lambda L:predict(boundary,L)['min_feed_ratio']-1.05,80,140,xtol=.001,maxiter=30)
    seed=predict(boundary,root)
    return dict(source=str(SOURCE),pressure_ratio=pressure_ratio,reserve_depth_m=root,
                initial_kg=seed['initial_kg'],initial_K=seed['initial_K'],nominal_feed_ratio=seed['min_feed_ratio'],
                topology=[(b['modules'],b['rows']) for b in source['hardware']['banks']],
                coords=['batch_ratio','total_rack_ratio','reserve_delta_1000kg','reserve_temperature_delta_100K'])

def candidate(source,family,x):
    if family.get('kind')=='plate_scale':
        from investigations.plate_scale.run import candidate as plate_candidate
        return plate_candidate(source,family,x)
    if family.get('kind')=='apogee':
        from investigations.apogee_sizing.family import candidate as coast_candidate
        return coast_candidate(source,family,x)
    b,k,dm,dT=map(float,x)
    if 'base_config' in family:
        cfg,column=grouped_inputs(family['base_config'],b,k,1.,family['receiver_fill_Pa'])
    else:cfg,column=grouped(source,b,k,family['pressure_ratio'])
    d=cfg['design']
    # A topology comparison is a separate family, never a finite-difference
    # coordinate. Its exact capacities and integer allocation are recorded.
    for key,value in family.get('bank_override',{}).items():
        if key not in ('suction_m3_s','head_J_kg'):raise ValueError('Unsupported discrete bank override')
        d[key]=list(value)
    d['reserve_depth_m']=family['reserve_depth_m']
    d['gas_reserve_kg']=family['initial_kg']+1000*dm;d['gas_initial_K']=family['initial_K']+100*dT
    d['rtol']=1e-8;d['max_step_s']=5.
    h=compile_hardware(*read_config(cfg));shell=shell_ledger(cfg,h)
    topology=[(z['modules'],z['rows']) for z in h['banks']]
    if topology!=[tuple(z) for z in family['topology']]:raise ValueError('Topology changed inside a continuous family')
    if shell['remaining_radial_m3']<0 or min(v['head_margin_m3'] for v in shell['rows'])<0 or min(v['radial_margin_m'] for v in shell['rows'])<0:raise ValueError('Pressure shells exceed allocated clearance')
    return cfg,dict(column=column,shell=shell,topology=topology,
        rack_total_kg=h['masses_kg']['racks'],dry_kg=h['dry_kg'],receiver_volume_m3=h['geometry'][4]['gas_m3'],reserve_volume_m3=h['gas_system']['usable_internal_m3'],
        fixed_group='Suction/head/row allocation fixed in this density-scaled bank family; motors and extensive capacities scale with batch')
