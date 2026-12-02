"""Equal-axis coast view and stowed envelope projection of the accepted candidate."""
import argparse, json, math, os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('.local-artifacts/mpl-cache').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from atmo_scoops.transient.ammonia_fins import FinLoop
from .run import HERE,build
from .layout import check
from .publication import register


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',default='shared_tight10');parser.add_argument('--release',action='store_true');args=parser.parse_args()
    source=HERE/'cycles'/f'{args.source}.json'
    record=json.loads(source.read_text())
    cfg,h,_=build(record['x'],FinLoop(**record['loop']),nodes=record['nodes'],allocation=record['allocation'])
    d=cfg['design'];p=h['stage_packing'];layout=check(cfg,h,include_boxes=True);boxes=layout.pop('boxes')
    mass_register,_=register(cfg,h,boxes)
    shared='shared_rectangle' in layout;stem='shared_scale' if shared else 'deployed_scale'
    S=math.sqrt(d['solar_area_m2']);root=p['receiver_start_m'];gap=layout['solar_inner_edge_m']
    solar=[b for b in boxes if b['component']=='solar']
    widths=[sum(b['deployed_area_m2'] for b in solar[k::2])/S for k in (0,1)]
    warm_side=math.sqrt(d['warm_radiator_m2']/2)
    sic_area=h['geometry'][0]['deployed_physical_m2'];sic_side=math.sqrt(sic_area)
    plt.rcParams.update({'svg.fonttype':'none','font.size':10})
    fig=plt.figure(figsize=(13,12),layout='constrained');gs=fig.add_gridspec(3,1,height_ratios=[8.3,1.25,1.45])
    ax=fig.add_subplot(gs[0]);ax.set_aspect('equal')
    def rect(ax,x,y,w,h,color,edge='#41515c',alpha=1):
        ax.add_patch(Rectangle((x,y),w,h,facecolor=color,edgecolor=edge,lw=.8,alpha=alpha))
    def link(x0,y0,x1,y1,color):ax.plot([x0,x1],[y0,y1],ls='--',lw=.9,color=color)
    for sign,width in zip((1,-1),widths):
        y=gap if sign>0 else -gap-width
        rect(ax,root,y,S,width,'#f6d982')
        ax.text(root+S/2,y+width/2,f'Solar wing\n{S:.1f} × {width:.1f} m',ha='center',va='center',fontsize=12,color='#59420a')
        group=solar[0::2] if sign>0 else solar[1::2]
        storage=sum(b['center_m'][0]*b['volume_m3'] for b in group)/sum(b['volume_m3'] for b in group)
        link(storage,sign*4.5,root+S/2,sign*gap,'#9b760e')
        if not shared:
            wy=gap+max(widths)+15 if sign>0 else -gap-max(widths)-15-warm_side
            rect(ax,root,wy,warm_side,warm_side,'#dda47d')
            group=[b for b in boxes if b['component']=='warm_radiator']
            store=sum(b['center_m'][0]*b['volume_m3'] for b in group)/sum(b['volume_m3'] for b in group)
            link(store,sign*4.5,root+warm_side/2,wy if sign>0 else wy+warm_side,'#aa6537')
            ax.text(root+warm_side+10,wy+warm_side/2,f'Plant / vehicle radiator\n{warm_side:.1f} m square',va='center',fontsize=10)
    rect(ax,0,-4.5,h['length_m'],9,'#dce6eb')
    rect(ax,p['receiver_start_m'],-p['receiver_radius_m'],p['receiver_end_m']-p['receiver_start_m'],2*p['receiver_radius_m'],'#a4c9de')
    rect(ax,p['reserve_start_m'],-d['bore_m']/2,p['reserve_end_m']-p['reserve_start_m'],d['bore_m'],'#b1c7a0')
    if shared:
        zone=layout['shared_rectangle'];xa,xb=zone['x_m'];ya,yb=zone['y_m']
        rect(ax,xa,ya,xb-xa,yb-ya,'#dda47d')
        link(root,4.5,(xa+xb)/2,ya,'#aa6537')
        ax.annotate(f'Shared radiator\n{xb-xa:.1f} × {yb-ya:.1f} m · {zone["physical_m2"]:,.0f} m²',
            xy=(xb,(ya+yb)/2),xytext=(185,48),va='center',fontsize=10,
            arrowprops={'arrowstyle':'-','color':'#995027'},color='#773e21',bbox={'facecolor':'white','edgecolor':'none','alpha':.95,'pad':3})
    else:
        for z in layout['cold_rectangles']:
            xa,xb=z['x_m'];ya,yb=z['y_m'];rect(ax,xa,ya,xb-xa,yb-ya,'#76c1bd')
            bank=z['bank'];sx=p['stages'][bank-1]['rack_start_m'] if bank<5 else root+cfg['capabilities']['head_depth_m']
            link(sx,0,(xa+xb)/2,ya if ya>0 else yb,'#29736e')
    # Same physical emitting-sheet area as the cycle; spatial arrangement is
    # illustrative, not a new motion/support qualification or timing credit.
    rect(ax,-sic_side,-sic_side/2,sic_side,sic_side,'#667b92')
    link(p['stages'][0]['rack_start_m'],0,0,0,'#3e5268')
    ax.text(-sic_side/2,0,f'SiC\n{sic_side:.1f} ×\n{sic_side:.1f} m',ha='center',va='center',color='white',fontsize=9)
    if not shared:ax.annotate('Four ammonia radiator patches\n915 m² total; fixed fins stay inside',xy=(95,18),xytext=(190,43),arrowprops={'arrowstyle':'-','color':'#29736e'},color='#245b57',fontsize=9)
    ax.annotate('540 m hull · 9 m diameter',xy=(425,0),xytext=(420,-44),ha='center',arrowprops={'arrowstyle':'-','color':'#41515c'})
    ax.annotate('Tail reboost hardware\n(envelope not resolved)',xy=(540,0),xytext=(515,-78),ha='center',fontsize=9,arrowprops={'arrowstyle':'-','color':'#41515c'})
    ax.annotate('Mouth',(0,0),(-35,65),ha='center',fontsize=9,arrowprops={'arrowstyle':'-','color':'#41515c'})
    ax.set_xlim(-115,620);ax.set_ylim(-435,435);ax.set_xlabel('Axial position from mouth (m)');ax.set_ylabel('Transverse distance (m)')
    ax.grid(alpha=.15);ax.set_title(('Three deployed systems — SiC, solar, shared radiator' if shared else 'Ammonia-fin candidate — coast deployment')+'\nEqual x/y scale; dashed connections show origins, not engineered supports',fontsize=13)
    ax=fig.add_subplot(gs[1]);ax.set_aspect('equal');rect(ax,0,-4.5,540,9,'#f2f5f7')
    rect(ax,root,-p['receiver_radius_m'],p['receiver_end_m']-root,2*p['receiver_radius_m'],'#a4c9de')
    rect(ax,p['reserve_start_m'],-d['bore_m']/2,540-p['reserve_start_m'],d['bore_m'],'#b1c7a0')
    colors={'solar':'#e8bc4f','warm_radiator':'#dda47d','coast_compressors':'#a88bbe'}
    for b in boxes:
        x=b['center_m'][0];L=b['size_m'][0]
        if b['component']=='coast_compressors':rect(ax,x-L/2,-4,L,8,colors[b['component']]);continue
        color=colors.get(b['component'],'#dda47d' if shared and b['component'].startswith('cold_radiator') else '#76c1bd' if b['component'].startswith('cold_radiator') else '#b0b6bc')
        rect(ax,x-L/2,p['receiver_radius_m'],L,.65,color,edge=color)
    for s in p['stages']:
        rect(ax,s['rack_start_m'],-d['bore_m']/2,s['rack_end_m']-s['rack_start_m'],d['bore_m'],'#667b92' if s['stage']==1 else '#76c1bd')
    for text,x,y in [('SiC / fixed fins',23,23),('Annular equipment',170,23),('Valve-only thrust reserve',420,23)]:
        ax.annotate(text,(x,4),(x,y),ha='center',arrowprops={'arrowstyle':'-','color':'#41515c'},fontsize=9)
    cm=mass_register['dry_center_m'];ax.plot(cm,0,'o',ms=4,color='#b94b27');ax.annotate(f'Stowed dry CM {cm:.1f} m',xy=(cm,0),xytext=(cm,-18),ha='center',fontsize=9,color='#b94b27',arrowprops={'arrowstyle':'-','color':'#b94b27'})
    ax.set_xlim(-15,555);ax.set_ylim(-25,32);ax.set_yticks([]);ax.set_xlabel('Axial position (m)');ax.set_title('Stowed axial projection — actual diameter; annular sectors overlap in projection',fontsize=10)
    ax=fig.add_subplot(gs[2]);ax.axis('off')
    ax.text(.01,.93,f'Validated cycle: {record["operating_payoff_days"]:.2f} days · 9 m × 540 m · perigee {d["perigee_km"]:.2f} km · apogee {d["apogee_km"]:,.0f} km',fontsize=11,va='top')
    area_text=(f'shared radiator {h["shared_radiator"]["physical_m2"]:,.0f} m²' if shared else f'plant radiators {d["warm_radiator_m2"]:,.0f} m² · ammonia radiators 915 m²')
    ax.text(.01,.65,f'Physical areas: solar {d["solar_area_m2"]:,.0f} m² · {area_text} · SiC {sic_area:,.0f} m²',fontsize=10,va='top')
    ax.text(.01,.40,f'Stowed check: {layout["slots"]["used_slots"]} / {layout["slots"]["available_slots"]} annular cells; {layout["utilization_with_envelopes"]:.1%} of volume allowance; no tested box overlaps.\nSiC square is an area-equivalent display; extraction, supports, plume clearance and full deployment are not qualified.',fontsize=10,va='top',linespacing=1.6)
    output=Path('docs/images/v1_0_2_scale') if args.release else HERE/stem
    for ext in ('svg','png'):fig.savefig(output.with_suffix('.'+ext),dpi=140)
    plt.close(fig)
    svg=output.with_suffix('.svg');svg.write_text('\n'.join(s.rstrip() for s in svg.read_text().splitlines())+'\n')
    groups=[]
    for name in dict.fromkeys(b['component'] for b in boxes):
        z=[b for b in boxes if b['component']==name]
        groups.append(dict(component=name,package_m3=sum(b.get('volume_m3',math.prod(b['size_m'])) for b in z),axial_range_m=[min(b['center_m'][0]-b['size_m'][0]/2 for b in z),max(b['center_m'][0]+b['size_m'][0]/2 for b in z)]))
    (HERE/('release_scale_summary.json' if args.release else f'{stem}_summary.json')).write_text(json.dumps(dict(source=str(source),solar_wing_widths_m=widths,solar_axial_m=S,warm_half_side_m=warm_side,SiC_square_equivalent_m=sic_side,groups=groups,layout=layout),indent=2)+'\n')

if __name__=='__main__':main()
