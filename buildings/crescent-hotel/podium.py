"""The low building at the foot: four storeys with wavy white edges, glass and brown fins between them, the leaf-shaped roof between the legs, the block under the left
leg, the quay round it and the boulders on the side of the bay. Outlines and heights are in shape.py."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, strip
from lattice import Face
from shape import LEVELS, drop

WHITE, BROWN, GLASS, BLACK, GREY = (.74, .74, .72), (.128, .050, .031), (.13, .20, .25), (.035, .045, .05), (.18, .185, .195)
PAVE, ROCK = (.36, .35, .335), (.43, .385, .315)


def normals(p):
    """Directions outwards at each point of a closed line that runs against the clock."""
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); return unit(np.stack([t[:, 1], -t[:, 0]], 1))


def shift(p, d, soft=6):
    """The line moved outwards by d (inwards if below zero), then softened so that tight corners stay clean."""
    q = p + normals(p)*d
    for _ in range(soft): q = .25*np.roll(q, 1, 0) + .5*q + .25*np.roll(q, -1, 0)
    return q


def length(p): return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.concatenate([p, p[:1]]), axis=0).T))])
def lift(p, z): return np.column_stack([p, np.broadcast_to(z, (len(p),))])
def ring(p): return np.concatenate([p, p[:1]])


def face(p, inside=None):
    """An upright wall on a closed line: a along it, b the height."""
    s = length(p); q = ring(p); n = ring(normals(p)); at = lambda a, z: np.stack([np.interp(a, s, q[:, 0]), np.interp(a, s, q[:, 1]), np.broadcast_to(z, np.shape(a))], -1)
    f = Face(at, (0, 0, 1.), inside); base = f.frame
    def frame(a, z): N = unit(np.stack([np.interp(a, s, n[:, 0]), np.interp(a, s, n[:, 1]), np.zeros(np.shape(a))], -1)); return at(a, z), N, np.broadcast_to([0, 0, 1.], N.shape)
    f.frame = frame; f.end = s[-1]; f.line = p; return f


def edge(p, z0, z1, out=.0, mat='White', tone=WHITE, step=1.65, joint=.014, thick=.45):
    """A white edge round a storey, in plates."""
    n = ring(normals(p)); P = lift(ring(p), ring(np.broadcast_to(z0, (len(p),))[:, None])[:, 0]); up = np.tile([0, 0, 1.], (len(P), 1)); e = lift(n, 0.); lt.band(P, e, up, [(-thick, 0), (out, 0), (out, z1), (-thick, z1)], step, joint, mat, tone, .022); lt.band(P, e, up, [(-thick + .02, .03), (out - .03, .03), (out - .03, z1 - .03), (-thick + .02, z1 - .03)], None, 0., 'Dark', (.05, .05, .05), closed=True, caps=False)


def lid(p, z, mat, tone, up=True, size=2.4): cap(p, np.broadcast_to(z, (len(p),)), mat, tone, up, size)
def cap(p, z, mat, tone, up, size=2.4):
    """A floor or ceiling on an outline; z may change along it."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    cw.lay(mat, np.column_stack([p, z]), np.tile([0, 0, 1. if up else -1.], (len(p), 1)), [tuple(f) for f in tessellate_polygon([[Vector((*q, 0.)) for q in p]])], p/size, tone)


def paved(p, d0, z, deep, n=5, shade=1.):
    """A floor laid in rings along its edge, so that the corner shade of the walls does not run out in rays."""
    L = [shift(p, -d, max(0, int(d*2.4))) for d in np.linspace(d0, deep, n + 1)]; lt.sheet(np.stack([lift(ring(q), z) for q in L]), (0, 0, 1.), 'Pave', np.array(PAVE)*shade, 2.4); lid(L[-1], z, 'Pave', np.array(PAVE)*shade)


