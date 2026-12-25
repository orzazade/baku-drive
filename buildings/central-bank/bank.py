"""Folded gold front, two black towers set at 45 degrees, the pointed back, the canopy with the name, steps, the terrace round the back."""
import numpy as np
import mason, shape
import curtain as cw, lattice, letters
from curtain import unit
from shape import u as U, w as W2, other
from slats import beams

GOLD, PALE, BLACK, INK, STONE, GREY = (.64, .44, .25), (.72, .52, .33), (.066, .074, .088), (.012, .014, .018), (.105, .105, .112), (.56, .57, .57)
UP = np.array([0, 0, 1.]); P3 = lambda p, z: np.array([p[0], p[1], z], float); mirror = lambda p, q, s: (p, q) if s > 0 else (other(q), other(p))


def slab(p, z0, z1, mat, tone): p = [tuple(map(float, q)) for q in p]; cw.slab(p if mason.area(p) > 0 else p[::-1], z0, z1, mat, tone)


class Plan:
    """A flat upright wall on the ground line from p to q; outside lies to the right of the way from p to q."""
    def __init__(s, p, q): s.p, s.q = np.array(p, float), np.array(q, float); s.long = np.linalg.norm(s.q - s.p); s.t = (s.q - s.p)/s.long; s.n = np.array([s.t[1], -s.t[0]]); s.n3 = np.append(s.n, 0); s.t3 = np.append(s.t, 0); s.face = lattice.Face(lambda a, z: np.stack([*(s.p[:, None] + s.t[:, None]*np.ravel(a)), np.ravel(z)], -1).reshape(*np.shape(a), 3), s.n3)
    def at(s, a, z, o=0.): return np.append(s.p + s.t*a + s.n*o, z)
    def wall(s, a0, a1, z0, z1, o=0.): return cw.flat_wall([s.at(a0, z0, o), s.at(a1, z0, o), s.at(a1, z1, o), s.at(a0, z1, o)], s.n3)


def gold(p, q, cols, top, row0=0, foot=shape.FLOOR, windows=(), open_=(), cap=True, lift=0.):
    """A wall of gold panes. The rows with even numbers are the windows, those between hide the floors. windows: columns that can open, each second row; open_: (column, row) that stand open."""
    w = Plan(p, q); A = np.linspace(0, w.long, cols + 1); first = shape.line(0, 40); Z = first[(first > foot + .3) & (first < top - 1.2)]; Z = np.concatenate([[foot], Z, [top]]); num = np.concatenate([[-1 if foot < 2.3 else int(round((Z[1] - shape.FIRST)/shape.ROW)) - 1], np.round((Z[1:-1] - shape.FIRST)/shape.ROW)]).astype(int); r = cw.rng; n = len(Z) - 1
    room = (num % 2 == 0) & (np.arange(n) < n - 1); tick = r.random((cols, n)); light = tick < .035
    for j in np.nonzero(room & (r.random(n) < .55))[0]: a = r.integers(-1, cols - 1); light[max(a, 0):a + r.integers(2, 7), j] = True
    shut = np.array([[(i, int(num[j])) in open_ for j in range(n)] for i in range(cols)]); wash = r.normal(size=(cols, n))
    def cell(i, j, c): pale = light[i, j]; k = (i*5 + j*11 + (tick[i, j]*97).astype(int)); return np.where(room[j], np.where(pale, 14 + k % 10, np.where(tick[i, j] > .985, 20, k % 14)), 24 + k % 8)
    skip = (lambda a, z: shut[np.clip((a/w.long*cols).astype(int), 0, cols - 1), np.clip(np.searchsorted(Z, z) - 1, 0, n - 1)]) if shut.any() else None
    lattice.panes(w.face, A, Z[:-1], Z[1:], tilt=.0011, bow=.0020, even=.035, skip=skip, cell=cell, pick=lambda i, j: 1 + .03*wash[i, j])
    lattice.uprights(w.face, A[1:-1], Z[:-1], Z[1:], .062, .035, .07, tone=GOLD); lattice.ledges(w.face, A, Z[1:-1], .062, .042, .07, tone=GOLD, skip=(lambda a, z: np.zeros(np.shape(a), bool)) if cols == 1 else None, ends=cols == 1)
    a, b = .04, w.long - .04; lattice.sheet(np.stack([[w.at(x, z, -.13) for x in (a, b)] for z in (foot, top - .1)]), w.n3, 'Dark', INK)
    for i in range(cols):
        for j in range(n):
            if shut[i, j]: cw.vent(w.wall(0, w.long, Z[j], Z[j + 1]), A[i] + .03, A[i + 1] - .03, Z[j] + .03, Z[j + 1] - .03, r.uniform(.10, .30))
            elif room[j] and i in windows:                      # the dark rubber round a window that can open
                a0, a1, z0, z1 = A[i] + .055, A[i + 1] - .055, Z[j] + .055, Z[j + 1] - .055; o = .012
                beams([w.at(a0, z0, o), w.at(a0, z1, o)], [w.at(a1, z0, o), w.at(a1, z1, o)], UP, w.n3, (-.022, .022), (-.03, .03), 'Frame', (.22, .115, .045)); beams([w.at(a0, z0 + .022, o), w.at(a1, z0 + .022, o)], [w.at(a0, z1 - .022, o), w.at(a1, z1 - .022, o)], w.t3, w.n3, (-.022, .022), (-.03, .028), 'Frame', (.22, .115, .045))
    if cap: beams([w.at(-.02, top + lift, 0)], [w.at(w.long + .02, top + lift, 0)], UP, w.n3, (-.10, .035), (-.30, .075), 'Frame', PALE)
    return w


