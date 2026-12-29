"""Cabinet of Ministers on Lermontov street: two long wings of light stone that meet in a round corner with open loggias; in each wing a higher block between two tall strips of glass (the main door south, the gate north), at the north end a tower with an open arcade. Red metal roofs.
x along the south wing as seen from the street (to the south), y to the back (east), z up from the main door. The north wing leans back by 36 degrees."""
import numpy as np
from math import cos, sin, pi, tau, radians, atan2, hypot
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin
import fonttext

FOOT = -7.4                                                                                        # the street falls about 5 m to the north
BELT1, BELT2, EAVE, TOP = 4.95, 12.15, 19.9, 24.2                                                   # belts, wall top of the wings, wall top of the two blocks
F1, F2, F3, F4, F5, F6 = (-.85, .75), (2.1, 3.95), (5.6, 7.8), (9.4, 11.55), (13.2, 15.35), (17.1, 19.05)
OUT, HB = .8, 13.2                                                                                  # the blocks stand out this much; half their width
S0, S1, N1 = -31.7, 50.92, 91.62                                                                     # ends of the south wing (x), length of the north wing
UN = np.array([cos(radians(144.2)), sin(radians(144.2))])                                           # along the north wing, away from the corner
P13 = np.array([-48.35, 3.61]); P10 = np.array([S0, 0.])                                             # where the round corner starts and ends
GATE = 33.2; TW, TD = 12.5, 15.5                                                                    # middle of the gate from the corner; tower along the front and deep
STONE, BASE, PALE, RED, DOOR, FRAME = lin('d6c199'), lin('c6ac84'), lin('e0d0ac'), lin('86352f')*.85, lin('9a6a35')*.8, lin('57483c')*.6
GREEN, ROSE, DARK = lin('9aa590'), lin('ad9484'), np.array([.03, .027, .025])


def lay_out():
    """The corner as an arc that touches both wings."""
    a = P13; c = P10; d = c - a; L = np.linalg.norm(d); turn = radians(35.8); R = L/2/sin(turn/2); m = (a + c)/2; n = np.array([-d[1], d[0]])/L; mid = m + n*R*cos(turn/2); return mid, R, atan2(*(a - mid)[::-1]), atan2(*(c - mid)[::-1])
MID, R, A0, A1 = lay_out()
on = lambda r, k: tuple(MID + r*np.array([cos(A0 + (A1 - A0)*k), sin(A0 + (A1 - A0)*k)]))
ARC = [on(R, k/7) for k in range(8)]
NN = np.array([UN[1], -UN[0]]); NN = NN if NN[1] < 0 else -NN                                        # outwards from the north wing
north = lambda u, o=0.: tuple(P13 + UN*u + NN*o)                                                     # u metres from the corner
BACK = [(50.5, 19.05), (32.46, 18.49), (32.89, 14.94), (-32.94, 16.16), (-37.37, 17.11), (-40.25, 18.56), (-45.74, 22.22)]
P1 = north(N1, -TD)


def pane(s, m, w, f, e, r=None, o=-.24, cols=2, rows=(.68,), k=.075):
    """Glass in a dark brown frame."""
    a, c, g = m - w/2, m + w/2, .05; s.pane(a - .02, c + .02, f - .02, e + .02, o - .03, int(t.dice.integers(0, 24))); s.box([a - .02, c - k], [a + k, c + .02], o - .05, o + g, f, e, 'HeroPaint', FRAME, skip=(0, 1, 4)); s.box(a + k, c - k, o - .05, o + g - .004, f - .01, f + k, 'HeroPaint', FRAME, skip=(3, 4, 5))
    if r: p, q = t.arch(m, w, e, r, grow=.02), t.arch(m, w, e, r, grow=-k); s.plate(p + q[::-1], o - .05, o + g - .006, 'HeroPaint', FRAME)
    else: s.box(a + k, c - k, o - .05, o + g - .006, e - k, e + .02, 'HeroPaint', FRAME, skip=(1, 3, 4, 5))
    y = [f + (e - f)*q for q in rows]; x = a + np.arange(1, cols)*w/cols
    if len(x): s.box(x - .035, x + .035, o - .05, o + g - .012, f + k, e - (.02 if r else k), 'HeroPaint', FRAME, skip=(0, 1, 4))
    if len(y): y = np.array(y); s.box(a + k, c - k, o - .05, o + g - .010, y - .035, y + .035, 'HeroPaint', FRAME, skip=(3, 4, 5))


