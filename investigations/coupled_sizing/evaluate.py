"""One bounded cycle for the grouped sizing family, with explicit provenance."""
import argparse,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result,write_trajectory
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.plate_optimize import constraint_vector
from investigations.coupled_sizing.compiler import SOURCE,candidate

ROOT=Path(__file__).resolve().parents[2]
def model_hash():
    from investigations.length_sizing.provenance import equation_hash
    return equation_hash()

def summarize(r,cfg,sizing,x,key,seconds):
    names,cv=constraint_vector(r);cl=r['closure']
    # Three root conditions; inequalities retain every physical cycle check.
    eq=[cl['receiver_fill_Pa']/100.,sum(cl['gas_reserve_species_kg'])/100.,cl['gas_reserve_MJ']/10.]
    cv=np.array(cv);cv[names.index('liquid_kg')]+=1e-6
    row=dict(x=list(x),key=key,inputs=cfg,sizing=sizing,seconds=seconds,model_sha256=model_hash(),
        days=r['diagnostic_payoff_days'],feasible=r['feasible'],eq=eq,inequality_names=names,ineq=cv.tolist(),
        closure=cl,margins=r['margins'],audits=r['audits'],dry_kg=r['dry_kg'],liquid_kg=r['net_liquid_kg'],
        failed={n:float(v) for n,v in zip(names,cv) if v < -1e-7})
    return row

def evaluate(source,family,x,folder,tight=False):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    start=time.monotonic()
    def deadline(*_):raise TimeoutError('300-second forward budget; not physical infeasibility')
    signal.signal(signal.SIGALRM,deadline);signal.alarm(300)
    cfg=None;key=hashlib.sha256(json.dumps([family,list(x),tight],sort_keys=True).encode()).hexdigest()
    path=folder/f'failed_{key}.json'
    try:
        cfg,sizing=candidate(source,family,x)
        if tight:cfg['design'].update(rtol=1e-9,max_step_s=2.5)
        key=hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
        path=folder/f'eval_{key}.json'
        if path.exists():
            old=json.loads(path.read_text())
            if old.get('model_sha256')!=model_hash():raise ValueError('Cache physical-code provenance mismatch')
            if (folder/f'trajectory_{key}.json.gz').exists():
                return dict(old,x=list(x),sizing=sizing,cache_hit=True,original_seconds=old['seconds'],seconds=time.monotonic()-start)
        r=simulate(cfg,samples=501);row=summarize(r,cfg,sizing,x,key,time.monotonic()-start)
        write_trajectory(folder/f'trajectory_{key}.json',r)
    except Exception as exc:row=dict(x=list(x),key=key,inputs=cfg,error=repr(exc),seconds=time.monotonic()-start)
    finally:signal.alarm(0)
    path.write_text(json.dumps(row,indent=2)+'\n');return row

def main():
    p=argparse.ArgumentParser();p.add_argument('--family',type=Path,required=True);p.add_argument('--x',required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--name',required=True);p.add_argument('--tight',action='store_true');a=p.parse_args()
    family=json.loads(a.family.read_text())
    r=evaluate(read_result(family.get('source',SOURCE)),family,json.loads(a.x),a.output,a.tight)
    (a.output/(a.name+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('x','seconds','days','feasible','eq','failed','error') if k in r}),flush=True)
    if 'error' in r:raise SystemExit(1)
if __name__=='__main__':main()
