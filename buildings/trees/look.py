"""Quick looks at single plants in the light of the game: white sun 33 degrees high, blue sky, eye 1.4 m.

blender -b --factory-startup -P look.py -- [glb=Trees.glb] [out=target] [sun=side|front|back] [views=3,15,60,leaf] [size=900] [real=1] [thin=.1] Name ...
3 = trunk and lower crown, 15 = whole plant, 60 = whole plant from far (longer lens), leaf = the outer crown from 4 m.
real=1: far views as many points high as on a 1080 screen with 60 degrees. thin=.1: only a tenth of the needles is left, picked by chance,
and all leaves take the mean colour of the whole leaf picture: the worst a game may do to a far tree.
"""
import bpy, sys, struct, json
import numpy as np
from math import radians, tan, atan, sin, cos
from mathutils import Vector as V
from pathlib import Path

root = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
opt = dict(a.split('=',1) for a in args if '=' in a)
names = [a for a in args if '=' not in a]
glb = Path(opt.get('glb',root/'Trees.glb'))
out = Path(opt.get('out',root/'target')); out.mkdir(parents=True,exist_ok=True)
views = opt.get('views','3,15,60').split(',')
size = int(opt.get('size',900))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
parts = {o.name:o for o in bpy.context.selected_objects}
for o in parts.values(): o.hide_render = True
if 'thin' in opt:
    for o in [parts[n] for n in names or parts]:
        me = o.data; n = len(me.polygons); size_,slot = np.empty(n,'f'),np.empty(n,'i'); me.polygons.foreach_get('area',size_); me.polygons.foreach_get('material_index',slot)
        gone = (slot==1)&(size_<.005)&(np.random.default_rng(1).uniform(0,1,n)>float(opt['thin']))
        import bmesh
        b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table()
        bmesh.ops.delete(b,geom=[b.faces[i] for i in np.flatnonzero(gone)],context='FACES'); b.to_mesh(me); b.free()
    for m in bpy.data.materials:
        for x in (m.node_tree.nodes if m.name.startswith('Leaves') and m.node_tree else ()):
            if x.type=='TEX_IMAGE':
                q = np.empty(x.image.size[0]*x.image.size[1]*4,'f'); x.image.pixels.foreach_get(q); q = q.reshape(-1,4)
                q[:] = (np.mean(q**2.2,0))**(1/2.2); x.image.pixels.foreach_set(q.ravel())
s = bpy.context.scene
s.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = ('METAL' if sys.platform=='darwin' else 'OPTIX'); p.get_devices()
for d in p.devices: d.use = d.type==('METAL' if sys.platform=='darwin' else 'OPTIX')
s.cycles.device = 'GPU'
s.cycles.samples = int(opt.get('samples',48))
s.cycles.max_bounces = 3
s.cycles.use_denoising = False
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 93
s.view_settings.look = 'AgX - Medium High Contrast'
s.view_settings.exposure = float(opt.get('exposure',.2))
s.world = bpy.data.worlds.new('Sky'); s.world.use_nodes = True
nt = s.world.node_tree
co,sep,ramp = [nt.nodes.new('ShaderNode'+k) for k in ('TexCoord','SeparateXYZ','ValToRGB')]
ramp.color_ramp.elements[0].color = (.62,.74,.9,1)
ramp.color_ramp.elements[1].color = (.13,.27,.62,1)
ramp.color_ramp.elements[1].position = .7
nt.links.new(co.outputs['Generated'],sep.inputs[0]); nt.links.new(sep.outputs['Z'],ramp.inputs[0])
nt.links.new(ramp.outputs[0],nt.nodes['Background'].inputs[0])
sun = bpy.data.lights.new('Sun','SUN'); sun.energy = 5; sun.color = (1,.95,.87); sun.angle = .0093
lamp = bpy.data.objects.new('Sun',sun); s.collection.objects.link(lamp)
turn = radians({'side':-125,'front':-65,'back':115}[opt.get('sun','side')])
lamp.rotation_euler = V((-cos(turn)*cos(radians(33)),-sin(turn)*cos(radians(33)),-sin(radians(33)))).to_track_quat('-Z','Y').to_euler()
eye = bpy.data.objects.new('Eye',bpy.data.cameras.new('Eye')); s.collection.objects.link(eye); s.camera = eye
def ground(name,rgb,x,y,z,w,l):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,z)); o = bpy.context.object; o.scale = (w,l,1)
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (*rgb,1); b.inputs['Roughness'].default_value = .9
    o.data.materials.append(m)
ground('Paving',(.36,.33,.29),0,0,0,400,400)
def shot(file,pos,aim,fov,w=size,h=size):
    eye.location = pos; eye.rotation_euler = (V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
    eye.data.sensor_fit = 'VERTICAL'; eye.data.angle = fov
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage = w,h,100
    s.render.filepath = str(out/(file+'.jpg')); bpy.ops.render.render(write_still=True)
for name in names or parts:
    o = parts[name]; o.hide_render = False
    top = max(c[2] for c in o.bound_box); wide = max(max(abs(c[0]),abs(c[1])) for c in o.bound_box)
    for v in views:
        if v=='leaf':
            # Stand 4 m outside the crown and look at its edge at eye level or up.
            z = top*.62 if top>3 else top*.6
            shot(name+'_leaf',(0,-wide-4,1.4),(0,-wide*.6,z),radians(26))
            continue
        dist = float(v)
        if dist<=4:
            shot(f'{name}_{v}',(0,-dist,1.4),(0,0,min(1.9,top*.6)),radians(62))
        else:
            lo,hi = atan(-1.6/dist),atan((top*1.06-1.4)/(dist-wide*.5))
            fov = max(hi-lo,2*atan((wide+.4)/dist))*1.05
            px = max(8,round(1080*fov/radians(60))) if opt.get('real') else size
            shot(f'{name}_{v}',(0,-dist,1.4),(0,0,1.4+dist*tan((lo+hi)/2)),fov,px,px)
    o.hide_render = True