def post(p, n, z0, z1, wide=.15, tone=PALE):
    """The bright post on a sharp corner: a square bar that looks along n."""
    n = np.append(unit(np.asarray(n, float)), 0); e = np.array([-n[1], n[0], 0]); beams([P3(p, z0)], [P3(p, z1)], e, n, (-wide, wide), (-.22, .06), 'Frame', tone)


def black(p, q, z0, z1, cols, strip=None, holes=(), low=False, seed=0):
    """A wall of black glass plates, half as wide and high as the gold panes. strip: (from, to) of the narrow gold window that runs from the ground to the roof. holes: stretches (a0, a1, z0) that stay free above z0."""
    w = Plan(p, q); lines = np.concatenate([shape.line(-1, 27), shape.line(-1, 27) + shape.ROW/2]); lines.sort(); Z = lines[(lines > z0 + .25) & (lines < z1 - .3)]; Z = np.concatenate([[z0], Z, [z1]]); parts = [(0., w.long, cols)] if strip is None else [(0., strip[0], strip[2]), (strip[1], w.long, strip[3])]
    for a0, a1, n in parts:
        A = np.linspace(a0, a1, n + 1); skip = (lambda a, z: np.any([(a > h0) & (a < h1) & (z > hz) for h0, h1, hz in holes], axis=0)) if holes else None
        F = lattice.Face(lambda a, z: w.face.at(a, z), w.n3); lattice.panels(F, A, Z[:-1], Z[1:], 'Black', BLACK, .014, .035, .0013, 0., 2.4) if skip is None else _some(F, A, Z, skip)
    cut = [(0., w.long, z0, z1)] if not holes else _around(w.long, z0, z1, holes)
    for a0, a1, b0, b1 in cut: lattice.sheet(np.stack([[w.at(x, z, -.055) for x in (max(a0, .03), min(a1, w.long - .03))] for z in (b0, b1 - .04)]), w.n3, 'Dark', (.050, .054, .058))
    if strip:
        s0, s1 = strip[:2]; Q = shape.line(-1, 27); Q = np.concatenate([[max(z0, .05)], Q[(Q > .35) & (Q < z1 - 1.2)], [z1 - .28]]); r = cw.rng; pick = r.random(len(Q)); lattice.panes(w.face, np.array([s0 + .02, s1 - .02]), Q[:-1], Q[1:], tilt=.001, even=.05, back=-.02, cell=lambda i, j, c: np.where(pick[j] < .3, 14 + j % 8, 24 + j % 8))
        beams([w.at(s0, Q[0]), w.at(s1, Q[0])], [w.at(s0, Q[-1]), w.at(s1, Q[-1])], w.t3, w.n3, (-.05, .05), (-.06, .07), 'Frame', PALE); beams([w.at(s0 + .05, z) for z in Q[1:]], [w.at(s1 - .05, z) for z in Q[1:]], UP, w.n3, (-.035, .035), (-.05, .055), 'Frame', PALE)
    return w


def _some(F, A, Z, skip):
    for a0, a1 in zip(A[:-1], A[1:]):
        k = ~skip(np.full(len(Z) - 1, (a0 + a1)/2), (Z[:-1] + Z[1:])/2)
        if k.any(): m = k.nonzero()[0]; lattice.panels(F, np.array([a0, a1]), Z[:-1][m], Z[1:][m], 'Black', BLACK, .014, .035, .0013, 0., 2.4)


def _around(long, z0, z1, holes):
    """What is left of a wall round holes that reach up to its top."""
    out, a = [], 0.
    for h0, h1, hz in sorted(holes):
        if h0 > a: out.append((a, h0, z0, z1))
        if hz > z0: out.append((h0, h1, z0, hz))
        a = h1
    return out + ([(a, long, z0, z1)] if a < long else [])


