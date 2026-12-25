"""Parts for houses in the French Gothic taste of about 1910: curled crockets, cross flowers, pinnacles, thin columns, pierced tracery, carved fields of vine,
labyrinth fields, and walls of any outline laid in stones. Built on mason.py and carve.py, in the same local axes (u to the right, d out of the wall, z up).
It has its own dice, so nothing here changes what the other files lay."""
import numpy as np
from math import sin, cos, pi, tau, atan2, hypot, ceil
from functools import lru_cache
import mason as m, carve as c
from carve import arc, join, closed, fill, stroke, leaf, curl, inset

dice = np.random.default_rng(1912)


# --- small helpers -------------------------------------------------------------------------------------------------------------------------
def turned(u, d, rings, n=8, flat_sides=True, mat='HeroStone', tone=None, drum=None, **k):
    """As in mason.py, closed at both ends."""
    if drum is None: rings = [(0, rings[0][1])]*(rings[0][0] > 1e-6) + list(rings) + [(0, rings[-1][1])]*(rings[-1][0] > 1e-6)
    m.turned(u, d, rings, n, flat_sides, mat, tone, drum, **k)


def edge(*a, **k): c.edge(*a, **{'ends': True, **k})


def sheet(outer, holes, d, mat='HeroStone', tone=None, look=1., uv=None):
    """A flat piece of any outline with holes. look: 1 outwards, -1 inwards."""
    V, F = fill([closed(outer)] + [closed(h) for h in holes]); tone = m.trim(1)[0] if tone is None else tone
    m.put(mat, np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0, look, 0.], (len(V), 1)), F, (V + dice.random(2)*5)/m.TILE if uv is None else uv(V), tone)


def level(P, z, mat='HeroStone', tone=None, up=True, tile=None):
    """A flat floor or ceiling of any outline; P in (u, d)."""
    V, F = fill([closed(P)]); m.put(mat, np.stack([V[:, 0], V[:, 1], np.full(len(V), z)], 1), np.tile([0, 0, 1. if up else -1.], (len(V), 1)), F, V/(tile or m.TILE), m.trim(1)[0] if tone is None else tone)


def cheek(u, d0, d1, z0, z1, s, mat='HeroStone', tone=None, course=.42):
    """A narrow face that looks sideways, laid in courses: s 1 to the right, -1 to the left."""
    d0, d1 = sorted((d0, d1)); n = max(1, round((z1 - z0)/course)); k = max(1, round((d1 - d0)/.8)); Z = np.linspace(z0, z1, n + 1); D = np.linspace(d0, d1, k + 1)
    V = np.array([q for a, b in zip(Z[:-1], Z[1:]) for e, f in zip(D[:-1], D[1:]) for q in ((u, e, a), (u, f, a), (u, f, b), (u, e, b))]); q = len(V)//4
    m.put(mat, V, [(s, 0, 0)]*len(V), m.quads(q), (V[:, [1, 2]] + np.repeat(dice.random((q, 2))*4, 4, 0))/m.TILE, np.repeat(m.tones(q), 4, 0) if tone is None else tone)


def inside(p, poly):
    a, b = poly, np.roll(poly, -1, 0); hit = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); x = (b[:, 0] - a[:, 0])*(p[1] - a[:, 1])/np.where(hit, b[:, 1] - a[:, 1], 1) + a[:, 0]; return (hit & (p[0] < x)).sum() % 2 == 1


def _cross(r, lo, hi):
    a, b = r, np.roll(r, -1, 0); return np.nonzero(np.all((np.maximum(a, b) > lo) & (np.minimum(a, b) < hi), 1))[0]


def _cutout(P, H, cell):
    """The part of one square stone inside the outline and outside the holes, as triangles."""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    c_ = np.array(cell); lo, hi = c_.min(0), c_.max(0); near = [r for r in [P, *H] if len(_cross(r, lo, hi))]; ok = lambda q: inside(q, P) and not any(inside(q, h) for h in H)
    if not near: return [(c_, np.array([[0, 1, 2], [0, 2, 3]]))] if ok(c_.mean(0)) else []
    pts = [Vector(q) for q in c_.tolist()]; E = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for r in near:
        for i in _cross(r, lo, hi): a, b = r[i], r[(i + 1) % len(r)]; pts += [Vector(a.tolist()), Vector(b.tolist())]; E.append((len(pts) - 2, len(pts) - 1))
    v, _, f, _, _, _ = delaunay_2d_cdt(pts, E, [], 0, 1e-6); V = np.array([tuple(q) for q in v]); F = np.array([t for t in f if len(t) == 3])
    F = F[np.array([bool(np.all((q := V[t].mean(0)) > lo) and np.all(q < hi) and ok(q)) for t in F], bool)] if len(F) else F; return [(V, F)] if len(F) else []


