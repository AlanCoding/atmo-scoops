"""Draw the saved core-only experiment without rerunning an integrator."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    data = Path('results/transient/pcm_accessibility')
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.4))
    for radius, cells in ((1.5, 32), (4.5, 64), (9.5, 32)):
        r = json.loads((data / f'nitrate_eutectic_{radius:g}mm_{cells}_520K.json').read_text())
        h, c = r['hot'], r['cold']
        axes[0].plot(h['time_s'], np.array(h['core_heat_J']) / h['core_mass_kg'] / 1000,
                     label=f'{radius:g} mm core')
        axes[1].plot(h['time_s'], np.array(h['mean_liquid_fraction']) * 100)
        axes[2].plot(np.array(c['time_s']) / 60, c['center_K'])
    for ax in axes:
        ax.grid(alpha=.2)
    axes[0].set(xlabel='Hot pulse time, s', ylabel='Core heat gained, kJ/kg', title='Finite thermal accessibility')
    axes[0].legend()
    axes[1].set(xlabel='Hot pulse time, s', ylabel='Mean liquid fraction, %', title='Outer material melts first')
    axes[2].set(xlabel='Recovery time, min', ylabel='Core center temperature, K', title='Recovery through cold surface')
    fig.suptitle('Nitrate eutectic: ideal 520 K surface for 60 s, then 300 K for 30 min')
    fig.text(.5, .015, 'Core-only conduction; no gas-side, shell, radiator or spacecraft payoff credit.', ha='center', fontsize=10)
    fig.tight_layout(rect=(0, .045, 1, .94))
    fig.savefig(Path(__file__).with_name('radial_pulse.png'), dpi=160)


if __name__ == '__main__':
    main()