def tower(s):
    """One black tower. Its two outer sides carry a gold strip; the inner side shows a dark groove and a raised box on the roof."""
    f, o, n, b = shape.F, shape.O, shape.N, shape.B; T = shape.TOWER; k = shape.SIDE; m = k/13.; half = (k - .94)/12; outer = (5*half, 5*half + .94, 5, 7); back = (5*half, 5*half + .94, 5, 7)
    flip = lambda t: t if s > 0 else (k - t[1], k - t[0], t[3], t[2]); run = lambda p, q: mirror(p, q, s)
    near = flip(outer); black(*run(f, o), -3., T, 12, near); black(*run(o, b), -3., T, 12, flip(back))
    # inner sides: only what is free, beside the wing and above the roofs
    g0, g1 = 4*m, 6*m; low = shape.WING - .8; up = shape.MAIN - .8
    for t0, t1, z0, cols in ((0., 3*m, -3., 3), (3*m, g0, low, 1), (g1, 12*m, low, 6), (12*m, k, up, 1)): black(*run(f + W2*t1, f + W2*t0), z0, T, cols)
    w = Plan(*run(f + W2*g1, f + W2*g0)); L = w.long; beams([w.at(x, low) for x in (.01, L - .01)], [w.at(x, T - .02) for x in (.01, L - .01)], w.t3, w.n3, (-.05, .05), (-.12, .02), 'Black', np.array(BLACK)*.8); cw.niche(w.wall(0, L, low, T - .02), .0, L, low, T - .02, .55, 'Dark', (.020, .023, .028), 0.)
    for t0, t1, z0, cols in ((0., 2*m, -3., 2), (2*m, k, up, 11)):          # the side to the back, from the back corner inwards
        black(*run(b - U*t0, b - U*t1), z0, T, cols)
    for c, n2, z0 in ((f + W2*3*m, -U, -3.), (f + W2*12*m, -U, up), (b - U*2*m, W2, -3.)): c, n2 = (c, n2) if s > 0 else (other(c), other(n2)); e = np.array([-n2[1], n2[0]]); beams([P3(c, z0)], [P3(c, T - .02)], np.append(e, 0), np.append(n2, 0), (-.03, .03), (-.10, .006), 'Black', np.array(BLACK)*.8)
    q = [f + W2*x + U*y for x, y in ((g0 - .1, .5), (g0 - .1, .85), (g1 + .1, .85), (g1 + .1, .5))]; slab(q if s > 0 else [other(x) for x in q], T - .53, T - .035, 'White', np.array(GREY)*.7)
    # corners, roof, its edge, the box
    for c in (f, o, b, n): z0 = -3. if c is not n else up; d = c - (f + b)/2; c = c if s > 0 else other(c); d = d if s > 0 else other(d); d = unit(d); e = np.array([-d[1], d[0]]); beams([P3(c - d*.03, z0)], [P3(c - d*.03, T - .02)], np.append(e, 0), np.append(d, 0), (-.045, .045), (-.05, .035), 'Black', np.array(BLACK)*.8)
    ring = np.array([f, o, b, n]) if s > 0 else np.array([other(x) for x in (n, b, o, f)]); q = _in(ring, .22)
    for i in range(4): j = (i + 1) % 4; t = unit(q[j] - q[i]); lattice.sheet(np.stack([[P3(q[i], h), P3(q[j], h)] for h in (T - .5, T - .02)]), np.array([-t[1], t[0], 0]), 'White', np.array(GREY)*.7)
    cw.top(ring + (ring.mean(0) - ring)*.03, T - .45, 'Stone', np.array(STONE)*1.6); edge(ring, T)
    t0, t1 = ((3.0, 6.3) if s > 0 else (4.35, 6.3)); q = np.array([f + W2*t0 - U*.10, f + W2*t0 + U*2.6, f + W2*t1 + U*2.6, f + W2*t1 - U*.10]); q = q if s > 0 else np.array([other(x) for x in q[::-1]]); slab(q, T - .5, T + .62, 'Black', np.array(BLACK)*.75); edge(q, T + .66, .10)


def edge(ring, z, over=.14):
    """The thin dark metal edge round a roof: four slabs with mitred corners."""
    c = ring.mean(0); d = ring - c; k = np.linalg.norm(d[0]); out, inn = c + d*(1 + over/k*1.2), c + d*(1 - .40/k*1.4)
    for i in range(4): j = (i + 1) % 4; slab([out[i], out[j], inn[j], inn[i]], z - .06, z + .10, 'Frame', (.045, .05, .06))


