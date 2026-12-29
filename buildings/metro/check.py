"""Is Metro.glb good enough for the game, and does the station close?
nice blender -b --factory-startup --python-exit-code 1 -P metro/check.py -- <dir>/Metro.glb [station=metro/station.json] [eyes=0] [spoil=hole|twin|many|cut|light|door|name|end|spot]     ends with 1 if anything is wrong
spoil= breaks one thing in memory first, to show that the check sees it. at_once=4: how many processes share the looks. eyes=0 leaves out the looks from many places (most of the time), for trying the other tests; a run that counts has them.

Limits   triangles of each piece, 900,000 for the station, 10 materials, 60 MB, pictures 2048, no extensions.
Table    pieces.json tells the truth about the file; every lamp lies at its piece, has light and a colour.
Faces    look the way their corners look, have a size, none lies in the plane of another.
Joints   where two pieces meet, both cuts have the same corners.
Eyes     from many places in the station rays go out in all directions: each must meet a face that looks at the eye. A hole or a face seen from behind is a fault.
Doors    every opening in station.json is really open.
Riding   riding_check.py: ends of the tracks, where trains stop, spots where people wait and sit; the pieces that bend.

The check.py of another station calls main(conf) with its own numbers: `home` its folder, `bay` the piece that spoil= breaks, `joints`, `eyes` (from station.json to a list of places), `open` (boxes (low, high) through which one looks out of
the built part: doors and shafts), `flat` (beginnings of names that need nothing to bump into), `screens` (pieces that give light without a lamp), `known` (shared pieces that may be seen from behind, and why), `more` (what is special there: gets files, pieces, table, station and materials, gives back a list of (where, what is wrong)) and `spoils` ({name: function(pieces, table, station, materials)}, more ways for spoil=). It takes <Metro.glb>,<its own>.glb; the shared pieces are then only looked at as parts of the station."""
import sys, os, json, struct, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit'), HERE]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import check as kit, glb, riding_check

# (piece, end, piece, end, how much the second one lies higher, which part of the cut): their cuts must fit
JOINTS = [('NizamiBay', 1, 'NizamiBay', 0), ('NizamiEndEscalators', 1, 'NizamiBay', 0), ('NizamiBay', 1, 'NizamiEndPoet', 0), ('NizamiSide', 1, 'NizamiSide', 0), ('Track', 1, 'Track', 0), ('Tunnel', 1, 'Tunnel', 0), ('PlatformEdge', 1, 'PlatformEdge', 0), ('TrackWall', 1, 'TrackWall', 0), ('TrackWallStone', 1, 'TrackWallStone', 0),
          ('EscalatorMiddle', 1, 'EscalatorMiddle', 0), ('EscalatorFoot', 1, 'EscalatorMiddle', 0), ('EscalatorMiddle', 1, 'EscalatorHead', 0)]
TWO_SIDED = ('Glass',)


