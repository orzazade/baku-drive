"""What the stations of the purple line (2016 and later) share: a wide platform in a box of 7 cars and more, ceilings of long white panels with lines of light across, a middle floor with holes in it, roof windows, rails with waved bars, escalators one flight after the other. Written after the pictures of the openings of Memar Əcəmi-2, 8 Noyabr and Avtovağzal. x along the platform, y = 0 its middle, z = 0 its floor."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import columns as c, shallow as sh
from core import Part, lin
from stations import flat, rail

EDGE, TRACK, WALL = 6.0, 7.45, 9.35          # half the platform, middle of the track, wall behind it
MEET = 5.0                                   # from here outwards the end wall is that of the tunnel mouth
STEEL = 'c4c7c9'


# ---- parts
def waverail(p, a, b, z=0., high=1.05, every=1.5, bars=4, hit=True):
    """A rail of steel from a to b (x, y): posts, a round handrail, waved bars between."""
    a, b = np.array(a, float), np.array(b, float); L = hypot(*(b - a)); u = (b - a)/L; v = np.array([-u[1], u[0]]); n = max(1, round(L/every)); at = lambda t, h, o=0.: (*(a + u*t + v*o), z + h)
    p.rod('Metal', [at(0, high), at(L, high)], .032, 10, STEEL)
    for i in range(n + 1):
        t = min(max(i*L/n, .03), L - .03); q = [at(t - .028, 0, -.012), at(t + .028, 0, -.012), at(t + .028, 0, .012), at(t - .028, 0, .012)]
        for k in range(4): A, B = q[k], q[(k + 1) % 4]; p.poly('Metal', [A, B, (B[0], B[1], z + high - .03), (A[0], A[1], z + high - .03)], None, 'a9adb0')
        p.prism('Metal', [(at(t, 0)[0] + .055*cos(w), at(t, 0)[1] + .055*sin(w)) for w in np.arange(8)*tau/8], z, z + .012, 'z', 'a9adb0', (False, True), smooth=False)
    m = max(2, round(L/.19)); T = np.linspace(0, L, m + 1)
    for j in range(bars):
        h = .20 + j*.19; w = [h + .035*sin(tau*t/(L/n)*1.) for t in T]
        for i in range(m):
            for o in (1, -1): A, B = at(T[i], w[i], .004*o), at(T[i + 1], w[i + 1], .004*o); P = [(*A[:2], A[2] - .016), (*B[:2], B[2] - .016), (*B[:2], B[2] + .016), (*A[:2], A[2] + .016)]; p.poly('Metal', P[::-o], None, 'b9bdc0')
            A, B = at(T[i], w[i], .004), at(T[i + 1], w[i + 1], .004); C, D = at(T[i + 1], w[i + 1], -.004), at(T[i], w[i], -.004); p.poly('Metal', [(*q[:2], q[2] + .016) for q in (D, C, B, A)], None, 'd0d3d5'); p.poly('Metal', [(*q[:2], q[2] - .016) for q in (A, B, C, D)], None, 'a3a7aa')
    if hit: lo, hi = np.minimum(a, b) - .04, np.maximum(a, b) + .04; p.hits_box((*lo, z), (*hi, z + high))


def lined(p, x0, x1, y0, y1, z, tint='e9e9e8', every=1.5, lumen=3400, warm=4700, panel=1.2, a=.35, b=.35, first=None, lit=2):
    """A ceiling of long panels between y0 and y1 (y1 the farther one, both on one side of the middle) with lines of light across it. a, b: how far the lines stay away from both edges; one lamp stands for `lit` lines."""
    lo, hi = sorted((y0, y1)); n = max(1, round((hi - lo)/panel)); Y = np.linspace(lo, hi, n + 1); X = np.linspace(x0, x1, max(2, round((x1 - x0)/3.) + 1)); c.sheet(p, X, Y, z, tint)
    for y in Y[1:-1]: p.box('Paint', (x0, y - .006, z - .003), (x1, y + .006, z), 'b4b5b5', skip='xXZ')
    u, v = (lo + a, hi - b) if abs(lo) < abs(hi) else (lo + b, hi - a); k = round((x1 - x0)/every); d = (x1 - x0)/k
    for i in range(k):
        x = x0 + (i + .5)*d; p.box('Lamp', (x - .03, u, z - .006), (x + .03, v, z), skip='Z')
        if i % lit == 0: p.light((x + (lit - 1)*d/2 if i + lit <= k else x, (u + v)/2, z - .04), (.25*d*lit, v - u), lumen*(min(lit, k - i)/2), warm)


def waves(p, x0, x1, y, s, z, lines=((.42, 0., .10, 'c8b08a'), (.27, .9, .05, 'cdb793')), period=12., sticks=True, tint='bda27a'):
    """Waves of darker stone let into the wall at y, seen from -s; lines: (height of the wave, shift, width, tint)."""
    m = max(2, round((x1 - x0)/.3)); X = np.linspace(x0, x1, m + 1); w = y - s*.004
    for j, (A, o, b, t) in enumerate(lines):
        Z = z + A*np.sin(tau*X/period + o) + .10*np.sin(tau*X/period*3 + o*2); w_ = w - s*.001*j
        for i in range(m): flat(p, 'Paint', [(X[i], w_, Z[i] - b/2), (X[i + 1], w_, Z[i + 1] - b/2), (X[i + 1], w_, Z[i + 1] + b/2), (X[i], w_, Z[i] + b/2)], (0, -s, 0), t)
    if sticks:
        for x, l, h in ((2.1, -.35, 1.3), (4.7, .30, 1.1), (7.9, -.28, 1.2), (10.2, .4, 1.0)):
            if x0 < x < x1: q = np.array([x, z - h/2]), np.array([x + l, z + h/2]); flat(p, 'Paint', [(q[0][0] - .014, w - s*.003, q[0][1]), (q[0][0] + .014, w - s*.003, q[0][1]), (q[1][0] + .014, w - s*.003, q[1][1]), (q[1][0] - .014, w - s*.003, q[1][1])], (0, -s, 0), tint)


def upright(p, x, y, s, z0, z1, lumen=900, warm=4600, w=.05):
    """An upright line of light in the wall at y, seen from -s."""
    q = sorted((y, y - s*.006)); p.box('Lamp', (x - w/2, q[0], z0), (x + w/2, q[1], z1), skip='Y' if s > 0 else 'y')
    if lumen: p.light((x, y - s*.05, (z0 + z1)/2), (w, z1 - z0), lumen, warm, look=[0., -s, 0.], along=[1., 0., 0.])


def roof(p, x0, x1, w, z0, z1, every=3., lumen=15000, warm=6200, tint='f4f4f3'):
    """Roof windows over the middle: walls up from the ceiling at z0, white beams across, over them panes with fins, day behind them."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3.) + 1))
    for s in (1, -1): [flat(p, 'Paint', [(a, s*w, z0), (b, s*w, z0), (b, s*w, z1), (a, s*w, z1)], (0, -s, 0), tint) for a, b in zip(X[:-1], X[1:])]
    c.sheet(p, X, np.linspace(-w, w, 3), z1, 'dfe6ec'); n = round((x1 - x0)/every); d = (x1 - x0)/n
    for i in range(n):
        x = x0 + (i + .5)*d; p.box('Paint', (x - .25, -w, z1 - 1.75), (x + .25, w, z1 - .75), 'f6f6f5', skip='yY')
        for k in (-1, 1):
            m = x + k*d*.33; p.box('Lamp', (m - .34, -w + .12, z1 - .03), (m + .34, w - .12, z1 - .02), skip='Z')
            [p.box('Paint', (m - .36, y - .02, z1 - .26), (m + .36, y + .02, z1 - .031), 'ffffff', skip='Z') for y in np.linspace(-w + .5, w - .5, 6)]
        p.light((x + d/2 if i < n - 1 else x - d/2, 0, z1 - .35), (1.6, 2*w - .5), lumen, warm)


