"""Ministry of Finance on Samad Vurgun street: pale stone, grooved ground floor, five floors and a steep blue grey roof round a court; in the middle of the front columns in two rows, a gable and a door 6 m high.
x to the right of the front (north), y to the back (west), z up from the pavement. The parts come from kit/stately.py."""
import numpy as np
from math import pi, sin, cos
import mason, bodies as b, stately as t, fonttext
from faced import Side, lin

FOOT, BASE = -3.4, 1.2; t.STONE = np.array([.53, .475, .365])
X0, X1, Y0 = -30.5, 32.25, -58.3
OUT = [(X0, Y0), (X1, Y0), (X1, 10.97), (4.9, 10.97), (4.9, 32.6), (-17.4, 32.6), (-17.4, 9.2), (X0, 9.2)]          # way 5686332
COURT = (-13., 15., -40., -10.)
S1, S2, EAVE, TOP = 5.0, 13.4, 22.6, 27.5                      # ledge over the ground floor, ledge in the middle, foot of the cornice, top of the steep roof
W = 1.25
LEDGE = [(0, 0), (.10, 0), (.10, .12), (.24, .20), (.24, .36), (.30, .40), (0, .46)]
ROOF, WOOD, STEP = lin('8296a0')*.62, np.array([.40, .235, .095]), np.array([.30, .27, .22])


def bay(p, m, kind):
    """The openings of one bay over each other; kind: 'pavilion', 'tall' (windows down to the ledge), 'plain', 'back'."""
    H = [(m, W + .1, 2.0, 4.05, .38), (m, W, 6.1, 8.35, None), (m, W, 10.15, 12.35, None), (m, W, 13.95 if kind == 'tall' else 14.55, 16.85, None), (m, W, 19.1, 21.2, None)]
    if kind == 'back': H = [(m, 1.5, z, z + 2.1, None) for z in (1.6, 6.1, 10.1, 14.5, 18.9)]
    return H


def dress(p, m, H, kind):
    for i, h in enumerate(H):
        t.window(p, h, split=(2, 3) if kind != 'back' else (2, 2)); t.surround(p, h, .17, .05, key=kind != 'back' and i in (0, 2), foot=True)
        if kind == 'back': t.sill(p, h, .1); continue
        if i in (2, 4) or i == 0: t.sill(p, h, .2)
        if i == 4: t.hood(p, h, .26, .28, .26)
        if i == 3: t.hood(p, h, .28, .32, .30, gable=.62 if kind != 'plain' else 0.)
        if i == 1 or i == 3 and kind != 'tall': z = S1 if i == 1 else S2; t.balusters(p, m - W/2 - .35, m + W/2 + .35, z + .46, h[2] + .02, .02, .20); 


def dormer(p, m):
    w, f, top, r = 1.1, 24.0, 26.15, .55; h = (m, w, f, top, r); q, k = t.arch(m, w, top, r, grow=.36), t.arch(m, w, top, r); p.plate([(m - w/2 - .36, f - .35)] + q + [(m + w/2 + .36, f - .35), (m + w/2, f - .35)] + k[::-1] + [(m - w/2, f - .35)], -1.55, -.32, 'HeroStone', t.STONE); q2 = t.arch(m, w, top, r, grow=.50); q1 = t.arch(m, w, top, r, grow=.22)
    p.plate(q2 + q1[::-1], -.33, -.20, 'HeroStone', t.STONE*1.02); p.box(m - w/2 - .02, m + w/2 + .02, -1.2, -.30, f - .36, f, 'HeroStone', t.STONE); t.window(p, h, o=-.55, split=(2, 2))


