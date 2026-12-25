"""The Central Library of Science: two wings with a thin folded roof over blue glass and a storey of cream panels on pillars, a hall between them, behind it a tall bar with a box of printed glass at each end between walls of brown stone."""
import numpy as np
from math import pi, hypot
from contextlib import contextmanager
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c
from shape import *
BLUE, HALF, PRINT, DARKROOM = list(range(12)), list(range(12)) + [12, 13, 14, 15], list(range(16, 23))*9 + [23], list(range(24, 32)); GREY, STEEL = np.array([.23, .235, .235]), np.array([.46, .47, .47]); FOOT = -3.; NORTH = 2*MIRROR - SOUTH
RAIN = ((SILL, .5), (BOXTOP, .4), (BACK[2], .6), (TOWER[3], .5), (MID, .4)); AGE = .5
dice = np.random.default_rng(2014)


@contextmanager
def mirrored(axis):
    """Everything laid inside appears as in a mirror that stands at x = axis."""
    old = {k: len(s['V']) for k, s in m.store.items()}
    yield
    for k, s in m.store.items():
        for i in range(old.get(k, 0), len(s['V'])): s['V'][i] = s['V'][i]*np.float32([-1, 1, 1]) + np.float32([2*axis, 0, 0]); s['N'][i] = s['N'][i]*np.float32([-1, 1, 1]); s['F'][i] = s['F'][i][:, ::-1]


@contextmanager
def even():
    """Courses of one height."""
    old = m.rows; m.rows = lambda z0, z1, course=.4: np.linspace(z0, z1, max(1, round((z1 - z0)/course)) + 1)
    try: yield
    finally: m.rows = old


def panels(p, q, z0, z1, cells=(), holes=(), course=.98, **k):
    with even(): b.facade(p, q, z0, z1, cells, holes, course=course, length=k.pop('length', (2.2, 3.3)), bevel=.010, **k)
    # the open joints between the courses: a dark strip, not where there is a window; build.py adds them to the stone after the shade is worked out
    L, n = b.wide(p, q), max(1, round((z1 - z0)/course)); O = [np.array(h) for h in [c_.hole for c_ in cells] + list(holes)]; O = [(h[:, 0].min() - .14, h[:, 0].max() + .14, h[:, 1].min() - .16, h[:, 1].max() + .14) for h in O]
    with P.side(p, q):
        for z in np.linspace(z0, z1, n + 1)[1:-1]:
            u = .012
            for a, e in sorted((a, e) for a, e, lo, hi in O if lo < z < hi) + [(L - .012, 0)]:
                if a - u > .05: m.boxes([((u + a)/2, -.021, z)], (a - u, .048, .026), mat='HeroJoint', tone=m.TRIM*.13, bevel=0.)
                u = max(u, e)


def block(x0, x1, y0, y1, z0, z1, top=True, under=False, course=.98, sides='senw', **k):
    """A closed body of stone panels standing free."""
    s = dict(s=((x0, y0), (x1, y0)), e=((x1, y0), (x1, y1)), n=((x1, y1), (x0, y1)), w=((x0, y1), (x0, y0)))
    for i in sides: panels(*s[i], z0, z1, course=course, **k)
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if top: P.deck(q, z1, m.TRIM*.8)
    if under: P.deck(q, z0, m.TRIM*.8, up=False)


def spread(L, pitch): return np.linspace(0, L, max(1, round(L/pitch)) + 1)


