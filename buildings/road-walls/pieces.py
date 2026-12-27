"""All pieces of the road walls. Each function gives one Piece or several; the numbers come from photos (README.md). x along the road, front to -y."""
import numpy as np
from math import cos, sin, tau, pi
from stones import Piece, DEEP, strip
import textures as T

A, R, B, S, C, K, I = 'RoadAshlar', 'RoadRubble', 'RoadKubik', 'RoadSplit', 'RoadConcrete', 'RoadTrim', 'RoadMetal'
ALL = {}


def piece(what, **info):
    def wrap(f):
        def make(name, L=0., shift=0., **k):
            p = Piece(name, L, shift); f(p, **k); p.info = dict(what=what, **info); ALL[name] = p; return p
        make.what = what; return make
    return wrap


def courses(y, z0, z1, mat, h=.4, groove=.012, deep=.014):
    """Rows of cut stone with a real joint between them, for a profile that goes up."""
    out = []
    for k in range(int(np.ceil(z0/h + 1e-6)), int(np.floor(z1/h - 1e-6)) + 1):
        out += [(y, k*h - groove, mat, None), (y + deep, k*h, mat, None), (y, k*h + groove, mat, None)]
    return out + [(y, z1, mat, None)]


def cap(y, z, over, h, y1, z1=None, slope=.05):
    """A cap stone: from the front face (y, z) over the top to the back face at y1."""
    z1 = z if z1 is None else z1; m = (y + y1)/2
    return [(y - over*.45, z + .015, K, (1.62, 1.68)), (y - over*.5, z + h*.35, K, (1.68, 1.76)), (y - over, z + h*.45, K, (1.76, 1.8)), (y - over, z + h, K, (1.8, 1.96)), (m, z + h + slope, K, 'top'), (y1 + over, z + h, K, 'top'), (y1 + over, z1 + h*.4, K, 'mould'), (y1, z1 + h*.3, K, (1.62, 1.68))]


# ---- tall walls -------------------------------------------------------------------------------------------------

@piece('tall wall with deep pillars and sunk courses of cut stone, the wall of the airport road', post='WallPillarPost', gate='GateStone')
def wall_pillar(p):
    h = p.L/2; f = [(-.21, DEEP), (-.21, 0, K, 'foot'), (-.21, .5, K, (2.02, 2.52)), (-.15, .56, K, 'top'), (-.15, .8, K, 'plain'), (-.11, .83, K, 'top')] + courses(-.11, .83, 2.94, A) + [(-.15, 2.98, K, 'mould'), (-.15, 3.4, K, (.76, 1.18))]
    p.run(f + cap(-.15, 3.4, .09, .17, .15) + [(.15, 0, B, None), (.15, DEEP, B, None)], -h, h, cols=2)


@piece('pillar of WallPillar with cap and a lamp at its foot that lights it from below; stands on every joint, closes the row')
def wall_pillar_post(p):
    p.stack(0, 0, [(DEEP, .36, .37, .02), (0, .36, .37, .02, K, 'foot'), (.6, .36, .37, .02, K, 'foot'), (.66, .3, .31, .02, K, 'top'), (3.72, .3, .31, .02, A, None), (3.76, .34, .35, .02, K, 'mould'), (3.86, .34, .35, .02, K, 'mould'), (3.9, .3, .31, .02, K, 'top'), (4.12, .3, .31, .02, K, (.96, 1.18)), (4.17, .39, .4, 0, K, 'mould'), (4.3, .39, .4, 0, K, 'mould'), (4.42, .05, .05, 0, K, 'top')], K, uoff=.1)
    p.stack(0, -.72, [(-.6, .09, .07, 0), (.1, .09, .07, 0, I, 'iron'), (.16, .07, .05, 0, I, 'zinc')], I)


DIAMOND = lambda x, z, a, b: [(x - a, z), (x, z - b), (x + a, z), (x, z + b)]
FAT = [(0, -.01), (.015, .05), (.05, .075), (.09, .075), (.125, .05), (.14, -.01)]


@piece('tall wall of square fields with a carved diamond in each, the Salyan road below the cliff', post='WallDiamondPost', gate='GateStone')
def wall_diamond(p, H=3.2):
    h = p.L/2; f = [(-.24, DEEP), (-.24, 0, B, None), (-.24, .5, B, None), (-.17, .57, K, 'top'), (-.17, .72, K, 'mould'), (-.12, .76, K, 'top')] + courses(-.12, .76, H - .42, A, groove=.006, deep=.006) + [(-.16, H - .38, K, 'mould'), (-.16, H - .16, K, (.96, 1.18))]
    p.run(f + cap(-.16, H - .16, .07, .13, .15) + [(.15, 0, B, None), (.15, DEEP, B, None)], -h, h, cols=2); n = round(p.L/2.8); m = (.76 + H - .42)/2; b = (H - .42 - .76)/2 - .02
    for i in range(n):
        x = -h + 1.4 + 2.8*i; p.ring(DIAMOND(x, m, 1.2, b), FAT, -.12); p.ring(DIAMOND(x, m, .3, .32), [(0, -.01), (.03, .03), (.1, .035), (.12, -.01)], -.12)
        for q, r in zip(DIAMOND(x, m, .17, .19), DIAMOND(x, m, .17, .19)[1:] + DIAMOND(x, m, .17, .19)[:1]): p.face(K, [(q[0], -.115, q[1]), (r[0], -.115, r[1]), (x, -.2, m)], [(.1, .77), (.12, .77), (.11, .8)])
        if i: diamond_post(p, x - 1.4, H, .2)


def diamond_post(p, x, H, deep):
    l = [(DEEP, .21, deep + .09, .015), (0, .21, deep + .09, .015, B, None), (.52, .21, deep + .09, .015, B, None), (.58, .17, deep + .04, .015, K, 'top')]
    for k in range(int((H - .7)/.42)): z = .58 + .42*(k + 1); l += [(z - .012, .17, deep + .04, .015, K, 'plain'), (z, .155, deep + .025, .015, K, 'plain'), (z + .012, .17, deep + .04, .015, K, 'plain')]
    p.stack(x, 0, l + [(H + .06, .17, deep + .04, .015, K, (.9, 1.18)), (H + .1, .23, deep + .1, 0, K, 'mould'), (H + .2, .23, deep + .1, 0, K, 'mould'), (H + .3, .03, .03, 0, K, 'top')], K, uoff=.07)


@piece('pilaster of WallDiamond, stands on every joint, closes the row')
def wall_diamond_post(p, H=3.2): diamond_post(p, 0, H, .2)


