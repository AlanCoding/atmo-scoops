"""Presentation from saved histories; no chemistry reruns or fit coefficients."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).parent


def main():
    report=json.loads((HERE/'mixing_evidence/results.json').read_text())
    rows={r['label']:r for r in report['cases']}
    plt.rcParams.update({'font.size':10,'svg.fonttype':'none'})
    fig,axs=plt.subplots(2,2,figsize=(13,8.5),layout='constrained')
    colors={'after_dissociation':'#b34a18','before_dissociation':'#176c96'}
    for history in colors:
        row=rows[f'{history}_r15_p1_tol1e-09']
        z=np.load(row['reaction']['curve']);t=z['time_s']
        label='Mix after dissociation' if history=='after_dissociation' else 'Ideal molecular start'
        for ax,key,factor in ((axs[0,0],'temperature_K',1),(axs[0,1],'atomic_O_element_fraction',100)):
            ax.semilogx(t[1:],factor*z[key][1:],color=colors[history],label=label,lw=2)
            ax.set_xlim(1e-5,600);ax.set_xlabel('Time after homogeneous mixing, s')
    axs[0,0].set(title='15 kg LN₂ / kg new air: reaction reheating',ylabel='Gas temperature, K')
    axs[0,1].set(title='Same energy and elements; different history',ylabel='Oxygen nuclei in atomic O, %',ylim=(-2,103))
    axs[0,0].legend(loc='lower right');axs[0,1].legend(loc='center left')
    valid=[];all_rows=[]
    for ratio in (2.,5.,10.,15.,20.,25.2,30.):
        a=rows[f'after_dissociation_r{ratio:g}_p1_tol1e-09'];b=rows[f'before_dissociation_r{ratio:g}_p1_tol1e-09']
        all_rows.append([ratio,b['preparation']['initial']['T_K'],b['preparation']['equilibrium']['T_K'],
                         b['preparation']['initial_volume_m3_per_new_kg'],b['preparation']['equilibrium']['volume_m3_per_new_kg']])
        if 'reaction' in a:
            valid.append([ratio,a['preparation']['initial']['T_K'],a['reaction']['final_T_K'],
                a['preparation']['initial_volume_m3_per_new_kg'],
                (1+ratio)*a['reaction']['final_specific_volume_m3_kg']])
    valid=np.array(valid);all_rows=np.array(all_rows)
    ax=axs[1,0]
    ax.plot(valid[:,0],valid[:,1],'o-',color=colors['after_dissociation'],label='Post-dissociation, immediately mixed')
    ax.plot(valid[:,0],valid[:,2],'s--',color=colors['after_dissociation'],label='Post-dissociation, at 600 s')
    ax.plot(all_rows[:,0],all_rows[:,1],'^-',color=colors['before_dissociation'],label='Molecular, immediately mixed')
    ax.plot(all_rows[:,0],all_rows[:,2],':',color='#333333',label='Eventual HP equilibrium')
    ax.set(ylabel='Gas temperature, K',xlabel='Recycled LN₂ kg / new air kg',title='Cooling ratio changes the energy per gas mass')
    ax.legend(fontsize=8)
    ax=axs[1,1]
    ax.plot(valid[:,0],valid[:,3]/1000,'o-',color=colors['after_dissociation'],label='Post-dissociation, immediately mixed')
    ax.plot(valid[:,0],valid[:,4]/1000,'s--',color=colors['after_dissociation'],label='Post-dissociation, at 600 s')
    ax.plot(all_rows[:,0],all_rows[:,4]/1000,':',color='#333333',label='Eventual HP equilibrium')
    ax.set(ylabel='Gas volume, 1,000 m³ / kg new air',xlabel='Recycled LN₂ kg / new air kg',
           title='Reheating expands a pressure-supported parcel')
    ax.legend(fontsize=8)
    for ax in axs.flat:ax.grid(alpha=.22)
    fig.suptitle('Homogeneous Air-5 + LN₂ at 413.46 Pa: prescribed-pressure chemistry bounds\n'
                 'No additional heat sink; no injector, evaporation, residence-time or surface-protection prediction',fontsize=13)
    fig.savefig(HERE/'mixing.png',dpi=170)
    fig.savefig(HERE/'mixing.svg')


if __name__=='__main__':main()
