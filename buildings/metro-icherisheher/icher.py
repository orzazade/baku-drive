"""İçərişəhər (1967 as Bakı Soveti, rebuilt and named anew by 2008): the hall between the pillars, the platforms, the wall behind the track, the piece of fortress at the end and the low hall before the escalators.

x runs along the track, y = 0 is the middle of the hall, z = 0 the floor of the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, asin, acos
from core import Part, lin, turn, shapes
import stations as st, steel
from stations import flat, rail
from icher_print import uv, use

use()
BAY, HALF, GAP = 5.91, 1.70, 1.255              # length of a bay, half a pillar, half a passage
W, OUT, TOP = 3.17, 5.92, 2.535                 # faces of the pillars: to the hall, to the train; their top
C, R, ZB = 1.287, 3.402, 3.146                  # the hall's vault: height of its middle, radius; where it begins over the leaning band
AXIS, C2, R2, ZS = 9.16, .68, 3.77, 3.05        # the vault over platform and track
FLOOR, EDGE, WALLT = 8.45, 9.05, 12.40
LEDGE = .74, .765                               # foot of split stone, with a pale lath on it
BLACK, GREY, PALE, CREAM = '2c2e2f', '9a9d9c', 'e0d2b2', 'fbecd0'
SAND = ('e2c79c', 'd6b586', 'eed8b4', 'cbab7c', 'dcc096', 'e8cfa6', 'c0a582', 'd8bd97')
SLATE = ('e3e8dc', 'd2d9d0', 'eef0e6', 'c7cfca', 'efeedd', 'dbdfd4', 'e6eae0')
BAND, ALU, RIB = 'a9abae', 'c2c4c7', 'd6cdbb'
M = lambda x=1, y=1, dx=0.: np.array([[x, 0, 0, dx], [0, y, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
ys = lambda z: AXIS - np.sqrt(np.maximum(R2*R2 - (np.asarray(z, float) - C2)**2, 0))
ang = lambda z, c, r: float(np.arcsin(np.clip((z - c)/r, -1, 1)))
hall = lambda x, a, o=0.: np.stack([x, (R + o)*np.cos(a), C + (R + o)*np.sin(a)], -1)
side = lambda x, a, o=0.: np.stack([x, AXIS - (R2 + o)*np.cos(a), C2 + (R2 + o)*np.sin(a)], -1)


# ---- stone
def split(p, a, b, z0, z1, look, h=.068, w=(.09, .26), tints=SAND, holes=None, out=(.012, .036), back=True, face=None):
    """A wall of split stones over the line a -> b: every stone stands out by its own measure and leans a little. holes(z0, z1): pieces of the line, in metres from a, that stay open."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); e = (b - a)/L; n = np.array([*look, 0.]); n = n/np.linalg.norm(n); r = p.r; m = max(1, round((z1 - z0)/h)); h = (z1 - z0)/m; P = lambda s, z, d: np.array([*(a + e*s), z]) + n*d
    for j in range(m):
        u, v = z0 + j*h, z0 + (j + 1)*h; open_ = sorted(holes(u, v)) if holes else []; spans, at = [], 0.
        for s0, s1 in open_ + [(L, L)]:
            if s0 - at > .02: spans.append((at, min(s0, L)))
            at = max(at, s1)
        for s0, s1 in spans:
            if back: p.oriented('Split', [P(s0, u, 0), P(s1, u, 0), P(s1, v, 0), P(s0, v, 0)], [n]*4, [(s0, u), (s1, u), (s1, v), (s0, v)], [(0, 1, 2), (0, 2, 3)], lin(tints[0])*.45)
            cuts = [s0]
            while cuts[-1] < s1 - 1e-6: q = cuts[-1] + r.uniform(*w); cuts.append(s1 if q > s1 - w[0]*.8 else q)
            for c, d in zip(cuts[:-1], cuts[1:]):
                g = .0016; k = .008; o = r.uniform(*out); t = r.uniform(-.006, .006, 4); Q = [P(c + g, u + g, .002), P(d - g, u + g, .002), P(d - g, v - g, .002), P(c + g, v - g, .002)]; F = [P(c + g + k*r.uniform(.3, 1), u + g + k*r.uniform(.2, .8), o + t[0]), P(d - g - k*r.uniform(.3, 1), u + g + k*r.uniform(.2, .8), o + t[1]), P(d - g - k*r.uniform(.3, 1), v - g - k*r.uniform(.2, .8), o + t[2]), P(c + g + k*r.uniform(.3, 1), v - g - k*r.uniform(.2, .8), o + t[3])]
                col = lin(tints[int(r.integers(len(tints)))])*r.uniform(.80, 1.16); s = r.random(2)*7; U = [(s[0] + x, s[1] + y) for x, y in ((0, 0), (d - c, 0), (d - c, h), (0, h))]; N = np.cross(F[1] - F[0], F[3] - F[0]); N = N if N@n > 0 else -N; p.oriented('Split', F, [N/np.linalg.norm(N)]*4, U, [(0, 1, 2), (0, 2, 3)], col)
                for i, away in enumerate((np.array([0, 0, -1.]), np.array([*e, 0]), np.array([0, 0, 1.]), -np.array([*e, 0]))): j2 = (i + 1) % 4; q = [Q[i], Q[j2], F[j2], F[i]]; N = np.cross(q[1] - q[0], q[3] - q[0]); N = N if N@away > 0 else -N; p.oriented('Split', q, [N/np.linalg.norm(N)]*4, [(0, 0), (.1, 0), (.1, .03), (0, .03)], [(0, 1, 2), (0, 2, 3)], col*.84)


def plates(p, a, b, z0, z1, look, w=.62, h=.42, tint=CREAM, d=0., mat='Marble', var=.05):
    """Smooth plates with fine joints, every second row moved by half a plate."""
    a, b = np.asarray(a, float), np.asarray(b, float); n = np.array([*look, 0.]); L = float(np.linalg.norm(b - a)); e = (b - a)/L; m = max(1, round((z1 - z0)/h)); k = max(1, round(L/w)); q = L/k; T = shapes.TILE[mat]; a = a + n[:2]*d
    for j in range(m):
        u, v = z0 + (z1 - z0)*j/m, z0 + (z1 - z0)*(j + 1)/m; X = np.r_[0, q*(np.arange(1 - j % 2, k) + .5*(j % 2)), L]; X = [X[0]] + [x for x in X[1:] if x > 1e-6]
        for c, f in zip(X[:-1], X[1:]):
            o = p.r.random(2); P = [(*(a + e*c), u), (*(a + e*f), u), (*(a + e*f), v), (*(a + e*c), v)]; p.oriented(mat, P, [n]*4, [(o[0], o[1]), (o[0] + (f - c)/T, o[1]), (o[0] + (f - c)/T, o[1] + (v - u)/T), (o[0], o[1] + (v - u)/T)], [(0, 1, 2), (0, 2, 3)], lin(tint)*p.r.uniform(1 - var, 1 + var))
        if j: g = n[:2]*.0007; flat(p, 'Paint', [(*(a + g), u - .0012), (*(b + n[:2]*d + g), u - .0012), (*(b + n[:2]*d + g), u + .0012), (*(a + g), u + .0012)], (*look, 0), '8d7f66')


