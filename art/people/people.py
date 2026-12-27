"""Dresses people out of the parts of export.py and writes down how they walk, so that the game can draw a street full of them as plain shapes.
blender -b --factory-startup --python-exit-code 1 -P art/people/people.py -- <folder of export.py> <out folder> [only=Name,Name] [bones]
bones: only the player, finer and with his bones, to Player.glb: he is moved by Epic's walking (tools/walking.zsh), the others by their pictures.
Out come: People.glb (one shape for each figure, facing +x), Moves_<name>.exr (one column for each point, one row for each moment: first all places in cm, below them all normals),
Faces.png and people.json. All of it is made from Epic's City Sample and may only be used with Unreal: it stays out of git."""
import bpy, os, sys, json, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[:2]; bones = 'bones' in a[2:]; only = [x[5:].split(',') for x in a[2:] if x.startswith('only=')]; only = only[0] if only else None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import FIGURES, CLIPS, HOLDS, LONGEST, FACE, FACE_SKIN, SKIN, BLACK, WHITE
os.makedirs(out, exist_ok=True)
start = time.time()

def bring(name):
    """All that a file holds: its shapes and its bones."""
    bpy.ops.wm.read_factory_settings(use_empty=True); file = os.path.join(src, name)
    if os.path.exists(file + '.glb'): bpy.ops.import_scene.gltf(filepath=file + '.glb', merge_vertices=True)
    else: bpy.ops.wm.fbx_import(filepath=file + '.fbx')
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')], next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
def turn(m): return m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)

class Part:
    def of(self, show): q = Part(); q.__dict__.update(self.__dict__); q.F, q.UV, q.mat = self.F[show], self.UV[show], self.mat[show]; return q
kept = {}
def part(name, most, drop=()):
    """One piece of clothing, a head or hair, with no more triangles than `most`: its points, triangles, their places on the picture, their paints, and which bones carry a point."""
    if name in kept: return kept[name]
    shapes, arm = bring(name); size = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); o = max(shapes, key=size)
    for m in o.modifiers:
        if m.type == 'ARMATURE': m.show_viewport = m.show_render = False
    if 'FaceMesh' in name:
        # At this level of detail the names have slipped by one: what is called tear fluid is an eye. All heads are built the same way.
        for m, what in zip(o.data.materials, ('Head', 'Teeth', 'EyeL', 'EyeR', 'Edge')): m.name = what
    if drop:
        gone = {i for i, m in enumerate(o.data.materials) if m and any(k in m.name.lower() for k in drop)}
        import bmesh
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in gone], context='FACES'); b.to_mesh(o.data); b.free()
    if size(o) > most: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = most / size(o)
    bpy.context.view_layer.update(); d = bpy.context.evaluated_depsgraph_get(); mesh = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d)
    w = np.array(o.matrix_world); mesh.calc_loop_triangles(); p = Part(); p.name = name; n = len(mesh.vertices); V = np.empty(n * 3); mesh.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    F = np.array([t.vertices[:] for t in mesh.loop_triangles]); L = np.array([t.loops[:] for t in mesh.loop_triangles]); p.mat = np.array([t.material_index for t in mesh.loop_triangles]); p.mats = [m.name if m else '' for m in mesh.materials]
    if np.linalg.det(w[:3, :3]) < 0: F, L = F[:, ::-1], L[:, ::-1]
    uv = np.zeros((len(mesh.loops), 2))
    if mesh.uv_layers: u = np.empty(len(mesh.loops) * 2); mesh.uv_layers[0].data.foreach_get('uv', u); uv = u.reshape(-1, 2)
    p.UV = uv[L]; names = [g.name for g in o.vertex_groups]; W = [[(names[g.group], g.weight) for g in v.groups if g.weight > .01 and g.group < len(names)] for v in mesh.vertices]
    used = np.unique(F); at = np.full(n, -1); at[used] = np.arange(len(used)); p.V, p.F, p.W = V[used], at[F], [W[i] for i in used]
    p.up, p.rest = {}, {}
    if arm:
        s = np.array(arm.matrix_world)
        for b in arm.data.bones: p.up[b.name] = b.parent.name if b.parent else None; p.rest[b.name] = (s @ np.array(b.matrix_local))[:3, 3]
    kept[name] = p; return p