def glass(p, q, zs, us, kind, top=None, frame=FRAME, fin=.10, high=.065, post=.055, out=.045, tone=.85):
    """A closed wall of glass from p to q. zs: foot, ledges, top; us: the uprights; top: height of the upper end along the wall, if it is not level. kind: which pieces of the picture."""
    us = np.asarray(us, float); L = us[-1]; T = top or (lambda u: zs[-1]); f = np.asarray(frame, float); last = zs[-1] if top is None else 99.
    with P.side(p, q):
        for i, (a, e) in enumerate(zip(us[:-1], us[1:])):
            ta, te = T(a), T(e); col = dice.integers(0, len(kind))
            for j, (lo, hi) in enumerate(zip(zs[:-1], zs[1:] if top is None else list(zs[1:-1]) + [last])):
                poly = [(a, lo), (e, lo), (e, min(hi, 60.)), (a, min(hi, 60.))]; poly = m.clip(poly, (a, ta), (e, te), False)
                if len(poly) < 3 or abs(m.area(poly)) < 1e-3: continue
                v = np.array(poly); kk = HALF if kind is BLUE and j == 0 else kind; k = kk[int(dice.integers(0, len(kk)))] if dice.random() < .75 else kind[col % 11 % len(kind)]; cx, cy = k % 8, k//8; h = min(hi, max(ta, te)) - lo; s = np.stack([(v[:, 0] - a)/(e - a), (v[:, 1] - lo)/max(h, .3)], 1); s = .02 + .96*np.clip(s, 0, 1)
                if dice.random() < .5: s[:, 0] = 1 - s[:, 0]
                t = dice.normal(0, .0045, 2); m.put('HeroPane', np.stack([v[:, 0], np.zeros(len(v)), v[:, 1]], 1), np.tile([-t[0], 1, -t[1]], (len(v), 1)), [[0, x, x + 1] for x in range(1, len(v) - 1)], np.stack([(cx + s[:, 0])/8, (cy + s[:, 1])/4], 1), (tone*dice.uniform(.93, 1.05),)*3)
        for u in us:
            t = T(u); u = np.clip(u, post/2 + .002, L - post/2 - .002); m.boxes([(u, out/2 - .02, (zs[0] + t)/2)], (post, out + .04, t - zs[0]), mat='HeroWood', tone=f, bevel=.006)
        for z in (zs[1:-1] if top is not None else zs[1:-1] + (zs[-1] - high/2,)):          # ledges, only as far as the wall is high enough
            ok = [min(T(a), T(e)) > z + .06 for a, e in zip(us[:-1], us[1:])]; i = 0
            while i < len(ok):
                if not ok[i]: i += 1; continue
                j = i
                while j < len(ok) and ok[j]: j += 1
                m.boxes([((us[i] + us[j])/2, fin/2 - .02, z)], (us[j] - us[i] - .004, fin + .04, high), mat='HeroWood', tone=f*1.1, bevel=.006); i = j
        m.boxes([(L/2, fin/2 - .02, zs[0] + .035)], (L - .004, fin + .04, .07), mat='HeroWood', tone=f, bevel=.006)


def post(x, y, z0=FLOOR, z1=SOFFIT, w=POST, d=None): d = d or w; block(x, x + w, y - d, y, z0 - .05, z1 + .02, top=False, length=(3., 4.))


def folded(x0, x1, y0, y1, heights, thick=FASCIA):
    """The thin roof: heights ((west, kink, east) at x0, the same at x1). Its edge is made of plates with fine dark joints."""
    Y = (y1, KINK, y0); Hs = np.array(heights, float); up = lambda x, y: np.interp(y, Y[::-1], Hs[0][::-1])*(x1 - x)/(x1 - x0) + np.interp(y, Y[::-1], Hs[1][::-1])*(x - x0)/(x1 - x0); metal = np.array(METAL)
    ys = np.unique(np.r_[np.linspace(y0, KINK, 13), np.linspace(KINK, y1, 9)]); xs = np.linspace(x0, x1, 13)
    for low in (0, 1):
        X, YY = np.meshgrid(xs, ys); Z = up(X, YY) - thick*low; V = np.stack([X, YY, Z], 2).reshape(-1, 3); s = -1. if low else 1.
        H.world('HeroPaint' if low else 'HeroRoof', V, (0, 0, s), m.grid_faces(len(xs), len(ys)), metal*.92 if low else np.array([.33, .335, .335]), V[:, :2]/m.TILE)
    for x in xs[1:-1]:                                                          # standing seams on the top
        pts = [(x, -y, up(x, y) + .02) for y in ys]; m.tube(pts, .022, 4, 'HeroRoof', (.36, .365, .365))
    def edge(p, q, n):
        L = hypot(q[0] - p[0], q[1] - p[1]); at = lambda t: (p[0] + (q[0] - p[0])*t/L, p[1] + (q[1] - p[1])*t/L); g = .009; cut = [0.] + sorted(t for t in n if .3 < t < L - .3) + [L]
        with P.side(p, q):
            def piece(a, e, mat, tone):
                za, ze = up(*at(a)), up(*at(e)); w = np.arctan2(ze - za, e - a); m.put(mat, [(a, 0, za - thick), (e, 0, ze - thick), (e, 0, ze), (a, 0, za)], np.tile([0, 1., 0], (4, 1)), m.quads(1), np.zeros((4, 2)), tone)
            for i, (a, e) in enumerate(zip(cut[:-1], cut[1:])):
                a, e = a + g*(i > 0), e - g*(i < len(cut) - 2); piece(a, e, 'HeroPaint', metal*dice.uniform(.95, 1.05))
                if i < len(cut) - 2: piece(e, e + 2*g, 'HeroPaint', metal*.25)
    ky = [y1 - KINK]; plates = lambda L, k=(): list(np.arange(2.4, L, 2.4)) if not k else [t for t in np.arange(k[0] % 2.4, L, 2.4)]
    edge((x0, y1), (x0, y0), plates(y1 - y0, ky)); edge((x0, y0), (x1, y0), plates(x1 - x0)); edge((x1, y0), (x1, y1), plates(y1 - y0, [KINK - y0])); edge((x1, y1), (x0, y1), plates(x1 - x0)); return up


def small(us): return [b.win(u + w/2, w, WZ[0], WZ[1], GREY*1.25, BLUE[1:14], cols=(), bars=(.30,), wide=.10, out=.03, edge=.05, bar=.05, sill=.045, open=.7, frame=GREY*1.5) for u, w in us]


