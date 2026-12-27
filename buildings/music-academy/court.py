"""The forecourt, after a photograph laid flat with its solved camera: pale slabs with pink lines that cross every three metres, small diamonds on the crossings, a pink field
in a frame round the monument, steps down to the street; raised beds before the wings and on both sides, hedges, round bushes, benches."""
import numpy as np
import mason as m, clipped as g
from mason import at, box
from shape import AX, DEEP, EDGE, STEPS, TREAD, WY, MONUMENT
rng = np.random.default_rng(1958)
HALF, STREET, TOP = 15.9, -46.1, .05                       # half its width, front of the top step, height of the slabs
NODE, CELL = (-2.6, -45.45), (2.95, 3.40)                  # one crossing of the pink lines, the piece that repeats (textures/pave)
PINK, EARTH, WALL, STEP = np.array((1.0, .74, .69)), (.045, .034, .024), np.array([.43, .335, .22]), np.array([.105, .090, .082])
LINE = (1.0, .66, .60)                                     # bands of pink slabs


def slabs(x0, x1, y0, y1, tint=(1., 1., 1.), z=TOP):
    """Flat paving; its picture lies on the metres of the model, so pieces fit together."""
    nx, ny = max(1, round((x1 - x0)/1.2)), max(1, round((y1 - y0)/1.2)); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)); V = np.stack([X.ravel(), -Y.ravel(), np.full(X.size, z)], 1)
    m.put('HeroPave', V, np.tile([0, 0, 1.], (len(V), 1)), m.grid_faces(nx + 1, ny + 1), np.stack([(X.ravel() - NODE[0])/CELL[0], (Y.ravel() - NODE[1])/CELL[1]], 1), np.clip(np.array(tint)*(1 + rng.normal(0, .02, (len(V), 1))), 0, 1))


def paving():
    a, b, c, d = AX - HALF, AX + HALF, STREET + .30, EDGE - TREAD*(STEPS - 1) + .12; cx, cy = MONUMENT; p, q, r, s = cx - 4.3, cx + 4.3, cy - 4.9, cy + 4.9
    slabs(a, b, STREET + .012, c, LINE); slabs(a, b, c, r); slabs(a, p, r, s); slabs(q, b, r, s); slabs(a, b, s, d); w = .17
    for x0, x1, y0, y1 in ((p, q, r, r + w), (p, q, s - w, s), (p, p + w, r + w, s - w), (q - w, q, r + w, s - w)): slabs(x0, x1, y0, y1, LINE)
    slabs(p + w, q - w, r + w, s - w, PINK)
    for x, k in ((a, 3), (b, 1)): e = (d, STREET); y0, y1 = e if k == 3 else e[::-1]; g.low_wall((x, y0), (x, y1), k, lambda u: TOP - .004, DEEP, .30, 0., 'HeroStep', STEP*2.2, 1.5)
    for i in range(5):                                      # down to the street
        y, z = STREET - .36*i, TOP - .15*i; X = np.linspace(a + .004*(i % 2), b - .004*(i % 2), 19)
        for u, v in zip(X[:-1], X[1:]): box(u + .002, v - .002, -y - .46, -y, DEEP, z - (.0 if i else .002), mat='HeroStep', tone=STEP*rng.uniform(.90, 1.12), bevel=.008)


def bed(x0, x1, y0, y1, high, sides='slen', soil=.10):
    """A raised bed; s: street side, l and e: left and right, n: towards the house."""
    top = lambda e: (lambda u: high - e)
    if 's' in sides: g.low_wall((x0, y0), (x1, y0), 0, top(0.), DEEP, .26, .045, 'HeroStep', WALL)
    if 'n' in sides: g.low_wall((x1, y1), (x0, y1), 2, top(0.), DEEP, .26, .045, 'HeroStep', WALL)
    a, b = y0 + (.31 if 's' in sides else 0.), y1 - (.31 if 'n' in sides else 0.)
    if 'l' in sides: g.low_wall((x0, b), (x0, a), 3, top(.003), DEEP, .26, .045, 'HeroStep', WALL)
    if 'e' in sides: g.low_wall((x1, a), (x1, b), 1, top(.003), DEEP, .26, .045, 'HeroStep', WALL)
    X, Y = np.meshgrid(np.linspace(x0 + .1, x1 - .1, 16), np.linspace(y0 + .1, y1 - .1, 8)); V = np.stack([X.ravel(), -Y.ravel(), np.full(X.size, high - soil)], 1); m.put(g.MAT, V, np.tile([0, 0, 1.], (len(V), 1)), m.grid_faces(16, 8), np.zeros((len(V), 2)), EARTH)


