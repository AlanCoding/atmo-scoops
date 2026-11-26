"""Local radial/axial section of the uncredited two-track trunk proposal."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

HERE=Path('investigations/fixed_stores')


def main():
    r=json.loads((HERE/'trunk_packing_results.json').read_text())
    fig,axes=plt.subplots(2,2,figsize=(11,6.5),layout='constrained')
    colors=dict(supply='#2374ab',return_='#d76828')
    for ax,row in zip(axes.flat,r['racks']):
        for ring in row['rings']:
            key='supply' if ring['service']=='supply' else 'return_'
            ax.add_patch(Circle((ring['center_x_m']*1000,(ring['center_radius_m']-row['bore_radius_m'])*1000),
                ring['tube_outer_radius_m']*1000,facecolor=colors[key],edgecolor='white',alpha=.85))
            if ring['row']==1:
                ax.text(ring['center_x_m']*1000,(ring['center_radius_m']-row['bore_radius_m'])*1000,
                    ring['service'].capitalize(),ha='center',va='center',color='white',fontsize=8)
        ax.axhline(0,color='black',lw=1)
        ax.text(-25,-12,'Gas bore below this line',fontsize=8,va='center')
        xmax=max(x['center_x_m']+x['tube_outer_radius_m'] for x in row['rings'])*1000
        ymax=(row['required_outer_radius_m']-row['bore_radius_m'])*1000
        ax.set(xlim=(-35,xmax+10),ylim=(-20,ymax+15),aspect='equal',
            xlabel='Local axial position (mm)',ylabel='Outside bore (mm)',
            title=f"Rack {row['rack']}: minimum ring clearance {row['minimum_ring_surface_clearance_m']*1000:.1f} mm")
        ax.grid(alpha=.15)
    fig.suptitle('Two radial trunk tracks — ring clearance only\nStems, pressure penetrations and surrounding equipment remain unresolved',fontsize=12)
    for ext in ('png','svg'):fig.savefig(HERE/f'trunk_packing.{ext}',dpi=150)
    svg=HERE/'trunk_packing.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    plt.close(fig)


if __name__=='__main__':main()
