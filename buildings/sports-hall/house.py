"""The Sports Palace (İdman Sarayı, the Palace of Hand Games) on Neftçilər avenue: a long box whose top storey is a white band that leans outwards, with a grey net of waves and dots.
Under it thirteen pairs of windows between sloping piers, and a foot that stands back, with six-sided windows.
The model's x runs along the avenue to the right (to the south), y to the back (to the boulevard). Heights from the road. Measured from three street photographs that were solved together (SOURCES.md)."""
import numpy as np
from math import pi, tau, sin, cos
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT = -3.2
WHITE, CREAM, SHADE, GREY = lin('e2ddcf'), lin('d8ceaf'), lin('cabf9c'), lin('9b9890')
JOINT, SEAM, FRAME, STEP, ROOF = lin('b9b4a6'), lin('ab9f7e'), lin('cfc8ac'), lin('958e81'), lin('cdccc8')
PANES = np.array([(.10, .115, .115), (.16, .175, .17), (.075, .085, .09), (.24, .25, .23)])
S, N, W, E = 41.9, -37.2, -25.65, 25.65                      # the walls under the band: south, north, west (the avenue), east
M, C0 = 6.0, 38.43                                           # from window to window; the first one, at the south end
Z0, Z1, ZT = 4.2, 12.76, 18.77                               # under side of the wall, under side of the band, top of the band
LOW = (-44.86, 44.84, W - .58, E + .58); HIGH = (-45.79, 45.79, -28.15, 28.15)    # the band's edges below and above
FY = 2.14                                                    # the foot stands back so far
PLAT = 1.93                                                  # the floor behind the terrace
WIN = [C0 - M*k for k in range(13)]
rnd = np.random.default_rng(118055768)


# ---------------------------------------------------------------- helpers
def lean(s, u0, u1, z0, z1, a, c, back, mat, tone, skip=()):
    """A closed block on a side; its face lies a metres before the line at z0 and c at z1. u0, u1 may be lists."""
    u0, u1 = np.broadcast_arrays(np.atleast_1d(np.asarray(u0, float)), np.atleast_1d(np.asarray(u1, float))); C = np.zeros((len(u0), 8, 3))
    for i, (u, o, z) in enumerate(((u0, a, z0), (u1, a, z0), (u1, back, z0), (u0, back, z0), (u0, c, z1), (u1, c, z1), (u1, back, z1), (u0, back, z1))): C[:, i, :2] = s.a + np.outer(u, s.d) + s.n*o; C[:, i, 2] = z
    b.hexa(C, mat, tone, skip)


def flat(f, A, tone, mat='HeroPaint', o=.006):
    """Small flat pieces on a leaning face; f(u, w, o) gives the place, A holds four (u, w) corners each."""
    A = np.asarray(A, float); P = f(A[..., 0], A[..., 1], o); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    out = f(A[:, 0, 0], A[:, 0, 1], 1.) - f(A[:, 0, 0], A[:, 0, 1], 0.); n = np.where((n*out).sum(1, keepdims=True) < 0, -n, n); b.quads(P, n, mat, tone)


def dashes(L, wide=.05, step=.30, fill=.68, lo=None, hi=None):
    """A line of points as short dashes: four corners each. lo, hi: only what lies between these heights stays."""
    L = np.asarray(L, float); d = np.diff(L, axis=0); l = np.hypot(*d.T); s = np.concatenate([[0], np.cumsum(l)]); n = int(s[-1]/step)
    if n < 1: return np.zeros((0, 4, 2))
    k = np.arange(n)*step + rnd.random()*step*.6; g = lambda q: np.stack([np.interp(q, s, L[:, i]) for i in (0, 1)], -1); a, c = g(k), g(k + step*fill); m = np.stack([-(c - a)[:, 1], (c - a)[:, 0]], -1); m = m/np.maximum(np.hypot(*m.T)[:, None], 1e-9)*wide/2
    Q = np.stack([a - m, c - m, c + m, a + m], 1); ok = np.hypot(*(c - a).T) > .04
    if lo is not None: ok &= (Q[..., 1].min(1) > lo) & (Q[..., 1].max(1) < hi)
    return Q[ok]


