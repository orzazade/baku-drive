"""Parts the palace is put together from: walls between two corners, copings, floors, windows, portals, columns. See palace.py for the buildings."""
import numpy as np
from contextlib import contextmanager
from math import sin, cos, pi, tau, atan2, hypot, radians
import mason as m, finestone, relief
from finestone import niche_line, spun, pointed, stalactite, conch
from mason import lin
from relief import noise2

# Shades of the stone, read off the photographs and set against them in the renders (README.md, "Colour")
GOLD, SAND, PALE, BROWN, GREY, NEW = [lin(c)*[.93, 1., 1.14] for c in ('b99c6c', 'c4a87a', 'd3bd94', '9a7b50', 'ab9a78', 'd8c6a4')]
IRON, DARK, LEAD = (.020, .019, .018), (.010, .009, .008), lin('6b665c')
# how each wall leans away from the middle colour, measured in the photographs (red, green, blue)
TINT = {k: np.array(v) for k, v in dict(smooth=(.93, .97, 1.10), tomb=(1.08, 1.17, 1.38), rough=(.86, .81, .75), pale=(.95, .97, 1.06), court=(.91, .96, 1.11), dome=(1.12, 1.18, 1.42), pave=(.86, .90, 1.05)).items()}
step = lambda x, a, b: np.clip((x - a)/(b - a), 0, 1)


def look(kind='smooth', salt=0):
    """How the stones of one wall look: shares of the six shades, wandering over the wall, with fields that were laid again in paler stone."""
    base = dict(smooth=(.26, .28, .14, .10, .20, .02), tomb=(.20, .28, .22, .04, .22, .04), rough=(.40, .17, .06, .24, .12, .01), pale=(.10, .30, .38, .01, .11, .10), court=(.18, .30, .22, .04, .20, .06), dome=(.10, .30, .34, .01, .18, .07), pave=(.06, .30, .32, .02, .28, .02))[kind]
    T = np.array([GOLD, SAND, PALE, BROWN, GREY, NEW])*TINT[kind]; even = dict(smooth=.46, rough=.66, tomb=.52, dome=.20, pave=.42).get(kind, .44); rough = dict(rough=.011, tomb=.004).get(kind, .0022)
    def f(n, u, z, rng):
        p = np.tile(base, (n, 1)).astype(float); a, b = noise2(u, z, 3.7, 40 + salt), noise2(u, z, 1.5, 41 + salt)
        p[:, 5] += .6*step(a, .74, .82)*(kind not in ('dome', 'pave')); p[:, 3] += .30*step(b, .62, .85); p[:, 4] += .25*step(b, .35, .15); c = np.cumsum(p, 1)/p.sum(1)[:, None]; k = (rng.random(n)[:, None] > c).sum(1).clip(0, 5)
        t = T[k]*even + (T[0]*.35 + T[1]*.65 if kind not in ('dome', 'pave') else T[2])*(1 - even); return t*(1 + rng.normal(0, .05, n).clip(-.12, .12))[:, None], rng.normal(0, rough, n)
    return f


def old_face(step=.17, deep=.7, **k):
    """While this is open, the outer faces of the palace walls get worn, uneven stones, as the walls to the street in the east have on the photographs; what lies in the ground or looks inwards stays flat."""
    import worn, levels
    def when(z): o, t, out = m.here[-1]; return out[0]*(o[0] - 8) + out[1]*(o[1] + 6) > 0 and o[0] + t[0]*4 > 28 and z > float(levels.height([o[0] + t[0]*4], [o[1] + t[1]*4])[0]) - deep
    return worn.faces(when, 77, step=step, swell=.024, pits=.55, **k)


# --- corners and walls ---------------------------------------------------------------------------------------------------------------------------------
@contextmanager
def side(p, q, z=0.):
    """Local axes on the wall from corner p to corner q, seen from outside: the building lies to the left of the way from p to q."""
    t = np.array([q[0] - p[0], q[1] - p[1], 0.]); L = np.linalg.norm(t); t /= L; m.here.append((np.array([p[0], p[1], z]), t, np.array([t[1], -t[0], 0.])))
    try: yield L
    finally: m.here.pop()


def bends(P, closed=False):
    """How far the sheet behind the stones stops before each corner of a path with the house to its left: outer corners .04, inner ones it runs past."""
    P = np.array(P, float); e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; b = np.roll(e, 1, 0); t = np.arctan2(b[:, 0]*e[:, 1] - b[:, 1]*e[:, 0], (b*e).sum(1)); k = .04*np.sign(t)*np.minimum(np.abs(np.tan(t/2)), 1.5)
    if not closed: k[0] = k[-1] = .04
    return [float(v) for v in k]


def ccw(P): return P if m.area(P) > 0 else P[::-1]


def ring(P, z0, z1, holes={}, kind='smooth', seed=1, low=.20, high=.40, length=(.38, .95), bevel=.006, sink=.007, zs=None, skip=(), drips=True):
    """The outer walls of a building on the corners P (against the clock). holes: number of the wall -> list of openings (see Opening)."""
    zs = finestone.heights(z0, z1, low, high, seed) if zs is None else zs; n = len(P); K = bends(P, True)
    for i in range(n):
        if i in skip: continue
        with side(P[i], P[(i + 1) % n]) as L:
            H = holes.get(i, []); r = np.random.default_rng(seed*31 + i); dr = [(0, L, z1, .30, .55)] if drips else []; dr += [(o.u - o.w/2, o.u + o.w/2, o.z0, .34, .5) for o in H]
            finestone.wall(0, L, z0, z1, 0, [o.poly for o in H], zs=zs, look=look(kind, seed*7 + i), seed=seed*31 + i, bevel=bevel, sink=sink, length=length, drips=dr, deep=z0 + 2.4 if z1 - z0 > 5 else None, core=(K[i], K[(i + 1) % n]))
            EDGE[0] = sink; [o.fill() for o in H]; EDGE[0] = .007
    return zs


