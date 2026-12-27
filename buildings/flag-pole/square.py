"""The hill of the square: walls of stone baskets in rows, grey copings with rails, the great stairs with their round foot, the ramp, the entrance houses with lifts and bridges, the white letters."""
import numpy as np
from math import cos, sin, pi, tau, radians
from mathutils.geometry import tessellate_polygon
import shape as S
import mason, letters, carve
import curtain as cw
from curtain import unit, strip, plate, lay

STONE, COPE, PAVE, STEP, WHITE, STEEL, DARK = (1., 1., 1.), (.40, .41, .42), (.92, .91, .89), (.70, .70, .70), (.80, .80, .78), (.42, .43, .44), (.03, .032, .035)
UP = np.array([0, 0, 1.]); quads = mason.quads
letters.GLYPH['Ğ'] = (letters.GLYPH['C'][0], letters.GLYPH['C'][1] + [([(.70, 0), (.70, .44)], 1), ([(.50, .44), (.80, .44)], 0), ([(.28, 1.26), (.36, 1.17), (.46, 1.14), (.56, 1.17), (.64, 1.26)], .35)], [])


def rod(p, q, w=.06, mat='Steel', tone=STEEL, deep=None):
    p, q = np.asarray(p, float), np.asarray(q, float); t = unit(q - p); e = unit(np.cross(t, UP)) if abs(t[2]) < .97 else np.array([1., 0, 0]); n = np.cross(t, e); d = deep or w
    strip([p, q], [e]*2, [n]*2, ((-w/2, w/2), (-d/2, d/2)), mat=mat, tone=tone)


def floor(X, z, mat, tone, size, rim=1.3):
    """A level sheet on any outline. rim: a strip along the edge, so that the shade of the copings and walls on the corners there stays there and does not run over the whole floor."""
    X = np.asarray(X, float); I = X - S.lean_out(X)*rim; n = len(X); F = np.array(tessellate_polygon([[(x, y, 0.) for x, y in I]])) + n; j = np.roll(np.arange(n), -1); k = np.arange(n); A = np.concatenate([X, I]); F = np.concatenate([F, np.stack([k, j, j + n], 1), np.stack([k, j + n, k + n], 1)])
    a, b, c = A[F[:, 0]], A[F[:, 1]], A[F[:, 2]]; w = (b[:, 0] - a[:, 0])*(c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1])*(c[:, 0] - a[:, 0]); F = F[np.abs(w) > 1e-6]
    lay(mat, np.column_stack([A, np.full(2*n, z)]), np.tile(UP, (2*n, 1)), F, A/size, tone)


def tier(line, top, foot, tone=1.):
    """One storey of the hill: rows of baskets, each a hand further out than the one above. The wall goes down to Z0; below `foot` it hides, so there it is plain."""
    X, _ = line; M = S.lean_out(X); n = len(X); j = np.roll(np.arange(n), -1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(X[j] - X, axis=1))]); r = mason.rng
    zs = np.concatenate([np.arange(top, foot - .6, -1.), [S.Z0]]); V, N, F, UV, C, b = [], [], [], [], [], 0
    def add(q, m, uv, c):
        nonlocal b
        V.append(q.reshape(-1, 3)); N.append(np.repeat(m, 4, 0)); F.append(quads(len(q)) + b); UV.append(uv.reshape(-1, 2)); C.append(np.repeat(c, 4, 0)); b += 4*len(q)
    lift = lambda A, z: np.column_stack([A, np.full(n, z)]); d = X[j] - X; nn = np.column_stack([d[:, 1], -d[:, 0], np.zeros(n)]); nn = unit(nn); du = r.random(len(zs))*8
    for i in range(len(zs) - 1):
        z1, z0 = zs[i], zs[i + 1]; o = S.LEAN*i; A = X + M*o; c = tone*(1 + .05*r.normal(size=(n, 1)) + .04*r.normal())*np.ones(3); q = np.stack([lift(A, z0), lift(A[j], z0), lift(A[j], z1), lift(A, z1)], 1)
        u = np.stack([L[:-1], L[1:], L[1:], L[:-1]], 1)/8 + du[i]; h = min(z1 - z0, 1.); k = (i % 4)/4; v = np.array([k, k, k + h/4, k + h/4]) if z1 - z0 < 1.01 else np.array([0, 0, (z1 - z0)/4, (z1 - z0)/4]); add(q, nn, np.stack([u, np.broadcast_to(v, u.shape)], 2), c)
        if i: B = X + M*(o - S.LEAN); q = np.stack([lift(A, z1), lift(A[j], z1), lift(B[j], z1), lift(B, z1)], 1); add(q, np.tile(UP, (n, 1)), np.stack([u, np.broadcast_to([.01, .01, .05, .05], u.shape)], 2), c*.95)
    lay('Wall', np.concatenate(V), np.concatenate(N), np.concatenate(F), np.concatenate(UV), np.clip(np.concatenate(C), 0, 1))