def dots(P):
    """Six-sided dots (u, w, radius) as two flat pieces each."""
    P = np.asarray(P, float); k = np.arange(6)*tau/6; q = P[:, None, :2] + P[:, 2, None, None]*np.stack([np.cos(k), np.sin(k)], -1); return np.concatenate([q[:, [0, 1, 2, 3]], q[:, [3, 4, 5, 0]]])


# ---------------------------------------------------------------- the white band with its net
def corners(R): x0, x1, y0, y1 = R; return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


FACES = []; run = 0.
for i in range(4):
    A, B = corners(LOW), corners(HIGH); a0, a1, c0, c1 = A[i], A[(i + 1) % 4], B[i], B[(i + 1) % 4]; L = (np.hypot(*(a1 - a0)) + np.hypot(*(c1 - c0)))/2; FACES.append((a0, a1, c0, c1, L, run)); run += L
RISE = float(np.hypot(1.92, ZT - Z1))


def band(i):
    """The place on side i of the band: u metres from its left end, w metres up the slope."""
    a0, a1, c0, c1, L, _ = FACES[i]; d = (a1 - a0)/np.hypot(*(a1 - a0)); n = np.array([d[1], -d[0]])
    def f(u, w, o):
        u, w = np.asarray(u, float)[..., None]/L, np.asarray(w, float)[..., None]/RISE; p = (a0*(1 - u) + a1*u)*(1 - w) + (c0*(1 - u) + c1*u)*w; return np.concatenate([p + n*o, Z1 + (ZT - Z1)*w - o*.32], -1)
    return f


PX = 79.6; PERIOD = 1767/PX                                   # the drawing below is in picture points of the straightened photo: 1767 wide, 508 high
UP1 = ((-37, 232), (40, 135), (100, 80), (190, 25), (250, 20), (330, 32), (400, 75), (470, 130), (560, 205), (640, 285), (700, 335), (750, 366))
LO1 = ((-37, 240), (40, 212), (100, 196), (200, 190), (270, 200), (350, 218), (430, 240), (520, 272), (600, 308), (700, 352), (750, 376))
UP2 = ((750, 368), (850, 388), (1000, 402), (1150, 396), (1300, 362), (1450, 312), (1600, 283), (1730, 236))
LO2 = ((750, 378), (830, 432), (900, 484), (980, 540), (1100, 585), (1250, 580), (1370, 525), (1450, 462), (1530, 400), (1600, 335), (1680, 280), (1730, 240))
UP3 = ((560, 196), (700, 152), (880, 140), (1050, 148), (1250, 100), (1400, 40), (1500, -10)); LO3 = ((640, 292), (750, 362), (900, 376), (1100, 380), (1250, 332), (1400, 262), (1560, 130), (1690, 0))
UP4 = ((130, 540), (165, 440), (220, 370), (300, 305), (430, 242), (560, 238), (700, 338)); LO4 = ((215, 540), (260, 478), (400, 440), (550, 390), (700, 350))
DOTS = ((650, 225, 14), (690, 222, 8), (660, 265, 8), (760, 300, 18), (835, 255, 12), (860, 330, 9), (180, 375, 20), (238, 395, 14), (225, 430, 16), (345, 470, 16), (390, 372, 14), (400, 290, 8), (470, 320, 8), (495, 375, 8), (560, 375, 12), (570, 335, 12), (600, 330, 8), (650, 375, 15),
        (685, 370, 10), (762, 388, 15), (725, 440, 6), (165, 480, 12), (1065, 235, 8), (1095, 205, 8), (1150, 190, 8), (1215, 240, 12), (1170, 250, 6), (1235, 310, 8), (1400, 137, 13), (1490, 133, 11), (1545, 85, 12), (1500, 50, 10), (1545, 25, 9), (1340, 160, 8), (1310, 200, 14),
        (1420, 165, 6), (1380, 228, 16), (1345, 255, 10), (1310, 285, 14), (1255, 195, 7), (1130, 320, 14), (1100, 335, 8), (1680, 340, 14), (1575, 380, 8), (1550, 430, 14), (1455, 455, 10), (1615, 415, 5), (1720, 365, 6), (1740, 325, 5), (1395, 465, 8), (1070, 455, 13), (375, 180, 6),
        (455, 30, 8), (1305, 30, 8), (950, 205, 9), (980, 300, 11), (1010, 265, 7), (905, 215, 7), (620, 470, 7), (520, 470, 9), (440, 400, 7), (300, 420, 9))