def coping(P, z, out=.07, high=.15, deep=.34, inner=None, closed=True, tone=None):
    """The stones on top of a wall, standing out a little; inside they go down to the roof (inner)."""
    pr = [(-deep*.6, z - .003), (.001, z - .003), (out*.55, z + .012), (out, z + .045), (out, z + high - .02), (out - .02, z + high), (-deep, z + high + .015)] + ([(-deep, inner)] if inner is not None else [(-deep, z)])
    m.moulding([(x, -y) for x, y in P], pr, closed=closed, stone=.85, tint=1.03 if tone is None else tone)


def floor(P, z, size=(.45, .85), row=(.38, .60), kind='pave', seed=1, mat='HeroPave', holes=(), bevel=.006, sink=.006, tint=1., x0=None):
    """Slabs in a convex outline, looking up. z: a height, or a function (x, y) -> height for a slope."""
    P = np.array(P, float); h = z if callable(z) else (lambda x, y: np.full(len(x), float(z))); e = .05
    def f(V, N):
        x, y = V[:, 0], V[:, 2]; zz = h(x, y); gx, gy = (h(x + e, y) - zz)/e, (h(x, y + e) - zz)/e; up = np.stack([-gx, -gy, np.ones(len(x))], 1); up /= np.linalg.norm(up, axis=1)[:, None]
        return np.stack([x, y, zz], 1) + up*V[:, 1:2], N[:, :1]*[[1., 0, 0]] + N[:, 1:2]*up + N[:, 2:]*[[0, 1., 0]]
    keep, m.warp = m.warp, f; lk = look(kind, seed)
    try: finestone.wall(P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), 0., holes, outline=[tuple(q) for q in P], length=size, low=row[0], high=row[1], look=lambda *a: (lambda t, o: (t*tint, o))(*lk(*a)), seed=seed, mat=mat, bevel=bevel, sink=sink)
    finally: m.warp = keep
    under(P, h)


def under(P, h, s=2.):
    """A plain sheet a hand under a floor, so that no look slips down where two floors meet."""
    keep, m.here = m.here, [m.here[0]]; O = ccw([tuple(map(float, q)) for q in P]); lo, hi = np.floor(np.min(O, 0)/s).astype(int), np.floor(np.max(O, 0)/s).astype(int)
    for i in range(lo[0], hi[0] + 1):
        for j in range(lo[1], hi[1] + 1):
            q = finestone.inside_of([(i*s, j*s), (i*s + s, j*s), (i*s + s, j*s + s), (i*s, j*s + s)], O)
            if len(q) < 3 or m.area(q) < 1e-5: continue
            q = finestone.tidy(q); z = h(q[:, 0], q[:, 1]) - .057
            if len(q) > 2: m.put('HeroPave', np.stack([q[:, 0], -q[:, 1], z], 1), [(0, 0, 1.)]*len(q), [(0, k, k + 1) for k in range(1, len(q) - 1)], q/2.2, finestone.CORE)
    m.here = keep


def lid(P, z, tone, mat='HeroPave', up=True):
    """A plain flat piece, any outline."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    F = [tuple(t) for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in P]])]; keep, m.here = m.here, [m.here[0]]; A = np.array(P, float); big = np.ptp(A, axis=0).max() > 4; s = 2.3; r = np.random.default_rng(int(abs(A).sum()*10))
    try:
        if not big: m.put(mat, [(x, -y, z) for x, y in P], [(0, 0, 1. if up else -1.)]*len(P), F, A/2.2, tone); return
        T = {}
        for f in F:          # large ones in fields, so that light and dirt can change across them
            t = ccw([tuple(A[i]) for i in f]); lo, hi = np.floor(np.min(t, 0)/s).astype(int), np.floor(np.max(t, 0)/s).astype(int)
            for i in range(lo[0], hi[0] + 1):
                for j in range(lo[1], hi[1] + 1):
                    q = finestone.inside_of(t, [(i*s, j*s), (i*s + s, j*s), (i*s + s, j*s + s), (i*s, j*s + s)])
                    if len(q) < 3 or m.area(q) < 1e-5: continue
                    c = T.setdefault((i, j), np.asarray(tone)*(1 + r.normal(0, .035))); q = finestone.tidy(q); q.shape[0] > 2 and m.put(mat, [(x, -y, z) for x, y in q], [(0, 0, 1. if up else -1.)]*len(q), [(0, k, k + 1) for k in range(1, len(q) - 1)], q/2.2, c)
    finally: m.here = keep


def roof(P, z, seed=1, tint=.92):
    """A flat roof of pale slabs: the outline is cut into triangles that lie as one."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    lid(P, z, PALE*tint)


# --- openings ------------------------------------------------------------------------------------------------------------------------------------------------
class Opening:
    """A hole in a wall with what stands in it. u: middle, z0: foot."""
    def __init__(self, u, z0, w, h, fill, poly=None): self.u, self.z0, self.w, self.h, self._f = u, z0, w, h, fill; self.poly = poly or m.rect(u, w, z0, z0 + h)
    def fill(self): self._f(self)


EDGE = [.007]          # how far the joints lie back in the wall whose openings are being filled


def around(poly, prof, d=0., s=None, both=False, **k):
    """mason.around for work that meets finely jointed stones: where a moulding ends on their face it runs on into it, and where a reveal ends at the edge of a hole a small lip runs on
    behind the stones, for their worn edges lie back and one would look past them. s: how far back, a hair more than the joint. both: the far end meets stones too."""
    s = EDGE[0] + .0006 if s is None else s; t = max(s, .013)
    p = [tuple(map(float, q)) for q in prof]
    if both: p = [(.02, p[0][1] + s + .006), (0., p[0][1] + s), *p[1:]]
    if p[-1] == (0., 0.) and p[-2][0] == 0: p[-1:] = [(0., -s), (.02, -s - .006)]
    elif p[-1][1] == 0: p[-1] = (p[-1][0], -t)
    if p[0][1] == 0: p[0] = (p[0][0], -t)
    m.around(poly, p, d, **k)