@piece('wall with a long framed field between two diamonds over a foot of rough blocks, Salyan road', post='WallFramePost', gate='GateStone')
def wall_frame(p):
    h = p.L/2; f = [(-.19, DEEP), (-.19, 0, K, 'foot'), (-.19, .14, K, 'foot'), (-.24, .16, K, 'plain'), (-.24, .6, K, 'plain'), (-.15, .66, K, 'top'), (-.15, 1.0, K, (2.3, 2.64)), (-.15, 1.9, K, (3.02, 3.58)), (-.15, 2.28, K, (.8, 1.18))]
    p.run(f + cap(-.15, 2.28, .08, .14, .15) + [(.15, 0, B, None), (.15, DEEP, B, None)], -h, h, cols=3); s = [(0, -.01), (.01, .04), (.04, .055), (.08, .05), (.11, -.01)]
    for a, b in ((-1.75, -.12), (.12, 1.75)): p.ring([(a, .98), (b, .98), (b, 1.96), (a, 1.96)], s, -.15)
    for x in (-2.3, 2.3): p.ring(DIAMOND(x, 1.47, .43, .6), s, -.15)
    r = np.random.default_rng(int(p.shift*10) + 3); x = -h
    while x < h - .02:
        w = min(r.uniform(.38, .72), h - x); w = h - x if h - x - w < .3 else w; p.stone(x + .006, x + w - .006, .17, .59, -.24, r.uniform(.03, .07), .035, K, r.uniform(.8, 1.0), band='plain'); x += w


@piece('post of WallFrame, stands on every joint, closes the row')
def wall_frame_post(p):
    p.stack(0, 0, [(DEEP, .29, .29, .015), (0, .29, .29, .015, K, 'foot'), (.62, .29, .29, .015, K, 'foot'), (.68, .23, .23, .015, K, 'top'), (1.7, .23, .23, .015, K, 'plain'), (2.62, .23, .23, .015, K, (.3, 1.18)), (2.66, .28, .28, 0, K, 'mould'), (2.74, .28, .28, 0, K, 'mould'), (2.78, .31, .31, 0, K, 'mould'), (2.86, .31, .31, 0, K, 'mould'), (2.92, .05, .05, 0, K, 'top')], K, uoff=.2)


def grille_post(p, x): p.stack(x, 0, [(DEEP, .31, .27, .015), (0, .31, .27, .015, K, 'foot'), (.9, .31, .27, .015, K, 'foot'), (2.3, .31, .27, .015, A, None), (2.32, .34, .3, 0, K, 'mould'), (2.4, .34, .3, 0, K, 'mould'), (2.42, .3, .26, 0, K, 'top')], K, uoff=.13)


@piece('low wall with stone posts and an iron grille between them, in front of parks and offices', post='WallGrillePost', gate='GateGrille')
def wall_grille(p):
    h = p.L/2; f = [(-.2, DEEP), (-.2, 0, K, 'foot'), (-.2, .9, K, (2.02, 2.92))]; p.run(f + cap(-.2, .9, .05, .09, .2, slope=.02) + [(.2, 0, K, 'foot'), (.2, DEEP, K, 'foot')], -h, h, cols=2); grille_post(p, 0)
    for s in (-1, 1):
        x0, x1 = sorted((s*.29, s*h)); a, b = (x0, x1 - .29) if s > 0 else (x0 + .29, x1)
        for z in (1.12, 1.92, 2.12): p.bar((x0, 0, z), (x1, 0, z), .035, .02, I, 'iron', ends=False)
        n = 14
        for i in range(n): x = a + (b - a)*(i + .5)/n; p.bar((x, 0, 1.0), (x, 0, 2.3 + (.06 if i % 2 else 0)), .02, .026, I, 'iron', tip=.11)
        for i in range(0, n - 1, 2):
            q, r = a + (b - a)*(i + .5)/n, a + (b - a)*(i + 1.5)/n; p.bar((q, 0, 1.93), (r, 0, 2.11), .012, .012, I, 'iron', ends=False); p.bar((r, .012, 1.93), (q, .012, 2.11), .012, .012, I, 'iron', ends=False)


@piece('post of WallGrille, stands on every joint, closes the row')
def wall_grille_post(p): grille_post(p, 0)


def baluster(p, x, z0, z1, n=6):
    h = z1 - z0; p.lathe(x, 0, [(.055, z0 - .005), (.055, z0 + .1*h), (.035, z0 + .2*h), (.075, z0 + .45*h), (.035, z0 + .8*h), (.055, z0 + .9*h), (.055, z1 + .005)], n, K, 'plain', turn=tau/n/2)


@piece('breast wall with a carved zigzag and small round pillars on top, sea side of the Salyan road', post='WallZigzagPost')
def wall_zigzag(p):
    h = p.L/2; f = [(-.2, DEEP), (-.2, 0, K, 'foot'), (-.2, .28, K, (2.02, 2.4)), (-.15, .32, K, 'top'), (-.13, .36, K, 'mould'), (-.13, 1.04, K, 'plain'), (-.17, 1.07, K, 'mould'), (-.17, 1.13, K, 'mould'), (-.2, 1.16, K, 'mould'), (-.2, 1.22, K, 'mould'), (.2, 1.22, K, 'top'), (.2, 1.1, K, 'mould'), (.13, 1.06, K, 'mould'), (.13, 0, K, 'foot'), (.2, DEEP, K, 'foot')]; p.run(f, -h, h, cols=2)
    p.ring([(-h, .5), (-1.62, .5), (-1.05, .93), (-.42, .5), (.42, .5), (1.05, .93), (1.62, .5), (h, .5)], [(-.065, -.01), (-.05, .065), (.05, .065), (.065, -.01)], -.13, closed=False)
    for x in (-1.36, -1.05, -.74, -.2, .2, .74, 1.05, 1.36): p.bar((x, -.13, .37), (x, -.13, 1.03), .035, .03, K, 'plain', ends=False)
    for i in range(10): baluster(p, -h + p.L*(i + .5)/10, 1.22, 1.56)
    p.run([(-.13, 1.56), (-.13, 1.62, K, 'mould'), (-.17, 1.65, K, 'mould'), (-.17, 1.7, K, 'mould'), (0, 1.73, K, 'top'), (.17, 1.7, K, 'top'), (.17, 1.65, K, 'mould'), (.13, 1.56, K, 'mould'), (-.13, 1.56, K, 'mould')], -h, h)


def ball(p, z, r, n=10):
    p.lathe(0, 0, [(r*.5, z - .01), (r*.38, z + r*.25), (r*.62, z + r*.42)] + [(r*cos(a), z + r*1.2 + r*sin(a)) for a in np.linspace(-.6, pi/2 - .001, 6)[:-1]] + [(0, z + 2.2*r)], n, K, 'plain')


