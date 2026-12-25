"""Light the GLB files in isolation. Scenery, lights and ground are outside the game assets."""
import bpy,sys
from pathlib import Path
from math import pi
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from preview import s,shot,sky,light,material,block,args,bg
from promenade import furniture,place
from catalogue import models
draft='draft' in args
w,h=(670,430) if draft else (1200,780)
s.cycles.samples=3 if draft else 6
s.view_settings.exposure=.32
light.rotation_euler=Vector((.73,.65,-.81)).to_track_quat('-Z','Y').to_euler()
light.data.energy=6.1
bg.inputs[1].default_value=.94
floor=material('Plaza',(.16,.16,.153))
nt=floor.node_tree
coord=nt.nodes.new('ShaderNodeTexCoord')
brick=nt.nodes.new('ShaderNodeTexBrick')
for field,value in [('Scale',.49),('Mortar Size',.003),('Mortar Smooth',.01),('Brick Width',.65),('Row Height',.34)]:
    brick.inputs[field].default_value=value
for field,col in [('Color1',(.24,.228,.20,1)),('Color2',(.17,.167,.161,1)),('Mortar',(.08,.076,.068,1))]:
    brick.inputs[field].default_value=col
nt.links.new(coord.outputs['Object'],brick.inputs[0])
nt.links.new(brick.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
ground=block(floor,0,0,-1,5000,5000,.99)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
tree,lamp,seat,bin_,cypress=furniture(material)
def load(name,x=0,y=0,a=0):
    bpy.ops.import_scene.gltf(filepath=str(root/(name+'.glb')))
    obj=bpy.context.selected_objects[0]
    obj.location=(x,y,0)
    obj.rotation_euler.z=a*pi/180
    return obj
views={
   'Flames':((553,54,1.45),(0,0,89),52,122),
   'GovernmentHouse':((33,-143,1.46),(0,-1,20),36,60),
   'CentralBank':((-45,-110,1.46),(0,0,28),30,36),
   'ParkBulvar':((-88,-127,1.42),(0,0,10),29,85),
   'HeydarPalace':((13,-99,1.46),(0,0,8),34,41),
   'HiltonBaku':((-74,-150,1.5),(0,0,45),29,49),
   'MallTwentyEight':((-92,-137,1.42),(-8,-15,10),30,66),
   'ADNSU':((-115,-159,1.44),(-9,-24,11),31,76),
   'CarpetMuseum':((-103,-116,1.45),(-7,-10,10),32,64),
   'CrescentHotel':((59,-332,1.45),(0,0,76),37,102),
   'HeydarCenter':((92,-224,1.45),(0,-8,28),33,107),
   'SocarTower':((142,-281,1.42),(0,0,90),29,46),
   'ButaPalace':((34,-133,1.43),(0,-37,9),37,45),
   'AirportTerminalOne':((123,-306,1.55),(0,-70,12),29,148),
   'CBATower':((-99,-240,1.52),(0,0,76),30,43)
}
for name,(p,q,lens,side) in views.items():
    if any(k in views for k in args) and name not in args:continue
    if name=='Flames':
        objects=[load('FlameSouth',37,-85,-72),load('FlameWest',-53,0,182),load('FlameNorth',15,82,82)]
        for j in range(26):
            objects.append(place(tree,88+j%3*4,-140+j*11,0,j*1.42))
            objects[-1].scale=(1.7,)*3
    else: objects=[load(name)]
    for j in range(4):
        for sign in [-1,1]:
            x=sign*(side+j*7)
            y=(j-2)*11
            o=place(tree,x,y,0,1.75*j)
            o.scale=(1.36,)*3
            objects.extend([o,place(lamp,x+3,y-5),place(seat,x+1,y-5)])
    shot(name,p,q,lens,w,h)
    for o in objects:bpy.data.objects.remove(o,do_unlink=True)
