"""Everything under and beside the roll: the entrance with its block and the leaning glass, the restaurant terrace, the box beside it, the glass pavilion, the drum, the
stairs and the walls the building stands on. Places and sizes were measured (README.md); what no photograph shows is plain wall."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, strip
from lattice import Face
from roll import box, plates, marks, GOLD, DARK, PALE

GREY, SAND, STONE, DEEP = (.086, .087, .091), (.40, .375, .335), (.80, .73, .62), -4.2          # DEEP: so far down go the walls


def wall(p, q, z0, z1, mat='Plate', tone=GREY, wide=2.4, high=1.1, even=.05, top=None):
    """An upright wall from p to q (x, y), outside to the right of the way, in plates. top: a curve z(a) that cuts it off, or None."""
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); d = (q - p)/l; n = np.array([d[1], -d[0], 0.]); up = (lambda a: np.minimum(top(a), z1)) if top else (lambda a: np.full(np.shape(a), float(z1)))
    f = Face(lambda a, b: np.stack([p[0] + d[0]*a, p[1] + d[1]*a, b], -1), n, (lambda a, b: up(a) - b) if top else None); b = [z1 - high*k for k in range(int((z1 - max(z0, -.6))/high) + 1)][::-1]; b = np.array([z0] + [v for v in b if v > z0 + .1])
    lt.panels(f, marks(0, l, wide), b[:-1], b[1:], mat=mat, tone=tone, joint=.007, even=even, tilt=.0012); a = np.linspace(0, l, max(2, int(l/.5) + 1)); lt.sheet(np.stack([np.stack([p[0] + d[0]*a - n[0]*.010, p[1] + d[1]*a - n[1]*.010, z0 + (up(a) - z0)*t], 1) for t in (0, .5, 1.)]), n, tone=np.array(tone)*.25); return f


def corner(x, y, z0, z1, tone=GREY, w=.05): strip([(x, y, z0), (x, y, z1)], [(1., 0, 0)]*2, [(0, 1., 0)]*2, ((-w, w), (-w, w)), mat='Plate', tone=tone)


def glass(p, q, z0, z1, n, rows=(), lean=0., tone=(.52, .66, .66), bar=(.05, .06), line=PALE, top=None, out=.03, mark=None):
    """A glass wall from p to q, outside to the right. lean: metres it comes forward from z0 to z1. top, curve that cuts it off."""
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); d = (q - p)/l; o = np.array([d[1], -d[0]]); g = lambda b: out + lean*(b - z0)/(z1 - z0); f = Face(lambda a, b: np.stack([p[0] + d[0]*a + o[0]*g(b), p[1] + d[1]*a + o[1]*g(b), b], -1), (*o, 0.), (lambda a, b: top(a) - b) if top else None)
    A = np.linspace(0, l, n + 1) if mark is None else np.asarray(mark, float); Z = np.array([z0, *rows, z1]); lt.panes(f, A, Z[:-1], Z[1:], kind='room', tone=tone, tilt=.0014, bow=.0028, even=.05); lt.uprights(f, A, Z[:-1], Z[1:], bar[0], bar[1], .08, tone=line); lt.ledges(f, A, Z if top is None else Z[:-1], bar[0], bar[1]*.9, .08, tone=line)
    a = np.linspace(0, l, max(2, int(l/.5) + 1)); hi = np.minimum(z1, top(a)) if top else np.full(len(a), z1); lt.sheet(np.stack([np.stack([p[0] + d[0]*a + o[0]*(g(z) - .07), p[1] + d[1]*a + o[1]*(g(z) - .07), z], 1) for z in (z0 + (hi - z0)*t for t in (0, .5, 1.))]), (*o, 0.)); return f


def door(p, q, high, n=4, z0=0.):
    """A glass sliding door before a wall: pale frame, leaves, a box for the motor above."""
    p, q = np.array(p, float), np.array(q, float); d = unit(q - p); o = np.array([d[1], -d[0]]); glass(p, q, z0 + .02, z0 + high, n, tone=(.30, .36, .37), bar=(.07, .05), out=.06); at = lambda a, z, h: (p[0] + d[0]*a + o[0]*h, p[1] + d[1]*a + o[1]*h, z); l = np.linalg.norm(q - p); D, Z = [(*d, 0.)]*2, [(0, 0, 1.)]*2; O = [(*o, 0.)]*2
    for a in (-.03, l + .03): strip([at(a, z0 - .3, 0), at(a, z0 + high + .1, 0)], D, O, ((-.07, .07), (-.02, .16)), tone=PALE)
    strip([at(-.112, z0 + high + .14, 0), at(l + .112, z0 + high + .14, 0)], O, Z, ((-.02, .20), (-.13, .13)), tone=PALE)


def rail(P, high=1.0, wide=1.5):
    """Glass plates along a line (x, y, z), slim metal below and above."""
    P = np.array(P, float); r = cw.rng
    for u, v in zip(P[:-1], P[1:]):
        t = unit(v - u); d = np.array([t[1], -t[0], 0.]); l = np.linalg.norm(v - u); n = max(1, round(l/wide)); up = [(0, 0, 1.)]*2
        for i in range(n): a, b = u + t*(l*i/n + .012), u + t*(l*(i + 1)/n - .012); strip([a, b], up, [d]*2, ((.0, high + .012), (-.011, .011)), mat='Glass', tone=np.array([.22, .33, .32])*(1 + .06*r.normal()))
        strip([u, v], up, [d]*2, ((-.05, .07), (-.04, .04)), tone=(.10, .105, .11)); strip([u, v], up, [d]*2, ((high, high + .035), (-.022, .022)), tone=(.34, .35, .35))


def soffit(end): S = shape.A if end == 'A' else shape.B; s = np.linspace(shape.BACK, S.tip, 400); y, z, _, _ = S.at(s); return lambda v: np.interp(v, y, z)


def entrance():
    """The dark block with two doors, the leaning glass over and beside it, all under the canopy."""
    zf = soffit('A'); K0, K1 = np.array([-59.0, 12.25]), np.array([-39.07, 11.45]); y5 = 5.05; back = 9.6
    wall(K0, (-59.0, y5), DEEP, 3.32, wide=2.4); wall(K1, K0, DEEP, 3.32, wide=2.5); wall((K1[0], back - 1.6), K1, DEEP, 3.32, wide=2.4); wall((-59., y5), (-58.2, y5), DEEP, 3.32, wide=.8)
    for x, y in (K0, K1, (-59., y5)): corner(x, y, DEEP, 3.34)
    lt.sheet([[(-59.0, y5, 3.322), (-39.07, y5, 3.322)], [(-59.0, 12.25, 3.322), (-39.07, 11.45, 3.322)]], (0, 0, 1.), 'Plate', np.array(GREY)*.8)
    d = unit(K0 - K1); door(K1 + d*4.55, K1 + d*8.75, 2.45); door((-59.0, 11.0), (-59.0, 7.05), 2.45, 4)
    x0, x1, g0, g1, z1 = -58.05, -25.05, 8.30, 10.98, 5.0; lean = (g1 - g0)/z1
    f = lambda a, b: np.stack([x1 - np.asarray(a), g0 + lean*np.asarray(b), np.asarray(b)*1.], -1)          # a from the right side of the entrance to its left as one stands before it
    F = Face(f, (0, 1., -.3), lambda a, b: zf(g0 + lean*b) + .02 - b); A = np.linspace(0, x1 - x0, 27); m = np.argmin(abs(A - (x1 - K1[0]))); LINE = (.40, .42, .42)
    for A, Z in ((A[:m + 1], np.array([-.35, 2.55, 5.3])), (A[m:], np.array([3.2, 5.3]))): lt.panes(F, A, Z[:-1], Z[1:], kind='room', tone=(.24, .40, .38), tilt=.0014, bow=.0028, even=.07); lt.uprights(F, A if Z[0] < 0 else A[1:], Z[:-1], Z[1:], .055, .07, .08, tone=LINE)
    lt.ledges(F, np.linspace(0, x1 - x0, 27)[:m + 1], [2.55], .055, .06, .08, tone=LINE)
    b = np.linspace(-.35, 5.12, 8); lt.sheet(np.stack([f(np.full(12, 0) + np.linspace(0, x1 - x0, 12), np.full(12, v)) - [0, .10, 0] for v in b]), (0, 1., -.3)); strip([(-25.05, g0 + lean*v, v) for v in (-.6, 5.25)], [(1., 0, 0)]*2, [(0, 1., -lean)]*2, ((-.14, .16), (-.25, .14)), tone=PALE); strip([(x0 - .02, g0 + lean*v, v) for v in (3.2, 5.25)], [(1., 0, 0)]*2, [(0, 1., -lean)]*2, ((-.17, .15), (-.30, .14)), tone=PALE); box(x0, x1 + .1, g0 - 1.2, g0 + .02, DEEP, -.3, 'Plate', np.array(GREY)*.8)
    y = np.linspace(4.4, 11.0, 24); hi = zf(y) + .03; lo = np.maximum(DEEP, (y - g0)/lean); k = hi > lo; lt.sheet(np.stack([np.stack([np.full(k.sum(), -25.0), y[k], v[k]], 1) for v in (lo, (lo + hi)/2, hi)]), (1., 0, 0), 'Plate', np.array(GREY)*.9)          # the side of the leaning glass
    # the end wall below the sheet: pale plates, a band of dark glass over them
    wall((-58.2, y5), (-58.2, -20.6), DEEP, 2.76, 'Stone', SAND, 2.4, 2.9, .035); yy = lambda a: 8.2 - a; p = [(8.21, 3.25), (g0 + lean*3.25, 3.25), (g0 + lean*4.3, 4.3), (11.0, float(zf(11.0)) + .03), (9.6, float(zf(9.6)) + .03), (8.21, float(zf(8.21)) + .03)]; cw.lay('Glass', [(-58.12, *q) for q in p], [(-1., 0, 0)]*6, [(0, i + 1, i) for i in range(1, 5)], [(.52 + .02*q[0], .02 + .04*q[1]) for q in p], (.20, .33, .32))          # the first pane, cut by the lean
    glass((-58.12, 8.2), (-58.12, -20.6), 2.7, 5.4, 10, tone=(.20, .33, .32), line=(.16, .17, .17), top=lambda a: zf(yy(a)) + .03, out=0.); door((-58.2, -16.2), (-58.2, -18.2), 2.3, 2)
    wall((-20.45, 4.5), (-25.05, 4.5), DEEP, 4.0, wide=2.3); glass((-20.75, 4.5), (-23.0, 4.5), .55, 2.95, 1, tone=(.22, .30, .31), line=(.15, .16, .16), bar=(.07, .05), out=.05)


def terrace():
    """The restaurant's terrace: glass below, gold ribs round its edge, a glass railing, and at its left end the box with the sign."""
    x0, x1, y0, z0, z1 = -19.5, 5.3, 9.65, 3.02, 4.12; P = np.array([(x1, y0), (x0 + .75, y0), (x0, y0), (x0, y0 - .75), (x0, 4.3)]); e = np.array([(0, 1., 0), (0, 1., 0), (-.7071, .7071, 0), (-1., 0, 0), (-1., 0, 0)]); up = [(0, 0, 1.)]*5
    lt.band(np.column_stack([P, np.full(5, z0)]), e, up, [(-.60, .03), (-.27, .03), (-.27, 1.07), (-.60, 1.07)], None, 0., 'Dark', DARK)
    for i in range(6): m = .055 + i*.198; lt.band(np.column_stack([P, np.full(5, z0)]), e, up, [(-.34, m - .026), (.03, m - .026), (.03, m + .026), (-.34, m + .026)], 5.55, .01, 'Rib', np.array(GOLD)*[1.12, 1.16, 1.35], .02)
    lt.sheet([[(x0 + .05, shape.GLASS - .10, z1 - .02), (x1 + .1, shape.GLASS - .10, z1 - .02)], [(x0 + .05, 4.4, z1 - .02), (x1 + .1, 4.4, z1 - .02)], [(x0 + .05, y0 - .05, z1 - .02), (x1 + .1, y0 - .05, z1 - .02)]], (0, 0, 1.), 'Stone', (.30, .29, .275), 2.4); lt.sheet([[(-25.05, shape.GLASS - .10, 4.02), (x0 + .1, shape.GLASS - .10, 4.02)], [(-25.05, 4.52, 4.02), (x0 + .1, 4.52, 4.02)]], (0, 0, 1.), 'Stone', (.30, .29, .275), 2.4)
    lt.sheet([[(x0 + .1, 4.3, z0 + .05), (x1, 4.3, z0 + .05)], [(x0 + .1, y0 - .1, z0 + .05), (x1, y0 - .1, z0 + .05)]], (0, 0, -1.), 'Plate', np.array(GREY)*.8)
    lt.sheet([[(x1 + .012, 8.55, z), (x1 + .012, y0 - .28, z)] for z in (z0 + .04, z1 - .015)], (1., 0, 0), 'Plate', GREY); lt.sheet([[(x0 + .045, shape.GLASS - .10, z), (x0 + .045, 4.5, z)] for z in (3.8, z1 - .01)], (-1., 0, 0), 'Plate', GREY)
    rail([(x1 - .1, y0 - .12, z1), (x0 + .12, y0 - .12, z1), (x0 + .12, 4.2, z1)])
    X = (-19.1, 5.2); W = -18.75; wall((X[1], 9.0), (X[0], 9.0), DEEP, 1.5, wide=2.4); wall((W - .03, 9.0), (X[0], 9.0), 1.5, 3.09); wall((X[1], 8.5), (X[1], 9.0), DEEP, 3.09); strip([(-19.28, 8.9, 1.5), (-19.28, 13.0, .67)], [(1., 0, 0)]*2, [(0, 0, 1.)]*2, ((-.18, .18), (-5., .0)), mat='Plate', tone=np.array(GREY)*1.25)          # the last: a slanted wing wall that holds the lawn
    glass((X[1], 9.0), (W, 9.0), 1.55, 3.0, 8, tone=(.13, .18, .19), line=(.33, .34, .34), bar=(.05, .06)); [strip([(x, 9.0, 1.45), (x, 9.0, 3.06)], [(1., 0, 0)]*2, [(0, 1., 0)]*2, ((-.075, .075), (-.10, .11)), tone=(.30, .31, .31)) for x in (X[1], W)]; strip([(X[1], 9.0, 3.04), (W, 9.0, 3.04)], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-.1, .04), (-.06, .055)), tone=(.10, .105, .11)); strip([(X[1], 9.0, 1.53), (W, 9.0, 1.53)], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-.1, .16), (-.06, .07)), tone=(.42, .43, .42)); wall((X[0], 9.0), (X[0], 4.4), DEEP, 3.09, wide=2.4); corner(X[0], 9., DEEP, 3.03); wall((X[0] + .05, 4.5), (-20.45, 4.5), DEEP, 4.0, wide=1.9)
    a, b, y, t = 4.88, 11.25, 8.62, 5.36          # the box: a frame round a dark stone panel; the name on it changes with the restaurant, so it stays empty but for a thin gold line
    wall((b, y), (b - .62, y), DEEP, t, wide=.7); wall((a + .62, y), (a, y), DEEP, t, wide=.7); wall((b - .62, y), (a + .62, y), 5.0, t, wide=2.6, high=.5); wall((b - .62, y), (a + .62, y), DEEP, 1.65, wide=2.6); box(a + .5, b - .5, y - 1.0, y - .50, 1.5, 5.1, 'Dark', (.026, .026, .028)); w = (a + .62, b - .62)
    for p, q, n in (((w[0], y, 1.65), (w[0], y, 5.0), (1., 0, 0)), ((w[1], y, 1.65), (w[1], y, 5.0), (-1., 0, 0))): lt.sheet([[p, (p[0], y - .52, p[2])], [q, (q[0], y - .52, q[2])]], n, 'Plate', np.array(GREY)*.7)
    lt.sheet([[(w[0], y, 1.65), (w[1], y, 1.65)], [(w[0], y - .52, 1.65), (w[1], y - .52, 1.65)]], (0, 0, 1.), 'Plate', np.array(GREY)*.7); lt.sheet([[(w[0], y, 5.0), (w[1], y, 5.0)], [(w[0], y - .52, 5.0), (w[1], y - .52, 5.0)]], (0, 0, -1.), 'Plate', np.array(GREY)*.5)
    for u, v in (((w[0] + .45, 2.1), (w[1] - .45, 2.1)), ((w[1] - .45, 2.1), (w[1] - .45, 4.55)), ((w[1] - .45, 4.55), (w[0] + .45, 4.55)), ((w[0] + .45, 4.55), (w[0] + .45, 2.1))): s = np.sign([v[0] - u[0], v[1] - u[1]]); g = np.array([-s[1], 0, s[0]])*1.; strip([(u[0], y - .5, u[1]), (v[0], y - .5, v[1])], [tuple(g)]*2, [(0, 1., 0)]*2, ((0., .035), (-.02, .025)), mat='Rib', tone=GOLD)
    wall((a, y), (a, shape.GLASS), DEEP, t, wide=2.5); wall((b, shape.GLASS), (b, y), DEEP, t, wide=2.5); [corner(x, y, DEEP, t + .02) for x in (a, b)]; [box(*q, t - .06, t + .03, 'Plate', np.array(GREY)*1.1) for q in ((a - .015, a + .10, shape.GLASS, y - .1), (b - .10, b + .015, shape.GLASS, y - .1), (a - .015, b + .015, y - .1, y + .015))]; lt.sheet([[(a - .012, shape.GLASS, t + .001), (b + .012, shape.GLASS, t + .001)], [(a - .012, y + .012, t + .001), (b + .012, y + .012, t + .001)]], (0, 0, 1.), 'Plate', np.array(GREY)*.8)