@piece('post of WallZigzag with a stone ball, stands on every joint, closes the row')
def wall_zigzag_post(p):
    p.stack(0, 0, [(DEEP, .24, .27, .015), (0, .24, .27, .015, K, 'foot'), (.42, .24, .27, .015, K, 'foot'), (.44, .22, .25, .015, K, 'plain'), (.82, .22, .25, .015, K, 'plain'), (.84, .24, .27, .015, K, 'plain'), (1.58, .24, .27, .015, K, (.5, 1.18)), (1.62, .29, .32, 0, K, 'mould'), (1.68, .29, .32, 0, K, 'mould'), (1.72, .33, .36, 0, K, 'mould'), (1.8, .33, .36, 0, K, 'mould'), (1.9, .13, .13, 0, K, 'top')], K, uoff=.3); ball(p, 1.9, .13)


@piece('bare wall of sawn limestone blocks, no plaster, the yard walls of the old quarters', post='WallBlockPost', gate='GateYard')
def wall_block(p, seed=1):
    h = p.L/2; r = np.random.default_rng(seed); H = 2.2; y = -.11
    p.run([(y, DEEP), (y, 0, B, None), (y, .4, B, None), (y, 1.4, B, None), (y, H, B, None), (-y, H, B, None), (-y, 0, B, None), (-y, DEEP, B, None)], -h, h, cols=2)
    row = sorted({((a - p.shift + h) % T.M - h, c, d) for a, b, c, d in T.kubik()}, key=lambda q: (q[1], q[0]))
    for x, c, d in row:
        if d > H + .3 or r.random() > (1 if c > H - .01 else .2): continue
        for x0, x1, cut in [(x, x + .4, (False, False))] if x + .4 <= h + 1e-6 else [(x, h, (False, True)), (-h, x + .4 - 2*h, (True, False))]:
            if x1 - x0 < .05: continue
            if c > H - .01:          # the last course, each block a little askew; some have fallen
                if x + .4 <= h and r.random() < .12: continue
                t = 0 if any(cut) else r.uniform(.0, .1); w = 0 if any(cut) else .006; z = H + .2 + (0 if any(cut) else r.uniform(-.012, .01)); q = lambda X, Y, Z: (X, Y*(1 - t), Z)
                P = [(x0 + w, y), (x1 - w, y), (x1 - w, -y), (x0 + w, -y)]
                for i in range(4):
                    if (i == 1 and cut[1]) or (i == 3 and cut[0]): continue
                    a, b = P[i], P[(i + 1) % 4]; p.face(B, [q(*a, H), q(*b, H), q(*b, z), q(*a, z)], [(p.u(a[0] + a[1]), H/4), (p.u(b[0] + b[1]), H/4), (p.u(b[0] + b[1]), (H + .2)/4), (p.u(a[0] + a[1]), (H + .2)/4)], r.uniform(.85, 1.1) if i else .95)
                p.face(B, [q(*a, z) for a in P], [(p.u(a[0]), (H + .02 + (a[1] - y)*.7)/4) for a in P], .8)
            elif not any(cut) and c > .02: p.stone(x0 + .008, x1 - .008, c + .008, d - .008, y, r.uniform(.006, .022), .01, B, r.uniform(.88, 1.1))


@piece('pier of bare blocks for WallBlock, for ends, corners and every fourth or fifth joint')
def wall_block_post(p):
    p.stack(0, 0, [(DEEP, .2, .2, 0), (0, .2, .2, 0, B, None), (.6, .21, .2, 0, B, None), (1.4, .2, .205, 0, B, None), (2.6, .205, .2, 0, B, None), (2.61, .235, .23, 0, K, 'mould'), (2.68, .235, .23, 0, K, 'mould'), (2.72, .1, .1, 0, K, 'top')], B, uoff=.2)


# ---- gates ------------------------------------------------------------------------------------------------------

def leaf(p, x0, x1, z0, z1, y, band):
    p.stack((x0 + x1)/2, y, [(z0, (x1 - x0)/2, .02, 0), (z1, (x1 - x0)/2, .02, 0, I, band)], I, floor=True)


@piece('closed steel gate between two stone pillars, for the tall walls; put it in place of a length', length=6.)
def gate_stone(p):
    for x in (-2.55, 2.55): p.stack(x, 0, [(DEEP, .4, .4, .02), (0, .4, .4, .02, K, 'foot'), (.6, .4, .4, .02, K, 'foot'), (.66, .34, .34, .02, K, 'top'), (3.6, .34, .34, .02, A, None), (3.65, .4, .4, .02, K, 'mould'), (3.75, .4, .4, .02, K, 'mould'), (3.8, .34, .34, .02, K, 'top'), (4.05, .34, .34, .02, K, (.93, 1.18)), (4.1, .44, .44, 0, K, 'mould'), (4.24, .44, .44, 0, K, 'mould'), (4.4, .06, .06, 0, K, 'top')], K, uoff=.1)
    fr = [(0, -.004), (.01, .03), (.05, .03), (.06, -.004)]
    for s in (-1, 1):
        a, b = sorted((s*.012, s*2.23)); leaf(p, a, b, .07, 2.95, -.03, 'brown')
        for z0, z1 in ((.2, .95), (1.1, 2.3)): p.ring([(a + .12, z0), (b - .12, z0), (b - .12, z1), (a + .12, z1)], fr, -.05, I, 'brown')
        p.ring(DIAMOND((a + b)/2, 1.7, .7, .42), fr, -.05, I, 'brown')
        for i in range(12): x = a + (b - a)*(i + .5)/12; p.bar((x, -.03, 2.94), (x, -.03, 3.2), .022, .022, I, 'brown', tip=.1)
        p.bar((s*.09, -.09, 1.3), (s*.09, -.09, 1.62), .03, .03, I, 'zinc')
        p.run([(-.21, DEEP), (-.21, 0, K, 'foot'), (-.21, .5, K, 'foot'), (-.15, .56, K, 'top'), (-.15, 2.98, K, 'plain'), (-.15, 3.4, K, (.76, 1.18))] + cap(-.15, 3.4, .09, .17, .15) + [(.15, 0, K, 'foot'), (.15, DEEP, K, 'foot')], *((-3., -2.7) if s < 0 else (2.7, 3.)))


