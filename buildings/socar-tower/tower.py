"""The tower: two glass sails, the walls between them, the cleft on the right, the ledges of the ten upper storeys, the crown and the cleaning machine."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face

LINE, PALE, METAL, BLACK = (.030, .040, .048), (.52, .53, .53), (.30, .31, .32), (.020, .026, .030)
FREE, THICK = shape.FREE, shape.THICK
B, L, P = shape.BEND, shape.LAST, shape.PITCH


def rows(lo, hi):
    """The rows of glass: (from, to, kind, tone). Up to line 28 each storey has one tall pane between two and two narrow ones, above it one tall and two narrow."""
    R = [(shape.LOBBY*(j/6), shape.LOBBY*((j + 1)/6), 'bare', .92) for j in range(6)]; R[0] = (-3., R[0][1], 'bare', .8)
    for i in range(L):
        z = float(shape.line(i)); h = float(shape.line(i + 1)) - z
        for a, b, k, t in ((0, .215, 'strip', .80), (.215, .635, 'room', 1.), (.635, .785, 'strip', .92), (.785, 1., 'strip', .70)) if i < B else ((0, .22, 'strip', .72), (.22, .78, 'room', 1.), (.78, 1., 'strip', .85)): R.append((z + a*h, z + b*h, k, t))
    return [r for r in R if r[1] > lo + .05 and r[0] < hi - .05]


def wall(a, b, org, bulge=0., inset=(0., 0.), back=0., lo=-3., hi=None, flip=False):
    """The face between two corners. The uprights stay in one place in plan, the edges cut them off, as on the real walls. inset: how far the face starts and ends inside the corners, back: how far it lies inside."""
    hi = shape.ROOF if hi is None else hi; org = np.array(org, float)
    def parts(z): p, q = shape.corner(a, z), shape.corner(b, z); d = q - p; l = np.maximum(np.linalg.norm(d, axis=-1), 1e-6); t = d/l[..., None]; return p, l, t, np.stack([t[..., 1], -t[..., 0]], -1), ((org - p)*t).sum(-1)
    def at(s, z): p, l, t, n, s0 = parts(z); u = np.clip((s + s0)/l, -.05, 1.05); q = p + t*(s + s0)[..., None] + n*(4*u*(1 - u)*bulge - back)[..., None]; return np.concatenate([q, np.broadcast_to(z, q.shape[:-1])[..., None]], -1)
    def inside(s, z): p, l, t, n, s0 = parts(z); return np.minimum(np.minimum(s + s0 - inset[0], l - inset[1] - s - s0), np.minimum(z - lo + .001, hi - z + .001)*3)
    def out(Q): n = parts(Q[..., 2])[3]*(-1. if flip else 1.); return np.concatenate([n, 0*n[..., :1]], -1)
    f = Face(at, out, inside); f.parts, f.lo, f.hi, f.inset = parts, lo, hi, inset; return f


def marks(f):
    z = np.linspace(f.lo, f.hi, 200); p, l, t, n, s0 = f.parts(z); return np.arange(np.floor((-s0).min()/P) - 1, np.ceil((l - s0).max()/P) + 2)*P


def skin(f, deep=.24, tone=(.010, .013, .016), n=26, trim=(0., 0.)):
    """The dark skin right behind a face; it follows its edges."""
    z = np.unique(np.concatenate([np.linspace(f.lo, f.hi, 90)])); _, l, _, _, s0 = f.parts(z); a, b = f.inset[0] + trim[0] - s0, l - f.inset[1] - trim[1] - s0; ok = b - a > .02; z, a, b = z[ok], a[ok], b[ok]; s = a[:, None] + (b - a)[:, None]*np.linspace(0, 1, n); Q = f.at(s, z[:, None]); o = f.out(Q); lt.sheet(Q - deep*o, o, tone=tone)


def glaze(f, tone=(1., 1., 1.), ledge=True, dark=None, vary=.02, trim=(0., 0.)):
    """Panes, uprights and lines on a face."""
    A = marks(f); R = rows(f.lo, f.hi); b0, b1 = [np.maximum(f.lo, r[0]) for r in R], [np.minimum(f.hi, r[1]) for r in R]; b0, b1 = np.array(b0), np.array(b1); T = np.array([r[3] for r in R]); K = [r[2] for r in R]; st = np.floor(shape.storey((b0 + b1)/2)).astype(int); mid = (A[:-1] + A[1:])/2
    fac = lambda i, j: T[j]*(1. if dark is None else dark(mid[i], st[j], j))
    lt.panes(f, A, b0, b1, kind=K, tone=tone, tilt=.0013, bow=.0026, even=vary, pick=fac)
    lt.uprights(f, A, b0, b1, .065, .055, .10, tone=LINE)
    z = np.unique(np.round(np.concatenate([b0, b1]), 3)); z = z[(z > f.lo + .1) & (z < f.hi - .02)]; floor = np.abs(z - shape.line(np.round(shape.storey(z)))) < .01; lt.ledges(f, A, z[~floor], .055, .045, .10, tone=LINE); lt.ledges(f, A, z[floor & (z < shape.line(B) - .1)], .17, .075, .10, tone=LINE)
    if ledge and f.hi > shape.line(B):
        h = np.array([float(shape.line(i)) for i in range(B, L + 1)]); h = h[(h > f.lo) & (h < f.hi + .1)]; h = np.minimum(h, f.hi - .003)
        for q in h:                            # the marks of each ledge lie so that none falls right at an end
            _, l, _, _, s0 = f.parts(np.array([q])); e = np.array([f.inset[0] - s0[0], l[0] - f.inset[1] - s0[0]]); best = max(np.arange(0, P, .15), key=lambda d: np.abs((e - d + P/2) % P - P/2).min()); lt.ledges(f, A + best, [q], .34, .62, .10, mat='Metal', tone=PALE)
    skin(f, trim=trim)


def edge(a, b, u, wide, deep, mat='Metal', tone=PALE, lo=-3., hi=None, bulge=0.):
    """A pale metal edge along the end of a sail (u 0 or 1)."""
    z = np.linspace(lo, shape.ROOF if hi is None else hi, 160); p, q = shape.corner(a, z), shape.corner(b, z); t = unit(q - p); n = np.stack([t[:, 1], -t[:, 0]], 1); c = p if u == 0 else q; o = -t if u == 0 else t; flat = lambda v, h=0: np.column_stack([v, np.full(len(v), h)]); cw.strip(np.column_stack([c, z]), flat(o), flat(n), ((-.20, wide), (-deep, .10)), mat=mat, tone=tone)


def sail(a, b, org, bulge, far, tone, dark=None):
    """A bulging glass sail, its free ends with their backs, and its edges. far: from which height each end stands free."""
    f = wall(a, b, org, bulge); glaze(f, tone, dark=dark); full = lambda z: f.parts(z)[1]
    for e, lo in zip((0, 1), far):
        if lo is None: edge(a, b, e, .10, THICK, 'Frame', LINE); continue
        z = np.unique(np.concatenate([np.linspace(lo, shape.ROOF, 170), [r[0] for r in rows(lo, shape.ROOF) if r[0] > lo]])); g = wall(a, b, org, bulge, back=THICK, lo=lo, flip=True); _, l, _, _, s0 = g.parts(z); u = np.linspace(0, FREE + .3, 4); q = (u if e == 0 else l[:, None] - u) - s0[:, None]; Q = g.at(q, z[:, None]); lt.sheet(Q, g.out(Q), mat='Glass', tone=(.30, .42, .46))
        for h in [float(shape.line(i)) - .02 for i in range(L + 1) if shape.line(i) > lo + .3]: _, l, _, _, s0 = g.parts(np.array([h])); v = np.array([.05, FREE - .02]); q = (v if e == 0 else l - v) - s0; Q = g.at(q, np.full(2, h)); cw.strip(Q, np.tile([0, 0, 1.], (2, 1)), g.out(Q), ((-.30, .30), (-.02, .22)), tone=BLACK)
        edge(a, b, e, .12, THICK + .04, lo=lo)
        if lo > 0: edge(a, b, e, .10, THICK, 'Frame', LINE, hi=lo)


def dark_rows(a, st, j):
    """Storeys 9 to 11 stand darker on the front: the machines are there. The steps in them are those of the photograph of 2016."""
    return np.where(st == 9, .50, np.where((st == 10) & (a > -1.), .45, np.where((st == 11) & (a > 5.5), .52, 1.)))


def build():
    top = float(shape.line(shape.STEP)); teal, blue = (.96, 1.0, 1.0), (.84, .95, 1.0)
    sail('D', 'E', (4., -14.), shape.BULGE['DE'], (-3., -3.), teal, dark_rows)
    sail('d', 'b', (0., 20.), shape.BULGE['db'], (-3., top + .05), teal)
    glaze(wall('E1', 'G', (16., -4.)), blue, trim=(0., .1)); glaze(wall('G', 'K', (18., 2.), inset=(0., .05)), blue, trim=(.1, .9))
    glaze(wall('K', 'd1', (18., 14.), inset=(.05, 0.)), blue, trim=(.9, 0.))
    glaze(wall('b1', 'g', (-10.5, 9.), lo=top + .05), blue, trim=(0., .1)); glaze(wall('g', 'k', (-14., 4.), inset=(0., .05), lo=top + .05), teal, trim=(.1, .28))
    glaze(wall('k', 'D1', (-16., -4.), inset=(.05, 0.)), blue, trim=(.28, 0.))
    for n in 'GKkg':
        z = np.linspace(-3. if n != 'g' else top + .05, shape.ROOF, 150); q = shape.corner(n, z); w = {'G': ('E', 'K'), 'K': ('G', 'd'), 'k': ('g', 'D'), 'g': ('b', 'k')}[n]; low = shape.corner('d', z) if n == 'k' else shape.corner(w[0], z); m = unit(unit(q - low) + unit(q - shape.corner(w[1], z))); m = np.where(np.isfinite(m), m, 0); s = np.stack([-m[:, 1], m[:, 0]], 1); f = lambda v: np.column_stack([v, 0*z])
        cw.strip(np.column_stack([q, z]), f(m), f(s), ((-.16, .10), (-.16, .16)), mat='Metal' if n in 'Kk' else 'Frame', tone=METAL if n in 'Kk' else LINE)
    for n, (a, b), lo in (('D1', 'DE', -3.), ('E1', 'DE', -3.), ('d1', 'db', -3.), ('b1', 'db', top + .05)):        # the bead where a wall meets the back of a sail
        z = np.linspace(lo, shape.ROOF, 150); t = unit(shape.corner(b, z) - shape.corner(a, z)); f = lambda v: np.column_stack([v, 0*z]); cw.strip(np.column_stack([shape.corner(n, z), z]), f(t), f(np.stack([t[:, 1], -t[:, 0]], 1)), ((-.13, .13), (-.16, .10)), tone=LINE)
    z = top + .07; cw.plate([[*shape.corner(n, z), z] for n in 'bgk'], (0, 0, 1.), 'Frame', LINE); g = shape.corner('k', top + .5); cw.strip([[*g, top - .5], [*g, top + 3.6]], [(1., 0, 0)]*2, [(0, 1., 0)]*2, ((-.30, 1.5), (-1.5, .20)), tone=LINE)
    crown()


# --- the top ---------------------------------------------------------------------------------------------------------------------------------------------------------
def leaf(at, n, Z, tone, clear=None):
    """A pointed sail above the last storey: columns that run together, rows, both sides closed. at(u, z): u from 0 to 1 across."""
    c = at(np.array([.5]), np.array([shape.ROOF + 3.]))[0]
    for side in (1., -1.):
        o = np.array([0, -1., .25]) if c[1] < 0 else np.array([0, 1., .25]); f = Face(lambda u, z, s=side: at(u, z) + (0 if s > 0 else 1)*np.array([0, THICK if c[1] < 0 else -THICK, 0]), side*o, lambda u, z: np.minimum(np.minimum(u, 1 - u) + 1e-6, 1.)*9, .02); A = np.linspace(0, 1, n + 1)
        r = np.random.default_rng(37); pale = r.random((n, len(Z))); pick = (lambda i, j: np.where(clear(i, j) & (pale[i, j] < .75), 1.55, .9)) if clear else None
        lt.panes(f, A, Z[:-1], Z[1:], kind='strip', tone=tone, tilt=.0012, bow=.002, pick=pick); lt.uprights(f, A, Z[:-1], Z[1:], .07, .05, .06, tone=LINE); lt.ledges(f, A, Z[1:-1], .09, .06, .06, tone=LINE)


def crown():
    """The roofs, the blade of the front sail, the pointed back sail with its white tip, the metal house between them, the cleaning machine."""
    R = shape.ROOF; lid = cw.inset(shape.outline(R), .03); cw.slab(lid, R - .10, R + .012, 'Roof', (.20, .20, .20)); d, e = shape.corner('D', R), shape.corner('E', R); tip = np.array([9.2, -9.2])
    lift = lambda u: 2.4 + 4.9*np.clip(u, 0, 1)**1.15
    def blade(u, z):
        u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); v = np.clip((z - R)/1., -1, 1.2); h = R + lift(u)*v; q = d + (e - d)*u[..., None] + (tip - e)*(u*np.clip(v, 0, 2))[..., None] + shape.normal('D', 'E', R)*(4*u*(1 - u)*shape.BULGE['DE'])[..., None]; return np.concatenate([q, h[..., None]], -1)
    leaf(blade, 9, R + np.linspace(0, 1, 3), (.80, .90, .95)); u = np.linspace(0, 1, 30); T = blade(u, R + 1.); cw.strip(T, np.tile([0, 0, 1.], (30, 1)), np.tile([0, -1., 0], (30, 1)), ((-.03, .22), (-THICK - .08, .10)), mat='Metal', tone=PALE)
    for w in (0., 1.): v = np.linspace(0, 1, 12); S = blade(np.full(12, w), R + v); cw.strip(S, np.tile([1. if w else -1., 0, 0], (12, 1)), np.tile([0, -1., 0], (12, 1)), ((-.06, .20), (-THICK - .07, .09)), mat='Metal', tone=PALE)
    t = blade(np.array([.72, 1., 1.]), R + np.array([1., 1., .62])) + [0, -.05, .1]; cw.plate(t, (0, -1., .1), 'Metal', (.72, .73, .73)); cw.plate(t[::-1] + [0, THICK + .12, 0], (0, 1., .1), 'Metal', (.72, .73, .73))
    a, b, p = shape.corner('d', R), shape.corner('b', R), np.array([5.9, 2.6]); H = shape.TIP - R
    def back(u, z):
        u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); v = np.clip((z - R)/H, 0, 1); fat = 1 - v; right = p + (a - p)*np.clip(fat + .62*v*fat, 0, 1)[..., None]*[1, 0] + (a - p)*(fat + .35*v*fat)[..., None]*[0, 1]; left = p + (b - p)*fat[..., None]*[1, 0] + (b - p)*(fat + .35*v*fat)[..., None]*[0, 1]
        q = right + (left - right)*u[..., None] + np.array([0, 1.])*(4*u*(1 - u)*shape.BULGE['db']*(1 - v))[..., None]; return np.concatenate([q, z[..., None]], -1)
    Z = [R]
    while Z[-1] < shape.TIP - 3.4: Z += [Z[-1] + .95, Z[-1] + 3.55, Z[-1] + 4.5]
    Z = np.array([z for z in Z if z < shape.TIP - 2.0] + [shape.TIP - 1.9]); leaf(back, 13, Z, (.86, .95, 1.), lambda i, j: (i < 6) & (j > 0) | (j > len(Z) - 6))
    z = np.linspace(R, shape.TIP - 1.9, 40)
    for w in (0., 1.): S = back(np.full(40, w), z); cw.strip(S, np.tile([1. if w == 0 else -1., 0, .3], (40, 1)), np.tile([0, 1., 0], (40, 1)), ((-.06, .16), (-THICK - .07, .09)), mat='Metal', tone=PALE)
    q = back(np.array([0., 1.]), shape.TIP - 1.9); c = np.array([*p, shape.TIP]); n = THICK + .10; front = [q[0] + [.12, .1, 0], q[1] + [-.12, .1, 0], c + [0, .1, 0]]; rear = [x - [0, n, 0] for x in front]; cw.plate([front[0], front[1], rear[1], rear[0]], (0, 0, -1.), 'White', (.6, .6, .6)); cw.plate(front, (0, 1, .2), 'White', (.80, .80, .80)); cw.plate(rear[::-1], (0, -1, 0), 'White', (.80, .80, .80))
    for i in (1, 2): j = (i + 1) % 3; k = [front[i], front[j], rear[j], rear[i]]; g = np.cross(k[1] - k[0], k[3] - k[0]); m = np.mean(front, 0) - [0, n/2, 0]; g = g if g@(np.mean(k, 0) - m) > 0 else -g; cw.plate(k, g, 'White', (.78, .78, .78))
    S = back(np.array([0., 1.]), shape.TIP - 1.9); cw.strip(S, np.tile([0, 0, 1.], (2, 1)), np.tile([0, 1., 0], (2, 1)), ((-.12, .10), (-THICK - .12, .14)), mat='Metal', tone=PALE)
    house = lambda x0, x1, y0, y1, z0, z1, lean, t: cw.block([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, lean, mat='Tile', tone=t, rim=.3, sink=.35, rooftone=(.3, .3, .3))
    house(-5.6, 5.4, -4.4, 1.4, R - .3, R + 4.6, (.35, .3, .2, .5), (.44, .45, .47)); house(-4.6, 2.2, -3.8, 1.0, R + 4.2, R + 10., (.3, .25, .2, .55), (.44, .45, .47)); machine(R + 9.6)


def machine(z0):
    """The machine that lowers the window cleaners: mast, turning head with its arm and counterweight, two thin wires' beams. As it stood in 2019 and in 2026."""
    box = lambda c, s, t=(.085, .09, .10), m='Frame': cw.strip([np.array(c, float) - [s[0]/2, 0, 0], np.array(c, float) + [s[0]/2, 0, 0]], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-s[1]/2, s[1]/2), (-s[2]/2, s[2]/2)), mat=m, tone=t); x, y = .7, -1.4
    box((x, y, z0 + .19), (3.4, 3.0, .5)); box((x - 4.3, y, z0 + .42), (6.0, .35, .28)); box((x, y, z0 + 5.4), (1.25, 1.25, 10.2), (.12, .125, .135)); box((x - .9, y, z0 + 2.0), (1.1, 1.5, .8))
    for h in (3.7, 6.0): box((x, y, z0 + h), (1.6, 1.6, .22))
    box((x - 1.5, y, z0 + 11.2), (6.2, 1.5, 1.5), (.16, .165, .17)); box((x - 4.6, y, z0 + 11.9), (3.6, 1.2, .9), (.16, .165, .17)); box((x + 3.4, y, z0 + 12.1), (4.2, .5, .38)); box((x + 3.2, y, z0 + 9.95), (4.0, 1.0, .25))
    for k in range(5): box((x + 1.5 + .85*k, y, z0 + 10.7), (.12, .9, 1.3))
    box((x + 5.2, y, z0 + 11.3), (.45, .8, 3.0)); box((x - 2.6, y, z0 + 13.6), (.24, .24, 3.0)); box((x - 2.6, y, z0 + 15.0), (.4, .4, .5))


