"""The three kinds of houses of the village. Zero is the pavement at the middle of the front; x right along the front, y to the back.
How the sizes were found: README.md."""
import numpy as np
import mason as m, painted as P, blockhouse as b
import flats as F
from flats import Piece, fl, B1
ROUND, N = 'round', lambda k: []


def mirror(L):
    """The same pieces the other way round."""
    import copy
    out = []
    for x in L[::-1]:
        y = copy.copy(x)
        if not callable(x.cols): y.cols = [(k, -u) for k, u in x.cols][::-1]
        out.append(y)
    return out


def path(L, keep):
    """The outline of the pieces that `keep` picks, as one open line. L starts anywhere on the round."""
    n = len(L); ok = [keep(q) for q in L]; first = next(i for i in range(n) if ok[i] and not ok[i - 1]); out = []; i = first
    while ok[i % n] and i < first + n:
        x, a, e, _ = L[i % n]
        for q in ([a] if x is None or not x.bay else [a]) + [e]:
            if not out or np.hypot(out[-1][0] - q[0], out[-1][1] - q[1]) > 1e-4: out.append(q)
        i += 1
    return out


def dormers(L, free=()):
    """Round-headed roof windows over every piece without a raised wall."""
    for j, (x, a, e, _) in enumerate(L):
        if x is None or x.attic or j in free: continue
        l = b.wide(a, e); us = [u for _, u in x.cols(x.top) if callable(x.cols)] if callable(x.cols) else [u for _, u in x.cols]
        if len(us) == 3 and us[2] - us[0] < 6.6 and not x.bay: us = [-1.15, 1.15]
        if x.bay: us = [0.]
        us = [u for u in us if abs(u) < l/2 - .55]; us = [u for i, u in enumerate(us) if i == 0 or u - us[i - 1] > 1.6] if len(us) > 3 else us
        with P.side(a, e): [F.dormer(l/2 + u, fl(x.top + 1), x.out) for u in us]
        F.CHEEKS.extend(np.array(a) + (np.array(e) - a)/l*(l/2 + u + s*.775) for u in us for s in (-1, 1))


def lid(poly, z): P.deck(F.offs(poly, .12), z + .12, F.TAR, 'HeroRoof')


def upper(p, q, z0, z1, **k):
    """A plain wall over the lower roofs."""
    with P.side(p, q): F.field(b.wide(p, q), z0, z1, [], F.PLATE, [(0, b.wide(p, q), z1 - .7, .2, 1.5)])


def tan(x):
    """The walls behind the stone balconies are a little browner."""
    x.hue = np.array([.93, .89, .82]); return x


