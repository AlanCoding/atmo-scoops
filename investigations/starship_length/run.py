"""Bounded nine-metre length/rack continuation with a diagnostic first row."""
import argparse,hashlib,json,signal,time
from pathlib import Path
from copy import deepcopy
from functools import lru_cache
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.front_row import evaluate as row_temperature
from atmo_scoops.transient.plate_optimize import constraint_vector
from atmo_scoops.transient.io import write_trajectory
from investigations.pressure_coordinates.column import incident_batch,perigee_for_batch
from investigations.coupled_sizing.compiler import EXTENSIVE
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent
SOURCE=Path('investigations/diameter_length/d9_ld15_startup.inputs.json')
BASE=json.loads(SOURCE.read_text())
H0=compile_hardware(*read_config(BASE));B0=incident_batch(BASE)

@lru_cache(maxsize=1024)
def altitude(q):return perigee_for_batch(BASE,B0*q)[1]['perigee_km']


def build(x):
    # L/D, supply ratio, total rack multiplier relative to mass-scaled source,
    # initial reserve mass / source scaled mass, initial reserve temperature.
    ld,q,rack,reserve,T=map(float,x)
    cfg=deepcopy(BASE);d=cfg['design'];b=BASE['design']
    d.update(length_diameter=ld,perigee_km=altitude(q),gas_initial_K=T)
    d['rack_depth_m']=[v*q*rack for v in b['rack_depth_m']]
    for k in EXTENSIVE:d[k]=b[k]*q
    d['warm_store_kg']*=2.;d['warm_radiator_m2']*=1.3
    d['battery_MWh']*=1.2;d['solar_area_m2']*=1.15
    d['motor_MW']=[b['motor_MW'][0]]+[v*q for v in b['motor_MW'][1:]]
    d['suction_m3_s']=[b['suction_m3_s'][0]]+[v*q for v in b['suction_m3_s'][1:]]
    d['coast_suction_m3_s']=b['coast_suction_m3_s']*q
    d['reserve_depth_m']=1.5+(b['reserve_depth_m']-1.5)*q
    d['gas_reserve_kg']=b['gas_reserve_kg']*q*reserve
    d['feed_area_m2']=b['feed_area_m2']*q;d['reserve_valve_area_m2']=b['reserve_valve_area_m2']*q
    h=compile_hardware(*read_config(cfg))
    d['bus_MW']=d['battery_MW']=h['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    h=compile_hardware(*read_config(cfg))
    # A fixed budget is supplied by the saved family once initialized. During
    # worksheet construction only, size a nominal 80%-occupied equipment bay.
    f=HERE/'family.json'
    if f.exists():
        family=json.loads(f.read_text());d['aft_equipment_allowance_m3']=family['equipment_per_batch_m3']*q
    else:d['aft_equipment_allowance_m3']=h['stage_packing']['aft_required_m3']/.8
    d.update(rtol=1e-8,max_step_s=5.,max_rhs_evaluations=250000)
    h=compile_hardware(*read_config(cfg))
    return cfg,h


def seed(ld=15.,rack=4.):
    def residual(q):
        try:_,h=build([ld,q,rack,1.,BASE['design']['gas_initial_K']])
        except ValueError as exc:
            if any(z in str(exc) for z in ('Packages exceed','exceed fixed hull','exceeds receiver')):return -1
            raise
        return h['geometry'][-1]['gas_m3']/H0['geometry'][-1]['gas_m3']-q
    q=brentq(residual,.3,1.,xtol=1e-8)
    x=[ld,q,rack,1.,BASE['design']['gas_initial_K']];cfg,h=build(x)
    if abs(residual(q))>1e-5:raise ValueError('Storage seed did not match')
    family=dict(x=x,equipment_per_batch_m3=cfg['design']['aft_equipment_allowance_m3']/q,
                source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                coordinates=['length_diameter','batch_ratio','rack_multiplier','reserve_mass_factor','reserve_initial_K'])
    (HERE/'family.json').write_text(json.dumps(family,indent=2)+'\n')
    return x


def evaluate(x,name,tight=False):
    path=HERE/(name+'.json');cfg,h=build(x)
    if tight:cfg['design'].update(rtol=1e-9,max_step_s=2.5)
    sha=equation_hash()
    if path.exists():
        r=json.loads(path.read_text())
        if r['inputs']!=cfg or r['model_sha256']!=sha:raise ValueError('Existing evidence differs')
        return r
    start=time.monotonic()
    def timeout(*_):raise TimeoutError('300 s full-cycle budget')
    signal.signal(signal.SIGALRM,timeout);signal.alarm(300)
    try:
        # Tight replay also refines the saved boundary histories used by the
        # independent row calculation; reducing only its ODE step is not enough.
        r=simulate(cfg,samples=1601 if tight else 401);front=row_temperature(r,.25 if tight else .5)
        names,cv=constraint_vector(r)
        # Physical constraints, with explicit scaling of admission and fill.
        for i,n in enumerate(names):
            if n=='full_capture':cv[i]/=.001
            if n=='receiver_fill_Pa':cv[i]=1-abs(r['closure']['receiver_fill_Pa'])/50
        out={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','closure','margins','audits')}
        out.update(front_row=front,cycle_feasible=r['feasible'],feasible=front['conditional_candidate_feasible'],
                   objective_days=front['objective_days'],constraint_names=names+['front_row_K'],
                   constraints=[*cv.tolist(),front['temperature_margin_K']/100],
                   capture_fraction=1-r['closure']['missed_capture_kg']/incident_batch(cfg),
                   receiver_m3=h['geometry'][-1]['gas_m3'],equipment_utilization=h['stage_packing']['aft_utilization'],
                   eq=[r['closure']['receiver_fill_Pa']/100,sum(r['closure']['gas_reserve_species_kg']),r['closure']['gas_reserve_MJ']],
                   failed={k:v for k,v in r['margins'].items() if v< -1e-7})
        local=Path('.local-artifacts/starship_length');local.mkdir(parents=True,exist_ok=True)
        write_trajectory(local/(name+'.json'),r)
    except Exception as exc:out=dict(error=repr(exc),feasible=False)
    finally:signal.alarm(0)
    out.update(x=list(x),inputs=cfg,seconds=time.monotonic()-start,model_sha256=sha)
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:out[k] for k in ('x','seconds','feasible','diagnostic_payoff_days','eq','failed','error') if k in out}|({'front_K':out['front_row']['policy']['limit_K']-out['front_row']['temperature_margin_K']} if 'front_row' in out else {})),flush=True)
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seed','evaluate']);p.add_argument('--x');p.add_argument('--name',default='seed');p.add_argument('--tight',action='store_true');a=p.parse_args()
    x=seed() if a.action=='seed' else json.loads(a.x)
    evaluate(x,a.name,a.tight)

if __name__=='__main__':main()
