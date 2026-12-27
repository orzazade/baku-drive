"""Is Footbridges.glb good enough for the game, and do its pieces fit?
nice blender -b --factory-startup --python-exit-code 1 -P footbridges/check.py -- <dir>/Footbridges.glb [table=<pieces.json>] [spoil=hole|shift|many|twin|turn]     ends with 1 if anything is wrong
spoil= breaks one piece in memory first, to show that the check sees it.

Limits   triangles of each piece, 8 paints, pictures 2048, no compression.
Cuts     every end that meets another piece has the same open corners as the deck's (within half a millimetre), and no face lies in the cut but the first step and the wall under it.
Edges    every edge has a neighbour, or lies in a cut, in the ground, or inside another body.
Sides    triangles look the way their corners look; no two faces in one plane on top of each other, also not across a joint.
Tables   pieces.json tells the truth about the file; every piece of the brief is there."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb

NAMES = [k + n for k in ('Dome', 'Flat', 'Open') for n in ('Deck', 'Middle', 'Pillar', 'HeadLeft', 'HeadRight', 'HeadOn', 'Flight', 'Rest', 'Foot')] + ['Banner1', 'Banner2', 'Banner3']


def turned(a, x, y, z):
    """Where a deck stands that begins at (x, y, z) and runs on in direction a (degrees)."""
    c, s = round(np.cos(np.radians(a))), round(np.sin(np.radians(a))); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]), np.array([x, y, z], float)


# the cuts of each piece: a deck laid on there runs away from it
CUTS = {'Deck': [(180, 0, 0, 0), (0, 4, 0, 0)], 'Middle': [(180, -4, 0, 0), (0, 4, 0, 0)], 'Pillar': [], 'HeadLeft': [(180, 0, 0, 0), (90, 2, 2, 0)], 'HeadRight': [(180, 0, 0, 0), (-90, 2, -2, 0)], 'HeadOn': [(180, 0, 0, 0), (0, 4, 0, 0)],
        'Flight': [(180, 0, 0, 0), (0, 3, 0, -1.5)], 'Rest': [(180, 0, 0, 0), (0, 1.5, 0, 0)], 'Foot': [(180, 0, 0, 0)]}


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for node in doc['nodes']:
        assert not set(node) & {'translation', 'rotation', 'scale', 'matrix'}, node; L = [[] for _ in range(4)]; k = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; v, m = (get(a[x]).astype(float) for x in ('POSITION', 'NORMAL')); f = get(p['indices']).reshape(-1, 3).astype(int)
            for q, x in zip(L, (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), np.stack([m[:, 0], -m[:, 2], m[:, 1]], 1), f + k, np.full(len(f), p['material']))): q.append(x)
            k += len(v)
        out[node['name']] = [np.concatenate(x) for x in L]
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]; return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)


def lonely(P, F):
    """Edges without a neighbour that runs the other way."""
    _, w = np.unique(np.round(P*4973.3).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); own = np.tile(np.arange(len(F)), 3); W = w[E]; n = w.max() + 1; code, back = W[:, 0]*n + W[:, 1], W[:, 1]*n + W[:, 0]
    a, ca = np.unique(code, return_counts=True); have = dict(zip(a.tolist(), ca.tolist())); bad = np.array([have[c] > have.get(b, 0) for c, b in zip(code.tolist(), back.tolist())]) & (W[:, 0] != W[:, 1]); return E[bad], own[bad]


def within(tree, p):
    """Inside a body: along a look from here one leaves more bodies than one enters, on most looks."""
    n = 0
    for d in ((.31, .84, .42), (-.35, .81, .47), (.33, -.80, .49), (-.35, -.77, .53), (.21, .67, -.71), (-.27, -.69, -.67), (.11, .24, .96), (.13, -.21, -.97)):
        d = Vector(d).normalized(); o, net = p, 0
        for _ in range(90):
            q, m, _, _ = tree.ray_cast(o, d)
            if q is None: break
            net += 1 if m.dot(d) > 0 else -1; o = q + d*2e-5
        n += net > 0
    return n >= 5


def spoil(how, M):
    k = next(k for k in M if k.endswith('Deck')); P, N, F, m = M[k]
    if how == 'hole': i = np.argmax(np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)*(N[F[:, 0], 1] < -.9)); M[k][2], M[k][3] = np.delete(F, i, 0), np.delete(m, i)
    if how == 'shift': P[np.isclose(P[:, 0], 4), 2] += .004
    if how == 'many': M[k][2], M[k][3] = np.concatenate([F]*6), np.concatenate([m]*6)
    if how == 'turn': F[5] = F[5][::-1]
    if how == 'twin': i = np.argmax(np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)); M[k][2], M[k][3] = np.concatenate([F, F[[i]]]), np.concatenate([m, m[[i]]])


def main():
    a, o = glb.options(sys.argv); M, mats, pictures, doc, size = read(a[0]); table = json.load(open(o.get('table', os.path.join(HERE, 'pieces.json')))); wrong = []; say = lambda k, t: wrong.append(f'{k}: {t}')
    if 'spoil' in o: spoil(o['spoil'], M); print('one piece spoiled on purpose:', o['spoil'])
    T = {t['name']: t for t in table}
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for k in NAMES:
        if k not in M and any(n.startswith(k[:4]) for n in M): say(k, 'is missing')
    for n, w, h in pictures:
        if max(w, h) > 2048 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say('file', 'extensions')
    if size > 60e6: say('file', 'too large')
    if len(mats) > 8 or set(mats) - {'White', 'Panel', 'Steel', 'Pane', 'Floor', 'Roof', 'Print'}: say('file', f'paints {mats}')
    looked = joints = 0; rims = {}
    for k, (P, N, F, mat) in M.items():
        if k not in T: continue
        t = T[k]; tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); u = g/np.maximum(L, 1e-12)[:, None]; lo, hi = P.min(0), P.max(0); kind, part = k[:4], k[4:]; cuts = [] if k.startswith('Banner') else CUTS[part]
        if len(F) > t['limit']: say(k, f"{len(F)} triangles, {t['limit']} allowed")
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if not np.isfinite(P).all() or (L < 1e-10).any(): say(k, f'{(L < 1e-10).sum()} triangles without a size')
        away = (g*N[F].sum(1)).sum(1) < 0
        if away.any(): say(k, f'{away.sum()} triangles look inwards, one at {np.round(tri[away][0].mean(0), 3).tolist()}')
        E, own = lonely(P, F); V, G = [P], [F]; n = len(P); deck = M.get(kind + 'Deck'); at_cut = np.zeros(len(E), bool); step = kind + 'Flight'
        for c, (deg, *xyz) in enumerate(cuts):
            R, p0 = turned(deg, *xyz); Q = (P - p0)@R; flat = np.abs(Q[F][:, :, 0]).max(1) < 2e-4; ok = (part == 'Flight' and c == 0) or part == 'Foot'      # the first step; the wall under the lowest flight
            if (flat & ~(ok & (Q[F][:, :, 2].max(1) < .001))).any(): say(k, f'{flat.sum()} faces lie in the cut {c}')
            if (Q[:, 0] > 2e-4).any() and part not in ('HeadLeft', 'HeadRight'): say(k, f'reaches {Q[:, 0].max():.3f} m over the cut {c}')
            here = (np.abs(Q[E][:, :, 0]) < 2e-4).all(1); at_cut |= here; e = Q[E[here]]; e = e[~((np.abs(e[:, :, 1]) < 1e9).all(1) & (e[:, :, 2].max(1) < -.9))] if part == 'Foot' else e      # what lies in the ground belongs to nobody
            if part == 'Flight' and c == 0: e = e[~((np.abs(e[:, 0, 1] - e[:, 1, 1]) < 1e-4) & (e[:, :, 2].min(1) > -.1501) & (e[:, :, 2].max(1) < 1e-4))]      # the sides of the first step end in the walls
            pts = np.unique(np.round(np.abs(e.reshape(-1, 3)[:, 1:])*[1, 0] + e.reshape(-1, 3)[:, 1:]*[0, 1], 4), axis=0); rims[k, c] = pts; joints += 1
            if deck is not None: V.append(deck[0]@R.T + p0); G.append(deck[2] + n); n += len(deck[0])
        solo = BVHTree.FromPolygons(P.tolist(), F.tolist()); tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(G).tolist()); bad = 0
        for (i, j), f, c in zip(E, own, at_cut):
            if c: continue
            p, q = P[i], P[j]; looked += 1
            if max(p[2], q[2]) <= -13.4 or part == 'Foot' and max(p[2], q[2]) <= -2.4: continue
            m = (p + q)/2; c = tri[f].mean(0); d = (q - p)/np.linalg.norm(q - p); w = m - c; w = w - (w@d)*d; w = w/max(np.linalg.norm(w), 1e-9)
            if sum(within(tree, Vector(m*(1 - s) + e*s + w*.002)) for e in (p, q) for s in (0, .7)) < 3: bad += 1; show = m if bad == 1 else show; 'all' in o and print(k, np.round(m, 3).tolist(), np.round(q - p, 3).tolist())
        if bad: say(k, f'{bad} open edges, one at {np.round(show, 3).tolist()}')
        A, B = np.concatenate(V), np.concatenate(G); near = np.ones(len(B), bool)      # faces on top of each other, the neighbours' too
        tb = A[B]; gb = np.cross(tb[:, 1] - tb[:, 0], tb[:, 2] - tb[:, 0]); lb = np.linalg.norm(gb, axis=1); nb = gb/np.maximum(lb, 1e-12)[:, None]; r = np.random.default_rng(5); pick = r.choice(len(F), min(len(F)*3, 6000), p=L/L.sum()); w = r.dirichlet((1, 1, 1), len(pick)); spots = (tri[pick]*w[:, :, None]).sum(1); two = []
        for f, s in zip(pick, spots):
            for _, _, j, far in tree.find_nearest_range(Vector(s), 6e-4):
                if j != f and abs(nb[j]@u[f]) > .9995 and abs((tb[j, 0] - s)@u[f]) < 6e-4 and nb[j]@u[f] > 0:
                    a, b, c = tb[j]; v = [np.cross(b - a, s - a)@nb[j], np.cross(c - b, s - b)@nb[j], np.cross(a - c, s - c)@nb[j]]
                    if min(v) > 2e-4*np.sqrt(lb[j]): two.append(s); break
        seen = []
        for s, f in ((s, None) for s in two):
            if any(solo_ray(tree, s, d) for d in DIRS): seen.append(s)
        if seen: say(k, f'{len(seen)} of {len(pick)} spots have two faces in one plane, one at {np.round(seen[0], 3).tolist()}')
    for kind in ('Dome', 'Flat', 'Open'):
        base = rims.get((kind + 'Deck', 0))
        for (k, c), pts in rims.items():
            if not k.startswith(kind) or base is None: continue
            miss = [p for p in base if np.abs(pts - p).sum(1).min() > 5e-4], [p for p in pts if np.abs(base - p).sum(1).min() > 5e-4]
            if miss[0] or miss[1]: say(k, f'cut {c} does not fit the deck: {len(miss[0])} corners missing, {len(miss[1])} too many, one at (y, z) {(miss[0] + miss[1])[0].round(4).tolist()}')
    print(f"{len(M)} pieces, {sum(len(m[2]) for m in M.values())} triangles, {len(mats)} paints, {len(pictures)} pictures, {size/1e6:.1f} MB; {joints} cuts compared, {looked} edges without a neighbour looked at")
    print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


DIRS = [Vector((x, y, z)).normalized() for x, y, z in ((.3, 1, .2), (-.3, 1, -.2), (.3, -1, .2), (-.3, -1, -.2), (.2, .2, 1), (.1, -.3, -1), (1, .2, .3), (-1, .2, .3))]


def solo_ray(tree, s, d):
    """Can the spot be seen from outside in this direction?"""
    q = tree.ray_cast(Vector(s) + d*.002, d, 30.); return q[0] is None


main()