def wing(court, recess):
    """The wing in the south, all its sides. court: its wall to the court; recess: the glass wall beside it."""
    g = .30; S, E, W = SOUTH, EAST, WEST; ring = [(recess, W), (S, W), (S, E), (court, E), (court, HALL)]
    up = folded(S - OUT, court + OUT, E - OUTE, W + OUTW, ROOF); under = lambda x, y: up(x, y) - FASCIA + .10
    # the storey of panels with its small windows
    panels((S, W), (S, E), SOFFIT, SILL - .09, small(WINDOWS)); panels((recess, W), (S, W), SOFFIT, SILL - .09)
    L = court - S; e = [(4.45, 1.67)] + [(q, 1.67) for q in np.arange(TOWER[1] - S + 2.3, L - 2.5, 3.16)]; panels((S, E), (court, E), SOFFIT, SILL - .09, small(e)); L = HALL - E; panels((court, E), (court, HALL), SOFFIT, SILL - .09, small([(q, 1.67) for q in np.arange(1.9, L - 2.5, 3.16)]))
    b.along(ring, [(-.5, SILL - .09), (.02, SILL - .09), (.02, SILL), (-.5, SILL + .01)], tone=GREY*1.3, mat='HeroPaint', caps=True); P.deck([(S, E), (court, E), (court, W), (S, W)], SOFFIT, np.array([.50, .50, .48]), 'HeroPaint', up=False, step=3.)
    # the big glass, a hand's breadth further in, up into the roof
    zs = (SILL,) + ROWS + (30.,); i = [(recess, W - g), (S + g, W - g), (S + g, E + g), (court - g, E + g), (court - g, HALL)]
    for n, (p, r) in enumerate(zip(i[:-1], i[1:])):
        L = hypot(r[0] - p[0], r[1] - p[1]); t = lambda u, p=p, r=r, L=L: float(under(p[0] + (r[0] - p[0])*u/L, p[1] + (r[1] - p[1])*u/L)); us = spread(L, (1.6, 1.62, 1.37, 1.6)[n]) if n != 1 else np.linspace(0, L, 21); glass(p, r, zs, us, BLUE, t, fin=.09)
    for x, y in i[1:4]: z = under(x, y); m.boxes([(x, -y, (SILL + z)/2)], (.16, .16, z - SILL), mat='HeroWood', tone=np.array(FRAME), bevel=.01)
    b.back([(S + .9, E + .9), (court - .9, E + .9), (court - .9, W + .3), (S + .9, W - .9)], SOFFIT + .3, SILL + 5.)
    # the ground floor stands back behind the pillars
    G = 3.5; gx, gy, ge = S + G, E + G, court - 2.6; w = (FLOOR - .02, 3.62, SOFFIT + .05); r = [(recess, W - g), (gx, W - g), (gx, gy), (ge, gy), (ge, HALL)]
    for n, (p, q_) in enumerate(zip(r[:-1], r[1:])): L = hypot(q_[0] - p[0], q_[1] - p[1]); glass(p, q_, w, spread(L, 1.55), DARKROOM, frame=GREY*.35, fin=.05, high=.05, out=.05, tone=.95)
    panels((ge, HALL), (court - .30, HALL), FLOOR - .1, SOFFIT + .05)
    for x, y in r[1:4]: m.boxes([(x, -y, (FLOOR + SOFFIT)/2)], (.14, .14, SOFFIT - FLOOR + .06), mat='HeroWood', tone=GREY*.35, bevel=.008)
    b.back([(gx + .6, gy + .6), (ge - .6, gy + .6), (ge - .6, W - .6), (gx + .6, W - .6)], FLOOR - .5, SOFFIT + .2)
    for u in COLUMNS: post(S + .02, W - u + .02)
    for x in (-42.35, -38.35): post(x, E + .02 + POST)
    for x in np.arange(TOWER[1] + 3., court - 2., 5.6): post(x, E + .02 + POST)
    for y in (E + 6.9, E + 13.1, E + 19.3): post(court - .02 - POST, y)
    post(court - .02 - POST, E + .02 + POST)
    # the stone tower that breaks through the roof
    x0, x1, y0, top = TOWER
    with b.tones(BROWN):
        block(x0, x1, y0, E + 5., FOOT, top, top=False, length=(1.6, 2.4)); P.deck([(x0 + .02, y0 + .02), (x1 - .02, y0 + .02), (x1 - .02, E + 4.98), (x0 + .02, E + 4.98)], top - .35, m.TRIM*.5)
        b.along([(x0, y0), (x1, y0), (x1, E + 5.), (x0, E + 5.)], [(-.30, top - .4), (-.30, top + .03), (.02, top + .03), (.02, top - .02), (-.05, top - .02)], closed=True, tone=GREY*1.5, mat='HeroPaint')


