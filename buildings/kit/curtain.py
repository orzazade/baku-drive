"""Curtain walls: single panes between thin lines on any surface, flat, curved or leaning. For glass towers, halls and shop fronts.

A `Wall` knows where a point lies that is `a` metres along the wall at the height z, and where the wall begins and ends at each height. On it one lays rows:
`panes` (each pane is flat, has its own tilt, bow, shade and room behind it), `uprights`, `ledges`, `slot` (a dark recessed line), `niche` (an opening)
and `vents` (panes that stand open). `strip` is a bar along any line in space, for the edges. Nothing is see-through; everything is closed towards the viewer.
Coordinates are x, y, z in metres as in the finished file, colours linear."""
import numpy as np
import mason
from mason import rng, quads, clip, area

CELLS = (8, 4)                # the picture of the panes: 8 x 4 cells, the top row of cells holds the closed strips between two floors
ROOMS, STRIPS, RARE = 24, 8, 4


def lay(mat, V, N, F, UV, C):
    """Like mason.put, for points x, y, z."""
    V, N = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3)
    if frame is not None: V, N = (V - frame[1])@frame[0].T, N@frame[0].T
    mason.put(mat, V*[1, -1, 1], N*[1, -1, 1], F, UV, C)


def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Wall:
    def __init__(self, line, z, out, start='first', step=.25, spare=4.):
        """line(z) -> points (n, 3) of the wall at one height, z: the heights it is measured at, out: a direction that lies roughly outside.
        start: where `a` is 0: 'first' point of the line or the 'middle' of it."""
        self.z = np.asarray(z, float); self.out = np.asarray(out, float); P, lo, hi = [], [], []; L = [np.asarray(line(h), float) for h in self.z]
        S = [np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) for p in L]; S = [s - (s[-1]/2 if start == 'middle' else 0) for s in S]
        self.lo, self.hi = np.array([s[0] for s in S]), np.array([s[-1] for s in S]); self.a0, self.step = self.lo.min() - spare, step; A = np.arange(self.a0, self.hi.max() + spare + step, step)
        for p, s in zip(L, S):
            q = np.stack([np.interp(A, s, p[:, i]) for i in range(3)], 1); e0, e1 = unit(p[1] - p[0]), unit(p[-1] - p[-2]); q += np.minimum(A - s[0], 0)[:, None]*e0 + np.maximum(A - s[-1], 0)[:, None]*e1; P.append(q)
        self.P = np.stack(P)

    def ends(self, z): return np.interp(z, self.z, self.lo), np.interp(z, self.z, self.hi)

    def at(self, a, z):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); j = np.clip(np.searchsorted(self.z, z, side='right') - 1, 0, len(self.z) - 2); v = ((z - self.z[j])/(self.z[j + 1] - self.z[j]))[..., None]
        x = (a - self.a0)/self.step; i = np.clip(np.floor(x).astype(int), 0, self.P.shape[1] - 2); u = (x - i)[..., None]; P = self.P
        return (P[j, i]*(1 - u) + P[j, i + 1]*u)*(1 - v) + (P[j + 1, i]*(1 - u) + P[j + 1, i + 1]*u)*v

    def normal(self, a, z, e=.4):
        n = np.cross(self.at(np.asarray(a) + e, z) - self.at(np.asarray(a) - e, z), self.at(a, np.asarray(z) + e) - self.at(a, np.asarray(z) - e)); n = unit(n); return np.where((n@self.out)[..., None] < 0, -n, n)


def flat_wall(p, out=None):
    """A flat (or slightly twisted) wall from its four corners: low first, low last, high last, high first."""
    p = np.asarray(p, float); z0, z1 = min(p[0][2], p[1][2]), max(p[2][2], p[3][2]); t = np.linspace(0, 1, 2 + int((z1 - z0)/3)); Z = z0 + (z1 - z0)*t
    n = np.cross(p[1] - p[0], p[3] - p[0]) if out is None else out; w = Wall(lambda z: np.stack([p[0] + (p[3] - p[0])*(z - z0)/(z1 - z0), p[1] + (p[2] - p[1])*(z - z0)/(z1 - z0)]), Z, n, spare=2.); return w


