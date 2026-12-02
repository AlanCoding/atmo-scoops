"""Render calculated cooldown and the two different conduction geometries."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle
from .run import HERE

def main():
    r=json.loads((HERE/'results.json').read_text())
    plt.rcParams.update({'font.size':10,'svg.fonttype':'none'})
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    ax=axes[0]
    for kind,color in [('strip','#216b9b'),('disk','#b65c1d')]:
        rows=[z for z in r['cases'] if z['kind']==kind]
        x=[100*z['reach_m'] for z in rows]
        for field,style,label in [('ideal_minutes','--','ideal cold root'),('finite_root_minutes','-','finite joint + film')]:
            ax.plot(x,[z[field] for z in rows],style,color=color,label=f'{kind}: {label}')
    ax.axhline(r['recovery_seconds']/60,color='#444',ls=':',label='Current recovery window')
    ax.set(xlabel='Metal reach from tube surface (cm)',ylabel='Minutes until hottest tip reaches 300 K',ylim=(0,300))
    ax.legend(fontsize=8);ax.grid(alpha=.2)
    ax=axes[1]
    rows=r['root_sensitivity']
    for hf,hc,label in [(1000,10000,'Finite joint; film 1,000 W/m²K'),(3000,10000,'Finite joint; film 3,000 W/m²K'),(1000,1e8,'Nearly ideal joint; film 1,000 W/m²K'),(3000,1e8,'Nearly ideal joint; film 3,000 W/m²K')]:
        z=[z for z in rows if z['fluid_h_W_m2_K']==hf and z['contact_h_W_m2_K']==hc]
        ax.plot([100*v['reach_m'] for v in z],[v['minutes'] for v in z],'o-',label=label)
    ax.axhline(r['recovery_seconds']/60,color='#444',ls=':')
    ax.set(xlabel='Circular-fin reach from tube (cm)',ylabel='Minutes to 300 K',title='The root connection matters')
    ax.legend(fontsize=8);ax.grid(alpha=.2)
    fig.suptitle('Coast conduction screen — aluminum initially 550 K, coolant held at 290 K')
    for ext in ('svg','png'):fig.savefig(HERE/f'cooldown.{ext}',dpi=160)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained')
    for ax in axes:ax.set_aspect('equal');ax.set_xlim(-1.45,1.45);ax.set_ylim(-1.4,1.4);ax.axis('off')
    ax=axes[0]
    for angle in (0,90,180,270):
        from matplotlib.transforms import Affine2D
        rect=Rectangle((.12,-.035),.95,.07,color='#b4c4cd',ec='#526575',transform=Affine2D().rotate_deg(angle)+ax.transData);ax.add_patch(rect)
    ax.add_patch(Circle((0,0),.14,color='#4f899e'));ax.add_patch(Circle((0,0),.085,color='#b7e3f5'))
    ax.annotate('reach ℓ',xy=(1.07,.15),xytext=(.14,.15),arrowprops=dict(arrowstyle='<->'),va='center')
    ax.set_title('Longitudinal fins: tube cross-section')
    ax.text(0,-1.25,'Tube and gas run into the page.\nStraight conduction; sparse four-fin example.',ha='center',va='center')
    ax=axes[1];ax.add_patch(Circle((0,0),1.05,color='#d5dde1',ec='#526575'))
    ax.add_patch(Circle((0,0),.14,color='#4f899e'));ax.add_patch(Circle((0,0),.085,color='#b7e3f5'))
    for angle in np.linspace(0,2*np.pi,8,endpoint=False):
        a=np.array([np.cos(angle),np.sin(angle)])
        ax.annotate('',xy=.2*a,xytext=.88*a,arrowprops=dict(arrowstyle='->',color='#b65c1d'))
    ax.text(0,1.25,'Heat converges through the narrow root',ha='center',fontsize=9)
    ax.set_title('Circular fins: view along tube')
    ax.text(0,-1.25,'Repeated disks, with gas parallel to their faces.\nTube crosses the gas; root spreading is included.',ha='center',va='center')
    fig.suptitle('Two interpretations of “fins around a pipe” — schematic, not to scale')
    for ext in ('svg','png'):fig.savefig(HERE/f'geometry.{ext}',dpi=160)

if __name__=='__main__':main()