def blocks(outer, holes, d, course=.42, tint=1., length=(.45, 1.1), drips=(), salt=0, joint=True):
    """A wall of any outline with holes of any shape, laid in stones with open joints and mortar behind them. drips: as in mason.wall."""
    P = closed(outer); lo, hi = P.min(0), P.max(0); H = [closed(h) for h in holes]; Z = m.rows(lo[1], hi[1], course); VV, FF, UU, CC, b = [], [], [], [], 0; g = .003 if joint else 0.
    for z0, z1 in zip(Z[:-1], Z[1:]):
        x = lo[0] - dice.uniform(0, .8)
        while x < hi[0]:
            w = dice.uniform(*length); cell = [(x + g, z0 + g), (x + w - g, z0 + g), (x + w - g, z1 - g), (x + g, z1 - g)]; x += w
            for V, F in _cutout(P, H, cell):
                VV.append(V); FF.append(F + b); UU.append((V + dice.random(2)*5)/m.TILE); C = np.tile(m.tones(1)[0]*tint, (len(V), 1)); CC.append(m.soiled(C, m.drip(V[:, 0], V[:, 1], drips, salt)) if len(drips) else C); b += len(V)
    V = np.concatenate(VV); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), np.concatenate(FF), np.concatenate(UU), np.concatenate(CC))
    if joint: V, F = fill([P] + H); m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d - .012), V[:, 1]], 1), np.tile([0, 1., 0], (len(V), 1)), F, V/m.TILE, m.MORTAR*tint, joint=True)


def terrace(P, z0, z1, mat='HeroStep', tone=None, nose=.03):
    """A step or platform of any outline, P in (u, d); its top overhangs a little."""
    P = closed(P); tone = m.trim(1)[0] if tone is None else tone; level(P, z1, mat, tone); m.moulding([tuple(p) for p in P[::-1]], [(-nose, z0), (-nose, z1 - .05), (0, z1 - .04), (0, z1 - .008), (-.008, z1)], closed=True, stone=1.3, mat=mat, tint=float(np.mean(tone)/np.mean(m.TRIM)))


# --- clay pieces, made once -------------------------------------------------------------------------------------------------------------------
@lru_cache(None)
def crocket(most=420):
    """A curled bud on a stem, .40 high, as on the slopes of gables: it grows from the origin along +z and curls towards +x."""
    import baroque as b
    k = b.clay((-.14, -.13, -.06), (.27, .13, .43), .0165); b.many(k, b.way([(0, 0, -.05), (-.02, 0, .10), (.0, 0, .23), (.07, 0, .30)], [.075, .055, .060, .070]), .02)
    b.many(k, b.way([(.05, 0, .30), (.15, 0, .30), (.19, 0, .21), (.12, 0, .17), (.09, 0, .22)], [.085, .080, .062, .050, .040]), .012)
    for e in (-1, 1): b.many(k, b.way([(-.02, e*.03, .12), (.0, e*.08, .24), (.08, e*.10, .27), (.14, e*.09, .22)], [.030, .042, .045, .025]), .012)
    return k.skin(most)


@lru_cache(None)
def fleuron(most=900):
    """A cross flower on a neck, 1.0 high, .50 wide: four leaves below, a second smaller wreath, a bud."""
    import baroque as b
    from figure import egg, limb
    k = b.clay((-.29, -.29, -.03), (.29, .29, 1.03), .021); b.many(k, [limb((0, 0, -.02), (0, 0, .92), .080, .035), egg((0, 0, .95), (.045, .045, .075)), egg((0, 0, .10), (.12, .12, .035))], .012)
    for z, r, s in ((.30, .20, .080), (.66, .115, .052)):
        for i in range(4):
            x, y = cos(tau*i/4), sin(tau*i/4); b.many(k, b.way([(.03*x, .03*y, z - .10), (r*.7*x, r*.7*y, z - .02), (r*1.05*x, r*1.05*y, z + .07), (r*.80*x, r*.80*y, z + .13)], [s*.7, s, s*1.05, s*.55]), .012)
    return k.skin(most)


