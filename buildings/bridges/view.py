"""Test pictures: a road of 60 m on a bridge made from the pieces, a street below, a camera as high as a driver's eyes.

blender -b --factory-startup -P view.py -- <dir>/Bridges.glb out=<dir> [only=name,name] [big=1]
"""
import bpy, sys, json, math
from mathutils import Vector as V, Matrix
from pathlib import Path

argv = sys.argv[sys.argv.index('--') + 1:]; opt = dict(a.split('=', 1) for a in argv if '=' in a); glb = [a for a in argv if '=' not in a][0]; out = Path(opt['out']); only = opt.get('only', '').split(',') if 'only' in opt else None
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); SRC = {o.name: o for o in bpy.context.selected_objects}; sc = bpy.context.scene
for o in SRC.values(): sc.collection.objects.unlink(o) if o.name in sc.collection.objects else None
TABLE = json.loads(Path(glb).with_name('pieces.json').read_text())
for m in bpy.data.materials:                     # the game multiplies the picture with the colour of the corners
    t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b or not b.inputs['Base Color'].links: continue
    l = b.inputs['Base Color'].links[0]
    if l.from_node.type == 'TEX_IMAGE': a = t.nodes.new('ShaderNodeVertexColor'); x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; t.links.new(l.from_socket, x.inputs[0]); t.links.new(a.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], b.inputs['Base Color'])


def flat(name, c, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough
    if name in ('Asphalt', 'Earth', 'Grass'): n = m.node_tree.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 8; r = m.node_tree.nodes.new('ShaderNodeMixRGB'); r.inputs[1].default_value = (*[q*.75 for q in c], 1); r.inputs[2].default_value = (*[q*1.25 for q in c], 1); g = m.node_tree.nodes.new('ShaderNodeNewGeometry'); m.node_tree.links.new(g.outputs['Position'], n.inputs[0]); m.node_tree.links.new(n.outputs[0], r.inputs[0]); m.node_tree.links.new(r.outputs[0], b.inputs['Base Color'])
    return m


M = dict(asphalt=flat('Asphalt', (.085, .085, .088)), earth=flat('Earth', (.36, .30, .22)), grass=flat('Grass', (.10, .15, .045)), white=flat('White', (.7, .7, .68)), yellow=flat('Yellow', (.75, .47, .05)), kerb=flat('Kerb', (.45, .44, .41)))
made = []


def slab(m, x0, x1, y0, y1, z0, z1):
    me = bpy.data.meshes.new('s'); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(M[m]); o = bpy.data.objects.new('s', me); sc.collection.objects.link(o); made.append(o)


def put(name, x, y, z=0, turn=0, length=None, height=None, mirror=False):
    """length: metres the piece must fill. height: top of what stands on the ground."""
    s = SRC[name]; me = s.data; t = TABLE[name]
    if height is not None and 'stretch' in t:
        top = 6. if name[:4] != 'Foot' else 5.1; a, b = t['stretch']; k = height - top; me = me.copy(); q = max(.02, (b - a + k)/(b - a))
        for v in me.vertices: v.co.z = v.co.z if v.co.z <= a else a + (v.co.z - a)*q if v.co.z < b else v.co.z + (b - a)*(q - 1)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); made.append(o); sx = length/t['repeats'] if length else 1
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Diagonal((sx, 1, 1, 1))


def flyover(kind, half, H, x0=-30, x1=30, spans=(-20, 0, 20), abut='AbutmentStone'):
    """Road from x0 to x1 along x, `half` metres to each side of the middle, its surface at height H."""
    parapet, edge, under, pillar, end = kind; n = round((x1 - x0)/5); L = (x1 - x0)/n
    slab('asphalt', x0 - 40, x1 + 40, -half, half, H - .10, H)
    for i in range(n):
        x = x0 + (i + .5)*L
        for f, t in ((-1, 0), (1, 180)): put(edge, x, f*half, H, t, L); put(parapet, x, f*half, H, 180 - t, L)
        w = 2*half - (4.2 if edge == 'EdgeWing' else .4); k = max(1, round(w/2))
        for j in range(k): o = put(under, x, (j + .5 - k/2)*w/k, H, 0, L); made[-1].scale[1] = w/k/2
        for y in range(int(-half + 3.5), int(half - 3), 7): slab('white', x - 1.5, x + .5, y - .07, y + .07, H, H + .004)
    for f in (-1, 1): slab('yellow', x0 - 40, x1 + 40, f*(half - .35) - .07, f*(half - .35) + .07, H, H + .004)
    drop = {'EdgeWing': 1.60, 'EdgePanel': 1.45}[edge]
    for x in spans:
        if pillar == 'PillarSquare': [put(pillar, x, y, 0, 0, height=H - drop) for y in ((-.62*half, -.2*half, .2*half, .62*half))]
        else: put(pillar, x, 0, 0, 0, height=H - drop)
        if under == 'GirderBeam': [put('GirderCross', x, (j + .5 - k/2)*w/k, H) for j in range(k)]
    for x, s in ((x0, -1), (x1, 1)):
        for f, t in ((-1, 0), (1, 180)):
            put('AbutmentPier', x + s*.6, f*(half + .30), 0, t, height=H - .22); put(end, x + s*.6, f*half, H, 180 - t if 'End' in end else t)
            for i in range(9): put(abut, x + s*(3.2 + 4*i), f*(half + .30), 0, t, 4, height=H - .18); put(parapet, x + s*(3.6 + 5*i), f*half, H, 180 - t, 5)
        m = max(1, round(2*half/4))
        for i in range(m): put(abut, x + s*.4, -half + (i + .5)*2*half/m, 0, 90 if s < 0 else -90, 2*half/m, height=H - drop - .1)
        slab('earth', *sorted((x + s*.9, x + s*41)), -half, half, 0, H - .12); put('ExpansionJoint', x, 0, H, 90)
        for i in range(int(2*half)): put('ExpansionJoint', x, -half + .5 + i, H, 90)


