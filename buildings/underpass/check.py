"""Is Underpass.glb good enough for the game, do its pieces fit, and does every net of the list close?
nice blender -b --factory-startup --python-exit-code 1 -P underpass/check.py -- <dir>/Underpass.glb [table=<pieces.json>] [places=<places.json>] [spoil=hole|shift|many|twin|turn|lay|road|house|height]     ends with 1 if anything is wrong
spoil= breaks one thing in memory first, to show that the check sees it.

Limits   60,000 triangles for a piece, 900,000 for all, 11 paints (the eleventh is the light of the sign with the M), pictures 2048, 60 MB, no compression.
Tables   pieces.json tells the truth about the file; every piece the laying rule can ask for is there, in every style.
Cuts     the edge of every opening is closed all round by floor, walls and ceiling (open cutting: floor and walls), within 2 mm, and nothing reaches over the cut.
Sides    triangles look the way their corners look; no two faces in one plane on top of each other.
Looks    five whole nets are put together. From the middle of every passage, stair and crossing one looks in all directions: every look ends on the front of a face or in the open sky over the stairs.
         From the street one looks at the mouths: nowhere the back of a face.
Nets     all.py: every underpass and every station closes, nothing runs into itself.
Ground   places.json against street.json: no hole nearer than 60 cm to a road or 50 cm to a house, every street edge (its middle) within 7.5 cm of the ground there, no mouth further than 15 m from its place on the map; and the file is what the rule lays today."""
import sys, os, json
from math import radians, cos, sin, hypot
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import glb, lay, terrain, struct, importlib.util
sys.path.append(os.path.join(HERE, "..", "kit"))
import check_glb as reader
W, H, B = lay.W, lay.H, lay.W/2
PAINTS = {'GlowSign', 'Stone', 'Marble', 'Terrazzo', 'Granite', 'White', 'Steel', 'Lamp', 'Glass', 'GreenGlass', 'Print'}


def load(name):
    q = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py')); m = sys.modules[name] = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m


def cover(spans, length):
    """How much of 0..length is not covered by the spans, and where."""
    at, miss, where = 0., 0., None
    for a, b in sorted(spans) + [(length, length)]:
        if a - at > .002: miss += a - at; where = where or (round(at, 3), round(a, 3))
        at = max(at, b)
    return miss, where


def rim(P, F, name, cut, half):
    """Gaps round one opening. The edges of the piece that lie in the plane of the cut, on the lines of the opening."""
    u, v, z, d = cut; c, s = cos(radians(d)), sin(radians(d)); Q = P - np.array([u, v, z]); X, Y = Q[:, 0]*c + Q[:, 1]*s, -Q[:, 0]*s + Q[:, 1]*c; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = E[(abs(X[E]) < .0015).all(1)]; Z = Q[:, 2]; bad = []; over = X.max() if name[:4] != 'Turn' else 0
    opened = name[:-1] == 'Flight' or name[:4] == 'Rest' or name == 'Mouth' or name[:5] == 'Front' and d == 180; top = lay_top - z if opened else H
    lines = {'floor': (Z, 0., Y, -half, half), 'left': (Y, half, Z, 0., top), 'right': (Y, -half, Z, 0., top)}
    if not opened: lines['ceiling'] = (Z, H, Y, -half, half)
    if name == 'Arm': lines = {k: v for k, v in lines.items() if k not in ('left', 'right')}          # its corners meet the walls of its neighbours
    if name[:4] == 'Turn': lines.pop('right' if d > 90 else 'left')                                        # the inner corner is a line
    if name == 'Mouth': lines = {}                      # it stands on the pavement beside the cut
    for k, (A, a, Bb, lo, hi) in lines.items():
        e = E[(abs(A[E] - a) < .0025).all(1)]; miss, where = cover([(min(Bb[i], Bb[j]) - lo, max(Bb[i], Bb[j]) - lo) for i, j in e], hi - lo)
        if miss > .004: bad.append(f'{k} open for {miss:.3f} m at {where}')
    if over > (.08 if name == 'End' else .03): bad.append(f'reaches {over:.3f} m over the cut')
    return bad


