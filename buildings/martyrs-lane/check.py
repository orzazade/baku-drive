"""Is MartyrsLane.glb good enough for the game?
nice blender -b --factory-startup --python-exit-code 1 -P martyrs-lane/check.py -- <dir>/MartyrsLane.glb [again=<second build>.glb] [spoil=hole|foot|end|many|twin|size]     ends with 1 if anything is wrong
spoil= breaks one piece in memory first, to show that the check sees it.

Limits   triangles of each piece, pictures 2048, 150 MB, no compression, few materials.
Edges    every edge has a neighbour or is touched by another face all along, or lies in the ground, at the end of a running length, or inside another body of the piece.
Foot     1.5 m below zero, 3 m for what stands on the slope; what hangs says so in pieces.json.
Ends     of running lengths: the same corners, colours and places in the picture on both sides.
Sides    triangles look the way their corners look; no two faces in one plane on top of each other.
Tables   pieces.json tells the truth about the file; places.json and ground.json use only pieces and words that exist, inside Baku.
Again    a second build is the same file, byte for byte."""
import sys, os, json, struct, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb

SLOPE = ('EternalFlame', 'LaneWall', 'LaneWallClose', 'LaneWallGrass', 'LaneWallEnd', 'BenchWall', 'BenchEnd', 'TerraceWall', 'TerracePier', 'LaneSteps')
OPEN = ('Petals', 'Leaf')                     # thin petals and leaves, drawn from both sides
PAVING, TREES = 'waves setts granite hexagon check brick slab tar'.split(), 'pine olive plane mulberry acacia cypress cone palm oleander bush tree'.split()
metres = lambda p: ((p[1] - 49.8425)*84931.25, (p[0] - 40.37)*111041.76)
baku = lambda la, lo: 39.9 < la < 40.7 and 49.3 < lo < 50.5


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for node in doc['nodes']:
        assert not set(node) & {'translation', 'rotation', 'scale', 'matrix'}, node; L = [[] for _ in range(6)]; k = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; v, m, uv, c = (get(a[x]).astype(float) if x in a else None for x in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'COLOR_0')); uv = np.zeros((len(v), 2)) if uv is None else uv; f = get(p['indices']).reshape(-1, 3).astype(int)
            for q, x in zip(L, (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), np.stack([m[:, 0], -m[:, 2], m[:, 1]], 1), uv, c[:, :3], f + k, np.full(len(f), p['material']))): q.append(x)
            k += len(v)
        out[node['name']] = [np.concatenate(x) for x in L]
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc.get('images', [])]
    return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)


def lonely(P, F, solid):
    """Edges without a neighbour that runs the other way: (corners, triangle)."""
    _, w = np.unique(np.round(P*1e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); T = np.nonzero(solid)[0]; f = F[T]; E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); own = np.tile(T, 3); W = w[E]; n = w.max() + 1
    a, inv = np.unique(np.concatenate([W[:, 0]*n + W[:, 1], W[:, 1]*n + W[:, 0]]), return_inverse=True); inv = inv.ravel(); one, two = inv[:len(W)], inv[len(W):]; have = np.bincount(one, minlength=len(a))
    bad = (have[one] > have[two]) & (W[:, 0] != W[:, 1]); return E[bad], own[bad]


def within(tree, p):
    """Inside a body: along a look from here one leaves more bodies than one enters. Looks go up and sideways; a foot may be open."""
    n = 0
    for d in ((.31, .24, .92), (-.55, .61, .57), (.83, -.40, .39), (-.35, -.77, .53)):
        d = Vector(d).normalized(); o, net = p, 0
        for _ in range(80):
            q, m, _, far = tree.ray_cast(o, d)
            if q is None: break
            net += 1 if m.dot(d) > 0 else -1; o = q + d*2e-5
        n += net > 0
    return n >= 3


