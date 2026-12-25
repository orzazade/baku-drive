"""A hotel of 16 floors: a tower with a round bay under two arched roofs, a glass front in three curved tiers with white bands, a white wall on the right that climbs in three steps, a glass drum in a steel frame on top."""
import numpy as np
from math import hypot, pi, sin, cos
import mason as m, painted as P, hotel as H, blockhouse as b, panelled as q, carve as c
from shape import *
ROOMS, SHOPS = list(range(24)), list(range(24, 32)); FOOT = -3.; T = np.array(WHITE); GREY = np.array([.30, .305, .31]); RAIN = tuple((Z(k) - .28, .35) for k in range(1, 14)) + ((TOP3, .5), (65.4, .5), (59.4, .5)); AGE = .45
dice = np.random.default_rng(34)
PROF = lambda z, h=BAND, o=.34: [(-.06, z - h/2), (o - .09, z - h/2), (o - .09, z - h/2 + .15), (o, z - h/2 + .17), (o, z + h/2), (-.06, z + h/2)]


def band(line, z, h=BAND, o=.34, closed=False): b.along(line, PROF(z, h, o), tone=T, stone=1.25, caps=not closed, closed=closed)
def turned_out(line, o): return b.grown(line, o)
def deck(pts, z, tone=(.36, .355, .34), mat='HeroRoof', up=True, step=None): P.deck(pts, z, np.array(tone), mat, up=up, step=step)
def white(p, r, z0, z1, *a, **k): q.panels(p, r, z0, z1, *a, **k)


def cap(line, z, closed=False, o=.03): b.along(line, [(-.32, z - .62), (-.32, z + .06), (o, z + .06), (o, z - .10), (-.02, z - .10)], closed=closed, tone=T*.92, mat='HeroPaint')


# --- the glass front ---------------------------------------------------------------------------------------------------------------------------------------------
def fields(xs, Y):
    """Between each two uprights: the two ends of the glass, and the point of the upright with its width."""
    pts = [(x, Y(x)) for x in xs]; wide = [.16 if i in (0, len(xs) - 1) else .92 if x == MULL[WIDE] else .36 for i, x in enumerate(xs)]; out = []
    for i in range(len(xs) - 1): a, e = np.array(pts[i]), np.array(pts[i + 1]); d = (e - a)/np.linalg.norm(e - a); out.append((tuple(a + d*wide[i]/2), tuple(e - d*wide[i + 1]/2)))
    return pts, wide, out


def storey(xs, Y, z0, z1, kind=ROOMS, deep=.14, **k):
    pts, wide, F = fields(xs, Y)
    for i, (a, e) in enumerate(F): q.bay(a, e, z0, z1, kind, **k)
    for i in range(1, len(pts) - 1):
        with P.side(pts[i - 1], pts[i + 1]): u = b.wide(pts[i - 1], pts[i]); m.boxes([(u, deep/2 - .05, (z0 + z1)/2)], (wide[i], deep + .10, z1 - z0 + .02), tone=T*dice.uniform(.97, 1.02), bevel=.012)


def curve(x0, x1, Y, n=26): return [(x, Y(x)) for x in np.linspace(x0, x1, n)]


def glass_front():
    xs = list(MULL); g = .27; L1 = curve(T1 + .02, MULL[-1], Y1, 30); L2 = curve(T1 + .02, END2, Y2, 24)
    for k in range(10):
        z0, z1 = (4.42 if k == 0 else Z(k) + g), Z(k + 1) - (g if k < 9 else .44); storey(xs, Y1, z0, z1, open_=.10)
        if k: band(L1, Z(k)); q.rail(turned_out(L1, .25), Z(k) + BAND/2)
    band(L1, 38.10, .82, .42); q.rail(turned_out(L1, .30), 38.5); deck(L1 + [(MULL[-1], 0), (T1, 0)], 38.50, (.40, .39, .37), 'HeroStep')
    x2 = [x for x in MULL if x < END2 - 1] + [END2]
    storey(x2, Y2, 38.49, Z(11) - g, open_=.06); band(L2, Z(11)); storey(x2, Y2, Z(11) + g, 43.88, open_=.06); q.rail(turned_out(L2, .25)[:-1], Z(11) + BAND/2); band(L2, 44.30, .88, .42); q.rail(turned_out(L2, .30)[:-1], 44.74); deck(L2 + [(END2, 0), (T1, 0)], 44.725, (.40, .39, .37), 'HeroStep')
    for x in x2[1:-1]:                                                          # slanted walls between the terraces of the rooms
        y2 = Y2(x); s = (Y2(x + .1) - Y2(x - .1))/.2; n = np.array([s, -1.])/hypot(s, 1.); d = next(t for t in np.arange(.2, 6., .05) if y2 + n[1]*t < Y1(max(-30., x + n[0]*t)) + .15); a, e = (x, y2), (x + n[0]*d, y2 + n[1]*d)
        with P.side(a, e): m.solid([(-.05, 38.25), (d, 38.25), (d, 39.35), (.30, Z(11) - .2), (-.05, Z(11) - .2)], -.15, .15, tone=T, bevel=.01)
    # third tier: flat, tall fields
    x3 = [x for x in MULL if x < END3 - 1] + [END3]; a, e = (T1, Y3), (END3 + .42, Y3)
    pts, wide, F = fields(x3, lambda x: Y3); wide[-1] = .84
    for z0, z1, r in ((44.71, 47.40, (.36,)), (47.54, 57.30, (.12, .235, .36, .47, .6, .71, .85)), (57.42, 58.45, ())):
        for u, v in F: q.bay(u, v, z0, z1, ROOMS, cols=(.25, .5, .75), rows=r, open_=.08 if z0 > 47 and z0 < 50 else 0.)
    for x, w in zip(x3[1:], wide[1:]): m.boxes([(x, -(Y3 - .10), (44.47 + TOP3)/2)], (w, .34, TOP3 - 44.53), tone=T, bevel=.012)
    with P.side(a, e):
        L = b.wide(a, e)
        for z, h, o in ((47.47, .15, .10), (57.36, .15, .10), (58.57, .26, .17)): m.boxes([(L/2, o/2 - .03, z)], (L - .004, o + .06, h), tone=T, bevel=.01)
    m.boxes([((T1 + END3 + .38)/2, -(Y3 + .22), (57.0 + TOP3 + .03)/2)], (END3 + .38 - T1, .36, TOP3 + .03 - 57.), tone=T*.97, bevel=.01)
    white((END3 + .40, Y3 - .04), (END3 + .40, WALL + .4), 44.4, TOP3); q.bay((END3 + .40, WALL + .32), (STEPS[0][0] + .02, WALL + .32), 44.5, 58.05, ROOMS, cols=(.33, .67), rows=(.21, .3, .42, .52, .63, .73, .85, .92)); m.boxes([((END3 + .4 + STEPS[0][0])/2, -(WALL + .45), 58.2)], (STEPS[0][0] - END3 - .4, .4, .36), tone=T, bevel=.01)
    m.boxes([(END3 + .22, -(Y3 + WALL + .2)/2, 57.86)], (.34, WALL - Y3 - .1, 1.7), tone=T*.97, bevel=.01)
    b.back(L1 + [(MULL[-1], 0), (T1, 0)], .3, 37.9, inn=.5); b.back(L2 + [(END2, 1), (T1, 1)], 38., 43.9, inn=.5); b.back([(T1, Y3), (END3, Y3), (END3, 1), (T1, 1)], 44.2, 57.0, inn=.6)


