"""Head office of the Azerbaijan Railways: two wings of four storeys, between them a taller block with five giant pointed arches before a deep hall, a fan of stone on its roof.
Metres: x to the right of the front, y to the back, z up from the pavement before the steps. Sizes were read from two photographs, README.md says how."""
import numpy as np
from math import sin, cos, pi, tau
import mason as m, carve as c, painted as P, hotel as H, blockhouse as bh, bodies

AXIS, BAY, WIDE, APEX, SPRING = -2.97, 11.9, 8.12, 20.95, 14.5          # middle of the front, spacing and width of the giant arches, their point, where they begin to bend
XL, XR, YF, YM, YB = -51.2, 44.2, -22.8, -18.2, -12.0                    # outer corners, front of the wings, front of the arches, back wall of the hall
IL, IR, THICK = -31.9, 27.0, 1.7                                       # inner corners of the wings, depth of the arches
BR, BL = (47.7, 56.3), (-50.6, 56.9)                                    # corners at the back
CX0, CX1, CY0, CY1 = -35.4, 31.5, 7.3, 39.3                              # the yard inside
TX0, TX1, TY = -39.6, 33.1, 3.6                                         # the tall block
FLOOR, HALL, WING, TALL, SOCLE, FOOT = 1.5, 21.9, 19.3, 25.9, 2.1, -4.
STONE = np.array([.515, .415, .292]); GRANITE = np.array([.20, .185, .165]); WHITE = np.array([.62, .63, .62]); DARK = bh.DARK
RAIN = ((WING, .9), (TALL, 1.2), (SOCLE, .3))
ROWS = dict(g=(3.35, 5.35), r2=(7.35, 9.42), r3=(11.1, 13.2), r4=(14.95, 15.75, 16.95))
ARCHES = [AXIS + (k - 2)*BAY for k in range(5)]
FRONT_L, FRONT_R = [(XL, YF), (IL, YF)], [(IR, YF), (XR, YF)]
SIDE_R, SIDE_L, BACK = [(XR, YF), BR], [BL, (XL, YF)], [BR, BL]


def point(uc, w, z0, spring, high, n=10):
    """The arch of this house: nearly a half ellipse, with a small point at the top. In the order of carve.gothic."""
    a = np.linspace(0, pi/2, n + 1); x = np.cos(a); h = .88*np.sin(a) + .12*(1 - x); right = np.stack([uc + w/2*x, spring + high*h], 1); left = right[:-1][::-1].copy(); left[:, 0] = 2*uc - left[:, 0]
    return c.closed(np.concatenate([[(uc - w/2, z0), (uc + w/2, z0)], right, left]))


# --- windows -----------------------------------------------------------------------------------------------------------------------------------------------
def rect(u, w, z0, z1, **k):
    q = dict(wood=WHITE, cols=(.5,), bars=(.70,), wide=.05, deep=.20, sill=.07, edge=.05, bar=.05); q.update(k); return bh.win(u, w, z0, z1, **q)


def arched(u, w, z0, spring, top, cols=(.5,), bars=(.52,), deep=.20, frame=.05, sill=.07, wood=WHITE):
    """A window with a pointed head."""
    p = [tuple(q) for q in point(u, w, z0, spring, top - spring, 6)]
    def lay():
        t = m.TRIM*bh.dice.uniform(.96, 1.03); bh.reveal(p, t, frame, .006 if frame < .1 else .05, deep); m.window(p, -deep, cols, bars, .05, .05, wood, None, .06)
        if sill: H.side_view([(-deep + .02, z0 - .05), (sill, z0 - .055), (sill, z0 - .012), (-deep + .02, z0 + .012)], u - w/2 - .05, u + w/2 + .05, t*.92)
    return H.Cell(p, lay)


def ring(p, q, d0, d1, tone):
    """A flat face at depth d1 between the opening p and a smaller one q, whose edge is cut down to d0."""
    V, F = c.fill([c.closed(p), c.closed(q)]); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d1), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, V/m.TILE, tone); m.around([tuple(x) for x in q], [(0, d0 - d1), (0, .002)], d1, skip_foot=False, tone=tone, stone=9.)


