"""The roofs of 2012: white cloth on a space frame of steel pipes, over the bowl and over the main stand, with their posts and floodlights."""
import numpy as np
import shape as sh, ring, mason
import curtain as cw
from ring import tubes, hoop
from curtain import unit
STEEL, BONE, IRON = np.array([.80, .80, .78]), np.array([.72, .69, .62]), np.array([.030, .031, .034])
CLOTH, UNDER = np.array([.83, .83, .81]), np.array([.92, .79, .61])
STEP = sh.END/sh.BLOCKS/4                                # four fields of the frame for each block of seats
K = 9                                                    # fields from the outer to the inner edge
TIP = 4.6                                                # how far the corners of the cloth reach out from the wall


def frame(l, f, down=0.):
    """A spot of the bowl's roof: l along the wall, f from the outer (0) to the inner edge (1), so far under the cloth."""
    l, f = np.broadcast_arrays(np.asarray(l, float), np.asarray(f, float)); p, n = sh.WALL.at(l); a = p + n*TIP; b = sh.on(sh.LIP, l)[0]; q = a + (b - a)*f[..., None]; z = sh.eaves(l)*(1 - f) + sh.lip(l)*f + 1.5*4*f*(1 - f); return np.concatenate([q, (z - down)[..., None]], -1)


def sheet(G, thick, top, under, mat='HeroSkin'):
    """A closed thin skin through a grid of points (m, n, 3)."""
    m, n = G.shape[:2]; du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = unit(np.cross(du, dv)); N = N*np.sign(N[..., 2:].sum()); i = (np.arange(m - 1)[:, None]*n + np.arange(n - 1)).ravel(); F = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]); lo = G - N*thick
    cw.lay(mat, G, N, F, np.zeros((m*n, 2)), np.broadcast_to(top, G.shape).reshape(-1, 3)); cw.lay(mat, lo, -N, F, np.zeros((m*n, 2)), np.broadcast_to(under, G.shape).reshape(-1, 3)); g = np.arange(m*n).reshape(m, n); r = np.concatenate([g[0], g[1:, -1], g[-1, -2::-1], g[-2:0:-1, 0]]); s = np.roll(r, -1)
    a, b = G.reshape(-1, 3), lo.reshape(-1, 3); Q = np.stack([b[r], b[s], a[s], a[r]], 1); e = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); mid = Q.mean(1) - G.reshape(-1, 3).mean(0); area = sum(np.cross(a[r] - a[r].mean(0), a[s] - a[r].mean(0))@N.reshape(-1, 3).mean(0)); e = e if area > 0 else -e; cw.lay(mat, Q.reshape(-1, 3), np.repeat(e, 4, 0), mason.quads(len(Q)), np.zeros((len(Q)*4, 2)), np.broadcast_to(top, G.shape).reshape(-1, 3).mean(0))


def net(T, B, rt, rb, rd, tone):
    """A frame of two layers: T (a, b, 3) the upper, B (a - 1, b - 1, 3) the lower knots, each under the middle of a field."""
    P, Q, r = [], [], []; add = lambda a, b, w: (P.append(a.reshape(-1, 3)), Q.append(b.reshape(-1, 3)), r.append(w*(1 + .03*(np.add(*np.indices(a.shape[:2])) % 2)).ravel()))          # no two tubes in one line are alike, so their skins never share a plane
    add(T[1:], T[:-1], rt); add(T[:, 1:], T[:, :-1], rt); add(B[1:], B[:-1], rb); add(B[:, 1:], B[:, :-1], rb)
    for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)): add(B, T[i:T.shape[0] - 1 + i, j:T.shape[1] - 1 + j], rd)
    [tubes(*map(np.concatenate, (P[i], Q[i], r[i])), 'HeroSteel', tone, k, False) for i, k in ((slice(0, 2), 5), (slice(2, 4), 4), (slice(4, 8), 3))]; N = np.concatenate([T.reshape(-1, 3), B.reshape(-1, 3)]); knots(N, .115, tone)


def knots(P, r, tone):
    """Small eight-sided balls where the pipes meet."""
    P = np.asarray(P, float).reshape(-1, 3); o = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); f = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]]); n = len(P)
    cw.lay('HeroSteel', P[:, None] + o*r, np.tile(o, (n, 1)), (f[None] + np.arange(n)[:, None, None]*6).reshape(-1, 3), np.zeros((n*6, 2)), tone)


