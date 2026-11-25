"""Bounded one-cycle environmental/numerical tests of installed hardware."""
import argparse,json,hashlib,signal,time,copy
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result,write_trajectory
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.coupled_sizing.evaluate import model_hash

SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz')
CASES={
 'nominal':{},'density_low':{'density_scale':.98},'density_high':{'density_scale':1.02},
 'solar_low':{'solar_scale':.9},'composition':{'inlet_mass_fractions':[.750,.237,.013]},
 'radiative_high':{'absorbed_flux_scale':1.2},'vacuum_half':{},'density_holdout':{'density_scale':1.05},
 'design_holdout':{},'design_holdout_dense':{'density_scale':1.02},
}

def compact(r,out):
    t=np.asarray(r['time_s']);h=r['history']
    indices=np.unique(np.r_[np.linspace(0,len(t)-1,501,dtype=int),np.argmax(h['pressure_Pa'],axis=0),np.argmax(h['rack_K'],axis=0)])
    np.savez_compressed(Path(out)/'curves.npz',time_s=t[indices],
        **{k:np.asarray(h[k])[indices] for k in ('pressure_Pa','gas_K','rack_K','warm_K','SOC','buffer_kg','buffer_Pa','feed_capacity_kg_s','liquefaction_kg_s')})

def main():
    p=argparse.ArgumentParser();p.add_argument('case',choices=CASES);p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--output-root',type=Path,default=Path('results/transient/robustness'));a=p.parse_args()
    source=read_result(SOURCE);cfg=copy.deepcopy(source['inputs']);cfg['design'].update(rtol=a.rtol,max_step_s=5.)
    if a.case=='vacuum_half':cfg['capabilities']['vacuum_regularization_kg']/=2
    design_change=None
    if a.case.startswith('design_holdout'):
        cfg['design']['solar_area_m2']*=1.02
        installed=compile_hardware(*read_config(cfg))
        ratio=source['hardware']['geometry'][4]['gas_m3']/installed['geometry'][4]['gas_m3']
        cfg['design']['gas_reserve_kg']*=ratio
        design_change=dict(solar_area_multiplier=1.02,reserve_preload_volume_ratio=ratio,
            scope='Declared independent hardware point, selected before evaluation. Initial preload adjusted by frozen equalization-volume algebra; no transient tuning.')
    env=CASES[a.case];out=a.output_root/a.case
    if (out/'summary.json').exists():raise FileExistsError('Use a new output root to preserve completed evidence')
    out.mkdir(parents=True,exist_ok=True)
    request=dict(config=cfg,environment=env,design_change=design_change,model_sha256=model_hash(),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    request['key']=hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()
    (out/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    start=time.monotonic();report=dict(case=a.case,key=request['key'],model_sha256=model_hash())
    def limit(*_):raise TimeoutError('300-second test budget; unresolved numerical trial')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501,environment=env);write_trajectory(out/'cycle.json',r)
        hw=r['hardware'];h=r['history'];t=np.asarray(r['time_s']);burn=abs(t)<cfg['design']['burn_s']/2
        incoming=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        required=r['environment']['required_impulse_Ns'];actual=r['ledger']['thrust_Ns'][-1]
        compact(r,out)
        report.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits','environment','dry_kg')})
        report.update(hardware_equal_to_source=hw['masses_kg']==source['hardware']['masses_kg'] and hw['packages_m3']==source['hardware']['packages_m3'],
            hardware_signature=hashlib.sha256(json.dumps([hw['masses_kg'],hw['packages_m3']],sort_keys=True).encode()).hexdigest(),
            design_change=design_change,
            capture_fraction=1-r['closure']['missed_capture_kg']/(incoming+r['closure']['missed_capture_kg']),
            minimum_feed_ratio=float(min(np.asarray(h['feed_capacity_kg_s'])[burn])/(hw['propellant_reference_kg']/cfg['design']['burn_s'])),
            thrust_impulse_error_Ns=actual-required,
            failed={k:v for k,v in r['margins'].items() if v < -1e-6},
            qualified=False,
            interpretation='A one-cycle disturbance is not required to return to identical inventories, but its drift must be controlled before repeated operation. No new payoff from an unclosed trajectory.')
    except Exception as exc:report['error']=repr(exc)
    finally:signal.alarm(0)
    report['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('closure','margins','environment')},indent=2),flush=True)
    if 'error' in report:raise SystemExit(1)

if __name__=='__main__':main()