def low(x0, x1, y0, y1, z, tone, each, size=.10, rise=.10):
    nx, ny = max(2, int((x1 - x0)/.45)), max(2, int((y1 - y0)/.45)); X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); g.cover(np.stack([X, Y, z + rise*rng.random(X.shape)], 2), np.broadcast_to([0, 0, 1.], (*X.shape, 3)), tone, each, size)


GRASS, ROSE, DARK = (.075, .115, .030), (.36, .060, .055), (.060, .092, .030)
def green():
    line = lambda a, b, z: [(a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t, z) for t in np.linspace(0, 1, 12)]
    for s in (-1, 1):
        X = lambda o: AX + s*o; R = lambda a, b: tuple(sorted((X(a), X(b))))
        # before the wings, .9 m high
        a, b = R(19.62, 34.3); y = -30.55; bed(a, b, y, WY + .05, .90, 's' + ('l' if s < 0 else 'e') + ('e' if s < 0 else 'l')); z = .80
        g.hedge(line((a + .5, y + .72), (b - .5, y + .72), z), .60, .50, salt=61 + s); low(a + .4, b - .4, y + 1.2, WY - .3, z, GRASS, 45, .12); low(a + .5, b - .5, y + 1.15, y + 1.7, z + .15, ROSE, 26, .075, .25)
        for o, y_, r in ((21.2, -27.9, .72), (24.3, -27.4, .60), (27.6, -27.9, .78), (31.0, -27.5, .66), (33.2, -28.2, .60)): g.ball(X(o), y_, z, r, tone=DARK, lumps=.06)
        # round bushes in the stepped beds beside the stairs
        for o, y_, z_, r in ((11.9, -26.75, 1.58, .78), (15.7, -26.6, .90, .92), (15.4, -28.4, .90, .50), (18.3, -27.9, .34, .74)): g.ball(X(o), y_, z_, r, tone=DARK, lumps=.08)
        for a_, b_, y0, y1, z_ in ((9.8, 13.9, -27.7, -25.5, 1.58), (14.6, 16.8, -29.0, -23., .90), (17.5, 19.1, -30.3, -23., .34)): low(*R(a_, b_), y0, y1, z_, GRASS, 60, .11)
        # the squares left and right of the forecourt
        a, b = R(HALF + .02, 34.6); y0, y1 = STREET - .02, -38.9; bed(a, b, y0, y1, .52); z = .42; low(a + .4, b - .4, y0 + .4, y1 - .4, z, GRASS, 48, .12); x = X(HALF + .72)
        g.hedge(line((x, y0 + .75), (x, y1 - .75), z), .62, .50, salt=71 + s); g.hedge(line((a + 1.4, y0 + .68), (b - .5, y0 + .68), z), .62, .50, salt=81 + s) if s > 0 else g.hedge(line((a + .5, y0 + .68), (b - 1.4, y0 + .68), z), .62, .50, salt=81 + s)
        low(*R(HALF + 1.2, HALF + 1.9), y0 + 1.4, y1 - .8, z + .15, ROSE, 24, .075, .25)
        for o, y_, r in ((20.5, -42.6, .70), (25.6, -41.4, .80), (30.4, -43.2, .72)): g.ball(X(o), y_, z, r, tone=DARK, lumps=.06)
        for y_ in (-44.6, -42.4, -40.2): bench(X(HALF - .55), y_)


def bench(x, y):
    """A plain wooden bench along the wall of a bed."""
    t = np.array([.085, .045, .026])
    for k in range(4): box(x - .24 + k*.125, x - .24 + k*.125 + .11, -y - .85, -y + .85, .43, .475, mat='HeroWood', tone=t*rng.uniform(.85, 1.2), bevel=.006)
    for e in (-.62, .62): box(x - .22, x + .24, -y + e - .04, -y + e + .04, .03, .431, mat='HeroPaint', tone=(.05, .052, .055), bevel=.006)


def build():
    with at(0, 0): paving(); green()


def hull():
    B = m.hull_box; a, b = AX - HALF, AX + HALF; B(a, b, STREET, EDGE - TREAD*(STEPS - 1) + .1, DEEP, TOP); m.hull_prism([(a, STREET - 1.44), (b, STREET - 1.44), (b, STREET), (a, STREET)], DEEP, [TOP - .75, TOP - .75, TOP, TOP])
    for s in (-1, 1):
        u, v = sorted((AX + s*19.62, AX + s*34.3)); B(u, v, -30.55, WY + .3, DEEP, .9); u, v = sorted((AX + s*HALF, AX + s*34.6)); B(u, v, STREET - .02, -38.9, DEEP, .55)