@lru_cache(None)
def corbel(most=650):
    """A hanging flower under a column: .42 wide at the top (z = 0), .62 long downwards."""
    import baroque as b
    from figure import egg, limb
    k = b.clay((-.25, -.25, -.68), (.25, .25, .03), .019); b.many(k, [limb((0, 0, .0), (0, 0, -.40), .165, .075), egg((0, 0, -.03), (.21, .21, .045)), egg((0, 0, -.50), (.075, .075, .085)), egg((0, 0, -.62), (.040, .040, .045))], .02)
    for i in range(6):
        a = tau*(i + .5)/6; x, y = cos(a), sin(a); b.many(k, b.way([(.08*x, .08*y, -.40), (.16*x, .16*y, -.28), (.21*x, .21*y, -.16), (.17*x, .17*y, -.10)], [.035, .055, .060, .030]), .01)
    return k.skin(most)


def set_(part, u, d, z, **k):
    import baroque as b
    b.put(part, u, d, z, **k)


def grow(part, u, d, z, turn, scale=1., tone=None, mirror=False):
    """Puts a clay piece so that its upright leans by `turn` degrees in the wall plane (0 stands, 90 points to the left)."""
    import baroque as b
    V, F, N = b.unfolded(part); a = np.radians(turn); q = np.array([-1. if mirror else 1., 1, 1]); V, N = V*q*scale, N*q; R = np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]]).T; V, N = V@R, N@R; tone = m.trim(1)[0] if tone is None else np.asarray(tone, float)
    V = V + [u, d, z]; m.put('HeroStone', V, N, F, np.stack([V[:, 0] + V[:, 1]*.7, V[:, 2]], 1)/m.TILE, tone)


# --- columns, pinnacles --------------------------------------------------------------------------------------------------------------------------
def shaft(u, d, z0, z1, r, cap=.46, base=.34, n=12, wide=1.75, tone=None, foot=True):
    """A thin round column with an eight-sided foot, a leafy capital and a square slab."""
    if foot: turned(u, d, [(r*1.62, z0), (r*1.62, z0 + base*.62), (r*1.32, z0 + base*.74), (r*1.46, z0 + base*.80), (r*1.42, z0 + base*.90), (r, z0 + base)], 8, True, tone=tone)
    turned(u, d, [(r, z0 + (base if foot else 0) - .01), (r*.96, z1 - cap)], n, False, tone=tone); c.capital(u, d, z1 - cap*.96, z1, r*.96, square=r*wide, nt=28, nz=8)


def pinnacle(u, d, z, h=2.2, w=.30, tone=None, buds=True):
    """A slim crocketed spire on a square foot with four small gables. w: width of the foot."""
    t = m.trim(1)[0] if tone is None else tone; q = h*.28; m.box(u - w/2, u + w/2, d - w/2, d + w/2, z, z + q, tone=t, bevel=.008)
    for k in range(4):
        with m.at(u, -d, k): e = k % 2*.003; m.solid([(-w*.59, z + q*.55 + e), (w*.59, z + q*.55 + e), (w*.59, z + q*.75), (0, z + q*1.55 + e), (-w*.59, z + q*.75)], w*.45, w*.60 + e, tone=t)
    turned(u, d, [(w*.60, z + q*.98), (w*.10, z + h*.86), (w*.10, z + h*.87)], 4, True, tone=t); turned(u, d, [(w*.10, z + h*.85), (w*.30, z + h*.885), (w*.28, z + h*.915), (w*.12, z + h*.93), (w*.16, z + h*.96), (.01, z + h)], 6, False, tone=t)
    if buds:
        P = [(u + s*a*w*.60*(1 - f)*.72, d + s*b*w*.60*(1 - f)*.72, z + q + (h*.86 - q)*f) for f in (.14, .36, .58, .78) for a, b in ((1, 1), (1, -1)) for s in (-1, 1)]; c.balls(P, w*.15, 6, tone=t)


