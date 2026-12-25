"""Plastered hotels and office blocks of the 1990s: walls painted in bands with thin joints, windows in raised frames, French windows with bellied iron rails, eaves of round tiles.
Built on mason.py and painted.py. Everything is in the axes of the house: x to the right of the front, y to the back, z up. Lines on the ground are walked so that the outside lies to the right."""
import numpy as np
from math import hypot, pi, tau
import mason as m, painted as P, carve as c, bodies
from mason import put

DARK = np.array([.012, .013, .014])
dice = np.random.default_rng(1996)      # own dice


def world(mat, V, N, F, tone, uv=None):
    """Faces given in the axes of the house."""
    V, N = np.asarray(V, float), np.asarray(N, float); N = np.broadcast_to(N, V.shape); k = np.argmax(np.abs(N).max(0)) if uv is None else 0
    uv = np.delete(V, k, 1)/m.TILE if uv is None else uv; put(mat, V*(1, -1, 1), N*(1, -1, 1), F, uv, tone)


def quad(p, n, mat, tone): world(mat, p, n, [[0, 1, 2], [0, 2, 3]], tone)


# --- walls ---------------------------------------------------------------------------------------------------------------------------------------------
def bands(cuts, tones, deep=.012, wide=.018, edge=False):
    """Rows for `front`: cuts are the heights from foot to top, tones the colour between each two; a thin dark joint lies at each cut in between."""
    R = [(0., cuts[0], tones[0])]
    for z, a, b in zip(cuts[1:-1], tones[:-1], tones[1:]): R += [(0., z - wide/2, a*.75), (-deep, z - wide/4, a*.45), (-deep, z + wide/4, a*.45), (0., z + wide/2, b)]
    return R + [(0., cuts[-1], tones[-1])]


def front(a, b, rows, cells=(), **k):
    """A straight wall from a to b with openings. cells: functions made by `window`, `french`, ... each knows its hole and lays what stands in it."""
    P.skin([a, b], rows, {0: [q.hole for q in cells if q.hole]} if cells else None, **k)
    with P.side(a, b):
        for q in cells: q.lay()


class Cell:
    def __init__(s, hole, lay): s.hole, s.lay = hole, lay


def rect(u, w, z0, z1): return [(u - w/2, z0), (u + w/2, z0), (u + w/2, z1), (u - w/2, z1)]


def surround(p, tone, wide=.20, out=.05, deep=.20, foot=False):
    """The raised frame round an opening, its reveal, and the dark sheet behind the window. foot: leave out the lower side."""
    t = np.asarray(tone)*dice.uniform(.95, 1.05); q = m.grow(p, -.003); prof = [(0, -deep - .10), (0, out*.55), (.035, out*.55), (.045, out), (wide - .03, out), (wide, out*.55), (wide + .004, -.03)]
    m.around(q, prof, 0., skip_foot=foot, tone=t, stone=9.); m.flat([tuple(x) for x in m.grow(p, .03)], -deep - .095, 'HeroStone', DARK)
    if foot: u0, u1, z = p[0][0], p[1][0], p[0][1]; put('HeroStone', [(u0, -deep - .1, z), (u1, -deep - .1, z), (u1, .02, z), (u0, .02, z)], np.tile([0, 0, 1.], (4, 1)), [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), t*.6)


def window(u, w, z0, z1, frame, wood, kind, cols=(.5,), rows=(), wide=.20, deep=.20, out=.05, bar=.055, edge=.06, foot=False):
    """A window: hole u - w/2 .. u + w/2, z0 .. z1. frame: colour of the plaster frame, wood: of the sash, kind: rooms of the picture of panes."""
    p = rect(u, w, z0, z1)
    def lay(): surround(p, frame, wide, out, deep, foot); m.window(p, -deep, cols, rows, edge, bar, np.asarray(wood)*dice.uniform(.93, 1.05), kind, .06)
    return Cell(p, lay)


def french(u, w, z0, z1, frame, wood, kind, slab, iron, wide=.20, over=.62, out=.72, high=1.0, **k):
    """A glass door with its balcony. slab: colour of the balcony, over: how far it reaches past the hole on both sides."""
    q = window(u, w, z0, z1, frame, wood, kind, wide=wide, **k)
    def lay(): q.lay(); balcony(u, w + 2*over, z0 + .03, out, slab, iron, high)
    return Cell(q.hole, lay)


