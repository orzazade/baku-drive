"""The office tower of the water works: two skins of blue glass that lean to each other like petals. Both long sides rise to a sharp point at the south-west end and fall to the other,
and a dark band of slats swings through the glass from the point down to the low edge. The one good photo shows the south corner; the back is the front in a mirror."""
from base import *
A, B, FLOOR_ = 23.2, 14.3, 4.3
def a_(z): return A*(1 - .22*((46 - z)/46)**2 if z < 46 else 1 - .25*((z - 46)/42)**1.15)
def b_(z): return B*(1 - .21*((46 - z)/46)**2 if z < 46 else 1 - .31*((z - 46)/42)**1.1)
def top(u): return 124 - 36*u**1.7                           # u from 0 at the point to 1 at the low corner
BAND = [(8, .94, .95), (19, .95, .96), (31, .94, .955), (43, .90, .915), (55, .82, .845), (69, .66, .71), (82, .47, .62), (88, .39, .58), (96.6, .21, .51), (108, .02, .45), (115.7, 0, .39), (124, 0, 0)]
def band(z):
    for (p, l0, r0), (q, l1, r1) in zip(BAND, BAND[1:]):
        if p <= z <= q: t = (z - p)/(q - p); return l0 + (l1 - l0)*t, r0 + (r1 - r0)*t
    return BAND[0][1:]