def spoil(how, M, table):
    k = next(iter(M)); P, N, U, C, F, m = M[k]
    if how == 'hole': M[k][4], M[k][5] = F[3:], m[3:]
    if how == 'foot': M[k][0] = np.where(P[:, 2:] < -.01, P*[1, 1, .2], P)
    if how == 'size': M[k][0] = P*1.02
    if how == 'many': M[k][4], M[k][5] = np.concatenate([F]*8), np.concatenate([m]*8)
    if how == 'end': k = next(t['name'] for t in table if t['kind'] == 'run'); P = M[k][0]; P[np.isclose(P[:, 0], P[:, 0].max()), 2] += .03
    if how == 'twin': T = np.argmax(np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)*(P[F][:, :, 2].min(1) > .1)); n = len(P); f = F[T]; M[k] = [np.concatenate([P, P[f], P[f]]), np.concatenate([N, N[f], -N[f]]), np.concatenate([U, U[f], U[f]]), np.concatenate([C, C[f], C[f]]), np.concatenate([F, [[n, n + 1, n + 2], [n + 3, n + 5, n + 4]]]), np.concatenate([m, [m[T], m[T]]])]


def main():
    a, o = glb.options(sys.argv); M, mats, pictures, doc, size = read(a[0]); table = json.load(open(o.get('table', os.path.join(HERE, 'pieces.json')))); wrong = []; say = lambda k, t: wrong.append(f'{k}: {t}')
    if 'spoil' in o: spoil(o['spoil'], M, table); print('one piece spoiled on purpose:', o['spoil'])
    T = {t['name']: t for t in table}
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for n, w, h in pictures:
        if max(w, h) > 2048 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsRequired'): say('file', 'needs extensions')
    if size > 150e6: say('file', 'too large')
    if len(mats) > 15: say('file', f'{len(mats)} materials')
    if 'again' in o and open(o['again'], 'rb').read() != open(a[0], 'rb').read(): say('file', 'a second build gives another file')
    for k in set(M) & set(mats): say(k, 'a paint has the same name: Unreal keeps only one of the two')
    looked = 0
    for k, (P, N, UV, C, F, mat) in M.items():
        if k not in T: continue
        t = T[k]; tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); lo, hi = P.min(0), P.max(0)
        if len(F) > min(t['limit'], 350000): say(k, f"{len(F)} triangles, {t['limit']} allowed")
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if k in SLOPE and max(hi[0] - lo[0], hi[1] - lo[1]) > 12: say(k, 'longer than 12 m on the slope')
        if not all(np.isfinite(x).all() for x in (P, N, UV)) or (L < 1e-12).any(): say(k, f'{(L < 1e-12).sum()} triangles without a size')
        inward = ((g*N[F].sum(1)).sum(1) < 0) & (L > 1e-7)
        if inward.any(): say(k, f'{inward.sum()} triangles look inwards, one at {np.round(tri[inward][0].mean(0), 3).tolist()}')
        if (lo[:2] > .01).any() or (hi[:2] < -.01).any(): say(k, 'does not stand round its origin')
        if t.get('hangs'):
            if lo[2] < .05: say(k, 'should hang but touches the ground')
        elif lo[2] > (-2.99 if k in SLOPE else -1.49): say(k, f'foot at {lo[2]:.3f}, not deep enough')
        solid = np.array([mats[i] not in OPEN for i in mat]); own = []; run = t['kind'] == 'run'; half = t.get('length', 0)/2; bad = 0; tree = BVHTree.FromPolygons(P.tolist(), F.tolist()); E, own = lonely(P, F, solid)
        row = tree if not run else BVHTree.FromPolygons(np.concatenate([P, P - [2*half, 0, 0], P + [2*half, 0, 0]]).tolist(), np.concatenate([F, F + len(P), F + 2*len(P)]).tolist())      # with its neighbours
        for (i, j), f in zip(E, own):
            p, q = P[i], P[j]; d = q - p; l = np.linalg.norm(d)
            if l < 1e-4 or max(p[2], q[2]) <= -.009 or run and (np.isclose([p[0], q[0]], -half, atol=2e-4).all() or np.isclose([p[0], q[0]], half, atol=2e-4).all()): continue
            if all(any(h[2] != f for h in tree.find_nearest_range(Vector(p + (q - p)*s), .0006)) for s in (.15, .5, .85)): continue      # another face touches it all along, only cut at other corners
            m = (p + q)/2; d = d/l; away = m - tri[f].mean(0); away = away - (away@d)*d; away = away/max(np.linalg.norm(away), 1e-9)
            if run and any(abs(abs(x) - half) < .003 for x in (p[0], q[0])): away = away*[0, 1, 1]
            if not all(within(row, Vector(m*(1 - s) + e*s + away*.0015)) for e in (p, q) for s in (0, .8)): bad += 1; show = m
        looked += len(E)
        if bad: say(k, f'{bad} open edges, one at {np.round(show, 3).tolist()}')
        if run:
            ends = []
            for x in (-1, 1): q = np.isclose(P[:, 0], x*half, atol=2e-4); key = np.unique(np.round(P[q, 1:], 3), axis=0); ends.append(key)
            far = [max(np.abs(ends[1 - i] - e).sum(1).min() for e in ends[i]) if len(ends[0]) and len(ends[1]) else 9 for i in (0, 1)]
            if max(far) > .003: say(k, f'ends do not meet, {max(far)*100:.1f} cm apart')
            if hi[0] > half + .002 or lo[0] < -half - .002: say(k, 'sticks out of its length')
        kit.LOW = .01; mid = (lo + hi)/2; R = max(3., np.linalg.norm(hi - lo)*1.6); kit.SEEN_FROM[:] = [tuple(mid + [x, y, 0]) for x, y, _ in kit.ring(R, 0, 10, .1)] + [(mid[0] + .2, mid[1] - .3, hi[2] + R), (mid[0], mid[1] - R*.7, hi[2] + R*.7)]
        tw, who = kit.twins(P, F, tree, g/np.maximum(L, 1e-12)[:, None], L/2, solid, 1500)[:2]
        if len(tw) > 1: say(k, f'{len(tw)} of 1500 spots have two faces in one plane, one at {np.round(tw[0], 3).tolist()}')
    D = json.load(open(os.path.join(HERE, 'places.json'))); G = json.load(open(os.path.join(HERE, 'ground.json')))
    for r in D:
        if r['piece'] not in T: say('places.json', f"no piece {r['piece']}")
        if not baku(r['lat'], r['lon']) or not 0 <= r['looks'] <= 360 or r['sure'] not in ('photo', 'likely') or not r.get('photo'): say('places.json', f'bad row {r}')
    for n in set(T) - {r['piece'] for r in D}: say('places.json', f'{n} stands nowhere')
    if len({(r['piece'], r['lat'], r['lon']) for r in D}) != len(D): say('places.json', 'one piece twice on one spot')
    near = [metres((r['lat'], r['lon'])) for r in D]
    for r in G['areas']:
        if r['kind'] not in ('plaza', 'lawn', 'asphalt') or r.get('paving', 'slab') not in PAVING or len(r['outline']) < 3: say('ground.json', f"bad area {r['name']}")
        for p in r['outline']:
            if not baku(*p) or min(math.dist(metres(p), q) for q in near) > 80: say('ground.json', f"{r['name']}: a corner farther than 80 m from every piece"); break
    for r in G['trees']:
        if r['kind'] not in TREES or not baku(r['lat'], r['lon']): say('ground.json', f'bad tree {r}')
    print(f"{len(M)} pieces, {sum(len(m[4]) for m in M.values())} triangles, {len(mats)} materials, {len(pictures)} pictures, {size/1e6:.1f} MB; {looked} edges without a neighbour looked at; {len(D)} places, {len(G['areas'])} areas, {len(G['trees'])} trees" + ('; second build compared' if 'again' in o else ''))
    print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


main()
