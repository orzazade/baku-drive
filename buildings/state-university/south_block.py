"""The block of 2008 in the south: ten storeys of ochre limestone with red fields of brick under every window, a red roof with white dormers, the porch on six pillars, the round hall behind."""
import numpy as np
from math import cos, sin, pi
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c, metalroof
from shape import *
from main_house import panels, bricks, curve
X0, X1, Y0, Y1 = B3; T = np.array(OCHRE); W = b.WHITE; RAIN = ((B3TOP - .4, .8), (HALL3[1] and 6.6, .6)); STEP, WIDE = 2.74, 1.96
TOPS = [B3WIN[0]] + [B3WIN[1] + .0 - B3STEP*i for i in range(9)]; HIGHS = [1.62] + [1.95]*9
CREAM = np.array([.62, .57, .47]); STEEL = np.array([.30, .31, .32]); RED = np.array(GRANITE)


def glazed(u, z0, z1, w=WIDE, **k):
    kind = list(range(0, 10)) + list(range(10, 24)); return b.win(u, w, z0, z1, W, kind, cols=(.333, .667), bars=(.70,) if z1 - z0 > 1.7 else (), sill=.05, open=.05, **k)


def columns_east():
    n = 15; left = [42.55 - 1.55 - STEP*i for i in range(n)][::-1]; right = [42.85 + 1.55 + STEP*i for i in range(n)]; return [u for u in left + right if .9 < u < X1 - X0 - .9]


def wall(a, e, us, skip=lambda u, i: False, drop=lambda u: 0., courses=.30):
    """A long side: windows, red fields under them, thin ledges, joints and rain pipes."""
    L = b.wide(a, e); C = [glazed(u, z - h - drop(u), z - drop(u)) for i, (z, h) in enumerate(zip(TOPS, HIGHS)) for u in us if not skip(u, i)]
    b.facade(a, e, -3., B3TOP - .5, C, course=courses, length=(.4, .9), drips=[(0, L, B3TOP - .5, .5, 1.6)])
    with P.side(a, e):
        for i, (z, h) in enumerate(zip(TOPS, HIGHS)):
            q = [(u, z - h - drop(u)) for u in us if not skip(u, i)]
            if i == 9: q = [(u, w) for u, w in q if w > 1.4]
            for u, w in q: m.boxes([(u, .012, w - .52)], (WIDE - .06, .05, .74), tone=np.array(PANEL)*b.dice.uniform(.78, 1.2), bevel=.008)
        for z in [t - h - 1.02 for t, h in zip(TOPS, HIGHS)][:9]: m.boxes([(L/2, .012, z - .02)], (L - .1, .05, .10), tone=m.TRIM*.97, bevel=.01)


def long_sides():
    a, e = (X0, Y0), (X1, Y0); us = columns_east(); wall(a, e, us, skip=lambda u, i: i == 9 and abs(u + X0 - PX) < 4.6)
    for u in (42.70, 14.2, 71.2, .45, 85.1): b.pipe(a, e, u, .1, B3TOP - .6, tone=(.50, .44, .33))
    # the west side: the columns stand in groups; the topmost row gives way to the red frame at the southern corner
    L = X1 - X0; w = [1.6, 4.35, 7.1, 9.85, 13.4, 16.5, 19.6, 22.3, 25.0, 27.7, 30.4, 33.1, 35.9, 38.7]; w += [L - u for u in (3.2, 5.94, 8.68, 11.42, 16.2, 18.94, 21.68, 24.42, 28.2, 30.94, 33.68, 36.42, 39.16)]; crest = lambda u: L - 12.9 < u < L - 1.7; stairs = lambda u: abs(u - 16.5) < .1 or abs(u - L + 16.2) < .1
    wall((X1, Y1), (X0, Y1), w, skip=lambda u, i: (i == 0 and crest(u)) or (i == 9 and stairs(u)) or (i >= 8 and abs(X1 - u - HALL3[0]) < HALL3[2] + .9), drop=lambda u: 1.8 if stairs(u) else 0.)
    for u in (11.6, 41.4, L - 14., L - 26.3, .5, L - .5): b.pipe((X1, Y1), (X0, Y1), u, .1, B3TOP - .6, tone=(.50, .44, .33))
    emblem((X1, Y1), (X0, Y1), L - 12.7, L - 1.9)


