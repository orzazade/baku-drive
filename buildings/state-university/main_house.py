"""The main building of 1964: a high front of thirteen bays between fins, long wings, links to the big blocks, the hall behind, the porch and its stairs."""
import numpy as np
from math import cos, sin, pi
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c, letters
from shape import *
W = b.WHITE; DARKROOM, SHADE, CURTAIN, ANY = list(range(0, 10)), list(range(10, 20)), list(range(20, 32)), list(range(32))
S = np.array(SAND); RAIN = ((TOP - .1, .6), (LEDGE - .1, .8), (EAVE - .3, .9))


def glazed(u, z0, z1, w, big=False, **k):
    if big: return b.win(u, w, z0, z1, W, ANY, cols=(.25, .5, .75), bars=(.27, .66), edge=.05, bar=.042, sill=.06, **k)
    return b.win(u, w, z0, z1, W, ANY, cols=(.5,), bars=(.70,), sill=.05, open=.06, **k)


def front():
    a, e = (X0, SIDE), (X1, SIDE)
    # the two strips at the ends, the sides and the back of the high front
    for q0, q1 in ((X0, XC - XA + XC), (XA, X1)): b.facade((q0, SIDE), (q1, SIDE), -3., TOP)
    L, R = 2*XC - XA, XA; half = (PITCH - FIN)/2; xs = [XC + PITCH*(i - BAYS//2) for i in range(BAYS)]
    holes = [m.rect(x - L, 2*half, -4., OPEN) for x in xs]
    b.facade((L, FRONT), (R, FRONT), -3., LEDGE, holes=holes, drips=[(0, R - L, LEDGE, .30, 1.6)])
    for x, s in ((L, -1), (R, 1)): q = [(x, SIDE + .08), (x, FRONT)] if s < 0 else [(x, FRONT), (x, SIDE + .08)]; b.facade(*q, -3., TOP - .2)
    y = FRONT + DEEP
    for i, x in enumerate(xs):                                        # behind the fins: the cheeks, the windows, the ceiling
        for q in (((x - half, FRONT), (x - half, y)), ((x + half, y), (x + half, FRONT))): b.facade(*q, -3., OPEN, course=.40, length=(.5, 1.25), tint=.95)
        C = [glazed(half, *W4, 2*half - .30, True)]; door = abs(i - BAYS//2) < 2
        for z in (W3, W2) + (() if door else (W1,)): C += [glazed(half + s*(half - .92), *z, 1.52) for s in (-1, 1)]
        if door: C.append(doors(half, i == BAYS//2))
        b.facade((x - half, y), (x + half, y), -3., OPEN, C, drips=[(.1, 2*half - .1, W4[0] - .1, .32, 1.3)])
        with m.at(x, y): m.slab(-half, half, 0, DEEP, OPEN, up=False, tint=.8)
        with P.side((x - half, y), (x + half, y)):                    # the carved ledge under the high windows
            m.boxes([(half, .05, W4[0] - .13), (half, .035, W4[0] - .60), (half, .04, W4[0] - .86)], [(2*half - .02, .15, .11), (2*half - .02, .08, .05), (2*half - .02, .10, .08)], tone=m.TRIM, bevel=.012); n = int(2*half/.13); u = (np.arange(n) + .5)*2*half/n
            m.boxes(np.stack([u, np.full(n, .012), np.full(n, W4[0] - .72)], 1), np.stack([np.full(n, .085), np.full(n, .055), np.where(np.arange(n) % 2, .15, .09)], 1), tone=m.TRIM*.95, bevel=.012)
        for f in range(3):
            if b.dice.random() < .17:
                with P.side((x - half, y), (x + half, y)): b.cooler(half + b.dice.choice([-.05, .1]), (W3, W2, W1)[f][0] + b.dice.uniform(-.2, .9), 0.) if not (door and f == 2) else None
    # frieze, ledge with its row of small teeth, attic with slits
    line = [(L, SIDE), (L, FRONT), (R, FRONT), (R, SIDE)]; b.along(line, [(-.03, LEDGE - .34), (.05, LEDGE - .34), (.05, LEDGE - .04), (.10, LEDGE), (.62, LEDGE + .12), (.62, LEDGE + .36), (.70, LEDGE + .44), (.70, LEDGE + .52), (-.05, LEDGE + .66)], wet=.35)
    n = int((R - L)/.15); u = L + (np.arange(n) + .5)*(R - L)/n; m.boxes(np.stack([u, np.full(n, -FRONT + .085), np.full(n, LEDGE - .19)], 1), (.085, .07, .13), tone=m.TRIM*1.02, bevel=.01)
    sl = [m.rect(x - L, .13, *SLIT) for x in xs]; b.facade((L, FRONT), (R, FRONT), LEDGE + .60, TOP - .22, holes=sl, drips=[(0, R - L, TOP - .2, .42, 1.8)] + [(x - L - .12, x - L + .12, SLIT[0], .5, .9) for x in xs], bevel=None)
    with P.side((L, FRONT), (R, FRONT)):
        for h in sl: m.around(h, [(0, -.24), (0, 0)], 0., skip_foot=False, tone=m.TRIM*.6, stone=9.)
        for x in xs: m.boxes([(x - L, -.26, sum(SLIT)/2)], (.24, .16, SLIT[1] - SLIT[0] + .1), tone=b.DARK, bevel=.004)
    b.along([(L, SIDE), (L, FRONT), (R, FRONT), (R, SIDE)], [(-.04, TOP - .26), (.05, TOP - .24), (.05, TOP - .12), (.14, TOP - .06), (.14, TOP + .02), (-.42, TOP + .05)], wet=.3)
    for x, s in ((X0, -1), (X1, 1)): sidewall(x, s)
    C = [glazed(u, z[0] + .1, z[1] - (.5 if z is W4 else .1), 1.5) for z in (W4, W3, W2) for u in np.arange(2.6, X1 - X0 - 2, 3.55) if not X1 - NECK[1] - .9 < u < X1 - NECK[0] + .9]; b.facade((X1, BACK), (X0, BACK), -3., BACKTOP - .2, C, drips=[(0, 70, BACKTOP, .35, 1.5)])
    # the roof: from behind the attic down to the back
    z = TOP - .22; P.deck([(X0, SIDE), (L, SIDE), (L, FRONT), (R, FRONT), (R, SIDE), (X1, SIDE), (X1, FRONT + .9), (X0, FRONT + .9)], TOP, m.TRIM*.7); T = np.array(TIN); a, e, w = X0 + .44, X1 - .44, BACK + .25
    metal((a, FRONT + .9, RZ(FRONT + .9)), (e, FRONT + .9, RZ(FRONT + .9)), (e, w, RZ(w)), (a, w, RZ(w)), T); H.quad([(a, FRONT + .9, z - .8), (e, FRONT + .9, z - .8), (e, FRONT + .9, TOP), (a, FRONT + .9, TOP)], (0, 1, 0), 'HeroStone', m.TRIM*.7)
    H.quad([(a, w, RZ(w) - .12), (e, w, RZ(w) - .12), (e, w, RZ(w)), (a, w, RZ(w))], (0, 1, 0), 'HeroRoof', T*.7); H.quad([(a, BACK - .1, RZ(w) - .12), (e, BACK - .1, RZ(w) - .12), (e, w, RZ(w) - .12), (a, w, RZ(w) - .12)], (0, 0, -1), 'HeroRoof', T*.5)
    for x, y in ((-14., -22.), (3., -25.), (14.5, -21.), (24., -24.)): hatch(x, y, RZ(y) - .3)
    b.back([(X0, SIDE + 1), (X1, SIDE + 1), (X1, -26.), (X0, -26.)], -3., RZ(-26.) - .25); b.back([(X0, -26.), (X1, -26.), (X1, BACK), (X0, BACK)], -3., BACKTOP - .25)
    with P.side((L, FRONT), (R, FRONT)): letters.writing('BAKI DÖVLƏT UNİVERSİTETİ', XC - 9.72 - L, XC + 9.30 - L, FRIEZE + .34, .74, 0., .07, tone=np.array([.36, .235, .075]), ends=True)


def RZ(y): return BACKTOP + (y - BACK)*(BACKTOP - TOP + .05)/(BACK - FRONT - .9)          # height of the roof of the high front


def sidewall(x, s):
    """The end of the high front: dressed stone, then rougher blocks, a step, and a last piece that follows the roof of the wing."""
    ym, yw = (WINGS[0][2] + WINGS[0][3])/2, WINGS[0 if s < 0 else 1][3]; q = lambda y0, y1: ((x, y1), (x, y0)) if s < 0 else ((x, y0), (x, y1)); b.facade(*q(SIDE, SIDE + 2.1), -3., TOP, drips=[(0, 9, TOP, .35, 1.5)])
    with b.tones(np.array(OLD)*(.86, .84, .80)): b.facade(*q(SIDE + 2.1, HIGH), -3., TOP - .12, course=.34, length=(.35, .8), drips=[(0, 9, TOP, .5, 2.)], joint=True); b.facade(*q(HIGH, ym), 17.4, LOWTOP, course=.34, length=(.35, .8), drips=[(0, 9, LOWTOP, .5, 2.)])
    b.along(q(SIDE, HIGH), [(-.04, LEDGE - .1), (.12, LEDGE), (.12, LEDGE + .16), (-.04, LEDGE + .26)]); i = x - s*.45; t = m.TRIM*.72; e = 18.75; F = (((FRONT + .9, TOP), (SIDE + 2.1, TOP), 0), ((SIDE + 2.1, TOP - .12), (HIGH, TOP - .12), 0), ((HIGH, LOWTOP), (ym, LOWTOP), 0), ((ym, LOWTOP), (yw, e), 1))
    for (y0, z0), (y1, z1), out in F:
        H.quad([(i, y0, 17.2), (i, y1, 17.2), (i, y1, z1), (i, y0, z0)], (-s, 0, 0), 'HeroStone', t); n = np.array([0, z0 - z1, y1 - y0]); H.quad([(i, y0, z0), (i, y1, z1), (x, y1, z1), (x, y0, z0)], n/np.linalg.norm(n), 'HeroStone', t*.95)
        if out: H.quad([(x, y0, 17.2), (x, y1, 17.2), (x, y1, z1), (x, y0, z0)], (s, 0, 0), 'HeroStone', t)
    H.quad([(i, BACK, 17.2), (x, BACK, 17.2), (x, yw, 17.2), (i, yw, 17.2)], (0, 0, -1), 'HeroStone', t)
    for y, z0, z1 in ((SIDE + 2.1, TOP - .12, TOP), (HIGH, LOWTOP, TOP - .12), (yw, 17.2, e)): H.quad([(i, y, z0), (x, y, z0), (x, y, z1), (i, y, z1)], (0, 1, 0), 'HeroStone', t)


def metal(p, q, r, s, tone, **k): import metalroof; metalroof.slope([p, q, r, s], np.asarray(tone, float), pitch=.62, **k)


def hatch(x, y, z):
    """A dormer of sheet metal with a dark mouth."""
    t = np.array(TIN)*.95; m.boxes([(x, -(y - .4), z + .475)], (1.1, 1.4, .95), mat='HeroRoof', tone=t, bevel=.02); m.boxes([(x, -(y - 1.12), z + .52)], (.8, .05, .55), mat='HeroRoof', tone=t*.12, bevel=.01)


def doors(u, middle):
    """The way in between two fins: the middle one closed and dark, the two others of glass with a drum of revolving doors."""
    w, z0, z1 = 3.55, FLOOR, 4.95; hole = H.rect(u, w, z0, z1); dark = np.array([.020, .013, .011])
    def lay():
        b.reveal(hole, S*.9, .05, .006, .55); fr = np.array([.022, .017, .015])
        if middle:
            m.window(hole, -.30, (.5,), (), .10, .05, dark, list(range(28, 32)), .06)
            for s in (-1, 1): m.solid(H.rect(u + s*.84, 1.52, z0 + .10, z1 - .12), -.36, -.27, 'HeroWood', dark, .012); [m.solid(H.rect(u + s*(.84 + q*.38), .56, z, z + h), -.28, -.245, 'HeroWood', dark*1.5, .02) for q in (-1, 1) for z, h in ((z0 + .35, .8), (z0 + 1.35, 1.0), (z0 + 2.55, .75))]; m.boxes([(u + s*.12, -.22, z0 + 1.15)], (.03, .05, .7), mat='HeroGold', tone=(.5, .32, .1), bevel=.008)
        else:
            m.window(hole, -.42, (.18, .82), (.74,), .07, .05, fr, DARKROOM, .06); b.drum(u, -.40, 1.05, z0, 2.45, fr)
    return H.Cell(hole, lay)


def curve(cx, w1, w2, y1, y2, sag, wall, n=14):
    """The outer edge of a porch: from the wall along the left side, the slanted corner, the hollow front, and back."""
    q = [(cx - w1 + 2*w1*t, y1 + sag*(1 - (2*t - 1)**2)) for t in np.linspace(0, 1, n + 1)]; return [(cx - w2, wall), (cx - w2, y2)] + q + [(cx + w2, y2), (cx + w2, wall)]


def porch():
    p = PORCH; cx, z0, z1 = p['cx'], p['z0'], p['z1']; wall = FRONT + DEEP - .02; line = curve(cx, p['w1'], p['w2'], p['y1'], p['y2'], p['sag'], wall); h = z1 - z0
    prof = [(0, z0), (.05, z0 + .03), (.05, z0 + .12), (0, z0 + .17), (0, z1 - .30), (.05, z1 - .24), (.05, z1 - .17), (.17, z1 - .08), (.17, z1)]; b.porch(line, z0, z1, S, (.33, .28, .25), prof=prof, stone=1.1)
    f = line[2:-2]; a, e = z0 + .28, z1 - .42; mid = len(f)//2
    on = lambda x: (cx + x, float(np.interp(cx + x, [q[0] for q in f], [q[1] for q in f]))); e_ = np.linspace(-6.28, 6.28, 13)
    for x0, x1 in zip(e_[:-1], e_[1:]): bricks(on(x0), on(x1), a, e)       # red bricks between two frames of sandstone, on the hollow front
    for q0, q1, g in ((f[0], on(-6.34), .10), (on(6.34), f[-1], .10), (line[1], line[2], .22), (line[-3], line[-2], .22)):
        with P.side(q0, q1): L = b.wide(q0, q1); m.around(H.rect(L/2, L - 2*g, a, e), [(0, -.035), (0, .02), (.05, .05), (.10, .05), (.13, -.02)], 0., skip_foot=False, tone=S*1.05, stone=9.)
    for q0, q1 in ((line[0], line[1]), (line[-2], line[-1])): L = b.wide(q0, q1); n = max(1, int(L/2.3)); t = np.linspace(0, 1, n + 1); A, B = np.array(q0), np.array(q1); [bricks(tuple(A + (B - A)*(u + .04)), tuple(A + (B - A)*(v - .04)), a, e, True) for u, v in zip(t[:-1], t[1:])]
    M = np.array(f[mid]); q0, q1 = (M[0] - 1, M[1]), (M[0] + 1, M[1]); gold = np.array([.42, .285, .10])
    with P.side(q0, q1):
        zc = (a + e)/2 + .02; b.disc(1., zc, .60, .02, S*1.1, out=.10, rim=S*.9); b.disc(1., zc, .40, .08, np.array([.42, .40, .36]), out=.06); m.boxes([(1. + x, .15, zc - .02) for x in np.linspace(-.2, .2, 7)], (.028, .02, .16), tone=S*.7, bevel=.004)
        for x in np.linspace(0, 2*pi, 41)[:-1]: m.boxes([(1. + .51*cos(x), .12, zc + .51*sin(x))], (.035, .02, .035), tone=S*.7, bevel=.006)
    for i, (word, u0, u1) in enumerate((('BAKI', -5.90, -3.98), ('DÖVLƏT', -3.62, -.82), ('UNİVERSİTETİ', .92, 6.02))):       # the letters follow the hollow front, piece by piece
        A, B = np.array((cx + u0, np.interp(cx + u0, [q[0] for q in f], [q[1] for q in f]))), np.array((cx + u1, np.interp(cx + u1, [q[0] for q in f], [q[1] for q in f])))
        with P.side(A, B): b.signs(word, 0., b.wide(A, B), a + .10, .60, .04, .10, .17, gold)
    fl = FLOOR - .25
    for s in (-1, 1):
        for x in p['cols']: b.pillar(cx + s*x, p['cy'], .76, fl, z0 + .02, S*1.02, base=0); m.boxes([(cx + s*x, -p['cy'], fl + .05), (cx + s*x, -p['cy'], z0 - .06)], (.79, .79, .12), mat='HeroStep', tone=np.array([.24, .09, .06]), bevel=.008)
    for i in (-2, -1, 1, 2): x = XC + PITCH*(i/abs(i))*(abs(i) - .5); b.pillar(x, FRONT - .22, .84, FLOOR, z0 + .01, S, base=0, d=.46)
    for x in (-6., -3., 0., 3., 6., 8.6, -8.6):
        for y in (-41.6, -38.2): m.turned([cx + x], [-(y)], [(.02, z0 - .012), (.11, z0 - .012), (.12, z0 + .02)], 14, mat='HeroPaint', tone=(.62, .60, .55))
    for x in np.arange(cx - p['w2'] + .12, cx + p['w2'] - .1, .2):           # the ceiling is made of narrow brown boards
        y = np.interp(x, [q[0] for q in line[1:-1]], [q[1] for q in line[1:-1]]) + .06; m.boxes([(x, -(y + wall)/2, z0 - .001)], (.184, wall - y, .008), mat='HeroPaint', tone=np.array([.30, .25, .22])*b.dice.uniform(.93, 1.05), bevel=.003)
    stripe = [(cx - 6.9, -36.6), (cx + 6.9, -36.6), (cx + 6.9, -41.4), (cx - 6.9, -41.4)]; P.deck(c.inset(c.closed(stripe), 0), z1 + .006, np.array([.10, .10, .105]), holes=[c.inset(c.closed(stripe), -.7)])


def bricks(q0, q1, z0, z1, side=False):
    """A field of flat red bricks on a porch front."""
    L = b.wide(q0, q1); n = max(1, round((z1 - z0)/.105)); h = (z1 - z0)/n; B, C, T = [], [], []
    with P.side(q0, q1):
        k = max(1, round(L/.30))
        for j in range(n):
            e = np.linspace(0, L, k + 1); e = e if j % 2 else np.r_[0, e[:-1] + L/k/2, L]
            for a, w in zip(e[:-1], e[1:]): B.append(((a + w)/2, .012, z0 + h*(j + .5))); C.append((w - a - .012, .045, h - .012)); T.append(np.array(BRICK)*b.dice.uniform(.72, 1.25))
        for i in range(len(B)): m.boxes([B[i]], C[i], tone=T[i], bevel=.003)


def stairs():
    x0, x1, e, t = STAIR; g = np.array(GRANITE); fl = FLOOR - .25; b.flight(x0, x1, e, t, 0., fl, 8, g)
    y0 = t + .06; wall = FRONT + DEEP                                   # the floor under the porch, one low step before the doors
    b.floor(x0, x1, y0, wall, fl, g)
    bodies_box(x0 + .03, x1 - .03, FRONT - 1.9, wall - .05, fl - .05, FLOOR, g); H.quad([(x0, y0, -3), (x0, wall, -3), (x0, wall, fl), (x0, y0, fl)], (-1, 0, 0), 'HeroStep', g*.8); H.quad([(x1, y0, -3), (x1, wall, -3), (x1, wall, fl), (x1, y0, fl)], (1, 0, 0), 'HeroStep', g*.8)
    gold = (.40, .26, .055)
    for x in (x0 + .1, x1 - .1): b.rail([(x, y0 + .3), (x, FRONT - .4)], fl, .95, gold); b.rail([(x, e + .15, .15), (x, t, fl)], 0, .95, gold)
    for s, x in ((-1, x0), (1, x1)):                                      # the slanted beds beside the stairs, held by low walls
        a, w = (x - 3.1, x - .02) if s < 0 else (x + .02, x + 3.1); A, B = min(a, w), max(a, w); st = np.array(SAND)*.9; H.world('HeroGrass', [(A, e + .2, .30), (B, e + .2, .30), (B, FRONT - .05, 1.0), (A, FRONT - .05, 1.0)], (0, -.09, 1.), [[0, 1, 2], [0, 2, 3]], np.array([.055, .085, .026]))
        P.skin([(A, FRONT - .02), (A, e), (B, e), (B, FRONT - .02)], [(0, -3., st), (0, .42, st)]); P.skin([(B - .18, FRONT - .02), (B - .18, e + .18), (A + .18, e + .18), (A + .18, FRONT - .02)], [(0, 0., st), (0, .42, st)]); P.deck([(A, e), (B, e), (B, e + .18), (A, e + .18)], .42, st*.9)
        for q0, q1 in ((A, A + .18), (B - .18, B)): H.world('HeroStone', [(q0, e + .18, .42), (q1, e + .18, .42), (q1, FRONT - .02, 1.12), (q0, FRONT - .02, 1.12)], (0, -.09, 1.), [[0, 1, 2], [0, 2, 3]], st*.9); [H.world('HeroStone', [(x_, e + .18, .42), (x_, FRONT - .02, .42), (x_, FRONT - .02, 1.12)], (d, 0, 0), [[0, 1, 2]], st) for x_, d in ((q0, -1), (q1, 1))]


def bodies_box(x0, x1, y0, y1, z0, z1, tone, mat='HeroStep'): m.boxes([((x0 + x1)/2, -(y0 + y1)/2, (z0 + z1)/2)], (x1 - x0, y1 - y0, z1 - z0), mat=mat, tone=np.asarray(tone), bevel=.012)


def gabled(x0, x1, y0, y1, eave, ridge, tone, over=.38, ends=(0., 0.), shut=(True, True)):
    """A roof of sheet metal with its ridge along x, and the stone triangles under its ends."""
    ym = (y0 + y1)/2; k = (ridge - eave)/(ym - y0); a, e = x0 - ends[0], x1 + ends[1]; z = eave - over*k; metal((a, y0 - over, z), (e, y0 - over, z), (e, ym, ridge), (a, ym, ridge), tone); metal((e, y1 + over, z), (a, y1 + over, z), (a, ym, ridge), (e, ym, ridge), tone)
    t = .10
    for yy, s in ((y0 - over, -1), (y1 + over, 1)): H.quad([(a, yy, z - t), (e, yy, z - t), (e, yy, z), (a, yy, z)], (0, s, 0), 'HeroRoof', np.asarray(tone)*.7); w = (y0 if s < 0 else y1); H.quad([(a, yy, z - t), (e, yy, z - t), (e, w, z - t), (a, w, z - t)], (0, 0, -1), 'HeroRoof', np.asarray(tone)*.5)
    for x, s in [q for q, w in zip(((x0, -1), (x1, 1)), shut) if w]: H.world('HeroStone', [(x, y0, eave - .30), (x, y1, eave - .30), (x, y1, eave), (x, ym, ridge), (x, y0, eave)], (s, 0, 0), [[0, 1, 2], [0, 2, 3], [0, 3, 4]], m.TRIM*.93)
    for x, s in ((x0, -1), (x1, 1)): [H.world('HeroRoof', [(x, w + o*over, z - t), (x, w + o*over, z), (x, w, eave), (x, w, z - t)], (s, 0, 0), [[0, 1, 2], [0, 2, 3]], np.asarray(tone)*.7) for w, o in ((y0, -1), (y1, 1))]
    m.tube([(a, -ym, ridge + .015), (e, -ym, ridge + .015)], .06, 7, 'HeroRoof', np.asarray(tone)*.95)


def wings():
    for n, (x0, x1, y0, y1) in enumerate(WINGS):
        L = x1 - x0; inner = L if n == 0 else 0.; us = [1.95 + WSTEP*k for k in range(int((L - 2.6)/WSTEP) + 1)]; us = [L - u for u in us] if n == 0 else us
        relief = 2.3 if n == 0 else -9.; C = [glazed(u, z - h, z, 1.46) for z, h in zip(WTOPS, WHIGH) for u in us if u > relief + 3.4]; b.facade((x0, y0), (x1, y0), -3., EAVE - .30, C, drips=[(0, L, EAVE - .2, .35, 1.4)])
        BK = [glazed(L - u, z - h, z, 1.46) for z, h in zip(WTOPS, WHIGH) for u in us if not taken(x0 + u, n)]; b.facade((x1, y1), (x0, y1), -3., EAVE - .30, BK, drips=[(0, L, EAVE - .2, .35, 1.4)])
        for x, s in ((x0, -1), (x1, 1)):
            q = ((x, y1), (x, y0)) if s < 0 else ((x, y0), (x, y1)); out = (s < 0) == (n == 0); W_ = y1 - y0; e = [glazed(W_/2 + d if s > 0 else W_/2 + d, z - h, z, 1.46) for z, h in zip(WTOPS, WHIGH) for d in ((-6.2,) if s > 0 else (6.2,))] if out else []
            b.facade(*q, -3., EAVE - .30, e) if out else b.facade(*(((x, BACK - .02), (x, y1)) if s > 0 else ((x, y1), (x, BACK - .02))), -3., EAVE - .30)
        prof = [(-.03, EAVE - .34), (.06, EAVE - .32), (.06, EAVE - .20), (.20, EAVE - .10), (.20, EAVE - .0), (-.03, EAVE + .0)]; b.along([(x1 - .03, y1), (x0, y1), (x0, y0), (x1 - .03, y0)] if n == 0 else [(x0 + .03, y0), (x1, y0), (x1, y1), (x0 + .03, y1)], prof)
        gabled(x0, x1, y0, y1, EAVE, RIDGE, np.array(TIN), shut=(n == 0, n == 1)); b.back([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -3., EAVE - .1)
        for u in (us[4], us[9], us[13]): b.pipe((x0, y0), (x1, y0), u + WSTEP/2, .2, EAVE - .4)
        for u in us[1::4]:
            if u > relief + 3.4 and b.dice.random() < .8:
                with P.side((x0, y0), (x1, y0)): b.cooler(u + 1.45, WTOPS[1 + int(b.dice.integers(0, 2))] - 1.9)
        for x in np.linspace(x0 + 9, x1 - 9, 3): hatch(x, y0 + 4.2, EAVE + .9)
    relief_panel()


def taken(x, n):
    """Where other houses of the map or our own hall touch the back of the wings."""
    return (-91.5 < x < -73.) if n == 0 else (71. < x < 89.5)


def bar(p, q, w, d, h, tone):
    p, q = np.array(p, float), np.array(q, float); t = (q - p)/np.linalg.norm(q - p); o = np.array([-t[1], t[0]])*w/2; m.solid([tuple(v) for v in (p - o, q - o, q + o, p + o)], d, d + h, tone=tone, bevel=.012)


def relief_panel():
    """The tall picture in stone at the south end of the left wing. The photograph shows only that it is there: rows of students' heads, book and sun are ours."""
    import sculpt
    x0, _, y0, _ = WINGS[0]; w, z0, z1 = 3.9, 4.6, 15.4
    with P.side((x0, y0), (x0 + 10, y0)):
        m.around(H.rect(2.9, w, z0, z1), [(0, -.03), (0, .07), (.10, .10), (.22, .10), (.28, -.02)], 0., skip_foot=False, tone=m.TRIM*1.05, stone=.9); t = m.TRIM*np.array([.88, .85, .81]); m.flat(H.rect(2.9, w + .02, z0 - .01, z1 + .01), .028, 'HeroStone', t); cu = 2.9
        for i in range(17): a = pi*(i + .5)/17; bar((cu + .52*cos(a), 13.0 + .52*sin(a)), (cu + (1.5 + .25*(i % 2))*cos(a), 13.0 + (1.5 + .25*(i % 2))*sin(a)), .11, .02, .07, t*1.12)
        m.solid(m.disc(cu, 13.0, .42, 24), .02, .13, tone=t*1.15, bevel=.02)
        for s in (-1, 1): m.solid([(cu, 11.0), (cu + s*1.45, 11.35), (cu + s*1.45, 12.25), (cu, 11.9)], .02, .12, tone=t*1.1, bevel=.02); [bar((cu + s*.2, 11.2 + .16*k), (cu + s*1.3, 11.47 + .16*k), .035, .11, .035, t*.8) for k in range(1, 5)]
        for j, (z, k) in enumerate(((9.4, 3), (7.5, 4), (5.6, 3))):
            for i in range(k):
                u = cu + (i - (k - 1)/2)*(1.05 if k == 4 else 1.25); d = .02; o = .012*((i + j) % 2)
                m.solid([(u - .42, z - .75), (u + .42, z - .75), (u + .46, z + .30), (u + .26, z + .52), (u - .26, z + .52), (u - .46, z + .30)], d, d + .12 + o, tone=t*(1.02 + .04*((i + j) % 3)), bevel=.03); m.solid([(u + .20*cos(q), z + .86 + .27*sin(q)) for q in np.linspace(0, 2*pi, 19)[:-1]], d, d + .16 + o, tone=t*1.12, bevel=.04); m.solid(H.rect(u, .62, z - .42, z - .02), d + .1, d + .17 + o, tone=t*1.2, bevel=.02)


def links():
    """The low houses with red roofs between the wings and the big blocks; people and cars pass under them."""
    with b.tones(OCHRE):
        for n, (x0, x1, y0, y1) in enumerate(LINKS):
            L = x1 - x0; us = [L/2 - 4.1, L/2, L/2 + 4.1] if n == 0 else [L/2 - 5.4, L/2 - 1.8, L/2 + 1.8, L/2 + 5.4]; tops = (13.95, 10.35, 6.75); T = 3.95
            for q in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1))): b.facade(*q, T, LEAVE - .2, [glazed(u, z - 1.95, z, 1.9) for z in tops for u in us]); panels(*q, us, [z - 1.95 for z in tops], 1.9)
            for q in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))): b.facade(*q, T, LEAVE)
            prof = [(-.03, LEAVE - .30), (.08, LEAVE - .26), (.08, LEAVE - .14), (.22, LEAVE - .04), (.22, LEAVE + .04), (-.03, LEAVE + .04)]
            for q in ([(x0, y0), (x1, y0)], [(x1, y1), (x0, y1)]): b.along(q, prof)
            t = np.array(OCHRE); P.deck([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], T, t*.85, up=False); b.back([(x0 - .3, y0), (x1 + .3, y0), (x1 + .3, y1), (x0 - .3, y1)], T + .05, LEAVE - .05); 
            for x in ((x0 + .30, x1 - .75) if n == 0 else (x0 + .75, x1 - .45)):
                for y in np.linspace(y0 + .32, y1 - .32, 3): b.pillar(x, y, .62, -3., T + .01, t, base=0)
            r = metal_red(x0, x1, y0, y1)


