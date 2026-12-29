"""Where the trains run: rails, tunnel, edge of the platform, the wall behind the track. For all stations.

Track, Tunnel and TunnelMouth: y = 0 is the middle of the track, the platform lies at -y, the third rail at +y. PlatformEdge: y = 0 is the edge, the platform at -y.
TrackWall: y = 0 is its face, it looks to -y. For the other track of a station turn them by 180 degrees. Top of the rail at z = -1.1."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
from core import Part, lin, turn, circle, shapes

RAIL, GAUGE, BED, LOW = -1.10, 1.52, -1.30, -1.95      # top of the rail, between the heads, top of the concrete, foot of everything
ROUND, UP = 2.55, .45                                 # the tunnel: radius, height of its middle
STEEL, RUST, DUST = '8f8d8a', '4a3b31', '5b554d'


def rail(p, L, y, z=RAIL):
    """A P50 rail, 152 mm high, with a bright head."""
    h = [(-.066, -.152), (.066, -.152), (.066, -.142), (.012, -.122), (.009, -.042), (.035, -.032), (.035, -.006), (.028, 0), (-.028, 0), (-.035, -.006), (-.035, -.032), (-.009, -.042), (-.012, -.122), (-.066, -.142)]; q = [(y + a, z + b) for a, b in h]; n = len(q)
    for i in range(n):
        a, b = q[i], q[(i + 1) % n]; top = i in (6, 7, 8); p.sheet('Metal' if top else 'Paint', lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid([0, L], [0, 1.]), (0, b[1] - a[1], a[0] - b[0], 0), 'c9c8c6' if i == 7 else '8c8782' if top else RUST)


def track():
    p = Part('Track', 'Ten metres of track: rails 1.52 m apart on short sleepers in concrete, gutter in the middle, third rail under its cover', seed=11, limit=9000); L = p.length = 10.; r = p.r
    line = [(-1.95, LOW), (-1.95, BED), (-.44, BED), (-.40, BED - .32), (.40, BED - .32), (.44, BED), (1.95, BED), (1.95, LOW)]
    for a, b in zip(line[1:-2], line[2:-1]): p.sheet('Concrete', lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid(np.linspace(0, L, 11), [0, 1.]), (0, a[1] - b[1], b[0] - a[0], 0), None, lambda A, B: np.stack([A/2, (a[0] + (b[0] - a[0])*B)/2 + B*.2], 2), tints=np.array([lin('3b3733' if abs(a[0] + b[0]) > .5 else '2a2725')*k for k in r.uniform(.8, 1.15, 22)]))
    for y in (-.795, .795): rail(p, L, y)
    for i in range(16):
        x = (i + .5)*L/16
        for y in (-.795, .795):
            p.box('Concrete', (x - .125, y - .33, BED - .02), (x + .125, y + .33, BED + .035), lin('4d3a2b')*r.uniform(.7, 1.2), skip='z')
            p.box('Paint', (x - .08, y - .17, BED + .03), (x + .08, y + .17, BED + .055), '3d342d', skip='z')
            for s in (-1, 1): p.box('Paint', (x - .035, y + s*.10 - .035, BED + .05), (x + .035, y + s*.10 + .035, BED + .085), '55483c', skip='z')
    # third rail: hangs from brackets, taken from below, under a cover
    y, z = 1.45, RAIL + .16
    p.prism('Metal', [(y - .04, z - .02), (y + .04, z - .02), (y + .04, z), (y + .01, z + .02), (y + .01, z + .08), (y - .01, z + .08), (y - .01, z + .02), (y - .04, z)], 0, L, 'x', 'a9a6a2', (False, False))
    p.prism('Paint', [(y - .10, z + .02), (y - .085, z + .02), (y - .085, z + .10), (y + .085, z + .10), (y + .085, z + .02), (y + .10, z + .02), (y + .10, z + .115), (y - .10, z + .115)], 0, L, 'x', 'c8bfa6', (False, False))
    for i in range(4):
        x = 1.25 + 2.5*i; p.box('Paint', (x - .028, y + .10, BED - .02), (x + .028, y + .158, z + .14), '4b4a49', skip='z'); p.box('Paint', (x - .03, y - .11, z + .115), (x + .03, y + .16, z + .145), '4b4a49'); p.box('Paint', (x - .04, y - .02, z + .07), (x + .04, y + .02, z + .10), '7b3a26')
    p.hits_box((0, -1.95, LOW), (L, 1.95, BED)); p.hits_box((0, y - .1, BED), (L, y + .16, z + .145)); p.more['rail_top'] = RAIL; return p


def ring_angles(n=28): return np.linspace(0, tau, n + 1)


def lining(p, L, x0=0., seed=0):
    """Concrete rings one metre wide with open joints, darker towards the ground."""
    r = np.random.default_rng(seed); g = .022; n = 28; A = ring_angles(n); T = shapes.TILE['Concrete']
    for i in range(int(round(L))):
        prof = [(x0 + i, .05), (x0 + i + .006, .05), (x0 + i + g, 0), (x0 + i + 1 - g, 0), (x0 + i + 1 - .006, .05), (x0 + i + 1, .05)]; tone = np.array([r.normal(1, .10) for _ in range(7)])
        for (a, da), (b, db) in zip(prof[:-1], prof[1:]):
            f = lambda q, t: np.stack([a + (b - a)*t, (ROUND + da + (db - da)*t)*np.cos(q), UP + (ROUND + da + (db - da)*t)*np.sin(q)], -1); Q, B = np.meshgrid(A, [0, 1.]); deep = da > 0 and db > 0
            k = np.where(np.sin(Q) < -.3, .55, .8 + .2*np.sin(Q))*tone[(np.arange(n + 1)*7//n) % 7]; p.sheet('Concrete', f, Q, B, ((a + b)/2, 0, UP), None, lambda q, t: np.stack([q*ROUND/T, (a + (b - a)*t)/T], 2), tints=k[..., None]*lin('201d1b' if deep else '77706a'))
        for k in range(7):          # joints between the blocks of a ring
            q = (k + (i % 2)*.5)/7*tau; c, s = cos(q), sin(q)
            if s < -.55: continue
            u = np.array([0, c, s]); v = np.array([0, -s, c]); m = np.array([0, 0, UP]) + u*(ROUND - .004); p.poly('Concrete', [m + [x0 + i + .03, 0, 0] - v*.007, m + [x0 + i + .03, 0, 0] + v*.007, m + [x0 + i + .97, 0, 0] + v*.007, m + [x0 + i + .97, 0, 0] - v*.007], None, '1d1b19')


def cables(p, L, side, z0, n=5, x0=0., wall=None, step=1.):
    """Bundles of cables on brackets. side: -1 or 1; wall: distance of the wall at a height."""
    r = np.random.default_rng(int(531 + side*7 + round(z0*100)))
    for i in range(n):
        z = z0 + i*.13; y = side*(wall(z) - .085); rad = float(r.choice([.018, .024, .030])); sag = r.uniform(.008, .022); xs = np.linspace(0, L, int(L/step)*4 + 1); P = np.stack([x0 + xs, np.full(len(xs), y), z + .02 + rad - sag*np.sin(pi*((xs/step) % 1))**2], 1)
        for q in range(6):
            a, b = q/6*tau, (q + 1)/6*tau; p.sheet('Paint', lambda A, B: np.stack([A, y + rad*np.cos(B), np.interp(A, P[:, 0], P[:, 2]) + rad*np.sin(B)], -1), *np.meshgrid(P[:, 0], [a, b]), (0, cos((a + b)/2), sin((a + b)/2), 0), ('252527', '2b2422', '34302c')[int(r.integers(3))])
    for k in range(int(L/step)):
        x = x0 + (k + .5)*step; zz = z0 - .06
        with p.at(turn()): 
            for i in range(n): z = z0 + i*.13; w = wall(z); q = sorted((side*(w - .13), side*(w + .03))); p.box('Paint', (x - .012, q[0], z - .012), (x + .012, q[1], z + .004), '47423d')
            w = max(wall(z0 + i*.13) for i in range(n)); q = sorted((side*(min(wall(z0), wall(z0 + n*.13)) - .012), side*(w + .02))); p.box('Paint', (x - .02, q[0], zz), (x + .02, q[1], z0 + n*.13 - .06), '47423d')


def curve(z): return sqrt(max(ROUND**2 - (z - UP)**2, .01))


def tunnel():
    p = Part('Tunnel', 'Ten metres of tunnel for one track, 5.1 m wide inside: concrete rings, cables, a pipe, one lamp. Put Track inside', seed=12, limit=16000); L = p.length = 10.; lining(p, L, 0, 12); cables(p, L, 1, -.35, 6, wall=curve); cables(p, L, -1, .15, 4, wall=curve)
    for q in range(8): a, b = q/8*tau, (q + 1)/8*tau; y, z = -2.02, -.62; p.sheet('Paint', lambda A, B: np.stack([A, y + .055*np.cos(B), z + .055*np.sin(B)], -1), *np.meshgrid([0, L], [a, b]), (0, cos((a + b)/2), sin((a + b)/2), 0), '6e2f22')
    for x in (2.5, 7.5): p.box('Paint', (x - .02, -2.32, -.70), (x + .02, -1.95, -.67), '47423d')
    wall_lamp(p, 5., -(curve(1.35) - .05), 1.35); p.hits_box((0, -ROUND - .3, LOW), (L, -1.95, UP + ROUND)); p.hits_box((0, 1.95, LOW), (L, ROUND + .3, UP + ROUND)); return p


def wall_lamp(p, x, y, z, lumen=1600):
    s = 1 if y < 0 else -1; q = sorted((y - s*.05, y + s*.06)); p.box('Paint', (x - .10, q[0], z - .07), (x + .10, q[1], z + .07), '3a3a3a'); q = sorted((y + s*.06, y + s*.13)); p.box('Lamp', (x - .07, q[0] - (0 if s > 0 else 0), z - .045), (x + .07, q[1], z + .045), skip='y' if s > 0 else 'Y')
    p.light((x, y + s*.17, z), (.14, .09), lumen, 3000, look=[0., float(s), -.2])


def mouth(name='TunnelMouth', what='', y0=-4.75, y1=2.45, z1=4.60, tint='f1e9de', lap=.02):
    """y0, y1, z1: how far the front reaches; tint: its stone."""
    p = Part(name, what or 'End wall of a platform with the opening for the train. The front is larger than any hall we have and lies at x = 0; the tunnel begins at x = 1', seed=13, limit=4000); p.length = 1.
    a, spring, z0 = 1.95, .90, -2.20; q = np.linspace(pi, 0, 19); arch = [(-a, z0)] + [(a*cos(t), spring + a*sin(t)) for t in q] + [(a, z0)]
    # front and back: fields between the arch and the frame
    def face(x, s):
        for (u0, v0), (u1, v1) in zip(arch[1:-2], arch[2:-1]): p.oriented('Marble', [(x, u0, v0), (x, u1, v1), (x, u1, z1), (x, u0, z1)], [(s, 0, 0)]*4, [(u/2.4, v/2.4) for u, v in ((u0, v0), (u1, v1), (u1, z1), (u0, z1))], [(0, 1, 2), (0, 2, 3)], tint if s < 0 else '6f6962')
        for u0, u1 in ((y0, -a), (a, y1)):
            for v0, v1 in ((z0, spring), (spring, z1)): p.oriented('Marble', [(x, u0, v0), (x, u1, v0), (x, u1, v1), (x, u0, v1)], [(s, 0, 0)]*4, [(u/2.4, v/2.4) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], [(0, 1, 2), (0, 2, 3)], tint if s < 0 else '6f6962')
    face(0., -1); face(1., 1); A = np.arange(len(arch)); P = np.array(arch); f = lambda i, x: np.stack([x, np.interp(i, A, P[:, 0]), np.interp(i, A, P[:, 1])], -1); p.sheet('Concrete', f, *np.meshgrid(A, [0., 1.]), (.5, 0, .3), '8a847c', lambda i, x: np.stack([i*.3, x], 2))
    rim = [np.array([(-a - .16, 0.)] + [((a + .16)*cos(t), spring + (a + .16)*sin(t)) for t in q] + [(a + .16, z0)]), np.array([(-a, 0.)] + [(a*cos(t), spring + a*sin(t)) for t in q] + [(a, z0)])]      # frame of dark stone
    for i in range(len(rim[0]) - 1):
        o0, o1, i0, i1 = rim[0][i], rim[0][i + 1], rim[1][i], rim[1][i + 1]; k = lambda x, r: (x, *r); mid = np.array([-.03, *((o0 + o1 + i0 + i1)/4)])
        for quad, n in (([k(-.03, o0), k(-.03, o1), k(-.03, i1), k(-.03, i0)], (-1, 0, 0)), ([k(-.03, o0), k(-.03, o1), k(0, o1), k(0, o0)], (0, *(o0 + o1 - i0 - i1))), ([k(-.03, i0), k(-.03, i1), k(0, i1), k(0, i0)], (0, *(i0 + i1 - o0 - o1)))): n = np.array(n, float); n = n/np.linalg.norm(n); p.oriented('Granite', quad, [n]*4, [(c[1], c[2]) for c in quad], [(0, 1, 2), (0, 2, 3)], '4a4c4e')
    p.box('Concrete', (0, -a - lap, z0), (.998, -1.42, -.002), '6c665e', skip='xz' if lap else 'xyz'); p.box('Granite', (-.022, y0, .0), (0., -a - .16, .17), '3d4144', skip='zX')
    p.hits_box((0, y0, z0), (1, -a, z1)); p.hits_box((0, a, z0), (1, y1, z1)); p.hits_box((0, -a, z0), (1, -1.42, 0)); return p


def mouth_left(name='TunnelMouthLeft', what='The same as TunnelMouth with the platform at +y', **k):
    """The same end wall for a platform on the other hand, at +y."""
    q = mouth(**k); p = Part(name, what, seed=13, limit=4000); p.length = 1.; F = np.diag([1., -1., 1.])
    for m, L in q.S.items(): p.S[m] = [(V@F, N@F, UV, C, T[:, ::-1]) for V, N, UV, C, T in L]
    p.hits = [dict(middle=[h['middle'][0], -h['middle'][1], h['middle'][2]], size=h['size']) for h in q.hits]; return p


def tunnel_end():
    p = Part('TunnelEnd', 'Two more metres of tunnel and a black wall: here the built part stops', seed=14, limit=4000); p.length = 2.; lining(p, 2, 0, 14); A = ring_angles(); P = [(2., (ROUND + .05)*cos(t), UP + (ROUND + .05)*sin(t)) for t in A[:-1]]; p.oriented('Concrete', P, [(-1, 0, 0)]*len(P), [(q[1]/2, q[2]/2) for q in P], [(0, i, i + 1) for i in range(1, len(P) - 1)], '050505')
    p.hits_box((2, -2.6, LOW), (2.3, 2.6, 3)); return p


def edge():
    p = Part('PlatformEdge', 'Six metres of platform edge: rough edge stones, white line, the concrete under it', seed=15, limit=3000); L = p.length = 6.; r = p.r; X = np.linspace(0, L, 11); Y = np.array([-.60, -.50, -.40, 0.])
    p.tiles('Granite', X, Y, 0., lambda i, j: ('Paint', lin('e9e7e0')*r.uniform(.8, .92)) if j == 1 else lin('9a9a97' if j == 2 else '8c8c8a')*max(.6, r.normal(.95, .07)))
    for k in range(6): y = -.33 + k*.055; p.box('Granite', (0, y - .010, 0), (L, y + .010, .004), 'b4b3ae', skip='xXz')      # ribs one feels through the shoe
    line = [(0, 0), (0, -.16), (-.32, -.22), (-.32, LOW)]
    for (a, b), t in zip(zip(line[:-1], line[1:]), ('77756f', '3b3733', '35312d')): p.sheet('Granite' if a[0] == b[0] == 0 else 'Concrete', lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid(X, [0, 1.]), (0, 1, -.4, 0), None, lambda A, B: np.stack([A/2, (a[1] + (b[1] - a[1])*B)/2], 2), tints=np.array([lin(t)*k for k in r.uniform(.8, 1.1, 22)]))
    p.box('Paint', (0, .0, -.13), (L, .035, -.05), '1c1c1d', skip='xXy'); p.hits_box((0, -.6, LOW), (L, 0, 0)); return p


def wall_(p, L, kind):
    r = p.r; f = lambda y0, z0, y1, z1, mat, tint, n=(0, -1, 0): p.sheet(mat, lambda A, B: np.stack([A, y0 + (y1 - y0)*B, z0 + (z1 - z0)*B], -1), *np.meshgrid(np.linspace(0, L, 7), [0, 1.]), (*n, 0), tint, lambda A, B: np.stack([A/shapes.TILE[mat], (z0 + (z1 - z0)*B + y0 + (y1 - y0)*B)/shapes.TILE[mat]], 2))
    f(.10, LOW, .10, -.16, 'Concrete', '37332f'); f(.10, -.16, 0, -.16, 'Concrete', '2a2725', (0, 0, -1)); cables(p, L, 1, -1.02, 5, wall=lambda z: .10)
    if kind == 'foot': return          # only what lies below the platform; the station has a wall of its own over it
    if kind == 'dark':
        f(0, -.16, 0, .06, 'Granite', '3d4144'); n = 30; w = L/n
        for i in range(n):          # ribbed dark sheets
            x = i*w; q = [(x, .012), (x + w*.12, 0), (x + w*.78, 0), (x + w*.90, .012), (x + w, .012)]
            for (a, da), (b, db) in zip(q[:-1], q[1:]): p.poly('Paint', [(a, da, .06), (b, db, .06), (b, db, 2.10), (a, da, 2.10)], None, lin('4a4d52')*(1 if da == db else .8))
        f(-.01, 2.10, -.01, 2.16, 'Metal', 'a5a7a9'); f(-.01, 2.16, .25, 2.16, 'Metal', 'a5a7a9', (0, 0, 1)); f(-.01, 2.10, .02, 2.10, 'Metal', 'a5a7a9', (0, 0, -1)); f(-.0, .06, .02, .06, 'Granite', '3d4144', (0, 0, 1))
    else:
        f(-.015, -.16, -.015, .17, 'Granite', '3d4144'); f(-.015, .17, 0, .17, 'Granite', '3d4144', (0, 0, 1)); f(-.015, -.16, 0, -.16, 'Granite', '3d4144', (0, 0, -1)); f(0, .17, 0, 2.02, 'Marble', 'e9dcc9'); f(-.02, 2.02, -.02, 2.14, 'Granite', '3d4144'); f(-.02, 2.02, 0, 2.02, 'Granite', '3d4144', (0, 0, -1)); f(-.02, 2.14, .25, 2.14, 'Granite', '3d4144', (0, 0, 1))
    p.hits_box((0, 0, LOW), (L, .4, 2.16))


def track_wall():
    p = Part('TrackWall', 'Six metres of the dark wall behind the track: ribbed sheets, cables below platform height', seed=16, limit=6000); p.length = 6.; wall_(p, 6., 'dark'); return p


def track_wall_stone():
    p = Part('TrackWallStone', 'The same wall with cream stone over a dark plinth', seed=17, limit=6000); p.length = 6.; wall_(p, 6., 'stone'); return p


PIECES = {'Track': track, 'Tunnel': tunnel, 'TunnelMouth': mouth, 'TunnelMouthLeft': mouth_left, 'TunnelEnd': tunnel_end, 'PlatformEdge': edge, 'TrackWall': track_wall, 'TrackWallStone': track_wall_stone}