def slab(p, x0, x1, hole, edge, z0, z1, w, tint='f0f0ee'):
    """The sides of a hole in the floor above: hole (x0, x1), half width w, from the ceiling below z0 to the floor z1; edge: which ends are closed (bool, bool)."""
    a, b = hole; X = np.linspace(a, b, max(2, round((b - a)/3.) + 1))
    for s in (1, -1):
        for u, v in zip(X[:-1], X[1:]): flat(p, 'Paint', [(u, s*w, z0), (v, s*w, z0), (v, s*w, z1), (u, s*w, z1)], (0, -s, 0), tint)
        q = sorted((s*w, s*(w - .012))); p.box('Metal', (a, q[0], z0 + .02), (b, q[1], z0 + .10), STEEL, skip='xXY' if s > 0 else 'xXy')
    for x, n, on in ((a, 1, edge[0]), (b, -1, edge[1])):
        if on: [flat(p, 'Paint', [(x, u, z0), (x, v, z0), (x, v, z1), (x, u, z1)], (n, 0, 0), tint) for u, v in ((-w, 0.), (0., w))]


def vent(p, x, y, s, z0, z1, w=.40):
    """An upright grille in the wall at y."""
    q = sorted((y, y - s*.03)); p.box('Metal', (x - w/2, q[0], z0), (x + w/2, q[1], z1), 'c9ccce', skip='Y' if s > 0 else 'y'); n = round((z1 - z0)/.05)
    for i in range(n): z = z0 + .03 + (z1 - z0 - .06)*(i + .5)/n; q = sorted((y - s*.029, y - s*.036)); p.box('Metal', (x - w/2 + .03, q[0], z - .011), (x + w/2 - .03, q[1], z + .011), '5e6164', skip='xX' + ('Y' if s > 0 else 'y'))


