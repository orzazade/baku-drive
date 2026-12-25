"""Heydar Aliyev sports and concert complex: a round bowl of pale concrete in a crown, a net of steel rhombs that ends in sixty teeth."""
from kit import *

steel_, bowl_, tooth, low_ = 'e6d6b8', 'a5916f', steel('9c958d'), 'c6b99f'
N, H0, H1 = 60, 24.4, 31.2                                # teeth, foot of the teeth, their tips
def radius(z):
    """The crown is narrowest in the middle of its height."""
    return 61.4 + 2.3*((z - 13)/18.2)**2 + (.6 if z < 1 else 0)
def at(a, z, d=0.): r = radius(z) + d; return r*cos(a), r*sin(a), z
def step(i): return tau*i/N - pi/2

def crown(doors):
    h = 5.4; zs = [H0 - h*j for j in range(5)]              # half a rhomb is 3.3 m wide and 5.4 m high
    def open_(a, z): return any(abs((a - t + pi) % tau - pi) < w and z < 7.6 for t, w in doors)
    for i in range(N):
        for j, z in enumerate(zs):
            y = max(.16, z - h); f = (z - y)/h
            for s in (-1, 1):
                k = i + (j % 2)/2; a, b = step(k), step(k + s*f/2); mid = (z + y)/2
                if z < 11 and open_((a + b)/2, 5): continue            # the net ends over the porches
                beam(steel_, at(a, z), at((a + b)/2, mid), .16, 5); beam(steel_, at((a + b)/2, mid), at(b, y), .16, 5)
        # One tooth: two rims, three rows of small triangles, a metal net between them.
        a, b, c = step(i), step(i + 1), step(i + .5)
        L, R, T = Vector(at(a, H0)), Vector(at(b, H0)), Vector(at(c, H1, .25))
        for p, q in ((L, T), (R, T)): beam(steel_, tuple(p), tuple(q), .17, 5)
        beam(steel_, tuple(L), tuple(R), .13, 4)
        for f in (1/3, 2/3): beam(steel_, tuple(L.lerp(T, f)), tuple(R.lerp(T, f)), .09, 4)
        for p, q in ((L.lerp(R, 1/3), L.lerp(T, 1/3)), (L.lerp(R, 2/3), R.lerp(T, 1/3)), (L.lerp(R, 1/3), R.lerp(T, 2/3)), (L.lerp(R, 2/3), L.lerp(T, 2/3))): beam(steel_, tuple(p), tuple(q), .08, 4)
        n = Vector((cos(c), sin(c), 0))*-.12; p = [tuple(v + n) for v in (L, R, T)]; both(tooth, *p, under=tooth)
        # The same net runs on 2.2 m below the teeth, as a paler band.
        z = H0 - 2.2; m.face(tooth, at(a, z, -.14), at(b, z, -.14), at(b, H0, -.14), at(a, H0, -.14)); m.face(tooth, at(b, z, -.18), at(a, z, -.18), at(a, H0, -.18), at(b, H0, -.18))
        # Struts from the bowl.
        if i % 2 == 0:
            for z, r in ((H0 - .6, 59.4), (13.6, 57.)): beam(steel_, (r*cos(a), r*sin(a), z - .6), at(a, z), .1, 4)
    for z in (H0 - 2.2, H0):
        for i in range(N): beam(steel_, at(step(i), z), at(step(i + 1), z), .1, 4)

def bowl(doors):
    """Concrete walls that lean out as they go up, ribs, a dark strip of windows, the low roof with its lantern."""
    prof = [(0, 55.2, low_), (4.6, 55.2, 'a99b84'), (4.9, 55.6, bowl_), (9, 56.1, bowl_), (14, 57.2, bowl_), (19.4, 58.4, bowl_), (22.6, 59.4, 'b3a07e'), (23.2, 59.8, 'c2b08f'), (23.6, 59.8, 'c2b08f')]
    M = 120
    for (z, r, k), (y, q, _) in zip(prof, prof[1:]):
        for i in range(M):
            a, b = tau*i/M, tau*(i + 1)/M; t = '958262' if k == bowl_ and i % 6 == 0 else k
            m.face(t, (r*cos(a), r*sin(a), z), (r*cos(b), r*sin(b), z), (q*cos(b), q*sin(b), y), (q*cos(a), q*sin(a), y))
    for i in range(N):                                       # upright ribs and the windows of the ground floor
        a = step(i) + .012
        with frame(55.2*cos(a), 55.2*sin(a), a + pi/2):
            bar('b0a18a', (0, .02, 4.7), (0, -4.2, 22.4), .34, .5)
            for x in (-1.9, .15): glazed(x + .3, x + 1.75 + .3, .7, 3.7, -.03, 1, .7)
    rs = [(59.8, 23.6), (56.8, 23.6), (56.7, 22.7), (47, 24.3), (36, 25.7), (24, 26.7), (12, 27.2)]
    for (r, z), (q, y) in zip(rs, rs[1:]):
        for i in range(M):
            a, b = tau*i/M, tau*(i + 1)/M; k = 'c9bda6' if r > 56.75 else '8f8d88' if i % 10 else '7c7a76'
            m.face(k, (r*cos(a), r*sin(a), z), (r*cos(b), r*sin(b), z), (q*cos(b), q*sin(b), y), (q*cos(a), q*sin(a), y))
    lathe('a9a7a1', 0, 0, [(27.2, 12), (28.2, 12), (28.3, 11.4), (28.9, 0.2)], 40)
    for i in range(12):
        a = tau*i/12 + .2; box('9a9893', 40*cos(a), 40*sin(a), 24.6, 3, 2.2, 1.9)

def door(a, w, h, wide):
    """A porch that comes out through the net: steps, glass doors, a flat roof."""
    r = 55.
    with frame(r*cos(a), r*sin(a), a + pi/2):
        out = 10.2; y = -out
        box('d8cfbd', 0, y/2 - .3, h, wide + 1.6, out + 1.8, .7); quad('2b2d31', -wide/2, wide/2, 0, h, y + 1.4)
        n = max(3, round(wide/1.9)); u = wide/n
        for i in range(n):
            x = -wide/2 + u*i; quad(glass, x + .07, x + u - .07, .5, 3., y + 1.36); quad(sky, x + .07, x + u - .07, 3.15, h - .1, y + 1.36)
        for s in (-1, 1):
            p = [(s*wide/2, y + 1.4, 0), (s*wide/2, 1, 0), (s*wide/2, 1, h), (s*wide/2, y + 1.4, h)]; m.face(low_, *(p if s > 0 else p[::-1]))
        for x in np.linspace(-wide/2, wide/2, max(4, n//2 + 1)): lathe('d8cfbd', x, y - .7, [(0, .42), (.2, .42), (.25, .32), (h, .32)], 10, False)
        for i in range(3): box('b7ac98', 0, y + .9 - .55 - .45*i, 0, wide + 1 + .3*i, .46 + (1. if i == 0 else 0), .15*(3 - i), 'bu') if i else box('b7ac98', 0, y + .9 - .3, 0, wide + 1, 1.1, .45, 'bu')

def build(ring):
    doors = [(-pi/2, .2), (0., .1), (pi, .1), (pi/2, .1)]
    crown(doors); bowl(doors)
    door(-pi/2, .2, 5.6, 22.); [door(a, .1, 4.8, 9.) for a in (0., pi, pi/2)]