def reveal(o, deep, tone=None, foot=False, s=None): around([tuple(q) for q in m.grow(o.poly, .0013)], [(0, -deep), (0, 0)], 0., s, skip_foot=foot, tone=tone, stone=.7)          # a hair behind the sides of the stones, or both flicker
def dark(o, d): p = m.grow(o.poly, .004); m.flat([tuple(q) for q in p], d, 'HeroDark', DARK)


def slit(u, z0, h=.75, w=.13, s=None):
    def f(o): reveal(o, .45, GOLD*.62, s=s); dark(o, -.45)
    return Opening(u, z0, w, h, f)


def lattice(u, z0, w, h, style='star', deep=.13, wood=None):
    """A window closed with a screen of stone or wood: squares, or stars and rhombs, with the dark room behind."""
    tone = PALE*.92 if wood is None else np.asarray(wood); mat = 'HeroStone' if wood is None else 'HeroWood'
    def f(o):
        reveal(o, deep + .10); dark(o, -deep - .10); a, b, c, e = u - w/2, u + w/2, z0, z0 + h; fr = .055; d0, d1 = -deep - .05, -deep; box = lambda x0, x1, y0, y1, dd=0.: m.box(x0, x1, d0, d1 + dd, y0, y1, mat=mat, tone=tone*(1 + m.rng.normal(0, .04)), bevel=0)
        box(a, a + fr, c, e, .012); box(b - fr, b, c, e, .012); box(a + fr, b - fr, c, c + fr, .012); box(a + fr, b - fr, e - fr, e, .012); a, b, c, e = a + fr, b - fr, c + fr, e - fr
        if style == 'square':
            nu, nz = max(2, round((b - a)/.135)), max(2, round((e - c)/.135)); t = .050
            for x in np.linspace(a, b, nu + 1)[1:-1]: box(x - t/2, x + t/2, c, e)
            for y in np.linspace(c, e, nz + 1)[1:-1]: box(a, b, y - t/2, y + t/2, .004)
        else:
            nu = max(1, round((b - a)/.30)); s = (b - a)/nu; nz = max(1, round((e - c)/s)); sz = (e - c)/nz; r = .5
            for i in range(nu):
                for j in range(nz):
                    x, y = a + (i + .5)*s, c + (j + .5)*sz; P = [(x + r*s*cos(k*pi/4 + pi/8)*.62, y + r*sz*sin(k*pi/4 + pi/8)*.62) for k in range(8)]
                    m.rib(P, .042, -deep - .035, .030, mat, tone, closed=True)
                    for k in range(8): q = P[k]; g = (k*pi/4 + pi/8); e1 = (np.clip(x + s*.5*np.sign(cos(g)), a, b), y + sz*.5*sin(g)*1.0) if abs(cos(g)) > abs(sin(g)) else (x + s*.5*cos(g), np.clip(y + sz*.5*np.sign(sin(g)), c, e)); m.rib([q, e1], .038, -deep - .036 - .0012*k - .0006*((i + j) % 2), .028, mat, tone)
    return Opening(u, z0, w, h, f)


def spout(u, z, out=.55):
    """A lead spout that throws the rain off a roof."""
    m.tube([(u, -.05, z + .05), (u, out*.6, z - .02), (u, out, z - .10)], .045, 6, 'HeroIron', LEAD*.35)


# --- facets of a dome -----------------------------------------------------------------------------------------------------------------------------------------
@contextmanager
def facet(x, y, start, n, i, prof, high):
    """Flat work (u, d, z) laid on side i of a many-sided dome: u from -1 to 1 times the half width at the foot, z the height over it (0..high). prof(t) -> corner radius, height."""
    a0, a1 = start + tau*i/n, start + tau*(i + 1)/n; c0, c1 = np.array([cos(a0), sin(a0)]), np.array([cos(a1), sin(a1)]); half = prof(0)[0]*sin(pi/n); mid = (c0 + c1)/2; mid /= np.linalg.norm(mid); t = np.array([-mid[1], mid[0]])
    T = np.linspace(0, 1, 400); R = np.array([prof(v)[0] for v in T]); Z = np.array([prof(v)[1] for v in T]); Z0 = Z - Z[0]
    def f(V, N):
        r = np.interp(V[:, 2], Z0, R); s = np.clip(V[:, 0]/half, -1, 1)*.5 + .5; p = r[:, None]*(c0*(1 - s)[:, None] + c1*s[:, None]); g = (np.interp(V[:, 2] + .01, Z0, R) - np.interp(V[:, 2] - .01, Z0, R))/.02*cos(pi/n)
        w = np.stack([np.ones(len(g)), -g], 1); w /= np.linalg.norm(w, axis=1)[:, None]; out = np.concatenate([mid[None]*w[:, :1], w[:, 1:]], 1); up = np.concatenate([-mid[None]*w[:, 1:], w[:, :1]], 1)
        return np.concatenate([p + [x, y], (V[:, 2] + Z[0])[:, None]], 1) + out*V[:, 1:2], N[:, :1]*np.array([[*t, 0]]) + N[:, 1:2]*out + N[:, 2:]*up
    keep, m.warp = m.warp, f
    try: yield half
    finally: m.warp = keep


def on_line(q, a, b): a, b = np.array(a, float), np.array(b, float); t = np.clip(((q - a)@(b - a))/((b - a)@(b - a)), 0, 1); return np.linalg.norm(q - a - t[:, None]*(b - a), axis=1) < 1e-5


