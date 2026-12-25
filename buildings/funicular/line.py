"""The whole line in one piece: track from the lower to the upper mouth with its passing loop, two cars, the stairs beside both ends, the gates of the covered part.
0 is the top of the rails at the lower mouth, -y looks uphill: s metres from there, measured flat on the map, lie at y = -s. Everything is laid flat first and then bent along the hill (mason.warp), so nothing gapes."""
import numpy as np
import mason as m, cladding as cl
import rails, car
from shell import dice, SILVER, STEEL
from rails import GAUGE, WOOD, SLAB, RUST, BRIGHT, bx
from parts import Side, stone, STONE
A, B, LONG = .066, .0002965, 403.3                                             # height over zero: A s + B s s; length flat on the map
LOOP, PART, WIDE = (175., 235.), 12., 2.80                                     # the passing loop, how long the tracks take to part, and how far apart they lie
CARS, GATES, FOOT = (14., 388.), (236., 342.), -.75                            # cars; faces of the gates; how deep the bed of the track goes (the game's own bed lies at -.40)
OPEN, HIGH, THICK = 5.40, 4.20, 1.0                                            # free opening of a gate over the rails, its thickness
FREE = 7.4                                                                     # so far the stairs of the lower station reach
height = lambda s: A*s + B*s*s; climb = lambda s: A + 2*B*s
_s = np.linspace(-20., LONG + 20., 8801); _t = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_s), np.diff(height(_s))))]); _t -= np.interp(0., _s, _t)
along = lambda s: np.interp(s, _s, _t); flat = lambda t: np.interp(t, _t, _s)           # metres on the slope, and back to metres on the map


def apart(s):
    """How far the middles of the two tracks lie apart."""
    q = np.clip(np.minimum(s - LOOP[0], LOOP[1] - s)/PART, 0, 1); return WIDE*q*q*(3 - 2*q)


def bent(t0, stretch=1., x0=0.):
    """What is laid round (0, 0) comes to t0 metres up the slope and x0 beside its middle, bent with the hill."""
    def warp(V, N):
        s = flat(t0 + V[:, 1]*stretch); k = climb(s); c = 1/np.sqrt(1 + k*k); o = np.zeros(len(s)); up = np.stack([o, k*c, c], 1); on = np.stack([o, -c, k*c], 1)
        return np.stack([x0 + V[:, 0], -s, height(s)], 1) + up*V[:, 2:], np.stack([N[:, 0], o, o], 1) + on*N[:, 1:2] + up*N[:, 2:]
    return warp


def stiff(s0):
    """The same without bending, for a car."""
    k = climb(s0); c = 1/np.sqrt(1 + k*k); on, up = np.array([0, -c, k*c]), np.array([0, k*c, c]); o = np.array([0., -s0, height(s0)])
    return lambda V, N: (o + V[:, :1]*[1, 0, 0] + V[:, 1:2]*on + V[:, 2:]*up, N[:, :1]*[1, 0, 0] + N[:, 1:2]*on + N[:, 2:]*up)


def straight(s0, s1, x0=0., ropes=(-.11, .13)):
    t0, t1 = along(s0), along(s1); n = max(1, round((t1 - t0)/6.)); k = (t1 - t0)/n
    for i in range(n): m.warp = bent(t0 + k*(i + .5), k/6., x0); rails.track(6., FOOT, ropes)


ROD = [(-.070, -.155), (.070, -.155), (.070, -.142), (.012, -.125), (.012, -.045), (.036, -.036), (.036, -.006), (.028, 0.), (-.028, 0.), (-.036, -.006), (-.036, -.036), (-.012, -.045), (-.012, -.125), (-.070, -.142)]      # section of a rail
def slant(xa, xb, y, low=0.):
    """A short rail that runs from xa (at the lower end, +y) to xb."""
    at = lambda y0, y1, p, q: (lambda a, b, t: ((p + (q - p)*t) + a, y0 + (y1 - y0)*t, b - low)); cl.body(ROD, at(y, -y, xa, xb), 0., 1., RUST, 'HeroPaint'); cl.body([(-.026, -.004), (.026, -.004), (.026, .0015), (-.026, .0015)], at(y - .001, -y + .001, xa, xb), 0., 1., BRIGHT, 'HeroSteel')


