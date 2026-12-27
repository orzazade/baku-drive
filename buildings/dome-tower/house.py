"""Tower of flats of sand stone, corner of Nizami and Mirza Ibrahimov streets: a round corner with broad windows under a red dome, two storeys of arches below, a row of deep stone balconies on scroll brackets over them, panels of red brick, arched windows and balconies in upright strips.
x along Nizami street (to the east), y to the back (north), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

P = [(-21.8, -18.1), (16.4, -18.1), (16.4, 20.0), (6.5, 20.0), (6.5, 11.2), (0., 11.2), (0., 1.8), (-21.8, 1.8)]       # way 153876681
FOOT, BASE, HIGH, N, RED_TO = -3.3, 7.4, 3.08, 9, 3                 # two high storeys of arches, then nine floors, brick panels up to the third of them
Z = BASE + np.arange(N)*HIGH; EAVE = BASE + N*HIGH; ATTIC = EAVE + 3.0
R, CX, CY, SEG = 3.9, 13.05, -14.75, 24                             # the round corner: radius, middle, flat pieces
t.STONE = lin('cdb487')*.84; t.FRAME = np.array([.165, .060, .045]); S = t.STONE; PALE, BRICK, TILE, IRON, GRANITE, DARK = lin('d9c7a0')*.84, np.array([.225, .066, .046]), np.array([.40, .125, .060]), np.array([.035, .035, .038]), np.array([.19, .175, .16]), np.array([.03, .03, .032])
BIG = [(0, 0), (.10, .02), (.10, .14), (.24, .22), (.24, .42), (.60, .54), (.60, .74), (.74, .86), (.74, 1.0), (0, 1.06)]
# upright strips of the two fronts, from the round corner outwards: S small window with a balcony, A broad window with brick panels, arched on some floors, P two narrow windows, B deep balcony, W window
STRIPS = [('S', 1.9), ('A', 5.4), ('S', 8.9), ('P', 12.3), ('B', 16.4), ('A', 20.6), ('B', 24.8), ('W', 28.4)]
ARCHED = (4, 8)                                                     # floors with arched windows in the A strips


def bracket(s, u, z, deep=1.0, high=1.25, w=.34):
    """A scroll that carries a balcony."""
    C = [(0., z - high), (.20, z - high), (.28, z - high*.80), (.20, z - high*.62), (.34, z - high*.42), (deep*.72, z - high*.28), (deep*.95, z - high*.18), (deep*.95, z), (0., z)]; b.along([(*s.at(u + w/2, 0.), 0.), (*s.at(u - w/2, 0.), 0.)], C, 'HeroStone', PALE)


def little(s, m, w, z):
    """A small balcony with an iron rail."""
    s.box(m - w/2, m + w/2, .0, .62, z - .14, z, 'HeroStone', PALE); s.box(m - w/2 + .06, m + w/2 - .06, .0, .5, z - .26, z - .138, 'HeroStone', S); x = np.linspace(m - w/2 + .05, m + w/2 - .05, 11); s.box(x - .011, x + .011, .54, .562, z, z + .93, 'HeroPaint', IRON); y = np.linspace(.05, .5, 4)
    for k in (m - w/2 + .04, m + w/2 - .062): s.box(k, k + .022, y - .011, y + .011, z, z + .93, 'HeroPaint', IRON); s.box(k - .004, k + .026, .0, .56, z + .92, z + .96, 'HeroPaint', IRON)
    s.box(m - w/2 + .03, m + w/2 - .03, .53, .572, z + .922, z + .965, 'HeroPaint', IRON)


def parapet(s, m, w, z, deep=.75):
    """The stone front of a deep balcony, a little bent outwards."""
    r = np.linspace(-1, 1, 9); path = [tuple(s.at(m + x*w/2, .02 + deep*(1 - x*x)**.5*.55 + .10*(1 - abs(x)**6))) for x in r]; flat = [tuple(s.at(m + x*(w/2 - .004), .012 + (deep*(1 - x*x)**.5*.55 + .10*(1 - abs(x)**6))*.97)) for x in r]
    b.prism(flat, z - .22, z - .004, 'HeroStone', S*.92, below=True); h.rim(path, z - .27, z + .92, -.13, 0., 'HeroStone', PALE, close=False); h.rim(path, z + .90, z + 1.0, -.17, .05, 'HeroStone', PALE, close=False)


def front(s, turned, u0, u1, a, c):
    """One of the two fronts. turned: the round corner is at its far end. u0, u1: from the round corner to the end; a, c: ends of the wall."""
    L = s.L; u = (lambda v: L - 7.0 - v) if turned else (lambda v: 7.0 + v); H = []
    for k, m in STRIPS:
        m = u(m)
        for i, z in enumerate(Z):
            if k == 'S': H.append((m, 1.25, z + .12, z + 2.45, None))
            if k == 'W': H.append((m, 2.0, z + .75, z + 2.45, None))
            if k == 'A': H.append((m, 2.5, z + .75, z + 2.62, 1.2) if i in ARCHED else (m, 2.5, z + .75, z + 2.42, None))
            if k == 'P': H += [(m + d, .95, z + .60, z + 2.45, None) for d in (-.85, .85)]
            if k == 'B': H.append((m, 2.9, z, z + HIGH - .34, None))
    t.wall(s, a, c, BASE, EAVE, H, tone=S)
    for q in H:
        m, w, f, e, r = q
        if w > 2.8: h.recess(s, m, w, f, e, 1.35, PALE*.95, t.FRAME, [(w*.32, 1.25, .10, 2.25), (w*.76, .8, .85, 2.25)], mat='HeroStone'); parapet(s, m, w + .5, f); continue
        t.window(s, q, split=(1, 2) if w < 1. else (2, 2) if w < 2.2 else (4, 2), o=-.18); t.surround(s, q, .16 if w > 1. else .13, .07, tone=PALE, key=bool(r), foot=w > 1.)
        if .3 < f - Z[np.searchsorted(Z, f, 'right') - 1]: t.sill(s, q, .19 if w > 1. else .15, tone=PALE)
        if abs(w - 1.25) < .01: little(s, m, 1.9, f - .02)
    for k, m in STRIPS:
        m = u(m)
        if k == 'A':                                                # brick between the windows, flat pilasters beside them
            for i, z in enumerate(Z[1:]): s.box(m - 1.25, m + 1.25, 0., .045, z - HIGH + (2.90 if i in ARCHED else 2.62), z + .60, 'HeroStone', BRICK)
            s.box([m - 1.95, m + 1.55], [m - 1.55, m + 1.95], 0., .11, BASE + .3, EAVE - .35, 'HeroStone', PALE); [s.box(m - v, m - v + .52, 0., .17, z - .30, z - .10, 'HeroStone', PALE) for v in (2.01, -1.49) for z in (*Z[[1, 3, 6]], EAVE - .1)]
        if k in 'PW': w = 1.75 if k == 'P' else 1.25; [s.box(m - w, m + w, 0., .04, Z[i] + .02, Z[i] + .44, 'HeroStone', BRICK) for i in range(RED_TO)]
    for i in (RED_TO, 6): t.moulding(s, u0, u1, Z[i] - .16, prof=[(0, 0), (.09, .01), (.09, .12), (.15, .17), (0, .21)], tone=PALE)
    t.moulding(s, u0, u1, EAVE - .42, prof=BIG, tone=PALE); s.box(a, c, -.35, .06, EAVE + .001, EAVE + 1.15, 'HeroStone', S); s.box(a, c, -.40, .13, EAVE + 1.149, EAVE + 1.28, 'HeroStone', PALE)
    for k, m in STRIPS:
        if k == 'A': gable(s, u(m))
    arches(s, u, u0, u1, a, c)


def gable(s, m):
    """A round gable with a window on the edge of the roof."""
    z = EAVE + .60; q = s.part(0., s.L, .14); n = 14; w = 4.6; top = z + 1.6; H = [(m, 1.6, z + .45, z + 2.55, .8)]; arc = [(m + (w/2)*cos(v), top + 1.35*sin(v)) for v in np.linspace(pi, 0, n + 1)]; out = [(m + (w/2 + .22)*cos(v), top + 1.62*sin(v)) for v in np.linspace(pi, 0, n + 1)]
    q.box([m - w/2, m + .8], [m - .8, m + w/2], -.5, 0., z - .5, top, 'HeroStone', S); q.box(m - .8, m + .8, -.5, 0., z - .5, z + .45, 'HeroStone', S)
    inner = [(m + .8*cos(v), z + 1.75 + .8*sin(v)) for v in np.linspace(pi, 0, n + 1)]; lo = [(m - .8, top)] + inner[1:-1] + [(m + .8, top)]
    for i in range(n): q.plate([lo[i], lo[i + 1], arc[i + 1], arc[i]], -.5, 0., 'HeroStone', S); q.plate([arc[i], arc[i + 1], out[i + 1], out[i]], -.56, .16, 'HeroStone', PALE)
    q.pane(m - .8, m + .8, z + .45, z + 2.56, -.24, 3); q.box(m - .03, m + .03, -.26, -.18, z + .45, z + 2.5, 'HeroPaint', t.FRAME); q.box(m - .8, m + .8, -.26, -.185, [z + .45, z + 1.5], [z + .52, z + 1.57], 'HeroPaint', t.FRAME); q.box([m - w/2 - .2, m + w/2 - .35], [m - w/2 + .35, m + w/2 + .2], -.55, .14, z - .5, top + .1, 'HeroStone', PALE)
    q.box(m - w/2 + .1, m + w/2 - .1, -3., -.49, z - .4, top + .2, 'HeroRoof', TILE); q.plate([(m + (w/2 - .1)*cos(v), top + .15 + 1.12*sin(v)) for v in np.linspace(pi, 0, n + 1)], -3., -.495, 'HeroRoof', TILE)


def arches(s, u, u0, u1, a, c):
    """The two lower storeys: shops under high arches, and the row of deep balconies over them."""
    M = [u(v) for v in (2.9, 7.9, 12.9, 17.9, 22.9, 27.9)]; w, top = 3.5, 6.0; H = [(m, w, FOOT, top, w/2) for m in M]; t.wall(s, a, c, FOOT, BASE - .02, H, o0=-.6, tone=S); t.courses(s, u0, u1, 1.0, top - .1, .50, .05, .035, holes=[(m, w + .7, FOOT, top + .35, w/2 + .35) for m in M], tone=S)
    for m in M:
        s.box(m - w/2, m + w/2, -.52, -.46, .22, top, 'Glass', (.044, .050, .052)); x = np.linspace(m - w/2, m + w/2, 5); s.box(np.maximum(x - .035, m - w/2), np.minimum(x + .035, m + w/2), -.48, -.38, .22, top - .05, 'HeroPaint', t.FRAME); s.box(m - w/2, m + w/2, -.48, -.385, [.22, 2.7, 4.1], [.32, 2.78, 4.35], 'HeroPaint', t.FRAME); s.box(m - w/2, m + w/2, -.6, .0, FOOT, .22, 'HeroStep', GRANITE); s.box(m - w/2 - .1, m + w/2 + .1, .0, .32, FOOT, .11, 'HeroStep', GRANITE)
        t.surround(s, (m, w, FOOT, top, w/2), .34, .12, tone=PALE)
    B = sorted(M); piers = [(p + q)/2 for p, q in zip(B, B[1:])]
    for m in piers: s.box(m - .5, m + .5, 0., .16, FOOT, .95, 'HeroStone', PALE*.92); s.box(m - .56, m + .56, 0., .20, .93, 1.05, 'HeroStone', PALE)
    # the row of balconies on brackets
    z = BASE + .02; r0, r1 = u0 + .3, u1 - .3; s.box(r0, r1, .0, 1.12, z - .30, z, 'HeroStone', PALE); s.box(r0 + .1, r1 - .1, .0, .98, z - .42, z - .298, 'HeroStone', S); x = np.arange(r0 + .5, r1 - .3, 2.5); [bracket(s, v, z - .41) for v in x]
    e = [(p + q)/2 for p, q in zip(x, x[1:])]; s.box(x - .24, x + .24, .80, 1.08, z, z + 1.02, 'HeroStone', PALE); s.box(r0, r1, .78, 1.10, z + 1.0, z + 1.12, 'HeroStone', PALE)
    for p, q in zip(x, x[1:]): t.balusters(s, p + .24, q - .24, z, z + 1.0, .86, 1.02, tone=PALE, step=.27)
    for v in (r0, r1 - .22): s.box(v, v + .22, .0, .79, z, z + 1.0, 'HeroStone', PALE)


def corner():
    """The round corner with its broad windows, the red dome over it."""
    p = (CX, CY); ring = [(CX + R*cos(2*pi*(k - .5)/SEG - pi/4), CY + R*sin(2*pi*(k - .5)/SEG - pi/4)) for k in range(SEG)]; Q = h.sides(ring); w = 2*pi*R/SEG
    for k, s in enumerate(Q):
        x, y = s.at(s.L/2, 0.)
        if x < CX - .4 and y > CY + .4: continue
        j = (k + 1) % 4; open_ = j != 3; L = s.L; H = [(L/2, L - (.02 if j == 1 else .10), z + .62, z + 2.45, None) for z in Z] if open_ else []; t.wall(s, 0., L, BASE, EAVE + .02, H, o0=-.40, tone=S)
        for q in H: t.window(s, q, split=(1, 2), o=-.15, bar=.07)
        for i in range(RED_TO):
            if not open_: s.box(.0, L, .0, .03, Z[i] + .50, Z[i] + 2.5, 'HeroStone', BRICK)
        G = [(L/2, L - .10, FOOT, 5.6, None)] if open_ else []; t.wall(s, 0., L, FOOT, BASE - .02, G, o0=-.45, tone=S)
        if G: s.box(.05, L - .05, -.32, -.26, .22, 5.6, 'Glass', (.044, .050, .052)); s.box(.05, L - .05, -.28, -.19, [.22, 2.7, 4.1, 5.5], [.32, 2.78, 4.35, 5.6], 'HeroPaint', t.FRAME); s.box([.05, L - .10], [.10, L - .05], -.28, -.20, .22, 5.6, 'HeroPaint', t.FRAME); s.box(.05, L - .05, -.45, .0, FOOT, .22, 'HeroStep', GRANITE)
    for z, k in [(5.95, .14), (BASE - .32, .30)] + [(z - .20, .10) for z in Z[1:]] + [(z + .44, .07) for z in Z]: t.turn(p, [(R - .3, z), (R + k*.5, z), (R + k, z + .07), (R + k, z + .15), (R - .3, z + .18)], 'HeroStone', PALE, 48)
    t.turn(p, [(R - .3, BASE - .06), (R + 1.05, BASE - .05), (R + 1.10, BASE + .02), (R + 1.10, BASE + .13), (R - .3, BASE + .14)], 'HeroStone', PALE, 48)
    for v in np.linspace(-pi*.92, pi*.42, 12): c = np.array([cos(v), sin(v)]); m = np.array(p) + c*(R - .02); d = np.array([-c[1], c[0]]); bracket(Side(m - d, m + d), 1., BASE - .04)
    t.turn(p, [(R - .3, EAVE - .40), (R + .10, EAVE - .39), (R + .10, EAVE - .24), (R + .26, EAVE - .14), (R + .26, EAVE + .04), (R + .62, EAVE + .16), (R + .62, EAVE + .36), (R + .74, EAVE + .48), (R + .74, EAVE + .62), (R + .06, EAVE + .70), (R + .06, EAVE + 1.45), (R + .20, EAVE + 1.50), (R + .20, EAVE + 1.68), (0., EAVE + 1.70)], 'HeroStone', PALE, 48)
    z = EAVE + 1.68; a = np.linspace(0, pi/2*.93, 14); t.turn(p, [((R + .02)*cos(v), z + 3.35*sin(v)) for v in a] + [(0., z + 3.36)], 'HeroRoof', TILE, 48); t.turn(p, [(.0, z + 3.2), (.52, z + 3.2), (.52, z + 3.5), (.34, z + 3.62), (.26, z + 4.1), (.42, z + 4.2), (.20, z + 4.5), (.07, z + 4.7), (0., z + 5.9)], 'HeroRoof', TILE*.7, 20)
    for k in range(8):
        v = 2*pi*(k + .5)/8 - pi/4; c = np.array([cos(v), sin(v)]); m = np.array(p) + c*(R*.86); d = np.array([-c[1], c[0]]); q = Side(m - d, m + d); q.disc(1., z + .92, .92, -.9, .52, 'HeroStone', PALE, 24); q.disc(1., z + .92, .70, .51, .535, 'Glazing', (.060, .080, .095), 24); q.box(.97, 1.03, .53, .56, z + .24, z + 1.6, 'HeroPaint', t.FRAME); q.box(.32, 1.68, .53, .557, z + .89, z + .95, 'HeroPaint', t.FRAME)
    for k in range(16): v = 2*pi*k/16; b.along([(CX + (R + .03)*cos(v)*cos(e) , CY + (R + .03)*sin(v)*cos(e), z + 3.36*sin(e)) for e in np.linspace(.62, pi/2*.90, 6)], [(-.05, -.02), (.05, -.02), (.05, .05), (-.05, .05)], 'HeroRoof', TILE*.75)


def rest():
    n = len(P)
    for i in range(2, n):
        s = Side(P[i], P[(i + 1) % n]); L = s.L; convex = i in (2, 3, 5, 7); a = (.61 if i == 2 else .46) if convex else 0.; m = max(1, round(L/3.6)); H = [((j + .5)*L/m, 1.4, z + .8, z + 2.4, None) for j in range(m) for z in [1.2, 4.2] + list(Z)]; t.wall(s, a, L, FOOT, EAVE, H, tone=S*.97); [t.window(s, q, split=(2, 1), o=-.18) for q in H]; s.box(a, L, -.35, .06, EAVE + .001 + .003*i, EAVE + 1.15 + .004*i, 'HeroStone', S)
    b.prism(h.grown(P, -.36), EAVE - .2, EAVE + .1, 'HeroPaint', lin('8d8a84')*.6)
    # the set back floor on the roof
    A = [(-20., -15.6), (9.2, -15.6), (13.9, -10.9), (13.9, 17.6), (8.8, 17.6), (8.8, 8.6), (2.4, 8.6), (2.4, -.6), (-20., -.6)]
    for s in h.sides(A): m = max(1, round(s.L/3.2)); H = [((j + .5)*s.L/m, 1.5, EAVE + .9, EAVE + 2.4, None) for j in range(m)]; t.wall(s, .02, s.L - .02, EAVE, ATTIC, H, o0=-.3, tone=S*.97); [t.window(s, q, split=(2, 1), o=-.14) for q in H]
    b.prism(h.grown(A, .35), ATTIC - .02, ATTIC + .22, 'HeroStone', PALE, below=True); b.box(-8., 1.6, -11., -3.5, ATTIC + .2, ATTIC + 2.6, 'HeroStone', S); b.box(-8.2, 1.8, -11.2, -3.3, ATTIC + 2.6, ATTIC + 2.8, 'HeroStone', PALE)


def lay():
    t.dice = np.random.default_rng(86); h.plain_panes(((.055, .068, .076), (.038, .048, .054), (.078, .096, .108))); s, q = Side(P[0], P[1]), Side(P[1], P[2])
    front(s, True, 0., s.L - 6.1, .46, s.L - 3.4); front(q, False, 6.1, q.L, 3.4, q.L); corner(); rest()


def hull():
    mason.hull.clear(); f = lambda x0, x1, y0, y1: mason.hull_box(x0, x1, y0, y1, FOOT, EAVE + 1.2); f(-21.8, 13., -18.1, 1.8); f(0., 16.4, -14.7, 11.2); f(6.5, 16.4, 11.2, 20.); mason.hull_prism([(CX + R*cos(2*pi*j/14), CY + R*sin(2*pi*j/14)) for j in range(14)], FOOT, EAVE + 4.); mason.hull_box(-20., 9.2, -15.6, -.6, EAVE, ATTIC + .2); mason.hull_box(2.4, 13.9, -10.9, 8.6, EAVE, ATTIC + .2)
