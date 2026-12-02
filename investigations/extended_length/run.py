"""Wider-length full-cycle continuation; no hidden periodic cycle iteration."""
import argparse,json,signal,time
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.starship_length.run import build
from investigations.row_thickness.search import values
from investigations.pressure_coordinates.column import incident_batch
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'cycles'
SOURCE=Path('investigations/row_thickness/bulk_search/selected.json')


def evaluate(x,name,tight=False,*,builder=build,evidence=EVIDENCE,
             local_root=Path('.local-artifacts/extended_length')):
    evidence.mkdir(parents=True,exist_ok=True);path=evidence/(name+'.json')
    sha=equation_hash();cfg,h=builder(x)
    if tight:cfg['design'].update(rtol=1e-9,max_step_s=2.5)
    local=local_root;local.mkdir(parents=True,exist_ok=True)
    if path.exists():
        r=json.loads(path.read_text())
        if r['inputs']!=cfg or r['model_sha256']!=sha:raise ValueError('Stale cycle')
        if not tight or (local/(name+'.json.gz')).exists():return r
    start=time.monotonic()
    def expired(*_):raise TimeoutError('300-second forward-cycle cap')
    signal.signal(signal.SIGALRM,expired);signal.alarm(300)
    try:
        r=simulate(cfg,samples=1601 if tight else 401)
        out={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','closure','margins','audits')}
        if equation_hash()!=sha:raise ValueError('Equations changed during forward evaluation')
        out.update(x=list(map(float,x)),inputs=cfg,model_sha256=sha,seconds=time.monotonic()-start,
          capture_fraction=1-r['closure']['missed_capture_kg']/incident_batch(cfg),
          incident_kg=incident_batch(cfg),peak_rack_K=np.max(r['history']['rack_K'],axis=0).tolist(),
          hardware=dict(length_m=h['length_m'],outside_m=h['outside_m'],
            receiver_m3=h['geometry'][-1]['gas_m3'],equipment_utilization=h['stage_packing']['aft_utilization'],
            masses_kg=h['masses_kg'],skin_impulse_fraction=h['skin_impulse_fraction'],skin_friction=h['skin_friction'],
            geometric_impulse_Ns=h['geometric_impulse_Ns'],total_drag_impulse_Ns=h['total_drag_impulse_Ns'],
            rack_mass_kg=[g['mass_kg'] for g in h['geometry']]))
        write_trajectory(local/(name+'.json'),r)
        path.write_text(json.dumps(out,indent=2)+'\n')
        print(json.dumps(dict(name=name,x=out['x'],feasible=out['feasible'],days=out['diagnostic_payoff_days'],
          eq=values(out)[1:4].tolist(),capture=out['capture_fraction'],peak_rack_K=out['peak_rack_K'],
          failed={k:v for k,v in r['margins'].items() if v < -1e-6},seconds=out['seconds'])),flush=True)
        return out
    finally:signal.alarm(0)


def seed(ld,rack=None):
    old=json.loads(SOURCE.read_text());x=np.array(old['x']);density=old['receiver_m3']/x[1]
    if rack is not None:x[2]=rack
    def f(q):
        trial=x.copy();trial[:2]=ld,q
        try:_,h=build(trial)
        except ValueError as exc:
            if any(k in str(exc) for k in ('Packages exceed','exceed fixed hull','exceeds receiver','mechanisms exceed')):return -1e9
            raise
        return h['geometry'][-1]['gas_m3']-density*q
    x[:2]=ld,brentq(f,.8,min(ld/3,10.),xtol=1e-9)
    if abs(f(x[1]))>1e-4:
        raise ValueError('No filled-receiver seed within existing packing domain; do not accept a root at a geometry discontinuity')
    return x


def main():
    p=argparse.ArgumentParser();p.add_argument('--ld',type=float);p.add_argument('--rack',type=float);p.add_argument('--x');p.add_argument('--name',required=True);p.add_argument('--tight',action='store_true');a=p.parse_args()
    x=seed(a.ld,a.rack) if a.x is None else np.array(json.loads(a.x))
    evaluate(x,a.name,a.tight)


if __name__=='__main__':main()
