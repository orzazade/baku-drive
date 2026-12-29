"""The hall upstairs, where the escalators end and the street begins. x = 0 is the mouth of the slanting tunnel, x = 22 the glass front to the square, y = 0 the middle.
The front is read from photos taken outside; the inside is not on any free photo, so its order (gates across the hall, cash desk and machines at the side) is that of other Baku stations."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
from core import Part, lin, turn, shapes
from nizami import reveal, slabs
from escalator import WALL, SHELF, VAULT

L, W, H = 22., 8., 5.6
STEEL, FRAME = 'b9bcbe', 'c9ccce'
DOOR, DOORH = 2.4, 2.35
BAYS = ((-5.35, 3.9), (0., 3.9), (5.35, 3.9))          # glass between the lattice strips: middle, width
STRIPS = (-7.65, -2.675, 2.675, 7.65)


def wallface(p, P, look, tint='f1e9de', mat='Marble'):
    P = np.asarray(P, float); T = shapes.TILE[mat]; k = 1 if abs(look[0]) > .5 else 0; p.oriented(mat, P, [look]*4, [(q[k]/T, q[2]/T) for q in P], [(0, 1, 2), (0, 2, 3)], tint)


def girih(p, x, y0, y1, z0, z1, look):
    """The strip of eight-cornered stars beside the glass, as on the front of the station: rings of eight bars joined by short ones."""
    w = y1 - y0; n = round((z1 - z0)/(w/2)); a = w/2; hz = (z1 - z0)/n; b, d = .030, .06; Q = lambda y, z, o=0.: (x + o*.0006, y0 + y, z0 + z)          # o: bars that cross do not share a plane
    for j in range(n):
        for i in range(2):
            c = np.array([(i + .5)*a, (j + .5)*hz]); r = np.array([a, hz])/2; k = .42; o = [c + r*np.array(q) for q in ((-1, -k), (-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k))]
            for m in (0, 2, 4, 6): p.bar('Paint', Q(*o[m]), Q(*o[m + 1]), b, d, look, 'd9d6cd')
            s = [c + r*.48*np.array(q) for q in ((-1, -k), (-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k))]
            for m in range(8): p.bar('Paint', Q(*s[m], 1 + m % 2), Q(*s[(m + 1) % 8], 1 + m % 2), b, d*.9, look, 'd9d6cd')
            for u, v in ((-1, 0), (1, 0), (0, -1), (0, 1)): p.bar('Paint', Q(*(c + r*np.array((u, v))*.48), 3 + (u == 0) + 2*(u + v > 0)), Q(*(c + r*np.array((u, v))), 3 + (u == 0) + 2*(u + v > 0)), b, d*.9, look, 'd9d6cd')
    for y in (.0, w): p.bar('Paint', Q(y, 0, -1), Q(y, z1 - z0, -1), .05, .09, look, 'd9d6cd')


def top():
    p = Part('NizamiTop', 'Hall upstairs, 22 by 16 m: tunnel mouth at x = 0, glass front with doors at x = 22, the middle doorway stands open', seed=71, limit=60000); r = p.r; p.length = L
    # the wall round the mouth of the tunnel, 3 cm in front of the collar of EscalatorHead
    q = np.linspace(pi, 0, 31); g = .13; x = .03; arch = [((WALL + g)*cos(t), SHELF + (VAULT + g)*sin(t)) for t in q]
    for a, b in zip(arch[:-1], arch[1:]): wallface(p, [(x, *a), (x, *b), (x, b[0], H), (x, a[0], H)], (1, 0, 0))
    for u, v in ((-W, -WALL - g), (WALL + g, W)): wallface(p, [(x, u, -.02), (x, v, -.02), (x, v, SHELF), (x, u, SHELF)], (1, 0, 0)); wallface(p, [(x, u, SHELF), (x, v, SHELF), (x, v, H), (x, u, H)], (1, 0, 0)); p.box('Granite', (x, u, -.02), (x + .014, v, .17), '3d4144', skip='zx')
    line = [(-WALL - g, -.02)] + arch + [(WALL + g, -.02)]
    for a, b in zip(line[:-1], line[1:]): reveal(p, 'Paint', np.array([[(0, *a), (0, *b)], [(x, *a), (x, *b)]]), (x, 0, 1.5), 'f6f7f8')
    # side walls with a dark foot, a bronze band under the ceiling
    for m in (1, -1):
        X = np.r_[x, np.linspace(2.75, L, 8)]
        for a, b in zip(X[:-1], X[1:]): wallface(p, [(a, m*W, -.02), (b, m*W, -.02), (b, m*W, H - .55), (a, m*W, H - .55)], (0, -m, 0))
        c = sorted((m*W, m*(W - .014))); p.box('Granite', (x, c[0], -.02), (L, c[1], .17), '3d4144', skip='zxX'); c = sorted((m*W, m*(W - .05))); p.box('Metal', (x, c[0], H - .55), (L, c[1], H - .47), 'a8743c', skip='xX'); wallface(p, [(x, m*W, H - .47), (L, m*W, H - .47), (L, m*W, H), (x, m*W, H)], (0, -m, 0), 'e6e8ea', 'Paint'); p.hits_box((0, m*W, 0), (L, m*(W + .4), H)); p.hits_box((-.4, m*(WALL + g), 0), (x, m*W, H))
    # floor: grey-brown granite in white frames, as on the platform
    X = np.unique(np.round(np.r_[x, 1.0, 1.18, slabs(1.18, 8.2, .60), 8.2, 8.38, slabs(8.38, 10.6, .60), 10.6, 10.78, slabs(10.78, 20.6, .60), 20.6, 20.78, 21.4, L], 4)); Y = np.unique(np.round(np.r_[slabs(-6.6, 6.6, .60), -6.78, 6.78, -W, W, -7.4, 7.4], 4))
    def tone(i, j):
        a, b = (X[i] + X[i + 1])/2, abs(Y[j] + Y[j + 1])/2; band = (1.0 < a < 20.78 and 6.6 < b < 6.78) or (b < 6.78 and any(k < a < k + .18 for k in (1.0, 8.2, 10.6, 20.6)))
        return ('Marble', lin('ffffff')*r.uniform(.84, 1.)) if band else lin(('8b8079', '7a706a', '6b5d58')[int(r.integers(3))])*r.uniform(.85, 1.1)
    p.tiles('Granite', X, Y, 0., tone)
    # ceiling with beams and round lamps
    p.sheet('Paint', lambda a, b: np.stack([a, b, np.full_like(a, H)], -1), *np.meshgrid(np.linspace(x, L, 5), np.linspace(-W, W, 5)), (0, 0, -1, 0), 'eceef0')
    for a in (5.6, 11., 16.4): p.box('Paint', (a - .22, -W, H - .42), (a + .22, W, H), 'e3e5e7', skip='Z')
    for a in (2.9, 8.3, 13.7, 19.2):
        for b in (-5.4, -1.8, 1.8, 5.4):
            with p.at(turn(at=(a, b, H))): p.lathe('Metal', [(.33, -.10), (.35, -.085), (.35, 0)], 24, STEEL)
            c = np.arange(24)/24*tau; p.oriented('Lamp', [(a + .33*cos(t), b + .33*sin(t), H - .10) for t in c], [(0, 0, -1)]*24, [(cos(t), sin(t)) for t in c], [(0, i, i + 1) for i in range(1, 23)], 'ffffff'); p.light((a, b, H - .12), (.6, .6), 10000, 3900)
    # two pillars where the gates stand
    for m in (1, -1): p.box('Granite', (9.05, m*5.75 - .35, -.02), (9.75, m*5.75 + .35, H), '6b6f72', .02, skip='zZ'); p.box('Metal', (9.03, m*5.75 - .37, 0), (9.77, m*5.75 + .37, .16), '8f9396', skip='z'); p.hits_box((9.05, m*5.75 - .35, 0), (9.75, m*5.75 + .35, H))
    front(p); p.hits_box((0, -W, -.3), (L, W, 0)); return p


def front(p):
    """Glass, frames, doors, lattice strips. One looks out to +x."""
    x = L - .06; out = (-1, 0, 0); f = lambda a, b, w=.05, d=.10, t=FRAME: p.bar('Metal', a, b, w, d, out, t); X = x - .05; rows = (DOORH, 3.15, 4.35, H)
    for y in STRIPS: a, b = (y - .70, y + .70) if abs(y) < 5 else ((-W, -7.30) if y < 0 else (7.30, W)); girih(p, X, a, b, 0, H - .1, out)
    for k, (m, w) in enumerate(BAYS):
        y0, y1 = m - w/2, m + w/2; d0, d1 = m - DOOR/2, m + DOOR/2
        for y in (y0, d0, d1, y1): f((X, y, 0), (X, y, H), .06, .12)
        for z in rows[:-1]: f((X + .002, y0, z), (X + .002, y1, z), .05, .11)
        for a, b in ((y0, d0), (d1, y1)): f((X + .001, a, .03), (X + .001, b, .03), .06, .11); f((X + .001, a, 1.05), (X + .001, b, 1.05), .04, .08); p.box('Glass', (x, a + .03, .06), (x + .012, b - .03, DOORH - .025))
        for z0, z1 in zip(rows[:-1], rows[1:]):
            for a, b in ((y0, d0), (d0, m), (m, d1), (d1, y1)): p.box('Glass', (x, a + (.03 if a != m else .025), z0 + .025), (x + .012, b - (.03 if b != m else .025), z1 - .025))
        f((X, m, DOORH), (X, m, H), .05, .11)
        for s, (a, b) in ((-1, (d0 + .035, m - .006)), (1, (m + .006, d1 - .035))):          # leaves; those in the middle stand open, turned outwards
            hinge = a if s < 0 else b; K = np.eye(4)
            if k == 1: K = turn(z=-88*s, at=(X + .02, hinge, 0))@turn(at=(-(X + .02), -hinge, 0))
            with p.at(K):
                for y in (a + .035, b - .035): f((X + .02, y, .02), (X + .02, y, DOORH - .03), .07, .045, 'dfe2e4')
                for z, h in ((.09, .14), (1.02, .06), (DOORH - .075, .09)): f((X + .021, a, z), (X + .021, b, z), h, .043, 'dfe2e4')
                p.box('Glass', (X + .036, a + .07, .16), (X + .046, b - .07, DOORH - .12)); y = b - .035 if s < 0 else a + .035; p.rod('Metal', [(X - .05, y, .85), (X - .05, y, 1.30)], .014, 8, 'e2e4e6'); [p.rod('Metal', [(X - .05, y, z), (X + .02, y, z)], .008, 6, 'e2e4e6') for z in (.90, 1.25)]
        if k != 1: p.hits_box((L - .2, y0, 0), (L, y1, H))
        else: p.hits_box((L - .2, y0, 0), (L, d0, H)); p.hits_box((L - .2, d1, 0), (L, y1, H)); p.hits_box((L - .2, d0, DOORH), (L, d1, H))
    f((X + .003, -W, H - .06), (X + .003, W, H - .06), .12, .13); p.box('Granite', (L - .22, -W, 0), (L, W, .012), '6b6f72', skip='zyYX')
    for y in STRIPS: p.hits_box((L - .2, max(y - .7, -W), 0), (L, min(y + .7, W), H))
    p.box('Paint', (X - .02, -DOOR/2 - .3, DOORH + .07), (X + .06, DOOR/2 + .3, DOORH + .15), 'e8eaec')


PIECES = {'NizamiTop': top}
