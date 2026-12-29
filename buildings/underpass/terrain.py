"""The real ground of a net: how high the street is, where roads and houses are, how deep the passages lie and where each mouth finds room. Plain code, no Blender.

street.json (from the game): for each net `street` {point: [height over its lowest stair, slope to the east, slope to the north]}, `roads` [x1, y1, x2, y2, full width], `houses` [ring], metres from the first point.
Three underpasses lie outside the game's ground; they are laid flat and nothing is known about their roads."""
import json, os, copy
from itertools import chain
from math import sin, cos, tan, atan2, hypot, degrees, radians, sqrt, floor, ceil, pi
HERE = os.path.dirname(os.path.abspath(__file__)); STREET = json.load(open(os.path.join(HERE, 'street.json')))
ROAD, HOUSE = .6, .5            # a cutting stays this far from the edge of a road and from a house
REACH = 15.                     # a mouth moves at most this far from its place on the map
POST, WALL = .5, 2.64           # the posts stand this far before the street edge; half the width over the parapets, for a way 4.5 m wide
SKEW = .65                      # the walls round a stair stand on ground that is this even; the map program takes .8
UNDER = 3.6                     # the floor of a passage lies this far under the lowest street above it: 3.05 to the top of its ceiling, and the paving
HOLE = 2.35                     # half the width of the hole in the ground


class Site:
    def __init__(s, street, roads, houses, known=True, ground=None, free=()):
        s.street, s.roads, s.houses, s.known, s.at, s.ground = street, roads, houses, known, {}, ground; s.deep = 4.5            # how far the passages lie under the street, where nothing asks for more
        s.free = [(x, y, c, w, [int(r, 16) for r in rows]) for x, y, c, w, rows in free]
    def open(s, x, y):
        """May a stair come up at x, y? As the map program says; None where it says nothing."""
        for x0, y0, c, w, rows in s.free:
            i, j = floor((x - x0)/c), floor((y - y0)/c)
            # Between four spots all four have to be free: an edge may run between them.
            if 0 <= i < w - 1 and 0 <= j < len(rows) - 1: return all(rows[j + b] >> (w - 1 - i - a) & 1 for a in (0, 1) for b in (0, 1))
    def real(s, x, y):
        """The ground of the game at x, y, or None beside the piece of it we have."""
        if not s.ground: return None
        x0, y0, c, n, G = s.ground; u, v = (x - x0)/c, (y - y0)/c; i, j = floor(u), floor(v); u -= i; v -= j
        if not (0 <= i < n - 1 and 0 <= j and (j + 2)*n <= len(G)): return None
        k = j*n + i; return (G[k]*(1 - u) + G[k + 1]*u)*(1 - v) + (G[k + n]*(1 - u) + G[k + n + 1]*u)*v
    def height(s, i, x, y):
        """The ground at x, y; where we have none, seen from the point i: its own measured plane."""
        z = s.real(x, y)
        if z is not None: return z
        if i not in s.street: return 0.
        h, a, b = s.street[i]; return h + a*(x - s.at[i][0]) + b*(y - s.at[i][1])
    def field(s, x, y):
        """The ground at x, y; where we have none, between the measured points: the nearer one counts more."""
        z = s.real(x, y)
        if z is not None: return z
        W = [(1/(1 + (x - s.at[i][0])**2 + (y - s.at[i][1])**2), v[0]) for i, v in s.street.items()]; return sum(w*h for w, h in W)/sum(w for w, _ in W) if W else 0.


def site(net, title=None):
    q = STREET.get(net.get('id') or title); o = net['points'][0]; kx = 111320*cos(radians(o['lat'])); s = Site(q['street'], q['roads'], q['houses'], ground=q.get('ground'), free=q.get('free', ())) if q else Site({}, [], [], False)
    s.at = {p['id']: ((p['lon'] - o['lon'])*kx, (p['lat'] - o['lat'])*110574) for p in net['points']}; return s


# ---- plan geometry
def to_line(x, y, a, b, c, d):
    u, v = c - a, d - b; l = u*u + v*v; t = max(0., min(1., ((x - a)*u + (y - b)*v)/l)) if l else 0.; return hypot(x - a - t*u, y - b - t*v)


def cross(p, q, r, s):
    f = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0]); return f(p, q, r)*f(p, q, s) < 0 and f(r, s, p)*f(r, s, q) < 0


def within(x, y, ring):
    odd = False
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        if (b > y) != (d > y) and x < a + (y - b)/(d - b)*(c - a): odd = not odd
    return odd


