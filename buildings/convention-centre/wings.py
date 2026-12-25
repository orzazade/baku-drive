"""The two long wings behind sun blades, the metal plinth and its swelling below them."""
import numpy as np
import curtain as cw, cladding as cl
from curtain import lay, unit
from mason import quads
import shape as S, shell
from shell import even, clad, wall, cell

METAL, POST = np.array([.40, .39, .385]), np.array([.10, .105, .11]); dice = np.random.default_rng(48)
arr = lambda *a: np.stack(np.broadcast_arrays(*a), -1)


def bars(A, B, tone, mat='Frame'):
    """Closed bars from ring to ring, (n, 4, 3) each, with both ends."""
    if not len(A): return
    cw._bar(mat, A, B, tone); g = unit(B.mean(1) - A.mean(1))
    for R, s in ((A, -1), (B, 1)): lay(mat, R.reshape(-1, 3), np.repeat(g*s, 4, 0), quads(len(R)), np.zeros((len(R)*4, 2)), np.repeat(np.broadcast_to(tone, (len(R), 3)), 4, 0) if np.ndim(tone) > 1 else tone)


class Wing:
    """The band of blades: u runs from the inner corner over the front corner to the back end."""
    def __init__(self, s):
        o = S.WING[s]; w = S.NOSE[s]; k = o[0]; y = k[1] + (.2 if s > 0 else .4); xn = lambda z: np.interp(y, w['y'], [np.interp(z, [l[1], t[1]], [l[0], t[0]]) for l, t in zip(w['low'], w['top'])]); xi = xn(15.5); m = 12; xi -= s*3.2
        front = np.column_stack([np.linspace(xi, k[0], m + 1)[:-1], np.linspace(y, k[1], m + 1)[:-1], np.full(m, k[2]), np.full(m, k[3])])
        self.s, self.line = s, np.vstack([front, o]); p = self.line[:, :2]; self.u = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); self.long = self.u[-1]; self.corner = self.u[m]
        t = unit(np.gradient(p, axis=0)); n = np.stack([t[:, 1], -t[:, 0]], 1)*s; self.n = n; c = unit(np.array([0, -1.]) + unit(n[m + 3])); self.n[m] = c*np.sqrt(2.); self.n[:m] = [0, -1.]; self.n[m + 1] = n[m + 3]; self.n[m + 2] = n[m + 3]
        self.inner = (xi, y)
    def at(self, u, v, d):
        """v: 0 at the lower edge, 1 at the upper one; d: metres out."""
        f = lambda c: np.interp(u, self.u, c); q = [f(self.line[:, i]) for i in range(4)]; nx, ny = f(self.n[:, 0]), f(self.n[:, 1]); return arr(q[0] + nx*d, q[1] + ny*d, q[3] + (q[2] - q[3])*v)
    def high(self, u): return np.interp(u, self.u, self.line[:, 2] - self.line[:, 3])
    def marks(self, a, b, step):
        k = [a, b] + ([self.corner] if a < self.corner < b else []); k = sorted(k); return np.unique(np.concatenate([np.linspace(x, y, max(2, int(round((y - x)/step)) + 1)) for x, y in zip(k[:-1], k[1:])]))


