"""Is the finished file good enough for the game? Each building has a small check.py with its own numbers, which calls main().
nice blender -b --factory-startup --python-exit-code 1 -P <building>/check.py -- <Name>.glb [hit=<Name>Hit.glb] [list=30]     stops with 1 if anything is wrong

Limits    triangles, materials, picture size, file size, no Draco or meshopt.
Footprint the outer lines, within 5 cm of the numbers the building gives.
Edges     an edge of a stone face with nothing next to it, where a look past it from the street, the square or a hill ends on the back of a stone.
Holes     looks at the house from all sides; a look that ends on the back of a stone went through a hole.
Twins     two faces in the same plane on top of each other flicker in the game."""
import sys, os, json, struct, time
import numpy as np
from math import cos, sin, tau

MAX_TRIANGLES, MAX_MATERIALS, MAX_PIXELS, MAX_BYTES, MAX_HIT = 1_500_000, 10, 2048, 60_000_000, 3000
# Set by main() from the building's own check.py:
LOW = .02          # edges and doubled faces under this height are not looked at
FOOT, FOOT_WAS, SOLID, SEEN_FROM, BOX = {}, {}, (), [], None      # heights, outer lines (low x, high x, low y, high y), stone materials, eyes, what they look at


def ring(r, z, n=24, shift=0., x=0., y=0.):
    """Eyes in a circle round a building."""
    return [(x + r*cos(a), y + r*sin(a), z) for a in np.linspace(shift, tau + shift, n, endpoint=False)]


def read(path):
    """Positions (x, y to the back, z up), triangles, material of each triangle, and the description of the file."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    P, F, M, k = [], [], [], 0; names = [m['name'] for m in doc.get('materials', [])]
    for m in doc['meshes']:
        for p in m['primitives']:
            v = get(p['attributes']['POSITION']); f = get(p['indices']).reshape(-1, 3).astype(np.int64)
            P.append(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(float)); F.append(f + k); M.append(np.full(len(f), p.get('material', 0))); k += len(v)
    pictures = []
    for im in doc.get('images', []):
        v = doc['bufferViews'][im['bufferView']]; pictures.append((im.get('name', '?'), *measure(blob[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])))
    return np.concatenate(P), np.concatenate(F), np.concatenate(M), names, doc, pictures, len(b)


def tint(path, material):
    """Corners of one material (x, y, z) and how bright the colour on each is, 0 to 1. Shade that is baked into corners which lie under something else darkens a whole face: only a number or a look shows it."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]; out = []
    def get(i, w, kind): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; return np.frombuffer(blob, kind, a['count']*w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    for m in doc['meshes']:
        for p in m['primitives']:
            if doc['materials'][p['material']]['name'] == material: v = get(p['attributes']['POSITION'], 3, '<f4'); out.append(np.column_stack([v[:, 0], -v[:, 2], v[:, 1], get(p['attributes']['COLOR_0'], 4, 'u1')[:, :3].mean(1)/255]))
    q = np.concatenate(out); return q[:, :3], q[:, 3]


def measure(b):
    if b[:4] == b'\x89PNG': return struct.unpack('>II', b[16:24])
    i = 2
    while i < len(b):
        kind, size = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC): h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h
        i += 2 + size
    return 0, 0


def foot(P):
    out = {}
    for k, (a, b) in FOOT.items():
        q = P[(P[:, 2] >= a) & (P[:, 2] <= b)]; out[k] = [round(float(x), 3) for x in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())] if len(q) else [0]*4
    return out


def edges_open(P, F, solid, tree, normals):
    """Middles of edges with nothing next to them, past which one sees the back of a stone."""
    from mathutils import Vector
    key = np.round(P*2000).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel()
    T = np.nonzero(solid)[0]; f = F[T]; E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); third = np.concatenate([f[:, 2], f[:, 0], f[:, 1]]); own = np.tile(T, 3)
    W = np.sort(w[E], 1); code = W[:, 0]*(w.max() + 1) + W[:, 1]; _, inv, n = np.unique(code, return_inverse=True, return_counts=True); alone = (n[inv.ravel()] == 1) & (W[:, 0] != W[:, 1])
    E, third, own = E[alone], third[alone], own[alone]; a, b, c = P[E[:, 0]], P[E[:, 1]], P[third]; t = b - a; L = np.linalg.norm(t, axis=1); keep = (L > .04) & (np.maximum(a[:, 2], b[:, 2]) > LOW)      # below the paving nobody looks
    a, t, c, own, L = a[keep], t[keep]/L[keep][:, None], c[keep], own[keep], L[keep]; away = a - c; away -= (away*t).sum(1)[:, None]*t; away /= np.maximum(np.linalg.norm(away, axis=1), 1e-9)[:, None]
    mid = a + t*L[:, None]*.5; past = mid + away*.012 + normals[own]*.002; starts = [Vector(v) for v in SEEN_FROM]; cast = tree.ray_cast; bad, seen = [], []
    corner = w[F]
    for i, (p, o) in enumerate(zip(past.tolist(), own.tolist())):
        near = [j for _, _, j, _ in tree.find_nearest_range(p, .0155) if j != o]
        if any(len(set(corner[j]) & set(corner[o])) < 2 for j in near): continue          # something closes it; the other half of the same stone does not count
        p = Vector(p)
        for v in starts:
            d = p - v; l = d.length; d /= l; q, m, j, far = cast(v, d)
            if j is not None and far > l - .004 and solid[j] and m.dot(d) > .02: bad.append(i); seen.append((j, *q)); break
    edges_open.seen = seen                       # what was hit, for looking closer
    return mid[bad], L[bad], own[bad], len(past)


