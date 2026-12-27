"""Sahil (1967, renewed in the 2010s): the hall between the pillars, the platforms, the wall behind the track and the low hall before the escalators.

x runs along the track, y = 0 is the middle of the hall, z = 0 the floor of the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, asin
from core import Part, lin, turn, shapes
import stations as st, steel
from stations import flat, rail
from sahil_print import uv, use, PLATE, ROW, FOOT, BROWN, AT, N

use()
BAY, HALF, GAP = 6.52, 1.87, 1.39               # length of a bay, half a pillar, half a passage
W, OUT = 3.07, 5.92                             # faces of the pillars: to the hall, to the train
Z0, Z1, LIP = 2.27, 2.57, .21                   # the cornice: lower and upper edge, how far it stands out
C, R = .45, 3.92                                # the hall's vault: height of its middle, radius
AXIS, C2, R2 = 9.16, .68, 3.77                  # the vault over platform and track
FLOOR, EDGE, WALLT = 8.45, 9.05, 12.40          # where the edge pieces begin, the edge, the wall behind the track
RISE = .60                                      # how high the arches of the passages stand over the cornice
TEAL, TEALIN, RIM, GRAN, SAND, LEDGE = '839a9c', '4a5c5a', 'c3cfd0', 'a89884', 'b09a7b', '7e979c'
FALL = 2.15, 2.48                               # lower and upper edge of the cornice behind the track
M = lambda x=1, y=1, dx=0.: np.array([[x, 0, 0, dx], [0, y, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
yv = lambda z: np.sqrt(np.maximum(R*R - (np.asarray(z, float) - C)**2, 0))
ys = lambda z: AXIS - np.sqrt(np.maximum(R2*R2 - (np.asarray(z, float) - C2)**2, 0))
zv = lambda y: C + np.sqrt(np.maximum(R*R - np.asarray(y, float)**2, 0))
zs = lambda y: C2 + np.sqrt(np.maximum(R2*R2 - (np.asarray(y, float) - AXIS)**2, 0))
arch = lambda x: Z1 + RISE*np.sqrt(np.clip(1 - ((HALF + GAP - np.asarray(x, float))/GAP)**2, 0, 1))
hall = lambda x, a, o=0.: np.stack([x, (R + o)*np.cos(a), C + (R + o)*np.sin(a)], -1)
side = lambda x, a, o=0.: np.stack([x, AXIS - (R2 + o)*np.cos(a), C2 + (R2 + o)*np.sin(a)], -1)
ang = lambda z, c, r: np.arcsin(np.clip((np.asarray(z, float) - c)/r, -1, 1))
rows = lambda f, g, n: np.array([f + (g - f)*k/n for k in range(n + 1)])


# ---- walls
def stone(p, a, b, z0, z1, look, wide=1, n=None, tint='f2e0c2'):
    """Upright wall of cream plates over the line a -> b; the plates begin at b. look: a direction. n: number of plates; wide: how many of the picture's plates make one."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); n = n or max(1, round(L/PLATE/wide)); k = n/4; o = p.r.integers(4)/4; v = lambda h: (h - FOOT)/ROW/4
    p.oriented('Stone', [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(*look, 0)]*4, [(o + k, v(z0)), (o, v(z0)), (o, v(z1)), (o + k, v(z1))], [(0, 1, 2), (0, 2, 3)], tint)


def foot(p, a, b, look, z0=0., z1=FOOT, tint=GRAN, d=.012):
    """The foot of dark speckled granite in front of a wall, plates of about 60 cm."""
    a, b = np.asarray(a, float), np.asarray(b, float); u = np.asarray(look, float)*d; L = float(np.linalg.norm(b - a)); n = max(1, round(L/.62)); q = [a + (b - a)*i/n for i in range(n + 1)]
    for i in range(n): o = p.r.random(2); c, e = q[i] + u, q[i + 1] + u; w = L/n; p.oriented('Granite', [(*c, z0 - .01), (*e, z0 - .01), (*e, z1), (*c, z1)], [(*look, 0)]*4, [(o[0], o[1]), (o[0] + w/1.2, o[1]), (o[0] + w/1.2, o[1] + (z1 - z0)/1.2), (o[0], o[1] + (z1 - z0)/1.2)], [(0, 1, 2), (0, 2, 3)], lin(tint)*p.r.uniform(.84, 1.12))
    flat(p, 'Granite', [(*(a + u), z1), (*(b + u), z1), (*b, z1), (*a, z1)], (0, 0, 1), tint)