def post(x, y, z0, z1, r, tone=STEEL, foot=True):
    """A round post on a plate with eight stiffeners; it goes on 3 m under the ground."""
    x, y, z0, z1 = [np.atleast_1d(np.asarray(q, float)) for q in np.broadcast_arrays(x, y, z0, z1)]; P = np.column_stack([x, y, z0]); up = np.array([0, 0, 1.]); tubes(P - up*(3. if foot else 0.), np.column_stack([x, y, z1]), r, 'HeroSteel', tone, 14)
    if not foot: return
    tubes(P - up*3, P + up*.10, r + .42, 'HeroPave', np.array([.42, .40, .36]), 12); tubes(P + up*.10, P + up*.16, r + .30, 'HeroSteel', tone, 12)
    for a in np.arange(8)*np.pi/4:
        c, s = np.cos(a), np.sin(a); e = np.array([-s, c, 0])*.02; o = np.array([c, s, 0]); q = lambda d, z: P + o*(r + d) + up*z; S = np.stack([np.stack([q(-.03, .15) + e*k, q(.25, .15) + e*k, q(.25, .27) + e*k, q(-.03, .62) + e*k], 1) for k in (-1, 1)], 1)
        for one in S: ring.loft(one, 'HeroSteel', tone)


def lamps(P, aim, every=1):
    """Floodlights: a short drum with a pale glass that looks towards `aim`."""
    P = np.asarray(P, float); d = unit(np.asarray(aim, float) - P); tubes(P - d*.16, P + d*.12, .15, 'HeroDark', [.05, .05, .055], 9, r2=.24); tubes(P + d*.115, P + d*.135, .225, 'HeroLamp', [.75, .76, .74], 9); tubes(P + [0, 0, .1], P + [0, 0, .75], .025, 'HeroSteel', BONE, 4)