def pavilion():
    """The glass restaurant under the roll: a flat roof with a white edge, twelve panes along the park, a deep grey sill, louvres below; beside it the round drum."""
    x0, x1, y, g = 16.35, 50.45, 3.6, shape.GLASS + .05; P = np.array([(x0, g), (x0, y), (x1, y), (x1, g)])[::-1]
    for z0, z1, out, tone, mat in ((7.50, 7.74, .10, (.70, .70, .68), 'Plate'), (6.888, 7.50, .046, GREY, 'Plate'), (3.82, 4.497, .046, GREY, 'Plate')):
        for p, q in zip(P[:-1], P[1:]): d = unit(q - p); o = np.array([d[1], -d[0]]); u, v = p + (0 if (p == P[0]).all() else .34 if (q == P[-1]).all() else -out)*d, q + (0 if (q == P[-1]).all() else -.34 if (p == P[0]).all() else out)*d; strip([(*u, z0), (*v, z0)], [(*o, 0.)]*2, [(0, 0, 1.)]*2, ((-.34, out), (.0, z1 - z0)), mat=mat, tone=tone)
    glass((x1, y), (x0, y), 4.46, 6.94, 12, tone=(.46, .60, .66), bar=(.09, .05), out=-.12); glass((x1, g), (x1, y), 4.46, 6.94, 7, tone=(.36, .46, .48), bar=(.08, .05), out=-.12); glass((x0, y), (x0, g), 4.46, 6.94, 7, tone=(.36, .46, .48), bar=(.08, .05), out=-.12); [strip([(x + o*.1, y - .1, 4.4), (x + o*.1, y - .1, 7.)], [(1., 0, 0)]*2, [(0, 1., 0)]*2, ((-.104, .104), (-.112, .10)), tone=PALE) for x, o in ((x0, 1), (x1, -1))]
    lt.sheet([[(x0 - .05, g, 7.70), (x1 + .05, g, 7.70)], [(x0 - .05, y + .05, 7.70), (x1 + .05, y + .05, 7.70)]], (0, 0, 1.), 'Plate', (.20, .20, .195)); lt.sheet([[(x0, g, 3.84), (x1, g, 3.84)], [(x0, y, 3.84), (x1, y, 3.84)]], (0, 0, -1.), 'Plate', np.array(GREY)*.7)
    for i in range(12): x = x1 - (i + .5)*(x1 - x0)/12; box(x - .16, x + .16, y + .03, y + .075, 4.08, 4.15, 'Plate', (.66, .66, .62), faces='xXYzZ')          # small lamps in the sill
    for p, q in (((x1 - .4, y - 1.0), (x0 + .4, y - 1.0)), ((x0 + .4, y - 1.0), (x0 + .4, g)), ((x1 - .4, g), (x1 - .4, y - 1.0))): wall(p, q, DEEP, 3.86, wide=1.2, high=3.9, tone=np.array(GREY)*1.7)          # grey boards on end below
    c, R, n = np.array([53.9, -3.2]), 2.1, 40; t = np.linspace(0, 2*np.pi, n + 1); N = np.stack([np.cos(t), np.sin(t), 0*t], 1); zb = (3.2, 4.72, 6.05, 7.36)          # the drum
    for a, b in zip(zb[:-1], zb[1:]):
        for k in range(4): i = np.arange(k*10, k*10 + 11); s = R*(t[i[-1]] - t[i[0]]); V = np.concatenate([np.column_stack([c + R*N[i, :2], np.full(11, z)]) for z in (a + .006, b - .006)]); j = np.arange(10); cw.lay('Plate', V, np.concatenate([N[i]]*2), np.concatenate([np.stack([j, j + 1, j + 12], 1), np.stack([j, j + 12, j + 11], 1)]), np.column_stack([np.tile(R*t[i], 2)/2.4, np.repeat([a, b], 11)/2.4]), np.array(GREY)*1.35*(1 + .05*cw.rng.normal()))
    lt.sheet(np.stack([np.column_stack([c + (R - .012)*N[:, :2], np.full(n + 1, z)]) for z in (3.1, 7.37)]), N); lt.sheet(np.stack([np.column_stack([c + (R + .02)*N[:, :2]*u, np.full(n + 1, 7.37)]) for u in (0., 1.)]), (0, 0, 1.), 'Plate', np.array(GREY)); strip(np.column_stack([c + R*N[:, :2], np.full(n + 1, 7.34)]), N, np.tile([0, 0, 1.], (n + 1, 1)), ((-.05, .03), (-.04, .05)), mat='Plate', tone=GREY, caps=False)