def body():
    S = shape; A, J, E, K, L, W, G = S.A, S.J, S.E, S.K, S.L, S.W, S.G; o = other
    gold(o(J), J, 7, S.WING, windows=(1, 5), open_={(5, 18), (5, 14), (1, 12), (5, 8)})
    for s in (1, -1):
        m = lambda p, q: mirror(p, q, s); gold(*m(J, A), 5, S.WING, lift=.006 + .003*s); gold(*m(A, E), 5, S.WING, lift=-.006 + .003*s, open_=() if s > 0 else {(1, 12), (1, 8)}); gold(*m(W, G), 16, S.MAIN, lift=.004*s)
        post(A if s > 0 else o(A), (0, -1), S.FLOOR, S.WING + .03, .16); post(E if s > 0 else o(E), U if s > 0 else o(U), S.FLOOR, S.WING + .03, .08); post(J if s > 0 else o(J), (0, -1), S.FLOOR, S.WING + .02, .05, GOLD)
        gold(*m(K, L), 2, S.MAIN, lift=.006, foot=S.WING - .8); post(K if s > 0 else o(K), (.38*s, -.92), S.WING - .8, S.MAIN + .03, .07)
        # the groove between wing and tower: a black end wall, a dark plate, one narrow row of gold panes
        gap = float((S.F - E)@U); e1 = E + W2*.55; p, q = m(E - U*.02, e1 - U*.02); black(p, q, -3., S.WING, 1); r0, r1 = e1, e1 + U*gap*.45; black(*m(r0, r1), -3., S.WING, 1); gold(*m(r1, e1 + U*gap), 1, S.WING, cap=False); q = np.array([E - U*.3 + W2*.02, E + U*(gap - .01) + W2*.45, E + U*(gap - .01) + W2*.9, E - U*.3 + W2*.9]); q = np.array([e1 - U*.05 - W2*.12, e1 + U*(gap + .05) - W2*.12, e1 + U*(gap + .05) + W2*.5, e1 - U*.05 + W2*.5]); slab(q if s > 0 else [o(x) for x in q], S.WING - .35, S.WING + .06, 'Frame', np.array(GOLD)*.8)
        q = np.array([E - U*.12 + W2*.10, E + U*(gap + .04) + W2*.10, E + U*(gap + .04) + W2*.75, E - U*.12 + W2*.75]); slab(q if s > 0 else [o(x) for x in q], -3., S.FLOOR + .04, 'Black', np.array(BLACK)*.7)
        for c in (e1, r1, e1 + U*(gap - .02)): c = c if s > 0 else o(c); beams([P3(c, -3.)], [P3(c, S.WING - .05)], np.append(U, 0), np.append(W2, 0), (-.045, .045), (-.045, .045), 'Black', np.array(BLACK)*.8)
        # black granite foot under the glass
        for p, q in ((J, A), (A, E), (W, G)): foot(*m(p, q))
    foot(o(J), J); gold(o(K), K, 12, S.MAIN, foot=S.WING - .8); post(G, (0, 1), S.FLOOR, S.MAIN + .03, .14)
    # the roofs, with a low wall behind the edge
    lo, hi = S.WING - .55, S.MAIN - .55; I = lambda p, d: np.asarray(p) + np.asarray(d); f = [o(J), J, A, E, S.F + W2*2., L + U*.4, K, o(K), o(L + U*.4), o(S.F + W2*2.), o(E), o(A)]; cw.top(_in(f, .06), lo, 'Stone', np.array(STONE)*1.9)
    m = [o(K), K, L + U*.4, S.F + U*2.5 + W2*6., W, G, o(W), o(S.F + U*2.5 + W2*6.), o(L + U*.4)]; cw.top(_in(m, .06), hi, 'Stone', np.array(STONE)*2.1)
    for q, z, sides in ((f, S.WING, (0, 1, 2, 3, 9, 10, 11)), (m, S.MAIN, (0, 1, 3, 4, 5, 6, 8))):
        q = np.array(q); inner = _in(q, .24); inn2 = _in(q, .10)
        for i in sides: j = (i + 1) % len(q); a, b = inner[i], inner[j]; g = np.array([q[j] - q[i]])[0]; t = unit(g); nn = np.array([-t[1], t[0]]); lattice.sheet(np.stack([[P3(a, h), P3(b, h)] for h in (z - .60, z - .06)]), np.append(nn, 0), 'White', np.array(GREY)*.7)
    roof()


def _in(p, d): return cw.inset(np.asarray(p, float), d)


def foot(p, q):
    w = Plan(p, q); up = .004*np.sign(w.t[1] + .1); z = shape.FLOOR; cw.plate([w.at(-.02, -3., .02), w.at(w.long + .02, -3., .02), w.at(w.long + .02, z, .02), w.at(-.02, z, .02)], w.n3, 'Stone', np.array(STONE)*.7); beams([w.at(-.03, z + up, 0)], [w.at(w.long + .03, z + up, 0)], UP, w.n3, (-.12, .05), (-.25, .10), 'Black', BLACK)


