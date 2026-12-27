"""The Hilton: a tall slab with a bent glass front, cream strips at every floor, a round glass body that grows out of it towards the top, a cream foot of four floors and a
round canopy over the drive. Axes as in shape.py: the front looks to -y."""
import numpy as np
from math import hypot, pi, tau, cos, sin, radians, ceil
import mason as m, carve as c, painted as P, lattice, curtain as cw
from mason import lin, put
from slats import beams
import shape, clipped as green
from shape import front, XL, XLs, XR, XRs, NB, SB, SBx, BACK, BASE, STRIP, BAND, GLASS, ROOF, SLOT, end_x, cone_edge

CREAM = lin('d6c4a0'); PALE = lin('d8d2c2'); LINE = (.024, .030, .036); BLACK = (.010, .013, .018); BROWN = (.030, .024, .020)
dice = np.random.default_rng(2011)


# --- small tools ---------------------------------------------------------------------------------------------------------------------------------------
def shifted(pts, o):
    """An open line moved outwards (to the right of the way one walks), corners on the mitre."""
    p = np.array(pts, float); t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); a = np.concatenate([n[:1], n]); b = np.concatenate([n, n[-1:]]); v = a + b
    return p + o*v/np.maximum((v*b).sum(1), .3)[:, None]


class Walk:
    """An outline with windows in it: corners, and for each piece between two corners what is cut out."""
    def __init__(self, start): self.p, self.cells = [tuple(start)], {}
    def to(self, *q):
        for x in q:
            if hypot(x[0] - self.p[-1][0], x[1] - self.p[-1][1]) > .02: self.p.append(tuple(x))
        return self
    def bays(self, line, s0, s1, centres, wide, bay, gap=None):
        """line(s) -> point. A flat piece `wide` round each centre, filled by bay(width); pieces between them by gap(width)."""
        self.to(line(s0)); d = 1 if s1 > s0 else -1; last = s0
        def fill(f, a, b):
            q = line(b); w = hypot(q[0] - self.p[-1][0], q[1] - self.p[-1][1]); i = len(self.p) - 1; self.to(q)
            if f and w > .3 and len(self.p) - 1 > i: self.cells.setdefault(i, []).extend(f(w))
        for k, s in enumerate(centres): a, b = s - d*wide/2, s + d*wide/2; fill(gap, last, a); fill(bay[k] if isinstance(bay, list) else bay, a, b); last = b
        fill(gap, last, s1); return self
    def lay(self, rows, **k):
        P.skin(self.p, rows, {i: [rect(*q[1:5]) for q in L] for i, L in self.cells.items()}, smooth=.9, **k)
        for i, L in self.cells.items():
            with P.side(self.p[i], self.p[i + 1]):
                for q in L: opening(*q)


def rect(u0, u1, z0, z1): return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
def straight(a, b): a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); return (lambda s: tuple(a + (b - a)*s/l)), l


