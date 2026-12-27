"""All pieces of the flyovers and foot bridges. Sizes in metres, from photographs (README.md says which)."""
import numpy as np
from parts import Piece, paint, WHITE
import textures as T

FACING, PLAIN, STONE = '#ded9cf', '#d5cfc3', None      # mean colours of the pictures that are painted over
GREY, CREAM, IVORY = paint('#c2c1bb', FACING), paint('#c0b4a0', FACING), paint('#d6c9ab', FACING)
IRON_CREAM, IRON_WHITE, IRON_GREY, IRON_BLACK, IRON_DARK = [paint(c, PLAIN) for c in ('#c3b8a6', '#d0d1cc', '#8b9092', '#26262a', '#3a3e44')]
SAND = np.array([1., .86, .64])                        # sand-coloured concrete
SOOT = .62*WHITE
B = {k: (0, v[0], 1, v[1]) for k, v in T.BANDS.items()}
S = {k: (0, v[0], 1, v[1]) for k, v in T.STONE.items()}
I = T.IRON
ALL = []


def new(*a, **k): p = Piece(*a, **k); ALL.append(p); return p


def hit(x, y, z): return dict(size=[round(b - a, 3) for a, b in (x, y, z)], middle=[round((a + b)/2, 3) for a, b in (x, y, z)])


def ball(p, mat, c, r, tint, n=8, box=None, rows=(-.9, -.45, 0, .45, .9), stretch=1.):
    rings = [[(c[0] + r*np.cos(a)*np.sqrt(1 - q*q), c[1] + r*np.sin(a)*np.sqrt(1 - q*q), c[2] + r*q*stretch) for a in np.arange(n)/n*2*np.pi] for q in rows]
    p.loft(mat, rings, [tint]*len(rings), group=('ball', len(p.faces)), box=box)


# ------------------------------------------------------------------ deck edges: y = 0 is the edge of the asphalt, the street looks at them from -y

def edges():
    L = 5.
    p = new('EdgeWing', 'thin light edge with a drip, the slab runs back under the deck down to the box girder; drain spout', L, hit=[], limit=200, ends=True)
    dark, mid = .55*WHITE, .85*WHITE
    P = [(-.62, -.52), (-.55, -.52), (-.53, -.46), (1.35, -.78), (2., -1.60), (2.12, -1.60), (2.12, -.24), (0, -.24), (0, 0), (-.62, 0)]
    c = lambda a, t0, t1: ('Concrete', None, a, 0, t0, t1); f = lambda a, b, t0=GREY*.86, t1=GREY*.86: ('Facing', B['edge'], a, b, t0, t1)
    p.run(L, P, [f(.0, .05), f(.05, .06, GREY*.6, GREY*.6), c(0, .7*WHITE, mid), c(1.9, mid, .9*WHITE), c(2.9, .9*WHITE, .95*WHITE), c(0, dark, dark), c(0, dark, dark), c(0, dark, dark), f(.9, 1), f(.99, .70)])
    p.tube('Iron', (1.35, -.38, -.40), (1.35, -.38, -.86), .055, 8, IRON_GREY)
    p = new('EdgePanel', 'cap with a drip over upright facing panels 2.5 m wide with open joints; drain spout', L, hit=[], limit=200, ends=True)
    P = [(-.48, -1.55), (.30, -1.55), (.30, -.10), (0, -.10), (0, 0), (-.64, 0), (-.64, -.20), (-.58, -.20), (-.56, -.16), (-.48, -.16)]
    k = lambda a, b, t=1.: ('Facing', B['edge'], a, b, CREAM*t, CREAM*t)
    p.run(L, P, [c(0, .75*WHITE, .8*WHITE), c(0, dark, dark), c(0, dark, dark), c(0, dark, dark), k(.9, 1), k(1, .89), k(0, .03), k(.03, .05, .6), k(0, .03, .5), k(.3, .32, .35)])
    for x in (-1.25, 1.25):                      # panels stand 5 cm before the beam and hang 8 cm below it
        n = len(p.faces); p.box('Facing', x - 1.238, x + 1.238, -.53, -.485, -1.63, -.205, CREAM)
        for i in range(n, len(p.faces)):
            m, q, uv, t, nn, g = p.faces[i]; side = abs(nn[1]) > .5; uv = np.stack([(q[:, 0] + 2.5)/5 if side else q[:, 1]*.2 + .1 + .3*i, B['edge'][1] + (q[:, 2] + 1.63)/1.425*.36 if abs(nn[2]) < .5 else .1 + q[:, 1]*.2], 1); p.faces[i] = (m, q, uv, t*(1 if side else .7), nn, g)
    p.tube('Iron', (0, -.40, -1.50), (0, -.40, -1.88), .055, 8, IRON_GREY)


# ------------------------------------------------------------------ parapets: y = 0 is the edge of the asphalt, the driver looks at them from -y

def barrier(p, L, tint, high=.80, x0=None):
    """Concrete wall with a sloping foot."""
    P = [(0, 0), (.52, 0), (.52, high), (.18, high), (.12, .30), (0, .10)]; w = B['wall']; k = lambda a, b, t0=tint, t1=tint: ('Facing', w, a, b, t0, t1)
    p.run(L, P, [k(.5, .6, tint*.5, tint*.5), k(.05, .98), k(.80, .95, tint, tint), k(.98, .40), k(.40, .13), k(.13, 0)])


def rods(p, L, y, z, h, tint, w=.05):
    """A flat iron bar along the whole length."""
    a, b, c_, d = I['plain']; g = .01; bx = (a + g, b + g, c_ - g, d - g); f = lambda q0, q1: ('Iron', bx, q0, q1, tint, tint)
    p.run(L, [(y - w/2, z), (y + w/2, z), (y + w/2, z + h), (y - w/2, z + h)], [f(.1, .2), f(.2, .3), f(.3, .4), f(.4, .5)])