def dish(x, y, z, r, turn, tip=.62, mast=1.1):
    """A round aerial on a post: a shallow bowl of 24 sides with a back."""
    a = np.linspace(0, 2*np.pi, 25); f = np.array([np.cos(turn)*np.cos(tip), np.sin(turn)*np.cos(tip), np.sin(tip)]); e = unit(np.cross(UP, f)); g = np.cross(f, e); c = np.array([x, y, z + mast + r*.55]); R = np.array([0., .4, .75, 1.]); B = [c + f*(.22*r*(t*t - .5)) + (np.cos(a)[:, None]*e + np.sin(a)[:, None]*g)*r*t for t in R[1:]]; mid = c - f*.11*r
    for sgn, off in ((1, 0.), (-1, -.05)):
        V = [np.tile(mid + f*off, (25, 1))] + [b + f*off for b in B]
        for i in range(3): Q = np.stack([V[i][:-1], V[i][1:], V[i + 1][1:], V[i + 1][:-1]], 1); Q = Q if i else Q[:, [0, 2, 3]]; n = np.tile(f*sgn, (Q.shape[0]*Q.shape[1], 1)); T = np.array([[0, 1, 2]] if not i else [[0, 1, 2], [0, 2, 3]]); cw.lay('White', Q.reshape(-1, 3), n, (T[None] + (np.arange(len(Q))*Q.shape[1])[:, None, None]).reshape(-1, 3), np.zeros((len(n), 2)), (.74, .73, .70) if sgn > 0 else (.5, .5, .49))
    p, q = B[-1], B[-1] - f*.05; Q = np.stack([p[:-1], p[1:], q[1:], q[:-1]], 1); n = np.repeat(unit((p[:-1] + p[1:])/2 - c - f*.11*r), 4, 0); cw.lay('White', Q.reshape(-1, 3), n, mason.quads(24), np.zeros((96, 2)), (.6, .6, .58))
    beams([(x, y, z - .05)], [c - f*.14*r], e, np.cross(e, unit(c - f*.14*r - np.array([x, y, z]))), (-.07, .07), (-.07, .07), 'White', GREY); h = c + f*r*.75; beams([mid + f*.02], [h], e, g, (-.02, .02), (-.02, .02), 'White', GREY); beams([h - f*.02], [h + f*.16], e, g, (-.07, .07), (-.07, .07), 'White', np.array(GREY)*.6)