def emblem(a, e, u0, u1):
    """The red frame high on the yard side: an open book in relief and a round shield."""
    z0, z1 = 34.45, 37.10; u = (u0 + u1)/2; t = m.TRIM
    with P.side(a, e):
        m.around(H.rect(u, u1 - u0, z0, z1), [(0, -.02), (0, .06), (.02, .08), (.26, .08), (.28, .06), (.28, -.02)], 0., skip_foot=False, tone=np.array(PANEL), stone=.45); m.flat(H.rect(u, u1 - u0 + .02, z0 - .01, z1 + .01), .025, 'HeroStone', t*1.05)
        for s in (-1, 1):
            m.solid([(u - 1.6 + s*.02, z0 + .45), (u - 1.6 + s*1.9, z0 + .75), (u - 1.6 + s*1.9, z1 - .45), (u - 1.6 + s*.02, z1 - .75)][::s], .02, .13, tone=t*1.12, bevel=.02)
            for k in range(4): p, q = np.array((u - 1.6 + s*.25, z0 + .80 + .30*k)), np.array((u - 1.6 + s*1.65, z0 + 1.01 + .30*k)); o = np.array([0, .025]); m.solid([tuple(v) for v in ((p - o, q - o, q + o, p + o) if s > 0 else (q - o, p - o, p + o, q + o))], .12, .15, tone=t*.75, bevel=.006)
        b.disc(u + 3.3, (z0 + z1)/2, .92, .025, t*1.1, out=.07, rim=np.array(PANEL)*1.1); b.signs('BDU', u + 2.72, u + 3.88, (z0 + z1)/2 - .28, .56, .09, .06, .2, np.array(PANEL), 'HeroPaint')


def ends():
    for (a, e), us in ((((X0, Y1), (X0, Y0)), [2.9, 5.64, 8.38, 11.12]), (((X1, Y0), (X1, Y1)), [7.45])):
        L = b.wide(a, e); C = [glazed(u, z - h, z) for z, h in zip(TOPS, HIGHS) for u in us]; b.facade(a, e, -3., B3TOP - .5, C, course=.30, length=(.4, .9), drips=[(0, L, B3TOP - .5, .5, 1.6)])
        with P.side(a, e):
            for z, h in zip(TOPS, HIGHS):
                for u in us:
                    if z - h > 1.4: m.boxes([(u, .012, z - h - .52)], (WIDE - .06, .05, .74), tone=np.array(PANEL)*b.dice.uniform(.78, 1.2), bevel=.008)


def roof():
    line = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]; z = B3TOP; b.along(line, [(-.03, z - .72), (.05, z - .70), (.05, z - .52), (.12, z - .44), (.12, z - .30), (.34, z - .16), (.34, z), (-.03, z)], closed=True)
    d = [('s', X0 + 9 + 17.*i) for i in range(5)] + [('n', X0 + 9 + 17.*i) for i in range(5)] + [('w', (Y0 + Y1)/2), ('e', (Y0 + Y1)/2)]; b.redroof(X0, X1, Y0, Y1, z, 3.1, REDTIN, .42, d)
    b.back(line, -3., z - .1)


PX, PW = 10.2, 8.5          # middle and half width of the porch


