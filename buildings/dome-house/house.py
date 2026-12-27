"""Fire station of Nizami district on Heydar Aliyev avenue: yellow stone, four big round arches on columns over brown timber gates, two square towers with pale green domes and round windows, a clock in a round gable, a wide green dome with a railing.
x to the right of the front (south-west), y to the back, z up from the yard. The parts come from kit/stately.py."""
import numpy as np
from math import pi, sin, cos, tau
import mason, bodies as b, stately as t
from faced import Side, lin

HX, HY, FOOT = 14.53, 11.55, -3.2                      # half the front, half the depth, way 366730305
EAVE, TW, HIGH = 10.35, 6.6, 15.4                      # foot of the cornice (its edge ends at 11.2), width of a tower, foot of a tower's cornice
t.STONE = np.array([.470, .335, .150]); t.FRAME = np.array([.56, .56, .54])
TRIM, GREEN, WOOD, IRON, GOLD = np.array([.52, .44, .29]), np.array([.165, .345, .235]), np.array([.150, .068, .028]), np.array([.03, .03, .032]), np.array([.62, .40, .10])
LINE = [(0, 0), (.08, .03), (.08, .16), (.22, .26), (.22, .40), (0, .46)]
EDGE = [(0, 0), (.08, 0), (.08, .16), (.20, .24), (.20, .34), (.52, .42), (.52, .60), (.62, .72), (.62, .80), (0, .85)]
ARCH, DY = 4.4, -3.2                                    # width of a gate, middle of the wide dome


def gate(p, m):
    """An arch over a timber gate: columns at its sides, an archivolt of two steps, a fan of glass over two leaves with panels."""
    h = (m, ARCH, .04, 6.0, ARCH/2); s = h[3] - h[4]; o = -.50; a, c = m - ARCH/2, m + ARCH/2; t.surround(p, h, .42, .12, tone=TRIM, foot=False, key=False); q, r = t.arch(m, ARCH, 6.0, ARCH/2, grow=.62), t.arch(m, ARCH, 6.0, ARCH/2, grow=.42); p.plate(q + r[::-1], 0., .20, 'HeroStone', TRIM*.97)
    p.plate([(m - .22, 5.94), (m + .22, 5.94), (m + .32, 6.84), (m - .32, 6.84)], 0., .34, 'HeroStone', TRIM)
    for u in (a - .31, c + .31): t.column(p, u, .34, .0, s - .02, .24, TRIM, 16); p.box(u - .36, u + .36, 0., .70, FOOT, .0, 'HeroStone', TRIM*.8); p.box(u - .325, u + .325, 0., .135, .02, s - .02, 'HeroStone', TRIM*.98); p.box(u - .37, u + .37, 0., .66, s - .02, s + .26, 'HeroStone', TRIM)
    p.box(a, c, o - .14, o, .02, s + .1, 'HeroWood', WOOD*.7)
    for g in range(4):
        x = a + .03 + g*(ARCH - .06)/4; X = x + (ARCH - .06)/4 - .02; p.box([x, X - .12, x + .12, x + .12, x + .12], [x + .12, X, X - .12, X - .12, X - .12], o, o + .07, [.05, .05, .05, 1.35, s - .2], [s - .02, s - .02, .32, 1.5, s - .02], 'HeroWood', WOOD); p.box(x + .2, X - .2, o, o + .04, [.42, 1.6], [1.25, s - .3], 'HeroWood', WOOD*1.15)
        p.box(X - .30, X - .24, o + .07, o + .12, 1.42, 1.9, 'HeroPaint', IRON) if g % 2 == 0 else None
    p.box(a, c, o - .1, o + .10, s - .02, s + .14, 'HeroWood', WOOD*1.1); G = np.linspace(0, pi, 19); R = ARCH/2; p.plate([(m + R*cos(v), s + .12 + (R - .1)*sin(v)) for v in G], o - .12, o - .04, 'HeroGlass', np.array([.03, .036, .04]))
    for v in np.linspace(0, pi, 7)[1:-1]: p.bars([(m + .5*cos(v), s + .14 + .5*sin(v)), (m + (R - .05)*cos(v), s + .12 + (R - .12)*sin(v))], .08, .08, o, 'HeroWood', WOOD*1.1)
    for r0, r1 in ((.42, .54), (R - .14, R - .001)): p.plate([(m + r1*cos(v), s + .12 + r1*sin(v)*.955) for v in G] + [(m + r0*cos(v), s + .12 + r0*sin(v)*.955) for v in G[::-1]], o - .05, o + .06, 'HeroWood', WOOD*1.1)
    return h


