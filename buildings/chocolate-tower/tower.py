"""The house itself: the long wing on the avenue, the second wing behind the garden, their fronts bay by bay.
Two directions of the building are used everywhere: u goes from the avenue into the plot (0 is the front on the avenue), v goes along the avenue from the south corner to the north. z is the height over the pavement.
In the file: x = 35.5 - v (right of the front), y = u - 38 (to the back)."""
import numpy as np
import bodies as bd, curtain as cw, mason, folded

dice = np.random.default_rng(1)
UC, VC = 38., 35.5
Z0, STEP, FLOORS, PITCH = 8.3, 3.4, 16, 3.17           # underside of the lowest flats, floor to floor, flats below the terrace, width of a stripe on the end wall
TERRACE = Z0 + FLOORS*STEP; HIGH = Z0 + 18*STEP; TOP = 72.2; DEPTH, LONG, BACK = 21.7, 70.9, 76.6; WING, END = 55., 51.2          # front of the second wing, front of its end block
Z = lambda k: Z0 + STEP*k
GREY, SHADE, BROWN, DARK = (.180, .186, .173), (.120, .124, .116), (.098, .078, .075), (.046, .038, .037)
GREEN, TAN = (.185, .235, .222), (.125, .098, .090)
CREAM, LIGHT, PLUM, PLUM2 = (.50, .430, .350), (.60, .565, .465), (.175, .136, .140), (.232, .190, .196)
FRAME, SOFFIT, RAIL = (.035, .036, .040), (.36, .33, .29), (.27, .32, .30)
store, glass = {}, []


def put(mat, tone, u0, u1, v0, v1, z0, z1, even=.03):
    t = np.asarray(tone)*(1 + dice.normal(0, even)); store.setdefault(mat, []).append((VC - max(v0, v1), VC - min(v0, v1), min(u0, u1) - UC, max(u0, u1) - UC, z0, z1, *t))