def curve(P, n=40): P = np.array(P, float); x = np.linspace(P[0, 0], P[-1, 0], n); return x, np.interp(x, *P.T)


def soft(y, n=2):
    for _ in range(n): y = np.concatenate([y[:1], (y[:-2] + 2*y[1:-1] + y[2:])/4, y[-1:]])
    return y


def between(up, lo, x, w): U, V = np.array(up, float).T, np.array(lo, float).T; return soft(np.interp(x, *U)*(1 - w) + np.interp(x, *V)*w, 3)


def motif():
    """One wave of the net, in metres: dashes and dots."""
    Q = []; put = lambda x, y, **k: Q.append(dashes(np.stack([x/PX, (508 - y)/PX], 1), lo=.02, hi=RISE - .02, **k))
    x = np.linspace(-37, 750, 46)
    for w in np.linspace(0, 1, 21): put(x, between(UP1, LO1, x, w), wide=.040, step=.27)
    x = np.linspace(750, 1730, 54)
    for w in np.linspace(0, 1, 21): put(x, between(UP2, LO2, x, w), wide=.040, step=.27)
    for up, lo, x0, x1, n in ((UP3, LO3, 570, 1690, 7), (UP4, LO4, 130, 700, 6)):
        x = np.linspace(x0, x1, 50); k = (x - x0)/(x1 - x0)
        for w in np.linspace(0, 1, n): put(x, between(up, lo, x, w) + 7*np.sin(x/45 + w*11)*np.sin(k*pi), wide=.036, step=.24, fill=.6)
        for g in np.linspace(-.85, .85, 6 if n == 7 else 4):                                 # lines that cross from one edge to the other
            w = g + k*1.1; ok = (w > .02) & (w < .98); y = between(up, lo, x, 0)*(1 - w) + between(up, lo, x, 1)*w
            if ok.sum() > 3: put(x[ok], y[ok] + 5*np.sin(x[ok]/38 + g*9), wide=.034, step=.24, fill=.6)
    D = np.array(DOTS, float); D = np.stack([D[:, 0]/PX, (508 - D[:, 1])/PX, D[:, 2]/PX], 1); return np.concatenate(Q + [dots(D)])


def fascia():
    A, B = corners(LOW), corners(HIGH); inn = corners((HIGH[0] + .55, HIGH[1] - .55, HIGH[2] + .55, HIGH[3] - .55)); z = lambda P, h: np.concatenate([P, np.full((4, 1), h)], 1)
    R = [z(A, Z1), z(B, ZT), z(inn, ZT), z(inn, ZT - .55)]; j = [1, 2, 3, 0]
    for k, (mat, tone) in enumerate((('HeroStone', WHITE), ('HeroStone', WHITE), ('HeroStone', WHITE*.9))):
        Q = np.stack([R[k], R[k][j], R[k + 1][j], R[k + 1]], 1); out = np.array([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)], float); g = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); g /= np.linalg.norm(g, axis=1, keepdims=True); want = {0: out, 1: np.tile((0, 0, 1.), (4, 1)), 2: -out}[k]
        b.quads(Q, np.where((g*want).sum(1, keepdims=True) < 0, -g, g), mat, tone)
    b.quads(R[0][None], [(0, 0, -1.)], 'HeroStone', CREAM*.92); b.quads(R[3][None], [(0, 0, 1.)], 'HeroRoof', ROOF)
    for y in np.linspace(-25.2, 25.2, 19): b.box(HIGH[0] + 1.4, HIGH[1] - 1.4, y - .16, y + .16, ZT - .56, ZT - .22, 'HeroRoof', ROOF*(.72 if abs(y) < 25 else .9))
    for i in range(4):
        f = band(i); L, s0 = FACES[i][4], FACES[i][5]; w = np.array((1.02, 2.03, 3.04, 4.05, 5.06)); n = round(L/1.22); u = np.linspace(0, L, n + 1)[1:-1]
        flat(f, [((0, k - .011), (L, k - .011), (L, k + .011), (0, k + .011)) for k in w], JOINT, o=.003); flat(f, [((k - .01, .0), (k + .01, .0), (k + .01, RISE), (k - .01, RISE)) for k in u], JOINT, o=.003)
        Q = motif(); m = Q[..., 0].mean(1); first = 77.2 - 750/PX - s0                      # where the first wave of the avenue side stands, seen from this side's left end
        for k in range(int(np.floor((-first)/PERIOD)) - 1, int((L - first)/PERIOD) + 2):
            q = Q + np.array([first + k*PERIOD, 0.]); q = q[(q[..., 0].min(1) > .02) & (q[..., 0].max(1) < L - .02)]
            if len(q): flat(f, q, GREY*rnd.uniform(.88, 1.12, (len(q), 1)))