def porch():
    """A hollow front with teeth under the ledge on six pillars, wide steps of dark red granite."""
    z0, z1, fl = 6.35, 8.15, 1.65; wall_ = Y0 + .02; line = curve(PX, PW - 1.7, PW, Y0 - 8.4, Y0 - 7.2, .7, wall_); h = z1 - z0; S = CREAM*np.array([.98, .94, .86])
    prof = [(0, z0), (.06, z0 + .03), (.06, z0 + .16), (0, z0 + .22), (0, z1 - .62), (.05, z1 - .58), (.05, z1 - .36), (.20, z1 - .30), (.20, z1 - .10), (.26, z1 - .06), (.26, z1)]; b.porch(line, z0, z1, S, CREAM*.8, prof=prof, stone=1.0, top=(.4, .4, .4))
    run = [np.array(q) for q in line]
    for p, q in zip(run[:-1], run[1:]):                                     # teeth
        with P.side(p, q): L = b.wide(p, q); n = max(1, round(L/.24)); u = (np.arange(n) + .5)*L/n; m.boxes(np.stack([u, np.full(n, .10), np.full(n, z1 - .47)], 1), (.12, .12, .17), tone=S, bevel=.008)
    f = line[2:-2]; on = lambda x: (PX + x, float(np.interp(PX + x, [q[0] for q in f], [q[1] for q in f])))
    for word, u0, u1 in (('BAKI', -4.75, -3.15), ('DÖVLƏT', -2.80, -.35), ('UNİVERSİTETİ', .05, 4.75)):
        with P.side(on(u0), on(u1)): b.signs(word, 0., b.wide(on(u0), on(u1)), z0 + .42, .58, .0, .09, .15, STEEL, 'HeroPaint')
    for x in (-5.75, 5.75):
        with P.side(on(x - .6), on(x + .6)): b.disc(b.wide(on(x - .6), on(x + .6))/2, z0 + .70, .42, .015, S*1.06, out=.07, rim=S*.85); b.disc(b.wide(on(x - .6), on(x + .6))/2, z0 + .70, .25, .08, np.array([.25, .30, .34]), out=.03)
    low = .66; pz = np.array([.09, .042, .028])                              # six pillars stand on the lower floor, beams between them with a dark board below
    for x in (-6.2, 0., 6.2):
        for y in (Y0 - 7.2, Y0 - 3.9): b.pillar(PX + x, y, .74, low, z0 - .34, CREAM, RED*1.6, base=.30, cap=.34)
        m.boxes([(PX + x, -(Y0 - 3.9), z0 - .17)], (.60, 7.7, .34), tone=CREAM, bevel=.015); m.boxes([(PX + x, -(Y0 - 5.55), z0 - .345)], (.24, 2.4, .03), mat='HeroWood', tone=pz, bevel=.004)
    for y in (Y0 - 7.2, Y0 - 3.9):
        m.boxes([(PX, -y, z0 - .15)], (12.9, .5, .29), tone=CREAM*.97, bevel=.015)
        for x in (-3.1, 3.1): m.boxes([(PX + x, -y, z0 - .295)], (4.9, .22, .03), mat='HeroWood', tone=pz, bevel=.004)
    for x in (-4.6, -1.6, 1.6, 4.6):
        for y in (Y0 - 6.4, Y0 - 4.75, Y0 - 2.2): m.boxes([(PX + x, -y, z0 - .09)], (.62, .62, .18), mat='HeroGold', tone=(.55, .37, .13), bevel=.02); m.boxes([(PX + x, -y, z0 - .19)], (.34, .34, .05), mat='HeroPaint', tone=(.75, .72, .60), bevel=.01)
    for x in (-6.2, -2.55, 2.55, 6.2): b.pillar(PX + x, Y0 - .10, .62, fl, z0 - .01, CREAM, RED*1.6, base=.26, cap=.30, d=.44)
    q = [(PX - PW + 1.9, Y0 - .5), (PX - PW + 1.9, Y0 - 5.6), (PX + PW - 1.9, Y0 - 5.6), (PX + PW - 1.9, Y0 - .5)]; b.rail(q, z1, 1., (.45, .30, .07), bars=4)
    a, e = (PX - 2.2, Y0 - .12), (PX + 2.2, Y0 - .12); D = np.array([.030, .021, .016]); zt = 5.2; P.skin([(a[0], Y0 + .05), a, e, (e[0], Y0 + .05)], [(0, fl - .3, D), (0, zt, D)]); P.deck([(a[0], Y0 + .05), a, e, (e[0], Y0 + .05)], zt, D)
    with P.side(a, e):                                                     # the doors, dark behind the middle pillars
        m.window(H.rect(2.2, 4.2, fl + .05, zt - .12), .05, (.22, .5, .78), (.66,), .07, .05, D, list(range(28, 32)) + [0, 1], .05); b.drum(2.2, .06, 1.0, fl, 2.35, D)
    with P.side((PX - 9.0, Y0 + .02), (PX + 9.0, Y0 + .02)):               # dark red granite: a low floor with steps on three sides, six steps up to the doors
        b.terrace(0., 18., 0., [8.7, 9.05, 9.40, 9.75], [low, .495, .33, .165], -3., RED*1.05, side=.35); r = np.linspace(fl, low, 7)[:-1]; b.terrace(1.6, 16.4, 0., [1.55 + .33*i for i in range(6)], r, low - .05, RED*1.05)