def parapets():
    L = 5.
    p = new('ParapetLace', 'pale concrete barrier, behind it a black cast railing with gold leaves', L, hit=[hit((-2.5, 2.5), (0, .52), (0, 1.5))], limit=500, ends=True)
    barrier(p, L, GREY, .80); y = .40
    p.plate(-2.5, 2.5, y, .84, 1.44, I['lace'], .035, part=(0, 2), ends=(False, False)); rods(p, L, y, 1.44, .035, IRON_BLACK*1.2, .06)
    for x in (-1.25, 1.25):
        p.iron(x - .045, x + .045, y - .045, y + .045, .78, 1.50, IRON_BLACK*1.2); p.iron(x - .065, x + .065, y - .065, y + .065, .795, .87, IRON_BLACK*1.2); p.iron(x - .06, x + .06, y - .06, y + .06, 1.46, 1.49, paint('#b08a3e', PLAIN))
        ball(p, 'Iron', (x, y, 1.545), .055, paint('#b08a3e', PLAIN), 8, I['plain'], (-.95, -.3, .5, .97))
    p = new('ParapetLily', 'beige barrier wall with a cast railing in the same colour: lilies and arcs between posts with knobs', L, hit=[hit((-2.5, 2.5), (0, .52), (0, 1.75))], limit=500, ends=True)
    w = B['wall']; k = lambda a, b, t=1.: ('Facing', w, a, b, CREAM*t, CREAM*t)
    p.run(L, [(0, 0), (.62, 0), (.62, .84), (.02, .80), (.02, .06), (0, .06)], [k(.5, .6, .5), k(.05, .98), k(.70, .97), k(1, .05), k(.05, .06, .8), k(.03, 0)]); y = .40; z = .90
    e = I['lily']; W = 5/3
    for a, b, q, o in ((-2.5, -W, (.5, 1), (False, True)), (-W, 0, (0, 1), (True, True)), (0, W, (0, 1), (True, True)), (W, 2.5, (0, .5), (True, False))): p.plate(a, b, y, z, z + .72, e, .035, IRON_CREAM, part=q, ends=o)
    rods(p, L, y, z + .715, .03, IRON_CREAM, .06); rods(p, L, y, z - .012, .03, IRON_CREAM, .06)
    for x in (-W, 0, W):
        p.iron(x - .058, x + .058, y - .058, y + .058, .80, 1.68, IRON_CREAM); p.iron(x - .085, x + .085, y - .085, y + .085, .81, .87, IRON_CREAM); p.iron(x - .080, x + .080, y - .080, y + .080, 1.665, 1.70, IRON_CREAM)
        ball(p, 'Iron', (x, y, 1.765), .058, IRON_CREAM, 6, I['plain'], (-.95, -.2, .35, .95), 1.25)
    p = new('ParapetLoops', 'low kerb, light concrete posts with a ball on top, dark steel loops between them', L, hit=[hit((-2.5, 2.5), (0, .50), (0, 1.2))], limit=500, ends=True)
    k = lambda a, b, t=1.: ('Facing', w, a, b, IVORY*t, IVORY*t); p.run(L, [(0, 0), (.50, 0), (.50, .24), (.04, .24), (0, .20)], [k(.5, .6, .5), k(0, .3), k(.70, .9), k(.95, .98), k(.24, 0)]); y = .28
    for a, b, q, o in ((-2.5, -1.375, (.5, 1), (False, True)), (-1.125, 1.125, (0, 1), (True, True)), (1.375, 2.5, (0, .5), (True, False))): p.plate(a, b, y, .28, 1.08, I['loops'], .035, part=q, ends=o)
    for x in (-1.25, 1.25):
        post(p, x, y, .125, .20, 1.12, IVORY)
        ball(p, 'Facing', (x, y, 1.27), .085, IVORY, 8, (.1, .66, .3, .80), (-.9, -.3, .4, .95))
    p = new('ParapetStar', 'low kerb and a black railing with gold stars in rings between round posts', L, hit=[hit((-2.5, 2.5), (0, .50), (0, 1.1))], limit=500, ends=True)
    k = lambda a, b, t=1.: ('Facing', w, a, b, GREY*.8*t, GREY*.8*t); p.run(L, [(0, 0), (.50, 0), (.50, .16), (.03, .16), (0, .13)], [k(.5, .6, .5), k(0, .2), k(.70, .9), k(.95, .98), k(.16, 0)]); y = .27; z = .20; e = I['star']; bl = IRON_BLACK*1.2
    for a, b, q, o in ((-2.5, -W, (.5, 1), (False, True)), (-W, 0, (0, 1), (True, True)), (0, W, (0, 1), (True, True)), (W, 2.5, (0, .5), (True, False))): p.plate(a, b, y, z, z + .85, e, .035, part=q, ends=o)
    rods(p, L, y, z + .83, .035, bl, .055)
    for x in (-W, 0, W):
        p.tube('Iron', (x, y, .14), (x, y, 1.12), .046, 8, bl); p.iron(x - .065, x + .065, y - .065, y + .065, .15, .19, bl); ball(p, 'Iron', (x, y, 1.155), .05, bl, 8, I['plain'], (-.95, -.2, .6, .97))
    p = new('ParapetPipe', 'plain grey barrier with two steel pipes on posts: ramps and fast roads', L, hit=[hit((-2.5, 2.5), (0, .52), (0, 1.15))], limit=500, ends=True)
    barrier(p, L, GREY*.93, .80); y = .36
    for z, r in ((1.16, .038), (.98, .026)): p.tube('Iron', (-2.5, y, z), (2.5, y, z), r, 8, IRON_WHITE*.85, caps=False)
    for x in (-1.875, -.625, .625, 1.875): p.iron(x - .012, x + .012, y - .05, y + .05, .79, 1.15, IRON_WHITE*.85); p.iron(x - .07, x + .07, y - .08, y + .08, .795, .815, IRON_WHITE*.8)
    # where a bridge begins
    for name, tint, what in (('ParapetEnd', GREY, 'grey'), ('ParapetEndCream', CREAM, 'beige')):
        p = new(name, f'end post of a parapet, {what} painted stone with a cap; put its middle on the first or last joint', None, hit=[hit((-.4, .4), (-.10, .70), (0, 1.8))], limit=200)
        post(p, 0, .30, .40, 0, .22, tint, cap=False, foot=True); post(p, 0, .30, .34, .20, 1.62, tint, cap=False); post(p, 0, .30, .43, 1.60, 1.74, tint, cap=False)
        q = lambda r, z: [(-r, .30 - r, z), (r, .30 - r, z), (r, .30 + r, z), (-r, .30 + r, z)]; p.loft('Facing', [q(.40, 1.735), q(.10, 1.90)], [tint, tint], box=(.05, .66, .35, .80), soft=False)
    p = new('ParapetRamp', 'barrier that sinks to the road over 3 m, with a warning face; its high end is at x = 1.5', None, hit=[hit((-1.5, 1.5), (0, .52), (0, .5))], limit=100)
    t = GREY; H = lambda x: .12 + .68*(x + 1.5)/3; a, b = -1.5, 1.5
    sec = lambda x: [(x, 0, 0), (x, .52, 0), (x, .52, H(x)), (x, .18*H(x)/.8, H(x)), (x, .12*H(x)/.8, .30*H(x)/.8), (x, 0, .10*H(x)/.8)]; A, C = sec(a), sec(b); v = (0, 0, .95, .95, .38, .12)
    for i in range(6): j = (i + 1) % 6; p.band('Facing', [A[i], A[j], C[j], C[i]], B['wall'], 5, [0, 0, 3, 3], [v[i]*(H(a)/.8 if v[i] > .2 else 1) + (.01 if i == 0 else 0), v[j]*(H(a)/.8 if v[j] > .2 else 1), v[j], v[i]], t)
    A, C = [A[1], A[0], *A[:1:-1]], C[1:] + C[:1]      # cut from the corner that sees all others
    p.band('Facing', A, B['stripes'], 5, [q[1] for q in A], [q[2]/.6 for q in A]); p.band('Facing', C, B['stripes'], 5, [q[1] for q in C], [min(q[2]/.85, .95) for q in C])


