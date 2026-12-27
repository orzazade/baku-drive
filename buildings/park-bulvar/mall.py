"""The Park Bulvar mall: four curved metal roofs over white stone walls with dark lines, a glass egg at each end, a glass vault between pointed fins on the avenue, terraces
on the sea side. Axes as in shape.py. Most parts are drawn once, for the avenue side, and once more after half a turn."""
import numpy as np
from math import hypot, pi, tau, cos, sin, radians
import mason as m, painted as P, lattice, curtain as cw
from mason import lin, quads
from curtain import lay, unit
from slats import beams
import shape
from shape import EGG, FIN1, FIN2, FIN2S, FOOT, COURSE

STONE = lin('e4e4e1'); ROOF = np.array([.335, .375, .400]); SOFFIT = lin('6a6f70'); STEEL = lin('9aa09f'); LINE = (.050, .075, .078); BLACK = (.012, .017, .018); STRIPE = (.020, .034, .034); PALE = lin('a9c4c3'); BLUE = lin('44545c')
THICK = 1.15; dice = np.random.default_rng(2010)


# --- small tools ---------------------------------------------------------------------------------------------------------------------------------------
def turned(): return m.at(0, 0, 2)


def shifted(pts, o):
    """An open line moved outwards (to the right of the way one walks), corners on the mitre."""
    p = np.array(pts, float); t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); a = np.concatenate([n[:1], n]); b = np.concatenate([n, n[-1:]]); v = a + b
    return p + o*v/np.maximum((v*b).sum(1), .3)[:, None]


def up(p, z): p = np.asarray(p, float); return np.column_stack([p, np.full(len(p), z)])


def glass(pts, rows, wide=1.5, tone=(1., 1., 1.), kind='room', shut=False, inside=None, bar=.06, lines=True):
    """A curtain wall along an outline, between the heights `rows`. inside(x, y, z): above zero where the wall is there."""
    p = np.array(pts, float); p = np.concatenate([p, p[:1]]) if shut else p; L = np.linalg.norm(np.diff(p, axis=0), axis=1)
    for i, l in enumerate(L):
        t = (p[i + 1] - p[i])/l; A = np.linspace(0, l, max(1, round(l/wide)) + 1); at = lambda a, z, i=i, t=t: np.concatenate([p[i] + t*a[..., None], np.broadcast_to(z, a.shape)[..., None]], -1); g = None if inside is None else (lambda a, z, at=at: inside(*np.moveaxis(at(*np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))), -1, 0)))
        panes_on(lattice.Face(at, (t[1], -t[0], 0.), g), A, rows, tone, kind, bar, lines, last=not shut and i == len(L) - 1)


def panes_on(f, A, rows, tone=(1., 1., 1.), kind='room', bar=.06, lines=True, last=True):
    b0, b1 = rows[:-1], rows[1:]; lattice.panes(f, A, b0, b1, kind=kind, tone=tone, tilt=.0010, bow=.0016, even=.030)
    lattice.uprights(f, A if last else A[:-1], b0, b1, bar, .035, .07, tone=LINE); lines and lattice.ledges(f, A, rows, bar, .028, .07, tone=LINE)


def clad(foot, top, z0, n, course=COURSE, dark=.42, ends=False, tone=STONE):
    """White courses of slabs with a dark line over each, from the line `foot` at z0 up to the line `top`; walls may lean. Behind them a dark body."""
    foot, top = np.array(foot, float), np.array(top, float); h = n*course; at = lambda z: foot + (top - foot)*(z - z0)/h; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(foot, axis=0), axis=1))]
    for k in range(n):
        a, b = z0 + k*course, z0 + (k + 1)*course - (dark if k < n - 1 else 0); p, q = at(a), at(b); pi_, qi = shifted(p, -.55), shifted(q, -.55)
        for i in range(len(p) - 1):
            A, B, C, D = [np.array([*x, z]) for x, z in ((p[i], a), (p[i + 1], a), (q[i + 1], b), (q[i], b))]; g = np.cross(B - A, D - A); T = tone*dice.uniform(.965, 1.03); uv = np.array([(run[i], 0), (run[i + 1], 0), (run[i + 1], b - a), (run[i], b - a)])/2.4 + [0, k*.5]
            cw.plate([A, B, C, D], g, 'White', T, uv=uv); cw.plate([(*q[i], b), (*q[i + 1], b), (*qi[i + 1], b), (*qi[i], b)], (0, 0, 1), 'White', T*.9); cw.plate([(*p[i], a), (*p[i + 1], a), (*pi_[i + 1], a), (*pi_[i], a)], (0, 0, -1), 'White', T*.8)
        if ends:
            for i, j in ((0, 1), (-1, -2)): cw.plate([(*p[i], a), (*q[i], b), (*qi[i], b), (*pi_[i], a)], [*(p[i] - p[j]), 0], 'White', tone)
        if k < n - 1:          # the dark line: a strip of dark panes a little behind
            r, s = shifted(at(b - .05), -.30), shifted(at(b + dark + .05), -.30)
            for i in range(len(r) - 1): A, B, D = np.array([*r[i], b - .05]), np.array([*r[i + 1], b - .05]), np.array([*s[i], b + dark + .05]); cw.plate([A, B, (*s[i + 1], b + dark + .05), D], np.cross(B - A, D - A), 'Frame', STRIPE)


def block(p0, z0, p1, z1, mat='White', tone=STONE, top=True, foot=False):
    """A closed body whose walls may lean: outline p0 at z0, p1 at z1, against the clock."""
    A, B = up(p0, z0), up(p1, z1); n = len(A)
    for i in range(n): j = (i + 1) % n; cw.plate([A[i], A[j], B[j], B[i]], np.cross(A[j] - A[i], B[i] - A[i]), mat, np.asarray(tone)*dice.uniform(.97, 1.02))
    if top: cw.top(p1, z1, mat, np.asarray(tone)*.95)
    if foot: cw.top(p0, z0, mat, np.asarray(tone)*.7, False)


# --- the curved roofs ------------------------------------------------------------------------------------------------------------------------------------
def _spline(y):
    """A smooth curve through the values y at 0, 1, 2 ..."""
    y = np.asarray(y, float); n = len(y); A = np.eye(n); r = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = 1, 4, 1; r[i] = 3*(y[i + 1] - 2*y[i] + y[i - 1])
    c = np.linalg.solve(A, r); b = np.diff(y) - (2*c[:-1] + c[1:])/3; d = np.diff(c)/3
    def f(t): i = np.clip(np.floor(t).astype(int), 0, n - 2); s = t - i; return y[i] + b[i]*s + c[i]*s*s + d[i]*s**3
    return f


