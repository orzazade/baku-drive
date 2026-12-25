"""What stands on the two roofs: the long dark house with brick-red slats round the glass tower, its roof with the wide edge, the pergola at the rounded end, the skylight and the machines of the low part."""
import numpy as np
import shape as S
import curtain as cw, lattice as lt
from way import Way, boxes, band, wall
from walls import RED, NAVY, BLACK, GREY, LIGHT, GLASSY, near, face, free

STEEL, WALL = (.060, .068, .075), (.070, .078, .086); r = np.random.default_rng(36); Z0, Z1, Z2, Z3 = S.DECK, 32.7, 35.3, S.PENT
F = lambda u, d: tuple(S.FRONT.at(u, 0., -d)[:2]); X = lambda x: float(np.interp(x, S.FRONT.p[:, 0], S.FRONT.s))
ARC = S.CURVE.at(np.linspace(6., S.CURVE.long - 1.5, 26), 0., -3.4)[:, :2]
A_END, B_END = 30.2, 78.
# the walls of the house, against the clock: rounded end to the front, along the front to the tower; the front west of the tower; west; back
PARTS = [('front', Way(np.concatenate([ARC[2:-2], [F(u, 3.4) for u in np.linspace(S.STEP + 3.6, X(A_END), 14)]]))), ('west', Way([F(u, 3.4) for u in np.linspace(X(B_END), S.FRONT.long - 3.3, 12)] + [(123., 28.4), (-6.5, 28.4), tuple(ARC[2])]))]
_a, _b = PARTS[0][1], PARTS[1][1]; _v = _a.seg[0] + _b.seg[-1]; _a.corner[0] = _b.corner[-1] = _v/(_v@_v/2)          # the two lines meet at the back of the rounded end: one mitre for both
CLOSE = [Way([PARTS[0][1].p[-1], (A_END, -15.), (44., 2.), (60., -4.)]), Way([(60., -4.), (B_END, -14.), PARTS[1][1].p[0]])]


def plan(over=0.):
    a, b = PARTS[0][1], PARTS[1][1]; g = lambda w: w.at(np.linspace(0, w.long, int(w.long/1.5)) if over == 0 else np.unique(np.concatenate([w.s, np.linspace(0, w.long, int(w.long/1.5))])), 0., over)[:, :2]; p = np.concatenate([g(a), [(A_END, -15.), (44., 2.), (60., -4.), (B_END, -14.)], g(b)]); keep = np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > .05; return p[keep]


