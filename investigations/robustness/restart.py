"""Independent event-history restart check with unchanged physical state."""
import json,signal,time,hashlib
from pathlib import Path
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import read_result,write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from .run import compact

def main():
    root=Path('results/transient/robustness');out=root/'numerical_restart'
    if (out/'summary.json').exists():raise FileExistsError('Preserve the completed restart check')
    out.mkdir(exist_ok=True)
    nominal=read_result(root/'nominal/cycle.json.gz');cfg=nominal['inputs'];cfg['design']['integration_segment_s']=60.
    request=dict(config=cfg,model_sha256=model_hash(),source_sha256=hashlib.sha256((root/'nominal/cycle.json.gz').read_bytes()).hexdigest())
    (out/'input.json').write_text(json.dumps(request,indent=2)+'\n');start=time.monotonic()
    def deadline(*_):raise TimeoutError('300-second restart-check budget; unresolved numerical trial')
    signal.signal(signal.SIGALRM,deadline);signal.alarm(300)
    report=dict(model_sha256=model_hash(),integration_segment_s=60.)
    try:
        r=simulate(cfg,samples=501);write_trajectory(out/'cycle.json',r);compact(r,out)
        delta=r['diagnostic_payoff_days']-nominal['diagnostic_payoff_days']
        report.update(feasible=r['feasible'],payoff_change_days=delta,
          product_change_kg=r['net_liquid_kg']-nominal['net_liquid_kg'],
          audits=r['audits'],closure=r['closure'],margins=r['margins'],
          numerical_check_passed=bool(r['feasible'] and abs(delta)<.001))
    except Exception as exc:report['error']=repr(exc)
    finally:signal.alarm(0)
    report['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)
    if 'error' in report:raise SystemExit(1)

if __name__=='__main__':main()