# --- the long house with a yard: front to the avenue, two wings behind ------------------------------------------------------------------------------------------------------------------------
def court():
    W, D, X, Y, T = 37.5, 54.4, 16.6, 20.4, 11.3; top = 10
    pair = lambda w=5.8, **k: Piece(w, [('w', -1.1), ('w', 1.1)], top=top, **{**dict(foot='great'), **k}); log = lambda w=6.5, **k: Piece(w, [('l', -1.38), ('l', 1.38)], out=.35, top=top, post=True, **{**dict(foot='great'), **k}); bal = lambda w=8.0, **k: tan(Piece(w, [('w', -2.2), ('b', 0.), ('w', 2.2)], top=top, **{**dict(foot='great'), **k}))
    tall = lambda: Piece(7.3, [('w', -1.2), ('w', 1.2)], out=.90, top=top + 1, foot='great', post=True, quoin=True)
    def low(k): return [F.door(4., 2.0, 3.6)] + [F.shop(4. + s*2.75, 1.4) for s in (-1, 1)] if k == 0 else F.column('w', 4. - 2.75, 1, top, ROUND) + F.column('W', 4., 1, top, ROUND) + F.column('w', 4. + 2.75, 1, top, ROUND)
    mid = lambda **k: tan(Piece(8.0, [('w', -2.75), ('b', 0.), ('w', 2.75)], out=.45, top=top + 1, attic=3, lid=7.0, low=low, **k))
    half = [bal(8.2), pair(5.6), log(), pair(5.9, quoin=True)]; front = mirror(half) + [tall(), mid(), tall()] + half
    side = lambda: [pair(5.9, foot=ROUND, quoin=True), log(foot=ROUND), pair(5.6, foot=ROUND), bal(7.4, foot=ROUND), pair(6.4, foot='great', out=.45, attic=2, post=True), bal(7.4, foot=ROUND), pair(5.6, foot=ROUND), log(foot=ROUND), pair(5.9, foot=ROUND, quoin=True)]
    end = lambda: [pair(6.4, foot=ROUND, quoin=True), Piece(8.0, [('b', -1.5), ('b', 1.5)], out=.45, top=top, foot=ROUND, attic=2, post=True), pair(6.4, foot=ROUND, quoin=True)]
    inner = lambda: [pair(5.8, foot='plain'), bal(7.4, foot='plain'), Piece(6.4, [('d', -1.42), ('l', 1.42)], top=top), bal(7.4, foot='plain'), pair(5.8, foot='plain')]
    back = [Piece(5.3, [('L', 0.)], top=top), *[Piece(7.3, [('w', -1.2), ('w', 1.2)], out=.45, top=top + 1, foot='plain', post=True)], mid(), *[Piece(7.3, [('w', -1.2), ('w', 1.2)], out=.45, top=top + 1, foot='plain', post=True)], Piece(5.3, [('L', 0.)], top=top)]
    Q = [(-W, 0.), (W, 0.), (W, D), (X, D), (X, Y), (-X, Y), (-X, D), (-W, D)]; faces = [(p, q, s) for p, q, s in zip(Q, Q[1:] + Q[:1], (front, side(), end(), inner(), back, inner(), end(), side()))]
    up, low_, L = F.build(faces, (5,), stone_foot=(0, 1, 2, 6, 7)); z, zt = fl(top + 1), fl(top + 2)
    hi = [q for q in L if q[0].top > top]; f, r = hi[:3], hi[3:]; fp, rp = path(f + [(Piece(1., top=0), (0, 0), (0, 0), 9)], lambda q: q[0].top > top), path(r + [(Piece(1., top=0), (0, 0), (0, 0), 9)], lambda q: q[0].top > top); loop = fp + rp
    i0, i1 = L.index(f[2]), L.index(r[0]); right, left = L[i0 + 1:i1], L[L.index(r[2]) + 1:] + L[:L.index(f[0])]
    for part in (right, left): F.crown([q for i, (x, a, e, _) in enumerate(part) for q in ([a, e])][:] if False else clean(part), z)
    lid(up, z); F.crown(loop, zt, True); lid(loop, zt)
    upper((T, 0.), (T, Y), z - .3, zt - .02); upper((-T, Y), (-T, 0.), z - .3, zt - .02)
    dormers(L); A = [(T, 0.), (W, 0.), (W, D), (X, D), (X, Y), (T, Y)]; F.steep(A, z, (5,)); F.steep([(-x, y) for x, y in A[::-1]], z, (5,)) if False else F.steep([(-T, Y), (-X, Y), (-X, D), (-W, D), (-W, 0.), (-T, 0.)], z, (5,)); F.steep([(-T, 0.), (T, 0.), (T, Y), (-T, Y)], zt)
    F.cupola(0., 3.1, zt + F.ATTIC + .35, foot=.2)
    F.core([(-W, .0), (W, .0), (W, D), (X, D), (X, Y), (-X, Y), (-X, D), (-W, D)], z - .8); F.core([(-T, 0.), (T, 0.), (T, Y), (-T, Y)], zt - .8, z - .9, 2.4)


def clean(part):
    out = []
    for x, a, e, *_ in part:
        for q in ([a, e] if x is not None else ARCS[a]):
            if not out or np.hypot(out[-1][0] - q[0], out[-1][1] - q[1]) > 1e-4: out.append(q)
    return out


ARCS = {}


