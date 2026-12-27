"""The strip of garden before the wings and the black railing across the street (round 2). After the photographs of September 2024: a low clipped hedge at the kerb, a second one a step higher
behind it, round bushes between them, loose evergreens at the wall; small trees come from ground.json. World axes: x to the right along the front, y to the back."""
import numpy as np
from math import sin, cos, tau
import mason as m, clipped as g
from mason import at, boxes, box, tube

KERB, FRONT, WING, MIDDLE = -38.95, -38.45, -28.40, -32.54                       # outer face of the kerb stone, middle of the low hedge, walls
RAIL, IRON = -58.35, np.array([.018, .021, .020])
BEDS = ((7.6, 39.7, 1), (-5.9, -39.7, -1))                                        # from the porch to the end of the wing; the low hedge begins right at the porch
dice = np.random.default_rng(2024)
GREEN = np.array([[.070, .104, .028], [.062, .094, .026], [.110, .150, .036]])


def beds():
    for i, (a, b, s) in enumerate(BEDS):
        near = a - s*2.1; n = 26; u = np.linspace(min(near, b), max(near, b), n + 1)
        for p, q in zip(u, u[1:]): box(p + .002, q - .002, -KERB - .22, -KERB, -3., .13 + .006*dice.random(), tone=np.array([.44, .40, .335])*dice.uniform(.92, 1.06), bevel=.012)          # d runs to the street
        g.hedge([(near + s*.35, FRONT, 0.), ((near + b)/2, FRONT, 0.), (b - s*.1, FRONT, 0.)], .74, .56, GREEN[0], 135, .088, .30, salt=3 + i)
        g.hedge([(near + s*1.9, FRONT + 1.35, 0.), (b, FRONT + 1.35, 0.)], .80, .84, GREEN[1], 130, .09, .32, salt=13 + i)
        g.hedge([(b - s*.45, FRONT + 1.6, 0.), (b - s*.45, WING - 1.2, 0.)], .7, .8, GREEN[1], 110, .095, .32, salt=23 + i)          # along the side
        x = near + s*4.2; k = 0
        while (b - x)*s > 1.: r = dice.uniform(.62, .86); g.ball(x, FRONT + .68 + dice.uniform(-.1, .1), 0., r, r*dice.uniform(1.65, 1.95), GREEN[2 if k % 3 == 1 else 0]*dice.uniform(.9, 1.1), 130, .088, .05, 16, 9); x += s*dice.uniform(3.4, 5.6); k += 1
        for x, y, r, h in ((14.2, -31.6, 1.0, 1.7), (17.6, -33.0, 1.35, 2.5), (24.6, -31.4, 1.1, 1.6), (30.2, -32.6, .9, 1.35), (34.6, -31.8, 1.5, 1.9), (37.6, -34.6, 1.0, 1.4)): g.shrub(.9 + s*x*(.985 if s > 0 else 1.02), y + dice.uniform(-.3, .3), 0., r, h, np.array([.050, .078, .036])*dice.uniform(.85, 1.2), 46, .20)


def railing(x0, x1):
    """Posts, double bars above and below, slanting bars and rings in turn. The bars go on .9 m below zero: the street there may lie lower."""
    n = round((x1 - x0)/2.4); X = np.linspace(x0, x1, n + 1); p = (x1 - x0)/n; c = lambda x, z: np.stack([x, np.full(len(x), -RAIL), np.full(len(x), z)], 1); I = dict(mat='HeroPaint', tone=IRON, bevel=0)
    boxes(c(X, -.92), (.10, .10, 3.90), **I); boxes(c(X, 1.05), (.13, .13, .05), **I); L = c((X[1:] + X[:-1])/2, 0.)
    for z in (.95, .84, .22, .12): boxes(L + [0, 0, z], (p - .10, .035, .03), **I)
    for k in (.25, .5, .75): boxes(c(X[:-1] + p*k, 0.), (.032, .032, 1.90), **I)
    for x in X[:-1]:
        for j in range(4):
            a, b = x + p*j/4 + .02, x + p*(j + 1)/4 - .02; mid = (a + b)/2
            if j % 2 == 0:
                for u, v in ((a, b), (b, a)): tube([(u, -RAIL, .23), (v, -RAIL, .83)], .013, 4, tone=IRON)
            else:
                for r, z in ((.21, .53), (.12, .53)): tube([(mid + r*.72*cos(t), -RAIL, z + r*1.25*sin(t)) for t in np.linspace(0, tau, 13)], .012, 4, tone=IRON)


def build(): beds(); railing(-17.6, 46.0)
def hull():
    for a, b, s in BEDS: near = a - s*2.1; m.hull_box(min(near, b), max(near, b), KERB, FRONT + 1.8, -3., .75)
    m.hull_box(-17.6, 46.0, RAIL - .05, RAIL + .45, -3., .95)