def niche(u, w, z0, spring, top, glass, balcony=True, door=True):
    """A tall pointed niche in two steps with a glass door and a window with a pointed head over it, or one tall window."""
    p = [tuple(q) for q in point(u, w, z0, spring, top - spring, 9)]; q = [tuple(x) for x in point(u, w - .7, z0 + .02, spring, top - .52 - spring, 9)]
    def lay():
        t = m.TRIM*bh.dice.uniform(.97, 1.03); m.around(p, [(0, -.30), (0, .035), (.20, .035), (.22, .015), (.24, -.03)], 0., skip_foot=False, tone=t, stone=9.); ring([tuple(x) for x in m.grow(p, .02)], q, -.62, -.28, t*.98)
        lo, hi = z0 + .12, top - .52 - .30; g = glass
        with m.at(0, .62):
            if door: a = rect(u, g, lo, lo + 2.75, bars=(.74,), cols=(.33, .67), sill=0); b = arched(u, g, lo + 3.15, spring - .25, hi, cols=(.33, .67), bars=(.40,), sill=0); C = [a, b]
            else: C = [arched(u, g, lo, spring - .2, hi, cols=(.5,), bars=(.22, .44, .66), sill=0)]
            m.wall(u - w/2 + .2, u + w/2 - .2, z0, top - .3, 0., [k.hole for k in C], bevel=.004, course=.40); [k.lay() for k in C]
            if door: m.boxes([(u, .05, lo + 2.95)], (g + .3, .12, .26), tone=t, bevel=.01)
        if balcony: balc(u, w + .5, z0 - .02)
    return H.Cell(p, lay)


def balc(u, w, z, out=.95, high=1.12):
    """A stone balcony with a pierced front."""
    t = m.TRIM*.99; m.boxes([(u, out/2, z - .15)], (w, out + .02, .28), tone=t, bevel=.02); m.boxes([(u, out/2 - .06, z - .36)], (w - .5, out - .22, .16), tone=t*.95, bevel=.02)
    m.boxes([(u - w*.32, .28, z - .68), (u + w*.32, .28, z - .68)], (.30, .60, .52), tone=t*.95, bevel=.04)
    for s in (-1, 1): m.boxes([(u + s*(w/2 - .10), out/2, z + high/2)], (.16, out - .02, high - .02), tone=t, bevel=.012); m.boxes([(u + s*(w/2 - .11), out - .12, z + high/2)], (.24, .24, high), tone=t*1.02, bevel=.012)
    m.boxes([(u, out - .12, z + high/2)], (.24, .20, high - .02), tone=t*1.02, bevel=.012); m.boxes([(u, out - .12, z + high - .02)], (w + .04, .30, .13), tone=t*1.03, bevel=.02); m.boxes([(u, out - .12, z + .06)], (w - .3, .16, .16), tone=t, bevel=.01)
    for s in (-1, 1):
        a, b = sorted((u + s*.12, u + s*(w/2 - .23))); n = max(2, round((b - a)/.30)); g = (b - a)/n; z0, z1 = z + .14, z + high - .085; h = (z1 - z0)/3; D = []
        for i in range(n):
            for j in range(3): x, y = a + (i + .5)*g, z0 + (j + .5)*h; D.append([(x - g*.33, y), (x, y - h*.36), (x + g*.33, y), (x, y + h*.36)])
        c.plate([(a, z0), (b, z0), (b, z1), (a, z1)], D, out - .17, out - .07, 0, tone=t, back=True, rim=False)


# --- cornices ------------------------------------------------------------------------------------------------------------------------------------------------
def wing_top(line, closed=False):
    """Small teeth, a row of upright flutes, a plate."""
    z = WING; t = m.TRIM; bh.along(line, [(-.03, z - 1.72), (.07, z - 1.72), (.07, z - 1.62), (.05, z - 1.60), (.05, z - 1.28), (.16, z - 1.24), (.16, z - 1.14), (.13, z - 1.12), (.13, z - .42), (.42, z - .34), (.42, z - .27), (.50, z - .20), (.50, z - .05), (.44, z), (-.35, z + .02), (-.36, z - .5)], closed)
    P.dentils(line, .04, .14, z - 1.56, z - 1.30, .15, .30, closed, t*1.02); P.dentils(line, .10, .34, z - 1.06, z - .40, .24, .43, closed, t*1.02)


