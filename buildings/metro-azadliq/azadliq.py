"""Azadlıq prospekti (2009): one cream vault from wall to wall, along its crown six huge lamps of glass sheets on steel rods, brown curves in a cream floor, low cream walls with a wave, escalators with pink light. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import core, steel, stones, columns as c, shallow as sh, vault as v, stations as st
from core import Part, lin, turn
from stations import flat
from stones import uv
from vault import EDGE, TRACK, WALL, MEET

ARTIST = 1
stones.use({'Cream': (stones.slabs(3.6, (.60,), (.60, 1.2), ('eee3c9', 'e8dcc0', 'f2e9d3', 'e3d5b6'), None, 'c2a878', .20, (2, 12), (2., 1.), .04, .03, seed=81, joint=.0009, pale='f7f1e2', whiten=.3, rough=.15), 3.6), 'Rose': (stones.slabs(3., (.20,), (.6, .9), ('ab9080', '9d8374', 'b69c8b', '917666'), None, '6d5548', .30, (2, 14), (4., 1.), .07, .06, seed=83, joint=.0009, pale='c4a58d', whiten=.3), 3.)},
           stones.sheet('Azadlıq prospekti', 'green', ((('Azadlıq prospekti', 'Azadlig avenue'), ('Rəşid Behbudov küçəsi', 'Rashid Behbudov street'), ('Avtobuslar', 'Buses')), (('Cavadxan küçəsi', 'Javadkhan street'), ('8-ci mikrorayon', '8th microdistrict')))))
core.ART['metal'] = steel.sheets
BAY, BAYS = 17., 6
SPRING, CROWN = 2.40, 7.40
FLOOR = ('ece0c4', 'f1e7cf', 'e6d9bb', 'eee3c9'); DARK, TAN, PALE = '7a5a49', 'b79c78', 'c9b28e'
PINK = 'c0508c'


def figure(m):
    """One figure of the floor round the big circle at x = m: circle, stars in four rings, leaves, two long arcs on each side."""
    P = v.ring(m, 0, 1.45, .17, DARK); L = BAY/2
    for k in (1, -1):
        q = m + k*4.9; P += v.star(q, 0, .98, 1.32, 8, .10, DARK, pi/8) + v.dot(q - k*1.95, 0, .17, DARK)
        for a, b in ((.72, 0), (-.72, 0), (0, .72), (0, -.72)): P += v.ring(q + a, b, .95, .10, PALE, 28)
        for s in (1, -1):          # leaves and stalks
            A, B = np.array([m + k*1.35, s*.62]), np.array([m + k*2.55, s*1.62]); P += v.band([A + (B - A)*t + np.array([0, -s*.16])*sin(pi*t) for t in np.linspace(0, 1, 6)], .16, (DARK, DARK, TAN))
            C = np.array([m + k*5.6, s*3.35]); n = np.array([-(C - B)[1], (C - B)[0]])/hypot(*(C - B))
            for u in (.36, -.36): P += v.band([B + (C - B)*t + n*u*sin(pi*t) for t in np.linspace(0, 1, 11)], .12, (DARK, DARK, DARK, TAN))
    for s in (1, -1):
        X = np.linspace(-L, L, 35)
        for o, t in ((0., TAN), (.46, TAN)): P += v.band([(m + x, s*((4.55 + o)*cos(pi*x/BAY) - (.23 if o == 0 else -.0))) for x in X], .13, (t, t, t, DARK))
        for k in (1, -1): P += v.band([(m + k*(L - 5.6*t), s*(2.3 + 3.05*t**1.4)) for t in np.linspace(0, 1, 13)], .15, (TAN, TAN, DARK))
    return P + [([(m + L - .28, 0), (m + L, -.13), (m + L + .28, 0), (m + L, .13)], 'd2ad4c')]


def bay():
    p = Part('AzadliqBay', 'One figure of the hall, 17 m: cream vault from wall to wall, brown circles, stars and long arcs in the floor', seed=1); p.length = BAY; P = [q for m in (-BAY/2, BAY/2, 3*BAY/2) for q in figure(m)]; P = [q for q in P if max(a for a, _ in q[0]) > -.01 and min(a for a, _ in q[0]) < BAY + .01]
    c.floor(p, 0, BAY, FLOOR, (.85, .9), y=EDGE - .6, pads=P, lo=.96, hi=1.03, tight=True); v.vault(p, 0, BAY, SPRING, CROWN, 'f3ead5', lines=(2.125, 6.375, 10.625, 14.875))
    for s in (1, -1): q = sorted((s*(WALL + .01), s*(WALL - .05))); p.box('Paint', (0, q[0], SPRING - .03), (BAY, q[1], SPRING + .035), 'efe4cb', skip='xX')
    return p


def lamp():
    """The big lamp: sheets of glass in rings that shine, a roof of pale glass over them, a ball in the middle, all on rods of steel. z = 0 is the crown of the vault."""
    p = Part('AzadliqLamp', 'Lamp of glass sheets on steel rods, 6 m across; z = 0 is the crown of the vault', seed=9, limit=14000); at = lambda r, a, z: np.array([r*cos(a), r*sin(a), z]); S, G = 'c3c6c8', 'e4f0ea'
    def sheet(P, m, t, d=.012):          # a thin plate with two faces and its edges
        P = [np.array(q) for q in P]; n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); up = n if n[2] > 0 else -n; flat(p, m, P, -up, t); flat(p, 'Paint', [q + up*d for q in P], up, G)
        for a, b in zip(P, P[1:] + P[:1]): o = np.cross(b - a, up); o = o if o@((a + b)/2 - sum(P)/len(P)) > 0 else -o; flat(p, 'Paint', [a, b, b + up*d, a + up*d], o/np.linalg.norm(o), 'bcd6cc')
    n = 12; g = .02
    for r0, z0, r1, z1, off in ((2.62, -1.62, 2.02, -1.92, 0.), (1.96, -1.98, 1.36, -2.18, .5), (1.30, -2.22, .62, -2.36, 0.)):
        for i in range(n): a, b = (i + off)*tau/n + g, (i + 1 + off)*tau/n - g; sheet([at(r0, a, z0), at(r0, b, z0), at(r1, b, z1), at(r1, a, z1)], 'Lamp', 'ffffff')
        R = [at((r0 + r1)/2, (i + off)*tau/n, (z0 + z1)/2 - .03) for i in range(n)]; p.rod('Metal', R, .014, 6, S, close=True)
    for i in range(4):          # roof of four big sheets, each broken in the middle
        a = i*tau/4 + tau/8; A, B, M, T = at(2.55, a - .62, -1.35), at(2.55, a + .62, -1.35), at(1.95, a, -1.18), at(.25, a, -.42); sheet([A, M, T], 'Paint', G); sheet([M, B, T], 'Paint', G)
        b = i*tau/4; p.rod('Metal', [at(0, 0, -.12), at(3.0, b, -1.42)], .03, 8, S); p.rod('Metal', [at(1.5, b, -.77), at(1.5, b, -.05 - 1.5**2*.028)], .018, 6, S); p.rod('Metal', [at(3.0, b, -1.42), at(3.0, b, -.27 if i % 2 else -.02)], .018, 6, S)
    for r, z in ((2.72, -1.40), (2.72, -1.60)): p.rod('Metal', [at(r, a, z) for a in np.arange(24)*tau/24], .016, 6, S, close=True)
    for i in range(12): a = (i + .5)*tau/12; p.rod('Metal', [at(2.72, a, -1.66), at(2.72, a, -1.30)], .016, 6, S); p.rod('Metal', [at(2.72, a, -1.58), at(.60, a, -2.33)], .010, 5, S)
    p.rod('Metal', [at(0, 0, 0), at(0, 0, -2.1)], .035, 8, S); t = np.linspace(-pi/2, 0, 7); p.lathe('Lamp', [(.58*cos(a), -2.30 + .50*sin(a)) for a in t], 20)
    for i in range(8): a = i*tau/8; p.rod('Metal', [at(.59*cos(q), a, -2.30 + .51*sin(q)) for q in np.linspace(-pi/2, 0, 6)], .009, 5, 'a98f5a')
    p.lathe('Metal', [(.55, -2.335), (.60, -2.33), (.63, -2.31), (.60, -2.28), (.0, -2.27)], 20, 'c9b98f'); p.lathe('Metal', [(0, -.07), (.20, -.05), (.22, 0)], 14, S)
    p.light((0, 0, -2.95), (2.6, 2.6), 19500, 3900); p.light((1.5, 0, -2.6), (1.6, 3.2), 19500, 3900); p.light((-1.5, 0, -2.6), (1.6, 3.2), 19500, 3900); p.light((0, 0, -1.25), (4.6, 4.6), 19500, 4300, look=[0., 0., 1.]); p.light((0, 0, -1.2), (4.6, 4.6), 15000, 4000, look=[0., 0., 1.])
    for a in np.arange(4)*tau/4 + tau/8: p.light((2.95*cos(a), 2.95*sin(a), -1.75), (1.4, 1.4), 19500, 3900, look=[round(cos(a)*.55, 3), round(sin(a)*.55, 3), .84])
    return p


def trackwall():
    L = 17.
    def more(p):
        X = np.linspace(0, L, 57); f = lambda x: 1.28 + .42*sin(tau*x/L + .4)
        for A, w, t, o in ((1., .13, 'a07d58', .003), (-.55, .05, 'bfa27c', .004)):
            for a, b in zip(X[:-1], X[1:]): u, w_ = (1.28 + A*(f(x) - 1.28) for x in (a, b)); flat(p, 'Paint', [(a, -o, u - w/2), (b, -o, w_ - w/2), (b, -o, w_ + w/2), (a, -o, u + w/2)], (0, -1, 0), t)
    return c.trackwall('AzadliqWall', 'Seventeen metres of the low wall behind the track: cream stone with a brown wave over a dark base', [(-.75, .36, -.02, 'Granite', '3d2c25'), (.36, SPRING, 0., 'Cream', 'f7f1e4')], L=L, more=more)
def ornament():
    """A tall star with eight points, in dark lines, over the wave."""
    p = Part('AzadliqStar', 'Tall outline of a star with eight points for the wall behind the track; y = 0 the wall, it looks to -y', seed=12, limit=600); O = [(.17*r*cos(a), .42*r*sin(a)) for i in range(8) for r, a in ((1., i*tau/8), (.72, (i + .5)*tau/8))]
    for i, (a, b) in enumerate(zip(O, O[1:] + O[:1])): p.bar('Paint', (a[0], -.014 - .001*(i % 2), a[1]), (b[0], -.014 - .001*(i % 2), b[1]), .026, .016, (0, -1, 0), '4a372d', caps=True)
    return p
def pier(): p = Part('AzadliqPier', 'Dark upright plate on the wall behind the track, 0.3 by 1.5 m', seed=13, limit=60); p.box('Granite', (-.16, -.035, 0), (.16, 0, 1.55), '35271f', .008, skip='Y'); return p
def edge(): return c.edge('AzadliqEdge', 'Six metres of the platform edge: grey-brown granite', [(-.60, -.50, 'Granite', ('57473e', '4e3f37')), (-.50, 0., 'Granite', ('8b7b6e', '95857a', '827266'))], face=('7a6c61', '35312e', '302d2a'))


def post():
    """Two steel posts with a screen on both sides, on a foot of cream stone between two boxes with green plants."""
    p = Part('AzadliqPost', 'Stand in the middle of the platform: two steel posts with screens, a foot of cream stone, boxes with plants on both sides', seed=14, limit=4000); r = p.r
    [flat(p, 'Cream', q, n, 'f7f1e4') for q, n in [([(-.42, y, 0), (.42, y, 0), (.20, y, .72), (-.20, y, .72)], (0, np.sign(y), 0)) for y in (-.34, .34)] + [([(k*.42, -.34, 0), (k*.42, .34, 0), (k*.20, .34, .72), (k*.20, -.34, .72)], (k, 0, .3)) for k in (1, -1)]]; p.box('Metal', (-.21, -.35, .72), (.21, .35, .75), 'c3c6c8')
    for y in (-.24, .24): p.rod('Metal', [(0, y, .75), (0, y, 2.45)], .045, 12, 'c9ccce')
    p.box('Paint', (-.055, -.62, 1.55), (.055, .62, 2.35), '2c2f33')
    for s in (0, 180):
        with p.at(turn(z=90 + s)): st.picture(p, uv('screen'), -.58, .58, 1.59, 2.31, -.0565)
    p.light((-.12, 0, 1.95), (.7, 1.1), 260, 7000, look=[-1., 0., 0.], along=[0., 1., 0.]); p.light((.12, 0, 1.95), (.7, 1.1), 260, 7000, look=[1., 0., 0.], along=[0., 1., 0.])
    for s in (1, -1):
        a, b = sorted((s*.40, s*.40 + s*.52)); p.box('Paint', (a, -.36, .02), (b, .36, .36), 'b4583a', skip='z'); p.box('Paint', (a - .015, -.375, .33), (b + .015, .375, .37), '9b4a31'); p.box('Granite', (a + .02, -.34, .371), (b - .02, .34, .375), '3a2f28', skip='z')
        for i in range(46):
            x, y, w, h, l, t = r.uniform(a + .05, b - .05), r.uniform(-.31, .31), r.uniform(0, tau), r.uniform(.12, .34), r.uniform(.05, .12), ('3f6b34', '4f7d3d', '335a2d', '6a8f47')[r.integers(4)]; u = np.array([cos(w), sin(w), 0]); q = np.array([-sin(w), cos(w), 0]); o = np.array([x, y, .37]); A, M, T = o, o + u*l*.5 + [0, 0, h*.65], o + u*l*1.3 + [0, 0, h]
            B = [A + u*.020*cos(e) + q*.024*sin(e) for e in (0, tau/3, 2*tau/3)]; Mi = [M + u*.012*cos(e) + q*.024*sin(e) for e in (0, tau/3, 2*tau/3)]          # a closed blade, bent once
            for e in range(3):
                g = (e + 1) % 3
                for F in ([B[e], B[g], Mi[g]], [B[e], Mi[g], Mi[e]], [Mi[e], Mi[g], T]): N = np.cross(F[1] - F[0], F[2] - F[0]); flat(p, 'Paint', F, N/np.linalg.norm(N), t)
    p.hits_box((-.93, -.38, 0), (.93, .38, .75)); p.hits_box((-.07, -.62, .75), (.07, .62, 2.36)); return p


# ---- ways up and the hall
RISE = 9.5
LOOKS = dict(wall=('Rose', 'ffffff'), end=('Cream', 'f7f1e4'), step='d9cba9', ceiling=CROWN + .1, inner=MEET, lintel=3.0, warm=4200, lumen=8500, sky='f1e9d8')
def up(): return c.well('AzadliqUp', 'From the platform to the hall, 9.5 m up: three escalators with pink light in their sides', RISE, dict(LOOKS, groups=[(0., (-1.95, 0., 1.95), 3.)], line=True, esc=dict(PANEL=PINK)))
def stairs(): return c.well('AzadliqStairs', 'From the platform to the hall, 9.5 m up: broad stairs of cream stone', RISE, dict(LOOKS, wall=('Cream', 'f7f1e4'), groups=(), flights=[(-3., 3.)]))
SUN = 5.9
def sun(x, y):
    """A round figure with a star in its middle, rings of wedges and dots; 7.6 m across."""
    D, T, C, K = '7b4a3a', 'c49a72', 'efe3cb', '4b3a34'; W = lambda n, r0, r1, ts, k=2: [q for i in range(n) for q in v.wedge(x, y, r0, r1, i*tau/n, (i + 1)*tau/n, ts[i % len(ts)], k)]
    P = v.dot(x, y, .42, C, 16) + v.starpoints(x, y, .42, .80, 8, D) + v.dot(x, y, .92, C, 24) + v.ring(x, y, .97, .10, D, 24)
    for i in range(16): a, b = i*tau/16, (i + 1)*tau/16; m = (a + b)/2; q = lambda r, a: (x + r*cos(a), y + r*sin(a)); P += [([q(1.02, m), q(1.72, a), q(1.72, b)], (T, K)[i % 2])]
    P += W(16, 1.0, 1.72, (C,)) + v.ring(x, y, 1.77, .10, D, 32) + W(20, 1.82, 3.0, (T, 'e0c7a0', T, C)) + v.ring(x, y, 3.05, .10, D, 40)
    for i in range(24): P += v.dot(x + 3.37*cos(i*tau/24), y + 3.37*sin(i*tau/24), .12, D, 10)
    return P + v.ring(x, y, 3.70, .10, D, 48)
def relief(p, x0, x1, y, s, z0, z1):
    """A plate of green bronze with an old town on it, drawn by chance: houses in rows, domes, a round tower. It shows no real place and copies no work."""
    r = np.random.default_rng(88); f = lambda d: sorted((y - s*d, y - s*.02)); T = ('5d6644', '6f784f', '838c5c', '99a06c'); q = f(.05); p.box('Metal', (x0, q[0], z0), (x1, q[1], z1), '3f452e', skip='Y' if s > 0 else 'y'); W, H = x1 - x0, z1 - z0
    for a, b, c0, d in ((x0 - .06, x1 + .06, z0 - .06, .06), (x0 - .06, x1 + .06, z1, .06)): q = f(.09); p.box('Metal', (a, q[0], c0), (b, q[1], c0 + d), '596043')
    for k in range(4):
        d = .065 + .022*k; x = x0 + r.uniform(0, .2)
        while x < x1 - .35:
            w = r.uniform(.28, .62); w = min(w, x1 - x - .02); h = H*(.62 - .13*k)*r.uniform(.75, 1.15); q = f(d + .0008*r.integers(9)); t = T[k]; kind = r.random(); p.box('Metal', (x, q[0], z0), (x + w - .02, q[1], z0 + h), t, skip='z' + ('Y' if s > 0 else 'y'))
            if kind < .4: p.prism('Metal', [(x + w/2 - .01 + (w/2 - .03)*cos(a), z0 + h - .001 + (w/2 - .03)*1.05*sin(a)) for a in np.linspace(0, pi, 11)], q[0], q[1], 'y', t, (s > 0, s < 0))
            elif kind < .7: n = max(2, int(w/.11)); [p.box('Metal', (x + (i + .15)*(w - .02)/n, q[0], z0 + h), (x + (i + .65)*(w - .02)/n, q[1], z0 + h + .06), t, skip='z' + ('Y' if s > 0 else 'y')) for i in range(n)]
            for i in range(2):
                g = x + w*(.28 + .44*i); u = sorted((y - s*(d + .010), y - s*(d + .0005))); O = [(g - .035, z0 + h*.35), (g + .035, z0 + h*.35), (g + .035, z0 + h*.62), (g, z0 + h*.72), (g - .035, z0 + h*.62)]; p.prism('Metal', O, u[0], u[1], 'y', '33392a', (s > 0, s < 0), smooth=False)
            x += w
    p.light(((x0 + x1)/2, y - s*1.2, z1 + .35), (W*.8, .2), 9000, 3900, look=[0., s*.7, -.7])
def hall():
    H, D, S = 3.35, 2.68, 8.5
    def floor(p): c.floor(p, 0, 22., ('e9e1cf', 'eee7d8', 'e3dac6'), (.9, .9), S, pads=sun(SUN, 0) + v.ring(17.6, 0, 1.5, .12, '7b4a3a', 32) + v.star(17.6, 0, .75, 1.05, 8, .10, '7b4a3a'), lo=.97, hi=1.03, hit=False, tight=True)
    def ceil_(p):
        X = np.linspace(0, 22., 9); [c.sheet(p, X, q, H, 'f2ece0') for q in ((-S, -4.1, 0., 4.1, S),)]; p.box('Paint', (.02, -3.1, 2.84), (.30, 3.1, H), 'f2ece0', skip='Z')
        for s in (1, -1): p.box('Paint', (.31, min(s*3.9, s*4.5), D - .02), (22., max(s*3.9, s*4.5), H), 'efe8da', skip='ZxX')
        for i in range(11): x = 1.3 + i*1.95; p.box('Paint', (x - .16, -S, D + .06), (x + .16, S, H), 'f4eee2', skip='ZyY')
        for i in range(10):
            for j in range(-4, 5):
                x, y = 1.3 + (i + .5)*1.95, j*1.42 + (.0 if abs(j) < 3 else .55*np.sign(j)); z = 2.62 + .05*((i*7 + j*3) % 4); w = .42; t = 'd9ecf2' if (i + j) % 2 else '9cc7d8'; p.box('Paint', (x - w, y - w, z), (x + w, y + w, z + .015), t); p.prism('Lamp', c.circle(x, y, .24, 12), z - .003, z - .0005, 'z', 'ffffff', (True, False), smooth=False)
                for a in (1, -1): p.rod('Metal', [(x + a*(w - .05), y + a*(w - .05), z - .01), (x + a*(w - .05), y + a*(w - .05), H)], .009, 5, 'c3c6c8')
                if (i + j) % 2: p.light((x, y, z - .05), (.8, .8), 4200, 4700)
    def art(p): relief(p, 4.6, 9.6, -S, -1, .75, 2.55)
    def pill(p): [c.pillar(p, x, s*4.2, .36, [(-.01, .14, 'Granite', '5b4a3f', .02), (.14, D, 'Cream', ('f7f1e4',))]) for s in (1, -1) for x in (3.5, 8., 16., 20.)]
    return c.hall('AzadliqHall', 'Hall with the turnstiles, 22 by 17 m: a round sun in the floor, hanging squares of pale blue glass between white beams, brown stone, a bronze relief', dict(L=22., W=S, H=H, wall=('Rose', 'ffffff'), skirt=(.14, '5b4a3f'), doors=[(17.9, 1, 2.7, 2.30)], desk=(-2.6, 2.6, .95, 1.95), warm=4500, floor=floor, ceiling=ceil_, pillars=pill, art=art), 50, 60000)


N = 'Azadliq'
PIECES = {'AzadliqBay': bay, 'AzadliqLamp': lamp, 'AzadliqEdge': edge, 'AzadliqWall': trackwall, 'AzadliqStar': ornament, 'AzadliqPier': pier, 'AzadliqPost': post, 'AzadliqUp': up, 'AzadliqStairs': stairs, 'AzadliqHall': hall,
          'AzadliqName': lambda: c.name('AzadliqName', 'The name in dark letters and the station Dərnəgül on a green plate', 'AZADLIQ PROSPEKTİ', .17, 1.3, ['p9'], tint='4a372d', dz=-.32), 'AzadliqName2': lambda: c.name('AzadliqName2', 'The same with the stations towards Şah İsmayıl Xətai', 'AZADLIQ PROSPEKTİ', .17, 1.3, [f'p{i}' for i in range(7, -1, -1)], tint='4a372d', dz=-.32),
          **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('AzadliqMouth', MEET - TRACK, v.height(MEET, SPRING, CROWN) + .12, 'f7f1e4', 'Cream')}
