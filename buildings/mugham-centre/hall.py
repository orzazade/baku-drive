"""The International Mugham Centre in Baku: two ovals clad with clay-red panels, a glass hall between them, seven white pegs before the door."""
import numpy as np
from math import pi, tau, sin, cos, atan2, hypot
import mason as m, cladding as cl, ring, bodies
from curtain import lay, unit
from shape import *

dice = np.random.default_rng(2008); cl.reseed(2008)
CLAY = np.array([.545, .248, .130]); DARK = np.array([.040, .042, .040]); BROWN = np.array([.115, .060, .034]); METAL = np.array([.42, .43, .41]); SLOPE = np.array([.20, .235, .235]); WHITE = np.array([.80, .80, .78]); ALU = np.array([.52, .53, .53]); SLAB = np.array([.215, .225, .220]); BRONZE = np.array([.105, .108, .104])
DEEP = -3.

# --- small tools ----------------------------------------------------------------------------------------------------------------------------
def hexa(C, mat, tone, skip=()):
    """Closed boxes from their corners (n, 8, 3): four below against the clock, four above."""
    C = np.asarray(C, float).reshape(-1, 8, 3); f = [q for i, q in enumerate(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))) if i not in skip]; Q = C[:, f]; mid = C.mean(1)[:, None]
    g = unit(np.cross(Q[:, :, 2] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 1])); g = np.where(((Q.mean(2) - mid)*g).sum(-1, keepdims=True) < 0, -g, g); T = np.broadcast_to(np.asarray(tone, float), (len(C), 3)) if np.ndim(tone) < 2 else np.asarray(tone)
    k = Q.shape[1]; lay(mat, Q.reshape(-1, 3), np.repeat(g.reshape(-1, 3), 4, 0), m.quads(len(C)*k), np.zeros((len(C)*k*4, 2)), np.repeat(T, 4*k, 0))

def beam(P, Q, side, up, mat, tone):
    """Boxes from P to Q; side and up: half its width and its height as directions, (n, 3) or one."""
    P, Q, s, u = (np.broadcast_to(np.asarray(x, float), np.broadcast_shapes(np.shape(np.atleast_2d(P)), np.shape(np.atleast_2d(x)))) for x in (P, Q, side, up))
    hexa(np.stack([P - s, Q - s, Q + s, P + s, P - s + u, Q - s + u, Q + s + u, P + s + u], 1), mat, tone)

def upright(x0, x1, y0, y1, z0, z1, mat, tone): hexa([[(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]], mat, tone)

def sheet(G, mat, tone, way, keep=None):
    """A smooth surface from a grid of points (i, j, 3); way: a direction it roughly looks to."""
    G = np.asarray(G, float); a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); N = unit(np.cross(a, b)); N = np.where((N*np.asarray(way, float)).sum(-1, keepdims=True) < 0, -N, N); i, j = np.meshgrid(np.arange(G.shape[0] - 1), np.arange(G.shape[1] - 1), indexing='ij'); i, j = i.ravel(), j.ravel()
    if keep is not None: q = keep[i, j]; i, j = i[q], j[q]
    w = G.shape[1]; a = i*w + j; F = np.concatenate([np.stack([a, a + w, a + w + 1], 1), np.stack([a, a + w + 1, a + 1], 1)]); used = np.unique(F); new = np.zeros(G.shape[0]*w, int); new[used] = np.arange(len(used)); V = G.reshape(-1, 3)[used]
    lay(mat, V, N.reshape(-1, 3)[used], new[F], V[:, :2]/2.2, np.broadcast_to(np.asarray(tone, float), G.shape).reshape(-1, 3)[used])