def pane(u0, u1, z0, z1, d, cells, tone=(.62, .60, .56)):
    """One closed pane in a wall, with a room painted on it."""
    k = int(dice.choice(cells)); t = dice.normal(0, .0022, 2); n = np.array([t[0], 1., t[1]]); f = dice.uniform(.86, 1.)
    uv = (np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + [k % 8, k//8])/[8, 4]; put('Glass', [(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]], uv, np.array(tone)*f)


def opening(kind, u0, u1, z0, z1, fine=48):
    """What sits in a hole of the cream wall."""
    q = m.grow(rect(u0, u1, z0, z1), -.003); T = CREAM*dice.uniform(.96, 1.04); w, h = u1 - u0, z1 - z0
    if kind == 'glass':
        d = -.28; m.around(q, [(0, d - .12), (0, .035), (.12, .035), (.135, -.05)], 0., skip_foot=False, tone=T, stone=9.); m.flat(m.grow(q, .03), d - .11, 'Dark', BLACK)
        n = max(1, round(w/1.25)); U = np.linspace(u0, u1, n + 1); Z = [z0, z0 + .66*h, z1] if h < 4 else [z0, z0 + 2.45, z1]; room = [20, 21, 22, 23, 1, 7] if h > 4 else np.arange(24)
        for a, b in zip(U[:-1], U[1:]):
            for e, f in zip(Z[:-1], Z[1:]): pane(a, b, e, f, d, room)
        for a in U: m.box(a - .035, a + .035, d - .05, d + .05, z0, z1, mat='Frame', tone=LINE, bevel=0)
        for e in Z: m.box(u0, u1, d - .05, d + .042, e - .035, e + .035, mat='Frame', tone=LINE, bevel=0)
    elif kind == 'sunk': m.around(q, [(0, -.12), (0, .005), (.030, .005), (.034, -.03)], 0., skip_foot=False, tone=T, stone=9.); m.flat(m.grow(q, .02), -.09, 'HeroStone', T*.97)
    else:
        m.around(q, [(0, -.32), (0, .03), (.10, .03), (.10, .05), (.20, .05), (.215, -.05)], 0., skip_foot=False, tone=T, stone=9.); m.flat(m.grow(q, .03), -.24, 'Dark', BROWN); star((u0 + u1)/2, (z0 + z1)/2, w/2, h/2, fine, T)


def star(u, z, a, b, n, tone):
    """The lattice in the square windows: two waves round the middle that cross eight times, tied to the frame by pairs of bars."""
    w = np.linspace(0, tau, n, endpoint=False); wide = .062*a/.95; L = []; E = lambda r, t: np.stack([u + a*r*np.cos(t), z + b*r*np.sin(t)], 1)
    for s in (1, -1): L.append((E(.60 + s*.135*np.cos(4*w), w), True))
    for k in range(4):
        t = k*pi/2; q = np.array([cos(t), sin(t)]); r = np.array([-q[1], q[0]])
        for s in (-.17, .17): L.append((np.array([(u + a*(q[0]*x + r[0]*s), z + b*(q[1]*x + r[1]*s)) for x in (1., .70)]), False))
        q = np.array([cos(t + pi/4), sin(t + pi/4)])*2**.5
        for e, f in ((.46, 1.), (1., .46)): x, y = np.sign(q); L.append((np.array([(u + a*x*(e if e < 1 else 1.), z + b*y*(f if f < 1 else 1.)), (u + a*x*(e if e < 1 else .47), z + b*y*(f if f < 1 else .47))]), False))
    [c.bars(L[a:b], wide*w, d, .05, 'HeroStone', tone*1.02) for a, b, w, d in ((0, 1, .96, -.054), (1, 2, 1., -.060), (2, None, .97, -.066))]          # each a hair behind the other, so that no two faces lie in one plane


def skin(pts, rows, **k): P.skin(pts, rows, smooth=.9, **k)


def glass(pts, rows, wide=1.18, tone=(1., 1., 1.), shut=False, bars=None, lines=True, kind=None, inside=None, tilt=.0010, up=None):
    """A curtain wall along an outline. rows: (from, to, kind). bars: from-to of the uprights, else one for each row."""
    p = np.array(pts, float); p = np.concatenate([p, p[:1]]) if shut else p; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; A = np.unique(np.concatenate([np.linspace(a, b, max(1, round((b - a)/wide)) + 1) for a, b in zip(s[:-1], s[1:])]).round(5))
    t = np.diff(p, axis=0)/np.diff(s)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1)
    def at(a, z): i = np.clip(np.searchsorted(s, a, side='right') - 1, 0, len(t) - 1); q = p[i] + t[i]*(a - s[i])[..., None]; return np.concatenate([q, np.broadcast_to(z, a.shape)[..., None]], -1)
    for i in range(len(t)):          # each straight piece on its own, so that a corner stays a corner
        e = A[(A >= s[i] - 1e-4) & (A <= s[i + 1] + 1e-4)]; f = lattice.Face(lambda a, z, i=i: np.concatenate([p[i] + t[i]*(a - s[i])[..., None], np.broadcast_to(z, a.shape)[..., None]], -1), (*n[i], 0.), inside); lay_glass(f, e, rows, tone, bars, lines, tilt, posts=not shut and i == len(t) - 1, thin=.006*(i % 2))


def lay_glass(f, A, rows, tone=(1., 1., 1.), bars=None, lines=True, tilt=.0010, skip=None, posts=True, thin=0.):
    b0, b1, k = zip(*rows); lattice.panes(f, A, b0, b1, kind=list(k), tone=tone, tilt=tilt, bow=.0016, even=.030); B = bars or [(a, b) for a, b, _ in rows]
    lattice.uprights(f, A if posts else A[:-1], [a for a, _ in B], [b for _, b in B], .055, .030, .06, tone=LINE)
    Z = sorted({round(z, 4) for a, b, _ in rows for z in (a, b)}); lattice.ledges(f, A, Z, .055 - thin, .024 - thin, .06, tone=LINE) if lines else None


# --- heights of the glass rows -------------------------------------------------------------------------------------------------------------------------
def storeys(z0, z1):
    """Rows between two heights: a narrow strip at each floor, tall panes, and a low pane under the next floor."""
    R = []
    for i in range(-5, 24):
        z = STRIP[0] + 3.15*i; R += [(z - .28, z + .28, 'strip'), (z + .28, z + 2.0, 'room'), (z + 2.0, z + 2.87, 'room')]
    return [(max(a, z0), min(b, z1), k) for a, b, k in R if min(b, z1) - max(a, z0) > .12]
TOP = [(BAND[1] - .1, 80.3, 'room'), (80.3, 81.05, 'room'), (81.05, GLASS + .05, 'strip')]
WALL = storeys(BASE - .3, BAND[0] + .1) + TOP


def round_out(x, y, z): return np.hypot(x - shape.AX, y - shape.AY) - shape.radius(z)


# --- outlines -------------------------------------------------------------------------------------------------------------------------------------------
def right_side():
    """From the end of the bent front round the north end to the corner at the back."""
    y = float(front(XRs)); a, b = SLOT[0] - 3.4, SLOT[1] - 3.; return [(XRs, y), (XRs, y + .6), (XR, y + .6), (end_x(a, False), a), (end_x(a, False) - .6, a), (end_x(b, False) - .6, b), (end_x(b, False), b), NB]
def left_side():
    """From the block at the back round the south end to the beginning of the bent front."""
    y = float(front(XLs)); a, b = SLOT; return [(SBx, BACK), (SBx, SB[1]), SB, (end_x(b, True), b), (end_x(b, True) + .6, b), (end_x(a, True) + .6, a), (end_x(a, True), a), (XL, y + .6), (XLs, y + .6), (XLs, y)]
def bent(x0, x1, step=3.): return [(x, float(front(x))) for x in np.linspace(x0, x1, max(2, round(abs(x1 - x0)/step) + 1))]
back_line = lambda x: BACK


def outline(o=0.):
    q = shifted(bent(XLs, XRs) + right_side()[1:] + left_side(), 0.) if not o else np.array(c.inset(c.closed(bent(XLs, XRs) + right_side()[1:] + left_side()[:-1]), o)); return [tuple(x) for x in q]


def halves(z, o, step=3.):
    """The two lines round the house at one height, from the round body to the round body: north part, south part."""
    a, b, e, f = cone_edge(front, z, 1), cone_edge(front, z, -1), cone_edge(back_line, z, 1), cone_edge(back_line, z, -1)
    return shifted(bent(a, XRs, step) + right_side()[1:] + [(e, BACK)], o), shifted([(f, BACK)] + left_side()[:-1] + bent(XLs, b, step), o)


# --- the tall slab --------------------------------------------------------------------------------------------------------------------------------------
def inside():
    """Dark bodies behind all glass, so that no look goes through a joint."""
    cw.slab(outline(-.42), .2, ROOF - .35, 'Dark', BLACK); t = np.linspace(0, tau, 61); k = np.linspace(0, 1, 40)[:, None]; r = lambda z: shape.radius(z) - .34; X, Y = shape.AX + 12.*np.cos(t), shape.AY + 12.*np.sin(t); top = shape.rim(X, Y) - .4; Z = 11. + (top[None] - 11.)*k
    lattice.sheet(np.stack([shape.AX + r(Z)*np.cos(t), shape.AY + r(Z)*np.sin(t), Z], 2), np.stack([np.cos(t), np.sin(t), 0*t], 1)[None].repeat(40, 0), 'Dark', BLACK)


def fronts():
    A = np.linspace(XLs, XRs, 73); f = lattice.Face(lambda a, z: np.stack([a, front(a), np.broadcast_to(z, a.shape)], -1), (0, -1., 0), lambda a, z: np.minimum(round_out(a, front(a), z), np.maximum(z - BASE + .3, np.minimum(a + 7.9, 12.3 - a))))
    pairs = [(z + .28, z + 2.87) for z in STRIP[:-1]] + [(20.8, STRIP[0] - .28), (STRIP[-1] + .28, BAND[0] + .1), (BAND[1] - .1, GLASS + .05)]; lay_glass(f, A, [r for r in WALL if r[2] != 'strip' or r[0] > 80], bars=pairs)
    low = lattice.Face(f.at, (0, -1., 0), lambda a, z: np.minimum(a + 7.9, 12.3 - a)); lay_glass(low, A[(A > -9.5) & (A < 14.)], storeys(12.6, BASE - .3));          # below the last strip the round body does not come out of the front
    vents(f, A, [z for z in STRIP[1:]] + [BAND[0] + .35])
    q = lattice.Face(lambda a, z: np.stack([a, 0*a + BACK, np.broadcast_to(z, a.shape)], -1), (0, 1., 0), lambda a, z: round_out(a, BACK, z)); lay_glass(q, np.linspace(SBx, NB[0], 59), [r for r in WALL if r[2] != 'strip' or r[0] > 80], bars=pairs)
    R, L = right_side(), left_side()
    glass(R[:7], WALL, 1.1, bars=[(20.8, BAND[0] + .1), TOP_B]); glass(R[6:], [r for r in WALL if r[2] != 'strip' or r[0] > 80], bars=pairs)
    glass(L[:4], [r for r in WALL if r[2] != 'strip' or r[0] > 80], bars=pairs); glass(L[3:], WALL, 1.1, bars=[(20.8, BAND[0] + .1), TOP_B])
TOP_B = (BAND[1] - .1, GLASS + .05)


def vents(f, A, floors):
    """Low windows that open, in four columns, under the line below each floor."""
    for x in (-33.4, -29.85, -27.6, -23.5):
        i = np.argmin(abs((A[:-1] + A[1:])/2 - x)); a, b = A[i] + .03, A[i + 1] - .03
        for z in floors:
            z1, z0 = z - 1.18, z - 1.80; q = f.at(np.array([a, b, b, a]), np.array([z0, z0, z1, z1])); n = np.array([0, -1., 0]); q = q + n*.03; mid = q.mean(0)
            for k in range(4): e = q[(k + 1) % 4] - q[k]; e /= np.linalg.norm(e); beams([q[k]], [q[(k + 1) % 4]], np.cross(e, n), n, (-.035, .035), (-.05, .02 + .004*(k % 2)), 'Frame', LINE)


def ribs():
    """The cream strip at every floor."""
    rows = lambda z: [(-.08, z - .28, CREAM), (.24, z - .278, CREAM), (.24, z - .12, CREAM), (.33, z - .08, CREAM), (.33, z + .07, CREAM), (.25, z + .11, CREAM), (.25, z + .25, CREAM*.9), (-.08, z + .28, CREAM)]
    R, L = right_side(), left_side()
    for z in STRIP:
        a, b, e, f = cone_edge(front, z, 1), cone_edge(front, z, -1), cone_edge(back_line, z, 1), cone_edge(back_line, z, -1); lines = [bent(XLs + .012, b), bent(a, XRs - .012), R[6:] + [(15.9, BACK)], [(11.75, BACK), (e, BACK)], [(f, BACK), (-11.35, BACK)], [(-15.95, BACK), (SBx + .3, BACK)], L[:4]]
        for q in lines: skin(q, rows(z), caps=True, step=6.)
    skin(bent(-7.7, 12.1), rows(16.95), caps=True); z = 20.85
    a, b = cone_edge(front, z, -1) + .25, cone_edge(front, z, 1) - .25          # the round body begins here; as long as it is narrow the strip runs on
    for q in (bent(-7.7, a), bent(b, 12.1)) if b - a > .2 else (bent(-7.7, 12.1),): skin(q, rows(z), caps=True)


def crown():
    """The cream band with the square lattice windows, the pale edge of the roof."""
    T = CREAM; z0, z1 = BAND; rows = [(-.36, z0, T), (.20, z0 + .012, T), (.20, z0 + .24, T), (.12, z0 + .30, T), (.12, z0 + .50, T), (.05, z0 + .58, T), (0, z0 + .74, T), (0, z1 - .62, T), (.08, z1 - .55, T), (.08, z1 - .44, T), (.24, z1 - .32, T), (.24, z1 - .06, T*.9), (-.36, z1, T)]
    o = .30; f = lambda x: (x, float(front(x)) - o); mid = 76.28; sq = lambda w, h=.95, half=None: [('lattice', w/2 - (half or h), w/2 + (half or h), mid - h, mid + h, 32)]; thin = lambda w: [('sunk', w/2 - .18, w/2 + .18, 75.1, 77.5)] if w < 1.2 else []
    R, L = shifted(right_side(), o), shifted(left_side(), o)
    a = cone_edge(front, z0, 1); w = Walk(f(a)); w.bays(f, a, XRs + o*0, [7.75, 11.1, 14.4, 17.7, 21.0, 24.3, 27.6, 30.9, 34.75, 38.6], 2.7, sq, thin); w.to(*R[1:3])
    g, l = straight(R[2], R[3]); w.bays(g, 0, l, [l/2 - 1.15, l/2 + 1.15], 1.9, lambda q: sq(q, .62), thin); w.to(*R[4:7]); g, l = straight(R[6], R[7]); w.bays(g, 0, l, [l/2 - 3.1, l/2, l/2 + 3.1], 2.7, sq, thin)
    e = cone_edge(back_line, z0, 1); b = lambda s: (-s, BACK + o); w.bays(b, -R[7][0], -e, [-37.2, -33.75, -30.3, -26.8, -23.35, -19.9], 2.7, sq, thin); w.lay(rows, caps=True, step=3.)
    e = cone_edge(back_line, z0, -1); w = Walk((e, BACK + o)); w.bays(b, -e, -L[0][0], [18.1, 21.4, 24.7, 28.0], 2.6, sq, thin); w.to(L[1]); g, l = straight(L[1], L[2]); w.bays(g, 0, l, [2.0, 5.7, 9.4, 13.1], 2.7, sq, thin); w.to(L[2]); g, l = straight(L[2], L[3]); w.bays(g, 0, l, [2.9, 5.3, 9.0, 11.4, 15.6], 2.2, lambda q: sq(q, .95, .85), thin); w.to(*L[4:7])
    g, l = straight(L[6], L[7]); w.bays(g, 0, l, [l/2 - 1.2, l/2 + 1.2], 2.2, lambda q: sq(q, .95, .85), thin); w.to(L[8]); e = cone_edge(front, z0, -1); w.bays(f, XLs, e, -40.98 + 3.456*np.arange(10), 2.7, sq, thin); w.lay(rows, caps=True, step=3.)
    edge = [(-.40, GLASS, PALE), (.40, GLASS + .012, PALE), (.40, GLASS + .32, PALE), (.50, GLASS + .36, PALE), (.50, ROOF - .02, PALE), (-.40, ROOF, PALE*.9)]
    for q in halves(ROOF, 0.): skin(q, edge, caps=True)
    q = halves(ROOF, -.39); poly = [tuple(x) for x in q[0]] + [tuple(x) for x in q[1]]; P.deck(poly, ROOF - .004, lin('8f8c86'), 'Roof')


def piers():
    """At the back two cream shafts from the ground to over the roof, and the cream wall of the south block."""
    for x0, x1, top in ((11.8, 15.85, 85.9), (-15.9, -11.4, 87.9)):
        y = BACK - 1.2; q = [(x1, y), (x1, BACK + .85), (x0, BACK + .85), (x0, y)]; P.skin(q, P.rust(-3., top, 3.15, CREAM, .035, .035) + [(0, top, CREAM)], None, True); P.deck(q, top, CREAM*.8)
        for k in range(4): P.turned(x0 + .7 + k*(x1 - x0 - 1.4)/3, -(BACK + .3), [(.17, top - .1), (.17, top + .75), (.21, top + .78), (.21, top + .95)], 10, False, 'HeroStone', PALE)
    y = SB[1] + .12; w = Walk((SBx + .1, SB[1] - .3)); w.to((SBx + .1, y)); b = lambda s: (-s, y); hole = lambda q: [('glass', q/2 - .62, q/2 + .62, z + .45, z + 2.75) for z in STRIP[:14]]; w.bays(b, -SBx - .1, 40.4, [33.8], 2.2, hole); w.to((-40.4, SB[1] - .3)); w.lay(P.rust(BASE - .4, STRIP[14] - .27, 3.15, CREAM, .03, .03) + [(0, STRIP[14] - .27, CREAM), (-.4, STRIP[14] - .26, CREAM)])


# --- the round body and the roof ----------------------------------------------------------------------------------------------------------------------
def drum():
    ax, ay = shape.AX, shape.AY; pos = lambda a, z: (ax + shape.radius(z)*np.cos(a/12.), ay + shape.radius(z)*np.sin(a/12.))
    def there(a, z): x, y = pos(a, z); return np.minimum(np.maximum(np.maximum(front(x) - y, y - BACK), z - ROOF + .1), shape.rim(x, y) - z)
    f = lattice.Face(lambda a, z: np.stack([*pos(a, z), np.broadcast_to(z, np.shape(a))], -1), lambda Q: np.stack([Q[..., 0] - ax, Q[..., 1] - ay, 0*Q[..., 0]], -1), there); A = np.linspace(0, tau*12., 61)
    lay_glass(f, A, storeys(BASE - .3, 97.), tone=(.86, .90, .94), bars=[(z, z + 3.15) for z in np.arange(11.27, 97., 3.15)], posts=False)
    t = np.linspace(0, tau, 97); r = shape.radius(94.); X, Y = ax + r*np.cos(t), ay + r*np.sin(t); Z = shape.rim(X, Y); e = np.stack([np.cos(t), np.sin(t), 0*t], 1); up = np.tile([0, 0, 1.], (97, 1)); q = np.stack([X, Y, Z], 1)
    lattice.band(q, e, up, [(-.35, -.05), (.12, -.05), (.12, .22), (-.35, .22)], None, 0., 'Metal', PALE, caps=False); ring = q[:-1, :2] - .3*e[:-1, :2]; z = shape.rim(*ring.T) + .1; k = np.array([.07, .17, 1.]); k /= np.linalg.norm(k)
    cw.lay('Roof', np.concatenate([[[ax, ay, shape.rim(ax, ay) + .1]], np.column_stack([ring, z])]), np.tile(k, (97, 1)), [[0, 1 + i, 1 + (i + 1) % 96] for i in range(96)], np.zeros((97, 2)), lin('8f8c86'))
    # a light hoop on arms round the rim
    hoop = q + 1.0*e + [0, 0, .30]; lattice.band(hoop, e, up, [(-.09, -.03), (.09, -.03), (.09, .03), (-.09, .03)], None, 0., 'Metal', PALE, caps=False); hoop = q + .62*e + [0, 0, .24]; lattice.band(hoop, e, up, [(-.03, -.025), (.03, -.025), (.03, .025), (-.03, .025)], None, 0., 'Metal', PALE, caps=False)
    i = np.arange(0, 96, 2); beams(q[i] + .05*e[i] + [0, 0, .10], q[i] + 1.0*e[i] + [0, 0, .29], np.cross(e[i], up[i]), up[i], (-.03, .03), (-.04, .02), 'Metal', PALE)
    # the cream round house on top
    n = 40; w = np.arange(n)*tau/n; q = np.stack([ax + 1.*0 + 7.9*np.cos(w), ay + 1.2 + 7.9*np.sin(w)], 1); rows = []; T = CREAM*1.06
    for z in (92.2, 93.6, 95.0): rows += [(0, z - .02, T), (-.02, z, T*.6), (0, z + .02, T)]
    P.skin(q, [(0, 88.5, T)] + rows + [(0, 96.2, T), (-.12, 96.36, T), (-.5, 96.42, T)], None, True, smooth=True, step=9.); P.deck(P.cut(q, -.5), 96.42, T*.8)
    for a in w[::2]: d = np.array([cos(a), sin(a), 0]); b = np.array([ax + 7.9*cos(a), ay + 1.2 + 7.9*sin(a), 90.]); beams([b], [b + [0, 0, 6.2]], (-d[1], d[0], 0), d, (-.015, .015), (-.05, .006), 'Frame', T*.45)
    m.tube([(ax - 6.6, -(ay - .6), 96.3), (ax - 6.6, -(ay - .6), 99.2)], .05, 6, 'Metal', (.5, .5, .5))


def roofs():
    """What stands on the roof: a glass floor under a pale flying roof on each side, the glass lift house at the back."""
    for south in (True, False):
        s = -1 if south else 1; x0, x1, tip = (8.5, 31., 5.9); yf = lambda x: float(front(x)) + 3.3; yb = 3.6; X = np.linspace(x0, x1, 8)*s if not south else np.linspace(-34., -8.5, 9); e = X[0] if south else X[-1]; r = (yb - yf(e))/2; my = (yb + yf(e))/2
        w = np.linspace(0, pi, 13)[1:-1]
        if south: q = [(x, yf(x)) for x in X] + [(-5., yf(-8.5) + .5), (-5., yb), (-9., yb), (e, yb)] + [(e - tip*sin(a), my + r*cos(a)) for a in w]
        else: q = [(5., yf(8.5) + .5)] + [(x, yf(x)) for x in X] + [(e + tip*sin(a), my - r*cos(a)) for a in w] + [(e, yb), (9., yb), (5., yb)]
        T = PALE*.96; P.skin(q, [(-.95, 84.35, T), (-.90, 84.352, T), (0, 85.92, T), (-.02, 86.0, T), (-.6, 86.03, T)], None, True, 'Metal', smooth=.8, step=3.); P.deck(P.cut(q, -.95), 84.35, T*.7, 'Metal', up=False); P.deck(P.cut(q, -.6), 86.03, T*.8, 'Metal')
        g = P.cut(q, -2.3); glass([tuple(x) for x in g], [(ROOF - .1, 84.5, 'room')], 1.6, shut=True); cw.slab(P.cut(g, -.35), ROOF - .1, 84.4, 'Dark', BLACK)
        for x, y in P.cut(q, -1.35)[1::2]: m.box(x - .16, x + .16, -y - .16, -y + .16, ROOF - .05, 84.36, tone=CREAM)
        run = np.array(P.cut(q, .004) if False else q); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.concatenate([run, run[:1]]), axis=0), axis=1))]      # joints between the plates of the edge
        for d in np.arange(.8, L[-1], 1.35):
            i = np.searchsorted(L, d) - 1; a, b = run[i], run[(i + 1) % len(run)]; t = (b - a)/np.linalg.norm(b - a); o = np.array([t[1], -t[0]]); h = a + t*(d - L[i])
            if hypot(h[0] - shape.AX, h[1] - shape.AY) > 12.6: k = np.array([*(o*.85), 1.57]); k /= np.linalg.norm(k); f = np.cross([*t, 0], k); f = f if f[:2]@o > 0 else -f; p = np.array([*h, 85.9]); beams([p - k*1.72], [p], (*t, 0), f, (-.012, .012), (-.03, .006), 'Frame', T*.35)
    for x0, x1 in ((7.4, 11.75), (15.9, 23.6)):          # cream frames on the roof at the back, beside the north shaft
        for y in (BACK - .75, BACK - 4.): m.box(x0, x1, -y - .3, -y + .3, 85.0, 85.9, tone=CREAM)
        for x in (x0 + .35, x1 - .35): m.box(x - .3, x + .3, -BACK + 1.05, -BACK + 3.7, 85.05, 85.85, tone=CREAM); [m.box(x - .3, x + .3, -y - .25, -y + .25, ROOF - .05, 85.02, tone=CREAM) for y in (BACK - .75, BACK - 4.)]
    glass([(-9., 3.7), (-9., BACK - .1), (-27., BACK - .1), (-27., 3.7)], [(ROOF - .1, 84.6, 'room'), (84.6, 86.6, 'room')], 1.2, shut=True); box_(-27., -9., 3.7, BACK - .1, 86.6, ROOF); x0, x1, y0, y1, z = -25.8, -18.7, 1., BACK - .35, 88.4
    glass([(x1, y0), (x1, y1), (x0, y1), (x0, y0)], [(ROOF - .1, 85.2, 'room'), (85.2, 88.3, 'room')], 1.2); P.skin([(x0 - .045, y0 + .6), (x0 - .045, y0), (x1 + .045, y0), (x1 + .045, y0 + .6)], [(0, ROOF - .1, PALE*.8), (0, z, PALE*.8)], mat='Metal', caps=True); box_(x0, x1, y0, y1, z, ROOF)


