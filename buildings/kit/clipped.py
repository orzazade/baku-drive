"""Clipped green for raised beds: hedges along any line, round bushes, large loose shrubs, low cover. For what stands on built ground, where the map cannot plant.

Each piece is a dark closed body with small leaves standing off it, so the outline is broken and no light shines through. x, y (to the back), z are the metres of the
model; call with mason's axes at their start. The colour is on the corners, no picture needed. Own dice: `rng`."""
import numpy as np
from math import tau, pi, ceil
import mason as m

rng = np.random.default_rng(77)
HEDGE, BUSH, SHRUB = (.082, .118, .030), (.090, .128, .034), (.058, .086, .032)          # leaves, light sent back, linear
MAT = 'HeroLeaf'


def lay(P, N, tone, each, size, body=.42, bend=.55, top=.35):
    """P, N: a closed net of points (rows x columns x 3) and which way is out. each: leaves on a square metre. top: how much lighter leaves that look up are."""
    R, C = P.shape[:2]; F = m.grid_faces(C, R); Q = P.reshape(-1, 3); M = N.reshape(-1, 3); tone = np.array(tone); flip = np.array([1, -1., 1])
    m.put(MAT, Q*flip, M*flip, F, np.zeros((len(Q), 2)), np.clip(tone*body*(1 + rng.normal(0, .12, (len(Q), 1))), 0, 1))
    a, b, c = Q[F[:, 0]], Q[F[:, 1]], Q[F[:, 2]]; g = np.cross(b - a, c - a); A = np.linalg.norm(g, axis=1)/2; n = int(A.sum()*each)
    if n < 1: return
    i = rng.choice(len(F), n, p=A/A.sum()); w = rng.random((n, 2)); w = np.where(w.sum(1)[:, None] > 1, 1 - w, w); p = a[i] + w[:, :1]*(b - a)[i] + w[:, 1:]*(c - a)[i]
    o = M[F[i]].mean(1); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-9)[:, None]; d = o + rng.normal(0, bend, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = np.where(((d*o).sum(1) < .15)[:, None], o, d)
    u = np.cross(d, rng.normal(0, 1, (n, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u); s = size*rng.uniform(.65, 1.35, (n, 1)); p = p + o*rng.uniform(.0, .55, (n, 1))*size
    V = np.stack([p - u*s*.5, p - v*s*.27 + d*s*.10, p + u*s*.5, p + v*s*.27 + d*s*.10], 1).reshape(-1, 3); K = tone*rng.uniform(.62, 1.35, (n, 1))*(1 + top*np.clip(o[:, 2:], -.6, 1))*(1 + rng.normal(0, .05, (n, 3)))
    m.put(MAT, V*flip, np.repeat(d, 4, 0)*flip, m.quads(n), np.zeros((4*n, 2)), np.clip(np.repeat(K, 4, 0), 0, 1))


def wavy(s, step, salt):
    """A soft random line, about -1 to 1."""
    i = np.floor(np.asarray(s)/step).astype(int); f = np.asarray(s)/step - i; f = f*f*(3 - 2*f); h = lambda k: m.SALT[(k*7349 + salt*911) % 4096]*2 - 1
    return h(i)*(1 - f) + h(i + 1)*f


def hedge(line, wide=.6, high=.9, tone=HEDGE, each=190, size=.085, step=.22, foot=.35, salt=0):
    """A clipped hedge along line [(x, y, z of the ground), ...], both ends rounded. It goes on `foot` below the ground."""
    L = np.array(line, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[:, :2], axis=0), axis=1))]; r = wide*.42; n = max(6, ceil(d[-1]/step)); s = np.unique(np.r_[0, r*.10, r*.35, np.linspace(r, d[-1] - r, n), d[-1] - r*.35, d[-1] - r*.10, d[-1]])
    p = np.stack([np.interp(s, d, L[:, k]) for k in range(3)], 1); e = .12; t = np.stack([np.interp(s + e, d, L[:, k]) - np.interp(s - e, d, L[:, k]) for k in (0, 1)], 1); t /= np.linalg.norm(t, axis=1)[:, None]; side = np.stack([t[:, 1], -t[:, 0]], 1)
    e = np.minimum(np.minimum(s, d[-1] - s)/r, 1.); w = wide/2*np.sqrt(np.clip(1 - (1 - e)**2, 0, 1)); ring = np.array([(1., -foot), (1., .05), (1.02, .45), (1.0, .80), (.93, .95), (.70, 1.), (.25, 1.015), (-.25, 1.015), (-.70, 1.), (-.93, .95), (-1.0, .80), (-1.02, .45), (-1., .05), (-1., -foot)])
    o = np.array([(1, 0), (1, 0), (1, 0), (1, .15), (.7, .7), (.1, 1), (0, 1), (0, 1), (-.1, 1), (-.7, .7), (-1, .15), (-1, 0), (-1, 0), (-1, 0)], float); P = np.zeros((len(s), len(ring), 3)); N = np.zeros_like(P); out = np.where(s < d[-1]/2, -1., 1.)*(1 - e)**1.5
    for k, ((a, h), (na, nz)) in enumerate(zip(ring, o)):
        j = 1 + .05*wavy(s, .55, salt + k*3) + rng.normal(0, .018, len(s)); z = p[:, 2] + (high*h*(1 + .018*wavy(s, 1.7, salt + 40)) + .012*wavy(s, .3, salt + k) if h > 0 else h) - .10*high*(1 - e)**2*(h > .5)
        P[:, k] = np.column_stack([p[:, :2] + side*(w*a*j)[:, None], z]); N[:, k] = np.column_stack([side*na + t*out[:, None]*2, np.full(len(s), nz)])
    lay(P, N/np.linalg.norm(N, axis=2)[..., None], tone, each, size)


