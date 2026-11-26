"""One forward capacity-limited coast comparison, installed hardware fixed.

The work-table hook is confined to this offline runner and restored on exit.
No production default, hardware coefficient, controller or closure tolerance
is edited. An equation-feasible trajectory is not hardware qualification.
"""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.robustness.run import compact
from .duty_map import DutyMap

BASIS=Path('investigations/propulsion_calibration/coupled_basis.json')
HERE=Path('investigations/cryogenic_process')


def summarize(r,table):
    h=r['history'];t=np.array(r['time_s']);m=np.array(h['liquefaction_kg_s']);d=r['inputs']['design'];c=r['inputs']['capabilities']
    th=properties();ref=np.zeros(len(t));boost=ref.copy();feed=np.full(len(t),np.nan)
    for j in np.flatnonzero(m>1e-12):
        pin=h['coast_suction_Pa'][j];temp=h['gas_K'][j][4];ratio=max(1.,1e5/pin)**(1/3)
        for _ in range(3):
            w=th.compression(temp,pin,pin*ratio,Y,c['eta_compressor'])
            temp=min(temp+w/max(th.at(temp,Y)[1],1),h['warm_K'][j]+20);pin*=ratio
        feed[j]=temp
        if table is None:
            ref[j]=m[j]*th.liquid_duty(temp,Y,h['warm_K'][j],c['carnot_fraction'])[0]/1e6
        else:
            q=table.evaluate(temp,h['warm_K'][j]+20)
            ref[j]=m[j]*q['refrigerator_J_kg']/1e6;boost[j]=m[j]*q['booster_J_kg']/1e6
    receiver=np.array(r['gas_species_kg'])[:,4].sum(axis=1)
    choose=np.unique(np.r_[np.linspace(0,len(t)-1,801,dtype=int),np.argmax(m),np.argmax(h['warm_K']),np.argmax(receiver)])
    curves=dict(time_s=t[choose],receiver_kg=receiver[choose],receiver_Pa=np.array(h['pressure_Pa'])[choose,4],
        receiver_K=np.array(h['gas_K'])[choose,4],warm_K=np.array(h['warm_K'])[choose],
        liquid_kg_s=m[choose],refrigerator_MW=ref[choose],product_booster_MW=boost[choose],
        cumulative_product_kg=np.array(r['liquid_species_kg'])[choose].sum(axis=1),
        cumulative_plant_MJ=np.array(r['ledger']['plant_MJ'])[choose],
        rack5_K=np.array(h['rack_K'])[choose,4],rack5_exposure=np.array(h['rack_exposure'])[choose,4])
    times=[650.,1200.,1800.,2400.,3000.,3600.,4200.]
    stations=[dict(time_s=T,pressure_Pa=float(np.interp(T,t,np.array(h['pressure_Pa'])[:,4])),
        receiver_kg=float(np.interp(T,t,receiver)),liquid_kg_s=float(np.interp(T,t,m)),
        cumulative_liquid_kg=float(np.interp(T,t,np.array(r['liquid_species_kg']).sum(axis=1)))) for T in times]
    inc=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
    summary={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','closure','margins','audits')}
    summary.update(equation_only_diagnostic_days=r['diagnostic_payoff_days'],operating_payoff_days=None,
        qualified=False,scope='Installed hardware unchanged; constrained electrical work of declared product circuits. Their physical packaging, separation and UA are not qualified. No new payoff.',
        capture_fraction=1-r['closure']['missed_capture_kg']/(inc+r['closure']['missed_capture_kg']),
        plant_MJ=r['ledger']['plant_MJ'][-1],refrigerator_MJ=float(np.trapezoid(ref,t)),product_booster_MJ=float(np.trapezoid(boost,t)),
        max_processing_MW=float(max(ref+boost)),max_warm_K=max(h['warm_K']),
        liquid_species_kg=[r['ledger']['made_'+s][-1] for s in ('N2','O2','Ar')],
        lost_species_kg=[r['ledger']['lost_'+s][-1] for s in ('N2','O2','Ar')],
        receiver_release=next(e for e in r['events'] if e['chamber']==4),
        failed={k:v for k,v in r['margins'].items() if v< -1e-6},stations=stations,
        duty_table_calls=table.calls if table else 0,
        duty_feed_range_K=table.feed_range if table else None,duty_warm_range_K=table.warm_range if table else None,
        hardware_masses_kg=r['hardware']['masses_kg'],hardware_packages_m3=r['hardware']['packages_m3'])
    return summary,curves


def main():
    p=argparse.ArgumentParser();p.add_argument('--pressure-bar',type=int,choices=(0,1,5),required=True)
    p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if (a.output/'summary.json').exists():raise FileExistsError('Preserve completed evaluations')
    source=json.loads(BASIS.read_text());cfg=copy.deepcopy(source['inputs'])
    cfg['design'].update(rtol=a.rtol,integrator='BDF_adaptive',compression_model='HEOS_table',state_coordinates='fixed_air',max_rhs_evaluations=250000)
    hw=compile_hardware(*read_config(cfg))
    if any(hw[k]!=source['hardware'][k] for k in ('masses_kg','packages_m3')):
        raise ValueError('Unexpected hardware change: this is an unchanged-hardware comparison')
    table_path=HERE/f'duty_{a.pressure_bar}bar.npz';table=DutyMap(np.load(table_path)) if a.pressure_bar else None
    sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
    req=dict(config=cfg,pressure_bar=a.pressure_bar,source=str(BASIS),source_sha256=sha(BASIS),
        primary_model_sha256=model_hash(),primary_source_archive='investigations/thermal_recovery/water_primary_source.zip',
        code_sha256={str(f):sha(f) for f in (Path(__file__),HERE/'duty_map.py')},
        table=str(table_path) if table else None,table_sha256=sha(table_path) if table else None,
        processing_power_boundary='Existing refrigerator electrical rating now caps refrigeration plus product booster together. Coast compressor and separator still separate. No reserve booster.')
    a.output.mkdir(parents=True,exist_ok=True);(a.output/'input.json').write_text(json.dumps(req,indent=2)+'\n')
    th=properties();original=th.liquid_duty
    if table:th.liquid_duty=table.liquid_duty
    def limit(*_):raise TimeoutError('300-second forward-cycle cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300);started=time.monotonic();report=dict(qualified=False)
    try:
        r=simulate(cfg,samples=501);write_trajectory(a.output/'cycle.json',r);compact(r,a.output)
        report,curves=summarize(r,table);np.savez_compressed(a.output/'processing.npz',**curves)
        report['curves_sha256']=sha(a.output/'processing.npz')
    except Exception as exc:report['error']=repr(exc)
    finally:
        signal.alarm(0)
        # Remove the instance override instead of retaining a bound method.
        if table:del th.liquid_duty
    report['seconds']=time.monotonic()-started
    (a.output/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('closure','margins','hardware_masses_kg','hardware_packages_m3')},indent=2),flush=True)
    if 'error' in report:raise SystemExit(1)

if __name__=='__main__':main()