def parting(s0, s1):
    """One track becomes two (or two become one): long sleepers, outer rails that go on, inner ones that begin as points and cross."""
    t0, t1 = along(s0), along(s1); n = round((t1 - t0)/.6); k = (t1 - t0)/n
    for i in range(n):
        a, b = (apart(flat(t0 + k*(i + q))) for q in (0, 1)); d = (a + b)/2; m.warp = bent(t0 + k*(i + .5), k/.6); y = .3; w = dice.uniform(-.02, .02); t = WOOD*dice.uniform(.75, 1.3)*2.3
        bx(-d/2 - 1.39, d/2 + 1.39, -y, y, FOOT, -.205, SLAB*[.26, .22, .19], 'HeroStone')
        for p, q in (((-d/2 - .80, d/2 + .80),) if d < 1.75 else ((-d/2 - .80, -d/2 + .80), (d/2 - .80, d/2 + .80))): bx(p + w, q + w, -.12, .12, -.31, -.158, t, 'HeroPaint', .008)
        X = [(s*(d/2 + GAUGE/2), s*(a/2 + GAUGE/2), s*(b/2 + GAUGE/2), 0.) for s in (-1, 1)] + ([(s*(d/2 - GAUGE/2), s*(a/2 - GAUGE/2), s*(b/2 - GAUGE/2), .004 if s < 0 else .008) for s in (-1, 1)] if min(a, b) > .16 else [])
        for x, xa, xb, low in X:
            slant(xa, xb, y, low)
            if abs(d - GAUGE) > .3 and (low == 0. or d > .45):
                for q in (-.095, .095): bx(x + q - .035, x + q + .035, -.05, .05, -.160, -.118, RUST*.9, 'HeroPaint')
        for s in (-1, 1):
            bx(s*(d/2 + 1.115) - .265, s*(d/2 + 1.115) + .265, -.215, .215, -.31, -.135 + dice.uniform(-.006, .006), SLAB*dice.uniform(.82, 1.12), 'HeroPaint', .012); r = lambda e: s*.12 + s*(WIDE/2 - .12)*e/WIDE; m.tube([(r(a) + .01, -y, -.045), (r(b) + .01, y, -.045)], .015, 8, 'HeroPaint', np.array([.05, .05, .05]))
        if d > 1.95: bx(-(d/2 - .86), d/2 - .86, -.215, .215, -.31, -.140, SLAB*dice.uniform(.80, 1.05), 'HeroPaint', .010)


def gate(s0, face):
    """A plain gate of pale stone, upright; face: 1 looks down the hill, -1 up. s0: its outer side. After a photograph of the upper one of 2013."""
    y, z = -s0, height(s0); w, o, low = OPEN/2, OPEN/2 + 2.3, z - 3.6; top = z + HIGH + 2.55; q = lambda a, b: ((b, y), (a, y)) if face > 0 else ((a, y), (b, y))
    for a, b in ((-o, -w), (w, o)): p = Side(*q(a, b)); stone(p, 0., b - a, low, z + HIGH, 0., THICK, True, cap=0, seen=z - 1.)
    p = Side(*q(-o, o)); stone(p, 0., 2*o, z + HIGH + .004, top, 0., THICK, True, cap=0, seen=z)
    for u0, u1, z0, z1, d in ((o - w - .55, o - w, low + .03, z + HIGH, .09), (o + w, o + w + .55, low + .03, z + HIGH, .09), (o - w - .55, o + w + .55, z + HIGH + .001, z + HIGH + .55, .092), (1.0, 2*o - 1.0, top - .95, top - .30, .07)): p.bar(u0, u1, -.12, d, z0, z1, STONE*1.02*dice.normal(1, .02), 'HeroStone')          # raised frame, long panel
    p.bar(-.12, 2*o + .12, -THICK - .12, .14, top + .001, top + .30, STONE*1.05, 'HeroStone')
    V = [(-w - .01, y + .0, z + HIGH), (w + .01, y, z + HIGH), (w + .01, y + face*-THICK, z + HIGH), (-w - .01, y + face*-THICK, z + HIGH)]; cl.put('HeroStone', V, np.tile([0, 0, -1.], (4, 1)), m.quads(1), np.array([(a, b) for a, b, _ in V])/2.2, STONE*.8)
    for e in (-1, 1):                                  # side walls that slope down along the cut, outside the earth walls of the game
        x = e*(o - .25); run = 3.2; P = [(0., low), (run, low), (run, z + 1.6 + (climb(s0)*-face*run)), (0., top - 1.0)]; cl.body(P, lambda a, b, t: (x + (t - .5)*.50, y + face*(a + .003), b), 0., 1., STONE*.92, 'HeroStone')
        C = [np.array([x, y + face*.05, top - .94]), np.array([x, y + face*(run + .02), z + 1.66 - climb(s0)*face*run])]; cl.beam(C[0], C[1], .62, .13, STONE*1.04, 'HeroStone')