def wing(s):
    w = Wing(s); L = w.long; C = w.corner; ends = L - .05
    # rim above and below, blades between
    def run(u, z0, z1, d0, d1, tone, mat='Frame', lean=0.):
        """A bar along the wing from height z0 to z1 (metres above the lower edge, may change along it)."""
        z0, z1 = np.broadcast_to(z0, u.shape), np.broadcast_to(z1, u.shape); h = w.high(u); R = np.stack([w.at(u, (z0 + lean)/h, d0), w.at(u, z0/h, d1), w.at(u, z1/h, d1), w.at(u, (z1 + lean)/h, d0)], 1); cw._bar(mat, R[:-1], R[1:], tone); e = unit(R[1:].mean(1) - R[:-1].mean(1))
        for i, k, o in ((0, 0, -1), (-1, -1, 1)): lay(mat, R[i], np.tile(e[k]*o, (4, 1)), quads(1), np.zeros((4, 2)), tone)
    u = w.marks(0., L, 1.); h = w.high(u); run(u, h - .34, h, -.55, .06, METAL*1.02); run(u, 0*h, 0*h + .36, -.55, .06, METAL*.95)
    pitch = np.interp(u, [0, C + 40, L], [.60, .56, .375]); n = 13
    for k in range(1, n):
        z = h - .30 - k*pitch; on = z > .42
        if not on[0]: continue
        j = len(on) if on.all() else int(np.argmin(on)); run(u[:j], z[:j], z[:j] + .085, -.27, .02, METAL*(1 + dice.normal(0, .04)), lean=.05)
    # posts behind the blades and slanting braces
    m = w.marks(.6, L - .5, 3.05); hh = w.high(m)
    def stick(u0, v0, u1, v1, d, wide, deep, tone):
        a, b = w.at(u0, v0, d), w.at(u1, v1, d); f = unit(b - a); o = unit(w.at(u0, v0, d + 1.) - a); q = unit(np.cross(f, o)); R = [np.stack([p + q*x*wide/2 + o*y*deep/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1) for p in (a, b)]; bars(R[0], R[1], tone)
    stick(m, 0*m + .02, m, 0*m + .95, -.62, .12, .22, POST*1.3); g = m[::2][:-1]; stick(g + .3, 0*g + .04, g + 1.3, .27 + 0*g, -.80, .09, .09, POST*.9); stick(g + 1.6, 0*g + .27, g + 2.6, .04 + 0*g, -.80, .09, .09, POST*.9)
    # the wall behind: frosted band, dark windows, frosted band
    m = w.marks(.1, L - .02, 1.52); D = -1.35; v = [0., .30, .74, .965]
    for r, (a, b) in enumerate(zip(v[:-1], v[1:])):
        q = np.stack([w.at(m[:-1], a, D), w.at(m[1:], a, D), w.at(m[1:], b, D), w.at(m[:-1], b, D)], 1); o = unit(w.at(m[:-1], .5, 1.) - w.at(m[:-1], .5, 0.)); N = len(q); r_ = dice.normal(0, .004, (N, 2)); nn = unit(np.repeat(o, 4, 0) + np.repeat(np.column_stack([r_, r_[:, 0]*0]), 4, 0)); blind = dice.random(N); k = np.where(blind < .82, dice.integers(0, 20, N), dice.integers(20, 24, N)) if r == 1 else dice.integers(28, 32, N)
        uv = np.stack([cell(int(i), 4) for i in k]); f = np.clip((m[:-1] - C)/70, 0, 1)[:, None]; tint = np.array([1.0, .84, .90])*(1 - f*0) if r != 1 else np.ones(3); tint = np.where((np.abs(((m[:-1] - C)/14) % 3 - 1.5) < .8)[:, None], tint, [.80, .96, .94]) if r != 1 else np.tile(tint, (N, 1))
        lay('Glass', q.reshape(-1, 3), nn, quads(N), uv.reshape(-1, 2), np.repeat(tint*dice.uniform(.8, 1., (N, 1)), 4, 0))
    e = np.linspace(.1, L - .02, 90); top = w.high(e) - .05; q = [np.stack([w.at(e[i:j], v, D - .12) for i, j in ((None, -1), (1, None))], 1) for v in (0*e[1:] - .002, 0*e[1:])]; q = np.stack([q[0][:, 0], q[0][:, 1], q[1][:, 1], q[1][:, 0]], 1); q[:, 2, 2] += top[1:]; q[:, 3, 2] += top[:-1]; o = np.repeat(unit(w.at(e[:-1], .5, 1.) - w.at(e[:-1], .5, 0.)), 4, 0); lay('Dark', q.reshape(-1, 3), o, quads(len(q)), np.zeros((len(o), 2)), (.02, .022, .025))          # behind the panes
    a = np.repeat(m, 1); hs = w.high(a); stick(a, 0*a, a, 0*a + .96, D + .05, .07, .10, POST)
    for x in (.30, .74): u_ = w.marks(.1, L - .02, 1.5); hx = w.high(u_); run(u_, hx*x - .05, hx*x + .05, D - .02, D + .12, POST)
    # lid and under side, from the outer line in to the shell and to the plinth
    e = np.interp
    lid(w, s); q = np.stack([w.at(L, -.004, -2.2), w.at(L, -.004, .07), w.at(L, 1.004, .07), w.at(L, 1.004, -2.2)]); bars((q - [0, .06, 0])[None], (q + [0, .02, 0])[None], POST)


def lid(w, s):
    """The flat roof of the wing, up to where the shell takes over, and its soffit."""
    y = np.concatenate([np.linspace(w.line[0, 1] + .3, 6., 22), np.linspace(9., 52.8, 16)]); o = S.WING[s]; f = lambda P, c: np.interp(y, P[:, 1], P[:, c]); xo, zo, zu = f(o, 0) - s*.5, f(o, 2) - .07, f(o, 3) + .02; half = S.EDGE[S.EDGE[:, 0]*s > 0]; half = half[np.argsort(half[:, 1])]; xi = np.interp(y, half[:, 1], half[:, 0]) - s*1.6; xi = np.where(np.abs(xi) > np.abs(xo) - .3, xo - s*.3, xi)
    rows = np.linspace(0, 1, 7); G = np.stack([np.stack([xi + (xo - xi)*t, y, zo + .28*(1 - t)*(np.abs(xo - xi) > 1.5)], 1) for t in rows]); Q = [np.array([G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i]]) for j in range(6) for i in range(len(y) - 1)]
    clad(Q, [shell.ROOF*.92]*len(Q), [(0, 0, 1.)]*len(Q))
    B = np.stack([G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]], 2).reshape(-1, 4, 3) - [0, 0, .09]; lay('Dark', B.reshape(-1, 3), np.tile([0, 0, -1.], (len(B)*4, 1)), quads(len(B)), np.zeros((len(B)*4, 2)), (.013,)*3)          # seen from below
    q = np.stack([np.column_stack([xi, y, z]) for z in (zu - .1, half_z(half, y) + 1.2)]); q = np.stack([q[0, :-1], q[0, 1:], q[1, 1:], q[1, :-1]], 1); lay('Dark', q.reshape(-1, 3), np.tile([s*1., 0, 0], (len(q)*4, 1)), quads(len(q)), np.zeros((len(q)*4, 2)), (.013,)*3)          # the inner end, up into the shell
    p = S.PLINTH[s]; xp = np.interp(y, p[:, 1], p[:, 0]) - s*.35; y = np.concatenate([[S.WING[s][0, 1] - (.3 if s > 0 else .1)], y]); a = lambda v, v0: np.concatenate([[v0], v]); xo_, zu_ = a(f2(y[1:], o, 0) - s*.02, o[0, 0] - s*.02), a(zu, o[0, 3] + .02); xn = S.INNER[s][0] - s*2.5; xp = a(xp, xn); front = y < p[0, 1] + .4; xp = np.where(front, xn, xp)
    rows = np.linspace(0, 1, 5); G = np.stack([np.stack([xp + (xo_ - xp)*t, y, zu_], 1) for t in rows]); G[:, 0, 1] += .02; Q = [np.array([G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i]]) for j in range(4) for i in range(len(y) - 1)]; clad(Q, [np.array([.115, .118, .12])]*len(Q), [(0, 0, -1.)]*len(Q))
    B = np.stack([G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]], 2).reshape(-1, 4, 3) + [0, 0, .09]; lay('Dark', B.reshape(-1, 3), np.tile([0, 0, 1.], (len(B)*4, 1)), quads(len(B)), np.zeros((len(B)*4, 2)), (.013,)*3)


