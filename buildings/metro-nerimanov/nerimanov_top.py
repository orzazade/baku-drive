"""Nəriman Nərimanov: the stairs with the mosaic over the opening, the hall with the turnstiles, the passage with the slanting niches, signs."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
from core import Part, lin, turn, shapes
import stations as st, shallow as sh
from stations import flat
from nerimanov_print import uv

SAND, GREY, TERRAZZO, STEP = 'dcc79c', '8d8986', 'd6cfa6', '74787f'
SLOPE = (6.4, 5.35)


# ---- stairs
def rest(p, x0, x1, z):
    """A landing of broken slabs, red, brown and grey, in pale mortar."""
    r = p.r; S = sh.SIDE; nx, ny = 4, 17; X, Y = np.linspace(x0, x1, nx + 1), np.linspace(-S, S, ny + 1); flat(p, 'Paint', [(x0, -S, z - .004), (x1, -S, z - .004), (x1, S, z - .004), (x0, S, z - .004)], (0, 0, 1), 'a39c92'); flat(p, 'Granite', [(x0, -S, z), (x0 + .011, -S, z), (x0 + .011, S, z), (x0, S, z)], (0, 0, 1), '86898b')
    P = np.stack(np.meshgrid(X, Y, indexing='ij'), -1); J = r.uniform(-.13, .13, P.shape); J[0, :, 0] = J[-1, :, 0] = 0; J[:, 0, 1] = J[:, -1, 1] = 0; P = P + J
    for i in range(nx):
        for j in range(ny):
            Q = np.array([P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]); c = Q.mean(0); parts = [Q]
            turn_ = lambda q: min((q[(i + 1) % len(q)][0] - q[i][0])*(q[(i + 2) % len(q)][1] - q[i][1]) - (q[(i + 1) % len(q)][1] - q[i][1])*(q[(i + 2) % len(q)][0] - q[i][0]) for i in range(len(q))); cut = [[q[[0, 1, 2]], q[[0, 2, 3]]] for q in (Q, np.roll(Q, 1, 0))]; good = [c for c in cut if min(map(turn_, c)) > .002]          # a slab must not be hollow at a corner
            if r.random() < .45 or turn_(Q) < .002: parts = good[int(r.integers(len(good)))]
            for q in parts: c = q.mean(0); q = c + (q - c)*(1 - .010/np.maximum(np.linalg.norm(q - c, axis=1), .05))[:, None]; q[:, 0] = np.maximum(q[:, 0], x0 + .012); flat(p, 'Granite', [(*v, z) for v in q], (0, 0, 1), lin(('b4583e', 'a64e38', '8a4a3a', '7a7f84', '666a70', '9c5a48')[int(r.integers(6))])*r.uniform(.82, 1.12))


def mosaic(p, x, z0, z1):
    """Our mosaic on a shallow box over the opening, dark red strip under it."""
    S = sh.SIDE; a, b = z0 + .24, SLOPE[1] - .02; u = uv('mosaic'); o = x + .16; flat(p, 'Paint', [(x, -S, z0), (o, -S, z0), (o, S, z0), (x, S, z0)], (0, 0, -1), '4a2018'); flat(p, 'Paint', [(o, -S, z0), (o, S, z0), (o, S, a), (o, -S, a)], (1, 0, 0), '6a2219')
    p.oriented('Print', [(o, -S, a), (o, S, a), (o, S, b), (o, -S, b)], [(1, 0, 0)]*4, [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff'); p.box('Metal', (o, -S, a - .012), (o + .014, S, a + .012), 'b59a55', skip='xyY'); flat(p, 'Paint', [(x, -S, b), (o, -S, b), (o, S, b), (x, S, b)], (0, 0, 1), '4a2018')
    p.light((o + 1.6, 0, 5.2), (.3, 4.5), 2600, 4300, look=[-1., 0., -.35])


def well(): return sh.well('NerimanovStairs', 'Stairs from the platform to the hall, three flights of eleven, twelve and eleven steps, 6 m wide, landings of broken red and grey slabs, fire-coloured marble, short wooden rails; over the opening a mosaic of our own', dict(wall=('MarbleFire', 'ffffff'), end=('MarbleWhite', 'eceae6'), step='86898b', rest=rest, rail='a3562a', warm=4500), flights=(11, 12, 11), land=1.4, art=mosaic, slope=SLOPE)


# ---- hall (no free photo: a guess in the stones of the passage)
def tone(r, k, y, a, b):
    if b - a < 1: return ('Granite', lin(STEP)*r.uniform(.88, 1.1))
    return ('Granite', lin(STEP if abs(y) < sh.ROW and k % 9 in (0, 4) else TERRAZZO)*r.uniform(.94, 1.12))


def slabs(p, s):
    """Grey rectangles let into the sand-coloured walls, thin joints."""
    y = s*sh.HW; r = np.random.default_rng(5 + s); look = (0, -s, 0)
    for i in range(9):
        w = float(r.choice([.6, .9, 1.2])); x = .5 + i*1.75 + r.uniform(0, .4); z = float(r.choice([.24, .72, 1.45, 2.1]))
        if x + w < 16.3: sh.inlay(p, lambda u, v, o: (u, y - s*o, v), [(x, z), (x + w, z), (x + w, z + .45), (x, z + .45)], look, 'Granite', GREY, .004)


def hall(): return sh.hall('NerimanovHall', 'Hall with the turnstiles, 22 by 17 m, a guess in the stones of the passage: sand-coloured walls with grey rectangles, pillars of white marble, yellow terrazzo with grey bands, way in from the passages at y = 8.5', dict(wall=('Granite', SAND), pillar=('MarbleWhite', 'f2f0ec'), floor=tone, skirt='6f6c60', warm=4000), art=slabs, street_sign=lambda p, x, y: p.box('Print', (x - .55, y - .04, 2.40), (x + .55, y, 2.62), faces={'y': (uv('open'), None, None)}, skip='Y'))


# ---- the passage that belongs to this station
def passage():
    """Not laid in station.json: it goes in the place of a Passage of underpass/, 5 m wide."""
    L, W, H, B = 6., 2.5, 2.75, 2.45; p = Part('NerimanovPassage', 'Six metres of the passage under the street, 5 m wide, as it looks at this station: sand stone with grey rectangles, slanting niches lit at one edge with a picture in a frame, white beams, yellow terrazzo with grey steps. Repeats along x', seed=9, limit=9000); p.length = L; r = p.r; D = .16
    for s in (1, -1):
        P = lambda x, d, z: (x, s*(W + d), z); look = (0, -s, 0)
        for m, c in enumerate((1.5, 4.5)):
            x0, x1, z0, z1 = c - 1.5, c + 1.5, .22, H; g = (1 if m else -1)*.10; N = [(c - .52 - g, .98 - .10*m), (c + .48 - g, .90 + .08*m), (c + .52 + g, 1.86), (c - .42 + g, 1.90 - .06*m)]; F = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            for k in range(4):
                a, b, u, v = N[k], N[(k + 1) % 4], F[(k + 1) % 4], F[k]; flat(p, 'Granite', [P(v[0], 0, v[1]), P(u[0], 0, u[1]), P(b[0], 0, b[1]), P(a[0], 0, a[1])], look, SAND); q = np.array(b) - a; n = np.array([-q[1], q[0]])/np.hypot(*q); flat(p, 'Paint', [P(a[0], 0, a[1]), P(b[0], 0, b[1]), P(b[0], D, b[1]), P(a[0], D, a[1])], (n[0], 0, n[1]), '8b8d94', axes=(1, 2) if abs(q[0]) < .5 else (0, 1))
                if k in ((3, 0) if m else (1, 2)): e = .045; A, B_ = np.array(a), np.array(b); I = [A, B_, B_ + n*e, A + n*e]; p.oriented('Lamp', [P(*[v[0], D - .008, v[1]]) for v in I], [look]*4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], 'ffffff')
            flat(p, 'Paint', [P(v[0], D, v[1]) for v in N], look, '77767c'); p.light(P(c, .06, 1.4), (.9, .9), 1500, 6000, look=[0., -float(s), 0.]); w, h = .34, .285; u = uv(f'look{(m + (s < 0)*2) % 4}')
            with p.at(turn(z=0 if s > 0 else 180, at=(c, s*(W + D - .002), 1.40))): p.box('Metal', (-w - .03, -.05, -h - .03), (w + .03, -.001, h + .03), 'd5d7da', skip='Y'); p.poly('Print', [(-w, -.052, -h), (w, -.052, -h), (w, -.052, h), (-w, -.052, h)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
        for x, z, w, h in ((.02, 1.45, .72, .50), (2.12, .40, .95, .48), (2.62, 1.92, .85, .46), (5.12, .30, .86, .52), (2.30, 1.20, .88, .44)): O = [(x, z), (x + w, z), (x + w, z + h), (x, z + h)]; flat(p, 'Granite', [P(u, -.004, v) for u, v in O], look, GREY)
        q = sorted((s*W, s*(W - .02))); p.box('Granite', (0, q[0], -.02), (L, q[1], .22), 'b9b28c', skip='zxX' + ('Y' if s > 0 else 'y')); p.hits_box((0, s*W, 0), (L, s*(W + .3), H))
    grey = {(1, 3), (2, 3), (2, 4), (3, 4), (3, 3), (4, 3), (4, 2), (5, 2), (5, 3), (6, 3), (6, 4), (7, 4), (0, 4), (0, 3), (1, 6), (5, 0)}
    for i in range(8):
        for j in range(8): x, y = i*.75, -W + j*.625; k = (i, j) in grey; flat(p, 'Granite', [(x, y, 0), (x + .75, y, 0), (x + .75, y + .625, 0), (x, y + .625, 0)], (0, 0, 1), lin(STEP if k else TERRAZZO)*r.uniform(.94, 1.12))
    p.sheet('Paint', lambda a, b: np.stack([a, b, np.full_like(a, H)], -1), *np.meshgrid(np.linspace(0, L, 4), np.linspace(-W, W, 3)), (0, 0, -1, 0), 'efece0')
    for i in range(6): x = .5 + i; p.box('Paint', (x - .17, -W, B), (x + .17, W, H), 'f3efe2', skip='ZyY')
    for x in (0., 1., 2., 3., 4., 5.): p.box('Lamp', (x + .06 if x == 0 else x - .03, -1.2, H - .03), (x + .12 if x == 0 else x + .03, 1.2, H - .001), skip='Z'); p.light((x + .1, 0, H - .05), (.08, 2.2), 2400, 4000)
    p.hits_box((0, -W, -.3), (L, W, 0)); return p


# ---- signs
def screen():
    p = Part('NerimanovScreen', 'Screen on two rods from the ceiling of the platform hall, both sides: next trains, line, this station. z = 0 is its lower edge', seed=6, limit=200); w, h = 1.40, .84
    for s in (0, 180):
        with p.at(turn(z=s)): p.box('Paint', (-w/2 - .03, -.07, -.03), (w/2 + .03, 0, h + .03), 'e4e5e6', skip='Y'); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0715); p.light((0, -.12, .4), (1.2, .7), 350, 7000, look=[0., -1., 0.])
    [p.rod('Metal', [(x, 0, h), (x, 0, 1.92)], .014, 8, 'c4c7c9') for x in (-.12, .12)]; return p


def board(name, k, w, h, what):
    p = Part(name, what, seed=7, limit=60); p.box('Paint', (-w/2, -.10, 0), (w/2, .10, h), 'e6e6e4', faces={'y': (uv(k), 'Print', None), 'Y': (uv(k), 'Print', None)}); p.light((0, -.14, h/2), (w*.9, h*.8), 260, 5500, look=[0., -1., 0.]); [p.box('Metal', (x - .012, -.012, h), (x + .012, .012, h + .22), 'b9bbbd', skip='zZ') for x in (-w/3, w/3)]; return p


PIECES = {'NerimanovStairs': well, 'NerimanovHall': hall, 'NerimanovPassage': passage, 'NerimanovScreen': screen, 'NerimanovTrains': lambda: board('NerimanovTrains', 'trains', 1.5, .50, 'Lit board over the stairs: which side for which stations. Hangs from the ceiling, z = 0 is its lower edge'), 'NerimanovTrains2': lambda: board('NerimanovTrains2', 'trains2', 1.5, .50, 'The same board for the stairs at x = 0, where left and right change places'), 'NerimanovExit': lambda: board('NerimanovExit', 'exit', 1.7, .57, 'Lit board: way out and what lies outside. Hangs, z = 0 is its lower edge')}
