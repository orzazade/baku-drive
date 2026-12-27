"""Is MetroTrain.glb good enough for the game, and do its pieces fit?
nice blender -b --factory-startup --python-exit-code 1 -P metro-train/check.py -- <dir>/MetroTrain.glb [spoil=hole|shift|many|twin|turn|door]     ends with 1 if anything is wrong
spoil= breaks one piece in memory first, to show that the check sees it.

Limits   triangles of each piece, 10 materials, pictures 2048, 60 MB, no compression.
Sizes    length, width, height, floor, doors against the known numbers in sizes.py.
Faces    triangles look the way their corners look; no two faces in one plane on top of each other.
Holes    looks from the platform, from the track and from people standing and sitting inside, all doors shut: none may end on the back of a face, none may leave the car but through a pane or the open end.
Fit      the ends of two cars have the same corners in the cut; leaves touch nothing, shut, half open and open; bogies turn by 4 degrees under the car.
Tables   pieces.json and places.json tell the truth: floor under every foot, a seat under everybody who sits."""
import sys, os, json, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]; sys.path.append(HERE)
import numpy as np
from math import cos, sin, radians, pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb, look
from sizes import *

NAMES = ['HeadCar', 'MiddleCar', 'Bogie', 'Wheels', 'DoorLeft', 'DoorRight']


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for node in doc['nodes']:
        L = [[] for _ in range(4)]; k = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; v, m = (get(a[x]).astype(float) for x in ('POSITION', 'NORMAL')); f = get(p['indices']).reshape(-1, 3).astype(int)
            for q, x in zip(L, (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), np.stack([m[:, 0], -m[:, 2], m[:, 1]], 1), f + k, np.full(len(f), p['material']))): q.append(x)
            k += len(v)
        out[node['name']] = [np.concatenate(x) for x in L]
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]; return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)


def spoil(how, M):
    P, N, F, m = M['MiddleCar']; tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1)
    if how == 'hole': i = np.argmax(L*(tri.mean(1)[:, 1] > 1.3)*(tri.mean(1)[:, 2] > 1.2)); M['MiddleCar'][2], M['MiddleCar'][3] = np.delete(F, i, 0), np.delete(m, i)
    if how == 'shift': P[P[:, 0] > CUT - .001, 2] += .006
    if how == 'many': M['MiddleCar'][2], M['MiddleCar'][3] = np.concatenate([F]*4), np.concatenate([m]*4)
    if how == 'twin': i = np.argmax(L); M['MiddleCar'][2], M['MiddleCar'][3] = np.concatenate([F, F[[i]]]), np.concatenate([m, m[[i]]])
    if how == 'turn': F[np.argsort(L)[-9]] = F[np.argsort(L)[-9]][::-1].copy()
    if how == 'door': M['DoorLeft'][0][:, 0] *= 1.03


def moved(P, at, turn=0.): c, s = cos(radians(turn)), sin(radians(turn)); return P@np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T + np.asarray(at, float)
def tree_of(P, F): return BVHTree.FromPolygons(P.tolist(), F.tolist())


def fan(n, seed): r = np.random.default_rng(seed); d = r.normal(size=(n, 3)); return d/np.linalg.norm(d, axis=1)[:, None]


