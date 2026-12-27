"""Test pictures: a short tunnel, its mouth and the stairs, laid out of the pieces as the map program would do it.
flock /tmp/baku-heavy.lock nice blender -b --factory-startup -P tunnels/view.py -- <Tunnels.glb> <out folder> sky=<some .hdr> [scene ...] [samples=48] [size=1280]
It also shows how a wing wall is stretched and how the lengths follow each other. The game team may copy lay(), wing() and row()."""
import bpy, importlib.util, os, sys, time
import numpy as np
from math import radians, pi, cos, sin
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('kit_view', os.path.join(HERE, '..', 'kit', 'view.py')); kit = importlib.util.module_from_spec(s); s.loader.exec_module(kit); card = kit.card

a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); a = [x for x in a if '=' not in x]; glb, out, want = a[0], a[1], a[2:]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); M = {o.name: o.data for o in bpy.data.objects if o.type == 'MESH'}; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = card(); S.cycles.samples = int(opt.get('samples', 48)); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPTIX' if S.cycles.device == 'GPU' else 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 8; S.cycles.diffuse_bounces = 5; S.view_settings.view_transform = 'AgX'


def lay(name, x=0., y=0., z=0., turn=0., sx=1., mesh=None):
    """turn: degrees, against the clock seen from above. 0: the front looks to -Y."""
    o = bpy.data.objects.new(name, mesh or M[name]); S.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Diagonal((sx, 1, 1, 1)); return o


def wing(name, h0, h1):
    """A wing wall with the top at h0 at x = -L/2 and h1 at x = +L/2: all that lies above zero moves, and the picture with it."""
    m = M[name].copy(); uv = m.uv_layers[0].data; rest = 3.
    for p in m.polygons:
        for li in p.loop_indices:
            v = m.vertices[m.loops[li].vertex_index].co
            if v.z > 0 and abs(p.normal.z) < .7: uv[li].uv.y += (h0 + (h1 - h0)*(v.x/5 + .5) - rest)/2.5
    for v in m.vertices:
        if v.co.z > 0: v.co.z += h0 + (h1 - h0)*(v.co.x/5 + .5) - rest
    return m


