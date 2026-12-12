"""Run with Blender: --background --python build.py -- --output PATH.

Linked scenes, editable metre-scale mesh objects, and compact previews.
No external Python packages are required inside Blender.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
DATA=json.loads((HERE/'scene_inputs.json').read_text())
args=argparse.ArgumentParser();args.add_argument('--output',required=True)
args.add_argument('--publish-previews',action='store_true',help='Export two compact JPEG figures into docs/images')
opts=args.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT=Path(opts.output).resolve();OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS={};GROUPS={}


def mat(name,color,metal=.2):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.35
    MATS[name]=m;return m


for name,col,metal in [('hull',(.73,.79,.82),.7),('edge',(.17,.22,.25),.8),
    ('receiver',(.22,.52,.64),.4),('hp',(.82,.53,.17),.55),('cooler',(.22,.28,.29),.6),
    ('sic',(.075,.09,.10),.2),('solar',(.055,.17,.36),.45),('frame',(.60,.69,.73),.8),
    ('radiator',(.88,.93,.89),.25),('coolant',(.17,.48,.39),.4),('battery',(.28,.35,.46),.5),
    ('bus',(.47,.39,.30),.5),('thermal',(.72,.37,.20),.3),('label',(.075,.12,.17),0),
    ('rotor',(.83,.42,.14),.65),('stator',(.32,.64,.70),.65),('transfer',(.12,.55,.77),.6)]:mat(name,col,metal)


def group(name):
    c=bpy.data.collections.new(name);GROUPS[name]=c;return c


for name in ['Structure','Hull closed','Hull cutaway','Receivers','Shared HP bank','Collection train',
             'Front SiC stowed','Fixed equipment','Stowed surfaces','Deployment','Feed line','Aft hardware'] :group(name)


def mesh(name,vertices,faces,material,collection):
    data=bpy.data.meshes.new(name);data.from_pydata(vertices,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);GROUPS[collection].objects.link(ob)
    ob.data.materials.append(MATS[material]);return ob


def box(name,center,size,material,collection,angle=0):
    x,y,z=[v/2 for v in size]
    vs=[(a*x,b*y,c*z) for a,b,c in [(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1),(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)]]
    fs=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(1,2,6,5),(0,4,7,3)]
    ob=mesh(name,vs,fs,material,collection);ob.location=center;ob.rotation_euler[0]=angle;return ob


def lathe(name,profile,material,collection,center=(0,0),segments=48,half=False):
    # Half shell retains z<=0; all axial coordinates remain physical metres.
    a0,a1=(math.pi,2*math.pi) if half else (0,2*math.pi)
    count=segments+1 if half else segments
    vs=[(x,center[0]+r*math.cos(a0+(a1-a0)*k/segments),center[1]+r*math.sin(a0+(a1-a0)*k/segments)) for x,r in profile for k in range(count)]
    fs=[]
    for j in range(len(profile)-1):
        for k in range(segments):
            q=k+1 if half else (k+1)%segments
            fs.append((j*count+k,j*count+q,(j+1)*count+q,(j+1)*count+k))
    ob=mesh(name,vs,fs,material,collection)
    for p in ob.data.polygons:p.use_smooth=True
    return ob


def capsule(name,x0,x1,r,head,material,collection,yz=(0,0),segments=32):
    prof=[]
    for k in range(9):
        a=k*math.pi/16;prof.append((x0+head*(1-math.cos(a)),max(1e-5,r*math.sin(a))))
    for k in range(9):
        a=k*math.pi/16;prof.append((x1-head+head*math.sin(a),max(1e-5,r*math.cos(a))))
    return lathe(name,prof,material,collection,center=yz,segments=segments)


def line(name,points,r,material,collection):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=1
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):p.co=(*co,1)
    ob=bpy.data.objects.new(name,cu);GROUPS[collection].objects.link(ob);cu.materials.append(MATS[material]);return ob


def ring(name,x,r,t,material,collection,center=(0,0)):
    return lathe(name,[(x-t/2,r-t/2),(x-t/2,r+t/2),(x+t/2,r+t/2),(x+t/2,r-t/2),(x-t/2,r-t/2)],material,collection,center=center,segments=48)


def blade_row(name,x,d,y,z,stationary=False):
    """Cambered, span-twisted illustration surfaces; not an aerodynamic design."""
    vertices=[];faces=[];count=13 if stationary else 12
    for blade in range(count):
        start=len(vertices)
        for i in range(5):
            span=i/4;rad=d*(.16+.27*span)
            sweep=(-.18 if stationary else .25)*span
            stagger=math.radians((-25-10*span) if stationary else (45-20*span))
            chord=d*(.20-.04*span)
            for j in range(5):
                u=j/4-.5
                angle=blade*2*math.pi/count+sweep+chord*u*math.sin(stagger)/rad
                xx=x+chord*u*math.cos(stagger)+.015*d*math.cos(math.pi*u)
                vertices.append((xx,y+rad*math.cos(angle),z+rad*math.sin(angle)))
        for i in range(4):
            for j in range(4):
                q=start+5*i+j;faces.append((q,q+1,q+6,q+5))
    ob=mesh(name,vertices,faces,'stator' if stationary else 'rotor','Collection train')
    ob['illustrative_geometry']=True
    ob['function']='stationary flow turning' if stationary else 'rotating work input'
    for p in ob.data.polygons:p.use_smooth=True
    return ob


def fin_bank(name,x0,radius,pitch):
    """Transverse ammonia tubes with sampled annular-fin faces, parallel to gas flow."""
    a=DATA['ammonia_geometry'];b=a['reach_m']+a['tube_outer_m']/2
    vs=[];fs=[];z=-radius+b
    while z<=radius-b:
        half=math.sqrt(max(0,radius**2-(abs(z)+b)**2))
        for row in range(a['rows']):
            x=x0+b+row*(2*b+.005)
            line(name+' coolant tube',[(x,-half,z),(x,half,z)],a['tube_outer_m']/2,'coolant','Collection train')
            y=-half+pitch
            # Every fourth fin is shown; thickness is not artificially enlarged.
            while y<half:
                idx=len(vs)
                for k in range(12):
                    angle=k*math.pi/6;vs.append((x+b*math.cos(angle),y,z+b*math.sin(angle)))
                fs.append(tuple(range(idx,idx+12)));y+=4*pitch
        z+=2*b
    mesh(name+' sampled 12 cm fins',vs,fs,'frame','Collection train')


def impeller(name,x,d,y,z):
    """Open radial wheel as a visual cue, not a selected centrifugal stage design."""
    lathe(name+' backplate',[(x-.04,d*.13),(x-.04,d*.42),(x,d*.42),(x,d*.13)],
          'rotor','Collection train',center=(y,z),segments=24)
    vs=[];fs=[]
    for n in range(12):
        start=len(vs)
        for k in range(6):
            u=k/5;rad=d*(.14+.28*u);a=n*math.pi/6+.55*u
            for dx in [0,.12*d]:vs.append((x+dx,y+rad*math.cos(a),z+rad*math.sin(a)))
        for k in range(5):
            q=start+2*k;fs.append((q,q+1,q+3,q+2))
    ob=mesh(name+' curved vanes',vs,fs,'rotor','Collection train');ob['illustrative_geometry']=True


L=DATA['hull']['length_m'];R=DATA['hull']['diameter_m']/2;BORE=DATA['hull']['bore_m']/2
profile=[(0,R),(L,R),(L,BORE),(0,BORE),(0,R)]
lathe('Closed aerodynamic shell',profile,'hull','Hull closed',segments=96)
lathe('Lower shell cutaway',profile,'hull','Hull cutaway',segments=48,half=True)
ring('Knife-edge inlet lip',0,R-.06,.12,'edge','Structure')
for x in [16.8,25.7,35.6,44.7,55,160,270,420,535]:ring(f'Structural frame {x:g} m',x,BORE,.10,'frame','Structure')
for phi in [math.pi,1.5*math.pi,2*math.pi]:
    line('Lower longitudinal spar',[(0,(BORE-.10)*math.cos(phi),(BORE-.10)*math.sin(phi)),(540,(BORE-.10)*math.cos(phi),(BORE-.10)*math.sin(phi))],.06,'frame','Structure')

capsule('Constant-section main receiver — 6.8 m ID',55,535,3.42,1.5,'receiver','Receivers',segments=64)
occupied=[k for k in range(15) if k not in [0,5,10]]
for k in occupied:
    phi=2*math.pi*k/15;radius=3.42+.05+.33;yz=(radius*math.cos(phi),radius*math.sin(phi))
    capsule(f'LP aft side tank {k:02d} — common receiver pressure',420,535,.33,.33,'receiver','Receivers',yz)
    for x in [421,534]:line('LP equalization manifold',[(x,3.4*math.cos(phi),3.4*math.sin(phi)),(x,*yz)],.10,'receiver','Receivers')

bank=DATA['bank'];ro=bank['outer_diameter_m']/2;radius=3.42+.05+ro
bank_start=bank['bank_envelope_start_m']+.05
bank_end=bank_start+bank['bank_length_m']+2*(ro-.3)
for k in range(bank['count']):
    phi=2*math.pi*k/bank['count'];yz=(radius*math.cos(phi),radius*math.sin(phi))
    capsule(f'HP shared capsule {k+1:02d} — 40 bar example',bank_start,bank_end,ro,ro,'hp','Shared HP bank',yz)
    for x in [bank_start+1,bank_end-1]:ring('Capsule mount',x,ro+.025,.04,'edge','Shared HP bank',yz)
ring('Shared HP header',bank_end-1,radius,.12,'hp','Shared HP bank')
box('Forward feed regulator',(bank_end+.7,-3.8,0),(1.,.35,.6),'hp','Feed line')
line('Regulated gas feed trunk — diameter provisional',[(bank_end-.8,-3.8,0),(bank_end+.8,-4.15,0),(541,-4.15,0),(543,0,0)],.10,'hp','Feed line')

# Saved module counts; rotor details are visual proxies, not qualified blade designs.
for stage in DATA['stages']:
    j=stage['stage'];x0=stage['compressor_start_m'];x1=stage['compressor_end_m'];count=stage['modules'];d=stage['module_diameter_m'];pitch=d*1.08
    pts=[]
    for row in range(-20,21):
        for col in range(-20,21):
            y=(col+.5*(row%2))*pitch;z=row*pitch*math.sqrt(3)/2
            if math.hypot(y,z)<BORE-d/2-.02:pts.append((y,z))
    pts=sorted(pts,key=lambda p:p[0]**2+p[1]**2)[:count]
    assert len(pts)==count
    throat=max(math.hypot(y,z) for y,z in pts)+d/2
    lathe(f'C{j} pressure bulkhead — central module aperture',
          [(x0,BORE-.08),(x0,throat),(x0+.12,throat),(x0+.12,BORE-.08)],
          'cooler','Collection train')
    ring(f'Compressor {j} bulkhead perimeter',x0,BORE-.15,.18,'edge','Collection train')
    for k,(y,z) in enumerate(pts):
        lathe(f'C{j} module {k+1:03d} casing',[(x0,d/2),(x1,d/2),(x1,d*.43),(x0,d*.43)],'frame','Collection train',center=(y,z),segments=16,half=True)
        line(f'C{j} drive shaft {k+1:03d}',[(x0+.2,y,z),(x1-.1,y,z)],d*.10,'edge','Collection train')
        capsule(f'C{j} rotor hub {k+1:03d}',x0+.05,x0+(1.1 if j==1 else .45),d*.16,.10,'edge','Collection train',(y,z),segments=12)
        if j==1:
            blade_row(f'C1 rotor row {k+1:03d}',x0+.40,d,y,z)
            blade_row(f'C1 stator row {k+1:03d}',x0+.82,d,y,z,stationary=True)
            ring('C1 stationary vane support',x0+.82,d*.45,.025,'stator','Collection train',(y,z))
            continue
        for row,fraction in enumerate([.20,.43,.66]):
            xx=x0+fraction*(x1-x0)
            if j==2:
                blade_row(f'C{j} axial rotor {k+1:03d}-{row}',xx,d,y,z)
                blade_row(f'C{j} axial stator {k+1:03d}-{row}',xx+.15*d,d,y,z,stationary=True)
            else:
                impeller(f'C{j} radial wheel {k+1:03d}-{row}',xx,d,y,z)
        box(f'C{j} drive motor {k+1:03d}',(x1-.25,y,z),(.45,.43*d,.43*d),'cooler','Collection train')
        for xx in [x0+.15,x1-.45]:
            lathe(f'C{j} split flange',[(xx-.04,d*.43),(xx-.04,d*.55),(xx+.04,d*.55),(xx+.04,d*.43)],
                  'edge','Collection train',center=(y,z),segments=16,half=True)
    rx0=stage['rack_start_m'];rx1=stage['rack_end_m']
    collection='Front SiC stowed' if j==1 else 'Collection train'
    if j==1:
        for n in range(55):
            y=-4.05+8.1*n/54;h=2*math.sqrt(max(0,4.12**2-y*y))
            box(f'Cooler {j} sampled plate {n:02d}',((rx0+rx1)/2,y,0),(rx1-rx0,stage['plate_thickness_m'],h),'sic',collection)
    else:
        fin_bank(f'Cooler {j}',rx0,4.05,stage['plate_gap_m']+stage['plate_thickness_m'])
        for x in [rx0+.15,rx1-.15]:
            for z in [-2.,0.,2.]:line('Ammonia fin header',[(x,-3.5,z),(x,3.5,z)],.025,'coolant','Collection train')

for k in range(8):
    phi=k*math.pi/4;rad=1.8;y,z=rad*math.cos(phi),rad*math.sin(phi)
    lathe(f'Coast compressor split casing {k+1}',[(45,.45),(49.1,.45),(49.1,.40),(45,.40)],
          'frame','Collection train',center=(y,z),half=True,segments=24)
    line('Coast compressor drive shaft',[(45,y,z),(50,y,z)],.10,'edge','Collection train')
    for xx in [45.6,46.8,48.0]:impeller(f'Coast impeller {k+1} at {xx}',xx,.9,y,z)
    box(f'Coast motor {k+1}',(50.5,y,z),(3.,.65,.65),'cooler','Collection train')
    for xx in [49.4,50.,50.6,51.2,51.8]:box('Motor cooling rib',(xx,y,z),(.08,.76,.76),'frame','Collection train')
    for yy in [y-.30,y+.30]:box('Coast machinery skid',(48.5,yy,z-.43),(7.,.10,.10),'edge','Collection train')
duct=DATA['collection_duct'];dr=duct['duct_radius_m'];dw=duct['duct_wall_m']
duct_start=DATA['stages'][-1]['compressor_end_m'];duct_end=55.3
ob=lathe('Collection transfer duct — compressor 4 to receiver',
    [(duct_start,dr+dw),(duct_end,dr+dw),(duct_end,dr),(duct_start,dr),(duct_start,dr+dw)],
    'transfer','Collection train',segments=48)
ob['internal_diameter_m']=2*dr;ob['flow_direction']='+X, collection compressors into main receiver'
for x in [duct_start+.18,52.7,55.15]:ring('Collection transfer duct flange',x,dr+.06,.10,'transfer','Collection train')
line('Coast gas collection pipe',[(56,0,-3.4),(50,0,-3.4),(50,-3.5,0),(65,-3.5,0)],.16,'receiver','Collection train')
fin_bank('Receiver cooler',56.5,3.3,.03682713004438973)
for z in [-2.,0.,2.]:line('Receiver ammonia header',[(56.7,-2.6,z),(56.7,2.6,z)],.025,'coolant','Collection train')

# Real envelope volumes, represented by subdivided boxes in allocated lanes.
slots=[]
for start,end,sectors in [(bank['equipment_start_m'],420,range(15)),(420,535,[0,5,10])]:
    for x in range(int(start),int(end),5):
        for k in sectors:slots.append((x+2.45,2*math.pi*k/15))
colors={'solar':'solar','battery':'battery','electrical_bus':'bus','thermal_buffer':'thermal','shared_radiator':'radiator','coolant_service':'coolant','auxiliary':'frame','added_compression_and_plumbing_allowance':'cooler'}
order=['electrical_bus','battery','thermal_buffer','coolant_service','auxiliary','added_compression_and_plumbing_allowance','shared_radiator','solar']
index=0;used={}
for component in order:
    volume=DATA['packages_m3'][component];used[component]=[]
    while volume>1e-7:
        x,phi=slots[index];index+=1;v=min(volume,4.9*.65*1.35);axial=v/(.65*1.35);radius=3.785
        collection='Stowed surfaces' if component in ('solar','shared_radiator') else 'Fixed equipment'
        ob=box(f'{component} cassette {len(used[component])+1:03d}',(x,radius*math.cos(phi),radius*math.sin(phi)),(axial,.65,1.35),colors[component],collection,phi)
        ob['envelope_m3']=v;used[component].append(x);volume-=v
assert index<=len(slots)

for k in range(8):
    phi=k*math.pi/4;yz=(3.5*math.cos(phi),3.5*math.sin(phi))
    capsule('Aft thruster module',540.5,545.5,.40,.40,'edge','Aft hardware',yz)
    ring('Thruster exit',545.5,.40,.10,'hp','Aft hardware',yz)
    line('Thruster mount',[(536,yz[0],yz[1]),(541,yz[0],yz[1])],.14,'frame','Aft hardware')
for k in range(3):
    phi=2*math.pi*k/3
    vs=[(480,4.4*math.cos(phi),4.4*math.sin(phi)),(533,4.4*math.cos(phi),4.4*math.sin(phi)),(533,8*math.cos(phi),8*math.sin(phi))]
    mesh('Concept aft stabilizer',vs,[(0,1,2)],'hull','Aft hardware')


def panel(name,x0,x1,y0,y1,material,nx,ny):
    thickness={'sic':DATA['stages'][0]['plate_thickness_m'],'solar':.00625,'radiator':.02}[material]
    box(name,((x0+x1)/2,(y0+y1)/2,0),(x1-x0,y1-y0,thickness),material,'Deployment')
    for k in range(nx+1):
        x=x0+(x1-x0)*k/nx;line(name+' longitudinal seam',[(x,y0,.09),(x,y1,.09)],.07,'frame','Deployment')
    for k in range(ny+1):
        y=y0+(y1-y0)*k/ny;line(name+' transverse seam',[(x0,y,.09),(x1,y,.09)],.07,'frame','Deployment')
    for x in [x0,x1]:line(name+' edge',[(x,y0,0),(x,y1,0)],.22,'frame','Deployment')


side=math.sqrt(DATA['solar_area_m2']);sx=DATA['solar_root_x_m'];gap=DATA['solar_inner_y_m']
for sign in [-1,1]:
    yy=sorted([sign*gap,sign*(gap+side/2)])
    panel('Solar wing',sx,sx+side,*yy,'solar',32,16)
    for x in [255,365]:
        line('Solar deployment boom',[(x,sign*4,0),(x,sign*gap,0)],.30,'frame','Deployment')
        line('Solar boom brace',[(x+30,sign*4,0),(x,sign*gap,0)],.12,'frame','Deployment')
r=DATA['radiator'];panel('One shared radiator',*r['x_m'],*r['y_m'],'radiator',8,8)
for x in [35,100]:line('Radiator boom + coolant route',[(x,4.4,0),(x,8,0)],.15,'coolant','Deployment')
for x,tip in [(237,100),(243,108)]:
    line('Radiator deployment carrier from stowed cassette bay',[(x,4.5,.3),(tip,8,.3)],.20,'frame','Deployment')
ss=math.sqrt(DATA['sic_physical_m2']);panel('SiC area-equivalent field',-ss-8,-8,-ss/2,ss/2,'sic',12,12)
for y in [-3,3]:line('SiC extraction carriers',[(10,y,0),(-8,y,0)],.16,'frame','Deployment')


def camera_scene(name,groups,position,target,scale,title,subtitle,legend,height=1000):
    scene=bpy.data.scenes.new(name);scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=2000;scene.render.resolution_y=height;scene.render.resolution_percentage=100
    if hasattr(scene.display,'render_aa'):scene.display.render_aa='32'
    scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    world=bpy.data.worlds.new(name+' world');world.color=(.94,.95,.96);scene.world=world
    shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True
    shade.show_cavity=True;shade.cavity_type='BOTH';shade.curvature_ridge_factor=1.5;shade.curvature_valley_factor=1
    shade.background_type='WORLD';shade.show_specular_highlight=True
    scene.view_settings.view_transform='Standard'
    for g in groups:scene.collection.children.link(GROUPS[g])
    camdata=bpy.data.cameras.new(name+' camera');cam=bpy.data.objects.new(name+' camera',camdata);scene.collection.objects.link(cam)
    cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    camdata.type='ORTHO';camdata.ortho_scale=scale;camdata.clip_end=10000;scene.camera=cam
    def overlay(text,x,y,size,color='label'):
        f=bpy.data.curves.new(text,'FONT');f.body=text;f.size=size;f.extrude=0;f.align_x='LEFT'
        ob=bpy.data.objects.new(text,f);scene.collection.objects.link(ob);ob.parent=cam;ob.location=(x,y,-3)
        ob.hide_viewport=True  # Render annotations must not obstruct mesh editing.
        f.materials.append(MATS[color]);return ob
    half_height=scale*height/2000/2
    overlay(title,-scale*.47,half_height-scale*.041,scale*.016)
    overlay(subtitle,-scale*.47,half_height-scale*.066,scale*.009)
    overlay(legend,-scale*.47,-half_height+scale*.029,scale*.009)
    scene['design_status']=DATA['status'];scene['source_sha256']=DATA['source_sha256']
    scene['geometry_units']='metres; principal dimensions not exaggerated'
    return scene


def callout(scene,label,pixel,point):
    """Camera-space labels with leaders ending at projected physical components."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    cam=scene.camera;scale=cam.data.ortho_scale;w=scene.render.resolution_x;h=scene.render.resolution_y
    ndc=world_to_camera_view(scene,cam,Vector(point))
    x=(pixel[0]/w-.5)*scale;y=(h/2-pixel[1])/w*scale
    tx=(ndc.x-.5)*scale;ty=(ndc.y-.5)*scale*h/w
    f=bpy.data.curves.new(label,'FONT');f.body=label;f.size=scale*26/w;f.align_x='CENTER'
    ob=bpy.data.objects.new('Label: '+label,f);scene.collection.objects.link(ob)
    ob.parent=cam;ob.location=(x,y,-2);ob.hide_viewport=True;f.materials.append(MATS['label'])
    cu=bpy.data.curves.new('Leader: '+label,'CURVE');cu.dimensions='3D';cu.bevel_depth=scale*.00045;cu.bevel_resolution=0
    sp=cu.splines.new('POLY');sp.points.add(2)
    start=y-scale*.006 if ty<y else y+scale*.019
    elbow=start+(ty-start)*.55
    for p,co in zip(sp.points,[(x,start,-2.1),(x,elbow,-2.1),(tx,ty,-2.1)]):p.co=(*co,1)
    ob=bpy.data.objects.new('Leader: '+label,cu);scene.collection.objects.link(ob);ob.parent=cam;ob.hide_viewport=True
    cu.materials.append(MATS['label'])


