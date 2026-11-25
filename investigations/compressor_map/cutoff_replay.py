"""One unchanged-hardware test of ending residual pumping at +240 seconds."""
import json
import signal
import time
from pathlib import Path
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import read_result, write_trajectory
from investigations.robustness.run import compact, SOURCE
from investigations.coupled_sizing.evaluate import model_hash


def main():
    out = Path('results/transient/compressor_cutoff/240s')
    if (out/'summary.json').exists():
        raise FileExistsError('Preserve completed evidence')
    out.mkdir(parents=True, exist_ok=True)
    source = read_result(SOURCE); cfg = source['inputs']
    cfg['design'].update(pump_stop_s=240., state_coordinates='fixed_air')
    request = dict(config=cfg, model_sha256=model_hash(), scope='Same bank ratings and metal, earlier pump cutoff and associated rack withdrawal.')
    (out/'input.json').write_text(json.dumps(request, indent=2)+'\n')
    def limit(*_):
        raise TimeoutError('300-second forward evaluation budget')
    signal.signal(signal.SIGALRM, limit); signal.alarm(300); start=time.monotonic()
    result = dict(model_sha256=request['model_sha256'])
    try:
        r = simulate(cfg, samples=501); compact(r, out); write_trajectory(out/'cycle.json', r)
        incoming = sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
        result.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits')})
        result.update(hardware_equal=r['hardware']['masses_kg']==source['hardware']['masses_kg'] and r['hardware']['packages_m3']==source['hardware']['packages_m3'],
                      capture_fraction=1-r['closure']['missed_capture_kg']/(incoming+r['closure']['missed_capture_kg']),
                      source_net_liquid_kg=source['net_liquid_kg'],
                      propellant_consumed_kg=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar')),
                      shaft_MJ=r['ledger']['shaft_MJ'][-1], plant_MJ=r['ledger']['plant_MJ'][-1])
    except Exception as exc:
        result['error'] = repr(exc)
    finally:
        signal.alarm(0)
    result['seconds'] = time.monotonic()-start
    (out/'summary.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
    if 'error' in result:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
