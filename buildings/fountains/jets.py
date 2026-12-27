"""Water: the flat surface, water in the air that follows its flight, and the white rings where it lands.

Jet, for the game's moving picture (textures/streaks.png):
  UV0.v = time of flight / whole time of flight: 0 at the nozzle, 1 where it lands. UV0.u = metres across / 0.8 (curtains from an edge: / 0.5, finer).
  UV1   = (whole time of flight in seconds, a number 0..1 of its own for each jet, so that they do not beat together).
  corner colour = how thick the water is, 1 at the nozzle, less where it breaks up, 0 at the edge of a sheet. Opacity = smoothstep(1 - c, 1.35 - c, streaks).
Sheets have one layer of triangles, to be seen from both sides."""
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from math import sqrt, tau, sin, cos, pi
G, ACROSS, FINE = 9.81, .8, .5
WHITE = np.ones(3)


def _sheet(p, X, dens, T, own, mat='Jet', u=None, v=None, wrap=False):
    """X[i, j]: i along the time, j across."""
    n, m = X.shape[:2]; du = np.gradient(X, axis=1); dv = np.gradient(X, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]
    if u is None: u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=2).max(0))])/ACROSS + own*7.3
    if v is None: v = np.linspace(0, 1, n)
    U, V = np.meshgrid(u, v); i = np.arange(n - 1)[:, None]*m; j = np.arange(m - 1)[None]; a, b, c, d = (x.ravel() for x in np.broadcast_arrays(i + j, i + j + 1, i + m + j + 1, i + m + j))
    F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); P = X.reshape(-1, 3); q = P[F]; F = F[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-8]
    p.put(mat, P, N.reshape(-1, 3), F, np.stack([U.ravel(), V.ravel()], 1), np.clip(np.broadcast_to(dens, (n, m)), 0, 1).ravel()[:, None]*WHITE, np.tile([T, own], (n*m, 1)))


def falltime(z0, vz, z1): return (vz + sqrt(max(vz*vz + 2*G*(z0 - z1), 0)))/G


def arc(p, a, b, h, w0=.025, w1=.14, n=9, sheets=2, thick=1.):
    """A thin jet from a = (x, y, z) that rises h above a and comes down at b."""
    a, b = np.asarray(a, float), np.asarray(b, float); vz = sqrt(2*G*h); T = falltime(a[2], vz, b[2]); t = np.linspace(0, 1, n + 1); s = t*T; own = p.r.random()
    P = np.stack([a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t, a[2] + vz*s - G*s*s/2], 1); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]
    side = np.array([-(b - a)[1], (b - a)[0], 0.]); l = np.linalg.norm(side); side = side/l if l > 1e-6 else np.array([1., 0, 0]); up = np.cross(D, side)
    w = w0 + (w1 - w0)*t**1.6; w = w*(1 + .25*(p.r.random(n + 1) - .5)*t); k = thick*(1 - .55*t**1.5)
    for q in range(sheets):
        o = side[None] if q == 0 else up; _sheet(p, P[:, None] + np.array([-.5, 0, .5])[None, :, None]*w[:, None, None]*o[:, None], np.outer(k, [.12, 1, .12]) + np.outer(1 - t, [.45, 0, .45]), T, own + q*.37)
    return T


def plume(p, c, h, R=.25, w=.05, shells=3, sides=8, n=12, land=0., thick=1.):
    """A jet straight up from c, h high, falling back within R round it onto the height `land`. w: width of the nozzle."""
    c = np.asarray(c, float); t = np.linspace(0, 1, n + 1); A = np.linspace(0, tau, sides + 1)
    for k in range(shells):
        hk = h*(1 - .17*k/max(shells - 1, 1)); rk = R*(.35 + .65*k/max(shells - 1, 1)); vz = sqrt(2*G*hk); T = falltime(c[2], vz, land); s = t*T; own = p.r.random()
        wob = 1 + .5*(p.r.random(sides + 1) - .5); wob[-1] = wob[0]; low = 1 - .16*p.r.random(sides + 1); low[-1] = low[0]
        z = c[2] + vz*s - G*s*s/2; top = z.max(); r = w*(.5 + .25*k) + rk*(.46*np.sin(np.minimum(t, .5)*pi)**1.3 + .54*np.maximum(t*2 - 1, 0)**.8); r = r[:, None]*(1 + (wob - 1)[None]*t[:, None]); Z = land + (z[:, None] - land)*np.where(z[:, None] > c[2], 1 - (1 - low)[None]*np.minimum(t*3, 1)[:, None], 1)
        _sheet(p, np.stack([c[0] + r*np.cos(A), c[1] + r*np.sin(A), Z], 2), np.repeat((thick*np.interp(t, [0, .25, .5, .62, 1], [1.05, .90, .70, .56, .32])*(1 - .10*k))[:, None], sides + 1, 1), T, own, u=np.linspace(0, max(1, round(tau*(w + rk*.5)/ACROSS*3)/3), sides + 1) + own*7.3)


