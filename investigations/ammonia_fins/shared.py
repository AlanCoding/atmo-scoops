"""Replay one assembly with separated thermal zones; no new optimum claimed."""
import argparse,json
from dataclasses import replace
from pathlib import Path
from atmo_scoops.transient.ammonia_fins import FinLoop
from .run import HERE,build,evaluate
from .layout import check


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--tight',action='store_true');args=parser.parse_args()
    old=json.loads((HERE/'restore_balanced_selected.json').read_text())
    spec=replace(FinLoop(**old['loop']),shared_radiator=True,radiator_clearance_m=250.)
    cfg,h,c=build(old['x'],spec,allocation=old['allocation'],nodes=10 if args.tight else 6)
    layout=check(cfg,h)
    (HERE/'shared_layout.json').write_text(json.dumps(layout,indent=2)+'\n')
    r=evaluate(old['x'],'shared_tight10' if args.tight else 'shared_nominal',spec=spec,
               allocation=old['allocation'],nodes=10 if args.tight else 6,tight=args.tight)
    if not r['feasible']:raise RuntimeError('Shared replay failed physical acceptance; do not report payoff as feasible')
    baseline=json.loads((HERE/'cycles/restore_balanced_tight10.json').read_text()) if args.tight else old
    report=dict(source='cycles/shared_tight10.json' if args.tight else 'cycles/shared_nominal.json',
        comparison='Fixed-design replay, same independent coordinates; not reoptimized',
        architecture='One radiator assembly, thermally isolated zones with separate existing fluid states',
        feasible=r['feasible'],payoff_days=r['operating_payoff_days'],baseline_days=baseline['operating_payoff_days'],
        dry_kg=r['dry_kg'],net_liquid_kg=r['net_liquid_kg'],capture_fraction=r['capture_fraction'],
        radiator=h['shared_radiator'],folded_radiator_m3=.02*h['shared_radiator']['physical_m2'],
        loop_inventory_kg=sum(z['inventory_kg'] for z in c.shapes),layout=layout,
        thermal_recovery=r['cooling_assessment']['drift'],seconds=r['seconds'],model_sha256=r['model_sha256'])
    (HERE/('shared_report_tight.json' if args.tight else 'shared_report.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
