"""Everything of the terrace in its place: walls, floors, railings, stairs, lamps, benches."""
import numpy as np
from math import degrees, atan2, hypot
import shape as H
import parts as B
from terrace_lines import PATH_W, PATH_E
from parts import IVORY, WALL, turn
UP = .012                                                           # pavings lie this much over the bodies that carry them
DEEP = -9.6                                                         # foot of the terrace walls: 3 m under the landing at the foot of the first stairs


def body(p, poly, top, foot, tint=WALL):
    P = np.asarray(poly, float); a = P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]; p.prism('Clad', P if a.sum() > 0 else P[::-1], foot, top, 'z', tint)


def terrace(p):
    body(p, H.TERRACE, 0., DEEP); B.floor(p, 'Floor', H.TERRACE, UP, y0=H.WHITE_TO, high=H.WHITE_TO); B.floor(p, 'Slate', H.TERRACE, UP, y0=H.WHITE_TO, low=H.WHITE_TO, turned=45., size=(3.9, 6.), tint='fdfdfd')
    for path in H.RAILS:                                            # the ledge under each railing; where stairs start there is none
        q = np.array(path); z = q[0, 2]; B.sweep(p, 'Stone', [(-.05, z - .62), (.10, z - .62), (.16, z - .56), (.16, z - .03), (.13, z), (-.05, z)] if z == 0 else [(-.05, -.62), (.10, -.62), (.16, -.56), (.16, z - .03), (.13, z), (-.05, z)], [(x, y, 0) for x, y, _ in path], IVORY)
    lit = [(x, y, z) for x, y, z in H.LAMPS]
    for i, path in enumerate(H.RAILS): B.rail(p, path, lamps=lit, bay=7.2 if i == 2 else 3.85)
    # platform between the two side stairs, three steps up
    p.box('Stone', (10.95, 8.0, -.02), (14.2, 20., .45 - .001), IVORY, skip='z'); B.floor(p, 'Floor', [(10.93, 8.), (14.2, 8.), (14.2, 20.), (10.93, 20.)], .45 + UP)
    for i, z in enumerate((.30, .15)):
        y = 7.7
        for k in range(9): p.box('Stone', (10.95 - (i + 1)*.35, 8. + k*12/9 + .001, .01), (10.96 - i*.35, 8. + (k + 1)*12/9 - .001, z), B.nudge(p), skip='z')
    # where railings stop beside the head of the big stairs
    for s in (-1, 1): p.box('Stone', (min(s*3.98, s*4.52), -.02, 0.), (max(s*3.98, s*4.52), .06, .70), B.nudge(p))


def big_stairs(p):
    E, h = H.HALF, H.WALL; line = [(0., 0.)]; seen = 0
    for kind, y0, y1, z0, z1, n in H.BIG:
        if kind == 'stairs': B.steps(p, y0, z0, n, E); line.append((y1, z1))
        elif kind == 'floor': p.box('Clad', (-E - .2, y1, z0 - 3.5), (E + .2, y0, z0), WALL); B.floor(p, 'Floor', [(-E, y1), (E, y1), (E, y0), (-E, y0)], z0 + UP); line.append((y1, z1))
        if kind == 'wide' or (kind, y0, y1) == H.BIG[-1][:3]:
            if kind == 'floor': line.pop()
            for s in (-1, 1): B.parapet(p, min(s*E, s*(E + h)), max(s*E, s*(E + h)), line, deep=6.5 if seen == 0 else 3.6)
            if kind == 'wide': landing(p, y0, y1, z0, seen); seen += 1
            line = [(y1, z1)]


def landing(p, y0, y1, z, k):
    """A wide landing: benches along its outer edge, a lamp on each side of the next flight, a litter bin beside each lamp."""
    S, E = H.SIDE, H.HALF + H.WALL; box = [(-S, y1), (S, y1), (S, y0), (-S, y0)]; body(p, box, z, z - 3.6); B.floor(p, 'Floor', box, z + UP)
    for s in (-1, 1):
        side = [(s*(E + 1.25), y1, z), (s*S, y1, z), (s*S, y0 + (0. if k == 0 else 0.), z)]; B.low_wall(p, side if s > 0 else side[::-1], deep=3.55); B.bench(p, s*(S - 3.4), y1 + .95, z + UP, 180, back=False); B.bin_(p, s*(E + 2.0), y1 + .75, z + UP)
        if k: B.low_wall(p, [(s*S, y0, z), (s*E, y0, z)] if s > 0 else [(s*E, y0, z), (s*S, y0, z)], deep=3.55); planter(p, *sorted((s*6., s*12.)), y1 + 4.6, y0 - 1.6, z, z - .3, .50)


