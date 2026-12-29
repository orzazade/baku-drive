"""28 May (1967, renewed since): the hall between the pillars, the platforms, the low hall and the steps to Cəfər Cabbarlı.

x runs along the track, y = 0 is the middle of the hall, z = 0 the floor of the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, asin
from core import Part, lin, turn, shapes
import stations as st
from stations import wall, bow, flat, rail
from may28_print import uv, use
from furniture import framed

use()
BAY, HALF, GAP = 8.1, 2.5, 1.55                 # length of a bay, half a pillar, half a passage
WALLY, TRIMY, TRIMZ = 3.35, 3.05, 2.65          # foot of the hall's wall, its edge at the top, height of the edge
C, R = 1.125, 3.64                              # middle and radius of the vault
OUT, AXIS, C2, R2 = 6.05, 9.15, .956, 3.594     # outer face of the pillars; vault over platform and track
FLOOR, STRIP, HANG = 8.45, 1.29, 4.30           # here the edge pieces begin; half width and height of the strip of light
CROWN = 3.60                                    # top of the passages
WHITE, GREY, STEEL, BLACK, DARK, LINE = 'eef0f4', 'd5d7dc', 'b9bcc0', '26282a', '5b4c4a', 'e6e2da'
M = lambda x=1, y=1, dx=0.: np.array([[x, 0, 0, dx], [0, y, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
STAND = [(WALLY, .14), (WALLY, 1.2), (WALLY, 2.0)] + [(WALLY - .30*q**1.7, 2.0 + .65*q) for q in (.2, .4, .6, .8, .92, 1.)]
yv = lambda z: np.sqrt(R*R - (np.asarray(z, float) - C)**2)            # the hall's vault at a height
ys = lambda z: AXIS - np.sqrt(R2*R2 - (np.asarray(z, float) - C2)**2)
arch = lambda x: TRIMZ + (CROWN - TRIMZ)*np.sqrt(np.clip(1 - ((HALF + GAP - np.asarray(x, float))/GAP)**2, 0, 1))


def hall(x, a, o=0.): return np.stack([x, (R + o)*np.cos(a), C + (R + o)*np.sin(a)], -1)
def side(x, a, o=0.): return np.stack([x, AXIS - (R2 + o)*np.cos(a), C2 + (R2 + o)*np.sin(a)], -1)
def rows(f, g, n): return np.array([f + (g - f)*k/n for k in range(n + 1)])
def ang(z, c, r): return np.arcsin(np.clip((np.asarray(z, float) - c)/r, -1, 1))


# ---- light and floor
def ribbon(p, put, x0, x1, n, half, nodes, look):
    """The strip of light: n cells of crossing bars. put(x, v, h) -> point, v across, h out of the plate towards the eye. nodes: v of the crossings."""
    P = (x1 - x0)/n; w = .062
    def plate(mat, q, h, tint):
        c = [put(x, v, h) for x, v in q]; p.oriented(mat, c, [look]*4, [(x, v) for x, v in q], [(0, 1, 2), (0, 2, 3)], tint)
    def bar(xa, va, xb, vb, h, mat='Lamp', w=w, tint='ffffff'):
        if abs(xb - xa) < 1e-9: q = [(xa - w/2, va), (xa + w/2, va), (xa + w/2, vb), (xa - w/2, vb)]
        else: t = w/2*sqrt(1 + ((vb - va)/(xb - xa))**2); q = [(xa, va - t), (xb, vb - t), (xb, vb + t), (xa, va + t)]
        plate(mat, q, h, tint)
        for a, b in ((0, 1), (2, 3)) if abs(xb - xa) > 1e-9 else ((1, 2), (3, 0)):
            u, v = q[a], q[b]; m = np.mean(q, 0); d = np.array(put(*(np.array(u) + v)/2, h)) - np.array(put(*m, h)); e = np.array(put(*v, h)) - np.array(put(*u, h)); d = d - e*(d@e)/(e@e); p.oriented('Paint', [put(*u, h), put(*v, h), put(*v, 0), put(*u, 0)], [d]*4, [(0, 0), (1, 0), (1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], 'f4f4f2')
    V = [-half, *nodes, half]
    for a, b in zip(V[:-1], V[1:]):
        for i in range(n): plate('Paint', [(x0 + i*P, a), (x0 + (i + 1)*P, a), (x0 + (i + 1)*P, b), (x0 + i*P, b)], 0., lin('e4e6ec')*p.r.uniform(.96, 1.03))
    for v in nodes: [bar(x0, v + s*.045, x1, v + s*.045, .004, 'Paint', .018, '3a3c40') for s in (-1, 1)]; bar(x0, v, x1, v, .0052, 'Paint', .066, 'd9dbe0')
    for i in range(n):
        x = x0 + (i + .5)*P
        for v in nodes:
            for s, h in ((-1, .016), (1, .015)):
                e = [q for q in [half, -half, *nodes] if (q - v)*s > .1]; e = min(e, key=lambda q: abs(q - v)); far = e if abs(e) == half else (v + e)/2; bar(x - P/2, far, x, v, h); bar(x, v, x + P/2, far, h - .0014)
        bar(x, -half, x, nodes[0], .0175); bar(x, nodes[-1], x, half, .0175)
        if len(nodes) > 1: bar(x, nodes[0], x, nodes[-1], .003, 'Paint', .05, 'cfd1d6'); [bar(x + s*.034, nodes[0], x + s*.034, nodes[-1], .0022, 'Paint', .014, '3a3c40') for s in (-1, 1)]


def strip(p, x0, x1, n, lumen=19900):
    """Over the hall, with the lath round it."""
    ribbon(p, lambda x, v, h: (x, v, HANG - h), x0, x1, n, STRIP, (-.66, .66), (0, 0, -1)); k = max(1, round((x1 - x0)/2.7)); d = (x1 - x0)/k
    for s in (1, -1): q = sorted((s*STRIP, s*(STRIP + .035))); p.box('Paint', (x0, q[0], HANG - .03), (x1, q[1], HANG + .12), 'f2f3f5', skip='xX')
    for i in range(k): p.light((x0 + (i + .5)*d, 0, HANG - .04), (d*.9, 2.2), min(lumen*d/2.7, 19900), 4600)


SA, SB = np.array([6.90, 3.585]), np.array([8.40, 4.33])


def strip2(p, x0, x1, n, lumen=19000):
    """Over the platform (y > 0): it leans with the vault."""
    u = SB - SA; L = np.linalg.norm(u); u = u/L; m = np.array([u[1], -u[0]]); mid = (SA + SB)/2; ribbon(p, lambda x, v, h: (x, *(mid + u*v + m*h)), x0, x1, n, L/2, (0.,), (0, *m)); k = max(1, round((x1 - x0)/2.7)); d = (x1 - x0)/k
    for q, s in ((SA, -1), (SB, 1)):
        a, b, c = q - m*.05, q + m*.03, q + m*.03 + u*s*.03; e = c - m*.10
        for g, h, w in ((b, c, m), (c, e, u*s), (a, b, -u*s)): flat(p, 'Paint', [(x0, *g), (x1, *g), (x1, *h), (x0, *h)], (0, *w), 'f2f3f5', axes=(0, 1))
    for i in range(k): c = mid + m*.05; p.light((x0 + (i + .5)*d, *c), (d*.9, L*.85), min(lumen*d/2.7, 19900), 4600, look=[0., round(float(m[0]), 3), round(float(m[1]), 3)])


def floor(p, x0, x1, n, y1=FLOOR, sides=(1, -1), star=True):
    """Dark granite with the net of pale lines, n cells long."""
    P = (x1 - x0)/n; r = p.r; w = .05; pale = ('Granite', lambda: lin(LINE)*r.uniform(1.0, 1.25)); looks = {'line': pale, 'broad': pale, 'black': ('Granite', lin('2a2a2c'))}
    tone = lambda s: ('Granite', lin(('5b4c4a', '574a4a', '63504e', '50474a')[int(r.integers(4))])*r.uniform(.64, .92))
    if star:
        q = st.grid(x0, x1, -1.2, 1.2, P/2, .6, 0)
        for i in range(n + 1):
            x = x0 + (i + .5)*P
            if i < n: q = st.shape(q, shapes.circle(.085, 14, x, 0.), 'line')
        for i in range(-1, n + 1):
            x = x0 + (i + .5)*P; q = limited(q, (x, 0), (x + P, 1.2), w, 'line'); q = limited(q, (x, 0), (x + P, -1.2), w, 'line'); q = limited(q, (x + P, 0), (x, 1.2), w, 'line'); q = limited(q, (x + P, 0), (x, -1.2), w, 'line')
            if 0 <= i < n: q = limited(q, (x, -1.2), (x, 1.2), w, 'line')
        q = st.stripe(q, (x0, 0), (x1, 0), w*1.2, 'line'); st.lay(p, q, 0., looks, tone)
        for s in (1, -1): st.lay(p, [(P_, 'broad', k) for P_, _, k in st.grid(x0, x1, *sorted((s*1.2, s*1.355)), .9, .2, 0)], 0., looks, tone)
    for s in sides:
        q = st.grid(x0, x1, *sorted((s*(1.355 if star else OUT), s*y1)), .9, .62)
        for i in range(n): x = x0 + (i + .5)*P + .33; q = st.stripe(q, (x, 0), (x, 1), w, 'line') if x < x1 - .03 else q
        for y in (2.53, 3.65, 6.62, 7.75):
            if (1.4 if star else OUT) < y < y1: q = st.stripe(q, (x0, s*y), (x1, s*y), w*(1. if y != 7.75 else 1.4), 'line')
        st.lay(p, q, 0., looks, tone)


def limited(polys, a, b, w, mark):
    """A stripe that only cuts slabs near the stretch from a to b."""
    a, b = np.array(a, float), np.array(b, float); lo, hi = np.minimum(a, b) + 1e-5, np.maximum(a, b) - 1e-5
    if a[0] == b[0]: lo[0] -= w; hi[0] += w
    near = [q for q in polys if q[1] is None and (q[0].max(0) > lo).all() and (q[0].min(0) < hi).all()]; ids = {id(q) for q in near}; return [q for q in polys if id(q) not in ids] + st.stripe(near, a, b, w, mark)


# ---- pillars and vaults, a quarter at a time
def stand(p, x0, x1, laths=()):
    """The hall's wall: black foot set back, marble, leaning in at the top, steel edge."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.4) + 1)); e = x1 - .03*(abs(x1 - HALF) < 1e-6); bow(p, 'MarbleGold', STAND, X, toward=(-1, 0)); flat(p, 'Granite', [(x0, WALLY + .03, -.02), (e, WALLY + .03, -.02), (e, WALLY + .03, .14), (x0, WALLY + .03, .14)], (0, -1, 0), BLACK); flat(p, 'MarbleGold', [(x0, WALLY, .14), (x1, WALLY, .14), (x1, WALLY + .03, .14), (x0, WALLY + .03, .14)], (0, 0, -1), 'c9c2b6')
    p.box('Metal', (x0, TRIMY - .025, TRIMZ - .035), (x1, TRIMY + .02, TRIMZ + .012), STEEL, skip='xX'); flat(p, 'Paint', [(x0, TRIMY, TRIMZ), (x1, TRIMY, TRIMZ), (x1, float(yv(TRIMZ)), TRIMZ), (x0, float(yv(TRIMZ)), TRIMZ)], (0, 0, 1), 'e4e4e6')
    for x, a, b in laths:
        for i in range(len(STAND) - 1):
            (y0, z0), (y1, z1) = STAND[i], STAND[i + 1]; o = .012; q = [(x + a, y0 - o, z0), (x + b, y0 - o, z0), (x + b, y1 - o, z1), (x + a, y1 - o, z1)]; flat(p, 'Metal', q, (0, -(z1 - z0), y1 - y0), STEEL, axes=(0, 2))
            for d, s in ((a, -1), (b, 1)):
                if abs(x + d) > 1e-6: flat(p, 'Metal', [(x + d, y0 - o, z0), (x + d, y0, z0), (x + d, y1, z1), (x + d, y1 - o, z1)], (s, 0, 0), STEEL)


