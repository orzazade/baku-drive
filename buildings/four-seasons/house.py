"""The Four Seasons Hotel. x runs along the avenue front, y to the back, z up from the pavement, metres.
Sizes come from solved photographs (README.md). Walls are laid in local axes: u to the right seen from outside, d out of the wall, z up."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, radians, degrees, hypot
from contextlib import contextmanager
import mason as m, finestone as fs, carve as c, clipped
from mason import at, put, box, boxes, rect, arch

dice = np.random.default_rng(2012)
SAND = np.array([.800, .655, .440])                                  # the stone, before the picture darkens it
m.TONES = np.array([SAND*k for k in ((1., 1., 1.), (.93, .925, .90), (.965, .975, .99), (1.045, 1.04, 1.02), (.88, .87, .85))]); m.TRIM = SAND*(1.01, 1.005, .985); m.MORTAR = SAND*.5
DARK, IRON, COPPER, LEAD = np.array([.030, .026, .022]), np.array([.022, .022, .024]), np.array([.235, .455, .355]), np.array([.30, .30, .29])
BROWN = np.array([.085, .050, .032])

# --- the plan ------------------------------------------------------------------------------------------------------------------------------------
MID = -.70                                                            # the axis of the south front
T1, T2, T3 = (-40.67, -16.53), (-40.67, 2*MID + 16.53), (13.97, -16.53)  # the round corner towers
R, RL = 4.45, 5.25                                                    # their radius above and at street level
P = .45                                                               # how far a bay stands before the wall
YF, XS, YW, XE = T1[1] - 4.69, T1[0] - 4.95, T2[1] + 4.69, T3[0] + 4.69   # the flat walls between the bays: avenue, south, west, side of the gap
B = 4.57                                                              # from the middle of a tower to where the flat wall begins
GAPY, WX0, WX1, WY = 14.5, 27.70, 47.20, -21.95                         # end of the gap; the north wing
OUT = 1.08                                                            # how far the ground floor stands before the walls above it

# heights
Z = dict(plinth=1.95, imp0=5.75, spring=6.50, chan=9.35, corn=11.0, terr=11.86, rail1=12.80, r2=15.95, led=18.75, r3=19.30, r4=22.15, r5=25.22, r6=28.30, ring=31.0, ringt=31.55, rail3=32.45, corn8=33.92, roof=34.62, par=35.50)
DEEP = -3.2

# windows of the rows, foot and head: (foot, head, round head)
ROWS = [(12.10, 14.83, 0), (15.98, 18.16, 1), (19.34, 21.27, 0), (22.18, 24.33, 0), (25.25, 27.39, 0), (28.33, 30.45, 1)]


# --- small tools -----------------------------------------------------------------------------------------------------------------------------------
def look_to(x, y, deg):
    """Local axes of a wall at (x, y) that looks to the direction `deg` (0 is +x, 90 is +y)."""
    return at(x, y, (deg + 90)/90)


@contextmanager
def drum(centre, r, start):
    """Flat work bent round an upright line. u = 0 lies at the direction `start` (degrees), u grows against the clock seen from above."""
    def f(p, n):
        a = radians(start) + p[:, 0]/r; e = np.stack([np.cos(a), np.sin(a)], 1); t = np.stack([-e[:, 1], e[:, 0]], 1)
        q = np.array(centre) + e*(r + p[:, 1:2]); return np.concatenate([q, p[:, 2:]], 1), np.concatenate([t*n[:, :1] + e*n[:, 1:2], n[:, 2:]], 1)
    old, m.warp = m.warp, f
    try: yield
    finally: m.warp = old


def quad(p, n, mat='HeroStone', tone=None):
    p = np.array(p, float); t = m.TRIM if tone is None else tone; k = np.argmax(np.abs(n)); uv = np.delete(p, k, 1)
    put(mat, p, np.tile(np.asarray(n, float), (4, 1)), [[0, 1, 2], [0, 2, 3]], uv/m.TILE, t)


def poly(pts, z, up=True, mat='HeroStone', tone=None, holes=()):
    """A level face of any outline (x, y)."""
    V, F = c.fill([c.closed(pts)] + [c.closed(h) for h in holes]); put(mat, np.stack([V[:, 0], -V[:, 1], np.full(len(V), z)], 1), np.tile([0, 0, 1. if up else -1.], (len(V), 1)), F, V/m.TILE, m.TRIM*.8 if tone is None else tone)


def along(pts, prof, closed=True, **k):
    """A profile (out, z) along an outline (x, y) that is walked against the clock."""
    m.moulding([(x, -y) for x, y in pts], prof, closed, **k)


def offset(pts, o): return c.inset(c.closed(pts), o)


def extrude(prof, u0, u1, tone=None, mat='HeroStone'):
    """A side view (d, z) drawn from u0 to u1, closed at both ends."""
    p = c.closed(prof); p = p if m.area([tuple(q) for q in p]) > 0 else p[::-1]; n = len(p); q = np.roll(p, -1, 0); t = q - p; l = np.linalg.norm(t, axis=1); nn = np.stack([t[:, 1], -t[:, 0]], 1)/l[:, None]; tone = m.trim(1)[0] if tone is None else tone; o = dice.random(2)*5
    V = np.stack([np.stack([np.full(n, a), b[:, 0], b[:, 1]], 1) for a, b in ((u0, p), (u1, p), (u1, q), (u0, q))], 1).reshape(-1, 3); s = np.cumsum(l) - l; w = abs(u1 - u0)
    UV = np.stack([np.stack([a, b], 1) for a, b in ((0*s, s), (0*s + w, s), (0*s + w, s + l), (0*s, s + l))], 1).reshape(-1, 2) + o
    put(mat, V, np.repeat(np.concatenate([np.zeros((n, 1)), nn], 1), 4, 0), m.quads(n), UV/m.TILE, tone)
    W, F = c.fill([p])
    for u, s_ in ((u0, -1.), (u1, 1.)): put(mat, np.stack([np.full(len(W), u), W[:, 0], W[:, 1]], 1), np.tile([s_, 0, 0], (len(W), 1)), F, (W + o)/m.TILE, tone)


def revolve(x, y, prof, n=48, mat='HeroStone', tone=None):
    m.turned(x, -y, prof, n, False, mat, m.TRIM if tone is None else tone)


def even(n, u, z, rng):
    """Smooth sawn stone, nearly even; now and then a darker or paler piece."""
    return m.tones(n, .1, .022), rng.normal(0, .0012, n)


def stones(u0, u1, z0, z1, holes=(), seed=1, ends=(1, 1), coarse=False, zs=None, drips=()):
    """ends: 1 where the wall ends at an outer corner, -1 at an inner one."""
    k = dict(look=even, seed=seed, holes=holes, drips=drips, core=(.04*ends[0], .04*ends[1]))
    if coarse or m.warp is not None:                                   # the photographs show grooves that run through and no upright joint in them
        old = fs.joints; fs.joints = lambda p, box_, hs, line: old(p, (box_[0] if box_[0] < u0 + 1e-6 else 1e9, box_[1] if box_[1] > u1 - 1e-6 else 1e9, *box_[2:]), hs, line); k['look'] = lambda n, u, z, rng: (even(n, u, z, rng)[0], np.zeros(n))      # one face, or the stones would show a crack
        try: _lay(u0, u1, z0, z1, zs, coarse, k)
        finally: fs.joints = old
    else: _lay(u0, u1, z0, z1, zs, coarse, k)


def _lay(u0, u1, z0, z1, zs, coarse, k):
    if coarse: fs.wall(u0, u1, z0, z1, zs=zs, length=(2.2, 4.2) if m.warp is None else (.28, .40), bevel=.020 if m.warp is None else .016, sink=.022, **k)
    else: fs.wall(u0, u1, z0, z1, zs=zs, length=(1.9, 3.3) if m.warp is None else (.28, .40), low=.40, high=.50, bevel=.0035, sink=.005, **k)


def round_core(u0, u1, z0, z1, holes, d=-.045):
    """The plain sheet behind the stones of a round wall, in narrow strips that follow the curve."""
    n = max(1, round((u1 - u0)/.36)); us = np.linspace(u0, u1, n + 1); H = [[tuple(q) for q in m.grow([tuple(map(float, q)) for q in h], .002)] for h in holes]
    for a, b in zip(us[:-1], us[1:]):
        ps = [[(a, z0), (b, z0), (b, z1), (a, z1)]]
        for h in H:
            x = [q[0] for q in h]
            if min(x) < b and max(x) > a: ps = m.outside(ps, h)
        for p in ps:
            p = fs.tidy(p)
            if len(p) > 2 and m.area([tuple(q) for q in p]) > 1e-5: m.flat([tuple(q) for q in p], d, 'HeroStone', fs.CORE)


def courses(z0, z1, h): return np.linspace(z0, z1, max(1, round((z1 - z0)/h)) + 1)
RUST = courses(Z['terr'] - .1, Z['led'] + .1, .395)
CHAN = courses(Z['spring'], Z['chan'], .475)


def grooves(u0, u1, centres, r, ends=(1, 1), seed=1, bevel=.020, sink=.024):
    """The wall between the springing and the ledge: level grooves that bend down to the edge of each arch, one wedge for each row (photographs of 2012 and 2019). Nothing stands proud."""
    z = CHAN - CHAN[0]; h = z[1]; rng = np.random.default_rng(seed); P, REAL, OWN = [], [], []; tone = 0; arcs = []
    r = np.broadcast_to(r, (len(centres),))
    for c_, q in sorted(zip(centres, r)):
        n = min(len(z) - 1, max(3, round((q + .62)/h))); ro = z[n]/sin(radians(82.)); a = [degrees(np.arcsin(v/ro)) for v in z[:n + 1]]; near_ = min([abs(c_ - o)/2 for o in centres if o != c_] + [c_ - u0 - .05, u1 - c_ - .05]); arcs.append((c_, q, n, ro, a, near_))
    def add(p, real): P.append(np.array(p, float)); REAL.append(np.array(real)); OWN.append(tone)
    for i in range(len(z) - 1):
        cut = [(u0, u0)] + [x for c_, q, n, ro, a, far in arcs if i < n for s_ in (-1, 1) for x in ((c_ + s_*min(far, ro*cos(radians(a[i]))), c_ + s_*min(far, ro*cos(radians(a[i + 1])))),)] + [(u1, u1)]
        za, zb = CHAN[i], CHAN[i + 1]
        for (a0, a1), (b0, b1) in zip(cut[::2], cut[1::2]):
            if max(b0 - a0, b1 - a1) < .02: continue
            k = max(1, round(max(b0 - a0, b1 - a1)/(.45 if m.warp is not None else 1.8)))
            for j in range(k):
                if j % (3 if m.warp is not None else 1) == 0: tone += 1
                s, t = j/k, (j + 1)/k; p = fs.near_ends(fs.tidy([(a0 + (b0 - a0)*s, za), (a0 + (b0 - a0)*t, za), (a1 + (b1 - a1)*t, zb), (a1 + (b1 - a1)*s, zb)]), u0, u1); add(p, np.abs(p[:, 1] - np.roll(p[:, 1], -1)) < 1e-6)
    for c_, q, n, ro, a, far in arcs:
        edge = lambda w: q*cos(radians(4.5))/cos(radians(w % 9 - 4.5))          # the arch itself has twenty straight pieces
        at_in = lambda w: (edge(w)*cos(radians(w)), edge(w)*sin(radians(w)))
        steps = [(a[i], a[i + 1]) for i in range(n)] + [(a[n], 180 - a[n])] + [(180 - a[i + 1], 180 - a[i]) for i in range(n)[::-1]]
        for w0, w1 in steps:
            tone += 1; ws = [w0] + [w for w in range(9, 180, 9) if w0 + .4 < w < w1 - .4] + [w1]; o0, o1 = [np.array([np.clip(ro*cos(radians(w)), -far, far), ro*sin(radians(w))]) for w in (w0, w1)]
            for x, y in zip(ws[:-1], ws[1:]):
                p = np.array([at_in(x), o0 + (o1 - o0)*(x - w0)/(w1 - w0), o0 + (o1 - o0)*(y - w0)/(w1 - w0), at_in(y)]) + (c_, CHAN[0]); add(p, [x == w0, abs(o0[1] - o1[1]) < 1e-6, y == w1, False])
    T = m.tones(tone + 1, .1, .022); own = np.array(OWN); fs.stones(P, np.zeros(len(P)), T[own], 0., sink, bevel, 'HeroStone', rng.random((tone + 1, 2))[own]*7, real=REAL, ends=(u0, u1))
    round_core(u0 + .04*ends[0], u1 - .04*ends[1], CHAN[0], CHAN[-1], [arch(c_, q, CHAN[0] - 1., CHAN[0], 20) for c_, q, *_ in arcs])


# --- openings ----------------------------------------------------------------------------------------------------------------------------------------
CLOTH, LOBBY = [8, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 23, 27, 29, 30, 14, 22, 30], [0, 1, 2, 3, 4, 5, 6, 7]
def shape(u, w, z0, z1, rounded): return arch(u, w/2, z0, z1 - w/2, 9) if rounded else rect(u, w, z0, z1)
def glaze(p, deep=.27, cols=(.5,), bars=(.30, .72), kind=CLOTH, frame=.065, sash=.045, wood=None, lip=None):
    """The cut edge of the stone, then frame, bars and glass."""
    q = m.grow(p, -.003)                                               # a hair inside the cut of the stones, so the two never share a plane
    if lip: m.around(q, [(0, -deep - .07), (0, lip), (.11, lip), (.13, -.10)], 0., skip_foot=False, stone=9.)
    else: m.around(q, [(0, -deep - .07), (0, -.002), (.006, -.010)], 0., skip_foot=False, stone=9.)
    m.window(p, -deep, cols, bars, frame, sash, (DARK if wood is None else wood)*dice.uniform(.8, 1.2), kind, .07, False); m.flat([tuple(q) for q in m.grow(p, .03)], -deep - .066, 'HeroStone', fs.CORE)


def iron(u, w, out, z, h=.93, back=0.):
    """A balcony rail of bent iron: bars and pairs of curls."""
    for a, b, d0, d1 in ((u - w/2, u + w/2, out, out), (u - w/2, u - w/2, -back, out), (u + w/2, u + w/2, -back, out)):
        L = hypot(b - a, d1 - d0); n = max(1, round(L/(.33 if z < 17 else .52))); t = np.array([b - a, d1 - d0])/L
        for q, r in ((h, .024), (h - .13, .010), (.09, .012)): m.tube([(a, d0, z + q), (b, d1, z + q)], r, 4, 'HeroPaint', IRON)
        for i in range(n + 1): s = L*i/n; m.tube([(a + t[0]*s, d0 + t[1]*s, z + .0), (a + t[0]*s, d0 + t[1]*s, z + h)], .011, 3, 'HeroPaint', IRON)
        for i in range(n):
            for e in (-1, 1):
                q = c.curl((L*(i + .5)/n + e*.045, z + .45 + e*.17), .088, 90 if e > 0 else 270, 1.1, 7 if z < 17 else 5, e); m.tube([(a + t[0]*s, d0 + t[1]*s, x) for s, x in q], .009, 3, 'HeroPaint', IRON)


def bracket(u, z, out=.58, h=.52, w=.20, back=.02):
    """A scroll that carries a balcony; z is its top."""
    q = [(-back - .012, z - h), (.10, z - h), (.17, z - h*.88), (.18, z - h*.66), (.27, z - h*.50), (.46*out/.58, z - h*.40), (out - .02, z - h*.32), (out, z - h*.18), (out, z - .03), (-back - .012, z - .03)]
    extrude(q, u - w/2, u + w/2); box(u - w/2 - .03, u + w/2 + .03, -back, out + .03, z - .06, z, bevel=.008)


def balcony(u, z, w=2.30, out=.84, rail=1.94, carry=.66, back=.02):
    """A slab with a moulded edge on two scrolls, and its iron rail. z: top of the slab. back: how far it runs into the wall (more on the round towers)."""
    a, b, e = u - w/2 + .16, u + w/2 - .16, out - .16
    m.moulding([(a, -back), (a, e), (b, e), (b, -back)], [(.0, z - .40), (.0, z - .31), (.045, z - .30), (.06, z - .20), (.12, z - .11), (.16, z - .10), (.16, z), (.10, z + .004)], caps=False, stone=9.)
    quad([(a - .11, -back, z + .004), (b + .11, -back, z + .004), (b + .11, e + .11, z + .004), (a - .11, e + .11, z + .004)], (0, 0, 1), tone=m.TRIM*.7); quad([(a, -back, z - .40), (b, -back, z - .40), (b, e, z - .40), (a, e, z - .40)], (0, 0, -1), tone=m.TRIM*.8)
    for s in (-1, 1): bracket(u + s*carry, z - .40, out - .24, back=back)
    iron(u, rail, out - .12, z, back=back)


BAL = [(.055, 0), (.055, .06), (.034, .10), (.066, .26), (.070, .36), (.046, .52), (.030, .66), (.034, .76), (.052, .82), (.034, .87), (.055, .93), (.055, 1.)]
def balusters(u0, u1, d, z0, z1, pitch=.225, n=8):
    low = z0 < 11.9; n = 7 if low else 6; prof = BAL if low else [BAL[i] for i in (0, 1, 2, 4, 6, 8, 9, 10, 11)]      # simpler where nobody comes near
    k = max(1, round((u1 - u0)/pitch)); us = u0 + (np.arange(k) + .5)*(u1 - u0)/k; m.turned(us, d, [(r, z0 + q*(z1 - z0)) for r, q in prof], n, False, 'HeroStone', None)


def stone_rail(u, z, w=1.86, out=.34):
    """The low balustrade before the windows of the third row."""
    m.moulding([(u - w/2, -.02), (u - w/2, out), (u + w/2, out), (u + w/2, -.02)], [(.0, z - .28), (.04, z - .20), (.04, z)], caps=False, stone=9.); quad([(u - w/2, -.02, z - .28), (u + w/2, -.02, z - .28), (u + w/2, out, z - .28), (u - w/2, out, z - .28)], (0, 0, -1)); quad([(u - w/2 - .04, -.02, z), (u + w/2 + .04, -.02, z), (u + w/2 + .04, out + .04, z), (u - w/2 - .04, out + .04, z)], (0, 0, 1), tone=m.TRIM*.7)
    for s in (-1, 1): box(u + s*(w/2 - .11) - .11, u + s*(w/2 - .11) + .11, -.01, out - .01, z - .002, z + .72)
    balusters(u - w/2 + .24, u + w/2 - .24, out - .13, z - .002, z + .72, .20); box(u - w/2 - .03, u + w/2 + .03, -.01, out + .04, z + .715, z + .86)


# --- fronts of the main house ------------------------------------------------------------------------------------------------------------------------------
class Side:
    """One straight side: where it starts, which way it looks, how long it is; bays (a, b, narrow window left, right) that stand forward; windows (u, kind)."""
    def __init__(s, x, y, deg, long, bays, wins, seed): s.x, s.y, s.deg, s.long, s.bays, s.wins, s.seed = x, y, deg, long, bays, wins, seed; a = radians(deg); s.e = np.array([-sin(a), cos(a)]); s.n = np.array([cos(a), sin(a)])
    def corners(s): return ([(-1.56, 1.56, -.5)] if s in (front, south, east) else []) + ([(s.long, 0, .5)] if s in (front, south, west) else [])      # the slanted pieces that lead to the round towers
    def frame(s, d=0.): p = np.array([s.x, s.y]) + s.n*d; return look_to(p[0], p[1], s.deg)
    def point(s, u, d=0.): return tuple(np.array([s.x, s.y]) + s.e*u + s.n*d)
    def line(s, all_bays=True):
        q = [s.point(0)]
        for a, b, *_ in s.bays:
            if all_bays or b - a > 4: q += [s.point(a - P), s.point(a, P), s.point(b, P), s.point(b + P)]
        return q + [s.point(s.long)]


SLANT = 1.56*sqrt(2)
def bay(u): return (u - 1.10, u + 1.10, 1, 1)
front = Side(T1[0] + B, YF, -90, T3[0] - T1[0] - 2*B, [], [], 100)
_f = lambda x: x - front.x
front.bays = [bay(_f(x)) for x in (-33.26, -28.27, -23.29)] + [(_f(-19.98), _f(-6.70), 1, 1)] + [bay(_f(x)) for x in (-3.41, 1.56, 6.55)]
front.wins = [(_f(x), 'M') for x in (-33.26, -28.27, -23.29, -17.17, -13.34, -9.51, -3.41, 1.56, 6.55)]
south = Side(XS, T2[1] - B, 180, T2[1] - T1[1] - 2*B, [], [], 200); _c = south.long/2
south.bays = [bay(_c - 8.37), (_c - 5.15, _c + 5.15, 0, 0), bay(_c + 8.37)]
south.wins = [(_c + s*k, w) for k, w in ((8.37, 'M'), (3.85, 'M'), (1.87, 'S')) for s in (-1, 1)] + [(_c, 'B')]
WE = 36.60
west = Side(WE, YW, 90, WE - T2[0] - B, [], [], 300); _w = lambda x: WE - x
west.bays = [bay(_w(x)) for x in (32.35, 27.32, 22.29, 17.27, 12.25, 7.24, 2.21, -2.76)] + [(_w(-6.20), _w(-19.70), 1, 1)] + [bay(_w(x)) for x in (-22.87, -27.86, -32.87)]
west.wins = [(_w(x), 'M') for x in (32.35, 27.32, 22.29, 17.27, 12.25, 7.24, 2.21, -2.76, -8.75, -12.95, -17.15, -22.87, -27.86, -32.87)] + [(_w(35.25), 'S')]; WALL = (_w(-8.75), _w(-12.95), _w(-17.15))
east = Side(XE, T3[1] + B, 0, GAPY - T3[1] - B, [bay(2.75 + 4.98*i) for i in range(5)], [(2.75 + 4.98*i, 'M') for i in range(5)], 400)
gap = Side(XE, GAPY, -90, WX0 - XE, [], [((WX0 - XE)/2, 'M')], 500)

ARCS = {1: (T1, 136.4, 313.6), 2: (T2, 46.4, 223.6), 3: (T3, -133.6, 43.6)}      # towers: middle, first and last direction of the round wall


def arc(centre, r, a, b, step=5.):
    n = max(2, round((b - a)/step)); return [(centre[0] + r*cos(radians(w)), centre[1] + r*sin(radians(w))) for w in np.linspace(a, b, n + 1)]


def long_ends(q):
    """A curve whose first and last piece are three times as long, so that a deep moulding does not fold over itself in the corner next to it."""
    return q[:1] + q[3:-3] + q[-1:]


def outline(bays=True, r=R):
    """The walls above the terrace, against the clock."""
    q = []
    for part in (1, front, 3, east, gap, 'end', west, 2, south):
        if part == 'end': q += [(WX0 + 2., GAPY), (WE - .01, GAPY), (WE, YW)][0:2]
        elif isinstance(part, int): q += long_ends(arc(ARCS[part][0], r, *ARCS[part][1:]))
        else: q += part.line(bays)
    out = [q[0]]
    for p in q[1:]:
        if hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-4: out.append(p)
    return out


def holes_of(s, a, b, z0, z1, shift=0., pad=0.):
    """Openings of a side between a and b, and their kind, for the rows whose windows lie between z0 and z1."""
    out = []
    for i, (f, h, round_) in enumerate(ROWS):
        if f < z0 or f > z1: continue
        for u, kind in s.wins:
            if a < u < b:
                if kind == 'M': out.append((i, u + shift, kind, shape(u + shift, 1.34, f, h, round_)))
                elif kind == 'S': g = f + (.75 if i > 0 else .35)*(1 if i != 2 else .4); out.append((i, u + shift, kind, shape(u + shift, .78, g, h - .05, round_)))
                elif kind == 'B': out.append((i, u + shift, kind, shape(u + shift, 1.30, f + .05, h - .02, round_)))
    return out


def fill(i, u, kind, p, z):
    """What stands in one opening of a straight front."""
    if kind == 'B':                                                    # a blind field, a hand deep
        m.around(m.grow(p, -.003), [(0, -.12), (0, -.002), (.006, -.010)], 0., skip_foot=False, stone=9.); m.flat([tuple(q) for q in m.grow(p, .02)], -.115); return
    glaze(p, .27, (.5,), (.52,) if kind == 'S' else (.30, .72))
    f = ROWS[i][0]
    if kind == 'S': q = np.array(p); box(u - .48, u + .48, -.02, .07, q[:, 1].min() - .12, q[:, 1].min() - .004); return
    if i in (1, 3, 4, 5): balcony(u, f - .02)
    if i == 2: stone_rail(u, f - .02)


def narrow(length):
    """Rows of narrow windows in the slanted side of a bay."""
    out = []
    for i, (f, h, round_) in enumerate(ROWS): out.append((i, shape(length/2, .40, f + (.25 if i else .2), h - .03, round_)))
    return out


ZU0, ZU1 = Z['terr'] - .12, Z['ring'] + .20
def wall_piece(u0, u1, seed, ends, holes=()):
    """One flat piece from the terrace to the ring: grooved stone below the string course, smooth above."""
    led = Z['led'] + .15; zs = np.concatenate([RUST[RUST < led - .1], [led]])
    stones(u0, u1, ZU0, led, [h for h in holes if np.array(h)[:, 1].max() < led], seed, ends, True, zs); stones(u0, u1, led, ZU1, [h for h in holes if np.array(h)[:, 1].min() > led - .01], seed + 1, ends, zs=courses(led, ZU1, .47))


def side_walls(s):
    """Walls, bays and windows of one side from the terrace to the third balcony."""
    marks, u = [], 0.
    for a, b, l, r in s.bays: marks += [('flat', u, a - P), ('left', a - P, l), ('face', a, b), ('right', b, r)]; u = b + P
    marks.append(('flat', u, s.long)); k = s.seed; slant = P*sqrt(2)
    with s.frame():
        for x, y_, t in s.corners():
            with at(x, y_, t): wall_piece(0, SLANT, k + 3 + int(t*2), (-1, 1) if t < 0 else (1, -1))
        for i, (what, a, b) in enumerate(marks):
            k += 7
            if what == 'flat':
                if b - a < .02: continue
                H = holes_of(s, a, b, 0, 99); wall_piece(a, b, k, (-1 if i else 1, -1 if i < len(marks) - 1 else 1), [h[3] for h in H]); [fill(j, u, kind, p, 0) for j, u, kind, p in H]
            elif what == 'face':
                with at(0, -P):
                    H = holes_of(s, a, b, 0, 99); wall_piece(a, b, k, (1, 1), [h[3] for h in H]); [fill(j, u, kind, p, 0) for j, u, kind, p in H]
                    for u, kind in s.wins:
                        if kind == 'M' and a < u < b: [bracket(u + e*.62, Z['ring'] + .03, .74, .56, .22) for e in (-1, 1)]
                    if b - a > 4 and any(w == 'B' for _, w in s.wins): stone_rail((a + b)/2, ROWS[2][0] - .02)
            else:
                with at(a, 0 if what == 'left' else -P, -.5 if what == 'left' else .5):
                    H = [p for _, p in narrow(slant)] if b else []; wall_piece(0, slant, k, (-1, 1) if what == 'left' else (1, -1), H)
                    for p in H: glaze(p, .16, (), (.33, .66), frame=.05)


def tower_walls(k):
    """The round wall of a tower above the terrace, its windows on flat frames, thin flat piers between."""
    centre, a, b = ARCS[k]; long = radians(b - a)*R; mids = [radians(w)*R for w in (29.6, 88.6, 147.6)]; led = Z['led'] + .15; low = .20
    shapes = [[(i, shape(0, 1.30, f, h, i in (2, 3, 4, 5))) for i, (f, h, _) in enumerate(ROWS)] for _ in mids]
    with drum(centre, R + low, a): q = (R + low)/R; H = [[(x + u*q, z) for x, z in p] for u in mids for i, p in shapes[0] if i < 2]; stones(0, long*q, ZU0, led, H, 900 + k*20, (1, 1), True, np.concatenate([RUST[RUST < led - .1], [led]])); round_core(0, long*q, ZU0, led, H)
    with drum(centre, R, a): H = [[(x + u, z) for x, z in p] for u in mids for i, p in shapes[0] if i > 1]; stones(-.08, long + .08, led, ZU1, H, 901 + k*20, zs=courses(led, ZU1, .47)); round_core(-.08, long + .08, led, ZU1, H)      # a hand into the slanted wall, so no crack stays between them
    m.turned(centre[0], -centre[1], [(R - .45, ZU0), (R - .45, ZU1)], 48, False, 'HeroStone', fs.CORE)
    for w in (29.6, 88.6, 147.6):
        for i, p in shapes[0]:
            r = R + (low if i < 2 else 0.); e = radians(a + w)
            with look_to(centre[0] + r*cos(e), centre[1] + r*sin(e), a + w):
                glaze(p, .30, lip=.025)
                if i in (1, 3, 4, 5): balcony(0, ROWS[i][0] - .02, back=.24)
        e = radians(a + w)
        with look_to(centre[0] + R*cos(e), centre[1] + R*sin(e), a + w): [bracket(s*.62, Z['ring'] + .03, .84, .56, .22, .12) for s in (-1, 1)]
    for w in (59.1, 118.1):                                              # flat piers
        e = radians(a + w)
        for r, z0, z1 in ((R + low, ZU0, Z['led'] - .3), (R, Z['led'], Z['ring'] - .55)):
            with look_to(centre[0] + r*cos(e), centre[1] + r*sin(e), a + w): box(-.52, .52, -.25, .055, z0, z1, bevel=.006); box(-.56, .56, -.25, .085, z1 - .02, z1 + .10)


def ledge(o, z0, z1, extra=0.):
    """A strong moulding: small steps, a hollow, a hanging plate, a wave on top."""
    h = z1 - z0; return [(0, z0), (.07, z0), (.07, z0 + .10*h), (.13, z0 + .14*h), (.17, z0 + .26*h), (.30*o, z0 + .34*h), (.46*o, z0 + .47*h), (.52*o, z0 + .50*h), (.80*o, z0 + .51*h), (.80*o, z0 + .68*h), (.86*o, z0 + .71*h), (.95*o, z0 + .84*h), (o, z0 + .88*h), (o, z1), (o - .10, z1 + .01)]


def parapet(pts, z0, h, groups, wide=.24, pitch=.23, corners=22.):
    """A balustrade along an outline (its middle line): plinth, rail and between them balusters in `groups` (a list of points (x, y, half width)); elsewhere thin solid stone with a sunk field."""
    e = wide/2; loop = lambda o, a, b: [(-o, a), (o, a), (o, b), (-o, b), (-o, a + .001)]
    along(pts, [(-e, z0 - .02), (e, z0 - .02), (e, z0 + .13), (-e, z0 + .13), (-e, z0 - .02)], stone=3.); along(pts, [(-e - .03, z0 + h - .15), (e + .03, z0 + h - .15), (e + .05, z0 + h - .10), (e + .05, z0 + h), (-e - .05, z0 + h), (-e - .05, z0 + h - .15), (-e - .03, z0 + h - .15)], stone=3.)
    p = np.array(pts, float); q = np.roll(p, -1, 0); L = np.linalg.norm(q - p, axis=1); G = [(np.array(g[:2]), g[2]) for g in groups]; za, zb = z0 + .128, z0 + h - .148
    # joined runs: pieces that turn by less than `corners` degrees belong together, so that groups run round the towers
    for a, b, l in zip(p, q, L):
        t = (b - a)/l; deg = degrees(atan2(t[1], t[0])) - 90; spans = []
        for g, w in G:
            s = (g - a)@t; d = abs((g - a)@np.array([t[1], -t[0]]))
            if d < 1.0 and -w < s < l + w: spans.append((max(0, s - w), min(l, s + w)))
        with look_to(a[0], a[1], deg):
            u = 0.
            for s0, s1 in sorted(spans) + [(l, l)]:
                s0 = max(s0, u)
                if s0 - u > .02:
                    box(u, s0, -.075, .075, za, zb, bevel=0)
                    if s0 - u > .7:
                        for f in (-1, 1): box(u + .12, s0 - .12, min(f*.07, f*.095), max(f*.07, f*.095), za + .10, za + .13, bevel=0); box(u + .12, s0 - .12, min(f*.07, f*.095), max(f*.07, f*.095), zb - .13, zb - .10, bevel=0)
                    for x in (u, s0):
                        if .001 < x < l - .001: box(x - .13, x + .13, -.115, .115, za, zb, bevel=.006)
                if s1 - s0 > .12: balusters(s0 + (.13 if s0 > .001 else 0), s1 - (.13 if s1 < l - .001 else 0), 0., za, zb, pitch)
                u = max(u, s1)


def tower_groups(k, r, w=1.55, at_=(29.6, 88.6, 147.6)):
    centre, a, _ = ARCS[k]; out = []
    for x in at_:
        for d in np.arange(-degrees(w/r), degrees(w/r) + 1, 5.): e = radians(a + x + d); out.append((centre[0] + r*cos(e), centre[1] + r*sin(e), .28))
    return out


def rings():
    """The string course, the round balconies on the towers, the long third balcony, the upper wall and its cornice."""
    U = outline(); along(U, [(0, Z['led'] - .06), (.05, Z['led'] - .06), (.05, Z['led'] + .02), (.12, Z['led'] + .12), (.26, Z['led'] + .22), (.29, Z['led'] + .24), (.29, Z['led'] + .36), (0, Z['led'] + .44)])
    for k in ARCS:                                                      # second balcony, only round the towers
        centre, a, b = ARCS[k]; zf, r = 19.05, R; q = arc(centre, r, a - 4, b + 4); d = 1.34
        along(q, [(0, 18.35), (.24, 18.35), (.26, 18.44), (.34, 18.50), (.52, 18.62), (.74, 18.66), (1.02, 18.67), (1.02, 18.78), (1.12, 18.82), (1.27, 18.94), (d, 18.97), (d, zf), (.02, zf + .01)], closed=False)
        ring = arc(centre, R + d - .22, a - 2.5, b + 2.5); rail_open(ring, zf, .88, tower_groups(k, R + d - .22, 1.75))
    d = 1.10; along(U, ledge(d, Z['ring'], Z['ringt'])); poly(offset(U, d - .10), Z['ringt'] + .01, tone=m.TRIM*.72)
    g = [q for s in (front, south, west, east, gap) for u, k in s.wins if k != 'B' for q in [(*s.point(u, P + d - .24 if s is not gap else d - .24), .80 if k == 'M' else .48)]] + [(*south.point(_c, P + d - .24), 1.6)]
    parapet(offset(U, d - .24), Z['ringt'], .90, g + sum([tower_groups(k, R + d - .24, 1.75) for k in ARCS], []))
    V = outline(False)                                                # row 7 behind it
    zs = courses(Z['ringt'] - .1, Z['corn8'] + .1, .47); f, h = 31.62, 33.40
    for s in (front, south, west, east, gap):
        big = [b for b in s.bays if b[1] - b[0] > 4]; marks, u = [], 0.
        for a, b, *_ in big: marks += [(u, a - P, 0.), (a, b, P)]; u = b + P
        marks.append((u, s.long, 0.)); sl = P*sqrt(2)
        for i, (a, b, d_) in enumerate(marks):
            with s.frame(d_):
                H = [(u, k, rect(u, 1.24 if k == 'M' else .72, f if k == 'M' else f + .5, h)) for u, k in s.wins if a < u < b and k != 'B' and not (s is west and u in WALL)]; stones(a, b, zs[0], zs[-1], [p for *_, p in H], s.seed + 60 + i, ((-1 if d_ == 0 else 1) if i else 1, (-1 if d_ == 0 else 1) if i < len(marks) - 1 else 1), zs=zs)
                for u, k, p in H: glaze(p, .25, (.5,), (.62,))
        for x, y_, t in s.corners():
            with s.frame(), at(x, y_, t): stones(0, SLANT, zs[0], zs[-1], (), s.seed + 90 + int(t*2), (-1, 1) if t < 0 else (1, -1), zs=zs)
        for a, b, *_ in big:
            for x, y_, t in ((a - P, 0, -.5), (b, -P, .5)):
                with s.frame(), at(x, y_, t): stones(0, sl, zs[0], zs[-1], (), s.seed + 80 + int(x), (-1, 1) if t < 0 else (1, -1), zs=zs)
    for k in ARCS:
        centre, a, b = ARCS[k]
        with drum(centre, R, a): stones(0, radians(b - a)*R, zs[0], zs[-1], (q := [rect(radians(w)*R, 1.24, f, h) for w in (29.6, 88.6, 147.6)]), 960 + k, zs=zs); round_core(0, radians(b - a)*R, zs[0], zs[-1], q)
        m.turned(centre[0], -centre[1], [(R - .45, zs[0]), (R - .45, zs[-1])], 48, False, 'HeroStone', fs.CORE)
        for w in (29.6, 88.6, 147.6):
            e = radians(a + w)
            with look_to(centre[0] + R*cos(e), centre[1] + R*sin(e), a + w): glaze(rect(0, 1.24, f, h), .30, (.5,), (.62,), lip=.025)
    along(V, ledge(.55, Z['corn8'], Z['roof'])); poly(offset(V, .45), Z['roof'] + .01, tone=LEAD*1.1)
    # the balustrade on the cornice stops at the towers
    for s in (front, south, west, east, gap):
        q = s.line(False)
        if s is west: q = [s.point(.0)] + q[1:]
        g = [(*s.point(u, P if any(a < u < b and b - a > 4 for a, b, *_ in s.bays) else 0.), 1.02) for u, k in s.wins if k == 'M']
        if s is west: continue
        rail_open([tuple(np.array(p) + s.n*.12) for p in q], Z['roof'] + (.004 if s is gap else 0.), .88, g)
    west_parapet()


def west_parapet():
    """On the west the wall under the roof is plain; each dormer has its own small balustrade."""
    s = west; q = s.line(False); along([tuple(np.array(p) - s.n*.02) for p in q], [(0, Z['roof']), (.04, Z['roof']), (.04, Z['par'] - .14), (.09, Z['par'] - .10), (.09, Z['par']), (-.30, Z['par']), (-.30, Z['roof'])], closed=False)
    for u, k in s.wins:
        if k == 'M' and not _w(-6.2) < u < _w(-19.7):
            with s.frame(.0): box(u - 1.05, u + 1.05, .0, .30, Z['roof'], Z['roof'] + .22); [box(u + e*.92 - .12, u + e*.92 + .12, .02, .28, Z['roof'] + .21, Z['par'] + .02) for e in (-1, 1)]; balusters(u - .80, u + .80, .16, Z['roof'] + .21, Z['par'] - .02, .2); box(u - 1.08, u + 1.08, -.02, .34, Z['par'] - .02, Z['par'] + .12)


def rail_open(pts, z0, h, groups):
    """A balustrade along an open line, with a post at both ends."""
    e = .12; caps = dict(closed=False, stone=3.)
    along(pts, [(-e, z0 - .02), (e, z0 - .02), (e, z0 + .13), (-e, z0 + .13), (-e, z0 - .02)], **caps); along(pts, [(-e - .05, z0 + h - .15), (e + .05, z0 + h - .15), (e + .05, z0 + h), (-e - .05, z0 + h), (-e - .05, z0 + h - .15)], **caps)
    p = np.array(pts, float); za, zb = z0 + .128, z0 + h - .148
    for a, b in zip(p[:-1], p[1:]):
        l = np.linalg.norm(b - a); t = (b - a)/l; spans = []
        for g in groups:
            s = (np.array(g[:2]) - a)@t; d = abs((np.array(g[:2]) - a)@np.array([t[1], -t[0]]))
            if d < 1. and -g[2] < s < l + g[2]: spans.append((max(0, s - g[2]), min(l, s + g[2])))
        with look_to(a[0], a[1], degrees(atan2(t[1], t[0])) - 90):
            u = 0.
            for s0, s1 in sorted(spans) + [(l, l)]:
                s0 = max(s0, u)
                if s0 - u > .02:
                    box(u, s0, -.075, .075, za, zb, bevel=0)
                    if s0 - u > .7:
                        for q in (za + .10, zb - .13): box(u + .12, s0 - .12, .07, .095, q, q + .03, bevel=0); box(u + .12, s0 - .12, -.095, -.07, q, q + .03, bevel=0)
                    for x in (u, s0):
                        if .001 < x < l - .001: box(x - .13, x + .13, -.115, .115, za, zb, bevel=.006)
                if s1 - s0 > .12: balusters(s0 + (.13 if s0 > .001 else 0), s1 - (.13 if s1 < l - .001 else 0), 0., za, zb)
                u = max(u, s1)


# --- the ground floor ------------------------------------------------------------------------------------------------------------------------------------
LA, LB, XS_OUT = -4.69 - OUT, 4.12, 4.95 + OUT                                             # ground floor: from the middle of a tower to its straight wall, and to where that wall begins
JOIN = degrees(atan2(2.79, 4.44))                                     # where the slanted piece meets the round wall
class Low(Side): pass
def low_side(s, bays, seed):
    """The straight ground floor wall under a side."""
    p = np.array(s.point(-(B - LB), OUT)); return Low(p[0], p[1], s.deg, s.long + 2*(B - LB), bays, [], seed)
lf = low_side(front, [], 600); ls = low_side(south, [], 640); lw = low_side(west, [], 680); lw.x = WE; lw.long -= B - LB
le = low_side(east, [], 720); le.long = GAPY - le.y
lf.bays = [(-21.35 - lf.x, -5.33 - lf.x, 0, 0)]
_l = lambda x: x - lf.x


def low_line(s, step=True):
    q = [s.point(0)]
    for a, b, *_ in s.bays: q += [s.point(a), s.point(a, .22), s.point(b, .22), s.point(b)]
    return q + [s.point(s.long)]


def low_outline():
    def tw(k): cen, a, b = ARCS[k]; j = 45 - JOIN; m_ = (a + b)/2; return long_ends(arc(cen, RL, m_ - 45 - JOIN, m_ + 45 + JOIN))
    q = tw(1) + low_line(lf) + tw(3) + low_line(le) + [(WX0 + 2, GAPY - OUT), (WE - .01, GAPY - OUT)] + low_line(lw) + tw(2) + low_line(ls); out = [q[0]]
    for p in q[1:]:
        if hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-4: out.append(p)
    return out


LIFT = [0.]                                                             # a hair higher where two imposts run into each other, so their undersides do not share a plane
def pier_trim(a, b, back, left=True, right=True, corner=-.414):
    """Impost and plinth round a pier between two arches, on its face and its cut sides. corner: how the ends meet the next wall, -.414 at a bend of 45 degrees, -1 at a square one."""
    q = ([(a, -back)] if left else []) + [(a, 0), (b, 0)] + ([(b, -back)] if right else [])
    z = Z['imp0'] + LIFT[0]; m.moulding(q, [(0, z), (.05, z), (.05, z + .10), (.042, z + .12), (.042, z + .34), (.07, z + .38), (.14, z + .52), (.17, z + .55), (.17, z + .70), (0, z + .75)], caps=True, mitre=corner, stone=3.)
    z = Z['plinth']; m.moulding(q, [(.12, DEEP), (.12, z - .25), (.16, z - .22), (.16, z - .10), (.05, z), (0, z)], caps=True, mitre=corner, stone=2.)


STEP = np.array([.46, .43, .37])
def arcade(s, centres, r, deep, seed, top=None, sill=True, corner=-.414):
    """A wall with round arches. deep: thickness of the wall at each arch. top: where the wall ends. sill: a stone step in each arch."""
    top = Z['corn'] + .1 if top is None else top
    r = np.broadcast_to(r, (len(centres),)); H = [arch(u, q, .10, Z['spring'], 20) for u, q in zip(centres, r)]; ends = []
    marks = [(0, s.long, 0.)] if not s.bays else [(0, s.bays[0][0], 0.), (s.bays[0][0], s.bays[0][1], .22), (s.bays[0][1], s.long, 0.)]
    zs = np.concatenate([[DEEP], courses(.10, Z['spring'], .64), CHAN[1:], courses(Z['chan'], top, .56)[1:]])
    for i, (a, b, d) in enumerate(marks):
        with s.frame(d):
            h = [p for p, u in zip(H, centres) if a < u < b]; e = -corner if corner > -1 else 1; k = dict(seed=seed + i, ends=(1, 1) if d else (e, e) if not s.bays else (e, -1) if i == 0 else (-1, e), holes=h)
            stones(a, b, DEEP, Z['spring'], zs=zs[zs <= Z['spring'] + 1e-6], **k); inside_ = [(u, q) for u, q in zip(centres, r) if a < u < b]; grooves(a, b, [u for u, _ in inside_], [q for _, q in inside_], k['ends'], seed + i); stones(a, b, Z['chan'], top, zs=zs[zs >= Z['chan'] - 1e-6], **k)
            if d:
                for u, e in ((a, -1), (b, 1)): quad([(u, -.05 - d, DEEP), (u, 0, DEEP), (u, 0, top), (u, -.05 - d, top)], (e, 0, 0))
            edges = [a] + [x for p, u, q in zip(H, centres, r) if a < u < b for x in (u - q, u + q)] + [b]
            for j in range(0, len(edges), 2):
                if edges[j + 1] - edges[j] > .1: pier_trim(edges[j], edges[j + 1], deep + d + (.013 if sill else -.05), j > 0, j + 2 < len(edges), corner if j == 0 or j + 2 == len(edges) else 0)
            for p, u, q in zip(H, centres, r):
                if not a < u < b: continue
                m.around(m.grow(p, -.003), [(0, -deep - d - .01), (0, -.002), (.006, -.010)], 0., stone=.62); sill and box(u - q - .01, u + q + .01, -deep - d - .02, .07, DEEP, .118, mat='HeroStep', tone=STEP, bevel=.008); extrude([(-.05, Z['spring'] + q - .02), (.09, Z['spring'] + q - .02), (.12, Z['spring'] + q + .95), (-.05, Z['spring'] + q + .95)], u - .24, u + .24)
    return H


def big_glass(u, r, deep, wood=DARK):
    """A tall arched shop window or door with a cross bar at the springing, lobby light behind."""
    p = arch(u, r + .06, .10, Z['spring'], 20); w = 2*r + .12; h = Z['spring'] + r + .06 - .1
    m.window(p, -deep, (.20, .5, .80), (2.45/h, 4.2/h, (Z['spring'] - .55)/h, (Z['spring'] - .05)/h), .114, .055, wood, LOBBY, .10, False)
    box(u - r, u + r, -deep - .05, -deep + .05, Z['spring'] - .62, Z['spring'] + .02, mat='HeroWood', tone=wood*1.3)


def tower_foot(k):
    centre, a, b = ARCS[k]; m_ = (a + b)/2; r = 1.60; half = degrees(r/RL); start = m_ - 45 - JOIN; long = radians(90 + 2*JOIN)*RL; mids = [radians(m_ + e*56 - start)*RL for e in (-1, 0, 1)]
    H = [arch(u, r, .10, Z['spring'], 20) for u in mids]; deeps = (1.5, .85, 1.5); K = dict(seed=990 + k, holes=H)
    with drum(centre, RL, start):
        z = np.concatenate([[DEEP], courses(.10, Z['spring'], .64)]); stones(0, long, DEEP, Z['spring'], zs=z, **K); grooves(0, long, mids, r, (0, 0), 990 + k); stones(0, long, Z['chan'], Z['corn'] + .1, zs=courses(Z['chan'], Z['corn'] + .1, .56), **K); round_core(0, long, DEEP, Z['spring'], H); round_core(0, long, Z['chan'], Z['corn'] + .1, H)
        for p, u, dp in zip(H, mids, deeps):
            m.around(m.grow(p, -.003), [(0, -dp - .11), (0, -.002), (.006, -.010)], 0., stone=.62)
            with_key = [(-.05, Z['spring'] + r - .02), (.09, Z['spring'] + r - .02), (.12, Z['spring'] + r + .95), (-.05, Z['spring'] + r + .95)]; extrude(with_key, u - .24, u + .24)
        e = [0.] + [x for u in mids for x in (u - r, u + r)] + [long]
    for i in range(0, 8, 2):                                             # imposts and plinths follow the round wall in short straight steps
        n = max(1, int((e[i + 1] - e[i])/.35)); us = np.linspace(e[i], e[i + 1], n + 1); q = [(u, 0.) for u in us]; dl, dr = (deeps[i//2 - 1] + .16 if i else 0), (deeps[i//2] + .16 if i < 6 else 0)
        pt = lambda u, d: (centre[0] + (RL + d)*cos(radians(start) + u/RL), centre[1] + (RL + d)*sin(radians(start) + u/RL)); path = ([pt(e[i], -dl)] if dl else []) + [pt(*x) for x in q] + ([pt(e[i + 1], -dr)] if dr else [])
        if e[i + 1] - e[i] < .1: continue
        z = Z['imp0']; along(path, [(0, z), (.05, z), (.05, z + .10), (.042, z + .12), (.042, z + .34), (.07, z + .38), (.14, z + .52), (.17, z + .55), (.17, z + .70), (0, z + .75)], closed=False, caps=True)
        z = Z['plinth']; along(path, [(.12, DEEP), (.12, z - .25), (.16, z - .22), (.16, z - .10), (.05, z + .004), (0, z + .004)], closed=False, caps=True)
    for j, (e_, dp) in enumerate(zip((-1, 0, 1), deeps)):
        w = m_ + e_*56
        with look_to(centre[0] + RL*cos(radians(w)), centre[1] + RL*sin(radians(w)), w): big_glass(0, r + .02, dp + .10); box(-r - .02, r + .02, -dp - .40, .10, DEEP, .118, mat='HeroStep', tone=STEP, bevel=.008)
    for e_ in (-28, 28):
        w = m_ + e_
        with look_to(centre[0] + RL*cos(radians(w)), centre[1] + RL*sin(radians(w)), w): box(-.50, .50, -.30, .13, Z['plinth'], 9.85, bevel=.01); m.moulding([(-.50, -.1), (-.50, .13), (.50, .13), (.50, -.1)], [(0, 9.40), (.05, 9.44), (.05, 9.60), (.13, 9.74), (.16, 9.76), (.16, 9.88), (0, 9.92)], caps=False)
    # the slanted pieces to the straight walls
    for e_ in (-1, 1):
        w = radians(m_ + e_*(45 + JOIN)); p = np.array(centre) + RL*np.array([cos(w), sin(w)]); ax = m_ + e_*45; n = np.array([cos(radians(ax)), sin(radians(ax))]); t = np.array([-n[1], n[0]])*e_; q = np.array(centre) + n*(-LA if abs(n[0] + 1) > .1 else XS_OUT) + t*LB
        u, v = (p, q) if e_ > 0 else (q, p); l = np.linalg.norm(v - u); dr = (v - u)/l; deg = degrees(atan2(dr[1], dr[0])) - 90
        with look_to(u[0], u[1], deg):
            z = np.concatenate([[DEEP], courses(.10, Z['spring'], .64)]); en = (-1, .414) if e_ > 0 else (.414, -1); stones(0, l, DEEP, Z['spring'], (), 1200 + k*3 + e_, en, zs=z); stones(0, l, Z['spring'], Z['chan'], (), 1230 + k*3 + e_, en, True, CHAN); stones(0, l, Z['chan'], Z['corn'] + .1, (), 1260 + k*3 + e_, en, zs=courses(Z['chan'], Z['corn'] + .1, .56))
            pier_trim(0, l, 0, False, False)
    m.turned(centre[0], -centre[1], [(RL - 2.4, DEEP), (RL - 2.4, Z['corn'])], 32, False, 'HeroStone', fs.CORE)


def kiosk(x, y, deg):
    """A small stone booth with a green dome under an arch of a tower."""
    with look_to(x, y, deg):
        box(-1.0, 1.0, -1.0, 1.0, DEEP, 2.35, bevel=.02); m.moulding([(-1., -1.), (-1., 1.), (1., 1.), (1., -1.)], [(0, 2.05), (.06, 2.10), (.06, 2.20), (.16, 2.32), (.18, 2.34), (.18, 2.46), (0, 2.50)], True); quad([(-1.05, -1.05, 2.49), (1.05, -1.05, 2.49), (1.05, 1.05, 2.49), (-1.05, 1.05, 2.49)], (0, 0, 1))
        m.turned(0, 0, [(1.08, 2.46), (1.08, 2.58), (1.02, 2.62), (.98, 2.80), (.84, 3.06), (.60, 3.28), (.30, 3.42), (.08, 3.48), (.06, 3.62), (.01, 3.66)], 24, False, 'HeroRoof', COPPER*.66)
        glaze(rect(0, .95, .12, 1.95), -.02, (), (.45,), LOBBY)


# --- roofs ---------------------------------------------------------------------------------------------------------------------------------------------
def sheet(a, b, c_, d, seam=.46, tone=None):
    """A metal slope a b (foot) c d (ridge, d above a), corners (x, y, z), with standing seams."""
    a, b, c_, d = [np.array(q, float) for q in (a, b, c_, d)]; n = np.cross(b - a, d - a); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; L = np.linalg.norm(b - a); t = (b - a)/L; up = np.cross(n, t); up = up if up[2] > 0 else -up; tone = COPPER if tone is None else tone
    k = max(1, round(L/seam)); W = lambda p: (p[0], -p[1], p[2]); H = max((c_ - a)@up, (d - a)@up); r0, r1 = (d - a)@t, (c_ - a)@t
    us = np.linspace(min(0, r0), max(L, r1), max(1, round((max(L, r1) - min(0, r0))/seam)) + 1); poly_ = [((q - a)@t, (q - a)@up) for q in (a, b, c_, d)]; rows = np.arange(0, H + 2.2, 2.2)
    if m.area(poly_) < 0: poly_ = poly_[::-1]
    for u0, u1 in zip(us[:-1], us[1:]):
        for v0, v1 in zip(rows[:-1], rows[1:]):
            p = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; p = fs.inside_of(p, poly_)
            if len(p) < 3: continue
            q = np.array([a + t*u + up*v for u, v in p]); put('HeroRoof', [W(x) for x in q], np.tile(W(n), (len(q), 1)), [[0, i, i + 1] for i in range(1, len(q) - 1)], np.array(p)/m.TILE, tone*dice.uniform(.90, 1.08)*(1, 1 + dice.normal(0, .012), 1 + dice.normal(0, .02)))
    for u in us:
        s = []
        for i in range(4):
            (p, q), (r, w) = poly_[i], poly_[(i + 1) % 4]
            if (p - u)*(r - u) <= 0 and abs(p - r) > 1e-9: s.append(q + (u - p)/(r - p)*(w - q))
        if len(s) > 1 and max(s) - min(s) > .15: ridge_bar(a + t*u + up*min(s), a + t*u + up*max(s), n, t, .028, .05, tone*.92)


def ridge_bar(p, q, n, t, w, h, tone, mat='HeroRoof', shut=False):
    """A closed bar from p to q (x, y, z): half as wide as w on both sides along t, h high along n."""
    p, q, n, t = [np.asarray(x, float) for x in (p, q, n, t)]; k = [(-w/2, -.02), (w/2, -.02), (w/2, h), (-w/2, h)]; W = lambda x: (x[0], -x[1], x[2]); V, N = [], []; e = (q - p)/np.linalg.norm(q - p)
    for i in range(0 if shut else 1, 4):
        a, b = k[i], k[(i + 1) % 4]; o = (b[1] - a[1])*t - (b[0] - a[0])*n; o /= np.linalg.norm(o); V += [W(x + t*c_[0] + n*c_[1]) for x, c_ in ((p, a), (q, a), (q, b), (p, b))]; N += [W(o)]*4
    for x, s in ((p, -1), (q, 1)): V += [W(x + t*c_[0] + n*c_[1]) for c_ in k]; N += [W(e*s)]*4
    put(mat, V, N, m.quads(len(V)//4), np.array(V)[:, :2]/m.TILE, tone)


lift = [0.]
def mansard(line, foot, top, z0, z1, hips=(1, 1), k=5.5):
    """One stretch of steep roof. line: two points on the ground (outer side to the right), foot and top: how far behind the line it starts and ends; hips: the ends lean in as well; k: how far they run back into the flat roof."""
    lift[0] += .002; z1 = z1 + lift[0]                                  # no two of the flat tops in one plane
    a, b = np.array(line[0], float), np.array(line[1], float); t = (b - a)/np.linalg.norm(b - a); n = np.array([t[1], -t[0]]); run = top - foot; H = [run*.62*h for h in hips]
    A, B_, C, D = a - n*foot, b - n*foot, b - n*top - t*H[1], a - n*top + t*H[0]; sheet((*A, z0), (*B_, z0), (*C, z1), (*D, z1))
    if hips[0]: sheet((*(A - n*k), z0), (*A, z0), (*D, z1), (*(D - n*k), z1))
    if hips[1]: sheet((*B_, z0), (*(B_ - n*k), z0), (*(C - n*k), z1), (*C, z1))
    ridge_bar((*D, z1), (*C, z1), (0, 0, 1), np.array([*n, 0]), .16, .07, COPPER*.85, shut=True)
    for p, q in ((A, D), (B_, C)):
        v = np.array([*(q - p), z1 - z0]); w = np.cross(v, [*n, 0]); w = np.array([*t, 0]); ridge_bar((*p, z0), (*q, z1), np.cross(v/np.linalg.norm(v), w)*(-1 if np.cross(v, w)[2] < 0 else 1), w, .10, .06, COPPER*.88, shut=True)
    F = [(D - n*.05), C - n*.05, C - n*k, D - n*k]; put('HeroRoof', [(q[0], -q[1], z1) for q in F], np.tile([0, 0, 1.], (4, 1)), [[0, 1, 2], [0, 2, 3]], np.array(F)/m.TILE, LEAD)
    quad([(*(A - n*k)*(1, -1), z0), (*(B_ - n*k)*(1, -1), z0), (*(C - n*k)*(1, -1), z1), (*(D - n*k)*(1, -1), z1)], (-n[0], n[1], 0), 'HeroRoof', LEAD)
    for h_, p, q, e in ((hips[0], A, D, -1), (hips[1], B_, C, 1)):             # a straight end is shut by an upright sheet
        if not h_: quad([(*(p - n*k)*(1, -1), z0), (*p*(1, -1), z0), (*q*(1, -1), z1), (*(q - n*k)*(1, -1), z1)], (t[0]*e, -t[1]*e, 0), 'HeroRoof', COPPER*.9)


def skirt(pts, z0, z1):
    """Upright copper sheets under a flat roof."""
    for a, b in zip(pts, pts[1:] + pts[:1]):
        l = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l/.6)); q = [(a[0] + (b[0] - a[0])*i/n, a[1] + (b[1] - a[1])*i/n) for i in range(n + 1)]; o = ((b[1] - a[1])/l, (b[0] - a[0])/l, 0)
        for c0, c1 in zip(q[:-1], q[1:]): quad([(c0[0], -c0[1], z0), (c1[0], -c1[1], z0), (c1[0], -c1[1], z1), (c0[0], -c0[1], z1)], o, 'HeroRoof', COPPER*dice.uniform(.86, 1.04))


def dormer(u, z0=34.60, r=.93, spring=36.45, back=2.6, glass=.62, scroll=False):
    """A round-topped stone dormer; its front lies at d = 0."""
    hood = lambda q, f=z0: arch(u, q, f, spring, 18); m.solid(hood(r - .06), -back, -.24, tone=m.TRIM*.95); p = arch(u, glass, z0 + .62, spring - .06, 16)
    c.plate(hood(r), [p], -.26, 0., .015, back=True); m.window(p, -.16, (.5,), (.62,), .06, .045, DARK, CLOTH, .07, False)
    c.edge([(u - r, spring - .35)] + [(u + r*cos(w), spring + r*sin(w)) for w in np.linspace(pi, 0, 19)] + [(u + r, spring - .35)], [(.01, -.02), (-.05, .04), (-.14, .05), (-.17, .09), (-.27, .10), (-.27, -.10), (.01, -.22)][::-1], 0., shut=False, ends=True, tone=m.TRIM)
    if scroll:
        for s in (-1, 1):
            box(u + s*(r + .22) - .24, u + s*(r + .22) + .24, -.30, .16, spring - .04, spring + .14); box(u + s*(r + .24) - .30, u + s*(r + .24) + .30, -.32, .22, spring + .13, spring + .24)
            m.solid(m.disc(u + s*(r + .10), spring - .62, .24, 14), -.265, .10); m.solid(m.disc(u + s*(r + .20), z0 + .38, .34, 16), -.28, .13); m.solid(m.rect(u + s*(r + .06), .26, z0 + .3, spring), -.25, .06)
        extrude([(-.05, spring + r - .18), (.16, spring + r - .18), (.22, spring + r + .30), (-.05, spring + r + .30)], u - .15, u + .15)


def pediment(u, z0=34.55, back=5.2, w=2.92):
    """The large dormer with a gable in the middle of a front, flush with the wall."""
    h, eave, top = w/2, 37.62, 38.92; p = arch(u, .66, z0 + .12, 36.30, 16); c.plate(rect(u, w, z0, eave), [p], -.30, 0., .012); m.solid(rect(u, w - .04, z0, eave), -back, -.28, tone=m.TRIM*.97); glaze(p, .20, (.5,), (.24, .62))
    for s in (-1, 1): box(u + s*(h - .26) - .21, u + s*(h - .26) + .21, -.02, .07, z0, eave - .02); box(u + s*(h - .26) - .25, u + s*(h - .26) + .25, -.02, .10, eave - .22, eave - .02)
    m.moulding([(u - h, -back), (u - h, 0), (u + h, 0), (u + h, -back)], [(0, eave - .04), (.08, eave - .02), (.12, eave + .08), (.30, eave + .12), (.34, eave + .16), (.34, eave + .28), (0, eave + .30)], caps=False)
    g = h + .36; q = [(u - g, eave + .285), (u + g, eave + .285), (u, top + .12)]; m.solid(q, -back, .10, tone=m.TRIM*.9)
    for s in (-1, 1):
        a, b = np.array([u + s*(g + .02), eave + .29]), np.array([u, top + .14]); t = (b - a)/np.linalg.norm(b - a); n = np.array([-t[1], t[0]])*(1 if s > 0 else -1); n = n if n[1] > 0 else -n; m.solid([tuple(a), tuple(b), tuple(b + n*.17), tuple(a + n*.17)], -back, .34, tone=m.TRIM*(1.0 if s > 0 else .985))


def chimney(x, y, deg=0., w=1.35, l=1.55, z0=34.4, top=41.40):
    with look_to(x, y, deg - 90):
        stones_box(w, l, z0, top - .42); q = [(-w/2, -l/2), (-w/2, l/2), (w/2, l/2), (w/2, -l/2)]
        m.moulding(q, [(0, top - 1.75), (.07, top - 1.72), (.07, top - 1.60), (0, top - 1.56)], True); m.moulding(q, [(0, top - .56), (.05, top - .54), (.07, top - .42), (.20, top - .22), (.25, top - .20), (.25, top - .04), (0, top)], True)
        quad([(-w/2 - .01, -l/2 - .01, top - .003), (w/2 + .01, -l/2 - .01, top - .003), (w/2 + .01, l/2 + .01, top - .003), (-w/2 - .01, l/2 + .01, top - .003)], (0, 0, 1), tone=m.TRIM*.55)


def stones_box(w, l, z0, z1):
    """Four flat walls of a chimney."""
    for t, a, b in ((0, w, l), (1, l, w), (2, w, l), (3, l, w)):
        with at(0, 0, t), at(0, -b/2): stones(-a/2, a/2, z0, z1, (), int(dice.integers(1e6)), zs=courses(z0, z1, .47))


def dome(k):
    """A tower's roof: ribbed copper dome with three dormers, stone cap, open lantern, bell roof, ball and needle."""
    (x, y), a, b = ARCS[k]; z = Z['roof']; revolve(x, y, [(4.30, z), (4.30, z + .16), (4.12, z + .22), (4.02, z + .30)]); pr = [(4.02, z + .28), (3.98, 35.7), (3.88, 36.5), (3.70, 37.3), (3.42, 38.1), (3.05, 38.8), (2.62, 39.4), (2.28, 39.78)]
    N = 40
    for i in range(N):                                                    # sheets of copper, each its own shade
        w0, w1 = tau*i/N, tau*(i + 1)/N; t = COPPER*dice.uniform(.88, 1.08); q = np.array(pr); V, M = [], []
        for w in (w0, w1): V.append(np.stack([x + q[:, 0]*cos(w), -(y + q[:, 0]*sin(w)), q[:, 1]], 1)); g = np.gradient(q, axis=0); nn = np.stack([g[:, 1]*cos(w), -g[:, 1]*sin(w), -g[:, 0]], 1); M.append(nn/np.linalg.norm(nn, axis=1)[:, None])
        put('HeroRoof', np.concatenate(V), np.concatenate(M), m.grid_faces(len(q), 2), np.concatenate([np.stack([np.full(len(q), w), q[:, 1]], 1) for w in (w0, w1)])/m.TILE, t); m.tube([(x + (r + .01)*cos(w0), -(y + (r + .01)*sin(w0)), h) for r, h in pr], .030, 5, 'HeroRoof', COPPER*.9)
    revolve(x, y, [(2.24, 39.70), (2.42, 39.76), (2.46, 39.84), (2.40, 39.94), (2.18, 40.10), (1.80, 40.36), (1.45, 40.58), (1.28, 40.76), (1.24, 41.00), (0, 41.02)])
    for i in range(8):                                                     # eight flat sides with an arch each
        w = 22.5 + 45*i; e = radians(w); r = 1.12*cos(pi/8); h = 1.12*sin(pi/8)
        with look_to(x + r*cos(e), y + r*sin(e), w): c.plate(rect(0, 2*h - .004, 40.98, 43.24), [arch(0, .235, 41.02, 42.55, 10)], -.17, 0., 0., rim=False, back=True); box(-h - .06, -h + .06, -.12, .055, 41., 43.1, bevel=0)
    revolve(x, y, [(0, 43.05), (1.10, 43.05), (1.18, 43.08), (1.20, 43.16), (1.32, 43.24), (1.34, 43.34), (1.05, 43.38), (.4, 43.40)], 32); bell = [(1.06, 43.36), (1.04, 43.55), (.92, 43.95), (.70, 44.40), (.46, 44.80), (.27, 45.12), (.15, 45.40), (.10, 45.52)]; revolve(x, y, bell, 32, 'HeroRoof', COPPER)
    for i in range(16): w = tau*i/16; m.tube([(x + (r + .005)*cos(w), -(y + (r + .005)*sin(w)), h) for r, h in bell], .018, 4, 'HeroRoof', COPPER*.88)
    revolve(x, y, [(.05, 45.45), (.15, 45.50), (.21, 45.62), (.21, 45.74), (.14, 45.87), (.05, 45.92), (.045, 46.0), (.030, 49.30), (.004, 49.40)], 12, 'HeroPaint', IRON*1.6)
    for w in (29.6, 88.6, 147.6):
        e = radians(a + w)
        with look_to(x + 4.42*cos(e), y + 4.42*sin(e), a + w): dormer(0, z, .92, 36.42, 1.9, .62, True)