def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v['byteOffset']).reshape(-1, w)
    out = {}
    for node in doc['nodes']:
        L = [[] for _ in range(4)]; k = 0
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']; v, m = (get(a[x]).astype(float) for x in ('POSITION', 'NORMAL')); f = get(p['indices']).reshape(-1, 3).astype(int)
            for q, x in zip(L, (np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1), np.stack([m[:, 0], -m[:, 2], m[:, 1]], 1), f + k, np.full(len(f), p['material']))): q.append(x)
            k += len(v)
        out[node['name']] = [np.concatenate(x) for x in L]
    pictures = [(i['name'], *kit.measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]
    return out, [m['name'] for m in doc['materials']], pictures, doc, len(b)


def cut(P, x): q = np.unique(np.round(P[np.abs(P[:, 0] - x) < 2e-4][:, 1:], 3), axis=0); return q


def turned(P, e): a = math.radians(e.get('turn', 0)); c, s = math.cos(a), math.sin(a); return P@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [e['x'], e['y'], e['z']]


def twins(P, F, g, L, n, r):
    """Spots where another face lies in the same plane and looks the same way: they would flicker. (Where two bodies touch, their faces look at each other and nobody sees them.)"""
    tree = BVHTree.FromPolygons(P.tolist(), F.tolist()); u = g/L[:, None]; T = r.choice(len(F), n, p=L/L.sum()); a = np.sqrt(r.random(n)); b = r.random(n); q = P[F[T]]; C = q[:, 0]*(1 - a)[:, None] + q[:, 1]*(a*(1 - b))[:, None] + q[:, 2]*(a*b)[:, None]; bad = []
    for t, c in zip(T, C):
        m = u[t]; near = tree.find_nearest_range(Vector(c), .0004)
        for w, nn, i, d in near:
            if i == t or nn.dot(Vector(m)) < .9999 or set(F[i]) & set(F[t]): continue
            k = P[F[i]]; e = [np.cross(k[(j + 1) % 3] - k[j], c - k[j])@u[i] for j in range(3)]
            if min(e) > 1e-5 and not any(np.linalg.norm(P[x] - P[y]) < 1e-4 for x in F[i] for y in F[t]): bad.append((c, i)); break
    return bad


def eyes(doc):
    """Where people stand: hall, platforms, low hall, slope, upstairs, and in the tunnel's mouth."""
    out = []; D = {d['name']: d for d in doc['doors']}; a = D['platform']; t = D['escalators top']; f = D['escalators foot']; L = doc['length']
    out += [(x, y, 1.65) for x in np.arange(a['x'] + 1.2, a['x'] + 58, 7.7) for y in (-1.6, 1.9)]; out += [(x, s*7.6, 1.65) for x in np.arange(2., L, 12.3) for s in (-1, 1)]; out += [(x, s*10.5, .7) for x in (3., L/2, L - 3) for s in (-1, 1)]; out += [(a['x'] - 3., .8, 1.65), (f['x'] + 2, -1., 1.65)]
    for k in (.25, .5, .8): q = np.array([f['x'] - 5, 1.7])*(1 - k) + np.array([t['x'] + 4, t['z'] + 1.4])*k; out.append((q[0], 2.06, q[1]))
    out += [(t['x'] - d, y, t['z'] + 1.65) for d, y in ((3., 2.), (12., -5.), (18., 4.))]; return out


def through(eye, d, boxes, far):
    """Does the look from eye along d go through one of the boxes before `far`?"""
    for lo, hi in boxes:
        with np.errstate(divide='ignore', invalid='ignore'): a, b = (np.array(lo) - eye)/d, (np.array(hi) - eye)/d
        t0, t1 = np.nanmax(np.minimum(a, b)), np.nanmin(np.maximum(a, b))
        if t1 >= max(t0, 0) and t0 < far: return True
    return False


def shared_out(f, work, n):
    """f over the work in n processes at once, each with an even share; the results in order. A share whose process fails stops the check."""
    import pickle
    # the system kills the copy of a process that has done sums before (28 Dec 2026): there the same work goes one after the other.
    if sys.platform == 'darwin': yield f(work); return
    jobs = []
    for part in [q for q in (work[len(work)*i//n:len(work)*(i + 1)//n] for i in range(n)) if q]:
        r, w = os.pipe(); pid = os.fork()
        if not pid:
            os.close(r); code = 1
            try:
                with os.fdopen(w, 'wb') as g: pickle.dump(f(part), g)
                code = 0
            finally: os._exit(code)
        os.close(w); jobs.append((pid, r))
    for pid, r in jobs:
        with os.fdopen(r, 'rb') as g: b = g.read()
        if os.waitpid(pid, 0)[1] or not b: print('WRONG  a part of the looks failed'); sys.stdout.flush(); os._exit(1)
        yield pickle.loads(b)


def main(conf=None):
    c0 = dict(home=HERE, bay='NizamiBay', joints=JOINTS, eyes=eyes, open=[], flat=('NizamiPanel', 'NizamiPoet', 'Ad'), screens=(), more=None, spoils={}); c0.update(conf or {}); home = c0['home']
    a, o = glb.options(sys.argv); t0 = time.time(); files = a[0].split(','); parts = [read(f) for f in files]; M, mats, pictures, doc, size = parts[-1]; own = set(M); table = json.load(open(o.get('table', os.path.join(home, 'pieces.json')))); st = json.load(open(o.get('station', os.path.join(home, 'station.json'))))
    for (M2, mats2, *_), f in zip(parts[:-1], files[:-1]):          # shared pieces, with the materials counted on
        mine = len(mats); mats = mats + mats2; M = {**{k: v[:3] + [v[3] + mine] for k, v in M2.items() if k not in M}, **M}
    if len(files) > 1: table = table + [t for t in json.load(open(o.get('shared', os.path.join(HERE, 'pieces.json')))) if t['name'] not in {q['name'] for q in table}]
    ownmats = parts[-1][1]; wrong = []; say = lambda k, t: wrong.append(f'{k}: {t}'); r = np.random.default_rng(1); T = {t['name']: t for t in table}; how = o.get('spoil')
    if how:
        print('one thing spoiled on purpose:', how); q = M[c0['bay']]; P, N, F, m = q; big = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1)
        if how == 'hole': wide = (P[F][:, :, 2].min(1) > 1.6) & (big > .02); keep = np.ones(len(F), bool); keep[np.nonzero(wide)[0][:6]] = False; q[2], q[3] = F[keep], m[keep]
        if how == 'twin': k = np.argsort(big)[-40:]; n = len(P); q[0] = np.concatenate([P, P[F[k]].reshape(-1, 3) + [.013, .013, 0]*np.array([1])]); q[1] = np.concatenate([N, N[F[k]].reshape(-1, 3)]); q[2] = np.concatenate([F, n + np.arange(3*len(k)).reshape(-1, 3)]); q[3] = np.r_[m, m[k]]
        if how == 'many': q[2], q[3] = np.concatenate([F, F]), np.r_[m, m]
        if how == 'cut': e = np.isclose(P[:, 0], T[c0['bay']].get('length', P[:, 0].max()) if conf else P[:, 0].max()) & (P[:, 2] > 3); q[0] = P.copy(); q[0][e, 2] += .02
        if how == 'light': T[c0['bay']]['lights'][0]['at'][2] += 9
        if how == 'door': d = st['doors'][0]; w = math.radians(d['turn']); d['x'] += 3*abs(round(math.sin(w))); d['y'] += 3*abs(round(math.cos(w)))          # sideways, into the wall beside it
        if how == 'end': st['tracks'][0]['ends'][0]['x'] += .5
        if how == 'spot': w = st['waiting'][3]['at']; w[1] = st['tracks'][0]['platform']['edge'] - math.copysign(.3, st['tracks'][0]['platform']['edge'])
        if how in c0['spoils']: c0['spoils'][how](M, T, st, mats)
        elif how not in ('hole', 'twin', 'many', 'cut', 'light', 'door', 'name', 'end', 'spot'): sys.exit(f'spoil={how} is not known')
        if how == 'name': st['pieces'][5]['name'] = 'NizamiBuy' if conf is None else 'NoSuchPiece'
    # ---- limits and table
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for n, w, h in pictures:
        if max(w, h) > 2048 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say('file', 'extensions')
    if size > 60e6: say('file', 'too large')
    if len(ownmats) > 10: say('file', f'{len(ownmats)} materials')
    if set(M) & set(mats): say('file', f'a paint has the name of a piece: {set(M) & set(mats)}')
    lamps = 0
    for k, (P, N, F, m) in M.items():
        if k not in T or k not in own: continue
        t = T[k]; lo, hi = P.min(0), P.max(0); tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1)
        if len(F) > t['limit']: say(k, f"{len(F)} triangles, {t['limit']} allowed")
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if not np.isfinite(P).all() or (L < 1e-10).any(): say(k, f'{(L < 1e-10).sum()} triangles without a size')
        bad = ((g*N[F].sum(1)).sum(1) < 0).sum()
        if bad: say(k, f'{bad} triangles look against their corners')
        if 'length' in t and (lo[0] < -.05 or hi[0] > t['length'] + .75): say(k, f'does not lie between 0 and its length: {lo[0]:.3f} to {hi[0]:.3f}')
        if not t['hit'] and max(hi - lo) > 2.5 and t['size']['z'][0] > -.5 and t['size']['z'][1] > 1 and not k.startswith(tuple(c0['flat'])): say(k, 'large but nothing to bump into')
        for l in t['lights']:
            lamps += 1; q = np.array(l['at'])
            if (q < lo - .25).any() or (q > hi + .25).any(): say(k, f"a lamp lies outside its piece at {l['at']}")
            if not (0 < l['lumen'] < 20000 and 2200 <= l['warm'] <= 7500 and len(l['size']) == 2): say(k, f'odd lamp {l}')
        if t['lights'] and 'Lamp' not in t['materials'] and k != 'InfoScreen' and k not in c0['screens']: say(k, 'light without a lamp')
        tw = twins(P, F, g, np.maximum(L, 1e-12), 700, np.random.default_rng(sum(map(ord, k))))          # its own dice: a new piece must not change the result of another
        if len(tw) > 1: say(k, f'{len(tw)} of 700 spots have two faces in one plane, one at {np.round(tw[0][0], 3).tolist()} ({mats[m[tw[0][1]]]})')
    if conf is None:
        for k, t in riding_check.bends(M): say(k, t)
    for k, t in riding_check.station(M, st, mats): say(k, t)
    # ---- joints
    for A, ea, B, eb in c0['joints']:
        if A not in M or B not in M: say(A, f'joint with {B}: a piece is missing'); continue
        p, q = cut(M[A][0], T[A].get('length', 0)*ea), cut(M[B][0], T[B].get('length', 0)*eb)
        if 'rise' in T[A] and ea: p = p - [0, T[A]['rise']]
        if not len(p) or not len(q): say(A, f'joint with {B}: no corners in the cut'); continue
        far = lambda u, v: max(np.sort(np.hypot(*(v - c).T))[0] for c in u); 
        if conf: level = lambda u, v: np.array([c for c in u if not (((abs(v[:, 1] - c[1]) < .002) & (v[:, 0] < c[0])).any() and ((abs(v[:, 1] - c[1]) < .002) & (v[:, 0] > c[0])).any())]).reshape(-1, 2)          # an extra corner within a level edge does no harm
        if conf: far = lambda u, v, far=far: far(level(u, v), v) if len(level(u, v)) else 0.
        d = max(far(p, q), far(q, p))
        if d > .004: say(A, f'the cut does not fit {B}: {d*1000:.0f} mm off')
    # ---- the station
    used = {}; box = []
    for e in st['pieces']:
        if e['name'] not in M: say('station', f"no piece {e['name']}"); continue
        used[e['name']] = used.get(e['name'], 0) + 1; P = M[e['name']][0]; lo, hi = P.min(0), P.max(0); c = turned(np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]), e); box.append((c.min(0), c.max(0), e))
    steps = {d['step'] for d in st['escalators']}; total = sum(T[k]['triangles'] for k in set(used) | steps if k in T)
    laid = sum(T[k]['triangles']*n for k, n in used.items() if k in T)
    if total > 900000: say('station', f'{total} triangles in its pieces')
    if conf and laid > 900000: say('station', f'{laid} triangles as laid')
    n = 1500; i = np.arange(n) + .5; z = 1 - 2*i/n; q = np.sqrt(1 - z*z); w = i*2.399963; rays = np.stack([q*np.cos(w), q*np.sin(w), z], 1); REACH = 22.; shots = 0; D = {d['name']: d for d in st['doors']}; street = D['street']; faults = {}; gaps = c0['open']
    out = lambda p: conf is None and p[0] < street['x'] + .3 and p[2] > street['z'] - .5         # through the glass or the open door
    glass = [i for i, m in enumerate(mats) if m == 'Glass']
    if o.get('eyes') == '0': print('without the looks: this run does not count')
    def looks(places):
        """What the rays from these places meet that is wrong: {kind: [(eye, where)]}."""
        faults = {}; shots = 0
        for eye in places:
            eye = np.array(eye, float); V, F, W, k = [], [], [], 0; near = [e for lo, hi, e in box if (lo < eye + REACH + 26).all() and (hi > eye - REACH - 26).all()]
            for j, e in enumerate(near): P, N, f, m = M[e['name']]; keep = ~np.isin(m, glass); V.append(turned(P, e)); F.append(f[keep] + k); W.append(np.full(keep.sum(), j)); k += len(P)
            tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); W = np.concatenate(W); s = Vector(eye)
            for d in rays:
                p, nn, i_, far = tree.ray_cast(s, Vector(d)); shots += 1
                if p is None or nn.dot(Vector(d)) > 1e-4:          # rounding leaves cracks of a thousandth of a millimetre between faces: a fault must be there 0.01 mm to the side (per metre) too
                    beside = [tree.ray_cast(s, (Vector(d) + Vector(o)).normalized()) for o in ((1e-5, 7e-6, 0), (-7e-6, 1e-5, 4e-6), (-1e-5, -5e-6, 7e-6), (6e-6, -1e-5, -7e-6))]; good = [h for h in beside if h[0] is not None and h[1].dot(Vector(d)) <= 1e-4]
                    if len(good) > 2: p, nn, i_, far = good[0]
                if p is None:
                    if gaps and through(eye, d, gaps, 1e9): continue
                    if abs(d[0]) > .88 or (conf and abs(d[0]) > .8 and abs(d[2]) > .4): continue           # along the station, farther than we look: the next eye sees it
                    if conf is None and d[0] < -1e-6 and eye[2] > street['z'] and (street['x'] - eye[0])/d[0] < REACH: continue           # out to the street
                    faults.setdefault('hole', []).append((np.round(eye, 1).tolist(), np.round(d, 2).tolist()))
                elif nn.dot(Vector(d)) > 1e-4 and far < REACH and not out(p) and not (gaps and through(eye, d, gaps, far)): faults.setdefault('from behind: ' + near[W[i_]]['name'], []).append((np.round(eye, 1).tolist(), np.round(p, 2).tolist()))
        return faults, shots
    for f_, n_ in shared_out(looks, list(c0['eyes'](st)) if o.get('eyes') != '0' else [], int(o.get('at_once', 4))):
        shots += n_
        for k, L in f_.items(): faults.setdefault(k, []).extend(L)
    for k, L in faults.items():
        if k.startswith('from behind: ') and k[13:] in c0.get('known', {}): print(f'known  {len(L)} looks see {k[13:]} from behind: {c0["known"][k[13:]]}'); continue
        if len(L) > 1: say('station', f'{len(L)} looks meet a {k}, e.g. eye {L[0][0]} towards {L[0][1]}' if k == 'hole' else f'{len(L)} looks see a face {k}, e.g. eye {L[0][0]} at {L[0][1]}')
    # ---- doors: a person of 1.8 by 0.5 m walks through
    for d in st['doors']:
        c = np.array([d['x'], d['y'], d['z']]); u = np.array([math.cos(math.radians(d['turn'])), math.sin(math.radians(d['turn'])), 0]); v = np.array([-u[1], u[0], 0]); V, F, k = [], [], 0
        for lo, hi, e in box:
            if (lo < c + 9).all() and (hi > c - 9).all(): P, N, f, m = M[e['name']]; V.append(turned(P, e)); F.append(f + k); k += len(P)
        tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); hit = 0
        for y in np.linspace(-.46, .46, 9)*d['width']:
            for h in (.35, 1.1, 1.8, d['height'] - .12):
                if d['name'] != 'street' and not d.get('square') and h > 2 and abs(y) > d['width']*(.2 if h > 3 else .36): continue      # round at the top, or with cut corners
                hit += tree.ray_cast(Vector(c - u*.35 + v*y + [0, 0, h]), Vector(u), .7)[0] is not None
        if conf and all((lambda p: p is None or abs(p[2] - c[2]) > .06)(tree.ray_cast(Vector(c + u*q + [0, 0, .4]), Vector((0, 0, -1)), 1.)[0]) for q in (-.12, .12)): say('doors', f"{d['name']}: no floor on either side of its sill")
        if hit: say('doors', f"{d['name']} is not open: {hit} of 36 straight lines are stopped")
    if conf and st.get('waiting'): import walk_check; [say(*q) for q in walk_check.blocked(st, T)]
    if c0['more']: [say(*q) for q in c0['more'](files, M, T, st, mats)]
    print(f"{len(own)} pieces, {sum(len(M[k][2]) for k in own)} triangles in the file; {len(st['pieces'])} pieces stand in the station, {total} triangles in the {len(set(used) | steps)} kinds it uses" + (f', {laid} as laid' if conf else '') + f"; {len(ownmats)} materials, {len(pictures)} pictures, {size/1e6:.1f} MB, {lamps} kinds of lamp; {shots} looks, {time.time() - t0:.0f} s")
    print('\n'.join('WRONG  ' + w for w in wrong) if wrong else 'ALL GOOD'); sys.stdout.flush(); os._exit(1 if wrong else 0)


if __name__ == '__main__': main()
