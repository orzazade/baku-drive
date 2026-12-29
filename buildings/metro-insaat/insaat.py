"""İnşaatçılar (1985): square columns of pale marble that grow wider upwards, over the middle a deep recess with round corners in every bay and a ball of black wire with a lamp in it, white stepped crosses in a brown floor. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin, shapes
from stations import flat

ARTIST = 1
stones.use({'Vein': (stones.tiger(2.88, (.576, .48), ('ebe9e4', 'e2dfd8', 'efece6', 'e6dfd2'), '9a9794', 'c4c0b8', .27, .30, .80, .010, (4, 90), seed=61), 2.88), 'Slate': (stones.slabs(3., (.60,), (.60,), ('3b3a3b', '444243', '343334', '4b4746'), None, '5b5654', .35, (2, 12), (1., 1.4), .07, .06, seed=63, pale='54504e', whiten=.3, rough=.34, brick=False), 3.),
            'Sand': (stones.slabs(2.4, (.60,), (.60,), ('b79c6b', 'c2a878', 'ab9060', 'bda271'), None, '7f6538', .4, (2, 10), (2., 1.), .08, .06, seed=65, pale='d2bd91', whiten=.3), 2.4)},
           stones.sheet('İnşaatçılar', 'green', ((('Abbas Mirzə Şərifzadə küçəsi', 'Sharifzade street'), ('Mikayıl Müşfiq küçəsi', 'Mikayil Mushfig street'), ('Avtobuslar', 'Buses')), (('Xaqan Dadaşov küçəsi', 'Khagan Dadashov street'), ('Bazar', 'Market')))))
core.ART['metal'] = steel.sheets
BAY, ROW, COLS, END = 6., 2.35, 16, 3.
XC, XH = .45, 3.45                              # in a bay: the columns, the middle of the recess
FOOT, HEAD = .27, .43                           # half the width of a column at the foot and at the top
BEAM, PLATE, LID, TOP, RIB = 3.60, 4.10, 4.88, 4.72, 3.96
IN, OUT, LIP = 1.92, 2.80, 1.74                 # the long beam over the columns: its lower side; where the plate of the middle begins
A, B, R = 2.33, 1.45, .80                       # half length and width of the recess, its corners
FLOOR, LINE = ('908579', '9b9186', '857a6f', 'a4998e'), 'ece7dc'
WHITE, WARM = 'f3f2ef', 3900


def cross():
    """A long cross with steps, drawn with white strips; a single strip leads to the next one."""
    out = []; Q = [(2.35, .70), (1.28, .70), (1.28, 1.46), (.30, 1.46), (.30, 2.34)]; P = [(2.35, 0)] + Q + [(-x, y) for x, y in Q[::-1]] + [(-2.35, 0)]; P = P + [(x, -y) for x, y in P[1:-1]][::-1]
    for m in (XH - BAY, XH, XH + BAY): out += c.chain([(m + x, y) for x, y in P], .13, LINE, True) + [c.bar((m + 2.35, 0), (m + BAY - 2.35, 0), .13, LINE)]
    return out


def outline(o, n=6):
    """The recess seen from below, o smaller on every side."""
    a, b, r = A - o, B - o, max(R - o, .12); out = []
    for k, (x, y) in enumerate(((a - r, b - r), (r - a, b - r), (r - a, r - b), (a - r, r - b))): out += [(XH + x + r*cos(t), y + r*sin(t)) for t in np.linspace(k*pi/2, (k + 1)*pi/2, n)]
    return out
def half(x): d = abs(x - XH); return 0. if d >= A - 1e-9 else B if d <= A - R else B - R + sqrt(max(R*R - (d - A + R)**2, 0.))


def ceiling(p, x0, x1, beams, deep=True):
    W = sh.WALL + .3; V = {x0, x1, *[float(v) for v in np.linspace(x0, x1, round((x1 - x0)/1.5) + 1)]} | ({q[0] for q in outline(0.)} if deep else set()); X = np.array(sorted({round(v, 5) for v in V})); g = half if deep else (lambda x: 0.)
    for a, b in zip(X[:-1], X[1:]):
        if b - a < 1e-4: continue
        for s in (1, -1):
            f = lambda y0, z0, y1, z1, n, t=WHITE: flat(p, 'Paint', [(a, s*y0, z0), (b, s*y0, z0), (b, s*y1, z1), (a, s*y1, z1)], (0, s*n[0], n[1]), t); h0, h1 = (g(a + 1e-9), g(b - 1e-9)) if g((a + b)/2) else (0., 0.); flat(p, 'Paint', [(a, s*h0, PLATE), (b, s*h1, PLATE), (b, s*LIP, PLATE), (a, s*LIP, PLATE)], (0, 0, -1), WHITE, axes=(0, 1))
            f(LIP, PLATE, IN, BEAM, (-.5, -.18)); f(IN, BEAM, OUT, BEAM, (0, -1)); f(OUT, BEAM, OUT, TOP, (1, 0), 'f1ebe0'); f(OUT, TOP, W, TOP, (0, -1), 'f1ebe0')
    for s in (1, -1):
        u, v = sorted((s*OUT, s*W))
        for x in beams: p.prism('Paint', [(x - .27, TOP), (x - .16, RIB), (x + .16, RIB), (x + .27, TOP)], u, v, 'y', 'f3ece0', (False, False), closed=False)
        for a, b in zip(beams, beams[1:] + [beams[-1] + 1.5]):          # small lamps between the beams
            m = (a + b)/2
            if m + .32 < x1: y = s*4.75; p.box('Paint', (m - .32, y - .09, TOP - .04), (m + .32, y + .09, TOP), 'e2e2e0', skip='Z'); p.box('Lamp', (m - .30, y - .075, TOP - .046), (m + .30, y + .075, TOP - .039), skip='Z'); p.light((m, y, TOP - .07), (.6, .15), 11000, 3700)
    if deep:
        K = [(0., PLATE), (.05, PLATE + .22), (.16, PLATE + .42), (.32, PLATE + .58), (.42, PLATE + .60)]; O = [outline(o) for o, _ in K]; m = len(O[0]); mid = np.array([XH, 0.])
        for (o0, z0), (o1, z1), P, Q in zip(K[:-1], K[1:], O[:-1], O[1:]):
            for i in range(m): j = (i + 1) % m; n = mid - (np.array(P[i]) + P[j])/2; n[0] *= .35; n /= np.linalg.norm(n); flat(p, 'Paint', [(*P[i], z0), (*P[j], z0), (*Q[j], z1), (*Q[i], z1)], (*(n*(z1 - z0)), -(o1 - o0)), 'f6f5f3')
        P, Q = O[-1], outline(.42); z = K[-1][1]
        for i in range(m): j = (i + 1) % m; n = mid - (np.array(P[i]) + P[j])/2; flat(p, 'Paint', [(*P[i], z), (*P[j], z), (*P[j], LID), (*P[i], LID)], (*n, 0), 'f6f5f3')
        for i in range(1, m - 1): flat(p, 'Paint', [(*P[0], LID), (*P[i], LID), (*P[i + 1], LID)], (0, 0, -1), 'f6f5f3', axes=(0, 1))


def column(p, x, y):
    """Square, in courses of marble, wider and wider upwards."""
    Z = np.r_[0, np.linspace(.42, BEAM, 8)]; w = lambda z: FOOT + (HEAD - FOOT)*z/BEAM; o = lambda: p.r.random(2)*2; T = shapes.TILE['Vein']
    for i in range(4):
        u, v = np.array([cos(i*pi/2), sin(i*pi/2)]), np.array([-sin(i*pi/2), cos(i*pi/2)])
        for a, b in zip(Z[:-1], Z[1:]):
            P = [(*(np.array([x, y]) + u*w(z) + v*e*w(z)), z) for z, e in ((a, -1), (a, 1), (b, 1), (b, -1))]; N = np.r_[u*BEAM, FOOT - HEAD]; k = o(); p.oriented('Vein', P, [N/np.linalg.norm(N)]*4, [((e*w(z) + .1)/T + k[0], z/T + k[1]) for z, e in ((a, -1), (a, 1), (b, 1), (b, -1))], [(0, 1, 2), (0, 2, 3)], lin('f4f1ea')*p.r.uniform(.90, 1.04))
    p.hits_box((x - FOOT - .03, y - FOOT - .03, 0), (x + FOOT + .03, y + FOOT + .03, 2.)); p.hits_box((x - HEAD, y - HEAD, 2.), (x + HEAD, y + HEAD, BEAM))


def bay(): p = Part('InsaatBay', 'One bay of the hall, 6 m: floor with a stepped cross, long beams on two columns, a deep recess with round corners between them, white beams at the sides', seed=1); p.length = BAY; c.floor(p, 0, BAY, FLOOR, (.9, .6), pads=cross(), lo=.90, hi=1.08, tight=True); ceiling(p, 0, BAY, [.75, 2.25, 3.75, 5.25]); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(name, col):
    p = Part(name, 'Last 3 m of the platform before the stairs' + (', with two columns' if col else '') + '; x = 0 fits the bays', seed=2); p.length = END; c.floor(p, 0, END, FLOOR, (.9, .6), pads=[c.bar((0, 0), (.62 if col else .10, 0), .13, LINE)] + ([] if not col else c.chain([(.69, -.7), (.69, .7), (1.7, .7), (1.7, -.7)], .13, LINE, True)), lo=.90, hi=1.08, tight=True); ceiling(p, 0, END, [.75, 2.25], False)
    if col: [column(p, XC, s*ROW) for s in (1, -1)]
    return p


def ball():
    """A ball of black wire with thirty corners (every edge double), inside it a white lamp; hangs on a rod, z = 0 is the ceiling of the recess."""
    p = Part('InsaatBall', 'Ball of black wire with a lamp in it on a rod, 0.72 m across; z = 0 is the ceiling of the recess', seed=9, limit=6000); r0, z = .36, -1.28; K = '1d1d1e'; g = (1 + sqrt(5))/2
    V = [np.array(q, float) for q in [(0, s, t*g) for s in (1, -1) for t in (1, -1)] + [(s, t*g, 0) for s in (1, -1) for t in (1, -1)] + [(t*g, 0, s) for s in (1, -1) for t in (1, -1)]]; V = [v/np.linalg.norm(v) for v in V]; E = [(i, j) for i in range(12) for j in range(i) if np.linalg.norm(V[i] - V[j]) < 1.1]; M = {e: (V[e[0]] + V[e[1]])/np.linalg.norm(V[e[0]] + V[e[1]]) for e in E}; L = []
    for (i, j), m in M.items(): L += [(V[i], m), (m, V[j])]
    F = list(M.values()); L += [(F[i], F[j]) for i in range(len(F)) for j in range(i) if np.linalg.norm(F[i] - F[j]) < .63]
    for k_, (a, b) in enumerate(L): p.rod('Paint', [a*r0 + [0, 0, z], b*r0 + [0, 0, z]], .0070 + .0008*(k_ % 3), 4, K)
    for a, b in ((V[i], V[j]) for i, j in E): p.rod('Paint', [a*.23 + [0, 0, z], b*.23 + [0, 0, z]], .005, 4, K)
    p.rod('Paint', [(0, 0, 0), (0, 0, z + r0)], .012, 6, K); p.lathe('Paint', [(0, -.04), (.07, -.03), (.07, 0)], 12, K); t = np.linspace(-pi/2, pi/2, 9); p.lathe('Lamp', [(.17*cos(a), z + .17*sin(a)) for a in t], 14)
    p.light((0, 0, z - .42), (.5, .5), 19000, 4600); p.light((0, 0, z + .42), (.6, .6), 15000, 4600, look=[0., 0., 1.]); return p


def trackwall():
    def more(p):
        for z0, z1 in ((.62, 1.55), (1.55, 2.50), (2.50, 3.45), (3.45, TOP)): p.box('Vein', (.05, -.07, z0), (.57, .0, z1), lin('f1ece1')*p.r.uniform(.94, 1.03), skip='zZY')
    return c.trackwall('InsaatWall', 'Six metres of the wall behind the track: an upright pier, pale marble with grey streaks and a grey band on top, a high brown base, white plaster above', [(-.75, .02, -.05, 'Granite', '5b4c44'), (.02, .32, -.065, 'Granite', '55463f'), (.32, .62, -.075, 'Granite', '5e4f47'), (.62, 2.30, 0., 'Vein', 'ffffff'), (2.30, 2.58, -.006, 'Vein', 'b4b5b8'), (2.58, TOP, .012, 'Paint', 'f4eee2')], more=more)
def edge(): return c.edge('InsaatEdge', 'Six metres of the platform edge: brown granite', [(-.60, 0., 'Granite', ('857569', '7b6c61', '8f8074'))], face=('6d635d', '35312e', '302d2a'))


# ---- ways up and the hall
RISE = 11.5
def art(p, T, Zc): c.strips_along(p, T, RISE, 'c6b083'); c.divide(p, T, RISE, -.16, -.03, 'Slate', 'ffffff')
def up(): return c.well('InsaatUp', 'From the platform to the hall, 11.5 m up: stairs, a wall with a pale coping and two escalators, between walls of dark slate with two sand strips', RISE, dict(wall=('Slate', 'ffffff'), end=('Vein', 'f4f1ea'), step='9a9a96', ceiling=TOP + .15, warm=4300, lumen=11000, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.16)], art=art))
def hall_floor(p): c.floor(p, 0, 22., ('b9ad74', 'aea168', 'c4b984', 'a4985f'), (.9, .9), 8.5, lo=.94, hi=1.06, hit=False)
def hall(): return c.stock('InsaatHall', 'Hall with the turnstiles, 22 by 17 m: dark slate with two sand strips, pillars of sand stone, white beams across, yellow terrazzo', ('Slate', 'ffffff'), [(-.01, .22, 'Granite', '6e6552', .02), (.22, .95, 'Sand', ('ffffff',)), (.95, .99, 'Granite', '4a4238', .004), (.99, 2.62, 'Sand', ('ffffff',))], hall_floor, 'f3f1ec', (.22, '6e6552'), h=.40, lamps='beams', band=[(.62, .72, 'c6b083'), (.86, .96, 'c6b083')])


N = 'Insaat'
PIECES = {'InsaatBay': bay, 'InsaatEnd': lambda: end('InsaatEnd', True), 'InsaatEnd2': lambda: end('InsaatEnd2', False), 'InsaatEdge': edge, 'InsaatWall': trackwall, 'InsaatBall': ball, 'InsaatUp': up, 'InsaatHall': hall,
          'InsaatName': lambda: c.name('InsaatName', 'The name in bronze letters and the stations towards Dərnəgül on green plates', 'İNŞAATÇILAR', .27, 1.55, [f'p{i}' for i in range(5, 10)], tint='8a7040', dz=-.42), 'InsaatName2': lambda: c.name('InsaatName2', 'The same with the stations towards Şah İsmayıl Xətai', 'İNŞAATÇILAR', .27, 1.55, [f'p{i}' for i in range(3, -1, -1)], tint='8a7040', dz=-.42),
          'InsaatSeat': lambda: c.seat('InsaatSeat', 'Seats of grey steel for the side of a column'), 'InsaatScreen': lambda: c.screen('InsaatScreen', PLATE - 2.9), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('InsaatMouth', sh.IN - 5.65, TOP + .15, 'f4f1ea', 'Vein')}
