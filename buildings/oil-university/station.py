"""The house of the 1930s in its new coat: the long side to the station square, the round of bays behind it, the tower at the corner of the avenue. Pale plaster in large fields, grey pilasters, hoods."""
import numpy as np
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c
from shape import *
DARK, SOME = list(range(0, 10)), list(range(0, 12)) + [16, 20]
MAT = 'HeroPlaster'; L0 = b.wide(A, K1)


def wall(p, q, z0, z1, cells=(), drips=(), tone=None, course=1.22, length=(1.5, 2.5), holes=()):
    """Plaster in large fields with fine joints, between two corners of the outline."""
    L = b.wide(p, q); f = np.ones(3) if tone is None else np.asarray(tone)/CREAM; low = lambda x: min(k[1] for k in x.hole); cells = [x for x in cells if low(x) < z1 - 1e-6 and max(k[1] for k in x.hole) > z0 + 1e-6]
    with P.side(p, q):
        m.wall(0, L, z0, z1, 0., [x.hole for x in cells] + list(holes), list(drips), mat=MAT, bevel=.006, course=course, length=length, tint=f)
        for x in cells:
            if low(x) >= z0 - 1e-6: x.lay()


def pane(u, w, z, frame=None, cols=(.34, .66), bars=(.62,), deep=.26, kind=DARK, hole=None, wood=BROWN):
    """A window without a sill, brown frame, deep in the wall."""
    p = hole or H.rect(u, w, *z); t = CREAM if frame is None else frame
    def lay():
        m.around(m.grow(p, -.003), [(0, -deep - .10), (0, .003), (.007, .003), (.03, .003), (.034, -.03)], 0., mat=MAT, skip_foot=False, tone=t*.95, stone=9.); m.flat([tuple(x) for x in m.grow(p, .03)], -deep - .095, 'HeroStone', b.DARK)
        m.window(p, -deep, cols, bars, .055, .055, wood*H.dice.uniform(.9, 1.1), kind, .06)
    return H.Cell(p, lay)


def gate(u, w=3.0, z0=-1.2, z1=2.35, tone=BEIGE):
    """The gate to the yard: two leaves of grey sheet iron."""
    p = H.rect(u, w, z0, z1); t = np.array([.085, .095, .105])
    def lay():
        b.reveal(p, tone*.8, .05, .006, .30); m.flat([tuple(x) for x in m.grow(p, .02)], -.39, 'HeroStone', b.DARK); m.box(u - w/2, u + w/2, -.4, .10, -3., z0, tone=STONE*.5, bevel=.015)
        for s in (-1, 1):
            x = u + s*w/4; m.box(x - w/4 + .01, x + w/4 - .01, -.30, -.25, z0 + .06, z1 - .03, mat='HeroPaint', tone=t, bevel=.006); m.boxes([(x + k*.33, -.24, (z0 + z1)/2) for k in (-2, -1, 0, 1, 2)], (.03, .03, z1 - z0 - .3), mat='HeroPaint', tone=t*1.15, bevel=.004)
    return H.Cell(p, lay)


def post(u0, u1, z0, z1, out, tone=GREY, back=-.02):
    """A flat pilaster of plaster fields one on the other."""
    n = max(1, round((z1 - z0)/1.22)); z = np.linspace(z0, z1, n + 1)
    for i in range(n): m.box(u0, u1, back, out, z[i] + .004*(i > 0), z[i + 1] - .004*(i < n - 1), mat=MAT, tone=tone*b.dice.uniform(.93, 1.05), bevel=.012)


def slope(u0, u1, z0, z1, out):
    """The slanting underside of a hood."""
    H.side_view([(-.03, z0), (.03, z0), (out - .01, z1), (-.03, z1)], u0, u1, GREY*.62, MAT)


def bay(u, hooded, door=False):
    """What stands before the wall at one bay; the windows are cut into the wall by `cells`."""
    w5, w3 = W5/2, W3/2
    for s in (-1, 1): a, e = sorted((u + s*(w5 + .005), u + s*(w5 + PIL))); post(a, e, BELT[1] - .03, SOFFIT + .02, OUT)
    lo = HOOD[1] if hooded else PLINTH - .02
    for s in (-1, 1): a, e = sorted((u + s*(w3 + .005), u + s*(w3 + PIL))); post(a, e, lo, R3[1] + .02, OUT)
    post(u - w3 - PIL, u + w3 + PIL, R3[1] + .02, LINTEL, OUT)
    if hooded:
        o = OUT + .05; post(u - w3 - PIL - .03, u + w3 + PIL + .03, *HOOD, o); slope(u - w3 + .002, u + w3 - .002, R2[1] + .04, HOOD[0] + .004, o)
        for s in (-1, 1): a, e = sorted((u + s*(w3 + .005), u + s*(w3 + PIL + .03))); post(a, e, PLINTH - .02, HOOD[0], o)