base=['Structure','Receivers','Shared HP bank','Collection train','Feed line','Aft hardware','Fixed equipment']
scenes=[]
scenes.append(camera_scene('01 Stowed',base+['Hull closed','Front SiC stowed','Stowed surfaces'],
    (50,-720,440),(270,0,0),650,'STOWED  /  9 m x 540 m',
    'v1.0.3 concept geometry - 40-bar shared storage example',
    'Open mouth at left  /  thrusters behind the tail  /  stabilizers illustrative'))
scenes.append(camera_scene('02 Cutaway',base+['Hull cutaway','Front SiC stowed','Stowed surfaces'],
    (80,-650,460),(270,0,0),640,'CUTAWAY  /  CONSTANT-SECTION RECEIVER',
    '540 m hull; upper shell removed. Equipment shown as volume envelopes.',
    'Gold: shared HP capsules   Teal: receiver + aft side tanks   Blue: folded solar cassettes'))
scenes.append(camera_scene('03 Forward detail',base+['Hull cutaway','Front SiC stowed','Stowed surfaces'],
    (5,-130,95),(38,0,0),100,'FRONT CUTAWAY  /  COOLING, COMPRESSION, RECEIVER',
    'Upper casings removed. Machinery internals illustrative; saved module counts and stage dimensions retained.',
    'Amber: rotating blades / impellers   Pale blue: stators   Gray ribbed blocks: drive motors'))