def stand2(p, x0, x1, grille=True):
    """The pillar on the side of the train: marble, over it the grille with a star at both ends."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.4) + 1)); zg = 2.08; f = lambda a, b, z0, z1, y, mat, t: flat(p, mat, [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], (0, 1, 0), t)
    [f(a, b, .14, zg if grille else TRIMZ, OUT, 'MarbleGold', 'f6f2f2') for a, b in zip(X[:-1], X[1:])]; f(x0, x1 - .03*(abs(x1 - HALF) < 1e-6), -.02, .14, OUT - .03, 'Granite', BLACK); flat(p, 'MarbleGold', [(x0, OUT, .14), (x1, OUT, .14), (x1, OUT - .03, .14), (x0, OUT - .03, .14)], (0, 0, -1), 'c9c2b6')
    flat(p, 'Paint', [(x0, OUT, TRIMZ), (x1, OUT, TRIMZ), (x1, float(ys(TRIMZ)), TRIMZ), (x0, float(ys(TRIMZ)), TRIMZ)], (0, 0, 1), 'e4e4e6'); p.box('Metal', (x0, OUT - .01, TRIMZ - .03), (x1, OUT + .045, TRIMZ + .012), STEEL, skip='xX')
    if not grille: return
    f(x0, x1, zg, TRIMZ, OUT - .03, 'Paint', '6a6d73'); p.box('Metal', (x0, OUT - .03, zg), (x1, OUT + .03, zg + .035), STEEL, skip='xX'); e = x1 - .50
    for x in (e - .02, x1 - .0365): p.box('Metal', (x, OUT - .03, zg + .035), (x + .035, OUT + .03, TRIMZ - .03), STEEL, skip='zZ')
    for i in range(12): z = zg + .062 + i*.041; p.bar('Paint', (x0, OUT + .012, z), (e - .02, OUT + .012, z), .022, .03, (0, 1, .5), 'b9bcc2')
    if x0 < 1e-6: p.box('Metal', (0, OUT - .03, zg + .035), (.014, OUT + .022, TRIMZ - .03), STEEL, skip='zZx')
    c = np.array([e + .24, (zg + TRIMZ)/2]); star = [(.19 if k % 2 == 0 else .135) for k in range(16)]; Q = [c + star[k]*np.array([cos(k*tau/16), sin(k*tau/16)]) for k in range(16)]; f(e + .015, x1 - .035, zg + .035, TRIMZ - .03, OUT - .024, 'Paint', 'c9ccd0')
    for k in range(16): a, b = Q[k], Q[(k + 1) % 16]; p.bar('Paint', (a[0], OUT + .020 + .0005*(k % 2), a[1]), (b[0], OUT + .020 + .0005*(k % 2), b[1]), .034, .044, (0, 1, 0), 'a4a7ad')


def vaults(p, X, low, low2, cut=None):
    """White vaults of hall and platform over the columns X, from the heights low and low2 up."""
    n = 14; top = pi/2; a = np.broadcast_to(ang(low, C, R), X.shape); b = np.broadcast_to(ang(low2, C2, R2), X.shape)
    p.sheet('Paint', hall, np.broadcast_to(X, (n + 1, len(X))), rows(a, np.full(len(X), top), n), (0, 0, -1, 0), WHITE, lambda A, B: np.stack([A, B*R], 2)); vault2(p, X, b)


def vault2(p, X, b):
    n = 14; end = pi - float(ang(2.12, C2, R2)); p.sheet('Paint', side, np.broadcast_to(X, (n + 1, len(X))), rows(b, np.full(len(X), pi/2), n), (0, 0, -1, 0), WHITE, lambda A, B: np.stack([A, B*R2], 2)); X = X[[0, len(X)//2, -1]]; p.sheet('Paint', side, *np.meshgrid(X, np.linspace(pi/2, end, 11)), (0, -.3, -1, 0), WHITE, lambda A, B: np.stack([A, B*R2], 2))


def seams(p, xs, zs, x0, x1, low=TRIMZ + .02):
    """Hair joints of the white panels: across at xs, lengthwise at the heights zs."""
    for x in xs: q = np.linspace(float(ang(low, C, R)), 1.2, 9); p.sheet('Paint', lambda A, B: hall(A, B, -.007), *np.meshgrid([x - .004, x + .004], q), (0, 0, -1, 0), 'b4b7bd')
    for z in zs: a = float(ang(z, C, R)); p.sheet('Paint', lambda A, B: hall(A, B, -.0075), *np.meshgrid([x0, x1], [a, a + .0022]), (0, 0, -1, 0), 'b4b7bd')


def passage(p):
    """Half a way through the row of pillars: marble cheek, white barrel above it."""
    t = np.linspace(pi/2, 0, 13)[::-1]; x = HALF + GAP - GAP*np.cos(t); z = TRIMZ + (CROWN - TRIMZ)*np.sin(t); k = np.arange(13.); at = lambda i, v: np.stack([np.interp(i, k, x), np.interp(i, k, yv(z))*(1 - v) + np.interp(i, k, ys(z))*v, np.interp(i, k, z)], -1)
    p.sheet('Paint', at, *np.meshgrid(k, [0, .36, .64, 1.]), (HALF + GAP, 4.7, 1.5), 'dcdde2', lambda i, v: np.stack([i*.2, v*2.7], 2))
    for v in (.34, .66): p.sheet('Paint', lambda i, q: at(i, q) + np.stack([.003*np.cos(np.interp(i, k, t)), 0*i, -.003*np.sin(np.interp(i, k, t))], -1), *np.meshgrid(k, [v - .0025, v + .0025]), (HALF + GAP, 4.7, 1.5), '4a4c50')
    prof = [(WALLY, -.02), *STAND]; Y = np.linspace(3.75, OUT, 3)
    for (y0, z0), (y1, z1) in zip(STAND[:-1], STAND[1:]): flat(p, 'MarbleGold', [(HALF, y0, z0), (HALF, 3.75, z0), (HALF, 3.75, z1), (HALF, y1, z1)], (1, 0, 0), 'fff3dc')
    [flat(p, 'MarbleGold', [(HALF, a, .14), (HALF, b, .14), (HALF, b, TRIMZ), (HALF, a, TRIMZ)], (1, 0, 0), 'fff3dc') for a, b in zip(Y[:-1], Y[1:])]; flat(p, 'Granite', [(HALF - .03, WALLY + .03, -.02), (HALF - .03, OUT - .03, -.02), (HALF - .03, OUT - .03, .14), (HALF - .03, WALLY + .03, .14)], (1, 0, 0), BLACK)
    flat(p, 'MarbleGold', [(HALF, WALLY, .14), (HALF, OUT, .14), (HALF - .03, OUT, .14), (HALF - .03, WALLY, .14)], (0, 0, -1), 'c9c2b6'); p.box('Metal', (HALF - .01, TRIMY - .025, TRIMZ - .035), (HALF + .022, OUT + .045, TRIMZ + .012), STEEL, skip='x'); p.hits_box((0, TRIMY, 0), (HALF, OUT, 3.))


def bench(p, y, s):
    """Half a bench on the wall at y, sticking out to s; it is cut at x = 0."""
    b = lambda mat, x, d0, d1, z0, z1, t, skip='x': p.box(mat, (0, min(y + s*d0, y + s*d1), z0), (x, max(y + s*d0, y + s*d1), z1), t, skip=skip)
    b('MarbleGold', 1.02, -.03, .50, 0, .07, 'f1ece2', 'xz'); b('MarbleGold', .99, -.03, .46, .07, .27, 'f1ece2', 'xzZ'); b('Paint', 1.0, -.03, .49, .27, .345, '8a5426', 'xZ'); b('MarbleGold', 1.06, -.03, .54, .345, .425, 'f3efe6', 'x')
    for i in range(4): b('Paint', 1.05, .035 + i*.125, .035 + i*.125 + .108, .425, .452, lin('74402c')*p.r.uniform(.85, 1.15), 'xz')
    q = sorted((y, y + s*.54)); p.hits_box((0, q[0], 0), (1.06, q[1], .45))


def half(p, hp=HALF, furnished=True):
    """From the middle of a pillar (or its cut end) to the middle of a passage, for y > 0."""
    with p.at(M(1, 1, hp - HALF)):
        x0 = HALF - hp; X = np.r_[np.linspace(x0, HALF, max(2, round(hp/.9) + 1)), (HALF + GAP - GAP*np.cos(np.linspace(0, pi/2, 13)))[1:]]; z = np.where(X <= HALF + 1e-9, TRIMZ, arch(X)); vaults(p, X, z, z); passage(p)
        stand(p, x0, HALF, ((0., 0., .013), (.90, -.013, .013), (1.75, -.013, .013)) if furnished else ()); stand2(p, x0, HALF, furnished)
        if furnished: bench(p, WALLY, -1); bench(p, OUT, 1)


# ---- pieces
def bay():
    p = Part('May28Bay', 'One bay of the hall, 8.1 m: half a pillar, a passage, half a pillar on both sides, with benches, platforms and the strips of light', seed=1, limit=60000); p.length = BAY
    for x in (1, -1):
        for y in (1, -1):
            with p.at(M(x, y, 0 if x > 0 else BAY)): half(p)
    strip(p, 0, BAY, 6); floor(p, 0, BAY, 6)
    for y in (1, -1):
        with p.at(M(1, y)): strip2(p, 0, BAY, 6); seams(p, (2.5, 5.6), (3.62,), 0, BAY); passlight(p, HALF + GAP)
    p.hits_box((0, -FLOOR, -.3), (BAY, FLOOR, 0)); return p


def passlight(p, x):
    """Two short tubes on the wall of the passage's barrel, as on the photos."""
    p.box('Paint', (x - .62, 4.62, CROWN - .10), (x + .62, 4.74, CROWN - .055), 'c8cacc'); p.box('Lamp', (x - .60, 4.635, CROWN - .125), (x + .60, 4.725, CROWN - .099), skip='Z'); p.box('Paint', (x - .04, 4.65, CROWN - .056), (x + .04, 4.71, CROWN + .0), 'c8cacc', skip='zZ'); p.light((x, 4.68, CROWN - .14), (1.2, .09), 6000, 4600)