def roofs():
    z0, z1 = 34.72, 39.20
    F = lambda s, a, b, d=0.: (s.point(a, d), s.point(b, d))
    mansard(F(front, .30, _f(-19.2)), 1.45, 3.45, z0, z1, (1, 0)); mansard(F(front, _f(-19.95), _f(-6.75), P), .75, 2.35, z0, z1); mansard(F(front, _f(-7.5), front.long - .30), 1.45, 3.45, z0, z1, (0, 1))
    mansard(F(south, .30, _c - 4.4), 1.45, 3.45, z0, z1, (1, 0)); mansard(F(south, _c - 5.15, _c + 5.15, P), .75, 2.35, z0, z1); mansard(F(south, _c + 4.4, south.long - .30), 1.45, 3.45, z0, z1, (0, 1))
    mansard(F(west, .2, _w(-6.8)), .55, 2.60, z0, z1, (0, 0), 1.6); mansard(F(west, _w(-19.1), west.long - .2), .55, 2.60, z0, z1, (0, 1), 1.6); mansard(F(east, .30, east.long - .2), 1.45, 3.45, z0, z1, (1, 0))
    for s, d in ((front, -1.28), (south, -1.28), (east, -1.28), (west, -.02)):
        for u, k in s.wins:
            if k != 'M' or (s is west and _w(-6.2) < u < _w(-19.7)): continue
            mid = any(a < u < b and b - a > 4 for a, b, *_ in s.bays)
            if s is front and mid and abs(u - _f(-13.34)) < .1: continue
            with s.frame((P - .62) if mid else d): dormer(u, back=2.6 if s is not west else 2.2)
    with front.frame(P): pediment(_f(-13.34))
    with south.frame(P): pediment(_c)
    flat = [(T2[0] + 1.4, T1[1] - 1.), (T3[0] + 1.2, T1[1] - 1.), (XE - 3.5, T3[1]), (XE - 3.5, GAPY + .5), (WE + .5, GAPY + .5), (WE + .5, YW - 2.4), (T2[0] + 1.4, YW - 2.4), (XS + 3.0, T2[1] - 1), (XS + 3.0, T1[1] + 1)]
    poly(flat, z1 - .10, mat='HeroRoof', tone=LEAD); skirt(flat, z0 - .2, z1 - .10)
    for k, (e, f) in ((1, (1, 1)), (2, (1, -1)), (3, (-1, 1))):
        x, y = ARCS[k][0]; chimney(x + e*4.15, y + f*.55, 0); chimney(x + e*.55, y + f*4.60, 90)
    chimney(-20.05, -17.7); chimney(-6.65, -17.7)
    # the tall wall with seven chimneys on the west side
    a, b, zt = _w(-6.90), _w(-19.05), 41.35
    with west.frame(P):
        n = [arch(_w(-8.84), .90, 34.7, 36.5, 14), arch(_w(-12.78), .70, 34.7, 36.45, 14), arch(_w(-16.95), .90, 34.7, 36.5, 14)]; stones(a, b, 34.6, zt, n, 1500, zs=courses(34.6, zt, .48))
        for p in n: m.around(p, [(0, -.14), (0, 0)], 0., stone=9.); m.flat([tuple(q) for q in m.grow(p, .02)], -.135)
        u = _w(-12.78); extrude([(-.02, 38.0), (.10, 38.0), (.16, 38.12), (.30, 38.16), (.30, 38.28), (-.02, 38.30)], u - 1.55, u + 1.55); m.solid([(u - 1.55, 38.28), (u + 1.55, 38.28), (u, 38.80)], -.02, .06, tone=m.TRIM*.9)
        for e in (-1, 1): m.solid([(u + e*1.66, 38.29), (u, 38.88), (u, 39.02), (u + e*1.66, 38.43)], -.02, .30)
        with at(0, 3.0, 2): stones(-b, -a, 34.6, zt, (), 1510, zs=courses(34.6, zt, .48))
        for x, t in ((a, -1), (b, 1)):
            with at(x, 0 if t > 0 else 3.0, t): stones(0, 3.0, 34.6, zt, (), 1520 + t, zs=courses(34.6, zt, .48))
        q = [(a, -3.), (a, 0), (b, 0), (b, -3.)]; m.moulding(q, [(0, zt - .12), (.10, zt - .08), (.20, zt + .06), (.24, zt + .08), (.24, zt + .26), (0, zt + .30)], True); quad([(a - .02, -3.02, zt + .298), (b + .02, -3.02, zt + .298), (b + .02, .02, zt + .298), (a - .02, .02, zt + .298)], (0, 0, 1), tone=m.TRIM*.6)
        for i in range(7): u = _w(-8.11 - i*1.585); m.turned(u, -1.5, [(.86, zt + .28), (.80, 43.00), (.86, 43.04), (.86, 43.14), (.80, 43.30), (0, 43.32)], 4, True)
    # glass vault over the hall
    x0, x1, r, zb = -26.6, -1.5, 5.4, 40.15; cy = -1.2; n, k = 12, 18; frame_ = LEAD*.12
    along([(x0, cy - r), (x1, cy - r), (x1, cy + r), (x0, cy + r)], [(0, z1 - .15), (0, zb), (-.4, zb + .02)], mat='HeroPaint', tint=1.)
    def shell(u, w):                                                     # u along, w across 0..pi: a vault with rounded ends
        e = np.clip(np.minimum(u - x0, x1 - u)/r, 0, 1); q = np.sqrt(np.maximum(1 - (1 - e)**2, 0)); return u, cy - r*cos(w)*(.25 + .75*q), zb + 2.35*sin(w)*q
    us = np.r_[np.linspace(x0, x0 + r, 6)[:-1], np.linspace(x0 + r, x1 - r, 9), np.linspace(x1 - r, x1, 6)[1:]]; ws = np.linspace(0, pi, n + 1)
    for i in range(len(us) - 1):
        for j in range(n):
            q = np.array([shell(us[i], ws[j]), shell(us[i + 1], ws[j]), shell(us[i + 1], ws[j + 1]), shell(us[i], ws[j + 1])]); g = np.cross(q[2] - q[0], q[3] - q[1]); g /= max(np.linalg.norm(g), 1e-9); g = g if g[2] >= 0 else -g; put('HeroPane', q*(1, -1, 1), np.tile(g*(1, -1, 1), (4, 1)), [[0, 1, 2], [0, 2, 3]], np.array([(6.2, 2.2), (6.8, 2.2), (6.8, 2.6), (6.2, 2.6)])/(8, 4), (.7,)*3)
    for u in us[1:-1]: m.tube([np.array(shell(u, w))*(1, -1, 1) + (0, 0, .03) for w in ws], .05, 5, 'HeroPaint', IRON)
    for w in ws: m.tube([np.array(shell(u, w))*(1, -1, 1) + (0, 0, .03) for u in us], .035, 4, 'HeroPaint', IRON)
    with look_to(33.8, YW - 7., 90): house(7.5, 8.5, 38.5, 41.6)
    for x, y, w, l, h in ((-30, 6, 2.2, 1.6, 1.3), (-31, -8, 1.8, 3.0, 1.1), (5, 5, 3.2, 2.0, 1.5), (9, -6, 2.0, 2.0, 1.2), (3, 12, 4.0, 1.8, 1.4), (22, 17, 2.4, 1.8, 1.4), (13, 14, 1.4, 1.4, 1.0), (-3, 14, 2.6, 1.6, 1.1)): boxes([(x, -y, z1 - .1 + h/2)], (w, l, h), 'HeroPaint', LEAD*1.5, .03)