def lower():
    """Walls below the sheet at the end B and behind, the plinth under the flap, the stairs to the terrace."""
    zb, za = soffit('B'), soffit('A'); x = 57.9; wall((x, -20.6), (x, 13.2), DEEP, 3.6, wide=2.4, high=1.25, tone=np.array(GREY)*1.25, top=lambda a: zb(-20.6 + a) + .03)
    wall((x, 13.2), (56.3, 13.2), DEEP, 3., wide=2.4, high=.8, tone=np.array(GREY)*1.25, top=lambda a: zb(13.2) + .03 + 0*a); corner(x - .045, 13.155, DEEP, float(zb(13.2)), np.array(GREY)*1.25)
    for y in (-11.6, -2.9): door((x, y - .55), (x, y + .55), 2.1, 1, -.05)
    behind(x)
    wall((56.3, 18.0), (39.4, 18.0), DEEP, .9, wide=2.4, high=.6, tone=np.array(GREY)*.8, top=lambda a: zb(18.0) + .03 + 0*a); wall((56.3, 9.), (56.3, 18.0), DEEP, 2., wide=2.2, high=.6, tone=np.array(GREY)*.8, top=lambda a: zb(9. + a) + .03); wall((39.4, 18.0), (39.4, 2.5), DEEP, 3.2, wide=2.2, high=.8, tone=np.array(GREY)*.8, top=lambda a: zb(18. - a) + .03); [corner(a, 18., DEEP, .5, np.array(GREY)*.8) for a in (39.4, 56.3)]
    x0, x1 = 11.25, 16.8; wall((x1, 1.0), (x0, 1.0), DEEP, 4.0, wide=1.9); lt.sheet([[(x0, shape.GLASS, 4.0), (x1, shape.GLASS, 4.0)], [(x0, 1.02, 4.0), (x1, 1.02, 4.0)]], (0, 0, 1.), 'Plate', np.array(GREY)*.8); door((15.2, 1.0), (12.8, 1.0), 1.62, 2, 2.33)
    n, y0, y1, top = 18, 9.0, 24.0, 2.31; h, w = (top + .45)/n, (y1 - y0)/n; a, b = x0 + .06, 16.3; box(a, b, 1.05, y0 - .02, DEEP, top, 'Stone', STONE, faces='xXZ'); red = (.30, .012, .018)          # pale steps with a red runner
    for i in range(n): y, z = y0 + i*w, top - (i + 1)*h; tone = np.array(STONE)*(1 + .05*cw.rng.normal()); box(a, b, y, y + w - (.02 if i < n - 1 else 0), DEEP, z, 'Stone', tone, faces='Z' if i < n - 1 else 'YZ'); box(a, b, y - (0 if i else .02), y + w, DEEP, z, 'Stone', tone, faces='xX'); strip([(a + .004, y + .0, z + h/2), (b - .004, y + .0, z + h/2)], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-.02, .0), (-h/2 - .02, h/2)), mat='Stone', tone=tone*.92); box(13.1, 14.5, y - .012 if i else y, y + w - .014, z - .02, z + .008, 'Dark', red, faces='xXYZ'); box(13.1, 14.5, y - .02, y + .006, z + .001, z + h + .006, 'Dark', np.array(red)*.8, faces='xXY')


