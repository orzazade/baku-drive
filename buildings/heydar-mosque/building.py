"""Heydar Mosque: where everything stands. x from the axis of the mosque (-18 in the model), y to the back, z over the square."""
import numpy as np
from math import sin, cos, pi, tau, radians
import mason as m, mosque as q, girih, carve, finestone, folded
import parts as p
from parts import P, box, STONE

AXIS = -18.; ZT, ZC = 4.2, 16.9                                    # floor of the terrace, foot of the main cornice (its top 1.24 higher)
PF, MF, TF, BACK = -16.9, -21.2, -12.7, 19.7                       # fronts of the porch, the portal and the towers, back wall
HX, HY, HB = (20.0, 50.4), (-7.0, -2.4), 19.7                      # the small hall: sides, front of its porch and of its body, back
MIN = [(-16., -10.2), (16., -10.2), (-16., 15.8), (16., 15.8)]; DOME, HALL = (0., 2.8), (35.2, 8.6)
DEEP = -3.2


# --- the porch and the portal ------------------------------------------------------------------------------------------------------------------
def porch():
    zs, tip = 9.9, 14.5
    for s in (-1, 1):
        x = s*13.25; p.leg(x, PF + .653, 1.3, 1.3, ZT, zs - .6, ZC - 1.0, faces=(0, 1 if s > 0 else 3), base=.75)
        with m.at(x, PF + .65): q.stacked(1.3, 1.3, [(0, ZC - 1.0), (.05, ZC - .95), (.05, ZC - .85), (0, ZC - .80), (0, ZC)], col=P(1.02), top=False)
        with m.at(x, PF + .65): p.capital(1.3, 1.3, ZC - .95, 1.0, .20, 4)
        a, b = sorted((s*5.62, s*12.62))
        with m.at(0, PF): p.arch(a, b, zs - .6, tip, ZC, 1.1)
        with m.at(s*13.9, 0, s): e = sorted((s*(PF + 1.3), s*(TF + .1))); p.arch(e[0], e[1], zs - .6, 13.2, ZC, 1.1, field='stars', boss=False, ring=.42, narrow=.22, lobes=.28)
    roof(-13.8, 13.8, PF + .05, -7.5, ZC + 1.236); [ceiling(a_, b_, y_, -7.5, 15.2) for a_, b_, y_ in ((-13.6, -5.4, PF + 1.), (-5.4, 5.4, PF + 1.05), (5.4, 13.6, PF + 1.))]
    for s in (-1, 1): p.cornice([(s*x_, -y) for x_, y in (((5.6, PF), (13.9, PF), (13.9, TF)) if s > 0 else ((13.9, TF), (13.9, PF), (5.6, PF)))], ZC + .007); crest(s)


def crest(s):
    with m.at(0, PF): a, b = sorted((s*6.0, s*12.4)); q.crest(a, b, ZC + 1.20, -.50, -.22, .80, 1.05, P(1.02))
    with m.at(s*13.9, 0, s): a, b = sorted((s*(PF + 1.4), s*TF)); q.crest(a, b, ZC + 1.20, -.50, -.22, .80, 1.05, P(1.02))
    with m.at(s*13.25, PF + .60): q.stacked(1.15, 1.15, [(0, ZC + 1.2), (.06, ZC + 1.3), (.06, ZC + 1.5), (-.06, ZC + 1.6), (-.06, ZC + 2.35), (.05, ZC + 2.45), (.05, ZC + 2.62), (-.12, ZC + 2.75)], col=P(1.02)); q.bulb(0, 0, ZC + 2.72, 1.05, col=P(1.02))


def roof(x0, x1, y0, y1, z):
    with m.at(0, 0): m.slab(x0, x1, -y1, -y0, z, mat='HeroRoof', size=2.4, tint=.62)


def ceiling(x0, x1, y0, y1, z):
    with m.at(0, 0): m.slab(x0, x1, -y1, -y0, z, up=False, size=1.6, tint=.74)