def post(p, x, y, r, z0, z1, tint, cap=True, foot=False, ry=None, mat='Facing'):
    """Square post of painted concrete, with a cap."""
    def body(r, z0, z1, low):
        n = len(p.faces); p.box('Facing', x - r, x + r, y - r, y + r, z0, z1, tint, low=tint*low)
        for i in range(n, len(p.faces)):
            m, q, uv, t, nn, g = p.faces[i]; b = B['wall'] if foot else B['paint']
            u = (q[:, 0] if abs(nn[1]) > .5 or abs(nn[2]) > .5 else q[:, 1])/5 + .13 + .23*(i % 4); v = b[1] + np.clip((q[:, 2] if abs(nn[2]) < .5 else q[:, 1] - y + .5) - (0 if foot else min(z0, .9) if abs(nn[2]) < .5 else 0), 0, None)/5
            p.faces[i] = (m, q, np.stack([u, np.clip(v, b[1] + .002, b[3] - .002)], 1), t, nn, g)
    body(r, z0, z1, .82)
    if cap: body(r*1.22, z1 - .01, z1 + .07, .85)


# ------------------------------------------------------------------ undersides: z = 0 is the top of the deck

def undersides():
    L = 5.; c = lambda a, t0, t1: ('Concrete', None, a, 0, t0*WHITE, t1*WHITE)
    p = new('GirderBeam', 'one precast beam with its strip of slab, 2 m wide: put them side by side', L, hit=[], limit=60, ends=True)
    P = [(-.32, -1.45), (.32, -1.45), (.32, -1.25), (.11, -1.08), (.11, -.46), (.40, -.30), (1, -.27), (1, -.10), (-1, -.10), (-1, -.27), (-.40, -.30), (-.11, -.46), (-.11, -1.08), (-.32, -1.25)]
    p.run(L, P, [c(0, .85, .85), c(.7, .85, .8), c(.9, .8, .7), c(1.2, .7, .55), c(1.9, .55, .7), c(2.2, .70, 1.1), c(0, .5, .5), c(0, .5, .5), c(0, .5, .5), c(2.8, 1.1, .70), c(3.4, .7, .55), c(3.7, .55, .7), c(4.4, .7, .8), c(4.7, .8, .85)])
    p = new('GirderCross', 'cross wall between two beams, 2 m wide, where a pillar stands and in the middle of a span', None, hit=[], limit=30)
    p.box('Concrete', -.15, .15, -.99, .99, -1.18, -.28, .75*WHITE)
    p = new('BoxMiddle', 'flat bottom of a box girder, 2 m wide: put as many as fit between two EdgeWing', L, hit=[], limit=40, ends=True)
    p.run(L, [(-1, -1.60), (1, -1.60), (1, -.24), (-1, -.24)], [c(1.25, .95, .95), c(0, .5, .5), c(0, .5, .5), c(0, .5, .5)])


# ------------------------------------------------------------------ pillars: z = 0 is the ground, the top is the underside of the deck; the road above runs along x

TOP, DEEP = 6., -3.


def ring(rx, ry, z, n, cx=0, cy=0, power=2.):
    """Points round an oval; power above 2 makes it a square with round corners."""
    a = (np.arange(n) + .5)/n*2*np.pi; c, s = np.cos(a), np.sin(a); q = (np.abs(c)**power + np.abs(s)**power)**(-1/power); return [(cx + rx*i*k, cy + ry*j*k, z) for i, j, k in zip(c, s, q)]


FOOT = [(DEEP, .75), (0, .75), (.45, .92), (1.0, 1.)]      # dirt from the ground up


