"""Theatre of Young Spectators on Nizami street: an arcade of thick silver columns, bundles of silver tubes before black glass, a stepped silver crown with round drums, a round glass lift tower with a white truss at the left end and the glass stage house with its rounded edge behind.
x along the front as seen from the street, y to the back, z up from the pavement. Most sizes are kept from the middle of the colonnade (CX) and the line of its columns (YA)."""
import numpy as np
from math import cos, sin, pi, tau, hypot
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin
import fonttext

CX, YA = 4.0, -18.2
COL = [-21.19, -16.02, -10.62, -5.22, 5.22, 10.62, 16.02, 21.19]; H = 21.19                          # the eight columns
YL, YR, YW, YB = 4.7, 7.2, 4.4, 32.8                                                                # end of the left and right side bay, back wall of the arcade, back of the house
XL, XR = -26.8, 21.35                                                                               # ends of the house
BAND = [(4.235, 5.105, .57, 1.5), (3.985, 4.235, .42, 1.35), (3.735, 3.985, .27, 1.2)]              # from, to, before the columns, bow in the middle
CROWN = [(14.855, 16.285, .57, 2.4), (14.405, 14.855, .42, 2.25), (13.955, 14.405, .27, 2.1), (13.505, 13.955, .12, 1.95)]
TOP, GL0, GL1 = 16.285, 5.0, 13.6                                                                   # parapet; glass from, to
STAGE = (-17.5, 17.5, 8.3, 18.9, 26., 3.6)                                                          # x, x, front, back, top, round edge
SILVER, SOFT, PALE = lin('bcc0c4'), lin('c8c9c7'), lin('d6d7d7')
BLACK, SEAM, WHITE = np.array([.012, .013, .016]), np.array([.17, .18, .19]), np.array([.62, .63, .64])
STONE, PLASTER, RED, ORANGE = lin('cdb690'), lin('d6c8a8'), lin('7d3a30')*.9, lin('ef9a4e')
P = lambda x, y: (CX + x, YA + y)
S = lambda x0, y0, x1, y1: Side(P(x0, y0), P(x1, y1))


def bow(o, apex, half, n=14):
    """The round bay in the middle, from left to right."""
    d = apex - o; R = (half*half + d*d)/2/d; a = np.arcsin(half/R); return [(R*sin(q), -(o + d - R + R*cos(q))) for q in np.linspace(-a, a, n + 1)]
def ring(o, inner, apex=None, half=4.4, yl=YL, yr=YR):
    """The colonnade seen from above: the left side, the front, the right side; `o` before the columns, `inner` behind them."""
    mid = bow(o, apex, half) if apex else []; return [P(*q) for q in [(-H - o, yl), (-H - o, -o)] + mid + [(H + o, -o), (H + o, yr), (H - inner, yr), (H - inner, inner), (-H + inner, inner), (-H + inner, yl)]]
def drum(x, y, prof, n, tone=SILVER, mat='HeroMetal'): t.turn(P(x, y), prof, mat, tone, n)
def stack(levels):
    """Rings on top of each other, from below: (r, z0, z1) to one closed outline."""
    q = [(0., levels[0][1])]
    for r, z0, z1 in levels: q += [(r, z0), (r, z1)]
    return q + [(0., levels[-1][2])]


