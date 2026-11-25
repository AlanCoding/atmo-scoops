"""Render the explicit envelope candidate and its rejected deployment topology."""
import json,math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon
from .geometry import corners

HERE=Path(__file__).resolve().parent


def main():
    r=json.loads((HERE/'layout.json').read_text());g=r['geometry'];p=g['receiver'];boxes=r['boxes']
    colors={'solar':'#86b6d9','battery':'#8e95ba','warm_store':'#cf8c71',
            'warm_radiator':'#81bfb4','liquid_tanks':'#c9e8ee'}
    color=lambda b:colors.get(b['component'],'#ae9dc7')
    fig=plt.figure(figsize=(13,9));gs=fig.add_gridspec(2,2,height_ratios=[.85,1.35])
    ax=fig.add_subplot(gs[0,:]);cross=fig.add_subplot(gs[1,0]);fan=fig.add_subplot(gs[1,1])
    ax.add_patch(Rectangle((0,-g['outside_radius_m']),g['length_m'],2*g['outside_radius_m'],fill=False,lw=1.8))
    ax.add_patch(Rectangle((p['receiver_start_m'],-p['receiver_radius_m']),p['receiver_end_m']-p['receiver_start_m'],2*p['receiver_radius_m'],facecolor='#e8f3f7',edgecolor='#496775'))
    ax.add_patch(Rectangle((p['reserve_start_m'],-g['bore_radius_m']),p['reserve_end_m']-p['reserve_start_m'],2*g['bore_radius_m'],facecolor='#d3e6ef',edgecolor='#496775'))
    for s in p['stages']:
        ax.add_patch(Rectangle((s['rack_start_m'],-15),s['rack_end_m']-s['rack_start_m'],30,facecolor='#d59647'))
        ax.add_patch(Rectangle((s['compressor_start_m'],-15),s['compressor_end_m']-s['compressor_start_m'],30,facecolor='#b5a5c9'))
    for b in boxes:
        v=corners(b);ax.add_patch(Rectangle((v[:,0].min(),v[:,1].min()),np.ptp(v[:,0]),np.ptp(v[:,1]),facecolor=color(b),edgecolor='none',alpha=.25))
    ax.text(116,0,'Main receiver',ha='center',va='center');ax.text(263,0,'Propulsion reserve',ha='center',va='center')
    cm=r['mass']['center_m'][0];ax.scatter([cm],[-23],marker='v',s=80,color='#a34135')
    ax.text(cm,-30,f'Illustrative dry CM {cm:.1f} m',ha='center',fontsize=10)
    ax.annotate('Mouth',xy=(0,0),xytext=(-25,26),arrowprops=dict(arrowstyle='->'))
    ax.text(60,23,'Machinery / battery cells',fontsize=10);ax.text(143,23,'Solar storage',fontsize=10)
    ax.text(320,0,'Tail heads\nnot packaged',ha='left',va='center',fontsize=10)
    ax.set(xlim=(-25,355),ylim=(-39,39),xlabel='Axial distance from mouth, m',yticks=[])
    ax.set_aspect('equal');ax.set_title('Stowed candidate: actual charged envelopes; heads shown as bounding barrels')
    for rr in (g['bore_radius_m'],p['receiver_radius_m']):cross.add_patch(Circle((0,0),rr,fill=False,color='#496775'))
    row=max(b['axial_row'] for b in boxes if b['component']=='solar')-1
    selected=[b for b in boxes if b['axial_row']==row]
    for b in selected:
        v=corners(b)[[0,2,3,1],1:];cross.add_patch(Polygon(v,facecolor=color(b),edgecolor='white',lw=.5))
    cross.text(0,0,'Receiver\nR = 13.013 m',ha='center',va='center')
    cross.set(aspect='equal',xlim=(-17,17),ylim=(-17,17),xlabel='y, m',ylabel='z, m',title='50 separate 1.65 × 1.65 m package cells')
    for b in selected:
        if b['component']!='solar':continue
        angle=b['angle_rad'];end=16+b['deployed_area_m2']/b['size_m'][0]
        fan.plot(np.array([16,end])*math.cos(angle),np.array([16,end])*math.sin(angle),color='#4c8dbd',lw=1.1)
    fan.add_patch(Circle((0,0),g['outside_radius_m'],facecolor='#777777'))
    fan.annotate('Sunlight',xy=(-220,300),xytext=(-465,300),arrowprops=dict(arrowstyle='->',color='#aa7b22'),color='#805d1e')
    fan.set(aspect='equal',xlim=(-480,480),ylim=(-460,460),xlabel='y, m',ylabel='z, m',title='Rejected radial fan: strong mutual shadowing')
    fan.text(0,-443,'Only 4.1–4.3% of total solar area projects unobstructed',ha='center',fontsize=10)
    fig.suptitle('Packaging study • corrected development hardware, not published v1.0.1',fontsize=16)
    fig.text(.5,.015,'No deployment, thermal, support or lifetime qualification. The radial solar fan does not earn modeled power.',ha='center',fontsize=10)
    fig.tight_layout(rect=(0,.04,1,.95))
    for suffix in ('png','svg'):fig.savefig(HERE/f'packaging.{suffix}',dpi=160)
    svg=HERE/'packaging.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    lines=['# Allocated package and mass register','','Generated from `layout.json`; envelopes are not selected manufactured modules.','',
           '| Package | Volume m³ | Mass t | x range m | Packages |','|---|---:|---:|---:|---:|']
    for name in dict.fromkeys(z['name'] for z in r['packages']):
        items=[z for z in r['packages'] if z['name']==name];group=[b for b in boxes if b['component']==name]
        x0=min(b['center_m'][0]-b['size_m'][0]/2 for b in group);x1=max(b['center_m'][0]+b['size_m'][0]/2 for b in group)
        lines.append(f"| {name} | {sum(z['volume_m3'] for z in items):,.3f} | {sum(z['mass_kg'] for z in items)/1000:,.3f} | {x0:.3f}–{x1:.3f} | {len(group)} |")
    lines+=['','Gas tanks are separate from these equipment packages. The 10 m³ gas-reserve-system entry is valve/feed equipment; it does not represent the 74,316 m³ propulsion tank. Rack pores are already chamber gas, not additional package volume.','',
            'The 47 coast modules retain their actual 7.27–8.51 m calculated lengths and occupy two axial cell positions each. Other package subdivision remains a declared layout assumption.','',
            f"Dry CM = {r['mass']['center_m']} m; margin is distributed proportionally. Inertia about CM, kg m²:",'','```',str(r['mass']['inertia_about_CM_kg_m2']),'```']
    (HERE/'REGISTER.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':main()