class Front:
    """One front. a runs along it, d is the distance out of the wall."""
    def __init__(self, face, way): self.face, self.way = face, way
    def box(self, mat, tone, a0, a1, d0, d1, z0, z1, even=.03):
        s = {'W': -1, 'S': -1, 'E': 1, 'N': 1}[self.way]; p, q = self.face + s*d0, self.face + s*d1
        if self.way in 'WE': put(mat, tone, p, q, a0, a1, z0, z1, even)
        else: put(mat, tone, a0, a1, p, q, z0, z1, even)
    def at(self, a, d, z):
        s = {'W': -1, 'S': -1, 'E': 1, 'N': 1}[self.way]; w = self.face + s*d; u, v = (w, a) if self.way in 'WE' else (a, w); return np.array([VC - v, u - UC, z])
    @property
    def out(self): return {'W': np.array([0, -1., 0]), 'E': np.array([0, 1., 0]), 'S': np.array([1., 0, 0]), 'N': np.array([-1., 0, 0])}[self.way]
    def flat(self, mat, tone, pts, d):
        """A flat shape (a, z) lying on the wall."""
        P = np.array([self.at(a, d, z) for a, z in pts]); g = np.cross(P[1] - P[0], P[2] - P[0]); P = P if g@self.out > 0 else P[::-1]; n = len(P); N = np.tile(self.out, (n, 1)); cw.lay(mat, P, N, np.array([[0, i, i + 1] for i in range(1, n - 1)]), bd.place(P, N, mat), np.tile(np.asarray(tone, float), (n, 1)))

    def pane(self, a0, a1, z0, z1, d, tone=.9, kind='room'): glass.append((self, a0, a1, z0, z1, d, tone, kind))

    def window(self, a0, a1, z0, z1, d, cols=(.5,), cross=(), kind='room', tone=.9, frame=.07):
        """Panes in a dark frame. cols: where the uprights stand (0 to 1), cross: (column, height) of the lying bars."""
        b = lambda *q: self.box('HeroSteel', FRAME, *q, even=.05); b(a0, a1, d - .05, d + .05, z0, z0 + frame); b(a0, a1, d - .05, d + .05, z1 - frame, z1); b(a0, a0 + frame, d - .05, d + .045, z0 + frame, z1 - frame); b(a1 - frame, a1, d - .05, d + .045, z0 + frame, z1 - frame)
        A = [a0 + frame] + [a0 + (a1 - a0)*c for c in cols] + [a1 - frame]
        for c in A[1:-1]: b(c - .035, c + .035, d - .05, d + .04, z0 + frame, z1 - frame)
        for i, (p, q) in enumerate(zip(A[:-1], A[1:])):
            h = sorted([z0 + frame] + [z0 + (z1 - z0)*x for c, x in cross if c == i] + [z1 - frame])
            for x in h[1:-1]: b(p, q, d - .05, d + .035, x - .03, x + .03)
            for s, t in zip(h[:-1], h[1:]): self.pane(p, q, s, t, d, tone, kind)

    def rail(self, a0, a1, d, z, high=.95, sides=0.):
        """Glass in front of a balcony: plates between thin posts, a flat bar on top. sides: how far it runs back at both ends."""
        n = max(1, round((a1 - a0)/1.0)); x = np.linspace(a0, a1, n + 1); t = np.asarray(RAIL)*dice.uniform(.8, 1.15)
        for p, q in zip(x[:-1], x[1:]): self.box('HeroRail', t*dice.uniform(.84, 1.14), p + .03, q - .03, d - .012, d + .012, z + .05, z + high - .03, .05)
        for p in x: self.box('HeroSteel', FRAME, p - .02, p + .02, d - .03, d + .02, z - .02, z + high - .02)
        self.box('HeroSteel', FRAME, a0 - .02, a1 + .02, d - .04, d + .035, z + high - .02, z + high + .03)
        if sides:
            for a in (a0, a1): self.box('HeroRail', t, a - .012, a + .012, d - sides, d - .05, z + .05, z + high - .03); self.box('HeroSteel', FRAME, a - .03, a + .03, d - sides, d - .045, z + high - .02, z + high + .025)

    def pier(self, a0, a1, z0, z1, d, back, tone, mat='HeroTile', slot=None, floors=()):
        """An upright body. slot: (from, to) of a narrow dark window at each floor."""
        if slot is None: self.box(mat, tone, a0, a1, back, d, z0, z1, .02); return
        s0, s1 = slot; self.box(mat, tone, a0, s0, back, d, z0, z1, .02); self.box(mat, tone, s1, a1, back, d, z0, z1, .02); e = [z0]
        for k in floors: self.pane(s0 - .01, s1 + .01, Z(k) + .85, Z(k) + 3.1, d - .28, .55, 'bare'); e += [Z(k) + .85, Z(k) + 3.1]
        e.append(z1 - .012)
        for p, q in zip(e[::2], e[1::2]):
            if q - p > .02: self.box(mat, tone, s0 - .02, s1 + .02, back + .012, d - .02, p, q, .02)

    def loggia(self, a0, a1, k, d=0., deep=1.6, doors=2, wall=CREAM, rail=True, closed=.07, out=None):
        """An open balcony between two piers: back wall with a door and a window, the ceiling; the band before it is laid by `band`."""
        z = Z(k) + .25; w = a1 - a0; o = d if out is None else out; top = Z(k + 1); L = [(.10, .46), (.56, .80)] if doors == 2 else [(.22, .72)]
        if dice.random() < .5: L = [(1 - q, 1 - p) for p, q in L]
        for i, (p, q) in enumerate(L):
            p, q = a0 + w*p, a0 + w*q; q = min(q, p + 2.1)
            self.window(p, q, z + (.02 if i == 0 else .75), z + 2.45, d - deep + .05, cols=(.5,) if q - p > 1. else (), kind='room', tone=.75)
        for a in (a0, a1): self.box('HeroPlaster', wall, a - .03, a + .03, d - deep, min(d, 0) - .06, Z(k) + .25, top - .001, .02)
        self.box('HeroConcrete', np.asarray(SOFFIT)*1.05, a0 + .02, a1 - .02, d - deep, min(d, 0) - .075, top - .05, top + .02)
        if dice.random() < .3: self.box('HeroSail', (.62, .62, .60), a0 + .08, a0 + .92, d - deep, d - deep + .30, top - .78, top - .20); self.box('HeroSteel', FRAME, a0 + .16, a0 + .60, d - deep + .29, d - deep + .312, top - .71, top - .27)
        if dice.random() < .25: q = a1 - dice.uniform(.5, 1.2); self.box('HeroConcrete', np.array([.30, .24, .18])*dice.uniform(.5, 1.6), q, q + .42, d - deep + .06, d - deep + .5, Z(k) + .24, Z(k) + dice.uniform(1., 1.9))
        if rail: self.rail(a0 + .04, a1 - .04, o - .07, Z(k) + .72)
        if closed and dice.random() < closed:                           # somebody has closed the balcony with glass
            n = max(2, round(w/.85)); self.window(a0 + .02, a1 - .02, Z(k) + 1.72, top - .02, o - .16, cols=tuple(np.arange(1, n)/n), tone=.8)

    def band(self, a0, a1, k, d0, d1, tone, high=.72, mat='HeroTile'):
        """The floor of a storey with its front board."""
        self.box('HeroConcrete', SOFFIT, a0 + .004, a1 - .004, d0, d1 - .15, Z(k) + .012, Z(k) + .25); self.box(mat, tone, a0, a1, d1 - .16, d1, Z(k), Z(k) + high)


# --- stripes on the end walls ---------------------------------------------------------------------------------------------------------------------------------------------
def cut(poly, z0, z1):
    """The part of a shape (a, z) between two heights."""
    for h, keep in ((z0, 1), (z1, -1)):
        out = []
        for i, p in enumerate(poly):
            q = poly[(i + 1) % len(poly)]; a, b = keep*(p[1] - h), keep*(q[1] - h)
            if a >= 0: out.append(p)
            if (a > 0 and b < 0) or (a < 0 and b > 0): t = a/(a - b); out.append((p[0] + (q[0] - p[0])*t, h))
        poly = out
        if len(poly) < 3: return []
    return poly