def cells(u, door=False):
    q = [pane(u, W5, R5), pane(u, W5, R4), pane(u, W3, R3), pane(u, W3, R2, bars=(.60,))]
    return q + ([] if door else [pane(u, W3, R1, bars=(.68,))])


DRY = [(0, 99, SOFFIT, .16, 1.0), (0, 99, BELT[0], .24, 1.2)]
def side(p, q, bays, extra=(), lead=None, plinth=True):
    """One straight piece of the front. bays: (u, hooded). lead: places of rain pipes."""
    L = b.wide(p, q); C = [x for u, _ in bays for x in cells(u)] + list(extra); drips = [(0, L, z, s, r) for _, _, z, s, r in DRY]
    for z0, z1 in ((-3., PLINTH), (PLINTH, BELT[0] + .05), (BELT[0] + .05, SOFFIT + .3)): wall(p, q, z0, z1, C, drips)
    with P.side(p, q):
        for u, h in bays: bay(u, h)
        for u in lead or (): pipe(u)


def pipe(u):
    t = GREY*.9; m.tube([(u, .10, SOFFIT + .05), (u, .10, BELT[1] + .35), (u, .30, BELT[1] + .10), (u, .30, BELT[0] - .02), (u, .10, BELT[0] - .35), (u, .10, PLINTH + .25)], .055, 8, 'HeroPaint', t)
    for z in np.arange(1.6, SOFFIT, 2.35):
        if not BELT[0] - .6 < z < BELT[1] + .6: m.boxes([(u, .05, z)], (.15, .13, .035), mat='HeroPaint', tone=t*.8, bevel=.004)


def spread(L, n, pitch): return [L/2 + pitch*(i - (n - 1)/2) for i in range(n)]


CHAIN = [E1, J4, J3, J2, J1, K5, K4, K3, K2, K1, C1, C2, C3, C4]
GATE = (3.14, 3.10, .03, 3.55)                    # the way for carts into the yard, between K5 and K4: middle, width, foot, top
def carts():
    u, w, z0, z1 = GATE; side(K5, K4, [], [pane(u, W5, R5), pane(u, W5, R4), pane(u, W3, R3), pane(u, W3, R2, bars=(.60,)), gate(u, w, z0, z1, CREAM)])
    with P.side(K5, K4):
        for s in (-1, 1): a, e = sorted((u + s*(W5/2 + .005), u + s*(W5/2 + PIL))); post(a, e, BELT[1] - .03, SOFFIT + .02, OUT)
        post(u - w/2 - .5, u + w/2 + .5, z1 + .02, z1 + .55, OUT)
        for s in (-1, 1): a, e = sorted((u + s*(w/2 + .005), u + s*(w/2 + .5))); post(a, e, PLINTH - .02, z1 + .02, OUT)