def rail(p, z, high=1.35, where=None, wide=1.75):
    """Glass plates in a slim metal foot, with a thin handrail; z may change along the line."""
    s = length(p); q = np.column_stack([ring(p), ring(np.broadcast_to(z, (len(p),))[:, None])[:, 0]]); n = max(3, round(s[-1]/wide)); a = np.linspace(0, s[-1], n + 1); P = np.stack([np.interp(a, s, q[:, k]) for k in range(3)], 1); r = cw.rng; runs = [[]]
    for i in range(n):
        u, v = P[i], P[i + 1]; m = (u + v)/2
        if where is not None and not where(m):
            if runs[-1]: runs.append([])
            continue
        runs[-1] += [u, v] if not runs[-1] else [v]
        t = unit(v - u); d = unit(np.cross(t, [0, 0, 1.])); c = np.array([.26, .38, .37])*(1 + .05*r.normal()); L = np.linalg.norm(v - u); a0, a1 = u + t*.015, v - t*.015; up = unit(np.cross(d, t)); up = up if up[2] > 0 else -up; strip([a0, a1], [up]*2, [d]*2, ((.02, high), (-.012, .012)), mat='Glass', tone=c)
    for q in runs:
        if len(q) < 2: continue
        q = np.array(q); t = np.gradient(q, axis=0)
        if np.allclose(q[0], q[-1]): t[0] = t[-1] = q[1] - q[-2]
        up = np.tile([0, 0, 1.], (len(q), 1)); d = unit(np.cross(t, up)); c = not np.allclose(q[0], q[-1]); strip(q, up, d, ((high, high + .045), (-.03, .03)), tone=(.30, .31, .31), caps=c); strip(q, up, d, ((-.16, .078), (-.045, .045)), tone=(.22, .22, .22), caps=c)


def glazing(p, z0, z1, wide=1.6, parts=3, tone=GLASS, inside=None, mosaic=.55, kind='bare'):
    """A glass storey with panes of uneven height, as if thrown together."""
    f = face(p, inside); n = max(3, round(f.end/wide)); A = np.linspace(0, f.end, n + 1); Z = np.linspace(z0, z1, parts + 1); r = np.random.default_rng(int(1000*abs(z0)) + n); free = r.random((n, parts + 1)) < mosaic; free[:, 0] = free[:, -1] = False; w = A[1]; col = lambda a: np.clip((a/w).astype(int), 0, n - 1); row = lambda b: np.clip(np.round((b - z0)/(Z[1] - z0)).astype(int), 0, parts)
    dark = np.clip(r.normal(.92, .13, (n, parts)), .55, 1.25)
    for q in range(1, parts):                      # where the line between two panes is left out both are one
        dark[free[:, q], q] = dark[free[:, q], q - 1]
    lt.panes(f, A, Z[:-1], Z[1:], kind=kind, tone=tone, tilt=.0014, bow=.003, even=.03, pick=lambda i, j: dark[i, j]); lt.uprights(f, A[:-1], Z[:-1], Z[1:], .06, .05, .09, tone=BLACK); lt.ledges(f, A, Z, .06, .045, .09, tone=BLACK, skip=lambda a, b: free[col(a), row(b)])
    s = length(p); q = ring(p) - ring(normals(p))*.22; h = np.linspace(z0 - .1, z1 + (.1 if inside is None else 0.), 6); P = np.stack([np.column_stack([q, np.full(len(q), z)]) for z in h])
    if inside is not None: a = s; P[..., 2] = np.minimum(P[..., 2], np.array([top_of(f, x, z0, z1) for x in a])[None])
    lt.sheet(P, np.repeat(lift(ring(normals(p)), 0.)[None], len(P), 0)); return f


def top_of(f, a, z0, z1): h = np.linspace(z0, z1, 200); k = f.inside(np.full(200, a), h) > 0; return h[np.nonzero(k)[0][-1]] if k.any() else z0


