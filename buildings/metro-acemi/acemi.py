"""Memar Əcəmi (1985): columns that turn from square to eight sides and back, a white plate with a star-shaped edge, in every bay an eight-sided opening with a bronze star and a chandelier of glass drops. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, tan, ceil
import core, steel, stones, columns as c, shallow as sh
from core import Part, lin
from stations import flat
from stones import uv

ARTIST = 1
stones.use({'Veined': (stones.tiger(2.88, (.576, .48), ('eeeae1', 'e4decf', 'e9e2d4'), '6e4d36', 'c8a57c', .42, .36, .75, .016, (4, 90), seed=31), 2.88), 'Plain': (stones.plain('efece4', '7f7a70', .55, 33), 2.4),
            'Green': (stones.tiger(2.4, (.40, .40), ('dedfd9', 'd3d6ce', 'e4e4de'), '6d766a', 'b3bbad', .36, .26, .6, .03, (3, 60), seed=35), 2.4)},
           stones.sheet('Memar Əcəmi', 'green', ((('Memar Əcəmi-2', 'Memar Ajami-2'), ('Mikayıl Müşfiq küçəsi', 'Mikayil Mushfig street'), ('Avtobuslar', 'Buses')), (('Cavadxan küçəsi', 'Javadkhan street'), ('Şərifzadə küçəsi', 'Sharifzade street')))))
core.ART['metal'] = steel.sheets
BAY, ROW, COLS, END = 6., 2.75, 16, 3.
XC, XH, HOLE = 1.40, 4.40, 1.50                 # in a bay: the columns, the middle of the opening, from there to its sides
PLATE, STAR, LID, TOP, RIB = 4.0, 4.38, 4.80, 4.90, 4.46
WIDE, SLIM = 3.70, 3.0                          # half width of the plate at the columns and beside the opening
FLOOR, LINE = ('857a73', '90857d', '796e68', '988d85'), 'e6e1d6'
WHITE, WALLTOP, WARM = 'eeeeec', 3.10, 4200


def lat(x):
    """Half width of the plate at x (it repeats with every bay)."""
    d = abs((x - XC + BAY/2) % BAY - BAY/2); return float(np.interp(d, [.75, 1.45], [WIDE, SLIM]))
def oct_(x): d = abs(x - XH); return 0. if d >= HOLE - 1e-9 else float(np.interp(d, [HOLE*tan(pi/8), HOLE], [HOLE, HOLE*tan(pi/8)]))


def strips_():
    """White strips: from column to column they cross in the middle of the bay and make a rhombus there; a square lies round every column."""
    out = []; T, W = .95, 1.10; U = BAY - (XH - XC)
    for m in (XH - BAY, XH, XH + BAY): out += c.chain([(m - T, 0), (m, W), (m + T, 0), (m, -W)], .15, LINE, True) + [c.bar((m + k*T, 0), (m + k*(BAY/2 - .20), s*(ROW - .30)), .15, LINE) for k in (1, -1) for s in (1, -1)]
    for s in (1, -1): out += c.chain([(XC - .72, s*ROW), (XC, s*ROW + .72), (XC + .72, s*ROW), (XC, s*ROW - .72)], .13, LINE, True)
    return out


def ceiling(p, x0, x1, beams, holes=True, l=lat):
    V = {x0, x1}; V |= {XC + s*q + k*BAY for s in (1, -1) for q in (.75, 1.45) for k in (-1, 0, 1)} | ({XH + s*q for s in (1, -1) for q in (HOLE*tan(pi/8), HOLE)} if holes else set()) | {float(v) for v in np.linspace(x0, x1, 5)}; X = np.unique(np.round([v for v in V if x0 - 1e-9 <= v <= x1 + 1e-9], 5)); g = oct_ if holes else (lambda x: 0.); W = sh.WALL + .3
    for a, b in zip(X[:-1], X[1:]):
        m = (a + b)/2; ga, gb = (g(a + 1e-7), g(b - 1e-7)) if g(m) else (0., 0.)
        for s in (1, -1):
            f = lambda ya, yb, za, zb, z: flat(p, 'Paint', [(a, s*ya, z), (b, s*yb, z), (b, s*zb, z), (a, s*za, z)], (0, 0, -1), WHITE, axes=(0, 1)); f(ga, gb, l(a), l(b), PLATE); f(l(a), l(b), W, W, TOP); k = (l(b) - l(a))/(b - a); flat(p, 'Paint', [(a, s*l(a), PLATE), (b, s*l(b), PLATE), (b, s*l(b), TOP), (a, s*l(a), TOP)], (-k, s, 0), 'f4f3ee')
    for s in (1, -1):
        u, v = sorted((s*SLIM, s*W)); [p.prism('Paint', [(x - .24, TOP), (x - .14, RIB), (x + .14, RIB), (x + .24, TOP)], u, v, 'y', 'f0ede2', (False, False), closed=False) for x in beams]
    c.cove(p, x0, x1, WALLTOP, WARM)
    if holes:
        O = [(XH + HOLE/cos(pi/8)*cos(a), HOLE/cos(pi/8)*sin(a)) for a in np.arange(8)*tau/8 + pi/8]
        for q, r in zip(O, O[1:] + O[:1]): n = np.array([XH - (q[0] + r[0])/2, -(q[1] + r[1])/2, 0]); flat(p, 'Paint', [(*q, PLATE), (*r, PLATE), (*r, LID), (*q, LID)], n/np.linalg.norm(n), 'f3ead6')
        for i in range(1, 7): flat(p, 'Paint', [(*O[0], LID), (*O[i], LID), (*O[i + 1], LID)], (0, 0, -1), 'efe3c8', axes=(0, 1))


def spot(p, x, y):
    """A small round lamp in the plate, cold white."""
    O = c.circle(x, y, .10, 12); p.prism('Metal', O, PLATE - .012, PLATE, 'z', 'd4d8da', (True, False), smooth=True); p.prism('Lamp', c.circle(x, y, .07, 10), PLATE - .018, PLATE - .011, 'z', 'ffffff', (True, False), smooth=True); p.light((x, y, PLATE - .03), (.12, .12), 620, 7300)


def column(p, x, y, h=.30, k=.155):
    """Square foot, corners cut away between two rows of triangles, square head. h: half its width, k: how much of the corner goes."""
    r = p.r; Z = [0., .36, .70, 1.25, 1.80, 2.35, 2.90, 3.24, 3.62, PLATE]; T = ('d3cab8', 'bdb29e', 'a9a9a4', 'ddd7c9', 'c8b799', 'b4b5b1'); o = lambda: r.random(2)*2.4
    def put(P, n, t): n = np.array(n, float); n /= np.linalg.norm(n); u = np.array([-n[1], n[0], 0.]); q = o(); p.oriented('Plain', [np.array([x, y, 0]) + v for v in P], [n]*len(P), [((v@u)/2.4 + q[0], v[2]/2.4 + q[1]) for v in map(np.array, P)], [(0, i, i + 1) for i in range(1, len(P) - 1)], lin(t)*r.uniform(.94, 1.05))
    for i in range(4):
        a = i*pi/2; u, v = np.array([cos(a), sin(a), 0]), np.array([-sin(a), cos(a), 0]); f = lambda e, z, d=h: u*d + v*e + [0, 0, z]
        for z0, z1 in zip(Z[:-1], Z[1:]):
            w = lambda z: h if z <= .36 or z >= 3.24 else h - k
            t = '3b3835' if z0 == 0 else 'b7c6cb' if z0 >= 3.24 else T[r.integers(6)]; put([f(-w(z0), z0), f(w(z0), z0), f(w(z1), z1), f(-w(z1), z1)], u, t)
        A = lambda z: [u*h + v*(h - k) + [0, 0, z], u*(h - k) + v*h + [0, 0, z]]; tip = lambda z: u*h + v*h + [0, 0, z]
        put([tip(.36), A(.70)[1], A(.70)[0]], np.cross(A(.70)[1] - tip(.36), A(.70)[0] - tip(.36)), 'e9e4d8'); put([tip(3.24), A(2.90)[0], A(2.90)[1]], np.cross(A(2.90)[0] - tip(3.24), A(2.90)[1] - tip(3.24)), 'c9bda6')
        for z0, z1 in zip(Z[2:6], Z[3:7]): a0, a1, b0, b1 = *A(z0), *A(z1); put([a0, a1, b1, b0], u + v, T[r.integers(6)])
    p.hits_box((x - h, y - h, 0), (x + h, y + h, PLATE))


def bay():
    p = Part('AcemiBay', 'One bay of the hall, 6 m: floor with crossing white strips, white plate with a star-shaped edge and an eight-sided opening, two columns', seed=1); p.length = BAY; c.floor(p, 0, BAY, FLOOR, (.9, .6), pads=strips_(), lo=.90, hi=1.08, tight=True); ceiling(p, 0, BAY, (.75, 2.25, 3.75, 5.25))
    for s in (1, -1): column(p, XC, s*ROW); [spot(p, x, s*y) for x, y in ((XC - .62, ROW - .75), (XC + .62, ROW - .75), (XC - .62, ROW + .45), (XC + .62, ROW + .45), (XC, 1.25))]
    return p
def end():
    p = Part('AcemiEnd', 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2); p.length = END; c.floor(p, 0, END, FLOOR, (.9, .6), pads=[c.bar((.10, -1.6), (.10, 1.6), .15, LINE), c.bar((.10, -1.6), (2.2, 0), .15, LINE), c.bar((2.2, 0), (.10, 1.6), .15, LINE)], lo=.90, hi=1.08, tight=True)
    ceiling(p, 0, END, (.75, 2.25), False, lambda x: float(np.interp(x, [0, .6, 9], [lat(0.), SLIM, SLIM]))); [spot(p, x, s*1.6) for s in (1, -1) for x in (.8, 2.2)]; return p


def curve(P, n=3):
    """A soft line through points."""
    P = [np.array(q, float) for q in P]; P = [2*P[0] - P[1]] + P + [2*P[-1] - P[-2]]; out = []
    for a, b, d, e in zip(P, P[1:], P[2:], P[3:]):
        for t in np.arange(n)/n: out.append(.5*(2*b + (d - a)*t + (2*a - 5*b + 4*d - e)*t*t + (3*b - a - 3*d + e)*t**3))
    return out + [P[-2]]


def star():
    """Bronze star in the opening: bars from the corners to a ring of eight, twigs with leaves in the fields between."""
    p = Part('AcemiStar', 'Star of bronze bars with twigs for the eight-sided opening, 3 m across; z = 0 its lower side', seed=5, limit=12000); H = HOLE - .02; B, L = '9c7b45', 'b08f56'; R = H/cos(pi/8); C = [np.array([R*cos(a), R*sin(a)]) for a in np.arange(8)*tau/8 + pi/8]; I = [np.array([.56*cos(a), .56*sin(a)]) for a in np.arange(8)*tau/8]; k3 = lambda q, z=0.: (q[0], q[1], z)
    line = lambda a, b, w, t, z=0.: p.bar('Metal', k3(a, z), k3(b, z), w, .035, (0, 0, -1), t, caps=True)
    for i in range(8): line(C[i], C[(i + 1) % 8], .05, B, -.001*(i % 2)); line(C[i], I[i], .045, B, .001); line(C[i], I[(i + 1) % 8], .045, B, .002); line(I[i], I[(i + 1) % 8], .05, B, .003 + .001*(i % 2))
    twigs = [curve(q) for q in ([(.02, .07), (.22, .09), (.40, .15), (.34, .31), (.19, .30), (.18, .19), (.27, .20)], [(.03, .28), (.10, .42), (.21, .45), (.17, .57), (.06, .60), (.03, .74)])]; leaf = [([(0, .10), (.06, .22), (0, .36), (-.06, .22)]), ([(0, .44), (.045, .53), (0, .64), (-.045, .53)])]; side = [[(.30, .11), (.43, .06), (.40, .15)], [(.33, .30), (.36, .36), (.25, .33)], [(.20, .45), (.27, .50), (.18, .53)], [(.10, .42), (.05, .47), (.07, .37)]]
    for i in range(8):
        a = i*tau/8; u, v = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); f = lambda q, m=1: u*(H - q[1]) + v*q[0]*m
        for m in (1, -1):
            for T in twigs: [line(f(q, m), f(r, m), .024, L, .006 + .0012*(j % 2) + .0004*m) for j, (q, r) in enumerate(zip(T[:-1], T[1:]))]
            for T in side: O = [tuple(f(q, m)) for q in T]; O = O if np.cross(np.subtract(O[1], O[0]), np.subtract(O[2], O[0])) > 0 else O[::-1]; p.prism('Metal', O, .003, .03, 'z', L, (True, True), smooth=False)
        for T in leaf: O = [tuple(f(q)) for q in T]; O = O if np.cross(np.subtract(O[1], O[0]), np.subtract(O[2], O[0])) > 0 else O[::-1]; p.prism('Metal', O, .002, .03, 'z', L, (True, True), smooth=False)
    return p


def chandelier():
    """A cone of glass drops, wide at the top, that hangs through the star; z = 0 is the lid of the opening."""
    p = Part('AcemiLamp', 'Chandelier: a cone of glass drops, 0.96 m across and 0.95 m high; z = 0 is the ceiling of the opening', seed=9, limit=9000); g = 'fffdf6'; top = -.16; p.rod('Metal', [(0, 0, -.03), (0, 0, top)], .02, 8, 'c9b98f'); p.lathe('Metal', [(0, 0), (.13, 0), (.10, -.05), (0, -.06)][::-1], 14, 'c9b98f'); R = [(.48, 0.), (.46, .11), (.42, .22), (.36, .33), (.29, .43), (.21, .53), (.12, .62), (.05, .69)]
    p.lathe('Lamp', [(0, top - .74), (.06, top - .66), (.16, top - .52), (.27, top - .36), (.36, top - .18), (.41, top - .02), (0, top - .02)], 18)
    for r, d in R:
        n = max(5, int(tau*r/.058)); z = top - d; p.rod('Metal', [(r*cos(a), r*sin(a), z + .03) for a in np.linspace(0, tau, 21)[:-1]], .007, 5, 'd8c89a', close=True) if r > .1 else None
        for i in range(n):
            a = tau*i/n; x, y = r*cos(a), r*sin(a); w = .019; Q = [(x + w*cos(a + q), y + w*sin(a + q), z - .03) for q in (0, tau/3, 2*tau/3)]; T = (x, y, z + .03); D = (x*.975, y*.975, z - .15)
            for u, v in ((0, 1), (1, 2), (2, 0)): p.poly('Paint', [Q[u], Q[v], T], None, g); p.poly('Paint', [Q[v], Q[u], D], None, g)
    p.light((0, 0, top - .84), (.6, .6), 13000, 3900); p.light((0, 0, top + .03), (.8, .8), 5000, 3900, look=[0., 0., 1.]); return p


def trackwall(): return c.trackwall('AcemiWall', 'Six metres of the wall behind the track: beige marble with strong brown veins over a black base', [(-.75, .34, -.015, 'Granite', '2f2b29'), (.34, WALLTOP, 0., 'Veined', 'ffffff'), (WALLTOP, TOP, .02, 'Paint', 'f6f2e6')])
def edge(): return c.edge('AcemiEdge', 'Six metres of the platform edge: brown granite', [(-.60, 0., 'Granite', ('6f645e', '655b55', '7a6f68'))], face=('6d635d', '35312e', '302d2a'))


# ---- ways up and the hall
RISE = 8.3
LOOKS = dict(wall=('Veined', 'fbf7ef'), end=('Veined', 'fbf7ef'), step='85807a', ceiling=TOP + .15, warm=4300)
def up(): return c.well('AcemiUp', 'From the platform to the hall, 8.3 m up: two escalators and beside them stairs', RISE, dict(LOOKS, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def starline(x, y, R=2.15, r=1.62):
    """The outline of a star with eight points, a small rhombus in its middle."""
    P = [(x + q*cos(a), y + q*sin(a)) for i in range(8) for q, a in ((R, i*tau/8), (r, (i + .5)*tau/8))]; return c.chain(P, .15, 'e2e2dc', True) + [([(x - .42, y), (x, y - .22), (x + .42, y), (x, y + .22)], 'e2e2dc')]
def hall_floor(p): c.floor(p, 0, 22., ('7d7d7a', '878784', '747472'), (1.8, 1.8), 8.5, pads=[q for x in (3.6, 8.2, 17.) for q in starline(x, 0)] + [q for x in (5.9, 14.) for s in (1, -1) for q in starline(x, s*5.9)], lo=.95, hi=1.05, hit=False, tight=True)
def hall(): return c.stock('AcemiHall', 'Hall with the turnstiles, 22 by 17 m: pillars and walls of grey-green marble, white beams across, white stars in a grey floor', ('Green', 'ffffff'), [(-.01, .16, 'Granite', '4a4a48', .02), (.16, 2.62, 'Green', ('ffffff',))], hall_floor, 'f0f0ee', (.16, '4a4a48'), h=.42, lamps='beams')


N = 'Acemi'
PIECES = {'AcemiBay': bay, 'AcemiEnd': end, 'AcemiEdge': edge, 'AcemiWall': trackwall, 'AcemiStar': star, 'AcemiLamp': chandelier, 'AcemiUp': up, 'AcemiHall': hall,
          'AcemiName': lambda: c.name('AcemiName', 'The name in dark letters and the stations towards Dərnəgül on green plates', 'MEMAR ƏCƏMİ', .24, 1.6, [f'p{i}' for i in range(7, 10)], tint='4b4038', dz=-.42), 'AcemiName2': lambda: c.name('AcemiName2', 'The same with the stations towards Şah İsmayıl Xətai', 'MEMAR ƏCƏMİ', .24, 1.6, [f'p{i}' for i in range(5, -1, -1)], tint='4b4038', dz=-.42),
          'AcemiSeat': lambda: c.seat('AcemiSeat', 'Seat of grey steel on one foot, at a column'), 'AcemiScreen': lambda: c.screen('AcemiScreen', PLATE - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('AcemiMouth', sh.IN - 5.65, TOP + .15, 'fbf7ef', 'Veined')}
