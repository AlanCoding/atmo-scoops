"""Bounded full-cycle tests of prescribed-history head/displacement proposals."""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import read_result,write_trajectory
from investigations.robustness.run import SOURCE,compact
from investigations.coupled_sizing.evaluate import model_hash


def prepare(case):
    source=read_result(SOURCE);cfg=copy.deepcopy(source['inputs'])
    screen=json.loads(Path('investigations/compressor_map/head_trade.json').read_text())
    choices=[]
    for row in screen['banks']:
        choice=row['selected'] if case=='full' else next(v for v in row['prescribed_cutoff_comparisons'] if v['stop_s']==240.)
        choices.append(choice)
    cfg['design'].update(head_J_kg=[v['head_J_kg'] for v in choices],suction_m3_s=[v['suction_m3_s'] for v in choices],
                         state_coordinates='fixed_air',pump_stop_s=600. if case=='full' else 240.)
    hw=compile_hardware(*read_config(cfg))
    ratio=source['hardware']['geometry'][4]['gas_m3']/hw['geometry'][4]['gas_m3']
    # Explicit first guess for changed equalization volume, not a hidden closure.
    cfg['design']['gas_reserve_kg']*=ratio
    return source,cfg,dict(receiver_volume_ratio=ratio,rows=[b['rows'] for b in hw['banks']],
                           expected_rows=[v['rows'] for v in choices],
                           scope='Initial reserve preload scales inversely with main receiver gas volume; exact periodicity is evaluated, not assumed.')


def main():
    p=argparse.ArgumentParser();p.add_argument('case',choices=('full','240'))
    p.add_argument('--reserve-delta-kg',type=float,default=0.);p.add_argument('--temperature-delta-K',type=float,default=0.)
    p.add_argument('--perigee-delta-km',type=float,default=0.);p.add_argument('--rtol',type=float,default=1e-8)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    source,cfg,algebra=prepare(a.case);d=cfg['design']
    d['gas_reserve_kg']+=a.reserve_delta_kg;d['gas_initial_K']+=a.temperature_delta_K;d['perigee_km']+=a.perigee_delta_km;d['rtol']=a.rtol
    out.mkdir(parents=True,exist_ok=True)
    request=dict(config=cfg,model_sha256=model_hash(),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),algebra=algebra)
    (out/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    def limit(*_):raise TimeoutError('300-second forward-cycle budget')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300);start=time.monotonic()
    result=dict(case=a.case,model_sha256=request['model_sha256'])
    try:
        r=simulate(cfg,samples=501);compact(r,out);write_trajectory(out/'cycle.json',r)
        result.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','dry_kg','net_liquid_kg','closure','margins','audits')})
        incoming=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        result.update(capture_fraction=1-r['closure']['missed_capture_kg']/(incoming+r['closure']['missed_capture_kg']),
                      failed={k:v for k,v in r['margins'].items() if v< -1e-6},
                      shaft_MJ=r['ledger']['shaft_MJ'][-1],plant_MJ=r['ledger']['plant_MJ'][-1],
                      masses_kg=r['hardware']['masses_kg'],
                      receiver_gas_m3=r['hardware']['geometry'][4]['gas_m3'],
                      bank_rows=[b['rows'] for b in r['hardware']['banks']],
                      bank_spin_MJ=[b['spin_energy_J']/1e6 for b in r['hardware']['banks']],qualified=False)
    except Exception as exc:result['error']=repr(exc)
    finally:signal.alarm(0)
    result['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    if 'error' in result:raise SystemExit(1)


if __name__=='__main__':main()
