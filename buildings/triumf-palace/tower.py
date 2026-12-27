"""Triumf Palace, house A: two floors of dark glass between red brown pillars, three yellow floors, eight cream ones with white pilasters, four with tall round topped windows, corner turrets of glass with red roofs.
x to the right of the front (south-west along Tabriz street), y to the back, z up from the pavement. The parts come from kit/stately.py."""
import numpy as np
from math import pi, sin, cos
import mason, bodies as b, stately as t
from faced import Side, lin

HX, HY, FOOT = 16.0, 13.25, -3.4                       # half the front, half the side, way 1211928757
F, POD = 3.4, 10.0
Z1, Z2, Z3 = POD, POD + 3*F, POD + 11*F                 # feet of the yellow, the cream and the arched floors
TOP = Z3 + 4*F                                          # 61.0
DEEP = 1.35
YELLOW, CREAM, WHITE, RED, TILE = np.array([.46, .285, .090]), np.array([.40, .345, .255]), np.array([.56, .55, .52]), np.array([.150, .062, .058]), np.array([.34, .085, .055])
NAVY, BRONZE, IRON = np.array([.030, .050, .095]), np.array([.075, .062, .048]), np.array([.035, .035, .038])
t.STONE = WHITE; t.FRAME = np.array([.60, .60, .58])
CORNER = 3.7
WIDE = [('B', 2.65), ('W', 6.2), ('M', 6.9), ('W', 6.2), ('B', 2.65)]
NARROW = [('S', 3.3), ('B', 3.25), ('W', 6.0), ('B', 3.25), ('S', 3.3)]
LINE = [(0, 0), (.10, .03), (.10, .22), (.18, .28), (.18, .38), (0, .42)]


def tone(z): return YELLOW if z < Z2 - .1 or z > Z3 - .1 else CREAM


def floors(): return [Z1 + F*i for i in range(15)]


def panes(s, u0, u1, z0, z1, o, n, m, c=NAVY, mat='HeroGlass', gap=.05):
    """A wall of glass: n x m panes in thin bars before a dark sheet."""
    e, h = np.linspace(u0, u1, n + 1), np.linspace(z0, z1, m + 1); i, j = [k.ravel() for k in np.meshgrid(np.arange(n), np.arange(m))]; s.box(u0, u1, o - .12, o - .05, z0, z1, 'HeroPaint', IRON); d = t.dice.normal(0, .0015, len(i)); s.box(e[i] + gap/2, e[i + 1] - gap/2, o - .06, o + d, h[j] + gap/2, h[j + 1] - gap/2, mat, c*(1 + t.dice.normal(0, .10, len(i)))[:, None])


def ends(p, L, z0, z1, tone): p.box([0, L - .25], [.25, L], -DEEP - .02, -.36, z0, z1, 'HeroStone', tone)


def siding(p, L, z0, z1, holes, tone): t.courses(p, .36, L - .36, z0, z1, .425, .025, .03, [(m, w + .4, f - .2, q + .2, r) for m, w, f, q, r in holes], tone)


