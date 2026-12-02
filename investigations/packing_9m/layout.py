"""Explicit 9 m package envelopes; no claim of qualified deployment hardware."""
from copy import deepcopy
import math
from investigations.packaged_geometry.build import component_packages
from investigations.packaged_geometry.geometry import allocate, collision_report, radial_bounds, extraction_wedge


def construct(cfg, h):
    d=cfg['design'];p=h['stage_packing'];bay=p['coast_machinery_bay']
    # The historical package enumerator expects the coast machines in its sum.
    inventory=deepcopy(h)
    inventory['stage_packing']['aft_packages_m3']['machines']+=h['masses_kg']['coast_compressors']/cfg['capabilities']['machinery_kg_m3']
    packages=component_packages(dict(inputs=cfg,hardware=inventory))
    coast=[z for z in packages if z['name']=='coast_compressors']
    annular=[z for z in packages if z['name']!='coast_compressors']
    boxes=[]
    for i,z in enumerate(coast):
        angle=2*math.pi*i/len(coast);length,w,_=z['dimensions_m']
        b=dict(id=f'coast_{i}',component='coast_compressors',center_m=[bay['start_m']+bay['end_clearance_m']+length/2,2.5*math.cos(angle),2.5*math.sin(angle)],
               size_m=z['dimensions_m'],angle_rad=angle,volume_m3=z['volume_m3'],mass_kg=z['mass_kg'],meaning='Intact coast compressor envelope')
        lo,hi=radial_bounds(b)
        if lo<bay['duct_radius_m']+bay['duct_wall_m']+.05 or hi>d['bore_m']/2-.05:raise ValueError('Coast compressor intersects duct or bore')
        boxes.append(b)
    start=p['receiver_start_m']+cfg['capabilities']['head_depth_m']+h['geometry'][4]['installed_rack_depth_m']+.2
    # Same cells throughout the local search; no width changes hidden in sizing.
    radial_size=.65;tangent_size=1.35
    center=p['receiver_radius_m']+.04+radial_size/2
    cells,allocation=allocate(annular,start=start,end=p['receiver_end_m']-cfg['capabilities']['head_depth_m'],
        inner_radius=p['receiver_radius_m']+.02,outer_radius=d['bore_m']/2-.02,
        radial_center=center,radial_size=radial_size,tangent_size=tangent_size,axial_pitch=5.,axial_size=4.9,around=15)
    sector_margin=min(math.pi/15-(extraction_wedge(b)[1]-extraction_wedge(b)[0])/2 for b in cells)
    if sector_margin<=0:raise ValueError('Extraction sectors overlap')
    boxes+=cells;check=collision_report(boxes)
    if check['collisions']:raise ValueError('Package collisions')
    expected=sum(z['volume_m3'] for z in packages)
    assert math.isclose(sum(z['volume_m3'] for z in boxes),expected,abs_tol=1e-7)
    return dict(boxes=boxes,allocation=allocation,collision=check,sector_margin_rad=sector_margin,
                raw_package_m3=expected,annular_raw_m3=sum(z['volume_m3'] for z in annular),
                geometry=dict(bay=bay,receiver_start_m=p['receiver_start_m'],receiver_end_m=p['receiver_end_m'],
                              receiver_radius_m=p['receiver_radius_m'],bore_radius_m=d['bore_m']/2,length_m=h['length_m']))