def hall():
    """The round hall of two storeys on the yard side."""
    cx, y, r, out = HALL3; z = 7.0; n = 24; k = out/r; pts = [(cx + r*cos(t), y - .3 + (r*k + .3)*sin(t)) for t in np.linspace(0, pi, n + 1)]; T_ = m.TRIM
    P.skin(pts, [(0, -3., T_*.72), (0, .5, T_*.72)]) ; b.along(pts, [(.0, .5), (.07, .5), (.07, .62), (0, .70)], mitre=False)
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        L = b.wide(p, q); w = min(1.25, L - .62); C = [b.win(L/2, w, z0, z1, W, list(range(0, 24)), cols=(.5,), bars=(.72,), sill=.04) for z0, z1 in ((1.3, 3.0), (4.35, 6.0))] if w > .7 and i % 2 == 0 else []
        b.facade(p, q, .5, z - .3, C, course=.30, length=(.4, .9))
        with P.side(p, q):
            if C: m.boxes([(L/2, .012, 3.68)], (w, .05, .85), tone=np.array(PANEL)*b.dice.uniform(.85, 1.15), bevel=.008)
            else: m.boxes([(L/2, .02, 3.55)], (min(L*.7, 1.1), .07, 5.6), tone=T_*1.02, bevel=.015)
    b.along(pts, [(-.02, z - .42), (.08, z - .38), (.08, z - .20), (.30, z - .06), (.30, z + .12), (-.02, z + .12)], tone=CREAM, mitre=False); ring = b.grown(pts, .30); P.deck(ring, z + .118, np.array([.33, .33, .32]))
    rail = b.grown(pts, .05); b.along(rail, [(.0, z + .84), (.10, z + .84), (.10, z + 1.0), (-.10, z + 1.0), (-.10, z + .84), (0, z + .84)], tone=CREAM, mitre=False, caps=False); q = np.array(rail)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(.3, s[-1] - .3, int(s[-1]/.34)); m.turned(np.interp(u, s, q[:, 0]), -np.interp(u, s, q[:, 1]), [(.07, z + .10), (.07, z + .18), (.04, z + .22), (.075, z + .42), (.04, z + .70), (.07, z + .76), (.07, z + .86)], 8, mat='HeroStone', tone=CREAM)
    b.back([p for p in pts], -3., z, inn=.5)


PARTS = dict(long_sides=long_sides, ends=ends, roof=roof, porch=porch, hall=hall)


def build(parts=None):
    b.dress(OCHRE, ((1., .34), (.95, .24), (1.05, .20), (.88, .12), (1.09, .10)), .03, 2008, .62)
    for k, f in PARTS.items():
        if not parts or k in parts: f()


def hull():
    h = m.hull_box; h(X0 - .42, X1 + .42, Y0 - .42, Y1 + .42, 30., B3TOP + 1.5); h(X0, X1, Y0, Y1, -3, 31.); cx, y, r, out = HALL3; m.hull_prism([(cx + r*cos(t), y - .3 + (out + .6)*sin(t)) for t in np.linspace(0, pi, 11)], -3, [8.] * 11)
    h(PX - PW, PX + PW, Y0 - 8.66, Y0, 6., 8.15); [h(PX + x - .37, PX + x + .37, yy - .37, yy + .37, 0, 6.1) for x in (-6.2, 0, 6.2) for yy in (Y0 - 7.2, Y0 - 3.9)]; h(PX - 9., PX + 9., Y0 - 8.7, Y0, -3, .66); m.hull_ramp(PX - 9., PX + 9., Y0 - 9.75, Y0 - 8.7, -3, .1, .66, 'y'); h(PX - 7.4, PX + 7.4, Y0 - 1.55, Y0, -3, 1.65); m.hull_ramp(PX - 7.4, PX + 7.4, Y0 - 3.4, Y0 - 1.55, -3, .7, 1.65, 'y')
