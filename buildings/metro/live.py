"""Shows a station in a live Blender while it is being built (through the Blender MCP): makes its pieces straight from the station's code, puts them where station.json says, lights it with the lamps of the pieces.

In the live Blender:
    import sys; sys.path.insert(0, '<repo>/metro'); import live
    live.show('cabbarli', 'cabbarli')                       # folder metro-cabbarli, module cabbarli.py: reads the code anew, makes the pieces, runs <module>_station.py
    live.stand((36, 0, 1.65), (58, 0, 1.7), wide=84)        # the camera where a passenger stands; then `look` with mode camera
Only pieces and pictures whose code changed are made again. The shared pieces come from Metro.glb (live.METRO). For the finished file build.py, check.py and view.py count, not this."""
import bpy, sys, os, json, math, time, hashlib, importlib, subprocess
from mathutils import Vector, Matrix
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); METRO = os.environ.get('METRO_GLB', '/tmp/bm/Metro.glb')
ART, MADE, SHARED, NOW = {}, {}, {}, {}


def kelvin(t): t = t/100; r = 1. if t <= 66 else 1.292936*(t - 60)**-.1332; g = .390082*math.log(t) - .631841 if t <= 66 else 1.129891*(t - 60)**-.0755; b = 1. if t >= 66 else .543207*math.log(max(t - 10, 1.01)) - 1.196254; q = [min(max(x, 0), 1)**2.2 for x in (r, g, b)]; m = max(q); return [x/m for x in q]
def place(e): return Matrix.Translation((e['x'], e['y'], e['z']))@Matrix.Rotation(math.radians(e.get('turn', 0)), 4, 'Z')


def picture(name, a, colour):
    a = np.asarray(a, 'f4'); a = a[..., None].repeat(3, 2) if a.ndim == 2 else a; h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=False); i.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; q = np.ones((h, w, 4), 'f4'); q[..., :3] = a[..., :3]; i.pixels.foreach_set(q.ravel()); i.pack(); return i


def material(core, m):
    tex, rough, metal, light, _ = core.LOOK[m]; key = hashlib.sha1((m + repr(core.LOOK[m]) + (importlib.import_module('signs').sign(core.ART[tex]) if tex else '')).encode()).hexdigest()
    if key in ART: return ART[key]
    M = bpy.data.materials.new('live ' + m); M.use_nodes = True; T = M.node_tree; N, K = T.nodes, T.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    c = N.new('ShaderNodeVertexColor'); c.layer_name = 'Color'
    if tex:
        t0 = time.time(); art = core.ART[tex](); print(f'{m}: picture drawn in {time.time() - t0:.0f} s'); n = N.new('ShaderNodeTexImage'); n.image = picture(m, art[0], True); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; K.new(n.outputs[0], x.inputs[6]); K.new(c.outputs[0], x.inputs[7]); K.new(x.outputs[2], b.inputs['Base Color'])
        if art[1] is not None: n = N.new('ShaderNodeTexImage'); n.image = picture(m + ' orm', art[1], False); s = N.new('ShaderNodeSeparateColor'); K.new(n.outputs[0], s.inputs[0]); K.new(s.outputs[1], b.inputs['Roughness']); K.new(s.outputs[2], b.inputs['Metallic'])
        if art[2] is not None: n = N.new('ShaderNodeTexImage'); n.image = picture(m + ' normal', art[2], False); s = N.new('ShaderNodeNormalMap'); K.new(n.outputs[0], s.inputs[1]); K.new(s.outputs[0], b.inputs['Normal'])
        if len(art) > 3: n = N.new('ShaderNodeTexImage'); n.image = picture(m + ' light', art[3], True); K.new(n.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    else: K.new(c.outputs[0], b.inputs['Base Color'])
    if light: b.inputs['Emission Color'].default_value = (1, .90, .74, 1); b.inputs['Emission Strength'].default_value = 6
    if m in core.SEE_THROUGH: b.inputs['Alpha'].default_value = core.SEE_THROUGH[m]
    ART[key] = M; return M


def mesh(core, name, S):
    me = bpy.data.meshes.new(name); V, F, U, C, W, I, k = [], [], [], [], [], [], 0
    for j, (m, s) in enumerate(S.items()): V.append(s['V']); F.append(s['F'] + k); U.append(s['UV']); C.append(s['C']); W.append(s['N']); I.append(np.full(len(s['F']), j)); k += len(s['V']); me.materials.append(material(core, m))
    V, F, U, C, W, I = (np.concatenate(q) for q in (V, F, U, C, W, I)); n = len(F); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(3*n); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, 3*n, 3, dtype='i4')); me.polygons.foreach_set('material_index', I.astype('i4'))
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', U[F.ravel()].astype('f4').ravel()); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype('f4').ravel()); me.update(); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.normals_split_custom_set_from_vertices(W.astype('f4')); return me


