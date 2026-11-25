"""Carry every solid cell and both coolant inventories through prescribed pulses.

This is an external sequence of component cycles, not an internally iterated
spacecraft candidate. No heat history is recomputed from the new gas states.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from .model import Water, Channel, simulate
from .run import SOURCE


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--cycles', type=int, default=8)
    p.add_argument('--nodes', type=int, default=30)
    p.add_argument('--rtol', type=float, default=2e-7)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    if not 1 <= a.cycles <= 10:
        p.error('Bound this component sequence to 1–10 cycles')
    if (a.output / 'summary.json').exists():
        raise FileExistsError('Preserve completed evidence')
    a.output.mkdir(parents=True, exist_ok=True)
    source = read_result(SOURCE)
    times = np.asarray(source['time_s'])
    heat = np.maximum(np.asarray(source['history']['heat_MW']), 0.) * 1e6
    water = Water(5e6)
    state = [None] * 4
    cycles = []
    started = time.monotonic()
    for cycle in range(a.cycles):
        rows = []
        for j, rack in enumerate(range(1, 5)):
            g = source['hardware']['geometry'][rack]
            r = simulate(times, heat[:, rack], mass=g['mass_kg'], thickness=g['thickness_m'],
                area=g['wetted_m2'], initial_K=source['inputs']['design']['rack_initial_K'][rack],
                rad_area=2500., channel=Channel(), nodes=a.nodes, water=water, rtol=a.rtol,
                initial_state_MJ=state[j])
            state[j] = r['final_state_MJ']
            t, h = r.pop('time_s'), r.pop('history')
            arrays = {k: np.asarray([v[k] for v in h]) for k in h[0]}
            np.savez_compressed(a.output / f'cycle_{cycle+1}_rack_{rack+1}.npz', time_s=t, **arrays)
            r.update(rack=rack+1,
                state_drift_max_MJ=float(np.max(np.abs(np.asarray(r['final_state_MJ'])-r['initial_state_MJ']))),
                solid_start_mean_K=float(arrays['solid_mean_K'][0]),
                local_start_K=float(arrays['local_K'][0]), remote_start_K=float(arrays['radiator_K'][0]))
            rows.append(r)
        cycles.append(rows)
        print(json.dumps(dict(cycle=cycle+1, max_state_drift_MJ=max(r['state_drift_max_MJ'] for r in rows),
            max_solid_K=max(r['peak_solid_K'] for r in rows))), flush=True)
    report = dict(source=str(SOURCE), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        component_source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (Path(__file__), Path(__file__).with_name('model.py'))},
        nodes=a.nodes, rtol=a.rtol, cycles=cycles, seconds=time.monotonic()-started,
        physical_cycle_changed=False, operating_payoff_days=None,
        scope='Repeated prescribed positive gas-heat pulses; carried spatial solid and finite coolant enthalpies. No gas feedback or spacecraft closure claimed.')
    (a.output / 'summary.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