def ground_floor():
    """Shops behind white piers, round pillars, a white ledge and a canopy of glass on steel arms."""
    xs = list(MULL); pts, _, _ = fields(xs, Y1); L1 = curve(T1 + .02, MULL[-1], Y1, 30)
    for i in range(len(pts) - 1):
        a, e = np.array(pts[i]), np.array(pts[i + 1]); d = (e - a)/np.linalg.norm(e - a); w = .48; q.bay(tuple(a + d*(w if i else .1)), tuple(e - d*w), .02, 3.72, SHOPS, cols=(.31, .69), rows=(.56, .80) if i % 3 else (.70,), bar=.06, tone=.9)
        if i % 3 == 1:
            with P.side(tuple(a), tuple(e)): u = b.wide(a, e)/2; [m.tube([(u + s*.09, .10, .9), (u + s*.09, .10, 1.7)], .016, 6, 'HeroPaint', STEEL) for s in (-1, 1)]
    for i in range(1, len(pts) - 1):
        with P.side(pts[i - 1], pts[i + 1]): u = b.wide(pts[i - 1], pts[i]); m.boxes([(u, .06, 1.87)], (.96, .52, 3.78), tone=T*.96, bevel=.015)
    out = turned_out(L1, 2.15); band(turned_out(L1, 1.75), 4.04, .72, .40); ring = turned_out(L1, 1.80); deck(ring + L1[::-1], 3.70, T*.95, 'HeroPaint', up=False); deck(ring + L1[::-1], 4.39, T*.7, 'HeroPaint')
    for x in (-17.35, -11.2, -5.0, 1.3, 7.35, 13.35, 19.15, 24.4): s = max(0, x)/62.; n = np.array([s, -1.])/hypot(s, 1.); X, Yc = x + n[0]*1.72, Y1(x) + n[1]*1.72; P.turned(X, -Yc, [(.36, -.05), (.36, .10), (.31, .12), (.31, 3.72)], n=20, flat_sides=False, tone=T)
    canopy(turned_out(curve(T1 + .3, MULL[-1] + .2, Y1, 17), 2.0), 1.45, 4.58, 1)
    # the floor before the shops: a kerb of beige stone above the street
    edge = turned_out(L1, 2.55); f = np.array([.44, .39, .32]); b.along(edge, [(-.02, FOOT), (0, FOOT), (0, -.10), (.04, -.10), (.04, 0), (-.40, .0)], tone=f, stone=1.2, mat='HeroStone'); deck(edge + L1[::-1], -.003, STREET, 'HeroStep', step=1.2)


def canopy(line, deep, z, every=1):
    """Panes of pale glass on steel arms before a ledge."""
    A = np.array(line); B = np.array(turned_out(line, deep)); g = np.array([.17, .27, .31])
    for i in range(len(A) - 1):
        p = [np.array([*A[i], z]), np.array([*A[i + 1], z]), np.array([*B[i + 1], z + .10]), np.array([*B[i], z + .10])]; c0 = sum(p)/4; p = [c0 + (x - c0)*np.array([.99, .99, 1]) for x in p]
        for dz, s in ((.012, 1), (-.012, -1)): H.world('HeroPaint', [x + (0, 0, dz) for x in p], (0, 0, s), [[0, 1, 2], [0, 2, 3]], g*dice.uniform(.9, 1.1))
        for j in range(4): u, v = p[j], p[(j + 1) % 4]; n = np.cross(v - u, (0, 0, 1.)); H.world('HeroPaint', [u + (0, 0, .012), v + (0, 0, .012), v - (0, 0, .012), u - (0, 0, .012)], n/np.linalg.norm(n)*np.sign(n@((u + v)/2 - c0) or 1), [[0, 1, 2], [0, 2, 3]], g*.8)
    W3 = lambda p, h: (p[0], -p[1], h)
    for i in range(0, len(A), every): m.tube([W3(A[i], z - .10), W3(B[i], z + .02)], .045, 6, 'HeroPaint', GREY*.6); m.tube([W3(A[i], z - .30), W3((A[i] + B[i])/2, z - .06)], .028, 5, 'HeroPaint', GREY*.6)
    for r in (B, (A + B)/2): m.tube([W3(x, z + (.03 if r is B else -.02)) for x in r], .022, 5, 'HeroPaint', GREY*.7)