def bulkhead(p, x, y, s, z, lumen=2600, warm=3600):
    """An oval lamp behind a cage on the wall over the track."""
    for r0, r1, h, m, t in ((.17, .10, .03, 'Metal', 'b9bcbe'), (.145, .08, .085, 'Lamp', 'ffffff')): O = [(x + r0*cos(a), z + r1*sin(a)) for a in np.arange(16)*tau/16]; q = sorted((y - s*.001, y - s*h)); p.prism(m, O, q[0], q[1], 'y', t, (s > 0, s < 0))
    for a, b in (((x - .15, z), (x + .15, z)), ((x - .05, z - .08), (x - .05, z + .08)), ((x + .05, z - .08), (x + .05, z + .08))): p.rod('Metal', [(a[0], y - s*.03, a[1]), (a[0]*.7 + x*.3, y - s*.10, a[1]*.7 + z*.3), (b[0]*.7 + x*.3, y - s*.10, b[1]*.7 + z*.3), (b[0], y - s*.03, b[1])], .006, 5, '8d9092')
    p.light((x, y - s*.14, z), (.28, .14), lumen, warm, look=[0., -s*.8, -.6])


def liftbox(p, x0, x1, w, H, tint='9cc8cc'):
    """The shaft of a lift in glass that lets light through, with steel at the joints and a door that looks to -x."""
    p.box('Paint', (x0, -w, 0), (x1, w, H), tint, skip='zZ'); p.hits_box((x0, -w, 0), (x1, w, H))
    for z in (.01, .9, 2.15, H - .03):
        for y in (-w, w): p.box('Metal', (x0 - .006, y - .012, z), (x1 + .006, y + .012, z + .02), 'd4d8da')
        p.box('Metal', (x0 - .012, -w, z), (x0, w, z + .02), 'd4d8da', skip='X')
    p.box('Metal', (x0 - .02, -.55, 0), (x0, .55, 2.12), 'c9cdd0', skip='X'); p.box('Paint', (x0 - .024, -.006, .02), (x0 - .019, .006, 2.08), '3a3d40', skip='X'); p.box('Paint', (x0 - .03, .68, 1.05), (x0, .80, 1.25), 'e9ebec', skip='X')
    for z, t in ((2.35, 'f3f3f1'), (2.58, '7a4a9c'), (2.62, 'f3f3f1')): p.box('Paint', (x0 - .03, -.8, z), (x0, .8, z + (.18 if t[0] == 'f' else .03)), t, skip='X')