def cells(w, wide, z0, z1, shift=0.):
    """The panes of one row as flat shapes (a, z), cut where the wall ends. -> column, corners, whole or not."""
    (l0, h0), (l1, h1) = w.ends(z0), w.ends(z1); k0, k1 = int(np.floor((min(l0, l1) - shift)/wide)), int(np.ceil((max(h0, h1) - shift)/wide)); out = []
    for k in range(k0, k1):
        a, b = k*wide + shift, (k + 1)*wide + shift; q = [(a, z0), (b, z0), (b, z1), (a, z1)]; whole = a >= max(l0, l1) and b <= min(h0, h1)
        if not whole:
            q = clip(q, (l0, z0), (l1, z1), False)
            if len(q) > 2: q = clip(q, (h0, z0), (h1, z1), True)
            if len(q) < 3 or area(q) < .004: continue
        out.append((k, np.array(q), whole))
    return out


def panes(w, wide, z0, z1, mat='Glass', kind='room', tilt=.0045, bow=.0016, skip=(), shift=0., tone=None, back=0., even=.07):
    """One row of panes. Each lies flat, leans by its own hair's breadth and is bowed a little, so the sky breaks differently in each.
    skip: (from, to) along the wall where there is something else. kind: 'room', 'strip' or 'bare' (dark behind, no blind)."""
    V, N, F, UV, C, b = [], [], [], [], [], 0
    for k, q, whole in cells(w, wide, z0, z1, shift):
        mid = (k + .5)*wide + shift
        if any(s < mid < e for s, e in skip): continue
        p = w.at(q[:, 0], q[:, 1]); c = p.mean(0); d = p - c; n = unit(np.cross(p[1] - p[0], p[-1] - p[0]) if len(p) < 4 else np.cross(p[2] - p[0], p[3] - p[1])); n = -n if n@w.out < 0 else n
        u = unit(np.cross([0, 0, 1.], n) if abs(n[2]) < .98 else np.array([1., 0, 0])); v = np.cross(n, u); r = rng.normal(size=6); tu, tv = tilt*r[0], tilt*.7*r[1]; du, dv = d@u, d@v
        p = c + du[:, None]*u + dv[:, None]*v - ((du*tu + dv*tv) + back)[:, None]*n; m = unit(n + tu*u + tv*v); size = np.hypot(du, dv).max(); g = (bow*r[2] + bow)*np.stack([du, dv], 1)/size
        V += [c - back*n, *p]; N += [m, *unit(m + g[:, :1]*u + g[:, 1:]*v)]; e = len(q); F += [[b, b + 1 + i, b + 1 + (i + 1) % e] for i in range(e)]; b += e + 1
        cell = ROOMS - RARE + rng.integers(0, 2) if kind == 'bare' else rng.integers(0, ROOMS) if kind == 'room' and rng.random() < .06 else rng.integers(0, ROOMS - RARE) if kind == 'room' else ROOMS + rng.integers(0, STRIPS); s = np.stack([(q[:, 0] - k*wide - shift)/wide, (q[:, 1] - z0)/(z1 - z0)], 1); s = np.concatenate([s.mean(0)[None], s]); s = .02 + .96*s
        UV.append(np.stack([(cell % CELLS[0] + s[:, 0])/CELLS[0], (cell//CELLS[0] + s[:, 1])/CELLS[1]], 1)); f = np.clip(.88 + even*r[3], .55, 1.); C.append(np.broadcast_to((np.ones(3) if tone is None else np.asarray(tone))*f*[1 + .02*r[4], 1, 1 - .01*r[4]], (e + 1, 3)))
    if V: lay(mat, V, N, F, np.concatenate(UV), np.clip(np.concatenate(C), 0, 1))


def _bar(mat, A, B, tone):
    """Bars from ring A to ring B, (n, corners, 3) each: the long sides between the corners, flat."""
    n, c = A.shape[:2]; Q = np.stack([A, np.roll(A, -1, 1), np.roll(B, -1, 1), B], 2).reshape(-1, 4, 3); mid = np.repeat((A.mean(1) + B.mean(1))/2, c, 0); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); g = np.where(((Q.mean(1) - mid)*g).sum(1)[:, None] < 0, -g, g)
    keep = np.linalg.norm(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]), axis=1) > 1e-7; Q, g = Q[keep], g[keep]; lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((len(Q)*4, 2)), tone)