def inlay(polys, tones, d, band, seed=1, sink=.010, bevel=.012, mat='HeroStone', soft=()):
    """soft: lines (a, b) on which no joint shows. Large flat stones of any convex shape on a bent facet: cut into bands so that they follow the bend, the cuts do not show."""
    P, T, O, U, R = [], [], [], [], []; r = np.random.default_rng(seed)
    for p, t, o in zip(polys, tones, d):
        p = [tuple(map(float, q)) for q in p]; p = ccw(p); uv = r.random(2)*7; lo, hi = min(q[1] for q in p), max(q[1] for q in p); k = max(1, int(np.ceil((hi - lo)/band)))
        for a, b in zip(np.linspace(lo, hi, k + 1)[:-1], np.linspace(lo, hi, k + 1)[1:]):
            c = m.clip(m.clip(p, (0, a), (1, a), True), (0, b), (1, b), False) if k > 1 else p
            if len(c) < 3: continue
            c = finestone.tidy(c)
            if len(c) > 2 and m.area([tuple(q) for q in c]) > 1e-6: P.append(c); T.append(t); O.append(o); U.append(uv); r_ = finestone.joints(c, (1e9, 1e9, 1e9, 1e9), [p], None); q = (c + np.roll(c, -1, 0))/2; R.append(r_ & ~np.any([on_line(q, *l) for l in soft], 0) if len(soft) else r_)
    finestone.stones(P, np.array(O), np.array(T), 0., sink, bevel, mat, np.array(U), real=R)


# --- portals -------------------------------------------------------------------------------------------------------------------------------------------------
def plate(outer, holes, d, mat='HeroCarved', tone=None, tile=1., off=(0., 0.)):
    """A flat field with holes, in one piece (carved fields, where no joints show)."""
    ps = [[tuple(map(float, q)) for q in ccw(list(outer))]]
    for h in holes: ps = m.outside(ps, [tuple(map(float, q)) for q in ccw(list(h))])
    for p in ps: a = np.array(p); m.flat(p, d, mat, SAND if tone is None else tone, uv=(a + off)/tile)


def frame(u0, u1, z0, z1, prof, tone=None, stone=.8):
    """A moulding on three sides of an upright rectangle. prof: (inwards, d) from the outer edge to the inner one."""
    w = prof[-1][0]; r = [(u0 + w, z0), (u1 - w, z0), (u1 - w, z1 - w), (u0 + w, z1 - w)]
    o = [(w - a, b) for a, b in prof[::-1]]; m.around(r, [(o[0][0], o[0][1] - .014), *o[1:-1], (w, -.0076), (w + .02, -.0136)], 0., tone=tone, stone=stone)


def half_at(poly, uc):
    """How far the right side of an arch stands from its middle at each height."""
    p = np.array(poly); q = p[(p[:, 0] >= uc - 1e-6)]; q = q[np.argsort(q[:, 1], kind='stable')]; return lambda z: np.interp(z, q[:, 1], q[:, 0] - uc)


def behind(A, d, deep, z):
    """A plain shell behind a niche: where two of its pieces do not quite touch one sees stone and not through the house. z: its back starts here, over the door."""
    g = [tuple(q) for q in m.grow(A, .28)]; m.around(g, [(0, -deep), (0, -.05)], d, tone=GOLD*.6, stone=0.); b = m.clip(g, (0, z), (1, z), True); m.flat(b, d - deep, 'HeroStone', GOLD*.6)


def niche(uc, w, z0, top, deep, spring, rows=4, cells=10, turn=58., rise=.76, d=0., kind='smooth', seed=1, tone=None, door=None, lip=.16, flutes=9, high=None, shut=True, square=9.):
    """A tall pointed niche: smooth sides and back, stalactites from `spring` up, a fluted shell on top. Returns the outline of its arch.
    door: an Opening in the back wall. high: height of a row of stalactites."""
    A = m.point(uc, w, z0, top, 9, turn, rise); half = half_at(A, uc); around([tuple(q) for q in m.grow(A, .0013)], [(.02, -lip), (0, -lip + .0095), (0, 0)], d, tone=tone, stone=.45); z_top = top - .05; high = high or (z_top - spring)*.62/max(rows, 1); r = np.random.default_rng(seed)
    behind(A, d, deep + .24, door.z0 + door.h + .1 if door else z0)
    if shut:
        zs = finestone.heights(z0, spring + .05, .24, .40, seed)
        with m.at(uc - w/2, -d, 1): finestone.wall(lip - .01, deep, z0, spring + .05, 0, zs=zs, look=look(kind, seed + 1), seed=seed + 1)
        with m.at(uc + w/2, -d, 3): finestone.wall(-deep, .01 - lip, z0, spring + .05, 0, zs=zs, look=look(kind, seed + 2), seed=seed + 2)
        finestone.wall(uc - w/2, uc + w/2, z0, spring + .05, d - deep, [door.poly] if door else [], zs=zs, look=look(kind, seed + 3), seed=seed + 3)
        if door:
            with m.at(0, -(d - deep)): door.fill()
    Z = [spring + high*i for i in range(rows + 1)]; f = [(z - spring)/(z_top - spring) for z in Z]; L = [(half(z) + .035, deep*(1 - g)**.62*.985 + .03, 2.2 + (square - 2.2)*max(0, 1 - 1.5*g)**1.3) for z, g in zip(Z, f)]
    line = lambda a, k: niche_line(*a, k, d - .06) + [uc, 0]; T = [(line(L[i], cells - i), line(L[i + 1], cells - i), Z[i], Z[i + 1]) for i in range(rows)]
    if rows: finestone.stalactite(T, tone=SAND if tone is None else tone, seed=seed, hollow=.55, fine=(5, 6)); q = line(L[-1], cells) - [uc, d]; k = len(q); m.put('HeroStone', np.concatenate([np.concatenate([q*s + [uc, d], np.full((k, 1), Z[-1] - .004)], 1) for s in (.985, 1.2)]), [(0, 0, 1.)]*(2*k), m.grid_faces(k, 2), np.concatenate([q, q]), finestone.CORE)          # closes the top row under the shell
    finestone.vault(lambda z: half(min(z, top - .002)) + .012, L[-1][1], Z[-1] - .02, top + .004, d - .06, uc, (L[-1][2], 2.2), flutes, .055, tone=SAND if tone is None else tone)
    return A