# ---------------------------------------------------------------- the two long sides
YEL, WHT = lambda z: 1.26 + (z - 4.99)/(Z1 - 4.99)*(.565 - 1.26), lambda z: 1.30 + (z - Z0)/(Z1 - Z0)*(.572 - 1.30)
UPW, LOWW = (10.62, 12.32), (6.75, 8.36)                      # the upper and the lower windows


def long(s, cs):
    """s: the side; cs: the middles of its windows."""
    cs = np.array(cs); L0, L1 = cs.min() - 3.3, cs.max() + 3.3; edge = np.array([cs.min() - 3 + 6*k for k in range(len(cs) + 1)])
    for z0, z1, a, c in ((Z0, LOWW[0], .62, .20), (LOWW[1], UPW[0], .46, .18)):              # the walls under the windows lean outwards to the foot
        lean(s, L0, L1, z0, z1, a, c, -.4, 'HeroStone', CREAM); s.box(L0 + .02, L1 - .02, -.3, c + .07, z1 - .02, z1 + .07, 'HeroStone', CREAM*1.05)
        for z in np.arange(z0 + .9, z1 - .3, 1.02): s.box(L0 + .03, L1 - .03, 0., a + (c - a)*(z - z0)/(z1 - z0) + .004, z - .011, z + .011, 'HeroPaint', SEAM)
        lean(s, np.concatenate([cs - .011, cs - 1.21, cs + 1.19]), np.concatenate([cs + .011, cs - 1.19, cs + 1.21]), z0 + .01, z1 - .03, a + .003, c + .003, 0., 'HeroPaint', SEAM)
    for q in (-1, 1): lean(s, cs + q*1.58 - .32, cs + q*1.58 + .32, 4.99, Z1 + .02, 1.26, .563, -.35, 'HeroStone', CREAM*1.03)
    lean(s, edge - .55, edge + .55, Z0 - .02, Z1 + .03, 1.30, .572, -.37, 'HeroStone', WHITE)
    for z in np.arange(5.4, 12.5, .98): e = YEL(z) + .004; s.box(np.concatenate([cs - 1.905, cs + 1.255]), np.concatenate([cs - 1.255, cs + 1.905]), 0., e, z - .011, z + .011, 'HeroPaint', SEAM); s.box(edge - .555, edge + .555, 0., WHT(z - .3) + .004, z - .311, z - .289, 'HeroPaint', JOINT)
    face = .60
    for q in (-1, 1):                                                                        # the wall over the upper windows, cut to a flat gable
        C = np.zeros((len(cs), 8, 3)); u0, u1 = (cs - 1.27, cs + 0.) if q < 0 else (cs + 0., cs + 1.27); za, zc = (11.93, 12.32) if q < 0 else (12.32, 11.93)
        for i, (u, o, z) in enumerate(((u0, face, za), (u1, face, zc), (u1, -.33, zc), (u0, -.33, za), (u0, face, Z1 + .01), (u1, face, Z1 + .01), (u1, -.33, Z1 + .01), (u0, -.33, Z1 + .01))): C[:, i, :2] = s.a + np.outer(u, s.d) + s.n*o; C[:, i, 2] = z
        b.hexa(C, 'HeroStone', CREAM)
    gap = np.concatenate([edge[:-1] + .82, edge[1:] - .82]); s.box(gap - .30, gap + .30, -.3, .12, 12.30, Z1 + .015, 'HeroStone', CREAM*.95)
    # glass
    P = PANES[rnd.integers(0, 4, (len(cs), 2))]
    for (z0, z1), row in ((UPW, 0), (LOWW, 1)):
        s.box(cs - 1.27, cs + 1.27, -.1, .03, z0, z1, 'Glazing', P[:, row], (0, 1, 3, 4, 5)); s.box(gap - .32, gap + .32, -.1, .03, z0, z1, 'Glazing', PANES[rnd.integers(0, 3, len(gap))], (0, 1, 3, 4, 5))
        s.box(cs - .045, cs + .045, -.05, .09, z0, z1, 'HeroPaint', FRAME); s.box(np.concatenate([cs - 1.26, cs + 1.18]), np.concatenate([cs - 1.18, cs + 1.26]), -.05, .08, z0, z1 - (.35 if row == 0 else 0), 'HeroPaint', FRAME); s.box(cs - 1.25, cs + 1.25, -.05, .075, z0 + .07, z0 + .15, 'HeroPaint', FRAME)
        if row: s.box(cs - 1.25, cs + 1.25, -.05, .075, z1 - .08, z1, 'HeroPaint', FRAME)
    # the net runs down over some of the white piers
    for e in edge:
        z = rnd.uniform(Z0 + .15, 6.); high = rnd.uniform(1.4, 3.4); f = lambda u, w, o, e=e: np.concatenate([s.a + np.asarray(u + e)[..., None]*s.d + s.n*(WHT(np.asarray(w)) + o)[..., None], np.asarray(w, float)[..., None]], -1); Q = []
        for k in np.arange(0, high, .11):
            a = rnd.uniform(-.5, 0.); Q.append(dashes([(a, z + k), (min(.5, a + rnd.uniform(.3, .9)), z + k + .02)], .05, .2, .7))
        for _ in range(5): Q.append(dots([(rnd.uniform(-.4, .4), rnd.uniform(Z0 + .4, Z1 - .6), rnd.uniform(.05, .13))]))
        flat(f, np.concatenate(Q), GREY)