# --- the white wall in steps, back and east ----------------------------------------------------------------------------------------------------------------------
def window(u, k, w=PW, h=PH, up=.22): return b.win(u + w/2, w, Z(k) + up, Z(k) + up + h, FRAME, ROOMS, cols=(.62,), bars=(.78,), wide=.05, out=.006, deep=.20, edge=.05, bar=.045, sill=.03, open=.05)


def steps():
    bottom = (43.9, 37.6, FOOT)
    for (x0, x1, top), pair, (k0, k1), z0 in zip(STEPS, PAIRS, ROWS, bottom):
        C = [window(x - x0, k) for k in range(k0, k1) for x in pair]; hole = [H.rect(PAIRS[2][0] - x0 + 2.05, 4.1, .05, 3.2)] if z0 == FOOT else []
        x9 = STEPS[2][0] if top == TOPS[1] else x1; white((x0, WALL), (x9, WALL), z0, top, C, hole)
        if x9 < x1: white((x9, WALL), (x1, WALL), TOPS[2], top)
        if hole:
            with P.side((x0, WALL), (x1, WALL)): p = hole[0]; m.around(m.grow(p, -.003), [(0, -.30), (0, .003), (.03, .003), (.034, -.03)], 0., skip_foot=False, tone=T, stone=9.); m.flat([tuple(x) for x in m.grow(p, .03)], -.295, 'HeroStone', b.DARK); m.window(p, -.17, (.25, .5, .75), (.72,), .06, .055, np.array(FRAME), SHOPS, .06)
        y1 = 13.4 if x1 == E else BACK; line = [(x0, WALL), (x1, WALL), (x1, y1), (x0, y1)]; deck(line, top - .55, (.34, .335, .32)); cap(line, top, True)
        for side, nx in ((((x0, y1), (x0, WALL)), -1),): white(*side, 56.9 if top == TOPS[0] else top - .7, top)
        lower = {0: 52., 1: 45.1, 2: FOOT}[STEPS.index((x0, x1, top))]; L = y1 - WALL; ks = range(0, 12) if x1 == E else ()
        white((x1, WALL), (x1, y1), lower, top, [window(u, k) for k in ks for u in (2.2, 4.8, 10.6, 13.2)])
    x0, x1 = STEPS[2][0], E; white((E, 13.4), (30.0, 13.4), FOOT, 45.7, [window(u, k) for k in range(12) for u in (1.6, 4.2)]); white((30.0, 13.4), (30.0, BACK), FOOT, 45.1)