def leaf_door(u, z0, w, h, deep=.32, tone=None, arched=True, iron=True):
    """A wooden door of two leaves in a plain opening."""
    t = lin('5b3a22') if tone is None else tone; p = m.point(u, w, z0, z0 + h, 6) if arched else m.rect(u, w, z0, z0 + h)
    def f(o):
        reveal(o, deep + .02, foot=True); a = np.array(m.grow(p, .004)); m.flat([tuple(q) for q in a], -deep, 'HeroWood', t, uv=np.stack([(a[:, 0] - u)/w + .5, (a[:, 1] - z0)/2.4], 1)); m.box(u - .025, u + .025, -deep, -deep + .03, z0 + .02, z0 + h*.93, mat='HeroWood', tone=t*.7, bevel=0)
        for s in (-1, 1):
            for z in (.14, .50, .80): m.box(u + s*(w/2 - .03), u + s*.05, -deep, -deep + .018, z0 + h*z - .03, z0 + h*z + .03, mat='HeroIron' if iron else 'HeroWood', tone=IRON if iron else t*.8, bevel=0)
        m.box(u - w/2, u + w/2, -deep, .02, z0 - .10, z0 + .012, mat='HeroPave', tone=SAND*.8, bevel=0)
    return Opening(u, z0, w, h, f, p)


def gap(u, w): return Opening(u, -90, w, 180, lambda o: None)


def portal(c, e, z, W, H, back, out, w, top, deep, spring, rows, cells, writing, carve, frame_, door, high=None, flutes=9, square=9., shields=0, seed=1, back_door=None, lines=0, script='HeroScript', panel=None, sill=True, foot=-3.5, kind='smooth'):
    """A tall block with a pointed niche in a sunk frame. c: middle of the wall it stands on; e: the way along the wall with the house to the left; out: how far it stands
    before the wall; back: how thick it is. writing: a line of script between two heights; carve: the carved field goes from here up to the writing. Heights count from z."""
    n = np.array([e[1], -e[0]]); a, b = [np.array(c) + e*W/2*s + n*out for s in (-1, 1)]; P = [a, b, b - n*back, a - n*back]; u = W/2; f0, f1 = frame_; d = -.12 if f1 - f0 < .3 else -.20
    with side(a, b, z) as L:
        A = m.point(u, w, 0, top, 9); finestone.wall(0, W, foot, H, 0, [m.rect(u, W - 2*f0, 0, H - f0)], look=look(kind, seed), seed=seed); g = f1 - f0
        frame(f0, W - f0, 0, H - f0, [(0, 0), (.05, -.05), (.05, -.09), (.11, -.09), (g, -.05), (g, d)] if g < .3 else [(0, 0), (.04, -.04), (.04, -.09), (g*.52, -.09), (g*.56, -.13), (g, d)])
        zc, z1, z2 = carve, writing[0], writing[1]; f = lambda p, q: m.rect(u, W - 2*f1, p, q)
        if panel:          # a plain field; a carved band round the arch, a line of writing between two shields
            B = m.grow(A, .30); finestone.wall(f1 - .03, W - f1 + .03, 0, z2, d, [A], look=look(kind, seed + 1), seed=seed + 1, length=(.6, 1.2)); around(B, [(0, 0), (.015, .035), (.07, .035), (.09, 0)], d, stone=.6)
            hull_ = [tuple(q) for q in np.array(B) if q[1] > spring]; plate([(u - w/2 - .30, spring), (u + w/2 + .30, spring), *[q for q in hull_ if q[1] > spring + .01]], [A], d + .012); m.flat(m.rect(u, panel, z1, z2), d + .02, 'HeroScript', SAND, uv=np.array([(0, 0), (panel/(z2 - z1)/4, 0), (panel/(z2 - z1)/4, 1), (0, 1)])); m.around(m.rect(u, panel, z1, z2), [(0, .02), (.0, .035), (.05, .035), (.07, 0)], d, skip_foot=False, stone=.8)
        else: back_ = m.outside([[(f1 - .03, zc - .3), (W - f1 + .03, zc - .3), (W - f1 + .03, H - f0), (f1 - .03, H - f0)]], [tuple(q) for q in m.grow(A, .002)]); [m.flat(q, d - .05, 'HeroStone', finestone.CORE) for q in back_]; finestone.wall(f1 - .03, W - f1 + .03, 0, zc, d, [A], look=look(kind, seed + 1), seed=seed + 1); plate(f(zc, z1), [A], d); plate(f(z1, z2), [], d, script, off=(0, -z1), tile=z2 - z1 if script == 'HeroScript' else 1.); around(m.grow(A, .26), [(0, 0), (.015, .04), (.06, .04), (.08, 0)], d, stone=.6)
        if H - f1 - z2 > .02: plate(f(z2, H - f1), [], d, 'HeroStone')
        for s in (-1, 1) if shields else (): boss(u + s*(W/2 - f1 - shields*1.3), (z1 + z2)/2 if panel else z1 - shields*1.9, shields, d)
        around(A, [(0, 0), (.02, .03), (.09, .03), (.11, 0)], d, stone=.5); niche(u, w, 0, top, deep, spring, rows, cells, d=d, seed=seed + 2, door=door, high=high, flutes=flutes, square=square)
        if lines:          # carved panel over the door
            with m.at(0, -(d - deep)): q = door.z0 + door.h; around(m.rect(u, door.w + .42, door.z0, q + .95), [(0, 0), (.02, .03), (.07, .03), (.09, 0)], 0, stone=.7); plate(m.rect(u, door.w + .40, q + .42, q + .94), [], .012, 'HeroScript', off=(0, -q - .42), tile=.26); plate(m.rect(u, door.w + .40, q - .55, q + .42), [m.grow(door.poly, .10)], .012)
        m.box(u - w/2 - .02, u + w/2 + .02, d - deep, d + .02, -.3, .05, mat='HeroPave', tone=PALE*.8, bevel=0)
        if sill:
            for s in (-1, 1): m.box(u + s*(w/2 - .02), u + s*(w/2 - .42), d - deep + .02, .55, -.1, .72, mat='HeroPave', tone=SAND, bevel=.02)
    for i in (1, 3):
        with side(P[i], P[(i + 1) % 4], z) as L: finestone.wall(0, L, foot, H, 0, look=look(kind, seed + 3 + i), seed=seed + 3 + i)
    with side(P[2], P[3], z) as L: finestone.wall(0, L, foot, H, 0, [back_door.poly] if back_door else [], look=look(kind, seed + 5), seed=seed + 5); back_door and back_door.fill()
    coping([tuple(p) for p in P], z + H, .06, .12, .3, z + H + .05); roof(P, z + H + .05)