def pierced(s, c, o, back, z0, z1, u0, u1):
    """A piece of wall with a six-sided window in it."""
    H = np.array([(c - 2.24, 2.99), (c - 1.40, 2.09), (c + 1.40, 2.09), (c + 2.24, 2.99), (c + 1.36, 3.86), (c - 1.36, 3.86)]); O = np.array([(u0, 2.99), (u0, z0), (u1, z0), (u1, 2.99), (u1, z1), (u0, z1)]); j = [1, 2, 3, 4, 5, 0]
    p = lambda U, q: np.concatenate([s.a + np.outer(U[:, 0], s.d) + s.n*q, U[:, 1:]], 1); n3 = np.array([*s.n, 0.]); mid = np.array([(u0 + u1)/2, (z0 + z1)/2])
    for q, sg in ((o, 1), (back, -1)): b.quads(np.stack([p(O, q), p(O, q)[j], p(H, q)[j], p(H, q)], 1), np.tile(n3*sg, (6, 1)), 'HeroStone', CREAM)
    for U, sg, tone in ((O, 1, CREAM), (H, -1, CREAM*.93)):
        d = U[j] - U; m = np.stack([d[:, 1], -d[:, 0]], 1); m /= np.hypot(*m.T)[:, None]; m = np.where((((U + U[j])/2 - (mid if sg > 0 else np.array([c, 2.98])))*m).sum(1, keepdims=True)*sg < 0, -m, m); b.quads(np.stack([p(U, o), p(U, o)[j], p(U, back)[j], p(U, back)], 1), np.concatenate([np.outer(m[:, 0], s.d), m[:, 1:]], 1), 'HeroStone', tone)
    I = (H - np.array([c, 2.98]))*1.0 + np.array([c, 2.98]); g = o - .42; P = PANES[rnd.integers(0, 3)]; b.quads(np.stack([p(I, g)[[0, 1, 2, 3]], p(I, g)[[3, 4, 5, 0]]]), np.tile(n3, (2, 1)), 'Glazing', P)
    k = H + (np.array([c, 2.98]) - H)*.03; b.bars(p(k, g + .03), p(k, g + .03)[j], .08, .09, 'HeroPaint', FRAME); s.box([c - 1.33, c - .035, c + 1.27], [c - 1.27, c + .035, c + 1.33], g - .03, g + .05, 2.12, 3.84, 'HeroPaint', FRAME)
    r = np.array([c, 2.98]); K = r + (H - r)*np.array([1.09, 1.13]); A = p(H, o + .05); B = p(K, o + .05); b.quads(np.stack([A, A[j], B[j], B], 1), np.tile(n3, (6, 1)), 'HeroPaint', CREAM*1.08); d = K[j] - K; m = np.stack([d[:, 1], -d[:, 0]], 1); m /= np.hypot(*m.T)[:, None]; m = np.where((((K + K[j])/2 - r)*m).sum(1, keepdims=True) < 0, -m, m)
    b.quads(np.stack([B, B[j], p(K, o)[j], p(K, o)], 1), np.concatenate([np.outer(m[:, 0], s.d), m[:, 1:]], 1), 'HeroPaint', CREAM)