def terraces():
    """One floor round the wings, the recesses and the court, on walls of brown stone; steps, rails."""
    S, N, E = SOUTH - 1.75, NORTH + 1.75, EAST - 1.2; f = np.array(PAVE)*1.15; back_, cN = 25.4, COURTN; front = E
    line = [(S, back_), (S, E), (COURT + .9, E), (COURT + .9, -21.), (cN - .9, -21.), (cN - .9, E), (N, E), (N, 20.)]
    with b.tones(BROWN):
        for p, q in zip(line[:-1], line[1:]): panels(p, q, FOOT, FLOOR - .08, course=.98, length=(1.8, 2.6), joint=True)
    b.along(line, [(-.45, FLOOR - .08), (.03, FLOOR - .08), (.03, FLOOR), (-.45, FLOOR)], tone=f*1.05, mat='HeroStep', stone=1.6, caps=True)
    for x0, x1, y0, y1 in ((S + .40, COURT + .5, E + .40, HALL), (COURT + .5, cN - .5, -20.6, HALL), (cN - .5, N - .40, E + .40, HALL), (S + .40, SOUTH + 9., HALL, 25.), (NORTH - 9., N - .40, HALL, 20.)): b.floor(x0, x1, y0, y1, FLOOR - .004, f, size=1.2)
    # broad steps in the court, narrow ones to the side door
    b.flight(COURT + .93, cN - .93, -21. - 8*.33, -21.07, 0., FLOOR - .005, 8, f)
    with P.side((S, 0.), (S, -8.)): steps(1.2, 5.2, 7, .32, f)
    r = SOUTH - .60; q = dict(high=.92, tone=STEEL, posts=2.05, bars=4); e = E + .55
    b.rail([(r, 24.6), (r, -1.0)], FLOOR, **q); b.rail([(r, -5.4), (r, e), (TOWER[0] - .12, e)], FLOOR, **q); b.rail([(TOWER[1] + .12, e), (COURT + .35, e), (COURT + .35, -20.9)], FLOOR, **q)
    n = NORTH + .60; k = 2*MIRROR; b.rail([(cN - .35, -20.9), (cN - .35, e), (k - TOWER[1] - .12, e)], FLOOR, **q); b.rail([(k - TOWER[0] + .12, e), (n, e), (n, 19.4)], FLOOR, **q)


def steps(u0, u1, n, run, tone):
    """Slabs down from the terrace, in the axes of its wall."""
    h = FLOOR/(n + 1)
    for i in range(n): z = FLOOR - h*(i + 1); m.boxes([((u0 + u1)/2, (run*(i + 1))/2 - .05, (z + FOOT)/2)], (u1 - u0 + .012*i, run*(i + 1) + .1, z - FOOT), mat='HeroStep', tone=np.asarray(tone)*dice.uniform(.92, 1.06), bevel=.008)