def half_z(half, y): return np.interp(y, half[:, 1], half[:, 2])


def f2(y, P, c): return np.interp(y, P[:, 1], P[:, c])


def rose(m):
    """The walls under the wings are rosy from their front on; only the nose is green."""
    m = np.array(m, float); m[:, 1] = np.maximum(m[:, 1], -38.); return shell.paint(m)


def plinth(s):
    """The metal wall below the wing: its front beside the nose, its long side, and a swelling that grows out of it."""
    p = S.PLINTH[s]; o = S.WING[s]; a = np.array(S.INNER[s]) - [s*3., 0]; t = np.linspace(0, 1, 6)[:-1, None]; front = a + (p[0] - a)*t; P = np.vstack([front, even(np.column_stack([p, 0*p[:, 0]]), 3.1)[:, :2]]); zu = np.where(P[:, 1] < o[0, 1], o[0, 3], f2(P[:, 1], o, 3)) + .03; y = P[:, 1]; low = np.interp(y, [-22., -18.], [S.LOW, S.DECK - .3]); lean = np.interp(y, [-60, 10, 53], [0, .3, 1.7])
    n = np.array([1., 0])*s; foot = np.column_stack([P - n*lean[:, None], low]); top = np.column_stack([P, zu]); k = len(front)
    for i, j in ((0, k + 1), (k, len(P))): wall(foot[i:j], top[i:j], 4, tone=rose)
    c = np.array([p[0, 0], p[0, 1]]); cl.beam((*c, S.LOW), (*c, zu[k]), .13, .13, (.17, .18, .18), 'Frame')
    # under side of the part that hangs free, back to the stone below
    q = [(a[0] - s*3, a[1] + 1.), (a[0], a[1] + .07), (p[0, 0] - s*.07, p[0, 1] + .07), (f2(-18., p, 0), -18.), (a[0] - s*3, -18.)]; q = q if s > 0 else q[::-1]; cl.body(q, lambda a, b, t: (a, b, t), S.LOW - .02, S.LOW + .10, (.115, .118, .12), 'Frame')
    swelling(s)