def ball(x, y, z, r, high=None, tone=BUSH, each=190, size=.08, lumps=.035, n=22, k=12, sunk=.25):
    """A bush clipped round. z: the ground. high: from the ground to the top, else a ball that stands a little in the ground. lumps: how uneven (.15 for a wild one)."""
    high = high or 1.75*r; a = np.linspace(0, tau, n + 1); b = np.linspace(.001, pi - .001, k + 1); A, B = np.meshgrid(a, b); J = 1 + lumps*rng.normal(0, 1, A.shape); h = np.roll(J, 1, 1); J = (J + h)/2*1.0; J[:, -1] = J[:, 0]; J[0], J[-1] = 1, 1
    N = np.stack([np.cos(A)*np.sin(B), np.sin(A)*np.sin(B), np.cos(B)], 2); half = (high + sunk*high)/2; P = N*J[..., None]*(r, r, half) + (x, y, z + high - half); lay(P, N, tone, each, size)


def shrub(x, y, z, r, high, tone=SHRUB, each=95, size=.17):
    """A large evergreen with big leaves, never clipped: many uneven heads at all heights, wide at the foot, loose at the top."""
    tone = np.array(tone); ball(x, y, z, r*.62, high*.80, tone*.8, each*.4, size, .10, 14, 9, .10)
    for i in range(15):
        t = (i + .5)/15; h = high*(.16 + .74*t**.9); a = i*2.39996 + rng.normal(0, .3); q = r*(.68*np.sqrt(np.clip(1 - (h/high)**2.4, 0, 1)))*rng.uniform(.75, 1.15); k = r*rng.uniform(.30, .44)*(1 - .25*t)
        ball(x + q*np.cos(a), y + q*np.sin(a), z + h - k, k, 2*k*rng.uniform(.85, 1.2), tone*rng.uniform(.8, 1.2), each, size, .13, 11, 7, .0)


def low_wall(a, q, turn, top, foot=-3., thick=.26, cope=.045, mat='HeroStone', tone=(.40, .345, .245), stone=1.15):
    """The edge of a raised bed from a to q (x, y): blocks that go down to `foot`, a flat coping on them. turn: quarter turns as in mason.at, outside to the right.
    top(u): height of its edge along the run, so it may climb with a street. cope: how far the coping stands out, 0: none."""
    a, q, tone = np.array(a, float), np.array(q, float), np.array(tone); l = np.linalg.norm(q - a); n = max(1, round(l/stone)); U = np.linspace(0, l, n + 1)
    with m.at(*a, turn):
        for u, v in zip(U[:-1], U[1:]):
            t = tone*(1 + rng.normal(0, .03)); c = .09 if cope else 0.; m.solid([(u, foot), (v, foot), (v, top(v) - c), (u, top(u) - c)], -thick, 0., mat, t, bevel=.004)
            if cope: m.solid([(u, top(u) - c), (v, top(v) - c), (v, top(v)), (u, top(u))], -thick - .03, cope, mat, t*1.05, bevel=.006)


def cover(P, N, tone=BUSH, each=120, size=.10):
    """Low green over soil. P, N: a net of points and which way is up."""
    lay(np.asarray(P, float), np.asarray(N, float), tone, each, size, body=.30)