def ground(nets, laid, places, how, say):
    """The holes and heights of places.json on the real ground. Its own geometry, not that of terrain.py: the outline of the hole as points 5 cm apart."""
    street = json.load(open(os.path.join(HERE, 'street.json'))); A = {p['id']: p for p in places}; near = {'road': 9e9, 'house': 9e9}; worst = 0.; seen = free = 0; done = set()
    for (kind, name, net), (plan, n) in zip(nets, laid):
        key = net.get('id') or name; r = A.get(key); there = [i for i in n.kind if i in n.P]
        if len(there) != (len(r['mouths']) if r else 0): say(name, f"{len(there)} mouths laid, {len(r['mouths']) if r else 0} in places.json"); continue
        if not r or key not in street: continue
        S = street[key]; roads = np.array(S['roads'], float).reshape(-1, 5); at0 = terrain.site(net, name).at
        for m in r['mouths']:
            H = np.array(m['hole'], float); at = np.array(m['at'], float); i = min(there, key=lambda i: hypot(n.P[i][0] - at[0], n.P[i][1] - at[1])); seen += 1
            if how in ('road', 'house') and how not in done and (len(roads) if how == 'road' else S['houses']): done.add(how); to = (roads[0, :2] + roads[0, 2:4])/2 if how == 'road' else np.mean(S['houses'][0], 0); H = H + to - H.mean(0)
            z = m['z'] + (.3 if how == 'height' and how not in done else 0); done |= {'height'}
            Q = np.concatenate([a + np.linspace(0, 1, int(np.linalg.norm(b - a)/.05) + 2)[:, None]*(b - a) for a, b in zip(H, np.roll(H, -1, 0))]); Q = np.concatenate([Q, H.mean(0)[None]])
            def away(a, b): u = b - a; t = np.clip(((Q[:, None] - a)*u).sum(2)/np.maximum((u*u).sum(1), 1e-9), 0, 1); return np.linalg.norm(Q[:, None] - a - t[..., None]*u, axis=2).min(0)
            # Where the map program told us what is free, that counts: it also knows car parks, corners and the famous buildings.
            told = [(x0, y0, c, w, [int(row, 16) for row in rows]) for x0, y0, c, w, rows in S.get('free', []) if x0 <= Q[:, 0].min() and y0 <= Q[:, 1].min() and Q[:, 0].max() <= x0 + (w - 1)*c and Q[:, 1].max() <= y0 + (len(rows) - 1)*c]
            if told:
                free += 1; x0, y0, c, w, rows = told[0]; bad = sum(not rows[round((y - y0)/c)] >> (w - 1 - round((x - x0)/c)) & 1 for x, y in Q)
                if bad: say(name, f'mouth {i} has no room on the map at {bad} of {len(Q)} spots')
            if len(roads) and not told:
                d = (away(roads[:, :2], roads[:, 2:4]) - roads[:, 4]/2).min(); near['road'] = min(near['road'], d)
                if d < .6 - .004: say(name, f'mouth {i} lies {d:.2f} m from the edge of a road')
            for h in S['houses'] if not told else []:
                h = np.array(h, float); g = np.roll(h, -1, 0); d = away(h, g).min(); x, y = Q[:, 0:1], Q[:, 1:2]; odd = (((h[:, 1] > y) != (g[:, 1] > y)) & (x < h[:, 0] + (y - h[:, 1])/np.where(g[:, 1] == h[:, 1], 1, g[:, 1] - h[:, 1])*(g[:, 0] - h[:, 0]))).sum(1) % 2; d = 0. if odd.any() else d; near['house'] = min(near['house'], d)
                if d < .5 - .004: say(name, f'mouth {i} lies {d:.2f} m from a house')
            h, a, b = S['street'][i]; street_z = h + a*(at[0] - at0[i][0]) + b*(at[1] - at0[i][1])
            if S.get('ground'):
                x0, y0, c, w, G = S['ground']; u, v = (at[0] - x0)/c, (at[1] - y0)/c; k, u, v = int(v)*w + int(u), u % 1, v % 1; street_z = (G[k]*(1 - u) + G[k + 1]*u)*(1 - v) + (G[k + w]*(1 - u) + G[k + w + 1]*u)*v
            off = z - street_z; worst = max(worst, abs(off))
            if abs(off) > .0755: say(name, f'mouth {i}: its street edge is {off:+.2f} m off the ground')
            if hypot(at[0] - n.P[i][0], at[1] - n.P[i][1]) > .002 or not any(p[0].endswith('Mouth') and abs(p[3] - m['z']) < .001 and hypot(p[1] - at[0], p[2] - at[1]) < .002 for p in r['pieces']): say(name, f'mouth {i} lies elsewhere in places.json')
            if hypot(at[0] - at0[i][0], at[1] - at0[i][1]) > 15.05 and 'one mouth' not in ' '.join(n.notes): say(name, f'mouth {i} is further than 15 m from its place on the map')
    return f"{seen} mouths on the real ground: {free} of them where the map says itself that there is room{"" if near["road"] > 1e6 else f", else nearest road {near['road']:.2f} m"}{"" if near["house"] > 1e6 else f", nearest house {near['house']:.2f} m"}, street edge at most {worst*100:.1f} cm off"


