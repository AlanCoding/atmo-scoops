"""Explicit local capacity correction for the shorter survey endpoint.

The 285.3 m seed is not accepted with spilled collection. Increase first-bank
suction by a declared factor, pay its installed mass, startup energy and recovery hardware,
and use the existing annulus headroom. Preserve the requested incident batch.
"""
from copy import deepcopy
import json
import argparse
from scipy.optimize import brentq
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from .survey import HERE,evaluate
from investigations.apogee_sizing.worksheet import availability


def resize(family,factor=1.05):
    f=deepcopy(family);cfg=f['base_config'];d=cfg['design'];c=cfg['capabilities']
    old=compile_hardware(*read_config(cfg))
    old_area=d['solar_area_m2'];target=old_area*availability(cfg,old_area)
    d['suction_m3_s'][0]*=factor;d['motor_MW'][0]*=factor
    h=compile_hardware(*read_config(cfg))
    extra=(h['banks'][0]['spin_energy_J']-old['banks'][0]['spin_energy_J'])/c['eta_motor']
    # Carry the extra startup duty in batteries and regenerate it during coast.
    usable=d['battery_initial_soc']-(1-c['battery_usable'])
    d['battery_MWh']+=extra/3.6e9/(usable*c['discharge_eta'])
    d['solar_area_m2']=brentq(lambda A:A*availability(cfg,A)-target-extra/(c['charge_eta']*c['discharge_eta']*c['solar_W_m2']),old_area,old_area*1.1)
    # Conservative: allow the whole additional spin input to reach the warm
    # buffer, with proportional radiator recovery. Full cycle checks actual heat.
    old_store=d['warm_store_kg']
    d['warm_store_kg']+=extra/(c['buffer_cp_J_kg_K']*(d['warm_max_K']-d['warm_initial_K']))
    d['warm_radiator_m2']*=d['warm_store_kg']/old_store
    d['bus_MW']=d['battery_MW']=h['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    hw=compile_hardware(*read_config(cfg))
    f['first_bank_correction']=dict(suction_factor=factor,extra_spin_input_J=extra,
        equipment_utilization=hw['stage_packing']['aft_utilization'],
        reason='Shorter seed has a first-bank flow deficit during the dense pass. Keep the batch; resize capacity instead of accepting spill.')
    return f


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--factor',type=float,default=1.05);parser.add_argument('--name',default='capacity');args=parser.parse_args()
    if not 1<args.factor<=1.2:raise ValueError('First-bank sizing correction limited to 20%')
    folder=HERE/'ld9';before=folder/'family_before_firstbank.json'
    if not before.exists():before.write_text((folder/'family.json').read_text())
    f=resize(json.loads(before.read_text()),args.factor)
    (folder/'family.json').write_text(json.dumps(f,indent=2)+'\n')
    print(json.dumps(f['first_bank_correction']),flush=True)
    evaluate(f,[1,0,0],folder/(args.name+'.json'))

if __name__=='__main__':main()