def moves(name):
    """How far each bone is turned from where it rests, at every moment, and where the hips and the whole figure are. Said without the bones' own axes, which every file has in another way."""
    _, arm = bring(name); f0, f1 = (int(round(x)) for x in arm.animation_data.action.frame_range); fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
    s = np.array(arm.matrix_world); rest = {b.name: turn(s @ np.array(b.matrix_local)) for b in arm.data.bones}; turns, hips, root = [], [], []
    for f in range(f0, f1 + 1):
        # Blender takes the first bone for the frame of the others: it moves the armature itself.
        bpy.context.scene.frame_set(f); s = np.array(arm.matrix_world); turns.append({b.name: turn(s @ np.array(b.matrix)) @ rest[b.name].T for b in arm.pose.bones}); hips.append((s @ np.array(arm.pose.bones['pelvis'].matrix))[:3, 3]); root.append(s[:3, 3])
    hips, root, long = np.array(hips), np.array(root), (f1 - f0) / fps
    if long > LONGEST + 1:
        # Somebody who only stands does not need half a minute of it: the first seconds, and the next one runs over into the beginning, so that the end meets the start.
        n, k = int(LONGEST * fps), int(fps); mix = lambda i: i / k
        for i in range(k): turns[i] = {b: turns[n + i][b] * (1 - mix(i)) + turns[i][b] * mix(i) for b in turns[i]}; hips[i] = hips[n + i] * (1 - mix(i)) + hips[i] * mix(i)
        turns, hips, root, long = turns[:n] + [turns[0]], np.vstack([hips[:n], hips[:1]]), root[:n + 1], n / fps
    return dict(turns=turns, hips=hips, root=root, long=long)