def frame(s, m, w, f, e, wide=.16, out=.06, tone=None):
    """A flat raised frame round a window with a sill."""
    k = PALE if tone is None else tone; a, c = m - w/2, m + w/2; s.box([a - wide, c], [a, c + wide], .0, out, f, e, 'HeroStone', k, skip=(4,)); s.box(a - wide, c + wide, .0, out + .003, e, e + wide, 'HeroStone', k, skip=(4,)); s.box(a - wide - .06, c + wide + .06, -.05, out + .08, f - .13, f - .004, 'HeroStone', k, skip=(4,))


def panel(s, m, w, f, tone, high=.78):
    """The low coloured balustrade under a window: a frame with a marble field."""
    a, c = m - w/2, m + w/2; s.box([a + .004, c - .11], [a + .11, c - .004], .0, .20, f - high, f - .16, 'HeroStone', PALE, skip=(4,)); s.box(a, c, .0, .24, [f - .17, f - high - .1], [f - .02, f - high + .02], 'HeroStone', PALE, skip=(4,)); s.box(a + .11, c - .11, .0, .12, f - high + .02, f - .17, 'HeroStone', tone, skip=(3, 4, 5))


def grooves(s, a, c, z0, z1, holes=(), h=.62, tone=None, o=.045):
    """Flat blocks with a narrow joint, without their backs."""
    old = Side.box; odd = lambda z: np.round(np.asarray(z, float)*100 - .5)/100 + .005
    Side.box = lambda s, u0, u1, o0, o1, y0, y1, *x, **y: old(s, u0, u1, o0, o1, odd(y0), odd(y1), *x, **{'skip': (4,), **y})
    try: t.courses(s, a, c, z0, z1, h=h, o=o, gap=.035, holes=holes, tone=BASE if tone is None else tone)
    finally: Side.box = old


W = 1.34; AW = 1.30; AR = .65
def bays(s, at, a, c, single=(), slim=True, low=True):
    """A stretch of wing from a to c with windows at `at`: small windows, arches, four floors with thin pillars between the upper two."""
    H = [(m, W, *f, None) for m in at for f in (F3, F4, F5, F6)]; A = [(m, AW, *F2, AR if m not in single else None) for m in at]; L = [(m, 1.15, *F1, None) for m in at] if low else []
    t.wall(s, a, c, FOOT, BELT1 + .02, L + A, tone=BASE*.72); t.wall(s, a, c, BELT1 + .02, EAVE - .1, H, tone=STONE)
    G = [(m, w + .02, f - .01, e, r) for m, w, f, e, r in L] + [(m, w + (.5 if r else .02), f - .01, e + (.25 if r else 0), r and r + .25) for m, w, f, e, r in A]; grooves(s, a, c, -4.4, BELT1, G)
    for m, w, f, e, r in A:
        pane(s, m, w, f, e, r, rows=(.62,)); s.box(m - w/2 - .3, m + w/2 + .3, -.05, .14, f - .14, f - .004, 'HeroStone', PALE, skip=(4,))
        if r: p, q = t.arch(m, w, e, r, grow=.25), t.arch(m, w, e, r); s.plate(p + q[::-1], .0, .085, 'HeroStone', BASE*1.12); s.box([m - w/2 - .25, m + w/2], [m - w/2, m + w/2 + .25], .0, .08, f, e - r, 'HeroStone', BASE*1.1, skip=(4,))
    for m, w, f, e, r in L: pane(s, m, w, f, e, rows=())
    for i, m in enumerate(at):
        for f in (F3, F4, F5, F6): pane(s, m, W, *f); frame(s, m, W, *f)
        if m not in single and i % 2 == 0: panel(s, m, 1.75, F4[0] - .13, GREEN if i % 4 else ROSE)
    if slim:
        x = np.array([(p + q)/2 for p, q in zip(at, at[1:]) if q - p < 3.9])
        if len(x): s.box(x - .20, x + .20, .0, .10, BELT2 + .62, EAVE - .72, 'HeroStone', PALE, skip=(4,)); s.box(x - .29, x + .29, .0, .16, [EAVE - .74]*len(x), [EAVE - .42]*len(x), 'HeroStone', PALE, skip=(4,)); s.box(x - .27, x + .27, .0, .15, [BELT2 + .44]*len(x), [BELT2 + .64]*len(x), 'HeroStone', PALE, skip=(4,))