def post(u, d, z0, z1, w=.36, deep=None, tone=None):
    """A square pier that stands free above a gable: small gables on its foot, a leafy head with a slab."""
    e = (deep or w)/2; t = m.trim(1)[0] if tone is None else tone; h = w/2; m.box(u - h, u + h, d - e, d + e, z0, z1 - .34, tone=t, bevel=.01)
    zz = z0 + min(1.5, (z1 - z0)*.42)
    m.solid([(u - h*1.12, zz - .30), (u + h*1.12, zz - .30), (u + h*1.12, zz - .05), (u, zz + .28), (u - h*1.12, zz - .05)], d - e*1.10, d + e*1.18, tone=t)
    for a, b, o in ((.36, .30, .03), (.30, .10, .0), (.10, .04, .07), (.05, 0, .10)): m.box(u - h - o, u + h + o, d - e - o, d + e + o, z1 - a, z1 - b, tone=t, bevel=.01)
    c.balls([(u + x*h, d + y*(e + .015), z1 - .20) for x in (-.62, 0, .62) for y in (-1, 1)] + [(u + y*(h + .015), d + x*e, z1 - .20) for x in (-.5, .5) for y in (-1, 1)], w*.17, 6, tone=t)


# --- carving as heights --------------------------------------------------------------------------------------------------------------------------
def vine(u0, u1, z0, z1, seed=0, mirror=True, size=None):
    """A field filled with curling stems and vine leaves, for carve.relief; the two halves mirror each other."""
    r = np.random.default_rng(700 + seed); w, h = u1 - u0, z1 - z0; mid = (u0 + u1)/2; half = w/2 if mirror else w; s = size or min(half, h)*.44; nx, nz = max(1, round(half/(s*1.7))), max(1, round(h/(s*1.7))); L = []; sx, sz = half/nx/2, h/nz/2
    for i in range(nx):
        for j in range(nz):
            q = np.array([(i + .5)*half/nx, z0 + (j + .5)*h/nz]); a = r.uniform(0, 360); e = 1 if (i + j) % 2 else -1; p = curl((0, 0), .80, a, 1.05, 16, e, .26)*[sx, sz] + q; b = min(sx, sz); L.append(('s', p, np.linspace(b*.17, b*.12, len(p))))
            L.append(('l', q + [0, -b*.34], q + [r.uniform(-.1, .1)*b, b*.40], b*.62))
            for c0 in range(4): w_ = pi/4 + c0*pi/2; o = np.array([cos(w_)*sx, sin(w_)*sz]); L.append(('l', q + o*.62, q + o*1.28, b*.58))                      # leaves in the corners between the stems
            for t in (1, 5, 9): v = p[t] - q; v = v/np.linalg.norm(v); L.append(('l', p[t], p[t] + v*b*.42 + np.array([-v[1], v[0]])*e*b*.30, b*.40))
    def H(P):
        x = np.abs(P[..., 0] - mid) if mirror else P[..., 0] - u0; Q = np.stack([x, P[..., 1]], -1); out = np.zeros(P.shape[:-1])
        for k in L: out = np.maximum(out, stroke(Q, k[1], k[2], .85) if k[0] == 's' else leaf(Q, k[1], k[2], k[3], 1., 2))
        on = (P[..., 0] > u0 + .015) & (P[..., 0] < u1 - .015) & (P[..., 1] > z0 + .015) & (P[..., 1] < z1 - .015); return np.where(on, out, 0)
    return H


def carved(outline, d, high=.05, seed=0, step=.024, back=.0, frame=.035, tone=None, size=None):
    """A sunk field of any outline with vine carving in it and a thin raised edge."""
    p = closed(outline); lo, hi = p.min(0), p.max(0); q = inset(p, -frame); a, b = q, np.roll(q, -1, 0); t = m.trim(1)[0] if tone is None else np.asarray(tone, float)
    def on(P):
        x, y = P[..., 0][..., None], P[..., 1][..., None]; hit = (a[:, 1] > y) != (b[:, 1] > y); s = (b[:, 0] - a[:, 0])*(y - a[:, 1])/np.where(hit, b[:, 1] - a[:, 1], 1) + a[:, 0]; return (hit & (x < s)).sum(-1) % 2 == 1
    if back: sheet(p, [], d - back, tone=t*.62); edge(p, [(0, -back), (0, 0)], d, tone=t*.85)
    edge(p, [(-frame, -back - .004), (-frame*.8, .016), (-frame*.2, .022), (.004, -m.SINK)], d, tone=t); c.relief(lo[0], hi[0], lo[1], hi[1], vine(lo[0], hi[0], lo[1], hi[1], seed, size=size), d - back, high, step, tone=t, cut=on, dark=.62)