for label,pixel,point in [
    ('SiC cooler',(320,320),(12,-1,2.7)),
    ('Collection compressors',(760,250),(32,-1,2.1)),
    ('Coast compressors',(1170,210),(48,-1.3,1.3)),
    ('Shared high-pressure tanks',(1680,210),(72,-1,3.7)),
    ('Transfer duct',(1160,790),(53,-.9,.2)),
    ('Main gas receiver',(1660,720),(60,-2.5,1.8))]:callout(scenes[-1],label,pixel,point)
scenes.append(camera_scene('04 Deployed',base+['Hull closed','Deployment'],
    (220,-800,1100),(250,0,0),1100,'COAST  /  THREE DEPLOYED SURFACE SYSTEMS',
    'True metre scale. Areas retained from the numerical reference, pending shared-storage recalculation.',
    'Front: SiC sheets   Small pale field: one shared radiator   Large blue fields: one solar-array system',height=1400))
detail=group('First compressor inspection')
for ob in GROUPS['Collection train'].objects:
    if ob.name.startswith('C1 '):detail.objects.link(ob)
scenes.append(camera_scene('05 Compressor detail',['First compressor inspection'],
    (11,-10,7),(14.7,0,0),24,'FIRST COMPRESSOR  /  ROTOR + STATOR',
    'Exposed illustrative rows in the saved 181-module bank; not a qualified blade design.',
    'Amber blades rotate to add work. Pale-blue vanes remain stationary and turn the flow.'))