def box(x0, side):
    """One end of the bar behind: a box of printed glass, as seen in the south. x0: its outer face; side: how deep the glass goes round the corner."""
    _, _, y0, y1 = BOX; zs = tuple(np.linspace(BOXFOOT, BOXTOP, BOXROWS + 1)); k = dict(frame=FIN, fin=.14, high=.07, post=.035, out=.02, tone=.9)
    glass((x0, y1 + .08), (x0, y0), zs, np.r_[np.linspace(0, y1 - y0, 7)[:-1], y1 + .08 - y0], PRINT, **k); glass((x0, y0), (x0 + side, y0), zs, spread(side, 2.35), PRINT, **k); m.boxes([(x0 + .02, -(y0 + .02), (BOXFOOT + BOXTOP)/2)], (.13, .13, BOXTOP - BOXFOOT), mat='HeroWood', tone=np.array(FIN), bevel=.01)
    q = [(x0, y0), (x0 + side, y0), (x0 + side, y1), (x0, y1)]; P.deck(q, BOXFOOT + .002, np.array([.42, .42, .41]), 'HeroPaint', up=False); P.deck(q, BOXTOP - .10, np.array([.36, .36, .35]), 'HeroRoof'); H.quad([(x0 + side, y0, BOXTOP - 1.6), (x0 + side, y1, BOXTOP - 1.6), (x0 + side, y1, BOXTOP), (x0 + side, y0, BOXTOP)], (1, 0, 0), 'HeroPaint', GREY); b.back(q, BOXFOOT + .4, BOXTOP - .5, inn=.5)
    b.along([(x0, y1), (x0, y0), (x0 + side, y0)], [(-.25, BOXTOP - .10), (-.25, BOXTOP + .04), (.03, BOXTOP + .04), (.03, BOXTOP - .06), (-.02, BOXTOP - .06)], tone=GREY*1.2, mat='HeroPaint')
    # below it: a wall of cream panels, windows, a deep gate, all behind pillars
    g = x0 + .70; e = SLAB[0] + 1.1; panels((g, 16.2), (g, e), FOOT, BOXFOOT + .05); panels((g, e), (x0 + side + 3.9, e), FOOT, BOXFOOT + .05); P.deck([(g, e), (x0 + side + 3.9, e), (x0 + side + 3.9, y0 + .1), (g, y0 + .1)], BOXFOOT + .048, m.TRIM*.8); w = (FLOOR - .1, 3.6, BOXFOOT + .05)
    glass((g + .25, 24.9), (g + .25, 16.2), w, spread(8.7, 1.45), DARKROOM, frame=GREY*.35, fin=.05, out=.05, high=.05); panels((g + .225, 24.9), (g + .225, 16.2), FOOT, FLOOR - .08); panels((g + 4.5, 24.9), (g + .20, 24.9), FOOT, BOXFOOT + .05); H.quad([(g, 16.2, FOOT), (g + .4, 16.2, FOOT), (g + .4, 16.2, BOXFOOT + .05), (g, 16.2, BOXFOOT + .05)], (0, 1, 0), 'HeroStone', m.TRIM*.9)
    panels((g + 4.5, BACK[0] - .4), (g + 4.5, 24.9), FOOT, BOXFOOT + .05, holes=[H.rect(3.85, 3.6, .0, 3.3)])
    with P.side((g + 4.5, BACK[0] - .4), (g + 4.5, 24.9)):
        m.around(H.rect(3.85, 3.6, .0, 3.3), [(0, -.30), (0, .0), (.10, .012), (.10, -.03)], 0., skip_foot=False, tone=GREY, mat='HeroPaint', stone=9.); z = np.arange(.0, 3.3, .11); m.boxes(np.stack([np.full(len(z), 3.85), np.full(len(z), -.27), z + .055], 1), (3.62, .06, .106), mat='HeroPaint', tone=GREY*1.1, bevel=.01); m.flat(H.rect(3.85, 3.8, -.1, 3.4), -.31, 'HeroStone', b.DARK)
    H.quad([(x0 + .82, BACK[0] - .5, FOOT), (g + 4.6, BACK[0] - .5, FOOT), (g + 4.6, BACK[0] - .5, BOXFOOT + .05), (x0 + .82, BACK[0] - .5, BOXFOOT + .05)], (0, -1, 0), 'HeroStone', m.TRIM*.8); H.quad([(x0 + .82, BACK[0] - .5, FOOT), (x0 + .82, BACK[0] + .06, FOOT), (x0 + .82, BACK[0] + .06, BOXFOOT + .05), (x0 + .82, BACK[0] - .5, BOXFOOT + .05)], (-1, 0, 0), 'HeroStone', m.TRIM*.9)
    for a, e in ((31.4, 30.0), (25.4, 24.0), (19.0, 17.9)): block(x0 + .04, x0 + .04 + .72, e, a, FOOT, BOXFOOT + .02, top=False, length=(3., 4.))


