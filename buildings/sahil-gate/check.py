"""Is SahilHouse.glb good enough for the game? The checks are in kit/check.py, what only this building needs is here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/SahilHouse.glb [hit=<dir>/SahilHouseHit.glb] [measure=1] [own=1] [spoil=hall|swap|name|mirror|sign|porch|hit|shops|windows|balconies|foot]
own: only the checks of this file. spoil breaks the house in memory; then the check has to fail."""
import sys, os, json, struct
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from house import P as LINE, ZL, ZT, LOW, TALL, EAVE, DEEP, OUTWAY
check.LOW = .015          # the floor of the porches lies at .02
arg = sys.argv[sys.argv.index('--') + 1:]; OPT = dict(x.split('=', 1) for x in arg if '=' in x); path = [x for x in arg if '=' not in x][0]
HEIGHTS = {'all heights': (-1e9, 1e9), 'foot': (-3.3, -.5), 'shops': (1., 7.), 'flats': (10.5, 40.), 'roof edge': (44.5, 45.2)}; f = os.path.join(here, 'lines.json'); LINES = {k: v for k, v in json.load(open(f)).items() if k != 'box'} if os.path.exists(f) else {}
GATES = (('way in', (0., 0.), (1., 0.), (0., 1.)), ('way out', (41.5, 4.45 + OUTWAY), (0., 1.), (-1., 0.)))          # name, middle on the ground, along the wall, inwards
EYES = [(11. + x, 22. + y, z) for x, y, z in check.ring(62, 1.6, 24) + check.ring(110, 60., 12, .2)] + [(x, -7., 1.6) for x in (-15., -5., 5., 15., 25., 35.)] + [(49., y, 1.6) for y in (8., 20., 34., 44.)] + [(0., 2.5, 1.6), (39., 4.45 + OUTWAY, 1.6)]
EYES += [(x + 5.*np.cos(a), y + 5.*np.sin(a), z) for x, y in LINE[:4] for a in np.arange(0., 6.28, .26) for z in (1.6, 5.) if not (x + 5.*np.cos(a) < 42. and y + 5.*np.sin(a) > -.5)]          # close to every corner on the street: a slit between two walls is seen only from there