def box_(x0, x1, y0, y1, z, z0):
    """The dark body and the roof edge of a glass house."""
    cw.slab([(x0 + .3, y0 + .3), (x1 - .3, y0 + .3), (x1 - .3, y1 - .3), (x0 + .3, y1 - .3)], z0 - .1, z - .1, 'Dark', BLACK); q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; P.skin(q, [(-.2, z - .06, PALE), (.12, z - .05, PALE), (.12, z + .16, PALE), (-.3, z + .18, PALE)], None, True, 'Metal'); P.deck(P.cut(q, -.3), z + .18, PALE*.7, 'Metal')


# --- the cream foot -----------------------------------------------------------------------------------------------------------------------------------
def plinth(top, o=.14, T=CREAM*.88):
    """The foot of the wall in level courses; it goes on the same way where the ground falls."""
    return [(x + o, z, t) for x, z, t in P.rust(-3., top, .57, T, .012, .012)] + [(o, top, T)]
def joints(line, top, o=.14, step=1.24):
    """Upright joints of the plinth."""
    for a, b in zip(line[:-1], line[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1]); n = round(l/step)
        with P.side(a, b): [m.box(u - .006, u + .006, o - .02, o + .003, -2.98, top - .01, tone=CREAM*.42, bevel=0) for u in (np.arange(1, n)*l/n if n > 1 else ())]