def bar_():
    """The long body between the two boxes, its walls of brown stone before and behind."""
    a, e = BOX[0] + SIDE - .62, BOX[1] - SIDEN + .62; y0, y1, top = SLAB; z = top - .9
    with b.tones(BROWN):
        block(a, e, y0, BOX[2] + .02, 4.4, top, under=True, top=False, length=(1.8, 2.6)); w0, w1 = BOX[0] - .9, BOX[1] + .9
        cells = [b.win(u, 1.25, z0, z0 + 2.15, np.array([.05, .055, .06]), DARKROOM + BLUE[:5], cols=(), bars=(.28,), wide=.05, out=.006, edge=.05, bar=.045, sill=.04) for z0 in (6.1, 9.95, 13.8, 17.65, 21.5) for u in np.arange(4.2, w1 - w0 - 3., 3.4)]
        panels((w1, BACK[1]), (w0, BACK[1]), 4.4, BACK[2], cells, length=(1.8, 2.6)); panels((w0, BACK[1]), (w0, BACK[0]), 4.4, BACK[2]); panels((w1, BACK[0]), (w1, BACK[1]), 4.4, BACK[2]); panels((w0, BACK[0]), (w1, BACK[0]), 4.4, BACK[2]); P.deck([(w0, BACK[0]), (w1, BACK[0]), (w1, BACK[1]), (w0, BACK[1])], 4.4, m.TRIM*.8, up=False)
        for x0, x1, p, q, t in ((a, e, y0, BOX[2] + .02, top), (w0, w1, BACK[0], BACK[1], BACK[2])): b.along([(x0, p), (x1, p), (x1, q), (x0, q)], [(-.03, t - .01), (.02, t - .01), (.02, t + .05), (-.03, t + .05)], closed=True, tone=GREY*1.5, mat='HeroPaint'); P.deck([(x0, p), (x1, p), (x1, q), (x0, q)], t + .045, GREY*1.5, 'HeroPaint')
    P.deck([(BOX[0] + SIDE, y1 - .1), (BOX[1] - SIDEN, y1 - .1), (BOX[1] - SIDEN, BACK[0] + .1), (BOX[0] + SIDE, BACK[0] + .1)], z, np.array([.30, .295, .28]), 'HeroRoof', step=4.)
    # ground floor to the west: cream wall, windows, two doors
    p, q = (BOX[1] - .8, BACK[0] + .06), (BOX[0] + .8, BACK[0] + .06); L = p[0] - q[0]; C = [b.win(u, 2.1, 1.6, 3.5, np.array([.05, .055, .06]), DARKROOM, cols=(.5,), bars=(), wide=.05, out=.006, sill=.05) for u in np.arange(8., L - 7, 4.2) if abs(u - L/2) > 4.]; panels(p, q, FOOT, 4.45, C, holes=[H.rect(L/2, 3.0, .0, 2.9)])
    with P.side(p, q): m.window(H.rect(L/2, 3.0, .0, 2.9), -.16, (.25, .5, .75), (.78,), .06, .05, GREY*.4, DARKROOM, .07); m.around(H.rect(L/2, 2.994, .003, 2.897), [(0, -.26), (0, .003), (.03, .003), (.034, -.03)], 0., skip_foot=False, tone=m.TRIM, stone=9.); m.flat(H.rect(L/2, 3.1, -.05, 2.95), -.25, 'HeroStone', b.DARK); m.boxes([(L/2, .52, 3.15)], (4.2, .74, .16), mat='HeroPaint', tone=np.array(METAL), bevel=.012)
    # machines on the roof
    for x, y, w, d, h in ((-24., 20., 5.2, 2.4, 2.1), (-14., 21., 3.2, 2.2, 1.7), (8., 19.5, 6.0, 2.5, 2.2), (20., 22., 3.0, 3.0, 1.8)):
        m.boxes([(x, -y, z + h/2 + .25)], (w, d, h), mat='HeroPaint', tone=np.array([.44, .45, .45])*dice.uniform(.85, 1.1), bevel=.03); m.boxes([(x - w*.35, -y, z + .12), (x + w*.35, -y, z + .12)], (.25, d*.9, .30), mat='HeroPaint', tone=GREY, bevel=.01)
        n = int(w/.5); u = x + (np.arange(n) + .5)*w*.9/n - w*.45; m.boxes(np.stack([u, np.full(n, -(y - d/2 - .005)), np.full(n, z + h*.55 + .25)], 1), (w*.9/n - .06, .03, h*.6), mat='HeroPaint', tone=GREY*.5, bevel=.005)