def tall_top(line, closed=True):
    """A band of teeth, then deep brackets in three steps that carry the plate: the crown of the building."""
    z = TALL; t = m.TRIM; bh.along(line, [(-.03, z - 2.42), (.08, z - 2.42), (.08, z - 2.30), (.05, z - 2.28), (.05, z - 1.92), (.18, z - 1.86), (.18, z - 1.74), (.10, z - 1.70), (.10, z - .66), (.95, z - .60), (.95, z - .52), (1.02, z - .46), (1.02, z - .20), (1.12, z - .12), (1.12, z - .02), (1.06, z), (-.5, z + .02), (-.51, z - .7)], closed)
    P.dentils(line, .04, .16, z - 2.24, z - 1.94, .17, .34, closed, t*1.02)
    for a, b, h0, h1, w in ((.06, .40, 1.62, 1.26, .34), (.06, .66, 1.27, .94, .46), (.06, .90, .95, .58, .58)): P.dentils(line, a, b, z - h0, z - h1, w, .98, closed, t*1.02)


# --- one street wall with four storeys ------------------------------------------------------------------------------------------------------------------------
def storeys(a, b, cells, socle=True, top=WING - 1.68, holes=()):
    bh.facade(a, b, SOCLE, top, cells, holes, course=.42, length=(.65, 1.25), bevel=.0025)
    if socle:
        L = bh.wide(a, b); low = [rect(q.mid, .95, .50, 1.50, bars=(), sill=0, wood=DARK*2, deep=.30) for q in cells if getattr(q, 'cellar', False)]
        with bh.tones(STONE*.80): bh.facade(a, b, FOOT, SOCLE, low, course=.52, length=(.9, 1.6), bevel=.0025)


def low(q, u): q.mid, q.cellar = u, True; return q
def column(u, ground='rect', head='rect', w=1.36):
    """Four windows over each other. ground, head: 'rect' or 'arch'."""
    g = ROWS['g']; h = ROWS['r4']; return [low(arched(u, w + .15, g[0] + .05, 5.05, 6.30, cols=(.33, .67), bars=(.55,), frame=.14) if ground == 'arch' else rect(u, w, *g), u), rect(u, w, *ROWS['r2']), rect(u, w, *ROWS['r3']), arched(u, w, *h) if head == 'arch' else rect(u, w, h[0], h[2] - .12)]


def tall_niche(u): return [low(arched(u, 1.75, 2.75, 5.0, 6.5, cols=(.33, .67), bars=(.55,), frame=.16), u), rect(u, w := 1.36, *ROWS['r2']), niche(u, 3.6, 10.05, 14.75, 17.35, 2.1)]


def coolers(a, b, us, share, zs=(7.6, 11.4, 15.2), side=1.22):
    """Boxes of air conditioners beside some of the windows, as in the photographs."""
    with P.side(a, b):
        for u in us:
            for z in zs:
                if bh.dice.random() < share: bh.cooler(u + side, z + bh.dice.uniform(-.1, .5))