def boss(u, z, r, d, tone=None, mat='HeroCarved'):
    """A round carved shield."""
    n = 28; t = SAND if tone is None else tone; a = tau*np.arange(n + 1)/n
    for r0, d0, r1, d1, ma in ((r*1.12, -.013, r*1.12, .05, 'HeroStone'), (r*1.12, .05, r, .055, 'HeroStone'), (r, .055, r*.94, .03, 'HeroStone'), (r*.94, .03, 0.004, .075, mat)):
        V = [(u + q*cos(x), d + e, z + q*sin(x)) for q, e in ((r0, d0), (r1, d1)) for x in a]; g = np.array([r0 - r1 if abs(d1 - d0) < 1e-9 else abs(d1 - d0), 0]); wn = np.array([d1 - d0, r0 - r1]); wn = wn/np.linalg.norm(wn)
        m.put(ma, V, [(cos(x)*wn[0], abs(wn[1]) + .05, sin(x)*wn[0]) for _ in (0, 1) for x in a], m.grid_faces(n + 1, 2), [(q*cos(x)/1. + .25, q*sin(x)/1. + .25) for q in (r0, r1) for x in a], t)


# --- free-standing walls ------------------------------------------------------------------------------------------------------------------------------------------
def mitres(P, closed=False):
    """For each point of a path the way to the right of it, long enough to keep a parallel line parallel."""
    P = np.array(P, float); n = len(P); M = []; t = np.roll(P, -1, 0) - P; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; r = np.stack([t[:, 1], -t[:, 0]], 1)
    for i in range(n):
        a = r[i - 1] if closed or i else r[0]; b = r[i] if closed or i < n - 1 else r[n - 2]; v = a + b; M.append(v/max((v*b).sum(), .3))
    return np.array(M)


def run(P, zs, prof, closed=False, stone=.9, tone=None, mat='HeroStone', seed=1, even=.06, caps=True):
    """A profile (o to the right, height) drawn along a path that may climb: copings, steps, kerbs. Each stone has its own shade."""
    P = np.array(P, float); M = mitres(P, closed); n = len(P); r = np.random.default_rng(seed); tone = PALE*.96 if tone is None else tone; pr = np.array(prof, float); keep, m.here = m.here, [m.here[0]]
    try:
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; L = np.linalg.norm(P[j] - P[i]); k = max(1, round(L/stone)); f = np.linspace(0, 1, k + 1); t = (P[j] - P[i])/L; rt = np.array([t[1], -t[0]]); T = np.repeat(tone*(1 + r.normal(0, even, k))[:, None], 4, 0)
            for a, b in zip(pr[:-1], pr[1:]):
                l = np.hypot(*(b - a))
                if l < 1e-6: continue
                c = lambda q, g: np.concatenate([(P[i] + M[i]*q[0])*(1 - g)[:, None] + (P[j] + M[j]*q[0])*g[:, None], (zs[i]*(1 - g) + zs[j]*g + q[1])[:, None]], 1); V = np.stack([c(a, f[:-1]), c(a, f[1:]), c(b, f[1:]), c(b, f[:-1])], 1).reshape(-1, 3); w = np.array([b[1] - a[1], a[0] - b[0]])/l; s = np.array([f[:-1], f[1:], f[1:], f[:-1]]).T*L
                m.put(mat, V*[1, -1, 1], np.tile([rt[0]*w[0], -rt[1]*w[0], w[1]], (4*k, 1)), m.quads(k), (np.stack([s, np.tile([a.sum(), a.sum(), a.sum() + l, a.sum() + l], (k, 1))], 2) + r.random((k, 1, 2))*5).reshape(-1, 2)/2.2, T)
        if caps and not closed:
            from mathutils.geometry import tessellate_polygon
            from mathutils import Vector
            F = [tuple(x) for x in tessellate_polygon([[Vector((o, z, 0)) for o, z in prof]])]
            for i, s in ((0, -1.), (n - 1, 1.)): t = P[1] - P[0] if i == 0 else P[-1] - P[-2]; t = t/np.linalg.norm(t)*s; m.put(mat, [(P[i][0] + o*M[i][0], -(P[i][1] + o*M[i][1]), zs[i] + z) for o, z in prof], [(t[0], -t[1], 0)]*len(prof), F, pr/2.2, tone)
    finally: m.here = keep

COPE = lambda w, out=.09, h=.20: [(-w*.5 + .02, -.02), (out*.2, -.02), (out, .02), (out, h*.55), (out*.45, h*.90), (-w*.5, h*1.06), (-w - out*.45, h*.90), (-w - out, h*.55), (-w - out, .02), (-w - out*.2, -.02), (-w*.5 - .02, -.02)]