def behind(x1):
    """The back, from the photograph from the hill: a pale wall, over it a strip of glass that leans in under the roll with pale posts, one recess with doors."""
    x0 = -58.2; y, top = shape.BEHIND; a, b = shape.GAP; PALER = (.56, .50, .42)
    for p, q in ((x0, a), (b, x1)): wall((p, y), (q, y), DEEP, top, 'Stone', PALER, 2.47, 1.08, .035)
    wall((a, y + 1.2), (b, y + 1.2), DEEP, top, wide=2., tone=np.array(GREY)*1.2); [door((c, y + 1.2), (c + 2.2, y + 1.2), 1.95, 2) for c in (31.6, 35.2)]; wall((a, y), (a, y + 1.2), DEEP, top, 'Stone', PALER, 1.2); wall((b, y + 1.2), (b, y), DEEP, top, 'Stone', PALER, 1.2); lt.sheet([[(a, y, top), (b, y, top)], [(a, y + 1.25, top), (b, y + 1.25, top)]], (0, 0, -1.), 'Plate', np.array(GREY)*.8)
    strip([(x0 - .03, y, top), (x1 + .03, y, top)], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-.06, .34), (-.02, .16)), mat='Stone', tone=np.array(PALER)*1.05)          # coping, the posts of the glass end in it
    lo, hi = np.array([y + .12, top + .065]), np.array([y + 1.45, 3.46]); f = Face(lambda u, v: np.stack([u, lo[0] + (hi[0] - lo[0])*v, lo[1] + (hi[1] - lo[1])*v], -1), (0, -1., 1.)); X = np.linspace(-shape.LONG, shape.LONG, 3*shape.FIELDS + 1); X = np.concatenate([[x0 + .04], X, [x1 - .04]])
    lt.panes(f, X, [0.], [1.], kind='room', tone=(.72, .90, .95), tilt=.0014, bow=.0028, even=.05); lt.uprights(f, X, [0.], [1.], .09, .11, .06, tone=np.minimum(np.array(PALE)*1.4, 1.)); lt.ledges(f, X, [.10], .07, .06, .06, tone=PALE); lt.sheet(np.stack([np.stack([np.linspace(x0 + .02, x1 - .02, 30), np.full(30, lo[0] + .06 + (hi[0] - lo[0])*t), np.full(30, lo[1] - .06 + (hi[1] - lo[1])*t)], 1) for t in (0, .5, 1.)]), (0, -1., 1.))
    strip([(x0 + .03, *hi), (x1 - .03, *hi)], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-.12, .11), (-.06, .10)), tone=PALE)          # the rail over the glass, closes the posts
    for x, o in ((x0, -1.), (x1, 1.)):          # the cheeks at both ends
        q = [(y, DEEP), (-20.58, DEEP), (-20.58, 3.30), (hi[0], 3.48), (lo[0], top + .125), (y + .004, top + .125)]; P = np.array([(x + o*.006, *v) for v in q]); cw.plate(P[[0, 1, 2, 3, 4, 5]], (o, 0, 0), 'Stone', PALER); corner(x, y, DEEP, top, PALER, .04)