def strip(s, m, a, c, z0=None, door=True):
    """A tall strip of stair glass between bands of blocks, with a small door."""
    w = 1.95; T = ((6.3, 11.75), (13.4, 19.1)); t.wall(s, a, c, FOOT, BELT1 + .02, [(m, 1.35, -.02, 2.55, None)] if door else [], tone=BASE*.72); t.wall(s, a, c, BELT1 + .02, EAVE - .1, [(m, w, *q, None) for q in T], tone=STONE*.8); grooves(s, a, c, -4.4, BELT1, [(m, 1.37, -.03, 2.55, None)] if door else [])
    grooves(s, a, c, BELT1 + .55, BELT2, [(m, w + .5, T[0][0] - .3, T[0][1] + .25, None)], h=.52, tone=STONE); grooves(s, a, c, BELT2 + .5, EAVE - .4, [(m, w + .5, T[1][0] - .3, T[1][1] + .25, None)], h=.52, tone=STONE)
    for f, e in T: pane(s, m, w, f, e, cols=2, rows=(.2, .4, .6, .8)); frame(s, m, w, f, e, wide=.22, out=.09)
    if door: s.box(m - .70, m + .70, -.30, -.22, -.05, 2.56, 'HeroPaint', DOOR*.8); s.box([m - .56, m + .06], [m - .06, m + .56], -.23, -.18, .2, 2.3, 'HeroPaint', DOOR); [s.box(m - .9, m + .9, .0, .35 + .28*i, -4.4 if i == 3 else -.2 - .16*i, -.02 - .16*i, 'HeroStep', (.42, .40, .37)) for i in range(4)]


