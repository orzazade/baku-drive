"""What lies behind the two fronts: the flat block of the 1960s along the side street, the yard walls, the roofs of sheet metal, the low halls in the yard, a tall flue."""
import numpy as np
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c, metalroof as R
from shape import *
import station as ST
MAT, ANY = 'HeroPlaster', list(range(32)); GREYTIN = TIN*.92
IN, YB = -44.30, -56.20                   # inner side of the station strip, back of the avenue house
PX, PY, HX, SY, NY = -17.40, -36.00, 48.20, 16.30, 22.50      # block over the yard: its east and south side; street block: its yard side; north wing: its yard side left and right
SIDE = [(RIGHT, BEND), E5, E4, E3, E2, E1, J4]


def yard(p, q, z0, z1, rows=(), w=1.75, pitch=3.45, cols=(.33, .67), bars=(.68,), tone=YARD, skip=(), deep=.16, gate=None):
    """A plain painted wall with rows of windows."""
    L = b.wide(p, q); n = max(0, int((L - .7)/pitch + .15)); us = [L/2 + (i - (n - 1)/2)*pitch for i in range(n)]; C = []
    for k, (a, e) in enumerate(rows):
        for i, u in enumerate(us):
            if (k, i) in skip or b.dice.random() < .03: continue
            C.append(ST.pane(u, w, (a, e), tone, cols, bars, deep, ANY, wood=b.WHITE*b.dice.choice([1., .95, .30])))
    if gate is not None: C.append(ST.gate(us[gate], 3.0, .03, 3.4, tone))
    zs = [z0] + [z for z in (PLINTH,) if z0 < z < z1] + [z1]
    for a, e in zip(zs, zs[1:]): ST.wall(p, q, a, e, C, [(0, L, z1, .22, 1.6)] + [(0, L, z, .10, .7) for z, _ in rows], tone, 2.4, (2.8, 5.))
    with P.side(p, q):
        for u in us:
            for k, (a, e) in enumerate(rows):
                if (k, us.index(u)) in skip: continue
                m.box(u - w/2 - .05, u + w/2 + .05, -.02, .07, a - .07, a - .005, mat=MAT, tone=tone*.9, bevel=.008)
                if b.dice.random() < .10: b.cooler(u + b.dice.uniform(-.3, .3), a - .66)
    return us


def eave(p, q, z, out=.28, tone=YARD):
    """The small box cornice under a gutter."""
    with P.side(p, q): H.side_view([(-.02, z - .34), (.10, z - .34), (.12, z - .22), (out, z - .16), (out + .03, z), (-.02, z + .02)], .015, b.wide(p, q) - .015, tone*.95, MAT)


# --- side street -------------------------------------------------------------------------------------------------------------------------------------------------------------
def street():
    """Beige bands between rows of windows; in the rows white piers between the frames."""
    k = SIDE; d = [(0, 99, FTOP - .2, .20, 1.2)] + [(0, 99, a, .14, .9) for a, _ in FROWS]
    for i, (p, q) in enumerate(zip(SIDE, SIDE[1:])):
        L = b.wide(p, q); n = max(1, int((L - .5)/FP)); s = (L - n*FP)/2; us = [s + FP*(j + .5) for j in range(n)]; w = min(FW, L - 1.4); C = []; gate = 13 if i == 0 else -1
        if i == len(SIDE) - 2: us, w = [L/2 - 1.9, L/2 + 1.9], 1.9
        for r, z in enumerate(FROWS):
            for j, u in enumerate(us):
                if j == gate and r == 3: C.append(ST.gate(u)); continue
                C.append(ST.pane(u, w, z, BEIGE, (.33, .67) if w > 2 else (.5,), (.30,) if r < 3 else (), .20, ANY, wood=b.WHITE))
        tone = BEIGE
        cuts = [-3., -.98] + [x for a, e in FROWS[::-1] for x in (a - .12, e + .12)][1:] + [FTOP]
        for a, e in zip(cuts, cuts[1:]): ST.wall(p, q, a, e, C, d, tone if a > -1.5 else BEIGE*.62, 1.6, (2.6, 4.4))
        with P.side(p, q):
            for r, (a, e) in enumerate(FROWS[:3]):
                edges = [0.] + [x for u in us for x in (u - w/2, u + w/2)] + [L]
                for x0, x1 in zip(edges[::2], edges[1::2]):
                    if x1 - x0 > .2: m.box(x0 + (.02 if x0 > 0 else .0), x1 - (.02 if x1 < L else .0), -.02, .03, a - .02, e + .02, mat=MAT, tone=WHITE*b.dice.uniform(.93, 1.04), bevel=.008)
                H.side_view([(-.02, a - .12), (.10, a - .11), (.10, a - .05), (-.02, a - .01)], 0., L, BEIGE*.9, MAT)
                for u in us:
                    if b.dice.random() < .22: b.cooler(u + b.dice.uniform(-.5, .5), a - .80, .02)
            for u in us[3::5]: pipe(u + FP/2)
    b.along(k, [(-.02, FTOP - .30), (.06, FTOP - .28), (.30, FTOP - .22), (.30, FTOP), (.26, FTOP + .05), (-.35, FTOP + .06), (-.35, FTOP - .45)], tone=np.array([.36, .35, .33]), mat=MAT, wet=.2, stone=3.)
    b.along(k, [(-.02, -3.), (.06, -3.), (.06, -1.05), (.02, -.98), (-.02, -.96)], tone=STONE*.62, wet=.3)


