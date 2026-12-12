"""Replay a compact coupled-comparison request without an optimizer cache."""
import argparse,json,time
from pathlib import Path
from atmo_scoops.transient.ammonia_fins import AmmoniaFins,FinLoop
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.ammonia_fins.layout import check
HERE=Path(__file__).resolve().parent
LOCAL=Path('.local-artifacts/storage_v1_0_3/coupled')

def main():
 p=argparse.ArgumentParser();p.add_argument('--case',choices=['control','candidate'],required=True);a=p.parse_args()
 request=json.loads((HERE/'coupled_comparison.json').read_text())[a.case+'_request']
 cooling=AmmoniaFins(FinLoop(**request['loop']),nodes=request['nodes'])
 start=time.monotonic();r=simulate(request['inputs'],samples=401,cooling=cooling,initial_cooling_state=request['initial_cooling_state_MJ'])
 packing=check(r['inputs'],r['hardware'])
 out=LOCAL/('reproduce_'+a.case);out.mkdir(parents=True,exist_ok=True);write_trajectory(out/'cycle.json',r)
 print(json.dumps(dict(feasible=r['feasible'],days=r['operating_payoff_days'],seconds=time.monotonic()-start,packing=packing,closure=r['closure'],audits=r['audits']),indent=2))
if __name__=='__main__':main()