@piece('steel yard gate with rings, painted cream, between two piers of bare blocks, for WallBlock; put it in place of a length', length=4.)
def gate_yard(p, band='cream', pier=True):
    for x in (-1.795, 1.795) if pier else (): p.stack(x, 0, [(DEEP, .2, .2, 0), (0, .2, .2, 0, B, None), (1.3, .205, .2, 0, B, None), (2.7, .2, .2, 0, B, None)], B, uoff=.2)
    fr = [(0, -.004), (.006, .014), (.028, .014), (.034, -.004)]
    for s in (-1, 1):
        a, b = sorted((s*.006, s*1.59)); leaf(p, a, b, .06, 2.08, 0, band); p.bar((a, 0, 2.5), (b, 0, 2.5), .04, .04, I, band); p.bar(((b if s > 0 else a) - s*.02, 0, 2.07), ((b if s > 0 else a) - s*.02, 0, 2.5), .04, .04, I, band, ends=False); p.bar((s*.026, 0, 2.07), (s*.026, 0, 2.5), .04, .04, I, band, ends=False)
        for i in range(1, 8): x = a + (b - a)*i/8; p.bar((x, 0, 2.07), (x, 0, 2.49), .014, .014, I, band, ends=False)
        for rad in (.36, .68):
            t = np.linspace(-pi/2, pi/2, 9); q = [(s*(.03 + rad*cos(v)), 1.05 + rad*sin(v)) for v in t]; p.ring(q if s > 0 else q[::-1], [(0, -.004), (.006, .011), (.028, .011), (.034, -.004)], -.02, I, band, closed=False)
        for z in (.55, 1.55): p.bar((s*.8 + (0 if z else 0), -.02, z), (s*1.5, -.02, z), .024, .026, I, band)
        p.ring([(a + .06, .12), (b - .06, .12), (b - .06, 2.02), (a + .06, 2.02)], fr, -.02, I, band)
    p.bar((.12, -.05, 1.0), (.12, -.05, 1.16), .022, .03, I, 'zinc')
    if pier:
        for x0, x1 in ((-2., -1.9), (1.9, 2.)): p.run([(-.11, DEEP), (-.11, 0, B, None), (-.11, 2.4, B, None), (.11, 2.4, B, None), (.11, 0, B, None), (.11, DEEP, B, None)], x0, x1)


@piece('iron gate of two leaves for WallGrille; put it in place of a length', length=5.)
def gate_grille(p):
    for x in (-2., 2.): p.stack(x, 0, [(DEEP, .33, .3, .015), (0, .33, .3, .015, K, 'foot'), (.6, .33, .3, .015, K, 'foot'), (2.6, .33, .3, .015, A, None), (2.64, .4, .37, 0, K, 'mould'), (2.76, .4, .37, 0, K, 'mould'), (2.84, .05, .05, 0, K, 'top')], K, uoff=.13)
    for s in (-1, 1):
        p.run([(-.2, DEEP), (-.2, 0, K, 'foot'), (-.2, .9, K, (2.02, 2.92))] + cap(-.2, .9, .05, .09, .2, slope=.02) + [(.2, 0, K, 'foot'), (.2, DEEP, K, 'foot')], *((-2.5, -2.2) if s < 0 else (2.2, 2.5)))
        a, b = sorted((s*.015, s*1.66)); leaf(p, a, b, .1, .62, 0, 'iron')
        for z in (.66, 1.75, 2.1): p.bar((a, 0, z), (b, 0, z), .04, .03, I, 'iron')
        for i in range(12): x = a + .02 + (b - a - .04)*i/11; p.bar((x, .002, .6), (x, .002, 2.25), .022, .022, I, 'iron', tip=.12)
        d = DIAMOND((a + b)/2, 1.2, .34, .42); [p.bar((u[0], -.018, u[1]), (v[0], -.018, v[1]), .035, .022, I, 'iron') for u, v in zip(d, d[1:] + d[:1])]


# ---- walls that hold back the hill: the front face stands at y = 0, the hill is behind ---------------------------

def torus(y, z, r, n=5): return [(y - r*sin(a), z + r - r*cos(a), K, (1.62 + .3*i/n, 1.62 + .3*(i + 1)/n)) for i, a in enumerate(np.linspace(0, pi, n + 1)[1:])]


@piece('retaining wall of rough limestone with a round band and a breast wall on top, the avenue at its underpasses', post='RetainRoughPost', stretch=dict(z=[1.95, 2.35], material=R, uv_per_metre=.25))
def retain_rough(p, seed=1):
    h = p.L/2; r = np.random.default_rng(seed); H = 3.2
    p.run([(-.13, DEEP), (-.13, 0, K, 'mould'), (-.13, .3, K, 'mould'), (0, .35, K, 'top'), (0, .7, R, None), (0, 1.95, R, None), (0, 2.35, R, None), (-.02, 2.37, K, 'mould')] + torus(-.02, 2.37, .09) + [(0, 2.57, K, 'top'), (0, 3.03, R, None)] + [(-.07, 3.05, K, 'mould'), (-.07, 3.17, K, 'mould'), (-.04, H, K, 'top'), (.45, H, K, 'top'), (.45, 0, C, None), (.45, DEEP, C, None)], -h, h, cols=2)
    for a, b, c, d in T.rubble():
        x = (a - p.shift + h) % T.M - h
        if c > .36 and d < 1.94 and x + b - a < h and r.random() < .32: p.stone(x + .008, x + b - a - .008, c + .008, d - .008, 0, r.uniform(.012, .04), .016, R, r.uniform(.85, 1.15))
    x = -h
    for w in (1., 1., 1., 1.): p.stone(x + .008, x + w - .008, .012, .29, -.13, .03, .025, K, r.uniform(.9, 1.06)); x += w


