"""The Alley of Martyrs in pieces: the white wall with its dark slabs, the bench wall opposite, lamps, steps, the wall round the terrace.
Sizes read from photos: slabs 50 cm wide every 80 cm, wall 2.5 m above the walk. No names, no portraits, no dates."""
import numpy as np
from math import sin, cos, pi, tau, hypot
from laid import Piece, turn, skin, lin
import cut

WHITE, BLACK, PALE, SAND = 'e6e2d8', '121316', 'd3c8b2', 'd6b885'
LONG = 8.; PITCH = .8; Y = 1.0; Z = .16                       # a stretch, slab to slab, the face of the wall, the marble floor before it


def hanging(p, x0, x1, n, y, z, mat='Marble', tint=WHITE, k=1., ends=False):
    """The band of small hanging niches below the coping: n drops from x0 to x1 on the plane y."""
    w = (x1 - x0)/n; X = np.array([0, .12, .22, .34, .43, .5, .57, .66, .78, .88, 1.])*w
    rows = ((0, [-.008]*11), (0, [0]*11), (.012, [0, 0, 0, 0, .014, .040, .014, 0, 0, 0, 0]), (.055, [0, 0, 0, .010, .052, .070, .052, .010, 0, 0, 0]), (.115, [0, 0, .016, .048, .072, .084, .072, .048, .016, 0, 0]), (.120, [.012, .012, .024, .052, .074, .086, .074, .052, .024, .012, .012]), (.170, [.016, .018, .036, .066, .090, .104, .090, .066, .036, .018, .016]), (.175, [.018, .030, .060, .092, .118, .134, .118, .092, .060, .030, .018]), (.225, [.022, .052, .094, .130, .152, .162, .152, .130, .094, .052, .022]), (.230, [.060, .084, .114, .142, .158, .166, .158, .142, .114, .084, .060]), (.292, [.076, .102, .130, .152, .164, .170, .164, .152, .130, .102, .076]), (.30, [.175]*11))
    for i in range(n):
        G = np.array([[(x0 + i*w + a, y - d*k, z + h*k) for a, d in zip(X, D)] for h, D in rows]); R, C = G.shape[:2]; a = (np.arange(R - 1)[:, None]*C + np.arange(C - 1)).ravel(); skin(p, mat, G.reshape(-1, 3), np.concatenate([np.stack([a, a + 1, a + C + 1], 1), np.stack([a, a + C + 1, a + C], 1)]), tint)
    if ends:
        side = [(y - D[0]*k, z + h*k) for h, D in rows[1:]]; side = side + [(y + .01, side[-1][1]), (y + .01, z)]
        for a in (x0, x1 - .006): p.prism(mat, side[::-1], a, a + .006, 'x', tint)


def carnation(p, at, way, long=.38, tint='b3101e'):
    """One red carnation lying on the stone: bent stem, two leaves, a ruffled head."""
    r = p.r; x, y, z = at; d = np.array([cos(way), sin(way), 0]); n = np.array([-d[1], d[0], 0]); a = np.array([x, y, z + .008]); b = r.normal(0, .02); P = [a, a + d*long*.5 + n*b + [0, 0, .004], a + d*long + [0, 0, .022]]
    p.rod('Leaf', P, .0032, 4, '4d6b3a'); h = P[-1]
    for t, e in ((.35, 1), (.6, -1)): q = a + d*long*t; p.rod('Leaf', [q, q + d*.05 + n*e*.035 + [0, 0, .012]], [.004, .001], 3, '5c7a48')
    with p.at(turn(z=np.degrees(way), y=78, at=tuple(h))): p.lathe('Leaf', [(0, -.012), (.010, -.008), (.012, .016), (0, .018)], 6, '5c7a48'); p.blob('Petals', (.030, .030, .019), 9, 5, tint, rough=.34); 
    with p.at(turn(z=np.degrees(way), y=78, at=tuple(h + d*.012))): p.blob('Petals', (.022, .022, .018), 7, 4, tint, rough=.4)