def portal():
    """The tall frame of the door, 11.2 m wide and 20 m over the terrace, open to three sides."""
    H, W, zs, tip, top = 5.6, 1.35, 10.6, 16.0, 24.2
    for s in (-1, 1):                                                 # the two front piers on their pedestals
        x = s*(H - W/2); y = MF + W/2
        with m.at(x, y):
            q.stacked(2.1, 2.1, [(0, DEEP), (0, ZT + .95), (.10, ZT + 1.02), (.10, ZT + 1.16), (-.02, ZT + 1.30), (-.18, ZT + 1.52)], col=P(1.02))
            for f in range(4):
                with m.at((0, 1.05, 0, -1.05)[f], (-1.05, 0, 1.05, 0)[f], f): carve.plate(box(-.75, .75, ZT + .10, ZT + .88), [box(-.42, .42, ZT + .18, ZT + .80)], 0., .035, bevel=.01, tone=P(1.04)); p.strip(-.42, .42, ZT + .18, ZT + .80, .008, 'rose')
            q.shaft(q.bundle(1.36, 1.36, .30), [(1.10, ZT + 1.5), (1.10, ZT + 1.66), (1., ZT + 1.78), (1., zs - 1.45), (1.05, zs - 1.38), (1.05, zs - 1.25)], col=P(1.03), soft=.75, top=False); p.capital(1.30, 1.30, zs - 1.26, 1.26, .10, 4)
    with m.at(0, MF):
        A, sp = p.arch(-H, H, zs, tip, top - .9, W, field='none', lobes=.40, ring=.52, narrow=W - .15, high=4.9); ogee = q.offset(A, 1.06); ogee[len(ogee)//2, 1] += .22
        # from the arch outwards: a plain pointed band, the field of stars, plain stone with lamps, a band of leaves, a band of ovals
        n = len(ogee); q.band(q.offset(A, .70), ogee, .047, col=P(1.06)); p.bead(ogee, .0, .09, False); p.bead(q.offset(A, .70), 0., .06, False)
        a, zt = 3.45, 21.7; g = np.array([x for x in q.offset(A, 1.26) if abs(x[0]) < a]); f = np.concatenate([[(a, zt), (-a, zt)], [(-a, g[-1][1])], g[::-1], [(a, g[0][1])]]); C = girih.cells(f, 2.05, 'twelve', (0, 20.3), [box(-2.4, 2.4, 19.35, 20.45)]); girih.carve(C, .07, .042, .055, tone=P(1.03)); carve.edge(f, [(0, 0), (0, .07), (.04, .10), (.12, .10), (.12, 0)], 0., tone=P(1.03)); sign()
        for s in (-1, 1): a0, a1 = sorted((s*4.02, s*4.58)); b0, b1 = sorted((s*4.70, s*5.48)); p.strip(a0, a1, zs + .3, 22.86, .02, 'stem', True); p.strip(b0, b1, zs + .3, 23.95 - .06 - .78, .02, 'oval', True); [p.bead([(s*x, zs + .15), (s*x, z)], 0., .05, False, ends=True) for x, z in ((3.95, 22.28), (4.64, 22.98), (5.54, 23.8))]
        p.strip(-4.02, 4.02, 22.30, 22.86, .02, 'stem'); p.strip(-4.70, 4.70, 23.02, 23.80, .02, 'oval'); [p.bead([(-x, z), (x, z)], 0., .05, False, ends=True) for x, z in ((3.95, 22.23), (4.64, 22.94))]
        for s in (-1, 1): lamps = [(s*3.72, .10, z) for z in np.arange(12.4, 22., 1.45)]; m.boxes(lamps, (.08, .10, .14), 'HeroPaint', p.IRON[None], 0.)
    for s in (-1, 1):                                                 # its flanks, open to the porch
        with m.at(s*H, 0, s):
            e = sorted((s*(MF + W), s*(PF + .05))); p.arch(e[0], e[1], zs, 14.6, top - .9, 1.1, field='none', lobes=.30, ring=.42, narrow=.25); mid = (e[0] + e[1])/2; p.panel(e[0] + .25, e[1] - .25, 16.0, 22.6, .075, 1.15); f0 = sorted((s*MF, s*(MF + W)))
            p.panel(f0[0], f0[1], zs, top - .9, 0., .95, edge=.16); g0 = sorted((s*(PF + .05), s*(TF + 1.98))); carve.plate(box(g0[0], g0[1], ZC + .9, top - .9), [], -.5, 0., bevel=0., tone=P(), back=True)
        with m.at(s*(H - W/2 - .05), PF + .60): p.leg(0, 0, 1.2, 1.2, ZT, zs - 1.2, 16.42, faces=(0, 1, 3), base=.7)
    with m.at(0, PF + .1): p.arch(-H + 1.25, H - 1.25, 9.4, 14.6, 16.4, 1.0, field='none', ring=.45, narrow=.2)
    ceiling(-H + .2, H - .2, MF + 1.0, PF + 1.12, 16.4); oval(0, (MF + PF)/2 + .3, 16.4)
    # the top: a small cornice with gables and four corner posts
    back = TF + 2.0; path = [(-H, -back), (-H, -MF), (H, -MF), (H, -back)]; z = top - .9; prof = [(-.08, z + .002), (.0, z), (.06, z + .05), (.06, z + .30), (.20, z + .42), (.20, z + .60), (.30, z + .66), (.30, z + .84), (0, z + .90)]; m.moulding(path, prof, stone=2.); roof(-H + .02, H - .02, MF + .02, back, top - .04)
    with m.at(0, back, 2): carve.plate(box(-H + .045, H - .045, ZC + .9, top), [], -.4, 0., bevel=0., tone=P(.98))
    for l, fr in p.segments(path):
        with fr:
            n = round(l/.86); w = l/n
            for k in range(n): u = (k + .5)*w; carve.plate([(u - w*.46, top - .02), (u + w*.46, top - .02), (u + w*.46, top + .22), (u + w*.12, top + .46), (u, top + .74), (u - w*.12, top + .46), (u - w*.46, top + .22)], [], -.34, -.10, bevel=.02, tone=P(1.02), back=True)
    for x in (-H + .55, H - .55):
        for y in (MF + .55, back - .7):
            with m.at(x, y): q.stacked(.95, .95, [(0, top - .02), (0, top + .30), (-.12, top + .36), (-.12, top + 1.35), (.04, top + 1.45), (.04, top + 1.60), (-.10, top + 1.66)], col=P(1.02)); q.bulb(0, 0, top + 1.62, .62)


def oval(x, y, z):
    """The shallow oval in the ceiling behind the arch, with small stars."""
    with m.at(x, y):
        q.loft([q.round_(1, 48)*[2.9 + a, 1.35 + a] for a in (0, .06, .12, .30, .36)], [z + .05, z - .10, z - .12, z - .08, z + .02], col=P(.9), top=False); V = [(0, 0, z - .006)] + [(2.95*cos(t), 1.40*sin(t), z - .03) for t in np.linspace(0, tau, 48, endpoint=False)]; m.put('HeroField', V, [(0, 0, -1.)]*49, [[0, k + 1, (k + 1) % 48 + 1] for k in range(48)], np.array(V)[:, :2]/2, P(.85))


def sign():
    """The only writing on the building that can be read in the photographs: HEYDƏR MƏSCİDİ."""
    z = 19.35; carve.plate(box(-2.4, 2.4, z, z + 1.1), [box(-2.28, 2.28, z + .12, z + .98)], 0., .13, bevel=.02, tone=P(1.06)); p.flat(box(-2.29, 2.29, z + .11, z + .99), .05, P(1.0)); folded.letters('HEYDƏR', 0., z + .53, .05, .36, .05, tuple(P(1.10)), 'HeroStone', 2.7, True); folded.letters('MƏSCİDİ', 0., z + .19, .05, .25, .05, tuple(P(1.10)), 'HeroStone', 1.9, True)


# --- the towers and the body -------------------------------------------------------------------------------------------------------------------------
def towers():
    for i, (x, y) in enumerate(MIN):
        front = y < 0; s = 1 if x > 0 else -1; h = 2.45; f = -1 if front else 1; cy = y if front else BACK - h + .02
        for t in ((-s, 2) if front else (-s, 0)):                             # the sides that look to the porch and the roof stay plain
            with m.at(x + (s*-h if t == -s else 0), cy + (0 if t == -s else h if t == 2 else -h), t): p.grooved(-h, h, ZT - .3, ZC, 0., seed=60 + i*2 + t % 4)
        for t in ((0, s) if front else (2, s)):                                # two screens above one another in the open sides
            fx, fy = (x, cy + f*h) if t in (0, 2) else (x + s*h, cy)
            with m.at(fx, fy, t):
                L = [p.lattice(0, .60, 10.1, 15.3, 0., .68), p.lattice(0, .60, 5.6, 8.7, 0., .68)]; p.grooved(-h + .90, h - .90, 0. if not front else ZT - .3, ZC, 0., L, seed=20 + i*3 + t % 4)
                for u in (-h + .49, h - .49):
                    lo = ZT if front or t in (1, -1) else ZT
                    with m.at(u, 0): q.stacked(1.02, .9, [(.132 + t % 2*.004, lo - 4.4), (.132 + t % 2*.004, ZT + .55 + t % 2*.004), (.03, ZT + .65), (.03, ZT + .8)], 0, -.2, col=P(1.02)); q.shaft(q.bundle(.984, .9, .17), [(1, ZT + .75), (1, 8.5)], 0, -.206, col=P(1.02), soft=.75); p.block(0, 0, 1.02, .54, 8.4, ZC - .95, (0,), .92, "eight plain", edge=.10); m.under([(-.51, .51)], -.27, .27, 8.4 + t % 2*.004); p.capital(1.02, .85, ZC - .96 + .006*(t % 2), .97, .12, 3)
        p.cornice([(x + a*(h + .22), -(cy + b*(h + .22))) for a, b in ((-1, 1), (-1, -1), (1, -1), (1, 1))], ZC, True)
        roof(x - h, x + h, cy - h, cy + h, ZC + 1.23)
        # the upper block: chamfered, a bundle of reeds at each corner, a carved panel on each face
        with m.at(x, y):
            z = ZC + 1.2; T = 23.0; w = 4.5; q.stacked(w, w, [(.12, z - .1), (.12, z + .25), (0, z + .35), (0, T - .55), (-.35, T - .25), (-.35, T - .05), (-.6, T)], cut=.95, col=P(1.))
            for t in range(4):
                with m.at((0, w/2, 0, -w/2)[t], (-w/2, 0, w/2, 0)[t], t): p.panel(-.72, .72, z + .75, T - .9, .10, 1.0, "eight plain"); carve.edge(box(-.72, .72, z + .75, T - .9), [(0, .10), (0, .13), (.08, .13), (.08, 0)], 0., tone=P(1.04))
                a = pi/4 + t*pi/2; c = w/2 - .42
                with m.at(np.sign(cos(a))*c, np.sign(sin(a))*c): q.shaft(q.fluted(.78, 14, .10, 5, False), [(1.06, z), (1.06, z + .3), (1., z + .36), (1., T - 1.1), (.90, T - .75), (.55, T - .45), (.2, T - .35)], col=P(1.03), soft=.6)
    q.copies(p.minaret, [(x, y, 0) for x, y in MIN])


def body():
    """The walls behind the porch, the long sides and the back."""
    y0 = -7.6; f = 17.0
    with m.at(0, y0):                                                    # inside the porch: the door and two pairs of windows
        door = [tuple(v) for v in q.pointed(0, 2.9, ZT, 10.2, 2.0, 10)]; W = [p.tall(s*9.35 + e, 1.75, ZT + 1.6, 12.6) for s in (-1, 1) for e in (-1.4, 1.4)]; p.grooved(-f, f, ZT - .3, 17.6, 0., [p.wider(door)] + W, seed=3); doorway(door)
        for s in (-1, 1): c = [tuple(v) for v in m.arch(s*9.35, 2.95, ZT, 12.2, 18)]; carve.edge(c[1:] + [c[0]], [(0, 0), (0, .10), (.10, .14), (.22, .10), (.22, 0)], 0., tone=P(1.02), shut=False); rosette(s*9.35, 13.6, .62)
    for s in (-1, 1):
        a, b = sorted((s*(TF + 4.8), s*(BACK - 4.9))); L = b - a; n = 4; c = [a + L*(k + .5)/n for k in range(n)]
        with m.at(s*f, 0, s):
            W = [p.tall(u, 1.5, ZT + 1.8, 13.4) for u in c]; p.grooved(a - .1, b + .1, -.6, ZC, 0., W, seed=7 + s); p.ashlar(a - .1, b + .1, DEEP, -.6, 0., seed=9)
            for k in range(n + 1): pilaster(a + L*k/n, 0., 1.0)
            path = [(a - .1, 0), (b + .1, 0)]; p.cornice(path, ZC + .005); q.crest(a + .4, b - .4, ZC + 1.2, .02, .30, .80, 1.05, P(1.02))
    with m.at(0, BACK, 2):
        a, b = -13.4, 13.4; n = 6; c = [a + (b - a)*(k + .5)/n for k in range(n)]; W = [p.tall(u, 1.5, ZT + 1.8, 13.4) for u in c]; p.grooved(a - .3, b + .3, 0., ZC, 0., W, seed=13); p.ashlar(a - .3, b + .3, DEEP, 0., 0., seed=14); [pilaster(a + (b - a)*k/n, 0., 1.0) for k in range(1, n)]; p.cornice([(a - .3, 0), (b + .3, 0)], ZC + .005); q.crest(a, b, ZC + 1.2, .02, .30, .80, 1.05, P(1.02))
    roof(-f + .02, f - .02, y0, BACK - .02, ZC + 1.233)
    for x in (-10.9, 10.9):
        for y in (-7.6, 13.4):
            with m.at(x, y): p.smalldome(ZC + 1., 22.2, 2.2)


def pilaster(u, d, w, z0=ZT, top=None):
    """A flat pier on the outside, with a field of stars and a folded head."""
    top = ZC if top is None else top
    with m.at(u, -d): q.stacked(w, .60, [(.10, DEEP), (.10, z0 + .60), (0, z0 + .72), (0, top - .95)], 0, .0, col=P(1.)); p.panel(-w/2 + .08, w/2 - .08, z0 + 1.6, top - 1.15, .40, 1.05, "eight plain", edge=.08, strap=.04); carve.edge(box(-w/2 + .08, w/2 - .08, z0 + 1.6, top - 1.15), [(.0, .40), (.0, .29)], 0.); p.capital(w, .60, top - .96, .97, .12, 3)


def rosette(u, z, r):
    """A round flower of narrow leaves in the wall."""
    p.bead(m.disc(u, z, r, 32), 0., .05); V, N = [], []
    for k in range(16):
        a = k*tau/16; e, t = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); o = np.array([u, z]); A, B, L, R = o + e*r*.18, o + e*r*.92, o + e*r*.62 + t*r*.13, o + e*r*.62 - t*r*.13; M = o + e*r*.6
        for x, y in ((A, L), (L, B), (B, R), (R, A)): V += [(x[0], .004, x[1]), (y[0], .004, y[1]), (M[0], .055, M[1])]; g = np.cross(np.subtract(V[-2], V[-3]), np.subtract(V[-1], V[-3])); g *= np.sign(g[1]); N += [g/np.linalg.norm(g)]*3
    m.put('HeroStone', V, N, np.arange(len(V)).reshape(-1, 3), np.array(V)[:, [0, 2]]/m.TILE, P(1.03))