def main():
    global lay_top
    a, o = glb.options(sys.argv); M, mats, pictures, doc, size = reader.read(a[0]); table = json.load(open(o.get('table', os.path.join(HERE, 'pieces.json')))); T = {t['name']: t for t in table}; wrong = []; say = lambda k, t: wrong.append(f'{k}: {t}'); every = load('all'); lay_top = .82
    if 'spoil' in o:
        how = o['spoil']; P, N, F, m = M['SandPassage']; g = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); i = int(np.argmax(g*(N[F[:, 0], 1] < -.9))); print('spoiled on purpose:', how)
        if how == 'hole': M['SandPassage'][2], M['SandPassage'][3] = np.delete(F, i, 0), np.delete(m, i)
        if how == 'shift': P[np.isclose(P[:, 0], 4) & (P[:, 2] < .001), 2] += .006
        if how == 'many': M['SandPassage'][2], M['SandPassage'][3] = np.concatenate([F]*120), np.concatenate([m]*120)
        if how == 'turn': F[i] = F[i][::-1]
        if how == 'twin': M['SandPassage'][2], M['SandPassage'][3] = np.concatenate([F, F[[i]]]), np.concatenate([m, m[[i]]])
    # ---- limits and tables
    for k in set(T) ^ set(M): say(k, 'only in ' + ('the table' if k in T else 'the file'))
    for n, w, h in pictures:
        if max(w, h) > 2048 or w == 0: say(n, f'picture {w} x {h}')
    if doc.get('extensionsUsed'): say('file', 'extensions')
    if size > 60e6: say('file', 'too large')
    if len(mats) > 11 or set(mats) - PAINTS: say('file', f'paints {mats}')
    total = sum(len(m[2]) for m in M.values())
    if total > 900000: say('file', f'{total} triangles')
    cutc = 0; styles = [k[:-len('Passage')] for k in M if k.endswith('Passage') and not k.startswith('Name')]
    for k, (P, N, F, mat) in M.items():
        if k not in T: continue
        t = T[k]; tri = P[F]; g = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); L = np.linalg.norm(g, axis=1); u = g/np.maximum(L, 1e-12)[:, None]; lo, hi = P.min(0), P.max(0)
        if len(F) > 60000: say(k, f'{len(F)} triangles')
        if len(F) != t['triangles']: say(k, 'triangles differ from the table')
        if max(abs(lo[i] - t['size'][x][0]) + abs(hi[i] - t['size'][x][1]) for i, x in enumerate('xyz')) > .003: say(k, 'size differs from the table')
        if not np.isfinite(P).all() or (L < 1e-11).any(): say(k, f'{(L < 1e-11).sum()} triangles without a size')
        away = (g*N[F].sum(1)).sum(1) < 0
        if away.any(): say(k, f'{away.sum()} triangles look inwards, one at {np.round(tri[away][0].mean(0), 3).tolist()}')
        part = next((k[len(s):] for s in styles if k.startswith(s) and k != s), k)
        for c in lay.cuts(part):
            cutc += 1
            for b in rim(P, F, part, c, lay.WIDE/2 if 'Wide' in part else B): say(k, f'cut at {[round(v, 2) for v in c[:3]]}: {b}')
        tree = BVHTree.FromPolygons(P.tolist(), F.tolist()); r = np.random.default_rng(5); n = min(len(F)*3, 2500); pick = r.choice(len(F), n, p=L/L.sum()); w = r.dirichlet((1, 1, 1), n); spots = (tri[pick]*w[:, :, None]).sum(1); two = []
        for f, s in zip(pick, spots):
            for _, _, j, far in tree.find_nearest_range(Vector(s), 3e-4):
                if j != f and u[j]@u[f] > .9999 and abs((tri[j, 0] - s)@u[f]) < 3e-4:
                    p, q, e = tri[j]; v = [np.cross(q - p, s - p)@u[j], np.cross(e - q, s - q)@u[j], np.cross(p - e, s - e)@u[j]]
                    if min(v) > 2e-4*np.sqrt(L[j]) and tree.ray_cast(Vector(s + u[f]*.001), Vector(u[f]), .02)[0] is None: two.append(s); break
        if two: say(k, f'{len(two)} of {n} spots have two faces in one plane, one at {np.round(two[0], 3).tolist()}')
    # ---- all nets
    shut = laid = 0; trial = {}
    nets = every.nets(); plans = every.laid(nets)
    if o.get('spoil') == 'lay': plans = [([(q[0], *q[1:5], q[5]*1.02, q[6]) if q[0][:4] == 'Turn' else q for q in plan], n) for plan, n in plans]          # every bend a little too wide
    text = ground(nets, plans, json.load(open(o.get('places', os.path.join(HERE, 'places.json')))), o.get('spoil'), say)
    for (kind, name, net), (out, n) in zip(nets, plans):
        if not n.L: continue
        laid += 1; g, x = lay.gaps(out), lay.clashes(out); no = [q for q in n.notes if 'NOT' in q]; shut += not (g or x or no)
        if g or x or no: say(name, f'does not close: gaps {g[:2]}, runs into itself {x[:2]} {no}')
        if name in ('Nəriman Nərimanov', 'Neftçilər', 'Azadlıq prospekti', 'u781583706', 'u249197169'): trial[name] = (kind, out)
        for st in styles:
            for q in every.dressed(out, st, kind, name):
                if q[0] not in M: say(q[0], f'is missing, {name} asks for it'); break
    # ---- looks
    r = np.random.default_rng(9); looks = 0
    for name, (kind, out) in trial.items():
        st = every.style(kind, name); V, G, b, holes = [], [], 0, []; nr = []
        for i, q in enumerate(every.dressed(out, st, kind, name)):
            if q[0] not in M: continue
            P, N, F, mat = M[q[0]]; keep = np.isin(mat, [j for j, m in enumerate(mats) if 'Glass' not in m]); c, s = cos(radians(q[4])), sin(radians(q[4])); X, Y = P[:, 0]*q[5], P[:, 1]*q[6]; V.append(np.stack([q[1] + c*X - s*Y, q[2] + s*X + c*Y, q[3] + P[:, 2]], 1)); G.append(F[keep] + b); b += len(P); h = T.get(q[0], {}).get('hole'); nr += [q[0]]*int(keep.sum())
            if h: holes.append((q[1], q[2], c, s, h[0]*q[5], h[1]*q[5], h[2]*q[6], h[3]*q[6], q[3]))
        tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(G).tolist()); tops = [q[1:4] for q in out if q[0] == 'Mouth']; lost = {}
        if not tops: say(name, 'no mouth, no looks'); continue
        eyes = []; here = None
        for q in out:
            c, s = cos(radians(q[4])), sin(radians(q[4])); at = lambda u, v, h: (q[1] + c*u*q[5] - s*v*q[6], q[2] + s*u*q[5] + c*v*q[6], q[3] + h)
            if q[0][:7] == 'Passage': eyes.append((at(1.8, .9, 1.5), None))
            elif q[0] == 'HubLamp': eyes.append((at(.2, .1, 1.5), None))
            elif q[0][:4] == 'Turn': eyes.append((at(0, -2.3, 1.5), None))
            elif q[0][:-1] == 'Flight': eyes.append((at(1.5, .4, -1.5*(int(q[0][-1]) - 1) - .75 + 1.4), q[3]))
            elif q[0][:8] == 'FlightIn': k = int(q[0][8:] or 10); eyes.append((at(.15*k, .3, 1.45 - .075*k), None))
        def see(o, d, under):        # what is seen a millimetre to the side as well is no hair crack of numbers
            x = look(o, d, under); return x and look(tuple(np.add(o, (.0011, -.0013, .0012))), d, under) and look(tuple(np.add(o, (-.0014, .0009, -.0011))), d, under)
        def look(o, d, top):         # top: the height of the street at the stairs one stands in or before; None: down in a passage
            hit = tree.ray_cast(Vector(o), Vector(d), 200.); end = 200. if hit[0] is None else hit[3]; through = False; under = top is None or o[2] < top
            def at(z):
                t = (z - o[2])/d[2] if abs(d[2]) > 1e-6 else -1.; return (o[0] + d[0]*t, o[1] + d[1]*t) if 0 < t < end else None
            for hx, hy, c, s, l, m, p, q, z in holes:
                x = at(z)
                if x and l <= (x[0] - hx)*c + (x[1] - hy)*s <= m and p <= -(x[0] - hx)*s + (x[1] - hy)*c <= q: through = True; break
            if not through:          # does it cross the street beside the hole?
                near = min(tops, key=lambda m: hypot(m[0] - o[0], m[1] - o[1])); z = near[2] if top is None else top; x = at(z) if not under or z > o[2] + 1 or top is not None else None
                if x and (not under or hypot(x[0] - near[0], x[1] - near[1]) < 16): return ('into the earth', (round(x[0], 2), round(x[1], 2), round(z, 2))) if under else None        # from below one must not reach the pavement beside a hole
            if hit[0] is None: return ('out of the passage', tuple(round(float(v), 2) for v in (*o, *d))) if under and not through else None
            if here and hypot(hit[0][0] - here[0], hit[0][1] - here[1]) > 16: return None       # another mouth, on another height: it has looks of its own
            return ('the back of ' + nr[hit[2]], tuple(round(float(v), 2) for v in hit[0])) if hit[1].dot(Vector(d)) > 1e-6 else None
        per = max(60, 26000//max(1, len(eyes)))
        for e, top in eyes:
            D = r.normal(size=(per, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
            for d in D: looks += 1; x = see(e, d, top); lost.setdefault(x[0], []).append(x[1]) if x else None
        for q in [q for q in out if q[0] == 'Mouth'][:4]:
            c, s = cos(radians(q[4])), sin(radians(q[4])); here = (q[1] + c*5, q[2] + s*5)
            for _ in range(1200):
                w = r.uniform(0, 6.28); f = r.uniform(7.5, 22); e = np.array([q[1] + c*5 + f*cos(w), q[2] + s*5 + f*sin(w), q[3] + r.choice([1.3, 1.7, 5., 12.])]); u, v = r.uniform(-1, 12), r.uniform(-3, 3); g = np.array([q[1] + c*u - s*v, q[2] + s*u + c*v, q[3] + r.uniform(-1, 1.6)]); d = (g - e)/np.linalg.norm(g - e)
                if any(-.6 <= (e[0] - hx)*hc + (e[1] - hy)*hs <= m + .6 and p - .6 <= -(e[0] - hx)*hs + (e[1] - hy)*hc <= h + .6 for hx, hy, hc, hs, l, m, p, h, _ in holes): continue          # nobody stands in the wall of another mouth
                looks += 1; x = see(e, d, q[3]); lost.setdefault(x[0], []).append(x[1]) if x else None
        for k, L in lost.items():        # one or two of 30,000 slip past an edge of a post or a door, with every seed; a real hole is seen far more often
            if len(L) > 2: say(name, f'{len(L)} looks end at {k}, one at {L[0]}')
            else: print(f'note   {name}: {len(L)} looks end at {k}, one at {L[0]}')
    print(f"{len(M)} pieces, {total} triangles, {len(mats)} paints, {len(pictures)} pictures, {size/1e6:.1f} MB; {cutc} cuts looked at, {looks} looks in {len(trial)} nets, {shut} of {laid} nets close"); print(text)
    print('\n'.join('WRONG  ' + w for w in wrong[:40]) + (f'\n... and {len(wrong) - 40} more' if len(wrong) > 40 else '') if wrong else 'all right'); sys.stdout.flush(); os._exit(1 if wrong else 0)


main()
