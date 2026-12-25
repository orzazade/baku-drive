"""The hall behind the glass, photographed pane by pane. The glass of the game is closed, so what one sees behind it is a picture: this script builds the hall as real rooms (floor, white ribs,
balconies in wooden tubes, cocoons, trees, columns, lamps, people), stands before every pane and takes its picture. Each column has its own eye 38 m before the glass, so ribs, balconies and ceilings
stand where a driver on the road expects them.      nice blender -b --factory-startup -P hall.py -- front|side [test=<column>] [grade]      writes textures/hall_a, hall_b or side (_color, _orm)"""
import bpy, sys, os, time, tempfile
import numpy as np
from mathutils import Vector
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import pictures, shape as sh
from view import card
M, LEAN = sh.EDGE.long/sh.COLUMNS, sh.LEAN; r = np.random.default_rng(77); word = (sys.argv + ['front'])[sys.argv.index('--') + 1] if '--' in sys.argv else 'front'; opt = dict(a.split('=') for a in sys.argv if '=' in a); FRONT = word == 'front'
edge = (lambda x: sh.EDGE.high(np.asarray(x, float))) if FRONT else (lambda x: np.full(np.shape(x), 27.6)); HALF = 75*M if FRONT else 25*M
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; mats = {}


def mat(name, col, rough=.6, glow=0., metal=0., many=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = glow
    if many: n = m.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'c'; m.node_tree.links.new(n.outputs[0], b.inputs['Base Color'])
    mats[name] = m


def mesh(name, V, F, C=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, float).tolist(), [], np.asarray(F).tolist() if not isinstance(F, list) else F); me.materials.append(mats[name]); me.update()
    if C is not None: a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.column_stack([C, np.ones(len(C))]).ravel().astype(np.float32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    S.collection.objects.link(bpy.data.objects.new(name, me))


BOX = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
def boxes(name, B):
    """x0, x1, y0, y1, z0, z1 each."""
    B = np.asarray(B, float).reshape(-1, 6); V = np.stack([np.stack([B[:, i], B[:, 2 + j], B[:, 4 + k]], 1) for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1).reshape(-1, 3); mesh(name, V, (BOX[None] + np.arange(len(B))[:, None, None]*8).reshape(-1, 4))


def beams(name, A, B, w, d):
    """Slanted bars, w wide along x, d deep across."""
    A, B = np.asarray(A, float).reshape(-1, 3), np.asarray(B, float).reshape(-1, 3); t = sh.unit(B - A); e = np.cross(t, [1, 0, 0]); e = sh.unit(e); V = np.stack([p + np.array([1, 0, 0])*w/2*i + e*d/2*j for p in (A, B) for i in (-1, 1) for j in (-1, 1)], 1).reshape(-1, 3); mesh(name, V, (np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])[None] + np.arange(len(A))[:, None, None]*8).reshape(-1, 4))


def tiles(name, x0, x1, y0, y1, side, z, tones, share):
    """A floor or ceiling of triangles in a few shades."""
    h = side*.866; V, C = [], []
    for j in range(int((y1 - y0)/h) + 1):
        i = np.arange(int((x1 - x0)/side) + 2); a = x0 + i*side - (j % 2)*side/2; y = y0 + j*h; b = a + side/2
        for T in (((a, y), (a + side, y), (b, y + h)), ((b, y + h), (a + side, y), (b + side, y + h))): V.append(np.stack([np.stack([np.broadcast_to(p, len(i)), np.broadcast_to(q, len(i))], 1) for p, q in T], 1)); C.append(np.repeat(np.array(tones)[r.choice(len(tones), len(i), p=share)][:, None], 3, 1))
    V, C = np.concatenate(V).reshape(-1, 2), np.concatenate(C).reshape(-1, 3); mesh(name, np.column_stack([V, z(V[:, 0], V[:, 1])]), np.arange(len(V)).reshape(-1, 3), C)


