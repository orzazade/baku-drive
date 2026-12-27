"""Walls of window bays along any line in plan (`way.Way`), for offices and shops of about 1950 to 2020 whose windows are not all alike.

Everything is given as in way.py: metres along the line, height, metres out. `panes` lays many panes at once, each with its own room behind it and its own small tilt; `divide` cuts a length into
bays of a few given widths, by dice; `field` is a piece of wall with rows of windows in it (the wall closed round them, frames, sills); `rods` lays long thin bars; `holed` is a wall with holes only,
`sheet` glass between given bars, `run` a moulding along the line or round the whole house. The picture of the panes is the one of
curtain.py: 8 by 4 cells, 24 rooms and 8 closed strips in the top row. First used by `landmark/`."""
import numpy as np
import curtain as cw
from curtain import lay, unit, ROOMS, RARE, STRIPS, CELLS
from mason import quads
from way import Way, boxes

LINE = (.045, .048, .052)


def panes(way, u0, u1, z0, z1, d, mat='Glass', tone=(1., 1., 1.), kind='room', tilt=.0022, even=.04, rare=.05, cells=None):
    """Panes from u0 to u1 and z0 to z1, `d` metres out. kind: 'room', 'strip' or 'bare' as in curtain.panes. rare: share of the panes that show something else than their neighbours. cells: own list of cells to draw from."""
    r = cw.rng; u0, u1, z0, z1, d = [np.asarray(x, float).ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (u0, u1, z0, z1, d)])]; ok = (u1 - u0 > .02) & (z1 - z0 > .02); u0, u1, z0, z1, d = [x[ok] for x in (u0, u1, z0, z1, d)]; m = len(u0)
    if not m: return
    Q = np.stack([way.at(u, z, d) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], 1); n = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); s = unit(Q[:, 1] - Q[:, 0]); t = tilt*r.normal(size=(m, 2)); g = unit(n + s*t[:, :1] + np.array([0, 0, 1.])*t[:, 1:])
    if cells is not None: c = r.choice(cells, m)
    elif kind == 'strip': c = ROOMS + r.integers(0, STRIPS, m)
    elif kind == 'bare': c = ROOMS - RARE + r.integers(0, 2, m)
    else: c = np.where(r.random(m) < rare, r.integers(0, ROOMS, m), r.integers(0, ROOMS - RARE, m))
    e = np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]); uv = np.stack([(c[:, None] % CELLS[0] + e[None, :, 0])/CELLS[0], (c[:, None]//CELLS[0] + e[None, :, 1])/CELLS[1]], 2)
    f = np.clip(.92 + even*r.normal(size=(m, 1)), .6, 1.); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(m), uv.reshape(-1, 2), np.repeat(np.clip(np.asarray(tone)*f, 0, 1), 4, 0))


def divide(long, widths, odds=None):
    """Marks from 0 to `long`: bays drawn from `widths`, stretched a little so that they come out even."""
    r = cw.rng; w = []
    while sum(w) < long - min(widths)*.5: w.append(r.choice(widths, p=odds))
    return np.concatenate([[0], np.cumsum(w)])*long/sum(w)


def field(way, u0, u1, z0, z1, wins, deep=.22, mat='White', tone=(.6, .6, .6), back=.40, frame=LINE, bar=.055, split=(), cross=(), sill=.05, silltone=None, size=2.4, even=.0, glass=(1., 1., 1.), kind='room', rare=.05, framemat='Frame', cells=None):
    """A wall from u0 to u1 and z0 to z1 at d = 0 with windows wins [(from, to, foot, head)], which stand in columns: windows with the same (from, to) lie above each other.
    split: upright bars (parts of the width), cross: lying bars (parts of the height)."""
    cols = {}
    for a, b, lo, hi in wins: cols.setdefault((round(a, 3), round(b, 3)), []).append((lo, hi))
    x = u0; put = lambda a, b, lo, hi: boxes(way, a, b, lo, hi, -back, 0., mat, tone, even, size, own=False)
    for a, b in sorted(cols):
        put(x, a, z0, z1); z = z0
        for lo, hi in sorted(cols[a, b]): put(a, b, z, lo); z = hi
        put(a, b, z, z1); x = b
    put(x, u1, z0, z1)
    W = np.array(wins, float)
    if not len(W): return
    a, b, lo, hi = W.T; d = -deep; S = [0., *split, 1.]; T = [0., *cross, 1.]
    for s0, s1 in zip(S[:-1], S[1:]):
        for t0, t1 in zip(T[:-1], T[1:]): panes(way, a + (b - a)*s0, a + (b - a)*s1, lo + (hi - lo)*t0, lo + (hi - lo)*t1, d, tone=glass, kind=kind, rare=rare, cells=cells)
    f = lambda p, q, r, s, o=.05: boxes(way, p, q, r, s, d - .06, d + o, framemat, frame)
    f(a - .01, a + bar, lo, hi); f(b - bar, b + .01, lo, hi); f(a + bar, b - bar, lo - .01, lo + bar); f(a + bar, b - bar, hi - bar, hi + .01)
    for s in split: m = a + (b - a)*s; f(m - bar/2, m + bar/2, lo + bar, hi - bar, .045)
    for t in cross: m = lo + (hi - lo)*t; f(a + bar, b - bar, m - bar/2, m + bar/2, .04)
    if sill: boxes(way, a - .04, b + .04, lo - .06, lo + .012, d + .02, sill, mat, np.asarray(tone if silltone is None else silltone))


def rods(way, u0, u1, z, d, thick=.04, mat='Frame', tone=LINE, step=3.):
    """Lying bars, one for each pair (z, d)."""
    k = way.cut(u0, u1, step)
    for zz, dd in np.broadcast(z, d): boxes(way, k[:-1], k[1:], zz - thick/2, zz + thick/2, dd - thick/2, dd + thick/2, mat, tone)


def loop(points):
    """A closed outline as a `Way`: its first corner is mitred like the others. The first point is given once more at the end."""
    w = Way(points); v = w.seg[-1] + w.seg[0]; w.corner[0] = w.corner[-1] = v/((v@v)/2); return w


def core(poly, z0, z1, mat='Dark', tone=(.013, .014, .016)):
    """A dark closed body inside a house, so that no look goes in at one window and out at the other."""
    cw.slab(poly, z0, z1, mat, tone)


def holed(way, u0, u1, z0, z1, holes=(), mat='Stone', tone=(.6, .6, .6), back=.6, face=0., step=3.6, size=3.6):
    """A plain wall with any holes [(from, to, foot, head)]; laid in courses of about `step`, so that shade can fall on it."""
    def put(a, b, lo, hi):
        if b - a < .005 or hi - lo < .005: return
        k = np.linspace(lo, hi, max(1, round((hi - lo)/step)) + 1); boxes(way, a, b, k[:-1], k[1:], -back, face, mat, tone, 0., size, own=False)
    U = sorted({u0, u1, *[round(min(max(x, u0), u1), 4) for h in holes for x in h[:2]]}); last, start = None, u0
    for a, b in [*zip(U[:-1], U[1:]), (u1, None)]:                      # strips of wall with the same holes above each other
        gaps = None if b is None else tuple(sorted((h[2], h[3]) for h in holes if h[0] < (a + b)/2 < h[1]))
        if gaps == last and b is not None: continue
        if last is not None:
            z = z0
            for lo, hi in last: put(start, a, z, lo); z = max(z, hi)
            put(start, a, z, z1)
        last, start = gaps, a


def sheet(way, U, Z, d, tone=(1., 1., 1.), cells=None, frame=LINE, line=.06, out=.05, framemat='Frame', edge=True, glass='Glass'):
    """Panes between upright bars at U and lying bars at Z, with a frame round all of them."""
    U, Z = np.asarray(U, float), np.asarray(Z, float); u0, u1 = U[0], U[-1]; f = lambda a, b, lo, hi, o: boxes(way, a, b, lo, hi, d - .04, d + o, framemat, frame)
    for a, b in zip(Z[:-1], Z[1:]): panes(way, U[:-1], U[1:], a, b, d, mat=glass, tone=tone, cells=cells)
    if len(U) > 2: f(U[1:-1] - line/2, U[1:-1] + line/2, Z[0], Z[-1], out)
    for z in Z[1:-1]: f(u0, u1, z - line*.4, z + line*.4, out*.7)
    if edge: f(np.array([u0, u1 - line]), np.array([u0 + line, u1]), Z[0], Z[-1], out*1.2); f(u0 + line, u1 - line, np.array([Z[0], Z[-1] - line]), np.array([Z[0] + line, Z[-1]]), out*1.1)


def run(way, profile, mat, tone, u0=None, u1=None, step=3., size=3.6, caps=True):
    """A moulding along the line: profile = corners (out, height), against the clock seen along the line (first below, then outwards and up), closed by itself. On a `loop` it closes round the house."""
    q = np.asarray(profile, float); a = 0. if u0 is None else u0; b = way.long if u1 is None else u1; k = way.cut(a, b, step); r = np.roll(q, -1, 0); L = np.concatenate([[0], np.cumsum(np.hypot(*(r - q).T))]); area = (q[:, 0]*r[:, 1] - r[:, 0]*q[:, 1]).sum(); q, r = (q, r) if area > 0 else (r, q)
    for i, (p, e) in enumerate(zip(q, r)):
        A, B, C, D = way.at(k[:-1], p[1], p[0]), way.at(k[1:], p[1], p[0]), way.at(k[1:], e[1], e[0]), way.at(k[:-1], e[1], e[0]); Q = np.stack([A, B, C, D], 1); n = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); s = np.stack([np.stack([x, np.full(len(x), y)], 1) for x, y in ((k[:-1], L[i]), (k[1:], L[i]), (k[1:], L[i + 1]), (k[:-1], L[i + 1]))], 1)/size; lay(mat, Q.reshape(-1, 3), np.repeat(n, 4, 0), quads(len(Q)), s.reshape(-1, 2), tone)
    if caps and np.hypot(*(way.p[0] - way.p[-1])) > .01 or u0 is not None:
        from mathutils.geometry import tessellate_polygon
        from mathutils import Vector
        T = [tuple(t) for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in q]])]
        for u, s in ((a, -1.), (b, 1.)):
            P = np.stack([way.at(u, y, x) for x, y in q]); i = min(np.searchsorted(way.s, u - 1e-6 if s > 0 else u + 1e-6, side='right') - 1, len(way.seg) - 1); n = way.seg[max(i, 0)]; t = np.array([-n[1], n[0], 0.])*s; F = [f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])@t > 0 else f[::-1] for f in T]; lay(mat, P, np.tile(t, (len(P), 1)), np.array(F), q/size, tone)


