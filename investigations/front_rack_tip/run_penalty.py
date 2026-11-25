"""Reproduce thermal-policy sensitivity without modifying production or payoff."""
import json
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.front_rack_tip.penalty import Policy,score

def main():
    folder=Path(__file__).parent
    summary=json.loads((folder/'axial_summary.json').read_text())
    physical=read_result(summary['source'])['operating_payoff_days']
    rows=[]
    for limit in (1000.,1200.,1400.):
        for width in (100.,200.):
            for weight in (.1,1.,10.):
                policy=Policy(limit-width,limit,weight)
                for factor,case in summary['cases'].items():
                    rows.append(dict(deposition_factor=float(factor),edge_K=case['maximum_edge_K'],
                        **score(physical,case['maximum_edge_K'],policy)))
    report=dict(source=summary['source'],interpretation='Policy sensitivity at fixed physical design; not a new optimum or measured operating cost',rows=rows)
    (folder/'penalty_sensitivity.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(score(physical,summary['cases']['0.1']['maximum_edge_K']),indent=2))
if __name__=='__main__':main()
