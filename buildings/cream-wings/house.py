"""Cream stone office house on Hasan bey Zardabi avenue: two wings with high arched windows in the ground floor, in the middle three floors of dark glass that stand out over round columns, over them a wavy stone edge with small arched windows; a dark steep roof with arched dormers; a stone fence with iron bars.
x along the avenue (to the north-east), y to the back, z up from the pavement. A wing goes back behind the left half."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, D0, D1, FACE = 21.05, -23.23, -2.4, -22.40; BACK = (-16.75, -.25, 23.2)          # the block, its glass front, its back, the face of the wings; the wing behind
FOOT, F1, F2, F3, EAVE, TOP = -3.3, 6.5, 9.95, 13.4, 17.6, 20.5; HALL = -19.0      # ground, three floors, eave, top of the steep roof; the wall behind the columns
MID = 10.55                                                                      # half of the glass front
S, SLATE, FRAME, PANEL, IRON = lin('d9cdae')*.88, lin('5b5a60')*.75, np.array([.045, .047, .052]), np.array([.105, .092, .084]), np.array([.030, .032, .034])
COLS = (-9.95, -3.45, 3.45, 9.95); FENCE = -33.4
EDGE = [(0, 0), (.10, .02), (.10, .14), (.22, .22), (.22, .32), (.50, .42), (.50, .58), (.62, .64), (.62, .74), (0, .80)]
BELT = [(0, 0), (.08, .03), (.08, .12), (.17, .17), (.17, .27), (0, .31)]


def grooved(s, a, c, z0, z1, o=.09):
    """A flat pillar of stones with deep lines between them."""
    s.box(a + .05, c - .05, -.012, o*.4, z0, z1, 'HeroStone', S*.86); n = round((z1 - z0)/.43); z = np.linspace(z0, z1, n + 1); s.box(a, c, .0, o, z[:-1] + .03, z[1:] - .03, 'HeroStone', S*(1 + t.dice.normal(0, .025, n))[:, None])


def windows(s, pairs, a, c, arches=True, corners=(True, True), mid=()):
    """A wing wall: groups of two windows over one high arch, floor by floor."""
    H, A = [], []
    for m, g in pairs:
        if arches: A.append((m, min(3.1, g + 1.15), .55, 5.95, .95))
        for q in (m - g/2, m + g/2): H += [(q, 1.3, f + .72, f + 2.72, None) for f in (F1, F2, F3)] + ([] if arches else [(q, 1.3, 1.2, 3.3, None)])
    t.wall(s, a, c, F1 - .1, EAVE - .6, H if arches else [q for q in H if q[2] > F1], tone=S); t.wall(s, a, c, FOOT, F1 - .1, A if arches else [q for q in H if q[2] < F1], tone=S*.98)
    for q in H: t.window(s, q, split=(2, 1), o=-.24, tone=FRAME, bar=.05); m, w, f, e, _ = q; s.box(m - w/2, m + w/2, -.23, -.19, f + .85, f + .92, 'HeroPaint', FRAME); s.box(m - w/2 - .16, m + w/2 + .16, -.05, .13, f - .14, f - .005, 'HeroStone', S*1.03); s.box(m - w/2 - .10, m + w/2 + .10, .0, .05, e + .01, e + .16, 'HeroStone', S*1.03)
    for q in A: t.window(s, q, split=(3, 3), o=-.26, tone=FRAME, bar=.06); t.surround(s, q, .22, .07, tone=S*1.03, key=False); m, w, *_ = q; s.box(m - w/2, m + w/2, -.25, -.17, 2.9, 3.25, 'HeroPaint', FRAME*1.3)
    for f in (F1, F2, F3): t.moulding(s, 0., s.L, f - .02 - (.12 if f == F1 else 0.), prof=BELT, high=1.3 if f == F1 else 1., deep=1.35 if f == F1 else 1., tone=S*1.02)
    s.box(a, c, .0, .07, FOOT, .50, 'HeroStone', S*.84)


def dormer(s, m, w=3.0):
    """An arched window in the steep roof."""
    q = (m, w, EAVE + .55, EAVE + 2.35, .85); p, r = t.arch(m, w, q[3], .85, grow=.24), t.arch(m, w, q[3], .85); P = [(m - w/2 - .24, EAVE + .02)] + p + [(m + w/2 + .24, EAVE + .02)]
    s.plate(P, -2.2, -.50, 'HeroRoof', SLATE*.9); s.plate(p + r[::-1], -.50, .02, 'HeroStone', S*1.02); s.box([m - w/2 - .24, m + w/2], [m - w/2, m + w/2 + .24], -.50, .018, EAVE, q[3] - .85, 'HeroStone', S*1.02); s.box(m - w/2, m + w/2, -.50, .06, EAVE, EAVE + .55, 'HeroStone', S)
    t.window(s, q, split=(3, 1), o=-.20, tone=FRAME, bar=.06)


def middle():
    """The glass front over its columns, and the hall behind."""
    s = Side((-MID, D0), (MID, D0)); L = s.L; deep = HALL - D0; back = FACE - D0 + .46; lo = F1 - .55
    b.box(-MID, MID, D0 + .06, HALL + .45, lo, lo + .3, 'HeroStone', S*.93); s.box(0., L, -.5, .0, lo + .30, F1 + .16, 'HeroStone', S); t.ledge([(-MID, FACE), (-MID, D0), (MID, D0), (MID, FACE)], F1 - .52, prof=BELT, deep=1.2, high=1.6, tone=S*1.02)
    Z = (F1, F2, F3, EAVE - .72)
    for i in range(3):
        f, e = Z[i] + .16, Z[i + 1] - .28; s.box(0., L, -back, -.12, f, e, 'Glazing', (.050, .064, .072)); s.box(-.02, L + .02, -back, .06, e, e + .44, 'HeroStone', S)
        for j in range(3):
            u = j*L/3; g = L/3; x = u + np.array([.0, .55, 1.12, 2.72, 4.32, 5.92, 6.49]); x[-1] = u + g - .55; wide = np.diff(x)
            s.box([u + .0, x[-1]], [x[1], u + g], -.12, -.03, f, e, 'HeroMetal', PANEL); mid = f + (e - f)*.36
            s.box(x[1], x[-1], -.115, -.05, f, mid, 'HeroMetal', PANEL*1.35*(1, 1.06, 1.16)); s.box(x[1:] - .035, x[1:] + .035, -.12, .02, f, e, 'HeroMetal', FRAME); s.box(x[1], x[-1], -.12, .012, [f, mid - .035, e - .07], [f + .07, mid + .035, e], 'HeroMetal', FRAME)
            for a, c in zip(x[1:-1], x[2:]):
                if c - a > 1. and t.dice.random() < .62: s.box(a + .06, c - .06, -.118, -.09, mid + .035 + (e - mid)*(.0 if t.dice.random() < .6 else .4), e - .07, 'HeroPaint', np.array([.50, .52, .52])*t.dice.uniform(.8, 1.05))
    # the wavy wall over the glass
    n = 60; U = np.linspace(0., L, n + 1); v = np.abs(U - L/2)/(L/2); Y = np.where(v < .30, 1.15 + .55*np.cos(v/.30*pi/2)**.8, np.where(v < .72, .95, .55 + .60*np.cos((v - .72)/.28*pi/2)**.8 - .20)); hi = 20.0 + Y; q = [(L*(i + .5)/9, .62, 18.0, 19.15, .31) for i in range(9)]
    t.wall(s, 0., L, EAVE - .70, 19.9, q, tone=S); s.plate([(L, 19.9), (0., 19.9)][::-1] + [(u, z) for u, z in zip(U[::-1], hi[::-1])], -.45, .0, 'HeroStone', S)
    for a, c, y, z in zip(U[:-1], U[1:], hi[:-1], hi[1:]): s.plate([(a, y - .02), (c, z - .02), (c, z + .16), (a, y + .16)], -.52, .16, 'HeroStone', S*.93)
    for m, w, f, e, r in q: t.window(s, (m, w, f, e, r), split=(1, 1), o=-.24, tone=FRAME, bar=.045); s.box(m - .45, m + .45, -.02, .11, f - .12, f - .005, 'HeroStone', S*1.03); t.surround(s, (m, w, f, e, r), .10, .05, tone=S*1.03, key=False)
    t.ledge([(-MID, FACE), (-MID, D0), (MID, D0), (MID, FACE)], EAVE - .52, prof=BELT, deep=1.6, high=1.2, tone=S*1.02)
    for x, y in ((-MID + .005, D0), (MID - .455, D0)): b.box(x, x + .45, D0 + .53, FACE + 1.1, EAVE - .7, 20.46, 'HeroStone', S)
    b.box(-MID + .45, MID - .45, D0 + .45, D0 + 4.2, 19.7, 19.95, 'HeroRoof', SLATE)
    # the hall front
    r = Side((-MID, HALL), (MID, HALL)); A = [(3.1, 2.9, .3, 5.4, .8), (L - 3.1, 2.9, .3, 5.4, .8)]; C = [(L/2, 5.2, .10, 3.0, None), (L/2, 1.5, 3.9, 5.5, None), (L/2 - 2.4, 1.5, 3.9, 5.5, None), (L/2 + 2.4, 1.5, 3.9, 5.5, None)]
    t.wall(r, 0., 5.2, FOOT, lo, A[:1], tone=S*.96); t.wall(r, L - 5.2, L, FOOT, lo, A[1:], tone=S*.96); a, c = 5.2, L - 5.2; t.wall(r, a, c, FOOT, 3.4, C[:1], tone=S*.96); t.wall(r, a, c, 3.4, lo, C[1:], tone=S*.96)
    [t.window(r, q, split=(2, 3), o=-.24, tone=FRAME) for q in A]; [t.window(r, q, split=(2, 1), o=-.24, tone=FRAME) for q in C[1:]]; m, w, f, e, _ = C[0]; r.box(m - w/2, m + w/2, -.36, -.30, f, e, 'Glass', (.030, .038, .042)); x = np.linspace(m - w/2 + .04, m + w/2 - .04, 5); r.box(x - .04, x + .04, -.30, -.2, f, e, 'HeroMetal', FRAME); r.box(m - w/2, m + w/2, -.30, -.205, [f, 2.3, e - .08], [f + .08, 2.4, e], 'HeroMetal', FRAME)
    r.box(m - 3.4, m + 3.4, .0, 1.9, 3.12, 3.34, 'HeroMetal', FRAME*1.2)
    b.box(-MID + .02, MID - .02, D0 - .1, HALL + .3, FOOT, .12, 'HeroStep', S*.55); b.box(-MID + 1., MID - 1., D0 - .5, D0 - .1, FOOT, .02, 'HeroStep', S*.52)
    for x in COLS: t.column(s, x + MID, -.55, .12, lo - .02, .40, tone=S*1.02)


def wings():
    for x0 in (-W, MID):
        s = Side((x0, FACE), (x0 + W - MID, FACE)); L = s.L; windows(s, ((2.95, 1.95), (L - 2.55, 1.95)), 0., L); left = x0 < 0
        for a in ((0., .95), (4.95, 5.85)) if left else ((L - .95, L), (L - 5.85, L - 4.95)): grooved(s, *a, .5, F1 - .2); [grooved(s, *a, f + .32, f + 3.40) for f in (F1, F2)]; grooved(s, *a, F3 + .30, EAVE - .62)
        [dormer(s, m) for m in (2.95, L - 2.55)]; t.turn(s.at(6.1 if left else L - 6.1, .10), [(0., .1), (.055, .1), (.055, EAVE - .5), (0., EAVE - .5)], 'HeroPaint', S*.9, 8)
        q = Side((x0 + W - MID, FACE), (x0 + W - MID, HALL + .45)) if left else Side((x0, HALL + .45), (x0, FACE)); q.box(.46 if left else 0., q.L if left else q.L - .46, -.45, .0, FOOT, F1 - .3, 'HeroStone', S*.95)
    n = 5
    for s in (Side((-W, D1), (-W, FACE)), Side((W, FACE), (W, D1))):
        g = s.L/n; left = s.d[1] < 0; a, c = (0., s.L - .451) if left else (.451, s.L); windows(s, [(.9 + (i + .5)*(s.L - 1.8)/n, 1.9) for i in range(n)], a, c, arches=False); u = s.L - .95 if left else 0.; grooved(s, u, u + .95, .5, F1 - .2); [grooved(s, u, u + .95, f + .32, f + 3.40) for f in (F1, F2)]; grooved(s, u, u + .95, F3 + .30, EAVE - .62)
        dormer(s, g*1.5); dormer(s, g*3.5)
    x0, x1, y1 = BACK
    for s, n in ((Side((W, D1), (x1, D1)), 4), (Side((x0, D1), (-W, D1)), 1)): g = s.L/n; windows(s, [(.9 + (i + .5)*(s.L - 1.8)/n, 1.9) for i in range(n)], .46 if n == 4 else 0., s.L - (0. if n == 4 else .46), arches=False)
    for s, n in ((Side((x1, D1), (x1, y1)), 6), (Side((x0, y1), (x0, D1)), 6), (Side((x1, y1), (x0, y1)), 4)): g = s.L/n; e = (0., s.L) if n == 6 else (.46, s.L - .46); windows(s, [(.9 + (i + .5)*(s.L - 1.8)/n, 1.9) for i in range(n)], *e, arches=False)


def roof():
    x0, x1, y1 = BACK; P = [(-W, FACE), (-MID, FACE), (-MID, FACE + 1.2), (MID, FACE + 1.2), (MID, FACE), (W, FACE), (W, D1), (x1, D1), (x1, y1), (x0, y1), (x0, D1), (-W, D1)]; Q = [(-W, FACE), (W, FACE), *P[6:]]
    b.prism([(x*(1 - .02), y) for x, y in ((-W + .4, FACE + .4), (W - .4, FACE + .4), (W - .4, D1 - .4), (-W + .4, D1 - .4))], EAVE - .4, EAVE - .05, 'HeroStone', S*.8); b.box(x0 + .3, x1 - .3, D1 - .5, y1 - .3, EAVE - .41, EAVE - .055, 'HeroStone', S*.8)
    way = [(MID, FACE), (W, FACE), (W, D1), (x1, D1), (x1, y1), (x0, y1), (x0, D1), (-W, D1), (-W, FACE), (-MID, FACE)]; t.ledge(way, EAVE - .80, prof=EDGE, tone=S*1.02); t.steep([(x, y) for x, y in Q], EAVE - .02, TOP, 1.15, tone=SLATE, top=SLATE*1.3)
    [b.box(x, x + 1.8, y, y + 1.3, TOP - .1, TOP + .9, 'HeroMetal', (.42, .42, .42)) for x, y in ((-14., -8.), (4., -9.), (12., -8.), (-10., 8.))]


def fence():
    """The wall, stone pillars and iron bars along the pavement, with a wide gate."""
    for a, c in ((-W, -19.6), (-12.4, W)):
        s = Side((a, FENCE), (c, FENCE)); L = s.L; n = max(1, round(L/4.8)); s.box(0., L, -.45, .0, FOOT, .95, 'HeroStone', S*.93); s.box(-.03, L + .03, -.52, .08, .95, 1.10, 'HeroStone', S*1.02); u = np.linspace(.35, L - .35, n + 1) if L > 3 else np.array([L/2])
        for q in u: z = np.linspace(1.1, 3.35, 6); s.box(q - .32, q + .32, -.55, .10, z[:-1] + .012, z[1:] - .012, 'HeroStone', S*(1 + t.dice.normal(0, .02, 5))[:, None]); s.box(q - .29, q + .29, -.52, .07, 1.1, 3.35, 'HeroStone', S*.8); s.box(q - .42, q + .42, -.65, .20, 3.35, 3.47, 'HeroStone', S*1.03); s.box(q - .36, q + .36, -.59, .14, 3.47, 3.60, 'HeroStone', S*.98)
        for p, q in zip(u[:-1] + .3, u[1:] - .3):
            if q - p < .4: continue
            x = np.linspace(p, q, max(3, round((q - p)/.19))); s.box(x - .011, x + .011, -.236, -.214, 1.10, 3.1, 'HeroPaint', IRON, skip=(0,)); s.box(p, q, -.25, -.20, [1.24, 1.62, 2.55, 2.95], [1.28, 1.66, 2.59, 2.99], 'HeroPaint', IRON); v = (x[:-1] + x[1:])/2; [s.plate([(m - .055, 1.45), (m, 1.31), (m + .055, 1.45), (m, 1.59)], -.232, -.218, 'HeroPaint', IRON) for m in v]


def lay():
    t.dice = np.random.default_rng(41); t.STONE = S; t.FRAME = FRAME; h.plain_panes(((.055, .070, .080), (.042, .056, .064), (.085, .10, .11))); middle(); wings(); roof(); fence()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, D0 + .8, D1, FOOT, TOP); mason.hull_box(-MID, MID, D0, D0 + .8, FOOT, 21.4); mason.hull_box(*BACK[:2], D1, BACK[2], FOOT, TOP); [mason.hull_box(a, c, FENCE, FENCE + .5, FOOT, 3.5) for a, c in ((-W, -19.6), (-12.4, W))]
