"""Test pictures: a road, the pieces in rows of 60 m, the eye of a driver (1.2 m up), in the light of the game (white sun, 33 degrees high).
flock /tmp/baku-heavy.lock nice blender -b --factory-startup -P road-walls/view.py -- RoadWalls.glb out=<folder> [only=name,name]"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); src = [x for x in a if '=' not in x][0]; out = opt.get('out', '/tmp/baku-out/road-walls'); os.makedirs(out, exist_ok=True); only = opt.get('only', '').split(',') if 'only' in opt else None
TABLE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pieces.json')))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(src)); ME = {o.name: o.data for o in bpy.data.objects if o.type == 'MESH'}; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
sc = bpy.context.scene; col = sc.collection
for m in bpy.data.materials:          # the importer leaves the colour of the corners out
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); l = b.inputs['Base Color'].links
    if l: s = l[0].from_socket; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color' if False else next(iter(next(iter(ME.values())).color_attributes)).name; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(s, x.inputs[6]); nt.links.new(v.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])


def flat(name, rgb, pts, rough=.9, bump=0.):
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [tuple(range(len(pts)))]); m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.2; n.inputs['Detail'].default_value = 12; g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], n.inputs['Vector']); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = .72; r.inputs[4].default_value = 1.25; nt.links.new(n.outputs[0], r.inputs[0]); x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; x.inputs[0].default_value = rgb; nt.links.new(r.outputs[0], x.inputs['Scale']); nt.links.new(x.outputs[0], b.inputs['Base Color'])
    me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o); return o


def put(name, x, y=0., z=0., turn=0., sx=1.): o = bpy.data.objects.new(name, ME[name]); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((sx, 1, 1, 1)); col.objects.link(o)


def row(kind, x0, x1, y=0., turn=0., swap={}, every=1, z=0., sx=1.):
    """Lengths side by side with their post on the joints; swap: number of a length -> another piece."""
    e = TABLE[kind]; L = e['length']*sx; v = [kind] + e.get('variants', []); n = round((x1 - x0)/L); post = e.get('post')
    for i in range(n): put(swap.get(i, v[(i*7 + i//3) % len(v)]), x0 + L*(i + .5), y, z, turn, sx)
    for i in range(n + 1):
        if post and every and (i % every == 0 or i == n) and not any(k in swap for k in (i, i - 1)): put(post, x0 + L*i, y, z, turn)


def road(y=-3., wide=11., hill=False):
    G = 200; flat('asphalt', (.075, .075, .078), [(-G, y - wide, 0), (G, y - wide, 0), (G, y, 0), (-G, y, 0)], .85); flat('kerb', (.42, .41, .38), [(-G, y, 0), (G, y, 0), (G, y, .15), (-G, y, .15)]); flat('kerb', (.42, .41, .38), [(-G, y, .15), (G, y, .15), (G, y + .3, .15), (-G, y + .3, .15)])
    flat('pavement', (.36, .33, .28), [(-G, y + .3, .148), (G, y + .3, .148), (G, 0, .0), (-G, 0, .0)]); flat('earth', (.30, .25, .17), [(-G, 0, -.01), (G, 0, -.01), (G, 60, -.01), (-G, 60, -.01)]); flat('earth', (.30, .25, .17), [(-G, -100, -.02), (G, -100, -.02), (G, y - wide, -.02), (-G, y - wide, -.02)])
    for d, w in ((.35, .12), (3.8, .1), (7.4, .1)): flat('paint', (.62, .5, .2) if d < 1 else (.65, .65, .62), [(-G, y - d - w, .004), (G, y - d - w, .004), (G, y - d, .004), (-G, y - d, .004)])


def hill(h, y0=.4): flat('grass', (.13, .13, .06), [(-60, y0, h - .1), (60, y0, h - .1), (60, 40, h + 16), (-60, 40, h + 16)])


def pillar(): road(); row('WallPillar', -20, 40); return (-9.5, -7.5, 1.2), (12, .5, 1.9), 70
def pillar_near(): road(); row('WallPillar', -20, 40, swap={6: 'GateStone'} if False else {}); return (-3.2, -5.2, 1.5), (1.2, 0, 1.9), 65
def diamond(): road(-1.2); row('WallDiamond', -22.4, 44.8); hill(2.8); return (-9, -8.5, 1.4), (6, 0, 1.6), 62
def frame(): road(-2.2); row('WallFrame', -24, 42); return (9., -7.5, 1.4), (-3, 0, 1.5), 58
def zigzag(): road(-1.5); row('WallZigzag', -24, 40); return (7., -5., 1.5), (-3, 0, .9), 60
def grille(): road(-3); row('WallGrille', -25, 40, swap={8: 'GateGrille'}); return (9, -7, 1.4), (-4, 0, 1.3), 60
def block(): road(-1.2, 7); row('WallBlock', -24, 40, swap={7: 'GateYard', 12: 'GateYardBlue'}, every=3); return (-3.5, -7, 1.6), (4.5, 0, 1.2), 70
def rough(): road(-1); row('RetainRough', -24, 40, every=0); hill(3.1); [put('RetainRoughPost', x) for x in (-12, 4, 20)]; return (-3.5, -9.5, 1.7), (4.2, 0, 2.1), 62
def rough_near(): rough(); return (1.2, -7.4, 1.6), (3.0, 0, 2.3), 52
def smooth(): road(-1.5); row('RetainSmooth', -24, 40, every=0); [put('RetainSmoothPost', x) for x in range(-24, 41, 8)]; hill(2.9); return (-7, -8, 1.3), (5, 0, 1.6), 62
def split(): road(-1.5); row('RetainSplit', -24, 40, every=0); row('RailWhite', -24, 40, y=.52, z=3.0); hill(2.9, .75); return (-12, -13, 1.4), (4, 0, 2.2), 50
def concrete(): road(-1.5); row('RetainConcrete', -24, 40, every=0); hill(2.9); return (-6, -7, 1.4), (4, 0, 1.5), 62
def screen(): road(-1.); row('ScreenMetal', -30, 48); return (-9, -9, 1.3), (9, 0, 2.0), 62
def screen_back(): screen(); return (-6, 8, 1.6), (6, 0, 1.8), 62
def tin(): road(-1.5); row('FenceTinBlue', -24, 0); row('FenceTinGreen', 0, 40); return (-6.5, -6, 1.3), (3, 0, 1.1), 62
def mesh(): road(-1.5); row('FenceMesh', -25, 40); return (-4, -5, 1.3), (3, 0, 1.0), 62
def breast(): road(-.8); row('Parapet', -44, 20); return (5.2, -4., 1.6), (-3.5, 0, .7), 62
def hewn(): road(-2.2); row('ParapetRough', -44, 20, every=4); return (5.5, -4.5, 1.6), (-3.5, 0, .5), 60
def low(): road(-1.5); row('ParapetLow', -24, 0); row('Parapet', 0, 40); return (-6, -6, 1.3), (3, 0, .6), 62
def lawn(): road(-1.2); row('Balustrade', -40, 24, every=2); return (-3.6, -4.2, 1.5), (1.6, 0, .55), 62
def stairs():
    road(-2.); [put('RetainSmooth', x + s*1.35) for s in (-1, 1) for x in [s*(2 + 4*i) for i in range(5)]]; z = y = 0
    for k in ('StairFlight', 'StairFlight', 'StairLanding', 'StairFlight'): put(k, 0, y, z); n = TABLE[k]['next']; y += n[1]; z += n[2]
    [put('StairPost', s*1.15, -.1) for s in (-1, 1)]; [put('StairPost', s*1.15, y + .1, z) for s in (-1, 1)]; [flat('grass', (.13, .13, .06), [(a, .4, 2.9), (b, .4, 2.9), (b, 30, 10), (a, 30, 10)]) for a, b in ((-30, -1.25), (1.25, 30))]; return (-3.4, -5.4, 1.7), (.3, 1, 1.3), 62
def back(): road(-1.5); row('WallPillar', -20, 0); row('WallBlock', 0, 20); row('WallDiamond', 20, 42.4); return (-4, 6, 1.6), (6, 0, 1.6), 70
def gates(): road(-3); row('WallPillar', -23, -3); put('GateStone', 0); row('WallPillar', 3, 23); return (-4.5, -9, 1.4), (.6, 0, 1.9), 62


VIEWS = dict(pillar=pillar, pillar_near=pillar_near, diamond=diamond, frame=frame, zigzag=zigzag, grille=grille, block=block, rough=rough, rough_near=rough_near, smooth=smooth, split=split, concrete=concrete, screen=screen, screen_back=screen_back, tin=tin, mesh=mesh, low=low, hewn=hewn, breast=breast, lawn=lawn, stairs=stairs, back=back, gates=gates)
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1200, 750; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .58, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
for name, f in VIEWS.items():
    if only and name not in only: continue
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; eye, to, wide = f(); s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.3; s.angle = .009; s.color = (1, .95, .87); o = bpy.data.objects.new('sun', s); az = math.radians(48 if name != 'back' and name != 'screen_back' else 150); up = math.radians(33); o.rotation_euler = Vector((math.sin(az)*math.cos(up), math.cos(az)*math.cos(up), -math.sin(up))).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o)
    c = bpy.data.cameras.new('eye'); c.sensor_width = 36; c.lens = 18/math.tan(math.radians(wide)/2); o = bpy.data.objects.new('eye', c); o.location = eye; o.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); col.objects.link(o); sc.camera = o; sc.render.filepath = os.path.join(out, name + '.jpg'); bpy.ops.render.render(write_still=True); print('made', name, flush=True)