def tube(name, line, rad, dark=True, zz=1.):
    """A balcony edge: a wooden tube along x whose edge swings; dark scales with small lamps in them."""
    x = np.arange(-HALF - 12, HALF + 12, .6); a = np.linspace(0, 2*np.pi, 21)[:-1]; y, z = line(x); P = np.stack([np.repeat(x[:, None], 20, 1), y[:, None] - np.cos(a)*rad*1.15, z[:, None] + np.sin(a)*rad*zz], 2); n = len(x); i = (np.arange(n - 1)[:, None]*20 + np.arange(20)).ravel(); j = (np.arange(n - 1)[:, None]*20 + (np.arange(20) + 1) % 20).ravel()
    C = np.array([.62, .33, .11])*(1 + .10*r.normal(size=(n, 20, 1)) - .30*(np.arange(n) % 3 == 0)[:, None, None]); mesh(name, P.reshape(-1, 3), np.stack([i, j, j + 20, i + 20], 1), np.clip(C, .02, 1).reshape(-1, 3), True)
    q = [(x[k], y[k] - np.cos(b)*rad*1.17, z[k] + np.sin(b)*rad*zz*1.02) for k in range(3, n - 3, 3) for b in (-.35, -.85, -1.3) if r.random() < .55]; q = np.array(q); boxes('spot', np.column_stack([q[:, 0] - .16, q[:, 0] + .16, q[:, 1] - .05, q[:, 1] + .05, q[:, 2] - .07, q[:, 2] + .07]))


def cocoon(x, y, z, R, H, lean, net=False):
    """An egg of wooden scales, cut off at a slant above, with a dark rim and a round door; or a net of laths with light inside."""
    n, m = 48, 30; v = np.linspace(0, 1, m); a = np.linspace(0, 2*np.pi, n, endpoint=False); prof = np.interp(v, [0, .10, .25, .42, .6, .76, .9, 1.], [.74, .93, 1., .95, .78, .54, .27, .04]); P = np.array([[(x + R*p*np.cos(b) + lean*H*.35*w**2, y + R*p*np.sin(b), z + H*w) for b in a] for p, w in zip(prof, v)])
    i, j = [q.ravel() for q in np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij')]
    if net:
        for d in (1, -1): A, B = P[i, j], P[i + 1, (j + d) % n]; k = (j + (i if d < 0 else -i)) % 2 == 0; laths('wood2', A[k], B[k])
        boxes('glow', [(x - R*.45, x + R*.45, y - R*.4, y + R*.4, z + .1, z + 2.6)]); boxes('dark', [(x - R*.8, x + R*.8, y - R*.7, y + R*.7, z + 2.7, z + 3.0)]); return
    keep = ~((np.cos(a[j] + np.pi/2) > .87) & (v[i] < .33)); C = np.array([.66, .37, .14])*(1 + .13*r.normal(size=(m, n, 1))); F = np.stack([i*n + j, i*n + (j + 1) % n, (i + 1)*n + (j + 1) % n, (i + 1)*n + j], 1)[keep]; V = P.reshape(-1, 3)[F].reshape(-1, 3); c = np.repeat(C[i[keep], (j[keep] + i[keep]) % n][:, None], 4, 1).reshape(-1, 3); mesh('wood', V, np.arange(len(V)).reshape(-1, 4), np.clip(c, .02, 1))
    boxes('glow', [(x - R*.4, x + R*.4, y - R*.3, y + R*.3, z + .1, z + 2.2)]); q = P[r.integers(4, m - 4, 9), r.integers(0, n, 9)]; e = q - [x, y, 0]; q = q + sh.unit(e*[1, 1, 0])*.05; boxes('dark', np.column_stack([q[:, 0] - .2, q[:, 0] + .2, q[:, 1] - .2, q[:, 1] + .2, q[:, 2] - .2, q[:, 2] + .2]))
def laths(name, A, B):
    w = .07; V = np.stack([p + np.array(e)*w for p in (A, B) for e in ((-1, 0, -.6), (1, 0, .6), (0, 1, 0))], 1).reshape(-1, 3); mesh(name, V, (np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])[None] + np.arange(len(A))[:, None, None]*6).reshape(-1, 4))


