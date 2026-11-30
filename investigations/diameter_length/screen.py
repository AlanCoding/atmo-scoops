"""Diameter/length packing worksheet; forward replay is a separate acceptance gate.

Preserve receiver storage density and reserve length fraction. Resize extensive
loads with batch, first-bank displacement with mouth area, later-bank displacement
with batch. No promise of preserved thermal or compressor operating points.
"""
from copy import deepcopy
from dataclasses import replace, asdict
from functools import lru_cache
import json
import math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.encounter import orbit_state
from atmo_scoops.orbit import Orbit
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.model_evidence.fixtures import read_regression
from investigations.coupled_sizing.compiler import EXTENSIVE
from investigations.apogee_sizing.worksheet import availability

SOURCE='investigations/diameter_length/source.fixture.json.gz'
HERE=Path(__file__).resolve().parent


def spin_power(energy_J, lead_s, tau_s, eta):
    """Motor rating to reach 99% speed by 120 s before perigee.

    Exact integral of the existing capped first-order rotor-energy controller,
    with compression power supplied separately. This is a declared startup
    margin, not an optimum of motor power or rotor design.
    """
    duration=lead_s-120.;remaining=1-.99**2
    if duration<=-tau_s*math.log(remaining):raise ValueError('Startup lead too short for the existing controller')
    def elapsed(u):return 1/u-tau_s+tau_s*math.log(u*tau_s/remaining)
    u=brentq(lambda u:elapsed(u)-duration,remaining/tau_s,1/tau_s,xtol=1e-14)
    return energy_J*u/eta