def labyrinth(u0, u1, z0, z1, d, high=.075, step=.022, tone=None):
    """A plain shield inside a stepped border of small carved stones, as Ploszko liked them."""
    b = min(u1 - u0, z1 - z0)*.20; e, h = b*.95, b*.90; t = m.trim(1)[0] if tone is None else tone; x0, x1, y0, y1 = u0 + b/2, u1 - b/2, z0 + b/2, z1 - b/2
    line = np.array([(x0 + e, y0), (x1 - e, y0), (x1 - e, y0 + h), (x1, y0 + h), (x1, y1 - h), (x1 - e, y1 - h), (x1 - e, y1), (x0 + e, y1), (x0 + e, y1 - h), (x0, y1 - h), (x0, y0 + h), (x0 + e, y0 + h), (x0 + e, y0)])
    def H(Q):
        out = np.zeros(Q.shape[:-1]); run = 0.
        for p, q in zip(line[:-1], line[1:]):
            v = q - p; l = np.linalg.norm(v)
            if l < 1e-6: continue
            v = v/l; r = Q - p; a = r@v; n = np.abs(r@np.array([-v[1], v[0]])); on = (n < b*.46) & (a > -b*.46) & (a < l + b*.46); k = .25 + .75*np.abs(np.cos((a + run)*pi/(b*.62)))**.6*(1 - .60*(n < b*.12)); out = np.where(on, np.maximum(out, k*np.clip((b*.46 - n)/(b*.10), 0, 1)**.4), out); run += l
        return out
    c.relief(u0 - .01, u1 + .01, z0 - .01, z1 + .01, H, d, high, step, tone=t, dark=.7)


# --- tracery -----------------------------------------------------------------------------------------------------------------------------------------
def swirl(uc, zc, r, k=3, turn=90., hand=1, n=9, bar=.085, twist=2.3, eye=.16):
    """The k comma-shaped openings of a round light whose bars whirl from the middle to the rim; as holes for carve.plate. bar: half a bar against r."""
    H = []; q = np.linspace(eye, .93, n)
    arm = lambda a, side: np.array([(lambda w, e: (x*cos(w) - e*sin(w), x*sin(w) + e*cos(w)))(a + hand*twist*(x - eye)*(1 - .28*x), side*bar) for x in q])
    for i in range(k):
        a0, a1 = np.radians(turn) + tau*i/k, np.radians(turn) + tau*(i + 1)/k; A, B = arm(a0, 1), arm(a1, -1); wa, wb = atan2(A[-1, 1], A[-1, 0]), atan2(B[-1, 1], B[-1, 0]); wb += tau*ceil((wa - wb)/tau); t = np.linspace(wa, wb, 7)[1:-1]
        d = np.linalg.norm(A - B, axis=1); ok = (d > .07) & (np.array([a[0]*b[1] - a[1]*b[0] for a, b in zip(A, B)]) > 0); A, B = A[ok], B[ok]
        H.append(closed(np.array([uc, zc]) + r*np.concatenate([A, np.stack([.95*np.cos(t), .95*np.sin(t)], 1), B[::-1]])))
    return H


def trefoil_light(uc, w, z0, z1, n=6, lean=.30):
    """An opening with a cusped, pointed head: the small lights of a balcony."""
    h = w/2; s = z1 - h*1.55; R = [(uc + h, z0), (uc + h, s), *map(tuple, arc((uc + h*.52, s + h*.30), h*.52, -25, 100, n)), *map(tuple, arc((uc + h*.10, s + h*.86), h*.56, 5, 70, n)), (uc, z1)]
    return closed(R + [(2*uc - x, z) for x, z in R[-2::-1]])