def figure(spec, clips):
    HEAD = ('teeth', 'edge')
    fine = 9 if bones else 1    # one man close to the eye may have all his points
    P = [part(spec['body'], 800 * fine), part(spec['top'], 1700 * fine), part(spec['bottom'], 950 * fine), part(spec['shoes'], 420 * fine), part(spec['face'], 1600 * fine, HEAD)] + [part(h, 420 * fine) for h in spec['hair']]
    kinds = ['skin', 'top', 'bottom', 'shoes', 'face'] + ['hair'] * len(spec['hair']); up, rest = P[0].up, P[0].rest; have = set.intersection(*[set(c['turns'][0]) for c in clips.values()]) & set(rest)
    def carrier(b, table):
        while b is not None and b not in have: b = table.get(b) if b in table else 'head'
        return b or 'pelvis'
    names = sorted(have); at = {b: i for i, b in enumerate(names)}; skin = SKIN[FACE_SKIN[spec['face'][:5]]]; V, F, UV, C, W, Cs = [], [], [], [], [], []; n = 0
    for p, k in zip(P, kinds):
        w = np.zeros((len(p.V), len(names)))
        for i, g in enumerate(p.W):
            if k in ('hair', 'face'):       # the finest play of a face is not seen on the pavement: it goes with the head, the throat with the neck
                neck = 0. if k == 'hair' else float(np.clip((rest['head'][2] + .01 - p.V[i][2]) / .07, 0, 1)); low = float(np.clip((rest['neck_01'][2] + .02 - p.V[i][2]) / .05, 0, 1)) * neck if k == 'face' else 0.
                w[i, at['head']] = 1 - neck; w[i, at['neck_01']] += neck - low; w[i, at[carrier('spine_05', up)]] += low; continue
            for b, x in g: w[i, at[carrier(b, p.up)]] += x
            if not w[i].any(): w[i, at['pelvis']] = 1
        w /= w.sum(1, keepdims=True)
        # The head of one model on the shoulders of another.
        v = p.V + (rest['head'] - p.rest['head'] if k == 'face' else 0.)
        c = np.ones((len(p.F), 3, 4)); c[:, :, 3] = 0; layered = any(('blazer' in m or 'Jacket' in m) for m in p.mats)
        for j, m in enumerate(p.mats):
            of = p.mat == j; paint, way = (1., 1., 1.), 0.
            if k == 'skin' or 'BodySynth' in m: paint = skin
            elif k == 'face': pass
            elif any(x in m for x in ('Belt', 'Suspenders', 'socks')): paint = BLACK
            elif k == 'top' and layered and not ('blazer' in m or 'Jacket' in m): paint = spec.get('under', WHITE)
            elif k in ('top', 'bottom') and spec.get('changes', True): way = .5 if k == 'top' else 1.
            else: paint = spec['colours'][k]
            c[of, :, :3] = paint; c[of, :, 3] = way
        if not p.mats: c[:, :, :3] = spec['colours'][k]
        uv = FACE.place(p.UV, p, spec) if k == 'face' else np.full(p.UV.shape, FACE.white)
        # 1 covers, 2 is skin, 0 neither: eyes and shoes.
        s = np.full(len(p.F), 1 if k in ('top', 'bottom', 'hair') else 2 if k == 'face' else 0)
        for j, m in enumerate(p.mats):
            if 'BodySynth' in m and k != 'skin': s[p.mat == j] = 2
            if 'Eye' in m: s[p.mat == j] = 0
        Cs.append(s); V.append(v); F.append(p.F + n); UV.append(uv); C.append(c); W.append(w); n += len(p.V)
    V, F, UV, C, W = np.vstack(V), np.vstack(F), np.concatenate(UV), np.concatenate(C), np.vstack(W); Cs = np.concatenate(Cs)
    def normals(V):
        t = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
        for j in range(3): np.add.at(N, F[:, j], t)
        return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    # Skin that lies under a shirt or under hair is not needed, and in some poses it would come through.
    cloth = Cs == 1; tree = BVHTree.FromPolygons(V.tolist(), F[cloth].tolist()); c3 = V[F].mean(1); out3 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); out3 /= np.maximum(np.linalg.norm(out3, axis=1, keepdims=True), 1e-12); show = np.ones(len(F), bool)
    for i in np.where(Cs == 2)[0]:
        o, d = Vector(c3[i]), Vector(out3[i]); show[i] = tree.ray_cast(o, d, .05)[0] is None and tree.ray_cast(o, -d, .012)[0] is None
    # One row of hidden triangles stays under the edge of the cloth, a little pressed in, or a gap would be seen there.
    seen = np.zeros(len(V), bool); seen[F[(Cs == 2) & show]] = True; edge = (Cs == 2) & ~show & seen[F].any(1); press = np.unique(F[edge]); press = press[~seen[press]]
    V[press] -= normals(V)[press] * .009; show |= edge; F, UV, C = F[show], UV[show], C[show]
    # Shade in the folds and under the arms: how much sky each point sees.
    N = normals(V); tree = BVHTree.FromPolygons(V.tolist(), F.tolist()); g = np.arange(32); z = np.sqrt((g + .5) / 32); ph = g * 2.39996; rays = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); sky = np.empty(len(V))
    for i in range(len(V)):
        q = np.where((rays @ N[i])[:, None] < 0, rays - 2 * (rays @ N[i])[:, None] * N[i], rays); o = Vector(V[i] + N[i] * .004); sky[i] = np.mean([tree.ray_cast(o, Vector(d), .35)[0] is None for d in q])
    C[:, :, :3] *= (.35 + .65 * np.minimum(sky / .85, 1.))[F][:, :, None]
    used = np.unique(F); at_ = np.full(len(V), -1); at_[used] = np.arange(len(used)); V, F, W = V[used], at_[F], W[used]
    if bones: return V, F, UV, C, W, names
    # The moments of all clips. A figure looks to -y as it comes, here to +x.
    rows, nrows, table, hands = [], [], [], {}; face = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]]); order = [b for b in rest if b == 'pelvis' or (b in have and b not in ('root',))]
    for c, rate in CLIPS.items():
        clip = clips[spec['clips'][c]]; count = len(clip['turns']) - 1; n = max(int(round(clip['long'] * rate)), 2); first = len(rows); went = clip['root'][-1] - clip['root'][0]; mine = []; held = {'l': [], 'r': []}
        for k in range(n + 1):
            x = (k % n) * count / n; i = int(x); j = min(i + 1, count); t = x - i; place = {}; R = {}
            for b in names:
                m = clip['turns'][i][b] * (1 - t) + clip['turns'][j][b] * t; u, _, vt = np.linalg.svd(m); R[b] = u @ vt
            hips = clip['hips'][i] * (1 - t) + clip['hips'][j] * t - clip['root'][0] - went * (x / count)
            def where(b):
                if b in place: return place[b]
                if b == 'pelvis' or up.get(b) is None: place[b] = hips if b == 'pelvis' else np.zeros(3); return place[b]
                u = up[b]; place[b] = where(u) + (R[u] if u in R else R[carrier(u, up)]) @ (rest[b] - rest[u]); return place[b]
            M = np.stack([R[b] for b in names]); T = np.stack([where(b) - R[b] @ rest[b] for b in names])
            mine.append((np.einsum('ij,jkl,il->ik', W, M, V) + W @ T) @ face.T)
            if c in HOLDS:
                # Between the thumb and the fingers; which way the fingers and the back of the hand look, for a telephone.
                for side in 'lr':
                    grip = {b: face @ where(f'{b}_{side}') for b in ('hand', 'thumb_03', 'index_02', 'middle_01', 'middle_02', 'pinky_01', 'index_01')}
                    long = grip['middle_01'] - grip['hand']; across = grip['index_01'] - grip['pinky_01']; held[side].append(np.concatenate([(grip['thumb_03'] + grip['middle_02']) / 2, long / np.linalg.norm(long), across / np.linalg.norm(across)]))
        # His soles are on the ground, whoever the clip was made for.
        low = np.percentile([v[:, 2].min() for v in mine], 30)
        for v in mine: v[:, 2] -= low; rows.append(v); nrows.append(normals(v))
        if c in HOLDS:
            side = 'l' if HOLDS[c] == 'Bag' else max('lr', key=lambda s: np.mean([h[2] for h in held[s]])); up_ = np.array([0, 0, low] + [0] * 6)
            hands[c] = [[round(float(x), 3) for x in h - up_] for h in held[side][:n]]
        table.append([first, n, round(n / clip['long'], 4), round(float(np.linalg.norm(went)) * 100 / clip['long'], 1)])
    return V @ face.T, F, UV, C, np.array(rows), np.array(nrows), table, hands