def planter(p, x0, x1, y0, y1, z, foot, high):
    """A bed with a low rim; the plants stand in ground.json."""
    t = .3; ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b in (((x0, y0), (x1, y0 + t)), ((x0, y1 - t), (x1, y1)), ((x0, y0 + t), (x0 + t, y1 - t)), ((x1 - t, y0 + t), (x1, y1 - t))): p.box('Stone', (*a, foot), (*b, z + high), B.nudge(p), bevel=.02)
    p.box('Paint', (x0 + t - .01, y0 + t - .01, foot), (x1 - t + .01, y1 - t + .01, z + high - .10), '4a3b2a', skip='xXyYz')


def side_stairs(p):
    """Beside the big stairs: a planted strip in three levels, then stairs from the wide landing up to the paths at the foot of the terrace wall."""
    y0, z1 = H.WIDE[0][1], H.WIDE[0][3]; up = H.LOW; n = 15
    for s, path in ((1, PATH_W), (-1, PATH_E)):
        a, b = 9.3, 13.6; mid = (a + b)/2; half = (b - a)/2 - .1; top = -9.3
        with p.at(turn(at=(s*mid, 0, 0))): B.steps(p, top, up, 8, half, lights=False); B.steps(p, top - 8*.37 - 3.5, up - 1.2, 7, half, lights=False); a0, a1 = top - 8*.37, top - 8*.37 - 3.5; p.box('Clad', (-half - .2, a1, up - 1.2 - 3.5), (half + .2, a0, up - 1.2), WALL); B.floor(p, 'Floor', [(-half, a1), (half, a1), (half, a0), (-half, a0)], up - 1.2 + UP); end = a1 - 7*.37; p.box('Clad', (-half - .2, y0 - .01, z1 - 3.5), (half + .2, end, z1), WALL); B.floor(p, 'Floor', [(-half, y0), (half, y0), (half, end), (-half, end)], z1 + UP)
        line = [(top, up), (a0, up - 1.2), (a1, up - 1.2), (end, z1), (y0, z1)]
        for c, d in ((s*(b + .4), s*b), (s*a, s*(a - .4))): B.parapet(p, min(c, d) - .001, max(c, d) + .001, line, deep=3.6)
        x0, x1 = sorted((s*4.5, s*8.9))
        for y_hi, y_lo, z in ((-.3, -7., -4.6), (-7., -13., -5.2), (-13., -18.9, -5.9)):
            p.box('Clad', (x0, y_lo, z - 3.6), (x1, y_hi, z + .45), WALL, skip='z'); 
            p.box('Paint', (x0 + .3, y_lo + .3, z), (x1 - .3, y_hi - .3, z + .46), '4a3b2a', skip='xXyYz')
        body(p, path, up, up - 3.6); B.floor(p, 'Floor', path, up + UP)
    B.low_wall(p, [(28., 1., up), (17., -2.6, up), (13.8, -9.0, up)][::-1], deep=3.55); B.low_wall(p, [(-13.8, -9.0, up), (-19., -2., up), (-19.5, 2.4, up)][::-1][::-1], deep=3.55)
    # a door in the wall under the terrace: the path on the map ends there
    with p.at(turn(z=180 + degrees(atan2(-2., 12.3)), at=(-15.6, 3.24, up))):
        for lo, hi in (((-1.35, -.16, 0), (-1.05, .2, 2.7)), ((1.05, -.16, 0), (1.35, .2, 2.7)), ((-1.35, -.16, 2.7), (1.35, .2, 3.05))): p.box('Stone', lo, hi, IVORY, bevel=.01)
        p.box('Glass', (-1.05, -.05, .02), (1.05, .1, 2.70), 'ffffff', faces={k: ((.02, .02, .2, .1), None, None) for k in 'xXyYzZ'})
        for x in (-1.05, -.03, .99): p.box('Steel', (x, -.09, .02), (x + .06, -.04, 2.70), STEEL_)