def uprights(w, wide, z0, z1, face=.06, out=.05, deep=.08, mat='Frame', tone=(.05, .055, .06), skip=(), shift=0.):
    """The upright lines of one row; where the edge of the wall cuts one off, it ends there."""
    (l0, h0), (l1, h1) = w.ends(z0), w.ends(z1); k = np.arange(np.ceil((min(l0, l1) - shift)/wide), np.floor((max(h0, h1) - shift)/wide) + 1); a = k*wide + shift; t0, t1 = np.zeros(len(a)), np.ones(len(a))
    for e0, e1, s in ((l0, l1, 1.), (h0, h1, -1.)):
        f0, f1 = s*(a - e0), s*(a - e1); x = np.where(abs(f0 - f1) > 1e-9, f0/np.where(abs(f0 - f1) > 1e-9, f0 - f1, 1), 0); t0 = np.where((f0 < 0) & (f1 > 0), np.maximum(t0, x), t0); t1 = np.where((f0 > 0) & (f1 < 0), np.minimum(t1, x), t1); t1 = np.where((f0 <= 0) & (f1 <= 0), -1, t1)
    for s, e in skip: t1 = np.where((a > s + .01) & (a < e - .01), -1, t1)
    ok = t1 - t0 > .02; a, t0, t1 = a[ok], t0[ok], t1[ok]
    if not len(a): return
    R = []
    for t in (t0, t1):
        z = z0 + (z1 - z0)*t; p, n = w.at(a, z), w.normal(a, z); s = unit(w.at(a + .1, z) - w.at(a - .1, z))*face/2; R.append(np.stack([p - s - deep*n, p - s + out*n, p + s + out*n, p + s - deep*n], 1))
    _bar(mat, *R, tone)


def ledges(w, wide, z, high=.09, out=.10, deep=.08, mat='Frame', tone=(.05, .055, .06), skip=(), shift=0., drop=0., back=None):
    """One lying line at the height z, from end to end. drop: how far below z its middle is. back: how far out its back is, for a line that stands free."""
    l, h = [float(x) for x in w.ends(z)]
    if h - l < .05: return
    a = np.unique(np.concatenate([[l, h], [x for x in np.arange(np.ceil((l - shift)/wide), np.floor((h - shift)/wide) + 1)*wide + shift if l + .02 < x < h - .02], [x for q in skip for x in q if l < x < h]])); p, n = w.at(a, z), w.normal(a, z); up = unit(np.cross(n, unit(w.at(a + .1, z) - w.at(a - .1, z)))); up = np.where(up[:, 2:] < 0, -up, up); p = p - up*drop
    b = -deep if back is None else back; R = np.stack([p - up*high/2 + b*n, p - up*high/2 + out*n, p + up*high/2 + out*n, p + up*high/2 + b*n], 1); m = (a[1:] + a[:-1])/2; ok = np.array([not any(s < x < e for s, e in skip) for x in m]); _bar(mat, R[:-1][ok], R[1:][ok], tone)
    for i, j in ((0, 1), (-1, -2)): g = unit(p[i] - p[j]); lay(mat, R[i], np.tile(g, (4, 1)), quads(1), np.zeros((4, 2)), tone)


def slot(w, wide, z0, z1, deep=.45, mat='Dark', tone=(.02, .022, .024), skip=(), shift=0.):
    """A dark line pressed into the wall: its back, floor and ceiling."""
    A = []
    for z in (z0, z1):
        l, h = w.ends(z); a = np.linspace(l, h, max(2, int(np.ceil((max(w.ends(z0)[1], w.ends(z1)[1]) - min(w.ends(z0)[0], w.ends(z1)[0]))/wide)) + 1)); p, n = w.at(a, z), w.normal(a, z); A.append((p + .02*n, p - deep*n, n))
    (f0, b0, n0), (f1, b1, n1) = A; up = np.array([0, 0, 1.])
    for q, g in (((b0[:-1], b0[1:], b1[1:], b1[:-1]), n0[:-1]), ((f0[:-1], f0[1:], b0[1:], b0[:-1]), np.broadcast_to(up, n0[:-1].shape)), ((f1[:-1], f1[1:], b1[1:], b1[:-1]), np.broadcast_to(-up, n0[:-1].shape))): Q = np.stack(q, 1); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((len(Q)*4, 2)), tone)