def hall(path):
    """Corners of the picture of the hall and where they lie in the picture (u, v, v downwards)."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); blob = b[28 + n:]; q = next(q for m in d['meshes'] for q in m['primitives'] if d['materials'][q['material']]['name'] == 'Hall')
    def get(k, w): a = d['accessors'][q['attributes'][k]]; v = d['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126; return np.frombuffer(blob, '<f4', a['count']*w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    p = get('POSITION', 3); return np.column_stack([p[:, 0], -p[:, 2], p[:, 1]]), get('TEXCOORD_0', 2).copy()


def more(say, P, F, M, names, N):
    bad = OPT.get('spoil'); at = lambda k: M == names.index(k); t = P[F]; c = t.mean(1); size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; keep = np.ones(len(F), bool); x, y, z = c.T
    if bad == 'foot': P = np.column_stack([P[:, :2], np.maximum(P[:, 2], 0.)])
    HP, HU = hall(path); HU[:, 0] = HU[:, 0] if bad != 'swap' else 1 - HU[:, 0]
    if bad == 'hall': keep &= ~(at('Hall') & (x > 30.))
    if bad == 'name': keep &= ~(at('Lamp') & (x > 30.) & (z > 3.8) & (z < 4.62) & (np.abs(y - 4.45 - OUTWAY) < 2.))
    if bad == 'sign': keep &= ~((np.abs(x - 3.2) < .3) & (y < -.25) & (y > -1.2) & (np.abs(z - 3.66) < .45))
    if bad == 'shops': keep &= ~(at('HeroPane') & (z < 7.6) & (y < 1.))
    if bad == 'windows': keep &= ~(at('HeroPane') & (x > 37.) & (z > ZL[4]) & (z < ZL[5]))
    if bad == 'balconies': keep &= ~(at('HeroStone') & (y < -.7) & (z > ZL[4] - .4) & (z < ZL[4] + .1))
    G = F[keep]; add = np.zeros((0, 3), int); Q = P
    if bad == 'porch': Q = np.vstack([P, [(-2.3, 3., 0.), (2.3, 3., 0.), (0., 3., 4.)]]); G = np.vstack([G, [[len(P), len(P) + 1, len(P) + 2]]])
    tree = BVHTree.FromPolygons([tuple(map(float, p)) for p in Q], [tuple(map(int, q)) for q in G]); hit = None
    if 'hit' in OPT:
        q, g, *_ = check.read(OPT['hit']); g = g if bad != 'hit' else np.vstack([g, [[0, 1, 2]]]); q = q if bad != 'hit' else np.vstack([[(39., 30., 0.), (39., 40., 0.), (39., 35., 6.)], q]); g = g if bad != 'hit' else np.vstack([g[:-1] + 3, [[0, 1, 2]]]); hit = BVHTree.FromPolygons([tuple(map(float, p)) for p in q], [tuple(map(int, k)) for k in g])
    for name, o, d, n in GATES:
        o, d, n = (np.array(v) for v in (o, d, n)); u, w = (c[:, :2] - o)@d, (c[:, :2] - o)@n; near = keep & (np.abs(u) < 2.4)
        rays = [(Vector((*(o + d*a - n*3.), h)), Vector((*n, 0.))) for a in np.linspace(-2.05, 2.05, 9) for h in (.15, .9, 1.7, 2.5, 3.4)]
        far = min((tree.ray_cast(p, r)[3] or 99.) - 3. for p, r in rays); say(DEEP - .15 < far < DEEP + .3, f'{name}: one walks {far:.2f} m deep under the house up to the doors, nothing stands in the way')
        if hit: h = min((hit.ray_cast(p, r)[3] or 99.) - 3. for p, r in rays); say(DEEP - .1 < h < DEEP + .1, f'{name}: the hit shape is open just as far, {h:.2f} m')
        s = float(size[near & at('Hall') & (N[:, :2]@-n > .99)].sum()); say(11.5 < s < 13., f'{name}: the hall behind the doors, {s:.1f} m2, looks to the street')
        e = np.abs((HP[:, :2] - o)@d) < 2.4; e &= np.abs((HP[:, :2] - o)@n - DEEP) < .5; hu, hx, hz = HU[e], (HP[e, :2] - o)@d, HP[e, 2]; half = 0. if name == 'way in' else .5
        say(e.sum() == 4 and np.abs(hu[:, 0] - half - .5*(hx > 0)).max() < .01 and np.abs(hu[:, 1] - (hz < 1.)).max() < .01, f'{name}: its own half of the picture, not mirrored')
        word = near & at('Lamp') & (z > 3.8) & (z < 4.62) & (np.abs(w) < .2); k = int(word.sum()); say(k > 150, f'{name}: SAHIL in red over the opening ({k} triangles)'); v = u*(-1 if bad == 'mirror' else 1); a, b = (v[word].min(), v[word].max()) if k else (0, 0); f = word & (N[:, :2]@-n > .9) & (z > 4.15); left, right = (float(size[f & q].sum()) for q in (v < a + .30, v > b - .20)); say(left > .012 and right < .004, f'{name}: it reads from left to right, S first and L last ({left:.3f} and {right:.3f} m2 of the letters in the upper corners)')
        k = int((keep & (np.abs(u - 3.2) < .3) & (w < -.25) & (w > -1.2) & (np.abs(z - 3.66) < .45)).sum()); say(k > 150, f'{name}: the round M beside it')
    lo = keep & at('HeroPane') & (z < 7.6); a, e = float(size[lo & (N[:, 1] < -.9) & (y < 1.)].sum()), float(size[lo & (N[:, 0] > .9) & (x > 40.)].sum()); say(a > 150 and e > 90, f'shop glass: {a:.0f} m2 to the avenue, {e:.0f} m2 to Hajibeyli street')
    for what, on, Z, g, least in (('avenue, south half', (y < 1.) & (N[:, 1] < -.9) & (x < 10.7), ZL, LOW, 7), ('avenue, north half', (y < 1.) & (N[:, 1] < -.9) & (x > 10.7), ZT, TALL, 6), ('Hajibeyli street', (x > 40.) & (N[:, 0] > .9), ZL, LOW, 11)): e = [int((keep & on & at('HeroPane') & (z > v) & (z < v + g)).sum()) for v in Z]; say(min(e) >= least, f'windows on every one of {len(Z)} floors, {what}: at least {min(e)//2}')
    e = [int((keep & at('HeroStone') & (y < -.7) & (np.abs(z - v + .15) < .25)).sum()) for v in ZL]; say(min(e) > 40, f'balconies to the avenue on {sum(v > 40 for v in e)} of {len(ZL)} floors')
    low = P[:, 2].min(); say(low < -3.1, f'goes down to {low:.2f} m'); top = P[:, 2].max(); say(47. < top < 49.6, f'{top:.1f} m to the top of the lift houses, cornice at {EAVE} m')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read(path); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; r = []; more(lambda ok, w, *_: (print('ok  ' if ok else 'FAIL', w), r.append(ok)), P, F, M, names, N); sys.stdout.flush(); sys.exit(0 if all(r) else 1)
    check.main(LINES, HEIGHTS, EYES, ((-19.6, 0., .1), (41.5, 47.4, 46.)), solid=('HeroStone', 'HeroRoof', 'HeroMetal', 'HeroPaint', 'Marble', 'HeroStep'), more=more, hull_slack=2.)
