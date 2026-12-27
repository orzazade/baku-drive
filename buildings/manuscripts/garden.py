"""Before the wings: raised beds with a low wall of stone, large evergreens, clipped balls; along the street two rows of clipped hedge with a round end (photographs of 2015 and 2026)."""
import numpy as np
import mason as m, clipped as g, shape as S
from mason import at
rng = np.random.default_rng(26)
LAND = np.array([(-40., -2.6), (-28., -1.75), (-7., -.10), (0., 0.), (8., .07), (28., .20), (50., .3)])
def land(x): return np.interp(x, LAND[:, 0], LAND[:, 1])          # the pavement before the walls, README
WALL = np.array((.400, .345, .245)); KERB = np.array((.30, .295, .285)); SOIL = (.050, .036, .024)
FRONT, OUT = -26.05, -29.95                                       # face of the raised beds, street side of the hedge
BEDS = [(-27.0, -8.3, .42), (8.9, 25.4, .28)]                     # x from, to, height of the wall
ROWS = [(-26.9, -2.7), (8.7, 23.6)]                               # the hedge


def low_wall(a, q, turn, top, thick=.26, cope=.045, mat='HeroStone', tone=WALL, stone=1.15): g.low_wall(a, q, turn, top, S.FOOT, thick, cope, mat, tone, stone)


def soil(x0, x1, y0, y1, up):
    X = np.linspace(x0, x1, 25); P = np.array([[(x, y, land(x) + up) for x in X] for y in (y0, y1)]); m.put(g.MAT, P.reshape(-1, 3)*(1, -1, 1), np.tile([0, 0, 1.], (50, 1)), m.grid_faces(25, 2), np.zeros((50, 2)), SOIL); return P


def beds():
    for (x0, x1, h) in BEDS:
        low_wall((x0, FRONT), (x1, FRONT), 0, lambda u: land(x0 + u) + h)
        for x, turn, a, q in ((x0, 3, S.WING - .05, FRONT + .30), (x1, 1, FRONT + .30, S.WING - .05)): low_wall((x, a), (x, q), turn, lambda u, x=x: land(x) + h - .003)
        soil(x0 + .1, x1 - .1, FRONT + .1, S.WING + .05, h - .10); X = np.linspace(x0 + .3, x1 - .3, 60); Y = np.linspace(FRONT + .30, FRONT + 1.15, 4)
        P = np.array([[(x, y, land(x) + h - .06 + (.13 if i in (1, 2) else .0) + rng.normal(0, .025)) for x in X] for i, y in enumerate(Y)]); g.cover(P, np.broadcast_to([0, 0, 1.], P.shape), (.100, .125, .062))
    x0, x1, h = BEDS[0]; z = lambda x: land(x) + h - .10
    for x in np.arange(x0 + 1.4, -14.4, 1.42): g.ball(x + rng.normal(0, .06), FRONT + 1.15 + rng.normal(0, .06), z(x), rng.uniform(.50, .62))
    for x, y, r, k in ((-22.6, -23.95, .85, 2.1), (-18.9, -24.1, 1.1, 2.7), (-15.6, -24.5, 1.35, 3.2), (-12.6, -24.6, 1.45, 3.5), (-9.9, -24.7, 1.2, 2.9)): g.shrub(x, y, z(x), r, k)
    x0, x1, h = BEDS[1]; z = lambda x: land(x) + h - .10
    for x, y, r, k in ((10.4, -24.7, 1.25, 2.7), (13.3, -24.6, 1.45, 3.1), (16.6, -24.6, 1.5, 3.0), (19.7, -24.6, 1.45, 3.2), (22.6, -24.7, 1.45, 3.4)): g.shrub(x, y, z(x), r, k)
    for x, r in ((11.9, .5), (18.3, .45), (24.5, .62)): g.ball(x, FRONT + .85, z(x), r, tone=(.085, .105, .030), lumps=.09)


def hedges():
    for k, (x0, x1) in enumerate(ROWS):
        e = lambda a, b, y: [(x, y, land(x)) for x in np.linspace(a, b, 12)]
        g.hedge(e(x0 + .5, x1 - .5, OUT + .36), .52, .52, salt=k*50 + 1); g.hedge(e(x0 + .5, x1 - .5, OUT + 1.55), .64, .92, salt=k*50 + 9)
        for x, w in ((x0 + .5, .95), (x1 - .5, .95)): g.hedge([(x, y, land(x)) for y in (OUT + .10, OUT + 1., OUT + 1.90)], w, .95, salt=k*50 + 17 + int(x))
        for y, s in ((OUT - .08, 1), (OUT + 2.02, -1)):          # a flush kerb round the soil
            low_wall((x0 - .1, y), (x1 + .1, y), 0, lambda u, x0=x0: land(x0 - .1 + u) + .05, .14, 0., 'HeroStep', KERB, 1.0)
        for x in (x0 - .1, x1 - .04): low_wall((x + .14, OUT + .061), (x + .14, OUT + 1.879), 1, lambda u, x=x: land(x) + .047, .14, 0., 'HeroStep', KERB, 1.0)
        soil(x0, x1, OUT + .0, OUT + 1.95, .015)
    g.ball(11.6, OUT + .95, land(11.6), .92, 1.42, lumps=.05)          # one large ball that grew out of the right hedge


def build(): 
    with at(0, 0): beds(); hedges()


def hull():
    B = m.hull_box
    for x0, x1, h in BEDS:
        X = np.linspace(x0, x1, 5); [B(a, b, FRONT - .04, S.WING + .3, S.FOOT, land((a + b)/2) + h) for a, b in zip(X[:-1], X[1:])]
    for x0, x1 in ROWS: X = np.linspace(x0 - .1, x1 + .1, 5); [B(a, b, OUT - .1, OUT + 2.05, S.FOOT, land((a + b)/2) + .8) for a, b in zip(X[:-1], X[1:])]
