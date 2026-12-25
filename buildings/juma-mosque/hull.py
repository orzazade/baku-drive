"""What cars bump into. The gate and the terrace behind it are open; the steps are slopes."""
import numpy as np
from math import cos, sin, pi, tau
import shape as sh, mason as m


def body(low, high):
    """A closed body between two outlines of equal length, seen from above."""
    low, high = np.asarray(low, float), np.asarray(high, float); n = len(low); a = low[:, :2]; b = np.roll(a, -1, 0)
    if (a[:, 0]*b[:, 1] - b[:, 0]*a[:, 1]).sum() < 0: low, high = low[::-1], high[::-1]
    F = [[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)] + [f for i in range(n) for j in [(i + 1) % n] for f in ([i, j, n + j], [i, n + j, n + i])]; m.hull.append((np.concatenate([low, high]), np.array(F)))


def prism(P, z0, z1): body([(x, y, z0) for x, y in P], [(x, y, z1) for x, y in P])


def box(x0, x1, y0, y1, z0, z1): prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def tower(x, y, r, n=14):
    """Rings of points (radius, height), closed above and below."""
    a = np.arange(n)*tau/n
    for (r0, z0), (r1, z1) in zip(r[:-1], r[1:]): z1 - z0 > .3 and body([(x + r0*cos(t), y + r0*sin(t), z0) for t in a], [(x + r1*cos(t), y + r1*sin(t), z1) for t in a])


def wall(a, b, top):
    a, b = np.array(a, float), np.array(b, float); t = (b - a)/np.hypot(*(b - a)); n = np.array([t[1], -t[0]])*.27; a, b = a - t*.2, b + t*.2; prism([a + n, b + n, b - n, a - n], min(float(sh.land(*a)), float(sh.land(*b))) - 3., top)