def foot_rows():
    T = CREAM; R = plinth(.42) + [(.06, .50, T), (0, .52, T)]
    for z in (6.25, 11.0, 15.62): h = 2.05 if z < 7 else 1.75 if z < 12 else 1.62; R += [(0, z, T), (.08, z + .02, T), (.08, z + .14, T), (.20, z + .22, T), (.20, z + .42, T*.9), (.05, z + .50, T), (.05, z + h - .52, T), (.10, z + h - .46, T), (.20, z + h - .34, T), (.20, z + h - .14, T*.9), (0, z + h - .05, T)]
    return R + [(0, 20.15, T), (.08, 20.18, T), (.08, 20.34, T), (.20, 20.46, T), (.20, 20.62, T), (.40, 20.76, T), (.40, 21.02, T*.9), (.36, 21.06, T)]


def foot():
    o = .35; f = lambda x: (x, float(front(x)) - o); H = dict(C=(.80, 6.0), B=(8.52, 10.88), A=(13.0, 15.5)); y0, y1 = float(front(XRs)), float(front(XLs)); near = [CX - 11.6, CX + 11.6]
    def bay(half, sq=.95, top='lattice', hide=()): return lambda w: [('glass', w/2 - half, w/2 + half, *H[k]) for k in 'ABC' if k not in hide] + [(top, w/2 - sq, w/2 + sq, 18.7 - sq, 18.7 + sq)]
    def gap(half=.15): return lambda w: [('sunk', w/2 - half, w/2 + half, a, b) for a, b in (*H.values(), (17.62, 19.8))] if w > .7 else []
    n = 9; d = (41.35 - 12.35)/n; w = Walk((12., f(12.)[1] + .6)); w.to(f(12.))
    X = 12.35 + d*(np.arange(n) + .5); w.bays(f, 12., XRs + .15, X, 2.60, [bay(1.12, hide='B' if x < near[1] else '') for x in X], gap(.12))
    w.to((XRs + .15, y0 + .25), (XR, y0 + .25)); g, l = straight((XR, y0 + .25), (end_x(y0 + 1.9, False), y0 + 1.9)); w.bays(g, 0, l, [l/2], 1.2, lambda q: [('sunk', q/2 - .25, q/2 + .25, a, b) for a, b in (*H.values(), (17.62, 19.8))])
    a, b = (end_x(y0 + 1.9, False) + .45, y0 + 1.9), (NB[0] + .45, BACK + .6); g, l = straight(a, b); k = l/5; w.bays(g, 0, l, k*(np.arange(5) + .5), 3.6, bay(1.65), gap(.15))
    y = BACK + .6; r = lambda s: (-s, y); d = 3.75
    for x0, x1, k in ((b[0], 16.1, 6), (11.5, -11.1, 6), (-16.2, SBx + .85, 3)): s = (x0 - x1)/k; w.bays(r, -x0, -x1, [-(x0 - s*(i + .5)) for i in range(k)], 2.9, bay(1.25, top='sunk'), gap(.12))
    x = SBx + .35; w.to((x, y)); y = SB[1] + .6; w.to((x, y)); r = lambda s, y=y: (-s, y); d = (x - SB[0] + .45)/4; w.bays(r, -x, -SB[0] + .45, -x + d*(np.arange(4) + .5), 2.9, bay(1.25, top='sunk'), gap(.12))
    a, b = (SB[0] - .45, SB[1] + .6), (end_x(-10.0, True) - .45, -10.0); g, l = straight(a, b); k = l/6; w.bays(g, 0, l, k*(np.arange(6) + .5), 3.4, bay(1.6), gap(.12)); p = (end_x(-10.0, True), -10.0); q = (XL, y1 + .25); w.to(p)
    g, l = straight(p, q); w.bays(g, 0, l, [l/2], 1.1, lambda q: [('sunk', q/2 - .25, q/2 + .25, a, b) for a, b in (*H.values(), (17.62, 19.8))]); w.to((XLs - .15, y1 + .25), f(XLs - .15)); n = 10; d = (-7.95 + 43.4)/n
    X = -43.4 + d*(np.arange(n) + .5); w.bays(f, XLs - .15, -7.6, X, 2.75, [bay(1.17, hide='B' if x > near[0] else '') for x in X], gap(.13))
    w.to((-7.6, f(-7.6)[1] + .6)); w.lay(foot_rows()); joints(w.p, .42); P.deck(P.cut(w.p, .36), 21.06, CREAM*.8); cw.slab(outline(.30), BASE - .25, BASE + .045, 'HeroStone', CREAM*.8)          # the ledge behind the edge, under the glass