# --- what cars and falling things meet ---------------------------------------------------------------------------------------------------------------------------------
def solid(rings):
    """A closed body through outlines (x, y, z) with the same number of points, against the clock, from below up."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    n = len(rings[0]); V = np.concatenate(rings); F = []; j = (np.arange(n) + 1) % n; i = np.arange(n)
    for r in range(len(rings) - 1): F += [np.stack([i, j, j + n], 1) + r*n, np.stack([i, j + n, i + n], 1) + r*n]
    for r, up in ((0, False), (len(rings) - 1, True)):
        p = np.asarray(rings[r])[:, :2]; T = np.array([tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]])]); w = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); T = np.where((w[:, None] < 0) == up, T[:, ::-1], T); F.append(T + r*n)
    mason.hull.append((V, np.concatenate(F)))


def hull():
    ring = lambda z, up=True: np.column_stack([shape.outline(z, 6), np.full(len(shape.outline(z, 6)), z)]); s = shape.STEP_Z; solid([ring(z) for z in (-3., 0., 20., 40., 60., 80., 100., s)]); solid([ring(z) for z in (s + .6, 122., 132., 142., 152., 162., 172., 180., shape.ROOF)])
    mason.hull_box(-5.6, 5.4, -4.4, 1.4, shape.ROOF - .2, shape.ROOF + 9.8); mason.hull_box(-6., 6., -2.2, -.6, shape.ROOF + 19., shape.ROOF + 22.); R = shape.ROOF
    w = lambda z, x0, x1, y: np.array([(x0, y - .35, z), (x1, y - .35, z), (x1, y + .35, z), (x0, y + .35, z)]); solid([w(R - .5, -5.8, 16.9, 11.8), w(R + 10, -.2, 12.8, 8.4), w(shape.TIP, 5.4, 6.4, 2.6)]); solid([w(R - .5, -7.8, 8.4, -8.4), w(R + 2.6, -7.4, 9.2, -8.4), w(R + 7.2, 8., 9.3, -9.)])