# ---- round arches, for older houses: a hole given to `holed` as a rectangle up to the crown gets its round head here -------------------------------
def _strip(way, U, A, B, d0, d1, mat, tone, size, ends=True):
    """A closed body between the lines A (below) and B (above) over the marks U, from d0 to d1."""
    f = lambda z, d: way.at(U, z, d); q = [(f(A, d1), f(B, d1)), (f(B, d1), f(B, d0)), (f(B, d0), f(A, d0)), (f(A, d0), f(A, d1))]; uv = lambda z: np.stack([U, z], 1)/size; Z = [(uv(A), uv(B)), (uv(B), uv(B)), (uv(B), uv(A)), (uv(A), uv(A))]
    for (p, r), (s, t) in zip(q, Z):
        Q = np.stack([p[:-1], p[1:], r[1:], r[:-1]], 1); n = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); ok = np.linalg.norm(n, axis=1) > 1e-7; lay(mat, Q[ok].reshape(-1, 3), np.repeat(unit(n[ok]), 4, 0), quads(ok.sum()), np.stack([s[:-1], s[1:], t[1:], t[:-1]], 1)[ok].reshape(-1, 2), tone)
    if ends:
        for i, s in ((0, 1), (-1, -1)):
            if B[i] - A[i] > .003: Q = np.stack([way.at(U[i], z, d) for z, d in ((A[i], d0), (A[i], d1), (B[i], d1), (B[i], d0))])[::s]; lay(mat, Q, np.tile(unit(np.cross(Q[2] - Q[0], Q[3] - Q[1])), (4, 1)), quads(1), np.zeros((4, 2)), tone)


