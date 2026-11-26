"""One forward coupled comparison for a finite real-fluid warm inventory."""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.warm_store import model
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.robustness.run import compact

BASIS=Path('investigations/propulsion_calibration/coupled_basis.json')


def prepare(water_fraction=.5,reserve_delta=0.,temperature_delta=0.):
    source=json.loads(BASIS.read_text());cfg=copy.deepcopy(source['inputs']);d,c=cfg['design'],cfg['capabilities']
    c['warm_store_model']='water_accumulator';d['warm_store_kg']*=water_fraction
    d.update(warm_initial_Pa=1e6,warm_gas_fraction=.2,warm_rated_Pa=3e6,warm_modules=64,
             state_coordinates='fixed_air',max_rhs_evaluations=250000)
    hw=compile_hardware(*read_config(cfg));ratio=source['hardware']['geometry'][4]['gas_m3']/hw['geometry'][4]['gas_m3']
    d['gas_reserve_kg']=d['gas_reserve_kg']*ratio+reserve_delta;d['gas_initial_K']+=temperature_delta;d['receiver_fill_Pa']*=ratio
    return source,cfg,dict(water_inventory_fraction_of_previous_generic_store=water_fraction,receiver_volume_ratio=ratio,
        initial_reserve_correction_kg=reserve_delta,initial_reserve_temperature_correction_K=temperature_delta,
        scope='Same orbit, collection hardware, propulsion capability and power hardware. Replace only warm inventory/containment/package; reserve preload and fill target scale by inverse receiver volume.')


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--water-fraction',type=float,default=.5)
    p.add_argument('--reserve-delta-kg',type=float,default=0.);p.add_argument('--temperature-delta-K',type=float,default=0.)
    p.add_argument('--rtol',type=float,default=1e-8);a=p.parse_args();out=a.output
    if (out/'summary.json').exists():raise FileExistsError('Preserve evaluated evidence')
    source,cfg,worksheet=prepare(a.water_fraction,a.reserve_delta_kg,a.temperature_delta_K);cfg['design']['rtol']=a.rtol
    out.mkdir(parents=True,exist_ok=True)
    (out/'input.json').write_text(json.dumps(dict(config=cfg,worksheet=worksheet,source=str(BASIS),source_sha256=hashlib.sha256(BASIS.read_bytes()).hexdigest(),model_sha256=model_hash()),indent=2)+'\n')
    def limit(*_):raise TimeoutError('300-second forward-cycle cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300);start=time.monotonic();rpt=dict(qualified=False)
    try:
        r=simulate(cfg,samples=501);write_trajectory(out/'cycle.json',r);compact(r,out)
        hw=r['hardware'];w=model(*read_config(cfg));h=r['history'];T=np.asarray(h['warm_K']);P=np.asarray(h['warm_store_Pa'])
        np.savez_compressed(out/'warm.npz',time_s=r['time_s'],temperature_K=T,pressure_Pa=P)
        incoming=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        rpt.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','dry_kg','net_liquid_kg','closure','margins','audits')})
        rpt.update(failed={k:v for k,v in r['margins'].items() if v< -1e-6},
            capture_fraction=1-r['closure']['missed_capture_kg']/(incoming+r['closure']['missed_capture_kg']),
            peak_warm_K=max(T),peak_warm_Pa=max(P),warm_initial=w.exact(T[0]),warm_peak=w.exact(max(T)),warm_final=w.exact(T[-1]),
            warm_hardware=hw['warm_store'],masses_kg=hw['masses_kg'],packages_m3=hw['packages_m3'],
            source_payoff_days=source['operating_payoff_days'])
    except Exception as exc:rpt['error']=repr(exc)
    finally:signal.alarm(0)
    rpt['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(rpt,indent=2)+'\n')
    print(json.dumps(rpt,indent=2),flush=True)
    if 'error' in rpt:raise SystemExit(1)

if __name__=='__main__':main()