def wings():
    for (a, b), s in ((FRONT_L, 1), (FRONT_R, -1)):
        L = b[0] - a[0]; mid = L/2 + s*-.2; C = []
        for u in (2.62, L - 3.25) if s > 0 else (1.75 , L - 2.3): C += [low(rect(u, 1.36, *ROWS['g']), u), rect(u, 1.36, *ROWS['r2']), rect(u, 1.36, *ROWS['r3']), arched(u, 1.36, *ROWS['r4'])]
        for u in (mid - 1.52, mid + 1.52): C += [arched(u, 1.45, 3.45, 4.75, 6.05, cols=(.33, .67), bars=(.60,), frame=.16), rect(u, 1.36, *ROWS['r2'])]
        C.append(niche(mid, 3.9, 10.05, 14.55, 17.2, 2.3)); storeys(a, b, C)
        coolers(a, b, [mid - 3.75, mid + 2.55], .9, (13.6, 15.9), 0.)
        with P.side(a, b): m.tube([(L - .62 if s > 0 else .62, .10, .1), (L - .62 if s > 0 else .62, .10, WING - 1.8)], .06, 8, 'HeroPaint', bh.STEEL*.8)
    for a, b, flip in ((*SIDE_R, False), (*SIDE_L, True)):
        L = bh.wide(a, b); f = (lambda u: L - u) if flip else (lambda u: u); N = [13. + 12.8*k for k in range(5)]; C = []
        for i, u in enumerate([5.6, N[0] - 4.4, *[n + s for n in N for s in (4.4, 8.4)][:-1], 73.4, 76.6]):
            C += column(f(u), 'arch' if i < 2 or i > 10 else 'rect', 'arch' if i < 4 or i > 7 else 'rect')
        for u in N: C += tall_niche(f(u))
        storeys(a, b, C); coolers(a, b, [f(u) for u in (5.6, 8.6, *[n + s for n in N for s in (4.4, 8.4)][:-1])], .34)
    a, b = BACK; L = bh.wide(a, b); storeys(a, b, [q for u in np.linspace(4., L - 4., 25) if abs(u - L/2) > 3. for q in column(float(u))])
    for a, b in (((IL, YF), (IL, YM)), ((IR, YM), (IR, YF))): storeys(a, b, [])
    court = [(CX1, CY0), (CX0, CY0), (CX0, CY1), (CX1, CY1)]
    for a, b in zip(court, court[1:] + court[:1]): L = bh.wide(a, b); n = round(L/4.2); bh.facade(a, b, FOOT, WING - .5, [q for u in (np.arange(n) + .5)*L/n for q in (rect(u, 1.36, *ROWS['g']), rect(u, 1.36, *ROWS['r2']), rect(u, 1.36, *ROWS['r3']), rect(u, 1.36, 14.95, 16.8))], course=.42, length=(.8, 1.4), bevel=.002)
    wing_top([(IL, YM + .02), (IL, YF), (XL, YF)][::-1] and [BR, BL, (XL, YF), (IL, YF), (IL, YM + .3)]); wing_top([(IR, YM + .3), (IR, YF), (XR, YF), BR])
    bh.along([(CX1, CY0), (CX0, CY0), (CX0, CY1), (CX1, CY1)], [(-.03, WING - .54), (.08, WING - .54), (.08, WING - .36), (.18, WING - .24), (.18, WING - .06), (-.4, WING - .03), (-.41, WING - .5)], True)
    t = np.array([.17, .175, .175]); o = WING - .06          # roofs of the wings behind the cornice
    for q in ([(XL + .2, YF + .2), (IL - .2, YF + .2), (IL - .2, YM + .1), (XL + .2, YM + .1)], [(IR + .2, YF + .2), (XR - .1, YF + .2), (XR + .1, YM + .1), (IR + .2, YM + .1)], [(XL + .2, YM + .1), (TX0 + .1, YM + .1), (TX0 + .1, TY - .1), (XL + .35, TY - .1)], [(TX1 - .1, YM + .1), (XR + .1, YM + .1), (XR + 1., TY - .1), (TX1 - .1, TY - .1)],
              [(XL + .35, TY - .1), (XR + 1., TY - .1), (XR + 1.1, CY0 - .1), (XL + .4, CY0 - .1)], [(XL + .4, CY0 - .1), (CX0 - .1, CY0 - .1), (CX0 - .1, CY1 + .1), (XL + .6, CY1 + .1)], [(CX1 + .1, CY0 - .1), (XR + 1.1, CY0 - .1), (XR + 2.5, CY1 + .1), (CX1 + .1, CY1 + .1)], [(XL + .6, CY1 + .1), (XR + 2.5, CY1 + .1), (BR[0] - .2, BR[1] - .2), (BL[0] + .2, BL[1] - .2)]): bodies.prism(q, o - .6, o, 'HeroRoof', t*bh.dice.uniform(.94, 1.05), below=True)
    for x, y in ((-44., 20.), (-45., 33.), (38., 14.), (40., 30.), (-20., 48.), (8., 48.)): bodies.box(x - 1.3, x + 1.3, y - .9, y + .9, o - .05, o + 1.5, 'HeroStone', STONE*.8); bodies.box(x - 1.45, x + 1.45, y - 1.05, y + 1.05, o + 1.5, o + 1.64, 'HeroRoof', t)