def fins(p, z0, z1, dense, gap=.40, size=(.09, .30), seed=5, where=None):
    """Brown upright slats before the glass, thick in some places, none in others. dense(x, y, chance): keep one or not. z1 may change along the line."""
    f = face(p); r = np.random.default_rng(seed); a = np.arange(0, f.end, gap); P, N, _ = f.frame(a, np.zeros(len(a))); n = len(a); k = np.convolve(r.normal(size=n), np.ones(9)/3, 'same'); keep = dense(P, k); t = np.cross(N, [0, 0, 1.]); h = np.asarray(z1(P[:, :2])) if callable(z1) else np.full(n, z1); m = np.nonzero(keep & (h > z0 + .3))[0]
    if not len(m): return
    R = [np.stack([np.column_stack([P[m, :2], z]) + t[m]*x*size[0]/2 + N[m]*y for x, y in ((-1, .06), (1, .06), (1, .06 + size[1]), (-1, .06 + size[1]))], 1) for z in (np.full(len(m), z0), h[m])]; c = np.array(BROWN)*(1 + .16*r.normal(size=len(m)))[:, None]*[1, 1, 1]; cw._bar('Wood', *R, np.repeat(np.repeat(np.clip(c, .01, 1), 4, 0), 4, 0))


def columns(p, z0, z1):
    """Brown posts in loose groups of two to five along the ground floor."""
    f = face(p); r = np.random.default_rng(11); a = 1.; at = []
    while a < f.end - 3:
        n = r.integers(1, 6); at += [a + .62*i for i in range(n)]; a += .62*n + r.uniform(2.4, 5.6)
    a = np.array(at); P, N, _ = f.frame(a, np.zeros(len(a))); t = np.cross(N, [0, 0, 1.]); w = .13; R = [np.stack([np.column_stack([P[:, :2], np.full(len(a), z)]) + t*x*w + N*y*w*1.3 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1) for z in (z0, z1)]; c = np.array(BROWN)*1.1*(1 + .14*r.normal(size=len(a)))[:, None]; cw._bar('Wood', *R, np.repeat(np.repeat(np.clip(c, .01, 1), 4, 0), 4, 0))


def outlines():
    T = shape.smooth(shape.TERRACE, .9); L = shape.smooth([q for q in shape.TERRACE if not (-70.5 < q[0] < -61 and -24 < q[1] < -15)], 1.2); return T, shift(L, 2.7, 20)


def storeys():
    T, B = outlines(); (a0, a1), (t0, t1), (b0, b1), d = LEVELS['band1'], LEVELS['thin'], LEVELS['band2'], drop(T); free = lambda m: not (-70.5 < m[0] < -61 and -23.2 < m[1] < -13)
    g = shift(B, -3.4, 10); glazing(g, .3 - .2, a0 + .05, 1.8, 2, (.11, .16, .20), mosaic=.7); columns(shift(B, -.8, 4), .3, a0 + .02); fins(g, .3, a0 + .02, lambda P, k: k > 1.25, .45, seed=3)
    lid(B, a0 + .06, 'White', np.array(WHITE)*.8, False); edge(B, a0, a1 - a0); paved(B, .2, a1 - .18, 5.); rail(shift(B, -.22, 0), a1 - .06)
    g = shift(T, -2.4, 14); glazing(g, a1 - .25, t0 + .05, 1.55, 3, GLASS); H = shift(T, -.35, 3); lid(H, t0 + .05, 'White', np.array(WHITE)*.8, False); edge(H, t0, t1 - t0); paved(H, .2, t1 - .05, 2.2, 3)
    g = shift(T, -1.15, 6); s, h = length(g), ring((b0 + .05 - drop(g))[:, None])[:, 0]; glazing(g, t1 - .1, b0 + .05, 1.5, 1, (.12, .18, .225), lambda a, z: np.interp(a, s, h) - z, mosaic=0.); fins(g, t1 - .06, lambda q: b0 + .04 - drop(q), lambda P, k: (k > .15) | (np.abs(P[:, 0] + 62) < 5.5) | ((P[:, 0] > 26) & (P[:, 1] < 0)), .40)
    cap(T, b0 + .06 - d, 'White', np.array(WHITE)*.8, False); edge(T, b0 - d, b1 - b0); e = shift(T, -.2, 0); cap(e, b1 - .18 - drop(e), 'Pave', PAVE, True); e = shift(T, -.24, 0); rail(e, b1 - .06 - drop(e), where=free)


def left_block():
    """The storey under the left leg and its white roof edge; it ends in the crescent."""
    T, _ = outlines(); b1, (s0, s1) = LEVELS['band2'][1], LEVELS['slab']; k = (T[:, 0] < -64.) & ((T[:, 0] < -71.5) | (T[:, 1] > 0)); i = np.nonzero(k)[0]; i = np.concatenate([i[i > len(T)//2], i[i <= len(T)//2]]) if (np.diff(i) > 1).any() else i; q = T[i]; p = np.concatenate([q + normals(T)[i]*-(.7 + 1.9*np.clip((4 - q[:, 1:])/15, 0, 1)), [(-67.4, -18.1), (-62., -14.), (-62., 26.)]])
    if np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]) < 0: p = p[::-1]
    u = length(p); a = np.linspace(0, u[-1], round(u[-1]/.8) + 1)[:-1]; p = np.stack([np.interp(a, u, ring(p)[:, k]) for k in (0, 1)], 1)
    g = shift(p, -2.6, 8); glazing(g, b1 - .3, s0 + .05, 1.55, 3, GLASS); lid(p, s0 + .06, 'White', np.array(WHITE)*.8, False); edge(p, s0, s1 - s0); lid(shift(p, -.2, 0), s1 - .25, 'Roof', (.30, .30, .29))
    f = face(shift(p, -1.3, 0)); P = f.line[[int(np.argmin(f.line[:, 0] - .3*f.line[:, 1])), int(np.argmin(f.line[:, 0] + .3*f.line[:, 1]))]]          # two round posts at the far end
    for x, y in P: post(x, y, b1 - .3, s0 + .02)


def post(x, y, z0, z1, r=.3, n=14, mat='White', tone=(.42, .42, .41)):
    a = np.linspace(0, 2*np.pi, n + 1); N = np.stack([np.cos(a), np.sin(a), 0*a], 1); V = np.concatenate([N*r + [x, y, z0], N*r + [x, y, z1]]); i = np.arange(n); cw.lay(mat, V, np.concatenate([N, N]), np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)]), np.column_stack([np.tile(a*r/2.4, 2), np.repeat([0, (z1 - z0)/2.4], n + 1)]), tone)