# --- the corner houses: ends with round open corners, a great arch in the middle -------------------------------------------------------------------------------------------------------------------
def corner():
    x0, x1, x2, x3, y1, y2, y3, y4 = 42.9, 50.15, 42.4, 26.0, 7.4, 27.1, 35.0, 21.2; top = 9; G, T, TB, TY = 7.4, 13.6, 6.8, 10.6; ARCS.clear()
    pc = lambda w, cols, **k: Piece(w, cols, top=k.pop('top', top), **k)
    def gal(p, wide='L'):
        def cols(k): return [(wide, -1.5*p), (wide, -.5*p), (wide, .5*p), (wide, 1.5*p)] if k >= 7 else [('b', -1.5*p), ('w', -.53*p), ('w', .53*p), ('b', 1.5*p)] if k >= 4 else [('b', -1.5*p), ('b', 1.5*p)]
        return cols
    def gallery(w, p, wide='L'): return Piece(w, gal(p, wide), out=.45, top=top + 1, attic=2, lid=7.6, post=True, low=N, extra=(F.gate(w/2), F.slim(w/2 - 1.5*p, 1.75), F.slim(w/2 + 1.5*p, 1.75)))
    D_ = lambda: pc(6.2, [('w', -1.45), ('w', 1.45)], foot=ROUND, top=top + 1, quoin=False); C_ = lambda: pc(5.4, [('l', -1.33), ('l', 1.33)]); B_ = lambda: pc(9.2, [('W', -1.95), ('W', 1.95)], foot=ROUND, out=.45, attic=2, post=True); A_ = lambda: pc(14.7, [('w', -3.2), ('L', 0.), ('w', 3.2)], quoin=True)
    half = [D_(), C_(), B_(), A_()]; front = mirror(half) + [gallery(2*G, 3.59)] + half
    side = lambda: [pc(6.2, [('w', -1.1), ('w', 1.4)], foot=ROUND), pc(7.4, [('b', -1.45), ('b', 1.45)], foot=ROUND, out=.45, attic=2, post=True), pc(6.2, [('w', -1.4), ('w', 1.1)], foot=ROUND)]
    end = lambda: [pc(x2 - x3, [('w', -2.9), ('b', 0.), ('w', 2.9)], quoin=True)]; inner = lambda: [pc(y3 - y4, [('w', -4.7), ('b', -1.7), ('w', 1.2), ('w', 4.4)])]
    run = pc(x3 - TB, [('w', -7.2), ('L', -3.7), ('w', -.2), ('w', 2.6), ('d', 5.6), ('w', 8.3)]); back = [run, gallery(2*TB, 3.15, 'l'), *mirror([run])]
    turns = [((x0, 0.), (x1, y1), (x1, 0.)), ((x1, y2), (x2, y3), (x1, y3)), ((-x2, y3), (-x1, y2), (-x1, y3)), ((-x1, y1), (-x0, 0.), (-x1, 0.))]; arcs = [F.round_corner(p, q, k, top) for p, q, k in turns]; feet = []
    for (p, q, k), A in zip(turns, arcs): ARCS[tuple(A[0])] = A; s = np.r_[0, np.cumsum([b.wide(u, v) for u, v in zip(A, A[1:])])]; feet.append([tuple(np.interp(s[-1]*i/4, s, [v[j] for v in A]) for j in (0, 1)) for i in range(5)])
    t = [dict(arc=A, foot=f) for A, f in zip(arcs, feet)]
    faces = [((-x0, 0.), (x0, 0.), front), (*turns[0][:2], t[0]), ((x1, y1), (x1, y2), side()), (*turns[1][:2], t[1]), ((x2, y3), (x3, y3), end()), ((x3, y3), (x3, y4), inner()), ((x3, y4), (-x3, y4), back), ((-x3, y4), (-x3, y3), inner()), ((-x3, y3), (-x2, y3), end()), (*turns[2][:2], t[2]), ((-x1, y2), (-x1, y1), side()), (*turns[3][:2], t[3])]
    up, low_, L = F.build(faces, (5,), stone_foot=(0, 2, 4, 8, 10)); z, zt = fl(top + 1), fl(top + 2)
    hi = [i for i, q in enumerate(L) if q[0] is not None and q[0].top > top]; f, r = hi[:3], hi[3:]; loop = clean([L[i] for i in f]) + [(T, TY), (TB, TY)] + clean([L[i] for i in r]) + [(-TB, TY), (-T, TY)]
    F.crown(clean(L[f[-1] + 1:r[0]]), z); F.crown(clean(L[r[-1] + 1:] + L[:f[0]]), z); lid(up, z); F.crown(loop, zt, True); lid(loop, zt)
    for k in (L[f[1]], L[r[0]]): s = -1 if k[1][0] > 0 else 1; line = [(k[1][0] + s*.06, k[1][1]), (k[2][0] - s*.06, k[2][1])]; F.ledge(line, fl(7), .62, closed=False); F.ledge(line, fl(4) + .10, .45, closed=False)
    for s in (1, -1):
        for p, q in (((T, 0.), (T, TY)), ((T, TY), (TB, TY)), ((TB, TY), (TB, y4))): p, q = ((p, q) if s > 0 else ((-q[0], q[1]), (-p[0], p[1]))); upper(p, q, z - .3, zt - .02)
    dormers(L); A = [(T, 0.), *arcs[0][::4], *arcs[1][::4], (x3, y3), (x3, y4), (TB, y4), (TB, TY), (T, TY)]; n = len(A); F.steep(A, z, (n - 3, n - 2, n - 1)); F.steep([(-x, y) for x, y in A[::-1]], z, (0, 1, n - 1)); F.steep([(-T, 0.), (T, 0.), (T, TY), (TB, TY), (TB, y4), (-TB, y4), (-TB, TY), (-T, TY)], zt)
    for A_ in arcs:
        for i in (4, 12):
            p, q = np.array(A_[i - 2]), np.array(A_[i + 2])
            with P.side(tuple(p), tuple(q)): F.dormer(b.wide(p, q)/2, z, 0.)
    F.cupola(0., 4.3, zt + F.ATTIC + 1.3); F.core([(-x0, .0), (x0, .0), (x1, y1), (x1, y2), (x2, y3), (x3, y3), (x3, y4), (-x3, y4), (-x3, y3), (-x2, y3), (-x1, y2), (-x1, y1)], z - .8); F.core([(-TB, 0.), (TB, 0.), (TB, y4), (-TB, y4)], zt - .8, z - .9, 2.4)