def swelling(s):
    """A long smooth lump of three-cornered plates that grows out of the plinth: slowly at the front, blunt at its back end."""
    p = S.PLINTH[s]; T, V = np.linspace(0, 1, 21), np.linspace(-.5*np.pi, .5*np.pi, 11); r = np.where(T < .68, np.sin(np.clip(T/.68, 0, 1)*np.pi/2)**1.5, np.sqrt(np.clip(1 - ((T - .68)/.32)**2, 0, 1))); y0 = max(-56., p[0, 1] + .5); y = y0 + (8. - y0)*T; x0 = f2(y, p, 0) - s*.40; g = np.zeros((len(V), len(T), 3))
    for j, b in enumerate(V): g[j] = np.stack([x0 + s*4.1*r*np.cos(b)**.8, y, 7.9 + (.6 + 2.3*r if b > 0 else .8 + 1.5*r)*np.sin(b)], 1)
    n = unit(np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))); n = np.where((n[..., 0]*s < 0)[..., None], -n, n); Q, O = [], []
    for j in range(len(V) - 1):
        for i in range(len(T) - 1):
            for t in shell.split([g[j, i], g[j, i + 1], g[j + 1, i + 1], g[j + 1, i]], True): Q.append(np.array(t)); O.append(n[j:j + 2, i:i + 2].mean((0, 1)))
    clad(Q, rose(np.array([q.mean(0) for q in Q]))*1.06, O)


def build():
    for s in (1, -1): wing(s); plinth(s)
    cl.body([(-46., -55.2), (30., -61.), (44., -58.), (47., -23.), (47., -15.), (-56.5, -15.), (-56.8, -30.), (-57.3, -50.)], lambda a, b, t: (a, b, t), S.LOW + .02, S.LOW + .16, (.013,)*3, 'Dark')          # the belly between the two plinths, so that nobody looks into the house from below
