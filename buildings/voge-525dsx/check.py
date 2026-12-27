"""Proof of the finished motorcycle: sizes, moving parts, surfaces, budgets. Ends with 0 when all is well.
blender -b --factory-startup --python-exit-code 1 -P check.py -- Voge525DSX.glb [hit=Voge525DSXHit.glb] [far=Voge525DSXFar.glb]"""
import bpy, json, math, struct, sys, time
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parent; T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; o = dict(x.split('=', 1) for x in a if '=' in x)
path = next((Path(x) for x in a if '=' not in x), root / 'Voge525DSX.glb').resolve(); hit = Path(o.get('hit', path.with_name(path.stem + 'Hit.glb'))); far = Path(o.get('far', path.with_name(path.stem + 'Far.glb')))
J = json.loads((root / 'parts.json').read_text()); P = J['parts']; errors = []


def need(ok, *what):
    if not ok: errors.append(' '.join(str(w) for w in what)); print('  WRONG', *what)


def gltf(p):
    b = p.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), len(b), b[28 + n:]


def load(p):
    """Every object: corner points in the world, triangles, material name of each triangle."""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(p)); bpy.context.view_layer.update(); R = {}
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH': continue
        m = ob.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(ob.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; f = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', f); k = np.empty(len(m.loop_triangles), int); m.loop_triangles.foreach_get('material_index', k)
        R[ob.name] = (v, f.reshape(-1, 3), np.array([s.material.name for s in ob.material_slots])[k])
    return R


def weld(v, f):
    """Same place, same point; triangles without area go."""
    q, i = np.unique(np.round(v * 2e5).astype(np.int64), axis=0, return_inverse=True); i = i.ravel(); w = np.zeros((len(q), 3)); w[i] = v; g = i[f]; ok = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2]); return w, g, ok


def islands(n, f):
    p = np.arange(n)
    while True:
        m = p[f].min(1); q = p.copy(); np.minimum.at(q, f.ravel(), np.repeat(m, 3)); q = q[q]
        if (q == p).all(): return p
        p = q


# --- files and budgets ----------------------------------------------------------------------------------------------
doc, size, blob = gltf(path); G = load(path); tri = {k: len(v[1]) for k, v in G.items()}; total = sum(tri.values()); print('file %.1f MB, %d triangles, %d parts' % (size / 1e6, total, len(G)))
need(size <= 60e6, 'file over 60 MB'); need(total <= 600000, 'over 600,000 triangles', total); need(set(G) == set(P), 'names differ from parts.json', set(G) ^ set(P))
for n in doc.get('images', []):
    b = doc['bufferViews'][n['bufferView']]; s = blob[b.get('byteOffset', 0):][:32]; w, h = struct.unpack_from('>II', s, 16) if s[:4] == b'\x89PNG' else (0, 0); need(0 < w <= 4096 and 0 < h <= 4096, 'picture', n.get('name'), w, h)
mats = {m['name'] for m in doc['materials']}; L = J['lamps']; lamps = {x for v in L.values() for x in (v if isinstance(v, list) else [v])}; need(lamps <= mats, 'lamp materials missing', lamps - mats)
for l in lamps: need(any((v[2] == l).any() for v in G.values()), 'nothing is made of', l)
idx = {n.get('name'): i for i, n in enumerate(doc['nodes'])}
for n, d in P.items():
    if d['parent']: need(idx[n] in doc['nodes'][idx[d['parent']]].get('children', []), n, 'does not hang on', d['parent'])