def runs(open_):
    """The stretches of the outline between the open edges, as lists of corners."""
    n = len(open_); i = np.nonzero(open_)[0]
    if not len(i): return [list(range(n)) + [0]]
    return [[(a + 1 + k) % n for k in range((b - a - 1) % n + 1)] for a, b in zip(i, np.roll(i, -1))]


def coping(line, top, rail=True, high=.78, over=.35):
    X, o = line; M = S.lean_out(X)
    for w in runs(o):
        q = np.column_stack([X[w], np.full(len(w), top)]); m = np.column_stack([M[w], np.zeros(len(w))]); strip(q, m, [UP]*len(w), ((-.55, .14), (over - high, over)), mat='Steel', tone=COPE)
        if not rail: continue
        c = q - m*.22; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); k = max(1, round(d[-1]/2.4)); a = d[-1]*(np.arange(k) + .5)/k; p = np.stack([np.interp(a, d, c[:, i]) for i in range(3)], 1)
        for z, t in ((1.02, .06), (.55, .035)): strip(c + UP*(over + z), m, [UP]*len(w), ((-t/2, t/2), (-t/2, t/2)), mat='Steel', tone=STEEL)
        for x in p: rod(x + UP*(over - .04), x + UP*(over + 1.0), .05)


def profile(marks, riser=.152):
    """Flights and landings as one line of steps: (s, z) corners from the top down."""
    out = [marks[0]]
    for (a, x), (b, y) in zip(marks[:-1], marks[1:]):
        if x == y: out.append((b, y)); continue
        n = max(1, round((x - y)/riser)); g, h = (b - a)/n, (x - y)/n
        for i in range(n): out += [(a + i*g, x - (i + 1)*h), (a + (i + 1)*g, x - (i + 1)*h)]
    return [p for i, p in enumerate(out) if not i or p != out[i - 1]]


def stair(ax, marks, half, back=1.2, side='Wall'):
    """A great stair: one closed body with real steps, down to Z0."""
    m = profile([(marks[0][0] + .03, marks[0][1])] + list(marks[1:])); m = [(marks[0][0] - back, marks[0][1] - .015), (m[0][0], marks[0][1] - .015)] + [(x, z + .012) for x, z in m[1:]]; q = lambda s, t, z: np.array([*ax(s, t), z]); r = mason.rng; V, N, F, UV, C, b = [], [], [], [], [], 0; u, v = np.array([*ax.u, 0]), np.array([*ax.v, 0])
    T = [-half, -half + .75, -half + 2.4, half - 2.4, half - .75, half]                                  # strips across: the shade of the walls stays at the sides
    for (s0, z0), (s1, z1) in zip(m[:-1], m[1:]):
        g = UP if abs(z0 - z1) < 1e-9 else u; f = (1.06 if g is UP else .74)*r.uniform(.93, 1.05); w = (s0 + s1)/9.6 + r.random(); h = (s1 - s0 if g is UP else z0 - z1)/4.8
        for t0, t1 in zip(T[:-1], T[1:]): V += [q(s0, t0, z0), q(s1, t0, z1), q(s1, t1, z1), q(s0, t1, z0)]; N += [g]*4; F += (quads(1) + b).tolist(); b += 4; C += [np.array(STEP)*f]*4; UV += [(t0/4.8, w), (t0/4.8, w + h), (t1/4.8, w + h), (t1/4.8, w)]
    e = m[-1][0]; V += [q(e, -half, m[-1][1]), q(e, -half, S.Z0), q(e, half, S.Z0), q(e, half, m[-1][1])]; N += [u]*4; F += (quads(1) + b).tolist(); C += [STEP]*4; UV += [(0, 0)]*4
    V = np.array(V); F = np.array(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); bad = (g*np.array(N)[F[:, 0]]).sum(1) < 0; F[bad] = F[bad][:, ::-1]; lay('Pave', V, N, F, UV, np.clip(C, 0, 1))
    for t, w in ((-half, -v), (half, v)):
        for (s0, z0), (s1, z1) in zip(m[:-1], m[1:]):
            if s1 - s0 > 1e-6: plate([q(s0, t, S.Z0), q(s1, t, S.Z0), q(s1, t, z1), q(s0, t, z0 if abs(z0 - z1) < 1e-9 else z1)], w, side, np.array(STONE)*.9 if side == 'Wall' else STEP, size=8.)
    b_ = m[0][0]; plate([q(b_, -half, S.Z0), q(b_, half, S.Z0), q(b_, half, m[0][1]), q(b_, -half, m[0][1])], -u, 'Pave', STEP)