def block(s, m, gate):
    """The higher middle of a wing. s: its own front, m: its middle."""
    a, c = m - HB, m + HB; g0, g1 = m - 7.95, m + 7.95; five = [m + 3.15*i for i in (-2, -1, 0, 1, 2)]; k = STONE
    strip(s, m - 10.6, a, g0, door=not gate); strip(s, m + 10.6, g1, c, door=not gate)
    side = [five[0], five[4]]; way = (m, 7.2, FOOT, 5.0, None) if gate else (m, 3.9, FOOT, 3.95, None); low = [(q, 1.1 if gate else 1.3, 2.0, 3.8, None) for q in side] + [(q, 1.1, -.35, .6, None) for q in side]
    t.wall(s, g0, g1, FOOT, BELT1 + .35, [way] + low, tone=BASE*.72); hole = [(way[0], way[1] + (1.6 if not gate else .9), FOOT, way[3] + .5, None)] + [(q, w + .02, f - .01, e, None) for q, w, f, e, _ in low]; grooves(s, g0, g1, -4.4, BELT1, hole)
    for q, w, f, e, _ in low: pane(s, q, w, f, e, rows=() if e < 1 else (.65,)); s.box(q - w/2 - .12, q + w/2 + .12, -.05, .13, f - .12, f - .004, 'HeroStone', PALE, skip=(4,))
    if gate:
        s.box([m - 4.05, m + 3.6], [m - 3.6, m + 4.05], .0, .16, -4.4, 5.0, 'HeroStone', BASE*1.1, skip=(4,)); s.box(m - 4.2, m + 4.2, .0, .26, 5.0, 5.3, 'HeroStone', PALE, skip=(4,)); s.box([m - 4.0, m + 3.6], [m - 3.6, m + 4.0], -9., -.449, FOOT, 5.6, 'HeroStone', BASE*.9); s.box(m - 4., m + 4., -9., -.449, 5.0, 5.6, 'HeroStone', BASE*.8); s.box(m - 4., m + 4., -9.3, -9., FOOT, 5.6, 'HeroPaint', DARK)
    else:
        s.box([m - 2.75, m + 1.95], [m - 1.95, m + 2.75], .0, .22, FOOT, 4.42, 'HeroStone', PALE*.97); s.box(m - 1.95, m + 1.95, .0, .218, 3.95, 4.42, 'HeroStone', PALE*.97); s.box(m - 3.05, m + 3.05, .0, .42, 4.42, 4.62, 'HeroStone', PALE); s.box(m - 2.75, m + 2.75, .0, .20, 4.62, BELT1 + .02, 'HeroStone', STONE)
        s.box(m - 1.95, m + 1.95, -.46, -.36, -.05, 3.95, 'HeroPaint', DOOR*.75); q = m + np.array([-1.46, -.49, .49, 1.46]); s.box(q - .43, q + .43, -.37, -.30, .12, 2.75, 'HeroPaint', DOOR); s.box(q - .43, q + .43, -.37, -.30, 2.95, 3.82, 'HeroPaint', DOOR); s.box(m + .06, m + .92, -.31, -.29, .10, 2.77, 'HeroPaint', DARK); s.box([m - .50 - .02, m + 1.40], [m - .46, m + 1.44], -.30, -.24, 1.1, 1.6, 'HeroMetal', (.6, .5, .3)); [s.box(m - 2.8, m + 2.8, -.45, .7 + .3*i, -4.4 if i == 4 else -.2 - .16*i, -.02 - .16*i, 'HeroStep', (.42, .40, .37)) for i in range(5)]
    # two floors with half columns, then two floors of tall glass, then the open gallery
    H = [(q, 1.45, *f, None) for q in five for f in (F3, F4)]; T = [(q, 1.95, 14.1, 18.85, None) for q in five]; t.wall(s, g0, g1, BELT1 + .35, BELT2 + .02, H, tone=k); t.wall(s, g0, g1, BELT2 + .02, EAVE + .02, T, tone=k)
    for q, w, f, e, _ in H: pane(s, q, w, f, e); frame(s, q, w, f, e)
    for i, q in enumerate(five):
        pane(s, q, 1.95, 14.1, 18.85, cols=3, rows=(.36, .72)); s.box([q - 1.15, q + .975], [q - .975, q + 1.15], .0, .07, 14.1, 18.85, 'HeroStone', PALE, skip=(4,)); s.box(q - 1.15, q + 1.15, .0, .075, 18.85, 19.05, 'HeroStone', PALE, skip=(4,)); panel(s, q, 2.35, 14.1, GREEN if i % 2 else ROSE, high=.95)
        if 0 < i < 4: panel(s, q, 1.9, F4[0] - .13, ROSE if i % 2 else GREEN)
    for u in [m + 3.15*i for i in (-1.5, -.5, .5, 1.5)]: t.column(s, u, .12, BELT1 + .85, BELT2 - .02, .24, tone=PALE, n=12, plinth=True)
    for u in [m + 3.15*i for i in (-2.5, -1.5, -.5, .5, 1.5, 2.5)]: t.column(s, u, .12, BELT2 + .60, EAVE - .32, .25, tone=PALE, n=12, plinth=True)
    s.box(g0, g1, .0, .42, EAVE - .32, EAVE - .02, 'HeroStone', PALE)
    # gallery of ten openings between two solid corners with a framed window
    f, e = 20.95, 23.25; t.wall(s, a, g0, EAVE - .1, TOP - .02, [(m - 10.6, 1.75, f, e - .05, None)], tone=k); t.wall(s, g1, c, EAVE - .1, TOP - .02, [(m + 10.6, 1.75, f, e - .05, None)], tone=k); s.box(g0, g1, -.45, .0, EAVE + .02, f - .1, 'HeroStone', k); s.box(g0, g1, -.45, .0, e, TOP - .02, 'HeroStone', k)
    for q in (m - 10.6, m + 10.6): pane(s, q, 1.75, f, e - .05); frame(s, q, 1.75, f, e - .05, wide=.34, out=.10); panel(s, q, 2.3, f - .02, ROSE, high=.55)
    u = np.linspace(g0 + .05, g1 - .05, 11); [t.column(s, x, -.2, f - .1, e, .17, tone=PALE, n=10) for x in u]; x = (u[1:] + u[:-1])/2; s.box(x - .62, x + .62, -.30, -.12, f - .1, f + .42, 'HeroStone', [GREEN if i % 2 else ROSE for i in range(10)]); s.box(g0, g1, -.34, -.08, f + .42, f + .52, 'HeroStone', PALE); s.box(g0, g1, -2.2, -2.05, f - .3, e + .1, 'HeroStone', STONE*.7); s.box(g0, g1, -2.2, -.3, f - .3, f - .1, 'HeroStone', STONE*.8); [pane(s, y, 1.0, f, e - .3, o=-1.98) for y in x[1::2]]
    # behind the front: the block is as deep as the wing
    q = [s.at(a, 0.), s.at(c, 0.), s.at(c, -DEEP[gate]), s.at(a, -DEEP[gate])]
    for i in (1, 2, 3):
        g = Side(tuple(q[i]), tuple(q[(i + 1) % 4])); n = [g.L/2] if i != 2 else np.linspace(3, g.L - 3, 7).tolist(); H = [(x, 1.4, f, e - .1, None) for x in n]
        if i == 2: t.wall(g, .004, g.L - .004, EAVE - .6, TOP - .02, H, tone=k)
        else: t.wall(g, .45, g.L - .45, EAVE - .6, TOP - .02, H, tone=k); z = (FOOT, EAVE - .6)[::1 if i == 1 else -1]; g.box(.45, 1.4, -.45, .0, FOOT, EAVE - .6, 'HeroStone', k) if i == 1 else g.box(g.L - 1.4, g.L - .45, -.45, .0, FOOT, EAVE - .6, 'HeroStone', k)
        for x, w, y, z, _ in H: pane(g, x, w, y, z); frame(g, x, w, y, z)
    brim(q, TOP - .04, 1.55, STONE); P = h.grown(q, -2.0); b.prism(h.grown(q, -.04), TOP - .1, TOP + .72, 'HeroRoof', RED*.8, below=True); b.prism(P, TOP + .3, TOP + 2.15, 'HeroStone', RED*.55)
    for i in range(4):
        g = Side(tuple(P[i]), tuple(P[(i + 1) % 4])); z0, z1 = TOP + .4, TOP + 2.05; s0 = 4.4 if i % 2 == 0 else 2.6; y = -.12 if i % 2 == 0 else .29; g.box([y, g.L - s0], [s0, g.L - y], -.3, .12, z0, z1, 'HeroStone', STONE); n = max(2, round((g.L - 2*s0)/1.6)); x = s0 + np.arange(1, n)*(g.L - 2*s0)/n; g.box(x - .10, x + .10, -.05, .08, z0, z1 - .1, 'HeroStone', PALE)
    t.steep(h.grown(P, .75), TOP + 2.05, TOP + 4.9, 6.3, 'HeroRoof', RED, under=.16)