def pavilion():
    """The top storey between the legs under one leaf-shaped roof."""
    R = shape.smooth(shape.ROOF_EDGE, .9); high = lambda p: shape.roof(p[:, 0], p[:, 1]); g = shift(R, -3.8, 20); f = [None]
    s, q = length(g), ring(g); z = ring(high(g)[:, None])[:, 0]; inside = lambda a, h: np.interp(a, s, z) - .84 - h; glazing(g, LEVELS['band2'][0] - shape.DROP, 28., 1.7, 7, GLASS, inside, mosaic=.18)
    fins(shift(g, .1, 0), 11.2, lambda p: shape.roof(p[:, 0], p[:, 1]) - 1.1, lambda P, k: (k > 1.3) | ((P[:, 0] > 34) & (P[:, 0] < 45) & (P[:, 1] < 0)), .5, (.10, .26), 8)
    P = lift(ring(R), ring(high(R)[:, None])[:, 0]); n = lift(ring(normals(R)), 0.); up = np.tile([0, 0, 1.], (len(P), 1))          # the thick rolled edge with a groove
    lt.band(P, n, up, [(-.7, -1.05), (0., -1.05), (.22, -.95), (.34, -.78), (.34, -.62), (.22, -.60), (.22, -.54), (.40, -.52), (.46, -.34), (.40, -.16), (.24, -.03), (0., .03), (-.7, .03)], 3.6, .012, 'Metal', (.235, .25, .28), .03); lt.band(P, n, up, [(-.68, -1.0), (.12, -1.0), (.12, -.04), (-.68, -.04)], None, 0., 'Dark', (.03, .03, .03), caps=False)
    c = np.array([-6., -2.]); r = np.concatenate([[1.], np.linspace(.985, .0, 46)]); I = shift(R, -.6, 2)          # upper and lower skin in rings to the middle
    for sgn, dz, mat, tone in ((1, 0., 'Metal', (.15, .165, .185)), (-1, -.98, 'Tile', (.12, .12, .125))):
        K = [c + (ring(I) - c)*x for x in (r if sgn > 0 else r[::2])]; N = [np.column_stack([k, shape.roof(k[:, 0], k[:, 1]) + dz]) for k in K]; tuck = np.column_stack([ring(shift(R, -.35, 0)), ring(high(R)[:, None])[:, 0] - .5]); smooth_skin(np.stack([tuck] + N), sgn, mat, tone)          # the first ring dips into the rolled edge
    for x in np.arange(-66, 82, 1.15):              # standing seams from front to back
        y = crossings(I, x)
        for y0, y1 in zip(y[::2], y[1::2]):
            if y1 - y0 < .6: continue
            t = np.linspace(y0 + .1, y1 - .1, max(2, int((y1 - y0)/1.3) + 1)); L = np.column_stack([np.full(len(t), x), t, shape.roof(np.full(len(t), x), t)]); strip(L, np.tile([1., 0, 0], (len(t), 1)), np.tile([0, 0, 1.], (len(t), 1)), ((-.025, .025), (-.06, .09)), mat='Metal', tone=(.14, .15, .17))


