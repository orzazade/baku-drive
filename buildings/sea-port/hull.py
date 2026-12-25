"""The hull cars bump into: the house, the six pillars and ten columns, the roof edge, the steps and the terrace. The court under the band stays open."""
import numpy as np
import mason, cladding as cl
import shape as S
from ground import BEDS, STEPS, MID, LOWER


def solid(line, z0, z1):
    for t in cl.ears(line): mason.hull_prism([tuple(line[i]) for i in t], z0, z1)


def build():
    W, C = S.WX, S.COURT; box = mason.hull_box
    for s in (-1, 1): a, b = sorted((s*C, s*W)); box(a, b, S.WF, S.HALL + .1, -3.2, 13.1); a, b = sorted((s*W, s*(W + 2.85))); box(a, b, -7.75, -1.4, -3.2, 3.1); [box(a, b, -1.4 + 1.16*k, -1.4 + 1.16*(k + 1), -3.2, 2.2 - .55*(k + 1) + .27) for k in range(4)]
    box(-W, W, S.HALL, S.WB, -3.2, 13.1); solid([(-5., S.HALL), (-4.4, S.HALL - 1.6), (-2.2, S.HALL - 3.2), (2.2, S.HALL - 3.2), (4.4, S.HALL - 1.6), (5., S.HALL)], 2., 11.3)
    for x in S.PILLARS: box(x - S.PW/2, x + S.PW/2, S.PF, S.PB, 2., 13.1)
    for x in S.COLS: mason.hull_prism([(x + .6*np.cos(a), S.COL_Y + .6*np.sin(a)) for a in np.arange(8)*np.pi/4], 2., 13.1)
    X, Y = S.X, S.Y; i, j = S.INNER, S.INNER_Y          # the roof with the open court cut out
    for e, z0, z1 in ((0., 14.6, S.TOP), (1.1, 13., 14.6)): solid([(-X + e, -Y + e), (X - e, -Y + e), (X - e, S.BAND), (-X + e, S.BAND)], z0, z1); solid([(-X + e, j), (X - e, j), (X - e, Y - e), (-X + e, Y - e)], z0, z1); [box(*sorted((s*i, s*(X - e))), S.BAND, j, z0, z1) for s in (-1, 1)]
    for s in (-1, 1): box(*sorted((s*i, s*C)), S.BAND, j, 12.1, 13.)
    box(-C, C, j, S.HALL, 12.1, 13.)
    box(-11.9, 12.1, -20.3, -19.7, 17.2, 19.5); box(-5.4, 3.4, 20., 20.6, 17.2, 19.3); box(27.3, 33.3, 6.3, 11.3, 14.4, 18.2)
    # plaza, steps, beds, terrace
    box(-40.2, 40.2, S.STEP, S.HALL, -3.2, S.FLOOR)
    G = [-35.2, *[k for b in BEDS for k in b], 35.2]
    for a, b in zip(G[::2], G[1::2]):
        for k in range(0, 8, 2): y, z = STEPS[k + 1]; box(a, b, y - .32, STEPS[k][0], -3.2, z + .08)
    box(-39.6, 39.6, MID - 1.25, MID, -3.2, .9)
    H = [-39.6, *[k for b in BEDS for k in (b[0] - .45, b[1] + .45)], 39.6]
    for a, b in zip(H[::2], H[1::2]):
        for k in (0, 2): y, z = LOWER[k + 1]; box(a, b, y - .32, LOWER[k][0], -3.2, z + .08)
    for a, b in BEDS:
        for y0, y1, z, e in ((S.STEP - 1.3, S.STEP, 2.05, .1), (MID - .1, S.STEP - 1.3, 1.4, .25), (LOWER[-1][0] - .7, MID - .1, .75, .6)): box(a - e, b + e, y0, y1, -3.2, z)
    for s in (-1, 1): box(*sorted((s*35.2, s*40.2)), S.STEP - 2.25, S.STEP, -3.2, 3.); box(*sorted((s*36.2, s*39.4)), MID - .55, S.STEP - 2.2, -3.2, 1.65)
    T = S.TERRACE; box(-43.2, 43.2, S.WB, T, -3.2, S.FLOOR); [box(*q, T - .5, T + .06, S.FLOOR, S.FLOOR + .62) for q in ((-43.2, -8.2), (.9, 43.2))]
    for k in range(4): box(-8.2, .9, T + 1.07*k, T + 1.07*(k + 1), -3.2, 2.2 - .55*(k + 1) + .3)
