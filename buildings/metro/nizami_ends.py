"""Both ends of the hall of Nizami station, the platforms beyond them, and the low hall in front of the escalators."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
import core
from core import Part, lin, turn, shapes
import nizami as nz
from posters import uv
from nizami import hall, phi, side, phi2, M, BAY, HALF, HALL, RISE, SPRING, TOP, GOLDEN, FLOOR, reveal, DARK, WHITE, CREAM, SEAM
from escalator import WALL, SHELF, VAULT, SLAT, LATH, collar

ESCALATORS, POET, STRETCH, LOW_HALL = 3.30 + HALF, BAY/2 + nz.OPEN/2 + .30, 7.25, 8.5
DOOR_W, DOOR_H, CUT = 4.87, 2.92, .50                 # opening to the escalators, its cut corners


def ceiling(y): return SPRING + RISE*np.sqrt(np.clip(1 - (np.asarray(y, float)/HALL)**2, 0, 1))


def end_wall(p, x, s, hole, tint=CREAM):
    """The wall that closes the hall at x and looks along s. hole: [(y, z), ...] the upper line of an opening from the middle outwards, for the half y > 0; it goes down to the floor (or to `foot`)."""
    ys = np.unique(np.r_[[q[0] for q in hole], np.linspace(0, hole[-2][0], 7), np.linspace(hole[-1][0], HALL*sin(1.2), 8), HALL*np.sin(np.linspace(1.2, pi/2, 7))]); T = 2.4; top = ceiling(ys); h = np.array(hole); low = np.where(ys <= h[-1, 0] + 1e-9, np.interp(ys, h[:, 0], h[:, 1]), -.02)
    for m in (1, -1):
        for i in range(len(ys) - 1):
            a, b = ys[i], ys[i + 1]; l0 = low[i] if b <= h[-1, 0] + 1e-9 else -.02; l1 = low[i + 1] if b <= h[-1, 0] + 1e-9 else -.02
            zs = [(l0, l1), (max(l0, min(SPRING, top[i])), max(l1, min(SPRING, top[i + 1]))), (top[i], top[i + 1])]
            for (z0, z1), (w0, w1) in zip(zs[:-1], zs[1:]):
                if w0 - z0 < 1e-6 and w1 - z1 < 1e-6: continue
                P = [(x, m*a, z0), (x, m*b, z1), (x, m*b, w1), (x, m*a, w0)]; F = [t for t in ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(np.cross(np.subtract(P[t[1]], P[t[0]]), np.subtract(P[t[2]], P[t[0]]))) > 1e-7]; p.oriented('Marble', P, [(s, 0, 0)]*4, [(q[1]/T, q[2]/T) for q in P], F, tint)


def after_last(x, y):
    k = .09; on = lambda v, c: abs(v - c) < k
    if y > 3.50: return y < 3.63
    if x < 1.42: return nz.pattern(x, y)
    return (x < 3.04 and on(y, 3.115)) or (on(x, 2.95) and y < 3.205) or (nz.pattern(x, y) and x < 1.60)


def escalator_end():
    p = Part('NizamiEndEscalators', 'End of the hall towards the escalators: x = 0 is the end wall with the wide opening, then plain wall, then half a pillar', seed=31); L = p.length = ESCALATORS
    for n, sy in enumerate((1, -1)):
        with p.at(M(-1, sy, L)):
            nz.cladding(p, hall, phi, kind='blank', x1=L); nz.cladding(p, side, phi2, kind='blank', x1=L); X = np.unique(np.r_[nz.NICHE, 1.35, 1.45, 1.55, 1.61, 1.645, 1.66, np.linspace(1.70, L, 7)]); nz.vault(p, 0, L, X); nz.outer(p, X); nz.floor(p, 300 + n, L, after_last, False)
        with p.at(M(1, sy)): nz.tubes(p, 1.4); nz.tubes(p, 3.9)
        p.hits_box((L - HALF, sy*HALL, 0), (L, sy*nz.OUT, 3)); p.hits_box((0, sy*HALL, 0), (L - HALF, sy*nz.OUT, 3)); p.hits_box((-.3, sy*DOOR_W/2, 0), (0, sy*HALL, 4))
        with p.at(M(1, sy)): nz.crossjoints(p, (.9, 1.8, 2.7))
    w, h, c = DOOR_W/2, DOOR_H, CUT; end_wall(p, 0., 1, [(0, h), (w - c, h), (w, h - c)])
    for sy in (1, -1):
        q = sorted((sy*(w + .10), sy*(HALL + .02))); p.box('Granite', (0, q[0], -.02), (.014, q[1], .17), DARK, skip='zx')
        line = [(sy*w, -.02), (sy*w, h - c), (sy*(w - c), h), (0, h)]; o = [(sy*(w + .10), -.02), (sy*(w + .10), h - c + .04), (sy*(w - c + .04), h + .10), (0, h + .10)]      # steel frame
        for i in range(3):
            P = lambda x, k: np.array([x, *k]); m = (0, 0, 1.4); f = .05; reveal(p, 'Metal', np.array([[P(f, line[i]), P(f, line[i + 1])], [P(f, o[i]), P(f, o[i + 1])]]), (9, 0, 1), '8d9093'); reveal(p, 'Metal', np.array([[P(0, line[i]), P(0, line[i + 1])], [P(f, line[i]), P(f, line[i + 1])]]), (0, 0, 1.2), '8d9093')
            out = np.array([0, *(np.array(o[i]) + o[i + 1])/2]); reveal(p, 'Metal', np.array([[P(0, o[i]), P(0, o[i + 1])], [P(f, o[i]), P(f, o[i + 1])]]), out + (out - np.array([0, *(np.array(line[i]) + line[i + 1])/2])), '8d9093')
    p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); return p


def poet_end():
    p = Part('NizamiEndPoet', 'The other end of the hall: half a pillar, the last passage, the end wall with the niche for the tall mosaic', seed=32); L = p.length = POET; stub = BAY - POET
    for n, sy in enumerate((1, -1)):
        with p.at(M(1, sy)): nz.quarter(p); nz.floor(p, 320 + n); nz.tubes(p, 1.2); nz.tubes(p, 3.6)
        with p.at(M(-1, sy, BAY)):
            nz.cladding(p, hall, phi, kind='stub', x1=stub); nz.cladding(p, side, phi2, kind='stub', x1=stub); nz.passage(p); nz.shells(p); X = np.array([stub, BAY/2 - GOLDEN]); nz.vault(p, 0, 0, X); nz.outer(p, np.unique(np.r_[X, np.linspace(1.605, HALF, 6), nz.PASS])); nz.floor(p, 330 + n, start=stub)
        p.hits_box((0, sy*HALL, 0), (HALF, sy*nz.OUT, 3)); p.hits_box((L - .3, sy*HALL, 0), (L, sy*nz.OUT, 3))
    nz.lights_of_shells(p); w = 1.275; low, high = 3.79, 4.07; end_wall(p, L, -1, [(0, high), (w, low)]); T = 2.4; d = .07
    for m in (1, -1):          # under and in the niche
        p.oriented('Marble', [(L, 0, -.02), (L, m*w, -.02), (L, m*w, .17), (L, 0, .17)], [(-1, 0, 0)]*4, [(q/T, r/T) for q, r in ((0, 0), (m*w, 0), (m*w, .17), (0, .17))], [(0, 1, 2), (0, 2, 3)], CREAM); p.oriented('Marble', [(L + d, 0, .17), (L + d, m*w, .17), (L + d, m*w, low), (L + d, 0, high)], [(-1, 0, 0)]*4, [(q/T, r/T) for q, r in ((0, 0), (m*w, 0), (m*w, 3.8), (0, 4))], [(0, 1, 2), (0, 2, 3)], 'd8ccb8')
        for a, b, t in (((0, .17), (m*w, .17), 3), ((m*w, .17), (m*w, low), 2), ((m*w, low), (0, high), 1)): reveal(p, 'Marble', np.array([[(L, *a), (L, *b)], [(L + d, *a), (L + d, *b)]]), (L, 0, 2.), 'e6dccb')
        q = sorted((m*(w + .37 + .92), m*(HALL + .02))); p.box('Granite', (L - .014, q[0], -.02), (L, q[1], .17), DARK, skip='zX'); q = sorted((0, m*(w + .35))); p.box('Granite', (L - .03, q[0], -.02), (L, q[1], .17), DARK, skip='zX' + ('y' if m > 0 else 'Y'))
    p.hits_box((L, -HALL, 0), (L + .3, HALL, 4)); p.hits_box((0, -FLOOR, -.3), (L, FLOOR, 0)); return p


def stretch():
    p = Part('NizamiSide', 'Platform beyond the ends of the hall, 7.25 m: plain wall, vault over the track, lamps. For the side y > 0; turn it by 180 degrees for the other', seed=33, limit=20000); L = p.length = STRETCH
    nz.cladding(p, side, phi2, kind='plain', x1=L); nz.outer(p, np.linspace(0, L, 9)); nz.platform_floor(p, nz.slabs(0, L, .60), p.r); [nz.tubes(p, x) for x in (L/6, L/2, L*5/6)]; p.hits_box((0, nz.OUT - .4, 0), (L, nz.OUT, 3)); p.hits_box((0, nz.OUT, -.3), (L, FLOOR, 0)); return p


def low_hall():
    """From the opening in the end wall to the escalators."""
    p = Part('NizamiFoot', 'Low hall between the platform and the escalators, 8.5 m: opening lined with steel and gilt lattice, stone walls, vault of white slats. x = 0 lies at the hall of the platforms', seed=34, limit=30000); L = p.length = LOW_HALL; w, h, c, D = DOOR_W/2, DOOR_H, CUT, 1.35; W, S0, UP = 3.35, 2.20, 2.05
    line = [(w, -.02), (w, h - c), (w - c, h), (0, h)]
    for m in (1, -1):
        for a, b in zip(line[:-1], line[1:]):
            for x0, x1, t in ((0, .28, '9a9da0'), (.28, 1.07, None), (1.07, D, '9a9da0')):
                if t is None and a[0] == b[0]: reveal(p, 'Paint', np.array([[(x0, m*(a[0] + .05), a[1]), (x0, m*(b[0] + .05), b[1])], [(x1, m*(a[0] + .05), a[1]), (x1, m*(b[0] + .05), b[1])]]), (.6, 0, 1.2), '8f5f2c'); [reveal(p, 'Metal', np.array([[(x, m*a[0], a[1]), (x, m*b[0], b[1])], [(x, m*(a[0] + .05), a[1]), (x, m*(b[0] + .05), b[1])]]), (.67, 0, 1), '9a9da0') for x in (x0, x1)]; continue
                reveal(p, 'Metal', np.array([[(x0, m*a[0], a[1]), (x0, m*b[0], b[1])], [(x1, m*a[0], a[1]), (x1, m*b[0], b[1])]]), (.6, 0, 1.2), t or '9a9da0')
        n = 5; g = (h - c - .10)/n; e = .79/3      # lattice in the cheeks
        for j in range(n):
            for i in range(3):
                x, z = .28 + i*e, .08 + j*g; Q = lambda a, b: (x + a*e, m*w, z + b*g); N = (0, -m, 0)
                for a, b in (((0, 0), (1, 0)), ((0, 0), (.5, .5)), ((1, 0), (.5, .5)), ((0, 1), (.5, .5)), ((1, 1), (.5, .5)), ((.5, .2), (.8, .5)), ((.8, .5), (.5, .8)), ((.5, .8), (.2, .5)), ((.2, .5), (.5, .2))) + ((((0, 0), (0, 1)),) if i else ()): o = .0006*(int(a[0]*7 + a[1]*13 + b[0]*5 + b[1]*3) % 5); p.bar('Paint', np.array(Q(*a)) + np.array(N)*o, np.array(Q(*b)) + np.array(N)*o, .020, .045, N, 'c08a48', True)
        q = sorted((m*w, m*(w + .05))); p.box('Granite', (.28, q[0], -.02), (1.07, q[1], .08), '3d4144', skip='zxX' + ('Y' if m > 0 else 'y'))
        # step from the opening to the wider hall, facing the escalators
        q = np.linspace(0, pi/2, 17); arch = [(W*sin(t), S0 + UP*cos(t)) for t in q]; T = 2.4
        ys = np.unique(np.r_[0, w - c, w, [k[0] for k in arch]]); top = lambda y: S0 + UP*sqrt(max(0, 1 - (y/W)**2)); low = lambda y: h if y <= w - c + 1e-9 else h - (y - w + c)
        for a, b in zip(ys[:-1], ys[1:]): l0, l1 = (low(a), low(b)) if b <= w + 1e-9 else (-.02, -.02); P = [(D, m*a, l0), (D, m*b, l1), (D, m*b, top(b)), (D, m*a, top(a))]; p.oriented('Marble', P, [(1, 0, 0)]*4, [(k[1]/T, k[2]/T) for k in P], [(0, 1, 2), (0, 2, 3)], 'f1e9de')
        f = lambda y, z0, z1, mat, t, o=0.: p.sheet(mat, lambda A, B: np.stack([A, np.full_like(A, m*(y - o)), B], -1), *np.meshgrid(np.linspace(D, L, 7), [z0, z1]), (0, -m, 0, 0), t); f(W, -.02, 1.98, 'Marble', 'dcdedd'); q = sorted((m*W, m*(W - .02))); p.box('Granite', (D, q[0], -.02), (L, q[1], .16), '2f3133', skip='zxX' + ('Y' if m > 0 else 'y')); q = sorted((m*W, m*(W - .05))); p.box('Granite', (D, q[0], 1.98), (L, q[1], S0), '2f3133', skip='xX' + ('Y' if m > 0 else 'y'))
        for k in range(4): x = D + .9 + k*1.75; q = sorted((m*(W - .02), m*(W - .14))); p.box('Paint', (x - .55, q[0], S0), (x + .55, q[1], S0 + .05), 'd8dadc'); p.box('Lamp', (x - .52, q[0] + .015, S0 + .045), (x + .52, q[1] - .015, S0 + .062), skip='z'); p.light((x, m*(W - .09), S0 + .075), (1.0, .08), 4200, 3800, look=[0., round(-m*.35, 3), .94])
        p.hits_box((0, m*w, 0), (D, m*(w + .5), 3)); p.hits_box((D, m*W, 0), (L, m*(W + .4), 3)); p.hits_box((D - .3, m*w, 0), (D, m*W, 3))
    # vault of slats
    P = lambda x, q, o=0.: np.stack([x, (W - o)*np.cos(q), S0 + (UP - o)*np.sin(q)], -1); n = 34; e = np.linspace(0, pi, n + 1); g = .0010; X = np.array([D, L])
    for i in range(n): m = (e[i] + e[i + 1])/2; toward = lambda q: (0, -cos(q), -sin(q), 0); p.sheet('Paint', P, *np.meshgrid(X, [e[i] + g, m, e[i + 1] - g]), toward(m), lin(SLAT)*p.r.uniform(.95, 1.03)); p.sheet('Paint', P, *np.meshgrid(X, [max(e[i] - g, 0), e[i] + g]), toward(m), '6a6b6d')
    p.sheet('Paint', P, *np.meshgrid(X, [pi - g, pi]), toward(pi), '6a6b6d'); q = np.linspace(0, pi, 31)
    for x in (D + .04, 3.2, 5.4, 7.6):
        a, b = np.full(31, x - .035), np.full(31, x + .035)
        for U, V, t in ((P(a, q, .03), P(b, q, .03), (x, 0, 1)), (P(a, q), P(a, q, .03), (x - 1, 0, 1)), (P(b, q), P(b, q, .03), (x + 1, 0, 1))): reveal(p, 'Paint', np.stack([U, V]), t, LATH)
    Y = nz.slabs(-W, W, .60); Xf = np.r_[0, nz.slabs(D, L, .60)]; Yo = Y[np.abs(Y) < w - .05]; p.tiles('Granite', Xf[1:], Y, 0., lambda i, j: lin('d2ccc3')*p.r.uniform(.88, 1.08)); p.tiles('Granite', [0, .675, D], np.r_[-w, Yo, w], 0., lambda i, j: lin('6a6460')*p.r.uniform(.88, 1.08))
    p.hits_box((0, -W, -.3), (L, W, 0)); return p


def poet_picture():
    p = Part('NizamiPoet', 'The tall mosaic at the end of the hall, 2.5 by 3.9 m with a low gable. y = 0 is its back, it looks to -y, z = 0 its lower edge', seed=35, limit=200); w, a, b, d = 1.262, 3.605, 3.885, .030; u = uv('poet'); O = [(-w, .004), (w, .004), (w, a), (0, b), (-w, a)]; k = (u[2] - u[0])/2.56; q = [(u[0] + (x + 1.28)*k, u[1] + z*k) for x, z in O]
    p.poly('Print', [(x, -d, z) for x, z in O], q)
    for (x0, z0), (x1, z1) in zip(O, O[1:] + O[:1]): p.poly('Marble', [(x0, 0, z0), (x1, 0, z1), (x1, -d, z1), (x0, -d, z0)], None, 'd8c9b4')
    return p


PIECES = {'NizamiPoet': poet_picture, 'NizamiEndEscalators': escalator_end, 'NizamiEndPoet': poet_end, 'NizamiSide': stretch, 'NizamiFoot': low_hall}