def with_bones(spec, V, F, UV, C, W, names):
    """The player as one shape that hangs on the bones of his body, as they come from Epic: it looks to -y, as Unreal's own figures do."""
    shapes, arm = bring(spec['body'])
    for o in list(bpy.data.objects):
        if o is not arm: bpy.data.objects.remove(o)
    m = bpy.data.meshes.new('Player'); m.from_pydata(V.tolist(), [], F.tolist()); m.materials.append(bpy.data.materials.new('Player')); m.uv_layers.new(name='UVMap').data.foreach_set('uv', UV.astype(np.float32).ravel())
    col = m.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); D = C.copy(); D[..., :3] = np.sqrt(D[..., :3]); D[..., 3] = 1; col.data.foreach_set('color', D.reshape(-1, 4).astype(np.float32).ravel()); m.color_attributes.active_color = col
    m.shade_smooth(); o = bpy.data.objects.new('Player', m); bpy.context.collection.objects.link(o); missing = [b for b in names if b not in arm.data.bones]; assert not missing, missing
    for k, b in enumerate(names):
        i = np.where(W[:, k] > .004)[0]
        if len(i): g = o.vertex_groups.new(name=b); [g.add([int(j)], float(W[j, k]), 'REPLACE') for j in i]
    x = o.modifiers.new('bones', 'ARMATURE'); x.object = arm; o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'Player.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_skins=True, export_materials='EXPORT', export_yup=True)
    print('PLAYER OK', spec['name'], len(V), 'points', len(F), 'triangles', len(arm.data.bones), 'bones,', len(o.vertex_groups), 'carry him,', (V.max(0) - V.min(0)).round(2), 'm')