# --- sizes against the maker's numbers ------------------------------------------------------------------------------
A = np.vstack([v[np.unique(f)] for v, f, _ in G.values()]); of = lambda name, *m: np.vstack([G[name][0][G[name][1][np.isin(G[name][2], m)]].reshape(-1, 3)]); body = G['Body']; tyre = [of(n, 'Tyre') for n in ('FrontWheel', 'RearWheel')]
no_plate = np.vstack([v[f[k != 'NumberPlate']].reshape(-1, 3) for v, f, k in G.values()])
ends = np.abs(of('Bars', 'Zinc')[:, 0]).max();                 # the screws in the ends of the bar
seat = of('Body', 'Seat'); mid = seat[(abs(seat[:, 0]) < .02) & (seat[:, 1] > .1) & (seat[:, 1] < .5)]; top = np.array([mid[(mid[:, 1] >= y) & (mid[:, 1] < y + .03)][:, 2].max() for y in np.arange(.15, .45, .03) if ((mid[:, 1] >= y) & (mid[:, 1] < y + .03)).any()]).min()
w = [(p.min(0) + p.max(0)) / 2 for p in tyre]; under = body[0][(abs(body[0][:, 1]) < .30)][:, 2].min()
for name, got, want, tol in (('wheelbase', w[1][1] - w[0][1], 1.450, .01), ('length', np.ptp(no_plate[:, 1]), 2.215, .01), ('width over the bar ends', 2 * ends, .840, .01), ('height', A[:, 2].max(), 1.365, .01), ('seat height', top, .815, .01), ('front wheel over the tyre', np.ptp(tyre[0][:, 2]), .6586, .015), ('rear wheel over the tyre', np.ptp(tyre[1][:, 2]), .6418, .015)):
    print('  %-28s %.3f m, maker %.3f, %+.1f %%' % (name, got, want, (got / want - 1) * 100)); need(abs(got / want - 1) <= tol, name, round(got, 3), want)
print('  ground clearance %.3f m (maker 0.200, measured under the middle)' % under); need(abs(A[:, 2].min()) < .004, 'does not stand on the ground', A[:, 2].min()); need(np.ptp([w[0][0], w[1][0], 0]) < .002, 'wheels not in line')
print('  over the mirrors %.3f, over the hand guards %.3f m' % (np.ptp(A[:, 0]), np.ptp(of('Bars', 'Plastic')[of('Bars', 'Plastic')[:, 2] < 1.23][:, 0])))

# --- surfaces -------------------------------------------------------------------------------------------------------
GLASS = {'ScreenGlass', 'LampGlass', 'TailGlass'}; W = {n: weld(v, f) for n, (v, f, k) in G.items()}; hole = {}; back = {}
for n, (v, f, ok) in W.items():
    f = f[ok]; k = G[n][2][ok]; e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); d = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = e[:, 0] * len(v) + e[:, 1]; _, i, c = np.unique(key, return_inverse=True, return_counts=True); one = c[i.ravel()] == 1
    for m in np.unique(np.tile(k, 3)[one]): hole[(n, str(m))] = int((np.tile(k, 3)[one] == m).sum())
S = [(v, f, k) for n, (v, f, k) in G.items() if n != 'ChainRun']; off = np.cumsum([0] + [len(s[0]) for s in S]); V = np.vstack([s[0] for s in S]); F = np.vstack([s[1] + x for s, x in zip(S, off)]); K = np.concatenate([s[2] for s in S]); solid = ~np.isin(K, list(GLASS)); FS = F[solid]; KS = K[solid]
tree = BVHTree.FromPolygons(V.tolist(), FS.tolist()); N = np.cross(V[FS[:, 1]] - V[FS[:, 0]], V[FS[:, 2]] - V[FS[:, 0]]); r = np.random.default_rng(1); shots = int(o.get('shots', 120000)); seen = 0; bad = {}; spots = []
for i in range(shots):
    t = r.normal(size=3); t /= np.linalg.norm(t); t[2] = abs(t[2]) * (1 if r.random() < .75 else -.6); c = np.array([r.uniform(-.35, .35), r.uniform(-1.05, 1.1), r.uniform(.05, 1.3)]); p, _, j, _ = tree.ray_cast(Vector(c + t * 3), Vector(-t))
    if j is None: continue
    seen += 1
    if N[j] @ t < -1e-12: bad[str(KS[j])] = bad.get(str(KS[j]), 0) + 1; spots.append((str(KS[j]), *(round(float(x), 2) for x in p), 'from', *(round(float(x), 1) for x in t)))
share = sum(bad.values()) / max(seen, 1); print('  looked from all sides %d times: %d times at a back (%.3f %%)' % (seen, sum(bad.values()), share * 100), dict(sorted(bad.items(), key=lambda x: -x[1])[:8]))
if 'show' in o: print('  open edges', sorted(hole.items(), key=lambda x: -x[1])[:24]); [print('  back', *x) for x in sorted(spots)]
need(share <= .0005, 'faces the wrong way round or holes', bad, spots[:6])