def doorway(line):
    """The bronze door: a dark lattice over two leaves, each with a long golden drop."""
    A = np.array(line[1:] + [line[0]]); d = -.75; q.soffit(A, d, 0., 'HeroField', P(1.05), (1/3., 0, .25))
    for a, b, k in ((0., .14, .06), (.20, .52, .10), (.60, .74, .05)): q.band(q.offset(A, a), q.offset(A, b), k, col=P(1.03)); q.soffit(q.offset(A, a), 0, k, col=P()); q.soffit(q.offset(A, b)[::-1], 0, k, col=P())
    inner = m.shrink(line, .12); m.around(inner, [(0, -.1), (0, 0), (.125, 0)], d + .14, 'HeroWood', skip_foot=False, tone=p.WOOD*.6); zt = ZT + 3.5; top = [x for x in m.clip(inner, (0, zt), (1, zt), True)]; m.put('HeroPane', [(x, d + .05, z) for x, z in top], [(0, 1, 0)]*len(top), [[0, t, t + 1] for t in range(1, len(top) - 1)], p.glass(top), (.8,)*3); girih.fret(top, .72, 'eight', d + .06, d + .13, .035, tone=p.WOOD*.5, mat='HeroWood', both=False)
    p.flat(inner, d - .02, p.DARK)                                       # behind the slit between the leaves
    for s in (-1, 1):
        a, b = sorted((s*.012, s*1.33)); carve.plate(box(a, b, ZT + .02, zt), [box(a + .16, b - .16, ZT + .3, ZT + 1.0)], d, d + .13, bevel=.02, mat='HeroWood', tone=p.WOOD*.7); m.flat(box(a + .16, b - .16, ZT + .3, ZT + 1.0), d + .06, 'HeroWood', p.WOOD*.5); t = np.linspace(0, 1, 24); L = np.stack([s*(.26 + .20*np.sin(t*pi)**2 - .10*t), np.full(24, d + .20), ZT + .55 + 2.35*t], 1); m.tube(L, .035 + .115*np.exp(-((t - .30)/.17)**2), 10, 'HeroGold', p.GOLD); m.tube(np.stack([s*(.16 + .11*np.cos(t*4.5)), np.full(24, d + .20), ZT + .42 + .13*np.sin(t*4.5)], 1), .02, 8, 'HeroGold', p.GOLD)
    m.box(-1.45, 1.45, d, .3, ZT - .05, ZT + .05, mat='HeroStep', tone=P(1.)[None])