def handrail(ax, marks, t, high=.95):
    """A tube rail beside each flight, with its posts; it ends in a bow at both ends."""
    q = lambda s, z: np.array([*ax(s, t), z]); v = np.array([*ax.v, 0])
    for (a, x), (b, y) in zip(marks[:-1], marks[1:]):
        if x == y: continue
        p = np.array([q(a - .5, x + .02), q(a - .5, x + high), q(a, x + high), q(b, y + high), q(b + .5, y + high), q(b + .5, y + .02)]); d = np.gradient(p, axis=0); d = unit(d); strip(p, [v]*6, np.cross(d, v), ((-.04, .04), (-.04, .04)), mat='Steel', tone=(.62, .63, .64))
        n = max(1, round((b - a)/3.2)); [rod(q(a + (b - a)*i/n, x + (y - x)*i/n - .1), q(a + (b - a)*i/n, x + (y - x)*i/n + high), .05, tone=(.62, .63, .64)) for i in range(1, n)]; p = np.array([q(a, x + high*.5), q(b, y + high*.5)]); d = unit(p[1] - p[0]); strip(p, [v]*2, [np.cross(d, v)]*2, ((-.025, .025), (-.025, .025)), mat='Steel', tone=(.62, .63, .64))


def fan(ax, s, z1=S.TERRACE + .03, z0=S.GROUND, m=40):
    """The round steps at the foot of a great stair: a flat top as wide as the stair, steps that spread to a circle, straight sides back into the walls."""
    n = round((z1 - z0)/.152); a = np.linspace(-pi/2, pi/2, m + 1); o = np.array([*ax(s), 0]); u, v = np.array([*ax.u, 0]), np.array([*ax.v, 0])
    def rim(k):
        k = k/n; A, B = 7.3 + (16.4 - 7.3)*k, 13.9 + (17.8 - 13.9)*k; p = [o - u*9 - v*B] + [o + u*A*cos(x) + v*B*sin(x) for x in a] + [o - u*9 + v*B]; return np.array(p)
    h = (z1 - z0)/n; T = rim(0); floor(T[:, :2], z1, 'Pave', np.array(STEP)*1.06, 4.8); r = mason.rng
    for i in range(n):
        A, B = rim(i), rim(i + 1); d = np.diff(A, axis=0); g = unit(np.column_stack([d[:, 1], -d[:, 0], 0*d[:, 0]])); lo = z1 - (i + 1)*h if i < n - 1 else S.Z0; l = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))])/4.8; f = r.uniform(.94, 1.05)
        for X, Y, zx, zy, nn, c in ((A, A, lo, z1 - i*h, g, .74), (B, A, z1 - (i + 1)*h, z1 - (i + 1)*h, np.tile(UP, (len(g), 1)), 1.06)):
            if i == n - 1 and c > 1: continue
            Q = np.stack([X[:-1] + UP*zx, X[1:] + UP*zx, Y[1:] + UP*zy, Y[:-1] + UP*zy], 1); w = np.stack([np.stack([l[:-1], l[1:], l[1:], l[:-1]], 1), np.tile([0, 0, .06, .06], (len(g), 1)) + i*.13], 2); lay('Pave', Q.reshape(-1, 3), np.repeat(nn, 4, 0), quads(len(Q)), w.reshape(-1, 2), np.clip(np.array(STEP)*c*f, 0, 1))