def knots(p, a, b, z0, z1, look, kind, n=None, tint='ffffff', module=1.04, back=None):
    """The band of knots over the line a -> b (left to right when one looks at it), three knots to a module, a fine joint between the modules."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); u = uv(kind); n = L/module if n is None else n; e = (b - a)/L; i = 0.; w = L/n
    while i < n - 1e-6:
        f = min(1., n - i); c, d = a + e*w*i, a + e*w*(i + f); p.oriented('Print', [(*c, z0), (*d, z0), (*d, z1), (*c, z1)], [(*look, 0)]*4, [(u[0], u[1]), (u[0] + (u[2] - u[0])*f, u[1]), (u[0] + (u[2] - u[0])*f, u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], tint)
        if i > 1e-6: g = np.asarray(look, float)*.0008; flat(p, 'Paint', [(*(c - e*.0025 + g), z0), (*(c + e*.0025 + g), z0), (*(c + e*.0025 + g), z1), (*(c - e*.0025 + g), z1)], (*look, 0), '4d5e62')
        i += 1.


def cornice(p, hp):
    """Round half a pillar for y > 0, from its middle (or its cut at x = HALF - hp) to the passage."""
    x0, x1 = HALF - hp, HALF + LIP; a, b = W - LIP, OUT + LIP; hu, su = float(yv(Z1)), float(ys(Z1))
    knots(p, (x1, a), (x0, a), Z0, Z1, (0, -1), 'knotsoft'); knots(p, (x0, b), (x1, b), Z0, Z1, (0, 1), 'knot'); knots(p, (x1, b), (x1, a), Z0, Z1, (1, 0), 'knot', 3)
    for z, s, q in ((Z1, 1, ((x0, HALF, a, hu), (HALF, x1, a, b), (x0, HALF, su, b))), (Z0, -1, ((x0, HALF, a, W), (HALF, x1, a, b), (x0, HALF, OUT, b)))):
        for u, v, c, d in q: flat(p, 'Paint', [(u, c, z), (v, c, z), (v, d, z), (u, d, z)], (0, 0, s), LEDGE)


def pillar(p, hp=HALF):
    x0 = HALF - hp; n = 7*hp/HALF/2
    stone(p, (x0, W), (HALF, W), FOOT, Z0, (0, -1), n=n); foot(p, (x0, W), (HALF + .012, W), (0, -1)); stone(p, (x0, OUT), (HALF, OUT), FOOT, Z0, (0, 1), wide=2, n=n/2); foot(p, (x0, OUT), (HALF + .012, OUT), (0, 1))
    stone(p, (HALF, OUT), (HALF, W), FOOT, Z0, (1, 0), n=5); foot(p, (HALF, W - .012), (HALF, OUT + .012), (1, 0)); cornice(p, hp); p.hits_box((x0, W - .02, 0), (HALF, OUT + .02, 3.))


# ---- vaults
def lines_on(p, f, xs, lo, hi, tint='6f8b8e', w=.004, o=-.004):
    """Hair joints across a vault at xs, from the angle lo to hi."""
    for x in xs: q = np.linspace(lo, hi, 9); p.sheet('Paint', lambda A, B: f(A, B, o), *np.meshgrid([x - w, x + w], q), (0, 0, -1, 0), tint)


def light_band(p, f, x0, x1, a0, a1, cell, lumen, look, half_w, warm=4300, every=2):
    """A strip of lit panels that lies on a vault between two angles, in a slim dark frame. lumen: for each metre."""
    n = max(1, round((x1 - x0)/cell)); X = np.linspace(x0, x1, n + 1); k = 3; q = np.linspace(a0, a1, k + 1); d = abs(a1 - a0)*half_w[2]
    for a, b in zip(X[:-1], X[1:]): p.sheet('Lamp', lambda A, B: f(A, B, -.012), *np.meshgrid([a + .003, b - .003], q), (*look, 0))
    for x in X[1:-1]: p.sheet('Paint', lambda A, B: f(A, B, -.0085), *np.meshgrid([x - .0045, x + .0045], q), (*look, 0), '8b9496')
    for a, s in ((a0, -1), (a1, 1)): e = s*.022/half_w[2]; p.sheet('Paint', lambda A, B: f(A, B, -.022), *np.meshgrid([x0, x1], sorted((a, a + e))), (*look, 0), '57696c'); p.sheet('Paint', lambda A, B, a=a: f(A, 0*A + a, -B), *np.meshgrid([x0, x1], [.0, .022]), tuple(f(np.array(0.), np.array((a0 + a1)/2)) - f(np.array(0.), np.array(a))) + (0,), '57696c'); p.sheet('Paint', lambda A, B, a=a + e: f(A, 0*A + a, -B), *np.meshgrid([x0, x1], [.0, .022]), tuple(f(np.array(0.), np.array(a)) - f(np.array(0.), np.array((a0 + a1)/2))) + (0,), '57696c')
    m = max(1, round((x1 - x0)/2.17)); g = (x1 - x0)/m; mid = f(np.array(0.), np.array((a0 + a1)/2), -.05)
    for i in range(m): p.light((x0 + (i + .5)*g, float(mid[1]), float(mid[2])), (g*.92, d*.9), round(lumen*g), warm, look=[round(float(v), 3) for v in look])


BANDS = ((0., .57), (1.30, .20))          # middle and half width of the strips over the hall: one at the crown, one on each side
SIDEBAND = (8.42, .55)


def hall_lights(p, x0, x1, cell=1.087):
    """The strips of the hall for y > 0: half of the middle one is made on each side."""
    f = lambda x, a, o=0.: hall(x, a, o); w = BANDS[0][1]; n = max(1, round((x1 - x0)/cell)); X = np.linspace(x0, x1, n + 1); a0 = float(np.arccos(w/R)); q = np.linspace(a0, pi/2, 4); e = .022/R
    for a, b in zip(X[:-1], X[1:]): p.sheet('Lamp', lambda A, B: f(A, B, -.012), *np.meshgrid([a + .003, b - .003], q), (0, 0, -1, 0))
    for x in X[1:-1]: p.sheet('Paint', lambda A, B: f(A, B, -.0085), *np.meshgrid([x - .0045, x + .0045], q), (0, 0, -1, 0), '8b9496')
    p.sheet('Paint', lambda A, B: f(A, B, -.022), *np.meshgrid([x0, x1], [a0 - e, a0]), (0, 0, -1, 0), '57696c'); p.sheet('Paint', lambda A, B: f(A, 0*A + a0, -B), *np.meshgrid([x0, x1], [0, .022]), (0, -1, 0, 0), '57696c'); p.sheet('Paint', lambda A, B: f(A, 0*A + a0 - e, -B), *np.meshgrid([x0, x1], [0, .022]), (0, 1, 0, 0), '57696c')
    m, h = BANDS[1]; a, b = float(np.arccos((m + h)/R)), float(np.arccos((m - h)/R)); mid = (a + b)/2; light_band(p, f, x0, x1, a, b, cell, 1500, (0, -cos(mid), -sin(mid)), (0, 0, R))


def crown_lamps(p, x0, x1, lumen=5200):
    m = max(1, round((x1 - x0)/2.17)); g = (x1 - x0)/m; [p.light((x0 + (i + .5)*g, 0, C + R - .06), (g*.92, 1.05), round(lumen*g), 4300) for i in range(m)]


def vaults(p, X, z, seams=()):
    """Hall and platform over the columns X, from the heights z up; y > 0."""
    n = 14; a, b = ang(z, C, R), ang(z, C2, R2); m = lambda r: (lambda A, B: np.stack([A, B*r], 2)); B = rows(a, np.full(len(X), pi/2), n); p.sheet('Paint', hall, np.broadcast_to(X, B.shape), B, (0, 0, -1, 0), TEAL, m(R)); B = rows(b, np.full(len(X), pi/2), n); p.sheet('Paint', side, np.broadcast_to(X, B.shape), B, (0, 0, -1, 0), TEAL, m(R2)); far(p, X[[0, len(X)//2, -1]])
    for x in seams:
        lo = float(np.interp(x, X, z)); lines_on(p, hall, (x,), float(ang(lo, C, R)) + .02, pi/2 - .15); lines_on(p, side, (x,), float(ang(lo, C2, R2)) + .02, pi/2 + .1)


def far(p, X): p.sheet('Paint', side, *np.meshgrid(X, np.linspace(pi/2, pi - float(ang(FALL[1], C2, R2)), 11)), (0, -.3, -1, 0), TEAL, lambda A, B: np.stack([A, B*R2], 2))


def side_lights(p, x0, x1, cell=1.087):
    m, h = SIDEBAND; a, b = float(np.arccos((AXIS - m + h)/R2)), float(np.arccos((AXIS - m - h)/R2)); mid = (a + b)/2; light_band(p, side, x0, x1, a, b, cell, 6200, (0, cos(mid), -sin(mid)), (0, 0, R2))


def along(p, x0, x1, hall_=True):
    """Hair joints that run with the station."""
    for z in (3.35,):
        for f, c, r, on in ((hall, C, R, hall_), (side, C2, R2, True)):
            if on: a = float(ang(z, c, r)); p.sheet('Paint', lambda A, B: f(A, B, -.0045), *np.meshgrid([x0, x1], [a, a + .0018]), (0, 0, -1, 0), '6f8b8e')


def passage(p):
    """Half a way through the row of pillars: the dark barrel over it and the pale rim of its arches."""
    t = np.linspace(0, pi/2, 13); at = lambda q, v, o=0.: np.stack([HALF + GAP - (GAP + o)*np.cos(q), yv(Z1 + (RISE + o)*np.sin(q))*(1 - v) + ys(Z1 + (RISE + o)*np.sin(q))*v, Z1 + (RISE + o)*np.sin(q)], -1)
    p.sheet('Paint', at, *np.meshgrid(t, [0, .33, .67, 1.]), (HALF + GAP, 4.6, 1.5), TEALIN, lambda q, v: np.stack([q*1.2, v*2.6], 2))
    for v, s in ((0., -1), (1., 1)):
        f = lambda q, o, d=.02: at(q, np.full_like(q, v), o) + np.array([0, s*d, 0]); p.sheet('Paint', f, *np.meshgrid(t, [0, .055]), (0, s, -.4, 0), RIM)
        p.sheet('Paint', lambda q, k: at(q, np.full_like(q, v)) + np.stack([0*k, s*.02*k, 0*k], -1), *np.meshgrid(t, [0, 1.]), (HALF + GAP, 4.6, 1.5), RIM); p.sheet('Paint', lambda q, k: at(q, np.full_like(q, v), .055) + np.stack([0*k, s*.02*k, 0*k], -1), *np.meshgrid(t, [0, 1.]), (HALF + GAP - 9, v*9 + 0, 12.), RIM)


def half(p, hp=HALF, lit=True):
    """From the middle of a pillar (or its cut) to the middle of a passage, y > 0."""
    with p.at(M(1, 1, hp - HALF)):
        x0 = HALF - hp; X = np.r_[np.linspace(x0, HALF, max(2, round(hp/.65) + 1)), (HALF + GAP - GAP*np.cos(np.linspace(0, pi/2, 13)))[1:]]; z = np.where(X <= HALF + 1e-9, Z1, arch(X)); vaults(p, X, z, [x for x in (.56, 1.65) if x > x0 + .1] + [2.74]); passage(p); pillar(p, hp)


# ---- floor
def floor(p, x0, x1, y0, y1, w=1.087, h=.60, dark=.10):
    """Sand-coloured speckled granite, now and then a browner plate."""
    r = p.r; tone = lambda s: ('Granite', lin(('cdb995', 'c4ae88', 'cfbd9c', 'bda681')[int(r.integers(4))])*r.uniform(.88, 1.08)*(np.array([.60, .55, .50]) if r.random() < dark else 1.)); st.lay(p, st.grid(x0, x1, y0, y1, w, h, .5), 0., {}, tone)


def tactile(p, a, b, w=.30, z=.0035, kind='line'):
    """Yellow ribbed plates for the blind on the floor from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); e = (b - a)/L; m = np.array([-e[1], e[0]]); q = lambda s, t, h=z: (*(a + e*s + m*t), h); n = max(1, round(L/.30)); d = L/n
    for i in range(n): flat(p, 'Paint', [q(i*d + .002, -w/2), q((i + 1)*d - .002, -w/2), q((i + 1)*d - .002, w/2), q(i*d + .002, w/2)], (0, 0, 1), lin('d9a53c')*p.r.uniform(.86, 1.06)); [flat(p, 'Paint', [q(i*d + .02, t - .009, z + .003), q((i + 1)*d - .02, t - .009, z + .003), q((i + 1)*d - .02, t + .009, z + .003), q(i*d + .02, t + .009, z + .003)], (0, 0, 1), 'e6b54c') for t in np.linspace(-w/2 + .035, w/2 - .035, 6)]