def niche(w, a0, a1, z0, z1, deep=1.2, mat='Dark', tone=(.018, .02, .022), rim=.03):
    """An opening: back, floor, ceiling and two cheeks."""
    c = [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]; a, z = np.array(c, float).T; p, n = w.at(a, z), w.normal(a, z); m = unit(n.mean(0)); f, b = p + rim*n, p - deep*m; mid = (f.mean(0) + b.mean(0))/2; Q = [b] + [np.stack([f[i], f[(i + 1) % 4], b[(i + 1) % 4], b[i]]) for i in range(4)]
    for q in Q: g = unit(np.cross(q[2] - q[0], q[3] - q[1])); g = -g if g@(mid - q.mean(0)) < 0 else g; lay(mat, q, np.tile(g, (4, 1)), quads(1), np.zeros((4, 2)), tone)


def vent(w, a0, a1, z0, z1, open_=.16, mat='Glass', thick=.05):
    """A pane that is hung at its top and stands open at its foot, with the dark behind it."""
    niche(w, a0, a1, z0, z1, .35); a, z = np.array([(a0 + .07, z0 + .06), (a1 - .07, z0 + .06), (a1 - .07, z1 - .05), (a0 + .07, z1 - .05)]).T; p, n = w.at(a, z), w.normal(a, z); m = unit(n.mean(0)); f = p + m*np.array([.09 + open_*(z1 - z0)]*2 + [.09]*2)[:, None]; b = f - thick*m
    c = rng.integers(0, 2); uv = np.array([(c + .02, .02), (c + .98, .02), (c + .98, .98), (c + .02, .98)])/CELLS; g = unit(np.cross(f[2] - f[0], f[3] - f[1])); g = -g if g@m < 0 else g; lay(mat, f, np.tile(g, (4, 1)), quads(1), uv, (.85,)*3); lay(mat, b, np.tile(-g, (4, 1)), quads(1), uv, (.3,)*3); mid = (f.mean(0) + b.mean(0))/2
    for i in range(4): q = np.stack([f[i], f[(i + 1) % 4], b[(i + 1) % 4], b[i]]); h = unit(np.cross(q[2] - q[0], q[3] - q[1])); h = -h if h@(q.mean(0) - mid) < 0 else h; lay('Frame', q, np.tile(h, (4, 1)), quads(1), np.zeros((4, 2)), (.05,)*3)


def strip(P, e, n, size, mat='Frame', tone=(.07, .075, .08), caps=True):
    """A bar along the points P. e, n: two directions across it, at each point. size: (from, to) along e, (from, to) along n."""
    P, e, n = [np.asarray(x, float) for x in (P, e, n)]; (e0, e1), (n0, n1) = size; R = np.stack([P + e*x + n*y for x, y in ((e0, n0), (e1, n0), (e1, n1), (e0, n1))], 1); _bar(mat, R[:-1], R[1:], tone)
    if caps:
        for i, j in ((0, 1), (-1, -2)): g = unit(P[i] - P[j]); lay(mat, R[i], np.tile(g, (4, 1)), quads(1), np.zeros((4, 2)), tone)


# --- bodies round the glass: leaning blocks clad with plates, terraces, railings, canopies ---------------------------------------------------------------------
frame = None                  # (3 x 3, point): where the building's own axes lie, if points are given in the city's


def set_frame(turn=None, at=(0, 0, 0)):
    """From now on points are given in the city; the file gets them seen from `at`, turned by `turn` degrees (as in first-outlines.json). None: plain again."""
    global frame
    if turn is None: frame = None; return
    a = np.radians(-turn); frame = (np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1.]]), np.array(at, float))


def plate(pts, n, mat, tone, uv=None, size=2.4):
    """A flat convex shape in space, as a fan. The picture runs level along it."""
    p = np.asarray(pts, float); n = unit(np.asarray(n, float)); u = unit(np.cross([0, 0, 1.], n)) if abs(n[2]) < .95 else np.array([1., 0, 0]); v = np.cross(n, u); s = np.stack([p@u, p@v], 1)/size if uv is None else uv
    lay(mat, p, np.tile(n, (len(p), 1)), [[0, i, i + 1] for i in range(1, len(p) - 1)], s, tone)