def footbridge(z=0):
    slab('asphalt', -60, 60, -100, 100, -.2, 0); slab('kerb', -.6, .6, -100, 100, 0, .22)
    for i in range(3): put('FootSpan', 3.2 + 5*i, 0, 0); put('FootSpan', -3.2 - 5*i, 0, 0)
    put('FootSupport', 0, 0); put('FootSpan', 0, 0, 0, 0, 1.4)
    for s, t in ((1, 0), (-1, 180)): put('FootLanding', s*15.7, 0, 0, t); put('FootStair', s*20.7, 0, 0, t); put('FootLift', s*18.2, s*3.8, 0, t + 180)
    for f in (-1, 1): slab('kerb', *sorted((f*14.5, f*60)), -100, 100, 0, .15)
    for y in range(-90, 90, 9):
        for x in (-11, -7.5, -4, 4, 7.5, 11): slab('white', x - .07, x + .07, y, y + 3, 0, .004)


def street(half):
    """What lies below: a road that crosses at x = -20 to 0 and grass."""
    slab('earth', -200, 200, -200, 200, -.30, -.02); slab('asphalt', -18, 18, -200, 200, -.2, 0)
    for y in range(-100, 100, 9): slab('white', -6.1, -5.95, y, y + 3, 0, .004), slab('white', 5.95, 6.1, y, y + 3, 0, .004)
    slab('grass', 20, 60, -120, -14, -.1, .06); slab('grass', -60, -20, -120, -14, -.1, .06)


cam = bpy.data.objects.new('Eye', bpy.data.cameras.new('Eye')); sc.camera = cam; keep = [cam]; sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 4.6; sun.data.color = (1, .95, .88); sun.data.angle = .01; keep.append(sun)
sc.world = bpy.data.worlds.new('Sky'); sc.world.use_nodes = True; nt = sc.world.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = 1.
co, sep, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements; e[0].color = (.30, .27, .22, 1); e[1].color = (.16, .30, .58, 1); e[1].position = .7; q = e.new(.004); q.color = (.62, .72, .84, 1)
nt.links.new(co.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'METAL'):
    try: p.compute_device_type = kind
    except TypeError: continue
    p.get_devices()
    for d in p.devices: d.use = d.type == kind
    if any(d.use for d in p.devices): sc.cycles.device = 'GPU'; break
sc.cycles.samples = int(opt.get('samples', 48)); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.35; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; sc.render.use_persistent_data = True