def house(w, l, z0, z1):
    stones_box(w, l, z0, z1); q = [(-w/2, -l/2), (-w/2, l/2), (w/2, l/2), (w/2, -l/2)]; m.moulding(q, [(0, z1 - .08), (.10, z1 - .04), (.16, z1 + .10), (.16, z1 + .22), (0, z1 + .25)], True); quad([(-w/2 - .02, -l/2 - .02, z1 + .248), (w/2 + .02, -l/2 - .02, z1 + .248), (w/2 + .02, l/2 + .02, z1 + .248), (-w/2 - .02, l/2 + .02, z1 + .248)], (0, 0, 1), tone=LEAD)


# --- the north wing -------------------------------------------------------------------------------------------------------------------------------------
WROW = [(9.95, 11.85, 0), (12.95, 15.45, 0), (16.95, 18.90, 0), (20.18, 22.40, 0), (23.70, 25.92, 0), (27.22, 29.42, 0), (30.74, 32.96, 1)]
def wing():
    """Seven rows, 3.52 m from floor to floor; a plain side to the gap, long balconies on the avenue."""
    x0, x1, y0, y1 = WX0, WX1, WY, YW + .35; led = 16.35; L = x1 - x0; fr = Side(x0, y0, -90, L, [], [], 1600)
    ws = [1.70, 3.45, 7.85, 10.25, 12.65, 15.20, 16.95]; mid = (6.55, 13.95); slant = P*sqrt(2); top = Z['corn8'] + .1
    def rowsof(us, w=1.02): return [(j, u, shape(u, w, f, h, r)) for j, (f, h, r) in enumerate(WROW) for u in us]
    def lay(u0, u1, ends, H, seed):
        z = courses(9.55, led, .395); stones(u0, u1, 9.55, led, [p for j, _, p in H if j < 2], seed, ends, True, z); stones(u0, u1, led, top, [p for j, _, p in H if j > 1], seed + 1, ends, zs=courses(led, top, .47))
    with fr.frame():
        for a, b, us, en in ((0, mid[0] - P, ws[:2], (1, -1)), (mid[1] + P, L, ws[5:], (-1, 1))):
            H = rowsof(us); lay(a, b, en, H, 1610 + int(a)); [glaze(p, .25) for _, _, p in H]; u = sum(us)/2
            for j in (1, 3, 4, 5, 6): balcony(u, WROW[j][0] - .02, 3.15, .84, 2.85, 1.05)
        with at(0, -P):
            H = rowsof(ws[2:5]); lay(*mid, (1, 1), H, 1630); [glaze(p, .25) for _, _, p in H]
            for j in (1, 3, 4, 5, 6): balcony(ws[3], WROW[j][0] - .02, 6.7, .84, 6.3, 2.4); bracket(ws[3], WROW[j][0] - .42, .60)
        for x, y, t in ((mid[0] - P, 0, -.5), (mid[1], -P, .5)):
            with at(x, y, t):
                H = [(j, 0, shape(slant/2, .40, f + .2, h - .03, r)) for j, (f, h, r) in enumerate(WROW)]; lay(0, slant, (-1, 1) if t < 0 else (1, -1), H, 1640 + int(x)); [glaze(p, .16, (), (.33, .66), frame=.05) for *_, p in H]
        # a flat pier frame round the doors of the ground floor
    def plain(s, wins, seed):
        """The other sides: panels in the gap, windows to the north and west."""
        with s.frame():
            H = rowsof(wins) if wins else []; lay(0, s.long, (1, 1), H, seed); [glaze(p, .25) for *_, p in H]
            for j, u, _ in H:
                if j in (3, 4, 5, 6): balcony(u, WROW[j][0] - .02, 1.9, .8, 1.6, .55)
    gapside = Side(x0, GAPY + 1, 180, GAPY + 1 - y0, [], [], 1660); plain(gapside, [], 1660); north = Side(x1, y0, 0, y1 - y0, [], [], 1670); plain(north, [3.2 + 4.1*i for i in range(10)], 1670)
    w = Side(x1, y1, 90, x1 - WE + .4, [], [], 1680); plain(w, [], 1680)
    with gapside.frame():                                                # upright panels with a disc
        for u in (6.5, 13.5, 20.5, 27.5, 33.6):
            for z0, z1 in ((10.3, 15.9), (17.4, 32.9)): c.edge(rect(u, 1.75, z0, z1), [(0, -.005), (.03, .04), (.11, .04), (.14, -.005)], 0.)
            m.solid(m.disc(u, 24.6, .52, 24), -.01, .05)
    base = [(x0, y0), (x1, y0), (x1, y1), (WE - .4, y1), (WE - .4, GAPY + 1), (x0, GAPY + 1)]
    line = fr.line(); line = [fr.point(0), fr.point(mid[0] - P), fr.point(mid[0], P), fr.point(mid[1], P), fr.point(mid[1] + P), fr.point(L), (x1, y1), (WE - .4, y1), (WE - .4, GAPY + 1), (x0, GAPY + 1)]
    along(line, [(0, led - .10), (.06, led - .10), (.08, led + .02), (.30, led + .22), (.62, led + .26), (.72, led + .32), (.72, led + .50), (0, led + .53)])
    rail_open([tuple(np.array(p) + fr.n*.52) for p in line[:6]], led + .52, .95, [(*fr.point(u, .52), .55) for u in ws]); along(line, [(-.45, 9.38)] + ledge(.95, 9.38, 9.92) + [(-.02, 9.95)]); rail_open([tuple(np.array(p) + fr.n*.72) for p in line[:6]], 9.93, .95, [(*fr.point(u, .72), .60) for u in ws])
    along(line, ledge(.62, Z['corn8'], Z['roof'])); poly(offset(line, .53), Z['roof'] + .014, tone=LEAD*1.1)
    g = [(*fr.point(u), .75) for u in ws]; rail_open([tuple(np.array(q) + (.12, -.12)) for q in [(x0 - .24, GAPY - 1.)]] + [(x0 - .12, y0 - .12)] + [tuple(np.array(p) + fr.n*.12) for p in line[1:5]] + [(x1 + .12, y0 - .12), (x1 + .12, y1)], Z['roof'], .88, g + [(x0 - .12, y0 + 3.6 + 4.4*i, .9) for i in range(8)])
    # ground floor: open arches to the avenue and to the gap, a deep dark walk behind them
    lo = Side(x0 - .30, y0 - .30, -90, L + .6, [], [], 1700); arcade(lo, [2.35, 6.7, 11.0, 15.3], 1.70, .9, 1700, 9.62, corner=-1)
    with lo.frame(): [big_glass(u, 1.70, .85) for u in (2.35, 6.7, 11.0, 15.3)]
    sd = Side(x0 - .30, GAPY - OUT + .8, 180, GAPY - OUT + .8 - y0 + .30, [], [], 1720); cc = [3.4 + 5.0*i for i in range(7)]; cc = [u for u in cc if u + 2 < sd.long]; arcade(sd, cc, 1.75, .9, 1720, 9.62, corner=-1)
    with sd.frame(): [big_glass(u, 1.75, .85) for u in cc]
    nn = Side(x1 + .30, y0 - .30, 0, y1 - y0 + .6, [], [], 1740); cc = [3.4 + 5.2*i for i in range(8)]; arcade(nn, cc, 1.6, .6, 1740, 9.62, corner=-1)
    with nn.frame(): [big_glass(u, 1.6, .55) for u in cc]
    wd = Side(x1 + .30, y1 + .30, 90, x1 - WE + .3, [], [], 1760); arcade(wd, [5.1], 1.8, .6, 1760, 9.62, corner=-1)
    with wd.frame(): big_glass(5.1, 1.8, .55)
    # the pavilion at the back: two tall chimneys that run down the wall, iron grilles
    with w.frame():
        for a, b in ((1.17, 2.85), (8.10, 10.65)):
            for z0, z1 in ((9.9, 40.6),): box(a, b, -1.5, .32, z0, z1, bevel=0)
            q = [(a, -1.5), (a, .32), (b, .32), (b, -1.5)]; m.moulding(q, [(0, 40.35), (.06, 40.40), (.09, 40.55), (.24, 40.76), (.28, 40.78), (.28, 41.0), (0, 41.05)], True); quad([(a - .02, -1.52, 41.045), (b + .02, -1.52, 41.045), (b + .02, .34, 41.045), (a - .02, .34, 41.045)], (0, 0, 1), tone=m.TRIM*.55)
            m.moulding(q, [(0, 38.9), (.06, 38.93), (.06, 39.05), (0, 39.08)], True)
        for u in (3.55, 7.55):
            box(u - .42, u + .42, .0, .03, 26.2, 32.9, mat='HeroPaint', tone=IRON, bevel=0)
            for i in range(12): z = 26.45 + .52*i; m.solid(m.disc(u, z + .13, .20, 10), .02, .06, 'HeroPaint', IRON*2.4); [m.tube([(u + s*x, .05, y_) for x, y_ in c.curl((.24, z + .12), .15, 90, 1.1, 8, 1)], .02, 3, 'HeroPaint', IRON*2.4) for s in (-1, 1)]
        box(2.85, 8.10, -.9, .0, 34.6, 35.6, bevel=0)
    z0, z1 = 34.72, 38.85
    q = 1/.62; mansard((fr.point(1.25), fr.point(mid[0] - .5)), 1.2, 3.1, z0, z1, (q, 1)); mansard((fr.point(mid[0], P), fr.point(mid[1], P)), .75, 2.35, z0, z1); mansard((fr.point(mid[1] + .5), fr.point(L - 1.25)), 1.2, 3.1, z0, z1, (1, q))
    mansard((gapside.point(16.6), gapside.point(gapside.long - 1.25)), 1.2, 3.1, z0, z1, (1, q)); mansard((north.point(1.25), north.point(north.long - 1.8)), 1.2, 3.1, z0, z1, (q, 1)); mansard((w.point(2.9), w.point(8.1)), .55, 2.4, z0, 39.2, (0, 0))
    flat = [(x0 + 3., y0 + 3.), (x1 - 3., y0 + 3.), (x1 - 3., y1 - 2.2), (WE - .3, y1 - 2.2), (WE - .3, GAPY + .8), (x0 + 3., GAPY + .8)]; poly(flat, z1 - .1, mat='HeroRoof', tone=LEAD); skirt(flat, z0 - .2, z1 - .1)
    for u, d in ((2.6, -1.05), (16.1, -1.05)):
        with fr.frame(d): dormer(u, back=2.6)
    for i in range(6):
        with gapside.frame(-1.05): dormer(17.9 + 3.0*i, back=2.6)
    for i in range(9):
        with north.frame(-1.05): dormer(4.6 + 4.1*i, back=2.6)
    with fr.frame(P): pediment(ws[3])
    chimney(x0 + 5.4, y0 + 2.6, 0, 1.35, 2.6, top=41.2); chimney(x0 + 14.9, y0 + 2.6, 0, 1.35, 2.6, top=41.2)
    with look_to(x0 + 5.6, y0 + 32.5, 0): house(6.2, 7.5, 38.7, 42.0)


