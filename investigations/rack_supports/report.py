"""Thermal expansion/support demands at the saved development states."""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .run import HERE


def main():
    r=json.loads((HERE/'results.json').read_text());rows=r['racks'];x=np.arange(5)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(1,2,figsize=(12,4.6),layout='constrained')
    labels=['1 · SiC','2 · Al','3 · Al','4 · Al','5 · Al']
    ax[0].bar(x,[v['expansion_per_m_mm'] for v in rows],color=['#36778e']+['#b57735']*4)
    ax[0].set(xticks=x,xticklabels=labels,ylabel='Free growth per metre of sheet (mm)',title='Accommodate thermal expansion at the mounts')
    for i,v in enumerate(rows):ax[0].text(i,v['expansion_per_m_mm']+.08,f"{v['expansion_per_m_mm']:.2f}",ha='center')
    ax[0].set_ylim(0,5.8)
    ax[1].bar(x-.18,[-v['fully_restrained']['stress_Pa']/1e6 for v in rows],width=.36,label='Cold-frame elastic compression demand',color='#b45f49')
    ax[1].bar(x+.18,[v['elastic_plate_buckling']['stress_Pa']/1e6 for v in rows],width=.36,label='Ideal supported-edge buckling screen',color='#4a8495')
    ax[1].set(xticks=x,xticklabels=labels,ylabel='Stress scale (MPa, logarithmic)',yscale='log',title='No post-buckling or life qualification')
    ax[1].legend(loc='lower right',fontsize=8);ax[1].set_ylim(1,2200)
    for a in ax:a.grid(axis='y',alpha=.2);a.set_axisbelow(True)
    fig.suptitle('Rack support requirements from the 349.481-day conditional development case',fontsize=13)
    for ext in ('png','svg'):fig.savefig(HERE/('supports.'+ext),dpi=160,facecolor='white')
    p=HERE/'supports.svg';p.write_text('\n'.join(v.rstrip() for v in p.read_text().splitlines())+'\n')
    plt.close(fig)


if __name__=='__main__':main()