def inset(poly, d):
    """The outline (against the clock, any shape) with each side moved inwards by d (one number or one per side). Sides stay parallel, so walls that lean are flat."""
    p = np.asarray(poly, float); n = len(p); d = np.broadcast_to(np.asarray(d, float), (n,)); t = unit(np.roll(p, -1, 0) - p); q = p + np.stack([-t[:, 1], t[:, 0]], 1)*d[:, None]; out = []
    for i in range(n):
        a, b = q[i - 1], q[i]; s, r = t[i - 1], t[i]; c = s[0]*r[1] - s[1]*r[0]
        out.append(b if abs(c) < 1e-4 else a + s*(((b - a)[0]*r[1] - (b - a)[1]*r[0])/c))
    return np.array(out)


def top(poly, z, mat, tone, up=True, size=2.4):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    p = np.asarray(poly, float); F = [tuple(f) for f in tessellate_polygon([[Vector((*q, 0)) for q in p]])]; lay(mat, np.column_stack([p, np.full(len(p), z)]), np.tile([0, 0, 1. if up else -1.], (len(p), 1)), F, p/size, tone)


def clad(a0, b0, b1, a1, holes=(), mat='Tile', tone=(.3, .3, .27), deep=.7, glass=(1.5, 3.4), size=2.4, dark=.8, run=0.):
    """A flat wall from its corners (low first, low last, high last, high first) with windows. A hole: corners (metres from the first corner, height above the foot),
    against the clock; the foot level, the head level or, with upright sides, sloping. Behind each lies a curtain wall of its own, `deep` metres back. run: the plates climb along the wall by this angle."""
    P = np.array([a0, b0, b1, a1], float); u = unit(P[1] - P[0]); n = unit(np.cross(P[1] - P[0], P[3] - P[0])); v = np.cross(n, u); v = v if v[2] > 0 else -v; k = 1/v[2]; place = lambda q: P[0] + np.outer(q[:, 0], u) + np.outer(q[:, 1]*k, v)
    flat = np.stack([(P - P[0])@u, (P - P[0])@v/k], 1); pieces = [[tuple(q) for q in flat]]
    for h in holes: pieces = mason.outside(pieces, [tuple(q) for q in h])
    lay_uv = np.array([[np.cos(run), -np.sin(run)], [np.sin(run), np.cos(run)]])/size
    for q in pieces: plate(place(np.array(q)), n, mat, tone, uv=np.array(q)@lay_uv)
    for h in holes:
        h = np.array(h, float); f, b = place(h), place(h) - n*deep; mid = f.mean(0)
        for i in range(len(h)): j = (i + 1) % len(h); q = np.stack([f[i], f[j], b[j], b[i]]); g = unit(np.cross(q[1] - q[0], q[3] - q[0])); g = -g if g@(mid - q.mean(0)) < 0 else g; plate(q, g, mat, np.asarray(tone)*.75, size=size)
        if (h[:, 1] > h[:, 1].max() - .02).sum() < 2: h = np.array([(h[i, 0], q) for q, i in ((h[:, 1].min(), h[:, 0].argmin()), (h[:, 1].min(), h[:, 0].argmax()), (h[:, 1].max(), h[:, 0].argmax()), (h[:, 1].max(), h[:, 0].argmin()))]); b = place(h) - n*deep
        z = [P[0][2] + h[:, 1].min(), P[0][2] + h[:, 1].max()]; lo, hi = b[h[:, 1] < h[:, 1].min() + .02], b[h[:, 1] > h[:, 1].max() - .02]; lo, hi = lo[np.argsort(lo@u)], hi[np.argsort(hi@u)]; o = .04*n; w = flat_wall((lo[0] - .08*u + o, lo[-1] + .08*u + o, hi[-1] + .08*u + o, hi[0] - .08*u + o), n); shop(w, z[0], z[1], glass, dark)


def shop(w, z0, z1, glass=(1.5, 3.4), dark=.8, line=(.05, .055, .06), nudge=0.):
    """A plain curtain wall between two heights: panes, uprights, ledges. nudge: moves the ledges by a few mm, so that two walls do not have them in one plane at a corner."""
    m = max(1, round((z1 - z0)/glass[1])); Z = np.linspace(z0, z1, m + 1)
    for i, (a, b) in enumerate(zip(Z[:-1], Z[1:])): panes(w, glass[0], a, b, tone=(dark,)*3, tilt=.002, kind='bare'); uprights(w, glass[0], a, b, tone=line); ledges(w, glass[0], a, tone=line, drop=nudge)
    ledges(w, glass[0], z1, tone=line, drop=nudge)