CX, CY, CR = .5, -10., 13.
def canopy():
    """The round roof over the drive, two floors high, on round columns; the glass hall under it."""
    A = np.arange(-86., 86.1, 4.3); q = P.ellipse(CX, CY, CR, CR, A); T = CREAM; wall = [(12.9, -12.6), (-12., -9.6)]
    skin(q, [(-1.0, 6.2, T), (0, 6.212, T), (0, 6.42, T), (.07, 6.48, T), (.07, 6.7, T), (0, 6.76, T), (0, 7.75, T), (.10, 7.84, T), (.22, 7.98, T), (.22, 8.25, T*.9), (-.5, 8.36, T)], step=9.); skin(q, [(-.5, 10.95, T), (.10, 10.962, T), (.10, 11.2, T), (0, 11.28, T), (0, 12.05, T), (.08, 12.10, T), (.08, 12.24, T), (.34, 12.44, T), (.34, 12.8, T*.9), (-.6, 12.92, T)], step=9.)
    body = lambda o: [tuple(x) for x in P.ellipse(CX, CY, CR + o, CR + o, A)] + wall
    P.deck(body(-.6), 12.92, T*.8); P.deck(body(-1.0), 6.2, PALE, 'HeroStone', up=False); cw.slab(body(-.62), 6.5, 12.6, 'Dark', BLACK)
    f = lattice.Face(lambda a, z: np.stack([CX + (CR - .2)*np.sin(a/CR), CY - (CR - .2)*np.cos(a/CR), np.broadcast_to(z, a.shape)], -1), lambda Q: np.stack([Q[..., 0] - CX, Q[..., 1] - CY, 0*Q[..., 0]], -1)); lay_glass(f, np.radians(np.linspace(-86, 86, 33))*CR, [(8.3, 10.98, 'room')])
    a = np.radians(np.array([-75., -50, -25, 0, 25, 50, 75])); X, Y = CX + 11.7*np.sin(a), CY - 11.7*np.cos(a); T = T*1.03; n = 24
    P.turned(X, -Y, [(.62, -3.), (.62, .30), (.56, .34), (.56, .42), (.50, .48), (.44, .54)], 20, False, tone=T); w = np.arange(n*2)*tau/n/2
    for x, y in zip(X, Y):       # fluted shafts
        r = np.where(np.arange(n*2) % 2, .42, .375); s = np.stack([x + r*np.cos(w), y + r*np.sin(w)], 1); P.skin(s, [(0, .5, T), (0, 5.62, T)], None, True, step=9., high=9.)
    P.turned(X, -Y, [(.44, 5.55), (.50, 5.60), (.50, 5.70), (.44, 5.74), (.44, 5.82), (.60, 6.0), (.60, 6.22)], 20, False, tone=T)
    for r, k in ((10.2, 13), (7.2, 9), (4.2, 5)):          # lamps in the ceiling
        for b in np.radians(np.linspace(-68, 68, k)): x, y = CX + r*sin(b), CY - r*cos(b); (y < float(front(x)) - .9) and disc(x, y, 6.185, .13)
    # the hall: glass between the two cream wings, a round door in the middle, one step
    x0, x1 = -7.7, 12.1; f = lattice.Face(lambda a, z: np.stack([a, front(a) - .05, np.broadcast_to(z, a.shape)], -1), (0, -1., 0)); lay_glass(f, np.linspace(x0, x1, 15), [(.10, 2.7, 'bare'), (2.7, 6.25, 'bare')], tone=(.95, .80, .66))
    y = float(front(1.)); k = np.linspace(-90, 90, 9); g = [(1. + 1.7*sin(radians(b)), y - .9*0 - 1.5*cos(radians(b)) - .1) for b in k]; glass(g, [(.10, 2.75, 'bare')], .8, tone=(.95, .80, .66)); s = [(1. + 1.85*sin(radians(b)), y - 1.65*cos(radians(b)) - .1) for b in k] + [(2.85, y + .4), (-.85, y + .4)]; cw.slab(s, 2.72, 3.05, 'Metal', PALE*.5)
    cw.slab([(1. + 1.45*sin(radians(b)), y - 1.25*cos(radians(b)) - .1) for b in k] + [(2.4, y + .4), (-.4, y + .4)], .0, 2.8, 'Dark', BLACK)
    step = [(x, float(front(x)) - 4.) for x in np.linspace(-7., 11., 7)]; q = step + [(11.8, -12.), (-7.4, -10.)]; P.skin(q, plinth(.10, 0.) + [(-.02, .13, CREAM*.88), (-.05, .14, CREAM*.88)], None, True); joints(q[:7], .10, 0.); P.deck(P.cut(q, -.05), .14, PALE*.72)