@piece('pier of RetainRough with plinth blocks, brackets, a white garland and a stone vase, every 12 to 16 m', stretch=dict(z=[1.15, 1.35], material=A, uv_per_metre=.25))
def retain_rough_post(p):
    p.stack(0, .1, [(DEEP, .95, .42, .01), (0, .95, .42, .01, K, 'mould'), (.2, .95, .42, .01, K, 'mould'), (.24, .84, .32, 0, K, 'top'), (.27, .8, .28, .01, A, None), (1.15, .8, .28, .01, A, None), (1.35, .8, .28, .01, A, None), (2.36, .8, .28, .01, A, None), (2.4, .88, .36, 0, K, 'mould'), (2.44, .94, .42, .04, K, 'mould'), (2.52, .94, .42, .04, K, 'mould'), (2.57, .84, .3, 0, K, 'top'), (3.05, .84, .3, .01, A, None), (3.08, .9, .38, 0, K, 'mould'), (3.2, .9, .38, 0, K, 'mould'), (3.24, .72, .3, 0, K, 'top'), (3.72, .66, .27, .01, A, None), (3.86, .6, .24, .01, K, 'plain'), (3.9, .34, .24, 0, K, 'top'), (4.12, .3, .22, .01, K, 'plain'), (4.15, .36, .28, 0, K, 'mould'), (4.22, .36, .28, 0, K, 'mould'), (4.24, .3, .24, 0, K, 'top')], A, uoff=.2)
    for i in range(3): p.stone(-.785 + .53*i, -.785 + .53*i + .51, .26, .62, -.18, .1, .025, K, (.94, 1.04, .98)[i])
    for x in (-.62, -.31, 0, .31, .62): p.bar((x, -.21, 2.2), (x, -.21, 2.41), .12, .14, K, 'mould')
    p.lathe(0, .1, [(.13, 4.2), (.07, 4.3), (.09, 4.38), (.2, 4.5), (.23, 4.62), (.2, 4.64), (.24, 4.7), (.24, 4.76), (.1, 4.8), (.05, 4.84), (.06, 4.88), (0, 4.93)], 10, K, 'plain')
    # garland: a soft rope of leaves between two scrolls with tassels
    c, n, w = [(x, 1.66 - .24*(1 - (x/.44)**2), .075 + .035*(1 - (x/.44)**2)) for x in np.linspace(-.44, .44, 11)], 6, []
    for i, (x, z, q) in enumerate(c):
        a, b = c[max(i - 1, 0)], c[min(i + 1, 10)]; t = np.array([b[0] - a[0], 0, b[1] - a[1]]); t /= np.linalg.norm(t); m = np.array([-t[2], 0, t[0]]); q = q*(1.1 if i % 2 else .9); w.append([(x + m[0]*q*cos(v), -.2 - q*.9*sin(v), z + m[2]*q*cos(v)) for v in np.linspace(-.35, pi + .35, n)])
    for i in range(10):
        for k in range(n - 1): p.face(K, [w[i][k + 1], w[i + 1][k + 1], w[i + 1][k], w[i][k]], [(i*.03, .93), (i*.03 + .03, .93), (i*.03 + .03, .96), (i*.03, .96)])
    p.face(K, w[0], [(.3 + .01*k, .94) if k % 2 else (.3 + .01*k, .95) for k in range(n)]); p.face(K, w[10][::-1], [(.3 + .01*k, .94) if k % 2 else (.3 + .01*k, .95) for k in range(n)])
    v = [(.0 + (.15 if i % 2 == 0 else .062)*sin(i*tau/10), 1.84 + (.15 if i % 2 == 0 else .062)*cos(i*tau/10)) for i in range(10)]
    for i in range(10): p.face(K, [(v[i][0], -.175, v[i][1]), (0, -.24, 1.84), (v[(i + 1) % 10][0], -.175, v[(i + 1) % 10][1])], [(.2, .94), (.21, .96), (.22, .94)])
    for x in (-.47, .47):
        p.stack(x, -.2, [(1.12, .06, .05, 0), (1.46, .045, .045, 0, K, 'white'), (1.52, .06, .06, 0, K, 'white')], K, floor=True)
        d = [(x + .11*cos(v), 1.66 + .13*sin(v)) for v in np.arange(8)*tau/8]; p.ring(d, [(0, -.01), (.0, .07), (.06, .09), (.07, .05), (.1, .1)], -.18, K, 'white')


@piece('retaining wall of smooth cut stone with open joints and a cap, below the cemetery hill and in the upper town', post='RetainSmoothPost', stretch=dict(z=[2.02, 2.38], material=A, uv_per_metre=.25))
def retain_smooth(p):
    h = p.L/2; p.run([(-.09, DEEP), (-.09, 0, K, 'foot'), (-.09, .36, K, (2.02, 2.38)), (0, .42, K, 'top')] + courses(0, .42, 2.02, A, groove=.014, deep=.018) + [(0, 2.38, A, None), (0, 2.42, K, 'mould'), (-.0, 2.8, K, (.8, 1.18))] + [(-.05, 2.82, K, 'mould'), (-.05, 2.87, K, 'mould'), (-.09, 2.89, K, 'mould'), (-.09, 3.0, K, 'mould'), (.45, 3.03, K, 'top'), (.45, 0, C, None), (.45, DEEP, C, None)], -h, h, cols=2)
    r = np.random.default_rng(4)
    for a, b, c, d in T.ashlar():
        x = (a - p.shift + h) % T.M - h
        if .42 < c + .05 and d < 2.02 and x + .8 <= h + 1e-6 and r.random() < .3: p.stone(x + .006, x + .794, c + .016, d - .016, 0, r.uniform(.006, .012), .008, A, r.uniform(.93, 1.05))


@piece('leaning buttress of RetainSmooth, every 8 to 12 m and at the ends', stretch=dict(z=[1.0, 1.2], material=A, uv_per_metre=.25))
def retain_smooth_post(p):
    p.stack(0, .08, [(DEEP, .42, .5, .02), (0, .42, .5, .02, K, 'foot'), (.36, .42, .5, .02, K, 'foot'), (.42, .36, .44, .02, K, 'top'), (1.0, .36, .38, .02, A, None), (1.2, .36, .36, .02, A, None), (2.78, .36, .2, .02, A, None), (2.82, .42, .26, 0, K, 'mould'), (2.94, .42, .26, 0, K, 'mould'), (3.04, .36, .2, 0, K, 'top'), (3.2, .3, .16, 0, K, 'top')], A, uoff=.15)


@piece('leaning retaining wall of concrete blocks with a split face and a cap, seafront road below the funicular hill', post='RetainSplitPost', stretch=dict(z=[2.4, 2.8], material=S, uv_per_metre=.25, along=[0, .12, 1]))
def retain_split(p):
    h = p.L/2; y = lambda z: .12*z; r = np.random.default_rng(6)
    p.run([(y(DEEP), DEEP), (0, 0, S, None), (y(.4), .4, S, None), (y(1.4), 1.4, S, None), (y(2.4), 2.4, S, None), (y(2.8), 2.8, S, None), (y(2.8) - .06, 2.81, K, 'white'), (y(2.8) - .06, 2.96, K, 'white'), (y(2.8) - .03, 3.0, K, 'white'), (.75, 3.0, K, 'top'), (.75, 0, C, None), (.75, DEEP, C, None)], -h, h, cols=2)


@piece('end and corner pier of RetainSplit', stretch=dict(z=[2.4, 2.8], material=S, uv_per_metre=.25))
def retain_split_post(p): p.stack(0, .33, [(DEEP, .3, .42, 0), (0, .3, .42, 0, S, None), (2.4, .3, .42, 0, S, None), (2.8, .3, .42, 0, S, None), (2.82, .36, .48, 0, K, 'white'), (3.02, .36, .48, 0, K, 'white'), (3.1, .1, .2, 0, K, 'top')], S)


def pipe(p, x, y, z, r=.055, out=.09, n=6):
    a = np.arange(n)*tau/n + .5; c = lambda q, Y: [(x + q*cos(t), Y, z + q*sin(t)) for t in a]; O0, O1, I1, I0 = c(r, y + .01), c(r, y - out), c(r*.72, y - out), c(r*.72, y - out + .05); v = 3.25/4
    for i in range(n):
        j = (i + 1) % n
        for P, Q in ((O0, O1), (O1, I1), (I1, I0)): p.face(I, [P[j], P[i], Q[i], Q[j]][::-1], [(i*.02, v), (i*.02 + .02, v), (i*.02 + .02, v + .02), (i*.02, v + .02)], .8)
    p.face(I, I0, [(.3 + .004*cos(t), .06 + .004*sin(t)) for t in a], .25)