def looks(name, M, mats, P, say):
    """The car with shut doors, bogies and wheels; looks from outside and inside."""
    glass = mats.index('Glass'); parts = [(M[name][0], M[name][2], M[name][3])] + [(moved(M[d['piece']][0], d['at'], d.get('turn', 0)), M[d['piece']][2], M[d['piece']][3]) for d in P['doors'] + P['bogies'] + P['wheels']]
    b = np.cumsum([0] + [len(v) for v, _, _ in parts]); V = np.concatenate([v for v, _, _ in parts]); F = np.concatenate([f + b[i] for i, (_, f, _) in enumerate(parts)]); m = np.concatenate([q for _, _, q in parts]); solid = m != glass; Fs = F[solid]; t = V[Fs]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); big = np.linalg.norm(n, axis=1); n = n/np.maximum(big, 1e-15)[:, None]; tree = tree_of(V, Fs); panes = tree_of(V, F[~solid]); head = name == 'HeadCar'
    out = [(x, y, z) for x in (-9, -5, 0, 5, 9) for y in (2.6, -2.6, 5) for z in (2.75, 1.3)] + [(13, y, z) for y in (-1.5, 0, 2.4) for z in (1.2, 2.7)] + [(-3, 9, 5.2), (4, -8, 5)]; inn = [tuple(np.add(s['at'], (0, 0, 1.6))) for s in P['stand'][::2]] + [tuple(np.add(s['at'], (0, 0, .75))) for s in P['sit'][::3] if s['kind'] == 'seat'] + ([(9.18, .43, 2.4), (8.8, -.5, 2.7)] if head else []); looked = back = fled = 0; show = lost = None
    for k, (E, inside) in enumerate(((out, False), (inn, True))):
        for i, e in enumerate(E):
            e = np.array(e, float)
            if inside: D = fan(1500, 100 + i)
            else: r = np.random.default_rng(900 + i); goal = np.stack([r.uniform(-CUT + .03, 10.5 if head else CUT - .03, 1500), r.uniform(-1.33, 1.33, 1500), r.uniform(.3, 3.7, 1500)], 1); D = goal - e; D = D/np.linalg.norm(D, axis=1)[:, None]
            for d in D:
                q, _, j, far = tree.ray_cast(Vector(e), Vector(d)); looked += 1
                if q is None:
                    if inside:
                        hit = panes.ray_cast(Vector(e), Vector(d))[0]; ends = [x for x in ((-CUT,) if head else (-CUT, CUT)) if d[0]*x > 0 and abs(e[1] + d[1]*(x - e[0])/d[0]) < 1.2 and .9 < e[2] + d[2]*(x - e[0])/d[0] < 3.5]
                        if hit is None and not ends: fled += 1; lost = (e, d) if lost is None else lost
                    continue
                if n[j]@d > 1e-3 and big[j] > 1e-9:
                    if not inside and abs(q[0]) > CUT - .5 and abs(q[1]) < 1.2 and (q[0] < 0 or not head): continue       # into the open end of the bellows
                    if inside and abs(q[0]) > CUT - .002: continue
                    back += 1; show = np.array(q) if show is None else show; 'all' in sys.argv and back % 9 == 1 and print(name, 'back', np.round(q, 3).tolist(), 'from', np.round(e, 2).tolist())
    if back: say(name, f'{back} of {looked} looks end on the back of a face, one at {np.round(show, 3).tolist()}')
    if fled: say(name, f'{fled} looks from inside leave the car through a slit, one from {np.round(lost[0], 2).tolist()} towards {np.round(lost[1], 3).tolist()}')
    return looked, tree, V


