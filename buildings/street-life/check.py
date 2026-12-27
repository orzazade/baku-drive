"""Is StreetLife.glb good enough for the game?
nice blender -b --factory-startup --python-exit-code 1 -P street-life/check.py -- <dir>/StreetLife.glb [spoil=hole|foot|end|many|twin]     ends with 1 if anything is wrong
spoil= breaks one piece in memory first, to show that the check sees it.

Limits   triangles of each piece, 3 materials (lamps of the traffic lights not counted), pictures 1024, no compression.
Edges    every edge has a neighbour, or lies in the ground, at the end of a running length, or inside another body of the piece.
Place    a piece stands round its origin, its foot in the ground; what hangs says so in pieces.json.
Ends     of running lengths: the same corners, colours and places in the picture on both sides.
Sides    triangles look the way their corners look; no two faces in one plane on top of each other.
Tables   pieces.json tells the truth about the file; places.json uses only pieces that exist."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb

TWO_SIDED = ('StreetLeaf',)        # single leaves are open plates, drawn from both sides


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for node in doc['nodes']:
        assert not set(node) & {'translation', 'rotation', 'scale', 'matrix'}, node; L = [[] for _ in range(6)]; k = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; v, m, uv, c = (get(a[x]).astype(float) for x in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'COLOR_0')); f = get(p['indices']).reshape(-1, 3).astype(int)
            for q, x in zip(L, (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), np.stack([m[:, 0], -m[:, 2], m[:, 1]], 1), uv, c[:, :3], f + k, np.full(len(f), p['material']))): q.append(x)
            k += len(v)
        out[node['name']] = [np.concatenate(x) for x in L]
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]
    return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)


def lonely(P, F, solid):
    """Edges without a neighbour that runs the other way: (first corner, second corner, triangle)."""
    _, w = np.unique(np.round(P*1e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); T = np.nonzero(solid)[0]; f = F[T]; E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); own = np.tile(T, 3); W = w[E]; n = w.max() + 1; code, back = W[:, 0]*n + W[:, 1], W[:, 1]*n + W[:, 0]
    a, ca = np.unique(code, return_counts=True); have = dict(zip(a.tolist(), ca.tolist())); bad = np.array([have[c] > have.get(b, 0) for c, b in zip(code.tolist(), back.tolist())]) & (W[:, 0] != W[:, 1]); return E[bad], own[bad]


def within(tree, p):
    """Inside a body: along a look from here one leaves more bodies than one enters. Looks go up and sideways; a foot may be open."""
    n = 0
    for d in ((.31, .24, .92), (-.55, .61, .57), (.83, -.40, .39), (-.35, -.77, .53)):
        d = Vector(d).normalized(); o, net = p, 0
        for _ in range(60):
            q, m, _, far = tree.ray_cast(o, d)
            if q is None: break
            net += 1 if m.dot(d) > 0 else -1; o = q + d*2e-5
        n += net > 0
    return n >= 3


def spoil(how, M, table):
    if how == 'hole': k = next(iter(M)); M[k][4], M[k][5] = M[k][4][3:], M[k][5][3:]
    if how == 'foot': k = next(iter(M)); M[k][0] = M[k][0] + [3, 0, .4]
    if how == 'many': k = next(iter(M)); M[k][4], M[k][5] = np.concatenate([M[k][4]]*3), np.concatenate([M[k][5]]*3)
    if how == 'end': k = next(t['name'] for t in table if t['kind'] == 'run'); P = M[k][0]; hi = P[:, 0].max(); P[np.isclose(P[:, 0], hi), 2] += .03
    if how == 'twin': k = next(iter(M)); P, N, U, C, F, m = M[k]; T = np.argmax(np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)*(P[F][:, :, 2].min(1) > .1)); n = len(P); M[k] = [np.concatenate([P, P[F[T]], P[F[T]]]), np.concatenate([N, N[F[T]], -N[F[T]]]), np.concatenate([U, U[F[T]], U[F[T]]]), np.concatenate([C, C[F[T]], C[F[T]]]), np.concatenate([F, [[n, n + 1, n + 2], [n + 3, n + 5, n + 4]]]), np.concatenate([m, [m[T], m[T]]])]


def main():
    a, o = glb.options(sys.argv); M, mats, pictures, doc, size = read(a[0]); table = json.load(open(o.get('table', os.path.join(HERE, 'pieces.json')))); wrong = []
    say = lambda k, t: wrong.append(f'{k}: {t}')
    if 'spoil' in o: spoil(o['spoil'], M, table); print('one piece spoiled on purpose:', o['spoil'])
    T = {t['name']: t for t in table}
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for n, w, h in pictures:
        if max(w, h) > 1024 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say('file', 'extensions')
    if size > 60e6: say('file', 'too large')
    for k in set(M) & set(mats): say(k, 'a paint has the same name: Unreal keeps only one of the two')
    looked = 0
    for k, (P, N, UV, C, F, mat) in M.items():
        if k not in T: continue
        t = T[k]; tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); used = {mats[i] for i in mat}; plain = [m for m in used if not m.startswith('Light')]
        if len(F) > t['limit']: say(k, f"{len(F)} triangles, {t['limit']} allowed")
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if len(plain) > 3: say(k, f'{len(plain)} materials')
        lo, hi = P.min(0), P.max(0)
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if not np.isfinite(P).all() or (L < 1e-10).any(): say(k, f'{(L < 1e-10).sum()} triangles without a size')
        if ((g*N[F].sum(1)).sum(1) < 0).any(): say(k, f'{((g*N[F].sum(1)).sum(1) < 0).sum()} triangles look inwards')
        if (lo[:2] > .01).any() or (hi[:2] < -.01).any(): say(k, 'does not stand round its origin')
        if t.get('hangs'):
            if lo[2] < .05: say(k, 'should hang but touches the ground')
        elif not -.6 <= lo[2] <= -.01: say(k, f'foot at {lo[2]:.3f}, not in the ground')
        solid = np.array([mats[i] not in TWO_SIDED or t.get('leaf') == 'closed' for i in mat]); tree = BVHTree.FromPolygons(P.tolist(), F.tolist()); E, own = lonely(P, F, solid); bad = 0; u = g/np.maximum(L, 1e-12)[:, None]; run = t['kind'] == 'run'; half = t.get('length', 0)/2; row = tree if not run else BVHTree.FromPolygons(np.concatenate([P, P - [2*half, 0, 0], P + [2*half, 0, 0]]).tolist(), np.concatenate([F, F + len(P), F + 2*len(P)]).tolist())      # with its neighbours
        for (i, j), f in zip(E, own):
            p, q = P[i], P[j]
            if max(p[2], q[2]) <= -.009 or run and (np.isclose([p[0], q[0]], -half, atol=2e-4).all() or np.isclose([p[0], q[0]], half, atol=2e-4).all()): continue
            m = (p + q)/2; c = tri[f].mean(0); d = q - p; d = d/np.linalg.norm(d); away = m - c; away = away - (away@d)*d; away = away/max(np.linalg.norm(away), 1e-9)
            if run and any(abs(abs(x) - half) < .003 for x in (p[0], q[0])): away = away*[0, 1, 1]
            if not all(within(row, Vector(m*(1 - s) + e*s + away*.0015)) for e in (p, q) for s in (0, .8)): bad += 1; show = m
        looked += len(E)
        if bad: say(k, f'{bad} open edges, one at {np.round(show, 3).tolist()}')
        if run:
            s = [np.isclose(P[:, 0], x*half, atol=2e-4) for x in (-1, 1)]; ends = []
            for q in s: key = np.column_stack([np.round(P[q, 1:], 3), np.round(N[q], 1)]) + 0.; r = np.lexsort(key.T[::-1]); ends.append((key[r], C[q][r]))
            if len(ends[0][0]) != len(ends[1][0]) or not len(ends[0][0]) or np.abs(ends[0][0] - ends[1][0]).max() > .0015: say(k, f'ends do not meet ({len(ends[0][0])} and {len(ends[1][0])} corners)')
            elif np.abs(ends[0][1] - ends[1][1]).max() > 14: say(k, 'colour jumps at the ends')
            if hi[0] > half + .001 or lo[0] < -half - .001: say(k, 'sticks out of its length')
        kit.LOW = .01; mid = (lo + hi)/2; R = max(3., np.linalg.norm(hi - lo)*1.6); kit.SEEN_FROM[:] = [tuple(mid + [x, y, 0]) for x, y, _ in kit.ring(R, 0, 10, .1)] + [(mid[0] + .2, mid[1] - .3, hi[2] + R), (mid[0], mid[1] - R*.7, hi[2] + R*.7)]
        tw, who = kit.twins(P, F, tree, u, L/2, solid, 1500)[:2]
        if len(tw) > 1: say(k, f'{len(tw)} of 1500 spots have two faces in one plane, one at {np.round(tw[0], 3).tolist()}')
    p = os.path.join(HERE, 'places.json')
    if os.path.exists(p) and 'table' not in o:
        d = json.load(open(p))
        for r in d['rules'] + d['spots']:
            for n in r['pieces']:
                if n not in T: say('places.json', f'no piece {n}')
        for r in d['spots']:
            if not (39.9 < r['lat'] < 40.7 and 49.3 < r['lon'] < 50.5) or r['sure'] not in ('photo', 'likely', 'guess') or not r.get('photo'): say('places.json', f'bad spot {r}')
        print(len(d['rules']), 'rules and', len(d['spots']), 'spots')
        for n in set(T) - {n for r in d['rules'] for n in r['pieces']}: say('places.json', f'no rule for {n}')
    print(f"{len(M)} pieces, {sum(len(m[4]) for m in M.values())} triangles, {len(mats)} materials, {len(pictures)} pictures, {size/1e6:.1f} MB; {looked} edges without a neighbour looked at")
    print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


main()