def middle():
    """The hall between the wings: glass to the court and in both recesses, a band of pale panels on top, a skylight."""
    cN, rN = COURTN, RECESSN; zs = (FLOOR - .02, 5.86, 6.84, 9.83, 11.85, 14.56, 16.0, 17.5, 18.97, 20.15); y1 = SLAB[0] + 1.15; low = 20.1
    for p, q in (((RECESS, y1), (RECESS, WEST - .35)), ((rN, WEST - .35), (rN, y1))): glass(p, q, zs, spread(y1 - WEST + .35, 1.5), BLUE, fin=.07)
    L = cN - COURT + .7; glass((COURT - .35, HALL), (cN + .35, HALL), zs, spread(L, 1.5), BLUE, fin=.07)
    T = [(COURT, HALL - .06), (cN, HALL - .06), (cN, WEST), (rN + .06, WEST), (rN + .06, y1), (RECESS - .06, y1), (RECESS - .06, WEST), (COURT, WEST)]; zz = (low, 17.5, 17.5, low, None, low, 17.5, 17.5)
    for i, z in enumerate(zz):
        if not z: continue
        p, q = [np.array(T[k % 8], float) for k in (i, i + 1)]; t = (q - p)/np.linalg.norm(q - p); n = (t[1], -t[0], 0)
        for k, o, u in ((i, p, t), (i + 1, q, -t)):                                 # a hand's breadth beside the bands reaches down no further than they do
            if z < low and k % 8 in (1, 3, 6, 0): o2 = o + u*.09; H.quad([(*o, low), (*o2, low), (*o2, MID), (*o, MID)], n, 'HeroStone', m.TRIM); p, q = (o2, q) if k == i else (p, o2)
        panels(tuple(p), tuple(q), z, MID, course=1.2)
    P.deck(T, MID - .55, np.array([.34, .335, .32]), 'HeroRoof', step=4.); b.along(T, [(-.30, MID - .56), (-.30, MID + .05), (.02, MID + .05), (.02, MID - .01), (-.05, MID - .01)], closed=True, tone=GREY*1.5, mat='HeroPaint')
    for x0, x1, y0, y1_, nn in ((COURT, cN, HALL - .06, HALL, 0), (RECESS - .06, RECESS, WEST, y1, 0), (rN, rN + .06, WEST, y1, 0)): P.deck([(x0, y0), (x1, y0), (x1, y1_ + .02), (x0, y1_ + .02)] if nn == 0 else [], low + .001, m.TRIM*.8, up=False)
    # skylight: a low ridge of glass
    x0, x1, y0, y1_, z, r = COURT + 2.5, cN - 2.5, -6., 7., MID - .55, 1.9; xm = (x0 + x1)/2; block(x0 - .15, x1 + .15, y0 - .15, y1_ + .15, z - .05, z + .55, course=.6)
    for s, a in ((-1, x0), (1, x1)):
        n = 9; Y = np.linspace(y0, y1_, n + 1); f = np.array([s*r, 0, abs(xm - a)]); f = f/np.linalg.norm(f)
        for p, q in zip(Y[:-1], Y[1:]): k = BLUE[int(dice.integers(0, 6))]; H.world('HeroPane', [(a, p, z + .55), (a, q, z + .55), (xm, q, z + .55 + r), (xm, p, z + .55 + r)], f, [[0, 1, 2], [0, 2, 3]], (.8,)*3, np.array([((k % 8 + u)/8, (k//8 + v)/4) for u, v in ((.05, .05), (.95, .05), (.95, .95), (.05, .95))]))
        for p in Y: m.tube([(a, -p, z + .56), (xm, -p, z + .56 + r)], .035, 4, 'HeroPaint', GREY*1.3)
    for y, s in ((y0, -1), (y1_, 1)): H.world('HeroPaint', [(x0, y, z + .55), (x1, y, z + .55), (xm, y, z + .55 + r)], (0, s, 0), [[0, 1, 2]], GREY*1.2)
    # the main door to the court, under a flat roof of metal
    xm = (COURT + cN)/2; w = 3.1
    with P.side((COURT, HALL), (cN, HALL)):
        u = xm - COURT; m.boxes([(u, 1.45, 4.55)], (2*w + 1.6, 3.0, .32), mat='HeroPaint', tone=np.array(METAL), bevel=.015)
        for s in (-1, 1): m.boxes([(u + s*(w + .45), 2.6, 2.8)], (.30, .30, 3.24), mat='HeroPaint', tone=np.array(METAL)*.9, bevel=.015); m.boxes([(u + s*w, .22, 2.8)], (.10, .48, 3.24), mat='HeroWood', tone=GREY*.35, bevel=.01)
        m.boxes([(u, .22, 3.72)], (2*w, .46, .12), mat='HeroWood', tone=GREY*.35, bevel=.01)
        for i in range(4):
            c0 = u - w + .1 + (i + .5)*(2*w - .2)/4; ww = (2*w - .2)/4; k = DARKROOM[i*2]; m.put('HeroPane', [(c0 - ww/2, .36, FLOOR + .02), (c0 + ww/2, .36, FLOOR + .02), (c0 + ww/2, .36, 3.70), (c0 - ww/2, .36, 3.70)], np.tile([0, 1., 0], (4, 1)), m.quads(1), [((k % 8 + a)/8, (k//8 + e)/4) for a, e in ((.04, .04), (.96, .04), (.96, .96), (.04, .96))], (.9,)*3)
            for s in (-1, 1): m.boxes([(c0 + s*(ww/2 - .035), .37, 2.47)], (.066, .06, 2.42), mat='HeroWood', tone=GREY*.35, bevel=.005)
            m.boxes([(c0, .37, FLOOR + .10)], (ww - .14, .055, .16), mat='HeroWood', tone=GREY*.35, bevel=.005); m.tube([(c0 + (-1)**i*(ww/2 - .16), .45, 1.9), (c0 + (-1)**i*(ww/2 - .16), .45, 2.9)], .017, 6, 'HeroPaint', STEEL)


def vent():
    """The small air shaft of brown stone in the garden, with slats."""
    x0, x1, y0, y1, h = VENT
    with b.tones(BROWN): block(x0, x1, y0, y1, FOOT, h, length=(1.2, 1.8))
    m.boxes([((x0 + x1)/2, -(y0 + y1)/2, -.05)], (x1 - x0 + .07, y1 - y0 + .07, .22), mat='HeroStep', tone=PAVE, bevel=.01)
    for p, q in (((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1))):
        with P.side(p, q):
            L = b.wide(p, q); w = L - .7
            for u in (L/2,):
                z = np.linspace(h - .62, h - .22, 6); m.boxes([(u, .012, h - .42)], (w + .06, .03, .56), mat='HeroPaint', tone=GREY*.25, bevel=.004); m.boxes(np.stack([np.full(6, u), np.full(6, .035), z], 1), (w, .035, .035), mat='HeroPaint', tone=GREY*1.2, bevel=.004)


def fair(V, N, a):
    """The pieces of stone between two windows have all their corners behind the frames: give them back the light of the open wall."""
    x, y, z = V.T; f = ((abs(x - SOUTH) < .012) | (abs(x - NORTH) < .012) | (abs(y - EAST) < .012) | (abs(x - COURT) < .012) | (abs(x - COURTN) < .012)) & (z > WZ[0] - .35) & (z < WZ[1] + .35) | (abs(y - BACK[1]) < .012) & (z > 5.) & (z < 25.) | (abs(y - BACK[0] - .06) < .012) & (z > 1.2) & (z < 3.9)
    return np.where(f & (abs(N[:, 2]) < .5), np.maximum(a, .90), a)


def build(parts=None):
    b.dress(CREAM, spread=((1., .5), (.985, .2), (1.012, .2), (.975, .05), (1.02, .05)), hue=.004, seed=2014, mortar=.30); do = lambda n: not parts or n in parts
    if do('wing'): wing(COURT, RECESS)
    if do('north'):
        with mirrored(MIRROR): wing(2*MIRROR - COURTN, 2*MIRROR - RECESSN)
    if do('middle'): middle()
    if do('box'):
        box(BOX[0], SIDE)
        with mirrored((BOX[0] + BOX[1])/2): box(BOX[0], SIDEN)
    if do('bar'): bar_()
    if do('terrace'): terraces(); vent()


def hull():
    h = m.hull_box; S, N, E = SOUTH - 1.75, NORTH + 1.75, EAST - 1.2; cN = COURTN
    h(S, COURT + .9, E, HALL, FOOT, FLOOR); h(cN - .9, N, E, HALL, FOOT, FLOOR); h(COURT + .9, cN - .9, -21., HALL, FOOT, FLOOR); h(S, N, HALL, 20., FOOT, FLOOR); h(S, NORTH - 9., 20., 25.4, FOOT, FLOOR); m.hull_ramp(COURT + .9, cN - .9, -23.7, -21., FOOT, 0., FLOOR, 'y'); m.hull_ramp(S - 2.24, S, -5.2, -1.2, FOOT, 0., FLOOR, 'x')
    for mir in (0, 1):
        X = (lambda x: x) if not mir else (lambda x: 2*MIRROR - x); court, rec = (COURT, RECESS) if not mir else (2*MIRROR - COURTN, 2*MIRROR - RECESSN); H_ = lambda a, e, *r: h(min(X(a), X(e)), max(X(a), X(e)), *r)
        H_(SOUTH + 3.5, court - 2.6, EAST + 3.5, WEST - .3, FLOOR - .1, SOFFIT); H_(SOUTH, court, EAST, WEST, SOFFIT, SILL); H_(SOUTH + .3, court - .3, EAST + .3, WEST - .3, SILL - .1, 18.4); H_(TOWER[0], TOWER[1], TOWER[2], EAST + 5., FOOT, TOWER[3])
        for a, e, za, ze, ca, ce in ((KINK, WEST + OUTW, ROOF[0][1], ROOF[0][0], ROOF[1][1], ROOF[1][0]), (EAST - OUTE, KINK, ROOF[0][2], ROOF[0][1], ROOF[1][2], ROOF[1][1])):
            x0, x1 = SOUTH - OUT, court + OUT; xm = (x0 + x1)/2
            for p, q, r in (((x0, a), (x1, a), (x1, e)), ((x0, a), (x1, e), (x0, e))):
                z = {(x0, a): za if a != EAST - OUTE else ROOF[0][2], (x1, a): ca, (x1, e): ce, (x0, e): ze}; m.hull_prism([(X(i), j) for i, j in (p, q, r)], 18.3, [z[i] for i in (p, q, r)])
        for u in COLUMNS: H_(SOUTH + .02, SOUTH + .02 + POST, WEST - u + .02 - POST, WEST - u + .02, FLOOR - .1, SOFFIT + .1)
    h(COURT - .5, cN + .5, HALL - .06, WEST, FLOOR - .1, MID); h(RECESS - .06, RECESSN + .06, WEST - .3, SLAB[0] + .1, FLOOR - .1, MID)
    x0, x1, y0, y1 = BOX; h(x0, x1, SLAB[1] + .8, BACK[0] + .05, BOXFOOT, BOXTOP + .04); h(x0 - .9, x1 + .9, BACK[0], BACK[1] + .02, 4.4, BACK[2] + .05); h(x0 + SIDE - .62, x1 - SIDEN + .62, SLAB[0], SLAB[1] + .9, 4.4, SLAB[2] + .05); h(x0 + .7, x1 - .7, SLAB[0] + 1.1, 24.9, FOOT, BOXFOOT + .1); h(x0 + .8, x1 - .8, BACK[0] - .50, BACK[0] + .06, FOOT, BOXFOOT + .1); h(x0 + 5.2, x1 - 5.2, 24.8, BACK[0] + .06, FOOT, BOXFOOT + .1)
    for a, e in ((31.4, 30.0), (25.4, 24.0)): h(x0 + .04, x0 + .76, e, a, FOOT, BOXFOOT + .1); h(x1 - .76, x1 - .04, e, a, FOOT, BOXFOOT + .1)
    h(VENT[0] - .03, VENT[1] + .03, VENT[2] - .03, VENT[3] + .03, FOOT, VENT[4])