def side_view(prof, u0, u1, tone, mat='HeroStone'):
    """A shape seen from the side (d, z), drawn from u0 to u1 and closed at both ends."""
    p = c.closed(prof); n = len(p); q = np.roll(p, -1, 0); t = q - p; l = np.linalg.norm(t, axis=1); nn = np.stack([t[:, 1], -t[:, 0]], 1)/l[:, None]; s = np.cumsum(l) - l; w = u1 - u0; o = dice.random(2)*5
    V = np.stack([np.stack([np.full(n, a), b[:, 0], b[:, 1]], 1) for a, b in ((u0, p), (u1, p), (u1, q), (u0, q))], 1).reshape(-1, 3); UV = np.stack([np.stack([a, b], 1) for a, b in ((0*s, s), (0*s + w, s), (0*s + w, s + l), (0*s, s + l))], 1).reshape(-1, 2) + o
    dim = np.repeat(np.where(nn[:, 1] > .8, .80, 1.), 4)[:, None]; put(mat, V, np.repeat(np.concatenate([np.zeros((n, 1)), nn], 1), 4, 0), m.quads(n), UV/m.TILE, np.asarray(tone)*dim); W, F = c.fill([p])
    for u, s_ in ((u0, -1.), (u1, 1.)): put(mat, np.stack([np.full(len(W), u), W[:, 0], W[:, 1]], 1), np.tile([s_, 0, 0], (len(W), 1)), F, (W + o)/m.TILE, tone)


def balcony(u, w, z, out, tone, iron, high=1.0):
    """A thin slab, thicker at the wall, with a small moulded edge, and a rail of bent bars. z: its top."""
    t = np.asarray(tone)*dice.uniform(.95, 1.04); side_view([(-.03, z - .38), (.08, z - .36), (out - .07, z - .19), (out - .05, z - .13), (out, z - .10), (out, z), (-.03, z)], u - w/2, u + w/2, t)
    a = .055; line = [(u - w/2 + a, 0.), (u - w/2 + a, out - a), (u + w/2 - a, out - a), (u + w/2 - a, 0.)]; bellied(line, z, high, iron)


# --- iron ------------------------------------------------------------------------------------------------------------------------------------------------
BELLY = [(0., 0.), (.018, .10), (.085, .22), (.105, .34), (.080, .48), (.020, .66), (0., .80), (0., 1.)]
def bellied(line, z, high, iron, pitch=.135, r=.0095, mat='HeroPaint', posts=0, soft=False):
    """A rail of upright bars that bulge out like a belly in their lower half, along a line (u, d) in the axes of the wall one stands before; outside is to the left of the way.
    soft: the line stands for a curve, the bars look along its bend. posts: metres between two stouter straight posts."""
    L = np.array(line, float); t = np.diff(L, axis=0); l = np.linalg.norm(t, axis=1); t /= l[:, None]; e = np.stack([-t[:, 1], t[:, 0]], 1); iron = np.asarray(iron); pr = np.array(BELLY); K = len(pr); S, E, T = [], [], []
    if soft:
        run = np.r_[0, np.cumsum(l)]; n = max(2, round(run[-1]/pitch)); s = np.linspace(0, run[-1], n + 1); i = np.clip(np.searchsorted(run, s, side='right') - 1, 0, len(l) - 1); S, E, T = [L[i] + t[i]*(s - run[i])[:, None]], [e[i]], [t[i]]
    else:
        for i in range(len(l)): n = max(1, round(l[i]/pitch)); s = (np.arange(n) + .5)/n; S.append(L[i] + (L[i + 1] - L[i])*s[:, None]); E.append(np.tile(e[i], (n, 1))); T.append(np.tile(t[i], (n, 1)))
    S, E, T = map(np.concatenate, (S, E, T)); n = len(S); w = tau*np.arange(4)/3; rr = r*np.array([1, 1.1, 1.75, 1., 1., 1., 1.05, 1.]); ca, sa = np.cos(w), np.sin(w)
    o = pr[:, 0][None, :, None] + rr[None, :, None]*ca; q = S[:, None, None] + E[:, None, None]*o[..., None] + T[:, None, None]*(rr[None, :, None]*sa)[..., None]; V = np.concatenate([q, np.broadcast_to((z + .06 + (high - .06)*pr[:, 1])[None, :, None, None], (n, K, 4, 1))], -1); N = np.concatenate([E[:, None, None]*ca[None, None, :, None] + T[:, None, None]*sa[None, None, :, None], np.zeros((n, 1, 4, 1))], -1); N = np.broadcast_to(N, (n, K, 4, 3))
    f = m.grid_faces(4, K); put(mat, V.reshape(-1, 3), N.reshape(-1, 3), (f[None] + np.arange(n)[:, None, None]*4*K).reshape(-1, 3), np.zeros((n*K*4, 2)), iron)
    for h, wide in ((high, .020), (.06, .012), (high - .13, .007)): m.tube([(*p, z + h) for p in L], wide, 4, mat, iron)
    for p in L if not soft else L[[0, -1]]: m.tube([(*p, z - .01), (*p, z + high + .03)], .017, 4, mat, iron)
    if posts:
        run = np.r_[0, np.cumsum(l)]
        for s in np.linspace(0, run[-1], max(2, round(run[-1]/posts)) + 1)[1:-1]: i = min(np.searchsorted(run, s, side='right') - 1, len(l) - 1); q = L[i] + t[i]*(s - run[i]); m.tube([(*q, z - .01), (*q, z + high)], .015, 4, mat, iron)