def bay(s, u0, w):
    """The wide bay: dark glass below, pairs of windows, the great arch on top."""
    p = s.part(u0, u0 + w); L = w; c = L/2; X = (c - 1.35, c + 1.35)
    # yellow floors
    H = [(x, 2.2, Z1 + .15, Z2 - .35, None) for x in X]; t.wall(p, 0, L, Z1 - .5, Z2, H, tone=YELLOW, o0=-.36); ends(p, L, Z1 - .5, Z2, YELLOW)
    for x in X:
        for i in range(3): z = Z1 + .15 + i*F; panes(p, x - 1.1, x + 1.1, z + (.0 if i == 0 else .0), z + 2.35, -.12, 2, 2); p.box(x - 1.1, x + 1.1, -.24, -.13, z + 2.35, min(z + F, Z2 - .35), 'HeroPaint', BRONZE)
    p.box([c - .2, .0, L - .62], [c + .2, .62, L], 0., .10, Z1 + .02, Z2 - .3, 'HeroStone', [YELLOW*1.05, WHITE, WHITE])
    # cream floors
    H = [(x, 1.75, Z2 + i*F + .95, Z2 + i*F + 2.75, None) for i in range(8) for x in X]; t.wall(p, 0, L, Z2, Z3, H, tone=CREAM, o0=-.36); ends(p, L, Z2, Z3, CREAM); siding(p, L, Z2 + .5, Z3 - .05, H, CREAM)
    for h in H: t.window(p, h, split=(3, 1), o=-.16); m, a, f, g, _ = h; p.box(m - .875, m + .875, -.205, -.115, g - .6, g - .54, 'HeroPaint', t.FRAME); t.surround(p, h, .17, .07, key=False); p.box(m - 1.1, m + 1.1, 0., .12, f - .2, f - .1, 'HeroStone', WHITE)
    for i in (2, 4, 6): z = Z2 + i*F + .15; p.box(.36, L - .36, .0, .07, z, z + .22, 'HeroStone', WHITE)
    for u in (0., L - .7):
        p.box(u, u + .7, 0., .20, Z2 + .4, Z3 - .3, 'HeroStone', WHITE)
        for z in (Z2 + .42, Z2 + 2*F + .10, Z2 + 4*F + .10, Z2 + 6*F + .10, Z3 - .75): p.box(u - .07 if u else u + .004, u + .77 if not u else u + .696, 0., .29, z, z + .34, 'HeroStone', WHITE)
    # the arch over four floors
    r = 2.15; a = (c, 2*r, Z3 + .55, TOP - .75, r); t.wall(p, 0, L, Z3, TOP, [a], tone=YELLOW, o0=-.36); ends(p, L, Z3, TOP, YELLOW)
    p.box(c - r, c + r, -.42, -.30, Z3 + .5, TOP - .7, 'HeroPaint', IRON); e = np.linspace(c - r, c + r, 5); zs = TOP - .75 - r
    for i in range(4):
        z = np.linspace(Z3 + .57, zs, 7); p.box(e[i] + .10, e[i + 1] - .10, -.31, -.25, z[:-1] + .025, z[1:] - .025, 'HeroGlass', NAVY*(1 + t.dice.normal(0, .1, 6))[:, None]); p.box(e[i + 1] - .06, e[i + 1] + .06, -.31, -.12, Z3 + .55, zs + .02, 'HeroPaint', YELLOW*1.15) if i < 3 else None
    for r0, r1 in ((0., 1.0), (1.12, 2.13)): g = np.linspace(.03, pi - .03, 15); p.plate([(c + r1*cos(v), zs + .06 + r1*sin(v)*.97) for v in g] + ([(c + r0*cos(v), zs + .06 + r0*sin(v)) for v in g[::-1]] if r0 else []), -.31, -.25, 'HeroGlass', NAVY)
    g = np.linspace(0, pi, 15); p.plate([(c + 1.12*cos(v), zs + 1.12*sin(v)) for v in g] + [(c + 1.0*cos(v), zs + 1.0*sin(v)) for v in g[::-1]], -.31, -.12, 'HeroPaint', YELLOW*1.15)
    t.surround(p, a, .42, .20, foot=False, key=True); p.box([c - r - .52, c + r + .005], [c - r - .005, c + r + .52], 0., .28, Z3 + .42, Z3 + .8, 'HeroStone', WHITE)
    return p


def balcony(s, u0, w, wide=False):
    """A column of balconies cut into the wall."""
    p = s.part(u0, u0 + w); L = w
    for i, z in enumerate(floors()):
        c = tone(z); g = .003*(i % 2); p.box(.002, L - .002, -DEEP - .02, -.02, z - .28, z, 'HeroStone', c); p.box(.004, L - .004, -.03, .03, z - .42 + g, z + .06, 'HeroStone', c if z > Z2 + .1 or z < Z2 - .1 else WHITE)
        # back wall: door and window
        k = int(t.dice.integers(0, 24)); q = p.part(0, L, -DEEP); m = [(L/2, 1.7)] if not wide else [(L*.25, 1.9), (L*.75, 1.9)]
        for j, (x, v) in enumerate(m): q.box(x - v/2 - .07, x + v/2 + .07, -.05, .03, z, z + 2.45, 'HeroPaint', t.FRAME); q.pane(x - v/2, x - .04, z + .10, z + 2.38, .035, (k + j) % 24); q.pane(x + .04, x + v/2, z + .10, z + 2.38, .035, (k + j + 5) % 24)
        if wide:
            q.box(L/2 - .42, L/2 + .42, .02, .34, z + .15, z + .85, 'HeroPaint', t.FRAME*.95); q.box(L/2 - .3, L/2 + .12, .335, .35, z + .22, z + .78, 'HeroPaint', IRON); e = np.linspace(.0, L, 4); p.box(e[:-1] + .06, e[1:] - .06, -.05, -.025, z + .1, z + 1.0, 'HeroGlass', NAVY*.7 + .05); p.box(e[1:-1] - .035, e[1:-1] + .035, -.07, -.01, z + .05, z + 1.06, 'HeroPaint', WHITE)
        else: n = int(L/.17); x = (np.arange(n) + .5)*L/n; p.box(x - .016, x + .016, -.055, -.02, z + .05, z + .98, 'HeroPaint', WHITE); p.box(.0, L, -.06, -.015, [z + .16, z + .60], [z + .20, z + .64], 'HeroPaint', WHITE)
        p.box(.0, L, -.075, 0., z + .98, z + 1.05, 'HeroPaint', WHITE)
    p.box(.002, L - .002, -DEEP - .02, .028, TOP - .42, TOP, 'HeroStone', YELLOW)


