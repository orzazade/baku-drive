"""Long cream house of four floors on the square at Suleyman Rahimov street: cleaned stone with thin joints, white window frames and bands, a heavy white cornice on small blocks, iron balconies that change place from floor to floor, shops below.
x along the square as seen from it (to the east), y to the back (north), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, classic as c, highflats as h
from faced import Side, lin

W, D, FOOT = 33.67, 6.8, -3.4
F1, F2, F3, EAVE, CORNICE = 4.6, 8.35, 11.95, 15.3, 1.1; TOP = EAVE + CORNICE; RIDGE = 18.6        # the floors, where the cornice starts, its height
N, SPAN = 26, (2*W - 1.2)/26; M = .6 + SPAN*(np.arange(N) + .5)                                    # windows along the front
CREAM, WHITE, IRON, PIPE, SHUT = lin('e6d9b8')*.86, lin('f1ede2')*.90, np.array([.028, .026, .026]), lin('bfa67c')*.7, np.array([.62, .62, .60])
BALC = {F1: ((1, 2), (7, 2), (13, 2), (20, 1), (24, 2)), F2: ((3, 2), (6, 1), (9, 2), (14, 2), (17, 2), (21, 2)), F3: ((1, 2), (5, 2), (10, 2), (15, 1), (18, 2), (22, 2), (25, 1))}          # first window and number of windows
SHOP = 'dSSdSaDSSwwaDSwSwdDwSwDaaa'                                                                # the ground floor from the left: d D doors, S shutters, w barred windows, a arched shop
PANE = ((.040, .046, .052), (.030, .036, .042), (.062, .068, .072))


def belt(s, a, e, z, high=.5, deep=.8): t.moulding(s, a, e, z, prof=c.BELT, high=high, deep=deep, tone=WHITE)


def front():
    s = Side((-W, -D), (W, -D)); H = []; T = []; rail = {z: {i for a, n in v for i in range(a, a + n)} for z, v in BALC.items()}
    for z, up in ((F1, 2.72), (F2, 2.62), (F3, 2.50)):
        for i, m in enumerate(M): d = i in rail[z]; H.append((m, 1.12, z + (.06 if d else .72), z + up, 0.)); T.append((d, z, i))
    G = []
    for i, k in enumerate(SHOP):
        w, f, e, r = {'d': (1.25, .30, 2.95, 0.), 'D': (1.35, .16, 3.05, 0.), 'S': (1.80, .16, 3.05, 0.), 'w': (1.15, 1.05, 3.0, 0.), 'a': (1.50, .16, 2.75, .30)}[k]; G.append((M[i], w, f, e, r))
    c.wall(s, 0., 2*W, FOOT, F1 - .42, G, tone=CREAM, joints=.55); c.wall(s, 0., 2*W, F1 - .42, F2 - .42, H, tone=CREAM*1.01, joints=.62); c.wall(s, 0., 2*W, F2 - .42, EAVE + .1, H, tone=CREAM*1.02, joints=.62)
    for q, (d, z, i) in zip(H, T):
        c.sash(s, q, split=(2, 3 if d else 2), sill=not d, stone=WHITE); c.frame(s, q, wide=.17, out=.06, head='hood' if z == F1 and i < 6 else None, tone=WHITE)
        if z == F1 and i in (0, 8, 9, 16, 17, 21, 22, 23): x = np.linspace(q[0] - .5, q[0] + .5, 9); s.box(x - .009, x + .009, -.06, -.042, q[2], q[3], 'HeroPaint', WHITE*.8, skip=(0, 1)); s.box(q[0] - .56, q[0] + .56, -.065, -.04, [q[2] + .5, q[3] - .5], [q[2] + .53, q[3] - .47], 'HeroPaint', WHITE*.8)
    for q, k in zip(G, SHOP):
        m, w, f, e, r = q; a, d = m - w/2, m + w/2; c.frame(s, q, wide=.18, out=.055, tone=WHITE)
        if k == 'S':
            s.box(a, d, -.20, -.12, f, e, 'HeroMetal', SHUT); y = np.arange(f + .1, e - .05, .11); s.box(a, d, -.121, -.110, y, y + .025, 'HeroMetal', SHUT*.62); s.box(a - .08, d + .08, .056, .30, e - .02, e + .32, 'HeroMetal', SHUT*1.05)
        elif k == 'a':
            h.plain_panes(((.040, .044, .046),), 'Glass'); t.window(s, q, split=(2, 3), o=-.22, tone=np.array([.10, .09, .08]), bar=.07); h.plain_panes(PANE); s.box(a, d, -.28, -.20, f, f + .45, 'HeroWood', (.10, .06, .04))
        elif k == 'w': c.sash(s, q, split=(2, 2), stone=WHITE); x = np.linspace(a + .08, d - .08, 8); s.box(x - .01, x + .01, -.06, -.04, f, e, 'HeroPaint', WHITE*.75, skip=(0, 1)); s.box(a, d, -.065, -.035, [f + .5, e - .5], [f + .53, e - .47], 'HeroPaint', WHITE*.75)
        else:
            u = e - .55; s.box(a, d, -.26, -.18, f, u, 'HeroWood', (.16, .09, .05) if k == 'd' else (.42, .41, .38)); s.box([a + .12, m + .06], [m - .06, d - .12], -.181, -.16, f + .2, u - .2, 'HeroWood', (.20, .115, .065) if k == 'd' else (.50, .49, .46)); s.box(m - .012, m + .012, -.182, -.165, f, u, 'HeroPaint', (.03, .03, .03)); s.box(a, d, -.26, -.20, u + .06, e, 'Glass', (.05, .05, .05)); s.box(a, d, -.27, -.15, u, u + .062, 'HeroWood', (.3, .28, .25)); s.box(m + .06, m + .10, -.16, -.11, f + 1.0, f + 1.2, 'HeroMetal', (.5, .5, .5))
        if k != 'w': s.box(a - .25, d + .25, .056, .95, FOOT, f - .02, 'HeroStep', CREAM*.75); s.box(a - .25, d + .25, .95, 1.28, FOOT, max(.0, f - .16) + .012, 'HeroStep', CREAM*.72)
    # the foot between the doors, bands, cornice
    e = np.r_[.0, np.array([v for m, w, f, e, r in G if f < .9 for v in (m - w/2 - .20, m + w/2 + .20)]), 2*W]; s.box(e[::2], e[1::2], .0, .09, FOOT, .72, 'HeroStone', CREAM*.90); s.box(e[::2], e[1::2], .0, .12, .72, .80, 'HeroStone', WHITE)
    belt(s, 0., 2*W, F1 - .50, .42, .7); belt(s, 0., 2*W, F2 - .62, .55, 1.0); belt(s, 0., 2*W, F3 - .56, .42, .6); s.box(.02, 2*W - .02, .0, .045, EAVE - .28, EAVE - .16, 'HeroStone', WHITE)
    for z, v in BALC.items():
        for a, n in v: c.balcony(s, M[a] - SPAN*.5 + .12, M[a + n - 1] + SPAN*.5 - .12, z, out=1.05, high=.95, tone=WHITE*.97, rail='iron', iron=IRON, brackets_=z == F1)
    for a, n in BALC[F1][:1] + BALC[F2][1:4:2] + BALC[F3][1::2]: z = {1: F1, 6: F2, 14: F2}.get(a, F3); s.box(M[a] - SPAN*.5 + .1, M[a + n - 1] + SPAN*.5 - .1, .97, 1.03, z + .965, z + 1.0, 'HeroWood', (.24, .07, .045))         # a red hand rail on some
    # rain pipes and coolers
    q = np.arange(10)*tau/10
    for i in (6, 11, 16, 21):
        u = M[i] - SPAN/2 - (.0 if i != 6 else .0); p = s.at(u, .34); b.prism([(p[0] + .07*cos(v), p[1] + .07*sin(v)) for v in q], .15, EAVE + .2, 'HeroMetal', PIPE); s.box(u - .05, u + .05, .0, .30, [2.2, 7.0, 10.6, 14.4], [2.24, 7.04, 10.64, 14.44], 'HeroMetal', PIPE*.6); s.box(u - .16, u + .16, .17, .50, EAVE - .35, EAVE - .02, 'HeroMetal', PIPE)
    for i, z in ((0, F1 - 1.35), (2, F1 - 1.45), (4, F1 - 1.5), (7, F1 - 1.4), (9, F1 - 1.4), (10, F1 + 1.2), (16, F1 + 1.3), (19, F1 + 1.35), (23, F1 + 1.5), (12, F2 + 1.5), (20, F2 + 1.35), (24, F2 + 1.6), (8, F3 + 1.2), (13, F3 + 1.5), (21, F3 + 1.4)): h.cooler(s, M[i] + SPAN*.5 if i not in (15,) else M[i], z)


def others():
    for j, (p, q, n) in enumerate((((W, -D), (W, D), 5), ((W, D), (-W, D), 26), ((-W, D), (-W, -D), 3))):
        s = Side(p, q); L = s.L; a = .46; X = .6 + (L - 1.2)*(np.arange(n) + .5)/n; H = [(m, 1.12, z + .72, z + up, 0.) for z, up in ((F1, 2.72), (F2, 2.62), (F3, 2.5)) for m in X if j != 2 or z > F2]; G = [(m, 1.12, 1.1, 3.0, 0.) for i, m in enumerate(X) if j < 2 and not (j == 1 and i % 6 == 3)]; V = [(m, 1.3, .16, 2.6, 0.) for i, m in enumerate(X) if j == 1 and i % 6 == 3]; H += G + V; e = L - (.46 if j == 2 else 0.)
        c.wall(s, a, e, FOOT, EAVE + .1, H, tone=CREAM*(.98 if j else 1.), joints=.62 if j == 0 else 0.)
        if j: pass
        else: s.box(.0, .46, .0, .020, .03, EAVE, 'HeroStone', CREAM)
        for u in H:
            if u in V: s.box(u[0] - .65, u[0] + .65, -.26, -.18, .16, 2.6, 'HeroWood', (.15, .09, .05)); s.box(u[0] - .9, u[0] + .9, .01, .9, FOOT, .15, 'HeroStep', CREAM*.7); s.box(u[0] - 1., u[0] + 1., .0, 1.0, 2.85, 2.95, 'HeroMetal', (.3, .3, .3)); continue
            c.sash(s, u, stone=WHITE, sill=True)
            if j != 1: c.frame(s, u, wide=.17, out=.06, tone=WHITE)
        s.box(a - .45, e, .021 if j == 0 else .0, .09, FOOT, .72, 'HeroStone', CREAM*.90); [belt(s, .0, L, z, g, d) for z, g, d in ((F1 - .50, .42, .7), (F2 - .62, .55, 1.0), (F3 - .56, .42, .6))]
    # the white cornice on small blocks, the tin roof, chimneys
    R = [(-W, -D), (W, -D), (W, D), (-W, D)]; t.ledge(R + R[:1], EAVE, prof=c.EDGE, high=1., tone=WHITE)
    for p, q in zip(R, R[1:] + R[:1]): s = Side(p, q); x = np.arange(.35, s.L - .2, .62); s.box(x - .11, x + .11, .10, .56, EAVE + .30, EAVE + .575, 'HeroStone', WHITE*.97)
    k = .55; O = [(-W - k, -D - k), (W + k, -D - k), (W + k, D + k), (-W - k, D + k)]; c.curved(O, [(0., TOP - .06), (0., TOP + .06), (D + .2, RIDGE)], (.30, .31, .32), seams=.9)
    for x, y in ((-24., 2.5), (-10., -2.4), (3., 2.5), (15., -2.4), (27., 2.5)): b.box(x - .7, x + .7, y - .4, y + .4, TOP, RIDGE + .75, 'HeroStone', CREAM*.8); b.box(x - .8, x + .8, y - .5, y + .5, RIDGE + .75, RIDGE + .87, 'HeroStone', WHITE*.8)
    for x in (-17., -3., 9., 22.): b.box(x - .55, x + .55, -4.6, -2.6, TOP, TOP + 1.7, 'HeroMetal', (.30, .31, .32)); b.box(x - .4, x + .4, -4.63, -4.59, TOP + .75, TOP + 1.55, 'Glazing', (.04, .045, .05))


def lay(): t.dice = np.random.default_rng(79); t.STONE = CREAM; t.FRAME = WHITE; h.plain_panes(PANE); front(); others()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, TOP); mason.hull_prism([(-W, -D + 2.), (W, -D + 2.), (W, D - 2.), (-W, D - 2.)], TOP, RIDGE - .5)
    for z, v in BALC.items():
        for a, n in v: mason.hull_box(-W + M[a] - SPAN*.5 + .12, -W + M[a + n - 1] + SPAN*.5 - .12, -D - 1.05, -D + .2, z - .3, z + .95)