def silver():
    """The two silver belts with their drums, the columns below, the tubes between them."""
    for z0, z1, o, apex in BAND + CROWN: b.prism(ring(o, 1.2 + o/9, apex, 4.4 + (o - .57)), z0, z1, 'HeroMetal', SILVER, below=True)
    for i, x in enumerate(COL):
        if i in (0, 7):
            drum(x, 0., stack([(.84, 3.655, 3.965), (1.03, 3.965, 4.315), (1.25, 4.315, 5.295)]), 36); drum(x, 0., stack([(1.31, 13.325, 13.775), (1.47, 13.775, 14.225), (1.62, 14.225, 14.725), (1.77, 14.725, 16.455)]), 40); k = 1 if i else -1
            tubes = [(k*.42, -.42), (-k*.41, -.42), (k*.42, .41)]
        else:
            for y, L in ((-.40, [(.70, 3.675, 3.975), (.76, 3.975, 4.275), (.84, 4.275, 5.245)]), (-.98, [(.72, 13.375, 13.825), (.78, 13.825, 14.275), (.84, 14.275, 14.755), (.90, 14.755, 16.405)])):
                drum(x, y, stack(L), 26); [b.box(CX + x - r, CX + x + r, YA + y, YA + .3, z0 + .004, z1 - .004, 'HeroMetal', SILVER) for r, z0, z1 in L]
            tubes = [(-.45, -.52), (.45, -.52)]
        for u, v in tubes: drum(x + u, v, [(.25, 5.0), (.25, 13.6)], 14, SOFT)
        drum(x, 0., [(.61, .0), (.61, 3.8)], 28, PALE); drum(x, 0., [(0, -3.2), (.635, -3.2), (.635, .16), (0, .16)], 28, BLACK, 'HeroPaint')
        for z in (1.27, 2.53): drum(x, 0., [(.5, z - .035), (.622, z - .035), (.622, z + .035), (.5, z + .035)], 28, SEAM, 'HeroPaint')
    b.prism([P(-H + .9, .9), P(H - .9, .9), P(H - .9, YR), P(-H + .9, YL + 1.)], TOP - .5, TOP - .25, 'HeroRoof', (.30, .30, .30))


def dots(s, U, Z, o):
    """Four small steel buttons round every crossing of the glass."""
    U, Z = np.meshgrid(U, Z); U, Z = U.ravel(), Z.ravel()
    for i in (-1, 1):
        for j in (-1, 1): u, z = U + i*.10, Z + j*.10; s.box(u - .035, u + .035, o - .01, o + .025, z - .035, z + .035, 'HeroMetal', PALE, skip=(4,))
def glass(s, u0, u1, n, z0, z1, m, o=0., gap=.014, button=True, tone=None):
    """Panes edge to edge; the light joint is the wall behind them."""
    u, z = np.linspace(u0, u1, n + 1), np.linspace(z0, z1, m + 1)
    for i in range(n):
        for j in range(m): s.pane(u[i] + gap, u[i + 1] - gap, z[j] + gap, z[j + 1] - gap, o, int(t.dice.integers(0, 24)))
    if button: dots(s, u[1:-1], z[1:-1], o)


def front():
    """Black glass behind the tubes; round in the middle."""
    b.prism(ring(-.36, .8, 1.0, 4.4), GL0, GL1, 'HeroPaint', SEAM); q = .33
    f = S(-H + q, q, H - q, q); at = lambda x: x + H - q
    for i in range(7):
        if i != 3: a, c = max(COL[i], -H + q), min(COL[i + 1], H - q); glass(f, at(a), at(c), 4, GL0, GL1, 5)
    for a, c in ((COL[3], -4.4), (4.4, COL[4])): f.pane(at(a) + .01, at(c) - .01, GL0, GL1, 0., 3)
    m = bow(-.33, 1.03, 4.4, 14)
    for i in range(7): g = S(*m[2*i], *m[2*i + 2]); glass(g, 0, g.L, 1, GL0, GL1, 5, o=.09, button=False); dots(g, [.0], np.linspace(GL0, GL1, 6)[1:-1], .10)
    l, r = S(-H + q, YL, -H + q, q), S(H - q, q, H - q, YR); glass(l, 0, l.L, 3, GL0, GL1, 5); glass(r, 0, r.L, 5, GL0, GL1, 5)