def line():
    a, b = LOOP; straight(0., a); parting(a, a + PART); straight(a + PART, b - PART, -WIDE/2, (0.,)); straight(a + PART, b - PART, WIDE/2, (0.,)); parting(b - PART, b); straight(b, LONG)
    for s0, s1 in ((FREE, 60. + .2), (LONG - 60., LONG - .05)):
        t0, t1 = along(s0), along(s1); n = round((t1 - t0)/6.); k = (t1 - t0)/n
        for i in range(n): t = t0 + k*(i + .5); m.warp = bent(t, k/6., 1.95); rails.walk(6., FOOT, float(climb(flat(t))))
    old = car.SLOPE
    for s in CARS: car.SLOPE = float(climb(s)); m.warp = stiff(s); car.car()           # each car leans for the slope it stands on
    car.SLOPE = old; m.warp = None
    gate(GATES[0], 1); gate(GATES[1], -1)


def hull():
    H = lambda x0, x1, s0, s1, lo, hi: m.hull_prism([(x0, -s1), (x1, -s1), (x1, -s0), (x0, -s0)], height(s0) + lo, [height(s1) + hi, height(s1) + hi, height(s0) + hi, height(s0) + hi])
    S = np.linspace(0, LONG, 35)
    for p, q in zip(S[:-1], S[1:]): w = 1.39 + max(apart(p), apart(q))/2; H(-w, w, p, q, -.95, 0.)
    for s0, s1 in ((FREE, 60.2), (LONG - 60., LONG)):
        for p, q in zip(np.linspace(s0, s1, 7)[:-1], np.linspace(s0, s1, 7)[1:]): H(1.95, 2.57, p, q, -.95, 1.02)
    for s in CARS: H(-1.24, 1.24, s - 4.3, s + 4.3, .05, 3.0)
    for s, f in zip(GATES, (1, -1)):
        y, z, w, o = -s, height(s), OPEN/2, OPEN/2 + 2.3; y0, y1 = sorted((y + f*.12, y - f*(THICK + .1))); m.hull_box(-o, -w, y0, y1, z - 3.6, z + HIGH); m.hull_box(w, o, y0, y1, z - 3.6, z + HIGH); m.hull_box(-o - .1, o + .1, y0, y1, z + HIGH, z + HIGH + 2.85)
        for e in (-1, 1): a, b = sorted((y + f*.12, y + f*3.2)); hi = [z + 1.7 - climb(s)*f*3.2 if (v > a + .1) == (f > 0) else z + HIGH + 1.6 for v in (a, a, b, b)]; m.hull_prism([(e*(o - .25) - .3, a), (e*(o - .25) + .3, a), (e*(o - .25) + .3, b), (e*(o - .25) - .3, b)], z - 3.6, hi)