# --- the arches and the hall behind them ------------------------------------------------------------------------------------------------------------------------
def giant(x, grow=0.): return [tuple(q) for q in point(x, WIDE + 2*grow, FLOOR, SPRING, APEX + grow - SPRING, 18)]


def arches():
    a, b = (IL, YM), (IR, YM); H_ = [giant(x - IL) for x in ARCHES]; m_top = TALL - 2.4
    bh.facade(a, b, FLOOR, m_top, [], H_, course=.46, length=(.75, 1.4), bevel=.0025)
    with P.side(a, b):
        for x, p in zip(ARCHES, H_):
            u = x - IL; m.around(p, [(0, -THICK), (0, -.42), (-.16, -.42), (-.16, -.20), (0, -.20), (0, .03), (.30, .03), (.33, .0), (.36, -.03)], 0., tone=None, stone=1.3)
            for s in (-1, 1):           # thin columns at the edges, up to where the arch bends
                q = u + s*(WIDE/2 + .52); m.boxes([(q, .10, 3.35)], (.52, .34, .7), tone=m.TRIM, bevel=.03); m.turned(q, .10, [(.20, 3.7), (.20, 3.82), (.155, 3.9), (.15, 13.65), (.19, 13.72), (.19, 13.80), (.16, 13.86), (.27, 14.25), (.27, 14.32)], 12, False, tone=m.TRIM); m.boxes([(q, .12, 14.43)], (.64, .46, .22), tone=m.TRIM, bevel=.02)
        for i in range(6):         # the foot of each pier; round reliefs on the four inner ones
            u = AXIS + (i - 2.5)*BAY - IL; w = BAY - WIDE; lo, hi = max(.02, u - w/2 - .02), min(IR - IL - .02, u + w/2 + .02); m.boxes([((lo + hi)/2, .10, (3. - 1.)/2)], (hi - lo, .42, 4.), tone=m.TRIM*.96, bevel=.03)
            if 0 < i < 5: rosette(u, 12.95, .80); m.boxes([(u - .8, .32, 3.1), (u + .8, .32, 3.1)], (.22, .20, .16), 'HeroPaint', DARK*3, .01)
        bh.signs('AZƏRBAYCAN DÖVLƏT DƏMİR YOLU', AXIS - IL - 10.8, AXIS - IL + 10.8, 21.95, .86, 0., out=.12, weight=.17, tone=STONE*.92, mat='HeroStone')
    # beside the arches, over the roofs of the wings
    for p, q, us in (((TX0, YM), (IL, YM), (4.6, 5.95)), ((IR, YM), (TX1, YM), (.80, 2.15))): bh.facade(p, q, WING - .45, m_top, [arched(u, .80, 21.15, 21.8, 22.65, bars=(.5,), sill=.05) for u in us], course=.46, length=(.75, 1.4), bevel=.0025)
    for p, q in (((TX1, YM), (TX1, TY)), ((TX1, TY), (TX0, TY)), ((TX0, TY), (TX0, YM))): L = bh.wide(p, q); n = round(L/5.); bh.facade(p, q, WING - .45, m_top, [arched(float(u), .9, 20.9, 21.7, 22.6, sill=.05) for u in (np.arange(n) + .5)*L/n], course=.46, length=(.75, 1.4), bevel=.0025)
    tall_top([(TX0, YM), (TX1, YM), (TX1, TY), (TX0, TY)])
    bodies.prism([(TX0 + .3, YM + .3), (TX1 - .3, YM + .3), (TX1 - .3, TY - .3), (TX0 + .3, TY - .3)], TALL - .5, TALL - .08, 'HeroRoof', (.17, .175, .175), below=True)
    # inside: back of the arches, ends, back wall, ceiling, floor
    yi = YM + THICK; bh.facade((IR, yi), (IL, yi), FLOOR, HALL, [], [giant(IR - x) for x in ARCHES], course=.46, length=(.9, 1.5), bevel=.002)
    for p, q in (((IL, yi), (IL, YB)), ((IR, YB), (IR, yi))): L = bh.wide(p, q); bh.facade(p, q, FLOOR, HALL, [rect(L/2, 1.3, *z) for z in ((3.6, 5.6), (7.5, 9.4), (11.4, 13.4), (15.1, 17.0), (19.0, 20.6))], course=.46, length=(.8, 1.4), bevel=.0025)
    hall()
    P.deck([(IL, YM + .05), (IR, YM + .05), (IR, YB + .1), (IL, YB + .1)], HALL, STONE*1.05, up=False, step=2.); bh.floor(IL, IR, YM - .05, YB + .1, FLOOR, GRANITE*1.35, size=1.2)