def build(own):
    rng = np.random.default_rng(9); floors = [0.2, 5.4] + [5.4 + FLOOR_*i for i in range(1, 29)]
    BLUE = ['56789d', '52749a', '5b7da2', '4f7096', '5f81a5']
    prism('8b8d8c', rect(-22.9, 22.9, -14.25, 14.25), FOOT, .2, 'a3a49f')
    for back in (0, 1):
        start = len(m.faces)
        if 1:
            S = lambda u, z, d=0.: ((2*u - 1)*a_(z), -b_(z) - d, z); cols = 23; out = (0, -1, 0)
            for z0, z1 in zip(floors, floors[1:]):
                for c in range(-back, cols):                 # the skin at the back goes a little past its corner
                    u0, u1 = max(-.036, c/cols), (c + 1)/cols; t0, t1 = top(max(0, u0)), top(u1)
                    if z0 >= max(t0, t1) - .2: continue
                    def cell(g, d, lo=z0, hi=z1):
                        e = g/(2*A); p = [(u0 + e, lo + g), (u1 - e, lo + g), (u1 - e, max(lo + g, min(hi, t1) - g)), (u0 + e, max(lo + g, min(hi, t0) - g))]
                        p = [q for i, q in enumerate(p) if dist(q, p[i - 1]) > .015]; return [S(u, z, d) for u, z in p]
                    q = cell(0, 0); 
                    if len(q) > 2: fit(paint('3d556f'), q, out); fit(paint('8d9aa6'), [(x, y + .35, z) for x, y, z in q], (0, 1, 0)) if z1 > 84 or u0 < 0 else None
                    k = BLUE[int(rng.integers(5))]; q = cell(.05, .05)
                    if len(q) > 2: fit(glaze(k if z0 > 5 else '3a4d5e'), q, out)
                    L, R = band((z0 + z1)/2); mid = (u0 + u1)/2
                    if z0 > 9 and u0 >= 0 and z1 < min(t0, t1) and not L - .03 < mid < R + .03 and rng.random() < (.62 if mid < L else .10):      # pale dashes behind the glass
                        s = .5 if rng.random() < .7 else -.45; zc = z0 + FLOOR_*(.35 + .3*rng.random()); du = .62/(2*A)*1.1; q = [(mid - du, zc - s/2), (mid + du, zc + s/2), (mid + du, zc + s/2 + .36), (mid - du, zc - s/2 + .36)]; fit(paint('b9cfe2'), [S(u, z, .09) for u, z in q], out)
            for z in steps_(9, 122.6, 142):                  # the band of slats
                L, R = band(z); R = min(R, max(0, ((124 - z - .5)/36))**(1/1.7)); 
                if R - L < .004: R = L + .008
                fit(paint('20272e'), [S(L, z, .1), S(R, z, .1), S(R, z + .8, .1), S(L, z + .8, .1)], out)
                fit(paint('56616b'), [S(L, z + .1, .45), S(R, z + .1, .45), S(R, z + .38, .45), S(L, z + .38, .45)], out); fit(paint('3a434b'), [S(L, z + .38, .1), S(R, z + .38, .1), S(R, z + .38, .45), S(L, z + .38, .45)], (0, 0, 1)); fit(paint('20272e'), [S(L, z + .1, .1), S(R, z + .1, .1), S(R, z + .1, .45), S(L, z + .1, .45)], (0, 0, -1))
            us = steps_(0, 1, 16)                            # the rim of the crest, its inner lattice
            for u, v in zip(us, us[1:]): bar(paint('b7c2cb'), S(u, top(u), -.17), S(v, top(v), -.17), .5, .3)
            zs = [z for z in steps_(6, 122, 26)]
            for z0, z1 in zip(zs, zs[1:]): bar(paint('aebbc6'), S(0, z0, -.1), S(0, z1, -.1), .3, .4)
            for u0, u1 in zip(us[:12], us[1:13]):
                f = lambda u, k: (S(u, 88 + (top(u) - 88)*k, 0)[0], S(u, 88 + (top(u) - 88)*k)[1] + 2.4*(1 - .6*k), 88 + (top(u) - 88)*k)
                for k0, k1 in ((0, .34), (.34, .67), (.67, 1)): m.tube(paint('c3ccd3'), f(u0, k0), f(u1, k1), .1, 3); m.tube(paint('c3ccd3'), f(u0, k0), f(u0, k1), .13, 3)
                for k in (.34, .67): m.tube(paint('c3ccd3'), f(u0, k), f(u1, k), .1, 3)
        if back:
            for f in m.faces[start:]:
                p = [m.verts[i] for i in f][::-1]
                for i, (x, y, z) in zip(f, p): m.verts[i] = (x, -y, z)
    # the short sides between the two skins: the one with the points, seen on the left of the photo, and the low one
    for s in (-1, 1):
        W = lambda v, z, d=0.: (s*(a_(z) + d), (2*v - 1)*b_(z), z); end = (lambda v: 110 - 20*v) if s < 0 else (lambda v: 88.); cols = 13; o = (s, 0, 0)          # v from 0 at the front to 1 at the back
        for z0, z1 in zip(floors, floors[1:]):
            for c in range(cols):
                v0, v1 = c/cols, (c + 1)/cols; t0, t1 = end(v0), end(v1)
                if z0 >= max(t0, t1) - .2: continue
                def cell(g, d):
                    e = g/(2*B); p = [(v0 + e, z0 + g), (v1 - e, z0 + g), (v1 - e, max(z0 + g, min(z1, t1) - g)), (v0 + e, max(z0 + g, min(z1, t0) - g))]
                    p = [q for i, q in enumerate(p) if dist(q, p[i - 1]) > .015]; return [W(v, z, d) for v, z in p]
                q = cell(0, 0)
                if len(q) > 2: fit(paint('3d556f'), q, o); fit(paint('8d9aa6'), [(x - s*.35, y, z) for x, y, z in q], (-s, 0, 0)) if z1 > 84 else None
                q = cell(.05, .05); low = s < 0 and 9 < z0 < 26 and .06 < v0 < .94
                if len(q) > 2: fit(glaze(('27323a', '333d42', '2c3a44')[(c + int(z0)) % 3] if low or z0 < 5 else BLUE[int(rng.integers(5))]), q, o)
        bar(paint('b7c2cb'), W(0, end(0), .17), W(1, end(1), .17), .4, .3)
    z = 86.; fit(paint('8f9698'), [(-a_(z) + .1, -b_(z) + .1, z), (a_(z) - .1, -b_(z) + .1, z), (a_(z) - .1, b_(z) - .1, z), (-a_(z) + .1, b_(z) - .1, z)], (0, 0, 1))
    box(paint('b3b9ba'), 0, 0, z, 16, 9, 5.5)