def pair(p, m, kind=2):
    """Windows of the upper floor: round topped ones in twos or threes with little columns between them."""
    n = kind; w = 1.05; H = [(m + (i - (n - 1)/2)*1.45, w, 7.55, 9.75, w/2) for i in range(n)]
    for h in H: t.window(p, h, split=(2, 2)); t.surround(p, h, .16, .07, tone=TRIM, key=True)
    p.box(m - n*.725 - .15, m + n*.725 + .15, -.2, .16, 7.38, 7.54, 'HeroStone', TRIM); return H


def finish(p, L, z=EAVE, turn=(None, None)):
    """Ledges of a piece of wall. turn: 'x' runs on round a corner of the house, a number is how far it comes up to it."""
    for y, prof, d in ((6.72, LINE, 1.), (EAVE, EDGE, 1.)):
        w = max(q for q, _ in prof)*d + .008; far = lambda k: 0. if k is None else w if k == 'x' else k; t.moulding(p, -far(turn[0]), L + far(turn[1]), y + (.004 if any(isinstance(k, float) for k in turn) else 0.), prof, d, 1., tone=TRIM)


def grooves(p, L, holes, z1=6.70):
    t.courses(p, 0.004, L - .004, .85, z1, .46, .05, .035, [(m, w + 1.95 if w > 3 else w + .4, f, g + (.64 if w > 3 else .2), r) for m, w, f, g, r in holes])