def build():
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    X, a, b, c = sh.X + .06, sh.Y0 - .06, sh.Y1 + .06, sh.CUT; prism([(-X + c, a), (X - c, a), (X, a + c), (X, b - c), (X - c, b), (-X + c, b), (-X, b - c), (-X, a + c)], -1.8, sh.ATTIC); m0, (p, q) = sh.MID, sh.PIER
    for s in (-1, 1):
        for k in (-1, 1): u0, u1 = sorted((m0 + k*p, m0 + k*q)); x0, x1 = sorted((s*(sh.X - .4), s*(sh.X + .37))); box(x0, x1, u0, u1, -1.8, 8.75)
    for y, k in ((sh.Y0, -1), (sh.Y1, 1)):
        d = sh.PORCH; y0, y1 = sorted((y - k*.3, y + k*(d - sh.RECESS))); box(-q, q, y0, y1, -1.8, sh.PTOP + .1)
        for s in (-1, 1): x0, x1 = sorted((s*p, s*q)); y0, y1 = sorted((y + k*(d - .9), y + k*d)); box(x0, x1, y0, y1, -1.8, sh.PTOP + .1)
        y0, y1 = sorted((y - k*.3 + k*d - k*.6, y + k*(d - sh.RECESS + .52))); box(-1.44, 1.44, y0, y1, -1.8, 1.6)
    x, y0, y1, top = sh.BLOCK; box(sh.X - .3, x, y0, y1, -1.8, top); tower(0, sh.MID, [(2.72, 8.5), (2.72, 9.75), (2.4, 11.1), (1.55, 12.35), (.35, 12.95)], 12); tower(0, sh.MID, [(.3, 12.8), (.3, 13.6)], 6)
    tower(*sh.MINARET, [(3.03, -1.5), (2.52, 5.4), (1.71, 15.7), (2.05, 17.05), (2.05, 17.95)], 16); tower(*sh.MINARET, [(1.27, 17.7), (1.27, 20.15), (.95, 21.0), (.3, 21.4)], 12); tower(*sh.MINARET, [(.3, 21.2), (.3, 21.8)], 6)
    P = [(-1.5, -19.3), (1.5, -19.3), (1.5, -21.29)] + sh.edge()[1:] + [sh.edge()[0], (-1.5, -21.29)]; F = tessellate_polygon([[Vector((*v, 0)) for v in P]])
    # the terrace: one closed body
    n = len(P); V = np.array([(*v, -1.8) for v in P] + [(*v, sh.FLOOR) for v in P]); s = sum(P[i][0]*P[(i + 1) % n][1] - P[(i + 1) % n][0]*P[i][1] for i in range(n)); T = []
    for f in F: u = np.cross(V[f[1]][:2] - V[f[0]][:2], V[f[2]][:2] - V[f[0]][:2]); f = f if u > 0 else f[::-1]; T += [[f[0], f[2], f[1]], [f[0] + n, f[1] + n, f[2] + n]]
    for i in range(n): j = (i + 1) % n; q0, q1 = (i, j) if s > 0 else (j, i); T += [[q0, q1, q1 + n], [q0, q1 + n, q0 + n]]
    m.hull.append((V, np.array(T)))
    G = sh.GATE; y0, y1, h = G['y'], G['y'] + G['deep'], G['half']
    for s in (-1, 1): x0, x1 = sorted((s*1.23, s*h)); box(x0, x1, y0, y1, -3., 2.6); x0, x1 = sorted((s*1.28, s*2.11)); box(x0, x1, y0 - .97, y0 + .1, -3., .56); x0, x1 = sorted((s*1.98, s*2.77)); box(x0, x1, y0 - .02, y0 + .94, -3., .56)
    arch = [(1.23, 2.1), (1.0, 2.88), (.60, 3.27), (0., 3.66), (-.60, 3.27), (-1.0, 2.88), (-1.23, 2.1)]
    for (u, z), (v, w) in zip(arch[:-1], arch[1:]): body([(v, y0, w), (u, y0, z), (u, y1, z), (v, y1, w)], [(v, y0, 5.3), (u, y0, 5.3), (u, y1, 5.3), (v, y1, 5.3)])
    for s in (-1, 1): x0, x1 = sorted((s*1.23, s*(h + .1))); box(x0, x1, y0 - .1, y1 + .1, 2.5, 5.32)
    body([(-1.3, y0 - .93, -3.), (1.3, y0 - .93, -3.), (1.3, y0 + .02, -3.), (-1.3, y0 + .02, -3.)], [(-1.3, y0 - .93, .02), (1.3, y0 - .93, .02), (1.3, y0 + .02, .53), (-1.3, y0 + .02, .53)]); box(-1.5, 1.5, y0, -20.5, -3., .53); body([(-1.5, -20.6, -3.), (1.5, -20.6, -3.), (1.5, -19.2, -3.), (-1.5, -19.2, -3.)], [(-1.5, -20.6, .53), (1.5, -20.6, .53), (1.5, -19.2, 1.2), (-1.5, -19.2, 1.2)])
    L, R, B = sh.LEFT, sh.RIGHT, sh.BACK; cl = [3.13, 2.98, 2.82, 2.70, 2.66, 2.72, 2.85, 2.95]; g = [(-1.7, -21.75)] + L; [wall(g[i + 1], g[i], cl[i]) for i in range(len(g) - 1)]; g = [(1.7, -21.75)] + R + [(14.9, -4.6)]; cr = [3.13, 3.02, 2.9, 2.92, 3.]; [wall(g[i], g[i + 1], cr[i]) for i in range(len(g) - 1)]; [wall(B[i + 1], B[i], 3.05) for i in range(len(B) - 1)]; wall((14.9, -4.6), (14.95, -2.4), 3.); wall((11.6, 1.7), (11.6, 9.3), 3.05)
    for (x, y), t in [(q, cl[i] + .4) for i, q in enumerate(L[:-1])] + [(q, cr[i] + .4) for i, q in enumerate(R + [(14.9, -4.6)])] + [(q, 3.42) for q in B[:-1]]: tower(x, y, [(.56, float(sh.land(x, y)) - 3.), (.56, t)], 4)
    tower(6.1, -14.9, [(1.12, .9), (1.12, 3.5), (1.1, 4.0), (.4, 4.7)], 8)