W0, SPR, TOPO = 2.50, 2.62, 3.32          # opening to the escalators: half width, where its flat arch begins, its top


def over(y): return SPR + (TOPO - SPR)*np.sqrt(np.clip(1 - (np.asarray(y, float)/W0)**2, 0, 1))


def end_escalators():
    L = .35 + 2*GAP + HALF; p = Part('May28EndEscalators', 'End of the hall towards the escalators: x = 0 is the end wall with its flat arch, then a passage and half a pillar', seed=2); p.length = L
    for y in (1, -1):
        with p.at(M(1, y)): half(p, .35, False); passlight(p, .35 + GAP); strip2(p, 0, L, 4); seams(p, (), (3.62,), 0, L)
        with p.at(M(-1, y, L)): half(p)
        s = y; Y = W0*np.sin(np.linspace(0, pi/2, 15)); dome = lambda v: C + sqrt(R*R - v*v)
        for a, b in zip(Y[:-1], Y[1:]): flat(p, 'Paint', [(0, s*a, float(over(a))), (0, s*b, float(over(b))), (0, s*b, dome(b)), (0, s*a, dome(a))], (1, 0, 0), 'e6e7ec')
        Y = np.r_[W0, 2.8, 3.05, float(yv(TRIMZ)), WALLY]; flat(p, 'MarbleGold', [(0, s*W0, .14), (0, s*WALLY, .14), (0, s*WALLY, SPR), (0, s*W0, SPR)], (1, 0, 0), 'f8f1e4'); flat(p, 'Granite', [(-.02, s*W0, -.02), (-.02, s*WALLY, -.02), (-.02, s*WALLY, .14), (-.02, s*W0, .14)], (1, 0, 0), BLACK); flat(p, 'MarbleGold', [(0, s*W0, .14), (0, s*WALLY, .14), (-.02, s*WALLY, .14), (-.02, s*W0, .14)], (0, 0, -1), 'c9c2b6')
        for a, b in zip(Y[:-1], Y[1:]): flat(p, 'Paint', [(0, s*a, SPR), (0, s*b, SPR), (0, s*b, dome(b) if b < 3.3 else SPR + .03), (0, s*a, dome(a) if a < 3.3 else SPR + .03)], (1, 0, 0), 'e6e7ec')
        q = np.linspace(float(ang(TRIMZ, C, R)), pi/2, 15); P0 = hall(np.full(15, .012), q, -.012); P1 = hall(np.full(15, .012), q, .0); p.sheet('Paint', lambda A, B: hall(np.full_like(A, .004), A, B), *np.meshgrid(q, [-.016, 0.]), (1, 0, 0, 0), '55585c')
        with p.at(M(1, y)): p.hits_box((-.3, W0, 0), (0, OUT, 4))
    strip(p, .95, L, 4); lid(p, .95, -1); floor(p, 0, L, 4); p.box('Metal', (-.02, -W0, -.01), (.012, W0, .004), '8f9295', skip='z'); p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); return p


