"""Woven bands and trellis panels of flat straps, and eight-sided columns with heads of small niches, as the Baku architects of the 1930s and 40s drew
them after Shirvan stonework. Local axes of mason.py (u to the right, d out of the wall, z up). Made for the Music Academy."""
import numpy as np
from math import tau, cos, sin, pi, tan
import mason as m, carve as c, finestone as fs


def band(u0, u1, z, d, high, pitch, tone, long=.57, wide=.062, thick=.035, inner=.40, mat='HeroStone'):
    """A band of four straps between z - high and z + high: they cross in a net of small diamonds, then run on side by side as a long eight-sided link.
    pitch: from tip to tip in the net (about `high`). long: straight length of a link."""
    n = max(1, round((u1 - u0)/(3*pitch + long))); k = (u1 - u0)/(n*(3*pitch + long)); p, L = pitch*k, long*k; B = high*inner; o = [(0, 1), (1, 0), (0, -1), (-1, 0)]          # (height, way) at each step
    for j in range(4):
        x, q = u0, []
        for i in range(3*n + 1):
            h, way = o[(i + j) % 4]
            if i % 3 == 0:
                a, b = (L/2, L) if i == 0 else (0, L/2) if i == 3*n else (0, L)
                if h: q += [(x, h*high), (x + b - a, h*high)]
                else: q += [] if i == 0 else [(x, 0), (x + B, way*B)]; q += [(x, way*B)] if i == 0 else [(x + b - a, way*B)] if i == 3*n else []; q += [] if i == 3*n else [(x + b - a - B, way*B), (x + b - a, 0)]
                x += b - a
            else: q.append((x, h*high))
            x += p
        c.bars([([(a, z + b) for a, b in q], False)], wide, d + thick + .0022*j, thick + .0022*j + .012, mat, tone*(1 - .012*j), .55)


def trellis(u, w, z0, z1, d, n, tone, edge=.075, wide=.052, thick=.045, mat='HeroStone'):
    """An upright panel: a frame, two straps that cross n + 1 times, a small diamond in each of the n fields."""
    a, b = u - w/2, u + w/2
    for p, q in ((a, a + edge), (b - edge, b)): m.box(p, q, d - .10, d + thick + .012, z0, z1, mat=mat, tone=tone, bevel=.008)
    for p, q in ((z0, z0 + edge*.8), (z1 - edge*.8, z1)): m.box(a + edge - .004, b - edge + .004, d - .10, d + thick + .010, p, q, mat=mat, tone=tone, bevel=.008)
    zs = np.linspace(z0 + edge*.8, z1 - edge*.8, 2*n + 1); r = w/2 - edge - wide*.30; L = []
    for s in (-1, 1): L.append(([(u + s*r*((i % 2)*(1 if i % 4 == 1 else -1)), t) for i, t in enumerate(zs)], False))
    for i in range(n): t, h = zs[2*i + 1], (zs[2] - zs[0])/2; k = .50; L.append(([(u - r*k, t), (u, t - h*k), (u + r*k, t), (u, t + h*k)], True))
    for i, l in enumerate(L): e = .0025*min(i, 2); c.bars([l], wide, d + thick + e, thick + e + .012, mat, tone, .5)


def eight(h, cut): e = h - cut; return [(-e, h), (e, h), (h, e), (h, -e), (e, -h), (-e, -h), (-h, -e), (-h, e)]


