"""One bounded cycle per proposed diameter/length configuration."""
import argparse
import json
from pathlib import Path
import time
from investigations.length_sizing.provenance import equation_hash
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory


def main():
    p=argparse.ArgumentParser();p.add_argument('name');a=p.parse_args()
    here=Path(__file__).resolve().parent
    if (here/(a.name+'.replay.json')).exists():raise FileExistsError('Preserve completed evidence; use a new named input.')
    cfg=json.loads((here/(a.name+'.inputs.json')).read_text())
    cfg['design']['max_rhs_evaluations']=250000
    started=time.monotonic()
    try:
        r=simulate(cfg,samples=301)
        out=Path('.local-artifacts/diameter_length');out.mkdir(exist_ok=True,parents=True)
        write_trajectory(out/(a.name+'.json'),r)
        report={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','margins','closure','audits')}
        report['failed_margins']={k:v for k,v in r['margins'].items() if v<0}
    except Exception as exc:report=dict(error=repr(exc),feasible=False)
    report['seconds']=time.monotonic()-started
    report['inputs']=cfg
    report['model_sha256']=equation_hash()
    (here/(a.name+'.replay.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__':main()