class Shell:
    """A roof whose section changes from the fin to its free end, cut off along two curves."""
    def __init__(self, d):
        E = d['end']; self.a, self.bow = d['a'], d['bow']; self.s = np.sign(E[0, 2] - self.a); self.b = (E[:, 2]*self.s).max()*self.s; self.n = len(E) - 1; self.f = [_spline(q) for q in (d['fin'][:, 0], d['fin'][:, 1], E[:, 0], E[:, 1])]; k = np.arange(self.n + 1); t = np.linspace(0, self.n, 281)
        soft = lambda v, h: np.convolve(np.pad(np.interp(t, k, v), h, 'edge'), np.ones(2*h + 1)/(2*h + 1), 'valid'); self.t, self.lo, self.hi = t, soft(d['x0'], 12), soft(E[:, 2], 8); self.face = lattice.Face(self.at, self.out, self.inside, step=.08)
        self.X = np.linspace(min(self.a, self.b), max(self.a, self.b), 240); self.Y = np.linspace(-10, 32, 85); T = np.linspace(0, self.n, 200); Z = []
        for x in self.X: q = self.at(np.full(200, x), T); q = q[self.inside(x, T) >= -.05]; i = np.argmax(q[:, 1]) if len(q) else 0; Z.append(np.interp(self.Y, q[:i + 1, 1], q[:i + 1, 2], left=0., right=0.) if i else 0*self.Y)
        self.Z = np.array(Z)
    def at(self, x, t): t = np.clip(t, 0, self.n); w = np.clip((x - self.a)/(np.interp(t, self.t, self.hi) - self.a), 0, 1)**self.bow; y0, z0, y1, z1 = [g(t) for g in self.f]; return np.stack([x + 0*t, y0 + (y1 - y0)*w, z0 + (z1 - z0)*w], -1)
    def out(self, Q): return np.stack([0*Q[..., 0], (Q[..., 1] - 2.)*.6, Q[..., 2] - 8.], -1)
    def inside(self, x, t): return np.minimum((x - np.interp(t, self.t, self.lo))*self.s, (np.interp(t, self.t, self.hi) - x)*self.s)
    def under(self, x, y):
        """Height of the underside over a spot."""
        i = np.clip((x - self.X[0])/(self.X[1] - self.X[0]), 0, len(self.X) - 1.001); j = np.clip((y - self.Y[0])/(self.Y[1] - self.Y[0]), 0, len(self.Y) - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; Z = self.Z
        return (Z[a, b]*(1 - v) + Z[a, b + 1]*v)*(1 - u) + (Z[a + 1, b]*(1 - v) + Z[a + 1, b + 1]*v)*u - THICK

    def lay(self):
        f = self.face; X = np.arange(np.floor(min(self.a, self.b)), np.ceil(max(self.a, self.b)) + 1.); T = np.concatenate([np.linspace(0, 2, 24, False), np.linspace(2, self.n, self.n*3 - 5)]); tone = ROOF
        for back, flip, mat, c in ((0., 1., 'Roof', tone), (THICK, -1., 'Roof', SOFFIT)): sheet_on(f, X, T, back, flip, mat, c)
        A = np.arange(np.ceil(X[0]*2)/2 + .25, X[-1], .5); A = A[np.abs(A - self.a) > .3]; lattice.uprights(f, A, T[:-1], T[1:], .018, .014, .03, mat='Roof', tone=tone*.50)          # flat sheets, a thin dark joint every half metre
        t = self.t[::3]; edge = lambda q, k: np.interp(t, self.t, q)
        for q, side in ((self.hi, self.s), (self.lo, -self.s)):
            k = t; x = np.interp(k, self.t, q); G, N, _ = f.frame(x, k); d = unit(np.gradient(G, axis=0)); e = np.cross(d, N); e = np.where(e[:, :1]*side < 0, -e, e); self.rim(G, e, N)
        x = np.linspace(self.lo[0], self.hi[0] + .12*self.s, 120); G, N, _ = f.frame(x, np.full(120, 0.)); d = unit(np.gradient(G, axis=0)); e = np.cross(d, N); e = np.where(e[:, 1:2] > 0, -e, e); self.rim(G, e, N, False)
        x = np.linspace(self.lo[-1], self.hi[-1], 5); G, N, _ = f.frame(x, np.full(5, self.n*1.)); d = unit(np.gradient(G, axis=0)); e = np.cross(d, N); e = np.where(e[:, 2:] > 0, -e, e); self.rim(G, e, N, False)
    def skirt(self, to):
        """A wall under the inner edge, down to the flat roof, as far as x = to."""
        x = np.linspace(self.a + .07*self.s, to, 16); G = np.concatenate([self.at(np.full(6, x[0]), np.linspace(2.9, .14, 6)), self.at(x, np.full(16, .14))[1:]])
        for p, q in zip(G[:-1], G[1:]): e = (q - p)*self.s; cw.plate([(p[0], p[1], 21.5), (q[0], q[1], 21.5), q - [0, 0, .5], p - [0, 0, .5]], (e[1], -e[0], 0), 'Metal', PALE*.6)
    def rim(self, G, e, N, joints=True):
        """The edge: a flat strip with joints."""
        G = G.copy(); G[0] -= .10*unit(G[1] - G[0]); G[-1] += .10*unit(G[-1] - G[-2])          # the strips cross at the corners
        h = 0. if joints else .004; lattice.band(G, e, N, [(-.12, -THICK - .03 - h), (.03 + h, -THICK - .03 - h), (.03 + h, .045 + h), (-.12, .045 + h)], None, 0., 'Roof', ROOF*.86, even=0)
        if joints:
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=1))]; at = lambda v, r: np.stack([np.interp(r, s, v[:, i]) for i in range(3)], 1); r = np.arange(.6, s[-1], 1.1); p, a, b = at(G, r), unit(at(e, r)), unit(at(N, r)); beams(p - b*(THICK + .02), p + b*.035, np.cross(a, b), a, (-.012, .012), (0., .046), 'Roof', ROOF*.30)


