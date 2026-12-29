"""Nəsimi (2008): a wide hall with a net of stars in the floor, a star with a lit flower in the grey metal ceiling of every bay, round columns of white marble with violet veins and steel, walls of honey-coloured stone with five violet strips. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, tan
import core, steel, stones, columns as c, shallow as sh, stations as st
from core import Part, lin, turn
from stations import flat

ARTIST = 1
stones.use({'Violet': (stones.tiger(2.8, (.70, .40), ('eeecf0', 'e6e3ea', 'f3f2f3'), '5d5270', 'b7b0c1', .30, .30, 1.0, .030, (3, 60), seed=71, spread=.025, rough=.16), 2.8), 'Honey': (stones.slabs(3., (.60,), (1.2, .9), ('dcb888', 'd4ae7c', 'e2c093', 'd9b382'), None, 'b5854f', .22, (2, 10), (2., 1.), .05, .035, seed=73, joint=.0008, pale='ead0a8', whiten=.3, rough=.2), 3.),
            'Brown': (stones.slabs(2.6, (.65,), (.65, 1.3), ('3a2224', '452a2a', '2f1c1f'), None, 'c9b8b4', .75, (3, 16), (1., 1.), .12, .06, seed=75, pale='5b3a38', whiten=.3, rough=.14), 2.6)},
           stones.sheet('Nəsimi', 'green', ((('Cavadxan küçəsi', 'Javadkhan street'), ('Süleyman Sani Axundov küçəsi', 'S. S. Akhundov street'), ('Avtobuslar', 'Buses')), (('8-ci mikrorayon', '8th microdistrict'), ('Bazar', 'Market')))))
core.ART['metal'] = steel.sheets
EDGE, TRACK, WALL, MEET = 7.5, 8.95, 10.85, 6.4
BAY, ROW, COLS, END = 6., 3.6, 16, 3.
XC, XH = .62, 3.62                              # in a bay: the columns, the middle of the stars
SLAB, PLATE, LID, TOP = 4.40, 4.90, 5.22, 5.25  # ceiling over the columns, in the middle, in the star; over the tracks
IN, OUT = 3.02, 5.90                            # the lower ceiling goes from here to there
TIP = 2.33; D = TIP*cos(3*pi/8)                 # the star in the ceiling; how far its eight lines pass from its middle
NET, WIDE = 1.55, .17                           # the same for the lines in the floor, their width
RED, ORANGE, CREAM, GREEN = ('b0573f', 'a64f39', 'b96047'), ('c07a55', 'b87150', 'c8835d'), ('d9d2bd', 'd0c8b2', 'e0dac8'), ('2f5147', '35594e', '294840')
GREY, PALE, WARM = 'd6d7da', 'e9e9ef', 4900
WAYS = [np.array([cos(a), sin(a)]) for a in (np.arange(8) + .5)*tau/8]


def cells(p, x0, x1, y1, d, w, size):
    """The rectangle cut by the eight lines round the middle of every bay: list of (outline, how many lines it lies outside of, on a line?, middle of the star)."""
    out = []
    for m in (XH - BAY, XH, XH + BAY):
        a, b = max(x0, m - BAY/2), min(x1, m + BAY/2)
        if b < a + 1e-6: continue
        for q in st.grid(a, b, -y1, y1, *size, 0):
            L = [(np.asarray(q[0], float), 0, False)]
            for n in WAYS:
                M = []
                for P, k, on in L:
                    e = d + n[0]*m; inn, rest = st.halves(P, n, e - w/2)
                    if inn is not None: M.append((inn, k, on))
                    if rest is not None:
                        if w: mid, far = st.halves(rest, n, e + w/2); M += [(mid, k, True)] if mid is not None else []
                        else: far = rest
                        if far is not None: M.append((far, k + 1, on))
                L = M
            out += [(P, k, on, m) for P, k, on in L if len(P) > 2]
    return out


def floor(p, x0, x1):
    r = p.r
    for P, k, on, m in cells(p, x0, x1, EDGE - .60, NET, WIDE, (1.5, 1.15)):
        t = GREEN if on else RED if k <= 1 else CREAM if k == 2 else ORANGE; flat(p, 'Granite', [(*q, 0.) for q in P], (0, 0, 1), lin(t[int(r.integers(3))])*r.uniform(.95, 1.05), axes=(0, 1))
    if x0 < XH < x1: O = c.circle(XH, 0, .30, 8); p.prism('Granite', O, 0, .0012, 'z', CREAM[0], (False, True), smooth=False)
    p.hits_box((x0, -EDGE + .6, -.3), (x1, EDGE - .6, 0))


def ceiling(p, x0, x1, stars=True):
    W = WALL + .3; X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.5) + 1))
    if stars:
        for P, k, on, m in cells(p, x0, x1, IN, D, 0., (3., 1.51)):
            if k >= 3 or m != XH: flat(p, 'Paint', [(*q, PLATE) for q in P], (0, 0, -1), GREY, axes=(0, 1))
            elif k: flat(p, 'Paint', [(*q, LID) for q in P], (0, 0, -1), 'bcbdc2', axes=(0, 1))
        V = D/cos(3*pi/8)*np.array([[cos(a), sin(a)] for a in np.arange(8)*tau/8]); U = TIP*.5412*np.array([[cos(a), sin(a)] for a in (np.arange(8) + .5)*tau/8]); O = [q for i in range(8) for q in (V[i], U[i])]
        for k_, (a, b) in enumerate(zip(O, O[1:] + O[:1])):
            A, B = (XH + a[0], a[1]), (XH + b[0], b[1]); n = np.array([-(b - a)[1], (b - a)[0]]); n = n/np.linalg.norm(n); flat(p, 'Paint', [(*A, PLATE), (*B, PLATE), (*B, LID), (*A, LID)], (*n, 0), 'a2a3a8'); p.bar('Paint', (*(np.array(A) - n*.05), PLATE - .045 - k_ % 2*.002), (*(np.array(B) - n*.05), PLATE - .045 - k_ % 2*.002), .13, .05, (0, 0, -1), 'e3e4e6', caps=True)
        F = [np.array([cos(i*tau/16), sin(i*tau/16)])*(.86 if i % 2 else 1.02) for i in range(16)]; at = lambda q, z: (XH + q[0], q[1], z); z = PLATE - .02
        for i in range(16):
            a, b = F[i], F[(i + 1) % 16]; flat(p, 'Paint', [at(a, z), at(b, z), at(b*1.13, z), at(a*1.13, z)], (0, 0, -1), 'e3e4e6', axes=(0, 1)); flat(p, 'Paint', [at(a*1.13, z), at(b*1.13, z), at(b*1.13, LID), at(a*1.13, LID)], (*(a + b), 0), '9a9a9e'); flat(p, 'Paint', [at(a, z), at(b, z), at(b, z + .14), at(a, z + .14)], (*-(a + b), 0), 'd9d9dc'); flat(p, 'Lamp', [at(a*.0, z + .14), at(a, z + .14), at(b, z + .14)], (0, 0, -1), 'ffffff', axes=(0, 1))
            if i % 2: p.bar('Paint', at(a*.16, z + .10), at(a*.99, z + .10), .028, .04, (0, 0, -1), '5f6064')
        p.prism('Paint', c.circle(XH, 0, .17, 8), z + .06, z + .14, 'z', 'c9cacc', (True, False), smooth=False); p.prism('Lamp', c.circle(XH, 0, .11, 12), z + .045, z + .061, 'z', 'ffffff', (True, False), smooth=False); p.light((XH, 0, PLATE - .08), (1.5, 1.5), 19000, 5400)
        for i in range(8): q = WAYS[i]*1.72; spot(p, XH + q[0], q[1], PLATE)
    else: c.sheet(p, X, (-IN, 0, IN), PLATE, GREY)
    for s in (1, -1):
        f = lambda ya, za, yb, zb, n, t, m='Paint': [flat(p, m, [(a, s*ya, za), (b, s*ya, za), (b, s*yb, zb), (a, s*yb, zb)], (0, s*n[0], n[1]), t) for a, b in zip(X[:-1], X[1:])]
        f(IN, SLAB, IN, PLATE, (-1, 0), 'c3c4c8'); f(IN, SLAB, 4.5, SLAB, (0, -1), GREY); f(4.5, SLAB, OUT, SLAB, (0, -1), GREY); f(OUT, SLAB, OUT, TOP, (1, 0), 'd6d6da'); f(OUT, TOP, 8.5, TOP, (0, -1), PALE); f(8.5, TOP, W, TOP, (0, -1), PALE)
        for y in (IN + .07, 4.5, OUT - .07): p.box('Paint', (x0, s*y - .006, SLAB - .003), (x1, s*y + .006, SLAB), '6f6f73', skip='xXZ')
        for i in range(max(1, round((x1 - x0)/1.5))): x = x0 + .75 + 1.5*i; p.box('Paint', (x - .006, min(s*IN, s*OUT), SLAB - .003), (x + .006, max(s*IN, s*OUT), SLAB), '6f6f73', skip='yYZ'); spot(p, x, s*5.2, SLAB, 900)
        p.box('Lamp', (x0, min(s*(OUT + .10), s*(OUT + .16)), SLAB + .10), (x1, max(s*(OUT + .10), s*(OUT + .16)), SLAB + .13), skip='xXz'); p.box('Paint', (x0, min(s*OUT, s*(OUT + .22)), SLAB), (x1, max(s*OUT, s*(OUT + .22)), SLAB + .10), 'd6d6da', skip='xX')
        for i in range(max(1, round((x1 - x0)/1.5))): p.light((x0 + .75 + 1.5*i, s*(OUT + .13), SLAB + .16), (1.4, .06), 7000, 6300, look=[0., s*.75, .66])


def spot(p, x, y, z, lumen=700): p.prism('Metal', c.circle(x, y, .095, 12), z - .012, z, 'z', 'd9dbdd', (True, False), smooth=True); p.prism('Lamp', c.circle(x, y, .065, 10), z - .018, z - .011, 'z', 'ffffff', (True, False), smooth=True); p.light((x, y, z - .03), (.12, .12), lumen, 6000)


def column(p, x, y):
    """Marble below, a ring of two steel tubes at 1 m, a steel drum above, and a folded capital."""
    c.many(p, x, y, 20, .44, [(0, .13, 'Granite', GREEN[1], .46), (.13, .92, 'Violet', 'ffffff', None), (.92, 1.12, 'Brown', 'ffffff', .425), (1.12, 2.10, 'Violet', 'ffffff', None)])
    R = [(.44, 2.10), (.465, 2.11), (.465, 2.16), (.445, 2.17), (.445, 3.62), (.475, 3.64), (.475, 3.70), (.44, 3.71)]; n = 24
    with p.at(turn(at=(x, y, 0))): p.lathe('Metal', R, n, 'c0c2c6')
    for z, r0, r1, m, t, up in ((.13, .44, .46, 'Granite', GREEN[1], 1), (.92, .425, .44, 'Violet', 'ffffff', 1), (1.12, .425, .44, 'Violet', 'ffffff', -1)):          # small ledges
        for i in range(20): q = [(x + k/cos(pi/20)*cos(a), y + k/cos(pi/20)*sin(a), z) for k, a in ((r0, (i - .5)*tau/20), (r1, (i - .5)*tau/20), (r1, (i + .5)*tau/20), (r0, (i + .5)*tau/20))]; flat(p, m, q, (0, 0, up), t, axes=(0, 1))
    for z in (.94, 1.10): p.rod('Metal', [(x + .52*cos(a), y + .52*sin(a), z) for a in np.linspace(0, tau, 29)[:-1]], .022, 8, 'cdd0d2', close=True)
    for i in range(8): a = i*tau/8; p.rod('Metal', [(x + .42*cos(a), y + .42*sin(a), 1.02), (x + .52*cos(a), y + .52*sin(a), 1.02)], .012, 6, 'b9bcbf'); p.rod('Metal', [(x + .52*cos(a), y + .52*sin(a), .94), (x + .52*cos(a), y + .52*sin(a), 1.10)], .010, 6, 'b9bcbf')
    lo = [np.array([x + .455*cos(a), y + .455*sin(a), 3.70]) for a in np.arange(8)*tau/8]; hi = [np.array([x + .60*cos(a), y + .60*sin(a), SLAB]) for a in (np.arange(8) + .5)*tau/8]
    for i in range(8):
        for T, t in (((lo[i], lo[(i + 1) % 8], hi[i]), 'a4a6aa'), ((hi[i - 1], hi[i], lo[i]), 'd5d7da')): N = np.cross(T[1] - T[0], T[2] - T[0]); N = N if N[:2]@((T[0] + T[1] + T[2])[:2]/3 - [x, y]) > 0 else -N; flat(p, 'Metal', T, N/np.linalg.norm(N), t)
    p.prism('Metal', [tuple(q[:2]) for q in lo], 3.695, 3.70, 'z', '9a9ca0', (True, False), smooth=False)


def bay(): p = Part('NesimiBay', 'One bay of the hall, 6 m: a star with its net in the floor, a star with a lit flower in the ceiling, two columns of marble and steel', seed=1); p.length = BAY; floor(p, 0, BAY); ceiling(p, 0, BAY); [column(p, XC, s*ROW) for s in (1, -1)]; return p
def end(name, a, col):
    """The last 3 m: the net goes on as in the bay from a."""
    p = Part(name, 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2); p.length = END; global XH; keep = XH
    try: XH = keep - a; floor(p, 0, END)
    finally: XH = keep
    ceiling(p, 0, END, False)
    if col: [column(p, XC, s*ROW) for s in (1, -1)]
    return p


def trackwall():
    b = [(-.75, .26, -.02, 'Granite', '6e4238')]; z = .26
    for k in range(5): b += [(z, z + .46, 0., 'Honey', 'ffffff'), (z + .46, z + .60, 0., 'Violet', 'b9b2c6')]; z += .60
    return c.trackwall('NesimiWall', 'Six metres of the wall behind the track: honey-coloured stone with five violet strips, white plates above', b + [(z, 3.70, 0., 'Honey', 'ffffff'), (3.70, 3.76, .03, 'Metal', 'b9bcc0'), (3.76, 4.40, -.02, 'Paint', PALE), (4.40, 4.44, .03, 'Metal', 'b9bcc0'), (4.44, TOP, -.02, 'Paint', PALE)], limit=9000)
def edge(): return c.edge('NesimiEdge', 'Six metres of the platform edge: cream and dark green granite', [(-.60, -.45, 'Granite', GREEN), (-.45, 0., 'Granite', ('b9ad97', 'c2b7a2', 'b0a48e'))], face=('8d8272', '35312e', '302d2a'))


# ---- ways up and the hall
RISE = 10.5
LOOKS = dict(wall=('Violet', 'ffffff'), end=('Brown', 'ffffff'), step='46524c', ceiling=TOP + .1, inner=MEET, lintel=3.0, warm=4700, lumen=7000)
def up(): return c.well('NesimiUp', 'From the platform to the hall, 10.5 m up: two escalators and stairs in a gate of dark brown marble', RISE, dict(LOOKS, groups=[(1.485, (-.77, .77), 1.515)], flights=[(-3., -.03)]))
def stairs(): return c.well('NesimiStairs', 'From the platform to the hall, 10.5 m up: broad dark stairs in a gate of dark brown marble', RISE, dict(LOOKS, groups=(), flights=[(-3., 3.)]))
def hall_floor(p):
    P = []
    for s in (1, -1): P += [([(0, s*k - w/2), (22., s*k - w/2), (22., s*k + w/2), (0, s*k + w/2)], t) for k, w, t in ((2.7, .22, GREEN[0]), (3.0, .28, CREAM[0]), (7.6, .22, GREEN[0]))]
    for x in (4., 9., 18.): P += c.chain([(x - 1.6, 0), (x, 1.6), (x + 1.6, 0), (x, -1.6)], .20, CREAM[0], True) + c.chain([(x - 1.13, -1.13), (x - 1.13, 1.13), (x + 1.13, 1.13), (x + 1.13, -1.13)], .20, CREAM[0], True)
    c.floor(p, 0, 22., ('9c7a63', '92705a', 'a5836c'), (.9, .9), 8.5, pads=P, lo=.95, hi=1.05, hit=False, tight=True)
def hall(): return c.stock('NesimiHall', 'Hall with the turnstiles, 22 by 17 m: white marble with violet veins, pillars of dark brown marble, stars of pale strips in the floor', ('Violet', 'ffffff'), [(-.01, .20, 'Granite', GREEN[1], .02), (.20, 2.62, 'Brown', ('ffffff',))], hall_floor, 'eeeeec', (.20, GREEN[1]), h=.36, lamps='panels', warm=4600)


N = 'Nesimi'
PIECES = {'NesimiBay': bay, 'NesimiEnd': lambda: end('NesimiEnd', 0., True), 'NesimiEnd2': lambda: end('NesimiEnd2', 2*XH, False), 'NesimiEdge': edge, 'NesimiWall': trackwall, 'NesimiUp': up, 'NesimiStairs': stairs, 'NesimiHall': hall,
          'NesimiName': lambda: c.name('NesimiName', 'The name in steel letters and the stations towards Dərnəgül on green plates', 'NƏSİMİ', .30, 1.5, ['p8', 'p9'], tint='c3c6c9', dz=-.55), 'NesimiName2': lambda: c.name('NesimiName2', 'The same with the stations towards Şah İsmayıl Xətai', 'NƏSİMİ', .30, 1.5, [f'p{i}' for i in range(6, -1, -1)], tint='c3c6c9', dz=-.55),
          'NesimiSeat': lambda: c.seat('NesimiSeat', 'Seat of grey steel on one foot, at a column'), 'NesimiScreen': lambda: c.screen('NesimiScreen', PLATE - 3.0), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths_of('NesimiMouth', MEET - TRACK, TOP + .1, 'ffffff', 'Brown')}