def upright(p, mat, a, b, z0, z1, look, tint, d=0.): a, b = np.asarray(a, float) + np.asarray(look)*d, np.asarray(b, float) + np.asarray(look)*d; flat(p, mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (*look, 0), tint)


def views(p, k, x0, x1, z0, z1, y, s=-1):
    """One of the views of old Baku in its thin golden frame; s: it looks to -y or +y."""
    u = uv(f'old{k}'); a, b = (x0, x1) if s < 0 else (x1, x0); p.oriented('Print', [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], [(0, s, 0)]*4, [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff'); f = .014; e = sorted((y - s*.004, y + s*.008))
    for lo, hi in (((x0 - f, z0 - f), (x1 + f, z0)), ((x0 - f, z1), (x1 + f, z1 + f)), ((x0 - f, z0), (x0, z1)), ((x1, z0), (x1 + f, z1))): p.box('Metal', (lo[0], e[0], lo[1]), (hi[0], e[1], hi[1]), 'e0b04a', skip='Y' if s < 0 else 'y')


def louvre(p, x0, x1, z0=2.02, z1=2.50, y=OUT):
    """Slats of dark grey metal over the pillars, to the train."""
    n = 8; h = (z1 - z0)/n; g = '71777d'
    for i in range(n): z = z0 + i*h; flat(p, 'Paint', [(x0, y + .055, z + .008), (x1, y + .055, z + .008), (x1, y + .012, z + h*.80), (x0, y + .012, z + h*.80)], (0, .6, .7), g); flat(p, 'Paint', [(x0, y + .055, z), (x1, y + .055, z), (x1, y + .055, z + .008), (x0, y + .055, z + .008)], (0, 1, 0), '9aa0a5'); flat(p, 'Paint', [(x0, y + .055, z), (x1, y + .055, z), (x1, y + .002, z + h*.62), (x0, y + .002, z + h*.62)], (0, -.3, -1), '4d5358')
    for x in np.linspace(x0, x1, max(2, round((x1 - x0)/.55) + 1)): p.box('Paint', (max(x - .012, x0), y, z0), (min(x + .012, x1), y + .062, z1), '8a9096', skip='y')


# ---- pillars
def pillar(p, hp, k0, k1):
    """Half a pillar for y > 0, from its middle (or a cut) to the passage: a core of polished black granite, blocks of split stone and marble before it."""
    x0 = HALF - hp; f = .04; Y = W + .78; e = HALF + f; core = lambda a, b, l: upright(p, 'Granite', a, b, 0, TOP, l, BLACK)
    core((x0, W), (HALF, W), (0, -1)); core((HALF, W), (HALF, OUT), (1, 0)); core((x0, OUT), (HALF, OUT), (0, 1))
    split(p, (x0, W - f), (e, W - f), .145, LEDGE[0], (0, -1)); split(p, (e, W - f), (e, Y), .145, LEDGE[0], (1, 0)); flat(p, 'Marble', [(x0, W - f - .036, LEDGE[1]), (e + .036, W - f - .036, LEDGE[1]), (e + .036, W + .02, LEDGE[1]), (x0, W + .02, LEDGE[1])], (0, 0, 1), CREAM); flat(p, 'Marble', [(HALF, W + .02, LEDGE[1]), (e + .036, W + .02, LEDGE[1]), (e + .036, Y, LEDGE[1]), (HALF, Y, LEDGE[1])], (0, 0, 1), CREAM)
    upright(p, 'Marble', (x0, W - f - .036), (e + .036, W - f - .036), *LEDGE, (0, -1), CREAM); upright(p, 'Marble', (e + .036, W - f - .036), (e + .036, Y), *LEDGE, (1, 0), CREAM); flat(p, 'Marble', [(x0, W - f - .036, LEDGE[0]), (e + .036, W - f - .036, LEDGE[0]), (e + .036, W - f, LEDGE[0]), (x0, W - f, LEDGE[0])], (0, 0, -1), CREAM); flat(p, 'Marble', [(e, W - f, LEDGE[0]), (e + .036, W - f, LEDGE[0]), (e + .036, Y, LEDGE[0]), (e, Y, LEDGE[0])], (0, 0, -1), CREAM)
    upright(p, 'Marble', (HALF, Y), (e, Y), .145, LEDGE[1], (0, 1), CREAM); flat(p, 'Granite', [(x0, W - f, .145), (e, W - f, .145), (e, W, .145), (x0, W, .145)], (0, 0, -1), BLACK); flat(p, 'Granite', [(HALF, W, .145), (e, W, .145), (e, Y, .145), (HALF, Y, .145)], (0, 0, -1), BLACK)
    b = max(x0, .875)
    for z0, z1, kind in ((.845, 1.67, 0), (1.765, 2.335, 1)):          # the blocks beside the picture, round the corner
        if kind: split(p, (b, W - f), (e, W - f), z0, z1, (0, -1)); split(p, (e, W - f), (e, Y), z0, z1, (1, 0))
        else: plates(p, (b, W - f), (e, W - f), z0, z1, (0, -1), .45, .41); plates(p, (e, W - f), (e, Y), z0, z1, (1, 0), .42, .41)
        t = CREAM if not kind else 'd8bb8e'; m = 'Marble' if not kind else 'Split'; upright(p, m, (b, W), (b, W - f), z0, z1, (-1, 0), t) if b > x0 else None; upright(p, m, (HALF, Y), (e, Y), z0, z1, (0, 1), t)
        for z, s in ((z0, -1), (z1, 1)): flat(p, m, [(b, W - f, z), (e, W - f, z), (e, W, z), (b, W, z)], (0, 0, s), t); flat(p, m, [(HALF, W, z), (e, W, z), (e, Y, z), (HALF, Y, z)], (0, 0, s), t)
    q = Y + .17
    for z0, z1 in ((.145, 1.67), (1.765, 2.335)): plates(p, (HALF, q), (HALF, OUT - .30), z0, z1, (1, 0), .62, .42, d=.02); upright(p, 'Marble', (HALF, q), (HALF + .02, q), z0, z1, (0, -1), CREAM); flat(p, 'Marble', [(HALF, q, z1), (HALF + .02, q, z1), (HALF + .02, OUT - .3, z1), (HALF, OUT - .3, z1)], (0, 0, 1), CREAM); flat(p, 'Marble', [(HALF, q, z0), (HALF + .02, q, z0), (HALF + .02, OUT - .3, z0), (HALF, OUT - .3, z0)], (0, 0, -1), CREAM)
    if x0 == 0: views(p, k0, 0, 0, 0, 0, 0) if False else None
    # to the train: a pier of split stone at the corner, marble under the picture, slats above
    g = .74; split(p, (max(g, x0), OUT + f), (e, OUT + f), .145, 2.0, (0, 1)); split(p, (e, OUT - .30), (e, OUT + f), .145, 2.0, (1, 0)); upright(p, 'Split', (HALF, OUT - .30), (e, OUT - .30), .145, 2., (0, -1), 'd8bb8e'); upright(p, 'Split', (g, OUT), (g, OUT + f), .145, 2., (-1, 0), 'd8bb8e') if g > x0 else None
    for z, s in ((.145, -1), (2.0, 1)): flat(p, 'Split', [(max(g, x0), OUT, z), (e, OUT, z), (e, OUT + f, z), (max(g, x0), OUT + f, z)], (0, 0, s), 'd8bb8e'); flat(p, 'Split', [(HALF, OUT - .3, z), (e, OUT - .3, z), (e, OUT, z), (HALF, OUT, z)], (0, 0, s), 'd8bb8e')
    if g > x0: plates(p, (x0, OUT), (g, OUT), .145, .88, (0, 1), .74, .37, d=.012); flat(p, 'Marble', [(x0, OUT, .88), (g, OUT, .88), (g, OUT + .012, .88), (x0, OUT + .012, .88)], (0, 0, 1), CREAM)
    louvre(p, x0, HALF, y=OUT); p.hits_box((x0, W - .06, 0), (e, OUT + .06, 2.6))


def ceilings(p, x0, x1, x2):
    """The leaning band over the pillars, the ceiling of the passage (from x1 to x2) and the two vaults for y > 0."""
    a = W - .06; b = float(R*np.sqrt(1 - ((ZB - C)/R)**2)); n = max(1, round((x2 - x0)/(BAY/4))); X = np.linspace(x0, x2, n + 1); c, d = OUT + .07, float(ys(ZS)); dark = '4b4e52'
    for u, v in zip(X[:-1], X[1:]):
        t = lin(BAND)*p.r.uniform(.95, 1.04); flat(p, 'Paint', [(u, a, TOP), (v, a, TOP), (v, b, ZB), (u, b, ZB)], (0, -1, -.5), t); flat(p, 'Paint', [(u, c, TOP), (v, c, TOP), (v, d, ZS), (u, d, ZS)], (0, 1, -.5), 'b9bdc1')
    for x in X[1:-1]:
        for (y0, z0), (y1, z1), l in (((a, TOP), (b, ZB), (0, -1, -.5)), ((c, TOP), (d, ZS), (0, 1, -.5))): m = np.array(l)*.0012; flat(p, 'Paint', [(x - .004, y0 + m[1], z0 + m[2]), (x + .004, y0 + m[1], z0 + m[2]), (x + .004, y1 + m[1], z1 + m[2]), (x - .004, y1 + m[1], z1 + m[2])], l, dark)
    flat(p, 'Paint', [(x0, a, TOP), (x2, a, TOP), (x2, W, TOP), (x0, W, TOP)], (0, 0, -1), 'e4e4e2'); flat(p, 'Paint', [(x0, OUT, TOP), (x2, OUT, TOP), (x2, c, TOP), (x0, c, TOP)], (0, 0, -1), 'c9ccce'); flat(p, 'Metal', [(x1, W, TOP), (x2, W, TOP), (x2, OUT, TOP), (x1, OUT, TOP)], (0, 0, -1), '7f8185')
    bronze(p, X); smooth(p, x0, x2)


EDGEY = 1.25                       # the vault ends behind the strip of lamps


def bronze(p, X):
    """The hall's vault for y > 0: sheets of bronze between pale ribs."""
    a0, a1 = ang(ZB, C, R), acos(EDGEY/R); q = np.linspace(a0, a1, 9); run = lambda A, B: np.stack([A, B*R], 2)
    for u, v in zip(X[:-1], X[1:]): p.sheet('Bronze', hall, *np.meshgrid([u, v], q), (0, 0, 0, 0) if False else ((u + v)/2, 0, 1.3), lin('d3d0c8')*p.r.uniform(.86, 1.12), run)
    for x in X[1:-1] if len(X) > 2 else ():
        rib(p, x, q)
    for x, k in ((X[0], 1), (X[-1], -1)): rib(p, x, q, k)


def rib(p, x, q, half=0):
    """A pale rib across the vault, whole or only its half beyond the cut."""
    w = .014; a, b = (x if half == 1 else x - w), (x if half == -1 else x + w); o = -.012; p.sheet('Metal', lambda A, B: hall(A, B, o), *np.meshgrid([a, b], q), (x, 0, 1.3), RIB)
    for u, k in ((a, -1), (b, 1)):
        if (half == 1 and k < 0) or (half == -1 and k > 0): continue
        p.sheet('Metal', lambda A, B: hall(0*A + u, B, A), *np.meshgrid([o, 0.], q), (x + k*4, 0, 1.3), RIB)


LINE = 8.42, 8.60                  # the line of lamps over the platform
FARZ = 2.42


def smooth(p, x0, x1):
    """The vault over platform and track: smooth steel sheets with fine joints, a brighter band low on both sides, the line of lamps."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.0) + 1)); a = ang(ZS, C2, R2); b = ang(3.62, C2, R2); run = lambda A, B: np.stack([A, B*R2], 2); on = lambda A, B, t, mat='Metal', o=0.: p.sheet(mat, lambda u, v: side(u, v, o), *np.meshgrid(A, B), (0, 0, -1, 0), t, run)
    for lo, hi, t in ((a, b, 'e0e2e5'), (pi - b, pi - a, 'e0e2e5')): on(X[[0, -1]], np.linspace(lo, hi, 4), t)
    for u, v in zip(X[:-1], X[1:]): on([u, v], np.linspace(b, pi - b, 17), lin('d8d9da')*p.r.uniform(.96, 1.04))
    for x in X[1:]: x = min(x, x1 - .003); on([x - .003, x + .003], np.linspace(b, pi - b, 17), '5c6066', 'Paint', -.003)
    for t in (b, pi - b): on(X[[0, -1]], [t - .0015, t + .0015], '64686d', 'Paint', -.003)
    # band behind the track, down to the frieze of IcherWall
    d, z = 2*AXIS - float(ys(ZS)), ZS; flat(p, 'Paint', [(x0, d, z), (x1, d, z), (x1, WALLT - .03, FARZ), (x0, WALLT - .03, FARZ)], (0, -1, -.5), 'b9bdc1')
    # strip of lamps: pale panel, dark slot with the lamps in it
    at = lambda y: acos((AXIS - y)/R2); l0, l1 = LINE
    for y0, y1, t, mat, o in ((l0 - .10, l0 - .012, '26292d', 'Paint', -.006), (l1 + .012, l1 + .40, 'c9ccd0', 'Metal', -.012), (l1 + .40, l1 + .425, '26292d', 'Paint', -.006), (l0 - .012, l1 + .012, 'd9dcdf', 'Metal', -.020)): on(X[[0, -1]], np.linspace(at(y0), at(y1), 3), t, mat, o)
    n = max(1, round((x1 - x0)/1.3)); Q = np.linspace(x0, x1, n + 1); m = side(np.array(0.), np.array(at((l0 + l1)/2)), -.05)
    for u, v in zip(Q[:-1], Q[1:]): p.sheet('Lamp', lambda A, B: side(A, B, -.026), *np.meshgrid([u + .015, v - .015], np.linspace(at(l0 + .02), at(l1 - .02), 3)), (0, 0, -1, 0)); p.light(((u + v)/2, float(m[1]), float(m[2])), ((v - u)*.92, .14), round(4300*(v - u)), 5000)


def spots(p, xs):
    """Round grilles of loudspeakers in the leaning bands."""
    for x in xs:
        for (y0, z0), (y1, z1), l in (((W - .06, TOP), (float(R*np.sqrt(1 - ((ZB - C)/R)**2)), ZB), (0, -1, -.52)), ((OUT + .07, TOP), (float(ys(ZS)), ZS), (0, 1, -.5))):
            if l[1] < 0: continue
            c = np.array([x, (y0 + y1)/2, (z0 + z1)/2]); n = np.cross([1., 0, 0], [0, y1 - y0, z1 - z0]); n = n/np.linalg.norm(n); n = n if n@np.array(l) > 0 else -n; t = np.array([0, y1 - y0, z1 - z0]); t = t/np.linalg.norm(t); ring = lambda rr, o: [tuple(c + n*o + np.array([1., 0, 0])*rr*cos(q) + t*rr*sin(q)) for q in np.linspace(0, tau, 15)[:-1]]
            p.oriented('Paint', ring(.10, .006), [n]*14, [(0, 0)]*14, [(0, i, i + 1) for i in range(1, 13)], 'e3e5e6'); p.oriented('Paint', ring(.082, .009), [n]*14, [(0, 0)]*14, [(0, i, i + 1) for i in range(1, 13)], '9ea2a5')


# ---- floor
def field(p, x0, x1, y0, y1, w, h, tint, var=.10, mat='Granite', shift=.5):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4: return
    st.lay(p, st.grid(x0, x1, y0, y1, w, h, shift), 0., {}, lambda s: (mat, lin(tint)*p.r.uniform(1 - var, 1 + var)))


FY, FX, SX = .99, .975, .83           # half width of the pale frames, half length of those in the black, half length of the grey stripes


def ground(p, x0, x1, pillars=(), passages=()):
    """Polished black granite in the hall with grey stripes from passage to passage and pale frames; grey granite with pale plates along the train. pillars, passages: x of their middles."""
    cut = sorted({x0, x1, *[min(max(c + s*FX, x0), x1) for c in pillars for s in (-1, 1)], *[min(max(c + s*SX, x0), x1) for c in passages for s in (-1, 1)]})
    for a, b in zip(cut[:-1], cut[1:]):
        m = (a + b)/2; frame = next((c for c in pillars if abs(m - c) < FX), None); band = next((c for c in passages if abs(m - c) < SX), None); base = GREY if band is not None else BLACK; c = frame if frame is not None else band; h = FX if frame is not None else SX
        for s in (1, -1):
            if c is None: field(p, a, b, *sorted((0, s*OUT)), .95, .99, BLACK, .22); continue
            field(p, a, b, *sorted((s*FY, s*OUT)), .95, .82 if band is not None else .99, base, .10 if band is not None else .22)
        if c is None: continue
        i, y = h*.36, .46; lo, hi = max(a, c - i), min(b, c + i)
        if hi <= lo: field(p, a, b, -FY, FY, .65, .66, PALE, .06); continue
        for u, v in ((a, lo), (hi, b)): field(p, u, v, -FY, FY, .65, .66, PALE, .06)
        for s in (1, -1): field(p, lo, hi, *sorted((s*y, s*FY)), .65, .6, PALE, .06)
        field(p, lo, hi, -y, y, .7, .46, '75787a' if band is None else '9a9c9b', .08)
    for s in (1, -1): platform(p, x0, x1, s, [*pillars, *passages])


def platform(p, x0, x1, s, plates_):
    """Grey granite with pale plates in it, from the pillars to the edge pieces."""
    Y0, Y1, h = 6.72, 8.12, .56; cut = sorted({x0, x1, *[min(max(c + k*h, x0), x1) for c in plates_ for k in (-1, 1)]})
    for a, b in zip(cut[:-1], cut[1:]):
        on = any(abs((a + b)/2 - c) < h for c in plates_)
        for y0, y1, t in ((OUT, Y0, 0), (Y0, Y1, on), (Y1, FLOOR, 0)): field(p, a, b, *sorted((s*y0, s*y1)), .62, .50 if not t else .47, 'f1e6cc' if t else 'c2c7c7', .05 if t else .11)


# ---- the strip of lamps under the crown
CEIL = 3.3293                      # length of a piece; 15 of them reach over the hall
BZ, BH, BY, BW = 4.03, 4.43, .92, 1.30


def strip(p, x0, x1, xs, bw=BW, lumen=9500):
    """A long box under the crown: dark bands beside it, lamps of four panes at xs, raised panels between them."""
    dark, mid = '6a6e74', 'c6cbd0'
    for s in (1, -1): flat(p, 'Paint', [(x0, s*BY, BH), (x1, s*BY, BH), (x1, s*bw, BH), (x0, s*bw, BH)], (0, 0, -1), '8a8f95'); flat(p, 'Paint', [(x0, s*BY, BZ), (x1, s*BY, BZ), (x1, s*BY, BH), (x0, s*BY, BH)], (0, s, 0), 'a0a5ab')
    cut = [x0]
    for c in xs: cut += [c - .84, c - .76, c + .76, c + .84]
    cut.append(x1); q = .615
    for i, (a, b) in enumerate(zip(cut[:-1], cut[1:])):
        k = i % 4
        if b - a < 1e-5: continue
        if k in (1, 3): flat(p, 'Paint', [(a, -BY, BZ + .05), (b, -BY, BZ + .05), (b, BY, BZ + .05), (a, BY, BZ + .05)], (0, 0, -1), '2a2d31'); [flat(p, 'Paint', [(x, -BY, BZ), (x, BY, BZ), (x, BY, BZ + .05), (x, -BY, BZ + .05)], (l, 0, 0), dark) for x, l in ((a, 1), (b, -1))]; [flat(p, 'Paint', [(a, s*(BY - .001), BZ), (b, s*(BY - .001), BZ), (b, s*(BY - .001), BZ + .05), (a, s*(BY - .001), BZ + .05)], (0, -s, 0), dark) for s in (1, -1)]
        elif k == 0: flat(p, 'Paint', [(a, -BY, BZ), (b, -BY, BZ), (b, BY, BZ), (a, BY, BZ)], (0, 0, -1), mid)
        else:
            c = (a + b)/2
            for u, v, y0, y1 in ((a, b, -BY, -q), (a, b, q, BY), (a, c - q, -q, q), (c + q, b, -q, q)): flat(p, 'Paint', [(u, y0, BZ), (v, y0, BZ), (v, y1, BZ), (u, y1, BZ)], (0, 0, -1), 'd0d4d8')
            for u in (-1, 1):
                for v in (-1, 1): x, y = sorted((u*.02, u*q)), sorted((v*.02, v*q)); flat(p, 'Lamp', [(c + x[0], y[0], BZ + .012), (c + x[1], y[0], BZ + .012), (c + x[1], y[1], BZ + .012), (c + x[0], y[1], BZ + .012)], (0, 0, -1))
            for u, v, y0, y1 in ((c - q, c + q, -.02, .02), (c - .02, c + .02, -q, -.02), (c - .02, c + .02, .02, q)): flat(p, 'Paint', [(u, y0, BZ + .004), (v, y0, BZ + .004), (v, y1, BZ + .004), (u, y1, BZ + .004)], (0, 0, -1), '8e9499')
            for l, P in (((1, 0, 0), [(c - q, -q), (c - q, q)]), ((-1, 0, 0), [(c + q, -q), (c + q, q)]), ((0, 1, 0), [(c - q, -q), (c + q, -q)]), ((0, -1, 0), [(c - q, q), (c + q, q)])): flat(p, 'Paint', [(*P[0], BZ), (*P[1], BZ), (*P[1], BZ + .012), (*P[0], BZ + .012)], l, 'd0d4d8')
            p.light((c, 0, BZ - .02), (1.2, 1.2), lumen, 4700)


def ceiling():
    p = Part('IcherCeiling', 'The strip under the crown of the hall, 3.33 m: a lamp of four panes, a raised panel with a loudspeaker', seed=4, limit=900); p.length = CEIL; strip(p, 0, CEIL, [CEIL - .87])
    for z, rr, t in ((BZ - .006, .115, 'd5d8da'), (BZ - .010, .075, '6d7277')):
        q = [(.82 + rr*cos(a), rr*sin(a), z) for a in np.linspace(0, tau, 17)[:-1]]; p.oriented('Paint', q, [(0, 0, -1)]*16, [(0, 0)]*16, [(0, i, i + 1) for i in range(1, 15)], t)
    return p


# ---- pieces of the hall
def quarter(p, hp=HALF, gap=GAP, k=0):
    """From the middle of a pillar to the middle of a passage (or to a wall at its end), y > 0."""
    x0, x2 = HALF - hp, HALF + gap; pillar(p, hp, k, k); ceilings(p, x0, HALF, x2)


def pictures(p, x, k, whole=0):
    """The picture to the hall and that to the train on the pillar whose middle is x; whole: 0 all of it, 1 only the part beyond x, -1 only the part before it. The cut runs through the picture."""
    for s, y, a, b, z0, z1, j in ((1, W - .001, -.77, .77, 1.05, 2.23, k), (-1, OUT + .001, -.735, .735, .885, 2.01, k + 4)):
        for t in (1, -1):          # both sides of the hall
            q = (j + (3 if t < 0 else 0)) % 8; lo, hi = (0 if whole > 0 else a), (0 if whole < 0 else b); u = uv(f'old{q}'); look = -s*t; yy = t*(y - .004*s); m = lambda v: u[0] + (u[2] - u[0])*((v - a)/(b - a) if look < 0 else (b - v)/(b - a)); c, d = (lo, hi) if look < 0 else (hi, lo)
            p.oriented('Print', [(x + c, yy, z0), (x + d, yy, z0), (x + d, yy, z1), (x + c, yy, z1)], [(0, look, 0)]*4, [(m(c), u[1]), (m(d), u[1]), (m(d), u[3]), (m(c), u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff'); f = .014; e = sorted((yy - look*.003, yy + look*.008)); sk = 'Y' if look < 0 else 'y'
            for u0, v0, u1, v1, more in ((lo, z0 - f, hi, z0, 1), (lo, z1, hi, z1 + f, 1), (a - f, z0 - f, a, z1 + f, whole <= 0), (b, z0 - f, b + f, z1 + f, whole >= 0)):
                if more: p.box('Metal', (x + u0, e[0], v0), (x + u1, e[1], v1), 'e0b04a', skip=sk + ('X' if whole < 0 and u1 == 0 else '') + ('x' if whole > 0 and u0 == 0 else ''))


def bay(i):
    """i: which two views stand on its pillars' faces; the pillar at x = 0 belongs half to the bay before."""
    p = Part(f'IcherBay{i + 1}', f'One bay of the hall, 5.91 m: half a pillar, a passage, half a pillar on both sides, with the platforms; number {i + 1} of 4, by its pictures', seed=1 + i, limit=60000); p.length = BAY
    for x in (1, -1):
        for y in (1, -1):
            with p.at(M(x, y, 0 if x > 0 else BAY)): quarter(p)
    pictures(p, 0, i, 1); pictures(p, BAY, (i + 1) % 4, -1); ground(p, 0, BAY, (0, BAY), (BAY/2,)); [spots_(p, BAY/2)]; p.hits_box((0, -FLOOR, -.3), (BAY, FLOOR, 0)); return p


def spots_(p, x):
    for y in (1, -1):
        with p.at(M(1, y)): spots(p, (x,))


GAPE, GAPF = 2.51, 2.66               # passages at the two ends
LE, LF = HALF + GAPE, HALF + GAPF


def end_escalators():
    p = Part('IcherEndEscalators', 'End of the hall towards the escalators: x = 0 is where the low hall IcherFoot begins, then a passage and half a pillar', seed=6); p.length = LE
    for y in (1, -1):
        with p.at(M(-1, y, LE)): quarter(p, HALF, GAPE)
        with p.at(M(1, y)):          # the wall that ends the passage
            upright(p, 'Granite', (0, W), (0, OUT), 0, TOP, (1, 0), BLACK)
            for z0, z1 in ((.145, 1.67), (1.765, 2.335)): plates(p, (0, W), (0, OUT), z0, z1, (1, 0), .62, .42, d=.02); [flat(p, 'Marble', [(0, W, z), (.02, W, z), (.02, OUT, z), (0, OUT, z)], (0, 0, s), CREAM) for z, s in ((z0, -1), (z1, 1))]; [upright(p, 'Marble', (0, y_), (.02, y_), z0, z1, (0, s), CREAM) for y_, s in ((W, -1), (OUT, 1))]
            p.hits_box((-.3, W, 0), (0, OUT, 3))
    pictures(p, LE, 0, -1); ground(p, 0, LE, (LE,), (LE - HALF - GAP,)); p.hits_box((0, -FLOOR, -.3), (LE, FLOOR, 0)); return p


# ---- the piece of fortress
TR, TY, TZ, WZ = .61, 1.99, 3.0, 2.66          # radius of the towers, their middle, their height, height of the wall between them


def fortress(p, L):
    """x = L is the end wall; everything stands before it and looks to -x."""
    xw = L - .30; sx = (-1, 0); s0 = TY - TR
    split(p, (xw, -s0 - .06), (xw, s0 + .06), 0, WZ, sx, h=.075, w=(.12, .34)); flat(p, 'Split', [(xw, -s0 - .06, WZ), (xw, s0 + .06, WZ), (L, s0 + .06, WZ), (L, -s0 - .06, WZ)], (0, 0, 1), 'cdb083')
    for y in (TY, -TY):          # half round towers of upright stones, with four pointed battlements and a niche with a red light
        n = 13; q = np.linspace(pi/2, 3*pi/2, n + 1); at = lambda a, r=TR: np.array([xw + r*cos(a)*1.05, y + r*sin(a)]); m = 9; h = TZ/m
        for i, (a, b) in enumerate(zip(q[:-1], q[1:])):
            A, B = at(a), at(b); look = np.array([cos((a + b)/2), sin((a + b)/2)]); niche = i in (5, 6, 7); wide = float(np.linalg.norm(B - A))
            hole = (lambda u, v, W_=wide: [(0., W_)] if v > 1.78 and u < 2.19 else []) if niche else None; split(p, A, B, 0, TZ - .13 if i % 3 != 1 else TZ - .13, look, h=(TZ - .13)/(17 if niche else int(p.r.integers(13, 21))), w=(.5, .6), holes=hole, out=(.008, .034))
            flat(p, 'Split', [(*A, TZ - .13), (*B, TZ - .13), (xw + .1, y, TZ - .13)], (0, 0, 1), 'cdb083')
        z0, z1 = [(TZ - .13)/17*k for k in (10, 13)]; A, B = at(q[5]), at(q[8]); mid = (A + B)/2; e = (B - A)/np.linalg.norm(B - A); hw = float(np.linalg.norm(B - A))/2 + .025; o = lambda t, z, d=0.: (mid[0] - .035 + d, y + t, z)          # the niche: a pointed arch cut into a plate before the tower's hollow
        N = 6; arch = [(-.085, z0 + .02), (-.085, z0 + .24), *[(-.085*cos(k/N*pi/2)**.8, z0 + .24 + .13*sin(k/N*pi/2)**1.4) for k in range(1, N)], (0, z0 + .385)]; arch = arch + [(-t, z) for t, z in arch[-2::-1]]; lo, hi = [min(t for t, _ in arch), max(t for t, _ in arch)]; fr = lambda P: flat(p, 'Split', [o(*c) for c in P], (-1, 0, 0), 'd8bb8e')
        fr([(-hw, z0), (hw, z0), (hw, z0 + .02), (-hw, z0 + .02)]); fr([(-hw, z0 + .02), (lo, z0 + .02), (lo, z1), (-hw, z1)]); fr([(hi, z0 + .02), (hw, z0 + .02), (hw, z1), (hi, z1)])
        for (t0, a0), (t1, a1) in zip(arch[1:-2], arch[2:-1]): fr([(t0, a0), (t1, a1), (t1, z1), (t0, z1)])
        for (t0, a0), (t1, a1) in zip(arch, arch[1:] + arch[:1]): nn = np.array([0, (a1 - a0), -(t1 - t0)]); c = np.array([0, -(t0 + t1)/2, z0 + .2 - (a0 + a1)/2]); flat(p, 'Paint', [o(t0, a0), o(t1, a1), o(t1, a1, .16), o(t0, a0, .16)], nn if nn@c > 0 else -nn, 'c8431c', axes=(0, 2) if abs(nn[2]) < abs(nn[1]) else (0, 1))
        p.oriented('Paint', [o(t, z, .16) for t, z in arch], [(-1, 0, 0)]*len(arch), [(0, 0)]*len(arch), [(0, i, i + 1) for i in range(1, len(arch) - 1)], 'd9531f'); p.box('Lamp', (mid[0] + .03, y - .028, z0 + .06), (mid[0] + .08, y + .028, z0 + .16), 'ff9a4a', bevel=.01); p.light((mid[0] - .06, y, z0 + .2), (.12, .26), 260, 2200, look=[-1., 0., 0.])
        [flat(p, 'Split', [o(s*hw, z0), o(s*hw, z1), o(s*hw, z1, .14), o(s*hw, z0, .14)], (0, s, 0), '8f7a58') for s in (-1, 1)]; [flat(p, 'Split', [o(-hw, z), o(hw, z), o(hw, z, .14), o(-hw, z, .14)], (0, 0, s), '8f7a58') for z, s in ((z0, -1), (z1, 1))]
        for k in range(4):          # battlements
            a = pi/2 + pi*(k + .5)/4; c = at(a, TR - .03); u = np.array([-sin(a), cos(a)]); v = np.array([cos(a), sin(a)]); hw_ = .135; P = [c + u*s*hw_ + v*d for s, d in ((-1, .05), (1, .05), (1, -.07), (-1, -.07))]; zt = TZ + .02; k_ = lin(SAND[k])*.9
            for i in range(4): j = (i + 1) % 4; g = (P[i] + P[j])/2 - (P[0] + P[2])/2; flat(p, 'Split', [(*P[i], TZ - .13), (*P[j], TZ - .13), (*P[j], zt), (*P[i], zt)], (*g, 0), k_)
            flat(p, 'Split', [(*q_, TZ - .1295) for q_ in P], (0, 0, -1), k_); r0, r1 = (P[0] + P[1])/2, (P[2] + P[3])/2; [flat(p, 'Split', [(*a_, zt), (*b_, zt), (*c_, zt + .10)], (*(l*v), 0), k_) for a_, b_, c_, l in ((P[0], P[1], r0, 1), (P[2], P[3], r1, -1))]; [flat(p, 'Split', [(*a_, zt), (*b_, zt), (*c_, zt + .10), (*d_, zt + .10)], (*(l*u), .9), k_) for a_, b_, c_, d_, l in ((P[3], P[0], r0, r1, -1), (P[1], P[2], r1, r0, 1))]
        p.hits_box((xw - TR, y - TR, 0), (L, y + TR, 3))
    with p.at(turn(z=-90, at=(xw - .038, 0, 2.02))): p.writing('içərişəhər', (0, 0, 0), .20, 'Metal', 'e8b63c', .05, wide=1.55)
    p.hits_box((xw, -s0, 0), (L, s0, 3))


def end_wall():
    """The far end: a piece of fortress wall with two towers before a dark red wall."""
    L = LF; p = Part('IcherEnd', 'The far end of the hall: half of the last pillar, a passage, a piece of fortress wall in split stone with two half towers and the name of the station', seed=7); p.length = L
    for y in (1, -1):
        with p.at(M(1, y)):
            quarter(p, HALF, GAPF); upright(p, 'Granite', (L, 0), (L, W), 0, TOP, (-1, 0), '3c302e'); b = float(R*np.sqrt(1 - ((ZB - C)/R)**2)); q = np.linspace(ang(ZB, C, R), acos(EDGEY/R), 9); O = [(0, TOP), (W, TOP), (W - .06, TOP), (b, ZB)] + [(R*cos(t), C + R*sin(t)) for t in q[1:]] + [(EDGEY, 4.6), (0, 4.6)]
            for (a, za), (c, zc) in zip([(W - .06, TOP), *O[3:-1]][:-1], O[3:-1]): flat(p, 'Granite', [(L, c, TOP), (L, a, TOP), (L, a, max(za, TOP)), (L, c, zc)] if za > TOP + 1e-6 else [(L, c, TOP), (L, a, TOP), (L, c, zc)], (-1, 0, 0), '5a3a35')
            flat(p, 'Granite', [(L, 0, TOP), (L, EDGEY, TOP), (L, EDGEY, 4.6), (L, 0, 4.6)], (-1, 0, 0), '5a3a35')
            upright(p, 'Granite', (L, W), (L, OUT), 0, TOP, (-1, 0), BLACK); [plates(p, (L, W + .02), (L, OUT), z0, z1, (-1, 0), .62, .42, d=.02) for z0, z1 in ((.145, 1.67), (1.765, 2.335))]
            for z0, z1 in ((.145, 1.67), (1.765, 2.335)): [flat(p, 'Marble', [(L - .02, W + .02, z), (L, W + .02, z), (L, OUT, z), (L - .02, OUT, z)], (0, 0, s), CREAM) for z, s in ((z0, -1), (z1, 1))]; [upright(p, 'Marble', (L - .02, y_), (L, y_), z0, z1, (0, s), CREAM) for y_, s in ((W + .02, -1), (OUT, 1))]
            p.box('Paint', (L - .03, 2.66, 0), (L, W - .02, 2.10), '1b1c1e', skip='zX'); p.hits_box((L, 0, 0), (L + .3, OUT, 5))
    fortress(p, L); pictures(p, 0, 3, 1); ground(p, 0, L, (0,), (HALF + GAP,)); p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); return p


SIDE = 5.206


def side_():
    L = SIDE; p = Part('IcherSide', f'Platform beyond the pillars, {L} m, for y > 0; turn it by 180 degrees for the other side', seed=8, limit=20000); p.length = L; c, d = OUT + .07, float(ys(ZS))
    smooth(p, 0, L); flat(p, 'Paint', [(0, OUT, TOP), (L, OUT, TOP), (L, c, TOP), (0, c, TOP)], (0, 0, -1), 'c9ccce'); n = 4; X = np.linspace(0, L, n + 1)
    for u, v in zip(X[:-1], X[1:]): flat(p, 'Paint', [(u, c, TOP), (v, c, TOP), (v, d, ZS), (u, d, ZS)], (0, 1, -.5), 'b9bdc1')
    upright(p, 'Granite', (0, OUT), (L, OUT), 0, TOP, (0, 1), BLACK); [plates(p, (0, OUT), (L, OUT), z0, z1, (0, 1), .65, .42, d=.02) for z0, z1 in ((.145, 1.93),)]; flat(p, 'Marble', [(0, OUT, 1.93), (L, OUT, 1.93), (L, OUT + .02, 1.93), (0, OUT + .02, 1.93)], (0, 0, 1), CREAM); flat(p, 'Marble', [(0, OUT, .145), (L, OUT, .145), (L, OUT + .02, .145), (0, OUT + .02, .145)], (0, 0, -1), CREAM); louvre(p, 0, L)
    platform(p, 0, L, 1, (L/4, 3*L/4)); spots(p, (L/2,)); p.hits_box((0, OUT - .4, 0), (L, OUT + .06, 3)); p.hits_box((0, OUT, -.3), (L, FLOOR, 0)); return p


def edge():
    p = Part('IcherEdge', 'Six metres of platform edge: pale beige stones without a yellow strip, the concrete under them. y = 0 is the edge', seed=9, limit=900); L = p.length = 6.; r = p.r; LOW = -1.95; X = np.linspace(0, L, 11)
    p.tiles('Granite', X, np.array([-.60, -.33]), 0., lambda i, j: lin('c2c7c7')*r.uniform(.9, 1.1)); p.tiles('Granite', X, np.array([-.33, 0.]), 0., lambda i, j: lin('e6d2b0')*r.uniform(.90, 1.08)); line = [(0, 0), (0, -.16), (-.32, -.22), (-.32, LOW)]
    for (a, b), t in zip(zip(line[:-1], line[1:]), ('a08a6c', '3b3733', '35312d')): p.sheet('Granite' if a[0] == b[0] == 0 else 'Concrete', lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid(X, [0, 1.]), (0, 1, -.4, 0), t, lambda A, B: np.stack([A/2, (a[1] + (b[1] - a[1])*B)/2], 2))
    p.hits_box((0, -.6, LOW), (L, 0, 0)); return p


NW, NZ0, NZS, NZT = .56, .17, .98, 1.62          # half width of the blind niches behind the track, sill, where the pointed arch begins, its tip


def point(z): t = np.clip((np.asarray(z, float) - NZS)/(NZT - NZS), 0, 1); return NW*np.where(np.asarray(z) <= NZS, 1., (1 - t**1.7)**.85)


def track_wall(name='IcherWall', what='Six metres of the wall behind the track: marble over black granite, two blind niches of grey slate, a frieze of small stepped consoles', C_=(1.5, 4.5)):
    import track
    p = Part(name, what, seed=10, limit=9000); L = p.length = 6.; low, top, d = -.92, 1.72, .14; track.wall_(p, L, 'foot'); u = -.012
    n = 10; [flat(p, 'Granite', [(L*i/n, u, low), (L*(i + 1)/n, u, low), (L*(i + 1)/n, u, .02), (L*i/n, u, .02)], (0, -1, 0), lin(BLACK)*p.r.uniform(.8, 1.2)) for i in range(n)]; flat(p, 'Granite', [(0, u, .02), (L, u, .02), (L, 0, .02), (0, 0, .02)], (0, 0, 1), BLACK); flat(p, 'Granite', [(0, u, low), (L, u, low), (L, .10, low), (0, .10, low)], (0, 0, -1), '2b2826')
    X = [0, *[c + s*NW for c in C_ for s in (-1, 1)], L]
    for a, b in zip(X[::2], X[1::2]): plates(p, (a, 0), (b, 0), .02, top, (0, -1), .62, .34)
    Z = np.r_[NZS, np.linspace(NZS + .06, NZT - .04, 8), NZT - .012, NZT]
    for c in C_:
        plates(p, (c - NW, 0), (c + NW, 0), .02, NZ0, (0, -1), .56, .2); plates(p, (c - NW, 0), (c + NW, 0), NZT, top, (0, -1), .56, .2)
        for s in (-1, 1):
            for a, b in zip(Z[:-1], Z[1:]):
                w0, w1 = float(point(a)), float(point(b)); q = [(c + s*w0, 0, a), (c + s*NW, 0, a), (c + s*NW, 0, b), (c + s*w1, 0, b)]; flat(p, 'Marble', q if w0 < NW - 1e-6 else [q[0], q[2], q[3]], (0, -1, 0), CREAM); flat(p, 'Marble', [(c + s*w0, 0, a), (c + s*w1, 0, b), (c + s*w1, .07, b), (c + s*w0, .07, a)], (-s, 0, -.6), CREAM, axes=(1, 2))
            flat(p, 'Marble', [(c + s*NW, 0, NZ0), (c + s*NW, 0, NZS), (c + s*NW, .07, NZS), (c + s*NW, .07, NZ0)], (-s, 0, 0), CREAM)
        flat(p, 'Marble', [(c - NW, 0, NZ0), (c + NW, 0, NZ0), (c + NW, .07, NZ0), (c - NW, .07, NZ0)], (0, 0, 1), CREAM); flat(p, 'Split', [(c - NW, .07, NZ0), (c + NW, .07, NZ0), (c + NW, .07, NZT), (c - NW, .07, NZT)], (0, -1, 0), '4a5152'); hole = lambda a, b: [(0, NW - float(point(b))), (NW + float(point(b)), 2*NW)] if b > NZS else []
        split(p, (c - NW, .068), (c + NW, .068), NZ0, NZT - .03, (0, -1), h=.066, w=(.10, .24), tints=('6d7678', '5b6566', '7f8582', '4f5a5e', '8b8a80', '727a74'), holes=hole, back=False, out=(.01, .024))
    # frieze: consoles of three steps under a course that stands out
    plates(p, (0, 0), (L, 0), top, 2.05, (0, -1), .62, .33); plates(p, (0, -d), (L, -d), 2.05, 2.34, (0, -1), .62, .30); flat(p, 'Marble', [(0, -d, 2.05), (L, -d, 2.05), (L, 0, 2.05), (0, 0, 2.05)], (0, 0, -1), 'd8c6a4'); flat(p, 'Paint', [(0, -d, 2.34), (L, -d, 2.34), (L, .05, 2.34), (0, .05, 2.34)], (0, 0, 1), '3a3530'); flat(p, 'Paint', [(0, .05, 2.34), (L, .05, 2.34), (L, .05, 2.56), (0, .05, 2.56)], (0, -1, 0), '2c2926'); m = 20
    for i in range(m):
        x = (i + .5)*L/m; [p.box('Marble', (x - .075, -e, z0), (x + .075, 0, z1), lin(CREAM)*k, skip='Y' + ('Z' if j == 0 else '')) for j, (e, z0, z1, k) in enumerate(((.13, 1.955, 2.05, 1.), (.088, 1.865, 1.948, .97), (.05, 1.78, 1.858, .94)))]
    p.hits_box((0, -.03, low), (L, .4, 2.5)); return p


# ---- low hall before the escalators
LOW, WL, CL, RL = 7.2, 3.75, .129, 4.561          # its length, half width, middle and radius of its vault


def low_hall():
    """From the hall to the escalators; laid turned round, so x runs away from the platform."""
    L = LOW; p = Part('IcherFoot', 'Low hall between the platform and the escalators, 7.2 m: walls of cream marble and split stone, leaning band, vault of bronze, a strip of lamps', seed=11, limit=30000); p.length = L; b = sqrt(RL*RL - (ZB - CL)**2); q = np.linspace(ang(ZB, CL, RL), acos(1.45/RL), 9); P = lambda x, a, o=0.: np.stack([x, (RL + o)*np.cos(a), CL + (RL + o)*np.sin(a)], -1)
    for s in (1, -1):
        with p.at(M(1, s)):
            upright(p, 'Granite', (0, WL), (L, WL), 0, TOP, (0, -1), BLACK); split(p, (0, WL - .02), (L, WL - .02), .145, LEDGE[0], (0, -1)); p.box('Marble', (0, WL - .06, LEDGE[0]), (L, WL, LEDGE[1]), CREAM, skip='YxX'); plates(p, (0, WL), (L, WL), .845, 1.67, (0, -1), .62, .41, d=.02); plates(p, (0, WL), (L, WL), 1.765, 2.335, (0, -1), .62, .30, d=.02)
            for z, l in ((.845, -1), (1.67, 1), (1.765, -1), (2.335, 1)): flat(p, 'Marble', [(0, WL - .02, z), (L, WL - .02, z), (L, WL, z), (0, WL, z)], (0, 0, l), CREAM)
            flat(p, 'Granite', [(0, WL - .02, .145), (L, WL - .02, .145), (L, WL, .145), (0, WL, .145)], (0, 0, -1), BLACK)
            a = WL - .06; X = np.linspace(0, L, 6); flat(p, 'Paint', [(0, a, TOP), (L, a, TOP), (L, WL, TOP), (0, WL, TOP)], (0, 0, -1), 'e4e4e2')
            for u, v in zip(X[:-1], X[1:]): flat(p, 'Paint', [(u, a, TOP), (v, a, TOP), (v, b, ZB), (u, b, ZB)], (0, -1, -.5), lin(BAND)*p.r.uniform(.95, 1.04)); p.sheet('Bronze', P, *np.meshgrid([u, v], q), ((u + v)/2, 0, 1.2), lin('c4c8b0')*p.r.uniform(.9, 1.1), lambda A, B: np.stack([A, B*RL], 2))
            for x in X[1:-1]:
                w = .014; p.sheet('Metal', lambda A, B: P(A, B, -.012), *np.meshgrid([x - w, x + w], q), (x, 0, 1.2), RIB); [p.sheet('Metal', lambda A, B, u=u: P(0*A + u, B, A), *np.meshgrid([-.012, 0.], q), (x + k*4, 0, 1.2), RIB) for u, k in ((x - w, -1), (x + w, 1))]; m = .0012; flat(p, 'Paint', [(x - .004, a - m, TOP - m/2), (x + .004, a - m, TOP - m/2), (x + .004, b - m, ZB - m/2), (x - .004, b - m, ZB - m/2)], (0, -1, -.5), '4b4e52')
            # the step from the narrower hall, seen from here
            h0 = [(W, 0), (W, TOP), (W - .06, TOP), (sqrt(R*R - (ZB - C)**2), ZB)] + [(R*cos(t), C + R*sin(t)) for t in np.linspace(ang(ZB, C, R), acos(EDGEY/R), 9)[1:]]; h1 = [(WL, 0), (WL, TOP), (WL - .06, TOP), (b, ZB)] + [(RL*cos(t), CL + RL*sin(t)) for t in q[1:]]
            for i in range(len(h0) - 1): A, B, C0, D = h0[i], h1[i], h1[i + 1], h0[i + 1]; (upright(p, 'Marble', (.01, W), (.01, WL), 0, TOP, (1, 0), CREAM) if i == 0 else flat(p, 'Paint', [(.01, *A), (.01, *B), (.01, *C0), (.01, *D)], (1, 0, 0), 'c9cbcd'))
            flat(p, 'Paint', [(.01, 0, 4.40), (.01, EDGEY, 4.40), (.01, *h0[-1]), (.01, 0, h0[-1][1])], (1, 0, 0), 'c9cbcd'); upright(p, 'Marble', (0, W), (.01, W), 0, TOP, (0, -1), CREAM); p.hits_box((0, WL - .06, 0), (L, WL + .4, 3)); p.hits_box((-.05, W, 0), (0.05, WL, 3))
    strip(p, 0, L, [1.75, 5.2], bw=1.5); field(p, 0, L, -WL, WL, .95, .94, BLACK, .22); field_ = None; p.hits_box((0, -WL, -.3), (L, WL, 0)); return p


PIECES = {**{f'IcherBay{i + 1}': (lambda i=i: bay(i)) for i in range(4)}, 'IcherEndEscalators': end_escalators, 'IcherEnd': end_wall, 'IcherCeiling': ceiling, 'IcherSide': side_, 'IcherEdge': edge, 'IcherWall': track_wall, 'IcherWallPlain': lambda: track_wall('IcherWallPlain', 'The same wall without niches; the map of the lines hangs there', ()), 'IcherFoot': low_hall}