# --- everything ----------------------------------------------------------------------------------------------------------------------------------------------
def walk():
    """The covered walk behind the arches of the avenue front, open to the street."""
    s = lf; back, zc, dp = -5.30, 9.60, 1.55; X = [-33.30 + 4.98*i for i in range(9)]; a, b = _l(-36.45), _l(9.72); wb = (a - .9, b + .9)
    with s.frame():
        W, F = c.fill([c.closed([(wb[0], -1.), (wb[1], -1.), (wb[1], zc + .02), (wb[0], zc + .02)])] + [c.closed(m.grow(arch(_l(x), 1.86, .10, Z['spring'], 20), -.003)) for x in X]); put('HeroStone', np.stack([W[:, 0], np.full(len(W), -dp), W[:, 1]], 1), np.tile([0, -1., 0], (len(W), 1)), F, W/m.TILE, m.TRIM)
        for i in range(10):                                              # ceiling beams, floor slabs
            u0, u1 = wb[0] + i*(wb[1] - wb[0])/10, wb[0] + (i + 1)*(wb[1] - wb[0])/10; quad([(u0, back - .02, zc), (u1, back - .02, zc), (u1, -dp + .02, zc), (u0, -dp + .02, zc)], (0, 0, -1), tone=m.TRIM*.85)
        for x in X: u = _l(x) + 2.49; box(u - .5, u + .5, back - .02, -dp + .02, zc - .55, zc + .02, bevel=.01); lamp(_l(x), (back - dp)/2, zc)
        box(_l(X[0]) - 2.99, _l(X[0]) - 1.99, back - .02, -dp + .02, zc - .55, zc + .02, bevel=.01)
        for u, e in ((wb[0], 1), (wb[1], -1)): quad([(u, back - .02, -1), (u, -dp + .02, -1), (u, -dp + .02, zc + .02), (u, back - .02, zc + .02)], (e, 0, 0))
        n = 46; m_ = np.linspace(wb[0], wb[1], n + 1)
        for u0, u1 in zip(m_[:-1], m_[1:]):
            for d0, d1 in zip(np.linspace(back - .02, .35, 7)[:-1], np.linspace(back - .02, .35, 7)[1:]): quad([(u0, d0, .12), (u1, d0, .12), (u1, d1, .12), (u0, d1, .12)], (0, 0, 1), 'HeroStep', np.array([.40, .37, .33])*dice.uniform(.88, 1.08))
        quad([(wb[0], .35, DEEP), (wb[1], .35, DEEP), (wb[1], .35, .12), (wb[0], .35, .12)], (0, 1, 0), 'HeroStep', np.array([.40, .37, .33]))
    with s.frame(back):
        H = [arch(_l(x), 1.28, .10, 5.6, 18) for x in X]; stones(*wb, .10, zc + .02, H, 632, (-1, -1), zs=courses(.10, zc + .02, .60))
        for i, (x, p) in enumerate(zip(X, H)):
            m.around(m.grow(p, -.003), [(0, -.35), (0, .03), (.24, .03), (.26, 0)], 0., stone=.8); box(_l(x) - 1.29, _l(x) + 1.29, -.36, .05, -.4, .135, mat='HeroStep', tone=STEP, bevel=.006); m.window(p, -.25, (.25, .5, .75) if i != 4 else (.5,), (.33, .56, .77), .10, .07, BROWN if i == 4 else DARK, LOBBY, .10, False)
        for x in X:
            u = _l(x) + 2.49; box(u - .42, u + .42, -.02, .16, .12, zc - .5, bevel=.01); box(u - .48, u + .48, -.02, .22, .12, .62, bevel=.01); box(u - .48, u + .48, -.02, .22, zc - .82, zc - .5, bevel=.01)


