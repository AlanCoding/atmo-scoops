"""Package/endpoint screen for the added coolant loops; not a deployment design."""
import copy,math
from investigations.packaged_geometry.build import component_packages
from investigations.packaged_geometry.geometry import allocate,collision_report,radial_bounds

def check(cfg,h,*,include_boxes=False):
    d=cfg['design'];c=cfg['capabilities'];p=h['stage_packing'];bay=p['coast_machinery_bay'];zs=h['fixed_ammonia']['banks']
    fake=copy.deepcopy(h)
    rear=h['geometry'][4]['deployed_physical_m2']*c['rack_mechanism_kg_m2']/c['machinery_kg_m3']
    fake['stage_packing']['aft_packages_m3']['machines']+=rear+h['masses_kg']['coast_compressors']/c['machinery_kg_m3']
    old=component_packages(dict(inputs=cfg,hardware=fake))
    coast=[z for z in old if z['name']=='coast_compressors']
    annular=[z for z in old if z['name'] not in ('coast_compressors','receiver_rack_mechanism')]
    extra=[];module_count=[];envelope_extra=0.
    # Split the constant-pressure compensation volume into small spherical
    # modules. Pressure-controlled thin-wall mass is proportional to PV and is
    # unchanged by subdivision; all modules remain above minimum wall gauge.
    for j,z in enumerate(zs):
        n=math.ceil(z['reservoir_m3']/(4*math.pi*.28**3/3));r=(3*z['reservoir_m3']/(4*math.pi*n))**(1/3)
        wall=max(.002,1.5*8e6*r/(2*100e6));side=2*(r+wall)
        raw=z['reservoir_m3']+z['reservoir_kg']/2700
        dimensions=[math.ceil(n/2)*side,side,2*side]
        envelope_extra+=math.prod(dimensions)-raw;module_count.append(n)
        extra.append(dict(name=f'cold_radiator_{j+2}',volume_m3=.02*z['radiator_m2'],mass_kg=0.,deployed_area_m2=z['radiator_m2']))
        extra.append(dict(name=f'compensator_{j+2}',volume_m3=math.prod(dimensions),mass_kg=0.,dimensions_m=dimensions))
        extra.append(dict(name=f'coolant_service_{j+2}',volume_m3=z['package_m3']-.02*z['radiator_m2']-raw,mass_kg=0.))
    packages=extra+annular
    boxes,slots=allocate(packages,start=p['receiver_start_m']+c['head_depth_m']+h['geometry'][4]['installed_rack_depth_m']+.2,
        end=p['receiver_end_m']-c['head_depth_m'],inner_radius=p['receiver_radius_m']+.02,outer_radius=d['bore_m']/2-.02,
        radial_center=p['receiver_radius_m']+.04+.65/2,radial_size=.65,tangent_size=1.35,axial_pitch=5.,axial_size=4.9,around=15)
    for i,z in enumerate(coast):
        angle=2*math.pi*i/len(coast);length=z['dimensions_m'][0]
        b=dict(id=f'coast_{i}',component='coast_compressors',center_m=[bay['start_m']+bay['end_clearance_m']+length/2,2.5*math.cos(angle),2.5*math.sin(angle)],size_m=z['dimensions_m'],angle_rad=angle)
        lo,hi=radial_bounds(b)
        if lo<bay['duct_radius_m']+bay['duct_wall_m']+.05 or hi>d['bore_m']/2-.05:raise ValueError('Coast module interference')
        boxes.append(b)
    collisions=collision_report(boxes)
    if collisions['collisions']:raise ValueError('Stowed package collision')
    def route(b,x,y):
        target=0 if y>0 else math.pi
        da=abs(math.atan2(math.sin(b['angle_rad']-target),math.cos(b['angle_rad']-target)))
        return 6-math.hypot(*b['center_m'][1:])+abs(b['center_m'][0]-x)+6*da+abs(y)-6
    root=p['receiver_start_m'];side=math.sqrt(d['solar_area_m2']);solar=[b for b in boxes if b['component']=='solar'];gap=100. if h['fixed_ammonia']['spec'].get('shared_radiator',False) else 80.
    widths=[sum(b['deployed_area_m2'] for b in solar[k::2])/side for k in (0,1)];travels=[]
    for k,sign in ((0,1),(1,-1)):
        group=solar[k::2];total=sum(b['deployed_area_m2'] for b in group);cum=0.
        for b in group:
            travels.append(route(b,root+side*(cum+b['deployed_area_m2']/2)/total,sign*gap));cum+=b['deployed_area_m2']
    if h['fixed_ammonia']['spec'].get('shared_radiator',False):
        spec=h['fixed_ammonia']['spec'];cold_area=sum(z['radiator_m2'] for z in zs)
        total=d['warm_radiator_m2']+cold_area;span=math.sqrt(total);left=30.;bottom=8.
        width=cold_area/span;zones=[];y=bottom;trunks=[]
        for j,z in enumerate(zs):
            height=z['radiator_m2']/width
            zones.append(dict(component=f'cold_radiator_{j+2}',x_m=[left,left+width],y_m=[y,y+height]))
            source=p['stages'][j+1]['rack_start_m'] if j<3 else root+c['head_depth_m']
            # Route to the farthest zone corner, including local manifold allowance.
            trunks.append(max(abs(source-x) for x in (left,left+width))+y+height+20)
            y+=height
        zones.append(dict(component='warm_radiator',x_m=[left+width,left+span],y_m=[bottom,bottom+span]))
        if bottom+span>gap:raise ValueError('Shared radiator intersects solar projection')
        zone_map={z['component']:z for z in zones};carriers=[]
        for b in boxes:
            if b['component'] in zone_map:
                z=zone_map[b['component']]
                carriers.append(max(route(b,x,y) for x in z['x_m'] for y in z['y_m']))
        checks=dict(solar=max(travels),shared_radiator=max(carriers),coolant_trunk=max(trunks))
        paid=dict(solar=side*c['solar_clearance_lengths'],shared_radiator=spec['radiator_clearance_m'],coolant_trunk=spec['trunk_one_way_m'])
        if any(checks[k]>paid[k] for k in checks):raise ValueError(f'Unpaid shared route: {checks} vs {paid}')
        result=dict(slots=slots,collision=collisions,compensator_modules=module_count,compensator_extra_envelope_m3=envelope_extra,
            utilization_with_envelopes=(p['aft_required_m3']+envelope_extra/c['fill_fraction'])/p['aft_displacement_m3'],
            routes_m=checks,paid_m=paid,solar_inner_edge_m=gap,cold_rectangles=[],
            shared_rectangle=dict(x_m=[left,left+span],y_m=[bottom,bottom+span],physical_m2=total,zones=zones),
            assumptions='One coplanar radiator assembly with thermally isolated internal zones. Nonoverlapping endpoint envelopes, not a qualified support or deployment mechanism.')
        if include_boxes:result['boxes']=boxes
        return result
    rs=math.sqrt(d['warm_radiator_m2']/2);rad=[b for b in boxes if b['component']=='warm_radiator']
    warm=[route(b,root+rs/2,(-1 if i%2 else 1)*(gap+max(widths)+15+rs/2)) for i,b in enumerate(rad)]
    cold=[];trunks=[];rectangles=[]
    for j,z in enumerate(zs):
        a=math.sqrt(z['radiator_m2']);x=root+20+(j//2)*40;y=(1 if j%2==0 else -1)*(8+a/2)
        if 8+a>=gap:raise ValueError('Cold radiator overlaps solar wing')
        if a>=40:raise ValueError('Cold radiator axial patches overlap')
        group=[b for b in boxes if b['component']==f'cold_radiator_{j+2}']
        cold.extend(route(b,x,y) for b in group)
        source_x=p['stages'][j+1]['rack_start_m'] if j<3 else root+c['head_depth_m']
        trunks.append(abs(source_x-x)+abs(y)+20) # includes header routing/circumferential allowance
        rectangles.append(dict(bank=j+2,x_m=[x-a/2,x+a/2],y_m=sorted([y-a/2,y+a/2])))
    spec=h['fixed_ammonia']['spec']
    checks=dict(solar=max(travels),warm=max(warm),cold=max(cold),coolant_trunk=max(trunks))
    paid=dict(solar=side*c['solar_clearance_lengths'],warm=d['radiator_clearance_m'],cold=spec['radiator_clearance_m'],coolant_trunk=spec['trunk_one_way_m'])
    if any(checks[k]>paid[k] for k in checks):raise ValueError(f'Unpaid deployment/line route: {checks} vs {paid}')
    result=dict(slots=slots,collision=collisions,compensator_modules=module_count,compensator_extra_envelope_m3=envelope_extra,
        utilization_with_envelopes=(p['aft_required_m3']+envelope_extra/c['fill_fraction'])/p['aft_displacement_m3'],routes_m=checks,paid_m=paid,cold_rectangles=rectangles,solar_inner_edge_m=gap,
        assumptions='Zero-thickness unshadowed endpoint planes, subdivided pressure compensators in two-column axial packs; no dynamic deployment or manufactured fin/header/drive qualification. Added package mass placement is not a CM model.')

    if include_boxes:result["boxes"]=boxes
    return result