def house():
    for name, w in PARTS:
        L = w.long; wall(w, 0, L, Z0 - .1, Z3 - .3, -.25); k = w.cut(0, L, 1.5); mid = (k[:-1] + k[1:])/2; m = len(mid); g = r.random(m); room = np.repeat(r.random(m//4 + 1) < .68, 4)[:m]
        for z0, z1 in ((Z0, Z1 - .35), (Z1 + .02, Z2)):
            on = room if z0 == Z0 else np.roll(room, 2); f = face(w, -.06); f.inside = (lambda a, z, k=k, on=on: np.where(on[np.clip(np.searchsorted(k, a, side='right') - 1, 0, m - 1)], 1., 1.)); lt.panes(f, k, [z0 + .1], [z1], kind='room', tone=(.62, .70, .74), even=.08, skip=lambda a, z, k=k, on=on: ~on[np.clip(np.searchsorted(k, a, side='right') - 1, 0, m - 1)]); boxes(w, k[:-1][~on], k[1:][~on], z0, z1, -.12, 0., 'Plate', WALL, .08, gap=.006)
            boxes(w, k[1:-1] - .035, k[1:-1] + .035, z0, z1 - .02, -.2, .03, 'Frame', BLACK); band(w, 0, L, z0 - .02, z0 + .12, -.2, .05, 'Frame', BLACK); band(w, 0, L, z1 - .10, z1, -.2, .04, 'Frame', BLACK)
        band(w, 0, L, Z1 - .35, Z1, -.3, 1.7, 'Frame', STEEL)          # the balcony of the upper storey
        # groups of brick-red slats from the balcony up to the roof, and lower ones below it
        x = 1.
        while x < L - 3:
            n = int(r.integers(3, 8)); u = x + np.arange(n)*.34; lo = r.random() < .75; boxes(w, u, u + .11, Z0 if lo else Z1, Z2 + .1, 1.72, 1.98, 'Plate', np.array(RED)*(.72, .66, .70), .08); x += n*.34 + r.choice([1.6, 2.6, 3.8, 5.2, 7.4])
        for a, b in rails(L): boxes(w, a, b, Z1 + .05, Z1 + 1.12, 1.52, 1.56, 'Glass', (.42, .50, .52)) if False else glassrail(w, a, b)
    for w in CLOSE:
        wall(w, 0, w.long, Z0 - .1, Z3 - .3, -.25); k = w.cut(0, w.long, 1.5); boxes(w, k[:-1], k[1:], Z0, Z2, -.12, 0., 'Plate', WALL, .08, gap=.006)


def rails(L): k = np.arange(4., L - 6, 13.); return [(a, min(L - 1, a + float(r.choice([5.6, 7.4, 9.2])))) for a in k]


def glassrail(w, a, b):
    k = w.cut(a, b, 1.6); boxes(w, k[:-1] + .03, k[1:] - .03, Z1 + .04, Z1 + 1.05, 1.48, 1.52, 'Plate', (.22, .27, .28), .05); boxes(w, k[:-1], k[1:], Z1 + 1.05, Z1 + 1.11, 1.46, 1.54, 'Frame', LIGHT)


def cover():
    """The roof with its wide dark edge; at the rounded end it opens into a pergola."""
    for (name, w), e in zip(PARTS, (0., .007)): band(w, 0, w.long, Z2 + e, Z3 - e, -.4, 2.9, 'Frame', STEEL, 2.4); band(w, 0, w.long, Z2 + .1 + e, Z3 + .06 - e, 2.9, 3.0 - e, 'Frame', GREY, 2.4)
    for w, e in zip(CLOSE, (.013, .019)): band(w, 0, w.long, Z2 + e, Z3 - e, -.4, .35, 'Frame', STEEL)
    cw.top(plan(-.3), Z3 - .12, 'Roof', (.25, .25, .245)); c = plan()
    w = PARTS[0][1]; u = np.arange(2., 34., .9); boxes(w, u, u + .12, Z2 - .28, Z2 - .02, .1, 2.8, 'Plate', np.array(RED)*.8, .05)          # beams under the edge at the rounded end
    for x, y, a, b, z in ((5., -4., 9., 5., 2.2), (16., 14., 6., 4., 1.8), (92., 5., 10., 6., 2.4), (106., -8., 5., 4., 1.7), (100., 19., 12., 3., 1.5), (-12., 12., 5., 5., 1.9), (66., 26., 5., 2.6, 1.4), (22., 25., 7., 2.4, 1.3)): cw.slab(np.array([(x - a/2, y - b/2), (x + a/2, y - b/2), (x + a/2, y + b/2), (x - a/2, y + b/2)]), Z3 - .2, Z3 - .12 + z, 'Frame', np.array((.40, .41, .41))*r.uniform(.8, 1.1))


def decks():
    cw.top(cw.inset(S.high(), .46), S.DECK, 'Roof', (.26, .26, .255)); p = S.low(); n = len(p) - 2; d = np.where(np.arange(len(p)) < 59, .30, np.where(np.arange(len(p)) < n - 1, -.25, .30)); cw.top(cw.inset(p, d), S.LOWDECK, 'Roof', (.30, .30, .29))
    for w, a, b in ((S.FRONT, .45, S.STEP), (S.EAST, .29, S.EAST.long - .45), (S.SOUTH, S.SW[0] + 8.55, S.SOUTH.long - .29)): wall(w, a, b, S.LOWDECK - .1, S.BOX + .1, -.5, 'Roof', (.24, .24, .235), -1.)
    # the skylight over the hall of the shops, long and low, and machines
    q = lambda x, y, a, b: np.array([(x - a/2, y - b/2), (x + a/2, y - b/2), (x + a/2, y + b/2), (x - a/2, y + b/2)])
    cw.slab(q(-71., -3., 62., 11.), S.LOWDECK - .05, S.LOWDECK + .75, 'Plate', (.5, .5, .49)); zr, zt = S.LOWDECK + .75, S.LOWDECK + 2.5; Y = (-8.2, 2.2); x = np.linspace(-101.4, -40.6, 39)
    for s, y in ((-1, Y[0]), (1, Y[1])):
        A, B = [np.array([v, y, zr]) for v in (x[0], x[-1])], [np.array([v, -3. , zt]) for v in (x[0], x[-1])]; w = cw.flat_wall((A[0], A[1], B[1], B[0]), np.array([0, s*1., 1.])); f = lt.Face(lambda a, b, y=y: np.stack([x[0] + a, y + (-3. - y)*b/5.48, zr + (zt - zr)*b/5.48], -1), np.array([0, s*1., 2.])); a = x - x[0]; lt.panes(f, a, [0., 2.74], [2.74, 5.48], kind='bare', tone=(.9, 1., 1.02), even=.05); lt.uprights(f, a, [-.2], [5.44], .07, .05, .1, tone=(.5, .5, .5)); lt.ledges(f, a, [2.74], .06, .045, .1, tone=(.5, .5, .5))
    for v, s in ((x[0], -1.), (x[-1], 1.)): cw.plate([(v, Y[0], zr), (v, Y[1], zr), (v, -3., zt)] if s > 0 else [(v, Y[1], zr), (v, Y[0], zr), (v, -3., zt)], (s, 0, 0), 'Plate', (.45, .45, .44))
    cw.slab(q(-71., -3., 61.2, .24), zt - .12, zt + .10, 'Frame', (.5, .5, .5))
    for x, y, a, b, z in ((-108., -18., 8., 5., 2.4), (-97., -20., 6., 5., 2.1), (-84., 19., 9., 5., 2.5), (-70., 20., 5., 4., 1.8), (-55., 21., 11., 6., 2.7), (-36., 18., 4., 6., 2.), (-30., -22., 7., 5., 2.3), (-52., -23., 5., 3., 1.6), (-104., 12., 4., 8., 2.), (-20.5, -26., 3., 4., 1.6)): cw.slab(q(x, y, a, b), S.LOWDECK - .05, S.LOWDECK + z, 'Frame', np.array((.42, .43, .43))*r.uniform(.8, 1.1)); cw.slab(q(x, y, a*.6, b*.6), S.LOWDECK + z - .02, S.LOWDECK + z + .25, 'Frame', (.2, .2, .2))
    for x, y, a in ((-80., 12., 22.), (-45., 11., 14.), (-90., -13., 18.)): cw.slab(q(x, y, a, .9), S.LOWDECK + .35, S.LOWDECK + 1.0, 'Frame', (.52, .53, .53)); [cw.slab(q(x + s, y, .12, .7), S.LOWDECK - .05, S.LOWDECK + .37, 'Frame', (.3, .3, .3)) for s in np.arange(-a/2 + 1, a/2, 3.)]


def build(): decks(); house(); cover()