def fence(p, q, z, h=.78, pitch=1.7):
    """Black iron on the terrace wall: posts, two rails, in each field a ring on two crossed bars (photograph of 2012)."""
    p, q = np.array(p), np.array(q); l = np.linalg.norm(q - p); n = max(1, round(l/pitch)); t = (q - p)/l; at_ = lambda s, y: (*(p + t*s)*(1, -1), z + y)
    for y, r in ((h, .024), (h - .11, .012), (.09, .016)): m.tube([at_(0, y), at_(l, y)], r, 5, 'HeroPaint', IRON)
    for i in range(n + 1): s = l*i/n; m.tube([at_(s, -.02), at_(s, h + .05)], .030, 6, 'HeroPaint', IRON); m.turned(*(p + t*s)*(1, -1), [(.004, z + h + .04), (.042, z + h + .08), (.030, z + h + .12), (.004, z + h + .14)], 8, False, 'HeroPaint', IRON)
    for i in range(n):
        a, b, k = l*i/n + .03, l*(i + 1)/n - .03, l*(i + .5)/n; lo, hi = .09, h - .11; mid = (lo + hi)/2
        for u, v in (((a, lo), (b, hi)), ((a, hi), (b, lo))): m.tube([at_(*u), at_(*v)], .009, 4, 'HeroPaint', IRON)
        for r in (.20, .11): m.tube([at_(k + r*cos(tau*j/14), mid + r*sin(tau*j/14)) for j in range(15)], .010, 4, 'HeroPaint', IRON)
        for u in (k - .42, k + .42): m.tube([at_(u, lo), at_(u, hi)], .008, 4, 'HeroPaint', IRON)


