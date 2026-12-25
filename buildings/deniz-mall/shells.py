"""The eight white shells: skin, edge, under side, the gutters between them, and the tone of their sheets."""
import numpy as np
from math import tau
import shape as S
import curtain as cw
from curtain import unit
from shape import out, spline

WHITE, LIP, SEAM, UNDER = (.79, .79, .775), (.79, .78, .755), (.30, .30, .30), (.76, .75, .73)
UP = np.array([0, 0, 1.])


def grid(mat, P, uv, tone, face):
    """A smooth sheet from a grid of points (rows, columns, 3). face: the direction it looks to, one or one for each point."""
    n, m = P.shape[:2]; i = np.arange(n*m).reshape(n, m); a, b, c, d = [x.ravel() for x in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])]; F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    V = P.reshape(-1, 3); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (g*np.broadcast_to(np.asarray(face, float), P.shape).reshape(-1, 3)[F[:, 0]]).sum() < 0: F = F[:, ::-1]; g = -g
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], g)
    t = np.asarray(tone, float); cw.lay(mat, V, unit(N), F, np.asarray(uv, float).reshape(-1, 2), np.broadcast_to(t if t.ndim == 1 else t.reshape(-1, 3), (len(V), 3)))


def rim(n=121):
    """The edge line, from the left valley over the tip to the right one: point, and the way outwards across it (mitred at the valleys)."""
    t = np.linspace(-1, 1, n); x = S.X_V*np.sign(t)*np.abs(t)**.9; y = S.edge_y(x); h = 1e-3; a, b = np.minimum(x + h, S.X_V), np.maximum(x - h, -S.X_V); s = np.stack([a - b, S.edge_y(a) - S.edge_y(b)], 1); s /= np.linalg.norm(s, axis=1)[:, None]; d = np.stack([-s[:, 1], s[:, 0]], 1)
    e = np.stack([np.sign(x)*S.S_, np.full(n, S.C)], 1); m = e/(d*e).sum(1)[:, None]; w = np.clip((np.abs(x)/S.X_V - .90)/.10, 0, 1)[:, None]; d = d*(1 - w) + m*w; return x, y, d


def one(k):
    r = cw.rng; x, y, d = rim(); z = S.edge_z(x); n = len(x); tone = 1 + r.normal(0, .008)
    # skin: rows run from the tower to the edge
    IN = .95; ex, ey = x - d[:, 0]*IN, y - d[:, 1]*IN; a = np.arctan2(ex, ey); a[0], a[-1] = -S.HALF, S.HALF; r0 = 12.; s = np.linspace(0, 1, 57)[:, None]
    X, Y = r0*np.sin(a)*(1 - s) + ex*s, r0*np.cos(a)*(1 - s) + ey*s; Z = S.shell(X, Y); q = np.stack([X, Y, Z], 2); along = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=2), 0)]); across = np.concatenate([np.zeros((57, 1)), np.cumsum(np.linalg.norm(np.diff(q, axis=1), axis=2), 1)], 1); across -= across[:, n//2][:, None]
    grid('Shell', out(q, k), np.stack([across/4.8, along/4.8 + .13*k], 2), np.array(WHITE)*tone, UP)
    # the edge: a dark groove, a raised round roll, the pale band under it, then back to the under side. (inwards, up) from the edge line
    inner = Z[-1] - z
    prof = [(IN, 0., 1), (IN, -.16, 0), (IN - .16, -.16, 0), (IN - .16, .10, 1), (IN - .30, .17, 1), (.30, .10, 1), (.10, .0, 1), (0., -.16, 1), (.02, -.34, 1), (.20, -.42, 0), (.24, -.50, 1), (.46, -1.32, 1), (.60, -1.42, 1), (1.1, -1.40, 1)]
    ring = [np.stack([x - d[:, 0]*i, y - d[:, 1]*i, z + u + inner*min(i/IN, 1.)], 1) for i, u, _ in prof]; run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.stack([x, y, z], 1), axis=0), axis=1))])
    o = out(np.concatenate([d, d[:, :1]*0], 1), k)
    for (p, q_, (i0, u0, c0), (i1, u1, c1)) in zip(ring[:-1], ring[1:], prof[:-1], prof[1:]): grid('White' if c0 and c1 else 'Dark', out(np.stack([p, q_]), k), np.stack([np.stack([run/3., np.full(n, 0.)], 1), np.stack([run/3., np.full(n, .1)], 1)]), np.array(LIP)*tone if c0 and c1 else SEAM, o*-(u1 - u0) + UP*(i0 - i1))
    # under side: from the edge to the line where the glass meets it
    g, L = head(x), ring[-1]; s = np.linspace(0, 1, 15)[:, None, None]; Q = L*(1 - s) + g*s; Q[..., 2] += .55*np.sin(np.pi*s[..., 0])*np.clip(1 - (np.abs(x)/S.X_V)**2, 0, 1); roof = S.shell(Q[..., 0], np.minimum(Q[..., 1], S.edge_y(Q[..., 0]) - .01)) - .9; Q[1:, :, 2] = np.minimum(Q[1:, :, 2], np.maximum(roof[1:], L[:, 2])); Q = np.concatenate([Q, Q[-1:] - np.array([0, 1.2, 0])]); s = np.concatenate([s, s[-1:]*1.05]); w = np.linalg.norm(L - g, axis=1)
    grid('White', out(Q, k), np.stack([np.broadcast_to(run/3., Q.shape[:2]), s[..., 0]*w/3.], 2), np.array(UNDER)*tone, -UP)
    # the dark seam along the ridge, the gutter to the next shell
    v = np.linspace(17., S.R_TIP - 1.2, 60); p = np.stack([np.zeros(60), v, S.shell(0., v)], 1); P = out(p, k); t = unit(np.gradient(P, axis=0)); e = np.tile(out(np.array([1., 0, 0]), k), (60, 1)); cw.strip(P, e, unit(np.cross(e, t))*np.sign(np.cross(e, t)[:, 2:]), ((-.05, .05), (-.05, .035)), mat='Dark', tone=(.42, .42, .42))
    v = np.linspace(14., S.Y_V/S.C - .85, 50); p = np.stack([v*0, v, spline(S.VALLEY, v)], 1); P = out(p, k + .5); t = unit(np.gradient(P, axis=0)); e = np.tile(out(np.array([1., 0, 0]), k + .5), (50, 1)); m = np.cross(e, t); m = unit(m)*np.sign(m[:, 2:])
    cw.strip(P, e, m, ((-.34, .34), (-.2, .13)), mat='White', tone=np.array(LIP)*.92); [cw.strip(P + e*c, e, m, ((-.05, .05), (-.1, .16)), mat='Dark', tone=SEAM) for c in (-.40, .40)]

    # a second skin under the first, seen only through the gaps between the under sides and the legs; it ends inside the rolled edge
    e = np.stack([x - d[:, 0]*.62, y - d[:, 1]*.62, z - .62], 1); u = q[26::3].copy(); u[..., 2] -= .5; u = np.concatenate([u, e[None]])
    grid('Dark', out(u, k), u[..., :2]/3., (.10, .10, .10), -UP)


def head(x):
    """Where the under side ends: on the plane of the glass in the middle, behind the legs at the valleys."""
    t = np.abs(x)/S.X_V; X = np.sign(x)*S.X_V*.955*t; z = np.full(len(x), 30.)
    for _ in range(40): y = S.glass_y(z) - 5.4*np.clip((t - .72)/.28, 0, 1)**1.5; z = z + .5*(S.shell(X, y) - 1.35 - z)
    return np.stack([X, y, z], 1)


def build(): [one(k) for k in range(8)]