def smooth_skin(P, sgn, mat, tone):
    n, m = P.shape[:2]; e = .1; x, y = P[..., 0], P[..., 1]; gx, gy = (shape.roof(x + e, y) - shape.roof(x - e, y))/(2*e), (shape.roof(x, y + e) - shape.roof(x, y - e))/(2*e); N = unit(np.stack([-gx, -gy, np.ones_like(gx)], -1))*sgn; i = (np.arange(n - 1)[:, None]*m + np.arange(m - 1)).ravel(); F = np.concatenate([np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)]); cw.lay(mat, P.reshape(-1, 3), N.reshape(-1, 3), F, P.reshape(-1, 3)[:, :2]/2.4, tone)


def crossings(p, x): q = np.roll(p, -1, 0); k = (p[:, 0] > x) != (q[:, 0] > x); t = (x - p[k, 0])/(q[k, 0] - p[k, 0]); return np.sort(p[k, 1] + t*(q[k, 1] - p[k, 1]))


def deck_line(): return shift(outlines()[1], 9., 30)


def quay():
    """The paved quay, its wall down into the water, a low parapet, and boulders on the side of the bay."""
    D = deck_line(); z = LEVELS['deck']; paved(D, 0., z, 14., 8, .92); n = lift(ring(normals(D)), 0.); up = np.tile([0, 0, 1.], (len(n), 1)); lt.band(lift(ring(D), z), n, up, [(-.6, -3.4), (.0, -3.4), (.0, -.28), (.10, -.26), (.10, .012), (-.6, .012)], 3., .012, 'Pave', (.30, .29, .275), .05); lt.band(lift(ring(D), z), n, up, [(-.55, -3.35), (-.05, -3.35), (-.05, -.03), (-.55, -.03)], None, 0., 'Dark', (.05, .05, .05), caps=False)
    k = (D[:, 1] < -8) & (D[:, 0] > -46); i = np.nonzero(k)[0]; q = shift(D, -.35, 0)[i]; e = normals(D)[i]; lt.band(lift(q, z), lift(e, 0.), np.tile([0, 0, 1.], (len(q), 1)), [(-.22, -.1), (.22, -.1), (.22, .86), (.30, .88), (.30, 1.02), (-.30, 1.02), (-.30, .88), (-.22, .86)], 3.2, .015, 'Pave', (.34, .33, .31), .05)
    rocks(D)