def column(p, cy, r, top, n=16, tint=WHITE, warn=True, cx=0):
    p.loft('Concrete', [ring(r, r, z, n, cx, cy) for z, _ in FOOT] + [ring(r, r, top, n, cx, cy)], [tint*t for _, t in FOOT] + [tint*.8], group=('c', cy, cx))
    if warn: stripes(p, [ring(r + .012, r + .012, z, n, cx, cy) for z in (.12, .72)], ('w', cy))


def stripes(p, rings, group):
    """A painted sleeve in yellow and black, thin and closed."""
    A, C = [np.array(q) for q in rings]; n = len(A); e = np.linalg.norm(np.roll(A, -1, 0) - A, axis=1); s = np.r_[0, np.cumsum(e)]; s = s/s[-1]*max(1, round(s[-1]/.5))*.5; m = A.mean(0); inn = lambda q: q + (m - q)*np.array([1, 1, 0])*.04/np.linalg.norm((m - q)[:, :2], axis=1)[:, None]*1.; D, E = inn(A), inn(C + (m - m)); b = B['stripes']
    for i in range(n):
        j = (i + 1) % n; u = [s[i], s[i + 1], s[i + 1], s[i]]
        p.band('Facing', [A[i], A[j], C[j], C[i]], b, 5, u, [.02, .02, .98, .98], group=group); p.band('Facing', [C[i], C[j], E[j], E[i]], b, 5, u, [.96, .96, .98, .98]); p.band('Facing', [D[i], D[j], A[j], A[i]], b, 5, u, [.02, .02, .04, .04]); p.band('Facing', [E[i], E[j], D[j], D[i]], b, 5, u, [.9, .9, .1, .1])


def crossbeam(p, W, z0, z1, wide, tint=WHITE, tip=.55):
    """Beam across the road: full height in the middle, thinner towards the tips."""
    h = W/2; m = W*.30; P = [(-m, z0), (m, z0), (h, z0 + (z1 - z0)*(1 - tip)), (h, z1), (-h, z1), (-h, z0 + (z1 - z0)*(1 - tip))]; x = wide/2; n = len(P)
    p.flat('Concrete', [(x, y, z) for y, z in P], tint*.95); p.flat('Concrete', [(-x, y, z) for y, z in P[::-1]], tint*.95)
    for i in range(n): (a, b), (c, d) = P[i], P[(i + 1) % n]; p.flat('Concrete', [(-x, a, b), (-x, c, d), (x, c, d), (x, a, b)], tint*(.7 if d <= z1 - .1 and b <= z1 - .1 else .9))


def pads(p, ys, x=(-.32, .32)):
    for y in ys:
        for a in x: p.iron(a - .20, a + .20, y - .25, y + .25, TOP - .16, TOP, IRON_DARK)


def pillars():
    st = (1.0, 4.2)
    for W, cols in ((8, (-2.2, 2.2)), (12, (-3.4, 3.4)), (16, (-5., 0, 5.))):
        p = new(f'PillarRound{W}', f'{"two" if len(cols) == 2 else "three"} round columns with a cross beam {W} m wide', None, hit=[hit((-.6, .6), (y - .6, y + .6), (0, TOP)) for y in cols], stretch=st, limit=900, ground=True)
        for y in cols: column(p, y, .58, 4.75)
        crossbeam(p, W, 4.65, TOP - .14, 1.5); pads(p, np.arange(-W/2 + 1, W/2, 2))
    p = new('PillarSquare', 'one square column with cut corners and a warning band at the foot; stand 3 or more across the road', None, hit=[hit((-.55, .55), (-.55, .55), (0, TOP))], stretch=st, limit=300, ground=True)
    q = lambda r, z, k=.08: [(r - k, -r, z), (r, -r + k, z), (r, r - k, z), (r - k, r, z), (-r + k, r, z), (-r, r - k, z), (-r, -r + k, z), (-r + k, -r, z)]
    p.loft('Concrete', [q(.55, z) for z, _ in FOOT] + [q(.55, 5.70), q(.42, 5.78), q(.42, TOP)], [WHITE*t*1.08 for _, t in FOOT] + [WHITE*.85, WHITE*.6, WHITE*.55], soft=False)
    stripes(p, [q(.562, z) for z in (.10, .70)], None)
    p = new('PillarWall', 'wide wall with round ends, 6 m across the road', None, hit=[hit((-.65, .65), (-3, 3), (0, TOP))], stretch=st, limit=500, ground=True)
    def wall(r, half, z, n=6):
        t = np.linspace(0, np.pi, n + 1); return [(r*np.cos(a), half - r + r*np.sin(a), z) for a in t] + [(-r*np.cos(a), -half + r - r*np.sin(a), z) for a in t]
    p.loft('Concrete', [wall(.60, 3., z) for z, _ in FOOT] + [wall(.60, 3., 5.30)], [WHITE*t for _, t in FOOT] + [WHITE*.85], group='wall')
    p.loft('Concrete', [wall(.60, 3., 5.28), wall(.78, 3.18, 5.42), wall(.78, 3.18, TOP - .14)], [WHITE*.7, WHITE*.9, WHITE*.95], soft=False); pads(p, (-2.2, 0, 2.2))
    stripes(p, [wall(.612, 3.012, z) for z in (.12, .72)], 'w')
    p = new('PillarSlant', 'thin wall that widens upwards from 5.4 m to 8 m, rough plaster colour', None, hit=[hit((-.6, .6), (-3, 3), (0, TOP))], stretch=st, limit=300, ground=True)
    q = lambda half, z, r=.55, k=.14: [(r - k, -half, z), (r, -half + k, z), (r, half - k, z), (r - k, half, z), (-r + k, half, z), (-r, half - k, z), (-r, -half + k, z), (-r + k, -half, z)]; t = np.array([1., .95, .80])
    p.loft('Concrete', [q(2.7, z) for z, _ in FOOT] + [q(2.76, 4.2), q(4.0, TOP - .14)], [t*k for _, k in FOOT] + [t*.95, t*.8], soft=False); pads(p, (-3, -1, 1, 3), (0,))
    for W in (8, 12):                                   # sand-coloured pillar that opens upwards, with a foot
        p = new(f'PillarFlare{W}', f'sand-coloured pillar that opens like a flower to {W} m, on a foot', None, hit=[hit((-.85, .85), (-1.4 if W == 8 else -2.2, 1.4 if W == 8 else 2.2), (0, TOP))], stretch=(.57, 3.6), limit=700, ground=True)
        h = 1.15 if W == 8 else 1.9; T_ = SAND
        def sec(hy, hx, z, k=.12): return [(hx, -hy + k, z), (hx, hy - k, z), (hx - k, hy, z), (-hx + k, hy, z), (-hx, hy - k, z), (-hx, -hy + k, z), (-hx + k, -hy, z), (hx - k, -hy, z)]
        p.loft('Concrete', [sec(h + .28, .93, z) for z in (DEEP, 0, .42)] + [sec(h + .10, .75, .56)], [T_*.72, T_*.72, T_*.95, T_], soft=False)
        zs = [.55, 3.6]; hs = [h, h]; t = np.linspace(0, 1, 8)[1:]; zs += list(3.6 + 1.55*t); hs += list(h + (W/2 - h)*(1 - np.sqrt(np.maximum(1 - t**2, 0)))*.55 + (W/2 - h)*.45*t**2.2)
        p.loft('Concrete', [sec(a, .65 + .10*max(0, (z - 3.6)/1.55), z) for a, z in zip(hs, zs)], [T_*.93, T_*.95] + [T_*(.92 - .12*x) for x in t], group=('f', W))
        p.loft('Concrete', [sec(W/2 + .03, .80, z) for z in (5.13, TOP - .14)], [T_*.9, T_], soft=False); pads(p, np.arange(-W/2 + 1, W/2, 2))