def ramp():
    """The way for cars from the ledge up to the deck, between the wall of the deck and the right-hand part of the hill."""
    a, b, c, d = [np.array(p) for p in S.RAMP]; U, D = S.DECK - .02, S.LEDGE + .02; o = lambda p, z: np.array([*p, z]); e = (a - d)/np.linalg.norm(a - d); a, b = a + e*1.2, b + (b - c)/np.linalg.norm(b - c)*1.2; top = [o(a, U + .2), o(d, D), o(c, D), o(b, U + .2)]
    top = [o(d, D), o(c, D), o(b, U), o(a, U)]; n = np.cross(top[1] - top[0], top[3] - top[0]); n = n if n[2] > 0 else -n; m = np.mean(top, 0); t = np.array([0, .10, .3, .7, .90, 1.]); at = lambda x, y: (top[0]*(1 - x) + top[1]*x)*(1 - y) + (top[3]*(1 - x) + top[2]*x)*y
    for x0, x1 in zip(t[:-1], t[1:]):
        for y0, y1 in zip(t[:-1], t[1:]): q = np.array([at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)]); plate(q, n, 'Pave', np.array(PAVE)*.8, uv=q[:, :2]/4.8)
    for i in range(4): p, q = top[i], top[(i + 1) % 4]; w = np.cross(q - p, UP); w = w if w@((p + q)/2 - m) > 0 else -w; plate([o(p[:2], S.Z0), o(q[:2], S.Z0), q, p], w, 'Wall', STONE, size=8.)


def truss(p, q, across, high, cells, w=.16, tone=WHITE, mat='Paint', lid=True):
    """A box of lattice from p to q (middle of its floor): four long bars, frames, and crossed bars on both sides, floor and roof as closed plates."""
    p, q = np.asarray(p, float), np.asarray(q, float); t = q - p; e = np.asarray(across, float); h = np.asarray(high, float); c = lambda x, i, j: p + t*x + e*(i - .5) + h*j
    for i in (0, 1):
        for j in (0, 1): rod(c(0, i, j), c(1, i, j), w*1.3, mat, tone)
        for k in range(cells + 1): rod(c(k/cells, i, 0), c(k/cells, i, 1), w, mat, tone)
        for k in range(cells): rod(c(k/cells, i, 0), c((k + 1)/cells, i, 1), w*.7, mat, tone); rod(c(k/cells, i, 1), c((k + 1)/cells, i, 0), w*.68, mat, tone)
    for k in range(cells + 1): rod(c(k/cells, 0, 1), c(k/cells, 1, 1), w*.92, mat, tone); rod(c(k/cells, 0, 0), c(k/cells, 1, 0), w*.92, mat, tone)        # a little thinner than the posts: no two faces in one plane
    if lid:
        n = unit(h)
        for j, s in ((0, .06), (1, .10)): strip([c(0, .5, j) + n*s - unit(t)*.03, c(1, .5, j) + n*s + unit(t)*.03], [unit(e)]*2, [n]*2, ((-np.linalg.norm(e)/2 + .015, np.linalg.norm(e)/2 - .015), (-.05, .05)), mat=mat, tone=np.array(tone)*(.95 if j else .6))