def pipe(u):
    t = np.array([.40, .33, .24]); m.tube([(u, .12, FTOP - .3), (u, .12, -1.1)], .06, 7, 'HeroPaint', t); m.boxes([(u, .07, z) for z in np.arange(.4, FTOP - 1, 2.6)], (.16, .14, .035), mat='HeroPaint', tone=t*.8, bevel=.004)


# --- yard walls ----------------------------------------------------------------------------------------------------------------------------------------------------------------
N5 = ((1.2, 3.2), (5.6, 7.7), (10.3, 12.4), (14.8, 16.9), (18.9, 20.7))


def yards():
    y = yard; o = dict(cols=(.5,), w=1.5, pitch=3.3)
    y((48.40, YB), (IN, YB), -3., 19.60, ((.9, 2.9), (5.2, 7.5), (10.2, 12.3), (15.5, 17.4)), **o); eave((48.40, YB), (D2[0] + .02, YB), 19.62)
    y((48.40, BEND), (48.40, YB), -3., 19.60, ((.9, 2.9), (5.2, 7.5), (10.2, 12.3), (15.5, 17.4)), **o); eave((48.40, BEND), (48.40, YB), 19.62)
    y((IN, YB), (IN, PY), -3., 21.60, N5); eave((IN, YB), (IN, PY), 21.62)
    y((IN, PY), (PX, PY), -3., 21.60, N5[1:], w=2.2, pitch=4.6); eave((IN, PY), (PX, PY), 21.62)
    y((PX, PY), (PX, SY), -3., 21.60, N5, w=2.0, pitch=3.7); eave((PX, PY), (PX, SY), 21.62)
    y((PX, SY), (0., SY), -3., 21.60, N5, w=2.9, pitch=3.9, cols=(.25, .5, .75), bars=(.5,), skip=((0, 1),), gate=1); eave((PX, SY), (0., SY), 21.62)
    y((0., SY), (0., 13.), -3., 20.95); y((0., 13.), (11.70, 13.), -3., 20.95, ((13.2, 14.9), (17.7, 19.4)), w=1.5, pitch=2.3, cols=(.5,), bars=()); y((11.70, 13.), (11.70, NY), -3., 20.95, ((13.2, 14.9),), w=1.2, pitch=6.); eave((0., 13.), (11.70, 13.), 20.97)
    y((11.70, NY), (45.60, NY), -3., 21.60, N5, w=1.8, pitch=3.35); eave((11.70, NY), (45.60, NY), 21.62)
    y((45.60, NY), (HX, NY), -3., FTOP); y((HX, NY), (HX, BEND), -3., FTOP, ((-.2, 1.9), (3.6, 5.9), (8.0, 10.3), (12.4, 14.7)), w=2.2, pitch=3.72, tone=YARD*1.03)
    y((45.60, NY), (45.60, J4[1]), FTOP - .4, 21.60, tone=YARD*.97); y((RIGHT - .44, BEND), (48.40, BEND), FTOP - .4, 19.62, tone=YARD*.92)
    low()