def tower(k):
    """A square tower at one end of the front, with a gate below, round windows above and a pale green dome."""
    x0 = -HX if k == 0 else HX - TW; x1 = x0 + TW; O = .45; y0, y1 = -HY - O, -HY - O + TW; S = [Side((x0, y0), (x1, y0)), Side((x1, y0), (x1, y1)), Side((x1, y1), (x0, y1)), Side((x0, y1), (x0, y0))]; f = S[0]; m = TW/2
    h = gate(f, m); W = pair(f, m, 2); t.wall(f, 0, TW, FOOT, 6.9, [h], o0=-.7); t.wall(f, 0, TW, 6.9, EAVE + .8, W, o0=-.7); grooves(f, TW, [h]); f.box([.0, h[0] + ARCH/2 + .68], [h[0] - ARCH/2 - .68, TW], 0., .12, FOOT, .84, 'HeroStone', TRIM*.8); finish(f, TW, turn=('x', 'x'))
    for a, c in ((.0, .75), (TW - .75, TW)): t.courses(f, a + .003, c - .003, 7.22, EAVE - .05, .46, .06, .035)
    # the outer and the inner side below the roof
    for i in (1, 3):
        s = S[i]; outer = (i == 3) == (k == 0); L = s.L; a, c = (.7, L) if i == 1 else (0., L - .7); w = [((a + c)/2 + (.6 if i == 1 else -.6), 1.1, 2.0, 4.4, .55), ((a + c)/2 + (.6 if i == 1 else -.6), 1.05, 7.55, 9.75, .525)] if outer else []; t.wall(s, a, c, FOOT, EAVE + .8, w, o0=-.45)
        for h in w: t.window(s, h, split=(2, 2)); t.surround(s, h, .16, .07, tone=TRIM); t.sill(s, h, .16, tone=TRIM)
        if outer: q = s.part(a, c); H = [(m - a, *r) for m, *r in w]; grooves(q, c - a, H[:1]); q.box(0 if i == 3 else -.7, c - a + (.7 if i == 3 else 0), 0., .12, FOOT, .843, 'HeroStone', TRIM*.8); finish(q, c - a, turn=(.7, None) if i == 1 else (None, .7))
        else: q = s.part(0 if i == 3 else .0, L); finish(s.part(*((.0, O) if i == 1 else (L - O, L))), O, turn=(0., None))
    # above the roof: round windows on all four sides
    for i, s in enumerate(S):
        a, c = (0., TW) if i % 2 == 0 else (.45, TW - .45); r = .62; z = 13.1; q = 1.0; t.wall(s, a, c, EAVE + .8, HIGH, [(m, 2*q, z - q, z + q, None)], o0=-.45); n = 32; A = np.arange(n + 1)*tau/n; C = lambda u: np.array([cos(u), sin(u)])
        for j in range(4):          # the square opening closes to a round one
            v = np.linspace(j*pi/2, (j + 1)*pi/2, 9); K = [(m + r*cos(x), z + r*sin(x)) for x in v]; e = [(m + q*x, z + q*y) for x, y in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0))][2*j:2*j + 3]; s.plate(K + e[::-1], -.45, 0., 'HeroStone', t.STONE)
        for x, X in zip(A, A[1:]): s.plate([(m + d*cos(u), z + d*sin(u)) for d, u in ((r, x), (r + .22, x), (r + .22, X), (r, X))], 0., .10, 'HeroStone', TRIM)
        s.disc(m, z, r + .05, -.30, -.24, 'HeroGlass', np.array([.03, .036, .04]), 28); s.box(m - .03, m + .03, -.25, -.19, z - r, z + r, 'HeroPaint', t.FRAME); s.box(m - r, m + r, -.25, -.193, z - .03, z + .03, 'HeroPaint', t.FRAME)
        for u, U in ((0., .7), (TW - .7, TW)): g = .003*(i % 2); s.box(u + (.0 if i % 2 == 0 else .002), U - (.0 if i % 2 == 0 else .002), 0., .09 - g, EAVE + .84, HIGH, 'HeroStone', TRIM*.99)
    P = [S[0].at(0, 0), S[0].at(TW, 0), S[2].at(0, 0), S[2].at(TW, 0)]; M = (P[2] + P[3])/2; ring = [M, P[3], P[0], P[1], P[2], M]; t.ledge(ring, HIGH, EDGE, .9, 1., tone=TRIM); b.box(x0 + .3, x1 - .3, y0 + .3, y1 - .3, HIGH - .2, HIGH + .82, 'HeroStone', TRIM*.9); cx, cy = (x0 + x1)/2, (y0 + y1)/2; dome((cx, cy), HIGH + .82, 2.62, 3.5, 12, np.array([.27, .43, .33]))
    for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))): ux, uy = np.sign(cx - x), np.sign(cy - y); t.turn((x + ux*.15, y + uy*.15), [(.24, HIGH + .84), (.24, HIGH + 1.05), (.12, HIGH + 1.12), (.22, HIGH + 1.32), (.18, HIGH + 1.5), (0., HIGH + 1.85)], 'HeroStone', TRIM, 10)


def dome(at, z, r, h, ribs, tone, rail=False):
    """A dome with ribs of sheet metal, a small lantern ball and a point."""
    A = np.linspace(0, pi/2, 13); prof = [(r*1.06, z), (r*1.06, z + .22), (r, z + .24)] + [(r*cos(a)**.92, z + .24 + h*sin(a)) for a in A[1:-1]] + [(.22, z + .24 + h*.995), (.22, z + h + .5), (.34, z + h + .62), (.34, z + h + .78), (.12, z + h + .9), (.05, z + h + 1.3), (.17, z + h + 1.5), (.05, z + h + 1.7), (0., z + h + 2.6)]; t.turn(at, prof, 'HeroRoof', tone, 48)
    for v in np.arange(ribs)*tau/ribs: P = np.array([[at[0] + (r*cos(a)**.92 + .01)*cos(v), at[1] + (r*cos(a)**.92 + .01)*sin(v), z + .24 + (h + .01)*sin(a)] for a in A[1:-1]]); b.bars(P[:-1], P[1:], .09, .09, 'HeroRoof', tone*.82)