def shared():
    if SHARED: return
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=METRO)
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type == 'MESH': SHARED[o.name.split('.')[0]] = o.data; o.data.use_fake_user = True
        bpy.data.objects.remove(o)
    for m in bpy.data.materials:
        b = m.node_tree and next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and m.name.split('.')[0] == 'Lamp': b.inputs['Emission Color'].default_value = (1, .90, .74, 1); b.inputs['Emission Strength'].default_value = 6


def show(folder, module, only=None, station=True):
    """Reads the code anew and builds the scene. only: names of pieces to make (the others stay as they were)."""
    t0 = time.time(); home = os.path.join(ROOT, 'metro-' + folder); shared()
    for k, m in list(sys.modules.items()):
        f = getattr(m, '__file__', None) or ''
        if k != 'live' and any(os.path.abspath(f).startswith(os.path.abspath(os.path.join(ROOT, d)) + os.sep) for d in ('metro', 'metro-' + folder, 'kit', 'street-life')): del sys.modules[k]
    sys.path[:] = [home, HERE, os.path.join(ROOT, 'kit')] + [p for p in sys.path if 'metro' not in p]; importlib.invalidate_caches(); core = importlib.import_module('core'); mod = importlib.import_module(module); own, rows = {}, []; R = lambda a: [round(float(x), 3) + 0. for x in a]
    for k, f in mod.PIECES.items():
        if only and k not in only and k in MADE: own[k], t = MADE[k]; rows.append(t); continue
        try: p = f()
        except Exception as e: raise RuntimeError(f'{k}: {e!r}') from e
        S = p.done(); assert p.name == k, k; V = np.concatenate([s['V'] for s in S.values()]); lo, hi = V.min(0), V.max(0); n = sum(len(s['F']) for s in S.values()); t = dict(name=k, group=module, what=p.what, size=dict(x=R([lo[0], hi[0]]), y=R([lo[1], hi[1]]), z=R([lo[2], hi[2]])), triangles=n, limit=p.limit, materials=[q for q in core.LOOK if q in S], **p.about_()); old = MADE.get(k); MADE[k] = (mesh(core, k, S), t); MADE[k][0].use_fake_user = True; old and setattr(old[0], 'use_fake_user', False); own[k] = MADE[k][0]; rows.append(t)
        if n > p.limit: print('TOO MANY', k, n, p.limit)
    with open(os.path.join(home, 'pieces.json'), 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in rows) + '\n]\n')
    if station: q = subprocess.run(['python3', os.path.join(home, module + '_station.py')], capture_output=True, text=True); print(q.stdout[-600:], q.stderr[-1500:])
    table = {t['name']: t for f in (os.path.join(HERE, 'pieces.json'), os.path.join(home, 'pieces.json')) for t in json.load(open(f))}; doc = json.load(open(os.path.join(home, 'station.json'))); lay(doc, table, {**SHARED, **own}); print(f'{len(rows)} pieces, {sum(t["triangles"] for t in rows)} triangles, {time.time() - t0:.0f} s'); return table, doc


def steps(doc, table):
    out = []
    for d in doc.get('escalators', []):
        if any(k not in table for k in d['pieces']): continue
        P, x, z = [], 0., 0.
        for k in d['pieces']: P += [(x + a, z + b) for a, b in table[k]['path'] if not P or x + a > P[-1][0] + 1e-6]; x += table[k]['length']; z += table[k]['rise']
        run = [0.]; [run.append(run[-1] + math.dist(a, b)) for a, b in zip(P[:-1], P[1:])]; i, s = 0, 0.; c, n = math.cos(math.radians(d['turn'])), math.sin(math.radians(d['turn'])); a = d['start']
        while s < run[-1]:
            while run[i + 1] < s: i += 1
            t = (s - run[i])/(run[i + 1] - run[i]); u, w = (P[i][k] + (P[i + 1][k] - P[i][k])*t for k in (0, 1)); out.append(dict(name=d['step'], x=a[0] + c*u - n*d['y'], y=a[1] + n*u + c*d['y'], z=a[2] + w, turn=d['turn'])); s += d['every']
    return out


