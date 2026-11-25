import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path('investigations/tether_hardware')

def main():
    r=json.loads((HERE/'results.json').read_text());curves=np.load(r['curves'])
    rows=[a for a in r['cases'] if a['family']=='5:4' and a['allowable_reduction']==3]
    labels=[f"{a['upper_lower_length_ratio']:g}×\n{a['upper_length_m']/1000:,.0f} km" for a in rows]
    fig,axs=plt.subplots(1,2,figsize=(11,5),layout='constrained');bottom=np.zeros(len(rows))
    for key,label,color in [('lower_mass_kg','Lower tether','#357794'),('upper_mass_kg','Upper tether','#8fb8b9'),('counterweight_kg','Upper counterweight','#d49a40')]:
        values=np.array([a[key] for a in rows])/1000;axs[0].bar(labels,values,bottom=bottom,label=label,color=color);bottom+=values
    axs[0].set_ylabel('Added support mass (tonnes)');axs[0].set_xlabel('Upper / lower length and upper length');axs[0].legend();axs[0].grid(axis='y',alpha=.2)
    a=next(a for a in rows if a['upper_lower_length_ratio']==1);prefix=a['label'];rm=a['inputs']['rm']
    for side in ('lower','upper'):
        axs[1].plot((curves[prefix+'_radius_'+side+'_m']-rm)/1000,curves[prefix+'_tension_'+side+'_N']/1e6,color='#357794')
    axs[1].axvline(0,color='#666',ls=':');axs[1].set_xlabel('Height relative to mother anchor (km)');axs[1].set_ylabel('Tension (MN)');axs[1].grid(alpha=.2)
    axs[1].set_title('Equal upper/lower lengths; tension includes self-mass')
    fig.suptitle('5:4 circular capture configuration — 347 km lower tether\nConditional bare-fiber structure; no complete sortie or payoff',fontsize=12)
    fig.savefig(HERE/'tether_support.png',dpi=170)

if __name__=='__main__':main()