def rocks(D):
    r = np.random.default_rng(77); n = normals(D); w = (D[:, 1] < -6) | (D[:, 0] < -60); i = np.nonzero(w)[0]; w = D[:, 1] - .8*(D[:, 0] + 70) < 60; W = 8.5
    s = np.roll(np.arange(len(D)), 0); ok = lambda j: (D[j, 1] < 8) or (D[j, 0] < -70)
    u = np.linspace(0, 1, 5); prof = lambda t: -.55 - 2.75*t**.85          # the slope under the stones
    P = np.stack([np.column_stack([ring(D) + ring(n)*(W*t + .02), np.full(len(D) + 1, prof(t))]) for t in u]); use = np.array([ok(j % len(D)) for j in range(len(D) + 1)]); runs = np.split(np.arange(len(D) + 1), np.nonzero(np.diff(use.astype(int)))[0] + 1)
    for q in runs:
        if use[q[0]] and len(q) > 1: lt.sheet(P[:, q], (0, 0, 1.), 'Rock', np.array(ROCK)*.45)
    V0, F0 = ball(); m = 0
    for j in np.nonzero(use[:-1])[0]:
        for q in range(10):
            t = (q + r.uniform(-.1, 1.))/10; size = r.uniform(.30, .74)*(1.15 - .25*t); c = np.append(D[j] + n[j]*(W*t + .55) + r.normal(0, .35, 2), prof(max(t, 0)) + size*.30); a = r.uniform(0, 2*np.pi); R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]]); k = V0*(1 + .20*np.sin(V0@r.normal(0, 2.4, 3) + r.uniform(0, 6))[:, None] + .10*np.sin(V0@r.normal(0, 4.5, 3))[:, None]); v = (k*[r.uniform(.9, 1.35), r.uniform(.8, 1.1), r.uniform(.58, .85)]*size)@R.T
            g = np.zeros_like(v); f = np.cross(v[F0[:, 1]] - v[F0[:, 0]], v[F0[:, 2]] - v[F0[:, 0]]); [np.add.at(g, F0[:, q], f) for q in range(3)]; tone = np.array(ROCK)*r.choice([1.25, 1., .8, .6], p=[.4, .35, .15, .1])*[1, 1 + r.normal(0, .03), 1 + r.normal(0, .06)]; wet = np.clip((c[2] + v[:, 2] + 1.9)/1.0, .42, 1.)[:, None]
            f = np.abs(f); s = f.argmax(1); w = v[F0]; uv = np.stack([np.where((s == 0)[:, None], w[..., 1], w[..., 0]), np.where((s == 2)[:, None], w[..., 1], w[..., 2])], -1); cw.lay('Rock', w + c, unit(g)[F0], np.arange(F0.size).reshape(-1, 3), uv.reshape(-1, 2)/1.7 + r.random(2), np.clip(tone*wet, 0, 1)[F0].reshape(-1, 3)); m += 1


def ball():
    """A ball of 80 triangles."""
    g = (1 + 5**.5)/2; v = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]; f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; v = [np.array(x)/np.linalg.norm(x) for x in v]; mid = {}; out = []
    def m(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: q = v[a] + v[b]; v.append(q/np.linalg.norm(q)); mid[k] = len(v) - 1
        return mid[k]
    for a, b, c in f: x, y, z = m(a, b), m(b, c), m(c, a); out += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
    return np.array(v), np.array(out)


def build(): storeys(); left_block(); pavilion(); quay()


def hull():
    from ring import body
    thin = lambda p, n: p[np.linspace(0, len(p), n, endpoint=False).astype(int)]; T, B = outlines(); D = deck_line(); w = ring(np.where((D[:, 1] < 8) | (D[:, 0] < -70), 10., 0.)[:, None])[:-1, 0]
    for _ in range(3): w = np.minimum(w, .5*np.roll(w, 1) + .5*np.roll(w, -1))
    body(thin(D, 70), -3., LEVELS['deck']); body(thin(D + normals(D)*(w[:, None] - .3), 110), -3.7, -1.6); body(thin(B, 70), -3., LEVELS['band1'][1]); body(thin(shift(T, -.1, 12), 80), 5., lambda x, y: LEVELS['band2'][1] - drop(np.stack([x, y], -1))); R = shape.smooth(shape.ROOF_EDGE, .9); body(thin(R, 60), 11., shape.roof)