def head(way, c, r, spring, top, back=.6, face=0., mat='Stone', tone=(.6, .6, .6), size=3.6, n=16, rise=None):
    """The stone over a round arch: fills the hole from c - r to c + r between `spring` and `top` above the arch. rise: height of the arch if it is not a half circle."""
    a = np.linspace(np.pi, 0, n + 1); _strip(way, c + r*np.cos(a), spring + (r if rise is None else rise)*np.sin(a), np.full(n + 1, top), -back, face, mat, tone, size)


def hoop(way, c, r0, r1, spring, d0, d1, mat='Stone', tone=(.6, .6, .6), n=16, foot=None):
    """A raised half ring round an arch; foot: with straight legs down to this height."""
    a = np.linspace(np.pi, 0, n + 1); O, I = [np.stack([c + r*np.cos(a), spring + r*np.sin(a)], 1) for r in (r1, r0)]
    if foot is not None: O, I = [np.concatenate([[[q[0, 0], foot]], q, [[q[-1, 0], foot]]]) for q in (O, I)]
    p = lambda q, d: way.at(q[:, 0], q[:, 1], d)
    for A, B in ((p(I, d1), p(O, d1)), (p(O, d1), p(O, d0)), (p(O, d0), p(I, d0)), (p(I, d0), p(I, d1))): Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); n_ = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); lay(mat, Q.reshape(-1, 3), np.repeat(n_, 4, 0), quads(len(Q)), np.zeros((4*len(Q), 2)), tone)
    for i, s in ((0, 1), (-1, -1)): Q = np.stack([p(I, d0)[i], p(I, d1)[i], p(O, d1)[i], p(O, d0)[i]])[::-s]; lay(mat, Q, np.tile(unit(np.cross(Q[2] - Q[0], Q[3] - Q[1])), (4, 1)), quads(1), np.zeros((4, 2)), tone)