def visible(p, tree):
    from mathutils import Vector
    for v in SEEN_FROM:
        d = Vector(v) - p; l = d.length
        if tree.ray_cast(p, d/l, l)[0] is None: return True
    return False


def holes(P, tree, normals, solid, n=2600):
    """From each spot, looks spread over the house. Returns the places where the back of a stone was hit, and how many looks met the house.
    A look that slips into an open joint (6 mm wide) at a corner is no hole: a stone that faces the viewer lies within 15 mm, as with the edges."""
    from mathutils import Vector
    r = np.random.default_rng(3); lo, hi = np.array(BOX[0]), np.array(BOX[1]); bad, who = [], []; met = 0
    for v in SEEN_FROM:
        o = Vector(v)
        for t in lo + r.random((n, 3))*(hi - lo):
            d = (Vector(t) - o).normalized(); q, _, i, _ = tree.ray_cast(o, d)
            if i is None: continue
            met += 1
            if solid[i] and normals[i]@np.array(d) > .02 and not any(normals[j]@np.array(d) < -.02 for _, _, j, _ in tree.find_nearest_range(q, .0155)): bad.append(tuple(q)); who.append(i)
    return np.array(bad).reshape(-1, 3), np.array(who, int), met


def twins(P, F, tree, normals, size, solid, n=120000):
    """Share of the visible stone that has a second face in the same plane on top of it."""
    from mathutils import Vector
    r = np.random.default_rng(5); T = np.nonzero(solid & (size > 1e-4))[0]; pick = r.choice(T, n, p=size[T]/size[T].sum()); a = r.random((n, 2)); a = np.where(a.sum(1)[:, None] > 1, 1 - a, a)
    p = P[F[pick, 0]] + a[:, :1]*(P[F[pick, 1]] - P[F[pick, 0]]) + a[:, 1:]*(P[F[pick, 2]] - P[F[pick, 0]]); bad, who = [], []
    for i, q in zip(pick, p):
        if q[2] < LOW: continue
        for _, _, j, _ in tree.find_nearest_range(Vector(q), .0008):
            if j != i and normals[j]@normals[i] > .999 and inside(q, P[F[j]]) and visible(Vector(q + normals[i]*.01), tree): bad.append(q); who.append((i, j)); break
    return np.array(bad).reshape(-1, 3), np.array(who, int).reshape(-1, 2), n


def inside(q, t, edge=.003):
    a, b, c = t; n = np.cross(b - a, c - a); l = np.linalg.norm(n)
    if l < 1e-9: return False
    n /= l; return all(np.dot(np.cross(y - x, q - x), n)/max(np.linalg.norm(y - x), 1e-9) > edge for x, y in ((a, b), (b, c), (c, a)))


def places(P, n, step=4.):
    """Groups spots that lie together, the largest first."""
    if not len(P): return []
    k, c = np.unique(np.floor(P/step).astype(int), axis=0, return_counts=True); o = np.argsort(-c)[:n]; return [f"{c[i]:5d} near x {k[i][0]*step + step/2:.0f}, y {k[i][1]*step + step/2:.0f}, z {k[i][2]*step + step/2:.0f}" for i in o]


