"""One unchanged-input cycle after the blade-count correction; bounded runtime."""
import argparse,json,hashlib,signal,time
from pathlib import Path
from atmo_scoops.transient.io import read_result,write_trajectory
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.coupled_sizing.evaluate import model_hash
from .blade_audit import SOURCE

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('results/transient/blade_count/unchanged'));p.add_argument('--pump-lead',type=float);p.add_argument('--config',type=Path);p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--max-step',type=float,default=5.);a=p.parse_args()
    old=read_result(SOURCE);cfg=json.loads(a.config.read_text()) if a.config else old['inputs'];a.output.mkdir(parents=True,exist_ok=True)
    cfg['design'].update(rtol=a.rtol,max_step_s=a.max_step)
    if a.pump_lead is not None:cfg['design']['pump_lead_s']=a.pump_lead
    hw=compile_hardware(*read_config(cfg));start=time.monotonic()
    report=dict(source=SOURCE,source_sha256=hashlib.sha256(Path(SOURCE).read_bytes()).hexdigest(),model_sha256=model_hash(),
        old_dry_kg=old['dry_kg'],new_compiled_dry_kg=hw['dry_kg'],new_masses_kg=hw['masses_kg'],
        old_receiver_m3=old['hardware']['geometry'][4]['gas_m3'],new_receiver_m3=hw['geometry'][4]['gas_m3'],
        minimum_spin_s=[b['spin_energy_J']/(.95*b['design_electric_W']) for b in hw['banks']],
        pump_lead_s=cfg['design'].get('pump_lead_s',500.),
        input_config=None if a.config is None else str(a.config),
        interpretation='New blade accounting; only the explicitly recorded startup lead may change. No automatic hardware resizing, new design acceptance, or free initial rotor energy.')
    (a.output/'config.json').write_text(json.dumps(cfg,indent=2)+'\n')
    def deadline(*_):raise TimeoutError('300-second forward evaluation budget; not physical rejection')
    signal.signal(signal.SIGALRM,deadline);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501);write_trajectory(a.output/'cycle.json',r)
        report.update({k:r[k] for k in ('feasible','closure','margins','audits','diagnostic_payoff_days','operating_payoff_days','net_liquid_kg')})
        report['failed_margins']={k:v for k,v in r['margins'].items() if v<0}
    except Exception as e:report['error']=repr(e)
    finally:signal.alarm(0)
    report['seconds']=time.monotonic()-start
    (a.output/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)
    if 'error' in report:raise SystemExit(1)

if __name__=='__main__':main()