# ---- pieces
def bay():
    p = Part('SahilBay', 'One bay of the hall, 6.52 m: half a pillar, a passage, half a pillar on both sides, with platforms and strips of light', seed=1); p.length = BAY
    for x in (1, -1):
        for y in (1, -1):
            with p.at(M(x, y, 0 if x > 0 else BAY)): half(p)
    for y in (1, -1):
        with p.at(M(1, y)): hall_lights(p, 0, BAY); side_lights(p, 0, BAY); along(p, 0, BAY)
    crown_lamps(p, 0, BAY); floor(p, 0, BAY, -FLOOR, FLOOR); p.hits_box((0, -FLOOR, -.3), (BAY, FLOOR, 0)); return p


W0, SPR, TOPO, STUB = 2.50, 2.20, 2.92, .32          # opening to the escalators: half width, where its flat arch begins, its top; piece of wall beside it


def over(y): return SPR + (TOPO - SPR)*np.sqrt(np.clip(1 - (np.asarray(y, float)/W0)**2, 0, 1))


def end_escalators():
    L = STUB + 2*GAP + HALF; p = Part('SahilEndEscalators', 'End of the hall towards the escalators: x = 0 is the end wall with its flat arch, then a passage and half a pillar', seed=2); p.length = L
    for y in (1, -1):
        with p.at(M(1, y)): half(p, STUB); hall_lights(p, .03, L); side_lights(p, 0, L); along(p, 0, L)
        with p.at(M(-1, y, L)): half(p)
        s = y; stone(p, (0, s*W0), (0, s*W), FOOT, SPR, (1, 0), n=1); foot(p, (0, s*W0), (0, s*W), (1, 0)); Y = np.unique(np.r_[W0*np.sin(np.linspace(0, pi/2, 13)), W - LIP, float(yv(Z1)), W0, 3.0]); low = lambda v: float(over(v)) if v < W0 - 1e-9 else SPR
        for a, b in zip(Y[:-1], Y[1:]): flat(p, 'Paint', [(0, s*a, low(a)), (0, s*b, low(b) if b < W0 - 1e-9 or b > W0 + 1e-9 else SPR), (0, s*b, float(zv(b))), (0, s*a, float(zv(a)))], (1, 0, 0), 'a9bcbe')
        with p.at(M(1, y)): p.hits_box((-.3, W0, 0), (0, OUT, 3.2)); tactile(p, (.02, .55), (STUB + GAP, .55)) if y < 0 else None; tactile(p, (STUB + GAP, .70), (STUB + GAP, FLOOR - .02))
    tactile(p, (STUB + GAP, -.70), (STUB + GAP, .70)); crown_lamps(p, .03, L); floor(p, 0, L, -FLOOR, FLOOR); p.box('Metal', (-.02, -W0, -.01), (.012, W0, .004), '8f9295', skip='z'); p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); return p