def write_moves(name, rows, normals):
    R, n = rows.shape[:2]; assert n <= 4096 and 2 * R <= 8192, (name, n, R); px = np.ones((2 * R, n, 4), np.float32); px[:R, :, :3] = rows * (100, -100, 100); px[R:, :, :3] = normals * (1, -1, 1)
    im = bpy.data.images.new(name, n, 2 * R, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(px[::-1].ravel()); im.file_format = 'OPEN_EXR'; im.filepath_raw = os.path.join(out, f'Moves_{name}.exr'); im.save(); bpy.data.images.remove(im)

def held():
    """What they hold, all our own: a telephone and a paper cup, both round the middle of the hand and upright, and a shopping bag that hangs from it. Alpha 0: a colour by the number of the copy."""
    def thing(name, parts):
        V, F, C = [], [], []
        for v, f, c in parts: n = len(V); V += v; F += [[i + n for i in x] for x in f]; C += [c] * len(f)
        m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); m.materials.append(bpy.data.materials.get('Held') or bpy.data.materials.new('Held')); m.validate()
        col = m.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
        for p in m.polygons:
            for k in p.loop_indices: col.data[k].color = (*np.sqrt(C[p.index][:3]), C[p.index][3])   # as with the people: the paint squares it
        m.color_attributes.active_color = col; o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
    def box(x, y, z, a, b, c, colour):
        v = [(x + i * a / 2, y + j * b / 2, z + k * c / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], colour
    def ring(z0, r0, z1, r1, colour, lid=False, n=14):
        v = [(r * np.cos(t), r * np.sin(t), z) for z, r in ((z0, r0), (z1, r1)) for t in np.arange(n) * 2 * np.pi / n]
        return v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + ([tuple(range(n, 2 * n))] if lid else []), colour
    dark, glass, white, card, brown, own = (.012, .012, .014, 1), (.05, .07, .1, 1), (.72, .71, .68, 1), (.32, .19, .1, 1), (.05, .025, .015, 1), (1, 1, 1, 0)
    thing('Phone', [box(0, 0, .015, .008, .074, .152, dark), box(.0042, 0, .015, .001, .068, .143, glass)])
    thing('Cup', [ring(-.045, .029, -.02, .032, white), ring(-.02, .0335, .028, .0385, card), ring(.028, .0372, .058, .041, white), ring(.056, .0435, .066, .042, brown, True)])
    top, low, a, b = -.17, -.5, .145, .055; v = [(x, y, z) for z, k in ((low, 1.), (top, .93)) for x, y in ((-a * k, -b), (a * k, -b), (a * k, b), (-a * k, b))]
    bag = (v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], own)
    def string(x, y):
        a, b = np.array((x * .06, y * .03, top)), np.array((x * .012, 0., 0.)); w = np.array((.0035, 0, 0)); v = np.array((0, .0035, 0))
        return [tuple(q) for q in (a - w, a + w, b + w, b - w, a - v, a + v, b + v, b - v)], [(0, 1, 2, 3), (4, 5, 6, 7)], own
    strings = [string(x, y) for x in (-1, 1) for y in (-1, 1)]
    thing('Bag', [bag] + strings)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'Held.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_materials='EXPORT', export_yup=True)

def main():
    wanted = [f for f in FIGURES if (f.get('player') if bones else not only or f['name'] in only)]; clips = {}
    for c in sorted({x for f in wanted for x in f['clips'].values()}): clips[c] = moves(c); print('CLIP', c, len(clips[c]['turns']), 'moments', round(clips[c]['long'], 2), 's, goes', np.round(clips[c]['root'][-1] - clips[c]['root'][0], 2), flush=True)
    if bones: return with_bones(wanted[0], *figure(wanted[0], clips))
    made = [(f, figure(f, clips)) for f in wanted]
    FACE.sheet(src, out)
    bpy.ops.wm.read_factory_settings(use_empty=True); info = []
    paint = bpy.data.materials.new('People'); paint.use_nodes = True
    for f, (V, F, UV, C, rows, normals, table, hands) in made:
        m = bpy.data.meshes.new(f['name']); m.from_pydata(V.tolist(), [], F.tolist()); m.materials.append(paint); n = len(V)
        for name, u in (('UVMap', UV.reshape(-1, 2)), ('Column', np.stack([(F.ravel() + .5) / n, np.full(F.size, .5)], 1))): m.uv_layers.new(name=name).data.foreach_set('uv', u.astype(np.float32).ravel())
        # Eight bits are few for dark cloth: the root is written, and the paint in Unreal squares it.
        col = m.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); D = C.copy(); D[..., :3] = np.sqrt(D[..., :3]); col.data.foreach_set('color', D.reshape(-1, 4).astype(np.float32).ravel()); m.color_attributes.active_color = col
        m.shade_smooth(); o = bpy.data.objects.new(f['name'], m); bpy.context.collection.objects.link(o); write_moves(f['name'], rows, normals); np.savez_compressed(os.path.join(out, f['name'] + '.npz'), F=F, UV=UV, C=C, rows=rows[::4].astype(np.float32), table=table)
        info.append(dict(name=f['name'], player=bool(f.get('player')), points=n, triangles=len(F), clips=table, hands=hands)); print('FIGURE', f['name'], n, 'points', len(F), 'triangles', rows.shape[0], 'moments, high', rows[:, :, 2].max().round(2), table, flush=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'People.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_materials='EXPORT', export_yup=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); held()
    json.dump(dict(people=info), open(os.path.join(out, 'people.json'), 'w'), separators=(',', ':')); print('PEOPLE OK', len(info), 'figures', round(time.time() - start), 's')
main()
