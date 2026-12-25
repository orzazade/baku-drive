"""Cycles, one GLB reload, one scale figure. Only the table drives the house."""
from pathlib import Path
import json,sys,math
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))

name="Openings"
table=json.loads((root/("parts.json")).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')))
parts={o.name:o.data for o in s.objects}
for o in list(s.objects):
    bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=2
s.render.use_persistent_data=True
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=95
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.3
sky=bpy.data.worlds.new('Sky')
s.world=sky
sky.use_nodes=True
bg=sky.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.76,.85,1.,1)
bg.inputs[1].default_value=.91

def put(label,data,p):
    o=bpy.data.objects.new(label,data)
    s.collection.objects.link(o)
    o.location=p
    return o
sun=bpy.data.lights.new('Sun','SUN')
sun.energy=4.2
sun.angle=.035
sun.color=(1.,.85,.68)
put('Sun',sun,(0,0,10)).rotation_euler=Vector((.81,.69,-.951)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Road')
eye=put('Road',cam,(0,0,0))
s.camera=eye
def mat(name,rgb):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*rgb,1)
    return m
def block(m,x,y,z,w,d,h):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2))
    ob=bpy.context.object
    ob.dimensions=(w,d,h)
    ob.data.materials.append(m)
    return ob
def shot(label,d,aim,span,width,height,side=.18):
    eye.location=(d*side,-d,1.4)
    eye.rotation_euler=(Vector(aim)-eye.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=36*d/span
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.filepath=str(root/'target'/(label+'.jpg'))
    bpy.ops.render.render(write_still=True)

grey=mat('Pavement',(.28,.255,.22))
ink=mat('Scale',(.048,.061,.074))
block(grey,0,0,-.161,52,6,.159)
block(mat('Road',(.087,.084,.079)),0,0,-.217,240,240,.063)
block(mat('Kerb',(.4,.393,.355)),0,-3,-.155,52,.18,.157)
# A simple articulated silhouette. Crown 1.75 m above its soles.
before=set(s.objects)
for x,z,w,h in [(0,1.594,.113,.156),(0,1.448,.07,.093),(0,1.214,.225,.31),(0,.936,.176,.162)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(x,-.22,z))
    o=bpy.context.object
    o.scale=(w,w*.74,h)
    o.data.materials.append(ink)
for side in (-1,1):
    for x,y,z,w,d,h,angle in [(.226,-.22,.799,.085,.111,.612,.103),(.109,-.22,.037,.131,.153,.906,.053),(.129,-.266,0,.136,.25,.089,0)]:
        block(ink,side*x,y,z,w,d,h).rotation_euler.y=-side*angle
figure=list(set(s.objects)-before)
def person(x):
    for o in figure:o.location.x+=x
stone=mat('Shell',(.624,.492,.326))
edge=mat('Cap',(.72,.603,.437))
base=mat('Base',(.312,.259,.212))
# Reproduce the city's TintWall multiplier on import for these renders only.
tint=bpy.data.materials['TintWall'].node_tree
socket=tint.nodes['Principled BSDF'].inputs['Base Color']
mult=tint.nodes.new('ShaderNodeMixRGB')
mult.blend_type='MULTIPLY'
mult.inputs[0].default_value=1
mult.inputs[2].default_value=(.737,.577,.387,1.)
tint.links.new(socket.links[0].from_socket,mult.inputs[1])
tint.links.new(mult.outputs[0],socket)
spec={p['part']:p for p in table}
assert set(parts)==set(spec)
def insert(key,x,z,w,h):
    p=spec[key]
    o=put(key,parts[key],(x,0,z))
    o.scale.x=w/p['w']
    o.scale.z=h/p['h']
    return o

def piece(key,x,z,w,h):
    insert(key,x,z,w,h)
    if spec[key]['role'] in ('bars','blind'):
        insert('Win2DarkB' if key.startswith('Blind') else 'Win2WhiteA',x,z,w,h)

def wall(x,width,z,h,m=stone):
    if width>.0001 and h>.0001:block(m,x,.001,z,width,.002,h)

def remove_new(start):
    for ob in list(set(s.objects)-start):bpy.data.objects.remove(ob,do_unlink=True)

# Three real apertures per column. Vary each dimension independently.
start=set(s.objects)
person(1.016)
floors=[(0,3.6,[('ShopDarkA',-4.31,.15,2.78,2.97),('ShopdoorDark',-2.12,.15,1.19,2.97),
                ('DoorBrownRound',-.17,.06,1.76,3.17),('BarsFan',2.06,.81,1.49,1.99),
                ('ShopDarkC',4.38,.15,2.52,2.97)]),
        (3.6,6.85,[('WindoorWhiteA',-4.35,3.94,2.31,2.54),('Win2BrownB',-2.07,4.61,1.04,1.87),
                   ('WintallDarkA',-.13,4.38,1.45,2.1),('BlindWhite',2.06,4.53,1.57,1.95),
                   ('Win3WhiteB',4.38,4.53,2.05,1.95)]),
        (6.85,10.18,[('Win2WhiteRound',-4.35,7.53,1.69,2.22),('Win2BrownRound',-2.07,7.53,1.46,2.22),
                     ('WintallDarkRound',-.13,7.38,1.52,2.37),('Win2WhiteSegment',2.06,7.73,1.57,2.02),
                     ('Win2DarkRound',4.38,7.53,1.6,2.22)])]
for lo,hi,holes in floors:
    l=-6
    for key,x,z,w,h in holes:
        r=x-w/2
        assert r>l and lo<=z<z+h<hi
        assert all(.799<=value/spec[key][field]<=1.301 and value!=spec[key][field] for value,field in [(w,'w'),(h,'h')])
        wall((l+r)/2,r-l,lo,hi-lo)
        wall(x,w,lo,z-lo)
        wall(x,w,z+h,hi-z-h)
        piece(key,x,z,w,h)
        l=x+w/2
    wall((6+l)/2,6-l,lo,hi-lo)
    block(edge,0,-.052,hi-.107,12,.114,.109)
    block(stone,0,-.02,hi-.16,12,.045,.06)
for z in [3.62,6.93,9.96]:
    block(edge,0,-.067,z,12,.154,.061)
for x,w in [(-5.85,.3),(-2.81,.21),(-1.287,.47),(.999,.62),(2.96,.26),(5.82,.36)]:
    block(base,x,-.02,0,w,.046,.62)
block(base,2.06,-.02,0,1.5,.046,.62)
for x,w in [(-4.31,2.78),(-2.12,1.19),(4.38,2.52)]:
    block(base,x,-.12,0,w,.255,.148)
s.cycles.samples=7
for dist,span in [(6,13.9),(20,20)]:
    shot('Wall'+str(dist),dist,(0,0,4.12 if dist==6 else 4.94),span,1640,1160,.096 if dist==6 else -.178)
remove_new(start)
person(-1.016)
s.cycles.samples=4
print('TRIAL WALL OK',flush=True)
if 'wall' in sys.argv:sys.exit(0)
for p in table:
    key,w,h=p['part'],p['w'],p['h']
    start=set(s.objects)
    z=0 if p['role'] in ['door','shop'] or p['of']=='windoor' else .16 if p['of']=='cellar' else 1.11 if p['of']=='small' else .69
    x=-.396
    piece(key,x,z,w,h)
    person(x+w/2+.514)
    for side in [-1,1]:wall(x+side*(w/2+3),6,0,7)
    wall(x,w,0,z)
    wall(x,w,z+h,7-z-h)
    H=max(2.1,z+h)
    span=max(w+1.61,H*1.34)
    for dist in (4,15):
        shot(key+str(dist),dist,(0,0,H*.49),span*(1.10 if dist==4 else 1.61),456,380,.21 if dist==4 else -.18)
    person(-(x+w/2+.514))
    remove_new(start)
print('VIEWS OK',len(parts),'pairs, trial wall at 6 m and 20 m')