def box_line(x0, x1, b, p, q):
    """The distance of the line p q from the rectangle x0..x1, -b..b, all in the axes of the rectangle."""
    out = lambda u, v: hypot(max(x0 - u, 0, u - x1), max(abs(v) - b, 0)); m = min(out(*p), out(*q)); C = ((x0, -b), (x1, -b), (x1, b), (x0, b))
    if m == 0 or cross(p, q, C[0], C[2]) or cross(p, q, C[1], C[3]): return 0.
    return min(m, *(to_line(*c, *p, *q) for c in C))


def touches(x, y, a, length, half, post, roads, houses):
    """What a cutting would touch, None: nothing. x, y: middle of its street edge, a: the way down. roads and houses: those near it."""
    c, s = cos(a), sin(a); f = lambda u, v: ((u - x)*c + (v - y)*s, -(u - x)*s + (v - y)*c)
    for r in roads:
        if box_line(-post, length, half, f(r[0], r[1]), f(r[2], r[3])) < r[4]/2 + ROAD: return 'road'
    for h in houses:
        if within(x + c*length/2, y + s*length/2, h) or any(box_line(-post, length, half, f(*p), f(*q)) < HOUSE for p, q in zip(h, h[1:] + h[:1])): return 'house'


def skew(S, i, x, y, a, length, half, z):
    """How far the ground at the corners of a cutting lies from its street edge."""
    c, s = cos(a), sin(a); return max(abs(S.height(i, x + c*u - s*v, y + s*u + c*v) - z) for u in (0, length) for v in (-half, half))


def shut(S, x, y, a, length, half):
    """Does a cutting, .3 m wider all round, meet a spot where the map program has no room for it? None: we were not told."""
    c, s = cos(a), sin(a); nu, nv = ceil((length + .6)/.5), ceil(2*(half + .02)/.5); told = False
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = -.3 + (length + .6)*i/nu, (half + .02)*(2*j/nv - 1); o = S.open(x + c*u - s*v, y + s*u + c*v)
            if o is False: return True
            told |= o is not None
    return False if told else None


def under(S, x, y, a, foot, low):
    """Is there earth over the covered steps that go down from the foot of a stair at x, y to the passage?"""
    import lay
    if S.field(x, y) < foot + UNDER - .8: return False
    for m in range(1, 60):
        z = foot - m*lay.RISE/lay.GO
        if S.field(x + cos(a)*m, y + sin(a)*m) < max(z, low) + UNDER - .4: return False
        if z <= low: return True
    return True


# ---- how deep
def step(z): return round(z/.15)*.15
def below(z): return floor(z/.15 + 1e-6)*.15


def floors(n, S):
    """Gives every point its height: a mouth the step nearest to its ground, all else 4.5 m or a little more under the street above it. What is joined by a way too short for the steps goes down with its neighbour."""
    import lay
    n.mouth = [i for i, p in n.P.items() if p[2] >= 0]; begin = {i: lay.spread(n, i)[0] for i in n.P}
    for i, p in n.P.items(): p[2] = step(S.height(i, p[0], p[1])) if i in n.mouth else below(S.field(p[0], p[1]) - S.deep)
    for a, b, *_ in n.L:
        for i, j in ((a, b), (b, a)):
            if j in n.mouth: n.P[i][2] = min(n.P[i][2], n.P[j][2] - lay.DEEP)
        # The street may dip between two points: the ceiling stays under it all the way.
        if a in n.mouth or b in n.mouth: continue
        p, q = n.P[a], n.P[b]; m = max(1, ceil(lay.far(p, q)/2)); least = min(S.field(p[0] + (q[0] - p[0])*t/m, p[1] + (q[1] - p[1])*t/m) for t in range(m + 1))
        for i in (a, b): n.P[i][2] = min(n.P[i][2], below(least - UNDER))
    for _ in range(len(n.P)):
        for k, (a, b, *_) in enumerate(n.L):
            if a in n.mouth or b in n.mouth: continue
            most = max(0, int((lay.far(n.P[a], n.P[b]) - begin[a][k] - begin[b][k] - 1.5)/lay.GO))*lay.RISE; low = min(n.P[a][2], n.P[b][2]) + most
            for i in (a, b): n.P[i][2] = min(n.P[i][2], low)
    for i, p in n.P.items(): p[2] = step(p[2])