def front():
    """From the avenue corner round to the back: the measured pieces first, then those no photograph shows, in the same dress."""
    b13 = [(L0 - (DOOR + PITCH*i), i in HOODED) for i in range(12, -1, -1)]; door = b13[-1][0]; sw = L0 - WIDE; end = L0 - 2.05; w = 4.95
    C = [x for u, _ in b13[:-1] for x in cells(u)] + cells(door, True) + [pane(sw, w, R4, cols=tuple((i + 1)/6 for i in range(5))), pane(sw - .05, 2.30, R5), way_in(door)] + [pane(L0 - s, 1.0, (.74, 1.83), cols=(.5,), bars=(), deep=.16) for s in (7.20, 5.50, 3.72)]
    for z0, z1 in ((-3., PLINTH), (PLINTH, BELT[0] + .05), (BELT[0] + .05, SOFFIT + .3)): wall(K1, C1, z0, z1, C, DRY)
    with P.side(K1, C1):
        for u, h in b13: bay(u, h)
        for s in (-1, 1):
            a, e = sorted((sw + s*w/2, sw + s*(w/2 + PIL))); post(a, e, BELT[1] - .03, SOFFIT + .02, OUT); post(a, e, HOOD[0] + .75, 12.98, OUT); post(*((a - .03, e) if s < 0 else (a, e + .03)), PLINTH - .02, HOOD[0], OUT + .05)
        post(sw - w/2 - PIL, sw + w/2 + PIL, 12.98, 13.42, OUT); post(sw - w/2 - PIL - .03, sw + w/2 + PIL + .03, HOOD[0], HOOD[0] + .75, OUT + .05); slope(sw - w/2 + .002, sw + w/2 - .002, 7.92, HOOD[0] + .004, OUT + .05)
        for i in (0, 2, 4, 6, 8, 10): pipe((b13[i][0] + b13[i + 1][0])/2)
        pipe(L0 - (DOOR + WIDE + w/2)/2 - .1)
        m.box(door - 2.25, door + 2.25, -.02, .85, 3.92, 4.36, mat=MAT, tone=CANOPY, bevel=.02)                                   # the slab over the door
        for i, (t, z, h) in enumerate((('AZƏRBAYCAN DÖVLƏT', 5.40, .30), ('NEFT VƏ SƏNAYE', 4.92, .30), ('UNİVERSİTETİ', 4.44, .30))): b.signs(t, sw + .1 - (1.62, 1.28, 1.02)[i], sw + .1 + (1.62, 1.28, 1.02)[i], z, h, .002, .05, .20, BROWN*1.4, 'HeroPaint')
    n = lambda p, q, k, pitch, off=(): side(p, q, [(u, i not in off) for i, u in enumerate(spread(b.wide(p, q), k, pitch))], lead=[u + pitch/2 for u in spread(b.wide(p, q), k, pitch)[1:-1:2]])
    L = b.wide(K2, K1); us = [L - 3.40 - 3.95*i for i in range(6, -1, -1)]; side(K2, K1, [(u, h) for u, h in zip(us, (True, False, True, True, True, False, True))], lead=[(us[i] + us[i + 1])/2 for i in (0, 2, 4)])
    n(K3, K2, 4, 4.35, (1, 2)); n(K4, K3, 4, 4.35, (1, 2)); carts(); side(J1, K5, []); n(J2, J1, 3, 4.30, (1,)); side(J3, J2, []); n(J4, J3, 8, 4.10, (2, 5))
    tower()
    k = [q for q in CHAIN[1:]]                                                                      # belt, cornice and plinth run round all of it
    b.along(k, [(-.02, BELT[0]), (.10, BELT[0]), (.10, BELT[0] + .10), (.17, BELT[0] + .13), (.17, BELT[0] + .24), (.36, BELT[0] + .27), (.36, BELT[0] + .42), (-.02, BELT[1] + .02)], tone=CREAM, mat=MAT, wet=.18, stone=2.4)
    b.along(k, [(-.02, SOFFIT), (.42, SOFFIT), (.42, SOFFIT + .52), (.36, SOFFIT + .56), (.36, SOFFIT + .62), (.28, SOFFIT + .66), (.28, SOFFIT + 1.22), (.38, SOFFIT + 1.28), (.38, SOFFIT + 1.42), (.10, SOFFIT + 1.46), (.10, TOP - .10), (.15, TOP - .08), (.15, TOP), (-.50, TOP + .01), (-.50, SOFFIT)], tone=CREAM, mat=MAT, wet=.20, stone=2.4)
    s = OUT + .10; on = lambda s: tuple(np.array(K5) + (np.array(K4) - K5)/b.wide(K5, K4)*s); ga, ge = on(GATE[0] - GATE[1]/2 - .02), on(GATE[0] + GATE[1]/2 + .02); t = PLINTHSTONE; cut = lambda o: [(-.02, -3.), (o, -3.), (o, PLINTH - .02), (o - .02, PLINTH), (-.02, PLINTH)]
    door_s = DOOR; b.along([*CHAIN[1:6], ga], cut(s), tone=t, mat='HeroStone', stone=1.3); b.along([ge, *CHAIN[6:10], st(door_s + W3/2 + .02)], cut(s), tone=t, mat='HeroStone', stone=1.3); b.along([st(door_s - W3/2 - .02), st(2.75)], cut(s), tone=t, mat='HeroStone', stone=1.3); b.along([st(2.76), C1, C2, C3, C4], cut(.07), tone=t, mat='HeroStone', stone=1.3)
    letters()