def wall(p, lying, pitch=PITCH, slab=.50):
    H = LONG/2; n = round(LONG/pitch); half = slab/2; gap = half + .0025; lie = slab/2 if pitch > .7 else .205; body = lambda y0, y1, z0, z1, m='Marble', c=WHITE: p.box(m, (-H, y0, z0), (H, y1, z1), c, skip='xX')
    body(Y + .02, Y + .42, -3., 2.36); body(Y, Y + .021, Z - .02, Z + .035); body(Y - .004, Y + .021, Z + 1.135, Z + 1.215); body(Y - .004, Y + .021, Z + 1.825, Z + 1.93)
    for i in range(n):
        x = (i - (n - 1)/2)*pitch; j = p.r.normal(0, .0015, 4)
        p.box('Polished', (x - half, Y - .022 + j[0], Z + .04), (x + half, Y + .021, Z + 1.13), BLACK, bevel=.004); p.box('Polished', (x - half, Y - .034 + j[1], Z + 1.22), (x + half, Y + .021, Z + 1.82), BLACK, bevel=.004)
        for a, b in ((gap, pitch/2),) if i == n - 1 else ((gap, pitch - gap),): 
            for z0, z1 in ((.0375, 1.1325), (1.2175, 1.8225)): p.box('Marble', (x + a, Y, Z + z0), (x + b, Y + .021, Z + z1), WHITE, skip='X' if i == n - 1 else '')
        if i == 0: [p.box('Marble', (x - pitch/2, Y, Z + z0), (x - gap, Y + .021, Z + z1), WHITE, skip='x') for z0, z1 in ((.0375, 1.1325), (1.2175, 1.8225))]
    hanging(p, -H, H, 33, Y - .004, Z + 1.93); top = Z + 2.23
    p.prism('Marble', [(Y - .19, top), (Y + .46, top), (Y + .46, top + .115), (Y - .19, top + .115), (Y - .205, top + .10), (Y - .205, top + .055), (Y - .19, top + .035)], -H, H, 'x', WHITE, caps=(False, False))
    # the floor before the wall
    body(-1.40, Y + .1, -3., Z - .03, 'Limestone', PALE); front = 1.0 - .012
    rows = ((-1.44, -.88), (-.877, -.31), (-.307, .26), (.263, .83), (.833, 1.0)) if lying else ((-1.44, -.98), (.62, 1.0))
    for k, (a, b) in enumerate(rows):
        for i in range(10): x = -H + i*.8; p.box('Marble', (x + .0015*(i > 0), a, Z - .032), (x + .8 - .0015*(i < 9), b, Z), WHITE, skip=('x' if i == 0 else '') + ('X' if i == 9 else ''))
    if lying:
        for i in range(n):
            x = (i - (n - 1)/2)*pitch + p.r.normal(0, .004); p.box('Polished', (x - lie + .025, -.90, Z - .01), (x + lie - .025, .62, Z + .035), BLACK); p.box('Polished', (x - lie, -.94, Z + .035), (x + lie, .66, Z + .165), BLACK, bevel=.006)
            if p.r.random() < (.75 if pitch > .7 else .45):
                for q in range(int(p.r.choice([1, 2, 2, 3, 4]))): carnation(p, (x + p.r.uniform(-.15, .1), p.r.uniform(-.55, .1), Z + .165), p.r.normal(1.4, .5))
        return
    G = np.array([[(x, y, Z + .015 + .018*sin(x*pi/4*3 + y*5)*cos(y*7)*(0 < j < 12) - .06*(j in (0, 12))) for x in np.linspace(-H, H, 41)] for j, y in enumerate(np.linspace(-.985, .625, 13))]); p.grid('Leaf', G, '46521f'); r = p.r
    for i in range(3600):          # grass: thin three-sided blades
        x, y, h, a = r.uniform(-H + .03, H - .03), r.uniform(-.96, .60), r.uniform(.035, .075), r.uniform(0, tau); b = np.array([x, y, Z - .005]); t = b + [cos(a)*h*.5, sin(a)*h*.5, h + .015]; q = [b + [.006*cos(a + i*tau/3), .006*sin(a + i*tau/3), 0] for i in range(3)]
        skin(p, 'Leaf', q + [t], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], lin('66752f')*r.uniform(.6, 1.25)*np.array([r.uniform(.8, 1.3), 1, .8]))