def roof():
    T = shape.TOWER; M = shape.MAIN - .55; c = (shape.F + shape.B)/2; box = lambda x, y, a, b, z0, z1, t=GREY: slab([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)], z0, z1, 'White', t)
    dish(c[0] + .6, c[1] - .6, T - .45, 1.35, -1.25); dish(2.2, -3.6, M, 1.25, -1.9, mast=2.0)
    for i in (0, 1): p = shape.F + W2*(4.1 + i*1.1) + U*1.3; box(*p, .20, .20, T + .5, T + 1.75, (.16, .16, .17)); q = [p + np.array(d)*.42 for d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; slab(q, T + 1.95, T + 2.05, 'Frame', (.10, .10, .11)); beams([(*p, T + 1.7)], [(*p, T + 1.97)], np.append(U, 0), np.append(W2, 0), (-.05, .05), (-.05, .05), 'Frame', (.10, .10, .11))
    p = other(c) + [.5, -.8]; beams([(*p, T - .5)], [(*p, T + 5.6)], (1., 0, 0), (0, 1., 0), (-.045, .045), (-.045, .045), 'White', GREY)
    for x, y, a, b, h in ((9.6, -4.9, 1.1, .5, 1.5), (7.2, -2.4, .9, .5, 1.3), (-8.8, -4.6, 1.2, .6, 1.4), (-3.5, -9.5, 3.2, 1.9, 1.5), (4.6, -11.2, 1.6, 1.0, 1.2)): box(x, y, a, b, M - .05, M + h)
    p, q = np.array([6.4, .2]), np.array([1.9, 4.7]); t = unit(q - p); n = np.array([t[1], -t[0]]); slab([p - n*.45, q - n*.45, q + n*.45, p + n*.45], M + .35, M + 1.15, 'White', (.72, .72, .70))
    for s in (.1, .5, .9): r = p + (q - p)*s; box(*r, .12, .12, M - .05, M + .4, np.array(GREY)*.7)


def canopy():
    """The black roof over the way in: a square corner that points at the street, with the name on both sides."""
    A = shape.A - [.32, 0]; nose = np.array([0., A[1] - A[0]]); L = np.linalg.norm(nose - A); z0, z1 = shape.SOFFIT, shape.HEAD
    body = [other(A) + W2*-0., nose, A, shape.J - [.1, -.1], other(shape.J - [.1, -.1])]; q = np.array(body); inn = q.copy(); inn[0] += [.03, .02]; inn[1] += [0, .045]; inn[2] += [-.03, .02]; slab(inn, z0 + .02, z1 - .05, 'Dark', INK)
    for s in (-1, 1):
        w = Plan(other(A), nose) if s < 0 else Plan(nose, A); k = 9; X = np.linspace(.02, L - .02, k + 1); lattice.panels(w.face, X, np.array([z0]), np.array([z1 - .12]), 'Black', np.array(BLACK)*.42, .010, .03, .0012); beams([w.at(0, z1 - .04 + .004*s)], [w.at(L, z1 - .04 + .004*s)], UP, w.n3, (-.07, .07), (-.40, .07), 'Black', np.array(BLACK)*(.6 if s > 0 else .62))
        beams([w.at(.03, z0 + .003*s)], [w.at(L - .01, z0 + .003*s)], UP, w.n3, (-.03, .05), (-.16, .010), 'Black', np.array(BLACK)*.40)
        mason.here.append((np.append(w.p, 0), w.t3, w.n3)); a, b = (1.0, L - 1.1); _spaced('MƏRKƏZİ BANKI', a, b, 8.42, .62, .035, .04, 'Letter', GOLDLEAF); _spaced('AZƏRBAYCAN RESPUBLİKASININ', a, b, 9.32, .25, .035, .025, 'Letter', GOLDLEAF); mason.here.pop()
    beams([(*nose, z0 + .01)], [(*nose, z1 - .10)], (1., 0, 0), (0, -1., 0), (-.03, .03), (-.10, .012), 'Black', np.array(BLACK)*.42)
    c = np.array(_in([other(A), nose, A, shape.J, other(shape.J)], .25))
    for x, y in [(x, y) for x in np.arange(-6., 6.1, 2.) for y in np.arange(-31., -20., 2.) if abs(x) + abs(y + 24.) < 7.6 + .5*(y > -24)]: q = [(x + .13*np.cos(t), y + .13*np.sin(t), z0 - .012) for t in np.linspace(0, 2*np.pi, 9)[:-1]]; slab([p[:2] for p in q], z0 - .02, z0 + .06, 'White', (.85, .80, .70))


GOLDLEAF = (.62, .40, .15)


def _spaced(text, u0, u1, z, high, d, out, mat, tone):
    """The letters one by one, with air between them as on the house."""
    n = len(text); size = [letters.GLYPH[c][0]*high*1.08 if c != ' ' else high*.55 for c in text]; air = (u1 - u0 - sum(size))/(n - 1); x = u0
    for c, b in zip(text, size):
        if c != ' ': letters.writing(c, x, x + b, z, high, d, out, mat, tone)
        x += b + air


def porch():
    """Under the canopy: the black gate with its doors, gold glass beside it, two pillars; the landing and twelve steps."""
    f, z0, z1 = -24.8, shape.FLOOR, shape.SOFFIT + .1; X = 2.32; back = shape.J[1] + .3; cw_ = np.array(BLACK)*.4
    # the gate: two cheeks, a deep head, the wall with the doors
    for s in (-1, 1): x0, x1 = sorted((s*X, s*(X - .42))); slab([(x0, f), (x1, f), (x1, f + 1.6), (x0, f + 1.6)], z0 - .3, z1, 'Black', cw_)
    slab([(-X + .42, f + .10), (X - .42, f + .10), (X - .42, f + 1.6), (-X + .42, f + 1.6)], 5.55, z1, 'Black', cw_*1.1); slab([(-X + .42, f + .75), (X - .42, f + .75), (X - .42, f + 1.6), (-X + .42, f + 1.6)], 4.40, 5.55, 'Black', cw_*.8)
    for s in (-1, 1): x0, x1 = sorted((s*(X - .42), s*1.22)); slab([(x0, f + .75), (x1, f + .75), (x1, f + 1.6), (x0, f + 1.6)], z0 - .3, 4.40, 'Black', cw_*.85)
    w = Plan((-1.22, f + .95), (1.22, f + .95)); lattice.panes(w.face, np.linspace(0, 2.44, 3), np.array([z0 + .05]), np.array([4.36]), tone=(.55, .55, .55), cell=lambda i, j, c: np.where(i == 0, 24, 20)); lattice.sheet(np.stack([[w.at(a, z, -.1) for a in (0., 2.44)] for z in (z0 - .1, 4.45)]), w.n3, 'Dark', INK)
    beams([w.at(a, z0) for a in (.045, 1.22, 2.395)], [w.at(a, 4.40) for a in (.045, 1.22, 2.395)], w.t3, w.n3, (-.045, .045), (-.05, .06), 'Frame', PALE); beams([w.at(.09, 4.355), w.at(.09, z0 + .08), w.at(1.265, 4.355), w.at(1.265, z0 + .08)], [w.at(1.175, 4.355), w.at(1.175, z0 + .08), w.at(2.35, 4.355), w.at(2.35, z0 + .08)], UP, w.n3, (-.045, .045), (-.05, .055), 'Frame', PALE)
    beams([w.at(a, 2.6, .12) for a in (1.05, 1.39)], [w.at(a, 3.7, .12) for a in (1.05, 1.39)], w.t3, w.n3, (-.02, .02), (-.02, .02), 'Frame', PALE)
    # gold glass in two folds back to the wall
    for s in (1, -1):
        P = [np.array([X, f + .35]), np.array([X + 1.5, f + 1.85]), np.array([X + 1.5, back])]
        for k in (0, 1): a, b = mirror(P[k], P[k + 1], s); L = np.linalg.norm(b - a); w = Plan(a, b); Z = np.array([z0 + .0, 4.21, 6.12, z1]); n = 2 if k == 0 else 3; A = np.linspace(0, L, n + 1); lattice.panes(w.face, A, Z[:-1], Z[1:], even=.05, cell=lambda i, j, c: np.where((i + j) % 3 == 0, 21, 24 + (i + j) % 8)); lattice.uprights(w.face, A[1:-1], Z[:-1], Z[1:], .07, .04, .06, tone=PALE); lattice.ledges(w.face, A, Z[1:-1], .08, .05, .06, tone=PALE); lattice.sheet(np.stack([[w.at(t, z, -.1) for t in (.03, L - .03)] for z in (z0 - .1, z1)]), w.n3, 'Dark', INK)
        q = P[1] if s > 0 else other(P[1]); post(q, (s*.92, -.38), z0 - .1, z1, .07); c = np.array([s*4.95, f + .35]); slab([c + d for d in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], z0 - .2, z1, 'Black', np.array(BLACK)*.6)
    # landing and steps between two cheeks, their ends under the wings
    y0 = -27.6; H = 9.55; n = 12; h = z0/n; t = .33; cut = shape.A[1] + .15; land = [(-H, y0), (H, y0), (H, -23.95), tuple(shape.J + [.0, .1]), tuple(other(shape.J) + [.0, .1]), (-H, -23.95)]; slab(land, -3., z0, 'Stone', np.array(STONE)*1.15)
    for i in range(1, n): y = y0 - t*i; slab([(-H, y), (H, y), (H, y + t + .02), (-H, y + t + .02)], -3., z0 - h*i, 'Stone', np.array(STONE)*(1.15 + .05*(i % 2)))
    end = y0 - t*(n - 1) - .35
    for s in (-1, 1): x0, x1 = sorted((s*(H + .01), s*(H + .60))); slab([(x0, end), (x1, end), (x1, -24.62), (x0, -24.62)], -3., z0 + .22, 'Stone', np.array(STONE)*.8); slab([(x0 - .04, end - .04), (x1 + .04, end - .04), (x1 + .04, -24.60), (x0 - .04, -24.60)], z0 + .22, z0 + .32, 'Black', BLACK)
    x = np.array([-3.4, 3.4])
    for a in x: P = [(a, y0 + .3, z0), (a, end + .2, .02)]; up = [np.array(p) + UP*.95 for p in P]; d = unit(up[1] - up[0]); beams([up[0]], [up[1]], (1., 0, 0), np.cross((1., 0, 0), d), (-.03, .03), (-.03, .03), 'Frame', PALE); beams([np.array(P[0])*(1 - s) + np.array(P[1])*s + UP*-.2 for s in (.03, .35, .66, .96)], [np.array(P[0])*(1 - s) + np.array(P[1])*s + UP*.93 for s in (.03, .35, .66, .96)], (1., 0, 0), (0, 1., 0), (-.022, .022), (-.022, .022), 'Frame', PALE)


def yard():
    """The low terrace over the garage, round the back, with a wall and a fence. The photographs show only that nothing here stands higher than about two metres."""
    z = shape.DECK; o = other; S = shape; ring = [(-34., -3.2), tuple(o(S.O) + [.0, 9.77]), tuple(o(S.B - U*.8)), tuple(o(S.W - W2*1.2)), tuple(S.W - W2*1.2), tuple(S.B - U*.8), tuple(S.O + [0, 9.77]), (34., -3.2), (34., 26.), (-34., 26.)]
    right = [(12.8, -3.2), (34., -3.2), (34., 26.), (0., 26.), (0., 7.)]; right = [(11.0, -3.2), (34., -3.2), (34., 26.), (0., 26.), (0., 7.8)]
    for q in (right, [o(p) for p in right[::-1]]): cw.top(q, z, 'Stone', np.array(STONE)*2.2)
    P = [np.array(p, float) for p in ((-34., -3.2), (-34., 26.), (34., 26.), (34., -3.2))]
    runs = [(np.array([-11.2, -3.2]), P[0]), (P[0], P[1]), (P[1], P[2]), (P[2], P[3]), (P[3], np.array([11.2, -3.2]))]
    for a, b in runs:
        w = Plan(b, a); L = w.long; e0, e1 = (0. if abs(b[0]) < 30 else -.0), L; cw.plate([w.at(0, -3.), w.at(L, -3.), w.at(L, z + .3), w.at(0, z + .3)], w.n3, 'Stone', np.array(STONE)*1.5); g0, g1 = (.3 if abs(b[0]) > 12 else .02), L - (.3 if abs(a[0]) > 12 else .02); lattice.sheet(np.stack([[w.at(t, h, -.3) for t in (g0, g1)] for h in (z - .1, z + .3)]), -w.n3, 'Stone', np.array(STONE)*1.4)
        k = max(2, int(L/2.4)); X = np.linspace(.15, L - .15, k + 1); X = X[1:] if abs(b[0]) > 30 else X; beams([w.at(x, z + .38, -.15) for x in X], [w.at(x, z + 1.35, -.15) for x in X], w.t3, w.n3, (-.03, .03), (-.03, .03), 'Frame', (.05, .055, .06))
        for h in (z + .62, z + .95, z + 1.36): beams([w.at(.15, h, -.15)], [w.at(L - .15, h, -.15)], UP, w.n3, (-.022, .022), (-.022, .022), 'Frame', (.05, .055, .06))
    r = np.array(P); R = np.array([(-34.06, -3.26), (-34.06, 26.06), (34.06, 26.06), (34.06, -3.26)]); I = np.array([(-33.66, -2.86), (-33.66, 25.66), (33.66, 25.66), (33.66, -2.86)]); q = [(0, 1), (1, 2), (2, 3)]
    for i, j in q: slab([R[i], I[i], I[j], R[j]], z + .30, z + .40, 'Black', np.array(BLACK)*1.1)
    for s in (1, -1): p = [(11.2, -3.26), (34.06, -3.26), (33.66, -2.86), (11.2, -2.86)]; slab(p if s > 0 else [o(x) for x in p], z + .30, z + .40, 'Black', np.array(BLACK)*1.1)


def build():
    body(); tower(1); tower(-1); canopy(); porch(); yard()


def hull():
    S = shape; o = other; h = mason.hull_prism; T = np.array([S.F, S.O, S.B, S.N])
    h(T, -3., S.TOWER); h([o(p) for p in T], -3., S.TOWER); h([S.A, S.E, S.E + W2*7., S.J], -3., S.WING); h([o(p) for p in (S.A, S.E, S.E + W2*7., S.J)], -3., S.WING); h([o(S.J), S.J, S.K, o(S.K)], -3., S.WING)
    h([o(S.K), S.K, S.L, S.W, S.G, o(S.W), o(S.L)], -3., S.MAIN); a = S.A - [.32, 0]; h([o(a), (0., a[1] - a[0]), a, S.J, o(S.J)], S.SOFFIT, S.HEAD); h([(-3.85, -24.8), (3.85, -24.8), (3.85, -19.), (-3.85, -19.)], -3., S.SOFFIT)
    for s in (-1, 1): h([(s*4.95 + d, -24.45 + e) for d, e in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], 1., S.SOFFIT); x0, x1 = sorted((s*9.56, s*10.15)); h([(x0, -31.6), (x1, -31.6), (x1, -24.62), (x0, -24.62)], -3., 2.12)
    h([(-9.55, -27.6), (9.55, -27.6), (9.55, -24.), (4.8, -19.2), (-4.8, -19.2), (-9.55, -24.)], -3., S.FLOOR); h([(-9.55, -31.23), (9.55, -31.23), (9.55, -27.6), (-9.55, -27.6)], -3., [.15, .15, S.FLOOR, S.FLOOR])
    h([(-34., -3.2), (34., -3.2), (34., 26.), (-34., 26.)], -3., S.DECK)
    for q in ([(-34., -3.2), (-33.4, -3.2), (-33.4, 26.), (-34., 26.)], [(33.4, -3.2), (34., -3.2), (34., 26.), (33.4, 26.)], [(-34., 25.4), (34., 25.4), (34., 26.), (-34., 26.)], [(13.4, -3.2), (34., -3.2), (34., -2.6), (13.4, -2.6)], [(-34., -3.2), (-13.4, -3.2), (-13.4, -2.6), (-34., -2.6)]): h(q, 1., S.DECK + 1.38)