def tree(x, y, z, h):
    n = 900; d = sh.unit(r.normal(size=(n, 3))); p = np.array([x, y, z + h*.72]) + d*r.uniform(.55, 1, (n, 1))*np.array([h*.30, h*.30, h*.27])*(1 + .25*r.random((n, 1))); q = r.normal(size=(n, 3, 3))*.13; mesh('leaf', (p[:, None] + q).reshape(-1, 3), np.arange(n*3).reshape(-1, 3), np.repeat(np.array([.07, .16, .03])*r.uniform(.4, 1.6, (n, 1)), 3, 0)); boxes('trunk', [(x - .08, x + .08, y - .08, y + .08, z, z + h*.6)]); boxes('white', [(x - 1, x + 1, y - 1, y + 1, z, z + .45)])


def people(n, y0, y1, z, x0=None, x1=None):
    x, y, h = r.uniform(-HALF if x0 is None else x0, HALF if x1 is None else x1, n), r.uniform(y0, y1, n), r.uniform(1.55, 1.85, n)
    for name, c, a, b, w in (('cloth1', 0, 0, .48, .15), ('cloth2', 1, .48, .84, .20), ('skin', 2, .86, 1., .10)): boxes(name, np.column_stack([x - w, x + w, y - .12, y + .12, z + h*a, z + h*b]))


mat('floor', (1, 1, 1), .12, many=True); mat('ceiling', (1, 1, 1), .8, many=True); mat('white', (.84, .83, .78), .45, .05); mat('cream', (.50, .45, .37) if FRONT else (.30, .27, .22), .6); mat('wood', (1, 1, 1), .42, many=True); mat('wood2', (.62, .40, .20), .5); mat('dark', (.018, .018, .02), .35); mat('spot', (1., .86, .62), .5, 9.); mat('glow', (1., .66, .33), .5, 3.2)
mat('lamp', (1., .90, .68), .5, 11.); mat('screen', (.45, .68, .95), .4, 1.8); mat('leaf', (1, 1, 1), .6, many=True); mat('trunk', (.12, .08, .05), .8); mat('cloth1', (.03, .035, .05), .9); mat('cloth2', (.16, .15, .17), .9); mat('skin', (.45, .28, .2), .7); mat('slab', (.50, .52, .50), .6); mat('sign', (1., .62, .05), .5, 1.6)
top = lambda x, y: edge(x) + .9 + .17*np.clip(y + LEAN*edge(x), 0, 60)
SAND = [(.62, .58, .50), (.50, .42, .31), (.40, .31, .20), (.68, .66, .61)]; CEIL = [(.66, .62, .55), (.50, .46, .40), (.33, .30, .26), (.78, .76, .72)]
X = np.arange(-75 if FRONT else -27, 76 if FRONT else 28, 3)*M; e = edge(X); beams('white', np.column_stack([X, .55 + 0*X, 0*X]), np.column_stack([X, .55 - LEAN*e, e]), .46, .78)
tiles('ceiling', -HALF - 25, HALF + 25, -14, 30, 1.7, top, CEIL, (.40, .26, .20, .14))
lamps = [(x + 4*(j % 2), y) for j, y in enumerate((-4., 3., 10., 17.)) for x in np.arange(-HALF - 8, HALF + 8, 8.)]
for x, y in lamps:
    q = np.array(sh.cluster((x + r.uniform(-1, 1), y), r.choice([.9, 1.3]), range(0, 360, 60))); q = np.vstack([q, q.mean(0)]); mesh('lamp', np.column_stack([q, top(q[:, 0], q[:, 1]) - .12]), [(6, k, (k + 1) % 6) for k in range(6)])