def house(q, far=27.):
    """An entrance house: blue glass behind white crossed posts, a white roof; at its end a lattice lift tower, from its top a bridge to the deck."""
    q = np.array(q, float); a, b, c, d = q; mid = q.mean(0); A = np.sum(q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]); q = q if A > 0 else q[::-1]; ins = cw.inset(q, .7); top, r = 4.7, mason.rng
    for i in range(4):
        x, y = ins[i], ins[(i + 1) % 4]; L = np.linalg.norm(y - x); n = round(L/2.4); g = np.array([y[1] - x[1], x[0] - y[0], 0]); g = g/np.linalg.norm(g)
        for k in range(n):
            for j in range(4):
                za, zb = S.GROUND + (top - S.GROUND)*j/4, S.GROUND + (top - S.GROUND)*(j + 1)/4; za = S.Z0 if j == 0 else za; X, Y = x + (y - x)*k/n, x + (y - x)*(k + 1)/n; s = r.integers(32); plate([(*X, za), (*Y, za), (*Y, zb), (*X, zb)], unit(g + UP*r.normal(0, .004)), 'Glass', np.ones(3)*r.uniform(.85, 1.05), uv=(np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + [s % 8, s//8])/[8, 4])
            rod((*(X + g[:2]*.03), S.Z0), (*(X + g[:2]*.03), top), .09, 'Steel', DARK)
        for j in (1, 2, 3): z = S.GROUND + (top - S.GROUND)*j/4; rod((*(x + g[:2]*.03), z), (*(y + g[:2]*.03), z), .08, 'Steel', DARK)
        x, y = q[i], q[(i + 1) % 4]; m = max(2, round(L/4.2)); e = (y - x)/m; z = (S.GROUND - .3, top)
        for k in range(m): rod((*(x + e*k), z[0]), (*(x + e*(k + 1)), z[1]), .26, 'Paint', WHITE); rod((*(x + e*(k + 1)), z[0]), (*(x + e*k), z[1]), .255, 'Paint', WHITE)
        for k in range(m): rod((*(x + e*k), S.Z0), (*(x + e*k), z[1]), .30, 'Paint', WHITE)
    cw.slab(cw.inset(q, -.5), top - .02, top + .65, 'Paint', WHITE)
    u, w = (b - a)/np.linalg.norm(b - a), (d - a)/np.linalg.norm(d - a); s = a + u*6.2 - w*2.2; truss((*s, S.Z0), (*s, 18.2), (*(u*3.8), 0), (*(w*3.8), 0), 8, lid=False); s = s + w*1.9
    # inside the tower the shaft of the lift, dark, and the cabin
    strip([(*s, S.Z0), (*s, 17.6)], [(*u, 0)]*2, [(*w, 0)]*2, ((-1.25, 1.25), (-1.25, 1.25)), mat='Glass', tone=(.30, .33, .36)); p = s + u*1.95; truss((*p, 12.35), (*(p + u*far), 12.35), (*(w*3.1), 0), (0, 0, 3.3), 10)
    strip([(*(p + u*.2), 12.45), (*(p + u*(far - .2)), 12.45)], [(*w, 0)]*2, [UP]*2, ((-1.2, 1.2), (.0, 2.9)), mat='Glass', tone=(.28, .30, .33))
    e = p + u*far; strip([(*(e + u*.02), S.DECK - .4), (*(e + u*1.6), S.DECK - .4)], [(*w, 0)]*2, [UP]*2, ((-1.5, 1.5), (0, 1.42)), mat='Pave', tone=STEP); strip([(*(e + u*1.55), S.DECK - .445), (*(e + u*3.2), S.DECK - .445)], [(*w, 0)]*2, [UP]*2, ((-1.46, 1.46), (0, .95)), mat='Pave', tone=STEP)


def backed(edge):
    """The strokes of kit/letters.py lie on a wall and have no back. Here they stand free: each gets a back, a little deeper than the one before, and ends."""
    n = [0]
    def f(q, prof, *r, **k): n[0] = n[0] % 40 + 1; p = [(o, h if h > 0 else h - .003*n[0]) for o, h in prof]; return edge(q, p + p[:1], *r, **{**k, 'ends': True})
    return f


def words():
    """DÖVLƏT BAYRAĞI MEYDANI in white letters, standing before the wall of the deck and following it."""
    X, _ = S.DECK_LINE; i = int(np.argmin(np.hypot(*(X - S.ONE(-4, -S.HALF)).T))); w = np.roll(X, -i - 1, 0); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(w, axis=0), axis=1))]); a1 = d[-1] - 2.6; keep = d > d[-1] - 45; w, d = w[keep], d[keep]; put = carve.put; drawn = letters.edge; own = backed(drawn)
    k = np.ones(3)/3; P = np.stack([np.interp(np.arange(d[0], d[-1] + .5, .5), d, w[:, j]) for j in (0, 1)], 1); D = np.arange(len(P))*.5 + d[0]; T = unit(np.gradient(P, axis=0))
    for text, a, b, z, out in (('DÖVLƏT BAYRAĞI', a1 - 26.5, a1, 8.45, 1.0), ('MEYDANI', a1 - 20.8, a1 - 5.7, 5.85, 1.45)):
        def bent(mat, V, N, F, UV, C):
            V, N = np.asarray(V, float), np.asarray(N, float); x, y, z_ = V[:, 0], V[:, 1], V[:, 2]; p = np.stack([np.interp(x, D, P[:, j]) for j in (0, 1)], 1); t = unit(np.stack([np.interp(x, D, T[:, j]) for j in (0, 1)], 1)); g = np.stack([t[:, 1], -t[:, 0]], 1); q = p + g*(out + y)[:, None]; nx, ny = N[:, 0], N[:, 1]
            m = t*nx[:, None] + g*ny[:, None]; put('Paint', np.column_stack([q[:, 0], -q[:, 1], z_]), np.column_stack([m[:, 0], -m[:, 1], N[:, 2]]), F, UV, C)
        carve.put = bent; letters.edge = own      # these letters stand free of the wall: each stroke gets a back and ends
        try: letters.writing(text, a, b, z, 2.28, 0., out=.30, mat='Paint', tone=(.86, .86, .85))
        finally: carve.put = put; letters.edge = drawn


