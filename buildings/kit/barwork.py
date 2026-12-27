"""Bars, plates and round walls for houses of stone or plaster, in the axes of the game (x to the right of the front, y to the back, z up).
`flat`, `tangent`, `wrapped` give a function (s, z, out) -> point for a straight wall, a flat piece before a round one, a bulging round wall; `ribbon` (a bar along a line), `plate`, `face`, `over` work on any of them.
`shell` lays a round wall or dome of single stones. Set STONE to the colour of the house first. Drawn first for ajdarbey-mosque/ (which keeps its own copy), used by press-house/."""
import numpy as np
from math import sin, cos, pi, tau
import bodies as b
from curtain import lay as put

STONE = np.array([.5, .5, .5]); rng = np.random.default_rng(1911)


def tone(k=1.): return STONE*k*rng.uniform(.96, 1.03)


# --- round stone ----------------------------------------------------------------------------------------------------------------------------------------
def shell(at, prof, long=.75, a0=0., a1=tau, mat='HeroStone', col=None, smooth=False, fine=.32, seg=None):
    """A round wall of stones: prof [(radius, height)] going up, each step one course. long: length of a stone (0: a moulding, one tone). seg: number of corners; two walls that meet need the same."""
    prof = np.asarray(prof, float); d = np.diff(prof, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    e = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); e /= np.linalg.norm(e, axis=1)[:, None]; seg = seg or max(int(np.ceil((a1 - a0)*prof[:, 0].max()/fine)), 6)
    A = np.linspace(a0, a1, seg + 1); base = np.asarray(STONE if col is None else col)
    for i in range(len(d)):
        if long: k = max(1, round((a1 - a0)*max(prof[i, 0], .1)/long)); f = rng.choice([1., .955, 1.04, .91, 1.07], k, p=[.36, .24, .2, .12, .08]); own = f[(((A[:-1] - a0)/(a1 - a0) + rng.random())*k).astype(int) % k]
        else: own = np.full(seg, .98)
        q, z, N = [], [], []
        for j, s in ((i, 0), (i, 1), (i + 1, 1), (i + 1, 0)):
            a = A[s:seg + s]; r, h = prof[j]; w = e[j] if smooth else n[i]; q.append(np.stack([at[0] + r*np.cos(a), at[1] + r*np.sin(a), np.full(seg, h)], 1)); N.append(np.stack([w[0]*np.cos(a), w[0]*np.sin(a), np.full(seg, w[1])], 1)); z.append(np.stack([a*max(prof[i, 0], .6)/2.4, np.full(seg, (h + (r if abs(n[i, 1]) > .8 else 0))/2.4)], 1))
        V, W, U = (np.stack(x, 1).reshape(-1, x[0].shape[1]) for x in (q, N, z)); k = np.arange(seg)[:, None]*4; put(mat, V, W, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), U, np.repeat(base*own[:, None], 4, 0))


def courses(r, z0, z1, h=.36): return [(r, z) for z in np.linspace(z0, z1, max(2, round((z1 - z0)/h) + 1))]


# --- lines and plates on any surface --------------------------------------------------------------------------------------------------------------------
def flat(a, d):
    """On a straight wall: s along it from a towards d, z, o outwards."""
    a = np.asarray(a, float); t = np.asarray(d, float) - a; t = t/np.linalg.norm(t); n = np.array([t[1], -t[0]])
    return lambda s, z, o: np.stack(np.broadcast_arrays(a[0] + t[0]*s + n[0]*o, a[1] + t[1]*s + n[1]*o, z), -1)


def tangent(at, r, a):
    """A flat piece before a round wall at the angle a. s runs so that one who looks at it has it from left to right."""
    e, t = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
    return lambda s, z, o: np.stack(np.broadcast_arrays(at[0] + e[0]*(r + o) + t[0]*s, at[1] + e[1]*(r + o) + t[1]*s, z), -1)