def lid(p, x, s):
    """Closes the end of the strip over the hall."""
    q = sorted((x, x + s*.03)); p.box('Paint', (q[0], -STRIP - .035, HANG - .03), (q[1], STRIP + .035, HANG + .16), 'f2f3f5')


LONG = 1.95


def end_steps():
    L = HALF + 2*GAP + LONG; p = Part('May28End', 'The other end of the rows: half a pillar, the last passage, then plain wall', seed=3); p.length = L
    for y in (1, -1):
        with p.at(M(1, y)): half(p); passlight(p, HALF + GAP); strip2(p, 0, L, 5); seams(p, (2.5, 5.6), (3.62,), 0, L)
        with p.at(M(-1, y, L)): half(p, LONG, False)
    strip(p, 0, L, 6); floor(p, 0, L, 6); p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); return p


def long_hall():
    L = 6.; p = Part('May28Long', 'Six metres of the hall without pillars, only the middle one', seed=4, limit=20000); p.length = L; X = np.linspace(0, L, 5)
    for y in (1, -1):
        with p.at(M(1, y)): stand(p, 0, L); a = np.full(5, float(ang(TRIMZ, C, R))); p.sheet('Paint', hall, np.broadcast_to(X, (15, 5)), rows(a, np.full(5, pi/2), 14), (0, 0, -1, 0), WHITE, lambda A, B: np.stack([A, B*R], 2)); seams(p, (3.,), (3.62,), 0, L); p.hits_box((0, TRIMY, 0), (L, WALLY + .4, 3))
    strip(p, 0, L, 4); floor(p, 0, L, 4, WALLY + .03); p.hits_box((0, -WALLY, -.3), (L, WALLY, 0)); return p