def loft(u, d, rings, tone, mat='HeroStone', caps=True):
    """A post whose plan goes from square to eight-sided. rings: (z, half the width, how much of the corner is cut off), foot to top. u, d: lists of places."""
    R = [(z, np.array(eight(h, k))) for z, h, k in rings]; V, N, UV = [], [], []
    for (z0, a), (z1, b) in zip(R[:-1], R[1:]):
        for i in range(8):
            j = (i + 1) % 8; q = np.array([(*a[i], z0), (*a[j], z0), (*b[j], z1), (*b[i], z1)]); n = np.cross(q[1] - q[0] + (q[2] - q[3]), q[3] - q[0] + (q[2] - q[1]))
            l = np.linalg.norm(n)
            if l < 1e-7: continue
            n /= l; e = (a[i] + a[j] + b[i] + b[j]); n = -n if n[:2]@e < -1e-6 or (abs(n[:2]@e) < 1e-6 and n[2] < 0) else n; V.append(q); N.append([n]*4); w = np.linalg.norm(a[j] - a[i]); UV.append([(i, z0), (i + w, z0), (i + w, z1), (i, z1)])
    V, N, UV = np.concatenate(V), np.concatenate(N), np.concatenate(UV); F = m.quads(len(V)//4)
    for x, y in zip(np.atleast_1d(u), np.broadcast_to(np.atleast_1d(d), np.atleast_1d(u).shape)):
        m.put(mat, V + [x, y, 0], N, F, UV/m.TILE + m.rng.random(2)*4, tone)
        if caps:
            for (z, p), s in ((R[0], -1), (R[-1], 1)): m.put(mat, np.stack([p[:, 0] + x, p[:, 1] + y, np.full(8, z)], 1), np.tile([0, 0, s], (8, 1)), [[0, i, i + 1] for i in range(1, 7)], p/m.TILE, tone)


T8 = 1 - tan(pi/8)          # corner of a regular eight-sided plan
def shaft(u, d, z0, z1, h, tone, foot=1.34, head=1.45, plinth=.35, flare=.40, high=None, fine=(4, 4), lace=(0, 1, 3), taper=.97):
    """An eight-sided column: a square plinth that draws in to the shaft, a ring, and a head of two rows of small niches under a square plate with a thin
    carved band. h: half the width of the shaft. foot, head: width of plinth and plate against the shaft. lace: sides of the plate with the band (0 front, 1 right, 2 back, 3 left)."""
    H = 1.62*2*h if high is None else high; zc = z1 - H; f, g = h*foot, h*head; k = T8*h; e = lambda t: 1 - (1 - t)**2.2
    loft(u, d, [(z0, f, .006), (z0 + plinth, f, .006), (z0 + plinth + .012, f - .02, .01)] + [(z0 + plinth + .012 + flare*t, f - .03 - (f - .03 - h)*e(t), .012 + (k - .012)*e(t)) for t in (.15, .35, .6, 1.)] + [(z0 + plinth + flare + .02, h, k), (zc - .02, h*taper, k*taper)], tone, caps=True); h *= taper; k *= taper
    q = z0 + plinth + flare; loft(u, d, [(q + .010, h - .02, k), (q + .012, h + .035, k*1.05), (q + .045, h + .035, k*1.05), (q + .047, h - .02, k)], tone, caps=False)
    a = H*.09; loft(u, d, [(zc - .03, h - .02, k), (zc - .025, h + .030, k*1.05), (zc + a*.35, h + .030, k*1.05), (zc + a*.40, h + .045, k*1.06), (zc + a*.85, h + .045, k*1.06), (zc + a, h, k), (zc + H*.17, h, k)], tone, caps=False)
    z = [zc + H*.165, zc + H*.45, zc + H*.84]; h1, h2 = h + (g - h)*.52, g*.985; n1 = 8
    loft(u, d, [(zc + H*.15, h - .02, k), (z[1] - .03, h - .02, k), (z[1] - .028, h1 - .03, T8*h1), (z[2] + .01, h1 - .03, T8*h1)], tone*.8, caps=False)          # a plain core, so that no look slips in between the niches
    ring = lambda hh, cc: np.array(eight(hh, cc) + eight(hh, cc)[:1]); r1, r2 = T8*h1*1.02, h2*.24
    def twelve(hh, cc): p = eight(hh, cc); o = []; [o.extend([p[i], ((p[i][0] + p[i + 1][0])/2, (p[i][1] + p[i + 1][1])/2)] if i % 2 == 0 else [p[i]]) for i in range(8)]; return np.array(o + o[:1])
    for x, y in zip(np.atleast_1d(u), np.broadcast_to(np.atleast_1d(d), np.atleast_1d(u).shape)):
        s = np.array([x, y]); fs.stalactite([(ring(h, k) + s, ring(h1, r1) + s, z[0], z[1])], tone=tone*.97, fine=fine, foot=.30, tip=1.05); fs.stalactite([(twelve(h1 - .012, r1) + s, twelve(h2, r2) + s, z[1], z[2])], tone=tone, fine=fine, foot=.52, tip=1.5, hollow=.0)
        m.box(x - g, x + g, y - g, y + g, z[2] - .004, z1, tone=tone, bevel=.012)
        zb, hb = (z[2] + z1)/2, (z1 - z[2])*.30
        for i in lace:
            t = i*pi/2; ex, ey = np.array([cos(t), -sin(t)]), np.array([sin(t), cos(t)]); nn = max(3, round(2*g/(hb*2.2))); w = 2*(g - .03)/nn; V, N, F, b = [], [], [], 0
            for j in range(nn):
                o = -g + .03 + (j + .5)*w
                for e0, e1, s0 in ((-.46, -.04, 1), (.04, .46, -1)):           # two leaning leaves in each field
                    P = [(o + e0*w, zb - hb), (o + e1*w, zb - hb*.2*s0 - hb*.3), (o + e1*w, zb + hb), (o + e0*w, zb + hb*.2*s0 + hb*.3)]; mid = np.mean(P, 0); q = [(*(s + ex*a_ + ey*(g - .002)), b_) for a_, b_ in P] + [(*(s + ex*mid[0] + ey*(g + .026)), mid[1])]
                    for i0 in range(4): i1 = (i0 + 1) % 4; tri = np.array([q[i0], q[i1], q[4]]); nr = np.cross(tri[1] - tri[0], tri[2] - tri[0]); nr /= np.linalg.norm(nr); nr = -nr if nr[:2]@ey < 0 else nr; V.append(tri); N.append([nr]*3); F.append([b, b + 1, b + 2]); b += 3
            m.put('HeroStone', np.concatenate(V), np.concatenate(N), F, np.concatenate(V)[:, [0, 2]]/m.TILE, tone*.97)