TX, TY0, TY1, TZ = -54.9, -20.6, 19.2, .42                               # the low terrace before the south arches: its front, its ends, the top of its wall
def terrace():
    """A pale stone wall with a clipped hedge and a black fence on it, white tubs; the square lies one to two metres lower."""
    with look_to(TX, (TY0 + TY1)/2, 180):
        w = (TY1 - TY0)/2; stones(-w, w, DEEP, TZ - .10, seed=1810, zs=np.concatenate([[DEEP], np.linspace(-1.7, TZ - .10, 5)])); box(-w - .05, w + .05, -.46, .06, TZ - .10, TZ, bevel=.012)
    for y, deg in ((TY0, -90), (TY1, 90)):
        l = 6.4
        with look_to(TX + l/2, y, deg): stones(-l/2, l/2, DEEP, TZ - .10, seed=1811 + deg, zs=np.concatenate([[DEEP], np.linspace(-1.7, TZ - .10, 5)])); box(-l/2 + .35, l/2, -.40, .055, TZ - .101, TZ - .001, bevel=.012)
    x1 = TX + 6.4; box(TX + .05, x1, -TY1 + .05, -TY0 - .05, DEEP + .1, .03, mat='HeroStep', tone=STEP, bevel=0)
    fence((TX + .20, TY0 + .2), (TX + .20, TY1 - .2), TZ); fence((TX + .20, TY0 + .2), (x1 - .2, TY0 + .2), TZ)
    clipped.hedge([(TX + .95, TY0 + 5.5, .03), (TX + .95, TY1 - 1., .03)], .75, 1.02, each=110, size=.11, step=.4)
    for y in (-13.2, -6.6, 5.2, 11.8):
        m.turned(TX + 1.9, -y, [(.01, .03), (.30, .03), (.30, .10), (.20, .16), (.16, .24), (.26, .40), (.46, .66), (.52, .72), (.52, .78), (.44, .78), (.40, .70), (.01, .69)], 20, False, 'HeroStone', m.TRIM*(1.05, 1.12, 1.3)); clipped.ball(TX + 1.9, y, .70, .36, .62, sunk=.05)