def LaneWall(): p = Piece('LaneWall', 'Alley of Martyrs: 8 m of the white wall with ten dark slabs, ten slabs lying before it, carnations', 'run', LONG, limit=60000, seed=11, hit=((0, .1, 1.2), (8, 2.9, 2.4))); wall(p, True); return p
def LaneWallGrass(): p = Piece('LaneWallGrass', 'the 8 m of wall with fifteen slabs and a strip of grass before it', 'run', LONG, limit=60000, seed=12, hit=((0, .1, 1.2), (8, 2.9, 2.4))); wall(p, False, LONG/15); return p
def LaneWallClose(): p = Piece('LaneWallClose', 'the 8 m of wall with fifteen slabs close together, as on its middle part, fifteen lying before them', 'run', LONG, limit=60000, seed=20, hit=((0, .1, 1.2), (8, 2.9, 2.4))); wall(p, True, LONG/15); return p


def LaneWallEnd():
    p = Piece('LaneWallEnd', 'end of the white wall: a plain pillar that closes a stretch, same height; stands with its middle on the end of the run', limit=8000, seed=13); x = .22
    p.box('Marble', (-x, Y - .05, -3.), (x, Y + .46, 2.37), WHITE, bevel=.008); p.box('Marble', (-x - .02, Y - .07, -3.), (x + .02, Y + .48, Z + .10), WHITE, bevel=.01); p.box('Marble', (-x - .03, Y - .23, 2.395), (x + .03, Y + .49, 2.515), WHITE, bevel=.012); hanging(p, -x, x, 2, Y - .053, Z + 1.93, ends=True); p.box('Marble', (-x - .004, Y - .232, 2.385), (x + .004, Y, 2.40), WHITE)
    p.box('Marble', (-x, -1.46, -3.), (x, Y, Z + .004), WHITE, bevel=.008); return p


def BenchWall():
    p = Piece('BenchWall', 'low wall with a bench on the side of the sea, 4 m, two posts', 'run', 4., limit=4000, seed=14); H = 2.
    p.box('Marble', (-H, .06, -3.), (H, .30, .66), PALE, skip='xX'); p.prism('Marble', [(.03, .655), (.33, .655), (.33, .715), (.045, .72), (.03, .705)], -H, H, 'x', PALE, caps=(False, False)); p.box('Marble', (-H, -.26, -3.), (H, .07, .33), PALE, skip='xX'); p.prism('Marble', [(-.30, .33), (.07, .33), (.07, .385), (-.285, .385), (-.30, .37)], -H, H, 'x', PALE, caps=(False, False))
    for x in (-1., 1.): p.box('Marble', (x - .13, -.33, -3.), (x + .13, .37, .80), PALE, bevel=.006); p.box('Marble', (x - .155, -.355, .80), (x + .155, .395, .865), PALE, bevel=.01)
    return p


def BenchEnd():
    p = Piece('BenchEnd', 'last post of the bench wall', limit=600, seed=15); p.box('Marble', (-.16, -.36, -3.), (.16, .40, .82), PALE, bevel=.006); p.box('Marble', (-.19, -.39, .82), (.19, .43, .89), PALE, bevel=.01); return p


def lamp(p):
    p.lathe('Iron', [(0, -1.5), (.10, -1.5), (.10, .0), (.155, .0), (.16, .03), (.12, .07), (.10, .20), (.075, .34), (.06, .42), (.064, .45), (.05, .47), (.05, 1.78), (.056, 1.79), (.056, 1.84), (0, 1.84)], 14, '1b1c1e', sharp=30)
    for x, a, b in ((-.045, 1.80, 3.55), (.045, 1.92, 3.42)): p.rod('Steel', [(x, 0, a), (x, 0, b)], .031, 12, 'c9ccd0')
    for z in (1.95, 2.7, 3.38): p.box('Steel', (-.07, -.02, z), (.07, .02, z + .05), 'aeb2b8', bevel=.004)
    arc = [(-.045, 0, 3.5), (-.045, 0, 3.95)] + [(-.045 + .36*(1 - cos(a)), 0, 3.95 + .47*sin(a)) for a in np.linspace(.12, pi, 18)] + [(.675, 0, 3.80)]; p.rod('Steel', arc, .024, 10, 'c9ccd0')
    with p.at(at=(.675, 0, 3.36)): p.lathe('Iron', [(.17, .0), (.178, .02), (.165, .06), (.115, .14), (.065, .23), (.045, .32), (.042, .44), (0, .45)], 18, '1b1c1e', sharp=40); p.lathe('Steel', [(.160, -.012), (.180, -.012), (.183, .012), (.17, .02)], 18, 'b8bcc2'); p.lathe('LampGlass', [(0, -.125), (.06, -.115), (.115, -.082), (.150, -.035), (.158, .0), (.10, .05), (0, .07)], 16, 'dfe3e2', sharp=60)