def build(): entrance(); terrace(); pavilion(); lower()


def hull():
    """Closed bodies for cars: the roll, both flaps, and the houses under them."""
    A = shape.A; s = np.linspace(shape.M.lip, shape.M.tip, 34); y, z, _, _ = shape.M.at(s); prism(np.stack([y, z], 1), -shape.END, shape.END)
    for end, S in (('A', A), ('B', shape.B)): x0, x1 = shape.SIDE[end]; s = np.linspace(shape.BACK + 2., S.tip, 14); p = np.stack(S.at(s)[:2], 1); q = np.stack(S.at(s, shape.THICK)[:2], 1); prism(np.concatenate([p, q[::-1]]), x0, x1)
    block = lambda x0, x1, y0, y1, z0, z1: solid([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    block(-59., -39.07, 5., 12.2, DEEP, 3.3); block(-58.1, -25., -20.5, 9.0, DEEP, 4.0); block(-25.5, 5.3, -20.5, 4.5, DEEP, 4.1); block(-19.1, 5.2, 4., 9., DEEP, 4.); prism([(8., DEEP), (13., DEEP), (13., .67), (8., 1.7)], -19.6, -19.); block(-19.5, 5.3, 4., 9.65, 3.02, 4.1); block(4.88, 11.25, -9., 8.62, DEEP, 5.35); block(16.35, 50.45, -9., 3.6, 3.82, 7.74); block(5., 58., -20.5, 1., DEEP, 3.9); block(16.8, 50., .5, 2.6, DEEP, 3.9); block(-58.2, 57.9, shape.BEHIND[0], -20., DEEP, shape.BEHIND[1]); block(39.4, 56.3, .5, 18., DEEP, .5); solid([(53.9 + 2.1*np.cos(t), -3.2 + 2.1*np.sin(t)) for t in np.linspace(0, 2*np.pi, 13)[:-1]], 3.2, 7.4)
    prism([(1., DEEP), (24., DEEP), (24., -.40), (9., 2.31), (1., 2.31)], 11.3, 16.3)


def push(V, Q): V, Q = np.asarray(V, float), np.asarray(Q); a, b, c = V[Q[:, 0]], V[Q[:, 1]], V[Q[:, 2]]; m = V.mean(0); Q = Q if (np.cross(a - m, b - m)*(c - m)).sum() > 0 else Q[:, ::-1]; mason.hull.append((V, Q))


def extrude(p, a, b, put):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    p = np.asarray(p, float); n = len(p); T = np.array([tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]])]); u, v, w = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]; k = (v - u)[:, 0]*(w - u)[:, 1] - (v - u)[:, 1]*(w - u)[:, 0]; T = np.where(k[:, None] < 0, T[:, ::-1], T); i = np.arange(n); j = (i + 1) % n; ccw = np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]) > 0
    side = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]); side = side if ccw else side[:, ::-1]; push(np.concatenate([put(p, a), put(p, b)]), np.concatenate([T[:, ::-1], T + n, side]))


def prism(p, x0, x1): extrude(p, x0, x1, lambda q, x: np.column_stack([np.full(len(q), x), q]))
def solid(p, z0, z1): extrude(p, z0, z1, lambda q, z: np.column_stack([q, np.full(len(q), z)]))
