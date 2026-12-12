"""v1.0.2 subsystem attribution; compact basis avoids tracking full histories.

Default replay uses allocation_basis.json. --refresh-history extracts shared-use
fractions from the ignored saved reference history. This is accounting, not
independent collector hardware sizing or a new cycle simulation.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SOURCE=ROOT/'investigations/ammonia_fins/cycles/orbit_tight10.json'
PUBLICATION=ROOT/'investigations/ammonia_fins/publication.json'


def extract_basis():
    path=ROOT/'.local-artifacts/ammonia_fins/orbit_tight10.json.gz'
    with gzip.open(path,'rt') as f:r=json.load(f)
    pub=json.loads(PUBLICATION.read_text());hw=r['hardware'];v=r['history']
    t=np.array(r['time_s']);d=r['inputs']['design'];c=r['inputs']['capabilities']
    energy=pub['electrical_MWh'];integ=lambda y:float(np.trapezoid(y,t)/3600)
    load=np.array(v['load_MW']);thrust=np.array(v['thrust_MW']);sun=np.array(v['solar_MW'])
    battery_out=np.maximum(load-sun,0)
    battery_fraction=integ(battery_out*np.divide(thrust,load,out=np.zeros_like(load),where=load>0))/integ(battery_out)
    solar_fraction=(energy['Thrust']+battery_fraction*energy['Battery conversion losses'])/pub['solar_used_MWh']
    bus_fraction=hw['thrust_W']/1e6/d['bus_MW']
    period=hw['end_s']-hw['start_s'];phase=np.where(t>period/2,t-period,t)
    exposure=np.clip((np.abs(phase)-hw['safe_s']-hw['radiator_clearance_s'])/(hw['radiator_motion_s']-hw['radiator_clearance_s']),0,1)
    warm=np.array(v['warm_K'])
    heat=exposure*2*d['warm_radiator_m2']*np.maximum(0,c['radiator_emissivity']*c['radiator_view']*5.670374419e-8*warm**4-c['environment_W_m2'])*np.clip((warm-d['warm_initial_K'])/.5,0,1)/1e6
    heat_total=integ(heat)+(warm[-1]-warm[0])*d['warm_store_kg']*c['buffer_cp_J_kg_K']/3.6e9
    heat_prop=energy['Thrust']*(1-c['eta_thruster'])*c['retained_thruster_loss']+battery_fraction*energy['Battery conversion losses']
    masses=hw['masses_kg']
    delivered=integ(load)
    power_audit=dict(
        delivered_load_MWh=delivered,thrust_load_MWh=integ(thrust),
        collection_load_MWh=integ(load-thrust),
        thrust_share_delivered=integ(thrust)/delivered,
        battery_delivered_MWh=integ(battery_out),
        propulsion_battery_delivered_MWh=integ(battery_out*np.divide(thrust,load,out=np.zeros_like(load),where=load>0)),
        collection_peak_battery_MW=float(max(battery_out*np.divide(load-thrust,load,out=np.zeros_like(load),where=load>0))),
        battery_installed_MWh=d['battery_MWh'],battery_installed_MW=d['battery_MW'],
        battery_endpoint_change_MWh=(v['SOC'][-1]-v['SOC'][0])*d['battery_MWh'],
        solar_fraction_with_proportional_endpoint_credit=(energy['Thrust']+battery_fraction*(energy['Battery conversion losses']+(v['SOC'][-1]-v['SOC'][0])*d['battery_MWh']))/pub['solar_used_MWh'],
        battery_mass_from_energy_kg=d['battery_MWh']*1e6/c['battery_Wh_kg'],
        battery_mass_from_power_kg=d['battery_MW']*1e6/c['battery_W_kg'],
        battery_energy_limited=d['battery_MWh']*1e6/c['battery_Wh_kg'] >= d['battery_MW']*1e6/c['battery_W_kg'],
        solar_source_propulsion_MWh=energy['Thrust']+battery_fraction*energy['Battery conversion losses'],
        solar_source_collection_MWh=pub['solar_used_MWh']-(energy['Thrust']+battery_fraction*energy['Battery conversion losses']),
        combined_array_battery_propulsion_fraction=(masses['solar']*solar_fraction+masses['battery']*battery_fraction)/(masses['solar']+masses['battery']))
    return dict(source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        publication_sha256=hashlib.sha256(PUBLICATION.read_bytes()).hexdigest(),power_audit=power_audit,
        history_source=str(path.relative_to(ROOT)),history_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        propulsion_fraction=dict(solar=solar_fraction,battery=battery_fraction,bus=bus_fraction,
                                  warm_store=heat_prop/heat_total,warm_radiator=heat_prop/heat_total),
        warm_heat_MWh=heat_total,propulsion_warm_heat_MWh=heat_prop,
        convention='Solar by source energy; battery by delivered energy; bus by installed thrust power; '
                   'shared heat hardware by integrated heat. Full hull retained by collector.')


def allocate(basis):
    if basis['source_sha256']!=hashlib.sha256(SOURCE.read_bytes()).hexdigest():
        raise ValueError('Allocation basis is stale for selected source')
    if basis['publication_sha256']!=hashlib.sha256(PUBLICATION.read_bytes()).hexdigest():
        raise ValueError('Allocation basis is stale for publication ledger')
    r=json.loads(SOURCE.read_text());pub=json.loads(PUBLICATION.read_text());m=r['hardware']['masses_kg']
    fraction=dict(basis['propulsion_fraction'],thrusters=1.,gas_reserve_system=1.,
                  pressure_vessels=pub['reserve']['shell_and_support_kg']/m['pressure_vessels'])
    rows=[]
    for name,mass in m.items():
        if name=='margin':continue
        f=fraction.get(name,0.)
        if not 0<=f<=1:raise ValueError('Invalid allocation fraction')
        rows.append(dict(component=name,total_kg=mass,propulsion_kg=mass*f,collection_kg=mass*(1-f)))
    prop=sum(z['propulsion_kg'] for z in rows);collection=sum(z['collection_kg'] for z in rows)
    margin=r['inputs']['capabilities']['margin']
    rows.append(dict(component='margin',total_kg=m['margin'],propulsion_kg=margin*prop,collection_kg=margin*collection))
    prop*=1+margin;collection*=1+margin
    if not np.isclose(prop+collection,r['dry_kg'],atol=1e-6,rtol=0):raise ValueError('Mass allocation does not close')
    no_thermal_credit=collection+(m['warm_store']+m['warm_radiator'])*fraction['warm_store']*(1+margin)
    # Retaining formerly consumed gas doubles product-side plant demand. Scale
    # only explicit coast/product machinery as a capital screen, not the dive train.
    product_factor=(pub['gas_ledger']['made_kg']+pub['gas_ledger']['prop_kg'])/pub['gas_ledger']['made_kg']
    plant_names=['coast_compressors','refrigerator','external_exchangers','separator','liquid_tanks']
    extra_plant=sum(m[k] for k in plant_names)*(product_factor-1)*(1+margin)
    return dict(source_dry_kg=r['dry_kg'],power_audit=basis['power_audit'],allocation=rows,propulsion_kg=prop,collection_kg=collection,
                propulsion_fraction=prop/r['dry_kg'],collection_fraction=collection/r['dry_kg'],
                collector_retaining_all_shared_heat_kg=no_thermal_credit,
                product_processing_factor=product_factor,extra_product_machinery_screen_kg=extra_plant,
                collection_plus_extra_product_machinery_kg=collection+extra_plant,
                all_heat_plus_extra_product_machinery_kg=no_thermal_credit+extra_plant,
                selected_speculative_collector_kg=1e6,
                qualification='Attribution plus a linear coast/product capital screen. Extra collection-side '
                  'power, thermal peaks, structure and 5-pass storage require resizing. No new payoff.')


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--refresh-history',action='store_true');args=ap.parse_args()
    path=HERE/'allocation_basis.json'
    if args.refresh_history:path.write_text(json.dumps(extract_basis(),indent=2)+'\n')
    result=allocate(json.loads(path.read_text()))
    (HERE/'mass_split.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='allocation'})
