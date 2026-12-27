"""Are the pieces of the road walls good enough for the game? Stops with 1 if anything is wrong.
nice blender -b --factory-startup --python-exit-code 1 -P road-walls/check.py -- RoadWalls.glb [spoil=ends|edge|size|origin|twin|table]

Table    every piece has its line in pieces.json, with the right size and number of triangles; places.json names only pieces that exist, on our map.
Limits   triangles, 3 materials a piece, pictures of 1024 px, no two corners of a triangle in one spot.
Origin   a length lies from -L/2 to L/2 (stairs from 0 to L), stands on zero and reaches below it.
Ends     both ends have the same corners, so that the next one meets it; where no post hides the joint the picture runs on too.
Edges    an edge with nothing next to it, except at the two ends, under the ground and under the treads of the stairs.
Backs    looks at three of them in a row from all sides: none may end on the back of a face.
Twins    two faces in one plane on top of each other.
spoil    makes one mistake on purpose, to see that it is found."""
import sys, os, json, struct, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]; sys.dont_write_bytecode = True
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from check import measure, inside

CARVED = ('WallDiamond', 'WallFrame', 'WallGrille', 'WallZigzag', 'RetainRoughPost', 'Gate', 'Balustrade')          # 1,500 triangles; all others 600
DECK = ('RailWhite',)
t0 = time.time(); a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); path = [x for x in a if '=' not in x][0]; spoil = opt.get('spoil'); failed = []
TABLE = json.load(open(os.path.join(HERE, 'pieces.json')))


def say(ok, what, where=()):
    print('ok  ' if ok else 'FAIL', what); [print('       ', w) for w in list(where)[:int(opt.get('list', 12))]]
    if not ok: failed.append(what)