# Package data and human-readable provenance travel with the .blend file.
text=bpy.data.texts.new('DESIGN_NOTES.txt');text.write(json.dumps(DATA,indent=2))
for scene in scenes:
    scene.render.filepath=str(OUT/(scene.name[:2]+'.png'))
bpy.context.window.scene=scenes[1]
for unused in list(bpy.data.scenes):
    if unused not in scenes:bpy.data.scenes.remove(unused)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.clip_end=10000;area.spaces.active.region_3d.view_distance=350
            area.spaces.active.region_3d.view_location=(270,0,0)
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'atmo_scoop_v1_0_3.blend'),compress=True)
manifest=dict(scene_count=len(scenes),objects=len(bpy.data.objects),
    stowed_used_slots=index,stowed_available_slots=len(slots),
    package_x_ranges={k:[min(v)-2.45,max(v)+2.45] for k,v in used.items()},
    shared_bank_external_x_m=[bank_start,bank_end],bank=bank,
    solar_area_m2=side*side,radiator_area_m2=(r['x_m'][1]-r['x_m'][0])*(r['y_m'][1]-r['y_m'][0]),
    sic_area_m2=ss*ss,render_engine='BLENDER_WORKBENCH',design_status=DATA['status'])
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
for scene in scenes:
    bpy.context.window.scene=scene;bpy.ops.render.render(write_still=True,scene=scene.name)
    if opts.publish_previews and scene.name[:2] in ('03','04'):
        suffix='front' if scene.name[:2]=='03' else 'deployed'
        dest=HERE.parents[1]/'docs'/'images'/f'v1_0_3_blender_{suffix}.jpg'
        scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
        bpy.data.images['Render Result'].save_render(str(dest),scene=scene)
        scene.render.image_settings.file_format='PNG'
print('BLENDER_MODEL_COMPLETE',OUT)