# --- the domes -----------------------------------------------------------------------------------------------------------------------------------------------
def dome():
    """A drum of 24 arched windows, a low second ring with a little column under each rib, the dome with 24 ribs and carved fields."""
    n = 24; r = 11.55; z0, z1, z2 = ZC + 1.0, 27.0, 30.4; w = 2*r*sin(pi/n); a = r*cos(pi/n)
    def bay():
        with m.at(0, -a):
            u = 1.72; line = [tuple(v) for v in q.pointed(0, u, 21.2, 24.6, 1.15, 8)]; A = np.array(line[1:] + [line[0]]); carve.plate(box(-w/2, w/2, z0, z1), [line, *[m.disc(k*.42, 26.35, .11, 8) for k in (-1, 0, 1)]], -.5, 0., bevel=0., tone=P(1.), rim=False); p.flat(box(-.7, .7, 26.2, 26.5), -.30, p.DARK); carve.plate(box(-.80, .80, 26.08, 26.62), [box(-.70, .70, 26.18, 26.52)], 0., .04, bevel=0., tone=P(1.02))
            p.bead(q.offset(A, .16), 0., .06, False); inner = m.shrink(line, .26); carve.plate(line, [inner], -.62, -.40, bevel=.03, tone=P(.97), rim=False); m.put('HeroPane', [(x, -.55, z) for x, z in inner], [(0, 1, 0)]*len(inner), [[0, t, t + 1] for t in range(1, len(inner) - 1)], p.glass(inner), (.7,)*3); q.cuboids([(k_*.31, -.52, 22.5) for k_ in (-1, 0, 1)] + [(0, -.515, z_) for z_ in np.arange(21.8, 23.7, .45)], np.array([(.045, .05, 3.0 - .6*abs(k_)) for k_ in (-1, 0, 1)] + [(1.2, .05, .045)]*len(np.arange(21.8, 23.7, .45))), 'HeroWood', p.WOOD*.8)
    q.copies(bay, [(0, 0, k*4/n) for k in range(n)])
    def rib():
        with m.at(0, -r): q.shaft(q.bundle(.62, .62, .15), [(1.2, z0), (1.2, 20.9), (1., 21.0), (1., 24.9), (1.25, 25.3), (1.25, 25.5), (1., 25.6), (1., z1)], 0, .04, col=P(1.02), soft=.7, top=False)
        with m.at(0, -(r + .02)):
            q.stacked(.95, .7, [(-.1, 28.0), (0, 28.1), (0, 28.35), (-.22, 28.85), (-.26, 29.0)], 0, .10, col=P(1.02)); q.shaft(q.fluted(.24, 8, .05, 5, False), [(1., 28.9), (1., 30.4)], 0, .12, col=P(1.02), soft=.6, top=False)
            q.stacked(.62, .62, [(0, 30.35), (.08, 30.5), (.08, 30.65), (-.02, 30.75), (-.02, 30.95)], 0, .16, col=P(1.03), foot=True); q.shaft(q.fluted(.25, 8, .05, 5, False), [(1., 30.9), (1., 32.3)], 0, .16, col=P(1.02), soft=.6, top=False); q.turn([(.27, 32.25), (.36, 32.38), (.36, 32.55), (.24, 32.66), (.13, 32.95), (.17, 33.08), (.03, 33.3)], 0, .16, 10, col=P(1.03), foot=True, top=False)
    q.copies(rib, [(0, 0, (k + .5)*4/n) for k in range(n)])
    R = lambda o: r + o; prof = [(-.4, z1 - .152), (0, z1 - .15), (.12, z1), (.12, z1 + .22), (.42, z1 + .48), (.42, z1 + .70), (.60, z1 + .80), (.60, z1 + 1.0), (.05, z1 + 1.12), (0., z1 + 1.2), (0., z2 - .35), (.10, z2 - .25), (.10, z2 - .02), (.24, z2 + .08), (.24, z2 + .26), (-.05, z2 + .34)]; q.turn([(R(o), z) for o, z in prof], n=96, col=P(1.02), top=False, soft=.9)
    line = [(11.45, 30.6), (11.55, 33.0), (11.1, 36.2), (10.2, 39.0), (8.7, 41.7), (6.4, 44.3), (3.4, 46.3), (1.05, 47.1)]; q.ribbed(0, 0, line, n, 34, 5, .50, .16, pi/2 + tau/n/2, p.leaves(n, 3), P(1.05), narrow=.24)
    L = q.meridian(line, 34); g = np.gradient(L, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]                  # round shields on the carved fields
    for k in range(n):
        for j, s in ((8, .50), (15, .46), (21, .38)):
            j = j + (k % 2)*2; an = -pi/2 + tau*k/n; e, t = np.array([cos(an), sin(an), 0]), np.array([-sin(an), cos(an), 0]); up = np.array([g[j][0]*cos(an), g[j][0]*sin(an), g[j][1]]); nn = np.cross(t, up); nn *= np.sign(nn@e + 1e-9); c = np.array([L[j][0]*cos(an), L[j][0]*sin(an), L[j][1]]); f = np.linspace(0, tau, 17)[:-1]; V, N = [c + nn*.14], [nn]
            for rr, h in ((.55, .14), (.95, .10), (1.15, -.04)): V += [c + s*rr*(np.cos(x)*t*1.25 + np.sin(x)*up) + nn*h for x in f]; N += [nn*(1.2 - rr) + (np.cos(x)*t + np.sin(x)*up)*max(rr - .5, 0) for x in f]
            F = [[0, 1 + i, 1 + (i + 1) % 16] for i in range(16)] + [x for b in (0, 1) for i in range(16) for x in ([1 + b*16 + i, 17 + b*16 + i, 17 + b*16 + (i + 1) % 16], [1 + b*16 + i, 17 + b*16 + (i + 1) % 16, 1 + b*16 + (i + 1) % 16])]; m.put('HeroStone', V, N, F, np.array(V)[:, [0, 2]]/m.TILE, P(1.07))
    q.turn([(1.5, 46.85), (1.45, 47.15), (.8, 47.3), (.62, 47.45), (.55, 47.6)], n=24, col=P(1.05), top=False); q.turn([(.45, 47.5), (.85, 48.0), (.85, 48.3), (.35, 48.75), (.18, 48.85), (.22, 49.0), (.02, 49.2)], n=8, col=P(1.05), soft=.95, top=False)


