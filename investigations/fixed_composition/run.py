import argparse,json,hashlib,time,signal
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import read_result,write_trajectory
from investigations.robustness.run import compact,SOURCE
from investigations.coupled_sizing.evaluate import model_hash

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('power_only','pressure'));p.add_argument('--coordinates',choices=('full','fixed_air'),default='fixed_air');p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--integrator',choices=('BDF','BDF_auto','BDF_adaptive'),default='BDF');p.add_argument('--output-root',type=Path,default=Path('results/transient/fixed_composition'));a=p.parse_args()
    out=a.output_root/f'{a.coordinates}_{a.mode}_{a.rtol:g}'
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence; choose new output root')
    out.mkdir(parents=True,exist_ok=True);src=read_result(SOURCE);cfg=src['inputs'];cfg['design'].update(rack_loss_mode=a.mode,state_coordinates=a.coordinates,rtol=a.rtol,integrator=a.integrator)
    req=dict(config=cfg,model_sha256=model_hash(),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest());req['key']=hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest()
    (out/'input.json').write_text(json.dumps(req,indent=2)+'\n');start=time.monotonic();summary=dict(key=req['key'],model_sha256=req['model_sha256'],mode=a.mode)
    def limit(*_):raise TimeoutError('300-second fixed-hardware comparison budget; unresolved numerical trial')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501);compact(r,out);write_trajectory(out/'cycle.json',r)
        t=np.asarray(r['time_s']);h=r['history'];flow=np.column_stack([h['pump_kg_s'],h['coast_kg_s']]);kn=np.array(h['rack_Kn']);ma=np.array(h['rack_pore_Mach']);re=np.array(h['rack_Re']);P=np.array(h['pressure_Pa']);loss=np.array(h['rack_drop_Pa'])
        stage=[]
        for i in range(5):
            j=np.argmax(flow[:,i]);weight=np.trapezoid(flow[:,i],t);invalid=(kn[:,i]>=.01)|(ma[:,i]>=.3)|(re[:,i]>=1000)
            stage.append(dict(stage=i+1,peak_flow_kg_s=float(flow[j,i]),peak_time_s=float(t[j]),pressure_Pa=float(P[j,i]),
                peak_drop_fraction=float(loss[j,i]/P[j,i]),peak_Re=float(re[j,i]),peak_Kn=float(kn[j,i]),peak_Mach=float(ma[j,i]),
                mass_processed_kg=float(weight),outside_continuum_screen_mass_fraction=float(np.trapezoid(flow[:,i]*invalid,t)/max(weight,1e-30))))
        inc=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        summary.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits','dry_kg','loss_power_audit')})
        summary.update(coordinates=r['coordinates'],jacobian_reports=r.get('jacobian_reports',[]),stage_screens=stage,hardware_equal_to_source=r['hardware']['masses_kg']==src['hardware']['masses_kg'] and r['hardware']['packages_m3']==src['hardware']['packages_m3'],
            capture_fraction=1-r['closure']['missed_capture_kg']/(inc+r['closure']['missed_capture_kg']),
            failed={k:v for k,v in r['margins'].items() if v< -1e-6},shaft_MJ=r['ledger']['shaft_MJ'][-1],plant_MJ=r['ledger']['plant_MJ'][-1],
            nominal_payoff_delta_days=r['diagnostic_payoff_days']-src['diagnostic_payoff_days'],
            scope='Continuum isothermal hydraulic hypothesis. Same provisional equivalent-gap heat transfer and compressor map; no new hardware qualification or optimized payoff.')
    except Exception as exc:summary['error']=repr(exc)
    finally:signal.alarm(0)
    summary['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)
if __name__=='__main__':main()