def section(s, u0, u1, n, kind, o=0., end=(.75, .75), roof=True, posts=True, turn=(None, None)):
    """A piece of wall with n bays, corners of grooved stone (end: their widths)."""
    p = s.part(u0, u1, o); L = u1 - u0; e = np.linspace(end[0], L - end[1], n + 1); M = (e[:-1] + e[1:])/2; HH = [bay(p, m, kind) for m in M]; back = kind == 'back'; far = lambda k, w: 0. if k is None else w if k == 'x' else .46; led = lambda z, prof=t.CORNICE, deep=1., high=1., dz=.004*(('y' in turn) + 2*(o < 0)): t.moulding(p, -far(turn[0], max(q for q, _ in prof)*deep + .003), L + far(turn[1], max(q for q, _ in prof)*deep + .003), z + dz, prof, deep, high)          # ledges run on round the corners of the house: 'x' goes past, 'y' comes up to it
    t.wall(p, 0, L, FOOT, EAVE + .02, [h for H in HH for h in H]); [dress(p, m, H, kind) for m, H in zip(M, HH)]
    if back: led(S1 - .1, [(0, 0), (.10, .05), (.10, .22), (0, .26)]); led(EAVE, high=.8, deep=.6)
    else:
        t.courses(p, 0, L, .92, S1, .46, .07, .05, [(m, w + .34, f, top + .17, r + .1) for H in HH for m, w, f, top, r in H[:1]]); p.box(.003, L - .003, -.03, .14, FOOT, .88, 'HeroStone', t.STONE*.92)
        led(S1, LEDGE); led(S2, LEDGE, deep=1.3); led(18.25, [(0, 0), (.05, .02), (.05, .12), (0, .14)]); led(EAVE)
        for a, c, d in ((0, end[0], 0), (L - end[1], L, 1)):
            if c - a > .4: g = .004; [t.courses(p, a + (g if d == 0 else .04), c - (.04 if d == 0 else g), z0, z1, .46, .06, .035) for z0, z1 in ((S1 + .5, S2 - .04), (S2 + .5, EAVE - .04))]
        if posts and kind == 'pavilion':
            for x in e[1:-1]: p.box(x - .42, x + .42, -.02, .07, S1 + .44, S2 + .02, 'HeroStone', t.STONE*1.01); p.box(x - .50, x + .50, -.02, .12, S2 - .5, S2 - .3, 'HeroStone', t.STONE)
        for z0, z1 in ((9.0, 9.12),): p.box(end[0] + .02, L - end[1] - .02, -.02, .035, z0, z1, 'HeroStone', t.STONE)
    if roof: [dormer(p.part(0, L, -o), m) for m in M]