def middle():
    """Between the towers: two gates, windows in threes, the clock in its round gable; behind it the wide dome on a low drum."""
    s = Side((-HX + TW, -HY), (HX - TW, -HY)); L = s.L; c = L/2; M = (c - 3.75, c + 3.75); H = [gate(s, m) for m in M]; W = [w for m in M for w in pair(s, m, 3)]; t.wall(s, 0, L, FOOT, 6.9, H, o0=-.7); t.wall(s, 0, L, 6.9, EAVE + .8, W, o0=-.7); grooves(s, L, H); e = [0.] + [x for m in M for x in (m - ARCH/2 - .68, m + ARCH/2 + .68)] + [L]; s.box(np.array(e[::2]) + .003, np.array(e[1::2]) - .003, 0., .12, FOOT, .846, 'HeroStone', TRIM*.8); finish(s, L)
    # round gable
    z, R = EAVE + 1.05, 3.1; G = np.linspace(0, pi, 25); s.plate([(c + R*cos(v), z + R*sin(v)) for v in G], -.75, .10, 'HeroStone', t.STONE); s.box(c - R - .5, c + R + .5, -.8, .18, EAVE + .82, z + .02, 'HeroStone', TRIM)
    for r0, r1, o in ((R - .02, R + .30, .34), (R - .30, R - .02, .22)): [s.plate([(c + r*cos(v), z + r*sin(v)) for r, v in ((r0, a), (r1, a), (r1, d), (r0, d))], -.8 if r1 > R else .09, o, 'HeroStone', TRIM) for a, d in zip(G, G[1:])]
    y = z + 1.42; A = np.arange(33)*tau/32; s.disc(c, y, 1.12, .09, .16, 'HeroPaint', np.array([.62, .61, .56]), 32); [s.plate([(c + r*cos(v), y + r*sin(v)) for r, v in ((1.12, a), (1.30, a), (1.30, d), (1.12, d))], .09, .24, 'HeroPaint', GOLD*.7) for a, d in zip(A, A[1:])]
    for i in range(12): v = i*tau/12; d = np.array([sin(v), cos(v)]); s.bars([(c + d[0]*.84, y + d[1]*.84), (c + d[0]*1.04, y + d[1]*1.04)], .09 if i % 3 == 0 else .05, .02, .17, 'HeroPaint', IRON)
    for v, l, w in ((tau*10.15/12, .58, .09), (tau*.15, .88, .06)): d = np.array([sin(v), cos(v)]); s.bars([(c - d[0]*.15, y - d[1]*.15), (c + d[0]*l, y + d[1]*l)], w, .022, .185 + (.02 if w < .08 else 0.), 'HeroPaint', IRON)
    s.disc(c, y, .08, .16, .225, 'HeroPaint', IRON, 12); t.turn(s.at(c, -.2), [(.26, z + R + .2), (.26, z + R + .5), (.14, z + R + .58), (.30, z + R + .9), (.22, z + R + 1.15), (0., z + R + 1.6)], 'HeroStone', TRIM, 12)
    for a, d in ((.0, c - R - .55), (c + R + .55, L)): t.balusters(s, a + .02, d - .02, EAVE + .86, EAVE + 1.75, -.5, -.24, TRIM)
    # drum, railing, wide dome: high enough to show over the gable from the avenue
    at, D = (0., DY), EAVE + 2.2; t.turn(at, [(7.0, EAVE + .5), (7.0, D + 1.5), (7.25, D + 1.6), (7.25, D + 1.82), (0., D + 1.82)], 'HeroStone', t.STONE, 48); t.turn(at, [(5.9, D + 1.8), (5.9, D + 3.0), (6.15, D + 3.1), (6.15, D + 3.32), (0., D + 3.32)], 'HeroStone', TRIM, 48); dome(at, D + 3.3, 5.75, 4.3, 24, GREEN)
    n = 64; v = np.arange(n)*tau/n; r = 6.98; q = np.stack([at[0] + r*np.cos(v), at[1] + r*np.sin(v)], 1); b.box(q[:, 0] - .02, q[:, 0] + .02, q[:, 1] - .02, q[:, 1] + .02, D + 1.8, D + 2.78, 'HeroPaint', IRON); g = np.roll(q, -1, 0)
    for z0, w in ((D + 2.78, .07), (D + 2.0, .04)): b.bars(np.column_stack([q, np.full(n, z0)]), np.column_stack([g, np.full(n, z0)]), w, w, 'HeroPaint', IRON)


