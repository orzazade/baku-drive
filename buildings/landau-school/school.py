"""The private school beside the West Town flats: the long house of three floors with its door in the middle, the fence of the yard, and the plain house behind.
House metres: u from the left end of the front to the right, y from the front to the back, z up; 0 is the paving of the yard. build.py moves this to the middle of the place."""
import numpy as np
from math import cos, sin, pi
import mason as m, cladding as cl, stucco, letters

dice = np.random.default_rng(230)
OX, OY = 30.9, 20.7                                                            # the zero of the model in house metres
L, D = 66.63, 18.45                                                            # the front house (OpenStreetMap, proved by the photograph)
DEEP = -3.2                                                                    # foot of all walls
ZP, ZB, ZT = .85, 11.64, 13.82                                                 # top of the plinth, foot and top of the grey band
ROWS = ((2.32, 4.17), (5.89, 7.76), (9.46, 11.28))                             # windows of the three floors
STAIR = ((3.25, 4.18), (4.85, 6.16), (6.81, 7.77), (8.41, 9.87), (10.18, 11.30))   # windows of the stairs at both ends
MID = 36.72                                                                    # middle of the entrance
PIPES = (5.97, 12.53, 19.35, 26.16, 47.28, 54.10, 60.66)
PAIRS = (14.38, 17.42, 21.33, 24.33, 27.93, 30.93, 42.51, 45.51, 48.98, 51.98)  # middles of the windows, 1.36 wide
GROUPS = ((8.01, 10.96), (55.92, 58.87))                                       # two windows in one frame
CELLAR = (7.15, 14.3, 17.2, 45.14, 59.22)

PLASTER, BAND, STONE = np.array([.645, .565, .485]), np.array([.435, .375, .315]), np.array([.60, .47, .345])
DARK, FRAME, PIPE = np.array([.100, .086, .077]), np.array([.022, .023, .026]), np.array([.50, .45, .40])
STEEL, STEP, ROOF, WHITE = np.array([.46, .47, .48]), np.array([.36, .325, .29]), np.array([.34, .33, .31]), np.array([.80, .79, .78])
GREEN, NAVY, BLACK = np.array([.012, .15, .088]), np.array([.022, .016, .075]), np.array([.013, .013, .015])


def quad(mat, q, n, tone, uv=None):
    q = np.asarray(q, float); m.put(mat, q, [n]*4, m.quads(1), np.stack([q[:, 0] + q[:, 1], q[:, 2] + q[:, 1]*.3], 1)/m.TILE if uv is None else uv, tone)


def fine(mat, a, b, c, d, n, tone, step=.6):
    """A flat field from its corners, cut into a grid, so that shade and dirt have corners to lie on."""
    a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d)); nu, nv = max(1, round(np.linalg.norm(b - a)/step)), max(1, round(np.linalg.norm(d - a)/step)); s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); s, t = s.ravel()[:, None], t.ravel()[:, None]
    P = (a*(1 - s) + b*s)*(1 - t) + (d*(1 - s) + c*s)*t; w = np.linalg.norm(b - a), np.linalg.norm(d - a); m.put(mat, P, np.tile(np.asarray(n, float), (len(P), 1)), m.grid_faces(nu + 1, nv + 1), np.concatenate([s*w[0], t*w[1]], 1)/m.TILE + dice.random(2)*3, tone)


def bar(u0, u1, d0, d1, z0, z1, tone, mat='HeroFrame', bevel=.0): m.box(u0, u1, d0, d1, z0, z1, mat=mat, tone=np.asarray(tone, float), bevel=bevel)


def clad(u0, u1, d0, d1, z0, z1, tone, wide=1.2, high=.6, sides='flr', gap=.006, bevel=.003, even=.025, zs=None, cap=True):
    """A body hung with stone plates: front, left, right, top, back or underside of it. A dark core closes the joints."""
    e = .024; bar(u0 + e, u1 - e, d0 + (e if 'b' in sides else 0), d1 - e, z0 + (e if 'u' in sides else 0), z1 - e, tone*.35, 'HeroTile'); U, Z, Y = cl.lines(u0, u1, wide), cl.lines(z0, z1, high) if zs is None else np.asarray(zs, float), cl.lines(d0, d1 - .0235, wide); Q = []
    if 'f' in sides: Q += cl.grid(U, Z, lambda a, b: (a, -d1, b))
    if 'b' in sides: Q += [q[::-1] for q in cl.grid(U, Z, lambda a, b: (a, -d0, b))]
    if 'l' in sides: Q += cl.grid(Y, Z, lambda a, b: (u0, -a, b))
    if 'r' in sides: Q += [q[::-1] for q in cl.grid(Y, Z, lambda a, b: (u1, -a, b))]
    if cap: Q += [q[::-1] for q in cl.grid(cl.lines(u0 + .007, u1 - .007, wide), Y, lambda a, b: (a, -b, z1))]
    if 'u' in sides: Q += cl.grid(cl.lines(u0 + .007, u1 - .007, wide), Y, lambda a, b: (a, -b, z0))
    tones = np.clip(tone*dice.normal(1, even, (len(Q), 1))*(1 + dice.normal(0, .006, (len(Q), 3))), 0, 1); cl.plates(Q, tones, 'HeroTile', gap=gap, bevel=bevel, thick=.022, tilt=.0005)


