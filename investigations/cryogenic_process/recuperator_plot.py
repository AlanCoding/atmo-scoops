"""Plot committed core calculations without rerunning their boundary solves."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE=Path('investigations/cryogenic_process')


def main():
    cases=[json.loads((HERE/f'recuperator_{k}.json').read_text())
           for k in ('one_bar','five_bar','high_effectiveness')]
    sensitivity=json.loads((HERE/'recuperator_sensitivity.json').read_text())
    fig,axes=plt.subplots(3,1,figsize=(9,10),constrained_layout=True)
    colors=['#187b99','#458e66','#bd7839']
    names=['1 bar / 98%','5 bar / 98%','5 bar / 99.5%']
    values=[c['totals_per_air_kg_s']['core_metal_kg']/1000 for c in cases]
    axes[0].barh(names,values,color=colors)
    axes[0].invert_yaxis()
    for i,v in enumerate(values):axes[0].text(v+3,i,f'{v:.1f} t',va='center')
    axes[0].set_xlim(0,max(values)*1.22)
    axes[0].set_xlabel('Recuperator core metal for 1 kg/s air at 400 K, tonnes')
    axes[0].set_title('Recuperation has a finite hardware cost',loc='left')
    rows=[r for r in sensitivity['cases'] if r['case'].startswith('mass_flux')]
    G=[r['core']['mass_flux_kg_m2_s'] for r in rows]
    mass=[r['core_metal_kg'] for r in rows]
    axes[1].plot(G,mass,'-o',color=colors[0])
    for x,r in zip(G,rows):
        axes[1].annotate(f"{max(r['pressure_drops_Pa'])/1000:.2f} kPa\nRe≤{max(r['Re_range']):.0f}",
                         (x,r['core_metal_kg']),xytext=(0,12),textcoords='offset points',ha='center',fontsize=9)
    axes[1].scatter([G[-1]],[mass[-1]],s=110,facecolor='white',edgecolor='#ad4545',zorder=4)
    axes[1].set_ylim(min(mass)-30,max(mass)+90)
    axes[1].set_xlabel('Mass flux in each channel, kg/(m² s)')
    axes[1].set_ylabel('Core metal per kg/s Neon, kg')
    axes[1].set_title('Faster flow reduces axial-conduction penalty; last point exceeds Re=2,000',loc='left',fontsize=10)
    n2=next(r for r in cases[1]['cases'] if r['name']=='Nitrogen_condense')
    for key,label,color in [('hot_K','High-pressure Neon',colors[2]),('cold_K','Returning Neon',colors[0]),('wall_K','Metal wall',colors[1])]:
        axes[2].plot(n2['x_m'],n2[key],label=label,color=color,lw=1.5)
    axes[2].set_xlabel('Distance from hot inlet, m (return flow travels left)')
    axes[2].set_ylabel('Temperature, K')
    axes[2].legend(fontsize=9)
    axes[2].set_title('5-bar nitrogen-condensation circuit: finite axial heat conduction',loc='left',fontsize=10)
    for ax in axes:ax.grid(alpha=.18,axis='x' if ax is axes[0] else 'both');ax.set_axisbelow(True)
    fig.suptitle('Straight-fin cryogenic recuperator screen\nCore only: no headers, cold box, product exchangers or machinery',fontsize=12)
    fig.savefig(HERE/'recuperator_cores.png',dpi=180)
    plt.close(fig)


if __name__=='__main__':main()
