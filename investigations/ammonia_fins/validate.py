"""Independent tighter-time/ten-cell replay of the release-selected coordinates."""
import argparse,json
from .run import HERE,evaluate
from atmo_scoops.transient.ammonia_fins import FinLoop


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--label',default='release');args=parser.parse_args()
    label=args.label
    status=json.loads((HERE/(label+'_termination.json')).read_text())
    if not status['success']:raise ValueError('Release optimizer has not converged')
    source=json.loads((HERE/(label+'_selected.json')).read_text())
    if not source['feasible']:raise ValueError('Selected nominal cycle is infeasible')
    replay=evaluate(source['x'],label+'_tight10',spec=FinLoop(**source['loop']),allocation=source['allocation'],nodes=10,tight=True)
    if not replay['feasible']:raise ValueError('Tighter release replay rejected')
    delta=replay['operating_payoff_days']-source['operating_payoff_days']
    report=dict(accepted=bool(abs(delta)<.02),nominal_days=source['operating_payoff_days'],tight_days=replay['operating_payoff_days'],difference_days=delta,
      nominal_seconds=source['seconds'],tight_seconds=replay['seconds'],nominal_cells=source['nodes'],tight_cells=10,
      admission_fraction=replay['capture_fraction'],model_sha256=replay['model_sha256'],
      largest_fin_cell_drift_K=max(abs(v) for z in replay['cooling_assessment']['drift'] for v in z['solid_cell_K']),
      largest_coolant_drift_K=max(abs(z[k]) for z in replay['cooling_assessment']['drift'] for k in ('local_K','remote_K')),
      physical_feasible=replay['feasible'],margins=replay['margins'],audits=replay['audits'])
    report['search_bound_hits']=[status['variables'][i] for i,(x,b) in enumerate(zip(source['x'][1:],status['bounds'])) if min(abs(x-b[0]),abs(x-b[1]))<1e-5]
    report['optimizer_iterations']=status.get('iterations',[])
    report['search_cycle_evaluations_including_cached']=status['cycles']
    (HERE/(label+'_validation.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
    if not report['accepted']:raise ValueError('Payoff resolution change exceeds 0.02 day review threshold')

if __name__=='__main__':main()