def low():
    """Low halls in the yard: the hall behind the tower side, sheds behind the avenue house, the covered way across, a small block with a flat roof."""
    y = yard; t = YARD; tin = TIN*1.08
    x0, x1 = -34.4, PX; y((x1, YB), (x1, PY), -3., 10.0, ((4.6, 7.4),), w=2.2, pitch=4.2); R.hip(x0, x1 + .35, YB - .1, PY + .1, 10.0, 2.8, tin)
    y((x0, PY), (x0, YB), -3., 10.0)
    X0, X1, Y1 = 11.70, 36.0, -8.0
    y((0., 13.), (0., -47.4), -3., 8.60, ((4.2, 6.6), (.9, 2.9)), w=1.7, pitch=4.4)                                    # the covered way: its west side, the east side beyond the small block
    y((X0, Y1), (X0, 13.), -3., 8.60, ((4.2, 6.6), (.9, 2.9)), w=1.7, pitch=4.4); R.slope([(-.3, -50.2, 8.6), (5.85, -50.2, 11.2), (5.85, 13.1, 11.2), (-.3, 13.1, 8.6)], tin); R.slope([(12.0, -50.2, 8.6), (5.85, -50.2, 11.2), (5.85, 13.1, 11.2), (12.0, 13.1, 8.6)], tin)
    y((X1, YB), (X1, Y1), -3., 8.00, ((3.6, 6.2),), w=2.0, pitch=4.2); y((X1, Y1), (X0, Y1), -3., 8.00, ((3.6, 6.2),), w=2.0, pitch=4.2)
    g = (Y1 + -47.4)/2; R.hip(X0 - 4.3, X1 + .3, -47.5, Y1 + .3, 8.0, 2.5, tin, ('w',))
    y((X0 + .1, -34.), (X0 + .1, -47.42), 7.6, 12.6); y((23.9, -47.42), (23.9, -34.), 7.6, 12.6); y((23.9, -34.), (X0 + .1, -34.), 7.6, 12.6); y((X0 + .1, -47.42), (23.9, -47.42), 11.0, 12.6)            # the block with brown windows
    lid(X0 + .1, 23.9, -47.4, -34., 12.6)
    # a long shed against the back of the avenue house
    y((-4., -47.4), (-4., YB), -3., 11.2, ((.9, 2.9),)); [y((a, -47.4), (e, -47.4), -3., 11.2, ((4.9, 7.0),), cols=(.5,), w=1.5, pitch=3.2) for a, e in ((0., -4.),)]; y((48.4, -47.4), (X1, -47.4), -3., 11.2, ((.9, 2.9), (4.9, 7.0)), cols=(.5,), w=1.5, pitch=3.2); y((X1, -47.4), (0., -47.4), 7.6, 11.2); eave((48.3, -47.4), (-4., -47.4), 11.17)
    R.slope([(-4.3, YB, 13.), (48.4, YB, 13.), (48.4, -47.1, 11.15), (-4.3, -47.1, 11.15)], tin*.95); m.put('HeroPlaster', [(-4., -YB, 13.), (-4., 47.4, 11.2), (-4., -YB, 11.2)], [(-1., 0, 0)]*3, [[0, 1, 2]], np.zeros((3, 2)), t)
    bx = 38.5; q = ((5.2, 7.2), (10.6, 12.4)); y((bx, -14.), (bx, -27.), -3., 15.0, q, w=1.5, pitch=2.8, cols=(.5,)); y((bx, -27.), (HX + .2, -27.), -3., 15.0, q, w=1.5, pitch=2.8, cols=(.5,)); y((HX + .2, -14.), (bx, -14.), -3., 15.0, q, w=1.5, pitch=2.8, cols=(.5,)); lid(bx, HX + .1, -27., -14., 15.0)
    lift()


def lid(x0, x1, y0, y1, z):
    """A flat tar roof with a low edge."""
    P.deck([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .02, TAR*1.5, 'HeroRoof', step=1.5); b.along([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(-.02, z - .20), (.12, z - .18), (.12, z + .16), (-.28, z + .18), (-.28, z - .05)], True, tone=YARD*.9, mat=MAT, stone=3.)


def lift():
    """A lift shaft against the station strip, a grey room on the roof, the tall flue of the boiler house."""
    x0, x1, y0, y1 = IN - 1.4, IN + 2.2, -47.6, -44.2; w = np.array([.46, .45, .42])
    for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): ST.wall(p, q, -3. if q[0] == x1 or p[0] == x1 else 21., 23.4, (), (), w, 1.2, (1.2, 2.4))
    with P.side((0., 0.), (1., 0.)): m.box(x0 - .2, x1 + .2, -y1 - .2, -y0 + .2, 23.36, 23.52, mat='HeroPaint', tone=(.17, .09, .06), bevel=.02)
    with P.side((0., 0.), (1., 0.)):
        for a, e, d0, d1, t in ((-30.5, -25.5, -28.0, -24.6, (.12, .13, .14)), (-25.4, -21.6, -27.6, -24.8, (.115, .050, .040))): m.box(a, e, d0, d1, 22.0, 26.3, mat='HeroPaint', tone=t, bevel=.03); m.boxes([(x, d1 + .02, 24.6) for x in np.arange(a + .4, e - .2, .45)], (.05, .05, 2.8), mat='HeroPaint', tone=np.array(t)*.8, bevel=.01)
    k = np.array([.060, .036, .030]); x, y = 37.5, 12.0; m.tube([(x, -y, -3.), (x, -y, 25.8)], .42, 16, 'HeroPaint', k); [m.tube([(x, -y, z), (x, -y, z + .16)], .47, 16, 'HeroPaint', k*.8) for z in np.arange(1.5, 25.9, 3.03)]
    for a in (.4, 2.5, 4.6): m.tube([(x + .4*np.cos(a), -y - .4*np.sin(a), 19.), (x + 7*np.cos(a), -y - 7*np.sin(a), 9.)], .012, 4, 'HeroPaint', k)