def foamy(p, c, h, w=.16, land=0., sides=7, n=6, round_=.42):
    """The short, thick, white jet with air in it: a core that rises (v 0 to .5) and lumpy skins that run down round it (v .5 to 1)."""
    c = np.asarray(c, float); A = np.linspace(0, tau, sides + 1); own = p.r.random(); vz = sqrt(2*G*h); T = falltime(c[2], vz, land); u = np.linspace(0, max(1, round(tau*w*2)), sides + 1)
    for k, (hk, rk, lean) in enumerate(((1., .72, .10), (.80, 1., -.12))):
        t = np.linspace(0, 1, n + 1); j = 1 + .7*(p.r.random((n + 1, sides + 1)) - .5); j[:, -1] = j[:, 0]; j[0] = 1; q = p.r.random()*tau
        r = w*rk*(.10 + .95*t**round_)[:, None]*j; z = c[2] + hk*h*(1 - t**(2.4 - round_*1.4)) + (land - c[2])*t; Z = z[:, None] + (j - 1)*.16*h*(np.sin(t*np.pi) + .35*(t < .3)*(t > 0))[:, None]; o = lean*w*(1 - t)[:, None]
        _sheet(p, np.stack([c[0] + r*np.cos(A) + o*np.cos(q), c[1] + r*np.sin(A) + o*np.sin(q), np.maximum(Z, land)], 2), np.repeat((1.12 - .42*t)[:, None], sides + 1, 1), T, (own + k*.41) % 1, u=u + own*5, v=.5 + .5*t)


def curtain(p, line, z0, z1, out=.12, n=6, streams=0., thick=.8, closed=True, sag=.02):
    """Water that runs over an edge: line = points (x, y, outwards x, outwards y). out: metres it flies outwards. streams: 0 an even skin, 1 single threads."""
    L = np.asarray(line, float); L = np.concatenate([L, L[:1]]) if closed else L; T = sqrt(2*(z0 - z1)/G); t = np.linspace(0, 1, n + 1); own = p.r.random(); m = len(L); q = p.r.random(m); q = q if not closed else np.concatenate([q[:-1], q[:1]])
    o = out*(1 + .5*(q - .5)); z = z0 - sag*q - (z0 - sag*q - z1)*t[:, None]**2; X = np.stack([L[:, 0] + L[:, 2]*o*t[:, None], L[:, 1] + L[:, 3]*o*t[:, None], z], 2); d = np.linalg.norm(np.diff(L[:, :2], axis=0), axis=1); u = np.concatenate([[0], np.cumsum(d)])/FINE; u *= max(1, round(u[-1]))/u[-1] if closed else 1
    _sheet(p, X, thick*(.92 - .42*t[:, None]**.7)*(1 - streams*.62*(q > .45))[None], T, own, u=u + own*3)


def rim(R, n=48, x=0., y=0., a0=0., a1=tau):
    a = np.linspace(a0, a1, n, endpoint=abs(a1 - a0 - tau) > 1e-6); return np.stack([x + R*np.cos(a), y + R*np.sin(a), np.cos(a), np.sin(a)], 1)