def sheet_on(f, X, T, back, flip, mat, tone):
    """A smooth closed skin on a face, cut along its edge."""
    i, j, Q, n = lattice.cells(f, X, T[:-1], T[1:]); ok = n > 2; Q, n = Q[ok], n[ok]; use = np.arange(8)[None] < n[:, None]; w = use/n[:, None]; mid = (Q*w[..., None]).sum(1)
    G, N, _ = f.frame(Q[..., 0], Q[..., 1]); C, M, _ = f.frame(mid[:, 0], mid[:, 1]); uv = lambda q: np.stack([q[..., 0], q[..., 1]*2.5], -1)/2.4; lattice._fans(mat, C - back*M, M*flip, G - back*N, N*flip, n, uv(mid), uv(Q), np.repeat(np.asarray(tone, float)[None], len(n), 0))


NE, SW, NW, SE = [Shell(d) for d in (shape.NE, shape.SW, shape.NW, shape.SE)]
def shells():
    NE.lay(); NW.lay(); NE.skirt(56.2); NW.skirt(-64.8)
    with turned(): SW.lay(); SE.lay(); SW.skirt(54.4); SE.skirt(-68.6)


# --- the white bodies ------------------------------------------------------------------------------------------------------------------------------------
def post(x, y, z, x1, y1, roof, w=.10):
    """A slanted steel post from a terrace up to the roof."""
    p = np.array([[x, y, z - .05]]); q = np.array([[x1, y1, float(roof.under(np.array(x1), np.array(y1))) + .1]]); beams(p, q, (0, 1., 0), unit(np.cross(q[0] - p[0], [0, 1., 0])), (-w, w), (-w, w), 'Metal', STEEL)


def under(roof): return lambda x, y, z: roof.under(x, y) + .35 - z


def short_body(roof):
    """The end under a short roof: white walls, the end leaning back. In the east a terrace on top, in the west glass up to the roof."""
    a = [(59., 18.8), (71.9, 21.2), (70.9, 30.2), (33.4, 30.2)]; b = [(57.5, 18.4), (65.2, 20.), (65.4, 30.2), (33.4, 30.2)]; clad(a, b, FOOT, 5); z = FOOT + 5*COURSE; low(a)
    P.deck([b[0], b[1], b[2], b[3], (33.4, 20.), (50., 18.4)], z - .03, STONE*.7, 'White')
    if roof is NE:
        rail(shifted([b[0], b[1], b[2], (57., 30.2)], -.12), z); glass([(56., 6.), (56., 29.4)], [z - .1, 17.4, 20., 22.4, 24.6], 1.6, inside=under(roof)); post(60.5, 20.2, z, 66.6, 19.4, roof); post(60.5, 25., z, 65.6, 24., roof)
    else: glass(shifted([(54., 9.), (54., 17.8), b[1], b[2], (36., 30.2)], -.45), [z - .1, 17.4, 20., 22.4, 24.6], 1.6, tone=(.8, .85, .82), inside=under(roof))
    # the foot of the roof on its stone
    block([(53.1, 29.4), (57.7, 29.4), (57.7, 32.4), (53.1, 32.4)], -3., [(53.9, 29.55), (56.8, 29.55), (56.8, 31.7), (53.9, 31.7)], 2.45, tone=STONE*.96)


def north_west():
    """The end under the long roof on the avenue side: it leans outwards; on it a terrace with parasols."""
    f = FIN2; a = [(f + .4, 32.0), (-78.0, 32.0), (-78.1, 9.0), (-70.0, 9.0)]; b = [(f + .4, 32.0), (-82.7, 32.0), (-82.8, 9.0), (-65.6, 9.0)]; clad(a, b, FOOT, 4, ends=True); z = FOOT + 4*COURSE; low(a[:-1] + [(-60., 9.)])
    P.deck([b[0], b[1], b[2], b[3], (-58., 20.), (f + .4, 26.)], z - .03, STONE*.6, 'White'); rail(shifted([(-60., 32.), b[1], b[2], (-74.2, 9.0)], -.12), z)
    glass([(-73.8, 17.6), (-73.8, 9.35), (-64.6, 9.35)], [z - .1, 15., 17.6, 20.2, 22.4], 1.7, tone=(.8, .85, .82), inside=under(NW))
    for x, y in ((-80.2, 11.6), (-77., 11.4), (-79.3, 15.2)): parasol(x, y, z)
    post(-76.6, 14.6, z, -80.8, 13.4, NW); post(-76.8, 17.6, z, -81., 16., NW)


def south_east():
    """The end under the long roof on the sea side: round, with a wide terrace outside the roof."""
    f = -FIN2S; q = np.array(shape.SEBODY)
    for _ in range(2): q = np.concatenate([q[:1]] + [np.stack([.75*a + .25*b, .25*a + .75*b]) for a, b in zip(q[:-1], q[1:])] + [q[-1:]])
    a = [(f - .4, 32.)] + [tuple(p) for p in np.delete(q, [-2, -3], 0)] + [(-62., 2.6)]; clad(a, a, FOOT, 4); z = FOOT + 4*COURSE; low(a); P.deck(a + [(f - .4, 2.6)], z - .03, STONE*.6, 'White'); rail(shifted([(-40., 32.)] + a[1:-1] + [(-69., 2.6)], -.12), z)
    glass([(-61.5, 12.), (-61.5, 2.)], [z - .1, 15., 17.6, 20.2, 22.4], 1.7, tone=(.8, .85, .82), inside=under(SE))
    for x, y in ((-76., 8.), (-73.5, 13.), (-75., 19.), (-68., 24.), (-60., 27.)): parasol(x, y, z)
    post(-64., 4.2, z, -67.6, 3.4, SE)


def low(line):
    """The ground floor: dark green glass set back under the white walls, on a low plinth."""
    p = shifted(line, -1.1); glass(p, [.25, 2.75], 1.6, tone=(.62, .80, .78), kind='room'); q = shifted(line, -1.06); r = shifted(line, -1.6)
    for i in range(len(q) - 1):
        n = np.cross([*(q[i + 1] - q[i]), 0], [0, 0, 1.]); cw.plate([(*q[i], -3.), (*q[i + 1], -3.), (*q[i + 1], .30), (*q[i], .30)], n, 'White', STONE*.55); cw.plate([(*q[i], .30), (*q[i + 1], .30), (*r[i + 1], .30), (*r[i], .30)], (0, 0, 1), 'White', STONE*.5)
    L = [tuple(x) for x in line]; s = [tuple(x) for x in shifted(line, -1.7)]
    for i in range(len(L) - 1): cw.plate([(*L[i], FOOT + .003), (*L[i + 1], FOOT + .003), (*s[i + 1], FOOT + .003), (*s[i], FOOT + .003)], (0, 0, -1), 'White', STONE*.6)