def lamp(u, d, z):
    """A hanging lantern in the walk."""
    m.tube([(u, d, z), (u, d, z - 1.1)], .015, 4, 'HeroPaint', IRON); m.turned(u, d, [(.02, z - 2.0), (.14, z - 1.95), (.20, z - 1.5), (.24, z - 1.45), (.10, z - 1.2), (.02, z - 1.1)], 6, True, 'HeroPaint', IRON); m.turned(u, d, [(.15, z - 1.90), (.21, z - 1.52)], 6, True, 'HeroGlow', (1., .80, .52))


def inside():
    """Plain closed bodies half a metre behind the walls: whatever look slips through a joint ends on them."""
    def body(pts, z0, z1):
        poly(pts, z1, tone=fs.CORE); poly(pts, z0, False, tone=fs.CORE)
        for a, b in zip(pts, pts[1:] + pts[:1]): l = hypot(b[0] - a[0], b[1] - a[1]); quad([(a[0], -a[1], z0), (b[0], -b[1], z0), (b[0], -b[1], z1), (a[0], -a[1], z1)], ((b[1] - a[1])/l, (b[0] - a[0])/l, 0), tone=fs.CORE)
    def cut_corners(pts, which, by=1.25):
        """The slanted walls beside the round towers run through these corners: cut them off, or a dark strip shows from top to bottom."""
        out = []
        for i, p in enumerate(pts):
            if p not in which: out.append(p); continue
            for q in (pts[i - 1], pts[(i + 1) % len(pts)]): l = hypot(q[0] - p[0], q[1] - p[1]); out.append((p[0] + (q[0] - p[0])*by/l, p[1] + (q[1] - p[1])*by/l))
        return out
    e = .47; x0, x1, y0, y1 = XS + e, XE - e, YF + e, YW - e; ta, tb = T1[0] + 3.5, T3[0] - 3.5; ya, yb = T1[1] + 3.5, T2[1] - 3.5
    main = [(ta, y0), (tb, y0), (tb, ya), (x1, ya), (x1, GAPY + e), (WE - .5, GAPY + e), (WE - .5, y1), (ta, y1), (ta, yb), (x0, yb), (x0, ya), (ta, ya)]; body(cut_corners(main, ((ta, y0), (tb, y0), (x1, ya), (x0, yb), (x0, ya))), 11.3, 34.5)
    q = 6.5; body([(T1[0] + q, y0 + 3.7), (T3[0] - q, y0 + 3.7), (T3[0] - q, T3[1] + q), (x1 - 3.7, T3[1] + q), (x1 - 3.7, GAPY + 2.), (WE - .5, GAPY + 2.), (WE - .5, y1 - 2.6), (T2[0] + q, y1 - 2.6), (T2[0] + q, T2[1] - q), (x0 + 3.7, T2[1] - q), (x0 + 3.7, T1[1] + q), (T1[0] + q, T1[1] + q)], 34.6, 38.9)
    yf = lf.y + 5.75; body([(ta, yf), (tb, yf), (tb, ya + .5), (x1, ya + .5), (x1, GAPY + .6), (WE - .5, GAPY + .6), (WE - .5, y1), (ta, y1), (ta, yb), (x0 + .5, yb), (x0 + .5, ya), (ta, ya)], .2, 11.0)
    wing_ = [(WX0 + e, WY + e), (WX1 - e, WY + e), (WX1 - e, YW + .35 - e), (WE + .3, YW + .35 - e), (WE + .3, GAPY + .5), (WX0 + e, GAPY + .5)]; body([(x + (.35 if x < 30 else -.35 if x > 45 else 0), y + (.35 if y < 0 else 0)) for x, y in wing_], .2, 9.7); body(wing_, 9.7, 34.5)
    body([(WX0 + 3.3, WY + 3.3), (WX1 - 3.3, WY + 3.3), (WX1 - 3.3, YW - 2.3), (WX0 + 3.3, YW - 2.3)], 34.6, 38.6)


