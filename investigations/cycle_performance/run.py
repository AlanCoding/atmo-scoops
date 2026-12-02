"""One-cycle timing/profile and exact trajectory comparison; outputs stay local."""
import argparse,cProfile,json,time,pstats,gzip,hashlib
from pathlib import Path
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.length_sizing.provenance import equation_hash

ROOT=Path('.local-artifacts/performance_audit')
SOURCE=Path('investigations/turbulent_skin/comparison_selected.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--profile',action='store_true');p.add_argument('--compare');a=p.parse_args()
    ROOT.mkdir(parents=True,exist_ok=True);cfg=json.loads(SOURCE.read_text())['inputs'];sha=equation_hash();prof=cProfile.Profile()
    start=time.monotonic()
    if a.profile:prof.enable()
    r=simulate(cfg,samples=401)
    if a.profile:prof.disable()
    elapsed=time.monotonic()-start
    if equation_hash()!=sha:raise ValueError('Model changed during run')
    write_trajectory(ROOT/(a.name+'.json'),r)
    summary=dict(model_sha256=sha,source=str(SOURCE),seconds=elapsed,profiled=a.profile,
      feasible=r['feasible'],days=r['operating_payoff_days'],history_points=len(r['time_s']),
      input_sha256=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest())
    if a.profile:
        prof.dump_stats(ROOT/(a.name+'.prof'))
        with (ROOT/(a.name+'.txt')).open('w') as f:pstats.Stats(prof,stream=f).strip_dirs().sort_stats('cumtime').print_stats(50)
    if a.compare:
        old=json.loads(gzip.decompress((ROOT/(a.compare+'.json.gz')).read_bytes()))
        keys=['time_s','history','physical_state','closure','margins','audits','ledger','net_liquid_kg','dry_kg']
        summary['exact_matches']={k:r[k]==old[k] for k in keys}
        if not all(summary['exact_matches'].values()):raise ValueError('Numerical result changed; inspect before acceptance')
        before=json.loads((ROOT/(a.compare+'.summary.json')).read_text())
        summary['before_seconds']=before['seconds'];summary['speedup']=before['seconds']/elapsed
    if not r['feasible']:raise ValueError('Timing replay not feasible')
    (ROOT/(a.name+'.summary.json')).write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__':main()