# --- windows ---------------------------------------------------------------------------------------------------------------------------------------------
def glass(u0, u1, z0, z1, d, cell, box, lean=0., tone=1.):
    """One pane; box: (u0, u1, z0, z1) of the whole window, so that all its panes look into the same room."""
    r = dice.normal(size=4); w, h = u1 - u0, z1 - z0; a, b = .003*r[0] , .003*r[1]; q = np.array([(u0, d - a*w - b*h, z0), (u1, d + a*w - b*h, z0), (u1, d + a*w + b*h - lean*h, z1), (u0, d - a*w + b*h - lean*h, z1)]); n = np.cross(q[1] - q[0], q[3] - q[0]); n = -n/np.linalg.norm(n); n = n if n[1] > 0 else -n
    s = np.stack([(q[:, 0] - box[0])/(box[1] - box[0]), (q[:, 2] - box[2])/(box[3] - box[2])], 1)*.96 + .02; quad('HeroGlass', q, n, np.ones(3)*np.clip(tone*(1 + .05*r[2]), 0, 1), np.stack([(cell % 8 + s[:, 0])/8, (cell//8 + s[:, 1])/4], 1))


def window(u0, u1, z0, z1, d=-.17, cols=2, low=.25, kind='room', tone=1., thick=.055):
    """Dark metal: a frame, leaves side by side, below them one long low pane. Now and then a leaf stands tilted."""
    F = FRAME*dice.uniform(.85, 1.25); cell = {'room': lambda: dice.integers(0, 16), 'stair': lambda: dice.integers(16, 21), 'hall': lambda: dice.integers(16, 24), 'cellar': lambda: dice.integers(24, 32)}[kind](); box = (u0, u1, z0, z1); back = d - .07; t = thick
    quad('HeroFrame', [(u0, d - .26, z0), (u1, d - .26, z0), (u1, d - .26, z1), (u0, d - .26, z1)], (0, 1, 0), BLACK)
    for a, b, c, e in ((u0, u0 + t, z0, z1), (u1 - t, u1, z0, z1), (u0 + t, u1 - t, z0, z0 + t), (u0 + t, u1 - t, z1 - t, z1)): bar(a, b, d - .28, d + .03, c, e, F)
    zl = z0 + low*(z1 - z0) if low else z0 + t/2; U = np.linspace(u0 + t, u1 - t, cols + 1)
    if low: glass(u0 + t, u1 - t, z0 + t, zl, d - .01, cell, box, 0., tone); bar(u0 + t, u1 - t, back, d + .022, zl - .03, zl + .035, F)
    for k, (a, b) in enumerate(zip(U[:-1], U[1:])):
        lean = .11 if kind == 'room' and dice.random() < .07 else 0.; g = .5*t if k else 0.; h = .5*t if k < cols - 1 else 0.; lo, hi = zl + (.035 if low else t/2), z1 - t
        glass(a + g, b - h, lo, hi, d - .012, cell, box, lean, tone)
        if k: bar(a - .5*t, a + .5*t, back, d + .026, lo, hi, F)
        for x0, x1, c, e in ((a + g, a + g + .035, lo, hi), (b - h - .035, b - h, lo, hi), (a + g + .035, b - h - .035, lo, lo + .035), (a + g + .035, b - h - .035, hi - .035, hi)):
            if not lean: bar(x0, x1, d - .03, d + .008, c, e, F*1.15)
            else: y = [-(d + .005 - lean*(q - lo)) for q in (c, e)]; V = [(x0, -y[0], c), (x1, -y[0], c), (x1, -y[1], e), (x0, -y[1], e)]; quad('HeroFrame', V, (0, 1, .1), F*1.15); [quad('HeroFrame', [(x, -y[0], c), (x, -y[0] - .035, c), (x, -y[1] - .035, e), (x, -y[1], e)], (s, 0, 0), F) for x, s in ((x0, -1), (x1, 1))]


def wall(u0, u1, z0, z1, holes, tone=PLASTER, d=0., deep=.20, step=.27, salt=0, sills=True):
    """Plaster with openings (u0, u1, z0, z1), stains under the sills and under the band, and the four sides of each opening."""
    k = len(m.store.get('HeroPlaster', dict(C=[]))['C']); stucco.wall(u0, u1, z0, z1, d, [[(a, c), (b, c), (b, e), (a, e)] for a, b, c, e in holes], tone, step, 'HeroPlaster'); s = m.store['HeroPlaster']
    drips = [(q, q + .12, c, .16, .75) for a, b, c, e in holes for q in (a - .02, b - .10)] + [(a, b, c, .07, .5) for a, b, c, e in holes] + [(u0, u1, z1, .10, .55)]; o = m.here[-1]
    for i in range(k, len(s['C'])): V = (s['V'][i].astype(float) - o[0]); s['C'][i] = m.soiled(s['C'][i], m.drip(V@o[1], V[:, 2], drips, salt)).astype(np.float32)
    for a, b, c, e in holes:
        for q, n, f in (([(a, d, c), (a, d - deep, c), (a, d - deep, e), (a, d, e)], (1, 0, 0), .92), ([(b, d, c), (b, d - deep, c), (b, d - deep, e), (b, d, e)], (-1, 0, 0), .92), ([(a, d, c), (b, d, c), (b, d - deep, c), (a, d - deep, c)], (0, 0, 1), .80), ([(a, d, e), (b, d, e), (b, d - deep, e), (a, d - deep, e)], (0, 0, -1), .9)): quad('HeroPlaster', q, n, tone*f)
        if sills: bar(a - .015, b + .015, d - .19, d + .035, c - .022, c + .008, PIPE*.55)


def pipe(u, z1, d=.11, z0=.12):
    """A rain pipe with its clamps and the bent foot."""
    m.tube([(u, d, z1), (u, d, z0 + .18), (u, d + .03, z0 + .07), (u, d + .14, z0)], .055, 10, 'HeroSteel', PIPE*dice.uniform(.94, 1.06))
    for z in np.arange(1.5, z1 - .3, 1.42) + dice.uniform(-.1, .1): m.tube([(u, d, z), (u, d, z + .05)], .068, 10, 'HeroSteel', PIPE*.8); bar(u - .015, u + .015, -.02, d, z + .01, z + .04, PIPE*.6)


def plinth(u0, u1, holes=(), tone=STONE, top=ZP, low_by=0.):
    """Low stone courses with a thin ledge on top; holes for the cellar windows."""
    d = .06; cuts = sorted([u0, u1] + [x for h in holes for x in h[:2]]); low = top < .7; bar(u0, u1, -.4, d - .024, DEEP, top - .07 if low else .09, tone*.35, 'HeroTile'); Q = []
    if not low: bar(u0, u1, -.4, d - .024, .66, top - .07, tone*.35, 'HeroTile')
    for a, b in zip(cuts[:-1], cuts[1:]):
        hole = any(abs(a - h[0]) < 1e-6 for h in holes)
        if not hole and not low: bar(a, b, -.4, d - .024, .09, .66, tone*.35, 'HeroTile')
        for c, e in ((DEEP, 0.), (0., top - .08)) if low else ((DEEP, 0.), (0., .10), (.10, .64), (.64, top - .08)):
            if hole and c == .10: continue
            Q += cl.grid(cl.lines(a, b, 1.2), [c, e], lambda p, q: (p, -d, q))
    cl.plates(Q, np.clip(tone*dice.normal(1, .035, (len(Q), 1)), 0, 1), 'HeroTile', gap=.006, bevel=.003, thick=.022); bar(u0, u1, -.1, d + .035, top - .078, top - low_by, tone*1.04, 'HeroTile', .006)
    for a, b, c, e in holes: window(a, b, c, e, -.10, 2, 0, 'cellar'); [bar(p, q, -.38, d - .002, c - .01, e + .02, tone*.5, 'HeroTile') for p, q in ((a - .02, a + .005), (b - .005, b + .02))]


# --- the front house -------------------------------------------------------------------------------------------------------------------------------------
def three(us, w=1.36): return [(u - w/2, u + w/2, a, b) for u in us for a, b in ROWS]


def frame(u0, u1, first):
    """The dark stone frames round two windows: open to one side, changing from floor to floor."""
    for i, (a, b) in enumerate(ROWS):
        lo, hi = a - .40, b + .20; t = .33; right = (i % 2 == 0) == first; bars_ = [(u0, u1, .0, .5, lo, lo + t), (u0, u1, 0., .5, hi - .30, hi)]; p = (u1 - .40, u1) if right else (u0, u0 + .40)
        for u, v, d0, d1, z0, z1 in bars_: clad(u, v, d0, d1, z0, z1, DARK, 1.05, .6, 'flru', gap=.004)
        clad(p[0], p[1], 0., .497, lo + t + .002, hi - .302, DARK, .6, .95, 'flr', gap=.004, cap=False)


def front():
    ends = [(1.02, 2.57, a, b) for a, b in STAIR] + [(L - 2.62, L - 1.07, a, b) for a, b in STAIR]; single = three((4.45, L - 4.53), 1.12); pairs = three(PAIRS); groups = three([u for g in GROUPS for u in g]); H = ends + single + pairs + groups
    left, right = [h for h in H if h[1] < MID], [h for h in H if h[0] > MID]; e0, e1 = 31.85, 41.59
    wall(0., e0, ZP, ZB + .05, left, salt=1); wall(e1, L, ZP, ZB + .05, right, salt=2);
    for h in ends: window(*h, cols=2, low=0, kind='stair', thick=.075)
    for h in single + pairs + groups: window(*h)
    for u in PIPES: pipe(u, ZB + .02)
    cel = [(u - .91, u + .91, .10, .64) for u in CELLAR]; plinth(3.05, e0, [h for h in cel if h[1] < MID]); plinth(e1, L - 3.35, [h for h in cel if h[0] > MID]); frame(6.95, 12.05, False); frame(55.0, 60.2, True)
    for u in (17.9, 43.2, 50.4, 57.3): bar(u - .09, u + .09, 0, .012, 1.42, 1.62, WHITE*.9, 'HeroPaint')
    entrance(e0, e1); side_door(L - 3.20, False); side_door(.17, True)


def entrance(e0, e1):
    """Pale stone behind, the grey house of the door with its white board, the stone frame, steps, glass and the hung roof."""
    k0, k1, o0, o1 = 33.19, 40.26, 34.60, 38.86                                # grey house, opening in it
    for a, b in ((e0 - .05, 33.9), (39.55, e1 + .05)): clad(a, b, -.10, .30, DEEP, ZT - .06, STONE, 1.5, .62, 'flr', gap=.004)
    clad(k0, k1, -.37, .80, 11.58, ZT + .36, BAND*.80, 1.3, .66, 'lru', gap=.005); stucco.wall(k0, k1, 11.58, ZT + .37, .83, (), WHITE, .3, 'HeroPaint'); bar(k0 - .004, k1 + .004, .74, .829, 11.575, ZT + .375, WHITE*.9, 'HeroPaint')
    for a, b in ((k0, o0), (o1, k1)): clad(a, b, -.31, .775, 8.9, 11.575, DARK*2.1, .8, .55, 'flr', gap=.004, cap=False)
    clad(33.66, o0, -.31, .80, 1.36, 8.95, DARK*2.1, .8, .55, 'flr', gap=.004, cap=False); clad(o1, 39.80, -.31, .80, 1.36, 8.95, DARK*2.1, .8, .55, 'flr', gap=.004, cap=False)
    for a, b in ((33.60, 34.22), (38.89, 39.85)): clad(a, b, .0, 1.30, DEEP, 9.0, STONE, 1.4, .75, 'flr', gap=.004)
    clad(34.222, 38.888, .0, 1.30, 7.62, 9.0, STONE*.99, 1.6, .69, 'fu', gap=.004)
    # glass in the depth of the opening: three rows under the lintel, the doors, one high window above
    for z0, z1, rows in ((4.62, 9.05, 3), (9.05, 11.6, 2)):
        for i in range(rows):
            for j in range(3): w = (o1 - o0)/3; window(o0 + j*w, o0 + (j + 1)*w, z0 + (z1 - z0)*i/rows, z0 + (z1 - z0)*(i + 1)/rows, -.24, 1, 0, 'hall', .8, .045)
    clad(o0, o1, -.5, -.10, 4.25, 4.62, STONE*.95, 1.4, .37, 'fu', gap=.004); w = (o1 - o0)/4
    for j in range(4):
        a = o0 + j*w; window(a, a + w, 3.55, 4.25, -.28, 1, 0, 'hall', .7, .05); window(a, a + w, 1.36, 3.55, -.28, 1, 0, 'hall', .7, .075)
        if j in (1, 2): x = a + (w - .13 if j == 1 else .13); m.tube([(x, -.20, 2.05), (x, -.20, 2.75)], .017, 8, 'HeroSteel', STEEL); [m.tube([(x, -.25, z), (x, -.20, z)], .010, 6, 'HeroSteel', STEEL) for z in (2.12, 2.68)]
    # the hung roof: frame, ribs and plates, four rods
    r0, r1, zc = 34.62, 38.84, 4.42
    for a, b, c, e in ((r0, r1, 2.92, 3.04), (r0, r0 + .10, .0, 2.92), (r1 - .10, r1, .0, 2.92)): bar(a, b, c, e, zc - .30, zc, FRAME*1.7, 'HeroFrame', .004)
    for u in np.linspace(r0, r1, 5)[1:-1]: bar(u - .04, u + .04, -.1, 2.92, zc - .24, zc - .03, FRAME*1.7)
    bar(r0 + .1, r1 - .1, -.1, 2.92, zc - .05, zc - .015, FRAME*2.6)
    for u in np.linspace(r0 + .35, r1 - .35, 4): m.tube([(u, 2.72, zc - .02), (u, .55, 7.66)], .018, 8, 'HeroSteel', STEEL*.45); bar(u - .05, u + .05, 2.64, 2.80, zc - .02, zc + .05, FRAME*1.5); bar(u - .05, u + .05, .48, .62, 7.58, 7.68, FRAME*1.5)
    # the board: a shield with an open book, and the word for school; the name of the real one is left out
    s, b, z = 34.55, .845, 12.92; P = [(-.38, .55), (.38, .55), (.38, -.12), (.27, -.42), (0, -.66), (-.27, -.42), (-.38, -.12)]; m.solid([(s + x, z + y) for x, y in P], .82, .87, 'HeroPaint', NAVY, back=False)
    for q in ([(-.28, .16), (-.03, .06), (-.03, -.30), (-.28, -.20)], [(.03, .06), (.28, .16), (.28, -.20), (.03, -.30)]): m.solid([(s + x, z + y) for x, y in q], .865, .885, 'HeroPaint', WHITE, back=False)
    m.solid([(s + .10*cos(t), z + .32 + .10*sin(t)) for t in np.linspace(0, 2*pi, 13)[:-1]], .865, .885, 'HeroPaint', np.array([.75, .30, .02]), back=False); letters.writing('MƏKTƏB', 35.35, 39.45, 12.62, .62, .83, .05, 'HeroPaint', NAVY)
    # landing and eight steps
    for i in range(8):
        zt, front_ = 1.36 - .17*i, 3.60 + .345*i; e = .004 + .006*(i % 2); bar(33.60 + e, 39.85 - e, -.2 if i == 0 else 1.0, front_ - .02, zt - .21 if i < 7 else DEEP, zt - .028, STONE*.62, 'HeroTile')
        Q = [q[::-1] for q in cl.grid(cl.lines(33.58, 39.87, 1.25), cl.lines(1.30 if i == 0 else front_ - .40, front_, .8), lambda a, b: (a, -b, zt))]; cl.plates(Q, np.clip(STEP*1.12*dice.normal(1, .04, (len(Q), 1)), 0, 1), 'HeroTile', gap=.004, bevel=.004, thick=.03)
    bar(o0, o1, -.55, 1.31, 1.18, 1.37, STEP, 'HeroTile'); Q = cl.grid(cl.lines(1.32, 3.58, 1.13), cl.lines(.17, 1.33, .58), lambda a, b: (39.866, -a, b)); cl.plates([q[::-1] for q in Q], np.clip(STONE*.72*dice.normal(1, .04, (len(Q), 1)), 0, 1), 'HeroTile', gap=.005, bevel=.003, thick=.02); cl.plates([q*[1, 1, 1] - [6.282, 0, 0] for q in Q], STONE*.72, 'HeroTile', gap=.005, bevel=.003, thick=.02)
    for u in (33.70, 39.75): rail([(u, 1.42, 1.36), (u, 3.62, 1.36), (u, 5.98, .17)], .90)


def rail(P, high, tone=BLACK, step=.155):
    """An iron rail along a line on the ground: square posts, thin uprights, a flat bar on top and one near the foot."""
    P = np.asarray(P, float); X = lambda q: (q[0], -q[1], q[2])
    for a, b in zip(P[:-1], P[1:]):
        for h, w, t in ((high, .045, .025), (.10, .03, .02)): cl.beam(X(a + [0, 0, h]), X(b + [0, 0, h]), w, t, tone, 'HeroFrame')
        n = max(1, round(np.hypot(*(b - a)[:2])/step))
        for i in range(1, n): q = a + (b - a)*i/n; cl.beam(X(q + [0, 0, .10]), X(q + [0, 0, high]), .014, .014, tone, 'HeroFrame', (0, 1, 0))
    for q in P: cl.beam(X(q - [0, 0, .06]), X(q + [0, 0, high + .02]), .045, .045, tone, 'HeroFrame', (0, 1, 0))


def side_door(u, mirror):
    """The low stone porch at each end of the front: canopy, two leaves, three steps, two rails."""
    A, B = u, u + 3.03; X = (lambda a, b: (A + (B - b), A + (B - a))) if mirror else (lambda a, b: (a, b)); lo, hi = X(A + .10, B - .07); d0, d1 = X(64.08, 65.70) if not mirror else (1.0, 2.62)
    clad(lo, d0, -.05, .62, DEEP, 2.80, STONE, 1.1, .46, 'flr', gap=.004); clad(d1, hi, -.05, .62, DEEP, 2.80, STONE, 1.1, .46, 'flr', gap=.004); clad(d0, d1, -.05, .619, 2.50, 2.80, STONE, 1.7, .3, 'fu', gap=.004); w = (d1 - d0)/2
    for i in (0, 1):
        a = d0 + i*w; t = .07; F = FRAME*1.1; [bar(p, q, .30, .42, c, e, F) for p, q, c, e in ((a, a + t, .55, 2.5), (a + w - t, a + w, .55, 2.5), (a + t, a + w - t, .55, .55 + t), (a + t, a + w - t, 2.5 - t, 2.5))]; g = [(a + t, .36, .55 + t), (a + w - t, .36, .55 + t), (a + w - t, .36, 2.5 - t), (a + t, .36, 2.5 - t)]
        if mirror: glass(a + t, a + w - t, .55 + t, 2.5 - t, .36, 17, (d0, d1, .55, 2.5))
        else: quad('HeroPaint', g, (0, 1, 0), GREEN)
        x = a + (w - .11 if i == 0 else .11); m.tube([(x, .46, 1.35), (x, .46, 1.65)], .012, 6, 'HeroSteel', STEEL*.5)
    bar(A, B, .0, 1.50, 2.80, 3.06, PLASTER*1.02, 'HeroTile', .01); bar(A - .02, B + .02, -.0 + .01, 1.53, 3.05, 3.085, PIPE*.8); e0, e1 = X(A - .08, B + .03)
    for i in range(3): zt = .55 - .183*i; f = 1.75 + .33*i + (.5 if i == 2 else 0); k = .02 + .006*(i % 2); bar(e0 + k, e1 - k, .0, f - .02, zt - .223 if i < 2 else DEEP, zt - .03, STONE*.62, 'HeroTile'); Q = [q[::-1] for q in cl.grid(cl.lines(e0, e1, 1.6), [.60 if i == 0 else f - .40 - (.5 if i == 2 else 0), f], lambda a, b: (a, -b, zt))]; cl.plates(Q, STEP*1.08*dice.uniform(.94, 1.05), 'HeroTile', gap=.004, bevel=.004, thick=.03)
    bar(d0 - .02, d1 + .02, -.05, .63, .40, .56, STEP, 'HeroTile')
    for x in (e0 + .12, e1 - .12): rail([(x, .72, .55), (x, 1.70, .55), (x, 2.35, .20)], .85)


def back():
    """Not seen on any photograph: made with the windows and pipes of the front, and one door."""
    us = [L - u for u in (4.45, 8.01, 10.96, 14.38, 17.42, 21.33, 24.33, 27.93, 30.93, 34.3, 39.2, 42.51, 45.51, 48.98, 51.98, 55.92, 58.87, 62.18)]; H = [h for h in three(us) if not (32.4 < (h[0] + h[1])/2 < 36.1 and h[2] < 4.5)]; dr = (33.0, 34.6, .55, 2.75)
    wall(0., L, ZP, ZB + .05, H, salt=5, tone=PLASTER*.99)
    for h in H: window(*h)
    for u in (3.0, 12.7, 19.4, 26.2, 40.9, 47.3, 54.1, 63.6): pipe(u, ZB + .02)
    plinth(0., L, [(u - .91, u + .91, .10, .64) for u in (9.3, 22.7, 44.0, 57.4)]); clad(dr[0] - .5, dr[1] + .5, -.05, .35, .5, 3.1, STONE, 1.2, .52, 'flr', gap=.004); w = .8
    for i in (0, 1): a = dr[0] + i*w; bar(a, a + w - .01, .30, .38, .55, 2.75, FRAME*1.4); glass(a + .1, a + w - .11, 1.5, 2.6, .385, 18, (dr[0], dr[1], .55, 2.75))
    bar(dr[0] - .8, dr[1] + .8, 0., 1.4, 3.1, 3.3, PLASTER, 'HeroTile', .01); bar(dr[0] - .8, dr[1] + .8, 0., 1.6, DEEP, .52, STEP, 'HeroTile', .01); bar(dr[0] - .78, dr[1] + .78, 0., 1.95, DEEP, .26, STEP*.95, 'HeroTile', .01)


def gable(right):
    """The ends: one window of the passage on each floor, two rain pipes; on the right three air pipes that come out of the cellar."""
    H = [(D/2 - .95, D/2 + .95, a, b) for a, b in ROWS]; wall(0., D, ZP, ZB + .05, H, salt=7 + right); [window(*h, cols=3) for h in H]; plinth(0., D, [], low_by=.006); pipe(1.0 if right else 1.6, ZB + .02); pipe(D - 1.0, ZB + .02)
    if right:
        for u, z in ((4.0, 5.65), (7.4, 5.75), (12.6, 5.75)):
            m.tube([(u, .42, .05), (u, .42, z), (u, .47, z + .20), (u, .60, z + .34), (u, .80, z + .40), (u, 1.22, z + .40)], .235, 18, 'HeroSteel', STEEL*dice.uniform(.9, 1.05)); bar(u - .32, u + .32, .0, .74, DEEP, .55, STONE*.7, 'HeroTile', .01)
            for q in np.arange(.75, z, .30): m.tube([(u, .42, q), (u, .42, q + .035)], .247, 18, 'HeroSteel', STEEL*.85)
            m.tube([(u, 1.20, z + .40), (u, 1.23, z + .40)], .20, 14, 'HeroFrame', BLACK)


def band(x0, x1, y0, y1, z0, z1, wide=1.2, rows=(.35, .95, 1.56), tone=BAND, out=.17, thick=.45):
    """The wide band of large plates round the top of a house: plates, the edge of sheet metal, the wall behind it over the roof."""
    X0, X1, Y0, Y1 = x0 - out, x1 + out, y0 - out, y1 + out; e = .03; Z = [z0] + [z0 + r for r in rows] + [z1]
    for a, b, lng in (((X0, Y0), (X1, Y0), 1), ((X1, Y0), (X1, Y1), 0), ((X1, Y1), (X0, Y1), 1), ((X0, Y1), (X0, Y0), 0)):
        a, b = np.array(a), np.array(b); w = np.linalg.norm(b - a); t = (b - a)/w; n = np.array([t[1], -t[0]]); at = lambda u, z, d=0.: (*(a + t*u + n*d), z); Q = cl.grid(cl.lines(0, w, wide), Z, at); tones = np.clip(tone*dice.normal(1, .028, (len(Q), 1))*(1 + dice.normal(0, .006, (len(Q), 3))), 0, 1); cl.plates(Q, tones, 'HeroTile', gap=.007, bevel=.003, thick=e, tilt=.0006)
        P = lambda u, z, d: np.array(at(u, z, d))*[1, -1, 1]; N = lambda k: (n[0]*k, -n[1]*k, 0); i = thick
        fine('HeroTile', P(e, z0 + .014, -e), P(w - e, z0 + .014, -e), P(w - e, z1, -e), P(e, z1, -e), N(1), tone*.3); fine('HeroTile', P(i, z0 + .3, -i), P(w - i, z0 + .3, -i), P(w - i, z1, -i), P(i, z1, -i), N(-1), tone*.75)
        fine('HeroTile', P(.012, z0 + .012, -.012), P(w - .012, z0 + .012, -.012), P(w - .3, z0 + .012, -.3), P(.3, z0 + .012, -.3), (0, 0, -1), tone*.8)
        for (d0, za), (d1, zb), nn in (((.02, z1 - .05), (.02, z1 + .025), None), ((.02, z1 + .025), (-i - .02, z1 + .03), 1), ((-i - .02, z1 + .03), (-i - .02, z1 - .05), -1), ((-i - .02, z1 - .05), (-i, z1 - .05), 0), ((0., z1 - .05), (.02, z1 - .05), 0)):
            fine('HeroSteel', P(-d0, za, d0), P(w + d0, za, d0), P(w + d1, zb, d1), P(-d1, zb, d1), N(1) if nn is None else (0, 0, 1) if nn == 1 else N(-1) if nn == -1 else (0, 0, -1), STEEL*.42, 1.2)


def flat(x0, x1, y0, y1, z, tone=ROOF): fine('HeroRoof', (x0, -y0, z), (x1, -y0, z), (x1, -y1, z), (x0, -y1, z), (0, 0, 1), tone, 1.1)


def cooler(x, y, z, turn=0):
    """The outside part of a cooling machine on its two feet."""
    with m.at(x, y, turn, z):
        bar(-.45, .45, -.17, .17, .12, .78, WHITE*.80, 'HeroPaint', .012); [bar(a - .03, a + .03, -.2, .2, 0., .13, STEEL*.4, 'HeroSteel') for a in (-.33, .33)]
        m.tube([(-.12, .165, .45), (-.12, .186, .45)], .27, 18, 'HeroFrame', BLACK*2); [bar(-.12 - .26, -.12 + .26, .186, .192, q, q + .012, WHITE*.6, 'HeroPaint') for q in np.arange(.26, .66, .075)]


def roof():
    band(0., L, 0., D, ZB, ZT); flat(.2, L - .2, .2, D - .2, 13.05); x0, x1, y0, y1 = 43.2, 47.8, 3.9, 9.3
    with m.at(x0, y0): wall(0, x1 - x0, 12.9, 16.45, [], sills=False)
    for a, b, t, w in ((x1, y0, 1, y1 - y0), (x1, y1, 2, x1 - x0), (x0, y1, 3, y1 - y0)):
        with m.at(a, b, t):
            h = [(1.2, 2.1, 13.12, 15.2)] if t == 1 else []; wall(0, w, 12.9, 16.45, h, sills=False)
            for q in h: bar(q[0], q[1], -.2, -.12, q[2], q[3], STEEL*.6, 'HeroSteel')
    cl.box(x0 - .25, x1 + .25, y0 - .25, y1 + .25, 16.45, 16.62, STEEL*.5, 'HeroSteel', .0)
    for x, y, t in ((8., 12., 0), (9.3, 12., 0), (10.6, 12., 0), (20., 5.5, 1), (20., 6.9, 1), (30.5, 13.2, 0), (31.8, 13.2, 0), (55., 12.5, 2), (56.4, 12.5, 2), (61., 6., 1)): cooler(x, y, 13.05, t)
    for x, y in ((14., 6.), (26., 12.6), (38., 6.4), (52., 6.2), (63., 13.)): cl.box(x - .45, x + .45, y - .35, y + .35, 13.0, 14.1, PLASTER*.8, 'HeroTile', .0); cl.box(x - .6, x + .6, y - .5, y + .5, 14.1, 14.17, STEEL*.5, 'HeroSteel', .0)


# --- the house behind and the fence -----------------------------------------------------------------------------------------------------------------------
def second():
    """The house behind the yard side: no photograph shows it. The outline is from the map, the rest is a plain guess in the manner of the front house."""
    A, B, za, zb = (-7.05, 22.75, 28.0, 47.65), (22.75, 56.2, 31.6, 46.0), 8.3, 7.6; tone = PLASTER*.97
    high = lambda w, n: [((i + .5)*w/n - .9, (i + .5)*w/n + .9, 4.1, 6.5) for i in range(n)]; low = lambda w, n: [((i + .5)*w/n - .68, (i + .5)*w/n + .68, 1.45, 2.65) for i in range(n)]; two = lambda w, n, off=0.: [((i + .5)*w/n - .68, (i + .5)*w/n + .68, a, b) for i in range(n) for a, b in ((1.5, 3.3), (4.8, 6.6))]
    for (x, y, t, w), H, z in (((A[0], A[2], 0, A[1] - A[0]), high(29.8, 7) + low(29.8, 7), za), ((A[1], A[2], 1, B[2] - A[2] + .1), [], za), ((A[1], A[3], 1, 0), None, za), ((A[1], A[3], 2, A[1] - A[0]), high(29.8, 7) + low(29.8, 7), za), ((A[0], A[3], 3, A[3] - A[2]), high(19.65, 4), za),
                               ((B[0], B[2], 0, B[1] - B[0]), [h for h in two(33.45, 10) if not (16.7 < h[0] < 20 and h[2] < 3)], zb), ((B[1], B[2], 1, B[3] - B[2]), two(14.4, 3)[2:4], zb), ((B[1], B[3], 2, B[1] - B[0]), two(33.45, 10), zb)):
        if H is None: continue
        with m.at(x, y, t):
            wall(0, w, .5, z - 1.15, H, tone, salt=20 + t); [window(*h, cols=3 if h[1] - h[0] > 1.6 else 2) for h in H]; plinth(0, w, [], top=.5, low_by=.006*(t % 2))
            for u in ([.7, w - .7] if w > 10 else []): pipe(u, z - 1.13)
    with m.at(A[1], B[3], 1): wall(0, A[3] - B[3], .5, za - 1.15, [], tone, salt=31); plinth(0, A[3] - B[3], [], top=.5, low_by=.006)
    with m.at(A[1], B[2] + .1, 1): wall(0, B[3] - B[2] - .1, 5., za - 1.15, [], tone, salt=32)
    band(*A, za - 1.2, za, rows=(.6,)); band(B[0] - .3, *B[1:], zb - 1.2, zb, rows=(.6,)); flat(A[0] + .2, A[1] - .2, A[2] + .2, A[3] - .2, za - .6); flat(B[0], B[1] - .2, B[2] + .2, B[3] - .2, zb - .6)
    with m.at(B[0], B[2]):
        a, b = 17.55, 19.25; clad(a - .3, b + .3, -.05, .30, DEEP, 3.0, STONE, 1.2, .5, 'flr', gap=.004); bar(a - .7, b + .7, 0., 1.5, 3.0, 3.2, tone, 'HeroTile', .01); bar(a - .6, b + .6, 0., 1.5, DEEP, .16, STEP, 'HeroTile', .01)
        for i in (0, 1): c = a + i*.85; bar(c, c + .84, .29, .36, .16, 2.6, FRAME*1.4); glass(c + .1, c + .74, 1.2, 2.45, .365, 19, (a, b, .16, 2.6))
    for x, y, t in ((0., 36., 0), (1.4, 36., 0), (12., 40., 1), (30., 38.8, 0), (31.4, 38.8, 0), (45., 40., 2)): cooler(x, y, (za if x < A[1] else zb) - .6, t)


FENCE = ((60.0, -27.3), (-8.95, -3.78))                                        # the yard's edge: right end from the map, left end from the photograph
def fence():
    """Pale stone with square posts, between them iron bars; behind it black lamps with a bent arm."""
    a, b = np.array(FENCE[1]), np.array((60., -24.8)); w = float(np.linalg.norm(b - a)); t = (b - a)/w; turn = np.arctan2(t[1], t[0])/(pi/2); g0, g1 = 47.2, 51.7          # the gate is a guess
    with m.at(a[0], a[1], turn):
        n = round(g0/2.02); P = list(np.linspace(.23, g0 - .23, n + 1)) + list(np.linspace(g1 + .23, w - .23, round((w - g1)/2.02) + 1))
        for u0, u1 in ((0., g0), (g1, w)): clad(u0, u1, -.17, .17, DEEP, .93, STONE, 1.02, .46, 'flrb', zs=[DEEP, -1., 0., .46, .93])
        for i, u in enumerate(P):
            clad(u - .225, u + .225, -.225, .225, DEEP, 2.12, STONE*dice.uniform(.96, 1.03), .5, .4, 'flrb', zs=[DEEP, -.5, 0., .42, .84, 1.27, 1.70, 2.12], cap=False); bar(u - .26, u + .26, -.26, .26, 2.12, 2.18, STONE*.95, 'HeroTile', .01)
            if i + 1 < len(P) and not (u < g0 < P[i + 1]):
                q0, q1 = u + .22, P[i + 1] - .22; [bar(q0, q1, .012, .05, z, z + .045, BLACK) for z in (1.05, 1.86)]
                for x in np.linspace(q0 + .14, q1 - .14, 8): bar(x - .028, x + .028, .05, .075, .97, 2.10, BLACK)
        for u in np.arange(6.5, w, 9.4):
            if g0 - 1 < u < g1 + 1: continue
            u = min(P, key=lambda p: abs(p - u)) + 1.0; m.tube([(u, -.42, DEEP), (u, -.42, 3.45)], .05, 8, 'HeroFrame', BLACK); m.tube([(u, -.42, 3.42), (u + 1.05, .10, 3.98)], .042, 8, 'HeroFrame', BLACK); bar(u + .75, u + 1.35, .02, .20, 3.93, 4.0, BLACK*1.4)
        for u0, u1 in ((g0 + .03, (g0 + g1)/2 - .02), ((g0 + g1)/2 + .02, g1 - .03)):
            for z in (.12, 1.0, 1.95): bar(u0, u1, -.03, .03, z, z + .06, BLACK*1.5)
            for x in np.arange(u0 + .03, u1, .135): bar(x - .012, x + .012, -.012, .012, .10, 2.05, BLACK*1.5)


def frontside(): front()
def backside():
    with m.at(L, D, 2): back()
def ends():
    with m.at(L, 0., 1): gable(True)
    with m.at(0., D, 3): gable(False)


PARTS = dict(front=frontside, back=backside, ends=ends, roof=roof, second=second, fence=fence)
def lay(k):
    with m.at(-OX, -OY): PARTS[k]()


def hull():
    b = lambda x0, x1, y0, y1, z0, z1: m.hull_box(x0 - OX, x1 - OX, y0 - OY, y1 - OY, z0, z1); b(-.19, L + .19, -.19, D + .19, DEEP, ZT + .03); b(33.19, 40.26, -.85, 5., DEEP, ZT + .37); b(33.6, 39.85, -1.3, 0., DEEP, 9.); b(43., 48., 3.7, 9.5, 13., 16.6)
    m.hull_ramp(33.58 - OX, 39.87 - OX, -6.0 - OY, -3.6 - OY, DEEP, .02, 1.36, 'y'); b(33.58, 39.87, -3.6, 0., DEEP, 1.36); b(63.35, 66.5, -1.5, 0., DEEP, 3.08); b(.1, 3.28, -1.5, 0., DEEP, 3.08); b(63.35, 66.5, -2.9, -1.5, DEEP, .37); b(.1, 3.28, -2.9, -1.5, DEEP, .37)
    b(-7.24, 22.94, 27.81, 47.84, DEEP, 8.33); b(22.75, 56.39, 31.41, 46.19, DEEP, 7.63); b(40.2, 42.0, 30.1, 31.6, DEEP, .5); b(31.2, 34.5, 18.4, 20.0, DEEP, .52)
    for y in (4., 7.4, 12.6): b(66.5, 67.86, y - .32, y + .32, DEEP, 6.2)
    a, e = np.array(FENCE[1]), np.array((60., -24.8)); w = np.linalg.norm(e - a); t = (e - a)/w; n = np.array([t[1], -t[0]])
    for u0, u1 in ((0., 47.2), (51.7, w)): m.hull_prism([a + t*u + n*d - [OX, OY] for u, d in ((u0, -.27), (u1, -.27), (u1, .27), (u0, .27))], DEEP, 2.15)
