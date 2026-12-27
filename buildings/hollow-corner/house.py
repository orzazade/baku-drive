"""House of the 1950s with a hollow curved corner, Inshaatchilar avenue: yellow stone, a cafe behind a porch with pillars, open balconies between tall piers, three pointed arches, a gallery with small columns under a red brown cornice, two wings with balconies.
x along Basti Bagirova street (to the east), y to the back (north), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, sin, cos, asin, atan2
import mason, bodies as b, stately as t, highflats as h
from fonttext import write
from faced import Side, lin

A, C, SAG = np.array([-31.9, 4.86]), np.array([-25.7, -8.58]), 1.66          # the ends of the hollow front, how deep it goes in; way 203436906
LEN = np.linalg.norm(C - A); RAD = (LEN**2/4 + SAG**2)/(2*SAG); HALF = asin(LEN/2/RAD); ARC = 2*RAD*HALF; DIR = (C - A)/LEN; OUT = np.array([DIR[1], -DIR[0]]); MID = (A + C)/2 + OUT*(RAD - SAG)
X1 = -14.5                                                         # here the high part ends
FOOT, LEDGE, EAVE, LOW = -3.2, 7.6, 22.0, 18.5; F = [7.8, 11.1, 14.4, 17.7]
t.STONE = lin('d6c79c')*.80; t.FRAME = np.array([.58, .57, .54]); S = t.STONE; TRIM, PALE, BROWN, DARK, IRON = lin('dccfa8')*.80, lin('d9ccaa')*.70, lin('7d5140')*.72, np.array([.03, .03, .032]), np.array([.10, .095, .09])
BAND = [(0, 0), (.08, .02), (.08, .14), (.20, .20), (.20, .32), (.28, .38), (.28, .46), (0, .52)]; EAVES = [(0, 0), (.12, .02), (.12, .18), (.30, .26), (.30, .40), (.78, .48), (.78, .74), (.92, .84), (.92, 1.0), (0, 1.10)]


def spot(u, o=0.):
    """A point of the hollow front: u metres along it, o before it."""
    a = u/RAD - HALF; r = RAD - o; return tuple(MID - OUT*r*cos(a) + DIR*r*sin(a))


WIDE = [1.1167]*3 + [.35, 2.3, .5, 2.3, .5, 2.3, .35] + [1.1167]*3; AT = np.cumsum([0] + WIDE)*ARC/sum(WIDE)
def front(o=0., at=AT): return [Side(spot(p, o), spot(q, o)) for p, q in zip(at[:-1], at[1:])]
def curve(o=0., a=0., c=ARC, n=14): return [spot(u, o) for u in np.linspace(a, c, n + 1)]


HIGH_ = curve(0., n=13) + [(X1, -8.58), (X1, 5.4), (-10.8, 9.95), (-21.7, 18.45)]
WING = [(X1, -8.58), (30.7, -8.58), (30.4, 7.13), (19.6, 7.53), (19.15, 5.37), (15.16, 5.67), (14.8, 4.1), (-7.77, 3.98), (-7.86, 5.05), (X1, 5.4)]


def pointed(m, w, top, rise, n=9):
    """The points of a pointed arch from its left to its right spring."""
    v = w/2; r = (v*v + rise*rise)/(2*v); a0 = atan2(rise, r - v); L = [(m - v + r - r*cos(a), top - rise + r*sin(a)) for a in np.linspace(0, a0, n)]; return L + [(2*m - x, z) for x, z in L[-2::-1]]


def stones(s, u0, u1, z0, z1, holes=()): t.courses(s, u0, u1, z0, z1, .55, .035, .022, holes, S)


def rail(s, a, c, o, z, solid=False):
    """The front of a balcony: thin iron, or plaster panels."""
    if solid: s.box(a, c, o - .07, o, z, z + .88, 'HeroPaint', PALE)
    else: k = max(2, round((c - a)/.13)); u = np.linspace(a + .02, c - .02, k); s.box(u - .011, u + .011, o - .045, o - .02, z, z + .92, 'HeroPaint', IRON*2.5)
    s.box(a, c, o - .06 if not solid else o - .10, o + (.0 if not solid else .03), z + .90 - .03*solid, z + .96, 'HeroPaint', IRON if not solid else TRIM)


def corner():
    """The hollow front from the porch up to the gallery."""
    Q = front(); J = range(3, 10); BAYS = (4, 6, 8)
    for i, s in enumerate(Q):
        L = s.L; t.wall(s, 0, L, FOOT, LEDGE, o0=-.6)
        if i not in J: t.wall(s, 0, L, LEDGE, EAVE, o0=-.6); stones(s, 0, L, LEDGE + .3, F[2] - .5); stones(s, 0, L, F[2] + .1, F[3] - .5); stones(s, 0, L, F[3] + .1, EAVE - 1.2); continue
        if i in BAYS:
            H = [(L/2, L - .004, F[0] + .05, F[0] + 2.95, None), (L/2, L - .004, F[1] + .05, F[1] + 2.75, None)]; t.wall(s, 0, L, LEDGE, F[2] - .1, H, o0=-.6)
            for z, e in ((F[0], 2.95), (F[1], 2.75)): h.recess(s, L/2, L - .004, z + .05, z + e, 1.7, PALE, t.FRAME, [(.75, 1.0, .05, 2.2), (1.7, .7, .8, 2.2)], o0=-.6, wall=.598)
            rail(s, .02, L - .02, -.10, F[1] + .05, i == 4); s.box(0.004, L - .004, -.3, -.04, F[1] - .06, F[1] + .06, 'HeroStone', TRIM)
            w = L - .16; rise = 1.35; top = F[2] + 2.75; p = pointed(L/2, w, top, rise); s.box([0, L/2 + w/2], [L/2 - w/2, L], -.6, 0., F[2] - .1, top - rise, 'HeroStone', S); s.box(L/2 - w/2, L/2 + w/2, -.6, 0., F[2] - .1, F[2] + .05, 'HeroStone', S)
            for (x0, z0), (x1, z1) in zip(p[:-1], p[1:]): s.plate([(x0, z0), (x1, z1), (x1, F[3] + .1), (x0, F[3] + .1)], -.6, 0., 'HeroStone', S)
            s.box([0, L/2 + w/2], [L/2 - w/2, L], -.6, 0., top - rise, F[3] + .1, 'HeroStone', S); o = pointed(L/2, w + .40, top + .26, rise + .26); s.plate(o + p[::-1], 0., .11, 'HeroStone', TRIM)
            h.recess(s, L/2, w, F[2] + .05, top + .02, 1.7, PALE, t.FRAME, [(.7, 1.0, .05, 2.2), (1.6, .7, .8, 2.2)], o0=-.6, wall=.598); rail(s, L/2 - w/2 + .01, L/2 + w/2 - .01, -.10, F[2] + .05)
        else:          # the tall piers with a carved head
            t.wall(s, 0, L, LEDGE, F[3] + .1, o0=-.6)
            if i in (5, 7): s.box(-.03, L + .03, 0., .10, F[0], F[2] - .95, 'HeroStone', TRIM*.97); s.box(-.07, L + .07, 0., .15, F[2] - .95, F[2] - .42, 'HeroStone', TRIM); [s.plate([(L/2 + g*.17, F[2] - .86), (L/2 + g*.17 + .12, F[2] - .68), (L/2 + g*.17, F[2] - .50), (L/2 + g*.17 - .12, F[2] - .68)], .14, .19, 'HeroStone', TRIM*1.05) for g in (-1, 1)]
            s.box(-.05, L + .05, 0., .13, F[2] + 1.15, F[2] + 1.36, 'HeroStone', TRIM)
        # the gallery under the roof
        s.box(0, L, -.6, 0., F[3] + .1, F[3] + .45, 'HeroStone', S); s.box(0, L, -.6, 0., F[3] + 2.75, EAVE, 'HeroStone', S); s.box(-.26, L + .26, -1.75, -1.6 - .004*(i % 2), F[3] + .2, F[3] + 3., 'HeroPaint', PALE*.9); s.box(-.0, L, -1.61, -.598, [F[3] + .25, F[3] + 2.75], [F[3] + .45, F[3] + 2.95], 'HeroPaint', PALE)
        if i in BAYS: s.box(L*.2, L*.62, -1.62, -1.57, F[3] + .5, F[3] + 2.3, 'Glazing', (.06, .074, .084)); s.box([L*.2 - .05, L*.41 - .03, L*.62], [L*.2, L*.41 + .03, L*.62 + .05], -1.62, -1.54, F[3] + .5, F[3] + 2.36, 'HeroPaint', t.FRAME); s.box(L*.2 - .05, L*.62 + .05, -1.62, -1.542, F[3] + 2.3, F[3] + 2.37, 'HeroPaint', t.FRAME)
    for i, g in ((3, 0), (9, 1)): s = Q[i]; s.box(-.12 if g == 0 else s.L - .002, .002 if g == 0 else s.L + .12, -1.7, -.02, F[3] + .2, F[3] + 2.95, 'HeroStone', S)
    for k in (.2, .4, .6, .8):
        u = AT[3] + (AT[10] - AT[3])*k; t.turn(spot(u, -.30), [(.21, F[3] + .44), (.21, F[3] + .54), (.15, F[3] + .60), (.135, F[3] + 2.4), (.19, F[3] + 2.50), (.22, F[3] + 2.62), (.22, F[3] + 2.77)], 'HeroStone', TRIM, 14)
    porch()


def porch():
    """The cafe: a part that stands out, with four pillars, two round topped windows, a door, a balcony with balusters on top."""
    w = [.7, 2.27, .7, 2.27, .7, 2.27, .7]; k = (ARC - sum(w))/2; o = .85; at = k + np.cumsum([0] + w); Q = front(o, at); z1 = LEDGE - .08
    for i, s in enumerate(Q):
        L = s.L; H = [(L/2, 1.35, .12, 3.35, None), (L/2, 1.45, 4.75, 6.55, .725)] if i == 3 else [(L/2, 1.45, 4.75, 6.55, .725)] if i == 1 else [(L/2, 1.6, 4.7, 6.6, None)] if i == 5 else []
        t.wall(s, 0, L, FOOT, z1, H, o0=-1.1, tone=S)
        for q in H:
            if q[2] < 1: s.box(q[0] - .67, q[0] + .67, -.5, -.44, q[2], q[3], 'Glass', (.035, .04, .042)); s.box(q[0] + np.array([-.675, -.03, .605]), q[0] + np.array([-.605, .03, .675]), -.48, -.38, q[2], q[3], 'HeroPaint', IRON); s.box(q[0] - .67, q[0] + .67, -.48, -.384, [2.45, 3.27], [2.53, 3.35], 'HeroPaint', IRON); s.box([q[0] - .14, q[0] + .09], [q[0] - .09, q[0] + .14], -.40, -.32, 1.0, 1.7, 'HeroMetal', (.5, .46, .36))
            else: t.window(s, q, split=(2, 1), o=-.22, tone=lin('6a4a38') if q[4] else None); t.surround(s, q, .13, .05, tone=TRIM, key=False)
        if i % 2 == 0: s.box(.05, L - .05, 0., .12, .5, 6.62, 'HeroStone', TRIM*.97); s.box(-.0, L, 0., .20, 0., .5, 'HeroStone', TRIM*.9); s.box(.0, L, 0., .19, 6.62, 7.12, 'HeroStone', TRIM); [s.plate([(L/2 + g*.18, 6.70), (L/2 + g*.18 + .13, 6.87), (L/2 + g*.18, 7.04), (L/2 + g*.18 - .13, 6.87)], .18, .23, 'HeroStone', TRIM*1.05) for g in (-1, 1)]
        else: stones(s, .0, L, .3, 4.0, [(q[0], q[1] + .1, q[2] - 1, q[3] + .1, None) for q in H])
        if i in (1, 5): s.box(-.55, L + .55, .0, .75, 4.02, 4.16, 'HeroPaint', BROWN); s.box(-.5, L + .5, .55, .74, 4.15, 4.36, 'HeroPaint', BROWN*.8); [t.turn(tuple(s.at(u, .38)), [(0., 4.14), (r*.7, 4.2), (r, 4.2 + r*.8), (r*.75, 4.2 + r*1.5), (0., 4.2 + r*1.85)], 'HeroPaint', (.045, .085, .03), 12) for u, r in ((.1, .28), (.75, .36), (1.5, .44), (2.2, .30))]
    s = Q[3]; write('KAFE', (*s.at(s.L/2, .84), 4.44), (*s.d, 0.), .74, (.80, .79, .74), 'Lamp', .06, most=3.0); s.box([.3, s.L - .36], [.36, s.L - .3], -.05, .80, 4.30, 4.36, 'HeroPaint', IRON); s.box(-.3, s.L + .3, .76, .81, 4.362, 4.42, 'HeroPaint', IRON)
    P = [spot(at[0], -.02)] + [spot(u, o) for u in at] + [spot(at[-1], -.02)]; t.ledge(P, LEDGE - .42, BAND, 1.3, 1.05, tone=TRIM); c = curve(o + .1, at[0] - .1, at[-1] + .1, 10); [b.prism([c[j], c[j + 1], spot(at[0] - .1 + (j + 1)*(at[-1] - at[0] + .2)/10, .0), spot(at[0] - .1 + j*(at[-1] - at[0] + .2)/10, .0)], LEDGE - .06, LEDGE + .15, 'HeroStone', TRIM, below=True) for j in range(10)]
    for i, s in enumerate(front(o, at)):
        if i % 2 == 0: s.box(.08, s.L - .08, -.40, .04, LEDGE + .14, LEDGE + 1.20, 'HeroStone', TRIM); s.box(.03, s.L - .03, -.45, .09, LEDGE + 1.20, LEDGE + 1.32, 'HeroStone', TRIM); t.turn(tuple(s.at(s.L/2, -.18)), [(.12, LEDGE + 1.31), (.09, LEDGE + 1.4), (.20, LEDGE + 1.56), (.19, LEDGE + 1.7), (0., LEDGE + 1.84)], 'HeroStone', TRIM, 12)
        else: t.balusters(s, -.08, s.L + .08, LEDGE + .15, LEDGE + 1.12, -.30, -.04, TRIM, .25)
    for u, g in ((at[0], 1), (at[-1], -1)): s = Side(spot(u, 0.), spot(u, o - .3)) if g == -1 else Side(spot(u, o - .3), spot(u, 0.)); s.box(.0, s.L, -.22, -.04, LEDGE + .15, LEDGE + 1.10, 'HeroStone', TRIM)


def side(s, a, c, top, cols, bal, shops, floors, seed=0):
    """A street side with windows in rows; bal: which columns carry balconies; shops: which have a shop below."""
    L = c - a; H = []; low = []
    for j, u in enumerate(cols):
        low.append((u, 2.1, .55, 3.75, None) if j in shops else (u, 1.3, 1.6, 3.5, None)); low.append((u, 1.3, 4.75, 6.65, None))
        for k in range(floors): z = F[k]; H.append((u, 1.35, z + (.06 if j in bal else .85), z + 2.45, None if k < 3 else .675))
    t.wall(s, a, c, FOOT, LEDGE, low, o0=-.5, tone=S*.97); t.wall(s, a, c, LEDGE, top, H, o0=-.5)
    for q in low:
        if q[1] > 2: s.box(q[0] - 1.05, q[0] + 1.05, -.42, -.36, q[2], q[3], 'Glass', (.036, .042, .044)); s.box(q[0] + np.array([-1.05, -.03, .98]), q[0] + np.array([-.98, .03, 1.05]), -.41, -.30, q[2], q[3], 'HeroPaint', IRON); s.box(q[0] - 1.05, q[0] + 1.05, -.41, -.304, [q[2], 2.75, q[3] - .07], [q[2] + .07, 2.82, q[3]], 'HeroPaint', IRON); s.box(q[0] - 1.15, q[0] + 1.15, -.3, .12, .40, .546, 'HeroStone', TRIM)
        else: t.window(s, q, split=(2, 1), o=-.2); t.sill(s, q, .1, tone=TRIM); t.surround(s, q, .13, .04, tone=TRIM, key=False)
    for q in H: t.window(s, q, split=(2, 1), o=-.2); q[3] - q[2] < 2 and t.sill(s, q, .1, tone=TRIM)
    grow = [(u, v + .06, f - .14, e + .04, r) for u, v, f, e, r in H]
    for z0, z1 in ((LEDGE + .3, F[2] - .5), (F[2] + .1, F[3] - .5)) + (((F[3] + .1, top - 1.2),) if floors > 3 else ()): stones(s, a, c, z0, min(z1, top - .9), grow)
    for j in bal:
        u = cols[j]
        for k in range(floors):
            if floors == 4 and k == 3 and j != bal[0]: continue
            z = F[k]; w = 2.9; o = 1.15; s.box(u - w/2, u + w/2, .0, o, z - .16, z + .05, 'HeroStone', TRIM*.9); s.box([u - w/2 + .15, u + w/2 - .40], [u - w/2 + .40, u + w/2 - .15], .0, o - .15, z - .36, z - .155, 'HeroStone', BROWN*1.6)
            if k == 0:
                t.balusters(s, u - w/2 + .10, u + w/2 - .10, z + .05, z + .98, o - .26, o - .04, TRIM, .24)
                for g in (-1, 1): e = u + g*(w/2 - .12); s.box(e - .11, e + .11, .0, o - .275, z + .045, z + .95, 'HeroStone', TRIM); s.box(e - .12, e + .12, o - .283, o - .012, z + .045, z + 1.06, 'HeroStone', TRIM)
            else:
                m = t.dice.random() < .4; rail(s, u - w/2 + .03, u + w/2 - .03, o - .02, z + .05, m)
                for g in (-1, 1): e = u + g*(w/2 - .06); s.box(e - .025, e + .025, .01, o - .06, z + .05 if m else z + .90, z + .95 if not m else z + .925, 'HeroPaint', PALE if m else IRON); None if m else s.box(e - .011, e + .011, np.linspace(.06, o - .16, 8), np.linspace(.082, o - .138, 8), z + .05, z + .91, 'HeroPaint', IRON*2.5)
    for j in range(len(cols)):
        if t.dice.random() < .35 and j not in bal: h.cooler(s, cols[j] + .1, F[int(t.dice.integers(0, 3))] + .12)


def rear(s, top, a=0., c=None):
    L = s.L; c = L if c is None else c; n = max(0, round((c - a)/3.4)); Z = [1.3, 4.7] + [f + .85 for f in F if f + 2.6 < top - .8]; H = [(a + (j + .5)*(c - a)/n, 1.3, z, z + 1.7, None) for j in range(n) for z in Z] if c - a > 3 else []; t.wall(s, a, c, FOOT, top, H, o0=-.45, mat='HeroPaint', tone=PALE*.95); [(t.window(s, q, split=(2, 1), o=-.18), t.sill(s, q, .08, tone=TRIM)) for q in H]


def lay():
    t.dice = np.random.default_rng(53); h.plain_panes(); corner(); n = len(HIGH_)
    s = Side((-25.7, -8.58), (X1, -8.58)); side(s, .61, s.L, EAVE, [2.1, 5.7, 9.2], (0,), (0, 1, 2), 4)
    s = Side((X1, -8.58), (30.7, -8.58)); cols = [1.9 + 3.18*j for j in range(14)]; side(s, .0, s.L, LOW, cols, (0, 2, 5, 8, 11), (1, 2, 4, 6, 7, 9, 11, 12), 3)
    s = Side((-21.7, 18.45), (-31.9, 4.86)); side(s, .0, s.L - .61, EAVE, [2.2, 5.6, 8.9, 12.2, 15.0], (4, 1), (1, 3, 4), 4)
    s = Side((X1, 5.4), (-10.8, 9.95)); rear(s, EAVE); q = Side((-10.8, 9.95), (-21.7, 18.45)); rear(q, EAVE, .4, q.L - .51); q = Side((X1, -8.58), (X1, 5.4)); H = [(u, 1.3, LOW + 1.4, LOW + 2.7, None) for u in (4., 10.)]; t.wall(q, .5, q.L, LOW - .3, EAVE - .003, H, o0=-.45, mat='HeroPaint', tone=PALE*.95); [t.window(q, k, split=(2, 1), o=-.18) for k in H]
    W = h.sides(WING)
    for i in range(1, 9): rear(W[i], LOW, .45 if i in (1,) else 0.)
    front_ = [(X1, -8.58)]; path = [(-21.696, 18.456)] + HIGH_[:14] + [(X1 - .003, -8.58)]
    t.ledge(path, LEDGE - .30, BAND, .85, 1., tone=TRIM); t.ledge(path, F[2] - .42, BAND, .6, .8, tone=TRIM); t.ledge(path, F[3] - .42, BAND, .6, .8, tone=TRIM); wing = [(X1, -8.58), (30.704, -8.58), (30.404, 7.13)]; t.ledge(wing, LEDGE - .304, BAND, .84, 1., tone=TRIM); t.ledge(wing[:2], F[2] - .424, BAND, .59, .8, tone=TRIM)
    roof = HIGH_ + [HIGH_[0]]; t.ledge([(-16.25, 14.2)] + [(-21.7, 18.45)] + HIGH_[:14] + [(X1, -8.58), (X1, 5.4), (-10.8, 9.95), (-16.25, 14.2)], EAVE - 1.0, EAVES, 1., 1., mat='HeroPaint', tone=BROWN); t.ledge([(X1 + .01, -8.58), (30.7, -8.58), (30.4, 7.13), (19.6, 7.53), (19.15, 5.37)], LOW - .9, EAVES, .8, .9, mat='HeroPaint', tone=BROWN)
    for s, z, e in [(x, EAVE - .82, .0) for x in h.sides(path, False)] + [(Side((X1, -8.58), (30.7, -8.58)), LOW - .74, .95)]: k = max(1, round((s.L - e)/.42)); u = e + (np.arange(k) + .5)*(s.L - e)/k; s.box(u - .075, u + .075, .05, .62, z + .02, z + .22, 'HeroPaint', BROWN*.85)
    K = lin('8a6a58')*.55; b.prism(h.grown(HIGH_, -2.2), FOOT, EAVE - .3, 'HeroPaint', DARK); b.prism(h.grown(HIGH_, -.05), EAVE - .1, EAVE + .14, 'HeroRoof', K); b.prism(h.grown(WING, -.52), FOOT, LOW - .3, 'HeroPaint', DARK); b.prism(h.grown(WING, -.05), LOW - .1, LOW + .06, 'HeroRoof', K)
    q = [(X1 + .1, -8.4), (30.5, -8.4), (30.3, 4.0), (X1 + .1, 4.0)]; t.steep(q, LOW + .05, LOW + 2.1, 5.6, tone=K); q = [(-25.4, -1.), (-15.4, -5.5), (-15.4, 5.6), (-14., 9.6), (-21.2, 15.2), (-28., 5.6)]; t.steep(q, EAVE + .13, EAVE + 1.5, 3.4, tone=K)
    for x, y, z in ((-21., 2., EAVE), (-18., 9., EAVE), (-4., -2.2, LOW + .4), (9., -2.2, LOW + .4), (22., -2.2, LOW + .4)): b.box(x - .4, x + .4, y - .6, y + .6, z, z + 2.6, 'HeroStone', S*.9); b.box(x - .5, x + .5, y - .7, y + .7, z + 2.6, z + 2.74, 'HeroStone', TRIM)


def hull():
    mason.hull.clear(); c = curve(0., n=4); back = [(X1, -8.58), (X1, 5.4), (-10.8, 9.95), (-21.7, 18.45)]
    for i in range(4): mason.hull_prism([c[i], c[i + 1], (-20., -4.), (-22., 6.)], FOOT, EAVE + .1)
    mason.hull_prism([c[4], (X1, -8.58), (X1, 5.4), (-22., 6.), (-20., -4.)], FOOT, EAVE + .1); mason.hull_prism([(-22., 6.), (X1, 5.4), (-10.8, 9.95), (-21.7, 18.45), c[0]], FOOT, EAVE + .1)
    mason.hull_prism([(X1 - .1, -8.58), (30.7, -8.58), (30.4, 7.13), (19.6, 7.4), (15., 4.1), (X1 - .1, 4.1)], FOOT, LOW + .3)
    a, e = (ARC - 9.61)/2, (ARC + 9.61)/2
    for u0, u1 in ((a, ARC/2), (ARC/2, e)): mason.hull_prism([spot(u0, .9), spot(u1, .9), spot(u1, -.5), spot(u0, -.5)], FOOT, LEDGE + 1.2)