def lay(doc, table, home):
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for q in [q for q in bpy.data.meshes if not q.users]: bpy.data.meshes.remove(q)
    for q in [q for q in bpy.data.lights if not q.users]: bpy.data.lights.remove(q)
    made, kinds = [], {}
    for e in doc['pieces'] + steps(doc, table):
        if e['name'] not in home: print('not there:', e['name']); continue
        c = bpy.data.objects.new(e['name'], home[e['name']]); c.matrix_world = place(e); sc.collection.objects.link(c); s = table[e['name']]['size']; made.append((c, place(e)@Vector([sum(s[k])/2 for k in 'xyz']), max(b - a for a, b in s.values())/2))
        for l in table[e['name']]['lights']:
            k = (l['lumen'], l['warm'], tuple(l['size']))
            if k not in kinds: q = bpy.data.lights.new('l', 'AREA'); q.shape = 'RECTANGLE'; q.size, q.size_y = [max(s, .02) for s in l['size']]; q.color = kelvin(l['warm']); q.energy = l['lumen']/178; kinds[k] = q
            q = bpy.data.objects.new('l', kinds[k]); look = (place(e).to_3x3()@Vector(l.get('look', (0, 0, -1)))).normalized(); x = (place(e).to_3x3()@Vector(l.get('along', (1, 0, 0)))).normalized(); y = (-look).cross(x).normalized(); x = y.cross(-look); q.matrix_world = Matrix.Translation(place(e)@Vector(l['at']))@Matrix((x, y, -look)).transposed().to_4x4(); q.visible_camera = q.visible_glossy = False; sc.collection.objects.link(q); made.append((q, q.matrix_world.translation.copy(), 0))
    NOW['made'] = made; C = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', C); sc.collection.objects.link(co); C.clip_start = .02; sc.camera = co; C.sensor_fit = 'HORIZONTAL'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[1].default_value = 0
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 5; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 6; sc.cycles.samples = 64; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_tint = 0; sc.render.resolution_x, sc.render.resolution_y = 1200, 800


def stand(eye, to, wide=75, white=4600, bright=0, far=60, day=0):
    sc = bpy.context.scene; at, to = Vector(eye), Vector(to); co = sc.camera; co.location = at; co.rotation_euler = (at - to).to_track_quat('Z', 'Y').to_euler(); co.data.angle = math.radians(wide); sc.view_settings.white_balance_temperature = white; sc.view_settings.exposure = bright
    for c, mid, r in NOW['made']: c.hide_render = c.hide_viewport = (mid - at).length - r > far
    b = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.62, .74, .95, 1); b.inputs[1].default_value = day


def shots(folder, L, size=(960, 640), samples=48):
    """Several pictures at once as one sheet of two columns: L: [(eye, to, {wide...})]. Gives back the path, for `look` with image=."""
    sc = bpy.context.scene; w, h = size; n = len(L); rows = (n + 1)//2; A = np.zeros((rows*h, (2 if n > 1 else 1)*w, 4), 'f4'); A[..., 3] = 1; r = sc.render; keep = (r.resolution_x, r.resolution_y, sc.cycles.samples); r.resolution_x, r.resolution_y = w, h; sc.cycles.samples = samples; r.image_settings.file_format = 'JPEG'; os.makedirs(folder, exist_ok=True)
    for i, (eye, to, k) in enumerate(L):
        stand(eye, to, **k); r.filepath = os.path.join(folder, f'shot{i}.jpg'); bpy.ops.render.render(write_still=True); q = bpy.data.images.load(r.filepath); a = np.zeros(w*h*4, 'f4'); q.pixels.foreach_get(a); bpy.data.images.remove(q); y = (rows - 1 - i//2)*h; x = (i % 2)*w; A[y:y + h, x:x + w] = a.reshape(h, w, 4)
    q = bpy.data.images.new('sheet', A.shape[1], A.shape[0]); q.pixels.foreach_set(A.ravel()); q.filepath_raw = os.path.join(folder, 'sheet.jpg'); q.file_format = 'JPEG'; q.save(); bpy.data.images.remove(q); r.resolution_x, r.resolution_y, sc.cycles.samples = keep; return os.path.join(folder, 'sheet.jpg')
