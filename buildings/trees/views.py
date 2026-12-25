"""Proofs made from the shipped meshes, at car eye level."""
import bpy
from mathutils import Vector as V
from math import radians, atan, tan, tau
from pathlib import Path
import sys, random, json

root = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'Trees.glb'))
parts = {o.name:o for o in bpy.context.selected_objects}
sizes = json.loads((root/'trees.json').read_text())
s = bpy.context.scene
s.render.engine = 'CYCLES'
p = bpy.context.preferences.addons['cycles'].preferences     # on the graphics card where there is one
for kind in ('OPTIX','METAL'):
    try: p.compute_device_type = kind
    except TypeError: continue
    p.get_devices()
    for d in p.devices: d.use = d.type==kind
    if any(d.use for d in p.devices): s.cycles.device = 'GPU'; break
s.cycles.samples = 12 if 'draft' in args else 64
s.cycles.max_bounces = 2
s.cycles.use_denoising = False
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 96
s.view_settings.look = 'AgX - Medium High Contrast'
s.view_settings.exposure = .55
s.world = bpy.data.worlds.new('Sky')
s.world.use_nodes = True
nt = s.world.node_tree
bg = nt.nodes['Background']
bg.inputs[1].default_value = .85
coord = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (1.24,1.39,1.6,1)
ramp.color_ramp.elements[1].color = (.135,.355,.705,1)
ramp.color_ramp.elements[1].position = .7
nt.links.new(coord.outputs['Generated'],sep.inputs[0])
nt.links.new(sep.outputs['Z'],ramp.inputs[0])
nt.links.new(ramp.outputs[0],bg.inputs[0])
sun = bpy.data.lights.new('Side','SUN')
sun.energy = 5.1
sun.color = (1,.856,.69)
sun.angle = .045
light = bpy.data.objects.new('Light',sun)
s.collection.objects.link(light)
light.rotation_euler = V((.78,.42,-.85)).to_track_quat('-Z','Y').to_euler()
camera = bpy.data.cameras.new('Road')
eye = bpy.data.objects.new('Eye',camera)
s.collection.objects.link(eye)
s.camera = eye


def shot(file,position,target,lens,w,h):
    eye.location = position
    eye.rotation_euler = (V(target)-V(position)).to_track_quat('-Z','Y').to_euler()
    camera.lens = lens
    s.render.resolution_x,s.render.resolution_y = w,h
    (root/file).parent.mkdir(exist_ok=True,parents=True)
    s.render.filepath = str(root/(file+'.jpg'))
    bpy.ops.render.render(write_still=True)


def material(name,rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*rgb,1)
    return m


def box(m,x,y,z,w,l,h):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2))
    block = bpy.context.object
    block.dimensions = (w,l,h)
    block.data.materials.append(m)
    return block


def person():
    coat = material('Indigo',(.029,.066,.112))
    pants = material('Denim',(.035,.038,.048))
    skin = material('Wood',(.34,.178,.088))
    human = []
    def limb(m,p,q,w,b):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=(V(p)+V(q))*.5)
        o = bpy.context.object
        o.scale = w,b,(V(q)-V(p)).length*.5
        o.rotation_euler = (V(q)-V(p)).to_track_quat('Z','Y').to_euler()
        o.data.materials.append(m)
        human.append(o)
    limb(skin,(0,0,1.49),(0,0,1.75),.093,.111)
    limb(skin,(0,0,1.38),(0,0,1.57),.069,.067)
    limb(coat,(0,0,.79),(0,0,1.52),.207,.145)
    limb(pants,(0,0,.739),(0,0,1.025),.17,.13)
    for side in (-1,1):
        x = .101*side
        limb(pants,(x,0,.97),(x,.074*side,.42),.09,.105)
        limb(pants,(x,.074*side,.57),(1.17*x,.11*side,.046),.069,.072)
        limb(pants,(1.17*x,.11*side-.065,0),(1.17*x,.11*side-.065,.118),.068,.147)
        limb(coat,(1.53*x,0,1.452),(2.36*x,.021,1.04),.071,.078)
        limb(coat,(2.36*x,.02,1.15),(2.48*x,-.061,.865),.054,.06)
        limb(skin,(2.48*x,-.061,.926),(2.49*x,-.074,.744),.042,.05)
    return human