def hall():
    """The back wall of the hall: five niches with tall windows behind the middle, plain windows at both ends, glass doors below."""
    a, b = (IL, YB), (IR, YB); q = lambda x: x - IL; C = []; small = lambda x, z0=19.35, z1=20.85: rect(q(x), .92, z0, z1, sill=.05)
    for k in range(-2, 3): C.append(niche(q(AXIS + k*BAY/2), 3.5, 11.1, 14.6, 17.0, 1.5, door=False))
    for k in range(-5, 6):
        x = AXIS + k*BAY/4 + (0.); C.append(rect(q(x), 1.32, 7.5, 9.5)); C.append(door(q(x)) if abs(k) in (0, 2, 4) or True else None)
    for k in range(-2, 3): C += [small(AXIS + k*BAY/2 - .68), small(AXIS + k*BAY/2 + .68)]
    for s in (-1, 1):
        for d in (18.3, 21.6, 25.3): C += [rect(q(AXIS + s*d), 1.36, *z) for z in ((3.5, 5.6), (7.5, 9.5), (11.5, 13.55), (15.1, 17.05))] + [small(AXIS + s*d)]
    blind = [AXIS + s*(k + .5)*BAY/2 for k in (0, 1) for s in (-1, 1)]; H_ = [[tuple(p) for p in point(q(x), 1.15, 11.2, 13.2, .85, 6)] for x in blind]
    bh.facade(a, b, FLOOR, HALL, C, H_, course=.46, length=(.75, 1.4), bevel=.0025)
    with P.side(a, b):
        for p in H_: m.around(p, [(0, -.22), (0, .02), (.12, .02), (.14, -.03)], 0., skip_foot=False, tone=m.TRIM, stone=9.); m.flat([tuple(x) for x in m.grow(p, .03)], -.215, tone=m.TRIM*.95)


def door(u):
    """Tall glass doors of dark wood, from the floor up."""
    wood = np.array([.13, .085, .055]); p = m.rect(u, 1.62, FLOOR + .06, 5.35)
    def lay(): bh.reveal(p, m.TRIM, .16, .05, .34); m.window(p, -.34, (.5,), (.62,), .09, .08, wood, None, .07)
    return H.Cell(p, lay)


def rosette(u, z, r):
    """A round relief: twelve-pointed star in a ring."""
    t = m.TRIM; n = 40; L = lambda R, k=n: [(u + R*cos(tau*i/k), z + R*sin(tau*i/k)) for i in range(k)]; m.solid(L(r), -.02, .035, tone=t*.93, bevel=.008); m.around(L(r*.86), [(0, .03), (.01, .085), (r*.12, .085), (r*.14, .03)], 0., skip_foot=False, tone=t, stone=9.)
    for k in range(3): m.solid([(u + r*.80*sin(pi*k/6 + pi*i/2), z + r*.80*cos(pi*k/6 + pi*i/2)) for i in range(4)][::-1], .02, .075 + .012*k, tone=t*(1.02 - .03*k), bevel=.008)          # three squares over each other: a star of twelve points
    m.solid(L(r*.42), .06, .125, tone=t*.95, bevel=.01); m.solid([(u + r*.34*sin(tau*i/6), z + r*.34*cos(tau*i/6)) for i in range(6)][::-1], .08, .155, tone=t, bevel=.012)