def planter():
    """Along the avenue, before the south end: a low wall of red-brown stone with a clipped hedge and low green in it."""
    x0, x1, y0, y1 = -50.9, -48.4, -13.8, 13.0; t = np.array((.205, .110, .080)); top = lambda u: .46
    for a, q, k in (((x0, y1), (x0, y0), 3), ((x1, y0), (x1, y1), 1), ((x0 + .27, y0), (x1 - .27, y0), 0), ((x1 - .27, y1), (x0 + .27, y1), 2)): green.low_wall(a, q, k, (lambda u: .458) if k % 2 == 0 else top, -3., .26, .03, tone=t)
    q = np.array([[(x, y, .36) for y in np.linspace(y0 + .1, y1 - .1, 40)] for x in (x0 + .1, -50.2, -49.2, x1 - .1)]); green.cover(q, np.broadcast_to([0, 0, 1.], q.shape), (.085, .115, .035)); green.hedge([(-49.0, y, .34) for y in np.linspace(y0 + .4, y1 - .4, 14)], .75, .54)


def disc(x, y, z, r, n=10):
    """A lamp in the ceiling."""
    w = np.arange(n)*tau/n; cw.lay('Lamp', np.stack([x + r*np.cos(w), y + r*np.sin(w), np.full(n, z)], 1), np.tile([0, 0, -1.], (n, 1)), [[0, i, i + 1] for i in range(1, n - 1)], np.zeros((n, 2)), (.95, .86, .70))