def fence(P, thick, foot, tops, kind='rough', seed=1, slits=None, hole=(.11, .62), holes={}, inner=None, closed=False, low=.17, high=.34, length=(.24, .68), bevel=.013, sink=.021, cope=True, faces=(0, 1), deep=(2.4, 2.4)):
    """A wall on a path, its outer face to the right of the way. tops: height at each point (the top may climb). slits: (step, height under the top) of the
    narrow shooting holes. foot, inner: how far the outer and the inner face go down (numbers or one for each point)."""
    n = len(P); foot = np.broadcast_to(np.asarray(foot, float), (n,)); inner = foot if inner is None else np.broadcast_to(np.asarray(inner, float), (n,)); Q = np.array(P, float) - mitres(P, closed)*thick; r = np.random.default_rng(seed); K = bends(P, closed); K2 = [k if not closed and i in (0, n - 1) else -k for i, k in enumerate(K)]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; H = list(holes.get(i, []))
        with side(P[i], P[j]) as L:
            if slits:
                k = max(1, int((L - 1.2)/slits[0])); us = [L/2 + (q - (k - 1)/2)*slits[0] for q in range(k)]; H += [slit(u, tops[i] + (tops[j] - tops[i])*u/L - slits[1] - hole[1], hole[1], hole[0]) for u in us if not any(abs(u - o.u) < o.w/2 + .5 for o in H)]
            if 0 in faces:
                z0 = min(foot[i], foot[j]); finestone.wall(0, L, z0, max(tops[i], tops[j]), 0, [o.poly for o in H], outline=[(0, z0), (L, z0), (L, tops[j]), (0, tops[i])], zs=finestone.heights(-14., 14., low, high, seed), look=look(kind, seed + i), seed=seed*17 + i, length=length, bevel=bevel, sink=sink, deep=deep and z0 + deep[0], core=(K[i], K[j]))
                EDGE[0] = sink; [o.fill() for o in H]; EDGE[0] = .007
            for o in holes.get(i, []):
                if getattr(o, 'through', False): H.append(o)
        if 1 in faces:
            with side(Q[j], Q[i]) as L2:
                t = (np.array(P[j], float) - P[i])/L; far = float((Q[j] - P[i])@t); z0 = min(inner[i], inner[j]); ho = [[(far - x, z) for x, z in o.poly][::-1] for o in holes.get(i, []) if getattr(o, 'through', False)]; finestone.wall(0, L2, z0, max(tops[i], tops[j]), 0, ho, outline=[(0, z0), (L2, z0), (L2, tops[i]), (0, tops[j])], zs=finestone.heights(-14., 14., low, high, seed), look=look(kind, seed + i + 50), seed=seed*19 + i, length=length, bevel=bevel, sink=sink, deep=deep and z0 + deep[1], core=(K2[j], K2[i]))
    if cope: run(P, tops, COPE(thick), closed, 1.0, SAND*.86, seed=seed)
    if not closed:
        for i, a, b in ((0, Q[0], P[0]), (n - 1, P[-1], Q[-1])):
            with side(a, b) as L: finestone.wall(0, L, min(foot[i], inner[i]), tops[i], 0, zs=finestone.heights(-14., 14., low, high, seed), look=look(kind, seed + 90), seed=seed*23 + i, length=length, bevel=bevel, sink=sink)


# --- round things and small pieces ---------------------------------------------------------------------------------------------------------------------------
def poly(x, y, r, n, start): return [(x + r*cos(start + tau*i/n), y + r*sin(start + tau*i/n)) for i in range(n)]


def relief_put(V, F, out, tone, mat='HeroStone'):
    """A strip of faces that look towards `out`, in the axes of the city."""
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(((g*out[F[:, 0]]).sum(1) < 0)[:, None], F[:, ::-1], F); N = relief.face_normals(V, F); relief.add(mat, V, N, F, np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1)/2.2, tone, who='strips')


@contextmanager
def centre(x, y):
    """Local axes round an upright line: u and d are turned so that d = -north."""
    m.here.append((np.array([x, y, 0.]), np.array([1., 0, 0]), np.array([0, -1., 0])))
    try: yield
    finally: m.here.pop()


def band_ring(x, y, r, z0, z1, mat='HeroScript', n=64, tile=1.):
    """A band of carved writing round a tower: the picture runs round it, with a plain edge above and below."""
    A = tau*np.arange(n + 1)/n; V = np.array([(x + r*cos(a), -(y + r*sin(a)), z) for z in (z0 + .06, z1 - .06) for a in A]); N = np.array([(cos(a), -sin(a), 0) for _ in (0, 1) for a in A]); k = round(tau*r/(z1 - z0 - .12)/4)
    m.put(mat, V, N, m.grid_faces(n + 1, 2), [(k*a/tau, v) for v in (0, 1) for a in A], SAND)
    for a, b in ((z0, z0 + .06), (z1 - .06, z1)): spun(x, -y, [(r - .012, a), (r + .025, a + .006), (r + .025, b - .006), (r - .012, b)], 0, look('smooth'), 13, size=(.8, 1.4))


def melon(x, y, r, z, high, flutes=16):
    """A ribbed cap."""
    f, n = 6, 14; A = tau*np.arange(flutes*f + 1)/(flutes*f); T = np.linspace(0, 1, n + 1); V, C = [], []
    for t in T:
        R = r*1.03*max(cos(t*pi/2)**.72, .015); h = z + .10 + high*(.88*sin(t*pi/2) + .12*t**3); b = 1 - .16*(1 - np.abs(np.sin(A*flutes/2)))**1.6*min(1, 5*t)*(1 - .4*t); V += [(x + R*q*cos(a), y + R*q*sin(a), h) for a, q in zip(A, b)]
    V = np.array(V); relief_put(V, m.grid_faces(len(A), n + 1), np.concatenate([V[:, :2] - [x, y], np.full((len(V), 1), .3)], 1), PALE); spun(x, -y, [(r, z - .02), (r + .09, z + .02), (r + .09, z + .08), (r*1.02, z + .11)], 0, look('pale'), 14, size=(.5, .9))