if FRONT:
    tiles('floor', -HALF - 8, HALF + 8, 0, 34, 2.6, lambda x, y: 0*x, SAND, (.40, .25, .12, .23)); boxes('cream', [(-HALF - 10, HALF + 10, 24, 24.3, 0, 40)]); swing = lambda x, k: np.sin(x/13 + k) + .6*np.sin(x/6.1 + 2*k)
    low, high = (lambda x: 11.5 + 1.6*swing(x, 0)), (lambda x: 8.5 + 2.2*swing(x, 1.3)); W = 100.
    for f, line, rad in ((5.2, low, .82), (10.6, high, 1.18)):
        tube('wood', lambda x: (line(x), f - rad*.55 + 0*x), rad); q = np.arange(-W - 4, W + 4, 1.5); boxes('slab', np.column_stack([q, q + 1.5, line(q) + .2, 0*q + 24, 0*q + f - .7, 0*q + f])); boxes('dark', np.column_stack([q, q + 1.5, line(q) + .9, 0*q + 24, 0*q + f - 1.35, 0*q + f - .75])); boxes('white', np.column_stack([q, q + 1.46, line(q) - .05, line(q), 0*q + f + 1.05, 0*q + f + 1.10])); people(70, 13.5, 20, f, -W, W); q = np.arange(-W, W, 5.); boxes('spot', np.column_stack([q, q + .5, 0*q + 15, 0*q + 15.5, 0*q + f - 1.42, 0*q + f - 1.36]))
    q = np.arange(-W + 2, W - 2, 7.3); k = r.random(len(q)); boxes('dark', np.column_stack([q, q + 5.4, 0*q + 23.5, 0*q + 24, 0*q, 0*q + 2.9])); boxes('glow', np.column_stack([q + .5, q + 4.9, 0*q + 23.3, 0*q + 23.4, 0*q + 2.2, 0*q + 2.7])[k < .75]); boxes('screen', np.column_stack([q + 1, q + 3.2, 0*q + 23.2, 0*q + 23.4, 0*q + 7., 0*q + 8.3])[k > .45]); boxes('sign', np.column_stack([q + 2, q + 3.4, 0*q + 22.8, 0*q + 23.1, 0*q + 3.05, 0*q + 3.4])[k > .3]); boxes('dark', np.column_stack([q, q + 5.8, 0*q + 14, 0*q + 15.2, 0*q, 0*q + 1.1])); boxes('glow', np.column_stack([q + .6, q + 5, 0*q + 23.4, 0*q + 23.6, 0*q + 13.2, 0*q + 14.2])[k < .5])
    for x in np.arange(-96, 100, 17.5): boxes('white', [(x - .38, x + .38, 6.6, 7.4, 0, float(edge(x)) - 1)]); [beams('white', [(x, 7, float(edge(x)) - 1.2)], [(x + a, 7 + b, float(edge(x)) + 3.0)], .3, .3) for a, b in ((-4, -2), (4, -2), (0, 5))]
    for x in (-62, -20, 24, 58): beams('white', [(x, 9.5, .2), (x + 1.8, 9.5, .2)], [(x, 15.5, 5.3), (x + 1.8, 15.5, 5.3)], .25, 1.5); beams('dark', [(x + .9, 9.5, .25)], [(x + .9, 15.5, 5.35)], 1.4, 1.1)
    for x, y, z, R, H, l, n in ((-78, 5.4, 0, 3.8, 7.6, .3, 0), (-69, 8.2, 0, 3., 6., -.3, 1), (-43, 4.8, 0, 3.4, 7.2, .4, 1), (-34, 6.2, 0, 4.2, 8.4, -.2, 0), (-9, 9, 10.7, 3.4, 6.2, .3, 0), (33, 5.2, 0, 4., 8.2, .3, 0), (42.5, 7.5, 0, 3.2, 6.4, -.4, 1), (71, 5.2, 0, 3.6, 7.4, -.3, 0), (80, 7.6, 0, 3.2, 6.2, .3, 1), (17, 10.5, 10.7, 3., 5.6, -.3, 1), (-55, 11, 10.7, 3.2, 5.8, .2, 0), (52, 11, 10.7, 3.2, 5.8, .2, 0)): cocoon(x, y, z, R, H, l, bool(n))
    for x in (-88, -52, -27, -15, 14, 27, 50, 63, 90): tree(x, 4.2 + 2*r.random(), 0, r.uniform(4.2, 5.4))
    people(210, 1.5, 13, 0, -W, W)
    for a, b in ((-HALF - 8, -W), (W, HALF + 8)):                              # the wings: three floors of offices up to the glass
        for f in sh.FLOORS: boxes('slab', [(a, b, -LEAN*f + .75, 24, f - .85, f)]); q = np.arange(a, b, 2.4); [boxes('lamp', np.column_stack([q, q + 1.1, 0*q - LEAN*f + d, 0*q - LEAN*f + d + .16, 0*q + f - .92, 0*q + f - .86])) for d in (2.5, 5.5, 9.)]
        boxes('cream', [(a, b, 9, 9.3, 0, 26)]); q = np.arange(a + 1, b, 3.9); boxes('dark', np.column_stack([q, q + 1.3, 0*q + 8.8, 0*q + 8.95, 0*q, 0*q + 2.2])); [boxes('trunk', np.column_stack([q + .5, q + 2.1, 0*q + 2 - LEAN*f, 0*q + 2.8 - LEAN*f, 0*q + f, 0*q + f + .76])) for f in (0, *sh.FLOORS)]
