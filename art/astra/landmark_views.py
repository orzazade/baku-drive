"""Street-height studies of the exported meshes. Surroundings are for lighting and scale."""
from pathlib import Path
from math import pi, cos, sin
from mathutils import Vector
import sys, random, bpy
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from preview import s, light, shot, material, block, args
from promenade import Object, place, furniture
rng=random.Random(419)
s.cycles.samples=3 if 'draft' in args else 12
s.view_settings.exposure=.09
light.rotation_euler=Vector((.89,.58,-.83)).to_track_quat('-Z','Y').to_euler()
light.data.energy=6.3
draft='draft' in args
width=840 if draft else 1680
height=540 if draft else 1080
tree,lamp,bench,urn,cypress=furniture(material)
bpy.ops.import_scene.gltf(filepath=str(root/'House_Far.glb'))
shell=bpy.context.selected_objects[0]
for x,y,angle,h in [(-32,27,0,1),(-12.4,29,0,.84),(7.2,27,0,.75),(26.8,22,0,1.20),
                     (-32,0,-pi/2,1.14),(48,7,pi/2,.88)]:
    place(shell.data,x,y,-.2,angle).scale=(1,1,h)
bpy.data.objects.remove(shell,do_unlink=True)
for j,(x,y) in enumerate([(-21,2),(-17,12),(-13,18),(-6,15),(3,22),(11,16),(16,8),(20,1),
                          (26,4),(-24,-9),(-27,-18),(34,3),(-27,-23),(38,0)]):
    size=rng.uniform(1.04,1.74)
    place(tree,x,y,0,j*1.39).scale=(size,)*3
    if j%3==0: place(cypress,x-2,y+2).scale=(1.1,1.1,1.28)
grey=material('Silver granite',(.215,.204,.191))
iron=material('Iron',(.022,.022,.021))
block(grey,0,0,-.17,500,500,.146)
p=Object()
flags=[material('Paving',(.22+i*.014,.215+i*.013,.197+i*.011)) for i in range(8)]
for k in flags:
    nt=k.node_tree
    tex=nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=26
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.004
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'],tex.inputs[0])
    nt.links.new(tex.outputs[0],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
for j in range(-99,47):
    for i in range(-44,64):
        a,b=.64*(i+.5*(j%2)),.38*j
        p.face(rng.choice(flags),(a,b,0),(a+.635,b,0),(a+.635,b+.375,0),(a,b+.375,0))
place(p.finish('Paving'),0,0)
for x in [-10.8,10.8]:
    place(lamp,x,-8)
    place(bench,x+1.45,-8)
    place(urn,x-1,-8)
    place(lamp,x,-19)

def load(name):
    bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')))
    return bpy.context.selected_objects[0]

# Same camera and test square, simple volumes as a baseline for each landmark.
mass=material('Blockout',(.42,.402,.374))
simple=Object()
for x,w in [(-11.685,9.63),(0,5.54),(11.685,9.63)]:
    simple.box(mass,x,0,-.1,w,2.71,8.4)
for x in (-4.82,4.82):
    simple.box(mass,x,0,4.6,4.10,2.71,3.7)
for x in (-13.23,13.23):
    simple.tube(mass,(x,0,-.1),(x,0,10.9),2.46,10)
proxy=place(simple.finish('Plain gate'),0,0)
gate=load('DoubleGates')
p=Object()
for x in [-7.4,-2.22,2.22,7.4]:
    for y in [-3.2,-4.84,-6.48,-8.12]:
        for a,b,r,q in [(0,.1,.126,.098),(.1,.16,.098,.073),(.16,.65,.061,.049),(.65,.71,.08,.071),(.71,.82,.071,.01)]:
            p.tube(iron,(x,y,a),(x,y,b),r,10,q)
posts=place(p.finish('Bollards'),0,0)
def comparison(name,obj,proxy,p,q,lens):
    obj.hide_render=True
    shot(name+'-grey',p,q,lens,width,height)
    bpy.data.objects.remove(proxy,do_unlink=True)
    obj.hide_render=False
    shot(name,p,q,lens,width,height)

comparison('gates',gate,proxy,(3.12,-25.6,1.42),(0,0,4.52),22)
shot('passage',(-4.82,-11.4,1.42),(-2.42,0,3.65),23,width,height)
for obj in [gate,posts]: bpy.data.objects.remove(obj,do_unlink=True)
tower=load('MaidenTower')
light.rotation_euler=Vector((-.84,.53,-.83)).to_track_quat('-Z','Y').to_euler()
simple=Object()
simple.tube(mass,(0,0,-3),(0,0,26.5),8.25,15)
for i in range(4):
    plan=[(7,-3),(18.7,-1.5),(18.7,1.5),(7,3)]
    a,b=plan[i-1],plan[i]
    simple.face(mass,(*a,-3),(*b,-3),(*b,26.5),(*a,26.5))
proxy=place(simple.finish('Plain tower'),0,0)
comparison('maiden',tower,proxy,(36,-34,1.42),(4.9,0,13.5),28)
light.rotation_euler=Vector((.79,.74,-.81)).to_track_quat('-Z','Y').to_euler()
shot('drum',(-12.5,-17,1.42),(-3.2,-4,6.4),21,width,height)