def wrapped(at, line, a):
    """On a round wall whose radius changes with the height."""
    L = np.asarray(line, float)
    def F(s, z, o): r = np.interp(z, L[:, 1], L[:, 0]) + o; g = a + np.asarray(s, float)/np.interp(L[:, 1].mean(), L[:, 1], L[:, 0]); return np.stack(np.broadcast_arrays(at[0] + r*np.cos(g), at[1] + r*np.sin(g), z), -1)
    return F


def ribbon(F, path, w, o0, o1, mat='HeroStone', col=None, shut=False):
    """A bar of the width w along a line (s, z)."""
    p = np.asarray(path, float); q = np.vstack([p, p[:1]]) if shut else p; t = np.diff(q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; k = np.stack([-t[:, 1], t[:, 0]], 1)
    e = np.vstack([k[-1:] if shut else k[:1], k]) + np.vstack([k, k[:1] if shut else k[-1:]]); e /= np.linalg.norm(e, axis=1)[:, None]; e /= np.maximum((e*np.vstack([k, k[:1] if shut else k[-1:]])).sum(1), .5)[:, None]
    l, r = q + e*w/2, q - e*w/2; g = lambda v, o: F(v[:, 0], v[:, 1], o); L0, L1, R0, R1 = g(l, o0), g(l, o1), g(r, o0), g(r, o1)
    b.hexa(np.stack([R0[:-1], R0[1:], L0[1:], L0[:-1], R1[:-1], R1[1:], L1[1:], L1[:-1]], 1), mat, np.broadcast_to(tone() if col is None else col, (len(t), 3)))


def plate(F, s0, s1, z0, z1, o0, o1, mat='HeroStone', col=None):
    q = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (s0, s1, z0, z1, o0, o1)]); s0, s1, z0, z1, o0, o1 = q
    b.hexa(np.stack([F(s0, z0, o1), F(s1, z0, o1), F(s1, z0, o0), F(s0, z0, o0), F(s0, z1, o1), F(s1, z1, o1), F(s1, z1, o0), F(s0, z1, o0)], 1), mat, np.broadcast_to(tone() if col is None else col, (len(s0), 3)))


def face(F, L, o, mat, col):
    """A flat outline without thickness, seen from outside."""
    L = np.asarray(L, float); V = F(L[:, 0], L[:, 1], o); N = F(0., 0., 1.) - F(0., 0., 0.); n = len(L); T = np.array([[0, i, i + 1] for i in range(1, n - 1)]); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])@N; T = np.where((g < 0)[:, None], T[:, ::-1], T)
    put(mat, V, np.tile(N, (n, 1)), T, L/2.4, np.tile(np.asarray(col, float), (n, 1)))


def arch(u, w, z0, spring, top, n=8, point=.30):
    """A pointed arch, from its left foot over the top to the right foot."""
    a = np.linspace(0, pi/2, n + 1); x = np.cos(a); h = (1 - point)*np.sin(a) + point*(1 - x); R = np.stack([u + w/2*x, spring + (top - spring)*h], 1); L = R[:-1][::-1].copy(); L[:, 0] = 2*u - L[:, 0]; return np.concatenate([[(u + w/2, z0)], R, L, [(u - w/2, z0)]])[::-1]


def circle(u, z, r, n=24, a0=0., a1=tau): a = np.linspace(a0, a1, n + 1)[:n if a1 - a0 > 6.28 else n + 1]; return np.stack([u + r*np.cos(a), z + r*np.sin(a)], 1)


def over(F, L, z, o0, o1):
    """The stone over an arch line up to the height z."""
    L = np.asarray(L)[np.r_[True, np.diff(np.asarray(L)[:, 0]) > 1e-6]]; A, B = L[:-1], L[1:]; q = lambda p, h, o: F(p[:, 0], np.broadcast_to(h, len(p)), o)
    b.hexa(np.stack([q(A, A[:, 1], o1), q(B, B[:, 1], o1), q(B, B[:, 1], o0), q(A, A[:, 1], o0), q(A, z, o1), q(B, z, o1), q(B, z, o0), q(A, z, o0)], 1), 'HeroStone', np.tile(tone(), (len(A), 1)))