def foot(s, hexes, doors, u0, u1):
    """The wall under the overhang: s is the side's line, the wall stands FY behind it."""
    o, back, z0, z1 = -FY, -FY - .5, PLAT - .3, Z0 + .012; cut = sorted([(c - 2.7, c + 2.7, 'h', c) for c in hexes] + [(c - w/2, c + w/2, 'd', c) for c, w in doors]); at = u0
    for a, c, kind, m in cut:
        if a > at + .01: s.box(at, a, back, o, z0, z1, 'HeroStone', CREAM)
        if kind == 'h': pierced(s, m, o, back, z0, z1, a, c)
        else:
            s.box(a, c, back, o, 4.02, z1, 'HeroStone', CREAM); s.box(a, c, back, o - .16, z0, 4.02, 'HeroStone', CREAM*.97); s.box([a, m - .02, c - .07], [a + .07, m + .02, c], o - .17, o - .10, PLAT, 4.02, 'HeroPaint', FRAME*.8); s.box(a, c, o - .17, o - .10, 3.95, 4.02, 'HeroPaint', FRAME*.8); s.box([m - .16, m + .10], [m - .10, m + .16], o - .14, o - .05, 2.85, 3.05, 'HeroMetal', lin('4a4a48'))
        at = c
    s.box(at, u1, back, o, z0, z1, 'HeroStone', CREAM); gaps = [(u0, cut[0][0])] + [(p[1], q[0]) for p, q in zip(cut[:-1], cut[1:])] + [(cut[-1][1], u1)]
    for a, c in gaps:
        if c - a > .5:
            for z in (2.62, 3.34): s.box(a, c, o - .05, o + .004, z - .012, z + .012, 'HeroPaint', SEAM)