def stripes(f, a0, n, z0, z1, d, first, mirror=False):
    """Bands of brown and cream that step aside by one width; light and dark lozenges where they step (they look like folds). first: height of the lozenge on the left edge."""
    p = PITCH; ev = {i: [] for i in range(n)}
    for i in range(-20, 21):
        for j in range(-20, 21):
            for shade, off in ((LIGHT, 0), (PLUM2, 1)):
                c, r = -2*i + j + off, -2*i - 5*j + off
                if 0 <= c < n: ev[c].append((r, 0, shade))
                if 0 <= c - 1 < n: ev[c - 1].append((r, 1, shade))
    for i in range(n):
        x0, x1 = a0 + i*p, a0 + (i + 1)*p; L = sorted(set(ev[i]), key=lambda e: (-e[0] - (.5 if e[1] == 0 and e[2] is LIGHT else 0)*0, e[1]))
        L.sort(key=lambda e: -(e[0]))
        def say(tone, q):
            q = cut([(a, first + r*p) for a, r in q], z0, z1); q = [e for m, e in enumerate(q) if np.hypot(e[0] - q[m - 1][0], e[1] - q[m - 1][1]) > 1e-4]
            if len(q) > 2: f.flat('HeroPlaster', np.asarray(tone)*(1 + dice.normal(0, .012)), [(2*a0 + n*p - a if mirror else a, z) for a, z in q], d)
        tri = lambda r, side: [(x0, r + 1), (x1, r), (x0, r - 1)] if side == 0 else [(x1, r + 1), (x0, r), (x1, r - 1)]
        low = lambda r, side: ((x0, r - 1), (x1, r)) if side == 0 else ((x0, r), (x1, r - 1)); up = lambda r, side: ((x0, r + 1), (x1, r)) if side == 0 else ((x0, r), (x1, r + 1))
        for m, (r, side, shade) in enumerate(L):
            say(shade, tri(r, side))
            if m + 1 < len(L):
                s, t = L[m + 1][:2]; (a, b), (c, e) = low(r, side), up(s, t); inside = [b[1] - e[1], a[1] - c[1]]
                if max(inside) > 1e-6: say(PLUM if brown(L, m) else CREAM, [a, b, e, c])


def brown(L, m):
    """Is the band below event m of a column brown? It is from the lozenge where the brown band comes in (left edge) to the one where it leaves (right edge)."""
    for r, side, shade in L[m::-1]:
        if shade is PLUM2: return side == 0
    for r, side, shade in L[m + 1:]:
        if shade is PLUM2: return side == 1
    return False


def bottle(f, a0, a1, z0, z1, d):
    """Three stripes that draw together at half height and part again."""
    w = (a1 - a0)/7.5; X = {0: (0, 2.45, 4.75, 7.5), 1: (1.55, 3., 4.55, 6.)}; K = [(z1, 0), (49.0, 0), (43.9, 1), (28.1, 1), (22.9, 0), (z0, 0)]
    for (p, i), (q, j) in zip(K[:-1], K[1:]):
        s, t = [a0 + x*w for x in X[i]], [a0 + x*w for x in X[j]]
        if i or j: f.flat('HeroPlaster', CREAM, [(a0, q), (t[0], q), (s[0], p), (a0, p)][0 if j or i else 0:], d) if s[0] - a0 > 1e-6 and t[0] - a0 > 1e-6 else f.flat('HeroPlaster', CREAM, [(a0, q), (t[0], q), (a0, p)] if t[0] - a0 > 1e-6 else [(a0, q), (s[0], p), (a0, p)], d); f.flat('HeroPlaster', CREAM, [(t[3], q), (a1, q), (a1, p), (s[3], p)], d) if a1 - s[3] > 1e-6 and a1 - t[3] > 1e-6 else f.flat('HeroPlaster', CREAM, [(t[3], q), (a1, q), (a1, p)] if a1 - t[3] > 1e-6 else [(a1, q), (a1, p), (s[3], p)], d)
        for m, tone in ((0, PLUM), (1, CREAM), (2, PLUM)): f.flat('HeroPlaster', np.asarray(tone)*(1.12 if tone is PLUM and i != j else 1.), [(t[m], q), (t[m + 1], q), (s[m + 1], p), (s[m], p)], d)


def corner(f, a0, a1, k, d=0.):
    """One storey of the glass corner: a pale closed strip, above it panes with a small sash."""
    z = Z(k); lit = dice.random() < .45; self = f
    if k: f.box('HeroRail', np.array([.46, .58, .55])*dice.uniform(.85, 1.1), a0, a1 if d == 0 else a1 - .006, d - .3, d - .03, z + (0 if d == 0 else .006), z + .75)
    else: f.box('HeroTile', GREY, a0 + .012, a1 - .012, d - .3, d - .03, z + (0 if d == 0 else .006), z + .85 + d)
    f.window(a0, a1, z + .75, Z(k + 1), d - .06, cols=(.35, .8), cross=((1, .38), (1, .72)) if lit else ((1, .55),), kind='room' if lit else 'bare', tone=.95 if lit else .8, frame=.05)