def smaller():
    """The dome of the small hall: 24 ribs, a low drum with little columns, a tall finial."""
    n = 24; r = 7.75; z0, z1 = 19.4, 24.6; q.turn([(r + .35, z0 - .8), (r + .35, z0 + .8), (r + .12, z0 + 1.0), (r, z0 + 1.1), (r, z1 - .5), (r + .15, z1 - .4), (r + .15, z1 - .1), (r + .30, z1), (r + .30, z1 + .2), (r - .1, z1 + .35)], n=72, col=P(1.02), top=False, soft=.9)
    def rib(): 
        with m.at(0, -r): q.stacked(.5, .5, [(.06, z0 + 1.0), (.06, z0 + 1.3), (0, z0 + 1.4)], 0, .10, col=P(1.02), foot=True); q.shaft(q.fluted(.20, 8, .04, 4, False), [(1, z0 + 1.35), (1, z1 + .3)], 0, .16, col=P(1.02), soft=.6, top=False); q.turn([(.20, z1 + .25), (.28, z1 + .36), (.28, z1 + .5), (.12, z1 + .7), (.02, z1 + 1.)], 0, .16, 8, col=P(1.03), foot=True, top=False)
    q.copies(rib, [(0, 0, (k + .5)*4/n) for k in range(n)]); line = [(7.65, z1 + .3), (7.55, z1 + 1.6), (6.9, z1 + 4.2), (5.6, z1 + 6.7), (3.6, z1 + 8.7), (1.35, z1 + 9.9), (.9, z1 + 10.1)]; q.ribbed(0, 0, line, n, 24, 4, .36, .13, pi/2 + tau/n/2, p.leaves(n, 2), P(1.05), narrow=.24)
    q.turn([(1.45, z1 + 9.7), (1.4, z1 + 10.1), (.9, z1 + 10.35), (.62, z1 + 10.8), (.55, z1 + 11.1)], n=24, col=P(1.05)); q.bulb(0, 0, z1 + 11.0, 1.15, col=P(1.05))