# --- the fan on the roof ------------------------------------------------------------------------------------------------------------------------------------------
def fan():
    y = YM - .35; t = STONE; z = TALL - .10
    for x0, x1, a, b, d in ((-10.6, 10.6, z, z + .72, 1.5), (-8.7, 8.7, z + .72, z + 1.35, 1.3)): n = 10; e = np.linspace(x0, x1, n + 1); bodies.box(AXIS + e[:-1] + .003, AXIS + e[1:] - .003, y, y + d, a, b, 'HeroStone', t*bh.dice.uniform(.94, 1.05, n)[:, None])
    bodies.box(AXIS - 8.9, AXIS + 8.9, y - .12, y + 1.4, z + 1.35, z + 1.55, 'HeroStone', t*1.03); base = z + 1.55
    # petals from the middle outwards, each lower and a little further back
    top = [3.55, 3.05, 2.65, 2.2, 1.75, 1.25]; e = [0, 1.35, 2.65, 3.95, 5.2, 6.35, 7.4]
    for i, h in enumerate(top):
        for s in ((1,) if i == 0 else (-1, 1)):
            u0, u1 = (-e[1], e[1]) if i == 0 else (e[i] - .10, e[i + 1]); r = (u1 - u0)/2; mid = (u0 + u1)/2; k = np.linspace(0, pi, 15); lean = 0 if i == 0 else .10*i
            L = [(u0 - lean*.6*(i > 0), 0), (u1 - lean*.6*(i > 0), 0)] + [(mid + r*cos(a) + (lean*.15), h - r*.62 + r*.62*sin(a)) for a in k]
            L = [(AXIS + s*a, base + b_) for a, b_ in L]; d = .05*i; bodies.upright(L, (0, y + .10 + d), 0., 0., .95 - 2*d, 'HeroStone', t*bh.dice.uniform(.96, 1.05))
            for f in (.35, .68) if i else (): x = AXIS + s*(u0 + (u1 - u0)*f); bodies.box(x - .05, x + .05, y + .055 + d, y + .13 + d, base + .1, base + h*.80, 'HeroStone', t*1.05)
    with m.at(0, y + .10): rosette(AXIS, base + 2.1, 1.05)
    x, yy, foot, h = AXIS, y + .6, base + 3.4, 4.2; m.tube([(x, -yy, foot), (x, -yy, foot + h)], .045, 8, 'HeroPaint', (.55, .55, .56)); flag(x, yy, foot + h - 1.25)


def flag(x, y, z):
    """A small flag that hangs to the right in light wind: three stripes."""
    k = np.linspace(0, 1, 15); X = x + .05 + 2.1*k; Y = y + .16*np.sin(k*7.)*k; D = -.55*k**1.6
    for i, tone in enumerate(((.02, .20, .07), (.55, .02, .03), (.0, .23, .50))):
        for a in range(14): p = lambda j, d, h: (X[j], Y[j] + d, z + D[j] + h); h0, h1 = i*.40, (i + 1)*.40; bodies.hexa([[p(a, -.012, h0), p(a + 1, -.012, h0), p(a + 1, .012, h0), p(a, .012, h0), p(a, -.012, h1), p(a + 1, -.012, h1), p(a + 1, .012, h1), p(a, .012, h1)]], 'HeroPaint', tone)


# --- steps, terrace, lamps, what stands behind ----------------------------------------------------------------------------------------------------------------------
SX0, SX1 = AXIS - 16.3, AXIS + 16.3
def steps():
    bh.floor(IL, IR, YM - 1.17, YM - .05, FLOOR, GRANITE*1.3, size=1.2); bh.flight(SX0, SX1, -22.6, YM - 1.24, 0., FLOOR, 10, GRANITE*1.15, foot=FOOT)
    for a, b in (((IL, YM - 1.25), (SX0, YM - 1.25)), ((SX1, YM - 1.25), (IR, YM - 1.25))): bh.facade(a, b, FOOT, FLOOR - .02, course=.5, length=(.9, 1.5), bevel=.003); bh.along([a, b], [(-.3, FLOOR - .14), (.08, FLOOR - .14), (.08, FLOOR + .01), (-.3, FLOOR + .012)])
    for s in (-1, 1):
        x, y = AXIS + s*17.55, -21.35; t = STONE*.95; bodies.box(x - 1.25, x + 1.25, y - 1.25, y + 1.9, FOOT, 2.7, 'HeroStone', t); bodies.box(x - 1.38, x + 1.38, y - 1.38, y + 1.92, 2.7, 2.95, 'HeroStone', t*1.05); lamp(x, y, 2.95)


