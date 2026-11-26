"""Visualize the prescribed-history module contour, not a qualified rotor CAD."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    r=json.loads(Path('investigations/compressor_map/contour_results.json').read_text())
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for b,ax in zip(r['banks'],axes.flat):
        rows=b['contoured']['rows'];depth=np.r_[0,np.cumsum([x['bank_length_m'] for x in rows])]
        tip=b['original']['module_diameter_m']/2
        hub=np.array([x['hub_tip_ratio'] for x in rows]+[rows[-1]['hub_tip_ratio']])*tip
        ax.fill_between(depth,hub,tip,step='post',color='#b6dcee',label='Gas annulus')
        ax.fill_between(depth,-tip,-hub,step='post',color='#b6dcee')
        ax.fill_between(depth,-hub,hub,step='post',color='#777b82',label='Rising hub envelope')
        ax.axhline(tip,color='black');ax.axhline(-tip,color='black')
        ax.plot(depth,depth*0,ls='--',lw=.8,color='white')
        ax.set(title=f'Bank {b["block"]}: {len(rows)} rows, fixed casing and shaft speed',
            xlabel='Axial coordinate within one module (m)',ylabel='Radial coordinate (m)',ylim=(-.28,.28))
        ax.text(.98,.04,f'Outlet annulus ≈ {100*b["envelope"]["area_fraction"][-1]:.1f}% of inlet',
            transform=ax.transAxes,ha='right',fontsize=9,bbox=dict(facecolor='white',edgecolor='none',alpha=.8))
        ax.grid(alpha=.15);ax.legend(loc='upper right',fontsize=7)
    fig.suptitle('Compressor row-envelope screen — modules repeated in parallel\nRadial and axial scales differ; blades, disks and bearings are not drawn')
    fig.savefig('investigations/compressor_map/contour.png',dpi=150);plt.close(fig)


if __name__=='__main__':main()