def ball(p, c, r, land, rods=40, tint='7c8286'):
    """The dandelion with few triangles: rods, a flower of spray at each end, a thin veil round it and what drips off."""
    c = np.asarray(c, float); n = rods; z = 1 - 1.35*(np.arange(n) + .5)/n; a = np.arange(n)*2.39996; q = np.sqrt(1 - z*z); D = np.stack([q*np.cos(a), q*np.sin(a), z], 1); own = p.r.random()
    with p.at(*c): p.ball('Steel', (0, 0, 0), r*.10, 10, tint=tint)
    for d in D:
        p.tube('Steel', [c + d*r*.06, c + d*r*.90], .009, 4, tint=tint); s = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); s /= np.linalg.norm(s); w = np.cross(d, s); A = np.linspace(0, tau, 6); o = p.r.random(); disc = r*.30
        X = np.stack([np.broadcast_to(c + d*r*.88, (6, 3)), c + d*r*1.02 + disc*(np.cos(A)[:, None]*s + np.sin(A)[:, None]*w) - np.array([0, 0, disc*.25])]); _sheet(p, X, np.array([.86, .16])[:, None], .3, o, u=np.linspace(0, 2, 6) + o*3)
    t = np.linspace(0, 1, 9); f = t*pi*.62; A = np.linspace(0, tau, 13); R = r*1.04*np.sin(f); Z = c[2] + r*1.04*np.cos(f); T = sqrt(2*(Z[-1] - land)/G); t2 = np.linspace(0, 1, 4)[1:]
    _sheet(p, np.stack([c[0] + R[:, None]*np.cos(A), c[1] + R[:, None]*np.sin(A), np.broadcast_to(Z[:, None], (9, 13))], 2), (.27 + .20*t)[:, None], T, own, u=np.linspace(0, max(3, round(tau*r/.22)), 13))
    _sheet(p, np.stack([c[0] + R[-1]*np.cos(A)*np.ones((4, 1)), c[1] + R[-1]*np.sin(A)*np.ones((4, 1)), np.broadcast_to((Z[-1] - (Z[-1] - land)*np.array([0, *t2])**1.7)[:, None], (4, 13))], 2), np.linspace(.50, .30, 4)[:, None], T, own, u=np.linspace(0, max(3, round(tau*r/.22)), 13)); foam(p, c[0], c[1], r*.5, r*1.15, land, 14, .5)


# ---- lying water
def pond(p, line, z, hole=None, concave=False):
    """The surface, one flat piece with a plain outline (anticlockwise); hole: an outline cut out of its middle, with as many corners."""
    P = np.asarray(line, float); n = len(P); N = lambda k: np.tile([0, 0, 1.], (k, 1))
    if hole is None and concave:
        V = np.c_[P, np.full(n, z)]; F = np.array(tessellate_polygon([[Vector((*q, 0)) for q in P]])); a, b, c = (P[F[:, i]] for i in range(3)); neg = (b - a)[:, 0]*(c - a)[:, 1] - (b - a)[:, 1]*(c - a)[:, 0] < 0; F[neg] = F[neg][:, ::-1]
    elif hole is None:
        c = P.mean(0); V = np.c_[np.concatenate([P, c[None]]), np.full(n + 1, z)]; F = np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1)
    else: V = np.c_[np.concatenate([P, np.asarray(hole, float)]), np.full(2*n, z)]; i = np.arange(n); j = (i + 1) % n; F = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)])
    p.put('Water', V, N(len(V)), F, V[:, :2]/2., WHITE)


def foam(p, x, y, r0, r1, z, n=16, k=1.):
    """A white ring (r0 = 0: a patch); u goes round it, v from the inside to the outside. The corner colour fades at the edges."""
    A = np.linspace(0, tau, n + 1); R = np.array([r0, (r0 + r1)/2, r1]) if r0 > 0 else np.array([.001, r1*.5, r1]); d = np.array([.1, 1, 0]) if r0 > 0 else np.array([1, .8, 0]); own = p.r.random(); z = z + .008 + .006*own
    X = np.stack([x + R[:, None]*np.cos(A), y + R[:, None]*np.sin(A), np.full((3, n + 1), z)], 2)
    X = X[:, ::-1]; _sheet(p, X, k*d[:, None], 0., own, 'Foam', u=np.linspace(0, max(1, round(tau*(r0 + r1)/2/ACROSS)), n + 1), v=np.array([0, .5, 1.]))


def foam_line(p, a, b, w, z, n=6, k=1.):
    """A white strip from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); o = np.array([-d[1], d[0]])/L*w/2; t = np.linspace(0, 1, n + 1); own = p.r.random(); z = z + .008 + .006*own; j = 1 + .4*(p.r.random((3, n + 1)) - .5)
    X = np.array([[(*(a + d*x + o*s*q), z) for x, q in zip(t, j[i])] for i, s in enumerate((-1, 0, 1))]); _sheet(p, X, k*np.array([0, 1, 0])[:, None]*np.where((t == 0) | (t == 1), 0, 1), 0., own, 'Foam', u=t*L/ACROSS, v=np.array([0, .5, 1.]))
