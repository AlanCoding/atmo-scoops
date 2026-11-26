"""Bounded pressure-coupled replay with the existing HEOS interpolation option."""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.robustness.run import compact

SOURCE=Path('results/transient/slit_tail/bounded/fixed_air_pressure_1e-08/input.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('--rtol',type=float,default=1e-8)
    p.add_argument('--front-scale',type=float,default=1.)
    p.add_argument('--output-root',type=Path,default=Path('results/transient/slit_table'))
    a=p.parse_args()
    if not 1<=a.front_scale<=1.5:raise ValueError('Front-bank sizing screen limited to 1–1.5 times baseline')
    out=a.output_root/(f'{a.rtol:g}' if a.front_scale==1 else f'front_{a.front_scale:g}_{a.rtol:g}')
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    out.mkdir(parents=True,exist_ok=True)
    original=json.loads(SOURCE.read_text())['config'];cfg=copy.deepcopy(original)
    cfg['design'].update(rtol=a.rtol,compression_model='HEOS_table')
    old_hw=compile_hardware(*read_config(original))
    cfg['design']['suction_m3_s'][0]*=a.front_scale
    cfg['design']['motor_MW'][0]*=a.front_scale
    new_hw=compile_hardware(*read_config(cfg));volume_ratio=old_hw['geometry'][4]['gas_m3']/new_hw['geometry'][4]['gas_m3']
    cfg['design']['gas_reserve_kg']*=volume_ratio
    cfg['design']['receiver_fill_Pa']*=volume_ratio
    req=dict(config=cfg,model_sha256=model_hash(),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
             table_sha256=hashlib.sha256(Path('results/properties/air_heos.npz').read_bytes()).hexdigest(),
             front_scale=a.front_scale,receiver_volume_ratio=volume_ratio)
    (out/'input.json').write_text(json.dumps(req,indent=2)+'\n')
    summary=dict(model_sha256=req['model_sha256'],rtol=a.rtol,qualified=False,front_scale=a.front_scale)
    start=time.monotonic()
    def stop(*_):raise TimeoutError('300-second budget; no incomplete trajectory accepted')
    signal.signal(signal.SIGALRM,stop);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501);write_trajectory(out/'cycle.json',r);compact(r,out)
        h=r['history'];t=np.asarray(r['time_s']);flow=np.column_stack([h['pump_kg_s'],h['coast_kg_s']])
        kn=np.array(h['rack_Kn']);ma=np.array(h['rack_pore_Mach']);re=np.array(h['rack_Re']);P=np.array(h['pressure_Pa']);loss=np.array(h['rack_drop_Pa'])
        screens=[]
        for i in range(5):
            j=np.argmax(flow[:,i]);weight=np.trapezoid(flow[:,i],t);invalid=(kn[:,i]>=.01)|(ma[:,i]>=.3)|(re[:,i]>=1000)
            screens.append(dict(stage=i+1,peak_flow_kg_s=float(flow[j,i]),peak_time_s=float(t[j]),pressure_Pa=float(P[j,i]),
                peak_drop_fraction=float(loss[j,i]/P[j,i]),peak_Re=float(re[j,i]),peak_Kn=float(kn[j,i]),peak_Mach=float(ma[j,i]),
                mass_processed_kg=float(weight),outside_continuum_screen_mass_fraction=float(np.trapezoid(flow[:,i]*invalid,t)/max(weight,1e-30))))
        inc=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'));old=compile_hardware(*read_config(original))
        summary.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits','dry_kg','loss_power_audit')})
        summary.update(capture_fraction=1-r['closure']['missed_capture_kg']/(inc+r['closure']['missed_capture_kg']),
            hardware_unchanged=all(r['hardware'][k]==old[k] for k in ('masses_kg','packages_m3')),
            stage_screens=screens,shaft_MJ=r['ledger']['shaft_MJ'][-1],plant_MJ=r['ledger']['plant_MJ'][-1],
            masses_kg=r['hardware']['masses_kg'],bank_rows=[b['rows'] for b in r['hardware']['banks']],
            failed={k:v for k,v in r['margins'].items() if v< -1e-6},
            scope='Bounded HEOS interpolation; optional explicit first-bank displacement/motor scaling. No relaxed hydraulic/capture constraints.')
    except Exception as exc:summary['error']=repr(exc)
    finally:signal.alarm(0)
    summary['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('margins','closure','stage_screens','loss_power_audit')},indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)


if __name__=='__main__':main()
