import copy,json,math
from pathlib import Path
import numpy as np
import pytest
from investigations.packaged_geometry.geometry import (
    allocate, overlap, corners, extraction_wedge, solar_projection, box_inertia,
    collision_report, radial_bounds)
from investigations.packaged_geometry.build import write_obj


def box():
    return dict(component='solar',center_m=[0.,14.,0.],size_m=[5.,1.6,1.6],
                angle_rad=0.,mass_kg=30.,deployed_area_m2=500.,axial_row=0,id='a')


def test_rotated_boxes_and_continuous_translation_sector():
    a=box();b=copy.deepcopy(a);b['center_m'][0]=6
    assert not overlap(a,b)
    b['center_m'][0]=1
    assert overlap(a,b)
    angle=.2;b['angle_rad']=angle;b['center_m']=[0.,14*math.cos(angle),14*math.sin(angle)]
    assert not overlap(a,b)
    lo,hi=radial_bounds(a)
    assert lo==13.2 and hi>14.8
    initial=extraction_wedge(a)
    a['center_m'][1]=50
    later=extraction_wedge(a)
    assert initial[0]<later[0]<later[1]<initial[1]


def test_projection_accounts_for_overlap_and_incidence():
    a=box();a['angle_rad']=math.pi/2
    r=solar_projection([a])
    assert r['projection_fraction']==pytest.approx(1.)
    assert solar_projection([a,copy.deepcopy(a)])['projection_fraction']==pytest.approx(.5)
    a['angle_rad']=0.
    assert solar_projection([a])['projection_fraction']==0
    a['angle_rad']=math.pi/6
    assert solar_projection([a])['projection_fraction']==pytest.approx(.5)


def test_allocation_conserves_mass_volume_and_has_no_collisions():
    items=[dict(name='test',volume_m3=500.,mass_kg=1000.)]
    boxes,stats=allocate(items,start=0.,end=10.,inner_radius=13.01,outer_radius=15.)
    assert sum(b['volume_m3'] for b in boxes)==pytest.approx(500.)
    assert sum(b['mass_kg'] for b in boxes)==pytest.approx(1000.)
    assert collision_report(boxes)['collisions']==[]
    assert stats['used_slots']<=stats['available_slots']
    with pytest.raises(ValueError,match='intersects'):
        allocate(items,start=0.,end=10.,inner_radius=14.,outer_radius=15.)
    with pytest.raises(ValueError,match='exceed'):
        allocate([dict(name='too_big',volume_m3=1e9,mass_kg=1.)],start=0.,end=10.,inner_radius=13.,outer_radius=15.)


def test_long_module_is_not_chopped_into_short_volume_cells():
    packages=[dict(name='compressor',volume_m3=8.5*1.2**2,mass_kg=3000.,dimensions_m=[8.5,1.2,1.2]),
              dict(name='other',volume_m3=80.,mass_kg=100.)]
    boxes,s=allocate(packages,start=0.,end=15.,inner_radius=13.01,outer_radius=15.)
    assert boxes[0]['size_m'][0]==8.5
    assert s['used_slots']==len(boxes)+1
    assert collision_report(boxes)['collisions']==[]


def test_box_inertia_and_mesh_signed_volume(tmp_path):
    b=box();I=box_inertia(b)
    assert np.linalg.eigvalsh(I).min()>0
    assert I[0,0]==pytest.approx(30*(1.6**2+1.6**2)/12)
    path=tmp_path/'test.obj';write_obj([b],path)
    verts=[];faces=[]
    for line in path.read_text().splitlines():
        fields=line.split()
        if fields and fields[0]=='v':verts.append([float(x) for x in fields[1:]])
        if fields and fields[0]=='f':faces.append([int(x)-1 for x in fields[1:]])
    vertices=np.array(verts);volume=0.
    for face in faces:
        for j in range(1,len(face)-1):
            a,c,d=vertices[[face[0],face[j],face[j+1]]]
            volume+=np.dot(a,np.cross(c,d))/6
    assert volume==pytest.approx(5*1.6**2)


def test_saved_layout_keeps_inadequate_deployment_rejected():
    r=json.loads(Path('investigations/packaged_geometry/layout.json').read_text())
    assert not r['qualified']
    assert r['collision']['collisions']==[]
    assert abs(r['volume_error_m3'])<1e-6
    assert max(p['projection_fraction'] for p in r['solar_projection'])<.1
    assert r['continuous_extraction_sector_margin_rad']>0
    assert r['mass']['thruster_proxy_diameter_m']>2*r['geometry']['outside_radius_m']
    assert sum(c['mass_kg'] for c in r['mass']['components'])+r['mass']['margin_kg']==pytest.approx(r['mass']['dry_kg'])
    coast=[b for b in r['boxes'] if b['component']=='coast_compressors']
    assert len(coast)==47
    assert min(b['size_m'][0] for b in coast)>7.2
    assert max(b['size_m'][0] for b in coast)>8.5