def middle(s, u0, u1):
    """The middle of the front: on three strong piers stand columns, on them a second row and a gable that opens over a round window."""
    p = s.part(u0, u1, .5); L = u1 - u0; c = L/2; T = t.STONE; q = lambda x: (c - x, c + x); wide = 1.4
    door = (c, 2.9, BASE, 7.55, 1.45); tall = [(x, wide, 2.1, 7.4, wide/2) for x in q(5.55)]; f2 = [(x, W, 10.15, 12.35, None) for x in q(5.55)] + [(c, 1.5, 10.0, 12.3, None)]; f3 = [(x, W, 14.6, 16.8, None) for x in q(5.55)]; big = (c, 2.3, 14.5, 20.5, 1.15)
    t.wall(p, 0, L, FOOT, EAVE + .88, [door, big, f2[2]] + tall + f2[:2] + f3, o0=-1.0)
    for h in tall: t.window(p, h, split=(2, 6)); t.surround(p, h, .16, .05, key=False)
    for h in f2: t.window(p, h); t.surround(p, h, .16, .05); t.sill(p, h, .2)
    for h in f3: t.window(p, h); t.surround(p, h, .16, .05, key=False); t.hood(p, h, .1, .22, .2)
    t.window(p, big, split=(3, 5)); t.surround(p, big, .2, .07)
    # the door: frame, two leaves with panels, a fan of panels over them
    a = door[0] - 1.45; o = -.42; p.box(a - .02, a + 2.92, o - .12, o, BASE, 7.6, 'HeroWood', WOOD*.8); t.surround(p, door, .38, .10, foot=False); p.box([a - .42, a + 2.88], [a + .02, a + 3.32], -.02, .16, BASE, BASE + .5, 'HeroStone', T)
    p.box(a, a + 2.9, o, o + .10, 5.98, 6.14, 'HeroWood', WOOD); p.box(a, a + 2.9, o, o + .06, 4.55, 4.68, 'HeroWood', WOOD)
    for k in (0, 1):
        x = a + .12 + k*1.40; X = x + 1.26; p.box([x, X - .13, x + .13, x + .13, x + .13], [x + .13, X, X - .13, X - .13, X - .13], o, o + .06, [BASE + .05, BASE + .05, BASE + .05, 4.42, 2.35], [4.55, 4.55, BASE + .30, 4.55, 2.5], 'HeroWood', WOOD); p.box(x + .24, X - .24, o, o + .035, [BASE + .42, 2.62], [2.24, 4.3], 'HeroWood', WOOD*1.04)
        p.box([x, X - .13, x + .13, x + .13], [x + .13, X, X - .13, X - .13], o, o + .06, [4.68, 4.68, 4.68, 5.85], [5.98, 5.98, 4.8, 5.98], 'HeroWood', WOOD); p.box(x + .24, X - .24, o, o + .035, 4.92, 5.74, 'HeroWood', WOOD*1.04)
    for g in np.linspace(.22, pi - .22, 4): d = np.array([cos(g), sin(g)]); p.bars([(c + d[0]*.12, 6.14 + d[1]*.1), (c + d[0]*1.40, 6.14 + d[1]*1.36)], .10, .10, o + .03, 'HeroWood', WOOD)
    # piers and columns
    P1 = [(c - 8.75, c - 6.75, (c - 8.1,)), (c - 4.45, c - 2.1, (c - 3.95, c - 2.75)), (c + 2.1, c + 4.45, (c + 2.75, c + 3.95)), (c + 6.75, c + 8.75, (c + 8.1,))]
    for i, (u0, u1, cols) in enumerate(P1):
        g = .004*i; m = (u0 + u1)/2; w = (u1 - u0)/2; p.box(u0, u1, -.02, 1.45, FOOT, S1 + .02, 'HeroStone', T); t.courses(p, u0 - .05, u1 + .05, BASE + .5, S1 - .75, .46, 1.51, .035); p.box(u0 - .10, u1 + .10, -.01, 1.55, FOOT, BASE + .46, 'HeroStone', T*.95)
        P = [p.at(u0, -.02), p.at(u0, 1.45), p.at(u1, 1.45), p.at(u1, -.02)]; t.ledge(P, S1, LEDGE, deep=1.2); p.box(u0 + .05, u1 - .05, -.02, 1.38, S1 + .40, 6.5, 'HeroStone', T); t.ledge([p.at(u0 + .05, -.02), p.at(u0 + .05, 1.38), p.at(u1 - .05, 1.38), p.at(u1 - .05, -.02)], 6.5, [(0, 0), (.12, .04), (.12, .18), (0, .22)])
        for x in cols: t.column(p, x, .82, 6.7, S2 - .62, .42); t.column(p, x, .80, 14.62, 17.75, .34, fancy=True); p.box(x - .42, x + .42, -.02, .10, 6.7, S2 - .6, 'HeroStone', T); p.box(x - .36, x + .36, -.02, .09, 14.6, 17.75, 'HeroStone', T)
        p.box(u0 + .08, u1 - .08, -.02, 1.32, S2 - .62, S2 + .02, 'HeroStone', T); t.ledge([p.at(u0 + .08, -.02), p.at(u0 + .08, 1.32), p.at(u1 - .08, 1.32), p.at(u1 - .08, -.02)], S2, LEDGE, deep=1.2); p.box(u0 + .15, u1 - .15, -.02, 1.22, S2 + .40, 14.45, 'HeroStone', T); p.box(u0 + .08, u1 - .08, -.02, 1.29, 14.44, 14.62, 'HeroStone', T)
        t.surround(p, (m, 2*w - .7, S1 + .75, 6.2, None), .06, 1.42, key=False)
    for a, d in ((c - 8.6, c - 2.2), (c + 2.2, c + 8.6)):
        p.box(a, d, -.02, 1.22, 17.75, 18.2, 'HeroStone', T); t.ledge([p.at(a, -.02), p.at(a, 1.22), p.at(d, 1.22), p.at(d, -.02)], 18.2, [(0, 0), (.08, 0), (.08, .1), (.34, .2), (.34, .34), (.42, .44), (0, .48)])
    for i, x in enumerate(q(5.55)): t.balusters(p, x - 1.05, x + 1.05, S2 + .44, 14.5, .30, .50); p.box(x - 1.14, x + 1.14, -.02, .62, S2 - .2, S2 + .43, 'HeroStone', T)
    t.moulding(p, c - 2.12, c + 2.12, S2, LEDGE); H, Z = 9.0, 18.66; k = 3.75/H; face = [(c - 8.55, Z), (c - 1.75, Z), *t.arch(c, 2.3, big[3], 1.15, grow=.6), (c + 1.75, Z), (c + 8.55, Z), (c, Z + k*8.55)]; p.plate(face, -.02, .75, 'HeroStone', T)
    for g in (-1, 1): p.plate([(c + g*H, Z), (c + g*(H - 1.0), Z), (c, Z + k*(H - 1.)), (c, Z + k*H)], -.02 + .003*g, 1.55 + .004*g, 'HeroStone', T*.98); p.plate([(c + g*(H - 1.05), Z + .01), (c + g*(H - 1.55), Z + .01), (c, Z + k*(H - 1.55)), (c, Z + k*(H - 1.05))], -.02 + .003*g, 1.05 + .004*g, 'HeroStone', T)
    # over the gable: blank panels, the great cornice, an upper floor with a round window between two square ones, a roof like a square dome
    for x in q(6.6): t.surround(p, (x, 2.6, 21.2, 22.2, None), .08, .04, key=False)
    t.ledge([p.at(0, -1.), p.at(0, 0), p.at(L, 0), p.at(L, -1.)], EAVE, deep=1.1); y1 = Y0 + 14.; ux0, ux1 = p.at(.4, 0)[0], p.at(L - .4, 0)[0]; U = Side((ux0, Y0 - .1), (ux1, Y0 - .1)); l = U.L; m = l/2; top = 26.9; small = [(m - 5.4, 1.2, 24.6, 26.0, None), (m + 5.4, 1.2, 24.6, 26.0, None), (m, 1.6, 24.5, 26.1, .8)]
    t.wall(U, 0, l, 23.3, top + .02, small)
    for h in small: t.window(U, h, split=(2, 2)); t.surround(U, h, .15, .06, key=False); t.sill(U, h, .16)
    for h in small[:2]: t.hood(U, h, .18, .2, .2)
    for x in (2.6, l - 2.6, .5, l - .5): U.box(x - .4, x + .4, -.02, .08, 23.4, top, 'HeroStone', T)
    for w in (Side((ux1, Y0 - .1), (ux1, y1)), Side((ux1, y1), (ux0, y1)), Side((ux0, y1), (ux0, Y0 - .1))): w.box(0 if w.d[0] else .45, w.L if w.d[0] else w.L - .45, -.45, 0, 23.3, top + .02, 'HeroStone', T)
    R = [(ux0, Y0 - .1), (ux1, Y0 - .1), (ux1, y1), (ux0, y1)]; mid = ((ux0 + ux1)/2, y1); t.ledge([mid, R[3], R[0], R[1], R[2], mid], top, deep=.8, high=.7); z = top + .6; ring = R; steps = [(.55, 1.5), (.9, 1.4), (1.35, 1.1), (1.9, .75)]
    for i, (inn, up) in enumerate(steps): ring = t.steep(ring, z, z + up, inn, tone=ROOF*(1 + .03*i), flat=i == 3); z += up
    # the round window with its stone ring on the roof
    v = 28.55; U.plate([(m + 1.0*cos(a), v + 1.0*sin(a)) for a in np.arange(28)*2*pi/28], -1.7, -.20, 'HeroStone', T); U.disc(m, v, .60, -.21, -.19, 'HeroGlass', t.DARK, 24); a = np.linspace(0, 2*pi, 29)[:-1]
    for r0, r1, o1 in ((.60, .74, -.10),):
        for a0 in np.arange(28)*2*pi/28: d = 2*pi/28; U.plate([(m + r*cos(x), v + r*sin(x)) for r, x in ((r0, a0), (r1, a0), (r1, a0 + d), (r0, a0 + d))], -.205, o1, 'HeroStone', T)
    U.box(m - .22, m + .22, -.9, .02, v + .92, v + 1.35, 'HeroStone', T); U.box(m - 1.25, m + 1.25, -1.5, -.02, v - 1.3, v - .92, 'HeroStone', T); U.box([m - 1.3, m + .95], [m - .95, m + 1.3], -1.4, -.12, v - .95, v - .1, 'HeroStone', T)
    t.stairs(p, c - 8.9, c + 8.9, 8, BASE/8, .36, 3.1, STEP); p.box(c - 8.88, c + 8.88, -.3, 2.2, FOOT, BASE - .004, 'HeroStep', STEP)
    for x in q(5.6): t.turn(p.at(x, 1.7), [(.30, BASE), (.42, BASE + .05), (.50, BASE + .52), (.55, BASE + .60), (.45, BASE + .62), (.45, BASE + .55), (0, BASE + .55)], 'HeroStone', T, 20); t.turn(p.at(x, 1.7), [(.05, BASE + .5), (.36, BASE + .62), (.52, BASE + .86), (.54, BASE + 1.05), (.44, BASE + 1.32), (.24, BASE + 1.50), (0., BASE + 1.55)], 'HeroLeaf', np.array([.030, .065, .018]), 16)