def lamp(x, y, z):
    """A cast lamp post with four arms and five globes."""
    dark = np.array([.035, .04, .038])
    with m.at(x, y):
        P.turned(0, 0, [(.42, z), (.42, z + .18), (.30, z + .26), (.34, z + .62), (.22, z + .80), (.15, z + 1.0), (.12, z + 3.7), (.19, z + 3.8), (.19, z + 3.95), (.10, z + 4.1), (.09, z + 4.7), (.16, z + 4.8)], 14, False, 'HeroPaint', dark)
        for i in range(4):
            a = tau*(i + .5)/4; r = .95; X = lambda q, h: (q*cos(a), q*sin(a), z + h); m.tube([X(.1, 3.85), X(.4, 3.65), X(.75, 3.72), X(r, 4.0), X(r, 4.16)], .038, 7, 'HeroPaint', dark); globe(r*cos(a), r*sin(a), z + 4.34, .20)
        globe(0, 0, z + 5.02, .24)


def globe(u, d, z, r):
    k = np.linspace(-pi/2, pi/2, 9); P.turned(u, d, [(max(.001, r*cos(a)), z + r*sin(a)) for a in k[1:-1]], 14, False, 'HeroLamp', np.array([.92, .90, .84]))


def cores():
    """Dark closed bodies inside, so that no look goes through the house."""
    q = dict(mat='HeroStone', tone=DARK); e = 1.15
    for x0, x1, y0, y1, z1 in ((XL + e, IL - e, YF + e, 6.2, WING - .8), (IR + e, XR - e, YF + e, 6.2, WING - .8), (IL - 1.1, IR + 1.1, YB + e, 6.2, WING - .8), (TX0 + e, TX1 - e, YB + e, TY - e, TALL - .7), (XL + e + .3, CX0 - e, 6., CY1 + 1., WING - .8), (CX1 + e, XR + .1, 6., CY1 + 1., WING - .8), (XL + e + .6, XR + 1.2, CY1 + e, BR[1] - e, WING - .8)): bodies.box(x0, x1, y0, y1, FOOT, z1, **q)
    bodies.box(TX0 + e, IL - e - .1, YM + e, YB + 2, 15., TALL - .7, **q); bodies.box(IR + e + .1, TX1 - e, YM + e, YB + 2, 15., TALL - .7, **q)


PARTS = dict(wings=wings, arches=arches, fan=fan, steps=steps, cores=cores)


def hull():
    h = m.hull_box; h(XL, IL, YF, CY0, FOOT, WING); h(IR, XR, YF, CY0, FOOT, WING); h(IL, IR, YB, CY0, FOOT, WING); m.hull_prism([(XL, CY0), (CX0, CY0), (CX0, CY1), (BL[0], CY1)], FOOT, WING); m.hull_prism([(CX1, CY0), (XR + 1., CY0), (BR[0] - .7, CY1), (CX1, CY1)], FOOT, WING); m.hull_prism([(BL[0], CY1), (BR[0] - .7, CY1), BR, BL], FOOT, WING)
    h(TX0, TX1, YM, TY, HALL, TALL); h(IL, IR, YM - 1.25, YB, FOOT, FLOOR); m.hull_ramp(SX0, SX1, -22.6, YM - 1.24, FOOT, .1, FLOOR, 'y'); h(AXIS - 7.4, AXIS + 7.4, YM - .35, YM + 1., TALL - .2, TALL + 3.5)
    for i in range(6): x = AXIS + (i - 2.5)*BAY; w = (BAY - WIDE)/2; h(max(IL, x - w), min(IR, x + w), YM, YM + THICK, FLOOR - .5, HALL)
    for s in (-1, 1): x = AXIS + s*17.55; h(x - 1.38, x + 1.38, -22.73, -19.43, FOOT, 2.95); h(x - .3, x + .3, -21.65, -21.05, 2., 8.)
