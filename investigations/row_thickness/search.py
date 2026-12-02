"""Conditional bulk-temperature-only constrained comparison at fixed diameter."""
import json,time,signal
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from atmo_scoops.transient.plate_optimize import constraint_vector
from investigations.starship_length.run import build
from investigations.pressure_coordinates.column import incident_batch
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent/'bulk_search'
SOURCE=Path('investigations/starship_length')


def values(r):
    r=dict(r,feasible=r.get('cycle_feasible',r['feasible']))
    names,c=constraint_vector(r)
    c[names.index('liquid_kg')]+=1e-6/100
    c[names.index('full_capture')]/=.001
    e=r['closure']['receiver_fill_Pa']/50
    c[names.index('receiver_fill_Pa')]=1-e
    eq=[r['closure']['receiver_fill_Pa']/100,sum(r['closure']['gas_reserve_species_kg']),r['closure']['gas_reserve_MJ']]
    return np.r_[r['diagnostic_payoff_days'],eq,c,1+e]


def evaluate(x,name,tight=False):
    HERE.mkdir(exist_ok=True);p=HERE/(name+'.json');cfg,h=build(x)
    local=Path('.local-artifacts/row_thickness')
    if tight:cfg['design'].update(rtol=1e-9,max_step_s=2.5)
    if p.exists():
        r=json.loads(p.read_text())
        if r['inputs']!=cfg or r['model_sha256']!=equation_hash():raise ValueError('Stale cycle evidence')
        # A fresh checkout has compact evidence but deliberately no trajectory.
        # The tighter-replay command must reconstruct it for the row audit.
        if not tight or (local/(name+'.json.gz')).exists():return r
    start=time.monotonic()
    def timeout(*_):raise TimeoutError('300 second forward-cycle budget')
    signal.signal(signal.SIGALRM,timeout);signal.alarm(300)
    try:
        r=simulate(cfg,samples=1601 if tight else 401)
        out={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','closure','margins','audits')}
        out.update(x=list(x),inputs=cfg,model_sha256=equation_hash(),seconds=time.monotonic()-start,
                   capture_fraction=1-r['closure']['missed_capture_kg']/incident_batch(cfg),
                   peak_rack_K=np.max(r['history']['rack_K'],axis=0).tolist(),
                   equipment_utilization=h['stage_packing']['aft_utilization'],receiver_m3=h['geometry'][-1]['gas_m3'])
        local.mkdir(parents=True,exist_ok=True)
        write_trajectory(local/(name+'.json'),r)
        p.write_text(json.dumps(out,indent=2)+'\n')
        print(json.dumps(dict(name=name,x=list(x),feasible=r['feasible'],payoff=r['diagnostic_payoff_days'],
                              eq=values(out)[1:4].tolist(),failed={k:v for k,v in r['margins'].items() if v < -1e-6},
                              peak_rack_K=out['peak_rack_K'],seconds=out['seconds'])),flush=True)
        return out
    finally:signal.alarm(0)


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--x',required=True);p.add_argument('--name',required=True);p.add_argument('--tight',action='store_true');a=p.parse_args()
    evaluate(json.loads(a.x),a.name,a.tight)


if __name__=='__main__':main()