DEEP = {False: 16.8, True: 16.0}


def brim(P, z, out, tone, closed=True, roof=None):
    """The wide eave: a stone soffit on a fillet, a sloping red skirt, a pale gutter."""
    A = [np.array(p, float) for p in P]
    if closed: m = (A[-1] + A[0])/2; A = [m] + A + [m]
    A = [tuple(p) for p in A]; t.ledge(A, z - .62, [(0, 0), (.12, .02), (.12, .30), (.24, .40), (.24, .60), (0, .62)], tone=PALE); t.ledge(A, z - .02, [(0, 0), (out, .05), (out, .22), (0, .24)], tone=PALE*.97); t.ledge(A, z + .18, [(0, 0), (out + .03, .0), (out + .03, .07), (out*.45, .42), (0, .44)], mat='HeroRoof', tone=RED); t.ledge(A, z + .55, [(0, 0), (out*.45 - .05, .0), (out*.45 - .05, .24), (0, .26)], tone=PALE)


def corner():
    """The round corner: three tall arches, two open loggias over each other with pairs of columns."""
    F = [Side(ARC[i], ARC[i + 1]) for i in range(7)]; n = lambda k, o: MID + (R + o)*np.array([cos(A0 + (A1 - A0)*k), sin(A0 + (A1 - A0)*k)])
    for i, s in enumerate(F):
        m = s.L/2; H = [(m, 1.95, FOOT, 4.0, 1.05)] if i % 2 else []; t.wall(s, 0, s.L, FOOT, BELT1 + .3, H, tone=BASE*.72, o0=-.7); grooves(s, 0, s.L, -4.4, BELT1, [(m, 2.4, FOOT, 4.22, 1.25)] if i % 2 else [])
        if i % 2: p, q = t.arch(m, 1.95, 4.0, 1.05, grow=.22), t.arch(m, 1.95, 4.0, 1.05); s.plate(p + q[::-1], .0, .09, 'HeroStone', BASE*1.12); s.box([m - 1.195, m + .975], [m - .975, m + 1.195], .0, .085, -4.4, 2.95, 'HeroStone', BASE*1.1, skip=(4,))
        s.box(0, s.L, -.5, .03, BELT2 - .6, BELT2 + .75, 'HeroStone', STONE); s.box(0, s.L, -.5, .02, EAVE - .75, EAVE - .1, 'HeroStone', STONE); s.box(0, s.L, -.42, -.16, BELT1 + .3, BELT1 + 1.0, 'HeroStone', PALE); s.box(0, s.L, -.42, -.16, BELT2 + .75, BELT2 + 1.35, 'HeroStone', PALE); s.box(0, s.L, -.46, -.12, [BELT1 + 1.0, BELT2 + 1.35], [BELT1 + 1.12 + .004*(i % 2), BELT2 + 1.47 + .004*(i % 2)], 'HeroStone', PALE*1.03)
        x = np.array([.25, .5, .75])*s.L; s.box(x - .24, x + .24, -.17, -.145, BELT1 + .45, BELT1 + .88, 'HeroStone', ROSE); s.box(x - .24, x + .24, -.17, -.145, BELT2 + .88, BELT2 + 1.25, 'HeroStone', GREEN)
    B = [Side(tuple(n(i/7, -2.9)), tuple(n((i + 1)/7, -2.9))) for i in range(7)]
    for i, s in enumerate(B):
        m = s.L/2; H = [(m, 1.25, *f, None) for f in (F3, F4, F5, F6)] if i in (1, 3, 5) else []; t.wall(s, 0, s.L, FOOT, EAVE, H, tone=STONE*.93)
        for q in H: pane(s, *q[:4]); frame(s, *q[:4])
    for z in (BELT1 + .02, BELT2 - .25): b.prism([n(i/7, -.3) for i in range(8)] + [n(i/7, -3.1) for i in range(7, -1, -1)], z, z + .27, 'HeroStone', STONE*.85, below=True)
    b.prism([n(i/7, -.3) for i in range(8)] + [n(i/7, -3.1) for i in range(7, -1, -1)], EAVE - .5, EAVE - .2, 'HeroStone', STONE*.85, below=True)
    for k in (.31, .37, .63, .69):
        s = Side(tuple(n(k, 0) - np.array([1e-3, 0])), tuple(n(k, 0) + np.array([1e-3, 0]))); p = n(k, -.29); w = np.array([-(p - MID)[1], (p - MID)[0]])/np.linalg.norm(p - MID); s = Side(tuple(p - w), tuple(p + w))
        if s.n@(p - MID) < 0: s = Side(tuple(p + w), tuple(p - w))
        t.column(s, 1., 0., BELT1 + .3, BELT2 - .59, .25, tone=PALE, n=14); t.column(s, 1., 0., BELT2 + .74, EAVE - .74, .25, tone=PALE, n=14)
    for i, k in ((0, 0.), (6, 1.)): s = F[i]; u = (.0, .85) if i == 0 else (s.L - .85, s.L); s.box(*u, -2.9, .01, BELT1 + .3, EAVE - .1, 'HeroStone', STONE)