def arcade():
    """What stands behind the thick columns: a black wall with a strip of coloured stones, glass doors, a mirror ceiling."""
    b.prism([P(-H - .57, -.95), P(H + .57, -.95), P(H + .57, YR), P(XR - .1, YR + .4), P(-H - .57, YR + .4)], -3.2, .045, 'HeroStep', (.10, .10, .105))
    b.prism([P(-H + .5, .5), P(H - .5, .5), P(H - .5, YR), P(-H + .5, YR)], 3.80, 3.95, 'HeroMetal', PALE*.8, below=True)
    w = S(-H - .3, YW, H - .1, YW); at = lambda x: x + H + .3; w.box(0, w.L, -.5, -.2, .0, 3.9, 'HeroPaint', BLACK)
    for i in range(7):
        a, c = at(COL[i]) + (-.3 if i == 0 else 0), at(COL[i + 1]) - (.1 if i == 6 else 0)
        if i in (0, 3, 6):
            a0, c0 = (a + 2.1 if i == 0 else a), (c - 1.9 if i == 6 else c); n = round((c0 - a0)/.42); U, Z = np.meshgrid(np.linspace(a0, c0, n + 1), np.linspace(.05, 2.62, 7)); O = np.where((np.add.outer(np.arange(7), np.arange(n + 1))) % 2, -.05, -.14); w.surface(U, Z, O, 'HeroPaint', BLACK*1.8)
            u = np.arange(a0 + .08, c0 - .1, .155); u, z = np.meshgrid(u, 1.0 + .155*np.arange(5)); u, z = u.ravel(), z.ravel(); k = np.array([lin(q) for q in ('b99242', '6f7c8c', '3d4c66', '8c8f86', '6b5a3a', 'a9a48c', '30343c')])[t.dice.integers(0, 7, len(u))]*t.dice.uniform(.6, 1.1, (len(u), 1)); w.box(u, u + .147, -.06, -.02, z, z + .147, 'HeroPaint', np.repeat(k, 1, 0), skip=(4,))
            doors = [(a, a0)] if i == 0 else [(c0, c)] if i == 6 else []
        else: a0 = c0 = a; doors = [(a, c)]
        for p, q in doors:
            n = max(1, round((q - p)/1.8)); x = np.linspace(p, q, n + 1)
            for j in range(n):
                w.pane(x[j] + .03, x[j + 1] - .03, .06, 2.62, -.1, int(t.dice.integers(0, 24))); w.box([x[j], x[j + 1] - .05], [x[j] + .05, x[j + 1]], -.14, -.02, .045, 2.62, 'HeroMetal', PALE, skip=(0, 1, 4)); m = (x[j] + x[j + 1])/2; w.box(m - .03, m + .03, -.14, -.025, .045, 2.3, 'HeroMetal', PALE, skip=(0, 1, 4)); (w.box([m - .15, m + .12], [m - .12, m + .15], -.06, .02, .6, 1.9, 'HeroMetal', PALE) if j == n//2 else None); w.box(x[j] + .05, x[j + 1] - .05, -.14, -.022, 2.28, 2.36, 'HeroMetal', PALE, skip=(3, 4, 5))
        n = round((c - a)/1.35); x = np.linspace(a, c, n + 1); [w.pane(x[j] + .02, x[j + 1] - .02, 2.70, 3.8, -.1, int(t.dice.integers(0, 24))) for j in range(n)]; w.box(x[1:-1] - .025, x[1:-1] + .025, -.14, -.035, 2.7, 3.81, 'HeroMetal', PALE, skip=(0, 1, 4))
    w.box(0, w.L, -.14, .0, 2.62, 2.72, 'HeroMetal', PALE); w.box(0, w.L, -.14, -.04, 3.22, 3.27, 'HeroMetal', PALE, skip=(4,))
    r = S(H - .1, YW, H - .1, YR); r.box(0, r.L, -.4, -.12, .0, 3.9, 'HeroPaint', BLACK*2); x = np.linspace(0, r.L, 3); [r.pane(x[j] + .05, x[j + 1] - .05, .06, 3.8, -.06, 5 + j) for j in range(2)]; r.box([0., x[1] - .04, r.L - .08], [.16, x[1] + .04, r.L], -.12, .05, .045, 3.82, 'HeroMetal', PALE); r.box(.16, r.L - .08, -.12, .03, 2.3, 2.37, 'HeroMetal', PALE, skip=(3, 4, 5))
    for i in range(7):
        x = (COL[i] + COL[i + 1])/2; [drum(x + k, y, [(0, 3.785), (.10, 3.785), (.10, 3.82)], 10, np.array([1., .95, .85]), 'Lamp') for k in (-1.4, 1.4) for y in (1.6, 3.2)]


def tower():
    """The round glass lift tower, the silver wall between it and the glass, the white truss before the old house."""
    x, y, r = -24.2, 4.2, 1.58; Z = np.linspace(.35, 16.7, 14)
    drum(x, y, [(0, -3.2), (r + .03, -3.2), (r + .03, .355), (0, .355)], 28, BLACK, 'HeroPaint'); drum(x, y, [(r, .34), (r, 16.72)], 28, np.array([.022, .035, .060]), 'Glazing'); b.box(CX + x - r, CX + x + r, YA + y, YA + 6.6, -3.2, 16.71, 'Glazing', np.array([.022, .035, .060]))
    for z in Z[1:-1]:
        drum(x, y, [(r - .1, z - .035), (r + .035, z - .035), (r + .035, z + .035), (r - .1, z + .035)], 28, WHITE, 'HeroPaint'); b.box(CX + x - r - .034, CX + x + r + .034, YA + y + .02, YA + 6.5, z - .033, z + .033, 'HeroPaint', WHITE)
    for a in (-155, -90, -25): q = np.radians(a); b.turned((*P(x + (r + .01)*cos(q), y + (r + .01)*sin(q)), 0.), q, -.05, .035, -.035, .035, .35, 16.7, 'HeroPaint', WHITE)
    for q in (x - r - .04, x + r - .02): b.box(CX + q, CX + q + .06, YA + y - .03, YA + y + .05, .35, 16.7, 'HeroPaint', WHITE)
    drum(x, y, [(0, 16.7), (r + .08, 16.7), (r + .08, 17.25), (r - .1, 17.33), (0, 17.33)], 28, WHITE, 'HeroPaint'); b.box(CX + x - r - .08, CX + x + r + .08, YA + y, YA + 6.7, 16.705, 17.245, 'HeroPaint', WHITE)
    s = S(-22.7, YL, -H + .4, YL); s.box(0, s.L, -.5, .0, -3.2, 8.205, 'HeroMetal', SILVER); s.box(0, .55, -.5, -.004, 8.205, 17.105, 'HeroMetal', SILVER); s.box(.55, s.L, -.5, -.2, 8.205, 13.7, 'HeroPaint', SEAM); glass(s, .56, s.L - .3, 1, 8.22, 13.68, 3, o=-.14, button=False); s.box(0, 1.12, -.01, .02, [1.235, 2.495], [1.305, 2.565], 'HeroPaint', SEAM, skip=(4,)); s.box(.25, .72, -.01, .04, 1.6, 2.15, 'HeroPaint', lin('4b3426'), skip=(4,))
    s.box(.55, s.L, -.5, -.01, 13.505, TOP - .01, 'HeroMetal', SILVER)
    x0, x1, y0, y1 = -26.74, -25.94, 4.45, 5.3; Q = np.linspace(.05, 14.35, 13); A, C = [], []
    for u in (x0, x1):
        for v in (y0, y1): A.append((*P(u, v), -1.2)); C.append((*P(u, v), 14.4))
    b.bars(np.array(A), np.array(C), .09, .09, 'HeroPaint', WHITE); A, C = [], []
    for i in range(12):
        k = i % 2; e = (x0, x1)[k], (x0, x1)[1 - k]; f = (y0, y1)[k], (y0, y1)[1 - k]
        A += [(*P(e[0], y0), Q[i]), (*P(x0, f[0]), Q[i])]; C += [(*P(e[1], y0), Q[i + 1]), (*P(x0, f[1]), Q[i + 1])]
        if i % 2 == 0 or i == 11: z = Q[i + 1]; A += [(*P(x0, y0), z), (*P(x1, y0), z), (*P(x0, y1), z)]; C += [(*P(x1, y0), z), (*P(x1, y1), z), (*P(x0, y0), z)]
    b.bars(np.array(A), np.array(C), .05, .05, 'HeroPaint', WHITE)


def stage():
    """The stage house: glass with a round front edge between two silver fins."""
    x0, x1, y0, y1, top, R = STAGE; n = 9; edge = [(y0, 15.9), (y0, top - R)] + [(y0 + R - R*cos(q), top - R + R*sin(q)) for q in np.linspace(0, pi/2, n + 1)[1:]] + [(y1, top)]; tone = np.array([.085, .130, .180])
    L = [(q[0] - y0, q[1]) for q in edge + [(y1, 15.9)]]; e = S(x1, y0, x1, y1); e.plate(L[::-1], -(x1 - x0), .0, 'Glazing', tone)
    X = np.linspace(x0, x1, 19)[1:-1]; q = np.array(edge); G = [(*P(x, y), z) for x in X for y, z in q[:-1]]; K = [(*P(x, y), z) for x in X for y, z in q[1:]]; b.bars(np.array(G), np.array(K), .05, .05, 'HeroMetal', SOFT)
    for y, z in [(y0, 18.), (y0, 20.2), q[1], q[4], q[7], q[10], (13.6, top), (15.4, top), (17.2, top)]: b.box(CX + x0 + .02, CX + x1 - .02, YA + y - .022, YA + y + .022, z - .022, z + .022, 'HeroMetal', SOFT)
    for k, s in ((0, S(x0, y1, x0, y0)), (1, S(x1, y0, x1, y1))):
        d = s.L; u = np.linspace(0, d, 7)[1:-1]; at = (lambda v: d - v) if k == 0 else (lambda v: v); deep = np.array([d - v if k == 0 else v for v in u]); hi = np.where(deep < R, top - R + np.sqrt(np.maximum(0, R*R - (R - deep)**2)), top)
        s.box(.03*k, d - .03*(1 - k), -.3, .05, 15.9, 21.305, 'HeroStone', PLASTER); s.box(-.004*k, d + .004*(1 - k), -.3, .22, 21.305, 21.655, 'HeroMetal', SILVER); s.box(u - .02, u + .02, -.02, .02, 21.6, hi - .03, 'HeroMetal', SOFT, skip=(4,)); s.box(*(((0, d - .9) if k == 0 else (.9, d)) + (-.02, .017)), [22.9, 24.4], [22.94, 24.44], 'HeroMetal', SOFT, skip=(4,)); U, Z = u[deep > 1.8], [22.92, 24.42]; dots(s, U, Z, .0)
        a = -.45 if k == 0 else d - .35; s.box(a, a + .8, -.35, .45, 15.9, 27.205, 'HeroMetal', SILVER)
    S(x1, y1, x0, y1).box(.36, x1 - x0 - .36, -.2, .12, 15.9, 26.105, 'HeroStone', PLASTER)


def body():
    """The old house behind: stone and plaster, a red metal roof."""
    O = [P(XL, 5.42), P(-H + .8, 5.42), P(-H + .8, YR), P(XR, YR), P(XR, YB), P(XL, YB)]; E = 15.6
    a = Side(O[0], O[1]); a.box(.45, a.L, -.45, .0, -3.2, E - .004, 'HeroStone', STONE); r, k, l = Side(O[3], O[4]), Side(O[4], O[5]), Side(O[5], O[0]); f = Side(O[2], O[3]); f.box(0, f.L - .01, -.45, .0, -3.2, E + .9, 'HeroStone', PLASTER)
    W = [(u, 1.0, z, z + 1.35, None) for u in (3.4, 8.2, 13., 17.8, 22.6) for z in (5.6, 9.4, 12.6)]; t.wall(r, .004, r.L - .004, -3.2, E + .9, W, tone=PLASTER)
    B = [(u, 1.2, z, z + 1.7, None) for u in np.linspace(3., k.L - 3., 9) for z in (1.6, 5.2, 8.8, 12.4)]; t.wall(k, .004, k.L - .004, -3.2, E, B, tone=PLASTER); t.wall(l, .004, l.L - .004, -3.2, E, tone=STONE)
    for s, q in ((r, W), (k, B)):
        for m, w, z, e, _ in q: s.pane(m - w/2 - .02, m + w/2 + .02, z - .02, e + .02, -.2, int(t.dice.integers(0, 24))); s.box(m - .03, m + .03, -.22, -.15, z, e, 'HeroPaint', WHITE*.8, skip=(0, 1, 4)); s.box(m - w/2 - .1, m + w/2 + .1, -.05, .1, z - .12, z - .004, 'HeroStone', STONE, skip=(4,))
    for u in (.36, 1.0): t.turn(r.at(u, .02), [(0, -3.2), (.27, -3.2), (.27, E + 1.1), (0, E + 1.1)], 'HeroStone', STONE*.8, 14)
    r.box(1.5, 1.62, .0, .12, .3, E, 'HeroPaint', PLASTER); r.box(.0, r.L, -.5, .16, E + .905, E + 1.165, 'HeroStone', PLASTER); k.box(.17, k.L - .004, -.5, .14, E + .005, E + .205, 'HeroStone', PLASTER)
    q = h.grown([P(XL + .05, 5.5), P(XR - .46, YR + .3), P(XR - .46, YB - .05), P(XL + .05, YB - .05)], 0.); t.steep(q, E + .02, E + 2.2, 6.5, tone=RED)


def signs():
    """The name: orange letters on the right side, a black board with white letters at the left end."""
    r = S(H + .57, 0., H + .57, YR); R = (*r.d, 0.)
    for z, m, q in ((4.72, 4.0, 'AZƏRBAYCAN DÖVLƏT'), (4.38, 4.25, 'MİLLİ GƏNC TAMAŞAÇILAR TEATRI')): fonttext.write(q, (*r.at(m, .0), z), R, .215, ORANGE, out=.04, most=4.6)
    s = S(-28.2, 3.0, -25.9, 3.0); K = np.array([.012, .011, .012]); s.box(.0, .5, -.25, .0, 1.05, 4.05, 'HeroPaint', K); s.box(.5, 1.75, -.30, .06, -1.2, 4.2, 'HeroPaint', K); s.box(1.75, 2.3, -.25, .0, 1.35, 4.05, 'HeroPaint', K)
    for u, o, q in ((.26, .0, 'AZƏRBAYCAN'), (.70, .06, 'DÖVLƏT'), (1.08, .06, 'GƏNC'), (1.47, .06, 'TAMAŞAÇILAR'), (2.02, .0, 'TEATRI')):
        for i, c in enumerate(q): fonttext.write(c, (*s.at(u, o), 3.72 - .262*i), (*s.d, 0.), .185, (.72, .72, .70), out=.02)


def lay():
    t.dice = np.random.default_rng(72); t.STONE = STONE; h.plain_panes(((.012, .015, .021), (.016, .020, .028), (.009, .011, .016)))
    silver(); front(); arcade(); tower(); stage(); body(); signs()
def hull():
    mason.hull.clear(); q = lambda *L: [P(*p) for p in L]
    for x in COL: mason.hull_prism(q(*[(x + .63*cos(a), .63*sin(a)) for a in np.arange(8)*tau/8]), -3.2, 4.)
    mason.hull_prism(q((-H - .57, -.57), (H + .57, -.57), (H + .57, YR), (-H - .57, YR)), 3.7, TOP); mason.hull_prism(q((-H - .3, YW + .02), (H - .1, YW + .02), (H - .1, YR), (-H - .3, YR)), -3.2, 3.75); mason.hull_prism(q((-26.75, 2.6), (-22.6, 2.6), (-H - .3, YL), (-H - .3, 6.), (-26.75, 6.)), -3.2, 16.5)
    mason.hull_prism(q((XL, 5.42), (XR, YR), (XR, YB), (XL, YB)), -3.2, 16.5); x0, x1, y0, y1, top, R = STAGE; mason.hull_prism(q((x0, y0), (x1, y0), (x1, y1), (x0, y1)), 15., top)
