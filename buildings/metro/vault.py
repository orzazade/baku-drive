"""What the stations under one vault share (Azadlıq prospekti, Dərnəgül, Avtovağzal): a vault from wall to wall over the platform and both tracks, bands of stone along curves in the floor, round figures. x along the platform, y = 0 its middle, z = 0 its floor."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import columns as c
from core import Part, lin
from stations import flat

EDGE, TRACK, WALL, MEET = 6.0, 7.45, 9.35, 5.0          # as in modern.py


def height(y, spring, crown, w=WALL): return spring + (crown - spring)*float(np.sqrt(max(0., 1 - (y/w)**2)))


def vault(p, x0, x1, spring, crown, tint='f3ecdc', mat='Paint', lines=(), line='d9cfba', n=40, a0=0., a1=pi, w=WALL + .012):
    """The vault between two angles (0: the wall at +y); lines: x of thin joints across."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/3.) + 1)); f = lambda a, b: np.stack([a, w*np.cos(b), spring + (crown - spring)*np.sin(b)], -1); p.sheet(mat, f, *np.meshgrid(X, np.linspace(a0, a1, n + 1)), ((x0 + x1)/2, 0., spring - .5), tint)
    g = lambda b, k: (w*k*cos(b), spring + (crown - spring)*k*sin(b)); B = np.linspace(a0, a1, n + 1)
    for x in lines:
        for u, v in zip(B[:-1], B[1:]): P, Q = g(u, .9994), g(v, .9994); m = (u + v)/2; flat(p, 'Paint', [(x - .011, *P), (x + .011, *P), (x + .011, *Q), (x - .011, *Q)], (0, -cos(m)/w, -sin(m)/(crown - spring)), line)


# ---- floors: pads for columns.floor
def band(P, w, tint, close=False):
    """A band of stone along a soft curve through many points; pieces share their edges, so that nothing overlaps."""
    P = np.array(P, float); n = len(P); T = [(P[(i + 1) % n] - P[i - 1]) if close or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]) for i in range(n)]; N = [np.array([-t[1], t[0]])/hypot(*t)*w/2 for t in T]; out = []
    for i in range(n if close else n - 1): j = (i + 1) % n; Q = [tuple(P[i] - N[i]), tuple(P[j] - N[j]), tuple(P[j] + N[j]), tuple(P[i] + N[i])]; out.append((Q, tint if isinstance(tint, str) else tint[i % len(tint)]))
    return out


def ring(x, y, r, w, tint, n=36): return band([(x + r*cos(a), y + r*sin(a)) for a in np.arange(n)*tau/n], w, tint, True)
def wedge(x, y, r0, r1, a0, a1, tint, k=1):
    """Part of a ring between two angles."""
    A = np.linspace(a0, a1, k + 1); return [([(x + r0*cos(a), y + r0*sin(a)), (x + r1*cos(a), y + r1*sin(a)), (x + r1*cos(b), y + r1*sin(b)), (x + r0*cos(b), y + r0*sin(b))], tint) for a, b in zip(A[:-1], A[1:])]
def dot(x, y, r, tint, n=12): return [([(x + r*cos(a), y + r*sin(a)) for a in np.arange(n)*tau/n], tint)]
def starpoints(x, y, r0, r1, n, tint, turn=0.): return [([(x + r1*cos(a), y + r1*sin(a)), (x + r0*cos(a + pi/n), y + r0*sin(a + pi/n)), (x + r0*cos(a - pi/n), y + r0*sin(a - pi/n))], tint) for a in turn + np.arange(n)*tau/n]
def star(x, y, r0, r1, n, w, tint, turn=0.): return c.chain([(x + r*cos(a), y + r*sin(a)) for i in range(n) for r, a in ((r1, turn + i*tau/n), (r0, turn + (i + .5)*tau/n))], w, tint, True)