def crockets(p0, p1, d, n, scale=1., side=1, ends=(.08, .92), tone=None):
    """Curled buds along a sloping edge from p0 up to p1; side: 1 when they look to the right of the way up."""
    p0, p1 = np.array(p0, float), np.array(p1, float); v = (p1 - p0)/np.linalg.norm(p1 - p0); o = np.array([v[1], -v[0]])*side; a = np.degrees(atan2(-o[0], o[1]))
    for t in np.linspace(*ends, n): q = p0 + (p1 - p0)*t; grow(crocket(), q[0], d, q[1], a, scale*dice.uniform(.94, 1.06), tone, mirror=side > 0)


# --- roofs of shingles laid corner down ----------------------------------------------------------------------------------------------------
def _clip(p, box):
    """A convex piece cut by a convex outline that runs against the clock, both flat."""
    for a, b in zip(box, np.roll(box, -1, 0)):
        if not len(p): return p
        n = np.array([a[1] - b[1], b[0] - a[0]]); s = (p - a)@n; out = []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            if s[i] >= 0: out.append(p[i])
            if (s[i] >= 0) != (s[j] >= 0): out.append(p[i] + (p[j] - p[i])*s[i]/(s[i] - s[j]))
        p = np.array(out).reshape(-1, 2)
    return p


def shingles(S, box, size, tone, mat='HeroRoof', thick=.022, even=.045):
    """Diamonds of zinc or slate, one corner down, each over the two below it. S(points) -> (places, looks) takes flat points; box: the outline there, against the clock."""
    box = np.asarray(box, float); w, h = size; lo, hi = box.min(0), box.max(0); VV, NN, FF, CC, n = [], [], [], [], 0
    for j in range(int(np.floor(lo[1]/h*2)) - 1, int(np.ceil(hi[1]/h*2)) + 2):
        for i in range(int(np.floor(lo[0]/w)) - 1, int(np.ceil(hi[0]/w)) + 2):
            c_ = np.array([(i + .5*(j % 2))*w, j*h/2]); q = c_ + np.array([(0, -.5), (.5, 0), (0, .5), (-.5, 0)])*(w*.985, h)
            if np.any(q.max(0) < lo) or np.any(q.min(0) > hi): continue
            q = _clip(q, box)
            if len(q) > 2: q = q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-5]
            if len(q) < 3 or abs(m.area(q)) < 1e-5: continue
            X, N = S(q); Y = X + N*(thick*(.5 - (q[:, 1] - c_[1])/h))[:, None]; k = len(q); to = tone*(1 + dice.normal(0, even)); VV.append(Y); NN.append(N); FF += [(n, n + a, n + a + 1) for a in range(1, k - 1)]; CC += [to]*k; n += k
            for a in range(k):
                b = (a + 1) % k; e = q[b] - q[a]
                if e[0] < 1e-6: continue                        # only the edges that look down the slope
                g = np.cross(Y[b] - Y[a], N[a]); l = np.linalg.norm(g)
                if l < 1e-9: continue
                VV.append(np.stack([Y[a], Y[b], X[b] - N[b]*.014, X[a] - N[a]*.014])); NN.append(np.tile(g/l, (4, 1))); FF += [(n, n + 1, n + 2), (n, n + 2, n + 3)]; CC += [to*.7]*4; n += 4
    V = np.concatenate(VV); m.put(mat, V, np.concatenate(NN), FF, V[:, :2]/m.TILE, np.array(CC))


def slates(P, size, tone, mat='HeroRoof', **k):
    """A flat roof side of any convex outline P, points (u, d, z), covered with `shingles` over a closed sheet."""
    P = np.asarray(P, float); n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); n /= np.linalg.norm(n); n = -n if n[2] < 0 else n; r = np.cross([0, 0, 1.], n); r /= np.linalg.norm(r); s = np.cross(n, r); o = P[0]
    box = np.stack([(P - o)@r, (P - o)@s], 1); box = box if m.area(box) > 0 else box[::-1]; m.put(mat, o + box[:, :1]*r + box[:, 1:]*s - n*.012, np.tile(n, (len(box), 1)), [(0, i, i + 1) for i in range(1, len(box) - 1)], box/m.TILE, tone*.5)
    shingles(lambda q: (o + q[:, :1]*r + q[:, 1:]*s, np.tile(n, (len(q), 1))), box, size, tone, mat, **k)