# --- the fronts -----------------------------------------------------------------------------------------------------------------------------------------------------------
def avenue():
    """The front on the avenue: open balconies between tall fins that stand 2.4 m before the wall."""
    f = Front(0., 'W'); K = range(FLOORS); D = -2.45; T = TERRACE
    for k in K:
        corner(f, .12, 2.5, k); corner(f, 69.2, LONG - .12, k)
        f.box('HeroTile', GREY, 4.6, 9.6, -.5, 0, Z(k), Z(k) + .85); f.box('HeroSteel', DARK, 4.6, 9.6, -.5, -.30, Z(k) + 3.05, Z(k + 1) + .001); f.window(4.6, 9.6, Z(k) + .85, Z(k) + 3.05, -.14, cols=(.17, .36, .55, .74, .87), cross=((2, .3), (4, .3)), kind='room', tone=1.05)
        for a, b, tone in ((9.6, 15.5, GREY), (26.1, 31.6, GREY), (40.7, 44.8, GREY)): f.band(a, b, k, -1.75, 0., tone); f.loggia(a, b, k, deep=1.7)
        for a, b, d in ((47.7, 53.3, 1.3), (58.8, 64.5, .75)): f.band(a + .05, b, k, -1.1, d, GREY, .62); f.loggia(a, b, k, deep=1.05, rail=False, closed=0); f.rail(a + .12, b - .07, d - .07, Z(k) + .62, sides=d - .1)
        f.window(53.6, 56.2, Z(k) + .3, Z(k) + 2.75, -.95, cols=(.5,), tone=.75); f.box('HeroTile', GREY, 53.3, 56.6, -1.2, -.6, Z(k + 1) - .5, Z(k + 1))
        for a, b in ((18., 23.7), (34., 40.3)):                          # the niches between the fins
            for p in (a + .8, a + 3.3): f.window(p, p + 1.5, Z(k) + .8, Z(k) + 3.05, D + .06, cols=(.5,), tone=.75)
            f.box('HeroTile', SHADE, a, b, D - .1, D + .16, Z(k) - .30, Z(k) + .30)
    f.pier(2.5, 4.6, Z0, T, 0, D, GREY); f.box('HeroTile', GREY, 9.45, 9.62, D, -.02, Z0, T)
    f.pier(15.5, 18., Z0, 67.6, 0, D - 1, BROWN, slot=(16.45, 16.95), floors=K); f.pier(23.7, 26.1, Z0, 67.7, 0, D - 1, GREY, slot=(24.6, 25.1), floors=K)
    f.pier(31.6, 34., Z0, T, 0, D, GREY); f.pier(40.3, 40.7, Z0, 64.0, .02, D, DARK); g = Front(40.3, 'S'); [g.box('HeroConcrete', (.17, .16, .15), .03, 2.44, -.01, .012, z, z + .035, .1) for z in np.arange(Z0 + .3, 63.9, .75)]; f.pier(44.8, 47.7, Z0, 67.6, 0, D - 1, GREY, slot=(46., 46.5), floors=K); f.pier(56.6, 58.8, Z0, 67.8, 0, D - 1, BROWN, slot=(57.4, 57.9), floors=K); f.pier(64.5, 69.2, Z0, T, 0, D, GREY)
    for a, b, deep in ((9.6, 15.5, 1.7), (26.1, 31.6, 1.7), (40.7, 44.8, 1.7), (47.7, 56.6, 1.05), (58.8, 64.5, 1.05)): f.box('HeroPlaster', CREAM, a, b, D - .2, -deep, Z0, T, .01)
    f.box('HeroPlaster', CREAM, 4.6, 9.46, D - .2, -.5, Z0, T, .01)
    for a, b in ((0, 15.5), (26.1, 44.8), (47.7, 56.6), (58.8, LONG)):     # the edge of the terrace on top
        f.box('HeroTile', GREY, a, b, D if a else -2.3, 0, T, T + 1.0); f.rail(a + .06, b - .06, -.10, T + 1.0, .75)
    for a, b in ((18., 23.7), (34., 40.3)): f.box('HeroTile', GREY, a, b, D - .1, D + .2, T, T + .985)


def south():
    """The end wall with the stripes, the glass corner beside it."""
    f = Front(0., 'S')
    for k in range(FLOORS): corner(f, .12, 2.6, k, -.004)
    f.box('HeroPlaster', CREAM, 2.6, DEPTH - .012, -1., -.012, Z0, TERRACE, 0); stripes(f, 2.68, 6, Z0, TERRACE, 0, 57.4); f.box('HeroTile', GREY, 2.58, 2.70, -.4, .03, Z0, TERRACE)
    f.box('HeroTile', GREY, -.012, DEPTH + .012, -2.3, .02, TERRACE - .004, TERRACE + 1.008); f.rail(.06, DEPTH - .06, -.10, TERRACE + 1., .75)
    f.box('HeroTile', GREY, .02, DEPTH, -1., -.03, -3, Z0, 0)


