"""Pictures of one vehicle from the driver's height, on the graphics card.
blender -b --factory-startup -P views.py -- Cars.glb Name "(r,g,b)" /tmp/folder view [view ...] [studio]
view: angle in degrees (0 = from the left flank, -90 = from the front, 90 = from behind), distance in metres from the body, lens in mm
[, height of the eye, height, y and x of the point looked at]. For example -40,4,32 and 40,10,60."""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
f, name, tint = a[:3]
folder = Path(a[3]); folder.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(f).resolve()))
s=bpy.context.scene
for o in list(s.objects):
    if o.type=='MESH' and o.name!=name: bpy.data.objects.remove(o)
o=s.objects[name]
tc=[((c/255+.055)/1.055)**2.4 for c in eval(tint)]
for m in o.data.materials:
    if m.name.startswith('TintPaint'):
        nt=m.node_tree; b=nt.nodes['Principled BSDF']; l=b.inputs[0].links[0]; src=l.from_socket
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*tc,1); nt.links.new(mx.outputs[2],b.inputs[0])
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
s.render.engine='CYCLES'; s.cycles.device='GPU'; s.cycles.samples=40; s.cycles.use_denoising=True; s.cycles.max_bounces=5
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=-.1
views=[v for v in a[4:] if v!='studio']; W,H=1200,675
s.render.resolution_x,s.render.resolution_y=W,H; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=92
if 'studio' in a:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from studio import setup
    co,cam,so=setup(s)
else:
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree
    bg=nt.nodes['Background']; tcoord=nt.nodes.new('ShaderNodeTexCoord'); xyz=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB')
    e=r.color_ramp.elements; e[0].position=0; e[0].color=(1.0,1.05,1.12,1); e[1].position=.6; e[1].color=(.20,.36,.70,1)
    nt.links.new(tcoord.outputs['Generated'],xyz.inputs[0]); nt.links.new(xyz.outputs['Z'],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0])
    # Clouds, so that paint and glass have something to mirror.
    cl=nt.nodes.new('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value=2.6; cl.inputs['Detail'].default_value=7; cr=nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position=.47; cr.color_ramp.elements[1].position=.62; cm=nt.nodes.new('ShaderNodeMix'); cm.data_type='RGBA'; cm.inputs[7].default_value=(1.7,1.7,1.72,1)
    nt.links.new(tcoord.outputs['Generated'],cl.inputs[0]); nt.links.new(cl.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],cm.inputs[0]); nt.links.new(r.outputs[0],cm.inputs[6]); nt.links.new(cm.outputs[2],bg.inputs[0])
    sun=bpy.data.lights.new('s','SUN'); sun.energy=4.2; sun.angle=.01; sun.color=(1,.95,.87); so=bpy.data.objects.new('s',sun); s.collection.objects.link(so)
    def mat(n,c,rough=.85,noise=0):
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
        if noise:
            t=m.node_tree.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise; t.inputs['Detail'].default_value=8; q=m.node_tree.nodes.new('ShaderNodeValToRGB')
            q.color_ramp.elements[0].color=(*[x*.6 for x in c],1); q.color_ramp.elements[1].color=(*[x*1.4 for x in c],1)
            tc=m.node_tree.nodes.new('ShaderNodeTexCoord'); m.node_tree.links.new(tc.outputs['Object'],t.inputs[0]); m.node_tree.links.new(t.outputs[0],q.inputs[0]); m.node_tree.links.new(q.outputs[0],b.inputs[0])
        return m
    def box(m,p,d):
        bpy.ops.mesh.primitive_cube_add(size=1,location=p); q=bpy.context.object; q.scale=d; q.data.materials.append(m)
    road=mat('r',(.09,.088,.085),.9,40); st=mat('s',(.42,.36,.28),.9,3); gl=mat('g',(.03,.04,.05),.1); tree=mat('t',(.05,.08,.03))
    bpy.ops.mesh.primitive_plane_add(size=160); bpy.context.object.data.materials.append(road)
    for sx in (-1,1):
      far=1 if sx<0 else 2.6
      if 1:
        box(st,(sx*13*far,0,5),(1,70,10))
        box(mat('k',(.3,.29,.27)),(sx*9.5,0,.06),(6,80,.13))
        for i in range(-9,10):
            for j in range(3): box(gl,(sx*(13*far-.55),i*3.6,2+3.2*j),(.2,1.5,2))
            if i%3==0 and sx<0: box(tree,(-11,i*3.6+1,3.4),(1.6,2.8,3))
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co
L,WW,HH=o.dimensions.y,o.dimensions.x,o.dimensions.z
for i,v in enumerate(views):
    q=[float(x) for x in v.split(',')]; ang=math.radians(q[0]); dist=q[1]; lens=q[2]; h=q[3] if len(q)>3 else 1.4; tz=q[4] if len(q)>4 else HH*.47; ty=q[5] if len(q)>5 else 0; tx=q[6] if len(q)>6 else 0
    d=Vector((math.cos(ang),math.sin(ang),0)); rad=abs(d.x)*WW/2+abs(d.y)*L/2
    co.location=Vector((tx,ty,0))+d*(dist+(rad if len(q)<=5 else 0))+Vector((0,0,h)); cam.lens=lens
    co.rotation_euler=(Vector((tx,ty,tz))-co.location).to_track_quat('-Z','Y').to_euler()
    # sun 33 degrees high, over the left shoulder of the viewer
    if so: az=ang+math.radians(-50); so.rotation_euler=(-Vector((math.cos(az)*.84,math.sin(az)*.84,.545))).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(folder / ('%s_%d.jpg' % (name, i))); bpy.ops.render.render(write_still=True)