def lathe(x, y, prof, mat, tone, n=24):
    """A round body from (radius, height) pairs, foot to top; soft round, hard along the height."""
    a = tau*np.arange(n + 1)/n; c = np.stack([np.cos(a), np.sin(a)], 1); r = np.array(prof, float); V, N = [], []
    for (r0, z0), (r1, z1) in zip(r[:-1], r[1:]):
        l = hypot(r1 - r0, z1 - z0); nr, nz = (z1 - z0)/l, (r0 - r1)/l
        for q, z in ((r0, z0), (r1, z1)): V.append(np.column_stack([x + c[:, 0]*q, y + c[:, 1]*q, np.full(n + 1, z)])); N.append(np.column_stack([c*nr, np.full(n + 1, nz)]))
    k = len(r) - 1; f = m.grid_faces(n + 1, 2); lay(mat, np.concatenate(V), np.concatenate(N), np.concatenate([f + 2*(n + 1)*i for i in range(k)]), np.zeros((2*k*(n + 1), 2)), tone)
    for (q, z), s in ((r[0], -1), (r[-1], 1)): lay(mat, np.column_stack([x + c[:-1, 0]*q, y + c[:-1, 1]*q, np.full(n, z)]), np.tile([0, 0, float(s)], (n, 1)), [[0, i, i + 1] for i in range(1, n - 1)], np.zeros((n, 2)), tone)

def panes(Q, cell, tone=(1., 1., 1.)):
    """Glass: quads (n, 4, 3), low left, low right, high right, high left; cell: which of the 32 painted rooms."""
    Q = np.asarray(Q, float).reshape(-1, 4, 3); cell = np.asarray(cell); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); u, v = cell % 8, 3 - cell//8; e = .004
    UV = np.stack([np.stack([(u + a)/8, (v + b)/4], -1) for a, b in ((e, e), (1 - e, e), (1 - e, 1 - e), (e, 1 - e))], 1); T = np.broadcast_to(np.asarray(tone, float), (len(Q), 3))*(1 + dice.normal(0, .035, (len(Q), 1)))
    lay('HeroGlass', Q.reshape(-1, 3), np.repeat(g, 4, 0), m.quads(len(Q)), UV.reshape(-1, 2), np.clip(np.repeat(T, 4, 0), 0, 1))


# --- the two ovals --------------------------------------------------------------------------------------------------------------------------
def windows():
    """What each field of the great oval is: 1 glass, 2 louvre. Read from the photographs from -13 to 25; the side to the sea is a guess in the same manner."""
    K = np.zeros((8, 102), int); on = lambda rows, a, b, v=1: [K.__setitem__((r, np.arange(a, b + 1) % 102), v) for r in rows]
    on((1,), -8, -2); on((1,), 4, 24); on((3, 4), 0, 2); on((4,), -8, -7); on((3,), -9, -5); on((3, 4), 7, 10); on((3, 4), 16, 19); on((3,), 11, 15); on((4,), 24, 25)
    on((6,), -6, -5, 2); [on((6,), c, c, 2) for c in (3, 9, 17, 22)]; on((6,), -4, -2); on((6,), 5, 5); on((6,), 12, 14); on((6,), 20, 20)
    for r, c in ((7, -10), (6, -11), (5, -13), (4, -14), (3, -14), (2, -13), (1, -13), (0, -13)): on((r,), -31, c)          # the glass end beside the hall
    on((1,), 30, 44); on((3, 4), 29, 32); on((3,), 33, 38); on((3, 4), 39, 41); on((6,), 28, 28); on((6,), 34, 36); on((6,), 43, 43); on((6,), 31, 31, 2); on((6,), 40, 40, 2)
    on((1,), 50, 62); on((3, 4), 47, 50); on((3, 4), 56, 59); on((3,), 60, 64); on((6,), 48, 49); on((6,), 55, 55); on((6,), 61, 63); on((6,), 52, 52, 2); on((6,), 66, 66, 2); return K

DOOR = (1.02, 1.84)
def small_windows():
    K = np.zeros((4, 59), int); on = lambda rows, a, b, v=1: [K.__setitem__((r, np.arange(a, b + 1) % 59), v) for r in rows]
    on((1, 2), -4, -3); on((1, 2), 7, 9); on((1, 2), -12, -10); on((1,), -20, -17); on((2,), -25, -24); on((2,), 30, 33); on((1, 2), 24, 25); return K