@piece('retaining wall of plain concrete with drains and water stains, new roads and yards', post='RetainConcretePost', stretch=dict(z=[2.0, 2.6], material=C, uv_per_metre=.25))
def retain_concrete(p):
    h = p.L/2; g, d = .035, .025; Z = [(DEEP, 0), (0, .5), (.5, 1.33), (1.33, 2.0), (2.0, 2.6), (2.6, 2.82)]
    for a, b in Z:
        for x0, x1, y0, y1 in ((-h, -h + g, d, 0), (-h + g, 0, 0, 0), (0, h - g, 0, 0), (h - g, h, 0, d)): p.face(C, [(x0, y0, a), (x1, y1, a), (x1, y1, b), (x0, y0, b)], [(p.u(x0), a/4), (p.u(x1), a/4), (p.u(x1), b/4), (p.u(x0), b/4)])
    for x0, x1, y0, y1 in ((-h, -h + g, d, 0), (h - g, h, 0, d)): pass
    p.run([(d + .01, 2.815), (-.05, 2.82, C, None), (-.05, 2.98, C, None), (-.03, 3.0, C, None), (.35, 3.0, C, None), (.35, 0, C, None), (.35, DEEP, C, None)], -h, h, cols=2)
    for x in (-1, 1):
        for z in (.55, 1.62): pipe(p, x, 0, z)


@piece('end and corner pier of RetainConcrete', stretch=dict(z=[2.0, 2.6], material=C, uv_per_metre=.25))
def retain_concrete_post(p): p.stack(0, .15, [(DEEP, .22, .22, .02), (0, .22, .22, .02, C, None), (2.0, .22, .22, .02, C, None), (2.6, .22, .22, .02, C, None), (3.08, .22, .22, .02, C, None), (3.1, .2, .2, .02, C, None)], C)


@piece('white steel railing on a low kerb, stands on top of RetainSplit and along the sea road; zero is the top of the wall', deep=-.02)
def rail_white(p):
    h = p.L/2; p.run([(-.12, -.02), (-.12, .1, K, 'white'), (.12, .1, K, 'white'), (.12, -.02, K, 'white')], -h, h)
    for i in range(3):
        x = -h + p.L*(i + .5)/3; q = [(.03, .09), (-.02, .4), (-.01, .7), (.07, 1.0)]
        for k, ((y0, z0), (y1, z1)) in enumerate(zip(q, q[1:])): p.bar((x, y0, z0), (x, y1, z1), .038 - .005*k, .09, K, 'white')
    for y, z in ((-.035, .3), (-.055, .52), (-.05, .74)): p.bar((-h, y, z), (h, y, z), .035, .035, K, 'white', ends=False)
    p.bar((-h, .06, 1.01), (h, .06, 1.01), .06, .06, K, 'white', ends=False)


# ---- stairs: they climb to +y; each next flight stands 1.8 m further and 1 m higher -------------------------------

@piece('stone stairs 2 m wide between two low walls, one metre of height', axis='y', next=[0, 1.8, 1.0])
def stair_flight(p, n=6):
    r, t = 1/n, 1.8/n
    for i in range(n):
        y, z = i*t, i*r; q = (.96, 1.03, .99, 1.05, .94, 1.0)[i]
        p.face(K, [(-1, y, z), (1, y, z), (1, y, z + r - .035), (-1, y, z + r - .035)], [(p.u(-1), .52), (p.u(1), .52), (p.u(1), .545), (p.u(-1), .545)], .9*q)
        p.face(K, [(-1, y, z + r - .035), (1, y, z + r - .035), (1, y - .025, z + r - .03), (-1, y - .025, z + r - .03)], [(p.u(-1), .405), (p.u(1), .405), (p.u(1), .41), (p.u(-1), .41)], .8)
        p.face(K, [(-1, y - .025, z + r - .03), (1, y - .025, z + r - .03), (1, y - .025, z + r), (-1, y - .025, z + r)], [(p.u(-1), .41), (p.u(1), .41), (p.u(1), .42), (p.u(-1), .42)], q)
        p.face(K, [(-1, y - .025, z + r), (1, y - .025, z + r), (1, y + t, z + r), (-1, y + t, z + r)], [(p.u(-1) + .13*i, .755), (p.u(1) + .13*i, .755), (p.u(1) + .13*i, .82), (p.u(-1) + .13*i, .82)], q)
    cheeks(p, 1.8, 1.)


def cheeks(p, Y, Z):
    """The low walls on both sides of stairs."""
    for s in (-1, 1):
        w = [(1., -.2), (1., .55), (.96, .56), (.96, .66), (1.34, .66), (1.34, .56), (1.3, .55), (1.3, 0), (1.3, DEEP)]; L = 0
        for k, (a, b) in enumerate(zip(w, w[1:])):
            q = [(s*a[0], 0, a[1]), (s*a[0], Y, a[1] + Z), (s*b[0], Y, b[1] + Z), (s*b[0], 0, b[1])]
            if k == 0: q[0], q[1] = (s, 0, -.2), (s, Y, Z - .2)
            m, v = (A, None) if k in (0, 6, 7) else (K, 'top' if k == 3 else 'mould')
            if v is None: uv = [((c[1] + .3*s)/4, c[2]/4) for c in q]
            else: lo, hi = strip(v); uv = [(0, lo/4), (Y/4, lo/4), (Y/4, hi/4), (0, hi/4)]
            if s < 0: q, uv = q[::-1], uv[::-1]
            p.face(m, q[::-1], uv[::-1])


@piece('landing between two flights, 2 m wide, 1.2 m deep', axis='y', next=[0, 1.2, 0.])
def stair_landing(p): p.face(A, [(-1, 0, 0), (1, 0, 0), (1, 1.2, 0), (-1, 1.2, 0)], [(.05, .11), (.55, .11), (.55, .41), (.05, .41)]); cheeks(p, 1.2, 0.)


@piece('post at the foot and the head of the stairs; one on each side, x = -1.15 and 1.15')
def stair_post(p): p.stack(0, 0, [(DEEP, .2, .2, .012), (0, .2, .2, .012, K, 'foot'), (.72, .2, .2, .012, K, 'foot'), (.76, .25, .25, 0, K, 'mould'), (.86, .25, .25, 0, K, 'mould'), (.94, .05, .05, 0, K, 'top')], K, uoff=.1)


# ---- screens and fences -------------------------------------------------------------------------------------------