def north():
    """The other end of the long wing (no photograph): the same, turned round."""
    f = Front(LONG, 'N')
    for k in range(FLOORS): corner(f, .12, 2.6, k, -.004)
    f.box('HeroPlaster', CREAM, 2.6, DEPTH - .012, -1., -.012, Z0, TERRACE, 0); stripes(f, 2.68, 6, Z0, TERRACE, 0, 47.9); f.box('HeroTile', GREY, 2.58, 2.70, -.4, .03, Z0, TERRACE)
    f.box('HeroTile', GREY, -.012, DEPTH + .012, -2.3, .02, TERRACE - .004, TERRACE + 1.008); f.rail(.06, DEPTH - .06, -.10, TERRACE + 1., .75); f.box('HeroTile', GREY, .02, DEPTH, -1., -.03, -3, Z0, 0)


def bay(f, a, k, tone, d=.35, flip=False, wide=6.2):
    """Small balcony, cream pillars with a brown line between them, long balcony, pillars, small balcony."""
    n = [1.5, 1.1, .5, .9, wide, .9, .5, 1.1, 1.8]; x = a + np.concatenate([[0], np.cumsum(n)]); f.band(x[0], x[-1], k, -1.65, d, tone)
    for i, doors in ((0, 1), (4, 2), (8, 1)): f.loggia(x[i], x[i + 1], k, doors=doors, out=d)


def pillars(f, a, z0, z1, wide=6.2):
    n = [1.5, 1.1, .5, .9, wide, .9, .5, 1.1, 1.8]; x = a + np.concatenate([[0], np.cumsum(n)])
    for i in (1, 3, 5, 7): f.box('HeroPlaster', CREAM, x[i], x[i + 1], -1.7, 0, z0, z1, .01)
    for i in (2, 6): f.box('HeroSteel', DARK, x[i], x[i + 1], -1.7, -.25, z0, z1, .02)
    f.box('HeroPlaster', np.asarray(CREAM)*.97, x[0], x[-1], -2.5, -1.6, z0, z1, 0); return x[-1]


def holes(f, a0, a1, z0, z1, wins, K, tone=CREAM, size=2.6, low=.65, deep=.5):
    """A plastered wall with the same windows on each floor. wins: (from, to)."""
    e = [a0] + [q for w in wins for q in w] + [a1]
    for p, q in zip(e[::2], e[1::2]): f.box('HeroPlaster', tone, p, q, -deep, 0, z0, z1, 0)
    for p, q in wins:
        h = [z0]
        for k in K: h += [Z(k) + low, Z(k) + low + size]; f.window(p, q, Z(k) + low, Z(k) + low + size, -.16, cols=(.5,), cross=((0, .36), (0, .84), (1, .84)) if k % 3 else ((1, .36), (0, .84), (1, .84)), tone=1.)
        for s, t in zip(h[::2], h[1::2] + [z1]): f.box('HeroPlaster', tone, p, q, -deep, 0, s, t, 0)


def garden():
    """The side of the long wing that looks into the garden: grey boards in front of cream walls."""
    f = Front(DEPTH, 'E'); K = range(18); T = HIGH + 1.0
    for a in (2.8, 23.9):
        for k in K: bay(f, a, k, GREY)
        pillars(f, a, Z0, HIGH); f.box('HeroTile', GREY, a, a + 14.5, -2.3, .35, HIGH, T)
    f.box('HeroPlaster', CREAM, .005, 2.41, -1, 0, Z0, TERRACE, 0); f.box('HeroPlaster', CREAM, 2.41, 2.8, -1, 0, Z0, T, 0); holes(f, 17.3, 23.9, Z0, T, ((18.4, 19.9), (21.4, 22.9)), K); holes(f, 38.4, 45.2, Z0, T, ((39.6, 41.1), (42.8, 44.3)), K)
    for k in K:
        for a, b in ((45.2, 47.6), (48.3, 52.)): f.band(a, b, k, -1.65, .2, SHADE); f.loggia(a, b, k, doors=1, out=.2, closed=.12)
    f.box('HeroTile', SHADE, 47.6, 48.3, -1.7, .45, Z0, T + .02); f.box('HeroPlaster', CREAM, 45.2, 52., -2.5, -1.6, Z0, HIGH, 0); f.box('HeroTile', SHADE, 45.2, 52., -2.4, .2, HIGH, T)