def tower():
    """Three windows wide; over a ledge the open arcade of seven arches on every side, a balustrade, a low red roof."""
    q = [np.array(north(N1, .35)), np.array(north(N1 - TW, .35)), np.array(north(N1 - TW, -TD)), np.array(north(N1, -TD))]; z1 = 24.5; F7 = (20.9, 22.95)
    for i in range(4):
        s = Side(tuple(q[i]), tuple(q[(i + 1) % 4])); L = s.L; at = [L/2 - 3.2, L/2, L/2 + 3.2]; full = i in (0, 3, 2); H = [(m, W, *f, None) for m in at for f in ((F3, F4, F5, F6, F7) if full else (F7,))]; low = [(m, 1.15, *F1, None) for m in at] + [(m, W, *F2, None) for m in at] if full else []; e = .0 if i % 2 else .004
        t.wall(s, .45 if i % 2 else .004, L - (.45 if i % 2 else .004), FOOT, BELT1 + .02, low, tone=BASE*.72); t.wall(s, .45 if i % 2 else .004, L - (.45 if i % 2 else .004), BELT1 + .02, z1, H, tone=STONE)
        if full: grooves(s, .012*(i % 2), L - .012*(i % 2), -4.4, BELT1, [(m, w + .02, f - .01, e_, None) for m, w, f, e_, _ in low])
        for m, w, f, e_, r in H + low: pane(s, m, w, f, e_, rows=(.68,) if e_ > 1 else ()); frame(s, m, w, f, e_) if e_ > 5 else None
        d = .012*(i % 2); grooves(s, d, 1.9, BELT1 + .5, z1 - .4, h=.52, tone=STONE); grooves(s, L - 1.9, L - d, BELT1 + .5, z1 - .4, h=.52, tone=STONE)
        # arcade
        f, e_ = 25.25, 28.75; w = (L - 2.6)/7; M = [1.3 + (j + .5)*w for j in range(7)]; t.wall(s, .45 if i % 2 else .004, L - (.45 if i % 2 else .004), z1, 29.35, [(m, w - .52, f, e_, (w - .52)/2) for m in M], tone=PALE, o0=-.4)
        for m in M: p, r = t.arch(m, w - .52, e_, (w - .52)/2, grow=.12), t.arch(m, w - .52, e_, (w - .52)/2); s.plate(p + r[::-1], .0, .05, 'HeroStone', PALE*1.04)
        x = np.array(M); s.box(x - w/2 + .26, x + w/2 - .26, -.30, -.16, f, f + .75, 'HeroStone', [GREEN if j % 2 else ROSE for j in range(7)]); s.box(x - w/2 + .2, x + w/2 - .2, -.34, -.12, f + .75, f + .87, 'HeroStone', PALE); y = np.array([1.3 + j*w for j in range(8)]); s.box(y - .33, y + .33, -.1, .07, 27.2, 27.4, 'HeroStone', PALE*1.04)
        # balustrade
        t.balusters(s, .5, L - .5, 30.05, 30.95, .12, .36, tone=PALE, step=.42); y = np.linspace(.2, L - .2, 7); s.box(y - .21, y + .21, .03, .45, 30.0, 31.2, 'HeroStone', PALE)
    P = [tuple(p) for p in q]; ring = lambda z, prof, tone=PALE: t.ledge([tuple((q[3] + q[0])/2)] + P + [tuple((q[3] + q[0])/2)], z, prof, tone=tone)
    ring(z1 - .1, [(0, 0), (.15, .02), (.15, .25), (.55, .42), (.55, .62), (0, .70)]); ring(29.2, [(0, 0), (.2, .02), (.2, .25), (.75, .5), (.75, .75), (.5, .84), (0, .86)]); ring(BELT2, BELT); ring(EAVE - .1, BELT)
    b.prism(h.grown(q, -.3), 29.4, 30.0, 'HeroRoof', RED*.7); b.prism(h.grown(q, -.35), 24.9, 25.2, 'HeroStone', STONE*.7); I = h.grown(q, -2.4); b.prism(I, 25.2, 29.4, 'HeroStone', STONE*.62); t.steep(h.grown(q, -1.3), 29.98, 32.6, 4.5, 'HeroRoof', RED); s = Side(*map(tuple, (q[0], q[1]))); c = (q[0] + q[2])/2; b.box(c[0] - .5, c[0] + .5, c[1] - .5, c[1] + .5, 32.2, 33.3, 'HeroStone', PALE)