def front():
    s = Side(OUT[0], OUT[1]); a, r, one = 13.6, 5.9, 3.1; L = s.L; c0, c1 = a + r + one, L - a - r - one
    section(s, 0, a, 4, 'pavilion', turn=('x', None)); section(s, a, a + r, 2, 'tall', -.35, (.1, .1)); section(s, a + r, c0, 1, 'plain', -.35, (.55, .1)); middle(s, c0, c1); section(s, c1, L - a - r, 1, 'plain', -.35, (.1, .55)); section(s, L - a - r, L - a, 2, 'tall', -.35, (.1, .1)); section(s, L - a, L, 4, 'pavilion', turn=(None, 'x'))


def flanks():
    for i in (1, 7):
        s = Side(OUT[i], OUT[(i + 1) % 8]); L = s.L; g = .46; e = [g, 14., L - 14., L - g]          # the walls of the front go first
        k = [('pavilion', 4, 0.), ('tall', round((e[2] - e[1])/3.2), -.35), ('pavilion', 4, 0.)]
        for (kind, m, o), a, c in zip(k, e, e[1:]): section(s, a, c, m, kind, o, (.75 - (g if a == g else 0), .75) if kind == 'pavilion' else (.1, .1), posts=False, turn=('y' if a == g else None, 'y' if c > L - 1 else None))
    for i, a, c, w in ((2, 0., 0., ('x', None)), (3, 0., .46, (None, 'y')), (4, 0., 0., ('x', 'x')), (5, .46, 0., ('y', None)), (6, 0., 0., (None, 'x'))): s = Side(OUT[i], OUT[i + 1]); section(s, a, s.L - c, round((s.L - .8)/3.5), 'back', 0., (.9, .9), turn=w)          # the walls along x go first
    x0, x1, y0, y1 = COURT; q = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    for i in range(4): s = Side(q[i], q[(i + 1) % 4]); section(s, 0., s.L, round(s.L/3.6), 'back', 0., (.8, .8), roof=False); s.box(0, s.L, -.45, -.02, EAVE + .02, TOP + .5, 'HeroStone', t.STONE*.95); s.box(0, s.L, -.5, .03, TOP + .5, TOP + .62, 'HeroStone', t.STONE)