# ------------------------------------------------------------------ abutments: z = 0 is the ground, the top is at 6 m, the street looks at them from -y

def courses(p, L, band, step, tint, y=0., deep=.6, top=TOP, back=True):
    """A straight wall whose picture repeats every `step` metres upwards."""
    zs = list(np.arange(DEEP, top + 1e-6, 1.))
    P = [(y, z) for z in zs[::-1]] + [(y + deep, DEEP), (y + deep, top)]; n = len(zs); looks = []; b = S[band]
    dirt = lambda z: tint*(.70 if z <= 0 else min(1., .78 + .22*z/1.0) if z < 1 else 1.)*(.88 if z >= top - 1e-6 else 1)
    for i in range(n - 1):
        hi, lo = zs[::-1][i], zs[::-1][i + 1]; f = (lo % step)/step; looks.append(('Stone', b, f + (hi - lo)/step, f, dirt(hi), dirt(lo)))
    looks += [('Concrete', None, 0, 0, .5*WHITE, .5*WHITE)]*3; p.run(L, P, looks)


def cap(p, L, tint, y=0., out=.09, high=.18, deep=.7, z=TOP):
    k = lambda a, b, t=1.: ('Facing', B['edge'], a, b, tint*t, tint*t); p.run(L, [(y - out, z - .05), (y - out + .025, z - .05), (y - out + .035, z - .02), (y + deep, z - .02), (y + deep, z + high), (y - out, z + high)], [k(0, .02, .6), k(.02, .03, .6), k(.3, .5, .6), k(.3, .4), k(.6, .8), k(.98, .86)])


def abutments():
    L = 4.
    p = new('AbutmentStone', 'wall of sawn sandstone slabs with a flat pillar every 4 m, plinth and cap', L, hit=[hit((-2, 2), (-.12, .6), (0, 6.2))], stretch=(1., 5.), limit=200, ends=True, ground=True)
    courses(p, L, 'slabs', 2., WHITE); cap(p, L, IVORY*.95)
    k = lambda a, b, t=1.: ('Facing', B['wall'], a, b, CREAM*.86*t, CREAM*.8*t); p.run(L, [(-.07, DEEP), (.02, DEEP), (.02, .52), (-.03, .52), (-.07, .47), (-.07, 0)], [k(.4, .5, .6), k(.4, .5, .6), k(.9, .97), k(.9, .95), k(.55, .0), k(.02, .0)])
    stack(p, -.30, .30, -.055, .02, .50, 6.0, 'slabs', 2., WHITE*1.)
    p = new('AbutmentConcrete', 'wall of rough plaster between flat upright ribs, one every metre, with a cap', L, hit=[hit((-2, 2), (-.12, .6), (0, 6.2))], stretch=(1., 5.), limit=260, ends=True, ground=True)
    courses(p, L, 'plaster', 1., WHITE); cap(p, L, CREAM)
    for x in (-1.5, -.5, .5, 1.5): p.box('Facing', x - .07, x + .07, -.05, .02, DEEP, 6., CREAM*1.05, low=CREAM*.8); redo(p, 1)
    p = new('AbutmentPier', 'pier that ends an abutment and carries the first post of the parapet', None, hit=[hit((-.6, .6), (-.35, .85), (0, 6.4))], stretch=(1., 5.), limit=300, ground=True)
    stack(p, -.5, .5, -.25, .75, DEEP, 6., 'slabs', 2., WHITE, all_=True); post(p, 0, .25, .58, DEEP + .02, .50, CREAM*.86, cap=False, foot=True); post(p, 0, .25, .60, 5.98, 6.22, IVORY*.95, cap=False)
    p = new('SlopePaving', 'slope of concrete slabs under the end of a bridge, two up and three out, with a kerb at its foot (y = -9) and its top at y = 0', L, hit=[], stretch=None, limit=120, ends=True, ground=True)
    n = 11; P = [(-9*i/n, 6 - 6*i/n) for i in range(n + 1)] + [(-9, -1.), (0, -1.)]; f = np.hypot(9, 6)/n
    p.run(L, P, [('Stone', S['paving'], 1., 1 - f/1.0*.999, .86*WHITE, .86*WHITE*(1 if i < n - 2 else .85)) for i in range(n)] + [('Concrete', None, 0, 0, .6*WHITE, .6*WHITE)]*3, pick=lambda i, j: (3*i % 8/8, 3*i % 8/8 + 1) if i < n else None)      # every row begins at another slab
    k = lambda a, b, t=1.: ('Facing', B['wall'], a, b, GREY*.85*t, GREY*.85*t); p.run(L, [(-9.25, -1.02), (-8.8, -1.02), (-8.8, .22), (-9.20, .22), (-9.25, .17)], [k(.5, .6, .5), k(.4, .6), k(.8, .95), k(.92, .95), k(.35, 0)])