stone = material('Paving',(.29,.266,.233))
for o in parts.values():
    o.hide_render = True

if 'street' not in args:
    box(stone,0,0,-.126,200,200,.125)
    people = [] if 'near' in args else person()
    for name,meta in sizes.items():
        if 'near' in args:
            if name in ('OliveA','EldarPineC','PlaneB','Oleander','PalmB','MulberryA'):
                parts[name].hide_render = False
                shot('target/near'+name,(0,-3,1.4),(0,0,1.82),32,720,720)
                parts[name].hide_render = True
            continue
        if args and 'all' not in args and name not in args:
            continue
        o = parts[name]
        o.hide_render = False
        height = max(1.75,meta['height_m'])
        width = meta['crown_width_m']
        x = -max(1,min(2,width*.58+.4))
        for body in people:
            body.location.x += x
        for dist in (4,15):
            # At four metres keep the pavement and bark in shot on tall trees.
            top = min(height,4.25) if dist==4 else height
            bottom = atan(-1.65/dist)
            high = atan((top-1.4+.27)/dist)
            angle = (bottom+high)*.5
            span = max(2*tan((high-bottom)*.5)*1.15,(abs(x)+.42)*2/dist,
                       (width+1.3)/dist if dist==15 else 0)
            if dist==15:
                high = max(atan((v.co.z-1.4)/(dist+v.co.y)) for v in o.data.vertices)
                if name=='TreePit':
                    high = atan(.55/dist)
                angle = (bottom+high)*.5
                span = max(span,2*tan((high-bottom)*.5)*1.14)
            shot(f'target/{name}{dist}',(0,-dist,1.4),(0,0,1.4+dist*tan(angle)),
                 36/span,600,600)
        for body in people:
            body.location.x -= x
        o.hide_render = True

if 'street' in args:
    tar = material('Tar',(.085,.084,.08))
    ivory = material('Stripe',(.78,.74,.64))
    lawn = material('Grass',(.139,.184,.053))
    wall = material('Limestone',(.52,.415,.286))
    box(tar,0,100,-.1,8,200,.1)
    box(lawn,0,100,-.25,650,660,.225)
    for i in range(20):
        box(ivory,0,i*10+2,.001,.116,3,.002)
    for sign in (-1,1):
        box(stone,sign*5.81,100,-.08,3.62,200,.205)
        box(ivory,sign*4.06,100,.124,.12,200,.03)
        box(lawn,sign*4.98,100,.125,1.54,200,.009)
        box(wall,sign*7.61,100,0,.18,200,.71)
        box(stone,sign*7.61,100,.71,.25,200,.085)
    rng = random.Random(497)
    roster = [k for k in sizes if k.startswith(('Olive','Eldar','Plane','Mulberry','Cypress','Acacia','Palm'))
              and not k.endswith('Bare')]
    seen = []
    def family(name):
        return name[:-1]
    for i in range(60):
        names = [k for k in roster if family(k) not in [family(n) for n in seen[-3:]]]
        name = rng.choice(names)
        seen.append(name)
        obj = bpy.data.objects.new('Copy',parts[name].data)
        s.collection.objects.link(obj)
        sign = -1 if i%2==0 else 1
        obj.location = (sign*rng.uniform(4.83,5.13),3.7+i*3.25+rng.uniform(-.66,.66),.134)
        obj.rotation_euler.z = rng.random()*tau
        obj.scale = (rng.uniform(.85,1.15),)*3
    assert len(seen)==60 and set(seen)==set(roster)
    for side in (seen[::2],seen[1::2]):
        assert all(family(a)!=family(b) for a,b in zip(side,side[1:]))
    print('STREET PASS',len(seen),'trees over 200 m',seen,flush=True)
    for i,y in enumerate(() if 'join' in args else (.3,67,132)):
        shot(f'views/Street{i+1}',(-1.2,y,1.4),(-.8,y+17,4.16),23,1440,810)
    for obj in list(s.objects):
        if obj.type=='MESH':
            obj.hide_render = True
    box(stone,0,0,-.141,100,100,.14)
    for i in range(-2,3):
        hedge = bpy.data.objects.new('Join',parts['HedgePiece'].data)
        s.collection.objects.link(hedge)
        hedge.location.x = i*2
    shot('views/HedgeJoin',(1.3,-4,1.4),(0,0,.54),21,1280,480)