# --- the big roofs ------------------------------------------------------------------------------------------------------------------------------------------------------------------
Z0, ZR, ZE = 23.06, 24.70, 21.60


def roofs():
    xr = -53.6
    def s(pts, t=GREYTIN):
        """One slope; a bent one in two flat halves."""
        a, b_, c_, *d = [np.array(p, float) for p in pts]; n = np.cross(b_ - a, c_ - a); n /= np.linalg.norm(n)
        if d and abs(n@(d[0] - a)) > .003: R.slope(pts[:3], t); R.slope([pts[0], pts[2], pts[3]], t)
        else: R.slope(pts, t)
    k = ST.CHAIN[::-1]; n = len(k); A3 = []                            # the line .46 inside the station front
    for i, p in enumerate(k):
        a = np.array(k[max(i - 1, 0)]); e = np.array(k[min(i + 1, n - 1)]); p = np.array(p, float); d0 = (p - a) if i else (e - p); d1 = (e - p) if i < n - 1 else d0; f = lambda d: np.array([-d[1], d[0]])/np.linalg.norm(d); g = f(d0) + f(d1); A3.append(tuple(p - g/max(g@f(d1), .3)*.46))
    # walking from the avenue round to the back the house lies on the right
    c4, c3, c2, c1, k1, k2, k3, k4, k5, j1, j2, j3, j4, _ = A3
    r0, r1, r2, r3 = (xr, -61.0), (-51.2, -2.0), (-38.4, 20.2), (-25.8, 31.0); z = lambda p, h: (p[0], p[1], h); e0 = (IN + .30, YB)
    s([z(r0, ZR), z(c1, Z0), z(k1, Z0), z(r1, ZR)]); s([z(r1, ZR), z(k1, Z0), z(k2, Z0), z(r2, ZR)]); s([z(r2, ZR), z(k2, Z0), z(k3, Z0), z(r3, ZR)])
    s([z(r0, ZR), z(c4, Z0), z(c3, Z0)]); s([z(r0, ZR), z(c3, Z0), z(c2, Z0)]); s([z(r0, ZR), z(c2, Z0), z(c1, Z0)])
    w4, w1 = (C4[0], C4[1] + .05), (D1[0], YB - .2); s([z(r0, ZR), z(w4, 23.12), z(c4, Z0)]); s([z(r0, ZR), z(w4, 23.12), z(w1, 22.0)]); s([z(r0, ZR), z(w1, 22.0), (IN + .3, YB - .2, ZE)])
    s([z(r0, ZR), z(r1, ZR), (IN + .30, -2.0, ZE), (IN + .30, YB - .2, ZE)]); s([z(r1, ZR), z(r2, ZR), (-31.5, 14.5, ZE), (IN + .30, -2.0, ZE)]); s([z(r2, ZR), z(r3, ZR), (-22., 16.0, ZE), (-31.5, 14.5, ZE)])
    yr = 31.0; W = lambda x0, x1, y0, y1: s([(x0, yr, ZR), (x1, yr, ZR), (x1, y1, Z0), (x0, y0, Z0)])
    s([z(r3, ZR), z(k3, Z0), z(k4, Z0), (k4[0], yr, ZR)]); s([(k4[0], yr, ZR), z(k4, Z0), z(k5, Z0), (k5[0], yr, ZR)]); x0 = -3.46
    W(x0, 11.05, j1[1], j2[1]); W(11.05, 45.6, j3[1], j4[1]); s([(x0, yr, ZR), (x0, SY - .3, ZE), (r3[0], SY - .3, ZE), z(r3, ZR)][::1]); s([(x0, yr, ZR), (0., yr, ZR), (0., SY - .3, ZE), (x0, SY - .3, ZE)]); s([(0., yr, ZR), (45.6, yr, ZR), (45.6, NY - .3, ZE), (0., NY - .3, ZE)])
    s([(0., NY + .1, 21.75), (11.95, NY + .1, 21.75), (11.95, 12.7, 20.98), (-.25, 12.7, 20.98)][:4])
    def gab(x, pts, nx, t=YARD): V = [(x, -y, z) for y, z in pts]; m.put(MAT, V, [(nx, 0, 0)]*len(V), [[0, i, i + 1] for i in range(1, len(V) - 1)], [(y/m.TILE, z/m.TILE) for y, z in pts], t)
    gab(x0, [(yr, ZR), (k5[1], Z0), (j1[1], Z0)], -1, GREYTIN); gab(11.05, [(yr, ZR), (j2[1], Z0), (j3[1], Z0)], -1, GREYTIN); gab(0., [(yr, ZR), (SY - .3, ZE), (SY - .3, 20.4), (NY + .1, 20.4), (NY + .1, ZE)], 1)
    gab(0., [(16.4, 20.95), (13., 20.95), (13., 20.99), (16.4, 21.27)], -1); gab(11.7, [(13., 20.95), (NY, 20.95), (NY, 21.74), (13., 20.99)], 1)
    gab(45.6, [(yr, ZR), (NY - .3, ZE), (NY - .3, 21.6), (J4[1] - .46, 21.6), (J4[1] - .46, Z0)], 1, YARD*.97); gab(45.6, [(J4[1] - .46, 21.6), (J4[1], 21.6), (J4[1], 21.66), (J4[1] - .46, 21.66)], 1, YARD*.97)
    xm, zm = (IN + PX)/2, 24.35; s([(IN - .0, PY - .30, ZE), (PX + .30, PY - .30, ZE), (xm, PY + 13., zm)])
    s([(PX + .30, PY - .30, ZE), (PX + .30, 29., ZE), (xm, 29., zm), (xm, PY + 13., zm)]); s([(xm, PY + 13., zm), (xm, 24., zm), (IN, 24., ZE), (IN, PY - .30, ZE)])
    cap = lambda *p, t=GREYTIN: m.tube([(x, -y, h + .03) for x, y, h in p], .075, 8, 'HeroRoof', t*.9)
    cap(z(r0, ZR), z(r1, ZR), z(r2, ZR), z(r3, ZR), (45.6, yr, ZR)); cap((xm, PY + 13., zm), (xm, 24., zm)); cap((5.85, -50.2, 11.2), (5.85, 13., 11.2)); cap((LEFT + .05, -62., RIDGE), (54., -62., RIDGE), (54., BEND - .02, RIDGE), t=TIN*1.12)
    # over the avenue: ridge, front, back; the wing along the street
    v, ze, yr, xr2 = RIDGE, 19.62, -62.0, 54.0; f0 = 20.02; q = .47; t = TIN*1.12
    s([(LEFT, FRONT + q, f0), (RIGHT - q, FRONT + q, f0), (xr2, yr, v), (LEFT, yr, v)], t); s([(LEFT, yr, v), (xr2, yr, v), (48.1, YB + .3, ze), (LEFT, YB + .3, ze)], t); s([(RIGHT - q, FRONT + q, f0), (RIGHT - q, BEND, f0), (xr2, BEND, v), (xr2, yr, v)], t); s([(xr2, yr, v), (xr2, BEND, v), (48.1, BEND, ze), (48.1, YB + .3, ze)], t)
    V = [(RIGHT - .47, -BEND, 19.62), (RIGHT - .47, -BEND, f0), (xr2, -BEND, v), (48.1, -BEND, ze), (48.1, -BEND, 19.62)]; m.put('HeroPlaster', V, [(0, -1, 0)]*5, [[0, i, i + 1] for i in range(1, 4)], [(a/m.TILE, z/m.TILE) for a, _, z in V], YARD*.92)
    with P.side((0., FRONT), (1., FRONT)):
        for x in (-38., -5.5, 17., 42.5): dormer(x, -3.1, 20.42)
    # flat roof over the side street
    P.deck([(RIGHT - .3, BEND + .02), (E5[0] - .3, E5[1]), (E4[0] - .2, E4[1] - .3), (E3[0], E3[1] - .35), (E2[0] + .15, E2[1] - .3), (E1[0] + .3, E1[1]), (J4[0] + .02, J4[1] + .2), (45.62, NY + .02), (HX + .02, NY + .02), (HX + .02, BEND + .02)], FTOP - .03, TAR, 'HeroRoof', step=2.2)
    b.along([(45.62, NY), (HX, NY), (HX, BEND)], [(-.02, FTOP - .2), (.12, FTOP - .18), (.12, FTOP + .24), (-.26, FTOP + .26), (-.26, FTOP - .1)], tone=YARD*.9, mat=MAT, stone=3.)
    with P.side((0., 0.), (1., 0.)): m.box(44.2, 47.2, -26.6, -23.2, 15.8, 25.2, mat=MAT, tone=YARD, bevel=.03); m.box(44.0, 47.4, -26.8, -23.0, 25.1, 25.35, mat=MAT, tone=YARD*.8, bevel=.02); [m.box(x - .35, x + .35, -y - .35, -y + .35, z, z + h, mat=MAT, tone=YARD*.85, bevel=.02) for x, y, z, h in ((-20.2, 5., 21.9, 1.6), (22.5, 27., 23., 2.), (-52., -30., 23.6, 1.6), (-3., -59.5, 19.8, 1.7), (52., -45., 20., 1.4), (4., 35., 23.4, 1.6))]


