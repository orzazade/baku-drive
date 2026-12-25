"""Cycles, one GLB reload, one scale figure. Only the table drives the house."""
from pathlib import Path
import json,sys,math
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/"../fronts"))
from layout import layout

name=sys.argv[-1]

bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
for asset in (['Caravanserai','StoneArch','Fountain','Pots','CarpetRack'] if name=='Places' else [name]):
    bpy.ops.import_scene.gltf(filepath=str(root/(asset+'.glb')))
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
block(grey,0,0,-.159,100,100,.159)
block(mat('Road',(.087,.084,.079)),0,0,-.217,240,240,.063)

# A simple articulated silhouette. Crown 1.75 m above its soles.
for x,z,w,h in [(0,1.594,.113,.156),(0,1.448,.07,.093),(0,1.214,.225,.31),(0,.936,.176,.162)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(1.995+x,-.22,z))
    o=bpy.context.object
    o.scale=(w,w*.74,h)
    o.data.materials.append(ink)
for side in (-1,1):
    for x,y,z,w,d,h,angle in [(.226,-.22,.799,.085,.111,.612,.103),(.109,-.22,.037,.131,.153,.906,.053),(.129,-.266,0,.136,.25,.089,0)]:
        block(ink,1.995+side*x,y,z,w,d,h).rotation_euler.y=-side*angle
people=[o for o in s.objects if o.type=='MESH' and o.data.materials[0]==ink]
for key,data in parts.items():
    obj=put(key,data,(0,0,0))
    bpy.context.view_layer.update()
    w,d,h=obj.dimensions
    if key=='Caravanserai':
        obj.location=(-3.581,7.978,0)
        w,h=5.3,4.742
    if name=='Wall': h-=2
    for person in people:
        person.location.x+=w/2-1.3
        if name=='Wall': person.location.y-=d*.5
    for dist in (4,15):
        if key=='Caravanserai':
            shot(key+str(dist),dist,(.11,0,2.18),8.96 if dist==4 else 17,512,400,.089 if dist==4 else -.251)
            continue
        if name=='Wall':
            # Level camera and lens shift preserve the 4 m viewpoint at the foot.
            span=h*1.52
            cam.shift_y=(h*.49-1.4)/span
            shot(key+str(dist),dist+d*.5,(0,-d*.5,1.4),span*(dist+d*.5)/dist,512,400,.095 if dist==4 else -.13)
            cam.shift_y=0
            continue
        shot(key+str(dist),dist,(.26,-.13,max(h*.47,.86)),max(w+2.52,3.3,h*1.54)*(1.15 if dist==4 else 1),512,400,.22 if dist==4 else -.145)
    for person in people:
        person.location.x-=w/2-1.3
        if name=='Wall': person.location.y+=d*.5
    bpy.data.objects.remove(obj,do_unlink=True)
for o in people: bpy.data.objects.remove(o,do_unlink=True)

def camera(key,xyz,target,lens,w=1280,h=820):
    eye.location=xyz
    eye.rotation_euler=(Vector(target)-eye.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=lens
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(root/'views'/(key+'.jpg'))
    bpy.ops.render.render(write_still=True)

if name=='OldCity':
    import random
    table=json.loads((root/'OldCity.json').read_text())
    rng=random.Random(73)
    for side in (-1,1):
        for key,x,y,scale in layout(table):
            if side==1:
                role=next(p['role'] for p in table['pieces'] if p['part']==key)
                keys=[p['part'] for p in table['pieces'] if p['role']==role]
                key=keys[(keys.index(key)+1)%len(keys)]
            obj=put(key,parts[key],(side*x,2*side,y))
            obj.rotation_euler.z=0 if side==1 else math.pi
            obj.scale.x=scale
        block(grey,0,side*(2+table['out']+2),0,24,4,table['ground']+2*table['floor']+.41)
    # Setts and worn flags for the test only. The kit is assembled from the table above.
    shades=[mat('Basalt',(a*.86,a,a*1.13)) for a in (.066,.079,.096,.115,.129)]
    flags=[mat('Lime',(a,a*.91,a*.73)) for a in (.29,.32,.38)]
    cubes={}
    for m in shades+flags:
        cubes[m]=block(m,0,0,-2,1,1,1).data
    for row in range(20):
        paving=row in (0,1,2,17,18,19)
        count=44 if paving else 91
        for i in range(count):
            data=rng.choice(flags if paving else shades)
            h=.066 if paving else rng.uniform(.011,.02)
            put('Sett',cubes[data],(-12+(i+.5+row%2*.5)*24/count,(row-9.5)*.2,h*.5)).scale=(24/count-.008,.193,h)
    s.view_settings.exposure=1.02
    s.cycles.samples=10
    camera('Lane',(-11.99,-.22,1.4),(1,.5,4.15),19)
    camera('Return',(11.98,.24,1.4),(-1,-.5,3.54),20)
if name=='Wall':
    names=[p['name'] for p in json.loads((root/'Wall.json').read_text()) if p['name'].startswith('WallRun')]
    for j,k in enumerate((0,1,2,1,0,2,0,1,2,0)):
        angle=math.radians(26) if j>=5 else 0
        x=4*j-18
        p=Vector((x,.896,0))
        p.rotate(__import__('mathutils').Euler((0,0,angle)))
        p.y-=.896
        # Inside corners overlap. Lift one leg 3 mm to separate coplanar paving.
        if j>=5: p.z=.003
        put(names[k],parts[names[k]],p).rotation_euler.z=angle
    s.cycles.samples=7
    camera('Bend',(5,-33,1.4),(0,2,3.9),27,1536,670)
    camera('Battlements',(-13,-6.9,1.4),(1,.2,4.8),23)
    camera('Inside',(4,12,1.4),(-1,.5,4.2),21)
    camera('Walk',(-7,1.15,9.3),(2,.3,6.53),24)
if name=='Places':
    put('Multani',parts['Caravanserai'],(0,0,0))
    s.cycles.samples=9
    camera('Gate',(4.8,-14,1.4),(3.54,-7.94,2.33),29)
    camera('Court',(2.1,5,1.4),(-6,0,2.1),21)
    camera('Roof',(19,-25,33),(0,0,2.15),25,1420,820)
print('VIEWS OK',name,len(parts),'pieces at 4 and 15 m')
