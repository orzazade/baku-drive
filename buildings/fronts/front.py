"""The rich house of layout.rich() with Blender on the graphics card, from the road.
blender -b --factory-startup -P front.py -- B out=<dir> [8] [30] [pieces] [scale=1.0]"""
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from layout import rich

args=sys.argv[sys.argv.index('--')+1:]
opt=dict(a.split('=') for a in args if '=' in a)
look=args[0]
out=Path(opt.get('out','target'))
out.mkdir(parents=True,exist_ok=True)
scale=float(opt.get('scale',1))
table=json.loads((root/'Stalin.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/'Stalin.glb'))
parts={o.name:o.data for o in s.objects}
for o in list(s.objects): bpy.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES'
bpy.ops.preferences.addon_enable(module='cycles')
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='OPTIX'
    p.get_devices()
    for d in p.devices: d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
except TypeError: pass          # the computer has no OPTIX
s.cycles.samples=48
s.cycles.max_bounces=4
s.cycles.use_denoising=True
if s.cycles.device=='GPU': s.cycles.denoiser='OPTIX'
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=93
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.15
sky=bpy.data.worlds.new('Sky')
s.world=sky
sky.use_nodes=True
sky.node_tree.nodes['Background'].inputs[0].default_value=(.42,.62,1.,1)
sky.node_tree.nodes['Background'].inputs[1].default_value=.8
def put(label,data,at,turn=0):
    o=bpy.data.objects.new(label,data)
    s.collection.objects.link(o)
    o.location=at
    o.rotation_euler.z=turn*3.14159265358979/180
    return o
sun=bpy.data.lights.new('Sun','SUN')
sun.energy=4.6
sun.angle=.01
sun.color=(1.,.93,.82)
put('Sun',sun,(0,0,40)).rotation_euler=Vector((.62,.68,-.7)).to_track_quat('-Z','Y').to_euler()
eye=put('Road',bpy.data.cameras.new('Road'),(0,0,0))
eye.data.clip_end=500
s.camera=eye
def mat(name,rgb):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*rgb,1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
    return m
def block(m,x0,x1,y0,y1,z0,z1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))
    o=bpy.context.object
    o.dimensions=(x1-x0,y1-y0,z1-z0)
    o.data.materials.append(m)
    return o
def shot(label,at,aim,lens,w,h):
    eye.location=at
    eye.rotation_euler=(Vector(aim)-eye.location).to_track_quat('-Z','Y').to_euler()
    eye.data.lens=lens
    s.render.resolution_x,s.render.resolution_y=int(w*scale),int(h*scale)
    s.render.filepath=str(out/(label+'.jpg'))
    bpy.ops.render.render(write_still=True)
stone=mat('Stone',(.6,.5,.33))
block(mat('Road',(.09,.088,.083)),-90,90,-90,90,-.3,-.14)
block(mat('Walk',(.3,.28,.25)),-30,30,-4,0,-.14,0)
dark=mat('Figure',(.05,.06,.08))
out_,g,h=table['out'],table['ground'],table['floor']
if 'pieces' in args:
    new=[q for q in table['pieces'] if 'high' in q or q['role']=='turret']
    wall=None
    for i,q in enumerate(new):
        o=put(q['part'],parts[q['part']],(0,0,0))
        tall=max(q.get('high',7),2.6)
        d=tall*1.5+3
        shot('piece-'+q['part'],(-d*.5,-d,tall*.35),(.1,-.3,tall*.5),36*d/tall/1.75,480,640)
        bpy.data.objects.remove(o,do_unlink=True)
else:
    rows=list(rich(table,look))
    for key,x,y,z,sx,turn in rows: put(key,parts[key],(x,-z,y),turn).scale.x=sx
    roof=g+5*h
    end=8*table['bay']/2
    for j in range(3): put('Side',parts['StalinCrown'+look],(end+out_,2.01+3.2*j,roof),90)
    block(stone,-end-out_,end+out_,out_,14,-.14,roof+.3)
    for a in (-1,1): block(stone,min(a*end,a*(end+out_)),max(a*end,a*(end+out_)),0,out_,-.14,roof)
    # One figure of 1.75 m for the measure.
    for x0,x1,z0,z1 in ((-.2,-.03,0,.85),(.03,.2,0,.85),(-.23,.23,.85,1.48),(-.09,.09,1.5,1.75)):
        block(dark,4.6+x0,4.6+x1,-1.6,-1.38,z0,z1)
    if '8' in args:
        shot(f'front-{look}-8',(-1.2,-8,1.6),(-1.5,0,4.1),21,1100,1400)
        shot(f'front-{look}-8up',(5.2,-8,1.6),(4.0,0,14.5),21,1100,1400)
    if '30' in args: shot(f'front-{look}-30',(-.5,-30,1.6),(-.2,0,13.3),30,1800,1460)
    if 'side' in args: shot(f'front-{look}-side',(21,-23,1.6),(3.5,0,13),30,1600,1400)
print('PICTURES OK',look,args)