# --- the small hall --------------------------------------------------------------------------------------------------------------------------------------------
def hall():
    x0, x1 = HX; y0, y1 = HY; C = 17.45; zs = 9.3; B = [(24.6, 6.0, 15.2), (34.65, 8.9, 16.6), (44.9, 6.4, 15.2)]
    piers = [(x0 + .8, 1.6), (28.9, 2.6), (40.5, 2.6), (x1 - .8, 1.6)]
    for i, (x, w) in enumerate(piers):
        k = 1 if w < 2 else 2
        for j in range(k):
            u = x + (j - (k - 1)/2)*1.3; f = (0, 1) if i == 3 else (0, 3) if i == 0 else (0,); e = .007*j; p.leg(u, y0 + .65 + e, 1.3 if k == 2 else 1.6, 1.3, ZT - .6*e, zs - .4 + e, C - 1.0, faces=f, base=.7, size=1.0)
            with m.at(u, y0 + .65 + e): p.capital(1.3 if k == 2 else 1.6, 1.3, C - 1.01 + e, 1.02, .14, 4); q.stacked(.95, .95, [(0, C + 1.2), (.06, C + 1.3), (.06, C + 1.5), (-.05, C + 1.6), (-.05, C + 2.35), (.05, C + 2.45), (.05, C + 2.62), (-.12, C + 2.75)], 0, 0, col=P(1.02)); q.bulb(0, 0, C + 2.72, 1.0)
    E = [(x0 + 1.6, 27.6), (30.2, 39.2), (41.8, x1 - 1.6)]
    for (a, b), (_, _, tip) in zip(E, B):
        with m.at(0, y0): p.arch(a, b, zs - .4, tip, C, 1.1)
    for s, x in ((3, x0), (1, x1)):
        with m.at(x, 0, s): a, b = sorted(((y0 + 1.3)*(1 if s == 1 else -1), y1*(1 if s == 1 else -1))); p.arch(a, b, zs - .4, 13.6, C, 1.1, field='stars', boss=False, ring=.42, narrow=.22, lobes=.28)
    cut = 10.5; out = [(x0, -HB), (x0, -y0), (x1, -y0), (x1, -(HB - cut)), (x1 - cut, -HB)]; p.cornice(out, C, True)
    for (l, fr), on in zip(p.segments(out + [out[0]]), (1, 1, 1, 1, 1)):
        with fr: q.crest(.9, l - .9, C + 1.2, .02, .30, .80, 1.0, P(1.02))
    with m.at(0, y1): W = [p.tall(c + e, 1.45, ZT + 1.6, 12.4) for c, e in ((24.6, -1.2), (24.6, 1.2), (34.65, -1.4), (34.65, 1.4), (44.9, -1.2), (44.9, 1.2))]; p.grooved(x0, x1, ZT - .3, C + .5, 0., W, seed=31)
    n = 5
    for path, seed in (([out[3], out[4]], 33), ([(x1, -y1), out[3]], 34), ([out[4], out[0]], 35), ([out[0], (x0, -y1)], 36)):
        for l, fr in p.segments(path):
            with fr:
                k = max(1, round(l/5.2)); W = [p.tall(l*(j + .5)/k, 1.5, ZT + 1.6, 12.8) for j in range(k)]; p.grooved(0, l, -.6, C, 0., W, seed=seed); p.ashlar(0, l, DEEP, -.6, 0., seed=seed + 9); [pilaster(l*j/k + (.53 if j == 0 else -.53 if j == k else 0), 0., 1.0, top=C + (.008 if j == 0 else 0.)) for j in range(k + 1)]
    for a in (0, 1): V = [(x, d, z) for x, d in out for z in (C + 1.236,)]; m.put('HeroRoof', V, [(0, 0, 1)]*5, [[0, 1, 2], [0, 2, 3], [0, 3, 4]], np.array(V)[:, :2]/m.TILE, STONE*.8) if not a else None
    ceiling(x0 + .9, x1 - .9, y0 + 1.0, y1, 17.1)
    with m.at(*HALL): smaller()
    for x, y in ((25.0, -2.4), (45.0, -2.4), (25.0, 15.6)):
        with m.at(x, y): q.turn([(1.5, C + 1.), (1.5, C + 2.0), (1.65, C + 2.1), (1.65, C + 2.3), (1.45, C + 2.4), (1.2, C + 3.0), (.7, C + 3.5), (.1, C + 3.75)], n=24, col=P(1.03), top=False); q.bulb(0, 0, C + 3.6, .6)
    with m.at(18.5, -1.0): p.grooved(-1.7, 1.8, DEEP, 17.2, 0., seed=40); m.box(-1.7, 1.8, -.6, .1, 17.2, 17.45, tone=P()[None])       # the wall that closes the gap between the two houses
    with m.at(18.5, 17.5, 2): p.grooved(-1.8, 1.7, DEEP, 17.2, 0., seed=41); m.box(-1.8, 1.7, -.6, .1, 17.2, 17.45, tone=P()[None])
    roof(16.9, 20.1, -1., 17.5, 17.2)


# --- terrace, stairs, what stands on the square -------------------------------------------------------------------------------------------------------------------
EDGE = [(-21.6, -20.2), (-21.6, 13.6), (-15.6, 13.6), (-15.6, 18.4), (-5.3, 18.4)], [(5.3, 18.4), (15.6, 18.4), (15.6, 12.9), (53.4, 12.9), (53.4, -8.6)]      # (x, -y) of the front edge, left and right of the portal


def terrace():
    for side, E in enumerate(EDGE):
        E = [(a, b) for a, b in E]; m.moulding(E, [(0, ZT - .75), (.10, ZT - .68), (.10, ZT - .20), (.16, ZT - .14), (.16, ZT), (-.4, ZT + .001)], stone=1.8); m.moulding(E, [(0, 1.0), (.10, 1.04), (.16, 1.14), (.16, 1.26), (.10, 1.36), (0, 1.40)], stone=2.2)
        for i, (l, fr) in enumerate(p.segments(E)):
            with fr:
                long = l > 30 and side == 1; c = [34.65, 24.6, 44.9] if long else []; H = []
                for x in c:
                    for e in (-1.15, 1.15): u = x - E[i][0] + e; H.append([tuple(v) for v in m.arch(u, .58, .15, 1.95, 10)])
                if long: H = H and H
                p.ashlar(0, l, DEEP, ZT - .7, 0., H, seed=50 + i + 7*side)
                for h in H: p_ = m.shrink(h, .07); A = np.array(h[1:] + [h[0]]); q.soffit(A, -.35, .0, col=P(.95)); m.around(p_, [(0, -.06), (0, 0), (.075, 0)], -.22, 'HeroWood', skip_foot=False, tone=p.WOOD); m.put('HeroPane', [(x, -.27, z) for x, z in p_], [(0, 1, 0)]*len(p_), [[0, t, t + 1] for t in range(1, len(p_) - 1)], p.glass(p_), (.7,)*3); m.under([(h[0][0], h[1][0])], -.35, .05, .15, True)
                if long:
                    for x in (29.6, 39.7, 50.3): u = x - E[i][0]; q.stacked(1.9, .3, [(.06, DEEP), (.06, .5), (0, .6), (0, ZT - .75)], u, 0, col=P(1.02)); carve.plate(box(u - .55, u + .55, 1.65, 3.2), [box(u - .35, u + .35, 1.85, 3.0)], .10, .19, bevel=.02, tone=P(1.03)); p.strip(u - .35, u + .35, 1.85, 3.0, .152, 'rose', True)
                if abs(l - 10.3) < .1: u = l*(.62 if side else .38); rosewindow(u, 2.55, .72)
        p.rail([(a, b) for a, b in inward(E)], ZT, ends=(False if side else True, True if side else False)) if 0 else p.rail(inward(E), ZT)
    with m.at(0, 0):                                                     # paving
        for a, b, c, d in ((-21.6, -15.6, -13.6, 20.2), (-15.6, 15.6, -18.4, -7.4), (15.6, 53.4, -12.9, -2.2), (50.2, 53.4, -2.2, 8.6), (-6.6, 6.6, -22.2, -18.4)):
            m.slab(a, b, -d, -c, ZT - .012, mat='HeroStep', size=.95, tint=.80)
        m.box(-6.58, 6.58, 18.39, 22.6, DEEP, ZT - .03, tone=P(.98)[None])                    # under the last landing
    for x, y0, y1, t in ((-21.6, 13., 20.2, 2), (53.4, 8.6, 8.616, 2)):
        with m.at(-19.4 if t == 2 and x < 0 else 51.8, y1, 2): p.ashlar(-3. if x < 0 else -1.6, 2.2 if x < 0 else 1.6, DEEP, ZT - .011, 0., seed=80)