def dark_rooms():
    """What one sees through a window that stands open: dark walls a little behind the white ones."""
    for x0, x1, y0, y1, z0, z1 in ((-35.8, 21.6, 3., BACK, FOOT, 57.), (20., 30., 3., BACK, FOOT, 52.), (W, -33., 10.3, BACK, FOOT, 57.), (STEPS[0][0], 21.8, WALL, 6., 44., 58.8), (21.8, 30., WALL, 6., 38., 52.), (STEPS[2][0], E, WALL, 13.4, FOOT, 45.1), (IN1, T1, FRONT, Y3, 3.5, 53.), (WING[0], -34., WING[1], WING[2], 45., 63.7), (W, -30., PIER[0][1], 10., 45., 53.)): b.back([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, inn=.33)


def rear():
    """Back and the part behind the tower: seen in no photograph. The same panels and windows as on the right."""
    for u0, u1, top, xs in ((0, 8.2, 52.6, (1.8, 4.5)), (8.2, 16.45, 59.4, (1.8, 4.6)), (16.45, 66.5, 57.6, np.arange(1.3, 48.6, 3.72))):
        n = 14 if top < 53 else 16 if top > 59 else 15; C = [window(u, k) for k in range(n) for u in xs]
        white((30. - u0, BACK), (30. - u1, BACK), FOOT, top, C + ([b.win(u + .9, 2.4, .9, 3.0, FRAME, SHOPS, cols=(.5,), wide=.05, out=.006, deep=.2, sill=.03) for u in xs[2:]] if u1 > 60 else []))
    # roof of the long part with the terrace, a glass hall under a bent roof, machines
    x0, x1 = PIER[2][4], STEPS[0][0]; deck([(-35.65, Y3 + .3), (END3 + .40, Y3 + .3), (END3 + .40, WALL + .34), (x1, WALL + .34), (x1, BACK), (T0 + .1, BACK), (T0 + .1, PIER[2][1]), (-35.65, PIER[2][1])], 57.02, (.42, .41, .39), 'HeroRoof', step=5.); cap([(x1 + 8.25, BACK), (W, BACK)], 57.6); m.boxes([((x1 + W)/2, -(BACK - .18), 57.28)], (x1 - W - .06, .34, .62), tone=T*.9)
    X0, X1, y0, y1, z = x0 + .1, HALL, 0.4, 11.5, 57.02; n = 9; U = np.linspace(X0, X1, n + 1)
    for u, v in zip(U[:-1], U[1:]): q.bay((u, y0), (v, y0), z, 60.6, SHOPS + ROOMS[:6], cols=(.25, .5, .75), rows=(.30, .72)); q.bay((v, y1), (u, y1), z, 60.6, ROOMS, cols=(.5,), rows=(.3,))
    white((X1, y0), (X1, y1), z, 60.6); white((X0, y1), (X0, y0), z, 60.6); o = 1.3; Yr = np.linspace(y0 - o, y1 + .5, 13); mid, half = (Yr[0] + Yr[-1])/2, (Yr[-1] - Yr[0])/2; hz = lambda y: 61.5 + 1.9*np.sqrt(np.maximum(1 - ((y - mid)/half)**2, 0)); V = []
    P1 = [(-y, hz(y)) for y in Yr]; prof = [(-y, 60.55) for y in Yr[::-1]]
    with m.at((X0 + X1)/2, 0.):
        for i in range(12): ya, yb = Yr[i], Yr[i + 1]; za, zb = hz(ya), hz(yb); w = (X1 - X0)/2 + .25; t = np.array([0, zb - za, 0]); nn = np.array([0, (zb - za)/hypot(yb - ya, zb - za), (yb - ya)/hypot(yb - ya, zb - za)]); m.put('HeroRoof', [(-w, -ya, za), (w, -ya, za), (w, -yb, zb), (-w, -yb, zb)], [tuple(nn)]*4, m.quads(1), [(-w/2.2, ya/2.2), (w/2.2, ya/2.2), (w/2.2, yb/2.2), (-w/2.2, yb/2.2)], (.40, .41, .42))
        for s in (-1, 1):
            w = s*((X1 - X0)/2 + .25)
            for i in range(12): ya, yb = Yr[i], Yr[i + 1]; m.put('HeroStone', [(w, -ya, 60.55), (w, -yb, 60.55), (w, -yb, hz(yb)), (w, -ya, hz(ya))], [(s, 0, 0)]*4, m.quads(1), np.zeros((4, 2)), T)
    X = (X0 - .25, X1 + .25)
    for a, e in (((X[0], Yr[0]), (X[1], Yr[0])), ((X[1], Yr[-1]), (X[0], Yr[-1]))): white(a, e, 60.55, 61.5, course=.95)
    deck([(X[0], Yr[0]), (X[1], Yr[0]), (X[1], Yr[-1]), (X[0], Yr[-1])], 60.552, T*.9, 'HeroPaint', up=False)
    for x, y, w, d, h in ((17.6, 7.5, 5.2, 6.0, 2.6), (25.5, 6.0, 3.6, 3.2, 1.8), (33.0, 5.0, 3.0, 4.2, 1.7)): z = {17.6: 58.85, 25.5: 52.05, 33.0: 45.15}[x]; m.boxes([(x, -y, z + h/2)], (w, d, h), tone=T*.9, bevel=.02); n = int(h/.22); m.boxes(np.stack([np.full(n, x), np.full(n, -(y - d/2 - .01)), z + .35 + (np.arange(n))*(h - .6)/n], 1), (w*.7, .05, .08), mat='HeroPaint', tone=GREY, bevel=.004)


# --- the tower ---------------------------------------------------------------------------------------------------------------------------------------------------
def visor(front, zt, zm, x0, x1, back, swell):
    """An arched roof, thick in the middle, thin at the tips."""
    n = 24; plan = np.array(q.arc((x0, front), (x1, front), swell, n)); s = np.linspace(-1, 1, n + 1); top = zt + (zm - zt)*(1 - s**2); low = top - (.50 + .42*(1 - s**2)); R = 5; V, U = [], []
    for j in range(R + 1): f = j/R; y = plan[:, 1]*(1 - f) + back*f; V.append(np.stack([plan[:, 0], y, top], 1)); U.append(np.stack([plan[:, 0], y, low], 1))
    F = m.grid_faces(n + 1, R + 1); V, U = np.concatenate(V), np.concatenate(U); g = np.gradient(top, plan[:, 0]); N = np.stack([-g, 0*g, 1 + 0*g], 1); N /= np.linalg.norm(N, axis=1)[:, None]; H.world('HeroPaint', V, np.tile(N, (R + 1, 1)), F, T*.96, V[:, :2]/2.2); H.world('HeroPaint', U, np.tile(-N, (R + 1, 1)), F, T*.80, U[:, :2]/2.2)
    for i in range(n):
        a, e = plan[i], plan[i + 1]; d = e - a; nn = np.array([d[1], -d[0], 0])/np.hypot(*d); k = .97 if i % 2 else 1.; H.world('HeroPaint', [(*a, low[i]), (*e, low[i + 1]), (*e, top[i + 1]), (*a, top[i])], nn, [[0, 1, 2], [0, 2, 3]], T*k)
    for i, sx in ((0, -1), (n, 1)): p = plan[i]; H.world('HeroPaint', [(*p, low[i]), (p[0], back, low[i]), (p[0], back, top[i]), (*p, top[i])], (sx, 0, 0), [[0, 1, 2], [0, 2, 3]], T*.95)


def round_bay():
    A = q.arc((IN0 - .05, FRONT + .10), (IN1 + .05, FRONT + .10), BULGE + .10, 8); L = q.arc((IN0 - .10, FRONT + .10), (IN1 + .10, FRONT + .10), BULGE + .10, 20)
    for k in range(1, 13):
        z0, z1 = Z(k) + (.27 if k > 1 else .34), Z(k + 1) - (.27 if k < 12 else .10); g = [ROOMS[int(dice.integers(0, 24))] for _ in (0, 1)]
        for i in range(8): h = i//4; j = i % 4; q.bay(A[i], A[i + 1], z0, z1, ROOMS, cols=(), rows=(.30, .82), room=(g[h], j/4, (j + 1)/4), bar=.045)
        m.boxes([(A[4][0], -(A[4][1] - .05), (z0 + z1)/2)], (.55, .34, z1 - z0 + .02), tone=T, bevel=.012)
        if k > 1: band(L, Z(k)); q.rail(turned_out(L, .25), Z(k) + BAND/2)
    band(L, 48.68, .96, .42); q.rail(turned_out(L, .30), 49.16); m.boxes([(A[4][0], -(A[4][1] - .12), 49.55)], (.45, .45, 1.0), tone=T, bevel=.02); deck(L + [(IN1 + .5, -10.), (IN0 - .5, -10.)], 49.145, (.38, .37, .36), 'HeroStep')
    b.back(A + [(IN1, -13.), (IN0, -13.)], 7.4, 48.5, inn=.35)
    # above it: glass between slanting cheeks, two arched roofs
    for (xa, xe, y, z0, sw, low), (front, zt, zm, x0, x1) in zip(((-33.2, -22.9, -14.35, 49.13, 1.0, 53.0), (-32.9, -22.7, -11.5, 56.0, 1.0, 58.4)), ARCH):
        n = 14; B = q.arc((xa, y), (xe, y), sw, n); g = [ROOMS[int(dice.integers(0, 24))] for _ in (0, 1, 2)]; under = lambda x: zt + (zm - zt)*(1 - ((2*x - x0 - x1)/(x1 - x0))**2) - .06
        for i in range(n):          # each field of glass ends inside the arched roof above it
            z1 = min(under(B[i][0]), under(B[i + 1][0])); q.bay(B[i], B[i + 1], z0, z1, ROOMS, cols=(), rows=[(z - z0)/(z1 - z0) for z in np.arange(z0 + 1.1, z1 - .5, 1.25)], room=(g[i//5], .2*(i % 5), .2*(i % 5) + .2), open_=.25 if z0 < 50 else 0.)
        b.back(B + [(xe, -8.), (xa, -8.)], z0 - .5, zt - .6, inn=.30); white((xe, y), (xe, -8.1), low, zt - .1); white((xa, -8.1), (xa, y), low, zt - .1); visor(front, zt, zm, x0, x1, -9.0 if z0 < 50 else -8.0, SWELL)


def tower():
    y0, y1, top, _, _ = PIER[0]; C = [b.win(y + .75, 1.5, Z(k) + .22, Z(k) + 2.98, FRAME, ROOMS, cols=(.5,), bars=(.80,), wide=.05, out=.006, deep=.2, edge=.05, bar=.045, sill=0, open=.05) for k in range(1, 14) for y in (2.95,)]
    white((W, y0), (IN0, y0), FOOT, top); white((IN1, y0), (T1, y0), FOOT, top)
    white((T1, y0), (T1, Y3 + .5), FOOT, top, C); white((IN0, y0), (-31.55, y0 + 1.45), 48.3, top); white((-24.65, y0 + 1.45), (IN1, y0), 48.3, top)
    with P.side((T1, y0), (T1, Y3)):
        for k in range(1, 13): L = Y1(0) - y0 if k < 10 else Y2(0) - y0 if k == 11 else 0; L and m.boxes([(L/2 - .1, .03, Z(k))], (L - .25, .12, .13), tone=T, bevel=.01)
    for p in ([(W, y0 + .05), (IN0, y0 + .05), (-31.55, y0 + 1.45), (-31.55, y1 + .1), (W, y1 + .1)], [(IN1, y0 + .05), (T1, y0 + .05), (T1, y1 + .1), (-24.65, y1 + .1), (-24.65, y0 + 1.45)]): deck(p, top - .30, (.36, .36, .35))
    cap([(W, y1), (W, y0), (IN0, y0), (-31.55, y0 + 1.45)], top); cap([(-24.65, y0 + 1.45), (IN1, y0), (T1, y0), (T1, y1)], top)
    # second and third step
    y0, y1, top, x0, x1 = PIER[1]; A, B = -32.7, -22.9; z = PIER[0][2] - .6
    white((x0, y1), (x0, y0), z, top); white((x0, y0), (A, y0), z, top); white((A, y0), (A, y1), z, top); white((B, y1), (B, y0), z, top); white((B, y0), (x1, y0), z, top); white((x1, y0), (x1, y1), z, top); white((-35.72, y1 - .015), (x0, y1 - .015), z, top)
    deck([(T1 - .05, y0), (x1, y0), (x1, y1), (T1 - .05, y1)], z + .01, T*.95, 'HeroPaint', up=False); deck([(T1 - .05, y1), (PIER[2][4], y1), (PIER[2][4], Y3 + .6), (T1 - .05, Y3 + .6)], 53.01, T*.95, 'HeroPaint', up=False)
    for a, e in ((x0, A), (B, x1)): deck([(a, y0), (e, y0), (e, y1), (a, y1)], top - .30, (.36, .36, .35)); cap([(a, y1), (a, y0), (e, y0), (e, y1)], top)
    y0, y1, top, x0, x1 = PIER[2]; line = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, e in zip(line, line[1:] + line[:1]): white(a, e, 53., top)
    deck(line, top - .45, (.34, .335, .32)); cap(line, top, True)
    m.boxes([(x, -(FRONT + .062), 26.8) for x in (W + .062, T1 - .062)], (.11, .11, 52.5), tone=T, bevel=0.)          # behind the joints at the corners
    # small lamps on the piers
    m.boxes([(x, .0 - (FRONT - .05), Z(k) + .75) for k in range(2, 13) for x in (-34.65, -21.85)], (.16, .12, .16), mat='HeroPaint', tone=(.34, .34, .33), bevel=.02)


def west():
    """The side to the west with its long flat bay."""
    y0, y1 = -12.3, 10.2; A = q.arc((W + .05, y1), (W + .05, y0), 1.30, 12); L = q.arc((W + .05, y1 + .1), (W + .05, y0 - .1), 1.30, 24); top = PIER[0][2]
    for k in range(12):
        z0, z1 = Z(k) + .27, Z(k + 1) - (.27 if k < 11 else .72)
        for i in range(12): a, e = np.array(A[i]), np.array(A[i + 1]); d = (e - a)/np.linalg.norm(e - a); s = .17*(i % 2 == 0), .17*(i % 2 == 1); q.bay(tuple(a + d*s[0]), tuple(e - d*s[1]), z0, z1, ROOMS, cols=(.5,), rows=(.30, .82), open_=.05)
        for i in range(0, 13, 2): m.boxes([(A[i][0] - .02, -A[i][1], (z0 + z1)/2)], (.24, .36, z1 - z0 + .02), tone=T, bevel=.012)
        band(L, Z(k), BAND if k else .8)
        if k: q.rail(turned_out(L, .25), Z(k) + BAND/2)
    band(L, 44.52, .82, .42); q.rail(turned_out(L, .30), 44.93); deck(L + [(W + .8, y0), (W + .8, y1)], 44.92, (.38, .37, .36), 'HeroStep'); deck(L + [(W + .8, y0), (W + .8, y1)], 3.862, T*.9, 'HeroPaint', up=False); b.back(A + [(W + 1.5, y0), (W + 1.5, y1)], 4.1, 44.3, inn=.35)
    white((W, y0), (W, FRONT), FOOT, top); white((W, BACK), (W, y1), FOOT, 57.6, [window(u, k) for k in range(15) for u in (2.0,)]); white((W, y1), (W, y0), 44.6, top, [window(u, k, up=.45) for k in (13,) for u in (4., 8., 13., 17.)]); white((W + .6, y1), (W + .6, y0), FOOT, 4.0, [b.win(u, 2.2, .9, 2.9, FRAME, SHOPS, cols=(.5,), wide=.05, out=.006, deep=.2, sill=.03) for u in (4., 8., 12., 16.)])
    for y, s in ((y0, 1), (y1, -1)): H.quad([(W - .02, y, FOOT), (W + .65, y, FOOT), (W + .65, y, 4.0), (W - .02, y, 4.0)], (0, s, 0), 'HeroStone', T*.9)
    white((W, y1), (W, PIER[2][1]), top, 57.6); white((W, PIER[2][1]), (-35.6, PIER[2][1]), 53., 57.6); xw, ya, yb, tw = WING; white((xw, ya), (-35.7, ya), 44.7, tw); white((xw, yb), (xw, ya), 44.7, tw, [window(u, k) for k in (12, 13, 14, 15) for u in (1.6, 5.1)]); white((-35.7, yb), (xw, yb), 44.7, tw); deck([(xw, ya), (-35.6, ya), (-35.6, yb), (xw, yb)], tw - .3, (.35, .345, .33)); cap([(-35.6, yb), (xw, yb), (xw, ya), (-35.6, ya)], tw); deck([(W, PIER[0][1]), (-35.6, PIER[0][1]), (-35.6, PIER[2][1] + .1), (W, PIER[2][1] + .1)], top - .30, (.36, .36, .35)); cap([(W, BACK - .012), (W, PIER[2][1])], 57.6); cap([(W, PIER[2][1]), (W, PIER[0][1])], top)


def portal():
    """The entrance: a wider white bay with glass, a canopy on rods, two doors under a white ceiling."""
    x0, x1 = -34.65, -21.80; y = FRONT; xa, xb = -33.45, -22.70
    for a, e in ((x0, xa), (xb, x1)): white((a, y - .55), (e, y - .55), FOOT, 7.86, wide=1.2); deck([(a, y - .55), (e, y - .55), (e, y + .02), (a, y + .02)], 7.857, T*.9, 'HeroStone')
    for x, s in ((x0, -1), (x1, 1)): p = [(x, y + .02), (x, y - .55)]; white(*(p if s < 0 else p[::-1]), FOOT, 7.86)
    A = q.arc((xa, y - .40), (xb, y - .40), 1.75, 8); L = q.arc((xa - .15, y - .45), (xb + .15, y - .45), 1.80, 22); g = [ROOMS[int(dice.integers(0, 24))] for _ in (0, 1)]
    for i in range(8): j = i % 4; q.bay(A[i], A[i + 1], 4.30, 7.05, ROOMS, cols=(), rows=(.30, .80), room=(g[i//4], j/4, j/4 + .25), bar=.05)
    m.boxes([(A[4][0], -(A[4][1] - .05), 5.7)], (.55, .34, 2.8), tone=T, bevel=.012); band(L, 7.43, .84, .30); band(L, 4.02, .60, .22); deck(L + [(xb, y + .5), (xa, y + .5)], 7.82, T*.8, 'HeroStone'); deck(L + [(xb, y + .5), (xa, y + .5)], 3.73, T*.95, 'HeroPaint', up=False); b.back(A + [(xb, y + .3), (xa, y + .3)], 4., 7.3, inn=.3)
    yd = y - .10; white((xa, y - .55), (xa, y - .02), FOOT, 3.8); white((xb, y - .02), (xb, y - .55), FOOT, 3.8); deck(L + [(xb, y + .3), (xa, y + .3)], 7.03, T*.9, 'HeroPaint', up=False)
    for a, e in ((xa + 1.05, -28.55), (-27.75, xb - .98)):
        q.bay((a, yd), (e, yd), .02, 3.74, SHOPS[1::2], cols=(.24, .5, .76), rows=(.68, .84), bar=.07, tone=1.0)
        with P.side((a, yd), (e, yd)): u = b.wide((a, yd), (e, yd))/2; [m.tube([(u + s*.12, .12, .8), (u + s*.12, .12, 1.9)], .018, 6, 'HeroPaint', STEEL) for s in (-1, 1)]
    for a, e in ((xa - .05, xa + 1.05), (-28.55, -27.75), (xb - .98, xb + .05)): m.boxes([((a + e)/2, -(yd - .02), 1.85)], (e - a, .34, 3.82), tone=T*.97, bevel=.012)
    b.back([(xa + .3, yd + .35), (xb - .3, yd + .35), (xb - .3, -13.), (xa + .3, -13.)], -.2, 3.9, inn=.0)
    line = q.arc((-35.6, y - .70), (-20.9, y - .70), 2.0, 14); canopy(line, 2.3, 4.30, 2); B = turned_out(line, 1.9)
    for i in (2, 5, 9, 12):
        t = turned_out(L, .30); j = int(np.argmin([abs(p[0] - line[i][0]*.8 - .2*-28.25) for p in t])); a = (t[j][0], -t[j][1], 7.45)
        for k in (max(0, i - 1), min(14, i + 1)): m.tube([a, (B[k][0], -B[k][1], 4.42)], .022, 5, 'HeroPaint', GREY*.8)
    # drum of the revolving door, two boxes with clipped box trees
    n = 6; cx = (-27.75 + xb - .98)/2; D = [(cx - 1.25*cos(pi*i/n), yd - .06 - .72*sin(pi*i/n)) for i in range(n + 1)]
    for i in range(n): q.bay(D[i], D[i + 1], .02, 2.45, SHOPS, cols=(), rows=(), room=(SHOPS[0], i/6, (i + 1)/6), bar=.05)
    b.along(D, [(-.02, 2.44), (.06, 2.44), (.06, 2.76), (-.02, 2.76)], tone=FRAME, mat='HeroPaint'); deck(D, 2.75, FRAME, 'HeroPaint')
    for x in (-33.0, -23.3): m.boxes([(x, -(yd - 1.35), .26)], (.72, .72, .52), mat='HeroPaint', tone=(.52, .52, .50), bevel=.02); th = np.linspace(-pi/2 + .3, pi/2, 9); P.turned(x, -(yd - 1.35), [(.46*cos(t) + .001, .92 + .44*sin(t)) for t in th], n=14, flat_sides=False, mat='HeroGrass', tone=(.045, .075, .025))
    # the floor before the door, four steps to the street
    f = np.array(STREET)
    for i in range(4): z = -.15*i; y2 = y - 3.9 - .34*i; xw = .02*i; m.boxes([((T0 + T1)/2 - .2, -(y2 + y + .1)/2, (z + FOOT)/2)], (T1 - T0 + .9 + xw, y + .1 - y2, z - FOOT), mat='HeroStep', tone=f*dice.uniform(.94, 1.06), bevel=.01)


def crown():
    """On top: a drum of blue glass with a flat dome and a mast, inside a frame of steel girders."""
    cx, cy, r, z0, z1 = -27.1, -2.6, 3.75, 64.80, 73.0; n = 20; pts = [(cx + r*cos(2*pi*i/n), cy + r*sin(2*pi*i/n)) for i in range(n + 1)]
    for i in range(n): q.bay(pts[i], pts[i + 1], z0, z1, ROOMS[20:24] + ROOMS[:4], cols=(), rows=(.25, .5, .75), bar=.05)
    b.along(pts[:-1], [(-.10, z1 - .05), (.14, z1 - .05), (.14, z1 + .22), (-.10, z1 + .24)], closed=True, tone=T, mat='HeroPaint'); R = 6
    for j in range(R):
        a0, a1 = [t/R for t in (j, j + 1)]; f = lambda t: ((r - .02)*cos(t*pi/2), z1 + .15 + 1.5*sin(t*pi/2)); (ra, za), (rb, zb) = f(a0), f(a1)
        for i in range(n):
            t0, t1 = 2*pi*i/n, 2*pi*(i + 1)/n; p = [(cx + ra*cos(t0), cy + ra*sin(t0), za), (cx + ra*cos(t1), cy + ra*sin(t1), za), (cx + rb*cos(t1), cy + rb*sin(t1), zb), (cx + rb*cos(t0), cy + rb*sin(t0), zb)]; tm = (t0 + t1)/2; k = (a0 + a1)/2*pi/2; H.world('HeroRoof', p if j < R - 1 else p[:3], (cos(tm)*cos(k), sin(tm)*cos(k), sin(k)), [[0, 1, 2], [0, 2, 3]] if j < R - 1 else [[0, 1, 2]], (.10, .19, .29))
    s = np.array([.50, .50, .49]); W3 = lambda x, y, z: (x, -y, z); tube = lambda p, q_, w=.05: m.tube([W3(*p), W3(*q_)], w, 4, 'HeroPaint', s)
    zt = z1 + 1.55                                                                  # mast
    for dx, dy in ((-.38, -.38), (.38, -.38), (.38, .38), (-.38, .38)): tube((cx + .5 + dx, cy + dy, zt - .5), (cx + .5 + dx*.8, cy + dy*.8, zt + 3.4), .05)
    for i in range(5): z = zt + .1 + .75*i; [tube((cx + .5 + a*.36, cy + b_*.36, z), (cx + .5 + c_*.36, cy + d_*.36, z + (.75 if i % 2 else 0)), .028) for a, b_, c_, d_ in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    tube((cx + .36, cy, zt + 3.2), (cx + .36, cy, zt + 6.2), .045); tube((cx + .72, cy, zt + 3.2), (cx + .72, cy, zt + 5.2), .035); m.boxes([W3(cx + .5, cy, zt + 3.4)], (.8, .8, .08), mat='HeroPaint', tone=s, bevel=.01)
    x0, x1, y0, y1, zb, zl, zm_, zh = -35.0, -20.25, -8.0, 2.8, 64.9, 67.95, 69.25, 70.6; g = 1.35          # the frame
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            c4 = [(x, y), (x + sx*g, y), (x + sx*g, y + sy*g), (x, y + sy*g)]
            for p in c4: tube((*p, zb), (*p, zh), .10)
            Zs = np.linspace(65.5, zh, 5)
            for a, e in zip(c4, c4[1:] + c4[:1]):
                for i in range(5): tube((*a, Zs[i]), (*e, Zs[i]), .065)
                for i in range(4): tube((*(a if i % 2 else e), Zs[i]), (*(e if i % 2 else a), Zs[i + 1]), .055)
    for a, e in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        a, e = np.array(a), np.array(e); L = np.linalg.norm(e - a); d = (e - a)/L; k = max(4, round((L - 2*g)/1.35)); S = np.linspace(g, L - g, k + 1); at = lambda t, z: (*(a + d*t), z)
        for z in (zl, zm_, zh): tube(at(g, z), at(L - g, z), .09)
        for i, t in enumerate(S):
            if 0 < i < k: tube(at(t, zl), at(t, zh), .06)
            if i < k: h = S[i + 1]; tube(at(t if i % 2 else h, zl), at(h if i % 2 else t, zm_), .055); tube(at(h if i % 2 else t, zm_), at(t if i % 2 else h, zh), .055)


def fair(V, N, a):
    """The white panels between two windows have their corners behind the frames: they keep the light of the open wall."""
    return np.where((abs(N[:, 2]) < .5) & (V[:, 2] > 4.6), np.maximum(a, .80), a)


def build(parts=None):
    b.dress(WHITE, spread=((1., .5), (.985, .2), (1.012, .2), (.972, .06), (1.02, .04)), hue=.004, seed=2008, mortar=.30)
    for f in (glass_front, ground_floor, steps, dark_rooms, rear, round_bay, tower, west, portal, crown):
        if not parts or f.__name__ in parts: f()


def hull():
    h = m.hull_box; p = m.hull_prism; h(W, STEPS[0][1], 0., BACK + .07, FOOT, 57.6); (x0, x1, t0), (x2, x3, t1), (x4, x5, t2) = STEPS; h(x0, x1, WALL, BACK + .07, 40., t0 + .06); h(x1 - .1, x3, WALL, BACK + .07, FOOT, t1 + .06); h(x3 - .1, x5 + .04, WALL, 13.4, FOOT, t2 + .06)
    def prism(Y, a, e, n, o, z0, z1):
        X = np.linspace(a, e, n + 1)
        for u, v in zip(X[:-1], X[1:]): p([(u, Y(u) - o), (v, Y(v) - o), (v, .5), (u, .5)], z0, z1)
    prism(Y1, T1, 0., 1, .30, FOOT, 38.5); prism(Y1, 0., MULL[-1], 7, .30, FOOT, 38.5); prism(Y1, T1, 0., 1, 2.50, 3.68, 4.4); prism(Y1, 0., MULL[-1], 7, 2.50, 3.68, 4.4); prism(Y1, T1, 0., 1, 2.59, FOOT, 0.); prism(Y1, 0., MULL[-1], 7, 2.59, FOOT, 0.); prism(Y2, T1, 0., 1, .40, 38., 44.7); prism(Y2, 0., END2, 5, .40, 38., 44.7); h(T1, END3 + .4, Y3 - .2, .5, 44., TOP3); h(END3 + .3, x0 + .1, WALL + .3, .5, 44., 58.3)
    for x in (-17.35, -11.2, -5.0, 1.3, 7.35, 13.35, 19.15, 24.4): s = max(0, x)/62.; n = np.array([s, -1.])/hypot(s, 1.); X, Yc = x + n[0]*1.72, Y1(x) + n[1]*1.72; h(X - .3, X + .3, Yc - .3, Yc + .3, -.1, 3.8)
    y0, y1, t, a, e = PIER[0]; h(a, IN0, y0, .5, FOOT, t); h(IN1, e, y0, .5, FOOT, t); h(IN0 - .1, IN1 + .1, -12.5, .5, FOOT, 56.5); y0, y1, t, a, e = PIER[1]; h(a, -32.7, y0, y1 + .1, 50., t); h(-22.9, e, y0, y1 + .1, 50., t); y0, y1, t, a, e = PIER[2]; h(a, e, y0, y1, 50., t + .06)
    A = q.arc((IN0 - .1, FRONT + .1), (IN1 + .1, FRONT + .1), BULGE + .5, 8); p(A + [(IN1, -12.), (IN0, -12.)], 7.8, 49.1); A = q.arc((-33.6, FRONT - .4), (-22.55, FRONT - .4), 2.1, 8); p(A + [(-22.55, -13.), (-33.6, -13.)], 3.7, 7.86); h(-34.65, -33.45 + 1.05, FRONT - .55, FRONT + .1, FOOT, 7.86); h(-22.70 - .98, -21.8, FRONT - .55, FRONT + .1, FOOT, 7.86); h(-34., -22., FRONT - .1, -12., FOOT, 3.9)
    for f, zt, zm_, a, e in ARCH: A = np.array(q.arc((a, f), (e, f), SWELL, 8)); p([tuple(x) for x in A] + [(e, -8.2), (a, -8.2)], zt - .5, zm_ - .3)
    h(WING[0], -35.6, WING[1], WING[2], 44.8, WING[3] + .06); A = q.arc((W + .05, 10.3), (W + .05, -12.4), 1.69, 8); p(A + [(W + 1., -12.4), (W + 1., 10.3)], 3.86, 44.9); h(W, -20., -15.85 - 3.9, FRONT, FOOT, 0.); h(W - .2, T1 + .2, FRONT - 4.99, FRONT - 3.8, FOOT, -.30)
    n = 10; p([(-27.1 + 3.85*cos(2*pi*i/n), -2.6 + 3.85*sin(2*pi*i/n)) for i in range(n)], 65., 74.2); h(-35.05, -20.2, -8.05, 2.85, 67.9, 70.65); h(PIER[2][4], HALL + .25, -.9, 12., 57.5, 62.8); [h(x, x + 1.35, y, y + 1.35, 65., 68.) for x in (-35., -21.6) for y in (-8., 1.45)]