def side_():
    L = 5.7; p = Part('May28Side', 'Platform beyond the rows of pillars, 5.7 m, for y > 0; turn it by 180 degrees for the other side', seed=5, limit=20000); p.length = L; X = np.linspace(0, L, 5)
    stand2(p, 0, L, False); vault2(p, X, np.full(5, float(ang(TRIMZ, C2, R2)))); strip2(p, 0, L, 4); floor(p, 0, L, 4, FLOOR, (1,), False); p.hits_box((0, OUT - .4, 0), (L, OUT, 3)); p.hits_box((0, OUT, -.3), (L, FLOOR, 0)); return p


LOW = 8.7


def low_hall():
    """From the end wall to the escalators; laid turned round, so x runs away from the platform."""
    from escalator import WALL as WE
    L = LOW; D = 1.35; W, S0, UP = 3.35, 2.10, 2.05; p = Part('May28Foot', 'Low hall between the platform and the escalators, 8.7 m: steel lockers in the opening, white ribbed vault, lit panels in the walls', seed=6, limit=20000); p.length = L; Y = W0*np.sin(np.linspace(0, pi/2, 13)); T = np.linspace(0, pi/2, 15)
    for s in (1, -1):
        for a, b in zip(Y[:-1], Y[1:]): m = (a + b)/2; flat(p, 'Paint', [(0, s*a, float(over(a))), (0, s*b, float(over(b))), (D, s*b, float(over(b))), (D, s*a, float(over(a)))], (0, -s*m/6, -1), 'dfe1e5', axes=(0, 1))
        flat(p, 'Metal', [(0, s*W0, .0), (D, s*W0, .0), (D, s*W0, SPR), (0, s*W0, SPR)], (0, -s, 0), 'a5a8ac')
        for i in range(2):          # lockers
            for z0, z1 in ((.12, 1.30), (1.34, 2.50)): q = sorted((s*W0, s*(W0 - .022))); p.box('Metal', (.05 + i*.64, q[0], z0), (.05 + i*.64 + .60, q[1], z1), 'c3c6c9', .006); q = sorted((s*(W0 - .022), s*(W0 - .05))); p.box('Metal', (.05 + i*.64 + .50, q[0], (z0 + z1)/2 - .07), (.05 + i*.64 + .53, q[1], (z0 + z1)/2 + .07), '7f8285')
        el = [(W*cos(t), S0 + UP*sin(t)) for t in T]; ytop = lambda y: S0 + UP*sqrt(max(0, 1 - (y/W)**2)); V = np.unique(np.r_[Y, [e[0] for e in el if e[0] > W0], W])          # the step from the opening to the wider hall
        for a, b in zip(V[:-1], V[1:]): z0, z1 = (float(over(a)), float(over(b))) if b <= W0 + 1e-9 else (-.02, -.02); flat(p, 'Paint', [(D, s*a, z0), (D, s*b, z1), (D, s*b, ytop(b)), (D, s*a, ytop(a))], (1, 0, 0), 'e6e7ec')
        flat(p, 'MarbleGold', [(D, s*W, -.02), (L, s*W, -.02), (L, s*W, S0), (D, s*W, S0)], (0, -s, 0), 'f4efe6'); q = sorted((s*W, s*(W - .02))); p.box('Granite', (D, q[0], -.02), (L, q[1], .14), BLACK, skip='zxX')
        for i in range(4):          # lit panels
            x = D + 1.0 + i*1.75; q = sorted((s*W, s*(W - .05))); p.box('Metal', (x - .24, q[0], .95), (x + .24, q[1], 2.0), 'c3c6c9'); q = sorted((s*(W - .05), s*(W - .058))); p.box('Lamp', (x - .19, q[0], 1.0), (x + .19, q[1], 1.95)); p.light((x, s*(W - .08), 1.48), (.38, .95), 2600, 5200, look=[0., -float(s), 0.])
        p.hits_box((0, s*W0, 0), (D, s*(W0 + .5), 3)); p.hits_box((D, s*W, 0), (L, s*(W + .4), 3)); p.hits_box((D - .3, s*W0, 0), (D, s*W, 3))
    P = lambda x, q, o=0.: np.stack([x, (W - o)*np.cos(q), S0 + (UP - o)*np.sin(q)], -1); q = np.linspace(0, pi, 29); p.sheet('Paint', P, *np.meshgrid([D, L], q), (0, 0, -1, 0), 'e9eaee', lambda A, B: np.stack([A, B*2.8], 2))
    for x in np.linspace(D + .5, L - .2, 6):
        for u, v, o0, o1, n in ((x - .09, x + .09, .07, .07, 0), (x - .09, x - .09, 0, .07, -1), (x + .09, x + .09, 0, .07, 1)): f = (lambda A, B: P(A, B, .07)) if n == 0 else (lambda A, B, x=u: P(np.full_like(A, x), B, A)); p.sheet('Paint', f, *np.meshgrid([u, v] if n == 0 else [0, .07], q), (0, 0, -1, 0) if n == 0 else (n, 0, 0, 0), 'f6f6f8')
    p.box('Paint', (D + .3, -.16, S0 + UP - .13), (L - .3, .16, S0 + UP + .0), 'd5d7da', skip='Z'); p.box('Lamp', (D + .34, -.13, S0 + UP - .142), (L - .34, .13, S0 + UP - .129), skip='Z'); [p.light((D + (i + .5)*(L - D)/3, 0, S0 + UP - .16), (1.9, .24), 6500, 4600) for i in range(3)]
    r = p.r; tone = lambda k: ('Granite', lin(DARK)*r.uniform(.82, 1.12)); looks = {'line': ('Granite', lambda: lin(LINE)*r.uniform(.95, 1.2))}
    for a, b, w in ((0, D, W0), (D, L, W)):
        g = st.grid(a, b, -w, w, .9, .62)
        for y in (-1.28, 1.28, 0.): g = st.stripe(g, (0, y), (1, y), .05, 'line')
        for x in np.arange(.9, L, 1.35): g = st.stripe(g, (x, 0), (x, 1), .05, 'line') if a < x < b else g
        st.lay(p, g, 0., looks, tone)
    p.hits_box((0, -W, -.3), (L, W, 0)); return p