def way_in(u):
    """The door of the university: two dark leaves with a tall pointed light in each, a stepped grey frame."""
    w, h = 1.92, 3.17; p = H.rect(u, w, PLINTH*0 + .02, h)
    def lay():
        for i, (o, d) in enumerate(((0, -.34), (.13, -.22), (.26, -.10))): q = H.rect(u, w - .52 + 2*o, .02, h - .26 + o); m.around(m.grow(q, -.003), [(0, d - .13), (0, d), (.135, d)], 0., mat='HeroStone', skip_foot=True, tone=GREY*(.75 + .1*i), stone=9.)
        m.flat([tuple(x) for x in m.grow(p, .02)], -.60, 'HeroStone', b.DARK); k = w - .52
        for s in (-1, 1):
            x = u + s*k/4; m.box(x - k/4 + .004, x + k/4 - .004, -.50, -.42, .03, h - .27, mat='HeroWood', tone=np.array([.050, .054, .064]), bevel=.008)
            m.solid([(u + s*.09, 1.55), (u + s*.09, .50), (u + s*.40, 1.55), (u + s*.09, 2.60)][::s], -.43, -.405, 'HeroPaint', np.array([.50, .50, .51]), .006); m.boxes([(u + s*.05, -.39, 1.15)], (.03, .05, .45), mat='HeroPaint', tone=(.35, .35, .35), bevel=.006)
        m.box(u - w/2, u + w/2, -.6, .42, -3., .02, mat='HeroStone', tone=PLINTHSTONE*1.25, bevel=.01)
    return H.Cell(H.rect(u, w, .02, h), lay)


def tower():
    """The slanted corner: a round window, a door with a three-cornered balcony, a tall blind field; the narrow side to the avenue has the high window of the stairs."""
    lo = 2; dr = lambda L: [(0, L, z, s, r) for _, _, z, s, r in DRY]
    for p, q, slant in ((C1, C2, True), (C2, C3, False), (C3, C4, True)):
        L = b.wide(p, q); u = L/2; two = dict(cols=(.5,), bars=(.5,))
        if slant:
            up = [pane(u, 1.42, R5, **two), pane(u, 1.42, R4, **two)]; low = [pane(u, 0, 0, hole=m.disc(u, 11.53, .68, 28), cols=(.5,), bars=(.5,), deep=.20), pane(u, 1.32, (7.42, 10.17), cols=(.5,), bars=(.74,))]; blind = H.rect(u, 1.30, .78, 5.40)
            def niche(q=blind): m.around(m.grow(q, -.003), [(0, -.14), (0, .003), (.02, .003), (.024, -.02)], 0., mat=MAT, skip_foot=False, tone=CREAM*.96, stone=9.); m.flat(q, -.135, MAT, CREAM*.97)
            low.append(H.Cell(blind, niche))
        else: up = [pane(u, 2.15, R5, cols=(.25, .5, .75), bars=(.5,)), pane(u, 1.92, R4, cols=(.33, .67), bars=(.5,))]; low = [pane(u, 1.84, (7.54, 12.50), cols=(.33, .67), bars=(.26, .5, .75)), pane(u, 1.84, (3.36, 5.60), cols=(.33, .67), bars=(.5,))]
        wall(p, q, -3., PLINTH, (), dr(L)); wall(p, q, PLINTH, BELT[0] + .05, low, dr(L)); wall(p, q, BELT[0] + .05, SOFFIT + .3, up, dr(L))
        with P.side(p, q):
            if slant:
                m.solid([(u - 1.55, 6.98), (u + 1.55, 6.98), (u + 1.55, 7.02), (u - 1.55, 7.02)], 0, .01, MAT, CREAM); balcony(u)
                for s in (-1, 1): m.box(*sorted((u + s*.66, u + s*.95)), -.02, .05, 7.40, 10.20, mat=MAT, tone=CREAM*1.03, bevel=.01)
                m.box(u - .95, u + .95, -.02, .05, 10.20, 10.47, mat=MAT, tone=CREAM*1.03, bevel=.01)
            else:
                for z in (7.54, 3.36): m.box(u - 1.0, u + 1.0, -.02, .07, z - .10, z - .01, mat=MAT, tone=CREAM, bevel=.01)
    n = np.array([D1[1] - C4[1], C4[0] - D1[0]]); n /= np.linalg.norm(n); z = SOFFIT + .3; m.put(MAT, [(C4[0], -C4[1], z), (D1[0], -D1[1], z), (C4[0], -C4[1], 23.12)], [(n[0], -n[1], 0)]*3, [[0, 1, 2]], np.array([(0, 0), (9.3, 0), (0, 1.2)])/m.TILE, CREAM)
    wall(C4, D1, 18.8, SOFFIT + .3); wall(D1, D2, 18.8, 21.6, [b.win(2.6, 1.9, 19.55, 21.1, b.WHITE, SOME, cols=(.25, .5, .75), bars=(.5,))])