def fan(way, c, r, spring, d, tone=(1., 1., 1.), cells=None, frame=LINE, framemat='Frame', bars=(.5,), line=.055, glass='Glass', n=12, ring=True):
    """Glass in the round head of a window: one bent-topped pane between each two bars, a frame along the arch and a bar at its foot."""
    B = np.array([0., *bars, 1.]); R = cw.rng
    for a, b in zip(B[:-1], B[1:]):
        U = np.linspace(a, b, max(3, int(n*(b - a))) + 1); x = c + r*(2*U - 1); H = np.sqrt(np.clip(1 - (2*U - 1)**2, 0, 1)); k = int(R.choice(np.arange(ROOMS) if cells is None else np.asarray(cells))); P0, P1 = way.at(x, spring, d), way.at(x, spring + r*H, d); Q = np.stack([P0[:-1], P0[1:], P1[1:], P1[:-1]], 1); w = lambda v, h: np.stack([(k % CELLS[0] + .03 + .94*v)/CELLS[0], (k//CELLS[0] + .5 + .47*h)/CELLS[1]], 1); v = (U - a)/(b - a); uv = np.stack([w(v[:-1], 0*H[:-1]), w(v[1:], 0*H[1:]), w(v[1:], H[1:]), w(v[:-1], H[:-1])], 1); g = unit(np.cross(Q[0, 1] - Q[0, 0], [0, 0, 1.]) + .002*R.normal(size=3)); lay(glass, Q.reshape(-1, 3), np.tile(g, (4*len(Q), 1)), quads(len(Q)), uv.reshape(-1, 2), tone)
    for b in bars: x = c + r*(2*b - 1); boxes(way, x - line/2, x + line/2, spring, spring + r*np.sqrt(max(0, 1 - (2*b - 1)**2)) - .02, d - .04, d + .05, framemat, frame)
    if ring: hoop(way, c, r - line, r + .01, spring, d - .05, d + .06, framemat, frame, n)
    boxes(way, c - r, c + r, spring - line/2, spring + line/2, d - .045, d + .055, framemat, frame)


def balusters(way, u0, u1, z, high=.95, d=0., wide=.24, pitch=.24, mat='Stone', tone=(.6, .6, .6), n=6, piers=()):
    """A stone rail: turned posts between a foot and a top plate; piers: places of square posts."""
    import mason
    h = high; boxes(way, u0, u1, z, z + .10, d - wide/2, d + wide/2, mat, tone); boxes(way, u0, u1, z + h - .12, z + h, d - wide/2 - .02, d + wide/2 + .02, mat, tone); m = max(1, round((u1 - u0)/pitch)); u = u0 + (np.arange(m) + .5)*(u1 - u0)/m
    for p in piers: boxes(way, p - wide*.62, p + wide*.62, z + .001, z + h + .03, d - wide*.62, d + wide*.62, mat, tone)
    if len(piers): u = u[np.min(np.abs(u[:, None] - np.asarray(piers)[None]), 1) > wide*.62 + .05]
    if not len(u): return
    p = way.at(u, 0., d); a, b = z + .095, z + h - .115; L = b - a; mason.turned(list(p[:, 0]), list(-p[:, 1]), [(.060, a), (.060, a + .08*L), (.040, a + .14*L), (.082, a + .36*L), (.066, a + .52*L), (.034, a + .74*L), (.034, a + .82*L), (.058, a + .90*L), (.058, b)], n, mat=mat, tone=tone, flat_sides=False)


def shell(G, thick, mat, tone):
    """A closed bent plate: G is a grid of points (rows, columns, 3) seen from outside with the columns to the right and the rows upwards."""
    G = np.asarray(G, float); n = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); I = G - n*thick; r, c = G.shape[:2]; k = np.arange(r*c).reshape(r, c); q = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); uv = np.zeros((r*c, 2)); tone = np.asarray(tone, float)
    lay(mat, G.reshape(-1, 3), n.reshape(-1, 3), T, uv, tone); lay(mat, I.reshape(-1, 3), -n.reshape(-1, 3), T[:, ::-1], uv, tone*.7)
    for a, b in ((G[0], I[0]), (G[-1][::-1], I[-1][::-1]), (G[:, 0][::-1], I[:, 0][::-1]), (G[:, -1], I[:, -1])):          # rims
        Q = np.stack([b[:-1], b[1:], a[1:], a[:-1]], 1); m = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]); l = np.linalg.norm(m, axis=1) > 1e-9; Q, m = Q[l], unit(m[l]); lay(mat, Q.reshape(-1, 3), np.repeat(m, 4, 0), quads(len(Q)), np.zeros((4*len(Q), 2)), tone)