def rest():
    """Sides and rear: two floors of windows, plain; a flat roof behind a low wall."""
    y0 = -HY - .45 + TW
    for i, (a, c, n) in enumerate((((HX, y0), (HX, HY), 5), ((HX, HY), (-HX, HY), 8), ((-HX, HY), (-HX, y0), 5))):
        s = Side(a, c); L = s.L; u, v = (0., L - .45) if i == 0 else (0., L) if i == 1 else (.45, L); e = np.linspace(.6, L - .6, n + 1); M = (e[:-1] + e[1:])/2; H = [h for m in M for h in ((m, 1.25, 1.9, 4.4, .625), (m, 1.05, 7.55, 9.75, .525))]
        if i == 1: H = [h for h in H if not (h[2] < 3 and abs(h[0] - M[3]) < .1)] + [(M[3], 1.5, .05, 3.4, None)]; m = M[3]; s.box(m - .75, m + .75, -.4, -.25, .05, 3.4, 'HeroWood', WOOD); s.box([m - .66, m + .06], [m - .06, m + .66], -.26, -.2, .3, 3.1, 'HeroWood', WOOD*1.2); t.surround(s, (m, 1.5, .05, 3.4, None), .2, .08, tone=TRIM)
        t.wall(s, u, v, FOOT, EAVE + .8, H, o0=-.45)
        for h in H:
            if h[4]: t.window(s, h, split=(2, 2)); t.surround(s, h, .16, .07, tone=TRIM); t.sill(s, h, .16, tone=TRIM)
        p = s.part(u, v); K = [(m - u, *r) for m, *r in H if r[1] < 3.]; grooves(p, v - u, K); p.box(-.08 if i == 1 else 0. if i == 0 else -.45, v - u + (.08 if i == 1 else .45 if i == 0 else 0.), 0., .08, FOOT, .84 + .003*(i == 1), 'HeroStone', TRIM*.8); finish(p, v - u, turn=('x', 'x') if i == 1 else (None, .45) if i == 0 else (.45, None))
        s.box(u, v, -.40, -.05, EAVE + .8, EAVE + 1.3 + .003*i, 'HeroStone', TRIM)
    b.box(-HX + .4, HX - .4, -HY + .65, HY - .4, EAVE + .2, EAVE + .62, 'HeroPaint', lin('8d8a84')*.8); b.box(-HX + .44, HX - .44, -HY + .69, HY - .44, FOOT, EAVE + .2, 'HeroPaint', IRON); b.box([-12., 8.6], [-9.4, 11.4], [6., 5.4], [8., 7.6], EAVE + .6, [EAVE + 1.9, EAVE + 1.7], 'HeroPaint', lin('a8a8a4'))


def lay(): t.dice = np.random.default_rng(101); middle(); tower(0); tower(1); rest()


def hull():
    mason.hull.clear(); mason.hull_box(-HX, HX, -HY, HY, FOOT, EAVE + 1.2); y = -HY - .45; c = lambda r, n=16: [(r*cos(a), DY + r*sin(a)) for a in np.arange(n)*tau/n]
    for x in (-HX, HX - TW): mason.hull_box(x, x + TW, y - .6, y + TW, FOOT, HIGH + .8); mason.hull_box(x + 1.3, x + TW - 1.3, y + 1.3, y + TW - 1.3, HIGH + .8, HIGH + 4.6)
    mason.hull_box(-3.4, 3.4, -HY - .3, -HY + .75, EAVE + .8, EAVE + 4.2); mason.hull_prism(c(7.1), EAVE + 1., EAVE + 4.8); mason.hull_prism(c(5.), EAVE + 4.8, EAVE + 8.4)