def strip(s, u0, w):
    """A strip of wall with one wide window on each floor."""
    p = s.part(u0, u0 + w); L = w; m = L/2
    for a, c, col in ((Z1 - .5, Z2, YELLOW), (Z2, Z3, CREAM), (Z3, TOP, YELLOW)):
        H = [(m, 1.8, z + .5, z + 2.6, None) for z in floors() if a - .1 < z < c - .1]; t.wall(p, 0, L, a, c, H, tone=col, o0=-.36); ends(p, L, a, c, col)
        for h in H: t.window(p, h, split=(3, 1), o=-.16); p.box(m - .9, m + .9, -.205, -.115, h[3] - .7, h[3] - .64, 'HeroPaint', t.FRAME); p.box(m - 1.15, m + 1.15, 0., .14, h[2] - .22, h[2] - .08, 'HeroStone', col*1.08); t.surround(p, h, .12, .05, key=False, tone=WHITE)
    for a, c in ((Z1, Z2 - .3), (Z2 + .42, Z3 - .3)): p.box(.0, .42, 0., .16, a, c, 'HeroStone', WHITE)


def corners():
    """Glass towers at the four corners, half a metre before the walls, each with a turret on top."""
    q = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]
    for i, (x, y) in enumerate(q):
        gx, gy = np.sign(x), np.sign(y); O = .5; x0, x1 = sorted((x + gx*O, x - gx*CORNER)); y0, y1 = sorted((y + gy*O, y - gy*CORNER)); b.box(x0 + .16, x1 - .16, y0 + .16, y1 - .16, Z1 - .5, TOP + .1, 'HeroStone', YELLOW*.8); R = [Side((x0, y0), (x1, y0)), Side((x1, y0), (x1, y1)), Side((x1, y1), (x0, y1)), Side((x0, y1), (x0, y0))]
        for s in R:
            L = s.L; out = (s.n[0]*gx + s.n[1]*gy) > 0; first = s.d@np.array([gx, gy]) > 0          # the glass lies at the corner end
            if not out: s.box(.0, L, -.17, -.004, Z1 - .5, TOP + .1, 'HeroStone', YELLOW); continue
            a, c = (.95, L - .10) if first else (.10, L - .95); v = (0., .95) if first else (L - .95, L); s.box(*v, -.17, -.003 if first else -.006, Z1 - .5, TOP + .1, 'HeroStone', YELLOW); s.box((L - .10) if first else .003, L if first else .10, -.17, .0 if first else -.003, Z1 - .5, TOP + .1, 'HeroPaint', IRON)
            for k, z in enumerate(floors()): panes(s, a, c, z + .02, z + 2.75, -.03, 2, 3); s.box(a, c, -.15, -.045, z + 2.75, min(z + F + .02, TOP), 'HeroPaint', NAVY*.5)
            # a round pillar on the yellow floors, a white pilaster above
            m = (v[0] + v[1])/2; t.column(s, m, .12, Z1 + .05, Z2 - .1, .24, WHITE, 12); s.box(m - .34, m + .34, 0., .17, Z2 + .43, Z3 - .2, 'HeroStone', WHITE); s.box(m - .42, m + .42, 0., .30, [Z2 + .4, Z3 - .7], [Z2 + 1.0, Z3 - .1], 'HeroStone', WHITE); s.box(m - .26, m + .26, 0., .12, Z3 + .4, TOP - .1, 'HeroStone', WHITE)
        P = [R[0].at(0, 0), R[0].at(R[0].L, 0), R[2].at(0, 0), R[2].at(R[2].L, 0)]; mid = (P[2] + P[3])/2 if gy < 0 else (P[0] + P[1])/2; ring = [mid, P[3], P[0], P[1], P[2], mid] if gy < 0 else [mid, P[1], P[2], P[3], P[0], mid]
        for z, d, h in ((Z2 - .02, 1.3, 1.), (Z3 - .02, 2., 1.2)): t.ledge(ring, z, LINE, d, h, tone=WHITE)
        t.ledge(ring, TOP - .1, LINE, 4.2, 1.7, tone=WHITE); z = TOP + .6; cx, cy = (x0 + x1)/2 + gx*.1, (y0 + y1)/2 + gy*.1; w = 1.65
        A = [(cx - w, cy - w), (cx + w, cy - w), (cx + w, cy + w), (cx - w, cy + w)]
        for j in range(4):
            s = Side(A[j], A[(j + 1) % 4]); h = (w, 1.1, z + .8, z + 2.7, .55); e = (0., s.L) if j % 2 == 0 else (.36, s.L - .36); t.wall(s, *e, z - .3, z + 3.3, [h], o0=-.36, tone=YELLOW); t.window(s, h, split=(2, 2), o=-.16); t.surround(s, h, .16, .06, tone=WHITE, key=False); s.box([.0, s.L - .3], [.3, s.L], 0., .07 + .004*(j % 2), z, z + 3.2, 'HeroStone', WHITE)
        c0 = ((A[2][0] + A[3][0])/2, A[2][1]); t.ledge([c0, A[3], A[0], A[1], A[2], c0], z + 3.2, LINE, 2.2, 1., tone=WHITE); K = [(cx + a*1.95, cy + d*1.95) for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; K = t.steep(K, z + 3.6, z + 5.4, .75, tone=TILE, flat=False); t.ledge([((K[2] + K[3])/2), *[K[u] for u in (3, 0, 1, 2)], (K[2] + K[3])/2], z + 5.3, LINE, .9, .7, tone=TILE*.8); K = t.steep(K, z + 5.55, z + 7.2, 1.05, tone=TILE*1.05); t.turn((cx, cy), [(.16, z + 7.1), (.10, z + 7.6), (.17, z + 7.8), (.05, z + 8.1), (0., z + 9.0)], 'HeroPaint', WHITE, 8)


def crown(s, L, plan):
    """The edge of the roof, little houses in the steep roof over the bays, a gable over the middle balconies."""
    t.moulding(s, CORNER - .2, L - CORNER + .2, TOP - .1, LINE, 3.2, 1.6, tone=WHITE + .0); u = CORNER
    for k, w in plan:
        c = u + w/2; z = TOP + .5
        if k == 'W':
            p = s.part(c - 1.9, c + 1.9, -.25); h = (1.9, 1.5, z + .75, z + 2.5, .75); t.wall(p, 0, 3.8, TOP + .1, z + 3.0, [h], o0=-2.6, tone=YELLOW); t.window(p, h, split=(2, 2), o=-.2); t.surround(p, h, .2, .07, tone=WHITE); t.moulding(p, -.0, 3.8, z + 2.98, LINE, 1.6, .9, tone=WHITE); q = [p.at(-.25, .3), p.at(4.05, .3), p.at(4.05, -2.6), p.at(-.25, -2.6)]; t.steep(q, z + 3.35, z + 4.9, .9, tone=TILE, under=.08)
        if k == 'M':
            p = s.part(u + .2, u + w - .2, -.05); l = w - .4; H = [(l*.27, 1.7, z + .2, z + 2.3, None), (l*.73, 1.7, z + .2, z + 2.3, None)]; t.wall(p, 0, l, TOP + .1, z + 3.0, H, o0=-3.4, tone=YELLOW); [t.window(p, h, split=(2, 1), o=-.25) for h in H]; t.moulding(p, 0, l, z + 2.98, LINE, 2., 1., tone=WHITE); m = l/2; p.plate([(m - 2., z + 3.3)] + [(m + 2.*cos(a), z + 3.4 + 1.5*sin(a)) for a in np.linspace(pi, 0, 17)] + [(m + 2., z + 3.3)], -.5, .0, 'HeroStone', YELLOW); p.plate([(m + 2.0*cos(a), z + 3.4 + 1.5*sin(a)) for a in np.linspace(0, pi, 17)] + [(m + 1.7*cos(a), z + 3.4 + 1.22*sin(a)) for a in np.linspace(pi, 0, 17)], 0., .12, 'HeroStone', WHITE); p.disc(m, z + 4.0, .46, 0., .09, 'HeroStone', WHITE, 24)
        u += w


def podium():
    """Two floors of dark glass between strong pillars of red brown stone, a heavy cornice over them."""
    E = .7; X, Y = HX + E, HY + E; q = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]; b.box(-X + .9, X - .9, -Y + .9, Y - .9, FOOT, POD - 1.2, 'HeroPaint', IRON)
    for i in range(4):
        s = Side(q[i], q[(i + 1) % 4]); L = s.L; n = 6 if i % 2 == 0 else 5; pw = 1.0; e = np.linspace(pw/2, L - pw/2, n + 1)
        s.box(e[1:-1] - pw/2, e[1:-1] + pw/2, -.95, -.012, FOOT, POD - 1.4, 'HeroStep', RED); s.box(e[1:-1] - .28, e[1:-1] + .28, -.012, .07, .5, POD - 1.7, 'HeroStep', RED*1.1)
        if i % 2 == 0: s.box([0, L - pw], [pw, L], -pw, -.012, FOOT, POD - 1.4, 'HeroStep', RED)
        for a, c in zip(e[:-1] + pw/2, e[1:] - pw/2): panes(s, a, c, .15, 4.0, -.45, 4, 2, np.array([.030, .034, .036])); s.box(a, c, -.62, -.40, 4.0, 5.0, 'HeroPaint', BRONZE); panes(s, a, c, 5.0, POD - 1.4, -.45, 4, 2, np.array([.034, .040, .044])); s.box(a, c, -.7, -.36, FOOT, .15, 'HeroStep', RED*.7)
    M = [(q[2][0] + q[3][0])/2, Y]; ring = [M, q[3], q[0], q[1], q[2], M]
    b.box(-X, X, -Y, Y, POD - 1.42, POD - .52, 'HeroStep', RED, skip=(1,)); t.ledge(ring, POD - .92, [(0, 0), (.12, .04), (.12, .16), (.30, .30), (.30, .52), (.42, .62), (.42, .84), (0, .92)], 1., 1., 'HeroStep', RED*1.08); b.box(-X + .02, X - .02, -Y + .02, Y - .02, POD - .55, POD - .02, 'HeroStep', RED*.8)