def metal_red(x0, x1, y0, y1):
    ym = (y0 + y1)/2; z, e = LEAVE + .04, .30; t = np.array(REDTIN); k = 2.1; metal((x0, y0 - e, z), (x1, y0 - e, z), (x1, ym, z + k), (x0, ym, z + k), t); metal((x1, y1 + e, z), (x0, y1 + e, z), (x0, ym, z + k), (x1, ym, z + k), t)
    P.deck([(x0, y0 - e), (x1, y0 - e), (x1, y1 + e), (x0, y1 + e)], z, t*.5, 'HeroRoof', up=False)
    for x, s in ((x0, -1), (x1, 1)): H.world('HeroRoof', [(x, y0 - e, z), (x, y1 + e, z), (x, ym, z + k)], (s, 0, 0), [[0, 1, 2]], t*.8)


def panels(a, e, us, sills, w, high=.62, tone=BRICK):
    """The red fields under the windows of the ochre houses."""
    with P.side(a, e):
        k = len(us)*len(sills); C = np.array([(u, .012, z - .28 - high/2) for z in sills for u in us]); [m.boxes([q], (w - .10, .05, high), tone=np.array(tone)*b.dice.uniform(.80, 1.18), bevel=.008) for q in C]


def hall():
    """The great hall behind, its neck to the front, the higher stage house, and the piers on its north side."""
    x0, x1, y0, y1 = HALL; sx0, sx1, sy0, sy1, sz = STAGE; nx0, nx1, ny0, ny1 = NECK; ny0 -= .3; ny1 += .3; t = np.array(TIN); z = HEAVE
    b.facade((x0, sy0 + .02), (x0, y0), -3., z, [glazed(u, 3.2, 5.6, 1.9) for u in (4, 9, 14, 19, 24, 29)], drips=[(0, 40, z, .3, 1.4)]); b.facade((x1, y0), (x1, sy0 + .02), -3., z, drips=[(0, 40, z, .3, 1.4)])
    for q in (((x0, y0), (nx0, y0)), ((nx1, y0), (x1, y0))): b.facade(*q, -3., z)
    b.facade((nx0, ny1), (nx0, ny0), -3., z, [glazed(u, w0, w0 + 2.1, 1.5) for u in (4., 8.5) for w0 in (6.8, 10.9)]); b.facade((nx1, ny0), (nx1, ny1), -3., z, [glazed(u, w0, w0 + 2.1, 1.5) for u in (5., 9.8) for w0 in (6.8, 10.9)])
    edge = [(-.03, z - .28), (.08, z - .24), (.08, z - .10), (.20, z), (.20, z + .06), (-.03, z + .06)]
    for q in ([(x0, sy0), (x0, y0), (nx0, y0)], [(nx1, y0), (x1, y0), (x1, sy0)]): b.along(q, edge, mitre=False)
    for q in ([(nx0, ny1), (nx0, ny0)], [(nx1, ny0), (nx1, ny1)]): b.along(q, edge[:-2] + [(.20, z + .045), (-.03, z + .045)])
    e, a, w, k, h, cx = z + .05, nx0 + .3, 13., y0 + 5.4, z + .85, .5; h2 = h + .55; f = y0 - .2; l, r = x0 - .2, x1 + .2          # a low nave between two lower sides, hipped to the front
    metal((l, sy0, e), (l, f, e), (a, k, h), (a, sy0, h), t); metal((r, f, e), (r, sy0, e), (w, sy0, h), (w, k, h), t); metal((l, f, e), (r, f, e), (w, k, h), (a, k, h), t); metal((a, sy0, h), (a, k, h), (cx, k + 6., h2), (cx, sy0, h2), t); metal((w, k, h), (w, sy0, h), (cx, sy0, h2), (cx, k + 6., h2), t); tri((a, k, h), (w, k, h), (cx, k + 6., h2), t)
    H.world('HeroRoof', [(nx0 - .2, ny0, z + .075), (nx1 + .2, ny0, z + .075), (nx1 + .2, y0 - .19, z + .075), (nx0 - .2, y0 - .19, z + .075)], (0, 0, 1), [[0, 1, 2], [0, 2, 3]], t*.97); b.back([(nx0, ny0 - .5), (nx1, ny0 - .5), (nx1, y0 + .5), (nx0, y0 + .5)], -3., z - .1); b.back([(x0, y0), (x1, y0), (x1, sy0 + 1), (x0, sy0 + 1)], -3., z - .1)
    with b.tones(np.array(OLD)*.97):
        for q in (((sx0, sy1), (sx0, sy0)), ((sx0, sy0), (sx1, sy0)), ((sx1, sy0), (sx1, sy1)), ((sx1, sy1), (sx0, sy1))): b.facade(*q, -3., sz, [glazed(u, z_, z_ + 1.9, 1.3) for z_ in (3.2, 7.2, 11.2) for u in (3.2, 6.4, 36.6, 39.8)] if q[0][1] == sy1 and q[1][1] == sy1 else [], drips=[(0, 50, sz, .35, 1.8)])
        r = 1.1; b.along([(sx0, sy1), (sx0, sy0), (sx1, sy0), (sx1, sy1)], [(-.03, sz - .3), (.10, sz - .2), (.10, sz), (.24, sz + .04), (.24, sz + .12), (-.03, sz + .12)], closed=True, mitre=False); import metalroof; metalroof.hip(sx0 - .24, sx1 + .24, sy0 - .24, sy1 + .24, sz + .12, r, t, gable=('w', 'e'))
        b.back([(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)], -3., sz - .1)
        for i in range(6): y = y0 + 1.1 + 5.9*i; pier(x1, y, 2.9 if y < sy0 - 1 else 2.3)
    x = np.linspace(-2.6, 8.2, 7); m.boxes(np.stack([np.full(7, -13.6), -x, np.full(7, z + 1.3)], 1), (.95, .85, 1.3), mat='HeroPaint', tone=(.42, .42, .41), bevel=.03)
    for q in ((3., 1.), (6., -1.5), (15.5, 7.), (-3., 16.)): hatch(*q, z + .75)