def balcony(u):
    w, o = 1.55, .95; z0, z1 = 7.02, 7.38; t = CREAM*1.02; p = [(u - w, 0.), (u + w, 0.), (u, o)]; q = [(u - w*.86, 0.), (u + w*.86, 0.), (u, o*.80)]
    up = lambda pts, z, n: m.put(MAT, [(x, d, z) for x, d in pts], [(0, 0, n)]*3, [[0, 1, 2]], [(x/m.TILE, d/m.TILE) for x, d in pts], t*(.72 if n > 0 else .8)); up(p, z1, 1.); up(q, z0, -1.)
    for (a, e), (f, g) in (((p[0], p[2]), (q[0], q[2])), ((p[2], p[1]), (q[2], q[1]))):
        n = np.array([-(e[1] - a[1]), e[0] - a[0]]); n = n/np.linalg.norm(n); n = n if n[1] > 0 else -n
        for lo, hi, zl, zh, k in ((f, a, z0, z0 + .20, -.4), (a, a, z0 + .20, z1, 0.)): e0, e1 = (g, e) if k else (e, e); m.put(MAT, [(*lo, zl), (*e0, zl), (*e1, zh), (*hi, zh)], [(n[0], n[1], k)]*4, m.quads(1), np.array([(0, 0), (2, 0), (2, .3), (0, .3)])/m.TILE, t)
    iron = np.array([.030, .028, .027]); line = [(u - w + .07, .02), (u, o - .07), (u + w - .07, .02)]
    for h, r in ((.98, .020), (.12, .013), (.86, .010)): m.tube([(x, d, z1 + h) for x, d in line], r, 6, 'HeroPaint', iron)
    for (x0, d0), (x1, d1) in zip(line, line[1:]):
        for k in np.linspace(0, 1, 13)[:-1]: x, d = x0 + (x1 - x0)*k, d0 + (d1 - d0)*k; m.tube([(x, d, z1 - .01), (x, d, z1 + .98)], .011, 5, 'HeroPaint', iron)


def letters():
    """The name of the house stands on the roof edge."""
    s0, s1 = DOOR, DOOR + 10.75*PITCH; z = TOP + .30; t = np.array([.36, .37, .39])
    with P.side(K1, C1):
        a, e = L0 - s1, L0 - s0; b.signs(LETTERS, a, e, z, 1.06, -.26, .16, .17, t, 'HeroPaint')
        for h in (z - .04, z + .55): m.tube([(a, -.30, h), (e, -.30, h)], .022, 5, 'HeroPaint', t*.6)
        for u in np.linspace(a + .3, e - .3, 24): m.tube([(u, -.30, TOP - .1), (u, -.30, z + .55)], .020, 5, 'HeroPaint', t*.6)


def hull():
    h = m.hull_prism; k = [C4, C3, C2, C1]; h([(LEFT, C4[1]), C3, C2, C1, st(30), (-44.3, -30.), (-44.3, -65.4)], -3., TOP); h([st(29.9), K1, (-44.3, -1.1), (-44.3, -30.1)], -3., TOP); h([K1, K2, (-17.4, 16.3), (-44.3, -1.2)], -3., TOP); h([K2, K3, K4, K5, (-3.5, 16.3), (-17.5, 16.3)], -3., TOP)
    m.hull_box(-3.9, 11., 16.3, 44.0, -3., TOP); m.hull_box(11.05, 45.6, 22.5, 50.6, -3., TOP); m.hull_box(-44.3, -17.4, -36., -1.1, -3., 23.); m.hull_box(-44.3, -17.4, -1.2, 16.4, -3., 23.)