# --- roofs ------------------------------------------------------------------------------------------------------------------------------------------------
def flat_roof(shape, z, top, tone, inner, wide=.35, mat='HeroStone', floor='HeroRoof'):
    """The roof behind a parapet: its flat top, the wall inside it down to the floor at z. shape: the outer line of the top (x, y)."""
    a = c.closed(shape); b = c.inset(a, -wide); P.deck(a, top, tone*.8, mat, holes=[b]); P.skin(b[::-1], [(0, z, tone*.8), (0, top, tone*.8)], closed=True, mat=mat, step=4., high=9.); P.deck(c.inset(b, .02), z, inner, floor)


def round_tiles(a, b, out0, z0, out1, z1, tone, pitch=.23, rows=None, r=.085, mat='HeroRoof'):
    """An eave of half-round clay tiles along the wall from a to b: its lower edge lies out0 before the wall at z0, its upper edge out1 at z1. Under the tiles lies a closed sheet."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); t = (b - a)/L; e = np.array([t[1], -t[0]]); S = hypot(out1 - out0, z1 - z0); up = np.array([(out1 - out0)/S, (z1 - z0)/S]); nn = np.array([up[1], -up[0]]); nn = nn if nn[1] > 0 else -nn
    n = max(1, round(L/pitch)); k = rows or max(1, round(S/.36)); s = (np.arange(n) + .5)*L/n; w = np.linspace(0, pi, 6); h = S/k; tone = np.asarray(tone)
    def at_(s, o, z): return np.concatenate([a + t*s[..., None] + e*o[..., None], z[..., None]], -1)
    sheet = [(0., out0, z0), (L, out0, z0), (L, out1, z1), (0., out1, z1)]; q = np.array(sheet); quad(at_(q[:, 0], q[:, 1], q[:, 2]), (*(e*nn[0]), nn[1]), mat, tone*.45)
    VV, NN, CC = [], [], []
    for j in range(k):
        jit = dice.normal(0, .006, (n, 2)); shade = tone*(1 + dice.normal(0, .10, n)[:, None])*(1 + dice.normal(0, .03, (n, 3))); R = r*(1 + dice.normal(0, .02, n))
        for g, (y, rad, lift) in enumerate(((j*h - .03, 1.06, .012), ((j + 1)*h + .015, .92, -.004))):          # each tile lies on the one below it
            u = s[:, None] + jit[:, :1] + (R[:, None]*rad)*np.cos(w)[None]; v = (R[:, None]*rad)*np.sin(w)[None]*.85 + lift + .012*(k - j > 0); y_ = y + jit[:, 1:]*(j > 0)*2
            VV.append(at_(u, out0 + up[0]*y_ + nn[0]*v, z0 + up[1]*y_ + nn[1]*v)); d = np.cos(w)[None, :, None]*np.array([*t, 0]) + np.sin(w)[None, :, None]*np.array([*(e*nn[0]), nn[1]]); NN.append(np.broadcast_to(d, (n, 6, 3)))
        CC.append(shade)
    lo, hi = np.concatenate(VV[0::2]), np.concatenate(VV[1::2]); nl, C = np.concatenate(NN[0::2]), np.concatenate(CC); M = len(lo); V = np.concatenate([lo, hi], 1).reshape(-1, 3); f = m.grid_faces(6, 2); world(mat, V, np.concatenate([nl, nl], 1).reshape(-1, 3), (f[None] + np.arange(M)[:, None, None]*12).reshape(-1, 3), np.repeat(C, 12, 0), np.zeros((len(V), 2)))
    fan = np.array([[0, i, i + 1] for i in range(1, 5)]); world(mat, lo.reshape(-1, 3), np.array([*(-e*up[0]*0 + e), 0.]), (fan[None] + np.arange(M)[:, None, None]*6).reshape(-1, 3), np.repeat(C*.35, 6, 0), np.zeros((M*6, 2)))


def box(x0, x1, y0, y1, z0, z1, tone, mat='HeroStone', **k): bodies.box(x0, x1, y0, y1, z0, z1, mat, tone, **k)
