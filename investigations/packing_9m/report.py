"""Compact register and scaled package views for the constrained candidate."""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon
from .run import HERE,build
from .layout import construct
from .deployment import endpoints
from investigations.packaged_geometry.geometry import corners
from investigations.packaged_geometry.build import write_obj

COLORS={'solar':'#edbd3f','warm_radiator':'#cc7a49','coast_compressors':'#8b719d','battery':'#719778','warm_store':'#86bbc7'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,default=HERE/'deployment_selected.json');args=parser.parse_args()
    source=args.source;r=json.loads(source.read_text());cfg,h=build(r['x']);p=h['stage_packing'];d=cfg['design'];c=cfg['capabilities']
    layout=construct(cfg,h);boxes=layout.pop('boxes');layout['deployment']=endpoints(cfg,h,boxes)
    local=Path('.local-artifacts/packing_9m');local.mkdir(parents=True,exist_ok=True)
    (local/'layout.json').write_text(json.dumps(dict(**layout,boxes=boxes),indent=2)+'\n');write_obj(boxes,local/'packages.obj')
    groups=[]
    for name in dict.fromkeys(b['component'] for b in boxes):
        z=[b for b in boxes if b['component']==name]
        groups.append(dict(component=name,boxes=len(z),volume_m3=sum(b['volume_m3'] for b in z),mass_kg=sum(b['mass_kg'] for b in z),
                          axial_range_m=[min(b['center_m'][0]-b['size_m'][0]/2 for b in z),max(b['center_m'][0]+b['size_m'][0]/2 for b in z)]))
    layout.update(groups=groups,source=str(source.relative_to(Path.cwd())) if source.is_relative_to(Path.cwd()) else str(source),
                  source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),box_count=len(boxes),
                  status='Stowed envelope candidate. Manufactured dimensions, drives, supports and deployed routing remain unqualified.')
    (HERE/'layout_summary.json').write_text(json.dumps(layout,indent=2)+'\n')
    plt.rcParams.update({'font.size':10,'svg.fonttype':'none'})
    fig=plt.figure(figsize=(13,8),layout='constrained');grid=fig.add_gridspec(2,3,height_ratios=[.8,1.4])
    ax=fig.add_subplot(grid[0,:]);ax.set_aspect('equal');L=h['length_m'];rad=h['outside_m']/2
    ax.add_patch(Rectangle((0,-rad),L,2*rad,fc='#f3f5f7',ec='#3c4955'))
    for s in p['stages']:
        ax.add_patch(Rectangle((s['rack_start_m'],-d['bore_m']/2),s['rack_end_m']-s['rack_start_m'],d['bore_m'],fc='#587d88'))
        ax.add_patch(Rectangle((s['compressor_start_m'],-d['bore_m']/2),s['compressor_end_m']-s['compressor_start_m'],d['bore_m'],fc='#8b719d'))
    bay=p['coast_machinery_bay'];ax.add_patch(Rectangle((bay['start_m'],-d['bore_m']/2),bay['length_m'],d['bore_m'],fc='#ad99b8'))
    for start,end,radius,color in [(p['receiver_start_m'],p['receiver_end_m'],p['receiver_radius_m'],'#b7dce8'),(p['reserve_start_m'],p['reserve_end_m'],d['bore_m']/2,'#d1dfc1')]:
        ax.add_patch(Rectangle((start,-radius),end-start,2*radius,fc=color,ec='#567887',lw=.7))
    for b in boxes:
        if b['component']=='coast_compressors':continue
        x,y,z=b['center_m'];sz=b['size_m']
        # Axial package strips above/below the receiver; cross-section below is exact.
        ax.add_patch(Rectangle((x-sz[0]/2,p['receiver_radius_m']),sz[0],.65,fc=COLORS.get(b['component'],'#a4abb3'),ec='none'))
    for text,x,y in [('Inlet / four dive banks',22,24),('Coast machinery bay',51,-28),('Main receiver + annular packages',180,24),('Valve-only thrust reserve',420,24)]:
        ax.annotate(text,(x,4 if y>0 else -4),(x,y),ha='center',arrowprops=dict(arrowstyle='-',color='#65727b'),fontsize=9)
    ax.set_xlim(-15,L+15);ax.set_ylim(-35,40);ax.set_xlabel('Axial position from mouth (m)');ax.set_yticks([])
    ax.set_title('9 m × 540 m development candidate — dimensions from the new constrained solution')
    for i,kind in enumerate(('coast','annulus')):
        ax=fig.add_subplot(grid[1,i]);ax.set_aspect('equal');bore=d['bore_m']/2
        ax.add_patch(Circle((0,0),bore,fc='#f7f8f9',ec='#3c4955'))
        if kind=='coast':
            radius=bay['duct_radius_m'];chosen=[b for b in boxes if b['component']=='coast_compressors'];label='Coast bay: six intact modules'
            ax.add_patch(Circle((0,0),radius,fc='#b7dce8',ec='#567887'));ax.text(0,0,'Gas\nduct',ha='center',va='center',fontsize=9)
        else:
            radius=p['receiver_radius_m'];chosen=[b for b in boxes if b['component']!='coast_compressors'][:15];label='Receiver section: 15 package sectors'
            ax.add_patch(Circle((0,0),radius,fc='#b7dce8',ec='#567887'));ax.text(0,0,f'Receiver\nr = {radius:.2f} m',ha='center',va='center')
        for b in chosen:
            # corners enumerates ±x,±radial,±tangential; order the rectangle.
            q=corners(b)[:4,1:][[0,1,3,2]]
            ax.add_patch(Polygon(q,fc=COLORS.get(b['component'],'#a4abb3'),ec='white',lw=.5))
        ax.set_xlim(-4.7,4.7);ax.set_ylim(-4.7,4.7);ax.set_xlabel('m');ax.set_ylabel('m');ax.set_title(label,fontsize=10)
    ax=fig.add_subplot(grid[1,2]);ax.axis('off')
    lines=[f"Bay length: {bay['length_m']:.2f} m",f"Transfer duct: {2*bay['duct_radius_m']:.2f} m diameter",f"Annulus thickness: {d['bore_m']/2-p['receiver_radius_m']:.2f} m",'Bulk-package cells: 0.65 × 1.35 m',f"Used slots: {layout['allocation']['used_slots']} / {layout['allocation']['available_slots']}",f"Envelope collisions: {len(layout['collision']['collisions'])}",f"Payoff: {r['operating_payoff_days']:.2f} days",f"Admission: {100*r['capture_fraction']:.4f}%",'', 'Still the deployable-cooler baseline.', 'Ammonia hardware is not credited.', 'Bulk packages are subdivided envelopes;', 'they are not manufactured-module designs.']
    ax.text(0,.95,'\n'.join(lines),va='top',linespacing=1.6,fontsize=10)
    for ext in ('svg','png'):fig.savefig(HERE/f'layout.{ext}',dpi=160)
    plt.close(fig)
    # Separate endpoint layout; carrier clearance is paid before exposure.
    fig,ax=plt.subplots(figsize=(10,8));ax.set_aspect('equal')
    S=math.sqrt(d['solar_area_m2']);root=p['receiver_start_m'];gap=10.
    widths=layout['deployment']['solar_wing_transverse_widths_m']
    for sign,width in ((1,widths[0]),(-1,widths[1])):
        y=gap if sign>0 else -gap-width
        ax.add_patch(Rectangle((root,y),S,width,fc='#f4d47e',ec='#99741b'))
        a=d['warm_radiator_m2']/2;side=math.sqrt(a)
        y=gap+max(widths)+15 if sign>0 else -gap-max(widths)-15-side
        ax.add_patch(Rectangle((root,y),side,side,fc='#daa17a',ec='#995027'))
        ax.plot([root+side/2]*2,[sign*4.5,sign*(gap+max(widths)+15)],'--',color='#9d6339',lw=1)
    ax.add_patch(Rectangle((0,-4.5),L,9,fc='#718b99',ec='#344a59'))
    sol=[b for b in boxes if b['component']=='solar'][::max(1,len(boxes)//20)]
    for b in sol:
        x=b['center_m'][0];ax.plot([x,x],[4.5,gap],color='#99741b',lw=.8)
    ax.text(root+S/2,S/4+gap,'Solar wing',ha='center');ax.text(root+S/2,-S/4-gap,'Solar wing',ha='center')
    ax.set(xlabel='Axial position (m)',ylabel='Transverse position (m)',title='Coast endpoint concept — solar / warm radiators only')
    ax.annotate('Warm radiators', (root+side/2,gap+max(widths)+15+side/2), (root+150,gap+max(widths)+15+side/2), arrowprops=dict(arrowstyle='->'),va='center')
    fig.text(.13,.015,'Coplanar surfaces avoid mutual projected overlap.\nRadiator transfer: 400 m at 10 m/s before unfolding; charged in cycle.\nCarrier collision avoidance and supports are not yet qualified.\nRack deployment is not shown.',fontsize=8,va='bottom')
    fig.tight_layout(rect=(0,.10,1,1))
    for ext in ('svg','png'):fig.savefig(HERE/f'deployment_concept.{ext}',dpi=160)

if __name__=='__main__':main()
