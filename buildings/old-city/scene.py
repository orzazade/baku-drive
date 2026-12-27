"""The Old City as it will stand in the game, for test pictures: every model of place.json at its place, the ground of all ground.json, the houses of
OpenStreetMap that nobody has built yet as plain boxes, and eyes in metres of the game (x east, y north), 1.6 m over the ground.
blender -b --factory-startup -P scene.py -- glbs=<folder with the .glb files> out=<folder> sky=<some .hdr> [osm=<osm.json>] [only=A,B] [sun=135,25] [samples=64] [scale=.6] <eye ...>"""
import bpy, sys, os, json, time
import numpy as np
from math import radians, cos, sin, tan, atan2, hypot, pi
from mathutils import Vector, Matrix
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import land

EYES = {                                     # from, to (x, y, height over the ground), degrees across, picture
    'square': ((-509, -471, 1.6), (-449, -428, 10), 62, (1500, 1300)),
    'sea': ((-425, -497, 1.6), (-449, -430, 9), 62, (1500, 1300)),
    'northeast': ((-458, -372, 1.6), (-449, -428, 8), 66, (1500, 1300)),
    'middle': ((-560, -500, 1.6), (-505, -462, 5), 66, (1600, 1100)),
    'avenue': ((-404, -509, 1.6), (-452, -435, 8), 56, (1500, 1300)),
    'corner': ((-494, -454, 1.6), (-512, -440, 5), 70, (1600, 1100)),
    'inn': ((-500, -456, 1.6), (-486, -480, 3), 72, (1600, 1100)),
    'bazaar': ((-481, -412.5, -16.2, 'abs'), (-497, -401, -17.6, 'abs'), 76, (1600, 1100)),
    'court': ((-484.5, -405.5, -17.2, 'abs'), (-498, -407, -17., 'abs'), 84, (1600, 1100)),
    'bath': ((-479, -423.5, -16.6, 'abs'), (-494, -418, -15.8, 'abs'), 74, (1600, 1100)),
    'top': ((-457.6, -429, 10.6, 'abs'), (-492, -416, -18, 'abs'), 66, (1400, 1050)),
    'west': ((-478, -446, 1.6), (-510, -425, 6), 80, (1600, 1100)),
    'ruin': ((-492, -452, 1.7), (-462, -462, -2), 76, (1600, 1100)),
    'above': ((-430, -560, 75), (-470, -430, 0), 62, (1600, 1300)),
    'roofs': ((-449, -428, 29.5), (-520, -440, 0), 80, (1600, 1100)),
    'lane': ((-470, -391, 1.6), (-502, -407, 4), 75, (1600, 1100)),
}
def options():
    a = sys.argv[sys.argv.index('--') + 1:]; return [x for x in a if '=' not in x], dict(x.split('=', 1) for x in a if '=' in x)

def plain(name, col, rough=.9, noise=.12, size=2.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    c = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = size; n.inputs['Detail'].default_value = 6; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (*[v*(1 - noise*2) for v in col], 1); mix.inputs['B'].default_value = (*[min(1, v*(1 + noise*2)) for v in col], 1); nt.links.new(c.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color']); return m

def lin(c): c = np.array(c, float)/255; return tuple(np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4))

def inside(P, x, y):
    x1, y1 = np.array(P).T; x2, y2 = np.roll(x1, -1), np.roll(y1, -1); r = np.zeros(x.shape, bool)
    for a, b, c, d in zip(x1, y1, x2, y2):
        if b != d: r ^= ((b > y) != (d > y)) & (x < (c - a)*(y - b)/(d - b) + a)
    return r

def ground(areas, holes, x0=-640, x1=-300, y0=-620, y1=-260, step=.5):
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); Z = land.height(X, Y); h, w = X.shape; i = (np.arange(h - 1)[:, None]*w + np.arange(w - 1)).ravel(); F = np.stack([i, i + 1, i + w + 1, i + w], 1); cx, cy = X[:-1, :-1].ravel() + step/2, Y[:-1, :-1].ravel() + step/2; k = np.zeros(len(F), int); mats = [plain('street', lin((120, 116, 110)))]
    for col, P in areas:
        mats.append(plain('area', lin(col))); q = np.array(P); lo, hi = q.min(0), q.max(0); near = (cx > lo[0]) & (cx < hi[0]) & (cy > lo[1]) & (cy < hi[1]); j = np.where(near)[0]; k[j[inside(P, cx[j], cy[j])]] = len(mats) - 1
    keep = np.ones(len(F), bool)
    for P in holes: q = np.array(P); lo, hi = q.min(0), q.max(0); j = np.where((cx > lo[0]) & (cx < hi[0]) & (cy > lo[1]) & (cy < hi[1]))[0]; keep[j[inside(P, cx[j], cy[j])]] = False
    F, k = F[keep], k[keep]; me = bpy.data.meshes.new('ground'); me.from_pydata(np.stack([X, Y, Z], 2).reshape(-1, 3).tolist(), [], F.tolist())
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', k.astype(np.int32)); bpy.context.scene.collection.objects.link(bpy.data.objects.new('ground', me))

def boxes(osm, gone):
    m = [plain('house' + str(i), lin(c), size=.8) for i, c in enumerate(((186, 168, 138), (170, 152, 124), (198, 182, 154)))]
    for n, o in enumerate(json.load(open(osm))):
        t = o['t']; c = o['c']
        if 'building' not in t or len(o['p']) < 4 or o['id'][0] == 'r' or o['id'] in gone or not (-640 < c[0] < -300 and -620 < c[1] < -260): continue
        p = o['p'][:-1]; lv = t.get('building:levels'); H = 3.6*float(lv) if lv and lv.isdigit() else 8. + (n*7 % 5); z = [float(land.height(*q)) for q in p]; s = sum(p[i][0]*p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0]*p[i][1] for i in range(len(p)))
        if s < 0: p = p[::-1]
        a, b = min(z) - 3, max(z) + H; k = len(p); V = [(*q, a) for q in p] + [(*q, b) for q in p]; me = bpy.data.meshes.new('b'); me.from_pydata(V, [], [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)] + [list(range(k, 2*k))]); me.materials.append(m[n % 3]); bpy.context.scene.collection.objects.link(bpy.data.objects.new('b', me))