def build(source, diameter, ld, charge_reboost_difference=True, startup_sized=True):
    bd,bc=read_config(source['inputs']);base=dict(design=asdict(bd),capabilities=asdict(bc));b=base['design'];c=base['capabilities']
    scale=diameter/(b['bore_m']+2*b['clearance_m']);area_scale=scale**2
    V0=source['hardware']['geometry'][4]['gas_m3']
    oldhw=compile_hardware(*read_config(base))
    original_prop=sum(source['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar'))
    stats=source.get('_regression_fixture',{}).get('full_history_statistics',{})
    energy0=stats.get('history/load_MW',{}).get('integral',[float(np.trapezoid(source['history']['load_MW'],source['time_s']))])[0]
    prop_energy0=oldhw['thrust_W']/1e6*b['burn_s']
    spin0=sum(z['spin_energy_J'] for z in oldhw['banks']+oldhw['coast_banks'])
    incident0=float(np.trapezoid(oldhw['forcing']['supply'],oldhw['forcing']['time']))
    old=deepcopy(base);old['capabilities']['solar_clearance_lengths']=0.
    solar_target=b['solar_area_m2']*availability(old,b['solar_area_m2'])
    atm=make_profile('reference')
    atm=replace(atm,alt_km=np.r_[atm.alt_km,1000.01,max(1001.,b['apogee_km']+1)],density=np.r_[atm.density,1e-100,1e-100],fractions=np.vstack([atm.fractions,atm.fractions[-1],atm.fractions[-1]]),temperature=np.r_[atm.temperature,atm.temperature[-1],atm.temperature[-1]])
    @lru_cache(maxsize=200)
    def perigee(batch):
        def f(h):
            o=Orbit(h,b['apogee_km']);start=-max(1200.,b['burn_s']/2+c['spin_s']+10,b['pump_lead_s']+10)
            t=np.linspace(start,start+o.period,2401);phase=np.where(t>o.period/2,t-o.period,t)
            st=orbit_state(o,phase,atm)
            return float(np.trapezoid(math.pi*(b['bore_m']*scale)**2/4*st['density_kg_m3']*st['speed_m_s'],t))-incident0*batch
        return brentq(f,75.,110.,xtol=1e-8)
    def at(batch):
        cfg=deepcopy(base);d=cfg['design'];cfg['capabilities']['solar_clearance_lengths']=1.
        d['bore_m']=b['bore_m']*scale;d['clearance_m']=b['clearance_m']*scale;d['length_diameter']=ld
        d['reserve_depth_m']=b['reserve_depth_m']*scale*ld/b['length_diameter']
        d['rack_depth_m']=[v*batch/area_scale for v in b['rack_depth_m']]
        for k in EXTENSIVE:d[k]=b[k]*batch
        for k in ('gas_reserve_kg','reserve_kg','gas_thermal_UA_W_K','feed_area_m2','battery_MW','bus_MW'):
            d[k]=b[k]*batch
        d['reserve_valve_area_m2']=b['reserve_valve_area_m2']*area_scale
        d['motor_MW']=[v*batch for v in b['motor_MW']]
        d['suction_m3_s']=[b['suction_m3_s'][0]*area_scale]+[v*batch for v in b['suction_m3_s'][1:]]
        d['coast_suction_m3_s']=b['coast_suction_m3_s']*batch
        d['perigee_km']=perigee(batch)
        hw=compile_hardware(*read_config(cfg))
        spin=sum(z['spin_energy_J'] for z in hw['banks']+hw['coast_banks'])
        if startup_sized:
            # Rotor inertia follows swept-volume topology, not collected mass.
            # Pay startup and fluid compression together; do not let a tiny
            # batch-scaled motor spend the entire encounter merely accelerating.
            d['motor_MW']=[p+spin_power(z['spin_energy_J'],d['pump_lead_s'],c['spin_s'],c['eta_motor'])/1e6 for p,z in zip(d['motor_MW'],hw['banks'])]
            d['gas_reserve_kg']=b['gas_reserve_kg']*hw['gas_system']['usable_internal_m3']/source['hardware']['gas_system']['usable_internal_m3']
        # Reboost does not scale exactly with collected mass: shear and the
        # finite-burn penalty change. Charge that difference to the energy
        # package as well as peak power and propellant, before volume matching.
        prop_ratio=hw['thrust_W']/oldhw['thrust_W']
        energy_ratio=(energy0*batch+prop_energy0*(prop_ratio-batch))/energy0 if charge_reboost_difference else batch
        if startup_sized:
            energy_ratio+=max(0.,spin-spin0*batch)/c['eta_motor']/1e6/energy0
            d['feed_area_m2']=b['feed_area_m2']*max(batch,prop_ratio)
        for k in ('battery_MWh','warm_store_kg','warm_radiator_m2'):
            d[k]=b[k]*energy_ratio
        d['solar_area_m2']=brentq(lambda A:A*availability(cfg,A)-solar_target*energy_ratio,0.4*b['solar_area_m2']*energy_ratio,2*b['solar_area_m2']*energy_ratio)
        peak=hw['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
        d['bus_MW']=d['battery_MW']=peak
        hw=compile_hardware(*read_config(cfg))
        return cfg,hw
    def residual(batch):
        try:
            cfg,h=at(batch)
        except ValueError as exc:
            if any(x in str(exc) for x in ('Packages exceed','exceed fixed hull','exceeds receiver')):
                return -1.  # Explicit overpacking: not an accepted cycle/result.
            raise
        return h['geometry'][4]['gas_m3']/V0-batch
    grid=np.geomspace(.001, max(.15,scale**3*ld/b['length_diameter']*2),36)
    vals=[]
    for x in grid:
        try: vals.append(residual(float(x)))
        except ValueError:vals.append(None)
    brackets=[(float(a),float(z)) for a,z,u,v in zip(grid[:-1],grid[1:],vals[:-1],vals[1:]) if u is not None and v is not None and u>0 and v<0]
    if not brackets:raise ValueError('No positive receiver-volume/batch root in declared grid')
    batch=brentq(residual,*brackets[0],xtol=1e-10);cfg,h=at(batch)
    net=(source['net_liquid_kg']+original_prop)*batch-h['propellant_reference_kg'] if charge_reboost_difference else source['net_liquid_kg']*batch;o=Orbit(cfg['design']['perigee_km'],b['apogee_km'])
    if net<=0:raise ValueError('Worksheet propulsion consumes all useful collected gas')
    return cfg,dict(diameter_m=diameter,length_diameter=ld,length_m=h['length_m'],batch_ratio=batch,
        receiver_gas_m3=h['geometry'][4]['gas_m3'],receiver_depth_m=h['geometry'][4]['depth_m'],reserve_depth_m=cfg['design']['reserve_depth_m'],
        perigee_km=cfg['design']['perigee_km'],dry_kg=h['dry_kg'],masses_kg=h['masses_kg'],
        net_liquid_proxy_kg=net,payoff_proxy_days=h['dry_kg']/net*o.period/86400,
        skin_incident_fraction=h['skin_impulse_fraction'],solar_area_m2=cfg['design']['solar_area_m2'],solar_motion_s=h['array_motion_s'],
        stage_packing=h['stage_packing'],banks=[{k:z[k] for k in ('modules','rows','bank_length_m','total_kg','spin_energy_J')} for z in h['banks']],
        startup_motor_sizing=startup_sized,motor_MW=cfg['design']['motor_MW'],
        volume_residual_m3=h['geometry'][4]['gas_m3']-V0*batch,
        qualification='Packing/column worksheet with scaled product proxy. NOT a closed cycle, optimized design or validated payoff.')


def main():
    source=read_regression(SOURCE);rows=[]
    for diameter,lds in ((9.,(10.,12.,15.)),(31.7,(10.,10.4))):
        for ld in lds:
            name=f'd{diameter:g}_ld{ld:g}'
            try:
                cfg,row=build(source,diameter,ld)
                (HERE/(name+'.inputs.json')).write_text(json.dumps(cfg,indent=2)+'\n')
            except Exception as exc:row=dict(diameter_m=diameter,length_diameter=ld,error=str(exc))
            rows.append(row);print(json.dumps({k:v for k,v in row.items() if k not in ('masses_kg','stage_packing','banks')}),flush=True)
    (HERE/'screen.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__=='__main__':main()