def without_mouths(n):
    m = copy.deepcopy(n); m.wanted = [(i, next((j, w) for _, j, w in n.arms(i))) for i in n.mouth]; m.L = [l for l in m.L if not {l[0], l[1]} & set(n.mouth)]
    for i in n.mouth: m.P.pop(i)
    return m


# ---- where the mouths go
def choices(n, i, low, w, M, S, count, half=WALL, post=POST):
    """Every way the stairs of mouth i could lie that touches no road and no house, the best first: (cost, x, y, height, direction down, kind of cutting, width, bend or None).
    First along their own way, then turned: straight at the point below, or with a bend, along the street or along a house."""
    import lay
    A = n.P[low]; near = REACH + 14; roads = [r for r in S.roads if to_line(M[0], M[1], *r[:4]) < near + r[4]/2]; houses = [h for h in S.houses if within(M[0], M[1], h) or any(to_line(M[0], M[1], *p, *q) < near for p, q in zip(h, h[1:] + h[:1]))]
    own = atan2(A[1] - M[1], A[0] - M[0]); L = lay.far(A, M); lines = sorted((to_line(M[0], M[1], *r[:4]), atan2(r[3] - r[1], r[2] - r[0])) for r in roads)[:3] + sorted((to_line(M[0], M[1], *p, *q), atan2(q[1] - p[1], q[0] - p[0])) for h in houses for p, q in zip(h, h[1:] + h[:1]))[:1]
    turns = []
    for _, a in lines:
        for b in (a, a + pi):
            if all(lay.gap(b, c) > radians(8) for c in turns): turns.append(b)
    over = lambda x, y: 16.*any(cross((M[0], M[1]), (x, y), r[:2], r[2:4]) for r in roads); free = lambda x, y: S.open(x, y) if S.open(x, y) is not None else all(to_line(x, y, *r[:4]) >= r[4]/2 + ROAD for r in roads) and not any(within(x, y, h) for h in houses); C = []
    kinds = [(k, v, p) for k, p in zip(lay.CUTTINGS, (0, .5, 1, 2, 6, 7)) for v in (w, .8*w)]
    for t in range(-30, 31):
        x, y = M[0] - cos(own)*t*.5, M[1] - sin(own)*t*.5
        if t*.5 <= -L or not free(x, y): continue
        for k, v, p in kinds: C.append((abs(t)*.5 + over(x, y) + p + 2*(v < w), x, y, own, k, v, False))
    for u in range(-15, 16):
        for v_ in range(-15, 16):
            x, y = M[0] + u, M[1] + v_; d = hypot(u, v_)
            if d > REACH or not free(x, y): continue
            far = 15. + d + over(x, y); to = atan2(A[1] - y, A[0] - x)
            for k, v, p in kinds:
                C.append((far + p + 2*(v < w), x, y, to, k, v, False))
                for a in turns: C.append((far + p + 2*(v < w) + .5, x, y, a, k, v, True))
    C.sort(key=lambda c: c[0]); others = [lay.angle(A, n.P[j]) for _, j, _ in n.arms(low)]
    for cost, x, y, a, k, v, bent in C:
        z = step(S.height(i, x, y)); foot = z - 1.5*k[0]; T = lay.cutting(k); N = abs(foot - A[2])/lay.RISE*lay.GO; F = (x + cos(a)*T, y + sin(a)*T)
        if foot < A[2] - 1.51 or k[0] == 2 and A[2] > z - lay.DEEP + .01: continue
        if not bent:
            if (F[0] - A[0])*cos(a) + (F[1] - A[1])*sin(a) > -N - (lay.DOOR if A[3] == 'hall' else 0) or any(lay.gap(a + pi, o) < radians(lay.SHARP) for o in others): continue
        if S.known and skew(S, i, x, y, a, lay.opened(k), half*v/lay.W, z) > SKEW: count['skew'] = count.get('skew', 0) + 1; continue
        if S.known and not under(S, *F, a, foot, A[2]): count['skew'] = count.get('skew', 0) + 1; continue
        count['way'] += 1; hit = shut(S, x, y, a, lay.opened(k), half*v/lay.W); hit = touches(x, y, a, lay.opened(k), half*v/lay.W, post, roads, houses) if hit is None else 'road' if hit else None
        if hit: count[hit] += 1; continue
        bends = [None]
        if bent:
            bends = []
            for level, more in ((foot, 0.),) * (k[0] == 3) + ((A[2], N),) * (N > 0 or k[0] == 2):
                j = v/2
                for _ in range(5):
                    B = (F[0] + cos(a)*(j + more + .02), F[1] + sin(a)*(j + more + .02)); b = lay.gap(lay.angle(A, B), a + pi)
                    if b < radians(3) or b > radians(180 - lay.SHARP): break
                    if b < radians(94) and v < 6.5: j = v/2*tan(b/2); continue
                    q = lay.Net({'A': [*A[:2], 0, 'turn'], 'B': [*B, 0, 'turn'], 'M': [x, y, 0, 'street']}, [['A', 'B', 'passage', v], ['B', 'M', 'stairs', v]]); j = lay.spread(q, 'B')[0][1]
                if b < radians(3) or b > radians(180 - lay.SHARP) or lay.far(A, B) < j + (N if level != A[2] else 0) or any(lay.gap(lay.angle(A, B), o) < radians(lay.SHARP) for o in others): continue
                bends.append((*B, level))
            if not bends: continue
        for b in bends: yield cost, x, y, z, a, k, v, b