def second():
    """The second wing as seen from the garden: boards of greenish copper colour, brown ones in the western third."""
    f = Front(WING, 'S'); K = range(18); T = HIGH + 1.0
    g = Front(52., 'S'); g.box('HeroPlaster', CREAM, DEPTH, 32.4, -2.5, -.012, Z0, T, 0); bottle(g, DEPTH, 29.2, Z0, T, 0)          # the closed wall in the corner, with its strip of louvres
    for k in K:
        g.box('HeroConcrete', (.30, .31, .28), 29.5, 30.9, -.1, .012, Z(k) + .42, Z(k) + 2.9)
        for z in np.arange(Z(k) + .50, Z(k) + 2.85, .16): g.box('HeroConcrete', (.36, .37, .33), 29.56, 30.84, .0, .055, z, z + .07, .02)
    g.box('HeroPlaster', LIGHT, 30.9, 32.412, -.1, .02, Z0, T, 0); g.box('HeroPlaster', LIGHT, 29.2, 29.5, -.1, .02, Z0, T, 0)
    g.box('HeroPlaster', LIGHT, 29.2, 32.4, -.1, .03, T - .02, T + .35, 0)
    P = [(33.5, 38.4), (41.1, 43.1), (43.8, 47.4), (48.8, 55.1), (56.5, 58.), (59.4, 63.6)]
    for k in K:
        tone = TAN if k < 15 else GREEN
        f.band(33.4, 43.1, k, -1.65, .35, tone, high=.68)
        if k % 3: f.box('HeroTile', GREEN, 33.4, 33.4 + 2.2 + (k*7 % 5)*.35, .34, .375, Z(k) - .004, Z(k) + .66)
        f.band(43.8, 47.8, k, -1.65, .35, GREEN); f.band(48.8, 63.6, k, -1.65, .35, GREEN)
        for i, (a, b) in enumerate(P): f.loggia(a, b, k, doors=2 if b - a > 3 else 1, out=.35, closed=.10)
    f.box('HeroTile', GREEN, 32.4, 33.4, -2.4, .55, Z0, T + .5); f.box('HeroTile', TAN, 43.1, 43.8, -1.7, .62, Z0, Z(15) + .4); f.box('HeroTile', GREEN, 43.1, 43.8, -1.7, .5, Z(15) + .4, HIGH); f.box('HeroTile', GREEN, 47.9, 48.8, -1.7, .62, Z0, T + .8)
    for a, b in ((38.4, 39.7), (40.3, 41.1), (47.4, 47.92), (55.1, 56.5), (58., 59.4)): f.box('HeroPlaster', CREAM, a, b, -1.7, 0, Z0, HIGH, .01)
    f.box('HeroSteel', DARK, 39.7, 40.3, -1.7, -.25, Z0, HIGH); f.box('HeroPlaster', CREAM, 32.4, 63.7, -2.5, -1.6, Z0, HIGH, 0); f.box('HeroTile', GREEN, 33.4, 63.7, -2.3, .35, HIGH, T)
    h = Front(END, 'S')                                                       # the block at the eastern end, 2.8 m further out
    for k in range(18):
        out = .9 if k >= 16 else .3; h.band(64.7, BACK + .1 if k >= 16 else 69.2, k, -1.65, out, GREEN, .8 if k >= 16 else .72); h.loggia(64.7, 69.1, k, out=out, closed=.15)
        if k >= 16: h.window(71.9, 73.4, Z(k) + .3, Z(k) + 2.8, -.55, cols=(.5,)); h.rail(69.2, BACK - .05, out - .07, Z(k) + .8); h.box('HeroPlaster', PLUM, 69.1, 71.6, -1.7, -.02, Z(k), Z(k + 1) - .01); h.box('HeroPlaster', CREAM, 71.6, BACK - .012, -1.7, -.6, Z(k), Z(k + 1) - .01)
    h.box('HeroPlaster', LIGHT, 63.7, 64.705, -6, -.03, Z0, TOP - .3, 0); h.box('HeroTile', GREEN, 63.68, 64.72, -.12, .35, Z0, TOP); h.box('HeroTile', TAN, 63.66, 64.7, -4.2, .2, TOP - .32, TOP - .02); h.box('HeroPlaster', CREAM, 64.7, 69.1, -2.4, -1.6, Z0, HIGH, 0)
    h.box('HeroPlaster', CREAM, 69.1, BACK - .012, -1.8, -.012, Z0, Z(16), 0); bottle(h, 69.1, BACK, Z0, Z(16), 0); h.box('HeroTile', GREEN, 64.7, BACK + .1, -2.4, .9, HIGH, HIGH + 1.25)