# ---------------------------------------------------------------- the ends, the tower behind, the terrace
def ends():
    """South: a white corner, then white piers that carry the band down to the ground, with smooth walls between. North: the wall stands far back under the band, with a porch."""
    e = Side((S, W), (S, E)); L = e.L; tops = LOW[1] - S; q = np.linspace(2.35, L - 2.35, 9)
    lean(e, q - .5, q + .5, FOOT, Z1 + .02, 3.9, tops - .02, -.4, 'HeroStone', WHITE)
    for z in np.arange(1.2, 12.6, .98): s0 = 3.9 + (tops - .02 - 3.9)*(z - FOOT)/(Z1 + .02 - FOOT) + .004; e.box(q - .505, q + .505, -.2, s0, z - .011, z + .011, 'HeroPaint', JOINT)
    e.box(q[:-1] + .3, q[1:] - .3, -.35, 1.5, FOOT, Z1 + .014, 'HeroStone', CREAM)
    for a, c in zip(q[:-1], q[1:]):
        for z in np.arange(1.2, 12.6, .98): e.box(a + .5, c - .5, 1.3, 1.504, z - .011, z + .011, 'HeroPaint', SEAM)
        for u in np.linspace(a + .5, c - .5, 5)[1:-1]: e.box(u - .01, u + .01, 1.3, 1.503, .3, Z1, 'HeroPaint', SEAM)
    for y0, y1 in ((W - .3, W + 2.0), (E - 2.0, E + .3)): b.box(S - .35, S + .01, y0, y1, Z0 + .004, Z1 + .017, 'HeroStone', WHITE)
    # the net on the south corner and on the first pier
    f = lambda u, w, o: np.stack([np.full(np.shape(u), S + .01 + o), W - .35 + np.asarray(u, float), np.asarray(w, float)], -1); Q = []
    for k in range(9): x = np.linspace(0, 1, 14); Q.append(dashes(np.stack([.05 + 2.1*x, 4.35 + k*.22 + (4.6 - k*.05)*x**1.25], 1), .05, .27, .65))
    for k in range(6): x = np.linspace(0, 1, 10); Q.append(dashes(np.stack([1.0 + 1.1*x, 8.6 + k*.3 + 2.1*x], 1), .05, .27, .65))
    Q.append(dots([(rnd.uniform(.3, 2.), rnd.uniform(4.8, 11.5), rnd.uniform(.06, .15)) for _ in range(14)])); flat(f, np.concatenate(Q), GREY)
    g = lambda u, w, o: np.stack([S + np.asarray(u, float), np.full(np.shape(u), W + q[0] - .5 - o), np.asarray(w, float)], -1); Q = []
    for k in range(14): x = np.linspace(0, 1, 12); Q.append(dashes(np.stack([.15 + 3.1*x, 2.0 + .16*k + (1.9 - k*.04)*x + .5*np.sin(x*pi)], 1), .055, .28, .7))
    for k in range(8): x = np.linspace(0, 1, 12); Q.append(dashes(np.stack([.1 + 2.7*x, 9.2 + .28*k + 1.*x**2], 1), .05, .28, .65))
    Q.append(dots([(rnd.uniform(.3, 2.7), rnd.uniform(2., 12.), rnd.uniform(.06, .15)) for _ in range(14)])); flat(g, np.concatenate(Q), GREY)
    # north
    for y0, y1 in ((W - .3, W + 2.0), (E - 2.0, E + .3)): b.box(N - .01, N + .35, y0, y1, Z0 + .004, Z1 + .017, 'HeroStone', WHITE)
    n = Side((N, E), (N, W)); r = np.linspace(4.4, n.L - 2.6, 8); lean(n, r - .45, r + .45, FOOT, Z1 + .02, 1.1, .7, -.4, 'HeroStone', WHITE)
    for a, c in zip(r[:-1], r[1:]):
        for z in np.arange(5.6, 12.6, .98): n.box(a + .45, c - .45, -.2, .004, z - .011, z + .011, 'HeroPaint', SEAM)
    b.box(N - 4.7, N + .2, W + .15, W + 21., 7.94, 10.3, 'HeroStone', CREAM); b.box(N - 4.75, N + .2, W + .1, W + 21.05, 10.29, 10.42, 'HeroStone', CREAM*1.06); b.box(N - 4.7, N + .2, W + .1, W + 21., 3.6, 5.5, 'HeroStone', CREAM); b.box(N - 3.4, N + .2, W + 2.2, W + 20., FOOT, 7.96, 'HeroStone', CREAM*.95)
    for y in np.linspace(W + 4.5, W + 18, 5): b.box(N - 3.44, N - 3.38, y - 1.1, y + 1.1, .5, 3.3, 'Glazing', PANES[0]); b.box(N - 3.46, N - 3.36, y - .04, y + .04, .5, 3.3, 'HeroPaint', FRAME); b.box(N - 3.44, N - 3.38, y - 1.1, y + 1.1, 5.9, 7.5, 'Glazing', PANES[1])


def tower():
    """The white pleated tower and the smooth wall at the south-east corner."""
    b.box(30.6, 39.2, E - 1.2, E + 6.2, FOOT, 17.3, 'HeroStone', CREAM)
    for z in np.arange(1.2, 17., 1.0): b.box(30.596, 36., E + 1., E + 6.204, z - .011, z + .011, 'HeroPaint', SEAM)
    P = []; X0, X1, Y0, Y1 = 36.2, 45.4, E + 1.4, E + 10.6
    for (x0, y0), (x1, y1) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
        d = np.array([x1 - x0, y1 - y0]); l = np.hypot(*d); d = d/l; n = np.array([d[1], -d[0]])
        for a, o in ((0, 0), (.9, 0), (1.15, -.3), (l/2 - .7, -.3), (l/2 - .45, .1), (l/2 + .45, .1), (l/2 + .7, -.3), (l - 1.15, -.3), (l - .9, 0)): P.append(tuple(np.array([x0, y0]) + d*a + n*o))
    b.prism(P, FOOT, 20.6, 'HeroStone', WHITE, top=('HeroRoof', ROOF));
    b.box(X1 - .1, X1 + 1.0, Y0 + 1.6, Y1 - 1.6, FOOT, 14.6, 'HeroStone', CREAM); b.box(X0 + 1.6, X1 - 1.6, Y1 - .1, Y1 + 1.0, FOOT, 14.6, 'HeroStone', CREAM); b.box(X0 + 2.6, X1 - 2.6, Y1 + .98, Y1 + 1.06, 8.6, 13.6, 'HeroMetal', lin('4b3a26'))
    k = np.linspace(X0 + 2.9, X1 - 2.9, 6); b.bars(np.stack([k[:-1], np.full(5, Y1 + 1.08), np.full(5, 8.8)], 1), np.stack([k[1:], np.full(5, Y1 + 1.08), np.full(5, 13.4)], 1), .07, .05, 'HeroMetal', lin('8a6c3c')); b.bars(np.stack([k[1:], np.full(5, Y1 + 1.10), np.full(5, 8.8)], 1), np.stack([k[:-1], np.full(5, Y1 + 1.10), np.full(5, 13.4)], 1), .07, .05, 'HeroMetal', lin('8a6c3c'))


