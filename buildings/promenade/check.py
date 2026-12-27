"""Is Promenade.glb, and the picture of its paving, good enough for the game?
nice blender -b --factory-startup --python-exit-code 1 -P promenade/check.py -- <dir>/Promenade.glb [spoil=hole|under|foot|end|many|twin|light|size|seam]     ends with 1 if anything is wrong
spoil= breaks one thing in memory first, to show that the check sees it.

Limits   triangles of each piece, 3 materials (the glass of the lamp not counted), pictures 1024, no compression.
Edges    every edge has a neighbour, or lies in the ground, at the end of a running length, or inside another body of the piece.
Place    a piece stands round its origin, its foot 1 to 60 cm in the ground, nothing deeper.
Sizes    as measured in the photographs (SIZES), and as pieces.json says.
Ends     of the sea wall: the same corners and colours on both sides.
Sides    triangles look the way their corners look; no two faces in one plane on top of each other.
Light    pieces.json names four lights, and each lies inside a glass bowl of the file.
Paving   2048 px; no seam at the edges; ten slabs, one dark band of one slab each way."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb, pictures

SIZES = {'LampQuay': (2.65, 2.65, 11.1, .15), 'BenchQuay': (3.15, .80, .80, .08), 'BinQuay': (.86, .86, 1.22, .06), 'PlanterQuay': (1.21, .75, .75, .06), 'RailQuay': (5.0, .714, 1.30, .02)}      # width, depth, height, how far off
TRIANGLES = {'LampQuay': 25000, 'BenchQuay': 12000, 'BinQuay': 12000, 'PlanterQuay': 12000, 'RailQuay': 12000}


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
    images = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]
    return out, [m['name'] for m in doc['materials']], images, doc, len(b)


def lonely(P, F):
    """Edges without a neighbour that runs the other way: (first corner, second corner), triangle."""
    _, w = np.unique(np.round(P*1e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); own = np.tile(np.arange(len(F)), 3); W = w[E]; n = w.max() + 1; code, back = W[:, 0]*n + W[:, 1], W[:, 1]*n + W[:, 0]
    a, c = np.unique(code, return_counts=True); have = dict(zip(a.tolist(), c.tolist())); bad = np.array([have[x] > have.get(y, 0) for x, y in zip(code.tolist(), back.tolist())]) & (W[:, 0] != W[:, 1]); return E[bad], own[bad]


def within(tree, p):
    """Inside a body: along a look from here one leaves more bodies than one enters. Looks go up and down, so a hole in an underside is seen too; feet must be closed."""
    good = []
    for way in (1, -1):
        n = 0
        for d in ((.31, .24, .92), (-.55, .61, .57), (.83, -.40, .39), (-.35, -.77, .53)):
            d = (Vector(d)*way).normalized(); o, net = p, 0
            for _ in range(80):
                q, m, _, _ = tree.ray_cast(o, d)
                if q is None: break
                net += 1 if m.dot(d) > 0 else -1; o = q + d*2e-5
            n += net > 0
        good.append(n >= 3)
    return all(good)


def spoil(how, M, T):
    k = next(iter(M))
    big = lambda P, F: np.argmax(np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)*(P[F][:, :, 2].min(1) > .1))      # the largest face above the ground
    if how in ('hole', 'under'):           # the largest face one can see: from the side or above, or (under) from below
        k = 'BinQuay'; P, F = M[k][0], M[k][4]; g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); L = np.linalg.norm(g, axis=1); tree = BVHTree.FromPolygons(P.tolist(), F.tolist())
        for q in np.argsort(-L):
            c, n = P[F[q]].mean(0), g[q]/L[q]
            if c[2] > .1 and (n[2] < -.9) == (how == 'under') and tree.ray_cast(Vector(c + n*1e-4), Vector(n), .15)[0] is None: break
        print('hole at', np.round(c, 3).tolist()); M[k][4], M[k][5] = np.delete(F, q, 0), np.delete(M[k][5], q)
    if how == 'foot': M[k][0] = M[k][0] + [0, 0, .4]
    if how == 'many': M[k][4], M[k][5] = np.concatenate([M[k][4]]*3), np.concatenate([M[k][5]]*3)
    if how == 'size': M['BinQuay'][0] = M['BinQuay'][0]*[1, 1, 1.2]
    if how == 'light': T[k]['lights'][0][2] += 1.
    if how == 'end': P = M['RailQuay'][0]; P[np.isclose(P[:, 0], P[:, 0].max()), 2] += .03
    if how == 'twin': P, N, U, C, F, m = M[k]; t = big(P, F); n = len(P); M[k] = [np.concatenate([P, P[F[t]], P[F[t]]]), np.concatenate([N, N[F[t]], -N[F[t]]]), np.concatenate([U, U[F[t]], U[F[t]]]), np.concatenate([C, C[F[t]], C[F[t]]]), np.concatenate([F, [[n, n + 1, n + 2], [n + 3, n + 5, n + 4]]]), np.concatenate([m, [m[t], m[t]]])]


def paving(say, seam=False):
    d = os.path.join(HERE, 'textures'); A = {k: pictures.load(os.path.join(d, f'QuayPaving_{k}.jpg')) for k in ('color', 'roughness', 'normal')}
    if seam: A['color'] = A['color'].copy(); A['color'][:, -40:] *= .8
    for k, a in A.items():
        if a.shape[:2] != (2048, 2048): say('paving', f'{k} is {a.shape[1]} x {a.shape[0]}'); return
        for ax in (0, 1):       # the step over the edge must not be larger than the steps over the joints inside
            a_ = np.moveaxis(a, ax, 0); step = lambda i: float(np.abs(a_[[i % 2048, (i + 1) % 2048]].mean(0) - a_[[(i - 1) % 2048, (i - 2) % 2048]].mean(0)).mean()); inner = max(step(round(j*204.8) + q) for j in range(1, 10) for q in (-1, 0, 1))
            if step(0) > inner*1.25 + .004: say('paving', f'{k}: seam at the edge, {step(0):.3f} against {inner:.3f} inside')
    for k in ('color', 'roughness'):       # beside the edge a slab must look like its own middle, and the joint must run along the edge, as on the slabs inside
        g = pictures.grey(A[k])
        for ax in (0, 1):
            v = np.moveaxis(g, ax, 0); strip = lambda a, b: v[np.arange(int(round(a)), int(round(b))) % 2048].reshape(-1, 2048)[:, 230:].mean(); x = [204.8*j for j in range(11)]
            lean = [max(abs(strip(p + 8, p + 40)/strip(p + 85, p + 120) - 1), abs(strip(q - 40, q - 8)/strip(q - 120, q - 85) - 1)) for p, q in zip(x[1:9], x[2:10])]; edge = max(abs(strip(8, 40)/strip(85, 120) - 1), abs(strip(2008, 2040)/strip(1928, 1963) - 1))
            if edge > max(lean)*1.6 + .015: say('paving', f'{k}: slabs change by {edge:.3f} towards the edge of the picture, {max(lean):.3f} inside')
            line = lambda p, side: abs(strip(p, p + 2)/strip(p + 8, p + 40) - 1) if side else abs(strip(p - 2, p)/strip(p - 40, p - 8) - 1); usual = np.median([line(p, i) for p in x[2:10] for i in (0, 1)])
            if min(line(0, 1), line(2048, 0)) < usual*.4: say('paving', f'{k}: no joint along the edge of the picture')
    g = pictures.grey(A['color']); cell = np.array([[np.median(g[int((j + .2)*204.8):int((j + .8)*204.8), int((i + .2)*204.8):int((i + .8)*204.8)]) for i in range(10)] for j in range(10)]); dark = cell < (cell.min() + cell.max())/2; want = np.zeros((10, 10), bool); want[0] = want[:, 0] = True
    if (dark != want).any(): say('paving', 'the dark bands are not the first row and the first column')
    q = lambda v: float(np.mean(((v + .055)/1.055)**2.4)); share = q(cell[want])/q(cell[~want]); print(f'paving: bands have {share:.2f} of the light of the field')
    if not .66 < share < .84: say('paving', f'bands have {share:.2f} of the light of the field, photos say 0.73 to 0.81')


def main():
    a, o = glb.options(sys.argv); M, mats, images, doc, size = read(a[0]); table = json.load(open(o.get('table', os.path.join(HERE, 'pieces.json')))); wrong = []; T = {t['name']: t for t in table}; looked = 0
    say = lambda k, t: wrong.append(f'{k}: {t}')
    if 'spoil' in o: spoil(o['spoil'], M, T); print('spoiled on purpose:', o['spoil'])
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for k in set(SIZES) - set(M): say(k, 'missing')
    for n, w, h in images:
        if max(w, h) > 1024 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say('file', 'extensions')
    if size > 60e6: say('file', 'too large')
    for k, (P, N, UV, C, F, mat) in M.items():
        if k not in T: continue
        t = T[k]; tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); u = g/np.maximum(L, 1e-12)[:, None]; used = {mats[i] for i in mat}; lo, hi = P.min(0), P.max(0); run = t['kind'] == 'run'; half = t.get('length', 0)/2
        if len(F) > TRIANGLES.get(k, 0): say(k, f'{len(F)} triangles, {TRIANGLES.get(k, 0)} allowed')
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if len([m for m in used if not m.startswith('Light')]) > 3: say(k, 'more than 3 materials')
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        s = SIZES.get(k)
        if s and max(abs(hi[0] - lo[0] - s[0]), abs(hi[1] - lo[1] - s[1]), abs(hi[2] - s[2])) > s[3]: say(k, f'{hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2]:.2f} m, measured {s[0]} x {s[1]} x {s[2]}')
        if not np.isfinite(P).all() or not np.isfinite(N).all() or (L < 1e-10).any(): say(k, f'{(L < 1e-10).sum()} triangles without a size, or corners without a side')
        if ((g*N[F].sum(1)).sum(1) < 0).any(): say(k, f'{((g*N[F].sum(1)).sum(1) < 0).sum()} triangles look inwards')
        if (lo[:2] > .01).any() or (hi[:2] < -.01).any() or (np.abs(lo + hi)[:2] > .16).any(): say(k, 'does not stand round its origin')
        if not -.6 <= lo[2] <= -.01: say(k, f'foot at {lo[2]:.3f}, not in the ground')
        tree = BVHTree.FromPolygons(P.tolist(), F.tolist()); row = tree if not run else BVHTree.FromPolygons(np.concatenate([P, P - [2*half, 0, 0], P + [2*half, 0, 0]]).tolist(), np.concatenate([F, F + len(P), F + 2*len(P)]).tolist()); E, own = lonely(P, F); bad = 0; looked += len(E)
        for (i, j), f in zip(E, own):
            p, q = P[i], P[j]
            if max(p[2], q[2]) <= -.009 or run and (np.isclose([p[0], q[0]], -half, atol=2e-4).all() or np.isclose([p[0], q[0]], half, atol=2e-4).all()): continue
            m = (p + q)/2; c = tri[f].mean(0); d = q - p; d = d/np.linalg.norm(d); away = m - c; away = away - (away@d)*d; away = away/max(np.linalg.norm(away), 1e-9)
            if run and any(abs(abs(x) - half) < .003 for x in (p[0], q[0])): away = away*[0, 1, 1]
            if not all(within(row, Vector(m*(1 - s) + e*s + away*.0015)) for e in (p, q) for s in (0, .8)): bad += 1; show = m
        if bad: say(k, f'{bad} open edges, one at {np.round(show, 3).tolist()}')
        if run:
            ends = []
            for x in (-1, 1): s = np.isclose(P[:, 0], x*half, atol=2e-4); key = np.column_stack([np.round(P[s, 1:], 3), np.round(N[s], 1)]) + 0.; r = np.lexsort(key.T[::-1]); ends.append((key[r], C[s][r]))
            if len(ends[0][0]) != len(ends[1][0]) or not len(ends[0][0]) or np.abs(ends[0][0] - ends[1][0]).max() > .0015: say(k, f'ends do not meet ({len(ends[0][0])} and {len(ends[1][0])} corners)')
            elif np.abs(ends[0][1] - ends[1][1]).max() > 14: say(k, 'colour jumps at the ends')
            if hi[0] > half + .001 or lo[0] < -half - .001: say(k, 'sticks out of its length')
        kit.LOW = .01; mid = (lo + hi)/2; R = max(3., np.linalg.norm(hi - lo)*1.6); kit.SEEN_FROM[:] = [tuple(mid + [x, y, 0]) for x, y, _ in kit.ring(R, 0, 10, .1)] + [(mid[0] + .2, mid[1] - .3, hi[2] + R), (mid[0], mid[1] - R*.7, hi[2] + R*.7)]
        tw = kit.twins(P, F, tree, u, L/2, np.ones(len(F), bool), 3000)[0]
        if len(tw) > 1: say(k, f'{len(tw)} of 3000 spots have two faces in one plane, one at {np.round(tw[0], 3).tolist()}')
        if 'lights' in t:
            glass = P[np.unique(F[[mats[i] == t.get('light_material') for i in mat]])]
            if len(t['lights']) != 4: say(k, 'not four lights')
            for x in np.array(t['lights']):
                near = glass[np.linalg.norm(glass[:, :2] - x[:2], axis=1) < .36] if len(glass) else glass
                if not len(near) or not near[:, 2].min() < x[2] < near[:, 2].max(): say(k, f'no glass round the light at {x.tolist()}')
    paving(say, o.get('spoil') == 'seam')
    print(f"{len(M)} pieces, {sum(len(m[4]) for m in M.values())} triangles, {len(mats)} materials, {len(images)} pictures, {size/1e6:.1f} MB; {looked} edges without a neighbour looked at")
    print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


main()
