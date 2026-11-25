"""Build a discrete stowed-envelope candidate and reject a naive radial solar fan."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.robustness.run import SOURCE
from .geometry import allocate,collision_report,extraction_wedge,solar_projection,corners,box_inertia

HERE=Path(__file__).resolve().parent


def component_packages(r):
    h=r['hardware'];d=r['inputs']['design'];c=r['inputs']['capabilities']
    m=h['masses_kg'];p=h['stage_packing']['aft_packages_m3']
    items=[]
    for bank in h['coast_banks']:
        mass=bank['total_kg']/bank['modules'];volume=mass/c['machinery_kg_m3']
        length=bank['bank_length_m'];width=math.sqrt(volume/length)
        if width<bank['module_diameter_m']:raise ValueError('Coast module cannot fit its allotted cross section')
        for _ in range(bank['modules']):
            items.append(dict(name='coast_compressors',volume_m3=volume,mass_kg=mass,
                              dimensions_m=[length,width,width],
                              minimum_rotor_diameter_m=bank['module_diameter_m']))
    for name in ('refrigerator','external_exchangers','separator','bus','auxiliary'):
        items.append(dict(name=name,volume_m3=m[name]/c['machinery_kg_m3'],mass_kg=m[name]))
    rear_mechanism=h['geometry'][4]['deployed_physical_m2']*c['rack_mechanism_kg_m2']
    items.append(dict(name='receiver_rack_mechanism',volume_m3=rear_mechanism/c['machinery_kg_m3'],mass_kg=rear_mechanism))
    assert math.isclose(sum(i['volume_m3'] for i in items),p['machines'],abs_tol=1e-7)
    for name in ('battery','warm_store','liquid_tanks','gas_reserve_system','warm_radiator','solar'):
        area=d['solar_area_m2'] if name=='solar' else d['warm_radiator_m2'] if name=='warm_radiator' else 0.
        items.append(dict(name=name,volume_m3=p[name],mass_kg=m[name],deployed_area_m2=area))
    return items


def cylinder(name,mass,x0,x1,radius,*,shell=False,meaning='Envelope mass placement'):
    # Shell is a thin cylindrical approximation; curved heads are not resolved
    # for inertia. This is explicit, unlike an unexplained point mass.
    L=x1-x0
    I=np.diag([mass*radius**2*(1 if shell else .5),
               mass*(L*L/12+radius**2*(.5 if shell else .25)),
               mass*(L*L/12+radius**2*(.5 if shell else .25))])
    return dict(name=name,mass_kg=mass,center_m=[(x0+x1)/2,0.,0.],
                centroid_inertia_kg_m2=I.tolist(),x_range_m=[x0,x1],radius_m=radius,meaning=meaning)


def register(r,boxes):
    h=r['hardware'];d=r['inputs']['design'];c=r['inputs']['capabilities'];m=h['masses_kg'];p=h['stage_packing']
    components=[dict(name=b['id'],mass_kg=b['mass_kg'],center_m=b['center_m'],
                     centroid_inertia_kg_m2=box_inertia(b).tolist(),meaning=b['meaning']) for b in boxes]
    for i,(s,g,b) in enumerate(zip(p['stages'],h['geometry'],h['banks'])):
        components.extend([
            cylinder(f'rack_{i+1}',g['mass_kg'],s['rack_start_m'],s['rack_end_m'],d['bore_m']/2),
            cylinder(f'dive_compressor_{i+1}',b['total_kg'],s['compressor_start_m'],s['compressor_end_m'],d['bore_m']/2),
            cylinder(f'rack_mechanism_{i+1}',g['deployed_physical_m2']*c['rack_mechanism_kg_m2'],s['hatch_start_m'],s['hatch_end_m'],d['bore_m']/2)])
    g=h['geometry'][4];x=p['receiver_start_m']+c['head_depth_m']
    components.append(cylinder('rack_5',g['mass_kg'],x,x+g['installed_rack_depth_m'],p['receiver_radius_m']))
    components.append(cylinder('hull',m['hull'],0.,h['length_m'],h['outside_m']/2,shell=True))
    # Reserve shell mass is explicit in source. Allocate remaining vessel mass
    # by exposed cylindrical surface, retaining its aggregate exact charged mass.
    reserve=h['gas_system'];rm=reserve['shell_and_support_kg']
    components.append(cylinder('reserve_shell',rm,reserve['start_m'],reserve['end_m'],reserve['internal_radius_m'],shell=True))
    vessels=[(s['gas_start_m'],s['gas_end_m'],d['bore_m']/2) for s in p['stages'][1:]]
    vessels.append((p['receiver_start_m'],p['receiver_end_m'],p['receiver_radius_m']))
    weights=np.array([2*math.pi*rad*(b-a)+2*math.pi*rad**2 for a,b,rad in vessels]);weights/=sum(weights)
    for i,((a,b,rad),w) in enumerate(zip(vessels,weights)):
        components.append(cylinder(f'pressure_shell_{i+2}',(m['pressure_vessels']-rm)*w,a,b,rad,shell=True,
                          meaning='Aggregate vessel mass allocated by area; not a shell finite-element model'))
    # Previously audited literal X3 face-area scaling is a footprint diagnostic,
    # not a selected air-propellant thruster or support structure.
    heads=math.ceil(h['thrust_W']/99000)
    head_radius=.4*math.sqrt(heads/.8)
    components.append(cylinder('external_thruster_proxy',m['thrusters'],h['length_m'],h['length_m']+8.,head_radius,
                       meaning='Conditional X3 face-area envelope; no qualified heads/supports or plume clearance'))
    total=sum(z['mass_kg'] for z in components)
    assert math.isclose(total,h['dry_kg']-m['margin'],abs_tol=1e-5)
    center=sum(np.array(z['center_m'])*z['mass_kg'] for z in components)/total
    tensor=np.zeros((3,3))
    for z in components:
        delta=np.array(z['center_m'])-center
        tensor+=np.array(z['centroid_inertia_kg_m2'])+z['mass_kg']*(np.dot(delta,delta)*np.eye(3)-np.outer(delta,delta))
    tensor*=h['dry_kg']/total
    return dict(components=components,dry_kg=h['dry_kg'],unmargined_kg=total,
                margin_kg=m['margin'],margin_policy='Proportional to every charged component; no separate volume',
                center_m=center.tolist(),inertia_about_CM_kg_m2=tensor.tolist(),
                thruster_head_proxy_count=heads,thruster_proxy_diameter_m=2*head_radius)


def write_obj(boxes,path):
    # Wavefront OBJ is directly importable into Blender. Cuboids are closed,
    # consistently wound envelope meshes; no untested Blender API is required.
    faces=tuple(tuple(reversed(face)) for face in
                ((1,3,4,2),(5,6,8,7),(1,2,6,5),(3,7,8,4),(1,5,7,3),(2,4,8,6)))
    with path.open('w') as f:
        f.write('# Package envelopes only; metres; x mouth-to-tail. See layout.json.\n')
        for i,b in enumerate(boxes):
            f.write(f"o {b['id']}\n")
            for v in corners(b):f.write('v '+' '.join(f'{x:.9g}' for x in v)+'\n')
            for face in faces:f.write('f '+' '.join(str(i*8+j) for j in face)+'\n')


def main():
    r=read_result(SOURCE);h=r['hardware'];d=r['inputs']['design'];c=r['inputs']['capabilities'];p=h['stage_packing']
    rack5_start=p['receiver_start_m']+c['head_depth_m']
    rack5_end=rack5_start+h['geometry'][4]['installed_rack_depth_m']
    packages=component_packages(r)
    boxes,allocation=allocate(packages,start=rack5_end+.2,
        end=p['receiver_end_m']-c['head_depth_m'],inner_radius=p['receiver_radius_m'],outer_radius=d['bore_m']/2)
    collisions=collision_report(boxes)
    half_pitch=math.pi/allocation['around']
    sector_margin=min(half_pitch-(extraction_wedge(b)[1]-extraction_wedge(b)[0])/2 for b in boxes)
    projections=[dict(sun_angle_rad=float(a),**solar_projection(boxes,a)) for a in np.linspace(0,2*math.pi,73)[:-1]]
    cm=register(r,boxes)
    dependency=[
        dict(system='dive_compressors',requires=['battery','bus','stage inlet and discharge','warm heat path'],route='Forward of receiver; axial gas path through banks'),
        dict(system='coast_plant',requires=['receiver gas','battery/solar bus','warm heat rejection','liquid tanks'],route='Forward annular equipment cells; no reserve compressor'),
        dict(system='solar',requires=['hull opening','clear radial extraction sector','bus harness','sun pointing'],route='Annular packages; straight radial fan rejected by projection/shadowing'),
        dict(system='warm_radiator',requires=['fluid isolation and flex lines','hull opening','clear sky view'],route='Annular packages; fan radiation view factors not qualified'),
        dict(system='front_rack',requires=['compressor stopped','entry clearance','front gas evacuated'],route='Translate through open mouth; unfold rigid segments only after extraction'),
        dict(system='interstage_racks',requires=['pressure recovered','neighbor stages isolated','gas depressurized','side hatch'],route='Full-bore radial extraction at rack x range; segmentation/half-shell hatch unengineered'),
        dict(system='receiver_rack',requires=['plant finished','receiver purged','reserve isolated','side hatch'],route='Dedicated axial extraction slice before first annular package'),
        dict(system='thrusters',requires=['valve-fed reserve','bus','external support','plume clearance'],route='External tail; current proxy footprint exceeds hull diameter')]
    movement=[]
    for name,mass,area in [('solar',h['masses_kg']['solar'],d['solar_area_m2']),
                           ('warm_radiator',h['masses_kg']['warm_radiator'],d['warm_radiator_m2'])]:
        speed=c['deployment_m_s'];travel=math.sqrt(area)
        movement.append(dict(system=name,reference_area_time_s=travel/speed,
            complete_inventory_translation_energy_MJ=.5*mass*speed**2/1e6,
            complete_inventory_force_at_1m_s2_N=mass,
            interpretation='Illustrative whole-inventory translation at 10m/s; not actual roll/hinge drive sizing'))
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                scope='Offline discrete envelopes and collision/projection tests; no primary mass, volume, power or payoff change',
                status='stowed-envelope candidate; radial solar fan rejected',qualified=False,
                axes='metres, x mouth-to-tail; y/z transverse; right handed',
                geometry=dict(length_m=h['length_m'],outside_radius_m=h['outside_m']/2,bore_radius_m=d['bore_m']/2,
                    receiver=p,reserve=h['gas_system'],rack5_extraction_x_m=[rack5_start,rack5_end]),
                packages=packages,boxes=boxes,allocation=allocation,collision=collisions,
                continuous_extraction_sector_margin_rad=sector_margin,
                volume_error_m3=sum(b['volume_m3'] for b in boxes)-sum(z['volume_m3'] for z in packages),
                mass=cm,solar_projection=projections,movement_screens=movement,dependency_map=dependency,
                unmet_requirements=['manufactured module dimensions and pressures','pressure hatch frames/seals and shell buckling',
                    'rack segmentation and post-extraction arrangement','solar sun-facing redistribution without shadow',
                    'radiator mutual view factors','tail head/support/plume design','drive/boom/cable mass and lifetime'])
    if collisions['collisions'] or sector_margin<=0:raise ValueError('Candidate envelope collision')
    (HERE/'layout.json').write_text(json.dumps(result,indent=2)+'\n')
    write_obj(boxes,HERE/'annular_packages.obj')
    print(json.dumps(dict(boxes=len(boxes),allocation=allocation,collision=collisions,
        package_m3=sum(z['volume_m3'] for z in packages),center_m=cm['center_m'],
        solar_fraction_range=[min(v['projection_fraction'] for v in projections),max(v['projection_fraction'] for v in projections)]),indent=2))


if __name__=='__main__':main()
