"""Continuous apogee family with a fixed discrete coast-bank topology."""
from copy import deepcopy
from investigations.apogee_sizing.worksheet import resize
from investigations.coupled_sizing.compiler import shell_ledger
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def definition(source):
    h=source['hardware'];d=source['inputs']['design']
    return dict(kind='apogee',source=SOURCE,coords=['apogee_delta_100km','batch_and_rack_ratio','reserve_delta_1000kg','reserve_temperature_delta_100K'],
        bounds=[[-1.,0.],[.99,1.01],[-.05,.05],[-.02,.02]],closure_columns=[1,2,3],
        topology=[(b['modules'],b['rows']) for b in h['banks']],coast_topology=[(b['modules'],b['rows']) for b in h['coast_banks']],
        coast_suction_floor_m3_s=d['coast_suction_m3_s'])

def candidate(source,family,x):
    a,b,dm,dT=map(float,x);sd=source['inputs']['design']
    cfg,sizing=resize(source,sd['apogee_km']+100*a,b)
    # Exact identity at the saved origin avoids turning root-finder roundoff
    # into a new baseline. Equations reduce to the same ratios at this point.
    if a==0 and b==1:cfg=deepcopy(source['inputs'])
    d=cfg['design'];d['coast_suction_m3_s']=max(d['coast_suction_m3_s'],family['coast_suction_floor_m3_s'])
    d['gas_reserve_kg']=sd['gas_reserve_kg']+1000*dm;d['gas_initial_K']=sd['gas_initial_K']+100*dT
    d['rtol']=1e-8;d['max_step_s']=5.
    h=compile_hardware(*read_config(cfg))
    for key,banks in [('topology','banks'),('coast_topology','coast_banks')]:
        if [(z['modules'],z['rows']) for z in h[banks]]!=[tuple(z) for z in family[key]]:raise ValueError('Integer bank topology changed; use another outer family')
    sizing.update(shell=shell_ledger(cfg,h),dry_kg=h['dry_kg'],receiver_volume_m3=h['geometry'][4]['gas_m3'],reserve_volume_m3=h['gas_system']['usable_internal_m3'],
        coast_suction_floor_m3_s=family['coast_suction_floor_m3_s'])
    return cfg,sizing