REST = 1.65          # from the middle of the last pillar to the end wall


def end_wall():
    """The far end: cream wall on which the three strips of light run down to a low arch of granite, two doors."""
    L = REST; p = Part('SahilEnd', 'The far end of the hall: the last piece of the last pillar and the end wall with its strips of light and two doors', seed=3); p.length = L; X = np.linspace(0, L, 3)
    for y in (1, -1):
        with p.at(M(1, y)):
            vaults(p, X, np.full(3, Z1), (.56,)); hall_lights(p, 0, L - .03); side_lights(p, 0, L); along(p, 0, L); a, b = W - LIP, OUT + LIP; hu, su = float(yv(Z1)), float(ys(Z1))
            stone(p, (L, W), (0, W), FOOT, Z0, (0, -1), n=3); foot(p, (0, W), (L, W), (0, -1)); stone(p, (L, OUT), (0, OUT), FOOT, Z0, (0, 1), wide=2, n=1.5); foot(p, (0, OUT), (L, OUT), (0, 1)); knots(p, (L, a), (0, a), Z0, Z1, (0, -1), 'knotsoft'); knots(p, (0, b), (L, b), Z0, Z1, (0, 1), 'knot'); p.hits_box((0, W - .02, 0), (L, OUT + .02, 3.))
            for z, s, q in ((Z1, 1, ((a, hu), (su, b))), (Z0, -1, ((a, W), (OUT, b)))): [flat(p, 'Paint', [(0, c, z), (L, c, z), (L, d, z), (0, d, z)], (0, 0, s), LEDGE) for c, d in q]
        s = y; Y = np.unique(np.r_[np.linspace(0, W, 9), 1.99, 2.89, float(yv(Z1))]); v = lambda z: (z - FOOT)/ROW/4; k = 1/PLATE/4
        for c, d in zip(Y[:-1], Y[1:]): q = [(L, s*c, -.01 if d <= W + 1e-6 else Z0), (L, s*d, -.01 if d <= W + 1e-6 else Z0), (L, s*d, float(zv(d))), (L, s*c, float(zv(c)))]; p.oriented('Stone', q, [(-1, 0, 0)]*4, [(e[1]*k + .125, v(e[2])) for e in q], [(0, 1, 2), (0, 2, 3)], 'f2e0c2')
        # strips of light on the wall, the outer ones for this side
        for (y0, y1), (u0, u1), low, high in (((0., .38), (0., .57), .84, None), ((.885, .965), (1.10, 1.50), .72, None)):
            t0, t1 = float(zv(u0)) - .03, float(zv(u1)) - .03; n = 5; e = L - .014
            for i in range(n):
                f, g = i/n, (i + 1)/n; a = lambda q, h: (e, s*(y0 + (u0 - y0)*q), low + (t0 - low)*q + h); b = lambda q, h: (e, s*(y1 + (u1 - y1)*q), low + (t1 - low)*q + h); flat(p, 'Lamp', [a(f, .003), b(f, .003), b(g, -.003), a(g, -.003)], (-1, 0, 0))
            for (h0, z0), (h1, z1) in ((((y1, low), (u1, t1)),) + ((((y0, low), (u0, t0)),) if y0 else ())): p.bar('Paint', (L - .02, s*h0, z0), (L - .02, s*h1, z1), .022, .02, (-1, 0, 0), '57696c')
            p.light((L - .06, s*(y0 + y1 + u0 + u1)/4, (low + t0)/2), (abs(u1 + y1 - u0 - y0)/2, 3.1), 3300 if not y0 else 1700, 4300, look=[-1., 0., 0.], along=[0., 1., 0.])
        c = s*2.44; dw = .45; p.box('Paint', (L - .035, c - dw, 0), (L, c + dw, 2.06), '5c4b48', skip='zX'); p.box('Paint', (L - .055, c - dw + .045, .012), (L - .035, c + dw - .045, 2.015), '6f5d59', skip='zX'); p.rod('Metal', [(L - .055, c - s*.30, 1.0), (L - .10, c - s*.30, 1.0), (L - .10, c - s*.18, 1.0)], .009, 6, 'd5d6d8'); u = uv('door'); p.oriented('Print', [(L - .057, c + .16, 1.44), (L - .057, c - .16, 1.44), (L - .057, c - .16, 1.66), (L - .057, c + .16, 1.66)], [(-1, 0, 0)]*4, [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff')
        for h, z, w_ in ((2.3, 2.63, .10), (2.3, 2.90, .07)) if s > 0 else ((2.45, 2.72, .06),): p.box('Paint', (L - .05, s*h - w_, z - w_), (L, s*h + w_, z + w_), 'e8e6e0', skip='X')
    R3 = (1.888**2 + .875**2)/(2*.875); q = np.linspace(-asin(1.888/R3), asin(1.888/R3), 21); P = [(R3*sin(t), .875 - R3 + R3*cos(t)) for t in q]; e = L - .07
    for (a, za), (b, zb) in zip(P[:-1], P[1:]): flat(p, 'Granite', [(e, a, -.01), (e, b, -.01), (e, b, max(zb, 0)), (e, a, max(za, 0))], (-1, 0, 0), GRAN); flat(p, 'Granite', [(e, a, max(za, 0)), (e, b, max(zb, 0)), (L, b, max(zb, 0)), (L, a, max(za, 0))], (0, a + b, 2*R3), GRAN)
    crown_lamps(p, 0, L - .03); floor(p, 0, L, -FLOOR, FLOOR); p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); p.hits_box((L, -OUT, 0), (L + .3, OUT, 5)); return p


SIDE = 5.4171


def side_():
    L = SIDE; p = Part('SahilSide', f'Platform beyond the pillars, {L} m, for y > 0; turn it by 180 degrees for the other side', seed=5, limit=20000); p.length = L; X = np.linspace(0, L, 5); a = float(ang(Z1, C2, R2)); B = rows(np.full(5, a), np.full(5, pi/2), 14); p.sheet('Paint', side, np.broadcast_to(X, B.shape), B, (0, 0, -1, 0), TEAL, lambda A, B: np.stack([A, B*R2], 2)); far(p, X)
    for x in np.arange(.9, L, 1.8057): lines_on(p, side, (x,), a + .02, pi - .75)
    side_lights(p, 0, L); along(p, 0, L, False); stone(p, (0, OUT), (L, OUT), FOOT, Z0, (0, 1), wide=2, n=5); foot(p, (0, OUT), (L, OUT), (0, 1)); b = OUT + LIP; knots(p, (0, b), (L, b), Z0, Z1, (0, 1), 'knot', 5); [flat(p, 'Paint', [(0, c, z), (L, c, z), (L, b, z), (0, b, z)], (0, 0, s), LEDGE) for z, c, s in ((Z1, float(ys(Z1)), 1), (Z0, OUT, -1))]
    floor(p, 0, L, OUT, FLOOR); p.hits_box((0, OUT - .4, 0), (L, OUT, 3)); p.hits_box((0, OUT, -.3), (L, FLOOR, 0)); return p


def edge():
    p = Part('SahilEdge', 'Six metres of platform edge: yellow plates with knobs for the blind, pale edge stones, the concrete under it. y = 0 is the edge', seed=15, limit=6000); L = p.length = 6.; r = p.r; LOW = -1.95; X = np.linspace(0, L, 11)
    p.tiles('Granite', X, np.array([-.60, -.56]), 0., lambda i, j: lin('b19a7b')*r.uniform(.88, 1.06)); p.tiles('Granite', X, np.array([-.26, 0.]), 0., lambda i, j: lin('c3ab8c')*r.uniform(.92, 1.06)); p.tiles('Paint', np.linspace(0, L, 21), np.array([-.56, -.26]), 0., lambda i, j: lin('dcab3e')*r.uniform(.86, 1.06))
    for x in np.arange(.03, L, .06):
        for y in np.arange(-.53, -.27, .06): h = .012; p.poly('Paint', [(x - h, y - h, .004), (x + h, y - h, .004), (x + h, y + h, .004), (x - h, y + h, .004)], None, 'eabb50'); [p.poly('Paint', [(x + a*1.5*h, y + b*1.5*h, 0), (x + c*1.5*h, y + d*1.5*h, 0), (x + c*h, y + d*h, .004), (x + a*h, y + b*h, .004)], None, 'd29f35') for a, b, c, d in ((-1, -1, 1, -1), (1, 1, -1, 1))]
    line = [(0, 0), (0, -.16), (-.32, -.22), (-.32, LOW)]
    for (a, b), t in zip(zip(line[:-1], line[1:]), ('a08a6c', '3b3733', '35312d')): p.sheet('Granite' if a[0] == b[0] == 0 else 'Concrete', lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid(X, [0, 1.]), (0, 1, -.4, 0), t, lambda A, B: np.stack([A/2, (a[1] + (b[1] - a[1])*B)/2], 2))
    p.hits_box((0, -.6, LOW), (L, 0, 0)); return p


def track_wall(name, what, kind):
    import track
    p = Part(name, what, seed=16 + (kind == 'brown'), limit=9000); L = p.length = 6.; low, lo, hi = -.92, *FALL; track.wall_(p, L, 'foot')
    if kind == 'cream': stone(p, (0, 0), (L, 0), .0, lo, (0, -1), wide=2, n=6); foot(p, (0, 0), (L, 0), (0, -1), low, 0.); u = -.012
    else: u = -.02; q = [(0, u, low), (L, u, low), (L, u, lo), (0, u, lo)]; p.oriented('MarbleBrown', q, [(0, -1, 0)]*4, [(a/BROWN[0]*(6.3/6.), (c - low)/BROWN[1]) for a, _, c in q], [(0, 1, 2), (0, 2, 3)], 'ffffff')
    flat(p, 'Granite', [(0, u, low), (L, u, low), (L, .10, low), (0, .10, low)], (0, 0, -1), '3b3530'); d = .20; knots(p, (0, -d), (L, -d), lo, hi, (0, -1), 'knot', 6); flat(p, 'Paint', [(0, -d, hi), (L, -d, hi), (L, .25, hi), (0, .25, hi)], (0, 0, 1), LEDGE); flat(p, 'Paint', [(0, -d, lo), (L, -d, lo), (L, 0, lo), (0, 0, lo)], (0, 0, -1), LEDGE); p.hits_box((0, u, low), (L, .4, hi)); return p


LOW = 8.0


def low_hall():
    """From the end wall to the escalators; laid turned round, so x runs away from the platform."""
    L = LOW; D = .95; WL, S0, UP = 3.35, 2.15, 1.95; p = Part('SahilFoot', 'Low hall between the platform and the escalators, 8 m: arch and vault of polished steel with golden seams, lines of light where the vault begins', seed=6, limit=20000); p.length = L; Y = W0*np.sin(np.linspace(0, pi/2, 13)); steel_, gold = 'cdb48c', 'd8ba80'
    for s in (1, -1):
        for a, b in zip(Y[:-1], Y[1:]): m = (a + b)/2; flat(p, 'Metal', [(0, s*a, float(over(a))), (0, s*b, float(over(b))), (D, s*b, float(over(b))), (D, s*a, float(over(a)))], (0, -s*m/6, -1), steel_, axes=(0, 1))
        stone(p, (.45, s*W0), (0, s*W0), FOOT, SPR, (0, -s), n=1); foot(p, (0, s*W0), (.45, s*W0), (0, -s)); flat(p, 'Metal', [(.45, s*W0, -.01), (D, s*W0, -.01), (D, s*W0, SPR), (.45, s*W0, SPR)], (0, -s, 0), '7e7d80'); q = sorted((s*W0, s*(W0 - .02))); p.box('Metal', (.47, q[0], .06), (D - .02, q[1], 2.12), '8b8a8e', skip='Y' if s > 0 else 'y')
        ytop = lambda v: S0 + UP*sqrt(max(0, 1 - (v/WL)**2)); V = np.unique(np.r_[Y, np.linspace(W0, WL, 5), WL*np.cos(np.linspace(0, pi/2, 9))])
        for a, b in zip(V[:-1], V[1:]):
            z0, z1 = (float(over(a)), float(over(b))) if b <= W0 + 1e-9 else (S0, S0)
            flat(p, 'Metal', [(D, s*a, z0), (D, s*b, z1), (D, s*b, ytop(b)), (D, s*a, ytop(a))], (1, 0, 0), steel_)
        stone(p, (D, s*W0), (D, s*WL), FOOT, S0, (1, 0), n=2); foot(p, (D, s*W0), (D, s*WL), (1, 0)); stone(p, (D, s*WL), (L, s*WL), FOOT, S0, (0, -s), wide=2, n=6); foot(p, (D, s*WL), (L, s*WL), (0, -s))
        q = sorted((s*(WL - .008), s*(WL - .055))); p.box('Metal', (D, q[0], S0 - .05), (L, q[1], S0 - .012), gold, skip='xX'); q = sorted((s*(WL - .012), s*(WL - .050))); p.box('Lamp', (D + .02, q[0], S0 - .012), (L - .02, q[1], S0 + .012), skip='zxX'); [p.light((D + (i + .5)*(L - D)/3, s*(WL - .09), S0 + .06), (2.2, .05), 9500, 3900, look=[0., -s*.75, .65]) for i in range(3)]
        for x in (3.2, 5.4) if s > 0 else (4.4,): q = sorted((s*WL, s*(WL - .09))); p.box('Metal', (x - .28, q[0], 1.02), (x + .28, q[1], 1.78), 'b9bbbe', .008, skip='Y' if s > 0 else 'y')
        p.hits_box((0, s*W0, 0), (D, s*(W0 + .5), 3)); p.hits_box((D, s*WL, 0), (L, s*(WL + .4), 3)); p.hits_box((D - .3, s*W0, 0), (D, s*WL, 3))
        for a, b in zip(Y[:-1], Y[1:]): u = lambda v: (s*v*(1 - .05/W0), float(over(v)) - .05); flat(p, 'Metal', [(-.03, s*a, float(over(a))), (-.03, s*b, float(over(b))), (-.03, *u(b)), (-.03, *u(a))], (-1, 0, 0), '9d8763'); flat(p, 'Metal', [(-.03, *u(a)), (-.03, *u(b)), (.03, *u(b)), (.03, *u(a))], (0, -s*(a + b)/12, -1), '9d8763', axes=(0, 1)); flat(p, 'Metal', [(.03, s*a, float(over(a))), (.03, s*b, float(over(b))), (.03, *u(b)), (.03, *u(a))], (1, 0, 0), '9d8763')
    P = lambda x, q, o=0.: np.stack([x, (WL - o)*np.cos(q), S0 + (UP - o)*np.sin(q)], -1); q = np.linspace(0, pi, 33); X = np.linspace(D, L, 5); p.sheet('Metal', P, *np.meshgrid(X, q), (L/2, 0, 1.6), steel.LOOK['steel'], lambda A, B: np.stack([A, B*2.8], 2))
    for x in np.arange(D + .55, L - .1, 1.12):
        for (a, b), (c, d), k in (((x - .016, x + .016), (.012, .012), 0), ((x - .016, x - .016), (0, .012), -3), ((x + .016, x + .016), (0, .012), 3)): p.sheet('Metal', lambda A, B, a=a, b=b, c=c, d=d: P(a + (b - a)*A, B, c + (d - c)*A), *np.meshgrid([0, 1.], q), (x + k, 0, 1.6), gold)
    for x in (D + 1.6, D + 4.0, L - 1.0): p.box('Paint', (x - .62, -.10, S0 + UP - .10), (x + .62, .10, S0 + UP - .02), 'c9cacc'); p.box('Lamp', (x - .58, -.075, S0 + UP - .112), (x + .58, .075, S0 + UP - .1), skip='Z'); p.light((x, 0, S0 + UP - .13), (1.1, .14), 9000, 4300)
    for a, b, w in ((0, D, W0), (D, L, WL)): floor(p, a, b, -w, w, .95, .6)
    tactile(p, (0, .55), (L - .1, .55)); p.hits_box((0, -WL, -.3), (L, WL, 0)); return p


PIECES = {'SahilBay': bay, 'SahilEndEscalators': end_escalators, 'SahilEnd': end_wall, 'SahilSide': side_, 'SahilEdge': edge, 'SahilWall': lambda: track_wall('SahilWall', 'Six metres of the wall behind the track: cream plates over dark granite, the band of knots above', 'cream'), 'SahilWallBrown': lambda: track_wall('SahilWallBrown', 'The same in dark brown marble, where the name stands', 'brown'), 'SahilFoot': low_hall}