def bowl():
    n = sh.BLOCKS*4; l = np.linspace(-n, n, 2*n + 1)*STEP; l[0] += 1.; l[-1] -= 1.; f = np.arange(K + 1)/K; T = frame(l[:, None], f[None], .22); m = (l[1:] + l[:-1])/2; g = (np.arange(K) + .5)/K; B = frame(m[:, None], g[None], 2.75)
    net(T, B, .052, .060, .042, BONE); mine = lambda q: frame(q, np.zeros(len(q)), .0)
    # the cloth: one field from post to post, its outer edge hangs in a bow, soft ridges over the frame
    for k in range(-n//2, n//2):
        a, b = max(2*k*STEP, l[0]), min(2*(k + 1)*STEP, l[-1]); u = np.linspace(0, 1, 13); q = a + (b - a)*u; v = np.r_[0, .03, .08, np.linspace(1/K, 1, 9)]; bow = 1.25*np.sin(u*np.pi)**.8; L = np.hypot(*(frame(q, 0*q)[:, :2] - frame(q, 0*q + 1)[:, :2]).T); f0 = bow/L; F = f0[:, None] + (1 - f0[:, None])*v[None]; G = frame(q[:, None], F, 0.); G[..., 2] -= .16*np.abs(np.sin(u*2*np.pi))[:, None]*np.sin(np.clip(v*4, 0, 1)*np.pi/2)[None] + .25*(np.sin(u*np.pi)[:, None]*(1 - v[None])**6)
        e = .92 + .08*np.clip(np.abs(np.sin(u*2*np.pi))*3, 0, 1); sheet(G, .035, CLOTH*e[:, None, None], UNDER*e[:, None, None]*(1 - .10*np.sin(np.linspace(0, 1, len(v))*np.pi))[None, :, None])
        edge = G[:, 0] + [0, 0, .0]; tubes(edge[:-1], edge[1:], .035, 'HeroSteel', STEEL*.8, 5)
    # inner edge: a white pipe, a lighter truss under it with a gangway and the floodlights
    L = np.linspace(l[0], l[-1], 2*2*n + 1); A, D = frame(L, 1 + 0*L, .05), frame(L, .985 + 0*L, 2.55); odd = 1 + .03*(np.arange(len(L) - 1) % 2); tubes(A[:-1], A[1:], .15*odd, 'HeroSteel', STEEL, 7); tubes(D[:-1], D[1:], .075*odd, 'HeroSteel', STEEL, 5); tubes(D[:-1], np.where((np.arange(len(L) - 1) % 2 == 0)[:, None], A[1:], A[:-1]), .045, 'HeroSteel', STEEL, 5); tubes(A[::2], D[::2], .05, 'HeroSteel', STEEL, 5)
    w = frame(L, .972 + 0*L, 1.35); w2 = frame(L, .950 + 0*L, 1.35); ring.loft(np.stack([w, w2, w2 - [0, 0, .06], w - [0, 0, .06]], 1), 'HeroSteel', BONE*.7); [tubes(q[:-1], q[1:], .022, 'HeroSteel', BONE*.8, 4) for q in (w + [0, 0, 1.0], w + [0, 0, .5])]; tubes(w[::2], w[::2] + [0, 0, 1.0], .0205, 'HeroSteel', BONE*.8, 4)
    q = np.arange(26., 236., 1.35); q = q[(np.floor(q/6.75) % 6 != 5)]; q = np.concatenate([-q, q]); P = frame(q, .990 + 0*q, 1.9); lamps(P, np.column_stack([P[:, 0]*.25, sh.MID + (P[:, 1] - sh.MID)*.2, np.full(len(q), sh.FIELD)]))
    # loudspeakers
    for q in np.arange(-11, 12, 2)*1.17*STEP*2: p = frame(np.array([q, q + .9]), np.array([.80, .80]), 3.6); [tubes(p[:1] - [0, 0, .28*i], p[1:] - [0, 0, .28*i + .02], .16, 'HeroDark', [.03, .03, .032], 6) for i in range(5)]; tubes(p[:1] + [0, 0, .1], p[:1] + [0, 0, 1.2], .03, 'HeroSteel', BONE, 4)
    # slim posts before the wall, thick ones behind the seats with their arms
    q = np.arange(3, n//2)*2*STEP; q = np.concatenate([-q[::-1], q, ]); p, d = sh.WALL.at(q); p = p + d*3.2; z = sh.eaves(q); post(p[:, 0], p[:, 1], sh.land(q), z - .95, .285); c = np.column_stack([p, z - .95]); knots(c, .34, STEEL); tubes(c, frame(q, 0*q, .05), .075, 'HeroSteel', STEEL, 6)
    for e in (-1, 1): tubes(c, frame(q + e*STEP, 0*q + 1/K, .22), .07, 'HeroSteel', STEEL, 6); tubes(c, frame(q + e*STEP*.5, 0*q + .5/K, 2.75), .07, 'HeroSteel', STEEL, 6); tubes(c - [0, 0, .14], frame(q + e*STEP*.96, 0*q, .16), .05, 'HeroSteel', STEEL, 5)
    o = frame(m, 0*m + .5/K, 2.75); a, b = frame(l[:-1], 0*m, .1), frame(l[1:], 0*m, .1); tubes(a, b, .04, 'HeroSteel', STEEL, 5)
    q = (np.arange(-n//2, n//2) + .5)*2*STEP; p, d = sh.on(sh.TOP, q); p = p + d*.9; hall = np.abs(q) < 23; z0 = np.where(hall, 3.5, sh.top(q) - .6); w = sh.WALL.at(q)[0] + sh.WALL.at(q)[1]*TIP; e = sh.on(sh.LIP, q)[0]; f = np.hypot(*(p - w).T)/np.hypot(*(e - w).T); hi = frame(q, f, 1.6); post(p[:, 0], p[:, 1], z0, hi[:, 2], .33, BONE, False); s = np.column_stack([p, z0 + np.minimum(2.6, (hi[:, 2] - z0)*.35)]); near = np.round(f*K - .5)
    for df, dl, r in ((1.5, .5, .13), (1.5, -.5, .13), (-1., .5, .10), (-1., -.5, .10)): tubes(s, frame(q + dl*STEP*(2 if df > 0 else 1), (near + .5 + df)/K, 2.75), r, 'HeroSteel', BONE, 7)
    for x in (-9.9, 9.9): p = np.array([[x, -68.6]]); hi = 19.6; post(x, -68.6, .4, hi, .36, BONE, False); [tubes([[x, -68.6, hi - 3.2]], [[x + a, -68.6 + b, hi + .9]], .11, 'HeroSteel', BONE, 7) for a, b in ((-2.5, 2.4), (2.5, 2.4), (-2.5, -2.4), (2.5, -2.4))]


def stand():
    """The roof of the main stand: a flat sheet that falls to the back."""
    w, y0, y1, z0, z1 = 49.2, 80.7, 105.5, 15.5, 11.2; nx, ny = 20, 6; z = lambda y: z0 + (z1 - z0)*(y - y0)/(y1 - y0) + 1.0*4*(y - y0)*(y1 - y)/(y1 - y0)**2; X, Y = np.linspace(-w, w, nx + 1), np.linspace(y0, y1, ny + 1); g = lambda x, y, d: np.stack([*np.meshgrid(x, y, indexing='ij'), np.broadcast_to(z(np.asarray(y)) - d, (len(x), len(y)))], -1)
    T, B = g(X, Y, .22), g((X[1:] + X[:-1])/2, (Y[1:] + Y[:-1])/2, 2.5); net(T, B, .052, .060, .042, BONE)
    for i in range(nx//2):
        u = np.linspace(0, 1, 13); v = np.linspace(0, 1, 15); x = X[2*i] + (X[2*i + 2] - X[2*i])*u; G = np.zeros((13, 15, 3)); G[..., 0] = x[:, None]; bow = .9*np.sin(u*np.pi)**.8; G[..., 1] = y0 + (y1 + .9 - bow[:, None] - y0)*v[None]; G[..., 2] = z(G[..., 1]) - .16*np.abs(np.sin(u*2*np.pi))[:, None]*np.sin(v*np.pi)[None]; e = .92 + .08*np.clip(np.abs(np.sin(u*2*np.pi))*3, 0, 1); sheet(G, .035, CLOTH*e[:, None, None], UNDER*e[:, None, None])
        E = G[:, -1]; tubes(E[:-1], E[1:], .035, 'HeroSteel', STEEL*.8, 5)
    a = np.array([[-w, y0, z0 - .05], [-w, y0 + .4, z0 - 2.3]]); tubes([a[0]], [a[0]*[-1, 1, 1]], .15, 'HeroSteel', STEEL, 7); tubes([a[1]], [a[1]*[-1, 1, 1]], .075, 'HeroSteel', STEEL, 5); x = np.linspace(-w, w, 41); tubes(np.column_stack([x, 0*x + y0, 0*x + z0 - .05]), np.column_stack([x, 0*x + y0 + .4, 0*x + z0 - 2.3]), .045, 'HeroSteel', STEEL, 5)
    for s in (-1, 1): y = np.linspace(y0, y1, 13); tubes(np.column_stack([0*y[1:] + s*w, y[:-1], z(y[:-1]) - .05]), np.column_stack([0*y[1:] + s*w, y[1:], z(y[1:]) - .05]), .09, 'HeroSteel', STEEL, 6)
    q = np.arange(-38, 38.1, 1.3); P = np.column_stack([q, 0*q + y0 + .15, 0*q + z0 - 1.7]); lamps(P, np.column_stack([q*.3, 0*q + sh.MID + 5, 0*q + sh.FIELD]))
    q = X[1::2]; post(q, 0*q + 103.9, sh.SOUTH, z(103.9) - .8, .25); s = np.column_stack([q, 0*q + 103.9, 0*q + z(103.9) - .8]); knots(s, .30, STEEL); y = 98.6; post(q, 0*q + y, -7.6, z(y) - 1.2, .33, BONE, False); c = np.column_stack([q, 0*q + y, 0*q + 2.2]); h = (X[1] - X[0])/2; yb = (Y[1:] + Y[:-1])/2
    for e in (-1, 1): tubes(s, np.column_stack([q + e*h, 0*q + yb[-1], 0*q + z(yb[-1]) - 2.5]), .07, 'HeroSteel', STEEL, 6); tubes(s, np.column_stack([q + e*h*2, 0*q + y1, 0*q + z(y1) - .2]), .06, 'HeroSteel', STEEL, 6); tubes(c, np.column_stack([q + e*h, 0*q + yb[2], 0*q + z(yb[2]) - 2.5]), .13, 'HeroSteel', BONE, 7); tubes(c, np.column_stack([q + e*h, 0*q + yb[-1], 0*q + z(yb[-1]) - 2.5]), .10, 'HeroSteel', BONE, 7)


def build(): bowl(); stand()