def lay():
    t.dice = np.random.default_rng(18); podium(); corners(); q = [(-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)]; b.box(-HX + DEEP, HX - DEEP, -HY + DEEP, HY - DEEP, Z1 - .4, TOP + .05, 'HeroStone', CREAM*.95)
    for i in range(4):
        s = Side(q[i], q[(i + 1) % 4]); L = s.L; plan = WIDE if i % 2 == 0 else NARROW; k = (L - 2*CORNER)/sum(w for _, w in plan); plan = [(a, w*k) for a, w in plan]; u = CORNER
        for a, w in plan: (bay(s, u, w) if a == 'W' else strip(s, u, w) if a == 'S' else balcony(s, u, w, a == 'M')); u += w
        g = .004*(i % 2)
        for z, d in ((Z2 - .05, 1.), (Z3 - .06, 1.2)): t.moulding(s, CORNER - .3, L - CORNER + .3, z + g, LINE, d, 1., tone=WHITE)
        crown(s, L, plan)
    a = 1.2; R = [(-HX + a, -HY + a), (HX - a, -HY + a), (HX - a, HY - a), (-HX + a, HY - a)]; I = t.steep(R, TOP + .06, TOP + 5.2, 2.6, tone=TILE, top=lin('8c8a86')*.6); M = (I[2] + I[3])/2; t.ledge([M, I[3], I[0], I[1], I[2], M], TOP + 5.1, LINE, 1., 1., tone=WHITE); b.box([-5., 2.], [0., 7.], [-3., -2.], [3., 4.], TOP + 5.15, [TOP + 7.4, TOP + 6.6], 'HeroStone', CREAM)


def hull():
    mason.hull.clear(); X, Y = HX + .9, HY + .9; mason.hull_box(-X, X, -Y, Y, FOOT, POD); mason.hull_box(-HX, HX, -HY, HY, POD, TOP + .5); mason.hull_box(-HX + 3, HX - 3, -HY + 3, HY - 3, TOP + .5, TOP + 5.3)
    for x in (-1, 1):
        for y in (-1, 1): cx, cy = x*(HX - 1.5), y*(HY - 1.5); mason.hull_box(cx - 2., cx + 2., cy - 2., cy + 2., TOP + .5, TOP + 6.)