def redo(p, count):
    """Puts the picture of the last boxes on their band without crossing its rim."""
    for i in range(len(p.faces) - 6*count, len(p.faces)):
        m, q, uv, t, nn, g = p.faces[i]; b = B['paint']; a = (q[:, 0] if abs(nn[0]) < .5 else q[:, 1])/5 + .1 + .17*(i % 5); v = (q[:, 2] - q[:, 2].min())/max(np.ptp(q[:, 2]), 1) if abs(nn[2]) < .5 else (q[:, 1] - q[:, 1].min()); p.faces[i] = (m, q, np.stack([a, b[1] + .004 + v*(b[3] - b[1] - .008)], 1), t, nn, g)


def stack(p, x0, x1, y0, y1, z0, z1, band, step, tint, all_=False):
    """A closed box dressed with stone, its picture repeating upwards."""
    h = step/2; inner = [z for z in np.arange(np.ceil(z0/h)*h, z1, h) if z0 + 1e-6 < z < z1 - 1e-6]; zs = [z0, *inner, z1]; b = S[band]
    t = lambda z: tint*(.72 if z <= 0 else .80 + .2*z if z < 1 else 1.)
    for lo, hi in zip(zs, zs[1:]):
        f = (lo % step)/step; g = f + (hi - lo)/step
        for P, a in (([(x0, y0), (x1, y0)], (x0, x1)), ([(x1, y0), (x1, y1)], (y0 + 1.3, y1 + 1.3)), ([(x1, y1), (x0, y1)], (-x1, -x0)), ([(x0, y1), (x0, y0)], (-y1 + .7, -y0 + .7))):
            (ax, ay), (bx, by) = P; p.band('Stone', [(ax, ay, lo), (bx, by, lo), (bx, by, hi), (ax, ay, hi)], b, 4, [a[0], a[1], a[1], a[0]], [f, f, g, g], np.array([t(lo), t(lo), t(hi), t(hi)]))
    for z, k in ((z1, 1), (z0, -1)): p.band('Stone', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)][::k], b, 4, [.1, .1 + x1 - x0, .1 + x1 - x0, .1][::k], [.05, .05, .05 + (y1 - y0)/step*.4, .05 + (y1 - y0)/step*.4][::k], tint)


def joint():
    p = new('ExpansionJoint', 'steel comb between two strips of hard mortar, 1 m across the road, 0.5 m along it; turn it by 90 degrees', 1., hit=[], limit=40, ends=True)
    g = I['grate']; e = .006; bx = (g[0] + e, g[1] + e, g[2] - e, g[3] - e); s = lambda a, b, t=1.: ('Iron', bx, a, b, WHITE*t, WHITE*t); k = lambda a, b, t=1.: ('Concrete', None, a, 0, .72*WHITE, .72*WHITE)
    P = [(-.25, -.05), (.25, -.05), (.25, .004), (.12, .006), (.12, .010), (-.12, .010), (-.12, .006), (-.25, .004)]; c = k(0, 0)
    p.run(1., P, [c, c, c, s(.1, .12), s(.98, .02), s(.1, .12), c, c])


# ------------------------------------------------------------------ foot bridge: z = 0 is the street, the way over it runs along x

LOW, SILL, HEAD, ROOF, HALF = 5.1, 6.75, 9.05, 10.1, 1.75
CLAD = paint('#bcbdba', FACING)




def clad(p, x0, x1, y0, y1, z0, z1, tint=CLAD):
    p.box('Facing', x0, x1, y0, y1, z0, z1, tint, low=tint*.9); redo(p, 1)


def bars(p, x0, x1, y, z, h, tint, w=.05):
    p.iron(x0, x1, y - w/2, y + w/2, z, z + h, tint)


def gallery(p, x0, x1, n, caps=False):
    """The covered way: a closed core with green panes, before it metal plates below and above, posts and rails between the panes."""
    xs = np.linspace(x0, x1, n + 1); y, g, e = HALF - .06, I['glass'], .004; bx = (g[0] + e, g[1] + e, g[2] - e, g[3] - e); q = B['paint']; r = np.random.default_rng(int(700 + x1*10)); part = {}
    P = [(-y, LOW), (y, LOW), (y, SILL), (y, HEAD), (y, ROOF), (-y, ROOF), (-y, HEAD), (-y, SILL)]; dk = CLAD*.42
    m = lambda a, b, t: ('Facing', q, a, b, t, t); gl = lambda a, b: ('Iron', bx, a, b, WHITE, WHITE)
    def pick(i, j):
        if i not in (2, 6): return None
        u = part.setdefault((i, j), r.uniform(0, .12)); return u, u + .86
    p.run(x1 - x0, P, [m(.1, .9, CLAD*.6), m(.1, .7, dk), gl(0, 1), m(.1, .5, dk), m(.05, .95, CLAD*.8), m(.5, .1, dk), gl(1, 0), m(.7, .1, dk)], xs=xs, pick=pick)
    if caps:
        for x, k in ((x0, -1), (x1, 1)):
            for a, b, c in ((LOW, SILL, 0), (SILL, HEAD, 1), (HEAD, ROOF, 0)):
                Q = [(x, -y, a), (x, y, a), (x, y, b), (x, -y, b)][::k]; u = [0, 1, 1, 0][::k]; v = [0, 0, 1, 1][::k]; p.band('Iron', Q, bx, 1., u, v) if c else p.band('Facing', Q, q, 2., u, np.array(v)*.7 + .1, CLAD)
    for f in (-1, 1):
        Y = lambda a, b: (min(f*a, f*b), max(f*a, f*b))
        for a, b in zip(xs, xs[1:]):
            for lo, hi in ((LOW - .03, LOW + .80), (LOW + .83, SILL), (HEAD, ROOF + .08)): clad(p, a + .014, b - .014, *Y(HALF - .08, HALF), lo, hi)
        for a in xs[:-1] + (xs[1] - xs[0])/2*0: p.iron(max(a - .035, x0 + .002), a + .035 + (.002 if a == x0 else 0), *Y(HALF - .10, HALF - .02), SILL - .03, HEAD + .03, IRON_WHITE)
        for z, h in ((SILL + .55, .05), (HEAD - .30, .04)):
            if caps: bars(p, x0 + .01, x1 - .01, f*(HALF - .055), z, h, IRON_WHITE*.95)
            else: rods(p, x1 - x0, f*(HALF - .055), z, h, IRON_WHITE*.95)