def ribs(p, z0, z1, y, pitch, deep, band, flat=.5, top=True):
    """Folded sheet, seen from both sides. Without `top` its upper edge must hide under a trim."""
    h = p.L/2; n = round(p.L/pitch); lo, hi = strip(band); P = []; t = .012
    for i in range(n): x = -h + i*pitch; P += [(x, 0), (x + pitch*flat*.8, 0), (x + pitch*.5, deep), (x + pitch*(.5 + flat*.8), deep)]
    P.append((h, 0))
    for (a, da), (b, db) in zip(P, P[1:]):
        ua, ub = (a + p.shift)/p.L, (b + p.shift)/p.L
        p.face(I, [(a, y - da, z0), (b, y - db, z0), (b, y - db, z1), (a, y - da, z1)], [(ua, lo/4), (ub, lo/4), (ub, hi/4), (ua, hi/4)])
        p.face(I, [(b, y - db + t, z0), (a, y - da + t, z0), (a, y - da + t, z1), (b, y - db + t, z1)], [(ub, lo/4), (ua, lo/4), (ua, hi/4), (ub, hi/4)], .85)
        if top: p.face(I, [(a, y - da, z1), (b, y - db, z1), (b, y - db + t, z1), (a, y - da + t, z1)], [(ua, hi/4), (ub, hi/4), (ub, hi/4 - .002), (ua, hi/4 - .002)])


@piece('tall screen of folded steel sheet, sand grey, that hides the land beside the Salyan road', post='ScreenMetalPost', deep=-.6)
def screen_metal(p):
    ribs(p, -.6, 4.02, 0, .25, .04, 'beige', top=False)
    h = p.L/2; [p.run([(-.055, z), (-.055, z + w, I, 'beige'), (.03, z + w, I, 'beige'), (.03, z, I, 'beige'), (-.055, z, I, 'beige')], -h, h, uscale=4/p.L) for z, w in ((2.0, .035), (3.99, .08))]
    for z in (.5, 1.9, 3.7): p.bar((-h, .055, z), (h, .055, z), .06, .05, I, 'zinc', ends=False)


@piece('steel post behind ScreenMetal with its foot, on every joint', deep=-.6)
def screen_metal_post(p):
    p.bar((0, .16, -.6), (0, .16, 4.05), .12, .12, I, 'zinc'); p.bar((0, 1.3, -.1), (0, .2, 2.6), .07, .07, I, 'zinc')


def tin(band, colour):
    @piece(f'fence of folded {colour} tin round a building site', post='FenceTinPost', deep=-.6)
    def f(p):
        h = p.L/2; ribs(p, -.6, 2.2, 0, .2, .035, band, .45)
        for z in (.35, 1.1, 1.9): p.bar((-h, .045, z), (h, .045, z), .05, .05, I, 'brown', ends=False)
    return f


@piece('steel post of the tin fence, behind every joint', deep=-1.)
def fence_tin_post(p): p.bar((0, .1, -1.), (0, .1, 2.15), .06, .06, I, 'brown')


@piece('green welded mesh fence of building plots, yards and pitches', post='FenceMeshPost', deep=-.05)
def fence_mesh(p):
    h = p.L/2; w = .006
    def wire(a, b, n=(0, 0, 1)):
        a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.linalg.norm(b - a); q = np.array((1., 0, 0)) if abs(d[2]) > .5 else np.array((0, 0, 1.)); r = np.cross(d, q); c = [q*cos(t)*w + r*sin(t)*w for t in np.arange(3)*tau/3]
        for i in range(3): j = (i + 1) % 3; p.face(I, [a + c[i], a + c[j], b + c[j], b + c[i]], [(a[0]/4, .18), (a[0]/4 + .01, .18), (a[0]/4 + .01, .2), (a[0]/4, .2)])
    N = 42
    for i in range(N): x = -h + p.L*(i + .5)/N; wire((x, 0, -.05), (x, 0, 2.03))
    for z in (.05, .25, .45, .65, .85, 1.05, 1.25, 1.45, 1.65, 1.85, 2.0): wire((-h, -w, z), (h, -w, z))
    for z in (.25, 1.05, 1.85):
        for y, dz in ((-.028, .035), ): wire((-h, y, z + dz), (h, y, z + dz)); 


@piece('post of the mesh fence, on every joint', deep=-1.)
def fence_mesh_post(p): p.bar((0, .035, -1.), (0, .035, 2.1), .06, .04, I, 'green'); p.stack(0, .035, [(2.095, .034, .024, 0), (2.12, .034, .024, 0, I, 'iron')], I, floor=True)


# ---- low walls ----------------------------------------------------------------------------------------------------

@piece('breast wall of smooth stone, 1.1 m, at the foot of the hills and along the Salyan road', post='ParapetPost')
def parapet(p): h = p.L/2; p.run([(-.18, DEEP), (-.18, 0, K, 'foot'), (-.18, .16, K, (2.02, 2.2)), (-.14, .19, K, 'top'), (-.14, .9, K, (2.2, 2.92)), (-.17, .92, K, 'mould'), (-.17, .97, K, 'mould'), (-.2, .99, K, 'mould'), (-.2, 1.08, K, 'mould'), (-.16, 1.1, K, 'top'), (.16, 1.1, K, 'top'), (.2, 1.08, K, 'top'), (.2, .99, K, 'mould'), (.14, .95, K, 'mould'), (.14, 0, K, 'foot'), (.14, DEEP, K, 'foot')], -h, h, cols=2)


@piece('post of Parapet with a stone ball, on every joint, closes the row')
def parapet_post(p):
    p.stack(0, 0, [(DEEP, .24, .24, .015), (0, .24, .24, .015, K, 'foot'), (.3, .24, .24, .015, K, 'foot'), (.33, .205, .205, .015, K, 'top'), (1.25, .205, .205, .015, K, (.3, 1.18)), (1.28, .235, .235, 0, K, 'mould'), (1.33, .235, .235, 0, K, 'mould'), (1.37, .265, .265, 0, K, 'mould'), (1.45, .265, .265, 0, K, 'mould'), (1.54, .1, .1, 0, K, 'top')], K, uoff=.25); ball(p, 1.54, .1, 8)


@piece('low plain stone wall, 60 cm, in front of lawns and gardens', post='ParapetLowEnd')
def parapet_low(p): h = p.L/2; p.run([(-.16, DEEP), (-.16, 0, A, None), (-.16, .2, A, None), (-.16, .5, A, None), (-.19, .51, K, 'mould'), (-.19, .59, K, 'mould'), (-.17, .61, K, 'top'), (.17, .61, K, 'top'), (.19, .59, K, 'top'), (.19, .51, K, 'mould'), (.16, .5, K, 'mould'), (.16, 0, A, None), (.16, DEEP, A, None)], -h, h, cols=2)