# --- the towers ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def tower():
    W, D, top = 19.3, 25.04, 15; pc = lambda w, cols, **k: Piece(w, cols, top=top, **k)
    def under(w): return lambda k: [F.loggia(w/2, 1.9, 1, top=B1 - .95)] if k else [F.shop(w/2, 2.0)]
    bay = lambda **k: pc(5.4, [('W', 0.)], bay=True, low=under(5.4), **k); mid = pc(9.4, lambda k: [('l', -1.9), ('l', 1.9)] if k >= 12 else [('w', -1.75), ('w', 1.75)], out=.45, attic=2, lid=7.0, post=True, low=lambda k: [F.door(4.7, 2.0, 3.6), F.shop(1.7, 1.4), F.shop(7.7, 1.4)] if k == 0 else F.column('w', 4.7 - 2.6, 1, top) + F.column('w', 4.7, 1, top) + F.column('w', 4.7 + 2.6, 1, top))
    half = [pc(3.0, [('w', .1)]), bay(), pc(6.2, [('w', -1.1), ('k', 1.45)], quoin=True)]; front = mirror(half) + [mid] + half
    side = [pc(7.6, [('l', -.75), ('l', 2.0)], quoin=True), pc(3.0, [('b', 0.)]), bay(attic=2), pc(9.0, [('b', -2.6), ('w', 1.2)], quoin=True)]
    core = pc(10.6, [('l', -2.0), ('w', 2.0)], out=.45, attic=2, post=True); half = [pc(3.2, [('w', 0.)]), bay(), pc(5.4, [('b', -.3)], quoin=True)]; back = mirror(half) + [core] + half
    Q = [(-W, 0.), (W, 0.), (W, D), (-W, D)]; up, low_, L = F.build([(Q[0], Q[1], front), (Q[1], Q[2], side), (Q[2], Q[3], back), (Q[3], Q[0], mirror(side))], (6, 12, 14), stone_foot=(0, 1, 2, 3)); z = fl(top + 1)
    F.crown(up, z, True); lid(up, z); dormers(L); F.steep(Q, z); F.cupola(0., 3.1, z + F.ATTIC + 1.3); F.core(Q, z - .8)


KINDS = {'VillageCourt': court, 'VillageCorner': corner, 'VillageTower': tower}
RAIN = [(B1 - .3, 1.3), (fl(5) - .3, 1.3)] + [(fl(k) - .4, 1.7) for k in (10, 11, 12, 16)]


def build(name, parts=None):
    b.dress(F.PLATE, ((1., .40), (.965, .24), (1.035, .22), (.93, .07), (1.06, .07)), .014, 2012, .70); KINDS[name]()


def hull(name):
    h, p = m.hull_box, m.hull_prism; a = 4.2
    if name == 'VillageTower': h(-19.3, 19.3, 0., 25.04, -3., fl(16) + 3.5); h(-2.7, 2.7, .4, 5.8, fl(16), fl(16) + 12.3); [h(x - 2.7, x + 2.7, -1.1, 26.1, fl(2), fl(16)) for x in (-10.4, 10.4)]; h(-20.4, 20.4, 10.6 - .1, 16.1, fl(2), fl(16))
    elif name == 'VillageCourt':
        z = fl(11) + 3.5; h(-37.5, 37.5, -.4, 20.4, -3., z); h(-11.3, 11.3, -.9, 20.85, -3., fl(12) + 3.5)
        for s in (-1, 1): h(*sorted((s*16.6, s*37.5)), 20.3, 54.85, -3., z)
        h(-2.7, 2.7, .4, 5.8, fl(12), fl(12) + 12.3)
    else:
        z = fl(10) + 3.5; h(-42.9, 42.9, -.4, 21.2, -3., z); h(-13.6, 13.6, -.95, 10.6, -3., fl(11) + 3.5); h(-6.8, 6.8, 10.5, 21.6, -3., fl(11) + 3.5); h(-2.7, 2.7, 1.6, 7.0, fl(11), fl(11) + 12.3)
        for s in (-1, 1): h(*sorted((s*30., s*50.6)), 13.6, 20.9, -3., z)
        for s in (-1, 1): p([(s*x, y) for x, y in ((42.8, 0.), (48.1, 2.2), (50.15, 7.4), (50.15, 27.1), (48., 32.7), (42.4, 35.), (26., 35.), (26., 0.))][::s], -3., z)
