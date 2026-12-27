"""Stone house in old style, Inshaatchilar avenue: two storeys of shops under arches, over them open loggias with baluster rails between tall piers; two end blocks and a wide middle block of grooved stone stand forward on giant round columns, with round attic windows over the cornice and a glass floor behind the edge.
x along the avenue (to the north), y to the back (west), z up from the pavement. Parts from kit/stately.py and kit/highflats.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, YF, YW, YB = 30.2, -6.15, -3.95, 6.15                           # half the length, front of the forward blocks, front of the arcade, rear; way 148789256
END, MID, DEEP = 23.7, 7.7, 1.9                                    # inner edge of the end blocks, half the middle block, depth of the loggias
FOOT, BELT, FLOOR, HIGH = -3.3, 8.4, 9.6, 3.1
F = [FLOOR + k*HIGH for k in range(4)]; EAVE = 22.0; GLASS = 25.3; BAY = (END - MID)/3
t.STONE = lin('dccba2')*.82; t.FRAME = np.array([.20, .17, .14]); S = t.STONE; WHITE, OCHRE, DARK, SIGN, GRANITE, IRON = lin('e6e2d8')*.86, lin('d2b27a')*.72, np.array([.03, .03, .032]), np.array([.030, .032, .034]), np.array([.20, .18, .16]), np.array([.04, .04, .042])
LINE = [(0, 0), (.10, .02), (.10, .12), (.22, .18), (.22, .30), (0, .36)]; BIG = [(0, 0), (.12, .02), (.12, .16), (.80, .30), (.80, .52), (.98, .68), (.98, .84), (0, .92)]
ARCADE = [-26.95] + [-END + (k + .5)*BAY for k in range(3)] + [-5.1, 0., 5.1] + [MID + (k + .5)*BAY for k in range(3)] + [26.95]


def ring(s, m, z, r, r2, o0, o1, tone, n=12, mat='HeroStone'):
    """Half a ring of stone standing on z."""
    p = [(m + r*cos(a), z + r*sin(a)) for a in np.linspace(pi, 0, n + 1)]; q = [(m + r2*cos(a), z + r2*sin(a)) for a in np.linspace(pi, 0, n + 1)]
    for i in range(n): s.plate([p[i], q[i], q[i + 1], p[i + 1]], o0, o1, mat, tone)


def flutes(s, m, w, z0, z1, o, tone=None, n=3):
    """A flat pilaster with upright grooves."""
    tone = S if tone is None else tone; x = np.linspace(m - w/2, m + w/2, 2*n + 2); s.box(x[0] + .01, x[-1] - .01, 0., o - .035, z0, z1, 'HeroStone', tone*.62); s.box(x[::2], x[1::2], 0., o, z0 + .004, z1 - .004, 'HeroStone', tone); s.box(m - w/2 - .06, m + w/2 + .06, 0., o + .06, z0 - .45, z0 + .05, 'HeroStone', tone*.97); s.box(m - w/2 - .05, m + w/2 + .05, 0., o + .05, z1 - .05, z1 + .22, 'HeroStone', tone)


def arcade():
    s = Side((-W, YW), (W, YW)); L = s.L; u = [x + W for x in ARCADE]; H = []
    for i, m in enumerate(u): w = 3.3 if i not in (0, 10) else 2.9; H += [(m, w, FOOT, 4.55, None), (m, w - .3, 5.15, 7.75, (w - .3)/2)] if i != 5 else [(m, 3.4, FOOT, 6.6, None)]
    t.wall(s, .45, L - .45, FOOT, FLOOR - .42, H)
    for i, m in enumerate(u):
        if i == 5:                                                  # the way through to the yard
            s.box(m - 1.7, m + 1.7, -3.4, -3.3, FOOT, 6.62, 'HeroPaint', DARK*1.6); s.box([m - 1.8, m + 1.7], [m - 1.7, m + 1.8], -3.4, -.455, FOOT, 6.7, 'HeroStone', S*.8); s.box(m - 1.72, m + 1.72, -3.4, -.44, 6.6, 6.7, 'HeroStone', S*.8); s.box(m - 1.7, m + 1.7, -3.4, .02, FOOT, .05, 'HeroStep', GRANITE); s.box(m - 1.95, m + 1.95, 0., .09, 6.6, 6.95, 'HeroStone', S); continue
        w = 3.3 if i not in (0, 10) else 2.9; a, c = m - w/2, m + w/2; s.box(a, c, -.40, -.34, .16, 3.5, 'Glass', (.045, .050, .052)); x = np.array([a, m - .75, m, m + .75, c]); s.box(np.maximum(x - .035, a), np.minimum(x + .035, c), -.36, -.27, .16, 3.5, 'HeroPaint', IRON); s.box(a, c, -.36, -.275, [.16, 2.6, 3.42], [.26, 2.68, 3.5], 'HeroPaint', IRON); s.box(a, c, -.42, .10, FOOT, .16, 'HeroStep', GRANITE)
        s.box(a + .003, c - .003, -.40, -.03, 3.5, 4.55, 'HeroPaint', SIGN); [t.turn(s.at(v, -.12), [(.0, .15), (.17, .15), (.17, .32), (.13, .36), (.115, 3.3), (.17, 3.38), (.17, 3.5), (.0, 3.5)], 'HeroStone', S, 14) for v in (a + .30, c - .30)]
        q = (m, w - .3, 5.15, 7.75, (w - .3)/2); s.box(m - w/2 + .1, m + w/2 - .1, -.30, -.24, 5.1, 7.78, 'Glass', (.040, .046, .048)); n = np.linspace(m - q[1]/2, m + q[1]/2, 4)[1:-1]; s.box(n - .03, n + .03, -.25, -.19, 5.15, 7.7, 'HeroPaint', t.FRAME); s.box(m - q[1]/2, m + q[1]/2, -.25, -.195, [5.15, 6.25], [5.23, 6.32], 'HeroPaint', t.FRAME)
        t.surround(s, q, .30, .12, tone=S, foot=True); s.box(m - w/2 - .35, m + w/2 + .35, 0., .20, 4.86, 5.13, 'HeroStone', S); v = np.linspace(m - q[1]/2 + .06, m + q[1]/2 - .06, 13); s.box(v - .012, v + .012, -.16, -.13, 5.16, 5.95, 'HeroPaint', IRON); s.box(v[0], v[-1], -.165, -.125, 5.93, 5.98, 'HeroPaint', IRON)
    for i in range(10):
        m = (u[i] + u[i + 1])/2 if i not in (0, 3, 6, 9) else W + (-END - .55, -MID - .55, MID + .55, END + .55)[(0, 3, 6, 9).index(i)]*1.; flutes(s, m, .95, .60, 7.95, .16)
    s.box(.45, L - .45, .0, .05, .02, .45, 'HeroStone', S*.9)


def loggias(x0, x1):
    """Four floors of open loggias over three bays of the arcade."""
    s = Side((x0, YW), (x1, YW)); L = s.L; q = s.part(0, L, -DEEP); H = []
    for i in range(3):
        for f in F: H += [((i + .5)*BAY - 1.15, 1.7, f + .85, f + 2.35, None), ((i + .5)*BAY + 1.1, 1.3, f + .06, f + 2.35, None)]
    t.wall(q, .0, L, FLOOR - .1, EAVE + .1, H, o0=-.3, mat='HeroPaint', tone=OCHRE); [t.window(q, k, split=(2, 1), o=-.10, tone=WHITE*.8) for k in H]
    s.box([-.4, L], [0., L + .4], -DEEP - .25, -.004, FLOOR - .1, EAVE + .1, 'HeroStone', S*.95)
    for k, f in enumerate(F + [EAVE]):
        s.box(.0, L, -DEEP, -.02, f - .30, f - .004, 'HeroPaint', S*.85); s.box(0., L, -.45, .0, f - .42, f, 'HeroStone', S)
        if 0 < k < 4: s.box(0., L, .0, .10, [f - .16], [f + .02], 'HeroStone', S)
    for i in range(3):
        a, c = i*BAY + (.42 if i else .0), (i + 1)*BAY - (.42 if i < 2 else .0)
        for k, f in enumerate(F):
            if k: p = (a + c)/2; g = [(a, p - 1.32), (p - 1.08, p + 1.08), (p + 1.32, c)]; [t.balusters(s, u0, u1, f + .02, f + .98, -.22, -.04, tone=S) for u0, u1 in g]; [(s.box(v - .12, v + .12, -.26, .0, f + .003, f + 1.10, 'HeroStone', S), t.turn(s.at(v, -.13), [(.05, f + 1.09), (.10, f + 1.2), (.06, f + 1.3), (.0, f + 1.36)], 'HeroStone', S, 10)) for v in (p - 1.2, p + 1.2)]
            else: s.box(a, c, -.30, -.02, f + .003, f + .60, 'HeroStone', S)
            if (i, k) in ((0, 1), (1, 3)): s.box(a, c, -.50, -.44, f, f + HIGH - .42, 'Glazing', (.10, .16, .20)); v = np.linspace(a, c, 5); s.box(np.maximum(v - .03, a), np.minimum(v + .03, c), -.46, -.38, f, f + HIGH - .42, 'HeroPaint', t.FRAME*.6)
    for m in (BAY, 2*BAY):
        s.box(m - .42, m + .42, -DEEP + .01, .06, FLOOR, EAVE - .005, 'HeroStone', S); s.box([m - .30, m + .08], [m - .08, m + .30], .05, .13, F[1] + .3, EAVE - .45, 'HeroStone', S); s.box(m - .50, m + .50, .0, .30, FLOOR + .003, F[1] + .22, 'HeroStone', S); s.box(m - .58, m + .58, .0, .38, F[1] + .2, F[1] + .34, 'HeroStone', S); t.turn(s.at(m, .17), [(.16, F[1] + .33), (.20, F[1] + .55), (.10, F[1] + .8), (.14, F[1] + .95), (.0, F[1] + 1.15)], 'HeroStone', S, 12)
    t.moulding(s, 0., L, EAVE - .40, prof=[(0, 0), (.10, .02), (.10, .16), (.36, .34), (.36, .52), (.48, .64), (.48, .78), (0, .84)], tone=S)
    s.box(0., L, -.30, .0, EAVE + .40, EAVE + .72, 'HeroStone', S); [ring(s, (i + e)*BAY, EAVE + .71, .62, .34, -.24, -.04, S, 10) for i in range(3) for e in (.27, .73)]; [s.box(m - .22, m + .22, -.32, .04, EAVE + .45, EAVE + 1.35, 'HeroStone', S) for m in (BAY, 2*BAY)]
    # the glass floor behind the edge
    g = s.part(0., L, -DEEP - .3); n = 12; x = np.linspace(0., L, n + 1); g.box(0., L, -.12, -.06, EAVE + .2, GLASS - .3, 'Glazing', (.07, .10, .12)); g.box(np.maximum(x - .05, 0.), np.minimum(x + .05, L), -.10, .02, EAVE + .2, GLASS - .3, 'HeroPaint', WHITE); g.box(0., L, -.10, .015, [EAVE + .2, EAVE + 1.2, GLASS - .95, GLASS - .36], [EAVE + .3, EAVE + 1.27, GLASS - .87, GLASS - .28], 'HeroPaint', WHITE)
    g.box(0., L, -.3, .75, GLASS - .28, GLASS, 'HeroPaint', S*1.03)


def forward(x0, x1, spots, wide):
    """A block of grooved stone that stands forward on round columns. spots: middles of its openings, wide: the two high arches of the middle block."""
    s = Side((x0, YF), (x1, YF)); L = s.L; e = .62; n = 4 if wide else 2; X = np.linspace(1.0, L - 1.0, n) if not wide else np.array([1.0, 5.2, L - 5.2, L - 1.0])
    for u in X: t.column(s, u, -.95, .16, BELT, .56, tone=S, n=26); s.box(u - .95, u + .95, -1.9, .0, FOOT, .17, 'HeroStep', GRANITE)
    b.box(x0, x1, YF, YW + .02, BELT, FLOOR, 'HeroStone', S*.97); t.ledge([(x0, YW), (x0, YF), (x1, YF), (x1, YW)], FLOOR - .42, prof=LINE, tone=S); t.ledge([(x0, YW), (x0, YF), (x1, YF), (x1, YW)], BELT + .28, prof=[(0, 0), (.06, .01), (.06, .10), (0, .12)], tone=S)
    if wide: H = [(m, 3.9, FLOOR + .35, EAVE - .75, 1.95) for m in spots]
    else: H = [(m, 2.8, f + (1.05 if k else .75), f + HIGH - .35 - (.25 if k == 3 else 0), None) for m in spots for k, f in enumerate(F)]
    t.wall(s, 0., L, FLOOR, EAVE + .3, H); edge = [(m, w + (1.5 if wide else .0), f, u if not r else u + .45, None if not r else r + .45) for m, w, f, u, r in H] if wide else [(m, 2.8, FLOOR, EAVE - .5, None) for m in spots]
    t.courses(s, -.05, L + .05, FLOOR + .1, EAVE - .45, .44, .05, holes=edge, tone=S); D = 1.75
    for m in spots:
        w = 3.9 if wide else 2.8; q = s.part(m - w/2 - .3, m + w/2 + .3, -D); K = [(w*.5 + .3, 1.9, f + .06, f + 2.35, None) for f in F]; t.wall(q, 0., q.L, FLOOR - .1, EAVE + .1, K, o0=-.3, mat='HeroPaint', tone=OCHRE); [t.window(q, k, split=(2, 1), o=-.10, tone=WHITE*.8) for k in K]
        s.box([m - w/2 - .3, m + w/2], [m - w/2, m + w/2 + .3], -D, -.452, FLOOR, EAVE, 'HeroPaint', S*.9)
        for k, f in enumerate(F + [EAVE]): s.box(m - w/2, m + w/2, -D, -.447 if not (wide and 0 < k < 4) else -.10, f - .30, f if k else f - .02, 'HeroPaint', S*.88)
        if wide:
            for f in F[1:]: s.box(m - w/2, m + w/2, -.42, -.04, f - .42, f + .012, 'HeroStone', S); t.balusters(s, m - w/2 + .25, m + w/2 - .25, f + .01, f + .98, -.30, -.12, tone=S)
            spring = EAVE - .75 - 1.95; [t.column(s, m + v*(w/2 + .30), .16, FLOOR + .02, spring, .21, tone=S, n=14) for v in (-1, 1)]; ring(s, m, spring, w/2 + .48, w/2 + .003, .0, .16, S, 16); s.plate([(m - .16, EAVE - .80), (m + .16, EAVE - .80), (m + .24, EAVE - .12), (m - .24, EAVE - .12)], 0., .26, 'HeroStone', S)
        else:
            for f, k in zip(F, range(4)): s.box(m - w/2 + .2, m + w/2 - .2, .0, .05, f + .22, f + (.85 if k else .6), 'HeroStone', S); s.box(m - w/2 - .02, m + w/2 + .02, -.05, .09, f + (1.05 if k else .75) - .12, f + (1.05 if k else .75) + .01, 'HeroStone', S)
            s.box([m - w/2 - .32, m + w/2 + .02], [m - w/2 - .02, m + w/2 + .32], .0, .09, FLOOR + .1, EAVE - .46, 'HeroStone', S)
    if wide: flutes(s, L/2, 1.0, FLOOR + .5, EAVE - .75, .15)
    # cornice with brackets, attic with round windows
    P = [(x0, YW + 2.), (x0, YF), (x1, YF), (x1, YW + 2.)]; t.ledge(P, EAVE - .46, prof=[(0, 0), (.08, .01), (.08, .14), (.16, .2), (.16, .3), (0, .34)], tone=S); t.ledge(P, EAVE + .02, prof=BIG, tone=S); v = np.linspace(.35, L - .35, max(4, round(L/.82))); s.box(v - .13, v + .13, .0, .66, EAVE + .02, EAVE + .30, 'HeroStone', S)
    for a, c in ((P[0], P[1]), (P[2], P[3])): r = Side(a, c); v = np.linspace(.5, r.L - .5, 5); r.box(v - .13, v + .13, .0, .66, EAVE + .02, EAVE + .30, 'HeroStone', S)
    top = EAVE + .94; b.box(x0 + .05, x1 - .05, YF + .05, YW + 2., EAVE + .2, top + .30, 'HeroStone', S)
    for m in spots:
        ring(s, m, top + .25, 1.62, 1.02, -.75, .02, S, 16); ring(s, m, top + .24, 1.72, 1.50, -.6, .10, S, 16); s.plate([(m + 1.03*cos(a), top + .29 + 1.03*sin(a)) for a in np.linspace(0, pi, 15)], -.42, -.36, 'Glazing', (.06, .075, .085)); [s.plate([(m + .1*cos(a) - .025*sin(a), top + .3 + .1*sin(a) + .025*cos(a)), (m + .1*cos(a) + .025*sin(a), top + .3 + .1*sin(a) - .025*cos(a)), (m + 1.02*cos(a) + .025*sin(a), top + .3 + 1.02*sin(a) - .025*cos(a)), (m + 1.02*cos(a) - .025*sin(a), top + .3 + 1.02*sin(a) + .025*cos(a))], -.37, -.32, 'HeroPaint', WHITE) for a in (pi/4, pi/2, 3*pi/4)]; b.box(s.at(m, 0)[0] - 1.5, s.at(m, 0)[0] + 1.5, YF + .74, YF + 2.4, top, top + 1.2, 'HeroStone', S*.95)
    o = [(x0 + .4, YF + .9), (x1 - .4, YF + .9), (x1 - .4, YW + 2.), (x0 + .4, YW + 2.)]; t.steep(o, top + .28, top + 1.7, .9, mat='HeroRoof', tone=WHITE)


def rest():
    for sign in (1, -1):                                            # the ends of the house
        f = lambda a, c: Side(a, c) if sign > 0 else Side((-c[0], c[1]), (-a[0], a[1])); s = f((W, YW), (W, YB)); q = f((W, YF), (W, YB)); u = (lambda v: v) if sign > 0 else (lambda v: q.L - v)
        t.wall(s, .0, s.L, FOOT, FLOOR - .02, [((.25 + .5*j)*s.L, 1.5, z, z + 1.7, None) for j in range(2) for z in (1.4, 5.6)]); [(t.window(s, k, split=(2, 1), o=-.18), t.surround(s, k, .16, .05, tone=S, key=False)) for k in [((.25 + .5*j)*s.L, 1.5, z, z + 1.7, None) for j in range(2) for z in (1.4, 5.6)]]
        H = [(u(m), 1.5, z + .85, z + 2.45, None) for m in (4.8, 9.2) for z in F]; a, c = sorted((u(.45), u(q.L))); t.wall(q, a, c, FLOOR - .02, EAVE + .3, H); t.courses(q, a, c, FLOOR + .1, EAVE - .45, .44, .05, holes=H, tone=S); [t.window(q, k, split=(2, 1), o=-.16) for k in H]
        for x in (END, MID): r = f((x, YW), (x, YF)) if x == END else f((x, YF), (x, YW)); g = Side(r.at(r.L, 0), r.at(0, 0)) if False else r; a, c = sorted(((r.L - .45, 0.) if x == END else (.45, r.L))) if sign > 0 else sorted(((.45, r.L) if x == END else (0., r.L - .45))); r2 = Side((sign*x, YW), (sign*x, YF)) if (x == END) == (sign > 0) else Side((sign*x, YF), (sign*x, YW)); inn = (x == END) == (sign > 0); a, c = (0., r2.L - .45) if inn else (.45, r2.L); r2.box(a, c, -.45, 0., FLOOR, EAVE + .3, 'HeroStone', S); t.courses(r2, a if not inn else 0., c if inn else r2.L, FLOOR + .1, EAVE - .45, .44, .05, tone=S)
    q = Side((W, YB), (-W, YB)); H = [((j + .5)*q.L/14, 1.7, z + .8, z + 2.3, None) for j in range(14) for z in [.7, 3.9, 6.6] + F]; t.wall(q, .45, q.L - .45, FOOT, EAVE + .3, H, o1=-.004); [t.window(q, k, split=(2, 1), o=-.18) for k in H]; b.box(-W + .4, W - .4, YW + 1.9, YB - .3, EAVE + .0, EAVE + .22, 'HeroPaint', lin('8d8a84')*.6)
    s = Side((W, YB), (-W, YB)); s.box(.0, s.L, -.4, .02, EAVE + .30, EAVE + .95, 'HeroStone', S); [Side(a, c).box(.41 if a[0] < 0 else .0, 6.1 if a[0] < 0 else 5.69, -.4, .0, EAVE + .30, EAVE + .95, 'HeroStone', S) for a, c in (((W, YW + 2.), (W, YB)), ((-W, YB), (-W, YW + 2.)))]
    b.box(-END, END, YW + DEEP + .5, YB - 1.2, EAVE + .2, GLASS - .05, 'HeroPaint', S*.9); b.box(-END, END, YW + DEEP + .3, YB - .9, GLASS - .05, GLASS + .12, 'HeroRoof', WHITE*.9)


def lay():
    t.dice = np.random.default_rng(83); h.plain_panes(((.050, .062, .068), (.036, .045, .050), (.070, .086, .094))); arcade(); loggias(-END, -MID); loggias(MID, END); forward(-W, -END, [3.25], False); forward(END, W, [3.25], False); forward(-MID, MID, [MID - 3.1, MID + 3.1], True); rest()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, YW, YB, FOOT, EAVE + .9); mason.hull_box(-END, END, YW + 2.2, YB - 1., EAVE, GLASS)
    for x0, x1, X in ((-W, -END, (1., 5.5)), (END, W, (1., 5.5)), (-MID, MID, (1., 5.2, 10.2, 14.4))): mason.hull_box(x0, x1, YF, YW + .1, BELT, EAVE + 1.2); [mason.hull_box(x0 + u - .7, x0 + u + .7, YF + .25, YF + 1.65, FOOT, BELT) for u in X]
