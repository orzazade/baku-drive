"""Cycles, one GLB reload, one scale figure. Only the table drives the house."""
from pathlib import Path
import json,sys,math
import bpy
from mathutils import Vector
root=Path.cwd()
sys.path.insert(0,str(root))

name=sys.argv[-1]
table=json.loads((root/(name.lower()+'.json')).read_text())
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
def shot(label,d,aim,span,width,height,side=.18,altitude=1.4):
    eye.location=(d*side,-d,altitude)
    eye.rotation_euler=(Vector(aim)-eye.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=36*d/span
    s.render.resolution_x=width
    s.render.resolution_y=height
    s.render.filepath=str(root/'target'/(label+'.jpg'))
    bpy.ops.render.render(write_still=True)

grey=mat('Pavement',(.28,.255,.22))
ink=mat('Scale',(.048,.061,.074))
block(grey,0,0,-.159,96,16 if name=="Roofs" else 6,.159)
block(mat('Road',(.087,.084,.079)),0,0,-.217,240,240,.063)
block(mat('Kerb',(.4,.393,.355)),0,-3,-.155,96,.18,.157)
# A simple articulated silhouette. Crown 1.75 m above its soles.
for x,z,w,h in [(0,1.594,.113,.156),(0,1.448,.07,.093),(0,1.214,.225,.31),(0,.936,.176,.162)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(1.995+x,-.22,z))
    o=bpy.context.object
    o.scale=(w,w*.74,h)
    o.data.materials.append(ink)
for side in (-1,1):
    for x,y,z,w,d,h,angle in [(.226,-.22,.799,.085,.111,.612,.103),(.109,-.22,.037,.131,.153,.906,.053),(.129,-.266,0,.136,.25,.089,0)]:
        block(ink,1.995+side*x,y,z,w,d,h).rotation_euler.y=-side*angle
figure=[o for o in s.objects if o.type=='MESH' and o.data.materials[0]==ink]
for p in table['pieces']:
    key=p['part']
    obj=put(key,parts[key],(0,0,0))
    bpy.context.view_layer.update()
    w,d,h=obj.dimensions
    x=max(1.95,w/2+.43)
    if w>6: x=w/2+1.33
    for o in figure: o.location.x+=x-1.995
    for dist in (4,15):
        span=max(4.28,h*1.36,w+1.65)
        if name=='Roofs' and w>6:
            # Measure to the near eave. The camera would be inside a 10 x 8 roof otherwise.
            for o in figure: o.location.y-=d/2
            shot(key+str(dist),dist+d/2,(.15,0,1),span*(1+d/(2*dist))*1.19,480,392,.015)
            for o in figure: o.location.y+=d/2
            continue
        shot(key+str(dist),dist,(.25,0,max(1.,h*.48)),span*(1.14 if dist==4 else 1.035),480,392,.26 if dist==4 else -.19)
    if name=='Roofs':
        shot(key+'Hill',max(5,w),(.15,0,h*.44),span*(1.31 if w>6 else 1.19),480,392,.4,1.4+max(3,w*.54))
    for o in figure: o.location.x-=x-1.995
    bpy.data.objects.remove(obj,do_unlink=True)
if name=='Shops':
    for o in figure: o.hide_render=True
    width=table['bay']
    count=len(table['pieces'])
    for j,p in enumerate(table['pieces']):
        put(p['part'],parts[p['part']],((j+.5-count/2)*width,0,0))
    block(grey,0,2+table['out'],0,count*width,4,table['ground'])
    for i in range(-count*2,count*2):
        block(grey,i*.88,-1.46,0,.874,2.88,.007)
    for j in range(count//5):
        x=(5*j+2.5-count/2)*width
        eye.location=(x,-5,1.4)
        eye.rotation_euler=(Vector((x,0,1.4))-eye.location).to_track_quat('-Z','Y').to_euler()
        cam.lens=36*5/18.9
        s.render.resolution_x,s.render.resolution_y=1920,606
        s.render.filepath=str(root/'target'/('Street%d.jpg'%j))
        bpy.ops.render.render(write_still=True)
print('VIEWS OK',name,len(parts),'pairs at 4 and 15 m')
