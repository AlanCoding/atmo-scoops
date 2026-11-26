"""One bounded forward cycle with a paid first-rack passage enlargement."""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.io import write_trajectory
from investigations.coupled_sizing.evaluate import model_hash
from investigations.robustness.run import compact

SOURCE=Path('results/transient/slit_table/front_1.3_1e-08/input.json')


def request(factor,rtol=1e-8):
    if factor not in (2,4,8):raise ValueError('Explicit passage factors are 2, 4 or 8')
    old=json.loads(SOURCE.read_text())['config'];cfg=copy.deepcopy(old)
    d=cfg['design'];d['rtol']=rtol
    thickness=d['plate_thickness_m'][0]
    d['plate_gap_m'][0]=factor*(d['plate_gap_m'][0]+thickness)-thickness
    d['plate_rows'][0]*=factor
    d['rack_depth_m'][0]*=factor
    oldhw=compile_hardware(*read_config(old));hw=compile_hardware(*read_config(cfg))
    for k in ('mass_kg','solid_m3','wetted_m2','frontal_m2','thermal_gap_m'):
        if abs(hw['geometry'][0][k]/oldhw['geometry'][0][k]-1)>1e-10:
            raise ValueError(f'Passage construction failed to preserve {k}')
    ratio=oldhw['geometry'][4]['gas_m3']/hw['geometry'][4]['gas_m3']
    d['gas_reserve_kg']*=ratio;d['receiver_fill_Pa']*=ratio
    return cfg,dict(passage_factor=factor,receiver_volume_ratio=ratio,
        old_geometry=oldhw['geometry'],new_geometry=hw['geometry'],
        source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),model_sha256=model_hash())


def main():
    p=argparse.ArgumentParser();p.add_argument('--factor',type=int,default=4)
    p.add_argument('--rtol',type=float,default=1e-8)
    p.add_argument('--output',type=Path,default=Path('results/transient/slit_passage/factor4'))
    a=p.parse_args();out=a.output
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    out.mkdir(parents=True,exist_ok=True);cfg,meta=request(a.factor,a.rtol)
    (out/'input.json').write_text(json.dumps(dict(config=cfg,**meta),indent=2)+'\n')
    summary=dict(model_sha256=meta['model_sha256'],rtol=a.rtol,passage_factor=a.factor,qualified=False)
    start=time.monotonic()
    def stop(*_):raise TimeoutError('300-second budget; no incomplete trajectory accepted')
    signal.signal(signal.SIGALRM,stop);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501);write_trajectory(out/'cycle.json',r);compact(r,out)
        inc=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        summary.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits','dry_kg','loss_power_audit')})
        summary.update(capture_fraction=1-r['closure']['missed_capture_kg']/(inc+r['closure']['missed_capture_kg']),
            shaft_MJ=r['ledger']['shaft_MJ'][-1],plant_MJ=r['ledger']['plant_MJ'][-1],masses_kg=r['hardware']['masses_kg'],
            failed={k:v for k,v in r['margins'].items() if v< -1e-6},
            scope='Paid front passage/row enlargement, unchanged rack mass and effective thermal gap. Thermal equivalence remains unvalidated; no slip credit applied.')
    except Exception as exc:summary['error']=repr(exc)
    finally:signal.alarm(0)
    summary['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('margins','closure','loss_power_audit')},indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)


if __name__=='__main__':main()