def bowl(x, y, r, z, high, drum=.35, seed=1, slits=0):
    """A round dome with a soft point on a low drum, a knob on top."""
    spun(x, -y, [(r + .05, z - .3), (r + .05, z + drum), (r + .02, z + drum + .05), (r - .06, z + drum + .05)], 0, look('dome', seed), seed, size=(.5, .9)); f = pointed(r, z + drum + .05, high - drum - .05); spun(x, -y, f, max(8, round(r*4.6)), look('dome', seed), seed + 1, size=(.45, .8), bevel=.003, sink=.0025); top = z + high
    m.turned(x, -y, [(.16, top - .06), (.15, top + .06), (.05, top + .10), (.09, top + .20), (.05, top + .30), (.015, top + .42), (.002, top + .423)], 10, mat='HeroStone', tone=PALE)
    for i in range(slits):
        a = tau*(i + .5)/slits + .3; e = np.array([cos(a), sin(a)]); s = np.array([-e[1], e[0]]); R = r*.985
        with side((x + e[0]*R - s[0]*.2, y + e[1]*R - s[1]*.2), (x + e[0]*R + s[0]*.2, y + e[1]*R + s[1]*.2)): m.box(.04, .36, -.3, .10, z + .42, z + 1.12, tone=PALE, bevel=0); m.flat(m.rect(.2, .19, z + .52, z + 1.0), .104, 'HeroDark', DARK)


def through(u, z0, w, h, thick, poly=None, s=None):
    """A hole one can look and walk through."""
    def f(o): around([tuple(q) for q in m.grow(o.poly, .0013)], [(0, -thick), (0, 0)], 0., s, both=True, skip_foot=False, stone=.5)
    o = Opening(u, z0, w, h, f, poly or m.point(u, w, z0, z0 + h, 7)); o.through = True; return o


def teeth(a, b, za, zb, thick=.42, w=.58, high=.72, seed=1):
    """A row of round-pointed teeth on a wall."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); k = round(L/(w + .03)); r = np.random.default_rng(seed)
    for i in range(k):
        u = (i + .5)*L/k; z = za + (zb - za)*u/L
        with side(a, b, z): p = [(u + x*(w/2)*r.uniform(.97, 1.), h*high) for x, h in ((-1, -.25), (1, -.25), (1, .45), (.86, .68), (.52, .88), (0, 1.0), (-.52, .88), (-.86, .68), (-1, .45))]; m.solid(p, -thick, 0., tone=(GREY if r.random() < .3 else SAND)*r.uniform(.82, .98))


def on_top(P, th, tops, tone, closed=False):
    """The bare top of a `fence` without coping: it ends where the stones' worn edges meet it."""
    M = mitres(P, closed); A = np.array(P, float); n = len(P)
    for i in range(n if closed else n - 1): j = (i + 1) % n; sloped([tuple(A[i] - M[i]*.012), tuple(A[j] - M[j]*.012), tuple(A[j] - M[j]*(th - .012)), tuple(A[i] - M[i]*(th - .012))], [tops[i] - .002, tops[j] - .002, tops[j] - .002, tops[i] - .002], tone=tone)


def sloped(P, z, mat='HeroPave', tone=None):
    """A flat top that climbs."""
    a, b, c = [np.array([*P[i], z[i]]) for i in range(3)]; n = np.cross(b - a, c - a); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; m.put(mat, [(x, -y, h) for (x, y), h in zip(P, z)], [(n[0], -n[1], n[2])]*4, m.quads(1), np.array(P)/2.2, SAND*.8 if tone is None else tone)



# --- rows of arches ------------------------------------------------------------------------------------------------------------------------------------------------
def arcade(p, q, z, n, w, spring, apex, top, thick, r, kind='court', seed=1, cols=None, foot=0., bend=0., framed=True, inner=True, low=.22, high=.36, longer=(0, 0)):
    """n pointed arches between two corners, on eight-sided columns (cols: which of the n + 1; bend: how far
    the outer ones stand in from the corners; longer: how far the inner face runs on past p and q, where two arcades meet in an inner corner). Heights count from z; the columns stand on `foot`."""
    with side(p, q, z) as L:
        s = L/n; A = [m.point((i + .5)*s, w, spring, apex, 7, 60., .74) for i in range(n)]; zs = finestone.heights(spring, top, low, high, seed); finestone.wall(0, L, spring, top, 0, A, zs=zs, look=look(kind, seed), seed=seed)
        for i, a in enumerate(A):
            around([tuple(v) for v in m.grow(a, .0013)], [(0, -thick), (0, 0)], 0., both=True, stone=.42)
            if framed: around(m.rect((i + .5)*s, s - .30, spring + .02, apex + .26), [(0, 0), (.012, .022), (.05, .022), (.062, 0)], 0., stone=.8); around(m.grow(a, .10), [(0, 0), (.01, .016), (.035, .016), (.045, 0)], 0., stone=.5)
        us = [i*s + bend*((i == 0) - (i == n)) for i in (range(n + 1) if cols is None else cols)]; pier = s - w
        if us:
            m.column(us, [-thick/2]*len(us), foot - .03, spring - .095, r, .93, max(pier, thick)*.5 + .01)
            for i in range(n + 1): h = .006*(i == n); u = i*s; m.box(max(u - pier/2 - .03, -.012) + h, min(u + pier/2 + .03, L + .012) - h, -thick - .03 + h, .03 - h, spring - .115 + h, spring + .004 - h/3, tone=PALE*.92, bevel=.01)
    if inner:
        t = np.array([q[0] - p[0], q[1] - p[1]], float); t /= np.linalg.norm(t); k = np.array([-t[1], t[0]])*thick
        with side(tuple(np.array(q) + k), tuple(np.array(p) + k), z) as L: finestone.wall(-longer[1], L + longer[0], spring, top, 0, [[(L - x, h) for x, h in a][::-1] for a in A], zs=zs, look=look(kind, seed + 1), seed=seed + 1, core=(-.02 if longer[1] < 0 else .04, -.02 if longer[0] < 0 else .04))