# --- nothing hangs in the air ---------------------------------------------------------------------------------------
for n, (v, f, ok) in W.items():
    if n in ('Chain', 'ChainRun'): continue
    f = f[ok]; k = G[n][2][ok]; g = islands(len(v), f); fi = g[f[:, 0]]; t = BVHTree.FromPolygons(v.tolist(), f.tolist(), epsilon=.0006); pairs = np.array([(fi[x], fi[y]) for x, y in t.overlap(t) if fi[x] != fi[y]] or [(0, 0)]); own, c = np.unique(fi, return_counts=True); up = {int(x): int(x) for x in own}; up.setdefault(0, 0)
    def find(x):
        while up[x] != x: up[x] = up[up[x]]; x = up[x]
        return x
    for x, y in np.unique(np.sort(pairs, 1), axis=0): up[find(int(x))] = find(int(y))
    ids = {}
    for x, m in zip(own, c): ids.setdefault(find(int(x)), []).append((int(x), int(m)))
    main = max(ids, key=lambda x: sum(m for _, m in ids[x])); loose = [x for x in ids if x != main]
    # small gaps inside a part: look for a neighbour within 2.5 mm
    for x in list(loose):
        w_ = np.isin(fi, [i for i, _ in ids[x]]); pts = v[np.unique(f[w_])]
        if any(any(not w_[j] for _, _, j, _ in t.find_nearest_range(Vector(p), .0025)) for p in pts[:: max(1, len(pts) // 300)]): loose.remove(x)
    if 'show' in o:
        for x in loose:
            w_ = np.isin(fi, [i for i, _ in ids[x]]); q = v[np.unique(f[w_])]; t2 = BVHTree.FromPolygons(v.tolist(), f[~w_].tolist()); print('  LOOSE', n, str(k[w_][0]), 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % tuple(np.stack([q.min(0), q.max(0)], 1).ravel()), 'gap %.1f mm' % (min(t2.find_nearest(Vector(p))[3] for p in q[:: max(1, len(q) // 200)]) * 1e3))
    need(not loose, n, len(loose), 'loose pieces:', [(str(k[fi == ids[x][0][0]][0]), np.round(v[f[fi == ids[x][0][0]]].reshape(-1, 3).mean(0), 3).tolist()) for x in loose[:9]])

# --- movement -------------------------------------------------------------------------------------------------------
kids = {n: [m for m in P if P[m]['parent'] == n] for n in P}
def group(n): return [n] + [y for m in kids[n] for y in group(m)]
def pose(**q):
    """World matrix of every part for turns in degrees and slides in metres."""
    R = {}
    def go(n, M):
        d = P[n]
        if n in q:
            x = Vector(d['axis']); M = M @ (Matrix.Translation(x * q[n]) if 'slide' in d else Matrix.Translation(d['pivot']) @ Matrix.Rotation(math.radians(q[n]), 4, x) @ Matrix.Translation(-Vector(d['pivot'])))
        R[n] = M
        for m in kids[n]: go(m, M)
    go('Body', Matrix.Identity(4)); return R
SKIP = {'ChainRun', 'ShockBody', 'ShockSpring', 'ShockRod'}; eye = Matrix.Identity(4); cache = {}
def bvh(n, M):
    key = (n, tuple(round(x, 6) for r_ in M for x in r_))
    if key not in cache: v, f, _ = G[n]; M_ = np.array(M); cache[key] = BVHTree.FromPolygons((v @ M_[:3, :3].T + M_[:3, 3]).tolist(), f.tolist())
    return cache[key]
rest = {}; LAND = {}
def touch(x, y, R):
    return bvh(x, R[x]).overlap(bvh(y, R[y]))
def clash(name, moving, R, free=()):
    """Triangles of moving and standing parts that cut now and did not cut at rest."""
    mov = [m for g_ in moving for m in group(g_) if m not in SKIP]; sta = [m for m in P if m not in mov and m not in SKIP]
    for x in mov:
        for y in sta:
            if frozenset((x, y)) in free: continue
            if (x, y) not in rest: h = touch(x, y, pose()); rest[(x, y)] = ({i for i, _ in h}, {j for _, j in h})
            h = [(i, j) for i, j in touch(x, y, R) if i not in rest[(x, y)][0] and j not in rest[(x, y)][1]]
            if h:                                                                             # within 3 cm of the bolt it turns on lies the joint itself
                top = next(g_ for g_ in moving if x in group(g_)); c_, d_ = np.array(P[top]['pivot'], float), np.array(P[top]['axis'], float); q = np.array([G[x][0][G[x][1][i]].mean(0) for i, _ in h]) - c_; h = [p_ for p_, z in zip(h, np.linalg.norm(q - (q @ d_)[:, None] * d_, axis=1)) if 'slide' in P[top] or z > .030]
            if h and 'show' in o:
                v, f, ok = W[y]; g = LAND.setdefault(y, islands(len(v), f[ok]))[f[:, 0]]; js = np.array([j for _, j in h])
                for q in np.unique(g[js])[:12]: z = v[f[g == q]].reshape(-1, 3); print('   HIT', name, y, str(G[y][2][js[g[js] == q][0]]), int((g[js] == q).sum()), 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % tuple(np.stack([z.min(0), z.max(0)], 1).ravel()), 'by', sorted({str(G[x][2][i]) for i, j in h if g[j] == q}))
            if h: M_ = np.array(R[x]); c = np.array([(G[x][0][G[x][1][i]].mean(0)) @ M_[:3, :3].T + M_[:3, 3] for i, _ in h]); print('  %s: %s cuts %s %d times' % (name, x, y, len(h)), sorted({(str(G[x][2][i]), str(G[y][2][j])) for i, j in h})[:5], np.round(c.mean(0), 3).tolist(), np.round(c.std(0), 3).tolist()); errors.append(f'{name}: {x} cuts {y}')
pair = lambda *n: frozenset(n); lo, hi = P['Bars']['turn']; out_, in_ = P['ForkLower']['slide']; dn, upw = P['Swingarm']['turn']; tubes = {pair('ForkLower', 'Bars')}; chain = {pair('Chain', 'Body'), pair('Chain', 'RearWheel')}
for t in (lo, lo / 2, hi / 2, hi): clash('bars %+d' % t, ['Bars'], pose(Bars=t))
for s in (out_, in_): clash('fork %+.3f' % s, ['ForkLower'], pose(ForkLower=s))
for t in P['Bars']['turnForkIn']: clash('bars %+d, fork in' % t, ['Bars'], pose(Bars=t, ForkLower=in_))
for t in (dn, upw): clash('swingarm %+.1f' % t, ['Swingarm'], pose(Swingarm=t), chain)
for t in (3, 8, 17, 41): clash('front wheel %d' % t, ['FrontWheel'], pose(FrontWheel=t)); clash('rear wheel %d' % t, ['RearWheel'], pose(RearWheel=t), chain)
for n in ('Throttle', 'FrontLever', 'ClutchLever', 'BrakePedal', 'GearPedal', 'SideStand'):
    for t in P[n]['turn']:
        if t: clash('%s %+d' % (n, t), [n], pose(**{n: t}))
M_ = np.array(pose(SideStand=P['SideStand']['turn'][1])['SideStand']); v = G['SideStand'][0] @ M_[:3, :3].T + M_[:3, 3]; foot = v[v[:, 2].argmin()]; lean = math.degrees(math.atan2(foot[2], foot[0])); print('  side stand down: foot at %.3f left, %.3f high: the bike leans %.1f degrees' % (foot[0], foot[2], lean)); need(6 < lean < 14, 'side stand', lean)

# --- the other two files --------------------------------------------------------------------------------------------
if far.exists():
    D = load(far); n = sum(len(x[1]) for x in D.values()); B = np.vstack([x[0] for x in D.values()]); print('far %d triangles, %.1f MB' % (n, far.stat().st_size / 1e6)); need(n < 40000, 'far version too heavy', n); need(set(D) == set(P) - {'Chain'}, 'far version names', set(D) ^ set(P)); need(np.abs(np.r_[B.min(0) - A.min(0), B.max(0) - A.max(0)]).max() < .02, 'far version has another size')
else: need(False, 'no', far.name)
if hit.exists():
    D = load(hit); n = 0
    for name, (v, f, _) in D.items():
        v, f, ok = weld(v, f); f = f[ok]; n += len(f); e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); c = np.unique(e, axis=0, return_counts=True)[1]; need((c == 2).all(), 'hull piece open', name); q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); q /= np.linalg.norm(q, axis=1, keepdims=True); need((q @ v[np.unique(f)].T - (q * v[f[:, 0]]).sum(1)[:, None]).max() < 1e-4, 'hull piece not convex or inside out', name)
    B = np.vstack([x[0] for x in D.values()]); print('hull %d pieces, %d triangles' % (len(D), n)); need(len(D) <= 12 and abs(B[:, 2].min()) < .01, 'hull')
else: need(False, 'no', hit.name)
print('%d s' % (time.time() - T0)); print('OK' if not errors else 'NOT OK: %d' % len(errors)); sys.exit(1 if errors else 0)