def tri(p, q, r, t): n = np.cross(np.subtract(q, p), np.subtract(r, p)); n = n if n[2] > 0 else -n; H.world('HeroRoof', [p, q, r], n/np.linalg.norm(n), [[0, 1, 2]], np.asarray(t))


def pier(x, y, out):
    """A wall that stands out like a fin and slopes at its top."""
    t = m.TRIM*b.dice.uniform(.94, 1.03); h, k = HEAVE - 1.1, .55
    for s, yy in ((-1, y - k/2), (1, y + k/2)): H.world('HeroStone', [(x - .02, yy, -3.), (x + out, yy, -3.), (x + out, yy, h - 1.6), (x - .02, yy, h)], (0, s, 0), [[0, 1, 2], [0, 2, 3]], t)
    H.quad([(x + out, y - k/2, -3.), (x + out, y + k/2, -3.), (x + out, y + k/2, h - 1.6), (x + out, y - k/2, h - 1.6)], (1, 0, 0), 'HeroStone', t); n = np.array([1.6, 0, out]); H.quad([(x - .02, y - k/2, h), (x + out, y - k/2, h - 1.6), (x + out, y + k/2, h - 1.6), (x - .02, y + k/2, h)], n/np.linalg.norm(n), 'HeroStone', t*.75)


