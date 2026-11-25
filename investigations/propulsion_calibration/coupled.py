"""Bounded coupled sensitivity to propulsion efficiency, with explicit resizing.

Efficiency is an assumed total capability, not a calibrated air-thruster map.
One forward cycle follows a worksheet sizing from the source duty partition;
closure errors are reported rather than repaired inside the simulation.
"""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
from atmo_scoops.transient.io import write_trajectory
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.robustness.run import compact
from investigations.coupled_sizing.evaluate import model_hash

SOURCE=Path('investigations/propulsion_calibration/coupled_basis.json')


def prepare(eta,*,warm_capacity_multiplier=1.):
    if not 0<eta<=1:raise ValueError('Efficiency must lie in (0,1]')
    source=json.loads(SOURCE.read_text());cfg=copy.deepcopy(source['inputs']);d,c=cfg['design'],cfg['capabilities']
    q=source['load_shares'];mult=c['eta_thruster']/eta
    heat=q['thrust_electric_MJ']*mult*(1-eta)*c['retained_thruster_loss']
    thermal=(q['warm_total_MJ']+heat-q['thrust_heat_MJ']+(mult-1)*q['propulsion_battery_loss_MJ'])/q['warm_total_MJ']
    ratios={k:1+(mult-1)*q[k+'_fraction'] for k in ('battery','solar','bus')}
    for k in ('battery_MWh','battery_MW'):d[k]*=ratios['battery']
    d['solar_area_m2']*=ratios['solar'];d['bus_MW']*=ratios['bus']
    for k in ('warm_store_kg','warm_radiator_m2'):d[k]*=thermal
    if warm_capacity_multiplier<1:raise ValueError('Capacity correction may not remove source-sized thermal mass')
    d['warm_store_kg']*=warm_capacity_multiplier
    c['eta_thruster']=eta
    hw=compile_hardware(*read_config(cfg));volume_ratio=source['hardware']['geometry'][4]['gas_m3']/hw['geometry'][4]['gas_m3']
    d['gas_reserve_kg']*=volume_ratio;d['receiver_fill_Pa']*=volume_ratio
    d.update(state_coordinates='fixed_air',max_rhs_evaluations=250000)
    return source,cfg,dict(power_multiplier=mult,worksheet_ratios=ratios,thermal_mass_multiplier=thermal,
        receiver_volume_ratio=volume_ratio,source_load_shares=q,warm_capacity_multiplier=warm_capacity_multiplier,
        scope='Fixed orbit, Isp, burn, collection machinery and racks. Power/thermal hardware resized from source attributed loads; reserve preload and fill target scale by inverse receiver volume. No changed per-pass propellant demand is assumed.')


def main():
    p=argparse.ArgumentParser();p.add_argument('--eta',type=float,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--reserve-delta-kg',type=float,default=0.);p.add_argument('--temperature-delta-K',type=float,default=0.);p.add_argument('--rtol',type=float,default=1e-8)
    p.add_argument('--warm-capacity-multiplier',type=float,default=1.);p.add_argument('--perigee-delta-km',type=float,default=0.)
    a=p.parse_args();out=a.output
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    source,cfg,worksheet=prepare(a.eta,warm_capacity_multiplier=a.warm_capacity_multiplier);cfg['design']['gas_reserve_kg']+=a.reserve_delta_kg;cfg['design']['gas_initial_K']+=a.temperature_delta_K;cfg['design']['rtol']=a.rtol;cfg['design']['perigee_km']+=a.perigee_delta_km
    out.mkdir(parents=True,exist_ok=True)
    request=dict(config=cfg,worksheet=worksheet,source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),model_sha256=model_hash())
    (out/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def limit(*_):raise TimeoutError('300-second forward-cycle budget')
    start=time.monotonic();signal.signal(signal.SIGALRM,limit);signal.alarm(300);result=dict(eta=a.eta,qualified=False)
    try:
        r=simulate(cfg,samples=501);compact(r,out);write_trajectory(out/'cycle.json',r)
        incoming=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        result.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','dry_kg','net_liquid_kg','closure','margins','audits')})
        result.update(capture_fraction=1-r['closure']['missed_capture_kg']/(incoming+r['closure']['missed_capture_kg']),
            failed={k:v for k,v in r['margins'].items() if v< -1e-6},
            propellant_kg=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar')),
            masses_kg=r['hardware']['masses_kg'],packages_m3=r['hardware']['packages_m3'],
            peak_thrust_MW=max(r['history']['thrust_MW']),peak_warm_K=max(r['history']['warm_K']),
            source_propellant_kg=source['source_propellant_kg'])
    except Exception as exc:result['error']=repr(exc)
    finally:signal.alarm(0)
    result['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    if 'error' in result:raise SystemExit(1)

if __name__=='__main__':main()
