import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    here=Path(__file__).parent;r=json.loads((here/'kinetics_results.json').read_text())
    rows={v['label']:v for v in r['cases']};fig,axs=plt.subplots(1,3,figsize=(13,4.2),layout='constrained')
    colors={1000:'#2563eb',2000:'#b45309',3000:'#7c3aed'}
    for T,color in colors.items():
        for density,style in ((1,'-'),(10,'--')):
            row=rows[f'T{T}_rho{density}_isothermal_1e-09'];z=np.load(row['curve']);t=z['time_s'][1:]
            axs[0].semilogx(t,z['Y'][1:,4]/row['initial']['element_O']*100,color=color,ls=style,label=f'{T} K, {density}× density')
            axs[1].semilogx(t,z['removed_MJ_kg'][1:],color=color,ls=style)
    a=rows['T1000_rho1_adiabatic_1e-11'];z=np.load(a['curve'])
    axs[2].semilogx(z['time_s'][1:],z['temperature_K'][1:],color='#b91c1c')
    axs[2].axhline(1000,color='gray',ls=':',label='Immediately after quench')
    axs[0].set(title='Externally held temperature',ylabel='Oxygen element remaining as atomic O (%)',ylim=(-2,102));axs[0].legend(fontsize=7)
    axs[1].set(title='Reaction heat the bath must remove',ylabel='Cumulative heat removed (MJ/kg)')
    axs[2].set(title='Same quench, then no further heat removal',ylabel='Gas temperature (K)');axs[2].legend(fontsize=7)
    for ax in axs:ax.set(xlabel='Seconds after instantaneous quench',xlim=(1e-5,600));ax.grid(alpha=.2)
    fig.suptitle('Conditional neutral Air-5 batches: chemical heat does not vanish when the gas cools')
    fig.savefig(here/'kinetics.png',dpi=150);plt.close(fig)


if __name__=='__main__':main()
