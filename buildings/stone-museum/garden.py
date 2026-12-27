"""What is built in the paved garden before the museum (round 2): kerbs of three lawn beds, the low bushes clipped round in them, benches of brown boards, lamps with a cone for a head and the kerb of the
board walk. After the photograph of 2019 (its camera is solved, README.md) and the lawns of the street map. The lawns, slabs, boards and trees themselves are in ground.json. World axes as in shape.py.
The ground falls about half a metre from the walls to y -58, so kerbs, feet and bushes go on below zero."""
import numpy as np
from math import pi, sin, cos
import mason as m, bodies as b, clipped as g
from machine import lathe
from garden_beds import OLIVES, HALF, PINES

PALE, BOARD, FOOT, LAMP = np.array([.70, .76, .96]), np.array([.30, .125, .052]), np.array([.030, .034, .042]), np.array([.060, .090, .125])
BENCHES = [(-10.75, -51.4, -pi/2), (-26.6, -43.7, -.71)]                              # middle and turn, both with the back to their lawn
LAMPS = [(-2.3, -42.6, pi), (1.0, -36.4, 0.), (19.8, -23.6, pi)]
dice = np.random.default_rng(2015)
GREEN = np.array([[.150, .205, .034], [.120, .175, .032], [.215, .225, .034]])      # yellow green, some more yellow


def kerb(L, close=True):
    L = np.array(L, float)
    if close: a = L[0] + (L[1] - L[0])*.5; L = np.vstack([a, L[1:], L[:1], a - (L[1] - L[0])/np.linalg.norm(L[1] - L[0])*.004])
    b.along(np.column_stack([L, np.zeros(len(L))]), [(-.08, -3.), (.08, -3.), (.08, .085), (.055, .11), (-.055, .11), (-.08, .085)], 'Trim', PALE)


def bench(x, y, turn):
    """Two wide boards for the seat, one for the back, on one dark block."""
    k = dict(at=[(x, y, 0.)], turn=turn)
    b.turned(**k, x0=-.32, x1=.32, y0=-.20, y1=.10, z0=-.8, z1=.40, mat='Iron', tone=FOOT); b.turned(**k, x0=-.32, x1=.32, y0=.10, y1=.20, z0=-.8, z1=.80, mat='Iron', tone=FOOT)
    for i in range(3): b.turned(**k, x0=-1.15, x1=1.15, y0=-.30 + .135*i, y1=-.18 + .135*i, z0=.402, z1=.452, mat='Pipe', tone=BOARD*dice.uniform(.88, 1.12))
    for i in range(2): b.turned(**k, x0=-1.15, x1=1.15, y0=.202, y1=.247, z0=.58 + .13*i, z1=.70 + .13*i, mat='Pipe', tone=BOARD*dice.uniform(.88, 1.12))


def lamp(x, y, turn):
    lathe((x, y, 0.), 'z', [(-.8, .10), (1.0, .10), (1.02, .072), (5.2, .055), (5.22, .0)], 'Iron', LAMP, 12); e = np.array([cos(turn), sin(turn), 0.]); q = np.array([x, y, 0.])
    b.bars([q + e*.05 + (0, 0, 4.25)], [q + e*1.25 + (0, 0, 4.25)], .05, .07, 'Iron', LAMP); b.bars([q + e*.05 + (0, 0, 5.0)], [q + e*1.2 + (0, 0, 4.29)], .014, .014, 'Iron', LAMP)
    lathe(q + e*1.25, 'z', [(3.70, .0), (3.72, .33), (3.80, .34), (4.12, .20), (4.14, .12), (4.20, .12), (4.22, .20), (4.62, .07), (4.64, .0)], 'Iron', LAMP, 16)


def bushes():
    # two rows along the long bed, one all round its ends
    row = [(-6.75, y) for y in np.arange(-56.2, -43.2, 1.12)] + [(-9.45, y) for y in np.r_[np.arange(-56.0, -52.6, 1.1), np.arange(-49.6, -43.4, 1.15)]] + [(-8.1, -56.7), (-8.05, -43.4)]
    row += [(x, -39.5) for x in (2.7, 11.1)] + [(4.1, -42.6), (5.6, -43.3), (7.3, -43.5), (8.8, -43.0), (10.1, -42.1)]
    for x, y in row: r = dice.uniform(.46, .60); g.ball(x + dice.uniform(-.12, .12), y + dice.uniform(-.1, .1), 0., r, r*dice.uniform(1.05, 1.30), GREEN[dice.choice(3, p=(.5, .3, .2))]*dice.uniform(.9, 1.1), 150, .075, .05, 16, 10, .9)


def hedges():
    for i, (x0, x1) in enumerate(((-25.4, -3.2), (-.2, 21.5))): g.hedge([(x0, 23.5, 0.), ((x0 + x1)/2, 23.5, 0.), (x1, 23.5, 0.)], .7, .65, GREEN[1]*.6, 105, .09, .32, .7, 7 + i)          # sea side, between path and lawn


def build():
    for L in (OLIVES, HALF, PINES): kerb(L)
    kerb([(-26.75, 22.6), (-26.75, -20.3)], False)
    for q in BENCHES: bench(*q)
    for q in LAMPS: lamp(*q)
    bushes(); hedges()


def hull():
    m.hull_box(-10.0, -6.2, -57.3, -42.9, -3., .60); m.hull_prism([(1.9, -39.), (3.9, -43.2), (6.8, -44.), (9.8, -43.2), (11.8, -39.)], -3., .60)
    for x, y, t in BENCHES: c, s = abs(cos(t)), abs(sin(t)); m.hull_box(x - 1.15*c - .3*s, x + 1.15*c + .3*s, y - 1.15*s - .3*c, y + 1.15*s + .3*c, -3., .8)
    for x, y, _ in LAMPS: m.hull_box(x - .27, x + .27, y - .27, y + .27, -3., 5.)
    for x0, x1 in ((-25.4, -3.2), (-.2, 21.5)): m.hull_box(x0, x1, 23.2, 23.8, -3., .65)
    L = np.array(PINES)          # the kerbs a wheel climbs
    for p, q in [*zip(L, np.roll(L, -1, 0)), (np.array([-26.75, -20.3]), np.array([-26.75, 22.6]))]: t = (q - p)/np.linalg.norm(q - p); n = np.array([-t[1], t[0]])*.27; m.hull_prism([p - n, q - n, q + n, p + n], -3., .10)