def inward(E, o=.28):
    """The line of the balustrade: a little inside the edge."""
    e = np.array(E, float); t = np.diff(e, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, b = np.concatenate([n[:1], n]), np.concatenate([n, n[-1:]]); v = a + b; r = e - o*v/np.maximum((v*b).sum(1), .5)[:, None]; return [tuple(x) for x in r]


def rosewindow(u, z, r):
    """The round, stepped medallion in the wall of the terrace."""
    for k in range(5): a = r*(1 - .115*k); carve.edge(m.disc(u, z, a, 40), [(-.045, 0), (-.045, .10 - .012*k), (0, .10 - .012*k), (0, 0)], 0., tone=P(1.03))
    girih.fret(m.disc(u, z, r*.46, 24), .66, 'eight', .0, .06, .05, tone=P(1.03), both=False); p.flat(m.disc(u, z, r*.46, 24), .012, P(.45))


def stairs():
    """From the square up to the portal: 26 steps between sloping walls, newels at the foot, fountains and moving stairs on both sides."""
    n = 26; h = ZT/n; y0 = -35.5; go = .50; r = p.r_
    for i in range(n):
        y = y0 + i*go; w = 6.55 if i < 12 else 5.35
        with m.at(0, y): m.box(-w + .02 + i%2*.006, w - .02 - i%2*.006, -(go + .6), 0., i*h - .25, (i + 1)*h - .045, mat='HeroStep', tone=(P(.88))[None]); m.box(-w, w, -(go + .1), .035, (i + 1)*h - .045, (i + 1)*h, mat='HeroStep', tone=(P(1.02))[None])
    with m.at(0, y0): p.ashlar(-6.9, 6.9, DEEP, .04, .02, seed=61)
    z = lambda y: max(0., min(ZT, (y - y0)/go*h))
    for s in (-1, 1):
        x = s*6.95                                                       # lower: a pierced rail that climbs between two newels
        with m.at(x, y0 - .1):
            q.stacked(1.25, 1.25, [(.08, DEEP), (.08, .30), (0, .40), (0, 1.75), (.10, 1.85), (.10, 2.02), (-.10, 2.12), (-.16, 2.35), (-.42, 2.75), (-.57, 3.0)], col=P(1.03), cut=.16)
            for f in range(4):
                with m.at((0, .625, 0, -.625)[f], (-.625, 0, .625, 0)[f], f): carve.plate(box(-.36, .36, .62, 1.52), [box(-.25, .25, .73, 1.41)], 0, .03, bevel=.01, tone=P(1.03)); p.strip(-.25, .25, .73, 1.41, .008, 'rose', True)
        ya, yb = y0 + .4, y0 + 12*go; sl = [(ya, DEEP), (yb, DEEP), (yb, z(yb) + .30), (ya, z(ya) + .30)]; rl = [(ya, z(ya) + 1.0), (yb, z(yb) + 1.0), (yb, z(yb) + 1.28), (ya, z(ya) + 1.28)]
        with m.at(x, 0, 1):
            for L, wd in ((sl, .50), (rl, .58)): carve.plate(L, [], -wd/2, wd/2, bevel=.02, tone=P(1.02), back=True)
            girih.fret([(ya, z(ya) + .29), (yb, z(yb) + .29), (yb, z(yb) + 1.01), (ya, z(ya) + 1.01)], .80, 'eight plain', -.10, .10, .075, tone=P(1.02))
        with m.at(s*6.45, yb + .154): m.box(-1.35, 1.35, -.5, .15, DEEP, z(yb) + 1.35, tone=P(1.02)[None]); m.box(-1.45, 1.45, -.6, .25, z(yb) + 1.35, z(yb) + 1.55, tone=P(1.05)[None])
        yb2 = y0 + n*go - .7; s2 = [(yb + .4, DEEP), (yb2, DEEP), (yb2, ZT + .95), (yb2 - .5, ZT + .95), (yb + .4, z(yb) + 1.35)]          # upper: a solid wall
        with m.at(s*5.75, 0, 1): carve.plate(s2, [], -.40, .40, bevel=.03, tone=P(1.03), back=True); c = [(yb + .3, z(yb) + 1.33), (yb2 - .5, ZT + .93), (yb2 + .1, ZT + .93), (yb2 + .1, ZT + 1.13), (yb2 - .55, ZT + 1.13), (yb + .3, z(yb) + 1.53)]; carve.plate(c, [], -.50, .50, bevel=.03, tone=P(1.06), back=True)
        fountain(s); moving(s)


def niche(u, w, z0, z1, d, deep=.32, leafs=True):
    """A pointed niche filled with carved leaves; returns its line."""
    line = [tuple(x) for x in q.pointed(u, w, z0, z1 - w*.62, w*.62, 9)]; A = np.array(line[1:] + [line[0]]); s = np.array(line); m.put('HeroField' if leafs else 'HeroStone', [(x, d - deep, z) for x, z in line], [(0, 1, 0)]*len(line), [[0, t, t + 1] for t in range(1, len(line) - 1)], s/2.2, P(1.08)); p.bead(q.offset(A, .12), d, .06, False, ends=True); return line


def fountain(s):
    """The stone house beside the stairs: a many-sided middle with pointed niches between short piers, two low wings, a wide plinth."""
    for y in (-31.6,):
        cx = 9.9; plan = np.array([(-1.9, 0.), (1.35, 0.), (2.5, 1.35), (2.5, 6.4), (-2.6, 6.4), (-2.6, 1.0)]) if s > 0 else np.array([(-1.35, 0.), (1.9, 0.), (2.6, 1.0), (2.6, 6.4), (-2.5, 6.4), (-2.5, 1.35)])
        with m.at(s*cx, y):
            loop = [(a, -b) for a, b in plan]; q.loft([np.array(loop)]*2, [DEEP, .02], col=P()); q.loft([carve.inset(loop, o) for o in (.45, .45, .38, 0.)], [DEEP, .42, .50, .52], col=P(1.02), soft=.99, top=False)
            for l, fr in p.segments((loop + [loop[0]])):
                with fr:
                    if 1.5 < l < 3.5: ln = niche(l/2, min(l - .75, 1.9), .52, 3.35, 0., .5); carve.plate(box(0, l, .5, ZT + .30), [ln], -.55, 0., bevel=0., tone=P(1.02), rim=False); [q.shaft(q.bundle(.42, .42, .1), [(1.25, .5), (1.25, .75), (1., .85), (1., 2.2), (1.3, 2.45), (1.3, 2.62)], u, .02, col=P(1.03), soft=.7) for u in (.2, l - .2)]
                    else: p.ashlar(0, l, .0, ZT + .30, 0., seed=70 + int(l*10))
            m.moulding(loop, [(0, ZT + .05), (.12, ZT + .12), (.12, ZT + .26), (.22, ZT + .34), (.22, ZT + .50), (-.4, ZT + .501)], True); q.loft([np.array(loop)]*2, [ZT + .1, ZT + .49], col=P(.9))
        for cx2, w in ((8.05 - .35, 1.5), (13.35, 1.9)):                    # the low wings
            with m.at(s*cx2, y + .75):
                ln = niche(0, w - .55, .55, 2.25, 0., .16); carve.plate(box(-w/2, w/2, DEEP, 2.75), [ln], -.25, 0., bevel=.0, tone=P(1.02)); m.box(-w/2 + .01, w/2 - .01, -2.8, -.2, DEEP, 2.74, tone=P(1.)[None]); m.box(-w/2 - .12, w/2 + .12, -2.9, .12, 2.75, 2.95, tone=P(1.04)[None]); m.box(-w/2 - .3, w/2 + .3, -2.9, .5, DEEP, .45, tone=P(.98)[None])


def moving(s):
    """A stair and an escalator beside it climb along the wall to the portal; a glass hood covers the top."""
    a, b = 14.4, 6.9; n = 24; run = (a - 7.6)/n
    with m.at(0, -18.4):                                                 # the stair at the wall
        for i in range(n): x0, x1 = sorted((s*(a - i*run), s*(a - (i + 1)*run - .25))); m.box(x0, x1, .02 + i%2*.004, 1.42 - i%2*.004, i*ZT/n - .3, (i + 1)*ZT/n - .004, mat='HeroStep', tone=P(.98)[None])
        for d0, d1 in ((1.42, 1.66),): L = [(s*(a + .3), DEEP), (s*(a + .3), .75), (s*7.6, ZT + .80), (s*6.9, ZT + .80), (s*6.9, DEEP)]; carve.plate(L, [], d0, d1, bevel=.02, tone=P(1.02), back=True); L2 = [(s*(a + .4), .73), (s*7.6, ZT + .78), (s*6.8, ZT + .78), (s*6.8, ZT + .92), (s*7.65, ZT + .92), (s*(a + .4), .87)]; carve.plate(L2, [], d0 - .06, d1 + .06, bevel=.02, tone=P(1.05), back=True)
        x = np.linspace(a + .2, 7.4, 22); L = [(s*u, 1.72, (a - u)/(a - 7.6)*ZT + 1.25 if u < a else 1.25) for u in x]; m.tube(L, .035, 6, 'HeroPaint', p.IRON*1.4)
        for u in x[::3]: z = (a - u)/(a - 7.6)*ZT; m.boxes([(s*u, 1.74, max(z, 0) + .62)], (.06, .06, 1.2), 'HeroPaint', p.IRON[None]*1.4, 0.)
        # the escalator
        L = [(s*(a + .9), DEEP), (s*(a + .9), .35), (s*(a - .2), .40), (s*7.7, ZT + .10), (s*6.6, ZT + .10), (s*6.6, DEEP)]
        for d0, d1 in ((1.95, 2.15), (3.10, 3.30)): carve.plate(L, [], d0, d1, bevel=.02, mat='HeroPaint', tone=(.36, .37, .38), back=True); G = [(s*(a + .7), .36), (s*(a - .2), .41), (s*7.7, ZT + .11), (s*6.8, ZT + .11), (s*6.6, ZT + .60), (s*6.8, ZT + 1.0), (s*7.7, ZT + 1.0), (s*(a - .2), 1.30), (s*(a + .7), 1.25), (s*(a + .95), .8)]; carve.plate(G, [], (d0 + d1)/2 - .02, (d0 + d1)/2 + .02, bevel=0., mat='HeroGlass', tone=(.22, .30, .30), back=True); t = [(u, (d0 + d1)/2, z) for u, z in G[4:] + G[:1]]; m.tube(t, .05, 8, 'HeroPaint', (.02, .02, .02))
        q.cuboids([(s*(a - .2 - (k + .5)*.27), 2.62, .22 + (k + .5)*(ZT - .3)/24) for k in range(24)], (.27, .95, .22), 'HeroPaint', (.10, .10, .105))
        # the hood: bent panes, closed and shiny
        t = np.linspace(0, pi, 13); R = [np.stack([1.45*np.cos(t), 1.25*np.sin(t)], 1)*k for k in (1., 1., .96, .72)]; X = (6.2, 8.4, 9.0, 9.6); V = np.array([[(s*x, 2.62 + a_, ZT + .30 + b_) for a_, b_ in r_] for x, r_ in zip(X, R)]); N = np.array([[(s*(.0 if i < 2 else .5), cos(f), sin(f)) for f in t] for i in range(4)]); m.put('HeroGlass', V.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(13, 4), np.zeros((52, 2)), (.24, .36, .36))
        for x, k in zip(X, (1., 1., .96, .72)): m.tube([(s*x, 2.62 + 1.46*k*cos(f), ZT + .30 + 1.26*k*sin(f)) for f in t], .035, 6, 'HeroPaint', p.IRON)
        for x, k, e in ((6.2, 1., -1), (9.6, .72, 1)): V = [(s*x, 2.62 + 1.45*k*cos(f), ZT + .30 + 1.25*k*sin(f)) for f in t]; m.put('HeroGlass', V, [(s*e, 0, 0)]*13, [[0, i, i + 1] for i in range(1, 12)], np.zeros((13, 2)), (.12, .17, .17))
        m.box(*sorted((s*6.2, s*9.6)), 1.1, 4.1, ZT + .10, ZT + .32, mat='HeroPaint', tone=np.array([[.5, .5, .5]]))


PARTS = dict(terrace=terrace, stairs=stairs, porch=porch, portal=portal, towers=towers, body=body, dome=lambda: at(DOME, dome), hall=hall)


def at(xy, f):
    with m.at(*xy): f()


def build(names=None):
    import time
    with m.at(AXIS, 0):
        for k, f in PARTS.items():
            if names is None or k in names: t = time.time(); n = sum(len(x) for s in m.store.values() for x in s['F']); f(); print(f"{k:9s} {sum(len(x) for s in m.store.values() for x in s['F']) - n:8d} triangles {time.time() - t:5.1f} s", flush=True)