def dormer(u, d, z):
    """A small hatch in the roof."""
    m.box(u - .45, u + .45, d - 1.0, d + .3, z - .4, z + .62, mat='HeroPaint', tone=TIN*.8, bevel=.015); m.box(u - .34, u + .34, d + .28, d + .315, z + .08, z + .52, mat='HeroPaint', tone=(.02, .02, .02), bevel=.004); m.box(u - .55, u + .55, d - 1.05, d + .45, z + .60, z + .68, mat='HeroRoof', tone=TIN, bevel=.01)


# --- dark bodies inside, so that no look goes through a pane or a slit ---------------------------------------------------------------------------------------------------------------
def cores():
    B = lambda pts, z: b.back(pts, -2.9, z, inn=.62)
    B([(LEFT, FRONT), (RIGHT, FRONT), (RIGHT, YB), (LEFT, YB)], 19.4); B([(48.4, YB - .9), (RIGHT, YB - .9), (RIGHT, BEND), (48.4, BEND)], 19.3)
    B([(IN, YB), (IN, PY + 1.), (IN, -1.1), K1, C1, C2, C3, C4, D1], 21.0)
    B([(IN - .9, PY), (PX, PY), (PX, SY), (PX, 35.), K3, K2, (IN - 8., -2.)], 21.1); B([(PX - .9, SY), (0., SY), (0., 36.), (K5[0], K5[1] - .1), (K4[0], K4[1] - .1), (PX - .9, 36.2)], 21.0)
    B([(0., 13.), (11.7, 13.), (11.7, 44.), (0., 43.4), (-3.7, 43.4), (-3.7, 30.), (0., 30.)], 20.4); B([(11.1, NY), (45.6, NY), (45.6, 51.), (11.1, 50.3)], 21.05)
    B([(0., -47.3), (11.7, -47.3), (11.7, 13.5), (0., 13.5)], 8.4); B([(11.3, -47.3), (36., -47.3), (36., -8.), (11.3, -8.)], 7.8); B([(-4., YB), (48.4, YB), (48.4, -47.4), (-4., -47.4)], 11.0); B([(-34.4, YB), (PX, YB), (PX, PY), (-34.4, PY)], 9.8)
    B([(HX, BEND - .9), (RIGHT, BEND - .9), E5, E4, E3, E2, E1, J4, (45.6, NY), (HX, NY)], FTOP - .6)


def hull(): h = m.hull_box; h(HX, 59.2, BEND, 60.3, -3., FTOP); h(45.6, HX + .05, NY, 60.2, -3., FTOP); h(48.4, 57., 60.2, 67., -3., FTOP); h(-34.4, PX, YB, PY, -3., 12.); h(-4., 48.4, YB, -47.4, -3., 12.); h(0., 11.7, -47.4, 13., -3., 11.); h(11.7, 36., -47.4, -8., -3., 10.); h(38.5, HX, -27., -14., -3., 15.); h(37.0, 38.0, 11.5, 12.5, -3., 25.8)