def post(a, b, before, after, thick=.07, mat='Frame', tone=(.05, .055, .06)):
    """The post where two glass walls meet, from a up to b, turned to face the corner. before, after: the corners next to it."""
    u, v = [unit((np.asarray(q, float) - a)*[1, 1, 0]) for q in (before, after)]; m = unit(np.cross([0, 0, 1.], v - u)); strip([a, b], [m]*2, [np.cross([0, 0, 1.], m)]*2, ((-thick, thick*.6), (-thick, thick)), mat=mat, tone=tone)


def block(poly, z0, z1, lean=0., holes={}, mat='Tile', tone=(.3, .3, .27), rim=.5, roof='Roof', rooftone=(.42, .42, .40), glassy=(), sink=.9, size=2.4, dark=.8, run=0.):
    """A body on an outline (against the clock): walls that lean inwards by `lean` metres (one number or one per side), an edge round the roof, the roof a little lower.
    holes: side -> windows, see clad. glassy: sides that are all glass."""
    p = np.asarray(poly, float); q = inset(p, lean); n = len(p); lift = lambda a, z: np.column_stack([a, np.full(len(a), z)]); A, B = lift(p, z0), lift(q, z1)
    for i in range(n):
        j = (i + 1) % n
        if i in glassy: shop(flat_wall((A[i], A[j], B[j], B[i]), np.cross(A[j] - A[i], [0, 0, 1.])), z0, z1, dark=dark, nudge=.006*(i % 2))
        else: clad(A[i], A[j], B[j], B[i], holes.get(i, ()), mat, tone, size=size, dark=dark, run=run)
    for i in range(n):
        if i in glassy or (i - 1) % n in glassy: post(A[i], B[i] - [0, 0, .013], A[i - 1], A[(i + 1) % n])
    r = inset(q, rim); C, D = lift(r, z1), lift(r, z1 - sink)
    for i in range(n): j = (i + 1) % n; plate([B[i], B[j], C[j], C[i]], (0, 0, 1), mat, np.asarray(tone)*1.05, size=size); g = np.cross([0, 0, 1.], C[j] - C[i]); plate([D[i], D[j], C[j], C[i]], g, mat, np.asarray(tone)*.8, size=size)
    top(r, z1 - sink, roof, rooftone)


def slab(poly, z0, z1, mat='Frame', tone=(.2, .2, .2), size=2.4):
    """A flat closed body: canopy, step, kerb."""
    p = np.asarray(poly, float); n = len(p); top(p, z1, mat, tone, True, size); top(p, z0, mat, tone, False, size)
    for i in range(n): a, b = p[i], p[(i + 1) % n]; plate([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], np.cross([*(b - a), 0], [0, 0, 1.]), mat, tone, size=size)


def railing(line, z, high=1.1, wide=1.8, tone=(.5, .5, .5)):
    """Glass plates between thin posts, with a handrail: closed plates, 4 cm thick."""
    line = np.asarray(line, float)
    for k, (a, b) in enumerate(zip(line[:-1], line[1:])):
        L = np.linalg.norm(b - a); t = (b - a)/L; m = max(1, round(L/wide)); n = np.array([t[1], -t[0], 0.]); T = np.array([*t, 0.]); s = np.linspace(0, L, m + 1); at = lambda x, h: np.array([*(a + t*x), z + h])
        for x0, x1 in zip(s[:-1], s[1:]): strip([at(x0 + .05, .06 + (high - .12)/2), at(x1 - .05, .06 + (high - .12)/2)], [(0, 0, 1.)]*2, [n]*2, ((-(high - .12)/2, (high - .12)/2), (-.02, .02)), mat='Glass', tone=tone)
        for x in s[:m + (k == len(line) - 2)]: strip([at(x, -.05), at(x, high)], [T]*2, [n]*2, ((-.025, .025), (-.035, .035)), tone=(.25, .25, .26))
        strip([at(0, high), at(L, high)], [(0, 0, 1.)]*2, [n]*2, ((-.03, .03), (-.045, .045)), tone=(.30, .30, .31))
