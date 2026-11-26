"""Bounded chemistry study with explicit preparation failures and provenance."""
import argparse
import hashlib
import json
import time
from pathlib import Path
import cantera as ct
import CoolProp
import numpy as np
from .kinetics import hot_state
from .mixing import prepare, react

HERE = Path(__file__).parent
ARRAYS = ('time_s','Y','temperature_K','pressure_Pa','removed_MJ_kg','specific_volume_m3_kg',
          'atomic_O_element_fraction','volume_m3_per_new_kg','atomic_O_kg_per_new_kg')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output-root', type=Path, default=HERE/'mixing_evidence')
    a = p.parse_args()
    a.output_root.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    hot = hot_state()
    scenarios = [(r, h, 1e-9, 1.) for h in ('after_dissociation','before_dissociation')
                 for r in (2.,5.,10.,15.,20.,25.2,30.)]
    scenarios += [(15.,'after_dissociation',1e-11,1.),
                  (15.,'after_dissociation',1e-9,.1),
                  (15.,'after_dissociation',1e-9,10.)]
    rows = []
    for ratio, history, rtol, pf in scenarios:
        prepared = prepare(hot, ratio, history=history, pressure_Pa=hot['P_Pa']*pf)
        label = f'{history}_r{ratio:g}_p{pf:g}_tol{rtol:g}'
        row = dict(label=label, preparation=prepared, rtol=rtol)
        if prepared['status'] == 'prepared':
            r = react(prepared, rtol=rtol)
            path = a.output_root/f'{label}.npz'
            np.savez_compressed(path, **{k:np.asarray(r.pop(k)) for k in ARRAYS})
            r.update(curve=str(path), curve_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            row['reaction'] = r
            print(label, prepared['initial']['T_K'], r['final_T_K'], r['oxygen_half_time_s'],
                  r['peak_atomic_O_element_fraction'], flush=True)
        else:
            print(label, prepared['status'], flush=True)
        rows.append(row)
    sources = [HERE/'mixing.py',HERE/'mixing_run.py',HERE/'kinetics.py',Path('atmo_scoops/transient/jacobian.py')]
    data = next(Path(p)/'airNASA9.yaml' for p in ct.get_data_directories() if (Path(p)/'airNASA9.yaml').exists())
    result = dict(cases=rows, hot=hot, seconds=time.monotonic()-start,
        versions=dict(cantera=ct.__version__,CoolProp=CoolProp.__version__),
        source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        thermo_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),
        qualified=False, primary_model_changed=False, payoff_days=None,
        scope='Homogeneous ideal adiabatic LN2 mixing then single-temperature Air-5 reaction at prescribed pressure. No injector, finite evaporation, shock, wall lifetime or cycle performance is inferred.')
    (a.output_root/'results.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