def tower(p, x, y, top=12.3, r=.68):
    """Square tower dressed with metal plates, a dark niche near its top on the sides that look along the way."""
    dk = CLAD*.35; p.box('Facing', x - r + .05, x + r - .05, y - r + .05, y + r - .05, DEEP, top - .02, dk); redo(p, 1); zs = [DEEP + .02, .43, 1.0, 4.4, 5.8, 7.3, 8.8, 10.3]
    for a, b in zip(zs, zs[1:]): clad(p, x - r, x + r, y - r, y + r, a + .015, b - .015)
    clad(p, x - r - .06, x + r + .06, y - r - .06, y + r + .06, DEEP + .04, .43, CLAD*.7)
    for f in (-1, 1): clad(p, x - r, x + r, *sorted((y + f*.36, y + f*r)), 10.315, 11.6)
    clad(p, x - r, x + r, y - r, y + r, 11.615, top)


def footbridge():
    out = HALF + .66
    p = new('FootSpan', 'covered way of a foot bridge: green panes between grey posts, metal plates below and above; 5.1 m of air below', 5., hit=[hit((-2.5, 2.5), (-HALF, HALF), (LOW, ROOF))], limit=900, ends=True)
    gallery(p, -2.5, 2.5, 4)
    p = new('FootSupport', 'middle support of a foot bridge: a square stone tower on each side of the way and a beam below it', None, hit=[hit((-.7, .7), (s*out - .7, s*out + .7), (0, 12.3)) for s in (-1, 1)], stretch=(1., 4.4), limit=500, ground=True)
    for f in (-1, 1): tower(p, 0, f*out)
    p.box('Concrete', -.45, .45, -out, out, 4.55, LOW - .02, .85*WHITE)
    p = new('FootLanding', 'end of the way over four towers, 5 m long; the way joins at x = 0, the stairs at x = 5 or at a long side', None, hit=[hit((x - .7, x + .7), (s*out - .7, s*out + .7), (0, 12.3)) for s in (-1, 1) for x in (.8, 4.2)], stretch=(1., 4.4), limit=1600, ground=True)
    gallery(p, 0, 5, 4, caps=True)
    for f in (-1, 1):
        for x in (.8, 4.2): tower(p, x, f*out)
    for x in (.8, 4.2): clad(p, x - .45, x + .45, -out, out, 4.55, LOW - .02, CLAD*.8)
    stairs(); lift()


def stairs():
    p = new('FootStair', 'covered stairs, 40 steps with a rest in the middle; the top is at x = 0, the foot at x = 13.2', None, hit=[hit((0, 6), (-HALF, HALF), (2.6, 9)), hit((6, 13.4), (-HALF, HALF), (0, 6))], limit=2200, ground=True)
    X, Hh = np.array([0, 6., 7.2, 13.2]), np.array([6., 3., 3., 0.]); h = lambda x: np.interp(x, X, Hh); w = HALF
    def bent(mat, y0, y1, lo, hi, look, tint, glass=False, xs=X):
        """A closed body that follows the stairs from x[0] to x[-1], between heights lo and hi above the line of the steps."""
        R = [[(x, y0, h(x) + lo), (x, y1, h(x) + lo), (x, y1, h(x) + hi), (x, y0, h(x) + hi)] for x in xs]; v = (.05, .30, .62, .95)
        for k, (A, C) in enumerate(zip(R, R[1:])):
            for i in range(4):
                j = (i + 1) % 4; Q = [A[i], A[j], C[j], C[i]]; a = [0, 0, 1, 1] if glass else np.array([xs[k], xs[k], xs[k + 1], xs[k + 1]]); q = [.02, .02, .98, .98] if False else ([0, 1, 1, 0] if i == 1 else [1, 0, 0, 1] if i == 3 else [.95, .98, .98, .95])
                p.band(mat, Q, look, 1. if glass else 5., a, q, tint*(.7 if i == 0 else 1))
        for Q, k in ((R[0], -1), (R[-1], 1)): p.band(mat, Q[::k], look, 5., [0, 1, 1, 0][::k] if not glass else [0, .2, .2, 0][::k], [.05, .05, .9, .9][::k], tint)
    g, e = I['glass'], .004; bx = (g[0] + e, g[1] + e, g[2] - e, g[3] - e); fine = np.unique(np.r_[np.linspace(0, 6, 6), np.linspace(7.2, 13.2, 6)])
    for f in (-1, 1):
        Y = lambda a, b: (min(f*a, f*b), max(f*a, f*b))
        bent('Facing', *Y(w - .32, w), -.55, .98, B['paint'], CLAD); bent('Iron', *Y(w - .15, w - .08), .95, 3.0, bx, WHITE, True, fine)
        for x in fine: a = np.clip(x, .04, 13.16); p.iron(a - .035, a + .035, *Y(w - .17, w - .05), h(a) + .92, h(a) + 3.05, IRON_WHITE)
    bent('Facing', -w - .08, w + .08, 2.98, 3.30, B['paint'], CLAD); bent('Concrete', -w + .30, w - .30, -.50, -.18, (0, 0, 1, .2), .8*WHITE)
    for k in range(40): x = .3*k + (1.2 if k >= 20 else 0); z = 6 - .15*(k + 1); p.box('Concrete', max(x, .006), x + (1.5 if k == 19 else .30) + .01, -w + .31, w - .31, z - .20, z, 1.15*WHITE*np.array([1, .98, .95]))
    p.box('Concrete', 11.6, 13.5, -w - .05, w + .05, DEEP, .02, .85*WHITE)
    for f in (-1, 1): p.box('Concrete', 6.3, 6.9, f*1.2 - .3, f*1.2 + .3, DEEP, 2.60, WHITE, low=.75*WHITE)
    for f in (-1, 1): clad(p, 13.10, 13.40, f*(w - .12) - .22, f*(w - .12) + .22, -.3, 3.45)          # the gate at the foot
    clad(p, 13.07, 13.43, -w - .13, w + .13, 2.95, 3.48)