def plain(name, col, rough=.8, light=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if light: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = light
    return m


def sheet(pts, mat):
    m = bpy.data.meshes.new('sheet'); m.from_pydata(pts, [], [range(len(pts))]); m.materials.append(mat); S.collection.objects.link(bpy.data.objects.new('sheet', m))


def road(w0, w1, y0, y1, lines, tar, white, z=0.):
    sheet([(w0, y0, z), (w1, y0, z), (w1, y1, z), (w0, y1, z)], tar)
    for x, dash, col in lines:
        for y in np.arange(y0, y1, 12 if dash else y1 - y0): sheet([(x - .08, y, z + .006), (x + .08, y, z + .006), (x + .08, y + (4 if dash else y1 - y0), z + .006), (x - .08, y + (4 if dash else y1 - y0), z + .006)], col)


def clear(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]


def row(names, x, y0, n, side, special={}):
    """Lengths along +Y from y0. side 1: the wall on the right hand, its face at x; -1: on the left."""
    for i in range(n):
        k = special.get(i, names[(i if side < 0 else -i) % len(names)]); lay(k, x, y0 + 5*i + 2.5, 0, -90 if side > 0 else 90)


GLOW = {}
def glow(colour, strength):
    for m in bpy.data.materials:
        if m.name.startswith('Glow'):
            m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = strength if m.name == 'Glow' else 6.
            c = b.inputs['Emission Color']; [m.node_tree.links.remove(l) for l in list(c.links)]
            if m.name == 'Glow': c.default_value = (*colour, 1)
            else: v = m.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; m.node_tree.links.new(v.outputs[0], c)


def world(strength, sun, colour=(1, .95, .87), power=4.):
    w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = strength
    if not bg.inputs[0].links and 'sky' in opt: t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(os.path.abspath(opt['sky'])); nt.links.new(t.outputs[0], bg.inputs[0])
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(l); l.data.energy = power; l.data.color = colour; l.data.angle = .01; v = Vector((sun[0], sun[1], 0)).normalized(); v.z = np.tan(radians(sun[2])); l.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()


def shoot(name, at, to, wide=75, ev=0., ratio=.75):
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(c); S.camera = c; c.location = at; c.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = radians(wide); c.data.clip_end = 3000; W = int(opt.get('size', 1280))
    S.render.resolution_x, S.render.resolution_y = W, int(W*ratio); S.view_settings.exposure = ev; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 90; S.render.filepath = os.path.join(out, name + '.jpg'); t = time.time(); bpy.ops.render.render(write_still=True); print(name, round(time.time() - t, 1), 's', flush=True)


TAR, WHITE, YELLOW, GRASS, PAVE = plain('tar', (.05, .05, .052), .55), plain('white', (.6, .6, .57), .6), plain('yellow', (.55, .33, .03), .6), plain('grass', (.07, .11, .025), .95), plain('pave', (.30, .28, .25), .85)


def tube(w, right, left, roof, n=12, lamps='LampsLong', at=None, extra=None, back=True):
    """One opening, its middle at x = 0, from y = 1 on."""
    row(right, w/2, 1, n, 1, (extra or {}).get('right', {})); row(left, -w/2, 1, n, -1, (extra or {}).get('left', {}))
    for i in range(n):
        lay(roof, 0, 1 + 5*i + 2.5, HIGH, 90)
        for s in (-1, 1): lay(lamps, s*(at or w/2 - .9), 1 + 5*i + (2.5 if lamps == 'LampsLong' else 2.0), HIGH, 90)
    if back: sheet([(-w, 1 + 5*n + 1, -1), (w, 1 + 5*n + 1, -1), (w, 1 + 5*n + 1, 8), (-w, 1 + 5*n + 1, 8)], plain('end', (.7, .8, .9), .9, 2.))
    sheet([(-w/2, 0, 0), (w/2, 0, 0), (w/2, 1 + 5*n, 0), (-w/2, 1 + 5*n, 0)], TAR)


HIGH = 5.2


def lines(w, y0, y1, n):
    out = [(-w/2 + 1.1, False, YELLOW), (w/2 - 1.1, False, WHITE)] + [(-w/2 + 1.1 + (w - 2.2)*i/n, True, WHITE) for i in range(1, n)]; road(-w/2, w/2, y0, y1, out, TAR, WHITE, .004)


def ramp(w, name, foot, n=10, rail=None, end=6.0, cut=.0, side=(-1, 1), x0=0.):
    for s in side:
        for i in range(n):
            y = -2.5 - 5*i; h = lambda y: max(.6, end + (y + 5)*cut) if y < -5 else end; a, b = h(-5*i - 5), h(-5*i); m = wing(name, *((a, b) if s < 0 else (b, a))); x = x0 + s*w/2; lay(name, x, y, 0, -90 if s > 0 else 90, mesh=m)
            if foot: lay(foot, x, y, 0, -90 if s > 0 else 90)
            if rail and not cut: lay(rail, x + s*.17, y, a, -90 if s > 0 else 90)
        sheet([(x0 + s*(w/2 + .35), -5*n, end - .05), (x0 + s*(w/2 + 60), -5*n, end - .05), (x0 + s*(w/2 + 60), 0, end - .05), (x0 + s*(w/2 + .35), 0, end - .05)][::s], GRASS)
    sheet([(-90, .4, end), (90, .4, end), (90, 90, end), (-90, 90, end)], PAVE)


SCENES = {}
def scene(f): SCENES[f.__name__] = f; return f


@scene
def film():
    """The tunnel of 2007 by the film studio, from the south."""
    w, g = 15., 1.2; world(.9, (-.4, -.9, 40)); glow((1., .52, .10), 16.)
    lay('PortalCarvedTwin15'); right = w/2 + g/2
    for s in (-1, 1):
        n = 14; A = lambda k, x, y, z, t: lay(k, x, y, z, t); X = s*right
        for i in range(n): A('WallMetal' + 'ABCD'[(i if s < 0 else -i) % 4], X + s*w/2, 3.5 + 5*i, 0, -90*s); A('WallColumns' + 'AB'[i % 2], X - s*w/2, 3.5 + 5*i, 0, 90*s); A('CeilingBeams15', X, 3.5 + 5*i, HIGH, 90); [A('LampsLong', X + q*(w/2 - (1.15 if q == -s else .9)), 3.5 + 5*i, HIGH, 90) for q in (-1, 1)]
        sheet([(X - w/2, 0, 0), (X + w/2, 0, 0), (X + w/2, 72, 0), (X - w/2, 72, 0)], TAR); road(X - w/2, X + w/2, -60, 72, [(X - s*(w/2 - 1.7), False, YELLOW), (X + s*(w/2 - 1.), False, WHITE)] + [(X + s*q, True, WHITE) for q in (-2., 2.2)], TAR, WHITE, .004)
        sheet([(X - w, 73, -1), (X + w, 73, -1), (X + w, 73, 8), (X - w, 73, 8)], plain('end', (.7, .8, .9), .9, 1.5))
        for i in range(12): m = wing('WingRibbed', 6., 6.); x = s*(g/2 + w + .0); A2 = lay('WingRibbed', s*(g/2 + w), -2.5 - 5*i, 0, -90*s, mesh=m); lay('RampFoot', s*(g/2 + w), -2.5 - 5*i, 0, -90*s); lay('RampRail', s*(g/2 + w + .17), -2.5 - 5*i, 6.0, -90*s)
        sheet([(s*(g/2 + w + .35), -60, 5.95), (s*90, -60, 5.95), (s*90, 0, 5.95), (s*(g/2 + w + .35), 0, 5.95)][::s], GRASS)
    [lay('RampFoot', s*(g/2 + w), .5, 0, -90*s, .2) for s in (-1, 1)]; lay('EndLedgeLeft', g/2 + 0, 0, 0, 90); lay('EndLedgeRight', -g/2, 0, 0, -90); sheet([(-g/2, -60, .5), (g/2, -60, .5), (g/2, -1.5, .5), (-g/2, -1.5, .5)], GRASS); sheet([(-90, .4, 6.4), (90, .4, 6.4), (90, 90, 6.4), (-90, 90, 6.4)], PAVE)
    shoot('film-mouth', (4.2, -23, 1.9), (4.6, 0, 4.4), 95, -.2); shoot('film-inside', (7.0, 6, 1.6), (6.6, 40, 2.1), 95, .2)


@scene
def fuzuli():
    w = 15.; world(.9, (.5, -.8, 48)); glow((1., .95, .85), 14.); lay('PortalConcrete15'); tube(w, ['WallConcreteA', 'WallConcreteB', 'WallConcreteC'], ['WallConcreteB', 'WallConcreteC', 'WallConcreteA'], 'CeilingBeams15', 10, 'LampsSquare', w/4); lines(w, -60, 51, 3); ramp(w + .9, 'WingConcrete', None, 10, None, 6.0, .06)
    shoot('fuzuli-mouth', (-1, -24, 1.9), (0, 0, 3.6), 95); shoot('fuzuli-inside', (-1.5, 16, 1.7), (-1, 50, 2.0), 100, .4)


@scene
def avenue():
    """Ziya Bunyadov avenue under Narimanov street."""
    w, g = 13., 1.; world(1.1, (-.4, -.9, 60), power=2.); glow((1., .72, .40), 14.); lay('PortalYearsTwin13'); X = w/2 + g/2
    for s in (-1, 1):
        for i in range(13): y = 3.5 + 5*i; lay('WallWarm' + 'AB'[i % 2], s*(g/2 + w), y, 0, -90*s); lay('CeilingFlat13', s*X, y, HIGH, 90); [lay('LampsSquare', s*X + q, y, HIGH + .14, 90) for q in (-3., 1.25, 4.)]
        for i in range(10): y = -2.5 - 5*i; lay('WingRough', s*(g/2 + w), y, 0, -90*s, mesh=wing('WingRough', 7.4, 7.4)); lay('RampFoot', s*(g/2 + w), y, 0, -90*s); lay('RampRail', s*(g/2 + w + .17), y, 7.4, -90*s)
        road(s*X - w/2, s*X + w/2, -60, 66, [(s*X - s*(w/2 - .9), False, YELLOW), (s*X + s*(w/2 - 1.), False, WHITE)] + [(s*X + q, True, WHITE) for q in (-1.9, 1.9)], TAR, WHITE, .004); sheet([(s*(g/2 + w + .35), -50, 7.35), (s*90, -50, 7.35), (s*90, 0, 7.35), (s*(g/2 + w + .35), 0, 7.35)][::s], GRASS)
    [lay('RampFoot', s*(g/2 + w), .5, 0, -90*s, .2) for s in (-1, 1)]; [lay('MiddleFlared', 0, 3.5 + 5*i, 0, 90) for i in range(13)]; sheet([(-g/2, -60, .15), (g/2, -60, .15), (g/2, 0, .15), (-g/2, 0, .15)], PAVE); sheet([(-90, .4, 7.4), (90, .4, 7.4), (90, 90, 7.4), (-90, 90, 7.4)], PAVE); sheet([(-14, 67, -1), (14, 67, -1), (14, 67, 8), (-14, 67, 8)], plain('end', (.7, .8, .9), .9, 1.5))
    shoot('avenue-mouth', (-1.6, -21, 1.8), (-.4, 0, 4.0), 90); shoot('avenue-inside', (4, 5, 1.4), (6.6, 40, 2.2), 85, .3)


@scene
def junction():
    """The three tunnels of the junction of Ziya Bunyadov avenue and Salamzade street."""
    w = 11.; world(1., (.5, -.8, 40)); glow((1., .97, .92), 60.); lay('PortalConcrete11'); row(['WallReliefA', 'WallReliefB'], w/2, 1, 13, 1, {5: 'NicheRelief'}); row(['WallReliefB', 'WallReliefA'], -w/2, 1, 13, -1, {8: 'ExitRelief'})
    for i in range(13): y = 3.5 + 5*i; lay('CeilingBeams11', 0, y, HIGH, 90); [lay('LampsStrip', s*1.9, y, HIGH, 90) for s in (-1, 1)]
    sheet([(-w, 67, -1), (w, 67, -1), (w, 67, 8), (-w, 67, 8)], plain('end', (.7, .8, .9), .9, 2.)); lines(w, -60, 66, 2); ramp(w + 1.2, 'WingRelief', 'RampFoot', 10, 'RampRail', 6.2)
    shoot('junction-mouth', (0, -22, 1.6), (0, 0, 3.6), 85); shoot('junction-inside', (.5, 5, 1.6), (0, 40, 2.6), 90, .4)


@scene
def panels():
    w = 11.; world(.9, (-.5, -.8, 40)); glow((1., .97, .92), 14.); lay('PortalStone11'); lay('HeightBar11', 0, -9); tube(w, ['WallPanelA', 'WallPanelC', 'WallPanelB'], ['WallPanelB', 'WallPanelA', 'WallPanelC'], 'CeilingFlat11', 12, extra=dict(right={3: 'NichePanel', 6: 'ExitPanel'}, left={5: 'NichePanel', 2: 'ExitPanel'})); lines(w, -60, 61, 3); ramp(w + 1.2, 'WingStone', None, 10, 'RampRail'); lay('EndWalkRight', w/2, 0, 0, -90); lay('EndWalkLeft', -w/2, 0, 0, 90)
    lay('JetFans', 0, 31, HIGH, 90); lay('LaneSigns', 0, 22, HIGH)
    shoot('panels-mouth', (1, -22, 1.4), (0, 0, 3.6), 80); shoot('panels-inside', (.9, 4, 1.2), (.6, 40, 2.2), 75, .2); shoot('panels-side', (-1, 14, 1.2), (5.5, 20.5, 1.9), 75, .2)


@scene
def tiles():
    w = 8.; world(.9, (-.5, -.8, 40)); glow((1., .62, .2), 14.); lay('PortalMetal8'); lay('HeightBar8', 0, -9); lay('PortalGap', 5.1, 0)
    for i in range(12): lay('WallTile' + 'AB'[i % 2] if i != 4 else 'NicheTile', w/2, 3.5 + 5*i, 0, -90); lay(('MiddlePillars', 'MiddleWall')[i > 3], -w/2 - .4, 3.5 + 5*i, 0, 90); lay('CeilingBeams8', 0, 3.5 + 5*i, HIGH, 90); lay('CeilingBeams8', -w - .8, 3.5 + 5*i, HIGH, 90); lay('WallTileA', -w*1.5 - .8, 3.5 + 5*i, 0, 90); [lay('LampsLong', s*(w/2 - .9) + o, 3.5 + 5*i, HIGH, 90) for s in (-1, 1) for o in (0, -w - .8)]
    sheet([(-14, 62, -1), (6, 62, -1), (6, 62, 8), (-14, 62, 8)], plain('end', (.7, .8, .9), .9, 2.)); lay('PortalMetal8', -w - .8, 0); lines(w, -60, 61, 2); road(-w*1.5 - .8, -w/2 - .8, -60, 61, [], TAR, WHITE, .003); lay('EndWalkRight', w/2, 0, 0, -90); ramp(w + 1.2, 'WingConcrete', None, 8, None, side=(1,))
    shoot('tiles-mouth', (0, -20, 1.4), (-1, 0, 3.4), 85); shoot('tiles-inside', (.6, 5, 1.2), (-.4, 40, 2.2), 80, .2)


@scene
def steps():
    world(1., (-.6, -.7, 38)); z = plain('slabs', (.33, .31, .28), .7)
    for i, k in enumerate(('StairModern', 'StairOpen', 'StairSoviet', 'StairSovietOpen')):
        x = i*16.; lay(k, x, 0); a, b = x - 8, x + 8
        for q in ([(a, -2, 0), (b, -2, 0), (b, -1.25, 0), (a, -1.25, 0)], [(a, 1.25, 0), (b, 1.25, 0), (b, 2.2, 0), (a, 2.2, 0)], [(a, -1.25, 0), (x - 4.2, -1.25, 0), (x - 4.2, 1.25, 0), (a, 1.25, 0)], [(x + 4.4, -1.25, 0), (b, -1.25, 0), (b, 1.25, 0), (x + 4.4, 1.25, 0)]): sheet(q, z)
    sheet([(-60, -60, -.15), (110, -60, -.15), (110, -2, -.15), (-60, -2, -.15)], TAR); sheet([(-60, 2.2, 0), (110, 2.2, 0), (110, 60, 0), (-60, 60, 0)], GRASS)
    for i, k in enumerate(('modern', 'open', 'soviet', 'sovietopen')): x = i*16.; shoot('stair-' + k, (x - 7.5, -6, 1.6), (x, 0, .7), 70)
    shoot('stair-down', (16 - 6.6, -.35, 2.0), (16 + 1, .05, -1.2), 70); shoot('stair-down-old', (48 - 6.4, .3, 2.0), (48 + 1, 0, -1.2), 70)


for k in want or SCENES: clear(); SCENES[k]()