# ---- the steps at the far end, and the way on
RISERS, RISE, TREAD, LAND, END = 10, .15, .32, 1.5, 9.8
WAYX, WAYW, WAYT, WAYL = 7.55, 1.30, 4.05, 13.6          # middle, half width and top of the opening to Cəfər Cabbarlı; where its passage ends


def steps_end():
    p = Part('May28Steps', 'Ten steps up at the end of the hall (x = 0), the landing and its end wall, and on the left the opening with three more steps and the passage towards Cəfər Cabbarlı, which ends open', seed=7); p.length = WAYL; r = p.r; top = (RISERS - 1)*TREAD; y0 = 3.35; za = C + sqrt(R*R - y0*y0); A0 = float(ang(za, C, R)); AM = float(ang(3.65, C, R))
    spring = WAYT - WAYW*.75; hole = lambda x: spring + WAYW*.75*np.sqrt(np.clip(1 - ((np.asarray(x, float) - WAYX)/WAYW)**2, 0, 1)); low = lambda x: 0. if x < top - 1e-6 else LAND
    for s in (1, -1):
        open_ = s > 0; X = np.linspace(0, END, 8) if not open_ else np.r_[np.linspace(0, WAYX - WAYW, 6), WAYX + WAYW, END]
        f = lambda x0, x1, z0, z1, mat='MarbleGold', t='f6f1e8', y=y0: flat(p, mat, [(x0, s*y, z0), (x1, s*y, z0), (x1, s*y, z1), (x0, s*y, z1)], (0, -s, 0), t)
        for a, b in zip(X[:-1], X[1:]):
            if open_ and abs((a + b)/2 - WAYX) < WAYW: continue
            f(a, b, -.02 if a < top else LAND - .02, za)
            for u, v, m, n in ((A0, AM, 'MarbleGold', 3), (AM, pi/2, 'Paint', 7)): p.sheet(m, lambda A, B: hall(A, B)*[1, s, 1], *np.meshgrid([a, b], np.linspace(u, v, n + 1)), (0, 0, -1, 0), 'f6f1e8' if m != 'Paint' else WHITE, lambda A, B: np.stack([A, B*R], 2)/shapes.TILE[m])
        for i in range(RISERS):          # black skirting that climbs with the steps
            a, b = i*TREAD, (i + 1)*TREAD if i < RISERS - 1 else (WAYX - WAYW if open_ else END); q = sorted((s*y0, s*(y0 - .02))); p.box('Granite', (a, q[0], i*RISE), (b, q[1], (i + 1)*RISE + .13), BLACK, skip='zX' + ('Y' if s > 0 else 'y'))
        if open_: q = (y0 - .02, y0); p.box('Granite', (WAYX + WAYW, q[0], LAND - .02), (END, q[1], LAND + .13), BLACK, skip='zXY')
        for (ya, z0), (yb, z1) in zip(STAND[:-1], STAND[1:]):          # the leaning edge of the hall's wall ends here
            if z1 > 2.0: w0, w1 = (y0 if z < za else float(yv(z)) for z in (z0, z1)); flat(p, 'MarbleGold', [(0, s*ya, z0), (0, s*w0, z0), (0, s*w1, z1), (0, s*yb, z1)], (1, 0, 0), 'e9e0d0')
        rail(p, [(.06, s*(y0 - .16), RISE), (.06, s*(y0 - .16), 1.08), (.12, s*(y0 - .16), 1.13), (top, s*(y0 - .16), LAND + 1.0), (top + .45, s*(y0 - .16), LAND + 1.0), (top + .45, s*(y0 - .16), LAND)], posts=[(k*TREAD + .16, s*(y0 - .16), (k + 1)*RISE + .93) for k in (2, 6)], foot=lambda x, y: (int(x/TREAD) + 1)*RISE); p.hits_box((0, s*y0, 0), (WAYX - WAYW, s*(y0 + .4), 4)); p.hits_box((WAYX + WAYW, s*y0, 0), (END, s*(y0 + .4), 4))
        if not open_: p.hits_box((WAYX - WAYW, s*y0, 0), (WAYX + WAYW, s*(y0 + .4), 4))
    st.stairs(p, 0, RISERS, RISE, TREAD, -y0, y0, tint='3f3634')
    for y in (-.09, .09): rail(p, [(.16, y, .15 + .22), (.16, y, .15 + .95), (top - .1, y, LAND + .85), (top - .1, y, LAND + .22), (.16, y, .15 + .22)], posts=())
    for k in (.16, top - .1): p.rod('Metal', [(k, 0, .15 if k < 1 else LAND - .15), (k, 0, (.15 if k < 1 else LAND - .15) + 1.1)], .025, 10, 'c4c7c9')
    p.hits_box((.1, -.12, 0), (top, .12, LAND + .9))
    # above the opening: the vault between its arch and the crown, the barrel through the wall
    n = 12; xs = WAYX - WAYW*np.cos(np.linspace(0, pi, 2*n + 1)); zs = hole(xs); yh = np.where(zs < za, y0, yv(zs)); T = shapes.TILE['MarbleGold']; DEEP = 4.15
    lowa = np.where(zs < za, A0, ang(zs, C, R)); B = rows(np.minimum(lowa, AM), np.full(len(xs), AM), 3); keep = zs < 3.65
    p.sheet('MarbleGold', hall, np.broadcast_to(xs, B.shape), B, (0, 0, -1, 0), 'f6f1e8', lambda A, B: np.stack([A, B*R], 2)/T); B = rows(np.maximum(lowa, AM), np.full(len(xs), pi/2), 7); p.sheet('Paint', hall, np.broadcast_to(xs, B.shape), B, (0, 0, -1, 0), WHITE, lambda A, B: np.stack([A, B*R], 2))
    for i in range(2*n):          # upright wall between the spring of the arch and the foot of the vault
        if min(zs[i], zs[i + 1]) < za - 1e-6: flat(p, 'MarbleGold', [(xs[i], y0, zs[i]), (xs[i + 1], y0, zs[i + 1]), (xs[i + 1], y0, max(za, zs[i + 1])), (xs[i], y0, max(za, zs[i]))], (0, -1, 0), 'f6f1e8')
    k = np.arange(2*n + 1.); g = lambda i, v: np.stack([np.interp(i, k, xs), np.interp(i, k, yh)*(1 - v) + DEEP*v, np.interp(i, k, zs)], -1); p.sheet('Paint', g, *np.meshgrid(k, [0, 1.]), (WAYX, 3.6, 2.6), 'e6e7ec', lambda i, v: np.stack([i*.15, v], 2))
    for s, x in ((1, WAYX - WAYW), (-1, WAYX + WAYW)): flat(p, 'MarbleGold', [(x, y0, LAND - .02), (x, DEEP, LAND - .02), (x, DEEP, spring), (x, y0, spring)], (s, 0, 0), 'efe6d6')
    for s, x in ((1, WAYX - WAYW), (-1, WAYX + WAYW)):          # the vault leans over the jambs
        for z0, z1 in zip(*(lambda q: (q[:-1], q[1:]))(np.linspace(za, spring, 4))): flat(p, 'MarbleGold', [(x, float(yv(z0)), z0), (x, y0, z0), (x, y0, z1), (x, float(yv(z1)), z1)], (s, 0, 0), 'efe6d6')
    # landing, end wall
    tone = lambda q: ('Granite', lin('6a6060')*r.uniform(.85, 1.12)); looks = {'line': ('Granite', lambda: lin(LINE)*r.uniform(.95, 1.2))}; g = st.grid(top, END, -y0, y0, .9, .62)
    for y in (-2.53, -1.28, 0, 1.28, 2.53): g = st.stripe(g, (0, y), (1, y), .05, 'line')
    for x in np.arange(top + .9, END, 1.35): g = st.stripe(g, (x, 0), (x, 1), .05, 'line')
    st.lay(p, g, LAND, looks, tone); p.hits_box((top, -y0, LAND - .3), (END, y0, LAND)); st.lay(p, [(q, 'line', 0) for q, _, _ in st.grid(WAYX - WAYW, WAYX + WAYW, y0, y0 + .2, .9, .3, 0)], LAND, {'line': ('Granite', lin('6a6060'))}, tone)
    Y = np.sin(np.linspace(-1.05, 1.05, 23))*R; Y = np.unique(np.r_[-y0, Y[np.abs(Y) < y0 - .05], y0]); dome = lambda v: C + sqrt(R*R - v*v)
    for a, b in zip(Y[:-1], Y[1:]): flat(p, 'MarbleGold', [(END, a, LAND - .02), (END, b, LAND - .02), (END, b, dome(b)), (END, a, dome(a))], (-1, 0, 0), 'efe6d6')
    p.box('Granite', (END - .02, -y0, LAND - .02), (END, y0, LAND + .13), BLACK, skip='zXyY'); p.hits_box((END, -y0, LAND), (END + .3, y0, 5))
    # strip of light over it
    ribbon(p, lambda x, v, h: (x, v, HANG - h), 0, END - 1.1, 6, STRIP, (-.66, .66), (0, 0, -1)); [p.box('Paint', (0, min(s*STRIP, s*(STRIP + .035)), HANG - .03), (END - 1.1, max(s*STRIP, s*(STRIP + .035)), HANG + .12), 'f2f3f5', skip='xX') for s in (1, -1)]; lid(p, END - 1.1, 1); [p.light((1.45 + i*2.9, 0, HANG - .04), (2.6, 2.2), 19900, 4600) for i in range(3)]
    # three steps to the side and the passage
    with p.at(turn(z=90, at=(WAYX, y0 + .2, 0))): st.stairs(p, 0, 3, RISE, .30, -WAYW, WAYW, LAND, tint='8d857c')
    Z = LAND + 3*RISE; ya, yb = DEEP, 7.15; xa, xb = WAYX - WAYW - .25, WAYL; SP, CR = 4.32, 4.95; mid = (ya + yb)/2; hw = (yb - ya)/2; q = np.linspace(0, pi, 15); XX = np.array([xa, WAYX - WAYW, WAYX + WAYW, (WAYX + WAYW + xb)/2, xb]); P = lambda x, t: np.stack([x, mid + hw*np.cos(t), SP + (CR - SP)*np.sin(t)], -1)
    p.sheet('Paint', P, *np.meshgrid(XX, q), (0, 0, -1, 0), WHITE, lambda A, B: np.stack([A, B*1.6], 2)); [flat(p, 'MarbleGold', [(a, yb, Z - .02), (b, yb, Z - .02), (b, yb, SP), (a, yb, SP)], (0, -1, 0), 'f3ece0') for a, b in zip(XX[:-1], XX[1:])]; [flat(p, 'MarbleGold', [(a, ya, Z - .02), (b, ya, Z - .02), (b, ya, SP), (a, ya, SP)], (0, 1, 0), 'f3ece0') for a, b in ((xa, WAYX - WAYW), (WAYX + WAYW, XX[3]), (XX[3], xb))]
    for i in range(2*n): flat(p, 'MarbleGold', [(xs[i], ya, zs[i]), (xs[i + 1], ya, zs[i + 1]), (xs[i + 1], ya, SP), (xs[i], ya, SP)], (0, 1, 0), 'f3ece0')
    for a, b in zip(q[:-1], q[1:]): u, v = P(np.array(xa), np.array(a)), P(np.array(xa), np.array(b)); flat(p, 'MarbleGold', [u, v, (xa, v[1], Z - .02), (xa, u[1], Z - .02)], (1, 0, 0), 'efe6d6')
    g = st.grid(xa, xb, ya, yb, .9, .62); g = st.stripe(g, (0, mid), (1, mid), .05, 'line'); st.lay(p, g, Z, looks, tone); p.box('Granite', (xa, yb - .02, Z), (xb, yb, Z + .14), BLACK, skip='zxXY'); p.box('Granite', (WAYX + WAYW, ya, Z), (xb, ya + .02, Z + .14), BLACK, skip='zxXy'); p.hits_box((xa, ya, Z - .3), (xb, yb, Z)); p.hits_box((xa, yb, Z), (xb, yb + .3, 5)); p.hits_box((WAYX + WAYW, ya - .3, Z), (xb, ya, 5)); p.hits_box((xa - .3, ya, Z), (xa, yb, 5)); p.hits_box((xa, ya - .3, Z), (WAYX - WAYW, ya, 5))
    for x in (WAYX, WAYX + 2.3, WAYX + 4.6): p.box('Paint', (x - .64, mid - .09, CR - .09), (x + .64, mid + .09, CR + .0), 'd5d7da', skip='Z'); p.box('Lamp', (x - .61, mid - .07, CR - .105), (x + .61, mid + .07, CR - .089), skip='Z'); p.light((x, mid, CR - .12), (1.2, .14), 4200, 4600)
    p.more['way_on'] = [xb, mid, Z]; return p


PIECES = {'May28Bay': bay, 'May28EndEscalators': end_escalators, 'May28End': end_steps, 'May28Long': long_hall, 'May28Side': side_, 'May28Foot': low_hall, 'May28Steps': steps_end}
