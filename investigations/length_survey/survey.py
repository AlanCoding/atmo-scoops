"""Capacity-scaled length survey with allocated equipment space.

Worksheet roots do not integrate a flight. Every validation/restoration trial is
one separately saved forward cycle. No hidden cycle closure or forced admission.
"""
from copy import deepcopy
from dataclasses import asdict
from functools import lru_cache
import argparse
import hashlib
import json
import math
from pathlib import Path
import signal
import time
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.model_evidence.fixtures import read_regression
from investigations.coupled_sizing.compiler import EXTENSIVE, shell_ledger
from investigations.pressure_coordinates.column import incident_batch, perigee_for_batch
from investigations.apogee_sizing.worksheet import availability
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent
SOURCE=Path('investigations/diameter_length/source.fixture.json.gz')
LOCAL=Path('.local-artifacts/length_survey')


def prepare(ld, utilization=.8):
    if not 0<utilization<=1:raise ValueError('Equipment utilization must be in (0,1]')
    source=read_regression(SOURCE)
    bd,bc=read_config(source['inputs'])
    base=dict(design=asdict(bd),capabilities=asdict(bc))
    b=base['design'];c=base['capabilities'];old=compile_hardware(bd,bc)
    incident0=incident_batch(base);V0=old['geometry'][4]['gas_m3']
    # The saved source predates the new clearance travel. Preserve its gross
    # generation with the current deployment law, rather than credit free energy.
    legacy=deepcopy(base);legacy['capabilities']['solar_clearance_lengths']=0.
    solar0=b['solar_area_m2']*availability(legacy,b['solar_area_m2'])
    stats=source['_regression_fixture']['full_history_statistics']
    total0=stats['history/load_MW']['integral'][0]
    prop0=old['thrust_W']/1e6*b['burn_s']
    @lru_cache(maxsize=100)
    def altitude(batch):
        # Column inversion is independent of layout. Use known-fit hardware
        # while solving the orbit, then compile the actual candidate layout.
        return perigee_for_batch(base,incident0*batch)[1]['perigee_km']
    def at(batch, allowance=0.):
        cfg=deepcopy(base);d=cfg['design']
        d['length_diameter']=ld;d['perigee_km']=altitude(batch)
        d['rack_depth_m']=[x*batch for x in b['rack_depth_m']]
        for key in EXTENSIVE:d[key]=b[key]*batch
        # Reserve free volume, not its head depth, follows the capacity scale.
        hd=c['head_depth_m'];A=math.pi*b['bore_m']**2/4
        d['reserve_depth_m']=hd+(old['gas_system']['usable_internal_m3']*batch-math.pi*hd**3/3)/A
        for key in ('gas_reserve_kg','reserve_valve_area_m2','feed_area_m2'):
            d[key]=b[key]*batch
        d['motor_MW']=[x*batch for x in b['motor_MW']]
        # First suction volume stays roughly fixed at fixed inlet area as ram
        # density grows. Later banks retain nominal pressure/head family and
        # provisionally scale displacement with throughput. Verify actual states.
        d['suction_m3_s']=[b['suction_m3_s'][0]]+[x*batch for x in b['suction_m3_s'][1:]]
        d['coast_suction_m3_s']=b['coast_suction_m3_s']*batch
        h=compile_hardware(*read_config(cfg))
        # Preserve the source's motor allowance for rotor startup when inertia
        # does not scale with batch. This is separate from flow power scaling.
        d['motor_MW']=[p+max(0.,z['spin_energy_J']-z0['spin_energy_J']*batch)/
                       (c['eta_motor']*(d['pump_lead_s']-120)*1e6)
                       for p,z,z0 in zip(d['motor_MW'],h['banks'],old['banks'])]
        prop_ratio=h['thrust_W']/old['thrust_W']
        spin=sum(z['spin_energy_J'] for z in h['banks']+h['coast_banks'])
        spin0=sum(z['spin_energy_J'] for z in old['banks']+old['coast_banks'])
        energy_ratio=(total0*batch+prop0*(prop_ratio-batch)+max(0.,spin-spin0*batch)/c['eta_motor']/1e6)/total0
        for key in ('battery_MWh','warm_store_kg','warm_radiator_m2'):
            d[key]=b[key]*energy_ratio
        target=solar0*energy_ratio
        d['solar_area_m2']=brentq(lambda a:a*availability(cfg,a)-target,
                                .5*b['solar_area_m2']*energy_ratio,2*b['solar_area_m2']*energy_ratio)
        peak=h['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
        d['bus_MW']=d['battery_MW']=peak
        h=compile_hardware(*read_config(cfg))
        d['aft_equipment_allowance_m3']=allowance or h['stage_packing']['aft_required_m3']/utilization
        h=compile_hardware(*read_config(cfg))
        return cfg,h
    def residual(batch):
        try:_,h=at(batch)
        except ValueError as exc:
            if any(v in str(exc) for v in ('Packages exceed','exceed fixed hull','exceeds receiver','Rack mechanisms exceed')):return -1.
            raise
        return h['geometry'][4]['gas_m3']/V0-batch
    grid=np.linspace(.5,1.8,27);values=[residual(x) for x in grid]
    brackets=[(a,z) for a,z,u,v in zip(grid[:-1],grid[1:],values[:-1],values[1:]) if u>0 and v<0]
    if len(brackets)!=1:raise ValueError('Need one bracketed storage/scale root in 0.5–1.8')
    batch=brentq(residual,*brackets[0],xtol=1e-9);cfg,h=at(batch)
    if abs(h['geometry'][4]['gas_m3']/V0-batch)>1e-7:raise ValueError('Packing boundary is not a storage-matching root')
    return dict(base_config=cfg,batch_scale=batch,source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                incident_kg=incident0*batch,receiver_volume_residual_m3=h['geometry'][4]['gas_m3']-V0*batch,
                target_utilization=utilization,source_receiver_gas_m3=V0,
                scope='Existing diameter and deployable plates; capacity worksheet, not a feasible cycle or optimizer result.')


def candidate(family,x):
    """Small explicit outer correction of batch and reserve initial state.

    Already allocated geometry and racks remain fixed. Power ratings follow
    corrected duty; dive-bank suction/head topology stays fixed. Small changes
    in other packages consume equipment headroom.
    """
    cfg=deepcopy(family['base_config']);d=cfg['design'];b=family['base_config']['design']
    ratio,dm,dT=map(float,x)
    if not .94<=ratio<=1.06 or abs(dm)>500 or abs(dT)>30:raise ValueError('Outside declared restoration trust box')
    cfg,_=perigee_for_batch(cfg,family['incident_kg']*ratio);d=cfg['design']
    for key in EXTENSIVE:d[key]=b[key]*ratio
    d['motor_MW']=[v*ratio for v in b['motor_MW']]
    # Small restoration retains the already installed dive-bank envelopes.
    # Full-cycle flow checks decide whether that capacity remains sufficient.
    d['coast_suction_m3_s']=b['coast_suction_m3_s']*ratio
    d['gas_reserve_kg']=b['gas_reserve_kg']+dm;d['gas_initial_K']=b['gas_initial_K']+dT
    h=compile_hardware(*read_config(cfg))
    d['bus_MW']=d['battery_MW']=h['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    return cfg


def evaluate(family,x,path,tight=False):
    path=Path(path)
    cfg=candidate(family,x)
    if tight:cfg['design'].update(rtol=1e-9,max_step_s=2.5)
    fingerprint=equation_hash()
    if path.exists():
        old=json.loads(path.read_text())
        if old['inputs']!=cfg or old['model_sha256']!=fingerprint:raise ValueError('Evidence conflict: use a new output name')
        return old
    path.parent.mkdir(parents=True,exist_ok=True);LOCAL.mkdir(parents=True,exist_ok=True)
    began=time.monotonic()
    def deadline(*_):raise TimeoutError('300-second cycle budget; numerical failure, not physical rejection')
    previous=signal.signal(signal.SIGALRM,deadline);signal.alarm(300)
    try:
        r=simulate(cfg,samples=401)
        h=compile_hardware(*read_config(cfg));cl=r['closure'];p=h['stage_packing']
        row={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','closure','margins','audits')}
        row.update(eq=[cl['receiver_fill_Pa']/100,sum(cl['gas_reserve_species_kg'])/100,cl['gas_reserve_MJ']/10],
                   failed={k:v for k,v in r['margins'].items() if v < -1e-7},
                   length_m=h['length_m'],perigee_km=cfg['design']['perigee_km'],
                   capture_fraction=1-cl['missed_capture_kg']/incident_batch(cfg),
                   incident_kg=incident_batch(cfg),lost_kg=sum(r['ledger']['lost_'+s][-1] for s in ('N2','O2','Ar')),
                   propellant_kg=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar')),
                   masses_kg=h['masses_kg'],rack_masses_kg=[g['mass_kg'] for g in h['geometry']],
                   gas_volumes_m3=[g['gas_m3'] for g in h['geometry']],reserve_volume_m3=h['gas_system']['usable_internal_m3'],
                   equipment_required_m3=p['aft_required_m3'],equipment_allocated_m3=p['aft_displacement_m3'],equipment_utilization=p['aft_utilization'],
                   skin_impulse_fraction=h['skin_impulse_fraction'],skin_impulse_Ns=h['skin_friction']['impulse_Ns'],
                   shell=shell_ledger(cfg,h),peak_pressures_Pa=np.max(r['history']['pressure_Pa'],axis=0).tolist())
        write_trajectory(LOCAL/(path.parent.name+'_'+path.stem+'.json'),r)
    except Exception as exc:row=dict(error=repr(exc),feasible=False)
    finally:signal.alarm(0);signal.signal(signal.SIGALRM,previous)
    row.update(inputs=cfg,x=list(x),seconds=time.monotonic()-began,model_sha256=fingerprint,
               driver_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    path.write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps({k:row[k] for k in ('x','seconds','feasible','operating_payoff_days','eq','failed','error') if k in row}),flush=True)
    return row


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','budget','evaluate']);p.add_argument('--ld',type=float,required=True);p.add_argument('--x',default='[1,0,0]');p.add_argument('--name',default='seed');p.add_argument('--tight',action='store_true');p.add_argument('--battery-factor',type=float,default=1.05);a=p.parse_args()
    folder=HERE/f'ld{a.ld:g}';folder.mkdir(parents=True,exist_ok=True);fp=folder/'family.json'
    if a.action=='prepare':
        fam=prepare(a.ld)
        initial=folder/'family_initial.json'
        if initial.exists() and json.loads(initial.read_text())!=fam:raise ValueError('Initial family already exists')
        initial.write_text(json.dumps(fam,indent=2)+'\n')
        if not fp.exists():fp.write_text(json.dumps(fam,indent=2)+'\n')
        print(json.dumps({k:fam[k] for k in ('batch_scale','incident_kg','receiver_volume_residual_m3')}),flush=True)
    elif a.action=='budget':
        if not 1<=a.battery_factor<=1.2:raise ValueError('Battery correction outside 1–1.2 sizing scope')
        fam=json.loads((folder/'family_initial.json').read_text())
        fam['base_config']['design']['battery_MWh']*=a.battery_factor
        fam['sizing_correction']=dict(battery_energy_factor=a.battery_factor,reason=f'The full-cycle seeds exhaust usable battery near end of reboost under longer solar clearance travel. Add {100*(a.battery_factor-1):g}% energy capacity; keep tank and allocated equipment volumes fixed.')
        compile_hardware(*read_config(fam['base_config']))
        if fp.exists() and 'sizing_correction' in json.loads(fp.read_text()) and json.loads(fp.read_text())!=fam:raise ValueError('Corrected family already exists')
        fp.write_text(json.dumps(fam,indent=2)+'\n')
    else:evaluate(json.loads(fp.read_text()),json.loads(a.x),folder/(a.name+'.json'),a.tight)

if __name__=='__main__':main()