def roof():
    I = t.steep(OUT, EAVE + .80, TOP, 1.5, tone=ROOF, flat=False); x0, x1, y0, y1 = COURT; e = .46; G = lin('8a8f90')*.8; (a, c), z0 = (I[0][0], I[1][0]), TOP - .2
    for q in ((a, c, I[0][1], y0 - e), (a, x0 - e, y0 - e, I[7][1]), (x1 + e, c, y0 - e, I[2][1]), (x0 - e, x1 + e, y1 + e, I[7][1]), (I[5][0], x1 + e, I[7][1], I[2][1]), (I[5][0], I[4][0], I[2][1], I[4][1])): b.box(*q, z0, TOP, 'HeroRoof', G)
    ring = np.vstack([I, I[:1]]); [b.bars([(*p, TOP + .02 + .003*i)], [(*q, TOP + .02 + .003*i)], .22, .20, 'HeroRoof', ROOF*.8) for i, (p, q) in enumerate(zip(ring, ring[1:]))]
    b.box(x0 - .02, x1 + .02, y0 - .02, y1 + .02, FOOT, .05, 'HeroStep', STEP*1.1)
    b.box([-26., 20., -10., 22.], [-22., 25., -4., 26.], [-30., -30., -2., -8.], [-20., -22., 4., -2.], TOP - .02, [TOP + 1.7, TOP + 1.5, TOP + 1.9, TOP + 1.4], 'HeroPaint', lin('9a9c9c'))
    b.box(-3., 5., y0 + .0, y1, 4.1, 4.3, 'HeroGlass', np.array([.05, .13, .11])); b.box([-3., 4.9], [-2.9, 5.], y0, y1, .05, 4.1, 'HeroGlass', np.array([.05, .13, .11])*.8)          # the glass passage across the court


def lay(): t.dice = np.random.default_rng(83); front(); flanks(); roof()


def hull():
    mason.hull.clear(); h = mason.hull_prism; x0, x1, y0, y1 = COURT; top = EAVE + .8
    for q in ((X0, X1, Y0, y0), (X0, x0, y0, 9.2), (x1, X1, y0, 10.97), (x0, x1, y1, 9.2), (-17.4, x1, 9.2, 10.97), (-17.4, 4.9, 10.97, 32.6)): h([(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])], FOOT, TOP if q[3] - q[2] > 3 else TOP - .5)
    c = (X0 + X1)/2; h([(c - 8.4, Y0 + 1.), (c + 8.4, Y0 + 1.), (c + 8.4, Y0 + 13.5), (c - 8.4, Y0 + 13.5)], TOP - .5, 31.); h([(c - 8.9, Y0 - 2.1), (c + 8.9, Y0 - 2.1), (c + 8.9, Y0 + .5), (c - 8.9, Y0 + .5)], FOOT, 18.6); h([(c - 11., Y0 - 5.6), (c + 11., Y0 - 5.6), (c + 11., Y0 - 2.), (c - 11., Y0 - 2.)], FOOT, [.15, .15, BASE, BASE])
