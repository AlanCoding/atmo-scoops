"""Verify a reopened generated .blend, using Blender's evaluated scene data."""
import json
import math
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

r=json.loads((Path(__file__).parent/'scene_inputs.json').read_text())
assert set(bpy.data.scenes.keys())=={'01 Stowed','02 Cutaway','03 Forward detail','04 Deployed','05 Compressor detail'}
for prefix in ['C1 rotor row ','C1 stator row ']:
    assert len([o for o in bpy.data.objects if o.name.startswith(prefix)])==r['stages'][0]['modules']
duct=bpy.data.objects['Collection transfer duct — compressor 4 to receiver']
assert math.isclose(duct['internal_diameter_m'],2*r['collection_duct']['duct_radius_m'])
xs=[v.co.x for v in duct.data.vertices]
assert min(xs)<=r['stages'][-1]['compressor_end_m']+1e-5 and max(xs)>55
assert len([o for o in bpy.data.objects if o.name.startswith('HP shared capsule')])==r['bank']['count']
assert len([o for o in bpy.data.objects if o.name.startswith('LP aft side tank')])==12
for s in r['stages']:
    assert len([o for o in bpy.data.objects if o.name.startswith(f'C{s["stage"]} module ')])==s['modules']
assert len([o for o in bpy.data.objects if o.name.startswith('Coast compressor split casing ')])==8
assert len([o for o in bpy.data.objects if o.name.startswith('Coast motor ')])==8
assert not any(o.name.startswith('Coast compressor package') for o in bpy.data.objects)
front=bpy.data.scenes['03 Forward detail']
assert len([o for o in front.objects if o.name.startswith('Label: ')])==6
stowed=bpy.data.scenes['01 Stowed'];deployed=bpy.data.scenes['04 Deployed']
assert 'Stowed surfaces' in stowed.collection.children
assert 'Stowed surfaces' not in deployed.collection.children
assert 'Fixed equipment' in deployed.collection.children
hull=bpy.data.objects['Closed aerodynamic shell']
assert math.isclose(hull.dimensions.x,540.,abs_tol=1e-4)
assert math.isclose(hull.dimensions.y,9.,abs_tol=1e-4)
for name,area in [('Solar wing',r['solar_area_m2']),('One shared radiator',r['radiator']['physical_m2']),('SiC area-equivalent field',r['sic_physical_m2'])]:
    pieces=[o for o in bpy.data.objects if o.type=='MESH' and (o.name==name or o.name.startswith(name+'.'))]
    assert math.isclose(sum(o.dimensions.x*o.dimensions.y for o in pieces),area,rel_tol=2e-6),(name,area)
for name in ['01 Stowed','02 Cutaway','04 Deployed']:
    scene=bpy.data.scenes[name];bpy.context.window.scene=scene;bpy.context.view_layer.update()
    for o in scene.objects:
        if o.type!='MESH':continue
        for p in o.bound_box:
            ndc=world_to_camera_view(scene,scene.camera,o.matrix_world@Vector(p))
            assert .01<ndc.x<.99 and .01<ndc.y<.99,(name,o.name,tuple(ndc))
print('VERIFIED: 5 reopened scenes; rotor/stator banks, collection duct, hull, tank/module counts, deployed areas, visibility and framing.')