def room(t, points, later):
    """Are the ways at these points long enough for their joints, steps and cuttings? later: mouths of the same points that come after this one; their arms count already."""
    import lay
    q = copy.copy(t); q.P = {**t.P, **{i: M for i, _, M, _ in later}}; q.L = t.L + [[low, i, 'stairs', w] for i, low, _, w in later]; S = {}
    for i in points:
        for k, j, _ in t.arms(i):
            for e in (i, j):
                if e not in S: S[e] = lay.spread(q, e)[0]
            low, high = (j, i) if i in t.kind else (i, j); d = lay.far(t.P[i], t.P[j]) - S[i].get(k, 0) - S[j].get(k, 0); up = t.P[high][2] - t.P[low][2]
            if high in t.kind: d -= lay.cutting(t.kind[high]); up -= 1.5*t.kind[high][0]
            elif 'hall' in (t.P[i][3], t.P[j][3]): d = max(d, 0.)
            if d < abs(up)/lay.RISE*lay.GO*lay.LEAN - 1e-6: return False
    return True


def mouths(n, ways, S):
    """The mouths in their order; when one finds no room, once more with that one first."""
    best = None; order = list(ways.wanted)
    for _ in range(3):
        m = put(n, ways, S, order)
        if best is None or len(m.out) < len(best.out): best = m
        if all('road' in v for v in m.out.values()): break          # another order gives those no room either
        order = [q for q in order if q[0] in m.out] + [q for q in order if q[0] not in m.out]
    return best


def put(n, ways, S, order):
    """Puts the mouths into the net one after the other, each at the best place where nothing runs into anything. One for which there is none is left out: n.out says why."""
    import lay
    now = copy.copy(ways); now.out = {}; now.shift = {}; now.kind = {}; now.notes = list(ways.notes)
    for m, (i, (low, w)) in enumerate(order):
        M = n.P[i]; count = {'way': 0, 'road': 0, 'house': 0}; tried = looked = 0; later = [(j, l, n.P[j], v) for j, (l, v) in order[m + 1:] if l == low]
        for cost, x, y, z, a, k, v, b in chain(choices(now, i, low, w, M, S, count), choices(now, i, low, w, M, S, count, HOLE, 0.)):          # with parapets and posts clear of the road; if that fails at least the hole
            looked += 1
            if tried == 40 or looked == 1200: break
            t = copy.copy(now); t.P = {j: list(p) for j, p in now.P.items()}; t.L = [list(l) for l in now.L]; t.notes, t.moved, t.kind = [], {}, {**now.kind, i: k}; t.P[i] = [x, y, z, 'street']; foot = low
            if b: foot = i + '-bend'; t.P[foot] = [*b, 'turn']; t.L.append([low, foot, 'passage', v])
            t.L.append([foot, i, 'stairs', v])
            if not room(t, {low, foot}, later): continue
            tried += 1; out = lay.lay(t)
            if any('NOT' in q for q in t.notes) or lay.gaps(out) or lay.clashes(out): continue
            t.notes = now.notes; d = lay.far((x, y), M); t.shift = {**now.shift, i: (d, bool(b) or lay.gap(a, atan2(n.P[low][1] - M[1], n.P[low][0] - M[0])) > .02)}; now = t; break
        if i not in now.P: now.out[i] = 'a road or a house on every place' if count['way'] == count['road'] + count['house'] > 0 else 'every free place runs into the passages of the net' if tried else 'the way to every free place is too short for the stairs'; now.notes.append(f'{i}: left out, {now.out[i]}')
    used = {j for l in now.L for j in l[:2]}; now.P = {j: p for j, p in now.P.items() if j in used}; return now