def LaneLamp(): p = Piece('LaneLamp', 'lamp of the alley: iron foot, two steel tubes, a bent neck with a bell; the bell hangs to its right', limit=3000, seed=16, hit=((0, 0, 1.5), (.35, .35, 3.))); lamp(p); return p


def TerraceWall():
    p = Piece('TerraceWall', 'parapet round the terrace of the flame, 4 m; goes on down as the wall that holds the terrace', 'run', 4., limit=1500, seed=17); H = 2.
    p.box('Limestone', (-H, -.16, -3.), (H, .20, .93), SAND, skip='xX', shift=(0, 0)); p.prism('Limestone', [(-.20, .925), (.24, .925), (.24, .985), (.215, 1.01), (-.175, 1.01), (-.20, .985)], -H, H, 'x', SAND, caps=(False, False)); p.prism('Limestone', [(-.23, -.3), (-.15, -.3), (-.15, .15), (-.165, .15), (-.20, .12), (-.23, .09)], -H, H, 'x', SAND, caps=(False, False)); return p


def TerracePier():
    p = Piece('TerracePier', 'pier of the terrace wall with a dark light plate; hides the joint of two stretches', limit=800, seed=18); p.box('Limestone', (-.48, -.29, -3.), (.48, .27, .93), SAND, bevel=.006); p.box('Limestone', (-.53, -.34, .925), (.53, .31, 1.015), SAND, bevel=.015); p.box('Limestone', (-.53, -.34, -.3), (.53, -.28, .15), SAND, bevel=.02)
    for a, b, c, d in ((-.31, .31, .24, .31), (-.31, .31, .73, .80), (-.31, -.24, .31, .73), (.24, .31, .31, .73)): p.box('Limestone', (a, -.32, c), (b, -.28, d), SAND, bevel=.008)
    p.box('Polished', (-.24, -.297, .31), (.24, -.28, .73), '15171b'); return p


def LaneSteps():
    p = Piece('LaneSteps', 'eleven steps up (15 cm each) and a landing, 5 m wide between two walls; climbs to the back, its middle lies 0.83 m above its lowest step', limit=6000, seed=19, hit=None); n, run = 11, .33; low = -n*.15/2; y0 = -3.45
    for i in range(n):
        y, z = y0 + i*run, low + (i + 1)*.15; p.box('Limestone', (-2.5, y, z - .15 if i else -3.8), (2.5, y + run + .06, z - .035), SAND, skip='' if i else ''); q = np.linspace(-2.5, 2.5, 5)
        for a, b in zip(q[:-1], q[1:]): p.box('Limestone', (a + .001, y - .02, z - .036), (b - .001, y + run + .02, z), 'dcc294', bevel=.004)
    top = low + n*.15; end = y0 + n*run; p.box('Limestone', (-2.5, end, -3.8), (2.5, 3.45, top - .002), 'dcc294')
    p.box('Limestone', (-2.5, y0 + .2, -3.8), (2.5, end + .1, low + .02), SAND)
    for e in (-1, 1):
        a, b = sorted((e*2.48, e*2.84)); O = [(y0, -3.8), (3.45, -3.8), (3.45, top + .80), (end + .1, top + .80), (y0 + .1, low + .80), (y0, low + .80)]; p.prism('Limestone', O, a, b, 'x', SAND)
        C = [(3.45, top + .795), (3.45, top + .875), (end + .08, top + .875), (y0 + .08, low + .875), (y0 - .04, low + .875), (y0 - .04, low + .795), (y0 + .1, low + .795), (end + .1, top + .795)]; p.prism('Limestone', C, a - .04, b + .04, 'x', SAND)
    p.about = {'low': round(low, 3), 'high': round(top, 3)}; return p


PIECES = [LaneWall, LaneWallClose, LaneWallGrass, LaneWallEnd, BenchWall, BenchEnd, LaneLamp, TerraceWall, TerracePier, LaneSteps]