def words(way, text, u, z, d, high, deep=.05, tone=(.8, .8, .8), mat='Sign', long=None):
    """Block letters from `folded.letters` on the line, u: their middle."""
    import mason, folded
    old = mason.warp; i = min(np.searchsorted(way.s, u, side='right') - 1, len(way.seg) - 1); n = np.array([*way.seg[i], 0.]); t = np.array([-n[1], n[0], 0.]); o = way.at(u, z, d); up = np.array([0., 0., 1.]); mason.warp = lambda V, N: (o + V[:, :1]*t + V[:, 1:2]*n + V[:, 2:]*up, N[:, :1]*t + N[:, 1:2]*n + N[:, 2:]*up)
    try: folded.letters(text, 0., 0., 0., high, deep, tone, mat, long, True)
    finally: mason.warp = old


# ---- rusticated stone and carved parts for houses of about 1890 to 1950 ------------------------------------------------------------------------------
def blocks(way, u0, u1, z0, z1, holes=(), high=.40, long=1.35, gap=.036, out=.07, mat='Stone', tone=(.6, .6, .6), rim=.0, size=3.6):
    """Raised stones with grooves on all sides, every second course moved by half a stone, cut round the holes (from, to, foot, head)."""
    r = cw.rng; n = max(1, round((z1 - z0)/high)); Z = np.linspace(z0, z1, n + 1); B = []
    for k, (lo, hi) in enumerate(zip(Z[:-1], Z[1:])):
        x, free = u0, []
        for a, b, p, q in sorted(holes):
            if p < hi - .03 and q > lo + .03:
                if a - rim > x: free.append((x, a - rim))
                x = max(x, b + rim)
        if u1 > x: free.append((x, u1))
        for a, b in free:
            L = b - a; m = max(1, round(L/long)); e = np.linspace(a, b, m + 1)
            if k % 2 and m > 1: e = np.concatenate([[a], (e[:-1] + e[1:])/2, [b]])
            B += [(p, q, lo, hi) for p, q in zip(e[:-1], e[1:]) if q - p > .10]
    if not B: return
    a, b, lo, hi = np.array(B).T; g = gap/2; boxes(way, a + g*(a > u0 + 1e-6), b - g*(b < u1 - 1e-6), lo + g, hi - g, -.05, out, mat, np.asarray(tone)*(1 + .03*r.normal(size=(len(a), 1))), 0., size)


