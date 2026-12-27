"""What all footbridges share: walls that follow a line on the plan, floors, undersides, stairs, pillars, bars.

A wall line runs on the outer face; d is the distance outwards from it (inside is negative), z is up, s is the way along the line.
Bodies that run through a cut have open ends there with the same corners on every piece, so two pieces meet without a gap and without two faces in one plane."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'street-life')]
import numpy as np
from math import cos, sin, tau, pi, hypot, sqrt, asin, acos, radians
import shapes
from shapes import Piece as Plain, lin, ears

DARK = '26282a'           # the backing seen in the joints
GAP = .005                # half a joint


class Line:
    """A wall line on the plan. side: +1 when outside lies to the left of the way, -1 when to the right."""
    def __init__(s, points, side):
        s.P = np.asarray(points, float); s.side = side; e = np.diff(s.P, axis=0); s.L = np.linalg.norm(e, axis=1); s.t = e/s.L[:, None]; s.n = np.stack([-s.t[:, 1], s.t[:, 0]], 1)*side; s.S = np.r_[0, np.cumsum(s.L)]
        s.m = [s.n[0]] + [(a + b)/(1 + a@b) for a, b in zip(s.n[:-1], s.n[1:])] + [s.n[-1]]          # mitre at each corner
        if len(s.P) > 3 and np.allclose(s.P[0], s.P[-1]): s.m[0] = s.m[-1] = (s.n[0] + s.n[-1])/(1 + s.n[0]@s.n[-1])

    def seg(s, a): return min(max(int(np.searchsorted(s.S, a + 1e-4) - 1), 0), len(s.L) - 1)

    def at(s, i, a, d, gap=0.):
        """Plan point on stretch i, way a, distance d; at a corner of the line on its mitre. gap moves it along the line."""
        for k in (i, i + 1):
            if abs(a - s.S[k]) < 1e-4: return s.P[k] + d*np.asarray(s.m[k]) + s.t[i]*gap
        return s.P[i] + s.t[i]*(a - s.S[i] + gap) + s.n[i]*d

    def inset(s, d): return [tuple(p + d*np.asarray(m)) for p, m in zip(s.P, s.m)]


class Piece(Plain):
    """A street piece that can also follow a line."""
    def quad(s, mat, P, N, uv=None, tint='ffffff', shade=None):
        P = np.asarray(P, float); N = np.broadcast_to(np.asarray(N, float), (len(P), 3))
        if uv is None:
            n = N.mean(0); n = n/np.linalg.norm(n); uv = shapes.flat(P, n, shapes.TILE.get(mat, 1.))
        s.oriented(mat, P, N, uv, [(0, 1, 2), (0, 2, 3)] if len(P) == 4 else [(0, 1, 2)], tint, shade)

    def sweep(s, mat, line, section, tint='ffffff', caps=(False, False), smooth=False, skip=(), shades=None):
        """A closed outline of (d, z), against the clock seen with d to the right, drawn along the line. skip: edges of the outline that are left out."""
        O = np.asarray(section, float); n = len(O); e = np.roll(O, -1, 0) - O; q = np.stack([e[:, 1], -e[:, 0]], 1)/np.linalg.norm(e, axis=1)[:, None]; T = shapes.TILE.get(mat, 1.); run = np.r_[0, np.cumsum(np.linalg.norm(e, axis=1))]; k = float(s.r.random())
        for i in range(len(line.L)):
            na, nb = (np.asarray(line.m[i]), np.asarray(line.m[i + 1])) if smooth else (line.n[i], line.n[i])
            for j in range(n):
                if j in skip: continue
                a, b = O[j], O[(j + 1) % n]; P = [(*(line.P[i] + a[0]*np.asarray(line.m[i])), a[1]), (*(line.P[i + 1] + a[0]*np.asarray(line.m[i + 1])), a[1]), (*(line.P[i + 1] + b[0]*np.asarray(line.m[i + 1])), b[1]), (*(line.P[i] + b[0]*np.asarray(line.m[i])), b[1])]
                N = [(*(na*q[j, 0]), q[j, 1]), (*(nb*q[j, 0]), q[j, 1]), (*(nb*q[j, 0]), q[j, 1]), (*(na*q[j, 0]), q[j, 1])]
                u0, u1 = line.S[i]/T + k, line.S[i + 1]/T + k; v = (a[1]/T, b[1]/T) if abs(q[j, 0]) > .5 else (run[j]/T, run[j + 1]/T); s.quad(mat, P, N, [(u0, v[0]), (u1, v[0]), (u1, v[1]), (u0, v[1])], tint, None if shades is None else [shades[j], shades[j], shades[(j + 1) % n], shades[(j + 1) % n]])
        for w, i, g in ((0, 0, -1), (1, len(line.L), 1)):
            if caps[w]: t = line.t[min(i, len(line.L) - 1)]; P = [(*(line.P[i] + d*np.asarray(line.m[i])), z) for d, z in O]; s.oriented(mat, P, [(*(t*g), 0)]*n, O/T + k, ears(O), tint)

    def slab(s, mat, line, i, a, b, z0, z1, d=(-.045, 0.), tint='ffffff', gap=GAP, bulge=.004, back=True, uv='sheet'):
        """One sheet of cladding on stretch i of the line from way a to b: front and four edges, the back sits in the dark backing. The front is a hair out of true, so each sheet mirrors another bit of sky."""
        q = lambda w, dd, g: np.array(line.at(i, w, dd, g)); n = np.array([*line.n[i], 0]); t = np.array([*line.t[i], 0]); up = np.array([0, 0, 1.])
        A, B, a1, b1 = q(a, d[1], gap), q(b, d[1], -gap), q(a, d[0], gap), q(b, d[0], -gap); r = s.r.normal(size=2)*bulge; P = [(*A, z0), (*B, z0), (*B, z1), (*A, z1)]; N = [n + t*(r[0] + x*bulge) + up*(r[1] + y*bulge) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = float(s.r.random()); w = (b - a)/2; f = [(o, .01), (o + w, .01), (o + w, .99), (o, .99)] if uv == 'sheet' else [(o, .3), (o + w, .3), (o + w, .3 + (z1 - z0)/2), (o, .3 + (z1 - z0)/2)] if uv == 'board' else None
        s.quad(mat, P, N, f, tint); e = dict(tint=tint, uv=[(o, .5), (o + .02, .5), (o + .02, .52), (o, .52)])
        s.quad(mat, [(*A, z0), (*A, z1), (*a1, z1), (*a1, z0)], -t, **e); s.quad(mat, [(*B, z0), (*B, z1), (*b1, z1), (*b1, z0)], t, **e); s.quad(mat, [(*A, z1), (*B, z1), (*b1, z1), (*a1, z1)], up, **e); s.quad(mat, [(*A, z0), (*B, z0), (*b1, z0), (*a1, z0)], -up, **e)
        if back: s.quad(mat, [(*a1, z0), (*b1, z0), (*b1, z1), (*a1, z1)], -n, **e)

    def post(s, mat, line, a, z0, z1, d=(-.09, -.01), wide=.05, tint='ffffff', caps=False):
        """An upright bar at way a; on a corner of the line it stands on the mitre."""
        i = line.seg(a); c = next((k for k in range(len(line.S)) if abs(a - line.S[k]) < 1e-4), None); n = np.asarray(line.n[i] if c is None else line.m[c]); k = np.linalg.norm(n); d = (d[0]*k, d[1]*k - wide/2*sqrt(max(k*k - 1, 0))); n = n/k; t = np.array([n[1], -n[0]]); o = np.array(line.at(i, a, 0)); C = [o + n*u + t*v*wide/2 for u, v in ((d[1], -1), (d[1], 1), (d[0], 1), (d[0], -1))]
        for j in range(4):
            p, q = C[j], C[(j + 1) % 4]; m = [n, t, -n, -t][j]; s.quad(mat, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], (*m, 0), None, tint)
        if caps: s.quad(mat, [(*p, z1) for p in C], (0, 0, 1), None, tint); s.quad(mat, [(*p, z0) for p in C], (0, 0, -1), None, tint)

    def plate(s, mat, outline, z, up=True, tint='ffffff', shade=None):
        """A flat plate that ends inside the walls."""
        O = np.asarray(outline, float); P = [(x, y, z) for x, y in O]; s.oriented(mat, P, [(0, 0, 1. if up else -1.)]*len(P), O/shapes.TILE.get(mat, 1.), ears(O), tint, shade)

    def tile(s, mat, outline, z0, z1, tint='ffffff', bulge=.003):
        """One sheet of an underside: looks down, its edges end in the backing."""
        O = np.asarray(outline, float); r = s.r.normal(size=2)*bulge; o = s.r.random(2); P = [(x, y, z0) for x, y in O]; s.oriented(mat, P, [(r[0], r[1], -1)]*len(P), O/2 + o, ears(O), tint)
        g = 1 if sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(O, np.roll(O, -1, 0))) > 0 else -1
        for a, b in zip(O, np.roll(O, -1, 0)): e = (b - a)*g; s.quad(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (e[1], -e[0], 0), None, tint)

    def bar(s, mat, C, side, out, wide, lo, hi, tint='ffffff', caps=(True, True), closed=True):
        """A flat bar along points C. side: across it, out: its upper side, both one per point; it reaches from lo to hi along out."""
        C, U, W = np.asarray(C, float), np.asarray(side, float), np.asarray(out, float); K = [C + U*a*wide/2 + W*b for a, b in ((1, lo), (1, hi), (-1, hi), (-1, lo))]; M = [U, W, -U, -W]; T = shapes.TILE.get(mat, 1.); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]/T
        for j in range(4):
            if j == 3 and not closed: continue
            a, b = K[j], K[(j + 1) % 4]; w = np.linalg.norm(b[0] - a[0])/T
            for i in range(len(C) - 1): s.quad(mat, [a[i], a[i + 1], b[i + 1], b[i]], [M[j][i], M[j][i + 1], M[j][i + 1], M[j][i]], [(run[i], 0), (run[i + 1], 0), (run[i + 1], w), (run[i], w)], tint)
        for k, i, g in ((0, 0, -1), (1, -1, 1)):
            if caps[k]: t = (C[1] - C[0]) if i == 0 else (C[-1] - C[-2]); s.quad(mat, [K[j][i] for j in range(4)], t*g/np.linalg.norm(t), None, tint)


def clip(O, a, b, c):
    """The part of a convex outline where a x + b y <= c."""
    out = []; O = [np.asarray(p, float) for p in O]
    for p, q in zip(O, O[1:] + O[:1]):
        u, v = c - a*p[0] - b*p[1], c - a*q[0] - b*q[1]
        if u >= -1e-9: out.append(p)
        if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9): out.append(p + (q - p)*u/(u - v))
    keep = [p for i, p in enumerate(out) if np.linalg.norm(p - out[i - 1]) > 1e-6]; return keep if len(keep) > 2 else []


def cells(xs, ys, gap=.0065, within=None):
    """Sheets of an underside between the lines xs and ys; within: convex outline (against the clock) they end at."""
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            O = [(xs[i] + gap, ys[j] + gap), (xs[i + 1] - gap, ys[j] + gap), (xs[i + 1] - gap, ys[j + 1] - gap), (xs[i] + gap, ys[j + 1] - gap)]
            if within is not None:
                for p, q in zip(within, np.roll(np.asarray(within, float), -1, 0)):
                    e = np.asarray(q, float) - p; n = np.array([e[1], -e[0]])/np.linalg.norm(e); O = clip(O, n[0], n[1], n@np.asarray(p, float)) if len(O) else O
            if len(O) and abs(sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(O, O[1:] + O[:1])))/2 > .003: yield i, j, O


SHEAR = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [-.5, 0, 1, 0], [0, 0, 0, 1.]])


def stairs(p, y=1.66, mat='Floor', tint='ffffff', edge='8d8a82'):
    """Ten steps of 30 x 15 cm from the origin down to (3, -1.5); they end inside the side walls."""
    for i in range(10):
        x, z, k = .3*i, -.15*i, float(p.r.uniform(.93, 1.04)); c = lin(tint)*k
        p.quad(mat, [(x, -y, z), (x, y, z), (x, y, z - .15), (x, -y, z - .15)], (1, 0, 0), None, c*.86); p.quad(mat, [(x, -y, z - .15), (x + .3, -y, z - .15), (x + .3, y, z - .15), (x, y, z - .15)], (0, 0, 1), None, c)
        p.box(mat, (x + .245, -y + .16, z - .1505), (x + .285, y - .16, z - .146), edge, skip='z')


def oval(half, r, n=8):
    """The outline of a pillar with round ends, against the clock: half its straight length along y, half its width."""
    return [(r*cos(a), half + r*sin(a)) for a in np.linspace(0, pi, n + 1)] + [(r*cos(a), -half + r*sin(a)) for a in np.linspace(pi, tau, n + 1)]


def pillar(p, x, y, half, r, top, ground=-5.9, foot=-14., row=1.0, mat='Panel', tints=('ffffff', 'f4f2ec', 'fbfaf4'), n=8, stone='cfccc2'):
    """Clad pillar with round ends on a stone foot. The foot begins 5.9 m under the floor of the bridge, half a metre over a road that lies 6.4 m under it, and goes on into the ground."""
    O = np.array(oval(half, r, n)) + (x, y); O = np.concatenate([O, O[:1]]); body = Line(O, -1); p.sweep('Steel', body, [(-.05, ground - .05), (-.012, ground - .05), (-.012, top - .006), (-.05, top - .006)], DARK, skip=(0, 2, 3)); p.plate('Steel', body.inset(-.012)[:-1], top - .006, True, DARK)
    k = n + 1; parts = [(0, n//2), (n//2, n), (n, k), (k, k + n//2), (k + n//2, 2*n + 1), (2*n + 1, 2*n + 2)]; z = top; j = 0
    while z > ground + .05:
        low = max(z - row, ground); low = ground if low - ground < .25 else low
        for a, b in parts:
            q = O[a:b + 1].copy()
            for e, f in ((0, 1), (-1, -2)): t = q[f] - q[e]; q[e] = q[e] + t/np.linalg.norm(t)*GAP
            flat = b - a == 1; cuts = [q] if not flat or np.linalg.norm(q[1] - q[0]) < 1.5 else [np.array([q[0], (q[0] + q[1])/2 - (q[1] - q[0])/np.linalg.norm(q[1] - q[0])*GAP]), np.array([(q[0] + q[1])/2 + (q[1] - q[0])/np.linalg.norm(q[1] - q[0])*GAP, q[1]])]
            for c in cuts:
                l = Line(c, -1)
                if flat: p.slab(mat, l, 0, 0, l.S[-1], low + GAP, z - (GAP if j else 0), d=(-.03, 0), tint=tints[int(p.r.integers(len(tints)))], gap=0)
                else: p.sweep(mat, l, [(-.03, low + GAP), (0, low + GAP), (0, z - (GAP if j else 0)), (-.03, z - (GAP if j else 0))], tints[int(p.r.integers(len(tints)))], caps=(True, True), smooth=True)
        z = low; j += 1
    w, l = r + .07, half + r + .07; p.box('Floor', (x - w, y - l, foot), (x + w, y + l, ground), stone, bevel=.03)
    return dict(middle=[x, y, (foot + top)/2], size=[2*w, 2*l, top - foot])


def boxy(p, x, y, hx, hy, top, ground=-5.9, foot=-14., row=.62, mat='White', tint='ffffff', stone='cfccc2'):
    """Pillar with sharp corners, clad in level courses, on a stone foot."""
    C = [(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)]; b = Line(C + C[:1], -1); p.sweep('Steel', b, [(-.05, ground - .05), (-.014, ground - .05), (-.014, top - .006), (-.05, top - .006)], DARK, skip=(0, 2, 3)); p.plate('Steel', b.inset(-.014)[:-1], top - .006, True, DARK); z, j = top, 0
    while z > ground + .05:
        low = max(z - row, ground); low = ground if low - ground < .2 else low; c = lin(tint)*float(p.r.uniform(.955, 1.)); p.sweep(mat, b, [(-.04, low + .006), (0, low + .006), (0, z - (.006 if j else 0)), (-.04, z - (.006 if j else 0))], c); z = low; j += 1
    p.box('Floor', (x - hx - .05, y - hy - .05, foot), (x + hx + .05, y + hy + .05, ground), stone, bevel=.02); return dict(middle=[x, y, (foot + top)/2], size=[2*hx + .1, 2*hy + .1, top - foot])