PARTS = dict(front=front, porch=porch, stairs=stairs, wings=wings, links=links, hall=hall)


def build(parts=None):
    b.dress(OLD, ((1., .40), (.965, .26), (1.03, .18), (.92, .08), (1.055, .08)), .012, 1964, .68)
    for k, f in PARTS.items():
        if not parts or k in parts: f()


def hull():
    p, h = PORCH, m.hull_box; h(X0, X1, FRONT, HIGH, -3, TOP); h(X0, X1, HIGH, BACK, -3, 20.); [h(x0, x1, y0, y1, -3, RIDGE - 1) for x0, x1, y0, y1 in WINGS]; h(*HALL, -3, HEAVE + 1); h(*STAGE[:3], STAGE[3] + .24, -3, STAGE[4] + 1); h(*NECK, -3, HEAVE)
    for n, (x0, x1, y0, y1) in enumerate(LINKS):
        h(x0, x1, y0, y1, 3.95, LEAVE + 1)
        for x in ((x0 + .30, x1 - .75) if n == 0 else (x0 + .75, x1 - .45)): h(x - .31, x + .31, y0, y1, -3, 3.95)
    h(p['cx'] - p['w2'], p['cx'] + p['w2'], p['y1'] - .17, FRONT, p['z0'], p['z1']); [h(p['cx'] + s*x - .38, p['cx'] + s*x + .38, p['cy'] - .38, p['cy'] + .38, 0, p['z0']) for s in (-1, 1) for x in p['cols']]
    x0, x1, e, t = STAIR; m.hull_ramp(x0, x1, e, t, -3, .1, FLOOR - .25, 'y'); h(x0, x1, t, FRONT + DEEP, -3, FLOOR - .25); [h(a, a + 3.1, e, FRONT, -3, .7) for a in (x0 - 3.1, x1)]; [h(HALL[1], HALL[1] + 2.9, HALL[2] + 1.1 + 5.9*i - .28, HALL[2] + 1.1 + 5.9*i + .28, -3, 16) for i in range(6)]
