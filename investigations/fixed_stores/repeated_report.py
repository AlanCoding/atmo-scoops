"""Report finite-inventory thermal recurrence without assigning a craft payoff."""
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .accumulator import screen

ROOT = Path('results/transient/fixed_stores/repeated')
HERE = Path(__file__).parent


def main():
    base, fine = [json.loads((ROOT / n / 'summary.json').read_text()) for n in ('n30', 'n60_tight')]
    rows = []
    for i, (a, b) in enumerate(zip(base['cycles'][-1], fine['cycles'][-1]), 2):
        curve = np.load(ROOT / 'n60_tight' / f'cycle_8_rack_{i}.npz')
        # Include the startup cycle when rating expansion capacity.
        early = np.load(ROOT / 'n60_tight' / f'cycle_1_rack_{i}.npz')
        acc = screen(b, {k: np.r_[early[k], curve[k]] for k in ('local_K', 'radiator_K')})
        rows.append(dict(rack=i, solid_start_mean_K=b['solid_start_mean_K'],
            solid_peak_K=b['peak_solid_K'], solid_final_mean_K=b['final_solid_mean_K'],
            local_start_K=b['local_start_K'], local_final_K=b['final_local_K'],
            remote_start_K=b['remote_start_K'], remote_final_K=b['final_radiator_K'],
            gas_MJ=b['gas_heat_MJ'], pump_MJ=b['pump_MJ'], radiated_MJ=b['radiated_MJ'],
            energy_drift_MJ=sum(b['final_state_MJ'])-sum(b['initial_state_MJ']),
            max_cell_drift_MJ=b['state_drift_max_MJ'], accumulator=acc,
            refinement_peak_difference_K=b['peak_solid_K']-a['peak_solid_K'],
            refinement_final_difference_K=b['final_solid_mean_K']-a['final_solid_mean_K']))
    result = dict(rows=rows, cycle_count=len(fine['cycles']),
        total_positive_gas_GJ=sum(r['gas_MJ'] for r in rows)/1000,
        total_pump_GJ=sum(r['pump_MJ'] for r in rows)/1000,
        total_radiated_GJ=sum(r['radiated_MJ'] for r in rows)/1000,
        total_cycle_energy_drift_MJ=sum(r['energy_drift_MJ'] for r in rows),
        max_energy_audit_MJ=max(r['energy_residual_MJ'] for cycle in fine['cycles'] for r in cycle),
        phase_property_screens=all(r['property_domain_passed'] and r['freezing_margin_K']>0 and r['boiling_margin_K']>0 for cycle in fine['cycles'] for r in cycle),
        max_refinement_peak_K=max(abs(r['refinement_peak_difference_K']) for r in rows),
        source_sha256=fine['source_sha256'],
        input_hashes={str(ROOT/n/'summary.json'):hashlib.sha256((ROOT/n/'summary.json').read_bytes()).hexdigest() for n in ('n30','n60_tight')},
        scope='Prescribed heat, externally propagated component cycles; no new gas response or spacecraft payoff.')
    (HERE/'repeated_results.json').write_text(json.dumps(result,indent=2)+'\n')
    fig, axes = plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for i in range(4):
        axes[0].semilogy(range(1,9),[max(1e-10,r[i]['state_drift_max_MJ']) for r in fine['cycles']], 'o-',label=f'Rack {i+2}')
        z=np.load(ROOT/'n60_tight'/f'cycle_8_rack_{i+2}.npz')
        axes[1].plot(z['time_s']/60,z['solid_max_K'],label=f'Rack {i+2}')
    axes[0].set(xlabel='Externally propagated cycle',ylabel='Largest state drift (MJ)',title='All solid cells and both fluid inventories carried')
    axes[1].set(xlabel='Minutes from perigee',ylabel='Hottest solid cell (K)',title='Eighth prescribed-pulse cycle')
    for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Fixed downstream coolers: thermal recurrence, not spacecraft closure')
    fig.savefig(HERE/'repeated_recovery.png',dpi=150);plt.close(fig)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