def terrace():
    y = W + FY
    b.box(N - .5, S + .25, y - 1.6, y + .3, FOOT, PLAT, 'HeroStep', STEP*1.25); b.box(N - 1.5, S + .25, W - 3.0, y - 1.5, FOOT, 1.07, 'HeroStep', STEP)
    for x in np.arange(N, S, 2.4): b.box(x - .012, x + .012, W - 3.004, W - 2.9, .1, 1.0, 'HeroPaint', STEP*.7)
    b.box(N - .5, 34., E - FY - .3, E + 1.2, FOOT, PLAT, 'HeroStep', STEP*1.2)
    for u, d in ((69.0, 0),): x = 43.2 - u; b.box(x - .55, x + .55, y - .75, y - .2, PLAT, 3.5, 'HeroPaint', lin('d8d8d2')); [b.box(x - .4 + 0*z, x + .4, y - .78, y - .7, z - .33, z + .33, 'HeroPaint', lin('2e2f30')) for z in (2.4, 3.1)]


def bodies():
    b.box(N, S, W + .3, E - .3, Z0 + .006, Z1 + .3, 'HeroStone', CREAM*.9); b.box(N + .25, S - .1, W + FY + .45, E - FY - .45, FOOT, Z0 + .3, 'HeroStone', CREAM*.9)


SW, SE = Side((-45, W), (45, W)), Side((45, E), (-45, E))


def lay():
    t.dice = np.random.default_rng(118055768); t.STONE = CREAM
    bodies(); fascia(); long(SW, [x + 45 for x in WIN]); long(SE, [45 - x for x in WIN if x < 30])
    v = lambda k: 43.2 - k + 45
    foot(SW, [WIN[k] + 45 for k in (0, 2, 3, 7, 8, 9, 12)], [(v(9.6), 1.9), (v(30.5), 2.1), (v(35.8), 2.4), (v(66.3), 2.1), (v(71.6), 2.3)], N + 45, S + 45)
    foot(SE, [45 - WIN[k] for k in (2, 3, 4, 6, 7, 9, 10, 11)], [(45 - WIN[5], 2.4), (45 - WIN[8], 2.4)], 45 - 31., 45 - N)
    ends(); tower(); terrace()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    r(N, S + 1.5, W + FY, E - FY, FOOT, Z0 + .1); r(N, S, W - 1.2, E + 1.2, Z0, Z1 + .1); r(LOW[0], LOW[1], LOW[2], LOW[3], Z1, 15.8); r(-45.4, 45.4, -27.4, 27.4, 15.7, ZT)
    for y in np.linspace(W + 2.35, E - 2.35, 9): r(S, S + 3.4, y - .5, y + .5, FOOT, Z1)
    r(N - 4.7, N + .1, W + .1, W + 21., 3.6, 10.4); r(N - 3.4, N + .1, W + 2.2, W + 20., FOOT, 3.7); r(30.6, 39.2, E - 2.6, E + 6.2, FOOT, 17.3); r(36.2, 46.2, E + 1.4, E + 11.4, FOOT, 14.6); r(36.4, 45.2, E + 1.6, E + 10.4, 14.5, 20.6)
    r(N - 1.5, S + .25, W - 3., W + FY + .1, FOOT, 1.07); r(N - .5, S + .25, W + FY - 1.6, W + FY + .1, 1., PLAT); r(N - .5, 34., E - FY - .1, E + 1.2, FOOT, PLAT)


def outline(): return [(LOW[0], LOW[2]), (LOW[1], LOW[2]), (LOW[1], 27.), (45.4, 27.), (45.4, 36.2), (36.2, 36.2), (36.2, 31.8), (30.6, 31.8), (30.6, LOW[3]), (LOW[0], LOW[3])]