def main(foot_was, heights, seen_from, box, solid=('HeroStone', 'HeroStep', 'HeroRoof'), more=None, hull_slack=.05, ground=None):
    """foot_was: name -> outer lines; heights: name -> (low z, high z); box: the two corners of the space the eyes look into.
    more(say, P, F, M, names, N): checks that only this building needs.
    ground: (corners, triangles) of the land round a building that has courts below zero. The land hides what lies under it, and edges and doubled faces are looked at down there too."""
    global FOOT, FOOT_WAS, SOLID, SEEN_FROM, BOX, LOW
    from mathutils.bvhtree import BVHTree
    FOOT, FOOT_WAS, SOLID, SEEN_FROM, BOX = heights, foot_was, solid, seen_from, box
    a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); glb = [x for x in a if '=' not in x][0]; n = int(opt.get('list', 12)); t0 = time.time(); failed = []
    def say(ok, what, where=()):
        print('ok  ' if ok else 'FAIL', what, flush=True); [print('       ', m) for m in where]
        if not ok: failed.append(what)
    P, F, M, names, doc, pictures, size = read(glb)
    say(len(F) <= MAX_TRIANGLES, f'{len(F):,} triangles (at most {MAX_TRIANGLES:,})'); say(len(names) <= MAX_MATERIALS, f'{len(names)} materials (at most {MAX_MATERIALS})')
    big = max([max(w, h) for _, w, h in pictures] or [0]); say(0 < big <= MAX_PIXELS and all(w for _, w, _ in pictures), f'{len(pictures)} pictures, the largest side {big} (at most {MAX_PIXELS})', [f'{k} {w} x {h}' for k, w, h in pictures if max(w, h) > MAX_PIXELS])
    say(size <= MAX_BYTES, f'{size/1e6:.1f} MB (at most {MAX_BYTES/1e6:.0f})'); say(not doc.get('extensionsRequired'), f"needs no extension {doc.get('extensionsRequired', '')}")
    t = P[F]; thin = (t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1); say(not thin.any(), f'{thin.sum():,} triangles with two corners in one spot (Unreal hangs on them)', places(t[thin].mean(1), n) if thin.any() else [])
    f = foot(P)
    if 'measure' in opt: print(json.dumps(f)); return
    for k, v in f.items(): d = max(abs(x - y) for x, y in zip(v, FOOT_WAS[k])); say(d <= .05, f'footprint, {k}: moved {d*100:.1f} cm (at most 5)', [] if d <= .05 else [f'is {v}, was {FOOT_WAS[k]}'])
    g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); l = np.linalg.norm(g, axis=1); N = g/np.maximum(l, 1e-12)[:, None]; solid = np.isin(M, [i for i, k in enumerate(names) if k in solid])
    mine = P, F, M, N
    if ground is not None:
        V, G = np.asarray(ground[0], float), np.asarray(ground[1], np.int64); LOW = -1e9; F = np.concatenate([F, G + len(P)]); P = np.concatenate([P, V]); M = np.concatenate([M, np.full(len(G), -1)]); N = np.concatenate([N, np.tile([0., 0, 1], (len(G), 1))]); l = np.concatenate([l, np.zeros(len(G))]); solid = np.concatenate([solid, np.zeros(len(G), bool)])
    tree = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True)
    E, L, by, tried = edges_open(P, F, solid, tree, N); say(len(E) == 0, f'{len(E)} open edges, {L.sum():.1f} m, of {tried:,} looked at', places(E, n))
    B, by, met = holes(P, tree, N, solid); say(len(B) == 0, f'{len(B)} of {met:,} looks at the house end on the back of a stone', places(B, n))
    D, by, tried = twins(P, F, tree, N, l/2, solid); say(len(D) == 0, f'{len(D)} of {tried:,} spots lie on two faces in one plane', places(D, n))
    if more: P, F, M, N = mine; more(say, P, F, M, names, N)
    if 'hit' in opt:
        p, f, _, _, _, _, s = read(opt['hit']); say(len(f) <= MAX_HIT, f'hull: {len(f):,} triangles (at most {MAX_HIT:,}), {s//1000} KB')
        k = np.round(p*1000).astype(np.int64); _, w = np.unique(k, axis=0, return_inverse=True); w = w.ravel()[f]; e = np.sort(np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]), 1); _, c = np.unique(e, axis=0, return_counts=True)
        say((c % 2 == 0).all(), f'hull: {(c % 2 == 1).sum()} open edges'); r = foot(p)['all heights']; d = max(abs(x - y) for x, y in zip(r, FOOT_WAS['all heights'])); say(d <= hull_slack, f'hull: outer lines {d*100:.1f} cm from those of the house (at most {hull_slack*100:.0f})')
        small = part_sizes(p, w, f); say(small >= .5, f'hull: the thinnest part is {small:.2f} m (at least 0.50)')
    print(f"{'FAILED: ' + str(len(failed)) + ' checks' if failed else 'ALL GOOD'} in {time.time() - t0:.0f} s"); sys.stdout.flush()
    if failed: sys.exit(1)


def part_sizes(p, w, f):
    """The smallest side of the smallest separate body of the hull."""
    up = np.arange(w.max() + 1)
    def top(i):
        while up[i] != i: i = up[i]
        return i
    for t in w: a, b, c = map(top, t); up[b] = a; up[top(c)] = a
    own = np.array([top(i) for i in w[:, 0]]); return float(min(np.ptp(p[f[own == k]].reshape(-1, 3), axis=0).min() for k in np.unique(own)))