def far():
    """The sides away from the garden and the avenue (no photograph): cream walls, windows and the same balconies."""
    f = Front(LONG, 'N'); K = range(18); T = HIGH + 1.; a = DEPTH
    holes(f, a + .02, a + 5., Z0, T, ((a + 1.4, a + 2.9),), K)
    for s in (a + 5., a + 26.):
        for k in K: bay(f, s, k, GREEN)
        e = pillars(f, s, Z0, HIGH); f.box('HeroTile', GREEN, s, e, -2.4, .35, HIGH, T)
    holes(f, a + 19.5, a + 26., Z0, T, ((a + 20.4, a + 21.9), (a + 23.4, a + 24.9)), K); f.box('HeroPlaster', CREAM, a + 40.52, BACK - .012, -1.8, -.012, Z0, T, 0); bottle(f, a + 47., BACK, Z0, T, 0); holes(f, a + 40.5, a + 47., Z0, T, ((a + 43., a + 44.5),), K)
    g = Front(BACK, 'E'); g.box('HeroPlaster', CREAM, END + .006, END + 3.6, -.6, 0, Z0, T, 0); holes(g, END + 3.6, 67.4, Z0, T, ((56.2, 57.7), (60.2, 61.7), (64.4, 65.9)), K); g.box('HeroPlaster', CREAM, 67.4, LONG - .006, -.6, 0, Z0, T, 0)
    for k in K:
        for s in (END + .5, 67.8)[k >= 16:]: g.band(s, s + 2.4, k, .0, 1.2, SHADE, .3); g.window(s + .5, s + 1.7, Z(k) + .3, Z(k) + 2.7, .04, cols=(), tone=.7); g.rail(s + .05, s + 2.35, 1.13, Z(k) + .3, 1.0, sides=1.05)


def crown():
    """What stands back on the roof: two flats at the ends of the long wing, a middle part, lift houses, the frame with the letters."""
    T = TERRACE + .02; put('HeroConcrete', (.34, .33, .30), .1, DEPTH - .1, .1, LONG - .1, T - .5, T + .06)
    for v0, v1, s in ((2.4, 18.6, 1), (52., 67.2, 0)):
        put('HeroTile', GREY, 2., DEPTH + .015, v0, v1, T, TOP); put('HeroConcrete', (.30, .29, .27), 2.3, DEPTH - .3, v0 + .3, v1 - .3, TOP, TOP + .05)
        w = Front(2., 'W'); m = v0 + v1 - 21. if not s else 0.
        for a, b in ((9.2, 11.4), (13.9, 16.3)):
            for k in (16, 17): w.window(a + (43. if not s else 0), b + (43. if not s else 0), Z(k) + .75, Z(k) + 3.1, .04, cols=(.33, .66), tone=.8)
        e = Front(v0 if s else v1, 'S' if s else 'N')
        for k in (16, 17):
            for a, b in ((5.8, 9.4), (15.5, 18.7)): e.window(a, b, Z(k) + .55, Z(k) + 2.75, .04, cols=(.33, .66), cross=((0, .7), (1, .7), (2, .7)), tone=.8)
        e.box('HeroTile', GREY, 2., DEPTH + .1, -.05, 2.42, Z(17), Z(17) + .95); e.rail(2.07, DEPTH + .03, 2.33, Z(17) + .95, 1.05, sides=2.2)
        for a in (9.3, 15.): e.box('HeroConcrete', SOFFIT, a, a + .4, 0, 2.2, Z(17) - .25, Z(17) + .01)
        e.box('HeroTile', GREY, 9.3, DEPTH + .1, -.05, 2.42, TOP - 1.35, TOP + .1)
        for a in (9.6, 15.): e.box('HeroConcrete', SOFFIT, a, a + .4, 0, 2.2, TOP - 1.6, TOP - 1.34)
    put('HeroTile', GREY, 7.4, DEPTH - 2.4, 18.6, 52., T, HIGH + 1.02); put('HeroConcrete', (.34, .33, .30), 7.8, DEPTH - .4, 18.8, 51.8, HIGH + .6, HIGH + 1.06)
    w = Front(7.4, 'W')
    for a in np.arange(20.4, 50., 5.2):
        for k in (16, 17): w.window(a, a + 2.4, Z(k) + .6, Z(k) + 3., .04, cols=(.5,), tone=.8)
    for u0, u1, v0, v1, h, mat, tone in ((9., 14., 24., 30., 2.6, 'HeroTile', SHADE), (10., 15., 40., 45., 2.8, 'HeroTile', SHADE)): put(mat, tone, u0, u1, v0, v1, HIGH + 1.05, HIGH + 1.05 + h)
    put('HeroConcrete', (.32, .31, .28), DEPTH - 1.2, BACK - .3, 53., LONG - .3, HIGH + .3, HIGH + .62)
    put('HeroTile', GREEN, DEPTH + .2, BACK - .1, LONG - .54, LONG - .02, HIGH + .012, HIGH + 1.02); put('HeroTile', GREEN, BACK - .64, BACK - .02, END + .4, LONG - .1, HIGH + .02, HIGH + 1.03)
    for u0, u1, v0, v1, h in ((37., 42., 59., 65., 2.7), (55., 60., 59., 65., 2.7), (68.5, 72., 56., 60., 1.9)): put('HeroPlaster', CREAM, u0, u1, v0, v1, HIGH + .6, HIGH + .6 + h); put('HeroTile', TAN, u0 - .3, u1 + .3, v0 - .3, v1 + .3, HIGH + .6 + h, HIGH + .8 + h)
    for i in range(26):
        long = dice.random() < .4; u, v = (dice.uniform(9, 19), dice.uniform(31, 39)) if long else (dice.uniform(43, 54), dice.uniform(58, 68)); z = HIGH + (1.05 if long else .6); s = dice.uniform(.35, .6); put('HeroConcrete', (.45, .45, .43), u, u + 2*s, v, v + s, z, z + dice.uniform(.6, 1.1))
    # the letters: a made-up name, on a frame of thin bars
    f = Front(3., 'S')
    for a in np.arange(2.4, 18.6, 1.1): f.box('HeroSteel', (.55, .55, .55), a, a + .07, -.35, -.28, TOP, TOP + (3.3 if a < 13.2 else 2.0)); f.box('HeroSteel', (.55, .55, .55), a, a + .07, -.35, -1.7, TOP + .4, TOP + .47)
    for z, a in ((TOP + .75, 18.4), (TOP + 1.9, 18.4), (TOP + 3.2, 13.1)): f.box('HeroSteel', (.55, .55, .55), 2.3, a, -.40, -.33, z, z + .07)
    put('HeroSteel', (.75, .75, .75), 20., 20.12, 6., 6.12, TOP, TOP + 9.6)