def clad(o, K, rows, door=None):
    """Panels, panes and louvres of one oval over a dark wall that closes the joints."""
    N = o.N; C = np.arange(N + 1); back = np.stack([o.at(C, z, -.028) for z in (DEEP, 0., *row(np.arange(rows + 1)))], 0); out = o.out(C)
    for q0, q1 in zip(back[:-1], back[1:]):                                       # flat fields, so no panel dips under
        Q = np.stack([q0[:-1], q0[1:], q1[1:], q1[:-1]], 1); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); lay('HeroDark', Q.reshape(-1, 3), np.repeat(g, 4, 0), m.quads(N), np.zeros((4*N, 2)), DARK)
    field = lambda r, c, d=0.: np.stack([o.at(c, row(r), d), o.at(c + 1, row(r), d), o.at(c + 1, row(r + 1), d), o.at(c, row(r + 1), d)], -2); P, T = [], []
    for r in range(rows):
        for c in np.nonzero(K[r] == 0)[0]:
            t = CLAY*(1 + dice.normal(0, .035))*np.array([1, 1 + dice.normal(0, .015), 1 + dice.normal(0, .02)])
            if door and r < 2 and c in (0, 1, 2): continue
            P.append(field(r, c)); T.append(t)
    if door:                                                                      # the panels round the small door
        a, e = door; z0, z1 = row(0), row(2); top = 2.24; cell = lambda c0, c1, y0, y1: np.stack([o.at(np.array(c0), y0), o.at(np.array(c1), y0), o.at(np.array(c1), y1), o.at(np.array(c0), y1)], 0)
        for q in (cell(0., 1., row(0), row(1)), cell(0., 1., row(1), row(2)), cell(2., 3., row(0), row(1)), cell(2., 3., row(1), row(2)), cell(1., 2., top, row(2)), cell(e, 2., row(0), row(1)), cell(e, 2., row(1), top)): P.append(q); T.append(CLAY*(1 + dice.normal(0, .03)))
    cl.plates(P, np.array(T), 'HeroStone', gap=.016, bevel=.004, thick=.032)
    r, c = np.nonzero(K == 1); q = field(r, c, -.008); g = .010; mid = q.mean(1, keepdims=True); q = mid + (q - mid)*(1 - 2*g/1.25)
    same = lambda dr, dc: K[np.clip(r + dr, 0, rows - 1), (c + dc) % N] == 1; h = (c*7 + r*3) % 10; k = np.where(h < 3, h, 8 + (c*3 + r) % 7)          # rooms; a pillar shows every few panes, the edge of a floor where glass goes on above
    k = np.where(same(1, 0) & (r > 0) & (r % 3 == 0), 16 + (c % 8), k); k = np.where((c % 3 == 1) & (k < 16), 9 + (c//3) % 4, k); panes(q, k)
    for rr, cc in zip(*np.nonzero(K == 2)):                                       # louvres: slats that lean out
        A, B, Cc, D = field(rr, cc, -.024); n = unit(np.cross(B - A, D - A)); u = unit(B - A); s = np.linspace(.05, .95, 15)[:, None]; L0, L1 = A + (D - A)*s + u*.03, B + (Cc - B)*s - u*.03; up = unit(D - A)
        beam(L0 + n*.016, L1 + n*.016, n*.022, up*.032 - n*.014, 'HeroPaint', BROWN)
        for X, Y in ((A, D), (B, Cc)): x = X + u*(.018 if X is A else -.018); beam([x + n*.012], [x + (Y - X) + n*.012], u*.014, n*.022, 'HeroPaint', BROWN*.8)

def foot_line(o):
    """A narrow dark plinth."""
    C = np.arange(0, o.N, .5); S = np.stack([o.at(C, z, d) for d, z in ((-.10, DEEP), (.010, DEEP), (.010, .30), (-.10, .30))], 1); ring.loft(S, 'HeroDark', np.array([.10, .10, .095]), True)

def coping(o, tone):
    C = np.arange(0, o.N, .5); T = o.at(C, o.flat); n = o.out(C); S = np.stack([T + n*d + [0, 0, z] for d, z in ((-.30, -.09), (.022, -.05), (.022, .035), (-.30, .055))], 1); ring.loft(S, 'HeroRoof', tone, True)

def tops():
    """Roofs: a sloping margin, the domes with their seams, plant boxes."""
    for o, mid, f, z1, dome in ((BIG, MID, dome_foot, DOME[0], big_dome), (SMALL, SMID, None, 5.42, small_dome)):
        coping(o, METAL*.62); C = np.arange(0, o.N + .01, .5); R = o.at(C, o.flat, -.16); d = R[:, :2] - mid; A = np.arctan2(d[:, 1], d[:, 0])
        if f is None: w = np.radians(155.7 - 180); r = 1/np.hypot(np.cos(A - w)/9.4, np.sin(A - w)/7.2)
        else: r = f(A)
        F = np.column_stack([mid[0] + r*np.cos(A), mid[1] + r*np.sin(A), np.full(len(A), z1 - .02)]); t = np.linspace(0, 1, 7)[:, None, None]; G = R[None]*(1 - t) + F[None]*t; G[0, :, 2] -= .03
        steep = np.clip((z1 - R[:, 2])/1.2, 0, 1)[None, :, None]; sheet(G, 'HeroRoof', METAL*.62*(1 - steep) + SLOPE*steep, (0, 0, 1.))
        k = np.r_[np.linspace(0, .9, 13), .95, 1.][:, None]; x, y = mid[0] + k*r*np.cos(A), mid[1] + k*r*np.sin(A); z = dome(x, y)[1]; sheet(np.stack([x, y, z + .10], -1), 'HeroRoof', METAL, (0, 0, 1.))
        S = np.stack([np.column_stack([mid[0] + (r + q)*np.cos(A), mid[1] + (r + q)*np.sin(A), np.full(len(A), z1 + h)])[:-1] for q, h in ((-.10, -.10), (.07, -.10), (.07, .115), (-.10, .125))], 1); ring.loft(S, 'HeroRoof', METAL*.8, True)
        # seams of the metal sheets
        w = np.radians(18.); a, b = np.array([cos(w), sin(w)]), np.array([-sin(w), cos(w)])
        for v in np.arange(-24, 24, .62):
            s = np.linspace(-24, 24, 193); q = mid + s[:, None]*a + v*b; on = dome(q[:, 0], q[:, 1])[0] < .985
            if on.sum() < 6: continue
            q = q[on]; q = q[np.unique(np.r_[np.arange(0, len(q), 4), len(q) - 1])]; z = dome(q[:, 0], q[:, 1])[1] + .10; L = np.stack([np.column_stack([q + b*e, z + h]) for e, h in ((-.018, -.03), (.018, -.03), (.014, .045), (-.014, .045))], 1); ring.loft(L, 'HeroRoof', METAL*.86, caps=True)
    for x, y, r, z in ((-11.3, 14.4, .80, 9.05), (-31.0, 10.2, .68, 10.4), (-32.4, 8.5, .68, 10.35), (-34.7, -2.1, .68, 10.4)):
        a = tau*(np.arange(8) + .5)/8; S = np.stack([np.column_stack([x + q*np.cos(a), y + q*np.sin(a), np.full(8, h)]) for q, h in ((r, z - .7), (r, z + 1.05), (r + .06, z + 1.06), (r + .06, z + 1.18), (r*.6, z + 1.26))], 0); ring.loft(S, 'HeroPaint', WHITE*.86)


# --- the glass hall -------------------------------------------------------------------------------------------------------------------------
def inside(p, q):
    """Points q (n, 2) inside the outline p."""
    x, y = q.T; c = np.zeros(len(q), bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)): h = (y0 > y) != (y1 > y); c ^= h & (x < (x1 - x0)*(y - y0)/np.where(y1 == y0, 1e-9, y1 - y0) + x0)
    return c

def glass_hall():
    runs = []                                                                     # a wall that crosses the fold of the roof is laid in two
    for i, j in WALLS:
        a, b = HALL[i], HALL[j]; k = (BREAK - a[1])/(b[1] - a[1]); w = a + (b - a)*k; runs += [(i, j, a, w), (i, j, w, b)] if .02 < k < .98 else [(i, j, a, b)]
    for part, (i, j, a, b) in enumerate(runs):
        l = hypot(*(b - a)); n = max(1, round(l/1.27)); t = np.linspace(0, 1, n + 1); X = a + (b - a)*t[:, None]; o = np.array([(b - a)[1], -(b - a)[0]])/l; u = (b - a)/l; H = roof(X[:, 0], X[:, 1]) - .06; rows = 4; z0 = .06
        P = lambda k, r, d=0.: np.concatenate([X[k] + o*d, (z0 + (H[k] - z0)*r/rows)[..., None]], -1); k, r = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(rows), indexing='ij')]
        B = np.stack([np.concatenate([X[0] - o*.02, [DEEP]]), np.concatenate([X[-1] - o*.02, [DEEP]]), np.concatenate([X[-1] - o*.02, [H[-1] + .05]]), np.concatenate([X[0] - o*.02, [H[0] + .05]])]); lay('HeroDark', B, np.tile([*o, 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), DARK*.7)
        door = (k*0 + 1 == 0)
        if (i, j) == (0, 1): door = (X[k + 1, 0] < -1.9) & (X[k, 0] < -1.4) & (r < 2)
        q = np.stack([P(k, r), P(k + 1, r), P(k + 1, r + 1), P(k, r + 1)], 1)[~door]; mid = q.mean(1, keepdims=True); q = mid + (q - mid)*(1 - .030/1.3); kk, rr = k[~door], r[~door]
        cell = np.where(rr == 3, np.where(kk % 3 == 0, 28, 26 + 3*(kk % 2)), np.where(rr == 2, np.where(kk % 3 == 0, 24, 25), np.where(kk % 3 == 0, 24, np.where((rr == 0) & (kk % 5 == 2), 30, np.where((rr == 1) & (kk % 4 == 1), 31, (kk*5 + rr) % 3))))); panes(q, cell)
        upright_(a, o, u, H[0]); upright_(b, o, -u, H[-1])
        lay_plinth(X[0] + u*.004, X[-1] - u*.004, o, .055 + .003*part)
    upright(20.15, 21.35, 16.35, 17.56, DEEP, 5.27, 'HeroDark', DARK*.7)          # closes the slit between the glass and the leaning small oval
    # the roof: a thin metal plate in two parts, level and sloping to the sea, with seams
    def cut(p, s):
        out = []
        for q, w in zip(p, np.roll(p, -1, 0)):
            if s*(q[1] - BREAK) >= 0: out.append(q)
            if (q[1] - BREAK)*(w[1] - BREAK) < 0: out.append(q + (w - q)*(BREAK - q[1])/(w[1] - q[1]))
        return np.array(out)
    c = HALL.mean(0); wide = []
    for i, p in enumerate(HALL):
        e0, e1 = p - HALL[i - 1], HALL[(i + 1) % len(HALL)] - p; n0, n1 = (np.array([e[1], -e[0]])/hypot(*e) for e in (e0, e1)); v = n0 + n1; wide.append(p + v/max(v@n1, .35)*.06)
    for s in (1, -1): q = cut(np.array(wide), s); z = roof(q[:, 0], q[:, 1]); bodies.prism(q, z - .04, z + .12, 'HeroRoof', METAL*.66, below=True)
    d = np.array([.392, -.920]); e = np.array([.920, .392]); p = np.array(wide)
    for v in np.arange(-20, 40, .62):
        s = np.arange(-40, 60, .25); q = np.array([-5., 25.]) + s[:, None]*d + v*e; on = inside(p, q) & inside(p, q + e*.05) & inside(p, q - e*.05)
        for x, w in ((BIG, 5.6), (SMALL, 5.4)): L = x.at(np.arange(0, x.N, .5), w if x is BIG else 5.32, .15)[:, :2]; on &= ~inside(L, q)
        cutp = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for a, b in zip(cutp[::2], cutp[1::2]):
            if b - a < 5: continue
            for A, B in ((max(a, 0), b - 1),):
                ends = [q[A], *([q[A] + (q[B] - q[A])*(BREAK - q[A][1])/(q[B][1] - q[A][1])] if (q[A][1] - BREAK)*(q[B][1] - BREAK) < 0 else []), q[B]]
                for x, y in zip(ends[:-1], ends[1:]): z = [float(roof(*x)) if x[1] > BREAK - 1e-6 else TOP + (x[1] - BREAK)*(TOP - END)/(BREAK + 26.4), TOP if y[1] >= BREAK - 1e-6 else TOP + (y[1] - BREAK)*(TOP - END)/(BREAK + 26.4)]; beam([[*x, z[0] + .10]], [[*y, z[1] + .10]], [*(e*.016), 0], [0, 0, .06], 'HeroRoof', METAL*.60)
    portal()

def upright_(p, o, u, h):
    """The dark post at the end of a glass wall."""
    q = p + u*.035 - o*.012; hexa([[(*(q - u*.035 - o*.04), DEEP), (*(q + u*.035 - o*.04), DEEP), (*(q + u*.035 + o*.03), DEEP), (*(q - u*.035 + o*.03), DEEP), (*(q - u*.035 - o*.04), h + .03), (*(q + u*.035 - o*.04), h + .03), (*(q + u*.035 + o*.03), h + .03), (*(q - u*.035 + o*.03), h + .03)]], 'HeroPaint', DARK*1.6)
def lay_plinth(a, b, o, h): hexa([[(*(a - o*.05), DEEP), (*(b - o*.05), DEEP), (*(b + o*.045), DEEP), (*(a + o*.045), DEEP), (*(a - o*.05), h), (*(b - o*.05), h), (*(b + o*.045), h), (*(a + o*.045), h)]], 'HeroDark', ALU*.5)

def portal():
    """The metal box of the front door, 1.8 m before the glass."""
    x0, x1, y0, y1, h = -5.0, -2.0, 24.9, 27.0, 2.86
    upright(x0, x0 + .16, y0, y1, DEEP, h, 'HeroPaint', ALU); upright(x1 - .16, x1, y0, y1, DEEP, h, 'HeroPaint', ALU); upright(x0 + .16, x1 - .16, y0, y1, h - .30, h - .004, 'HeroPaint', ALU); upright(x0 + .16, x1 - .16, y0, y1 - .10, DEEP, .03, 'HeroDark', ALU*.6)
    X = np.linspace(x1 - .16, x0 + .16, 5); y = y1 - .16; upright(x0 + .16, x1 - .16, y0 + .3, y - .02, .03, h - .30, 'HeroDark', DARK)
    Q = [[(a - .03, y, .07), (b + .03, y, .07), (b + .03, y, h - .34), (a - .03, y, h - .34)] for a, b in zip(X[:-1], X[1:])]; panes(Q, [31, 26, 25, 31])
    for x in X[1:-1]: upright(x - .025, x + .025, y - .03, y + .02, .03, h - .30, 'HeroPaint', ALU*.9)

# --- before the door ------------------------------------------------------------------------------------------------------------------------
def pegs():
    for i, (x, y) in enumerate(PEGS):
        z = np.r_[np.arange(0, 11.0, 1.86), 11.14]; r = lambda h: .345 - .075*h/11.14; prof = [(r(0), DEEP)]
        for a, b in zip(z[:-1], z[1:]): prof += [(r(a) if a else r(0), a + .008*(a > 0)), (r(b), b - .008)] + ([(r(b) - .010, b - .006), (r(b) - .010, b + .006)] if b < 11 else [])
        prof += [(.335, 11.135), (.335, 11.235), (.272, 11.24), (.30, 11.36), (.435, PEG_TOP - .02), (.435, PEG_TOP)]; lathe(x, y, prof, 'HeroPaint', WHITE, 28)
        o = np.array([x, y]) - HUB; o /= hypot(*o); s = np.array([-o[1], o[0]]); c = np.array([x, y]) + o*1.12; w, z0, z1 = .40, .42, 3.32; f, b = c + o*.035, c - o*.035
        hexa([[(*(b - s*w), z0), (*(b + s*w), z0), (*(f + s*w), z0), (*(f - s*w), z0), (*(b - s*w), z1), (*(b + s*w), z1), (*(f + s*w), z1), (*(f - s*w), z1)]], 'HeroStep', SLAB)
        p = np.array([x, y]); T = []
        for h in (.95, 2.75):
            for e in (-1, 1): T += [((*(p + o*.25 + s*e*.10), h), (*(b + s*e*.22), h)), ((*(p + o*.25 + s*e*.10), h - .42), (*(b + s*e*.22), h - .02))]
        ring.tubes([t[0] for t in T], [t[1] for t in T], .022, 'HeroPaint', WHITE*.95, 6)
        relief(f, s, o, i)

def relief(f, s, o, k):
    """A figure in metal on the slab: five pegs above, curved bodies in the middle, strings that fall to the foot. Seven of them, none alike, none a copy."""
    r = np.random.default_rng(70 + k); nu, nz = 47, 150; U, Z = np.meshgrid(np.linspace(-.34, .34, nu), np.linspace(.62, 3.14, nz), indexing='ij'); H = np.zeros_like(U); lean = r.uniform(-.06, .06); q = U - lean*np.sin((Z - .6)*1.3)
    def add(d, high, soft=.022): nonlocal H; h = high*np.clip(-d/soft, 0, 1)**.6; H = np.maximum(H, h)
    for j in range(5): x = (j - 2)*.075; add(np.hypot(q - x, (Z - 2.98 - .02*(j % 2))*.55) - .026, .045); add(np.maximum(np.abs(q - x*.8) - .008, np.abs(Z - 2.86) - .09), .025, .008)
    z = 2.72
    for j in range(5):                                                            # crescents one under the other, open to the foot
        R = r.uniform(.17, .29) if j else .27; w = r.uniform(.030, .055); cx = r.uniform(-.05, .05); cz = z - R*.62; a = np.arctan2(Z - cz, q - cx); rr = np.hypot(q - cx, (Z - cz)*1.25); wide = w*np.clip(np.sin(np.clip(a, 0, pi))*1.25, 0, 1); add(np.where(a > .12, np.abs(rr - R) - wide, 1.), .060 - .006*j)
        for e in (-1, 1): add(np.hypot(q - cx - e*R*.62, (Z - cz - .02)*1.2) - .045, .050)
        z -= r.uniform(.22, .30)
    add(np.maximum(np.abs(q) - .055 - .02*np.sin(Z*7 + k), np.abs(Z - 1.62) - .52), .042)
    for j in range(7): x = (j - 3)*.045*(1 + (1.65 - Z)*.9); add(np.where((Z < 1.62) & (Z > .74 + .035*abs(j - 3)), np.abs(q - x) - .016, 1.), .034 + .006*(j % 2), .014)
    H += (H > .004)*.005*np.sin(Z*31 + q*40 + k); P = lambda d: f[None, None] + s*U[..., None] + o*d[..., None]; G = np.concatenate([P(H - .004), Z[..., None]], -1); on = H > .002; keep = on[:-1, :-1] | on[1:, :-1] | on[:-1, 1:] | on[1:, 1:]; full = np.zeros_like(on); full[:-1, :-1] = keep
    sheet(G, 'HeroStep', BRONZE*(1 + 2.2*np.clip(H, 0, .06)[..., None]/.06*.45), (*o, 0.), full)

def letters():
    """BEYNƏLXALQ MUĞAM MƏRKƏZİ, white letters on a white beam."""
    import bpy
    from mathutils import Matrix
    a, b = np.array(LETTERS[0]), np.array(LETTERS[1]); u = (b - a)/hypot(*(b - a)); o = np.array([u[1], -u[0]]); L = hypot(*(b - a)); font = bpy.data.fonts.load('<builtin>') if '<builtin>' in bpy.data.fonts else None
    for text, z0, z1 in (('BEYNƏLXALQ', 2.12, 2.82), ('MUĞAM', .86, 2.06), ('MƏRKƏZİ', .10, .80)):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.resolution_u = 3; cu.offset = .018; cu.space_character = 1.12; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); me = ob.to_mesh(); V = np.array([v.co for v in me.vertices]); T = [tuple(p.vertices) for p in me.polygons]
        lo, hi = V.min(0), V.max(0); X = (V[:, 0] - lo[0])/(hi[0] - lo[0])*L*.985 + .03; Y = z0 + (V[:, 1] - lo[1])/(hi[1] - lo[1])*(z1 - z0); F = np.array([(t[0], t[i], t[i + 1]) for t in T for i in range(1, len(t) - 1)]); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = {}
        for e in E.tolist(): key.setdefault(tuple(sorted(e)), []).append(e)
        rim = [v[0] for v in key.values() if len(v) == 1]; at = lambda d: np.column_stack([a + u*X[:, None] + o*d, Y]); A, B = at(.08), at(-.08); n = np.array([*o, 0]); lay('HeroPaint', A, np.tile(n, (len(A), 1)), F, np.zeros((len(A), 2)), WHITE); lay('HeroPaint', B, np.tile(-n, (len(B), 1)), F, np.zeros((len(B), 2)), WHITE)
        c = np.array([V[list(e)] for e in rim]); S, N = [], []
        area = {tuple(sorted(e)): f for f in F.tolist() for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
        for i, j in rim: S.append([B[i], B[j], A[j], A[i]]); g = np.cross(B[j] - B[i], A[i] - B[i]); g /= max(np.linalg.norm(g), 1e-9); w = area[tuple(sorted((i, j)))]; away = (A[i] + A[j])/2 - A[w].mean(0); N.append(g if g@away > 0 else -g)
        lay('HeroPaint', np.array(S).reshape(-1, 3), np.repeat(np.array(N), 4, 0), m.quads(len(S)), np.zeros((4*len(S), 2)), WHITE*.96); ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    p, q = a - u*.05, b + u*.05; hexa([[(*(p - o*.12), DEEP), (*(q - o*.12), DEEP), (*(q + o*.12), DEEP), (*(p + o*.12), DEEP), (*(p - o*.12), .09), (*(q - o*.12), .09), (*(q + o*.12), .09), (*(p + o*.12), .09)]], 'HeroPaint', WHITE*.9)
    for z in (.835, 2.09): beam([[*p, z - .022]], [[*q, z - .022]], [*(o*.03), 0], [0, 0, .044], 'HeroPaint', WHITE*.9)


def big(): clad(BIG, windows(), 8, DOOR); foot_line(BIG); small_door()
def small(): clad(SMALL, small_windows(), 4); foot_line(SMALL)
def small_door():
    """The door in the red wall: a pale metal frame, dark glass."""
    a, e = DOOR; A, B = BIG.at(np.array([a, e]), .3)[:, :2]; o = BIG.out(np.array((a + e)/2))[:2]; u = (B - A)/hypot(*(B - A)); l = hypot(*(B - A)); top = 2.22; w = .11
    def b(x0, x1, z0, z1, d0, d1, mat, t): P = lambda x, d: A + u*x + o*d; hexa([[(*P(x0, d0), z0), (*P(x1, d0), z0), (*P(x1, d1), z0), (*P(x0, d1), z0), (*P(x0, d0), z1), (*P(x1, d0), z1), (*P(x1, d1), z1), (*P(x0, d1), z1)]], mat, t)
    b(0, w, DEEP, top, -.8, .06, 'HeroPaint', ALU); b(l - w, l, DEEP, top, -.8, .06, 'HeroPaint', ALU); b(w, l - w, top - w, top - .002, -.8, .058, 'HeroPaint', ALU); b(w, l - w, .1, top - w, -.8, -.06, 'HeroDark', DARK); b(w, l - w, DEEP, .1, -.8, .04, 'HeroDark', ALU*.5)
    P = lambda x, z: (*(A + u*x - o*.05), z); panes([[P(w + .02, .13), P(l - w - .02, .13), P(l - w - .02, top - w - .02), P(w + .02, top - w - .02)]], [1])

def build(parts=None):
    for k, f in dict(big=big, small=small, tops=tops, hall=glass_hall, pegs=pegs, letters=letters).items():
        if not parts or k in parts: f()

def hull():
    for o, h in ((BIG, None), (SMALL, 5.35)):
        q = o.at(np.arange(0, o.N, 1.), 0., .010)[:, :2]; t = o.rim(q).tolist() if h is None else h
        m.hull_prism(q, DEEP, max(t) if h is None else h)
    p = np.array([(q[0], q[1]) for q in HALL]); m.hull_prism([p[1], (1.6, 6.5), (4.45, 6.5), p[9], p[0]], DEEP, TOP); m.hull_prism([(1.6, 6.5), (-1.5, -17.6), (23.29, -17.6), p[6], (4.45, 9.5)], DEEP, TOP); m.hull_prism([(4.45, 9.5), p[6], p[7], p[8], p[9]], DEEP, TOP); m.hull_prism([(-1.5, -17.6), p[4] - [0, .05], p[5] + [.02, -.05], (23.29, -17.6)], DEEP, 4.)
    m.hull_box(-5., -2., 24.5, 27., DEEP, 2.86)
    for x, y in PEGS:
        a = tau*(np.arange(8) + .5)/8; m.hull_prism([(x + .345*cos(w), y + .345*sin(w)) for w in a], DEEP, PEG_TOP); o = np.array([x, y]) - HUB; o /= hypot(*o); s = np.array([-o[1], o[0]]); c = np.array([x, y]) + o*.92; m.hull_prism([tuple(c + s*i*.42 + o*j*.26) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], DEEP, 3.32)
    a, b = np.array(LETTERS[0]), np.array(LETTERS[1]); u = (b - a)/hypot(*(b - a)); o = np.array([u[1], -u[0]]); a, b = a + u*.12, b - u*.06; m.hull_prism([tuple(q) for q in (a - o*.26, b - o*.26, b + o*.26, a + o*.26)], DEEP, 2.82)