b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]; names = [m['name'] for m in doc['materials']]; M = {}
def get(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(blob, {5125: '<u4', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
for m in doc['meshes']:
    P, UV, F, k = [], [], [], 0
    for p in m['primitives']: v = get(p['attributes']['POSITION']); P.append(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(float)); UV.append(get(p['attributes']['TEXCOORD_0'])); F.append(get(p['indices']).reshape(-1, 3).astype(int) + k); k += len(v)
    M[m['name']] = dict(P=np.concatenate(P), UV=np.concatenate(UV), F=np.concatenate(F), mats=[names[p['material']] for p in m['primitives']])

if spoil:
    g = M['WallFrame']; P = g['P']
    if spoil == 'ends': P[(P[:, 0] > 2.999) & (P[:, 2] > 2.3), 2] += .03
    if spoil == 'edge': g['F'] = np.delete(g['F'], np.argmax(np.linalg.norm(np.cross(P[g['F'][:, 1]] - P[g['F'][:, 0]], P[g['F'][:, 2]] - P[g['F'][:, 0]]), axis=1)*(P[g['F']][:, :, 2].min(1) > -.1)), 0)
    if spoil == 'size': g['F'] = np.concatenate([g['F']]*5)
    if spoil == 'origin': P[:, 0] += .5
    if spoil == 'twin': k = len(P); T = P[g['F']]; f = g['F'][np.argmax(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)*(T[:, :, 2].min(1) > .3))]; g['P'] = np.concatenate([P, P[f]]); g['UV'] = np.concatenate([g['UV'], g['UV'][f]]); g['F'] = np.concatenate([g['F'], [[k, k + 1, k + 2]]])
    TABLE['WallFrame'].update(triangles=len(g['F']), height=round(float(g['P'][:, 2].max()), 3))          # so that the check meant for it has to find it
    if spoil == 'table': del TABLE['WallFrame']

lost = sorted(set(M) ^ set(TABLE)); say(not lost, f'{len(M)} pieces, all in pieces.json', lost)
sizes = [measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']]) for i in doc['images']]; say(max(map(max, sizes)) <= 1024 and min(map(min, sizes)) > 0, f'{len(sizes)} pictures, the largest side {max(map(max, sizes))} (at most 1024)'); say(not doc.get('extensionsRequired'), 'needs no extension'); say(all(n['mesh'] == i and not {'translation', 'rotation', 'scale', 'matrix'} & set(n) for i, n in enumerate(doc['nodes'])), 'one mesh each, none moved or turned')
many, mats, wrong, thin, org, ends, run, open_, back, twin = [], [], [], [], [], [], [], [], [], []; tried = looks = spots = 0
for name, g in M.items():
    e = TABLE.get(name)
    if not e: continue
    P, F, UV = g['P'], g['F'], g['UV']; L = e['length']; ax = 1 if e.get('axis') == 'y' else 0; lo, hi = P.min(0), P.max(0); T = P[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(N, axis=1); N /= np.maximum(area, 1e-12)[:, None]
    top = 1500 if name.startswith(CARVED) else 600
    if len(F) > top: many.append(f'{name}: {len(F)}, at most {top}')
    if len(set(g['mats'])) > 3: mats.append(f"{name}: {g['mats']}")
    if len(F) != e['triangles'] or abs(hi[2] - e['height']) > .002: wrong.append(f"{name}: {len(F)} triangles and {hi[2]:.3f} m, the table says {e['triangles']} and {e['height']}")
    if (area < 1e-9).any(): thin.append(f'{name}: {(area < 1e-9).sum()}')
    want = (0, L) if ax else (-L/2, L/2); slack = .03 if ax else .002
    if L and (abs(lo[ax] - want[0]) > slack or abs(hi[ax] - want[1]) > slack): org.append(f'{name}: from {lo[ax]:.3f} to {hi[ax]:.3f}, not {want[0]:.2f} to {want[1]:.2f}')
    if lo[2] > -.015 or (not L and abs(lo[0] + hi[0]) > .02): org.append(f'{name}: starts at {lo[2]:.3f} m, middle at x {(lo[0] + hi[0])/2:.3f}')
    step = np.array(e.get('next', [L, 0, 0]), float); low = lo[2] + .001
    if L:
        A = P[np.abs(P[:, ax] - want[0]) < 1e-4], UV[np.abs(P[:, ax] - want[0]) < 1e-4]; B = P[np.abs(P[:, ax] - want[1]) < 1e-4] - step, UV[np.abs(P[:, ax] - want[1]) < 1e-4]
        if not name.startswith('Gate') and not name.startswith('Stair'):
            d = lambda p, q: np.linalg.norm(p[:, None] - q[None], axis=2).min(1); far = np.r_[d(A[0], B[0]), d(B[0], A[0])] if len(A[0]) and len(B[0]) else []
            if not len(far) or not len(A[0]) or not len(B[0]): ends.append(f'{name}: nothing at one of the ends')
            elif far.max() > .001: ends.append(f'{name}: {(far > .001).sum()} corners of the ends are up to {far.max()*100:.1f} cm from the next one')
            elif 'post' not in e or name.startswith(('Retain', 'WallBlock', 'Fence', 'Screen')):
                q = np.linalg.norm(A[0][:, None] - B[0][None], axis=2) < .001; du = (A[1][:, None] - B[1][None])[..., 0]; du = np.where(q, np.abs(du - np.round(du)), 9).min(1)
                if du.max() > .003: run.append(f'{name}: the picture jumps by {du.max()*4:.2f} m')
    # three in a row, so that the open ends are shut
    copies = [0, -1, 1] if L else [0]; flat = np.concatenate([P + step*c for c in copies]); FF = np.concatenate([F + len(P)*i for i in range(len(copies))]); tree = BVHTree.FromPolygons([tuple(p) for p in flat.tolist()], FF.tolist(), all_triangles=True); NN = np.concatenate([N]*len(copies)); m = len(F)
    key = np.round(flat*2000).astype(int); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel()[FF]; E = np.sort(np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]), 1); _, inv, cnt = np.unique(E, axis=0, return_inverse=True, return_counts=True); alone = (cnt[inv.ravel()] == 1) & (np.tile(np.arange(len(FF)), 3) < m)
    for i in np.nonzero(alone)[0]:
        t = i % len(FF); c = i//len(FF); p, q, o = flat[FF[t][c]], flat[FF[t][(c + 1) % 3]], flat[FF[t][(c + 2) % 3]]; l = np.linalg.norm(q - p)
        if l < .02 or max(p[2], q[2]) < (-.15 if lo[2] < -.5 else low): continue
        if name == 'StairFlight' and max(abs(p[0]), abs(q[0])) < 1.001 and max(p[2] - p[1]/1.8, q[2] - q[1]/1.8) < -.05: continue          # under the treads
        tried += 1; d = (q - p)/l; out = p - o; out -= d*(out@d); out /= np.linalg.norm(out)
        for s in (.2, .5, .8):
            x = p + (q - p)*s; ok = any(j != t and not len(set(w[j]) & set(w[t])) > 1 for _, _, j, _ in tree.find_nearest_range(Vector(x + out*.004), .0155))
            if not ok:          # inside a body?
                ok = True
                for r in ((.0131, -1, .0173), (.0171, 1, .0139), (.013, .021, 1), (-.4, .7, .6)):          # inside a body one comes out of it, whichever way one goes
                    v = Vector(x + out*.004); r = Vector(r).normalized(); s0 = 0
                    while True:
                        h = tree.ray_cast(v, r)
                        if h[0] is None: break
                        s0 += 1 if h[1].dot(r) > 0 else -1; v = h[0] + r*.0005
                    if s0 <= 0: ok = False; break
            if not ok: open_.append(f'{name}: {l:.2f} m near {np.round(x, 2).tolist()}'); break
    rnd = np.random.default_rng(3); box = np.array([[-1.2 if ax else -L/2 if L else lo[0], 0 if ax else lo[1], .02], [1.2 if ax else L/2 if L else hi[0], L if ax else hi[1], hi[2]]]); worst = 0
    for eye in [(x, y, z) for x in (-9, -2, 3, 11) for y, z in ((-6, 1.2), (-3, 1.7), (-14, 7), (5, 1.7), (9, 7), (-1.6, .6))]:
        if (name.startswith('Stair') and name != 'StairPost') and (eye[1] > -2 or eye[2] < 1): continue
        o = Vector(eye)
        for t in box[0] + rnd.random((60, 3))*(box[1] - box[0]):
            d = (Vector(t) - o).normalized(); h = tree.ray_cast(o, d)
            if h[0] is None or h[2] >= m or h[0].z < (.0 if lo[2] < -.1 else -.02): continue
            looks += 1
            if h[1].dot(d) > .02 and not any(NN[j]@np.array(d) < -.02 for _, _, j, _ in tree.find_nearest_range(h[0], .006)): worst += 1; at = h[0]
    if worst: back.append(f'{name}: {worst}, one near {[round(x, 2) for x in at]}')
    big = np.nonzero(area > 2e-4)[0]; pick = rnd.choice(big, 1200, p=area[big]/area[big].sum()); r = rnd.random((1200, 2)); r = np.where(r.sum(1)[:, None] > 1, 1 - r, r); S = T[pick, 0] + r[:, :1]*(T[pick, 1] - T[pick, 0]) + r[:, 1:]*(T[pick, 2] - T[pick, 0]); bad = 0
    for i, q in zip(pick, S):
        if q[2] < 0: continue
        spots += 1
        for _, _, j, _ in tree.find_nearest_range(Vector(q), .0008):
            if j != i and NN[j]@N[i] > .999 and inside(q, flat[FF[j]]): bad += 1; at = q; break
    if bad: twin.append(f'{name}: {bad}, one near {np.round(at, 2).tolist()}')
say(not many, 'triangles: at most 600 for a plain piece, 1,500 for a carved one', many); say(not mats, 'at most 3 materials each', mats); say(not wrong, 'size and triangles as in pieces.json', wrong); say(not thin, 'no triangle without a size', thin); say(not org, 'origin and length', org)
say(not ends, 'ends meet', ends); say(not run, 'the picture runs on where no post hides the joint', run); say(not open_, f'{len(open_)} open edges of {tried} looked at', open_); say(not back, f'no back of a face seen in {looks:,} looks', back); say(not twin, f'no two faces in one plane, {spots:,} spots', twin)

f = os.path.join(HERE, 'places.json')
if os.path.exists(f):
    L = json.load(open(f)); bad = []
    for i, e in enumerate(L):
        if e.get('kind') not in TABLE: bad.append(f"{i}: no piece {e.get('kind')}")
        if e.get('sure') not in ('photo', 'likely', 'guess') or not e.get('from') or not e.get('side') or not .3 <= e.get('height', 0) <= 9: bad.append(f'{i}: {e.get("side")}: sure, from, side or height')
        if len(e.get('line', [])) < 2 or not all(40.33 <= p[0] <= 40.47 and 49.77 <= p[1] <= 50.05 and p == [round(x, 5) for x in p] for p in e.get('line', [])): bad.append(f'{i}: {e.get("side")}: line too short or off the map')
    say(not bad, f"places.json: {len(L)} places, {sum(e['sure'] == 'photo' for e in L)} from photos", bad)
print(f"{'FAILED: ' + str(len(failed)) + ' checks' if failed else 'ALL GOOD'} in {time.time() - t0:.0f} s"); sys.stdout.flush()
if failed: sys.exit(1)