BELT = [(0, 0), (.14, .02), (.14, .22), (.30, .32), (.30, .46), (0, .52)]
def lay():
    t.dice = np.random.default_rng(152); t.STONE = STONE; h.plain_panes(((.040, .038, .036), (.034, .034, .036), (.050, .047, .043)))
    south = Side((S0, 0.), (S1, 0.)); x = lambda q: q - S0
    bays(south, [x(q) for q in (-30.4, -27.2, -24.0, -20.8, -17.6, -14.7)], 0, x(-HB), single=(x(-30.4),)); bays(south, [x(q) for q in (15.2, 18.35, 21.5, 24.65, 27.8, 30.95)], x(HB), x(33.0)); strip(south, x(35.2), x(33.0), x(37.4)); bays(south, [x(q) for q in (39.6, 42.7, 45.8)], x(37.4), x(S1) - .02)
    front = Side((-HB, -OUT), (HB, -OUT)); block(front, HB, False)
    # the north wing runs from the tower to the corner: u counts from its north end
    s = Side(north(N1 - TW), tuple(P13)); u = lambda q: s.L - q
    bays(s, [u(q) for q in (76.3, 73.2, 70.1)], u(N1 - TW), u(68.2)); strip(s, u(66.0), u(68.2), u(63.8)); bays(s, [u(q) for q in (61.9, 58.8, 55.7, 52.6, 49.4)], u(63.8), u(GATE + HB)); bays(s, [u(q) for q in (17.6, 14.4, 11.2, 8.0, 4.8, 1.6)], u(GATE - HB), u(0), single=(u(1.6),)); rear = Side(north(GATE + HB, OUT), north(GATE - HB, OUT)); block(rear, HB, True)
    corner(); tower()
    # the sides away from the street
    B = [(S1, 0.)] + BACK + [north(N1 - TW, -TD)]
    for i, (p, q) in enumerate(zip(B, B[1:])):
        g = Side(p, q); n = int(g.L//3.6) if g.L > 6 else 0; at = [(j + .5)*g.L/n for j in range(n)]; H = [(m, 1.3, *f, None) for m in at for f in (F1, F2, F3, F4, F5, F6)]; t.wall(g, .03, g.L - .03, FOOT, EAVE - .1, H, tone=STONE*.95)
        for m, w, f, e, _ in H: pane(g, m, w, f, e, cols=1)
        if n: a = np.array(at); [g.box(a - .8, a + .8, -.05, .12, f[0] - .13, f[0] - .004, 'HeroStone', PALE, skip=(4,)) for f in (F1, F2, F3, F4, F5, F6)]
    runs = [[north(N1 - TW), north(GATE + HB)], [north(GATE - HB)] + ARC + [(-HB, 0.)], [(HB, 0.), (S1, 0.)] + BACK + [north(N1 - TW, -TD)]]
    for r in runs: t.ledge(r, BELT1, BELT, tone=PALE); t.ledge(r, BELT2, BELT, tone=PALE); brim(r, EAVE, 1.25, STONE, closed=False)
    for m, f in ((HB, front), (HB, rear)): e = [tuple(f.at(-.0, -OUT)), tuple(f.at(0, 0)), tuple(f.at(f.L, 0)), tuple(f.at(f.L, -OUT))]; t.ledge(e, BELT1, BELT, tone=PALE); t.ledge(e, BELT2, BELT, tone=PALE); t.ledge(e, EAVE - .02, BELT, tone=PALE)
    O = [(S1, 0.)] + BACK + [north(N1 - TW, -TD), north(N1 - TW)] + ARC; b.prism(h.grown(O, -.1), EAVE - .1, EAVE + .5, 'HeroRoof', RED*.8); t.steep(h.grown(O, .45), EAVE + .78, EAVE + 3.1, 4.6, 'HeroRoof', RED, under=.12)
    for q in ((-24., 6.), (-20.5, 9.), (22., 6.), (27., 5.5), (41., 6.)): b.box(q[0] - 1.2, q[0] + 1.2, q[1] - .7, q[1] + .7, EAVE + 2.6, EAVE + 4.1, 'HeroRoof', RED*.7)


def hull():
    mason.hull.clear(); N = lambda u, o=0.: north(u, o); p = mason.hull_prism; p([(S0, 0.), (S1, 0.), (50.5, 19.), (32.6, 18.4), (-32.9, 16.)], FOOT, EAVE + 1.); p([tuple(ARC[i]) for i in (0, 2, 4, 7)] + [(-32.9, 16.1), (-40.2, 18.5), (-45.7, 22.2)], FOOT, EAVE + 1.); p([N(N1 - TW + .1), N(0), N(-1., -15.5), N(N1 - TW + .1, -TD)], FOOT, EAVE + 1.)
    p([(-HB, -OUT), (HB, -OUT), (HB, 16.), (-HB, 16.)], FOOT, TOP + 2.); p([N(GATE + HB, OUT), N(GATE - HB, OUT), N(GATE - HB, -15.2), N(GATE + HB, -15.2)], FOOT, TOP + 2.); p([N(N1, .35), N(N1 - TW, .35), N(N1 - TW, -TD), N(N1, -TD)], FOOT, 30.2)