else:
    f = sh.FLOORS[0]; tiles('floor', -HALF - 10, HALF + 10, -LEAN*f + .7, 34, 2.6, lambda x, y: 0*x + f, SAND, (.3, .3, .2, .2)); boxes('slab', [(-HALF - 10, HALF + 10, -LEAN*f + .75, 34, f - 1., f - .02)]); boxes('floor', [(-HALF - 10, HALF + 10, 0, 34, -.1, 0)]); boxes('slab', [(-HALF - 10, HALF + 10, 6, 6.3, 0, 4.4)]); q = np.arange(-HALF, HALF, 6.); boxes('lamp', np.column_stack([q, q + 1.4, 0*q + 2.5, 0*q + 2.7, 0*q + 4.1, 0*q + 4.18])); boxes('dark', np.column_stack([q + 2, q + 4.6, 0*q + 5.8, 0*q + 5.95, 0*q, 0*q + 3.2]))
    tube('wood', lambda x: (15 + 1.8*np.sin(x/9), 10.2 + 0*x), 1.15); q = np.arange(-HALF - 6, HALF + 6, 1.5); boxes('slab', np.column_stack([q, q + 1.5, 15.4 + 1.8*np.sin(q/9), 0*q + 28, 0*q + 9.9, 0*q + 10.8])); boxes('cream', [(-HALF - 10, HALF + 10, 27, 27.3, 0, 48)]); q = np.arange(-HALF, HALF, 8.); boxes('glow', np.column_stack([q, q + 5, 0*q + 26.6, 0*q + 26.9, 0*q + f + 2, 0*q + f + 2.6]))
    for y in (1.5, 4.2, 6.9): q = np.arange(-HALF, HALF, .72); q = q[(np.arange(len(q)) % 9) < 7]; boxes('dark', np.column_stack([q, q + .6, 0*q + y, 0*q + y + .6, 0*q + f + .3, 0*q + f + .45])); boxes('dark', np.column_stack([q, q + .6, 0*q + y + .55, 0*q + y + .65, 0*q + f + .45, 0*q + f + .95]))
    for x in np.arange(-40, 48, 17.5): boxes('white', [(x - .42, x + .42, 8.6, 9.4, f, 23)]); [beams('white', [(x, 9, 22.8)], [(x + a, 9 + b, 28.6)], .34, .34) for a, b in ((-5, -3), (5, -3), (0, 5))]
    cocoon(-24, 13, f, 4.2, 9., .3); cocoon(-13, 15, f, 3.4, 7., -.3, True); cocoon(27, 12.5, f, 3.8, 8.2, -.2); [tree(x, 11, f, 5.) for x in (-34, 6, 40)]; people(60, 1, 12, f); people(12, 1, 5, 0)


