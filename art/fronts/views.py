"""Cycles, one GLB reload, one scale figure. Only the table drives the house."""
from pathlib import Path
import json,sys,math
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from layout import layout

name=sys.argv[-1]
table=json.loads((root/(name+'.json')).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')))
parts={o.name:o.data for o in s.objects}
for o in list(s.objects):
    bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=2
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
block(grey,0,0,-.159,52,6,.159)
block(mat('Road',(.087,.084,.079)),0,0,-.217,240,240,.063)
block(mat('Kerb',(.4,.393,.355)),0,-3,-.155,52,.18,.157)
# A simple articulated silhouette. Crown 1.75 m above its soles.
for x,z,w,h in [(0,1.594,.113,.156),(0,1.448,.07,.093),(0,1.214,.225,.31),(0,.936,.176,.162)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(1.995+x,-.22,z))
    o=bpy.context.object
    o.scale=(w,w*.74,h)
    o.data.materials.append(ink)
for side in (-1,1):
    for x,y,z,w,d,h,angle in [(.226,-.22,.799,.085,.111,.612,.103),(.109,-.22,.037,.131,.153,.906,.053),(.129,-.266,0,.136,.25,.089,0)]:
        block(ink,1.995+side*x,y,z,w,d,h).rotation_euler.y=-side*angle
for p in table['pieces']:
    key=p['part']
    obj=put(key,parts[key],(0,0,0))
    assert obj.name==key
    bpy.context.view_layer.update()
    height=max(2.1,obj.dimensions.z)
    support=None
    if p['role'] in ('hang','corner','band'):
        support=block(grey,0,.08,0,3.17,.158,max(2.2,height))
    for d in (4,15):
        shot(key+str(d),d,(.21,-.13,height*.47),max(5.4,height*1.55)*(1.09 if d==4 else 1),432,336,.247 if d==4 else -.148)
    bpy.data.objects.remove(obj,do_unlink=True)
    if support: bpy.data.objects.remove(support,do_unlink=True)
for key,x,z,scale in layout(table):
    put(key,parts[key],(x,0,z)).scale.x=scale
bpy.context.view_layer.update()
height=max(o.location.z+o.dimensions.z for o in s.objects if o.type=='MESH')
block(grey,0,5+table['out'],0,24,10,height-.03)
for i in range(25):
    block(grey,i-12,-1.38,0,.992,2.711,.009)
s.cycles.samples=7
shot(name+'8',8,(.32,0,3.61),15,1200,850,.32)
shot(name+'30',30,(0,0,height*.46),max(30,height*1.27),1200,1050,.224)
print('VIEWS OK',name,len(parts),'parts, 24 m house',height,'m tall')