STEEL_ = B.STEEL


def curved_stairs(p):
    """The two arms that go down on the west side and meet at the foot of the platform."""
    m, l = H.MID, H.LOW; go = 3.8/13
    for s in (-1, 1):
        with p.at(turn(at=(0, 14., 0))):
            y0, y1 = (4.6, 9.5) if s > 0 else (-9.5, -4.6); inner, outer = (6.4, 9.9) if s > 0 else (-9.9, -6.4)
            # first flight, towards +x
            with p.at(turn(z=90, at=(14.2, s*8., 0))): B.steps(p, 0., 0., 13, 1.62, go=go, lights=False, deep=5.6)
            p.box('Clad', (18., min(s*6.4, s*9.9), m - 5.), (21.5, max(s*6.4, s*9.9), m), WALL); B.floor(p, 'Floor', [(18., min(s*6.4, s*9.9)), (21.5, min(s*6.4, s*9.9)), (21.5, max(s*6.4, s*9.9)), (18., max(s*6.4, s*9.9))], m + UP)
            # second flight, towards the middle
            with p.at(turn(z=0 if s > 0 else 180, at=(19.62, s*6.4, 0))): B.steps(p, 0., m, 14, 1.42, go=5./14, lights=False)
            # wall and cap on the inner side of both flights
            with p.at(turn(z=90, at=(14.2, s*6.2, 0))): B.parapet(p, -.2, .2, [(0., 0.), (-3.8, m), (-4.0, m)], high=.9, deep=5.4)
            with p.at(turn(z=0 if s > 0 else 180, at=(18.0, s*6.4, 0))): B.parapet(p, *((-.0, .4) if s > 0 else (-.4, 0.)), [(.2, m), (0., m), (-5., l), (-5.4, l)], high=.9, deep=3.6)
        B.sweep(p, 'Clad', [(-.62, -4.2), (0, -4.2), (0, .0), (-.62, .0)], H.ARMS[0 if s < 0 else 1], WALL); B.rail(p, H.ARMS[0 if s < 0 else 1], ends=((False, True) if s < 0 else (True, False)))
    p.box('Clad', (17.8, 12.5, l - 3.6), (21.7, 15.5, l), WALL); B.floor(p, 'Floor', [(18., 12.6), (21.6, 12.6), (21.6, 15.4), (18., 15.4)], l + UP)
    p.box('Stone', (17.55, 12.3, l - 1.), (18.0, 15.7, l + .95), B.nudge(p), bevel=.02); p.box('Paint', (14.0, 7.6, l - 1.), (17.8, 20.4, l + .05), '4a3b2a', skip='xXyYz')


def furniture(p):
    for x, y, z in H.LAMPS: B.lamp(p, x, y, z)
    # backs to the railing: with backs on the west side, without on the other
    for y in (33.5, 41.2, 49., 56.8): B.bench(p, 9.35, y, UP, 90)
    for y in (52.5, 57., 61.5, 70., 85.5, 91., 97., 103.): B.bench(p, -14.95, y, UP, -90 + 180*0, back=False)
    for (x0, y0), (x1, y1), T in ((H.EAST[4], H.EAST[5], (.42, .80)), (H.EAST[3], H.EAST[4], (.46,))):
        d = np.array([x1 - x0, y1 - y0]); L = np.linalg.norm(d); d = d/L; n = np.array([-d[1], d[0]])
        for t in T: q = np.array([x0, y0]) + d*L*t + n*1.25; B.bench(p, *q, UP, degrees(atan2(d[1], d[0])), back=False)
    for x, y in ((9.9, 60.4), (12.6, 26.6), (-14.7, 48.2), (-15.2, 80.2), (-15.6, 107.6), (9.6, -.0 + .9), (-9.6, .9)): B.bin_(p, x, y, UP)


def build(p): terrace(p); big_stairs(p); side_stairs(p); curved_stairs(p); furniture(p)
