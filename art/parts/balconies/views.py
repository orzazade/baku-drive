"""Cycles, one GLB reload, one scale figure, assembled trial walls."""
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))

table={i["part"]:i for i in json.loads((root/"parts.json").read_text())}
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/("Balconies.glb")))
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
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(1.13+x,-.22,z))
    o=bpy.context.object
    o.scale=(w,w*.74,h)
    o.data.materials.append(ink)
for side in (-1,1):
    for x,y,z,w,d,h,angle in [(.226,-.22,.799,.085,.111,.612,.103),(.109,-.22,.037,.131,.153,.906,.053),(.129,-.266,0,.136,.25,.089,0)]:
        block(ink,1.13+side*x,y,z,w,d,h).rotation_euler.y=-side*angle
# Per-slot sample colours. Source tint surfaces remain neutral.
for name,rgb in [('TintMetal',(.061,.069,.074)),('TintStone',(.78,.618,.422)),
                 ('TintPaint',(.286,.128,.059)),('TintCloth',(.6,.074,.039)),('TintSign',(.032,.187,.175))]:
    tree=bpy.data.materials[name].node_tree
    base=tree.nodes.get('Principled BSDF').inputs['Base Color']
    source=base.links[0].from_socket
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.inputs[2].default_value=(*rgb,1)
    tree.links.new(source,mix.inputs[1])
    tree.links.new(mix.outputs[0],base)
wall=mat('Aghlay',(.61,.488,.335))
support=block(wall,0,.091,0,12,.18,5)
assert parts.keys()==table.keys()
for key,p in table.items():
    h=p['h']
    base=.16 if h>1.6 else 1.03-h*.46
    if key.startswith('Awn'): base=1.62
    obj=put(key,parts[key],(-.25 if key!='Washing' else -.52,0,base))
    for d in (4,15):
        side=-.68 if p['role']=='end' or key in ('SignBlade','BalScrollFoot','BalBalusterFoot','PipeFoot','GasBend') else -.275
        shot(key+str(d),d,(.08,-.21,1.47 if h>2 else 1.29 if key.startswith('Awn') else 1.16),5.14 if h>2 else 4.57 if key.startswith('Awn') or key=='Washing' else 3.64,432,352,side if d==4 else -.17)
    bpy.data.objects.remove(obj,do_unlink=True)
bpy.data.objects.remove(support,do_unlink=True)
# The same 14 m frontage refitted three times, so all 11 styles have all 3 widths.
for obj in s.objects:
    if obj.type=='MESH' and obj.active_material==ink:
        obj.location.x-=2.05
        obj.location.y-=1.85
block(wall,0,.502,0,14,1,14.65)
stone=mat('Sills',(.72,.61,.458))
pane=mat('Door glass',(.063,.086,.111))
frame=mat('Timber',(.187,.113,.067))
bays=[(-5.7,1.5,.6),(-2.81,3.2,.9),(2.92,7,1.5)]
trial_windows=[]
for floor in range(4):
    y=2.23+3.1*floor
    block(stone,0,.022,y-.112,14,.086,.087)
    for x,w,d in bays:
        n=1 if w<2 else 2 if w<4 else 4
        for i in range(n):
            u=x+(i-(n-1)/2)*w/n
            window_start=set(s.objects)
            block(frame,u,0,y+.06,1.049,.04,2.407)
            block(pane,u,-.026,y+.125,.942,.017,2.254)
            block(stone,u,-.038,y+2.449,1.218,.136,.08)
            block(frame,u,-.046,y+.119,.044,.03,2.27)
            block(frame,u,-.046,y+1.957,.95,.03,.048)
            if floor==0 or (floor==1 and u>5):
                trial_windows.extend(set(s.objects)-window_start)
s.cycles.samples=5
for index,styles in enumerate([['Scroll','Plain','Fan','Baluster'],['Panel','Plaster','Glass','Wood'],
                               ['White','Brown','Tin','TinB']]):
    assembled=[]
    def place(name,x,y,scale=1):
        ob=put(name,parts[name],(x,0,y))
        ob.scale=(scale,depth/.9,1)
        assembled.append(ob)
    for floor,style in enumerate(styles):
        y=2.23+3.1*floor
        for x,w,depth in bays:
            prefix='Bal'+style.removesuffix('B')
            span=w-.3
            n=round(span)
            for j in range(n):
                alt=style=='TinB' or (style in ('White','Brown','Tin') and j%3==1)
                place(prefix+('BMid' if alt else 'Mid'),x+span*((j+.5)/n-.5),y,span/n)
            for side in (-1,1): place(prefix+'End',x+side*(w-.15)/2,y,-side)
            foot=prefix+'Foot'
            if foot in parts:
                count=max(2,round(w/1.9)+1)
                for i in range(count):
                    place(foot,x+(w-.54)*(i/(count-1)-.5),y-table[foot]['h'])
    shot('Wall'+str(index),8,(0,0,5.53),19.4,1590,1610,.037)
    for o in assembled: bpy.data.objects.remove(o,do_unlink=True)
# Inspect the shop and service joins on the same wall.
for o in trial_windows: bpy.data.objects.remove(o,do_unlink=True)
for x,style in [(-4.6,'Flat'),(-.7,'Stripe'),(3.2,'Barrel')]:
    block(pane,x,-.026,0,3.24,.04,2.56)
    for dx in (-1.57,0,1.57): block(frame,x+dx,-.07,0,.083,.08,2.58)
    for i in (-1,0,1):
        put('Sign',parts['SignBox'],(x+i,0,3.17))
        put('Awning',parts['Awn'+style+'Mid'],(x+i,0,2.24))
    for i in (-1,1):
        put('Cap',parts['SignEnd'],(x+1.5225*i,0,3.17)).scale.x=-i
        put('End',parts['Awn'+style+'End'],(x+1.526*i,0,2.24)).scale.x=-i
for i in range(12):
    put('Gas',parts['Gas'],(i-6.25,0,4.076))
    put('Cable',parts['Cables'],(i-6,0,5.034))
put('Bend',parts['GasBend'],(5.4,0,4.127))
put('Rise',parts['GasDown'],(5.517,0,4.451))
for i in range(6): put('Pipe',parts['Pipe'],(5.13,0,.45+i))
for name,x,y in [('PipeTop',5.13,6.45),('PipeFoot',5.13,.113),('SignBlade',1.24,2.3),
                 ('LampLantern',-2.63,2.51),('Meter',-6.565,.91),('SignPlaque',-2.645,1.33),
                 ('Camera',4.91,3.14),('CoolerOld',-4.68,4.19),('CoolerPair',6.14,3.55),
                 ('Washing',-.89,4.25),('DishSmall',3.5,4.24),('Flag',-2.09,5.43),
                 ('LampShade',5.91,2.57),('Plaque',5.91,1.17)]:
    put(name,parts[name],(x,0,y))
shot('Services',8,(0,0,3.1),17.3,1840,1010,-.136)
print('VIEWS OK',len(table),'parts at 4 and 15 m, three 14 m walls at 8 m')