def shoot():
    W_ = bpy.data.worlds.new('w'); S.world = W_; W_.use_nodes = True; W_.node_tree.nodes['Background'].inputs[0].default_value = (.80, .90, 1., 1); W_.node_tree.nodes['Background'].inputs[1].default_value = .55
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(l); l.data.energy = 2.2; l.data.angle = .02; l.rotation_euler = Vector((.35, -.75, .62)).to_track_quat('Z', 'Y').to_euler()
    S.render.engine = 'CYCLES'; S.cycles.device = card(); S.cycles.samples = 96; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.render.use_persistent_data = True; S.cycles.sample_clamp_indirect = 4; S.render.image_settings.file_format = 'OPEN_EXR'; S.view_settings.view_transform = 'Raw'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; D, ez, tall = (38., 1.7, 22.6) if FRONT else (60., 3., 30.6); n, strips, hi = (150, 3, 682) if FRONT else (50, 2, 1024); zmax = tall/np.sqrt(1 + LEAN**2); f = lambda z: (z - ez)/(D - LEAN*z); t0, t1, wide = f(0) - .01, f(zmax) + .01, M/(D - LEAN*zmax)*1.04
    ph = 1500 if FRONT else 1600; pw = max(24, round(ph*wide/(t1 - t0))); S.render.resolution_x, S.render.resolution_y = pw, ph; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.lens = 36/(t1 - t0); cam.data.shift_y = (t0 + t1)/2/(t1 - t0); cam.data.clip_end = 500; cam.rotation_euler = (np.pi/2, 0, 0); tmp = tempfile.mkdtemp(); out = np.zeros((2 if FRONT else 1, 2048, 2048, 3)); t = time.time()
    for k in ([int(opt['test'])] if 'test' in opt else range(n)):
        x = (k - n/2 + .5)*M; cam.location = (x, -D, ez); S.render.filepath = os.path.join(tmp, 'p.exr'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); a = np.empty(pw*ph*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(ph, pw, 4)[..., :3].astype(float); bpy.data.images.remove(im); os.remove(S.render.filepath)
        v = (np.arange(hi) + .5)/hi; z = np.clip((v - .006)/.985, 0, 1)*zmax; u = (np.arange(82) + .5 - 1)/80*M - M/2; i = (f(z) - t0)/(t1 - t0)*ph - .5; j = (u[None]/(D - LEAN*z)[:, None]/((t1 - t0)*pw/ph) + .5)*pw - .5; i = np.repeat(np.clip(i, 0, ph - 1.01)[:, None], 82, 1); j = np.clip(j, 0, pw - 1.01); i0, j0 = i.astype(int), j.astype(int); fi, fj = (i - i0)[..., None], (j - j0)[..., None]; q = (a[i0, j0]*(1 - fj) + a[i0, j0 + 1]*fj)*(1 - fi) + (a[i0 + 1, j0]*(1 - fj) + a[i0 + 1, j0 + 1]*fj)*fi
        s, c = (k % 75)//25 if FRONT else k//25, k % 25; o = out[k//75 if FRONT else 0]; x0 = c*80 - 1; w = slice(max(x0, 0), x0 + 82); o[s*hi:(s + 1)*hi, w] = q[:, (1 if x0 < 0 else 0):]
        if k % 25 == 0: print('column', k, round(time.time() - t), 's', flush=True)
    os.rmdir(tmp); return out


METAL = .50
def glassed(a):
    """What the green glass lets through: darker, greener, lamps kept from burning out."""
    a = a*np.array([.55, .86, .80])*.70 + np.array([.004, .010, .010]); return np.minimum(a/(1 + a*.55), np.array([.46, .44, .37]))/(1 - METAL)              # the coat is written as part metal, so that the engine mirrors the surroundings in it; the picture is made brighter by as much
if __name__ == '__main__':
    raw = os.path.join(tempfile.gettempdir(), f'hall_{word}.npy'); out = np.load(raw).astype(float) if 'grade' in sys.argv else shoot(); 'grade' in sys.argv or np.save(raw, out.astype(np.float32))              # grade: only the glass again, over the last pictures
    for a, name in zip(out, ('hall_a', 'hall_b') if FRONT else ('side',)): a = glassed(a); print(name, 'mean', a.reshape(-1, 3).mean(0).round(3)); pictures.save(os.path.join(here, 'textures'), name + '_color', pictures.enc(np.clip(a, 0, 1)), 88); pictures.save(os.path.join(here, 'textures'), name + '_orm', pictures.orm(np.ones((32, 32)), np.full((32, 32), .05), METAL), 90)