def main():
    a, o = glb.options(sys.argv); M, mats, pictures, doc, size = read(a[0]); table = json.load(open(os.path.join(HERE, 'pieces.json'))); P = json.load(open(os.path.join(HERE, 'places.json'))); wrong = []; say = lambda k, t: wrong.append(f'{k}: {t}'); looked = 0
    if 'spoil' in o: spoil(o['spoil'], M); print('one piece spoiled on purpose:', o['spoil'])
    T = {t['name']: t for t in table}
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for k in NAMES:
        if k not in M: say(k, 'is missing')
    for n, w, h in pictures:
        if max(w, h) > 2048 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say('file', 'extensions')
    if size > 60e6: say('file', 'too large')
    if len(mats) > 10 or set(mats) - set(look.LOOK): say('file', f'materials {mats}')
    for k, (V, N, F, mat) in M.items():
        if k not in T: continue
        t = T[k]; tri = V[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); u = g/np.maximum(L, 1e-12)[:, None]; lo, hi = V.min(0), V.max(0)
        if len(F) > t['limit']: say(k, f"{len(F)} triangles, {t['limit']} allowed")
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if not np.isfinite(V).all() or not np.isfinite(N).all(): say(k, 'numbers that are none')
        long = np.linalg.norm(tri - np.roll(tri, 1, 1), axis=2).max(1); L = np.where(L/np.maximum(long, 1e-12) < 2.5e-4, 0, L); w = (u*N[F].sum(1)).sum(1) < -.05      # slivers thinner than a quarter of a millimetre have no side
        if (w & (L > 1e-8)).any(): say(k, f'{int((w & (L > 1e-8)).sum())} triangles look the wrong way, one at {tri[np.flatnonzero(w & (L > 1e-8))[0]].mean(0).round(3).tolist()}')
        if 'all' in sys.argv:
            for i in np.flatnonzero(w & (L > 1e-8))[::12]: print(k, 'wrong way', mats[mat[i]], tri[i].mean(0).round(3).tolist(), 'height', round(L[i]/long[i], 5), u[i].round(2).tolist(), N[F[i]].mean(0).round(2).tolist())
        tree = tree_of(V, F); r = np.random.default_rng(5); I = r.choice(len(F), min(len(F)*2, 12000), p=L/L.sum()); W = r.dirichlet((1, 1, 1), len(I)); two = []
        for f, s in zip(I, (tri[I]*W[:, :, None]).sum(1)):
            for _, _, j, far in tree.find_nearest_range(Vector(s), 2.5e-4):
                if j != f and u[j]@u[f] > .9995 and L[j] > 1e-8 and abs((tri[j, 0] - s)@u[f]) < 2.5e-4:
                    A, B, C = tri[j]; v = [np.cross(B - A, s - A)@u[j], np.cross(C - B, s - B)@u[j], np.cross(A - C, s - C)@u[j]]
                    if min(v) > 2e-4*np.sqrt(L[j]) and tree.ray_cast(Vector(s + u[f]*.0006), Vector(u[f]), .02)[0] is None: two.append(s); 'all' in sys.argv and len(two) % 6 == 1 and print(k, 'twins', mats[mat[f]], mats[mat[j]], s.round(3).tolist(), u[f].round(2).tolist()); break
        if two: say(k, f'{len(two)} of {len(I)} spots have two faces in one plane, one at {np.round(two[0], 3).tolist()}')
    if all(k in M for k in NAMES):
        V = M['HeadCar'][0]; n_ = M['MiddleCar'][0]; body = lambda v: v[(v[:, 2] > 1.2) & (v[:, 2] < 2.0) & (np.abs(v[:, 0]) < 8)]
        for what, is_, want, may in (('length of the head car without bellows', V[:, 0].max() + HALF, 20.12, .12), ('length of the middle car without bellows', 2*HALF, 19.14, .01), ('width of the body', np.ptp(body(n_)[:, 1]), 2.69, .03), ('height of the roof', PROFILE[-1][1] + .365, 3.68, .01), ('highest point', max(V[:, 2].max(), n_[:, 2].max()), 3.75, .05), ('wheel', M['Wheels'][0][:, 2].max(), .458, .01), ('door leaf', np.ptp(M['DoorLeft'][0][:, 0]), LEAF, .02)):
            if abs(is_ - want) > may: say('sizes', f'{what} is {is_:.3f}, should be {want}')
        rim = {}
        for k, s in (('HeadCar', -1), ('MiddleCar', -1), ('MiddleCar', 1)): v = M[k][0]; v = v[np.abs(v[:, 0] - s*CUT) < 5e-4]; rim[k, s] = np.unique(np.round(np.stack([np.abs(v[:, 1]), v[:, 2]], 1), 4), axis=0)
        for k, q in rim.items():
            b = rim['HeadCar', -1]; miss = sum(np.abs(q - x).sum(1).min() > 5e-4 for x in b) + sum(np.abs(b - x).sum(1).min() > 5e-4 for x in q)
            if miss: say(k[0], f'its end at x = {k[1]*CUT} does not fit the next car: {miss} corners differ')
        for name in ('HeadCar', 'MiddleCar'):
            Q = P['cars'][name]; car = tree_of(M[name][0], M[name][2]); n, tree, _ = looks(name, M, mats, Q, say); looked += n
            for d in Q['doors'] if name == 'HeadCar' else Q['doors'][:4]:
                for how, a_, b_ in (('shut', 0, 0), ('pushed out', 1, 0), ('half open', 1, .5), ('open', 1, 1)):
                    hit = car.overlap(tree_of(moved(M[d['piece']][0], np.array(d['at']) + a_*np.array(d['out']) + b_*np.array(d['slide']), d['turn']), M[d['piece']][2]))
                    if hit: say(d['piece'], f"{how}, at {d['at']} of {name}: runs into the car at {np.round(M[name][0][M[name][2][hit[0][0]]].mean(0), 3).tolist()}"); break
            for d in Q['bogies']:
                for turn in (-4, 0, 4):
                    hit = car.overlap(tree_of(moved(M['Bogie'][0], d['at'], turn), M['Bogie'][2])) + car.overlap(tree_of(np.concatenate([moved(moved(M['Wheels'][0], (s*AXLE, 0, WHEEL)), d['at'], turn) for s in (1, -1)]), np.concatenate([M['Wheels'][2], M['Wheels'][2] + len(M['Wheels'][0])])))
                    if hit: say('Bogie', f"turned by {turn} under {name}: runs into the car at {np.round(M[name][0][M[name][2][hit[0][0]]].mean(0), 3).tolist()}"); break
            for s in Q['stand'] + Q['sit']:
                at = np.array(s['at']); q, _, j, far = tree.ray_cast(Vector(at + [0, 0, .25]), Vector((0, 0, -1)))
                if q is None or abs(q[2] - at[2]) > (.02 if s.get('kind') in (None, 'wheelchair') else .06): say(name, f"nothing under somebody at {s['at']} ({s.get('kind', 'stands')}), the next face is at z = {None if q is None else round(q[2], 3)}") if s.get('kind') != 'lean' else None
            for l in T[name]['lights']:
                q = car.ray_cast(Vector(l['at']) - Vector((0, 0, .02)), Vector((0, 0, 1)), .06)
                if q[0] is None or mats[M[name][3][q[2]]] != 'Lamp': say(name, f"no lamp at the light {l['at']}")
    print(f"{len(M)} pieces, {sum(len(m[2]) for m in M.values())} triangles, {len(mats)} materials, {len(pictures)} pictures, {size/1e6:.1f} MB; {looked} looks, {len(P['cars']['HeadCar']['doors'])} leaves moved in the head car")
    print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


main()