def shot(name, eye, to, lens=28, light=(.45, .75, -.60), w=1280, h=860):
    if only and name not in only: return
    cam.location = eye; cam.rotation_euler = (V(to) - V(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sun.rotation_euler = V(light).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = str(out/(name + '.jpg')); bpy.ops.render.render(write_still=True); print('picture', name, flush=True)


def scene(f, *names):
    if only and not set(names) & set(only): return False
    for o in made: bpy.data.objects.remove(o)
    made.clear()
    for k in keep:
        if k.name not in sc.collection.objects: sc.collection.objects.link(k)
    f(); return True


def cable(): street(5); flyover(KORO, 4.7, 9., -180, 180, (-165, 165)); put('PylonKoroglu', 0, 0)


KORO = ('ParapetLace', 'EdgeWing', 'BoxMiddle', 'PillarFlare8', 'ParapetEnd'); BUNY = ('ParapetLily', 'EdgePanel', 'GirderBeam', 'PillarRound16', 'ParapetEndCream'); AYNA = ('ParapetLoops', 'EdgeWing', 'BoxMiddle', 'PillarSquare', 'ParapetEndCream'); STAR = ('ParapetStar', 'EdgeWing', 'BoxMiddle', 'PillarFlare8', 'ParapetEnd'); FAST = ('ParapetPipe', 'EdgePanel', 'GirderBeam', 'PillarWall', 'ParapetEnd')
if scene(lambda: (street(5), flyover(KORO, 5.0, 7.0)), 'koro_street', 'koro_deck', 'koro_under', 'p_koro'):
    shot('p_koro', (-30, -34, 9.6), (3, -4, 5.2), 34, (.3, .75, -.75), 1280, 560); shot('koro_street', (-14, -30, 1.4), (4, 0, 4.2)); shot('koro_deck', (-24, -2.2, 8.2), (0, 1.0, 7.9), 24, (.4, -.7, -.6)); shot('koro_under', (-9, -9, 1.2), (12, 2, 4.6), 24)
if scene(lambda: (street(12), flyover(BUNY, 8.5, 7.2, abut='AbutmentConcrete')), 'buny_street', 'buny_deck', 'buny_under', 'p_lily'):
    shot('p_lily', (0, 4.6, 8.75), (.25, 8.9, 8.35), 30, (.35, .55, -.8), 1200, 700); shot('buny_deck', (-6, 4.9, 8.9), (-3.5, 9.2, 8.35), 30, (.4, -.7, -.6)); shot('buny_street', (-15, -26, 1.2), (6, 0, 4.6)); shot('buny_under', (-9, -5, 1.2), (12, 3, 6), 24)
if scene(lambda: (street(9), flyover(AYNA, 8.0, 6.4)), 'ayna_street', 'ayna_deck'):
    shot('ayna_street', (24, -17, 1.6), (-12, -4, 4.8), 30, (-.5, .75, -.6), 860, 1000); shot('ayna_deck', (-24, -5, 7.6), (0, -7, 7.2), 24)
if scene(lambda: (street(9), flyover(FAST, 5.0, 7.0, abut='AbutmentConcrete')), 'fast_street', 'fast_deck'):
    shot('fast_street', (-15, -20, 1.2), (6, 0, 4.6)); shot('fast_deck', (-24, -2.2, 8.2), (0, 1.0, 7.9), 24, (.4, -.7, -.6))
if scene(footbridge, 'foot_road', 'foot_stair', 'p_foot'):
    shot('p_foot', (13, -72, 1.6), (-4, 0, 6.0), 58, (.5, -.8, -.45), 1280, 520); shot('foot_road', (7, -48, 1.4), (-3, 0, 6.5), 32, (.55, .65, -.6)); shot('foot_stair', (33, -20, 1.6), (19, 0, 5), 26, (.3, .8, -.6))
if scene(lambda: (street(5), flyover(STAR, 5.0, 7.0)), 'star_street', 'star_deck', 'p_star'):
    shot('p_star', (-20, -13, 1.6), (6, -5.0, 6.4), 30, (.8, .3, -.4), 900, 1000); shot('star_street', (-24, -11, 1.4), (4, -4, 5.4), 28, (.55, .7, -.6)); shot('star_deck', (-6, 1.9, 8.4), (-3.2, 5.4, 7.7), 28, (.4, -.7, -.6))
if scene(cable, 'cable', 'p_cable'): shot('p_cable', (40, -120, 9), (18, 0, 36), 22, (-.45, .75, -.6), 1280, 860); shot('cable', (90, -120, 2), (0, 0, 40), 24, (-.45, .75, -.6))
def heights():
    slab('asphalt', -60, 60, -60, 60, -.2, 0)
    for j, h in enumerate((3, 6, 12)):
        for i, k in enumerate(('PillarRound8', 'PillarSquare', 'PillarWall', 'PillarSlant', 'PillarFlare8', 'PillarFlare12')): put(k, 11*i - 27, 14*j, 0, 90, height=h)


if scene(heights, 'heights'): shot('heights', (-6, -34, 9), (0, 10, 4), 26, (.4, .7, -.7), 1400, 760)
def small():
    slab('asphalt', -30, 30, -30, 30, -.2, 0); slab('earth', -30, 30, 6.5, 30, 0, 6.)
    for i in range(4): put('SlopePaving', -6 + 4*i, 9.0, 0)
    put('ExpansionJoint', -4, -3, 0); put('ExpansionJoint', -3, -3, 0); put('ExpansionJoint', -2, -3, 0); put('ParapetRamp', 3, -3.5, 0); put('ParapetPipe', 7, -3.5, 0); put('ParapetEnd', -7, -4, 0); put('ParapetEndCream', -9, -4, 0)


if scene(small, 'small'): shot('small', (0, -11, 2.2), (0, 0, 1.2), 24, (.4, .7, -.7), 1400, 760)