def letters():
    """The letters look south; the kit writes them looking to the front, so they are turned here."""
    for text, a, high, z, long in (('KAKAO', 2.5, 2.7, TOP + .8, 10.6), ('EVI', 14., 1.35, TOP + 1.5, 4.4)):
        import bpy
        c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.extrude = .5; c.offset = .02; c.resolution_u = 2; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
        V = np.array([v.co[:] for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles]); s = high/.70; w = long/np.ptp(V[:, 0]); P = np.stack([VC - 3. + V[:, 2]*.35 - .02, a - UC + (V[:, 0] - V[:, 0].min())*w, z + V[:, 1]*s], 1); T = P[F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(g, axis=1); ok = l > 1e-9; T, g = T[ok], g[ok]/l[ok, None]
        n0 = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0])[ok]; same = (np.stack([n0[:, 2], n0[:, 0], n0[:, 1]], 1)*g).sum(1) > 0; T = np.where(same[:, None, None], T, T[:, ::-1]); g = np.where(same[:, None], g, -g)
        cw.lay('HeroSail', T.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(len(T)*3).reshape(-1, 3), np.zeros((len(T)*3, 2)), np.tile([.62, .57, .44], (len(T)*3, 1))); bpy.data.objects.remove(o)


def core():
    """The closed bodies behind the fronts."""
    put('HeroPlaster', CREAM, 2.45, DEPTH - 1.8, .9, LONG - .9, Z0 + .02, TERRACE, 0); put('HeroPlaster', CREAM, 7.5, DEPTH - 2.4, 2.5, 67., TERRACE, HIGH, 0); put('HeroPlaster', CREAM, DEPTH - 1.6, BACK - .55, WING + 2.42, LONG - 1.75, Z0 + .02, HIGH + .32, 0)
    put('HeroConcrete', SOFFIT, .05, DEPTH - .05, .05, LONG - .05, Z0 - .25, Z0 + .05)


def flush():
    """Lays all boxes and panes that were collected."""
    for mat, L in store.items(): q = np.array(L); bd.box(*q[:, :6].T, mat, np.clip(q[:, 6:], 0, 1))
    store.clear(); V, N, F, UV, C, b = [], [], [], [], [], 0; r = dice
    for f, a0, a1, z0, z1, d, tone, kind in glass:
        P = np.array([f.at(a, d, z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]); n = f.out; u = np.cross([0, 0, 1.], n); t = r.normal(0, .0045, 2); m = n + t[0]*u + [0, 0, t[1]]; m = m/np.linalg.norm(m); c = P.mean(0); P = P - ((P - c)@m/(n@m))[:, None]*n
        if np.cross(P[1] - P[0], P[2] - P[0])@n < 0: P = P[::-1]
        cell = cw.ROOMS - cw.RARE + r.integers(0, 2) if kind == 'bare' else r.integers(0, cw.ROOMS) if r.random() < .06 else r.integers(0, cw.ROOMS - cw.RARE); x = (P@u); x = (x - x.min())/np.ptp(x); z = (P[:, 2] - z0)/(z1 - z0); s = .02 + .96*np.clip(np.stack([x, z], 1), 0, 1)
        V.append(P); N.append(np.tile(m, (4, 1))); F.append(np.array([[0, 1, 2], [0, 2, 3]]) + b); b += 4; UV.append(np.stack([(cell % 8 + s[:, 0])/8, (cell//8 + s[:, 1])/4], 1)); C.append(np.tile(np.array([1, 1, 1.])*np.clip(tone*(1 + r.normal(0, .09)), .3, 1.), (4, 1)))
    if V: cw.lay('HeroGlass', np.concatenate(V), np.concatenate(N), np.concatenate(F), np.concatenate(UV), np.concatenate(C))
    glass.clear()