def rail(line, z, high=1.):
    """Glass plates on the edge of a terrace, a steel rail on them."""
    p = np.array(line, float)
    for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
        l = np.linalg.norm(b - a); t = (b - a)/l; n = np.array([t[1], -t[0], 0.]); h = high + .003*(i % 2); T = np.array([*t, 0]); k = max(1, round(l/1.6)); s = np.linspace(0, l, k + 1); at = lambda x, h: np.array([*(a + t*x), z + h])
        A, B = np.stack([at(x + .03, .08) for x in s[:-1]]), np.stack([at(x + .03, high - .05) for x in s[:-1]]); w = l/k - .06; F = []
        for d, sgn in ((.02, 1.), (-.02, -1.)):
            Q = np.stack([A + n*d, A + T*w + n*d, B + T*w + n*d, B + n*d], 1); c = 28 + np.arange(k) % 4; uv = (np.array([(.1, .1), (.9, .1), (.9, .9), (.1, .9)])[None] + np.stack([c % 8, c//8], 1)[:, None])/[8, 4]; lay('Glass', Q.reshape(-1, 3), np.tile(n*sgn, (4*k, 1)), quads(k), uv.reshape(-1, 2), (.8, .85, .85))
        beams(A - T*0, A + T*w, (0, 0, 1.), n, (-.005, .005), (-.016, .016), 'Glass', (.3,)*3); beams([at(0, h)], [at(l, h)], (0, 0, 1.), n, (-.04, .03), (-.04 - .003*(i % 2), .04 + .003*(i % 2)), 'Metal', STEEL)
        s = s if i == len(p) - 2 else s[:-1]; beams(np.stack([at(x, -.05) for x in s]), np.stack([at(x, high) for x in s]), T, n, (-.035, .035), (-.035, .035), 'Metal', STEEL)


def parasol(x, y, z, r=1.9, tone=lin('d9cdb4')):
    P.turned(x, -y, [(.04, z - .02), (.04, z + 2.55)], 8, False, 'Metal', STEEL); n = 8; w = np.arange(n)*tau/n; q = np.stack([x + r*np.cos(w), y + r*np.sin(w), np.full(n, z + 2.15)], 1); top = np.array([x, y, z + 2.75])
    for i in range(n): a, b = q[i], q[(i + 1) % n]; cw.plate([a, b, top], np.cross(b - a, top - a), 'Metal', tone*dice.uniform(.95, 1.03)); cw.plate([a, b, top - [0, 0, .04]], -np.cross(b - a, top - a), 'Metal', tone*.6)


# --- the eggs --------------------------------------------------------------------------------------------------------------------------------------------
def egg(n=24, clear=.5):
    """A net of triangles. Lozenges of clear and of sea-green glass alternate."""
    cx, cy = EGG; Z = np.array([0., 2.3, 4.6, 6.9, 9.15, 11.35, 13.5, 15.6, 17.6, 19.5, 21.25, 22.8, 24.05, 24.95, 25.45]); K = np.arange(n)
    node = lambda j, k: (lambda w, r: np.stack([cx + r*np.cos(w), cy + r*np.sin(w), np.full(np.shape(w), Z[j])], -1))((np.asarray(k) + .5*(j % 2))*tau/n, float(shape.egg(Z[j])))
    T, tone, E = [], [], []; pick = lambda c, h: ((np.floor((c + h)/6 + .01) + np.floor((c - h)/6 + .01)) % 2).astype(int)          # c: half steps round the ring, h: rows; big lozenges, three panes a side
    for j in range(len(Z) - 1):
        o = j % 2; A, B = node(j, K), node(j, K + 1); C = node(j + 1, K + o); D = node(j + 1, K + o - 1); T += [np.stack([A, B, C], 1), np.stack([A, C, D], 1)]; tone += [pick(2*K + o + 1, j + 1/3), pick(2*K + o, j + 2/3)]; E += [(A, B), (A, C), (A, D)]
    j = len(Z) - 1; A, B = node(j, K), node(j, K + 1); top = np.broadcast_to([cx, cy, 25.62], A.shape); T.append(np.stack([A, B, top], 1)); tone.append(0*K); P.turned(cx, -cy, [(2.2, 24.86), (2.2, 25.08), (1.75, 25.40), (.9, 25.62), (0., 25.70)], 24, False, 'Metal', PALE*.75)
    T = np.concatenate(T); g = np.concatenate(tone); q = len(T); mid = T.mean(1); N = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); O = mid - [cx, cy, 8.]; N = np.where((N*O).sum(1)[:, None] < 0, -N, N); N = unit(N + dice.normal(0, .004, N.shape))
    c = np.where(g == 0, 28, 24) + dice.integers(0, 4, q); uv = (np.array([(.1, .1), (.9, .1), (.5, .9)])[None] + np.stack([c % 8, c//8], 1)[:, None])/[8, 4]; col = np.where(g[:, None] == 0, np.array([[.66, .68, .66]]), np.array([[.74, .76, .74]]))*dice.uniform(.84, 1., (q, 1)); d = T - mid[:, None]
    lay('Glass', (T + d*0).reshape(-1, 3), np.repeat(N, 3, 0), np.arange(q*3).reshape(-1, 3), uv.reshape(-1, 2), np.repeat(col, 3, 0))
    a, b = [np.concatenate([e[i] for e in E]) for i in (0, 1)]; o = unit((a + b)/2 - [cx, cy, 8.]); e = unit(np.cross(unit(b - a), o)); beams(a, b, e, np.cross(e, unit(b - a))*np.sign((np.cross(e, unit(b - a))*o).sum(1))[:, None], (-.045, .045), (-.05, .045), 'Frame', (.34, .45, .435))
    t = np.linspace(0, tau, 41); k = np.linspace(0, 1, 24)[:, None]; z = 25.2*k; r = np.maximum(shape.egg(z) - .32, .0); lattice.sheet(np.stack([cx + r*np.cos(t), cy + r*np.sin(t), z + 0*t], 2), np.stack([np.cos(t), np.sin(t), .4 + 0*t], 1)[None].repeat(24, 0), 'Dark', BLACK)
    w = K*tau/n; ring = [(cx + 11.75*cos(x), cy + 11.75*sin(x)) for x in w]; block(ring, -3., ring, .16, tone=STONE*.6)


def door():
    """The way in at the foot of an egg: a round glass door in a steel frame under a thin roof with a bent edge. It stands aslant, towards the garden."""
    o = np.array([78.1, 20.1]); n = np.array([.82, .57]); n /= np.linalg.norm(n); t = np.array([-n[1], n[0]]); W = lambda q: [tuple(o + t*u + n*d) for u, d in q]; T = lin('b7bdbd')          # t: to the right seen from outside
    glass(W([(-2.9, -7.), (-2.9, -.9), (2.9, -.9), (2.9, -7.)]), [.1, 2.45, 3.25], 1.28, tone=(.85, .92, .92)); cw.slab(W([(-2.6, -7.), (-2.6, -1.2), (2.6, -1.2), (2.6, -7.)]), 0., 3.1, 'Dark', BLACK)
    q = W([(-3.5, -7.2)] + [(u, 1.3*cos(u/3.5*pi/2)) for u in np.linspace(-3.5, 3.5, 11)] + [(3.5, -7.2)]); P.skin(q, [(-.12, 3.30, T), (0, 3.34, T), (0, 3.62, T), (-.25, 3.72, T)], None, True, 'Metal', smooth=.8); P.deck(P.cut(q, -.25), 3.72, T*.9, 'Metal'); P.deck(P.cut(q, -.12), 3.30, T*.7, 'Metal', up=False)
    for u in (-2.9, 2.9): cw.slab(W([(u - .28, -1.1), (u - .28, -.55), (u + .28, -.55), (u + .28, -1.1)]), -3., 3.3, 'Metal', T)
    w = np.linspace(-1.3, 1.3, 8); arc = lambda r, k=1.: W([(r*sin(a*k), -1.1 + r*cos(a*k)) for a in w]); glass(arc(1.35), [.1, 2.5], .8, tone=(.95, 1., 1.)); cw.slab(arc(1.48, 1.18), 2.48, 2.9, 'Metal', T*.8); cw.slab(arc(1.1), 0., 2.6, 'Dark', BLACK)
    cw.slab(W([(-3.4, -7.), (-3.4, .3), (3.4, .3), (3.4, -7.)]), -3., .11, 'White', STONE*.5)


def eggs():
    for k in (0, 1):
        if k:
            with turned(): egg(); door()
        else: egg(); door()


# --- fins and what stands between them -----------------------------------------------------------------------------------------------------------------
def fin(x0, x1, prof, stripes=None):
    """An upright plate of white stone across the house. prof: (y, z) from the inner foot outwards and back. stripes: (from y, to y, z, dashes)."""
    p = np.array(prof, float); a, b = min(x0, x1), max(x0, x1); q = np.roll(p, -1, 0)
    if m.area([tuple(v) for v in p]) < 0: p, q = q[::-1], p[::-1]
    for u, v in zip(p, q):
        t = v - u; n = (0, t[1], -t[0]); l = np.linalg.norm(t); cw.plate([(a, *u), (b, *u), (b, *v), (a, *v)], n, 'White', STONE*dice.uniform(.97, 1.02))
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    F = [tuple(f) for f in tessellate_polygon([[Vector((*v, 0)) for v in p]])]
    for x, s in ((a, -1.), (b, 1.)): lay('White', np.column_stack([np.full(len(p), x), p]), np.tile([s, 0, 0], (len(p), 1)), F, p/2.4, STONE)
    if stripes:
        y0, y1, z, k = stripes; w = (y1 - y0)/k
        for i in range(3):
            for j in range(i > 1, k):
                for x, s in ((a, -1), (b, 1)): m.box(min(x, x + s*.012), max(x, x + s*.012), -(y0 + w*(j + .94)), -(y0 + w*(j + .06)), z - i*.62 - .26, z - i*.62, mat='Frame', tone=(.055, .065, .07), bevel=0)


TALL = [(16., -3.), (32.45, -3.), (32.7, 28.), (26.7, 25.3), (16., 24.6)]
def cylinder(x, y, r, z1):
    n = 20; w = np.arange(n + 1)*tau/n; f = lattice.Face(lambda a, z: np.stack([x + r*np.cos(a/r), y + r*np.sin(a/r), np.broadcast_to(z, a.shape)], -1), lambda Q: np.stack([Q[..., 0] - x, Q[..., 1] - y, 0*Q[..., 0]], -1), step=.05); Z = [.2, 3.4, 6.6, 9.8, 13., 15.6, z1]
    lattice.panes(f, w*r, Z[:-1], Z[1:], kind='strip', cell=lambda i, j, c: 28 + (i + j) % 4, tone=(.86, .96, .96), tilt=.001, bow=.001); lattice.ledges(f, w*r, Z, .16, .03, .06, tone=(.10, .14, .14)); lattice.uprights(f, w[:-1]*r, Z[:-1], Z[1:], .03, .012, .06, tone=(.20, .26, .26)); q = [(x + (r - .1)*cos(a), y + (r - .1)*sin(a)) for a in w[:-1]]; cw.slab(q, -3., z1 - .05, 'Dark', BLACK); s = [(x + (r + .05)*cos(a), y + (r + .05)*sin(a)) for a in w[:-1]]; block(s, z1 - .04, s, z1 + .12, 'Metal', PALE*.8, foot=True); block(s, -3., s, .22, tone=STONE*.55)


def avenue():
    """The way in from the avenue: a glass vault between two pairs of white fins."""
    fin(FIN1 - .9, FIN1, TALL, (28.0, 32.1, 23.7, 5)); fin(FIN2, FIN2 + .9, TALL, (28.0, 32.1, 23.7, 5)); fin(29.7, 32.0, [(16., -3.), (32., -3.), (32., 24.6), (22., 23.4), (16., 22.6)]); fin(.2, 2.8, [(16., -3.), (32., -3.), (32., 24.4), (22., 22.2), (16., 21.6)], (28.6, 31.7, 20.4, 3))
    for i in range(3): m.box(29.9, 31.85, -32.012, -32., 21.0 - i*.62, 21.26 - i*.62, mat='Frame', tone=(.055, .065, .07), bevel=0); m.box(.35, 2.65, -32.012, -32., 19.5 - i*.62, 19.76 - i*.62, mat='Frame', tone=(.055, .065, .07), bevel=0)
    cylinder(31.0, 33.0, 2.0, 18.1); cylinder(1.5, 33.0, 2.0, 17.7)
    # the bay between the small and the big fin in the west
    block([(FIN2 + .8, 13.6), (.3, 13.6), (.3, 28.6), (FIN2 + .8, 28.6)], 0., [(FIN2 + .8, 13.6), (.3, 13.6), (.3, 28.6), (FIN2 + .8, 28.6)], 21.2, tone=STONE*.97); P.turned(-4.6, -25., [(1.5, 21.1), (1.5, 24.6), (1.62, 24.62), (1.62, 24.9)], 24, False, 'Metal', PALE*.75); glass([(.2, 28.75), (-8.8, 28.75)], [.2, 3.2, 6.4], 1.5)
    # the vault
    a, b = 2.8, 29.7; S = np.array([(14., 25.3), (18., 25.2), (21., 24.95), (24., 24.3), (26.4, 23.1), (28.3, 21.3), (29.5, 19.0), (30., 16.6), (30., 14.), (30., 11.3)]); fy, fz = _spline(S[:, 0]), _spline(S[:, 1]); n = len(S) - 1; g = lattice.Face(lambda x, t: np.stack([x, fy(np.clip(t, 0, n)), fz(np.clip(t, 0, n))], -1), lambda Q: np.stack([0*Q[..., 0], Q[..., 1] - 12., Q[..., 2] - 8.], -1), step=.08)
    T = np.linspace(0, n, 19); A = np.linspace(a, b, 19); lattice.panes(g, A, T[:-1], T[1:], cell=lambda i, j, c: 28 + (i*3 + j) % 4, tone=(.90, 1.04, 1.02), tilt=.001, bow=.0015, even=.03); lattice.uprights(g, A, T[:-1], T[1:], .07, .05, .07, tone=(.13, .17, .17)); lattice.ledges(g, A, T, .06, .035, .07, tone=(.13, .17, .17))
    k = np.arange(-6, 19)
    for w in (1, -1):          # two families of slanting bars, one a hair above the other
        lo, hi, x0, x1 = [], [], [], []
        for j in range(18): u = lambda q: A[0] + (A[1] - A[0])*(k + q if w > 0 else 18 - k - q); p, q = u(j/3.), u((j + 1)/3.); ok = (np.minimum(p, q) >= a - 1e-6) & (np.maximum(p, q) <= b + 1e-6); x0.append(p[ok]); x1.append(q[ok]); lo.append(np.full(ok.sum(), T[j])); hi.append(np.full(ok.sum(), T[j + 1]))
        lattice._bars(g, *[np.concatenate(v) for v in (x0, lo, x1, hi)], 'b', .06, .06 + .006*w, .05, 'Frame', (.20, .25, .245))
    t = np.linspace(0, n, 40); G = lambda d: np.stack([np.stack([np.full(40, x), fy(t) - d*0, fz(t) - d], 1) for x in (a, b)], 1); q = G(0.); q[..., 1] -= .35; q[..., 2] -= .25; lattice.sheet(q, (0, .6, .8), 'Dark', BLACK)
    block([(a, 13.2), (b, 13.2), (b, 14.25), (a, 14.25)], 14., [(a, 13.2), (b, 13.2), (b, 14.25), (a, 14.25)], 25.46, 'Metal', PALE*.6)          # the wall behind the vault, above the flat roof
    k = np.linspace(0, n, 25); prof = [(13.6, 12.), (13.6, float(fz(0.)) + .1)] + [(float(fy(v)) + .1*max(0, 1 - (float(fz(v)) - 14)/11.4), float(fz(v)) + .1) for v in k[1:-3]] + [(30.1, 11.2), (29., 11.2)]
    for x in (a - .12, b - .10): fin(x, x + .22, prof[::-1])
    # the roof over the doors, curved, with a plain board on it
    xs = np.linspace(a + .1, b - .1, 15); bow = lambda x: 33.0 + 2.2*np.sin(np.pi*(x - a)/(b - a)); T_ = PALE*.72; q = [(b - .1, 29.6)] + [(x, float(bow(x))) for x in xs[::-1]] + [(a + .1, 29.6)]
    P.skin(q, [(-.12, 10.25, T_), (0, 10.262, T_), (0, 10.5, T_), (.08, 10.55, T_), (.08, 11.35, T_), (0, 11.4, T_), (0, 11.62, T_), (-.5, 11.66, T_)], None, True, 'Metal', smooth=.8); P.deck(P.cut(q, -.5), 11.66, T_*.9, 'Metal'); P.deck(P.cut(q, -.12), 10.25, PALE*.8, 'Metal', up=False)
    m.box(9.2, 23.4, -34.2, -34.08, 11.85, 12.75, mat='Metal', tone=PALE*.8, bevel=0); [m.box(x - .05, x + .05, -34.08, -33.6, 11.6, 12.5, mat='Metal', tone=STEEL, bevel=0) for x in np.linspace(9.8, 22.8, 7)]
    glass([(b, 29.9), (a, 29.9)], [.12, 2.6, 5.1, 7.7, 10.3], 1.68, tone=(.95, 1., 1.)); w = np.linspace(pi*.12, pi*.88, 9)
    for x in (11.6, 16.25, 20.9): y = 29.8; glass([(x + 1.5*cos(v), y + 1.5*sin(v)) for v in w], [.1, 2.55], .8, tone=(1., 1., 1.)); s = [(x + 1.62*cos(v), y + 1.62*sin(v)) for v in w]; cw.slab(s, 2.49, 2.95, 'Metal', T_); cw.slab([(x + 1.25*cos(v), y + 1.25*sin(v)) for v in w], 0., 2.7, 'Dark', BLACK)
    block([(b, 28.), (b, 32.6), (a, 32.6), (a, 28.)], -3., [(b, 28.), (b, 32.6), (a, 32.6), (a, 28.)], .12, tone=STONE*.55)
    for x in np.linspace(5.5, 27., 7): disc(x, 31.6, 10.23, .14)


def disc(x, y, z, r, n=10): w = np.arange(n)*tau/n; lay('Lamp', np.stack([x + r*np.cos(w), y + r*np.sin(w), np.full(n, z)], 1), np.tile([0, 0, -1.], (n, 1)), [[0, i, i + 1] for i in range(1, n - 1)], np.zeros((n, 2)), (.95, .90, .78))


def terraces():
    """The sea side between the fins (drawn after half a turn, as if on the avenue side): curved terraces on three floors under a roof with a bent lip."""
    a, b = -FIN2S, FIN1 - .9; fin(FIN1 - .9, FIN1, TALL, (28.0, 32.1, 23.7, 5)); fin(-FIN2S - .9, -FIN2S, TALL, (28.0, 32.1, 23.7, 5)); T = lin('98b3b2'); W = STONE*.9
    line = lambda o, k=13: [(x, 32.0 + 2.2*sin(pi*(x - a)/(b - a)) + o) for x in np.linspace(b, a, k)]
    for z in (11.05, 16.0):
        q = line(0.); P.skin(q, [(-2.9, z - 1.3, W), (-.35, z - 1.15, W), (-.35, z - 1.1, W), (0, z - 1.08, T), (0, z - .02, T), (-.05, z, T), (-2.9, z + .015, W*.8)], None, False, 'Metal', smooth=.8, step=3.); rail(np.array(line(-.08)), z)
        for x in np.linspace(a + 3., b - 3., 8): disc(x, 31.2, z - 1.33, .10)
    back = [(b, 29.2), (a, 29.2)]; glass(back, [16.0, 18.4, 20.6], 1.3, tone=(.9, .95, .95)); glass(back, [11.0, 13.4, 14.9], 2.2, tone=(.6, .65, .65)); glass(back, [.15, 3., 5.2, 7.5, 9.95], 1.5, tone=(.95, 1., 1.))
    for x in (12.9, 20.7, 28.5): m.box(x - .95, x + .95, -31.4, -29.0, -3., 14.9, mat='Metal', tone=BLUE, bevel=0)
    for x0, x1 in ((a, a + 1.7), (b - .6, b)): m.box(x0, x1, -30.4, -28.9, -3., 14.85, mat='White', tone=STONE*.95, bevel=0)
    block([(b, 27.), (b, 32.), (a, 32.), (a, 27.)], -3., [(b, 27.), (b, 32.), (a, 32.), (a, 27.)], .15, tone=STONE*.55)
    # the roof: from the ridge down to a lip that bends up in the middle
    block([(a, 14.2), (b, 14.2), (b, 15.), (a, 15.)], 14., [(a, 14.2), (b, 14.2), (b, 15.), (a, 15.)], 24.3, 'Metal', PALE*.6)          # closes the gap above the flat roof
    X = np.linspace(a, b, 25); rise = np.interp(X, [.5, 4.8, 9., 13.1, 19.2, 25.3, 30., 32.1], [0., .30, .62, 1.0, 1.55, 1.75, 1.45, .75])/1.75; Y = np.array([14., 18., 22., 25.5, 28.5, 31., 33., 34.3]); Z0 = np.array([24.6, 24.4, 23.9, 23.0, 21.7, 20.3, 19.2, 18.5]); up_ = np.array([0, 0, 0, .1, .35, .8, 1.4, 1.9]); G = np.stack([np.stack([X, np.full(25, y) + (.6*rise if k > 5 else 0), z + u*rise], 1) for k, (y, z, u) in enumerate(zip(Y, Z0, up_))])
    smooth(G, 1., ROOF); N = normals(G); smooth(G - .5*N, -1., SOFFIT); e = np.tile([0, 1., 0], (25, 1)); lattice.band(G[-1], e, N[-1], [(-.1, -.53), (.03, -.53), (.03, .04), (-.1, .04)], None, 0., 'Roof', ROOF*.9, caps=True, even=0)
    for q, e, n in ((G[:, 0], (-1., 0, 0), N[:, 0]), (G[:, -1], (1., 0, 0), N[:, -1]), (G[0], (0, -1., 0), N[0])): lattice.band(q, np.tile(e, (len(q), 1)), n, [(-.1, -.53), (.03, -.53), (.03, .04), (-.1, .04)], None, 0., 'Roof', ROOF*.9, caps=True, even=0)
    I = np.arange(1, 48)/48.*(b - a) + a; R = [np.stack([np.interp(I, X, G[k, :, c]) for c in range(3)], 1) for k in range(len(Y))]; M = [np.stack([np.interp(I, X, N[k, :, c]) for c in range(3)], 1) for k in range(len(Y))]
    for k in range(len(Y) - 1): beams(R[k], R[k + 1], (1., 0, 0), unit(M[k]), (-.018, .018), (-.02, .055), 'Roof', ROOF*.92, n2=unit(M[k + 1]))


def normals(G): u, v = np.gradient(G, axis=1), np.gradient(G, axis=0); n = unit(np.cross(u, v)); return np.where(n[..., 2:] < 0, -n, n)
def smooth(G, s, tone):
    """A net of points as a round skin."""
    N = normals(G)*s; a, b = G.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); q = (i*b + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + b + 1], 1), np.stack([q, q + b + 1, q + b], 1)]); lay('Roof', G.reshape(-1, 3), N.reshape(-1, 3), F, G.reshape(-1, 3)[:, :2]/2.4, tone)


# --- the middle ------------------------------------------------------------------------------------------------------------------------------------------
def middle():
    """The dark inner body, the flat roof between the shells, machines, and the glass between an egg and the long body."""
    D = lambda q, a, b: cw.slab(q, a, b, 'Dark', BLACK); R = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; rows = [.1, 3., 6., 9., 12.2, 12.4, 15.2, 18.4, 21., 23.]
    def quarter():
        D([(-9., 0), (52., 0), (56., 18.), (62.5, 21.5), (62.5, 28.8), (33.5, 28.8), (33.5, 26.), (-9., 26.)], .1, 14.4); D(R(-8.9, 52.4, 0, 25.8), 14.3, 19.4); D(R(-8., 55., 0, 13.), 19.3, 21.4)
    def plinth(q): L = [tuple(v) for v in shifted(q, .09)] + [tuple(v) for v in shifted(q, -.5)][::-1]; block(L, -3., L, .19, tone=STONE*.55)
    def link(q, y, k):
        """The glass between a long body and an egg; from y on the way to the egg no roof lies over it, there it has an edge of its own."""
        glass(q, [.1, 3., 6., 9., 12.17, 15.2, 18.4, 21.3], 1.7, tone=(.9, 1., 1.)); plinth(q); (x0, y0), (x1, y1) = q[k:k + 2]; x = x0 + (x1 - x0)*(y - y0)/(y1 - y0); e = [(x + 4.7, y), (x - .12, y), (x1 - .12, y1), (x1 + 4.7, y1)]
        P.skin(e, [(-.1, 21.25, PALE*.8), (0, 21.26, PALE*.8), (0, 21.62, PALE*.8), (-.1, 21.64, PALE*.8)], None, True, 'Metal'); P.deck(P.cut(e, -.1), 21.64, STONE*.5, 'Metal'); P.deck(P.cut(e, -.1), 21.25, STONE*.5, 'Metal', up=False)
    quarter(); D(R(-76.4, -9.2, 10.4, 30.6), .1, 12.); D(R(-72.6, -9.2, 9.9, 14.6), 11.9, 17.0); D(R(-40., -9.2, 9.9, 22.), 11.9, 18.0); D(R(-62., -8., 0, 10.6), .1, 19.); D([(-63.6, -7.), (-60., -7.), (-60., 10.5), (-70.3, 10.5), (-70.3, 9.7), (-63.8, 9.7)], .1, 12.2); D([(-63.6, -7.), (-60., -7.), (-60., 10.), (-63.8, 9.7)], 12.1, 19.)
    glass([(-70.5, 9.364), (-64.6, 9.364)], rows[:4] + [12.17], 1.7, tone=(.9, 1., 1.)); plinth([(-70.5, 9.35), (-64.6, 9.35)]); link([(-64.6, 9.35), (-64.1, -9.), (-59.9, -9.)], 2.6, 0)
    with turned():
        quarter(); D([(3.6, 4.2), (3.6, 30.6), (-56., 30.6), (-69., 28.3), (-78., 19.), (-80., 10.6), (-79.8, 4.2)][::-1], .1, 12.); D(R(-60.6, 0., 0, 9.6), .1, 19.); D(R(-34., 0., 9.5, 21.), 11.9, 18.); D(R(-68., -60., -8., 2.4), .1, 19.)
        link([(-61.4, 3.4), (-68.5, 3.4), (-68.5, -9.), (-63.8, -9.)], -3.8, 1)
    # flat roof with a low edge; it closes what the shells leave open
    q = [(64., -3.6), (64., 3.4), (61.6, 4.4), (60., 18.), (33.5, 19.), (32., 14.), (-9., 14.), (-9.5, 5.5), (-60., 5.5), (-60.1, -18.), (-33.5, -19.), (-32., -15.), (3.6, -15.), (4.2, -5.2), (58., -3.6)]; T = STONE*.62; P.skin(q, [(0, 17., T), (0, 22.25, T), (-.35, 22.27, T)], None, True, 'Metal'); P.deck(P.cut(q, -.35), 22.27, T*.85, 'Metal')
    for x, y, w, l, h in ((-34, 0, 3.2, 5, 2.), (-22, -3, 2.4, 2.4, 1.6), (-10, 1, 3, 6, 2.2), (6, -2, 2.4, 3.4, 1.7), (18, 2, 3.4, 5, 2.1), (33, -1, 2.6, 2.6, 1.6), (44, 0, 3, 4, 1.9), (-46, -1, 3, 4, 1.9)): m.box(x - l/2, x + l/2, -y - w/2, -y + w/2, 22.2, 22.27 + h, mat='Metal', tone=lin('b4b8b8')*dice.uniform(.85, 1.05), bevel=0)


def bodies():
    short_body(NE); north_west()
    with turned(): short_body(SW); south_east()


def sea():
    with turned(): terraces()


PARTS = (middle, bodies, shells, eggs, avenue, sea)
def build(parts=None):
    for p in PARTS:
        if not parts or p.__name__ in parts: p()


def hull():
    """The plain body cars bump into."""
    h = m.hull_prism; cx, cy = EGG
    for s in (1, -1):
        t = lambda q: [(x*s, y*s) for x, y in q]; ring = lambda r: [(cx + r*cos(a), cy + r*sin(a)) for a in np.arange(12)*tau/12]
        h(t([(-9., 0), (60., 0), (71.9, 21.2), (70.9, 30.2), (-9., 30.2)]), -3., 15.); h(t(ring(11.8)), -3., 12.); h(t(ring(8.2)), 12., 24.); h(t([(53.2, 29.9), (57.6, 29.9), (57.6, 32.4), (53.2, 32.4)]), -3., 6.); h(t([(74., 9.), (80.5, 13.), (76.5, 19.), (70., 15.)]), -3., 3.7); h(t([(-40., 0.), (62., 0.), (62., 26.), (-40., 26.)]), 12., 22.)
    h([(-79., 9.), (-9., 0.), (-9., 32.), (-79., 32.)], -3., 12.3); h([(-72.5, 9.1), (-66., -5.), (-9., -5.), (-9., 9.1)], -3., 19.); h([(-85.2, 9.), (-58., 9.), (-58., 18.5), (-85.2, 18.5)], 11.5, 20.)
    h([(-x, -y) for x, y in [(4., 32.)] + shape.SEBODY + [(4., 2.)]], -3., 12.3); h([(-x, -y) for x, y in [(0., -5.), (0., 10.), (-68., 10.), (-68., -5.)]], -3., 19.)
    h([(-9.7, 28.), (33., 28.), (33., 32.5), (-9.7, 32.5)], -3., 26.); h([(-33., -32.6), (-3.1, -32.6), (-3.1, -28.), (-33., -28.)], -3., 22.); h([(-30., -34.3), (-6., -34.3), (-6., -32.), (-30., -32.)], 9.9, 22.)
    for x in (31., 1.5): h([(x + 2.1*cos(a), 33. + 2.1*sin(a)) for a in np.arange(8)*tau/8], -3., 18.)
    h([(3., 32.), (29.5, 32.), (24., 35.), (8., 35.)], 10.2, 13.3)
