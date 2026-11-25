"""Same-hardware recycled-LN2 test on the current valve-reserve model."""
import argparse,json,signal,time,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import read_result,write_trajectory
from investigations.robustness.run import SOURCE,compact
from investigations.coupled_sizing.evaluate import model_hash


def main():
    p=argparse.ArgumentParser();p.add_argument('ratio',type=float,choices=(0.,.1));a=p.parse_args()
    out=Path(f'results/transient/cooling_options/mixing_{a.ratio:g}')
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    out.mkdir(parents=True,exist_ok=True);source=read_result(SOURCE);cfg=source['inputs']
    cfg['design'].update(mixing_ratio=a.ratio,reserve_kg=1200.,state_coordinates='full')
    request=dict(config=cfg,model_sha256=model_hash(),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                 scope='Both cases start with the same1200kg mixed cryogenic inventory (906kgN2); no injection hardware or reacting-film capability is newly credited.')
    (out/'input.json').write_text(json.dumps(request,indent=2)+'\n');start=time.monotonic();result=dict(model_sha256=request['model_sha256'],ratio=a.ratio)
    def limit(*_):raise TimeoutError('300-second fixed-hardware mixing comparison cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501);write_trajectory(out/'cycle.json',r);compact(r,out)
        incoming=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'));lost=sum(r['ledger']['lost_'+s][-1] for s in ('N2','O2','Ar'));prop=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar'))
        gasdelta=sum(r['closure']['gas_reserve_species_kg'])+r['closure']['gas_kg']
        result.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits','dry_kg')})
        result.update(hardware_equal=r['hardware']['masses_kg']==source['hardware']['masses_kg'] and r['hardware']['packages_m3']==source['hardware']['packages_m3'],
                      failed={k:v for k,v in r['margins'].items() if v< -1e-6},injected_N2_kg=r['ledger']['mix_kg'][-1],
                      incoming_kg=incoming,lost_kg=lost,propellant_kg=prop,gas_inventory_change_kg=gasdelta,
                      net_product_mass_check_kg=incoming-lost-prop-gasdelta,
                      shaft_MJ=r['ledger']['shaft_MJ'][-1],plant_MJ=r['ledger']['plant_MJ'][-1],
                      maximum_rack_K=np.max(r['history']['rack_K'],axis=0).tolist(),
                      capture_fraction=1-r['closure']['missed_capture_kg']/(incoming+r['closure']['missed_capture_kg']),
                      minimum_liquid_N2_kg=float(np.min(np.array(r['liquid_species_kg'])[:,0])),
                      initial_liquid_kg=1200.,qualified=False)
    except Exception as exc:result['error']=repr(exc)
    finally:signal.alarm(0)
    result['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    if 'error' in result:raise SystemExit(1)


if __name__=='__main__':main()