@piece('low garden wall of rough-hewn blocks with a smooth cap, 1 m, streets of the centre; on a slope it goes in steps', post='ParapetRoughEnd')
def parapet_rough(p, seed=1):
    h = p.L/2; r = np.random.default_rng(seed); p.run([(-.17, DEEP), (-.17, 0, K, 'plain'), (-.17, .84, K, 'plain'), (-.21, .86, K, 'mould'), (-.21, .9, K, 'mould'), (-.24, .92, K, 'mould'), (-.24, 1.0, K, 'mould'), (-.2, 1.02, K, 'top'), (.2, 1.02, K, 'top'), (.24, 1.0, K, 'top'), (.24, .9, K, 'mould'), (.17, .87, K, 'mould'), (.17, 0, K, 'foot'), (.17, DEEP, K, 'foot')], -h, h, cols=2)
    for k in range(3):
        w = np.array([.3]*12) + np.random.default_rng(seed + 10*k).uniform(-.07, .07, 12); w *= p.L/w.sum(); x = -h
        for q in w: p.stone(x + .006, x + q - .006, .28*k + .006, .28*k + .274, -.17, r.uniform(.03, .055), r.uniform(.035, .07), K, r.uniform(.84, 1.06), band='plain'); x += q


@piece('end, corner and step block of ParapetRough')
def parapet_rough_end(p): p.stack(0, 0, [(DEEP, .23, .23, .02), (0, .23, .23, .02, K, 'foot'), (.9, .23, .23, .02, K, 'foot'), (.92, .27, .27, 0, K, 'mould'), (1.04, .27, .27, 0, K, 'mould'), (1.07, .23, .23, 0, K, 'top')], K, uoff=.1)


@piece('end and corner block of ParapetLow')
def parapet_low_end(p): p.stack(0, 0, [(DEEP, .21, .21, .012), (0, .21, .21, .012, A, None), (.56, .21, .21, .012, A, None), (.58, .24, .24, 0, K, 'mould'), (.67, .24, .24, 0, K, 'mould'), (.7, .19, .19, 0, K, 'top')], A, uoff=.1)


@piece('balustrade of yellow limestone, 0.97 m: turned balusters between a foot and a handrail, along the lawns of the seaside squares', post='BalustradePost')
def balustrade(p):
    h = p.L/2; n = round(p.L/.25); z0, z1 = .14, .75
    p.run([(-.17, DEEP), (-.17, 0, K, 'foot'), (-.17, .115, K, 'foot'), (-.15, z0, K, 'mould'), (.15, z0, K, 'top'), (.17, .115, K, 'mould'), (.17, 0, K, 'foot'), (.17, DEEP, K, 'foot')], -h, h, cols=2)
    for i in range(n):
        x = -h + p.L*(i + .5)/n; p.stack(x, 0, [(z0 - .01, .072, .072, 0), (z0 + .045, .072, .072, 0, K, 'plain')], K); p.lathe(x, 0, [(.046, z0 + .035), (.083, z0 + .17), (.070, z0 + .29), (.037, z0 + .45), (.040, z0 + .52), (.066, z1 + .008)], 8, K, 'plain', turn=tau/16)
    p.run([(-.10, z1), (-.10, .795, K, 'mould'), (-.13, .825, K, 'mould'), (-.13, .85, K, 'mould'), (-.16, .87, K, 'mould'), (-.16, .94, K, 'mould'), (0, .97, K, 'top'), (.16, .94, K, 'top'), (.16, .87, K, 'mould'), (.10, .81, K, 'mould'), (.10, z1, K, 'mould'), (-.10, z1, K, 'mould')], -h, h)


@piece('square post of Balustrade with a sunk field and a flat cap, 1.17 m; every second joint and in every bend, closes the row at both ends')
def balustrade_post(p):
    a = .18; p.stack(0, 0, [(DEEP, a + .04, a + .04, .012), (0, a + .04, a + .04, .012, K, 'foot'), (.14, a + .04, a + .04, .012, K, 'foot'), (.17, a, a, .012, K, 'top'), (.98, a, a, .012, K, (.3, 1.11)), (1.01, a + .025, a + .025, 0, K, 'mould'), (1.04, a + .025, a + .025, 0, K, 'mould'), (1.065, a + .065, a + .065, 0, K, 'mould'), (1.125, a + .065, a + .065, 0, K, 'mould'), (1.17, .06, .06, 0, K, 'top')], K, uoff=.25)
    p.ring([(-.115, .26), (.115, .26), (.115, .90), (-.115, .90)], [(-.012, -.004), (-.006, .012), (.012, .012), (.020, -.004)], -a)


def make():
    ALL.clear()
    for k, s in (('', 0), ('_b', .8), ('_c', 2.4)):
        wall_pillar('WallPillar' + k, 4., s); wall_diamond('WallDiamond' + k, 5.6, s*1.3); wall_frame('WallFrame' + k, 6., s*1.7); wall_block('WallBlock' + k, 4., s, seed=int(s*10) + 1); retain_rough('RetainRough' + k, 4., 0., seed=int(s*10) + 1)
    retain_smooth('RetainSmooth', 4.); retain_smooth('RetainSmooth_b', 4., 1.6); retain_split('RetainSplit', 4.); retain_split('RetainSplit_b', 4., 1.2); retain_concrete('RetainConcrete', 4.)
    wall_grille('WallGrille', 5.); wall_zigzag('WallZigzag', 4.); parapet('Parapet', 4.); parapet_low('ParapetLow', 4.); parapet_rough('ParapetRough', 4.); parapet_rough('ParapetRough_b', 4., 1.3, seed=2); screen_metal('ScreenMetal', 6.); tin('blue', 'blue')('FenceTinBlue', 4.); tin('tingreen', 'green')('FenceTinGreen', 4.); fence_mesh('FenceMesh', 2.5); rail_white('RailWhite', 4.)
    for n, f in dict(WallPillarPost=wall_pillar_post, WallDiamondPost=wall_diamond_post, WallFramePost=wall_frame_post, WallGrillePost=wall_grille_post, WallZigzagPost=wall_zigzag_post, WallBlockPost=wall_block_post, RetainRoughPost=retain_rough_post, RetainSmoothPost=retain_smooth_post, RetainSplitPost=retain_split_post, RetainConcretePost=retain_concrete_post, StairPost=stair_post, ScreenMetalPost=screen_metal_post, FenceTinPost=fence_tin_post, FenceMeshPost=fence_mesh_post, ParapetPost=parapet_post, ParapetLowEnd=parapet_low_end, ParapetRoughEnd=parapet_rough_end).items(): f(n)
    gate_stone('GateStone', 6.); gate_grille('GateGrille', 5.); gate_yard('GateYard', 4.); gate_yard('GateYardBlue', 4., band='blue'); stair_flight('StairFlight', 1.8); stair_landing('StairLanding', 1.2)
    balustrade('Balustrade', 4.); balustrade_post('BalustradePost')
    return ALL