def prism(way, poly, d0, d1, mat='Stone', tone=(.6, .6, .6), size=3.6):
    """A flat plate of any outline without holes, (along, height) against the clock seen from outside, from d0 (back) to d1 (face)."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    q = np.asarray(poly, float); q = q if (q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]).sum() > 0 else q[::-1]; T = []
    for f in tessellate_polygon([[Vector((x, y, 0)) for x, y in q]]):
        a, b, c = q[list(f)]; s = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
        if abs(s) > 1e-9: T.append(f if s > 0 else f[::-1])
    P, R = way.at(q[:, 0], q[:, 1], d1), way.at(q[:, 0], q[:, 1], d0); T = np.array(T); u, v = P[1] - P[0], P[2] - P[0]; n = unit(np.cross(P[T[0][1]] - P[T[0][0]], P[T[0][2]] - P[T[0][0]])); lay(mat, P, np.tile(n, (len(P), 1)), T, q/size, tone); lay(mat, R, np.tile(-n, (len(P), 1)), T[:, ::-1], q/size, tone)
    Q = np.stack([R, np.roll(R, -1, 0), np.roll(P, -1, 0), P], 1); m = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); lay(mat, Q.reshape(-1, 3), np.repeat(m, 4, 0), quads(len(Q)), np.zeros((4*len(Q), 2)), tone)


def lace(way, u0, u1, z, high=1., d=0., mat='Frame', tone=(.02, .022, .025), pitch=.30):
    """An iron rail with rings and scrolls between thin bars."""
    L = u1 - u0; n = max(1, round(L/pitch)); p = L/n; U = u0 + p*np.arange(n + 1); h = high; b = lambda a, e, lo, hi, w=.012: boxes(way, a, e, lo, hi, d - w, d + w, mat, tone)
    b(u0, u1, z + h - .05, z + h, .03); b(u0, u1, z + .05, z + .08, .0135); b(u0, u1, z + h - .22, z + h - .20, .0135); b(U - .009, U + .009, z, z + h - .05, .010); c = U[:-1] + p/2; r = p*.42
    for zz in (z + .08 + r + .01, z + h - .22 - r - .01):
        a = np.linspace(0, 2*np.pi, 9)
        for x in c:
            o, i = [np.stack([x + q*np.cos(a), zz + q*np.sin(a)], 1) for q in (r, r - .022)]; f = lambda q, e: way.at(q[:, 0], q[:, 1], d + e); S = [(f(i, .008), f(o, .008)), (f(o, .008), f(o, -.008)), (f(o, -.008), f(i, -.008)), (f(i, -.008), f(i, .008))]
            for A, B in S: Q = np.stack([A[:-1], B[:-1], B[1:], A[1:]], 1); m = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); lay(mat, Q.reshape(-1, 3), np.repeat(m, 4, 0), quads(8), np.zeros((32, 2)), tone)
    b(c - .012, c + .012, z + .08 + 2*r, z + h - .22 - 2*r); b(c - p*.30, c + p*.30, z + h/2 - .10, z + h/2 - .08, .0155); boxes(way, c - .035, c + .035, z + h - .175, z + h - .095, d - .012, d + .012, mat, tone)


def pediment(way, c, half, z, rise, d, mat='Stone', tone=(.6, .6, .6), thick=.13, back=-.05):
    """A low gable: a lying cornice, two slanting ones, a field between them."""
    boxes(way, c - half, c + half, z, z + thick*.8, back, d, mat, tone); boxes(way, c - half + .05, c + half - .05, z - thick*.45, z, back, d*.62, mat, tone); z1 = z + thick*.8; prism(way, [(c - half + .12, z1 - .01), (c + half - .12, z1 - .01), (c, z1 + rise - .03)], back, d*.42, mat, np.asarray(tone)*.97)
    for s in (-1, 1): prism(way, [(c + s*half, z1), (c + s*(half - thick*2.2), z1), (c, z1 + rise - thick*.4), (c, z1 + rise + thick*.75), (c + s*half, z1 + thick*.75)][::s], back, d - .004*(s > 0), mat, tone)
    n = max(3, int(2*half/.17)); u = c - half + (np.arange(n) + .5)*2*half/n; boxes(way, u - .04, u + .04, z - thick*.45 - .07, z - thick*.44, back, d*.50, mat, tone)