def build():
    tier(S.DECK_LINE, S.DECK, S.LEDGE, 1.); floor(S.DECK_LINE[0], S.DECK, 'Pave', PAVE, 4.8); coping(S.DECK_LINE, S.DECK); tier(S.LEDGE_LINE, S.LEDGE, S.GROUND, .97); floor(S.LEDGE_LINE[0], S.LEDGE, 'Pave', np.array(PAVE)*.93, 4.8); coping(S.LEDGE_LINE, S.LEDGE)
    for b in S.BLOCK_LINES: tier(b, S.BLOCK, S.GROUND, .98); floor(b[0], S.BLOCK, 'Pave', np.array(PAVE)*.9, 4.8); coping(b, S.BLOCK)
    for k, ax in (('one', S.ONE), ('two', S.TWO)):
        stair(ax, S.FLIGHTS[k], S.HALF + .35); fan(ax, S.FAN[k]); [handrail(ax, S.FLIGHTS[k], t) for t in (-S.HALF + 1.6, -.45, .45, S.HALF - 1.6)]
    stair(S.SIDE, S.FLIGHTS['side'], 9.2); [handrail(S.SIDE, S.FLIGHTS['side'], t) for t in (-8.7, 0., 8.7)]; ramp(); [house(h) for h in S.HOUSES]; words()
    x, y = S.LIFT3; truss((x - 5, y - 2, S.Z0), (x - 5, y - 2, 17.4), (3.8, 0, 0), (0, 3.8, 0), 8, lid=False); truss((x - 1.2, y, 12.35), (x + 24, y, 12.35), (0, 3.1, 0), (0, 0, 3.3), 10); [strip([(x + 24 + p, y, S.DECK - .4 - .045*(h < 1)), (x + 24 + q, y, S.DECK - .4 - .045*(h < 1))], [(0, 1., 0)]*2, [UP]*2, ((-1.5 + .04*(h < 1), 1.5 - .04*(h < 1)), (0, h)), mat='Pave', tone=STEP) for p, q, h in ((-.6, 1.2, 1.42), (1.15, 2.8, .92))]