def build(parts=None):
    todo = dict(walls=lambda: [side_walls(s) for s in (front, south, west, east, gap)], towers=lambda: [tower_walls(k) for k in ARCS], rings=rings, ground=lower, roofs=roofs, domes=lambda: [dome(k) for k in ARCS], wing=wing, terrace=terrace, inside=inside)
    for k, f in todo.items():
        if parts is None or k in parts: f()


def lower():
    """Ground floor walls, arches, towers, terrace."""
    X = [-33.30 + 4.98*i for i in range(9)]; arcade(lf, [_l(x) for x in X], 1.86, 1.55, 610, sill=False); walk()
    cs, rs = (-8.60, -3.25, 3.25, 8.60), (1.70, 2.10, 2.10, 1.70); cc = [ls.long/2 + q for q in cs]; arcade(ls, cc, rs, .55, 650)
    with ls.frame(): [big_glass(u, r, .50) for u, r in zip(cc, rs)]
    cc = [u for u, k in west.wins if k == 'M']; arcade(lw, cc, 1.55, .55, 690)
    with lw.frame(): [big_glass(u, 1.55, .50) for u in cc]
    cc = [2.75 + 4.98*i + (B - LB) for i in range(5)]; arcade(le, cc, 1.75, .8, 730)
    with le.frame(): [big_glass(u, 1.75, .75) for u in cc]
    g2 = Side(XE + OUT, GAPY - OUT, -90, WX0 - XE - OUT, [], [], 760); LIFT[0] = .004; arcade(g2, [g2.long/2], 1.9, .8, 760); LIFT[0] = 0.
    with g2.frame(): big_glass(g2.long/2, 1.9, .75)
    for k in ARCS: tower_foot(k)
    e_ = Side(WE, YW - .4, 0, OUT + .4, [], [], 780)
    with e_.frame(): stones(0, e_.long, DEEP, Z['corn'] + .1, (), 780, (-1, 1), zs=np.concatenate([[DEEP], courses(.10, Z['corn'] + .1, .56)])); pier_trim(0, e_.long, 0, False, False, -1)
    L = low_outline(); d = 1.12; along(L, ledge(d, Z['corn'], Z['terr'])); poly(offset(L, d - .10), Z['terr'] + .01, tone=m.TRIM*.72)
    g = [(*s_.point(u, OUT + d - .30), 1.30) for s_ in (front, south, west, east) for u, k in s_.wins if k == 'M'] + [(*south.point(_c, OUT + d - .3), .9)]
    parapet(offset(L, d - .30), Z['terr'], .94, g + sum([tower_groups(k, RL + d - .30, 2.0) for k in ARCS], []))
    with lf.frame(.22):                                                # flat piers with a cap in the middle of the avenue front
        for x in (-20.83, -15.87, -10.89, -5.85):
            u = _l(x); box(u - .42, u + .42, -.05, .10, Z['plinth'], 9.85, bevel=.01); m.moulding([(u - .42, -.02), (u - .42, .10), (u + .42, .10), (u + .42, -.02)], [(0, 9.42), (.05, 9.46), (.05, 9.60), (.12, 9.72), (.15, 9.74), (.15, 9.86), (0, 9.90)], caps=False)
        m.moulding([(_l(-21.35), 0), (_l(-5.33), 0)], [(0, 9.92), (.10, 9.94), (.12, 10.06), (0, 10.10)])
    with front.frame(P):
        for x in (-19.0, -15.3, -11.4, -7.7): m.tube([(_f(x), 1.45, 11.9), (_f(x), 1.62, 12.9), (_f(x), 2.35, 17.2)], .035, 6, 'HeroPaint', (.55, .55, .53)); m.turned(_f(x), 2.35, [(.01, 17.15), (.06, 17.2), (.06, 17.28), (.01, 17.34)], 8, False, 'HeroPaint', (.5, .4, .2))
    e = radians(281); kiosk(T1[0] + 5.6*cos(e), T1[1] + 5.6*sin(e), 281); kiosk(T3[0] + 5.6*cos(radians(-101)), T3[1] + 5.6*sin(radians(-101)), -101)


def hull():
    h = m.hull_box; out = OUT
    h(TX - .05, XS, TY0 - .05, TY1 + .05, DEEP, .05); h(TX - .05, TX + 1.35, TY0 - .05, TY1 + .05, DEEP, 1.05)
    h(front.x, T3[0] - B, lf.y + 5.3, GAPY, DEEP, 11.); h(XS - OUT - .1, front.x + .6, T1[1] - LB, T2[1] + LB, DEEP, 11.)
    h(T1[0] + 2, XE + OUT + .1, T3[1] + 2, YW + OUT + .1, DEEP, 11.); h(XE, WE + .5, GAPY - OUT - .1, YW + OUT + .1, DEEP, 11.); h(WX0 - .45, WX1 + .45, WY - .45, YW + .8, DEEP, 9.9)
    X = [-33.30 + 4.98*i for i in range(9)]; e = [lf.x - 1.2] + [x + s*1.74 for x in X for s in (-1, 1)] + [lf.x + lf.long + 1.2]
    for a, b in zip(e[::2], e[1::2]): h(a, b, lf.y - .15, lf.y + 1.55, DEEP, 6.)
    h(e[0], e[-1], lf.y - .1, lf.y + 6., 8.4, 11.)
    for c_, *_ in ARCS.values(): m.hull_prism([(c_[0] + (RL + .15)*cos(tau*i/16), c_[1] + (RL + .15)*sin(tau*i/16)) for i in range(16)], DEEP, 11.)
    # above the ground floor: walls, terraces, balconies, roofs
    x0, x1, y0, y1 = OUTER; h(x0, XE + 2.3, y0, y1, 11., 12.8); h(XE, WE, GAPY - 2.3, y1, 11., 12.8); h(XS - 1.5, XE + 1.5, YF - 1.5, YW + 1.5, 12.8, 35.5); h(XE, WX0, GAPY - 1.2, YW + 1.5, 12.8, 35.5)
    h(WX0 - .7, x1, WY - 1.2, YW + 1.2, 9.9, 35.5); h(XS + 2., XE - 2., YF + 2.5, YW - 1.5, 35.5, 39.3); h(WX0 + 2, WX1 - 2, WY + 2.5, YW - 1.5, 35.5, 39.0)
    for c_, *_ in ARCS.values(): m.hull_prism([(c_[0] + 4.2*cos(tau*i/12), c_[1] + 4.2*sin(tau*i/12)) for i in range(12)], 35., 39.8); h(c_[0] - 1.1, c_[0] + 1.1, c_[1] - 1.1, c_[1] + 1.1, 39.8, 45.6)
    h(-19.1, -6.9, YW - 2.6, YW + .5, 35.5, 43.3)


OUTER = (-48.2, 47.4, -24.6, 23.2)                                        # corrected by build.py to the outer lines of the finished house
