"""Are the fountains good enough for the game?
nice blender -b --factory-startup --python-exit-code 1 -P fountains/check.py -- <Fountains.glb> [again=<second build>] [table=<other pieces.json, for a trial build>] [spoil=hole|inside|size|jet|place]     ends with 1 if anything is wrong
Closed and outward: stone and metal only (Water is one flat sheet inside the wall, Jet and Foam are seen from both sides)."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import glb
a, o = glb.options(sys.argv); spoil = o.get('spoil'); bad = []
AIR = ('Water', 'Jet', 'Foam')


def say(ok, text):
    if not ok: bad.append(text); print('  WRONG', text)


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for m in doc['meshes']:
        out[m['name']] = {}
        for p in m['primitives']: q = p['attributes']; z = lambda k: get(q[k]).astype(float); v, k = z('POSITION'), z('NORMAL'); t = lambda x: np.stack([x[:, 0], -x[:, 2], x[:, 1]], 1); out[m['name']][doc['materials'][p['material']]['name']] = dict(V=t(v), N=t(k), UV=z('TEXCOORD_0'), T=z('TEXCOORD_1') if 'TEXCOORD_1' in q else None, F=get(p['indices']).reshape(-1, 3).astype(int))
    return out, doc, len(b)


def parts(w, n):
    """Which body each corner belongs to."""
    p = np.arange(n)
    while True:
        q = p.copy()
        for i, j in ((0, 1), (1, 2), (2, 0)): m = np.minimum(q[w[:, i]], q[w[:, j]]); np.minimum.at(q, w[:, i], m); np.minimum.at(q, w[:, j], m)
        q = q[q]; q = q[q]
        if (q == p).all(): return p
        p = q


P, doc, size = read(a[0]); table = json.load(open(o.get('table', os.path.join(HERE, 'pieces.json')))); spots = json.load(open(os.path.join(HERE, 'places.json'))); ground = json.load(open(os.path.join(HERE, 'ground.json')))
if spoil == 'hole': s = P['TierFountain']['Limestone']; s['F'] = np.delete(s['F'], 500, 0)
if spoil == 'inside': s = P['MushroomFountain']['Granite']; s['F'] = s['F'][:, ::-1]
if spoil == 'size': P['BallsFountain']['Steel']['V'] *= 1.05
if spoil == 'jet': P['MusicFountain']['Jet']['UV'][5, 1] = 1.4
if spoil == 'place': spots[3]['lat'] = 41.2
say(size < 150e6, 'file over 150 MB'); say({t['name'] for t in table} == set(P), 'pieces.json and the file name different pieces'); say(len(doc['materials']) <= 10, 'more than 10 materials'); say(not any('extensionsRequired' in x for x in (doc,)), 'compressed')
say(sorted(os.listdir(os.path.join(HERE, 'textures'))) == ['streaks.png'], 'pictures of water beyond streaks.png')
for t in table:
    n = t['name']; d = P.get(n)
    if d is None: continue
    V = np.concatenate([s['V'] for m, s in d.items() if m != 'Jet']); lo, hi = V.min(0), V.max(0); tri = sum(len(s['F']) for s in d.values()); say(all(abs(t['size'][x][0] - lo[i]) < .002 and abs(t['size'][x][1] - hi[i]) < .002 for i, x in enumerate('xyz')), f'{n}: size is not what pieces.json says')
    say(tri == t['triangles'] <= t['limit'] <= 350000, f'{n}: {tri} triangles'); say(lo[2] <= -1.49, f'{n}: foot ends at {lo[2]:.2f}')
    S = [s for m, s in d.items() if m not in AIR]; k = np.cumsum([0] + [len(s['V']) for s in S]); V = np.concatenate([s['V'] for s in S]); N = np.concatenate([s['N'] for s in S]); F = np.concatenate([s['F'] + k[i] for i, s in enumerate(S)]); _, w = np.unique(np.round(V*2e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); W = w[F]; m = w.max() + 1
    X = V[F]; c = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); live = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2]); E = np.concatenate([W[live][:, [0, 1]], W[live][:, [1, 2]], W[live][:, [2, 0]]]); u, q = np.unique(np.concatenate([E[:, 0]*m + E[:, 1], E[:, 1]*m + E[:, 0]]), return_inverse=True); b = np.bincount(q.ravel()[:len(E)], minlength=len(u)) - np.bincount(q.ravel()[len(E):], minlength=len(u)); say(not b.any(), f'{n}: {np.count_nonzero(b)//2} open edges')
    L = parts(W, m); vol = np.bincount(L[W[:, 0]], np.einsum('ij,ij->i', X[:, 0] - V.mean(0), c)/6, m); body = np.unique(L[W[:, 0]]); say((vol[body] > -1e-7).all(), f'{n}: {np.count_nonzero(vol[body] < -1e-7)} bodies inside out')
    f = c/np.maximum(np.linalg.norm(c, axis=1), 1e-12)[:, None]; big = np.linalg.norm(c, axis=1) > 2e-6; say((np.einsum('ijk,ik->ij', N[F], f)[big] > -.05).all(), f'{n}: corners look against their triangle')
    # two faces in one plane on top of each other: the largest 2,500 triangles above the ground
    I = np.argsort(-np.linalg.norm(c, axis=1), kind='stable')[:2500]; tree = BVHTree.FromPolygons(V.tolist(), F.tolist()); two = 0; where = None
    for i in I:
        mid = X[i].mean(0)
        if mid[2] < 0: continue
        hits = [h for h in tree.find_nearest_range(Vector(mid), .0004) if h[2] != i and L[W[h[2], 0]] != L[W[i, 0]] and f[h[2]]@f[i] > .9999]; where = mid.round(3).tolist() if hits else where; two += len(hits)
    say(two == 0, f'{n}: {two} faces lie in one plane on another, one at {where}')
    if 'Water' in d: s = d['Water']; say((s['N'][:, 2] > .999).all() and all(np.ptp(s['V'][q, 2]) < 1e-4 for q in s['F'][:50]), f'{n}: water is not flat')
    if 'Jet' in d: s = d['Jet']; v = s['UV'][:, 1]; say(len(s['F']) <= 6000, f"{n}: {len(s['F'])} triangles of Jet"); say(v.min() >= 0 and abs(v.max() - 1) < 1e-4, f'{n}: v of the jets runs from {v.min():.2f} to {v.max():.2f}'); say((s['T'][:, 0] > .05).all() and (s['T'][:, 0] < 4).all(), f'{n}: flight times')
    print(f"{n:24s} {tri:7d} triangles, {len(body):5d} bodies closed, jet {t['jet_triangles']:5d}")
# the run closes: every corner of the end at +2 m has its twin at -2 m, and at x = 0 of the end piece
for r, e in (('LongMid', 'LongEnd'), ('LongWideMid', 'LongWideEnd')):
    key = lambda n, x: {tuple(q) for m, s in P[n].items() if m in ('Granite', 'Water') for q in np.round(s['V'][np.abs(s['V'][:, 0] - x) < 1e-4][:, 1:], 3).tolist()}; say(key(r, 2.) == key(r, -2.) == key(e, 0.), f'{r}: ends do not meet')
for s in spots: say(s['piece'] in P, f"{s['piece']}: placed, not built"); say(40.25 < s['lat'] < 40.60 and 49.65 < s['lon'] < 50.15, f"{s['piece']}: outside Baku"); say(0 <= s['looks'] < 360 and s['sure'] in ('photo', 'likely'), f"{s['piece']}: looks or sure")
for g in ground['areas']: say(g['kind'] in ('plaza', 'lawn', 'asphalt') and g.get('paving', 'slab') in ('waves', 'setts', 'granite', 'hexagon', 'check', 'brick', 'slab', 'tar'), f"ground: {g['name']}")
if 'again' in o: same = open(a[0], 'rb').read() == open(o['again'], 'rb').read(); say(same, 'two builds give different files'); print('two builds:', 'the same bytes' if same else 'DIFFERENT')
print(f"{len(P)} pieces, {sum(t['triangles'] for t in table)} triangles, {len(spots)} places, {size/1e6:.1f} MB, {len(bad)} wrong"); sys.exit(1 if bad else 0)