def hull():
    """Plain bodies for the cars: storeys with upright walls, cut into triangles; stairs, round steps and the ramp as slopes; pole, houses, lifts and bridges."""
    H = mason.hull_prism
    def storey(raw, top, h):
        X, _ = S.smooth(raw, 16.); X = X + S.lean_out(X)*S.LEAN*h/2; F = tessellate_polygon([[(x, y, 0.) for x, y in X]])
        for f in F:
            t = X[list(f)]; a = abs(mason.area([tuple(p) for p in t])); L = max(np.hypot(*(t[i] - t[i - 1])) for i in range(3))
            if 2*a/L > .6: H([tuple(p) for p in t], S.Z0, top)
    storey(S._deck, S.DECK, 9.); storey(S._ledge, S.LEDGE, 12.); [storey(b, S.BLOCK, 8.) for b in S._blocks]
    for k, ax, w in (('one', S.ONE, S.HALF), ('two', S.TWO, S.HALF), ('side', S.SIDE, 9.2)):
        m = S.FLIGHTS[k]
        for (a, x), (b, y) in zip(m[:-1], m[1:]): H([tuple(ax(a, -w)), tuple(ax(b, -w)), tuple(ax(b, w)), tuple(ax(a, w))], S.Z0, [x, y, y, x])
    for k, ax in (('one', S.ONE), ('two', S.TWO)):
        s = S.FAN[k]; an = np.linspace(-pi/2, pi/2, 9); rim = lambda A, B: np.array([ax(s - 9, -B)] + [ax(s + A*cos(x), B*sin(x)) for x in an] + [ax(s - 9, B)]); p, q = rim(7.3, 13.9), rim(16.4, 17.8); n = len(p); j = lambda i: (i + 1) % n
        V = np.concatenate([np.column_stack([q, np.full(n, S.Z0)]), np.column_stack([q, np.full(n, S.GROUND)]), np.column_stack([p, np.full(n, S.TERRACE)])]); mason.hull.append((V, np.array([[0, i + 1, i] for i in range(1, n - 1)] + [[2*n, 2*n + i, 2*n + i + 1] for i in range(1, n - 1)] + [f for o in (0, n) for i in range(n) for f in ([o + i, o + j(i), o + n + j(i)], [o + i, o + n + j(i), o + n + i])])))
    H([tuple(p) for p in S.RAMP], S.Z0, [S.DECK, S.DECK, S.LEDGE, S.LEDGE]); x, y = S.POLE; ring = lambda r, n: [(x + r*cos(tau*(i + .5)/n), y + r*sin(tau*(i + .5)/n)) for i in range(n)]
    from pole import WIDE, TOP
    k = radians(S.FACES['himn']); c = 1/cos(pi/8); oct_ = lambda r: np.array([(x + r*c*cos(k + pi/8 + i*pi/4), y + r*c*sin(k + pi/8 + i*pi/4)) for i in range(8)]); p, q, n = oct_(TOP), oct_(WIDE), 8; V = np.concatenate([np.column_stack([q, np.full(n, S.Z0)]), np.column_stack([q, np.full(n, S.DECK)]), np.column_stack([p, np.full(n, S.PLINTH)])]); j = lambda i: (i + 1) % n
    mason.hull.append((V, np.array([[0, i + 1, i] for i in range(1, n - 1)] + [[2*n, 2*n + i, 2*n + i + 1] for i in range(1, n - 1)] + [f for o in (0, n) for i in range(n) for f in ([o + i, o + j(i), o + n + j(i)], [o + i, o + n + j(i), o + n + i])])))
    H(ring(2.95, 10), S.PLINTH - 1, S.PLINTH + 95); H(ring(2.0, 8), S.PLINTH + 94, S.PLINTH + 193)
    for h in S.HOUSES:
        q = np.array(h, float); H([tuple(p) for p in q], S.Z0, 5.2); a, b, _, d = q; u, w = (b - a)/np.linalg.norm(b - a), (d - a)/np.linalg.norm(d - a); s = a + u*6.2 - w*.3; H([tuple(s + u*i*1.95 + w*k_*1.95) for i, k_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], S.Z0, 18.2); p = s + u*1.95; H([tuple(p + w*1.6), tuple(p - w*1.6), tuple(p + u*27 - w*1.6), tuple(p + u*27 + w*1.6)], 12.2, 15.8)
    x, y = S.LIFT3; mason.hull_box(x - 7, x - 3, y - 2, y + 2, S.Z0, 17.4); mason.hull_box(x - 3, x + 24, y - 1.6, y + 1.6, 12.2, 15.8)