PARTS = (inside, fronts, ribs, crown, piers, drum, roofs, foot, canopy, planter)
def build(parts=None):
    with m.at(0, 0, 2):              # half a turn: see shape.py
        for p in PARTS:
            if not parts or p.__name__ in parts: p()


def hull():
    """The plain body cars bump into. The drive under the round roof stays open."""
    turn = lambda q: [(-x, -y) for x, y in q]; h = lambda q, a, b: m.hull_prism(turn(q), a, b); X = [XLs - .3, -30., -14., -1., 12., 26., XRs + .3]
    for a, b in zip(X[:-1], X[1:]): h([(a, float(front(a)) - .4), (b, float(front(b)) - .4), (b, 9.5), (a, 9.5)], -3., ROOF)
    h([(XLs, -11.4), (XLs, 9.4), (-46.2, 9.4), (-45.2, -10.), (-44.75, -11.4)], -3., ROOF); h([(SBx + .35, 9.4), (SBx + .35, 14.2), (-46.5, 14.2), (-46.2, 9.4)], -3., ROOF); h([(XRs, -14.5), (XR, -14.5), (XR + .3, -13.), (39.6, 9.45), (39., 9.45)], -3., ROOF)
    h([tuple(x) for x in P.ellipse(CX, CY, CR + .2, CR + .2, np.linspace(-86, 86, 13))], 6.2, 12.9); w = np.linspace(0, tau, 17)[:-1]; h([(shape.AX + 12.6*cos(a), shape.AY + 12.6*sin(a)) for a in w], 24., [shape.rim(shape.AX + 12.6*cos(a), shape.AY + 12.6*sin(a)) for a in w])
    for a in np.radians([-75., -50, -25, 0, 25, 50, 75]): x, y = CX + 11.7*sin(a), CY - 11.7*cos(a); h([(x - .5, y - .5), (x + .5, y - .5), (x + .5, y + .5), (x - .5, y + .5)], -3., 6.2)
    h([(-37., -7.5), (-10., -7.), (-10., 3.5), (-37., 3.5)], ROOF, 86.); h([(10., -9.5), (34., -11.), (34., 3.5), (10., 3.5)], ROOF, 86.)
    h([(-50.9, -13.8), (-48.4, -13.8), (-48.4, 13.), (-50.9, 13.)], -3., 1.1)
