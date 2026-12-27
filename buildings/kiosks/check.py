"""Is a kiosk good enough for the game?
nice blender -b --factory-startup --python-exit-code 1 -P kiosks/check.py -- <dir>/KioskPress.glb [hit=<dir>/KioskPressHit.glb] [only=Name] [spoil=hole|foot|many|twin|in]      ends with 1 if anything is wrong
spoil= breaks the first mesh in memory, to show that the check sees it.

Limits   triangles of each look (25,000; the plain one 1,500), pictures 2048, 15 MB, no compression.
Edges    every edge has a neighbour, or lies in the ground, or inside another body of the kiosk.
Place    round its zero, the foot 2 to 12 cm in the ground.
Sides    triangles look the way their corners look; no two faces in one plane on top of each other.
Night    sign, inside and lamp are materials of their own.
Hull     boxes, at most 3,000 triangles, closed, about as large as the kiosk without its awning.
Tables   pieces.json tells the truth about the file; places.json names only what exists, inside Baku, with a proof."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb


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
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc.get('images', [])]
    return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)


def lonely(P, F):
    """Edges without a neighbour that runs the other way: (corner, corner), triangle."""
    _, w = np.unique(np.round(P*1e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); own = np.tile(np.arange(len(F)), 3); W = w[E]; n = w.max() + 1; code, back = W[:, 0]*n + W[:, 1], W[:, 1]*n + W[:, 0]
    a, c = np.unique(code, return_counts=True); have = dict(zip(a.tolist(), c.tolist())); bad = np.array([have[x] > have.get(y, 0) for x, y in zip(code.tolist(), back.tolist())]) & (W[:, 0] != W[:, 1]); return E[bad], own[bad]


LOOKS = [Vector(d).normalized() for d in ((.31, .24, .92), (-.55, .61, .57), (.83, -.40, .39), (-.35, -.77, .53))]


def within(tree, p):
    """Inside a body: along a look from here one leaves more bodies than one enters."""
    n = 0
    for d in LOOKS:
        o, net = p, 0
        for _ in range(80):
            q, m, _, far = tree.ray_cast(o, d)
            if q is None: break
            net += 1 if m.dot(d) > 0 else -1; o = q + d*2e-5
        n += net > 0
    return n >= 3


def spoil(how, M):
    k = next(iter(M)); P, N, F, m = M[k]
    if how == 'hole': M[k][2], M[k][3] = F[6:], m[6:]
    if how == 'foot': M[k][0] = P + [0, 0, .4]
    if how == 'many': M[k][2], M[k][3] = np.concatenate([F]*3), np.concatenate([m]*3)
    if how == 'in': M[k][2] = F.copy(); M[k][2][:20] = F[:20, ::-1]
    if how == 'twin': A = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)*(P[F][:, :, 2].min(1) > .1)*(N[F].mean(1)[:, 1] < -.9)*(P[F][:, :, 1].max(1) < .001); T = np.argsort(-A)[:6]; q = P[F[T]].reshape(-1, 3); n = len(P); i = np.arange(18).reshape(-1, 3); nn = N[F[T]].reshape(-1, 3); M[k] = [np.concatenate([P, q, q]), np.concatenate([N, nn, -nn]), np.concatenate([F, i + n, i[:, ::-1] + n + 18]), np.concatenate([m, m[T], m[T]])]


def main():
    a, o = glb.options(sys.argv); name = os.path.basename(a[0]); M, mats, pictures, doc, size = read(a[0]); wrong = []; say = lambda k, t: wrong.append(f'{k}: {t}'); table = {t['name']: t for t in json.load(open(os.path.join(HERE, 'pieces.json')))}; T = {k: t for k, t in table.items() if t['file'] == name}
    glass = {k: M.pop(k) for k in list(M) if k.endswith('Glass')}
    if 'only' in o: M = {k: v for k, v in M.items() if k in o['only'].split(',')}
    elif set(T) != set(M) or {t['glass'] for t in T.values() if 'glass' in t} != set(glass): say(name, f'table and file differ: {set(T) ^ set(M)}')
    if 'spoil' in o: spoil(o['spoil'], M); print('one mesh spoiled on purpose:', o['spoil'])
    for n, w, h in pictures:
        if max(w, h) > 2048 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say(name, 'extensions')
    if size > 15e6: say(name, f'{size/1e6:.1f} MB')
    for k in set(M) & set(mats): say(k, 'a paint has the same name: Unreal keeps only one of the two')
    looked = 0
    for k, (P, N, F, mat) in M.items():
        t = T.get(k, {}); tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); used = {mats[i] for i in mat}; far = k.endswith('Far'); lo, hi = P.min(0), P.max(0); u = g/np.maximum(L, 1e-12)[:, None]
        if len(F) > min(t.get('limit', 25000), 1500 if far else 25000): say(k, f'{len(F)} triangles')
        if len(F) != t.get('triangles'): say(k, 'triangles differ from the table')
        if t and max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if 'Glass' in used: say(k, 'glass belongs into its own mesh')
        if not np.isfinite(P).all() or (L < 1e-10).any(): say(k, f'{(L < 1e-10).sum()} triangles without a size, one at {np.round(tri[np.argmin(L)][0], 3).tolist()}')
        bad = (g*N[F].sum(1)).sum(1) < 0
        if bad.any(): say(k, f'{bad.sum()} triangles look inwards, one at {np.round(tri[np.argmax(bad)].mean(0), 3).tolist()}')
        if (lo[:2] > .01).any() or (hi[:2] < -.01).any(): say(k, 'does not stand round its zero')
        if not -.12 <= lo[2] <= -.02: say(k, f'foot at {lo[2]:.3f}')
        if t.get('night', True) and not far and not ({'KioskSign', 'KioskLamp'} if t.get('sign', True) else {'KioskLamp'}) <= used: say(k, 'no sign or no lamp of its own')
        tree = BVHTree.FromPolygons(P.tolist(), F.tolist()); E, own = lonely(P, F); n = 0; spots = {}; looked += len(E)
        for (i, j), f in zip(E, own):
            p, q = P[i], P[j]
            if max(p[2], q[2]) <= -.009: continue
            m = (p + q)/2; c = tri[f].mean(0); d = (q - p)/np.linalg.norm(q - p); away = m - c; away = away - (away@d)*d; away = away/max(np.linalg.norm(away), 1e-9)
            if not all(within(tree, Vector(m*(1 - s) + e*s + away*.0015)) for e in (p, q) for s in (0, .8)): n += 1; show = m, mats[mat[f]]; L_ = spots.setdefault((mats[mat[f]], *np.round(m*4).astype(int).tolist()), []); L_.append(np.round(m, 3).tolist())
        if n: say(k, f'{n} open edges, one at {np.round(show[0], 3).tolist()} in {show[1]}')
        if 'list' in o: [print(k, len(v), s[0], v[0]) for s, v in sorted(spots.items(), key=lambda x: -len(x[1]))[:22]]
        kit.LOW = .01; mid = (lo + hi)/2; R = np.linalg.norm(hi - lo)*1.6; kit.SEEN_FROM[:] = [tuple(mid + [x, y, 0]) for x, y, _ in kit.ring(R, 0, 10, .1)] + [(mid[0] + .2, mid[1] - .3, hi[2] + R), (mid[0], mid[1] - R*.7, hi[2] + R*.7)]
        tw, who, _ = kit.twins(P, F, tree, u, L/2, np.ones(len(F), bool), 6000)
        if 'list' in o: [print(k, 'twin', np.round(q, 3).tolist(), mats[mat[i]], np.round(tri[i], 3).tolist(), mats[mat[j]], np.round(tri[j], 3).tolist()) for q, (i, j) in list(zip(tw, who))[:14]]
        if len(tw) > 3: say(k, f'{len(tw)} of 6000 spots have two faces in one plane, one at {np.round(tw[0], 3).tolist()}')
    if 'hit' in o:
        H = read(o['hit'])[0]; k = os.path.basename(o['hit'])[:-4]
        if list(H) != [k]: say(k, f'mesh names {list(H)}')
        P, _, F, _ = next(iter(H.values())); E, _ = lonely(P, F); A = next(iter(M.values()))[0]
        if len(F) > 3000 or len(E): say(k, f'{len(F)} triangles, {len(E)} open edges')
        if (np.abs(P[:, :2]).max(0) > np.abs(A[:, :2]).max(0) + .35).any() or P[:, 2].max() > A[:, 2].max(): say(k, 'larger than the kiosk')
    p = os.path.join(HERE, 'places.json')
    if os.path.exists(p):
        d = json.load(open(p)); street = {t['name'] for t in json.load(open(os.path.join(HERE, '..', 'street-life', 'pieces.json')))}; known = set(table) | street
        for r in d['rules'] + d['spots']:
            for n in r['pieces']:
                if n not in known: say('places.json', f'no piece {n}')
        for r in d['spots']:
            if not (39.9 < r['lat'] < 40.7 and 49.3 < r['lon'] < 50.5) or r['sure'] not in ('photo', 'likely', 'guess') or not r.get('photo') or 'turn' not in r: say('places.json', f"bad spot {r['lat']}, {r['lon']}")
        print(len(d['rules']), 'rules and', len(d['spots']), 'spots')
    print(f"{name}: {len(M)} looks, {sum(len(m[2]) for m in M.values())} triangles, {len(mats)} materials, {len(pictures)} pictures, {size/1e6:.1f} MB; {looked} edges without a neighbour looked at"); print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


main()