def lift():
    p = new('FootLift', 'lift beside a landing: green glass between grey posts, steel doors towards -y', None, hit=[hit((-1.15, 1.15), (-1.15, 1.15), (0, 11))], stretch=(3., 4.), limit=700, ground=True)
    g, e = I['glass'], .004; bx = (g[0] + e, g[1] + e, g[2] - e, g[3] - e); r = 1.05; zs = [DEEP, .30, 2.55, 4.7, 6.85, 9., 10.9]; q = lambda z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]
    for k, (a, b) in enumerate(zip(zs, zs[1:])):
        A, C = q(a), q(b)
        for i in range(4):
            j = (i + 1) % 4; Q = [A[i], A[j], C[j], C[i]]
            if k == 0: p.band('Facing', Q, B['wall'], 5., [0, 2.1, 2.1, 0], [0, 0, .9, .9], CLAD*.7)
            else: p.band('Iron', Q, bx, 1., [.05, .95, .95, .05], [0, 0, 1, 1])
    for z, k in ((DEEP, -1), (10.9, 1)): p.band('Facing', q(z)[::k], B['paint'], 5., [0, 2, 2, 0][::k], [.1, .1, .9, .9][::k], CLAD*.8)
    for x in (-1, 1):
        for y in (-1, 1): p.iron(x*r - .08, x*r + .08, y*r - .08, y*r + .08, 0, 10.95, IRON_WHITE)
    for z in zs[1:-1]:
        for f in (-1, 1): p.iron(-r + .05, r - .05, f*r - .05, f*r + .05, z - .05, z + .05, IRON_WHITE*.95); p.iron(f*r - .05, f*r + .05, -r + .05, r - .05, z - .05, z + .05, IRON_WHITE*.95)
    clad(p, -r - .2, r + .2, -r - .2, r + .2, 10.9, 11.15)
    p.iron(-.75, .75, -r - .10, -r + .02, 0, 2.45, IRON_WHITE*.8)
    for f in (-1, 1): p.iron(f*.33 - .31, f*.33 + .31, -r - .12, -r - .09, .05, 2.25, IRON_GREY)
    p.box('Concrete', -1.5, 1.5, -1.75, 1.45, DEEP + .02, .03, WHITE)


def pylon():
    p = new('PylonKoroglu', 'the white pylon with 52 yellow ropes of the bridge at the metro station Koroglu, 93 m; the deck runs along x, its surface 9 m above zero, 10.4 m wide between the ropes', None, hit=[hit((-1.9, 1.9), (s*7.4 - 1.6, s*7.4 + 1.6), (0, 12)) for s in (-1, 1)], limit=3000, ground=True)
    white = paint('#d3d1ca', FACING); q = B['paint']
    def sec(cy, hy, hx, z, k=.25): return [(hx - k, cy - hy, z), (hx, cy - hy + k, z), (hx, cy + hy - k, z), (hx - k, cy + hy, z), (-hx + k, cy + hy, z), (-hx, cy + hy - k, z), (-hx, cy - hy + k, z), (-hx + k, cy - hy, z)]
    for f in (-1, 1): p.loft('Facing', [sec(f*c, h, x, z) for c, h, x, z in ((6.9, 1.2, 1.6, DEEP), (6.9, 1.2, 1.6, .5), (7.7, 1.25, 1.7, 9.), (1.55, .95, 1.6, 41.), (1.25, .95, 1.6, 44.))], [white*t for t in (.75, .80, 1, 1, 1)], soft=False, box=(q[0], q[1] + .01, .8, q[3] - .01))
    p.loft('Facing', [sec(0, 2.2, 1.55, 42.), sec(0, 2.1, 1.5, 48.), sec(0, 1.25, 1.35, 88.), sec(0, 1.1, 1.2, 91.), sec(0, .6, .7, 93.)], [white]*5, soft=False, box=(q[0], q[1] + .01, .8, q[3] - .01))
    p.box('Facing', -1.2, 1.2, -6.6, 6.6, 6.2, 7.3, white*.85); redo(p, 1)
    yellow = paint('#c9962c', PLAIN)
    for i in range(13):
        x, z = 14. + 12.2*i, 49. + 3.05*i; hx = 1.5 - .15*(z - 48)/40
        for f in (-1, 1):
            for g in (-1, 1): p.tube('Iron', (f*x, g*5.45, 8.6), (f*(hx - .1), g*.7, z), .11, 4, yellow, group=None); p.iron(f*x - .45, f*x + .45, g*5.45 - .35, g*5.45 + .35, 7.7, 8.75, IRON_WHITE)
            p.iron(*sorted((f*(hx - .2), f*(hx + .06))), -.28, .28, z - .9, z + .9, IRON_DARK)


def build():
    ALL.clear()
    for f in (edges, parapets, undersides, pillars, abutments, joint, footbridge, pylon): f()
    return ALL