def trees(L):
    leaf, bark = plain('leaf', (.05, .085, .03), .8, .3, 3.), plain('bark', (.10, .08, .06)); rng = np.random.default_rng(3); size = dict(olive=(4.5, 2.2), pine=(9, 3.), plane=(10, 3.6), mulberry=(6, 2.8), acacia=(7, 3), cypress=(9, 1.2), bush=(1.2, .7), oleander=(2.2, 1.), palm=(5, 1.4), cone=(4, 1.), tree=(6, 2.6))
    for t in L:
        x, y = land.world(t['lat'], t['lon']); z = float(land.height(x, y)); H, R = size[t['kind']]; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(x, y, z + H - R*.9)); o = bpy.context.object; v = np.empty(len(o.data.vertices)*3, 'f'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)*(1 + rng.normal(0, .13, (len(v)//3, 1))); o.data.vertices.foreach_set('co', v.ravel()); o.scale = (R, R, min(R*1.1, H/2) if t['kind'] != 'cypress' else H/2); o.data.materials.append(leaf)
        if H > 2: bpy.ops.mesh.primitive_cylinder_add(radius=.16, depth=H - R, location=(x, y, z + (H - R)/2)); bpy.context.object.data.materials.append(bark)

def light(opt):
    S = bpy.context.scene; az, el = [float(v) for v in opt.get('sun', '135,25').split(',')]; w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    im = bpy.data.images.load(os.path.abspath(opt['sky'])); W, H = im.size; p = np.empty(W*H*4, np.float32); im.pixels.foreach_get(p); p = p.reshape(H, W, 4); med = np.median(p[H*6//10:, :, :3].sum(2)); q = p[..., :3].sum(2, keepdims=True); p[..., :3] *= np.minimum(1, 6*med/np.maximum(q, 1e-6)); p[..., :3] *= .75/med
    sk = bpy.data.images.new('sky', W, H, float_buffer=True, is_data=False); sk.colorspace_settings.name = 'Linear Rec.709'; sk.pixels.foreach_set(p.ravel()); sk.pack(); t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = sk; nt.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(opt.get('fill', 1.))
    v = Vector((sin(radians(az)), cos(radians(az)), tan(radians(el)))); o = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); S.collection.objects.link(o); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.data.energy = float(opt.get('strong', 3.6)); o.data.color = (1, .95, .87); o.data.angle = radians(.55)

def main():
    names, opt = options(); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; import view; S.cycles.device = view.card(); S.cycles.samples = int(opt.get('samples', 64)); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.render.use_persistent_data = True
    try: S.cycles.denoiser = 'OPTIX'
    except TypeError: pass
    D = json.load(open(os.path.join(here, 'place.json'))); only = opt.get('only', '').split(',') if opt.get('only') else None; gone = set(); holes = []; areas = []; T = []
    for m in D['models']:
        x, y = land.world(m['lat'], m['lon']); gone |= set(m.get('replaces', []))
        for P in m.get('holes', []): holes.append([land.world(*q) for q in P])
        g = os.path.join(os.path.dirname(here), m['folder'], 'ground.json')
        if os.path.exists(g):
            d = json.load(open(g)); T += d.get('trees', []); col = dict(lawn=(88, 104, 52), asphalt=(84, 84, 86), plaza=(170, 160, 144)); areas += [(a.get('rgb') or col[a['kind']], [land.world(*q) for q in a['outline']]) for a in d['areas']]
        f = os.path.join(opt['glbs'], m['name'] + '.glb')
        if (only and m['name'] not in only) or not os.path.exists(f): continue
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); z = float(m['z']) if 'z' in m else float(land.height(x, y)) + m.get('zero', 0.)
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-radians(m['turn']), 4, 'Z')
        for o in set(bpy.data.objects) - old:
            if o.parent is None: o.matrix_world = M @ o.matrix_world
        print(m['name'], round(time.time() - t0), 's', flush=True)
    for m in bpy.data.materials: m.use_backface_culling = False
    ground(areas, holes)
    if 'osm' in opt: boxes(opt['osm'], gone)
    trees(T); light(opt); S.view_settings.view_transform = opt.get('film', 'Standard'); S.view_settings.exposure = float(opt.get('ev', 0.))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 3000; os.makedirs(opt['out'], exist_ok=True)
    for k in names or EYES:
        nick, k = k.split('@', 1) if '@' in k else (k if k in EYES else 'eye', k)          # name@((x, y, height), (x, y, height), degrees, (width, height)): an eye of the moment
        a, b, wide, (W, H) = EYES[k] if k in EYES else eval(k); a, b = [Vector((p[0], p[1], p[2] + (0. if len(p) > 3 else float(land.height(p[0], p[1]))))) for p in (a, b)]; cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle_x = radians(wide); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 18/tan(radians(wide)/2); cam.data.sensor_width = 36
        S.render.resolution_x, S.render.resolution_y = W, H; S.render.resolution_percentage = round(100*float(opt.get('scale', .6))); S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92; n = nick; S.render.filepath = os.path.join(opt['out'], n + '.jpg'); bpy.ops.render.render(write_still=True); print(n, round(time.time() - t0), 's', flush=True)
if __name__ == '__main__': main()
