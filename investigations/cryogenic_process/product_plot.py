import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path('investigations/cryogenic_process')

def main():
    r=json.loads((HERE/'product_replay.json').read_text());z=np.load(r['curves'])
    t=z['time_s']/60;mask=(t>=10)&(t<=72)
    fig,axs=plt.subplots(3,1,figsize=(10,9),sharex=True,layout='constrained')
    ax=axs[0];ax.plot(t[mask],z['receiver_Pa'][mask]/1000,color='#276b87',label='Saved receiver pressure')
    ax.set_ylabel('Receiver pressure (kPa)');ax.legend(loc='upper right')
    ax2=ax.twinx();ax2.plot(t[mask],z['flow_kg_s'][mask],color='#dd8a21',ls='--',label='Saved liquid-product flow')
    ax2.set_ylabel('Product flow (kg/s)');ax2.legend(loc='center right')
    axs[0].set_title('Prescribed coast history — neither flow nor pressure is re-solved')
    ax=axs[1];ax.plot(t[mask],z['new_refrigerator_MW'][mask],label='Explicit five-level refrigeration',color='#a64a37')
    ax.plot(t[mask],(z['flow_kg_s']*z['old_specific_refrigerator_J_kg']/1e6)[mask],label='Saved-model refrigeration',color='#276b87')
    ax.axhline(r['source_refrigerator_rating_MW'],ls=':',color='#555',label='Installed refrigeration rating')
    ax.set_ylabel('Refrigeration electricity (MW)');ax.legend()
    ax=axs[2];a=mask&(z['flow_kg_s']>1e-9)
    for field,label,color in [('single_cold_specific_J_kg','All sensible heat at coldest level','#999'),('new_specific_refrigerator_J_kg','200 K + 130 K precooling + condensation','#a64a37'),('old_specific_refrigerator_J_kg','Saved fraction-of-Carnot model','#276b87')]:
        ax.plot(t[a],z[field][a]/1e6,label=label,color=color)
    ax.set_ylabel('Specific refrigeration work (MJ/kg)');ax.set_xlabel('Minutes after perigee');ax.legend()
    for ax in axs:ax.grid(alpha=.2);ax.set_xlim(10,72)
    fig.suptitle('Finite refrigeration reconstruction: warmer precooling helps, hardware still changes',fontsize=13)
    fig.savefig(HERE/'product_replay.png',dpi=170)

if __name__=='__main__':main()
