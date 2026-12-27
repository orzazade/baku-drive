"""Makes textures/. Stone, granite, marble, steel and the printed sheet are the pictures of the station (metro-icherisheher/, metro/). The panes get the hall behind them, drawn from the station itself.
nice blender -b --factory-startup --python-exit-code 1 -P metro-pyramid/textures.py -- <Icherisheher.glb> [panes]"""
import sys, os, json, math, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import pull, shape as s
import bpy, bmesh
import numpy as np
from mathutils import Matrix
import pictures
from pictures import enc
a = sys.argv[sys.argv.index('--') + 1:]; save = lambda n, q, k=90: pictures.save(os.path.join(here, 'textures'), n, q, k)
MIRROR = np.array([.105, .124, .136])          # share of the sky a pane sends back; the rest is what stands behind
AIR = np.array([.085, .102, .112])             # what one sees where the look leaves through the glass on the far side


def stones():
    for k, (art, _) in dict(Split=('split', 1), Granite=('granite', 0), Marble=('marble', 0), Metal=('metal', 0), Print=('print', 0)).items():
        q = pull.ART[pull.LOOK[k][0]](); save(art + '_color', q[0]); save(art + '_orm', (q[1] if q[1].ndim == 3 else q[1])[::2, ::2], 86)
        if k == 'Split': save(art + '_normal', q[2], 88)


def hall(path):
    """The upper hall without its glass, in the axes of icher_top.py."""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(path)); made = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; st = json.load(open(os.path.join(pull.root, 'metro-icherisheher', 'station.json'))); t = next(d for d in st['doors'] if d['name'] == 'escalators top'); keep = []
    for e in st['pieces']:
        if e['name'] not in made or e['name'] in ('IcherPorch', 'IcherExit') or (e['z'] < t['z'] - 3 and e['name'] not in ('IcherArrive',)): continue
        o = made[e['name']].copy(); o.data = o.data.copy(); o.matrix_world = Matrix.Translation((t['x'] - e['x'], -e['y'], e['z'] - t['z']))@Matrix.Rotation(math.radians(e['turn'] - 180), 4, 'Z')@made[e['name']].matrix_world; keep.append((o, e['name']))
    for o in made.values(): bpy.data.objects.remove(o)
    for m in bpy.data.materials:          # by day the lamps are off: pale balls
        if m.name.split('.')[0] == 'Lamp' and m.use_nodes:
            for b in (b for b in m.node_tree.nodes if b.type == 'BSDF_PRINCIPLED'):
                for k, v in (('Emission Strength', 0.), ('Emission Color', (0, 0, 0, 1)), ('Base Color', (.30, .31, .32, 1))): [m.node_tree.links.remove(l) for l in list(b.inputs[k].links)]; b.inputs[k].default_value = v
    n = np.array([s.SL, 0, 1.]); n /= np.linalg.norm(n)
    for o, name in keep:
        bpy.context.scene.collection.objects.link(o); me = o.data; bm = bmesh.new(); bm.from_mesh(me); names = [m.name.split('.')[0] for m in me.materials]; gone = []
        for f in bm.faces:
            k = names[f.material_index]
            if k == 'Glass': gone.append(f)
            elif name == 'IcherGlass' and k == 'Paint':          # the outer bars are built, they are not drawn too
                P = np.array([o.matrix_world@v.co for v in f.verts])
                if ((P - [s.XF, 0, s.LOWZ])@n > .003).all() or any(((P - s.PANES[q]['o'])@s.outward(q) > .0015).all() for q in ('left', 'right')): gone.append(f)
        bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free()


def seen(eye, look, wide, size, near=.1):
    """What one sees from eye along the level way look, linear, with the share of each point that is filled."""
    sc = bpy.context.scene; c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.lens = 18/wide; c.clip_start = near; c.clip_end = 200; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; o.location = eye; o.rotation_euler = (math.pi/2, 0, math.atan2(look[1], look[0]) - math.pi/2)
    sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.samples = 160; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.86, .93, 1, 1); b.inputs[1].default_value = 1.
    f = os.path.join(tempfile.mkdtemp(), 'r.exr'); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); q = np.empty(size[0]*size[1]*4, 'f4'); im.pixels.foreach_get(q); return q.reshape(size[1], size[0], 4)


def panes(path):
    hall(path); N = s.ATLAS; D = np.ones((N, N, 3))*AIR*.5; rough = np.full((N, N), .07); at = s.PANES['dark']['at']; D[at[1]:at[3], at[0]:at[2]] = np.array([.020, .034, .030])
    look = {}
    for k in ('left', 'right'): q = s.PANES[k]; n = s.outward(k); m = q['o'] + q['u']/2; look[k] = (np.array([*(m + n*22)[:2], 2.2]), -n, 1.2, (2560, 1280), .1)
    look['front'] = (np.array([s.XF + 30, s.Y0, 2.4]), np.array([-1., 0, 0]), 1.2, (4096, 1024), .1); look['door'] = (np.array([s.DX + 14, 0, 1.6]), np.array([-1., 0, 0]), .34, (2048, 1024), 14.06)
    for k, (eye, way, wide, size, near) in look.items():
        R = seen(eye, way, wide, size, near); q = s.PANES[k]; a, b, c, d = q['at']; u, v = np.meshgrid((np.arange(c - a) + .5 - 1.5)/(c - a - 3), (np.arange(d - b) + .5 - 1.5)/(d - b - 3)); P = q['o'] + u[..., None]*q['u'] + v[..., None]*q['v'] - eye; way = way/np.linalg.norm(way); right = np.array([way[1], -way[0], 0]); z = np.maximum(P@way, .1)
        x, y = (P@right/z/wide + 1)/2*size[0] - .5, (P[..., 2]/z/wide*size[0]/2 + size[1]/2) - .5; x, y = np.clip(x, 0, size[0] - 1.001), np.clip(y, 0, size[1] - 1.001); i, j = x.astype(int), y.astype(int); f, g = (x - i)[..., None], (y - j)[..., None]; I = (R[j, i]*(1 - f) + R[j, i + 1]*f)*(1 - g) + (R[j + 1, i]*(1 - f) + R[j + 1, i + 1]*f)*g
        room = np.clip(I[..., :3], 0, 1.3); D[b:d, a:c] = room*(.30 if k != 'door' else .42) + AIR*(1 - I[..., 3:]); print(k, 'room behind, mean', D[b:d, a:c].mean((0, 1)).round(3), flush=True)
    m = 1 - D.mean(2)/(MIRROR.mean() + D.mean(2)); col = np.clip(MIRROR + D - .04*(1 - m[..., None]), 0, 1); save('pane_color', enc(col), 91); save('pane_orm', np.stack([np.ones_like(m), rough, m], 2), 90)


if 'panes' not in a[1:]: stones()
panes(a[0])
