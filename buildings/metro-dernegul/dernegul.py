"""Dərnəgül (2011): one white vault from wall to wall, along its crown curved shields with tiny lamps and big square lamps, garlands of golden stone on low cream walls, round rosettes in the floor, on each of them a bench of cast iron with a screen. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, hypot
import core, steel, stones, columns as c, shallow as sh, vault as v, stations as st
from core import Part, lin, turn
from stations import flat
from stones import uv
from vault import EDGE, TRACK, WALL, MEET

ARTIST = 1
stones.use({'Cream': (stones.slabs(3.6, (.30,), (.45, .60, .75), ('f0e7d2', 'eae0c8', 'f4eddd', 'e5d9be'), None, 'c0a980', .22, (2, 12), (2., 1.), .05, .035, seed=91, joint=.0010, pale='f8f3e7', whiten=.3, rough=.17), 3.6), 'Frost': (stones.tiger(3.6, (.90, .60), ('e9e8e4', 'e2e2df', 'eeede9'), '9fa1a3', 'c9cac8', .30, .30, .5, .012, (4, 80), seed=93, rough=.14), 3.6)},
           stones.sheet('Dərnəgül', 'green', ((('Süleyman Sani Axundov küçəsi', 'S. S. Akhundov street'), ('Mikayıl Əliyev küçəsi', 'Mikayil Aliyev street'), ('Avtobuslar', 'Buses')), (('Cəfər Xəndan küçəsi', 'Jafar Khandan street'), ('7-ci mikrorayon', '7th microdistrict')))))
core.ART['metal'] = steel.sheets
BAY, BAYS = 17., 6
SPRING, CROWN = 2.50, 7.20
BROWN, RUST, ROSE, SAND = '7d5648', 'a87a62', 'c7a08a', 'd9c79a'
GOLD, IRON = 'b08a3c', '1f2a26'


def rosette(x, y, k=1.):
    """A round figure of eight curls round a star, 4.8 m across (times k)."""
    P = v.dot(x, y, .16*k, 'efe6d2', 8) + v.starpoints(x, y, .30*k, .78*k, 8, 'efe6d2') + v.starpoints(x, y, .30*k, .78*k, 8, BROWN, pi/8) + v.dot(x, y, .80*k, RUST, 24) + v.ring(x, y, .86*k, .12*k, BROWN, 24)
    for i in range(8):
        a = i*tau/8; q = lambda r, d: (x + r*k*cos(a + d), y + r*k*sin(a + d)); m = q(1.62, .10); P += v.dot(*m, .27*k, 'eeeae2', 20)
        P += v.dot(*m, .46*k, RUST if i % 2 else ROSE, 24); A = [q(.93, -.34), q(1.25, -.42), q(1.62, -.24), q(1.62, .10), q(1.22, .22), q(.93, .16)]; P += [(A, RUST if i % 2 else ROSE)]
    return P + v.ring(x, y, 2.30*k, .20*k, BROWN, 48)


def figure(m):
    P = rosette(m, 0); L = BAY/2
    for s in (1, -1):
        P += v.band([(m + x, s*(.35 + 4.35*cos(pi*x/BAY)**.8)) for x in np.linspace(-L, L, 35)], .16, BROWN)
        for k in (1, -1):
            P += v.band([(m + k*2.4, 0), (m + k*(L - .45), 0)], .14, BROWN) if s > 0 else []
            P += [([(m + k*(L - 3.6), s*4.95), (m + k*L, s*1.7), (m + k*L, s*4.95)][::(1 if s*k > 0 else -1)], RUST)]
            P += [([(m + k*4.6, s*.30), (m + k*(L - .7), s*.30), (m + k*5.4, s*1.75)][::(1 if s*k > 0 else -1)], SAND)]
    return P


def shield(p, x0, x1, a0, a1, d=.14, tint='f6f6f4', n=8):
    """A curved plate that stands d out from the vault between two angles."""
    w, h = WALL - d, CROWN - d; v.vault(p, x0, x1, SPRING, h, tint, n=n, a0=a0, a1=a1, w=w); g = lambda b, e: ((WALL + .01 - e)*cos(b), SPRING + (CROWN + .01 - SPRING - e)*sin(b)); B = np.linspace(a0, a1, n + 1)
    g0 = lambda b: (w*cos(b), SPRING + (h - SPRING)*sin(b)); g1 = lambda b: ((WALL + .02)*cos(b), SPRING + (CROWN + .02 - SPRING)*sin(b))
    for x, s in ((x0, -1), (x1, 1)): [flat(p, 'Paint', [(x, *g0(a)), (x, *g0(b)), (x, *g1(b)), (x, *g1(a))], (s, 0, 0), 'cfcfcc') for a, b in zip(B[:-1], B[1:])]
    X = np.linspace(x0, x1, 4)
    for b, s in ((a0, 1), (a1, -1)): n_ = np.array([0, sin(b)*s, -cos(b)*s]); [flat(p, 'Paint', [(u, *g0(b)), (q, *g0(b)), (q, *g1(b)), (u, *g1(b))], n_, 'cfcfcc') for u, q in zip(X[:-1], X[1:])]


def bay():
    p = Part('DernegulBay', 'One figure of the hall, 17 m: white vault, two shields with tiny lamps and two square lamps on its crown, a rosette in the floor', seed=1); p.length = BAY; P = [q for m in (-BAY/2, BAY/2, 3*BAY/2) for q in figure(m)]; P = [q for q in P if max(a for a, _ in q[0]) > -.01 and min(a for a, _ in q[0]) < BAY + .01]
    c.floor(p, 0, BAY, ('ffffff',), (1.7, .9), y=EDGE - .6, pads=P, lo=.95, hi=1.02, tight=True, mat='Frost'); v.vault(p, 0, BAY, SPRING, CROWN, 'f0f0ed', lines=(1.4, 4.25, 7.1, 9.9, 12.75, 15.6), line='c9c9c5')
    for s in (1, -1): q = sorted((s*(WALL + .01), s*(WALL - .04))); p.box('Paint', (0, q[0], SPRING - .02), (BAY, q[1], SPRING + .03), 'e6e6e2', skip='xX')
    for o in (0., 8.5):
        for s in (1, -1):
            a0, a1 = sorted((pi/2 - s*.035, pi/2 - s*.36)); shield(p, o + 4.4, o + 8.1, a0, a1)
            for i in range(7):
                for b in (.07, .32):
                    a = pi/2 - s*b; x = o + 4.65 + i*.533; y, z = (WALL - .14)*cos(a), SPRING + (CROWN - .14 - SPRING)*sin(a); p.box('Lamp', (x - .022, y - .022, z - .012), (x + .022, y + .022, z + .02), skip='Z')
            p.light((o + 6.25, s*1.75, CROWN - .55), (3.2, .4), 6500, 5200)
        shield(p, o + .5, o + 3.7, pi/2 - .24, pi/2 + .24)          # the plate of the square lamp
        A = np.linspace(pi/2 - .115, pi/2 + .115, 7); g = lambda a, d: ((WALL - d)*cos(a), SPRING + (CROWN - d - SPRING)*sin(a)); zz = lambda t: .30 + .10*(1 - (2*t - 1)**2)
        for i in range(6):
            for j in range(4): a, b = A[i], A[i + 1]; u, w = o + 1.2 + j*.45, o + 1.65 + j*.45; flat(p, 'Lamp', [(u, *g(a, .34)), (w, *g(a, .34)), (w, *g(b, .34)), (u, *g(b, .34))], (0, -cos((a + b)/2)*.3, -1), 'ffffff')
        for a in (A[0], A[-1]): y, z = g(a, .34); p.box('Paint', (o + 1.17, y - .02, z - .015), (o + 3.03, y + .02, CROWN - .15), 'e2e2df', skip='Z')
        for x in (o + 1.19, o + 3.01): p.box('Paint', (x - .02, g(A[-1], 0)[0], g(A[0], .34)[1] - .014), (x + .02, g(A[0], 0)[0], CROWN - .15), 'e2e2df', skip='ZyY')
        p.light((o + 2.1, 0, CROWN - .48), (1.7, 1.9), 19500, 5000); p.light((o + 2.1, 0, CROWN - .50), (1.7, 1.9), 19500, 5000)
        for s in (1, -1): p.light((o + 2.1, s*1.35, CROWN - .62), (1.8, .2), 19000, 5000, look=[0., s*.96, -.28])
    return p


def trackwall():
    L = 17.; S = 8.5
    def more(p):
        X = np.linspace(0, L, 69); hang = lambda x, d, r: d*(np.cosh(r*(2*((x/S) % 1.) - 1)) - 1)/(np.cosh(r) - 1); f = lambda x: 1.02 + hang(x, 1.10, 1.6); g = lambda x: 1.52 + hang(x, .60, 1.5)
        for a, b in zip(X[:-1], X[1:]):
            b_ = b - 1e-9; flat(p, 'Cream', [(a, -.004, .38), (b, -.004, .38), (b, -.004, f(b_)), (a, -.004, f(a))], (0, -1, 0), 'e9d5a6'); flat(p, 'Paint', [(a, -.009, f(a) - .07), (b, -.009, f(b_) - .07), (b, -.009, f(b_) + .05), (a, -.009, f(a) + .05)], (0, -1, 0), 'a58a55'); flat(p, 'Paint', [(a, -.008, g(a) - .018), (b, -.008, g(b_) - .018), (b, -.008, g(b_) + .018), (a, -.008, g(a) + .018)], (0, -1, 0), 'bfa877')
        for k in (.5, 1.5):          # upright grilles between the garlands
            x = k*S + 0.; p.box('Metal', (x - .17, -.03, .72), (x + .17, 0, 1.42), '3a3f42', skip='Y'); [p.box('Metal', (x - .14, -.036, .76 + i*.062), (x + .14, -.029, .79 + i*.062), '14171a', skip='xXY') for i in range(10)]
    return c.trackwall('DernegulWall', 'Seventeen metres of the low wall behind the track: cream stone, darker under two garlands of golden stone, a dark base', [(-.75, .38, -.02, 'Granite', '35261f'), (.38, SPRING, 0., 'Cream', 'ffffff')], L=L, more=more)
def edge(): return c.edge('DernegulEdge', 'Six metres of the platform edge: brown granite with a line of light', [(-.60, -.53, 'Granite', ('9d9a94', '8f8c86')), (-.53, -.49, 'Lamp', 'ffffff'), (-.49, 0., 'Granite', ('6d4c40', '785648', '654539'), True)], light=(220, 6500), face=('6a4b40', '35312e', '302d2a'))


def bench():
    """The bench of this station: two sides of cast iron like harps with rolled ends and a golden disc, seats of dark slats on both sides, a screen on golden posts."""
    p = Part('DernegulBench', 'Bench of dark green cast iron with rolled ends and golden discs, seats on both sides, a screen on golden posts', seed=14, limit=9000); smooth = lambda P, n=5: [q for q in curve(P, n)]
    out = smooth([(-.70, .04), (-.78, .30), (-.66, .62), (-.42, .92), (-.22, 1.22), (-.16, 1.42), (-.22, 1.56), (-.35, 1.58), (-.41, 1.47), (-.35, 1.39), (-.28, 1.43)]); mir = lambda P: [(-a, b) for a, b in P]
    for y, s in ((-1.12, -1), (1.12, 1)):
        n = (0, s, 0)
        for sd, P in ((0, out), (1, mir(out))):
            for i, (a, b) in enumerate(zip(P[:-1], P[1:])): w = .115 - .055*i/len(P); p.bar('Paint', (a[0], y + s*(.045 + .0008*(i % 2)), a[1]), (b[0], y + s*(.045 + .0008*(i % 2)), b[1]), w, .09, n, IRON, caps=True)
        for i, (a, b) in enumerate([((-.62, .10), (.62, .10)), ((-.62, .16), (-.10, .98)), ((.62, .16), (.10, .98)), ((-.45, .10), (.02, .80)), ((.45, .10), (-.02, .80)), ((-.16, .10), (-.50, .66)), ((.16, .10), (.50, .66)), ((0, .62), (0, 1.12)), ((-.28, .92), (.28, .92))]): p.bar('Paint', (a[0], y + s*(.028 - .001*i), a[1]), (b[0], y + s*(.028 - .001*i), b[1]), .045, .05, n, '2a3832', caps=True)
        for t0, r, h, col in ((.052, .20, .012, GOLD), (.064, .15, .008, 'c9a452')): O = [(r*cos(q), .42 + r*sin(q)) for q in np.arange(20)*tau/20]; q = sorted((y + s*(t0 - .03), y + s*(t0 + h))); p.prism('Metal', O, q[0], q[1], 'y', col, (True, True))
        p.hits_box((-.78, y - .06, 0), (.78, y + .06, 1.6))
    for s in (1, -1):
        for i in range(6): x = s*(.16 + i*.075); p.box('Paint', (min(x, x + s*.058), -1.075, .43 + .006*(i % 2)), (max(x, x + s*.058), 1.075, .465 + .006*(i % 2)), '26201c')
        for i in range(7): z = .53 + i*.068; x = s*(.135 - .012*i); p.box('Paint', (min(x, x + s*.022), -1.075, z), (max(x, x + s*.022), 1.075, z + .052), '26201c')
    p.more['sits'] = [[q, [[-.72, 0., .72], -.36, .47]] for q in (90, 270)]; p.box('Paint', (-.50, -1.075, .06), (.50, 1.075, .10), '1a1f1d'); p.box('Paint', (-.03, -1.075, .10), (.03, 1.075, .52), '1a1f1d', skip='zZ'); p.hits_box((-.60, -1.12, 0), (.60, 1.12, .47)); p.hits_box((-.16, -1.12, .47), (.16, 1.12, 1.0))
    for y in (-.42, .42): p.rod('Metal', [(0, y, .50), (0, y, 1.52)], .030, 10, GOLD)
    p.box('Paint', (-.075, -.66, 1.50), (.075, .66, 2.32), '23262a')
    for s in (0, 180):
        with p.at(turn(z=90 + s)): st.picture(p, uv('screen'), -.60, .60, 1.55, 2.27, -.0765)
    p.light((-.14, 0, 1.92), (.7, 1.1), 260, 7000, look=[-1., 0., 0.], along=[0., 1., 0.]); p.light((.14, 0, 1.92), (.7, 1.1), 260, 7000, look=[1., 0., 0.], along=[0., 1., 0.]); p.hits_box((-.08, -.66, 1.0), (.08, .66, 2.33)); return p


def curve(P, n=3):
    """A soft line through points."""
    P = [np.array(q, float) for q in P]; P = [2*P[0] - P[1]] + P + [2*P[-1] - P[-2]]; out = []
    for a, b, d, e in zip(P, P[1:], P[2:], P[3:]):
        for t in np.arange(n)/n: out.append(.5*(2*b + (d - a)*t + (2*a - 5*b + 4*d - e)*t*t + (3*b - a - 3*d + e)*t**3))
    return out + [P[-2]]


# ---- ways up and the hall
RISE = 9.5
LOOKS = dict(wall=('Cream', 'fbf3e0'), end=('Cream', 'ffffff'), step='dccfae', ceiling=CROWN + .1, inner=MEET, lintel=3.0, warm=4300, lumen=8500, sky='f3f1ea')
def along(p, T, Zc):
    """Small lamps in both walls that climb with the steps."""
    Z = p.climb['steps']; S = p.climb['half']
    for s in (1, -1):
        for x in np.arange(2.2, T - 1.5, 1.7): z = float(np.clip(Z(x), 0, RISE)) + 1.75; q = sorted((s*S, s*(S - .008))); p.box('Lamp', (x - .19, q[0], z - .07), (x + .19, q[1], z + .07), skip='Y' if s > 0 else 'y'); p.light((x, s*(S - .06), z), (.38, .14), 700, 5000, look=[0., -s, 0.], along=[1., 0., 0.])
def up(): return c.well('DernegulUp', 'From the platform to the hall, 9.5 m up: three escalators with blue light, small lamps along the walls', RISE, dict(LOOKS, groups=[(0., (-1.95, 0., 1.95), 3.)], line=True, esc=dict(PANEL='37507e'), art=along))
def stairs(): return c.well('DernegulStairs', 'From the platform to the hall, 9.5 m up: broad stairs of cream stone', RISE, dict(LOOKS, groups=(), flights=[(-3., 3.)]))
def hall_floor(p):
    P = rosette(6., 0, 1.35) + v.band([(1.0, 0), (6., 4.6), (11.0, 0), (6., -4.6)], .24, BROWN, True) + rosette(17.4, 0, .8); c.floor(p, 0, 22., ('ecdfc2', 'f1e6cc', 'e6d7b7'), (1.1, .85), 8.5, pads=P, lo=.97, hi=1.03, hit=False, tight=True)
def hall(): return c.stock('DernegulHall', 'Hall with the turnstiles, 22 by 17 m: pillars and walls of cream stone, white beams across, a round rosette in the floor', ('Cream', 'fbf3e0'), [(-.01, .22, 'Granite', '5b3d32', .02), (.22, 2.62, 'Cream', ('fbf3e0',))], hall_floor, 'f5f0e2', (.16, '5b3d32'), h=.45, lamps='beams', warm=3500)


N = 'Dernegul'
PIECES = {'DernegulBay': bay, 'DernegulEdge': edge, 'DernegulWall': trackwall, 'DernegulBench': bench, 'DernegulUp': up, 'DernegulStairs': stairs, 'DernegulHall': hall,
          'DernegulName': lambda: c.name('DernegulName', 'The name in small golden letters', 'DƏRNƏGÜL', .17, 1.35, [], tint='9a7a35'), 'DernegulName2': lambda: c.name('DernegulName2', 'The same with the stations towards Şah İsmayıl Xətai', 'DƏRNƏGÜL', .17, 1.35, [f'p{i}' for i in range(8, -1, -1)], tint='9a7a35', dz=-.32),
          **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('DernegulMouth', MEET - TRACK, v.height(MEET, SPRING, CROWN) + .12, 'ffffff', 'Cream')}
