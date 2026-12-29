"""Bakmil (1979, rebuilt in the 2010s): in the open, on the upper floor of a long pale house beside the depot. One platform of polished grey-brown granite under a white concrete roof with a thick white pipe at its edge; over the single track a clear roof on steel arches, behind the track pale blue panels. Behind a wall of dark glass between beige pillars the waiting hall: a black ceiling of small round openings, a wall of green glass. Outside a heavy frame of stone and two stairs with glass rails, 3.5 m down to the street.
x along the platform, y = 0 its middle, the track at y = -3.95, the hall from y = 2.8 to 9.8, the front of the house at 10.4, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel, stones, columns as c, stations as st
from core import Part, turn
from stations import flat

ARTIST = 1
if 'Bakmil' not in stones.LINES['red']: L_ = stones.LINES['red']; stones.LINES = dict(stones.LINES, red=L_[:L_.index('Nəriman Nərimanov') + 1] + ('Bakmil',))          # the short branch: trains turn off behind Nərimanov
stones.AT.update(bname=(0, 10, 1200, 210))
def bname(k): k.rect(0, 0, k.w, k.h, '1f3f7a'); k.rect(0, 0, k.w, 14, 'd8262e'); k.text('Bakmil', k.w/2, 42, 104, 'ffffff', True, .5, wide=1000)
def cells():
    """The ceiling of the hall: a thin grey net with round openings, black behind it. 1.2 m wide."""
    n = 1024; m = 12; a = (np.arange(n) + .5)/n*m; U, V = np.meshgrid(a, a); U = U + .5*(np.floor(V) % 2); d = np.hypot(U % 1 - .5, V % 1 - .5); k = np.clip((d - .405)/.03, 0, 1)[..., None]; low = np.clip((.40 - d)/.10, 0, 1)[..., None]
    hexa = stones.hexa; return hexa('9b9d98')*k + (hexa('34363a')*(1 - low) + hexa('0b0c0d')*low)*(1 - k), stones.orm(np.ones((n, n)), .55 + 0*d, 0.), stones.normal(.6*k[..., 0], .8)
stones.use({'Tile': (stones.slabs(3.6, (.60,), (1.20,), ('dcd3c4', 'd7cdbd', 'e1d9cb', 'd3c9b8'), None, 'b7a992', .07, (3, 30), (1., 1.), .02, .02, seed=171, joint=.0016, pale='e6dfd2', whiten=.18, rough=.55, brick=False), 3.6), 'Cells': (cells, 1.2)},
           stones.sheet('Bakmil', 'red', ((('Ələsgər Qayıbov küçəsi', 'Alasgar Gayibov street'), ('Nərimanov elektrik deposu', 'Narimanov train depot')),) * 2, dict(bname=(bname, .4))))
core.ART['metal'] = steel.sheets

BAY = 6.; EDGE, TRACK, FAR = 2.5, 3.95, 6.55
W0, W1, W2, W3 = 2.2, 2.8, 9.8, 10.4            # wall between platform and hall, wall to the street
SILL, HEAD, CEIL, HALL, ROOF, TOP = .35, 3.70, 4.30, 3.95, 5.60, 6.00; DOWN = 3.5
FLOOR = ('aaa49e', 'b1aba5', 'a39d97', 'b7b2ad'); YEL = 'd9a72c'; WARM, STONE = 'f4efe8', 'ffffff'; WHITE = 'f3f3f0'; FRAME, LEAF, GLASS = '6d7a81', 'b4bbbe', 'a3bcc0'; BAR = 'dfe0da'


# ---- walls of glass
def side(p, a, b, z0, z1, n, tint, holes=(), thick=.3):
    """A wall of tiles from a to b (x, y) seen from the side of n, with the inner faces of its openings (from, to, low, high)."""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a)/L; n = np.array(n, float); P = lambda t, z, o=0.: (*(a + u*t + n*o), z); N = (*n, 0.)
    X = np.unique(np.round(np.r_[np.linspace(0, L, max(2, round(L/3) + 1)), [q for h in holes for q in h[:2]]], 4))
    for s, t in zip(X[:-1], X[1:]):
        own = [h for h in holes if h[0] - 1e-6 < (s + t)/2 < h[1] + 1e-6]; Z = np.unique(np.round([z0, z1, *[q for h in own for q in h[2:]]], 4))
        for v, w in zip(Z[:-1], Z[1:]):
            if not any(h[2] < (v + w)/2 < h[3] for h in own): flat(p, 'Tile', [P(s, v), P(t, v), P(t, w), P(s, w)], N, tint)
    for s, t, v, w in holes:
        for q, m in (([P(s, v), P(s, v, -thick), P(s, w, -thick), P(s, w)], (*u, 0)), ([P(t, v), P(t, v, -thick), P(t, w, -thick), P(t, w)], (*-u, 0)), ([P(s, w), P(t, w), P(t, w, -thick), P(s, w, -thick)], (0, 0, -1)), *([([P(s, v), P(t, v), P(t, v, -thick), P(s, v, -thick)], (0, 0, 1))] if abs(v) > .01 else [])): flat(p, 'Tile', q, m, tint)


def frames(p, y, X, Z, tint=FRAME, d=.05, w=.03, no=(), skip='zZ'):
    """Uprights at X and bars at Z between them, the outer ones inside the opening. no: (column, bar) left out."""
    at = lambda V, i: (V[i], V[i] + 2*w) if i == 0 else (V[i] - 2*w, V[i]) if i == len(V) - 1 else (V[i] - w, V[i] + w); q = [at(X, i) for i in range(len(X))]
    for a, b in q: p.box('Metal', (a, y - d, Z[0]), (b, y + d, Z[-1]), tint, skip=skip)
    for j in range(len(Z)):
        z = at(Z, j)
        for i in range(len(X) - 1):
            if (i, j) not in no: p.box('Metal', (q[i][1], y - d, z[0]), (q[i + 1][0], y + d, z[1]), tint, skip='xX')
def pane(p, y, x0, x1, z0, z1, tint=GLASS): flat(p, 'Glass', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, -1, 0), tint)


def leaf(p, L, k):
    """A door of glass with a pale steel frame and a yellow strip; it hangs at x = 0 and reaches to k*L."""
    e = sorted((0, k*L)); [p.box('Metal', (min(v, v + k*.07), -.022, .02), (max(v, v + k*.07), .022, 2.16), LEAF) for v in (0, k*(L - .07))]; [p.box('Metal', (e[0] + .07, -.02, z), (e[1] - .07, .02, z + g), LEAF, skip='xX') for z, g in ((.03, .16), (.96, .09), (2.06, .09))]
    flat(p, 'Glass', [(e[0] + .07, 0, .19), (e[1] - .07, 0, .19), (e[1] - .07, 0, 2.06), (e[0] + .07, 0, 2.06)], (0, -1, 0), GLASS); p.box('Paint', (e[0] + .07, -.008, 1.42), (e[1] - .07, .008, 1.60), 'f0c22e', skip='xX')
    h = k*(L - .16); [(p.rod('Metal', [(h, s*.07, .78), (h, s*.07, 1.36)], .012, 6, 'cfd3d5'), [p.rod('Metal', [(h, s*.018, z), (h, s*.07, z)], .008, 6, 'cfd3d5') for z in (.86, 1.28)]) for s in (1, -1)]


def window(p, y): frames(p, y, [.5, 1.35, 3., 4.65, 5.5], [SILL, 1.15, 2.85, HEAD], no=((1, 1), (2, 1))); pane(p, y, .5, 5.5, SILL, HEAD); p.hits_box((.5, y - .06, 0), (5.5, y + .06, HEAD))
def doors(p, y, s):
    """Four doors in a row under a window; the two in the middle stand open to the side of s."""
    frames(p, y, [.5, 1.8, 3., 4.2, 5.5], [2.2, 2.95, HEAD], no=((1, 1), (2, 1)), skip='Z'); pane(p, y, .5, 5.5, 2.2, HEAD); [p.box('Metal', (a, y - .05, 0), (a + .06, y + .05, 2.2), FRAME, skip='zZ') for a in (.5, 1.74, 4.2, 5.44)]
    for x, k in ((.57, 1), (5.43, -1)):
        with p.at(turn(at=(x, y, 0))): leaf(p, 1.16, k)
        e = sorted((x - k*.07, x + k*1.23)); p.hits_box((e[0], y - .06, 0), (e[1], y + .06, HEAD))
    for x, k in ((1.83, 1), (4.17, -1)):
        with p.at(turn(z=k*s*86, at=(x, y + s*.075, 0))): leaf(p, 1.14, k)
        e = sorted((y, y + s*1.2)); p.hits_box((x - .05, e[0], 0), (x + .05, e[1], 2.2))


# ---- the platform
def arch(x, t, o=0.): t = np.asarray(t, float); x = np.broadcast_to(np.asarray(x, float), t.shape); return np.stack([x, -2.74 - (FAR - 2.74)*t, 4.78 + .70*np.cos(np.minimum(t, 1.)*pi/2)**.75 + o], -1)
def canopy(p, x0, x1):
    """The clear roof over the track on steel arches, the posts behind the track with pale blue panels."""
    X = np.linspace(x0, x1, round((x1 - x0)/3) + 1); T = np.linspace(0, 1, 11); p.sheet('Glass', lambda a, b: arch(a, b, .07), *np.meshgrid(X, T), (0, 0, -1, 0), 'cfe2ee')
    for t in (.33, .67): q = arch(0., t, .035); p.box('Metal', (x0, q[1] - .025, q[2] - .03), (x1, q[1] + .025, q[2] + .025), BAR, skip='xX')
    p.box('Metal', (x0, -FAR - .07, 4.68), (x1, -FAR + .07, 4.82), BAR, skip='xX'); p.box('Paint', (x0, -FAR - .16, 4.60), (x1, -FAR - .07, 4.80), 'e9eae6', skip='xX')
    for x in np.arange(x0 + 1.5, x1, 3.):
        p.rod('Metal', [tuple(arch(x, t, .0)) for t in T], .05, 8, BAR); p.box('Metal', (x - .065, -FAR - .065, -1.7), (x + .065, -FAR + .065, 4.68), BAR, skip='zZ'); p.box('Concrete', (x - .2, -FAR - .2, -1.6), (x + .2, -FAR + .2, -1.18), 'd6d5d0', skip='z'); p.hits_box((x - .07, -FAR - .07, -1.7), (x + .07, -FAR + .07, 4.7))
        p.box('Paint', (x - 1.47, -FAR + .09, .92), (x + 1.47, -FAR + .12, 3.68), 'c9dae6'); [p.box('Metal', (x - 1.47, -FAR + .07, z), (x + 1.47, -FAR + .14, z + .05), BAR) for z in (.87, 3.68)]; [p.box('Metal', (x + s*1.47 - .02, -FAR + .075, .92), (x + s*1.47 + .02, -FAR + .135, 3.68), BAR, skip='zZ') for s in (-1, 1)]; p.hits_box((x - 1.5, -FAR + .07, .87), (x + 1.5, -FAR + .14, 3.73))
        for s in (1, -1): p.rod('Metal', [(x, -FAR - .1, -1.15), (x + s*.72, -FAR - .1, .95), (x, -FAR - .1, 4.62)], .028, 6, BAR)


def pipe(p, x0, x1, r=.40, y=-2.28, z=3.94):
    """The thick white pipe along the edge, in pieces of 1.2 m."""
    A = np.linspace(0, tau, 25)
    for a, b in zip(A[:-1], A[1:]):
        m = (a + b)/2; P = lambda x, t, q=r: (x, y + q*cos(t), z + q*sin(t)); flat(p, 'Paint', [P(x0, a), P(x1, a), P(x1, b), P(x0, b)], (0, cos(m), sin(m)), 'ecece8')
        for x in np.arange(x0 + .6, x1, 1.2): flat(p, 'Paint', [P(x - .012, a, r + .003), P(x + .012, a, r + .003), P(x + .012, b, r + .003), P(x - .012, b, r + .003)], (0, cos(m), sin(m)), '4a4c4e')


def disc(p, x, y, z, r, lumen, warm=4600): p.prism('Paint', c.circle(x, y, r + .025, 20), z - .02, z + .03, 'z', 'dcdcd9', (True, False), smooth=False); p.prism('Lamp', c.circle(x, y, r, 20), z - .027, z - .0205, 'z', 'ffffff', (True, False), smooth=False); p.light((x, y, z - .05), (1.6*r, 1.6*r), lumen, warm)


def plinth(p, y, s, spans):
    for a, b in spans: q = sorted((y, y + s*.10)); p.box('Granite', (a, q[0], 0), (b, q[1], SILL), 'aaa39c', skip='z' + ('Y' if s < 0 else 'y') + ('x' if a == 0 else '') + ('X' if b == BAY else ''))


def bay(gate=False):
    p = Part('BakmilGate' if gate else 'BakmilBay', 'Six metres of the platform with the wall of the hall: beige pillars, ' + ('four doors of glass, two of them open' if gate else 'a tall window of dark glass') + ', white concrete beams, the thick pipe, the clear roof over the track and the blue panels behind it', seed=2 if gate else 1, limit=14000); p.length = BAY; L = BAY
    c.floor(p, 0, L, FLOOR, (.9, .6), y=W0, y0=-EDGE + .6, lo=.93, hi=1.07, pads=[([(2.7, -1.9), (3.3, -1.9), (3.3, W0), (2.7, W0)], YEL)] if gate else ()); hole = [(.5, 5.5, 0. if gate else SILL, HEAD)]
    side(p, (0, W0), (L, W0), 0., CEIL, (0, -1), WARM, hole); side(p, (0, W1), (L, W1), 0., HALL, (0, 1), WARM, hole); [p.hits_box((a, W0, 0), (b, W1, 4.)) for a, b in ((0, .5), (5.5, L))]; ends = [(0, .5), (5.5, L)] if gate else [(0, L)]; plinth(p, W0, -1, ends); plinth(p, W1, 1, ends)
    if gate: doors(p, 2.5, -1); c.floor(p, .5, 5.5, FLOOR, (1., .6), y=W1, y0=W0, hit=False); p.hits_box((.5, W0, -.3), (5.5, W1, 0))
    else: window(p, 2.5)
    # the roof: white beams, a shadow line of pipes
    flat(p, 'Paint', [(0, -2.42, CEIL), (L, -2.42, CEIL), (L, W0, CEIL), (0, W0, CEIL)], (0, 0, -1), WHITE); p.box('Paint', (0, W0 - .14, 3.74), (L, W0, CEIL), WHITE, skip='xXYZ')
    for a, b, k in ((0, .17, 'x'), (2.87, 3.13, ''), (5.83, L, 'X')): p.box('Paint', (a, -2.42, 3.84), (b, W0 - .14, CEIL), WHITE, skip='yYZ' + k)
    for a, b in ((.17, 2.87), (3.13, 5.83)):
        p.box('Paint', (a, .10, 4.02), (b, .30, CEIL), WHITE, skip='xXZ')
        for y in (1.3, -.9): p.rod('Metal', [(a, y, 4.16), (b, y, 4.16)], .016, 6, '8f9396')
    disc(p, 1.52, -.55, CEIL, .20, 11000, 5000); disc(p, 4.48, 1.18, CEIL, .20, 11000, 5000); pipe(p, 0, L); p.box('Paint', (0, -2.74, 4.18), (L, -2.42, ROOF + .02), WHITE, skip='xX'); canopy(p, 0, L)
    flat(p, 'Paint', [(0, -2.42, ROOF), (L, -2.42, ROOF), (L, W1, ROOF), (0, W1, ROOF)], (0, 0, 1), 'c9c8c4'); return p


def edge(): return c.edge('BakmilEdge', 'Six metres of the platform edge: grey granite, behind it the yellow strip with ribs', [(-.60, -.30, 'Granite', (YEL, 'dfae34'), True), (-.30, 0., 'Granite', ('a19a93', 'a8a19a', '99928b'))], face=('9c9892', '85817b', '706d69'))


# ---- the hall and the front of the house
def house(kind, name):
    """plain: closed room or hall with a low window outside; mid: no low window; path: the yellow path along the hall; gate: it comes from the platform; front: it goes to the doors at the street."""
    say = dict(plain='windows to the street, low ones under them', mid='windows to the street, blind wall under them', path='the yellow path along its middle', gate='the yellow path comes from the platform', front='doors to the outer stairs')[kind]
    p = Part(name, 'Six metres of the waiting hall, from the wall at the platform to the front of the house: black ceiling of small round openings, ' + say, seed=5 + len(kind), limit=6000); p.length = L = BAY; y = 6.56; w = .3
    pads = dict(path=[[(0, y - w), (L, y - w), (L, y + w), (0, y + w)]], gate=[[(3 - w, W1), (3 + w, W1), (3 + w, y + w), (3 - w, y + w)], [(0, y - w), (3 - w, y - w), (3 - w, y + w), (0, y + w)]], front=[[(3 - w, y - w), (3 + w, y - w), (3 + w, W2), (3 - w, W2)], [(3 + w, y - w), (L, y - w), (L, y + w), (3 + w, y + w)]]).get(kind, ())
    c.floor(p, 0, L, FLOOR, (.9, .6), y=W2, y0=W1, lo=.93, hi=1.07, pads=[(q, YEL) for q in pads]); d = kind == 'front'; hole = [(.5, 5.5, 0. if d else SILL, HEAD)]; ends = [(0, .5), (5.5, L)] if d else [(0, L)]
    side(p, (0, W2), (L, W2), 0., HALL, (0, -1), WARM, hole); plinth(p, W2, -1, ends); side(p, (0, W3), (L, W3), -4., TOP, (0, 1), STONE, hole + ([(.5, 5.5, -2.9, -1.1)] if kind == 'plain' else [])); [p.hits_box((a, W2, -4.), (b, W3, 4.)) for a, b in ((0, .5), (5.5, L))]; p.hits_box((.5, W2, -4.), (5.5, W3, -.01))
    if d: doors(p, 10.1, 1); c.floor(p, .5, 5.5, FLOOR, (1., .6), y=W3, y0=W2, hit=False)
    else: window(p, 10.1)
    if kind == 'plain': flat(p, 'Metal', [(.5, 10.1, -2.9), (5.5, 10.1, -2.9), (5.5, 10.1, -1.1), (.5, 10.1, -1.1)], (0, 1, 0), '2c3b42'); frames(p, 10.12, [.5, 1.75, 3., 4.25, 5.5], [-2.9, -1.1], d=.03)
    flat(p, 'Cells', [(0, W1, HALL), (L, W1, HALL), (L, W2, HALL), (0, W2, HALL)], (0, 0, -1), 'ffffff'); [disc(p, x, yy, HALL, .07, 5200, 4900) for x in (1.5, 4.5) for yy in (4., 6.3, 8.6)]
    flat(p, 'Paint', [(0, W1, ROOF), (L, W1, ROOF), (L, 10.1, ROOF), (0, 10.1, ROOF)], (0, 0, 1), 'c9c8c4'); flat(p, 'Tile', [(0, 10.1, ROOF), (L, 10.1, ROOF), (L, 10.1, TOP), (0, 10.1, TOP)], (0, -1, 0), STONE); flat(p, 'Tile', [(0, 10.1, TOP), (L, 10.1, TOP), (L, W3, TOP), (0, W3, TOP)], (0, 0, 1), STONE); return p


def gable(k):
    """k = 1: the end at +x, seen from inside it looks to -x; -1: the one at x = 0."""
    p = Part('BakmilEnd' + ('' if k > 0 else '2'), 'End of the house' + (' at x = 0' if k < 0 else '') + ': wall across platform and hall, the pale stone outside; x = 0 is its inner face', seed=3, limit=900); O = k*.3; q = sorted((0., O)); side(p, (0, -2.49), (0, W0), -1.8, CEIL, (-k, 0), WARM); side(p, (0, W1), (0, W2), 0., HALL, (-k, 0), WARM); side(p, (O, -2.49), (O, W3), -4., TOP, (k, 0), STONE)
    for y, s, z in ((-2.49, -1, -4.), (W3, 1, -4.)): flat(p, 'Tile', [(0, y, z), (O, y, z), (O, y, TOP), (0, y, TOP)], (0, s, 0), STONE)
    flat(p, 'Tile', [(0, -2.49, TOP), (O, -2.49, TOP), (O, W3, TOP), (0, W3, TOP)], (0, 0, 1), STONE); flat(p, 'Tile', [(0, -2.49, ROOF), (0, 10.1, ROOF), (0, 10.1, TOP), (0, -2.49, TOP)], (-k, 0, 0), STONE)
    p.box('Paint', (q[0], -2.74, 4.18), (q[1], -2.49, ROOF + .02), WHITE, skip='Y'); d = sorted((-k*.004, k*.05)); p.prism('Paint', [(-2.28 + .41*cos(t), 3.94 + .41*sin(t)) for t in np.linspace(0, tau, 25)[:-1]], *d, 'x', 'dededa', (True, True), smooth=False); p.hits_box((q[0], -2.49, -4.), (q[1], W3, 4.)); return p


def green():
    """The wall of green glass across the hall."""
    p = Part('BakmilGreen', 'Wall of green glass in dark frames across the hall, 7 m wide, both sides alike; x = 0 is its middle, it stands along y from 2.8 to 9.8', seed=4, limit=600); p.box('Paint', (-.02, W1, 0), (.02, W2, HALL), 'a7c39a', skip='yYzZ'); Y = [W1, 3.7, 5.1, 6.5, 7.6, 8.8, W2]
    for i, y in enumerate(Y): a, b = (y, y + .06) if i == 0 else (y - .06, y) if i == len(Y) - 1 else (y - .03, y + .03); p.box('Metal', (-.05, a, 0), (.05, b, HALL), '26302c', skip='zZ')
    for i in range(len(Y) - 1):
        a, b = Y[i] + (.06 if i == 0 else .03), Y[i + 1] - (.06 if i == len(Y) - 2 else .03)
        for z in (0., (1.1, 2.9, 1.9, 2.9, 1.1, 2.3)[i], HALL - .08): p.box('Metal', (-.05, a, z), (.05, b, z + .08), '26302c', skip='yY')
    p.hits_box((-.05, W1, 0), (.05, W2, HALL)); return p


def portal():
    """The heavy frame of stone before the five bays in the middle."""
    p = Part('BakmilPortal', 'Heavy frame of pale stone before the middle of the house, 31.6 m wide: two pillars, a beam, a roof between; x = 0 is its middle', seed=6, limit=4000); X, F, M = 15.8, 13.9, 12.9
    def block(lo, hi, faces):
        (a, b, u), (d, e, v) = lo, hi; Q = dict(x=([(a, b, u), (a, e, u), (a, e, v), (a, b, v)], (-1, 0, 0)), X=([(d, b, u), (d, e, u), (d, e, v), (d, b, v)], (1, 0, 0)), y=([(a, b, u), (d, b, u), (d, b, v), (a, b, v)], (0, -1, 0)), Y=([(a, e, u), (d, e, u), (d, e, v), (a, e, v)], (0, 1, 0)), z=([(a, b, u), (d, b, u), (d, e, u), (a, e, u)], (0, 0, -1)), Z=([(a, b, v), (d, b, v), (d, e, v), (a, e, v)], (0, 0, 1)))
        for f in faces: flat(p, 'Tile', *Q[f], STONE)
    for s in (1, -1): a, b = sorted((s*14.2, s*X)); block((a, W3, -4.), (b, F, 5.), 'xXyY'); block((a, W3, 5.), (b, M, 5.9), 'xXy'); p.hits_box((a, W3, -4.), (b, F, 5.9))
    block((-X, M, 5.), (X, F, 7.2), 'xXyYzZ'); block((-X, 9.6, 5.9), (X, M, 7.2), 'xXyzZ')
    for x in np.arange(-12., 13., 6.): disc(p, x, 11.7, 5.9, .14, 6000, 4300)
    with p.at(turn(z=180, at=(0, W3, 0))): c.letters(p, 'BAKI METROPOLİTENİ', 4.42, .36, 1.12, 'd9dcde', x=-5.2); c.letters(p, 'BAKMİL STANSİYASI', 4.42, .36, 1.12, 'd9dcde', x=5.2)
    return p


STEP, RUN, REST, HEADW = DOWN/20, .34, 1.6, 5.2
def stairs():
    """Landing before the doors, on both sides stairs down along the house."""
    p = Part('BakmilStairs', 'Landing before the doors and two stairs along the house, 3.5 m down to the street, with rails of glass; x = 0 is the middle of the doors', seed=7, limit=9000); F = 13.; y0 = W3; c.floor(p, -HEADW, HEADW, FLOOR, (.9, .6), y=F, y0=y0, lo=.93, hi=1.07); X = [HEADW]; T = [(-HEADW, HEADW, 0.)]
    for i in range(1, 20): w = REST if i == 10 else RUN; T.append((X[-1], X[-1] + w, -i*STEP)); X.append(X[-1] + w)
    foot = X[-1]; flat(p, 'Tile', [(-HEADW, F, -4.), (HEADW, F, -4.), (HEADW, F, 0), (-HEADW, F, 0)], (0, 1, 0), STONE)
    for s in (1, -1):
        for i, (a, b, z) in enumerate(T[1:] + [(foot, foot, -DOWN)]):
            flat(p, 'Granite', [(s*a, y0, z), (s*a, F, z), (s*a, F, z + STEP), (s*a, y0, z + STEP)], (s, 0, 0), 'a29b94')
            if b > a: flat(p, 'Granite', [(s*a, y0, z), (s*b, y0, z), (s*b, F, z), (s*a, F, z)], (0, 0, 1), 'b5aea7'); flat(p, 'Tile', [(s*a, F, -4.), (s*b, F, -4.), (s*b, F, z), (s*a, F, z)], (0, 1, 0), STONE)
        flat(p, 'Granite', [(s*foot, y0, -4.), (s*foot, F, -4.), (s*foot, F, -DOWN), (s*foot, y0, -DOWN)], (s, 0, 0), 'a29b94')
        r0, r1 = T[10][:2]; ym = (y0 + F)/2; p.ramp((s*foot, ym, -DOWN), (s*r1, ym, -10*STEP), F - y0); p.ramp((s*r0, ym, -10*STEP), (s*HEADW, ym, 0), F - y0); q = sorted((s*r0, s*r1)); p.hits_box((q[0], y0, -4.), (q[1], F, -10*STEP))
        # rail: steel posts, panes between them, a rod on top; a rod on the wall as well
        K = [(HEADW, 0.), (r0, -10*STEP), (r1, -10*STEP), (foot + .1, -DOWN)]; y = F - .06
        for (a, u), (b, v) in zip(K[:-1], K[1:]):
            n = max(1, round((b - a)/1.55)); q = [(a + (b - a)*i/n, u + (v - u)*i/n) for i in range(n + 1)]
            for (d, e), (f, g) in zip(q[:-1], q[1:]): flat(p, 'Glass', [(s*(d + .03), y, e + .10), (s*(f - .03), y, g + .10), (s*(f - .03), y, g + .98), (s*(d + .03), y, e + .98)], (0, 1, 0), '9fcabb')
            for d, e in q[1:]: p.rod('Metal', [(s*d, y, e - .1), (s*d, y, e + 1.02)], .02, 8, 'c3c7c9')
            e_ = sorted((s*a, s*b)); p.hits_box((e_[0], y - .03, min(u, v)), (e_[1], y + .03, max(u, v) + 1.))
        p.rod('Metal', [(s*a, y, z + 1.02) for a, z in K], .024, 8, 'c3c7c9'); p.rod('Metal', [(s*a, y0 + .07, z + .92) for a, z in K], .02, 8, 'c3c7c9'); [p.rod('Metal', [(s*a, y0 - .01, z + .84), (s*a, y0 + .07, z + .92)], .010, 6, 'c3c7c9') for a, z in ((r0, -10*STEP), (r1, -10*STEP), (7., -(7. - HEADW)/(r0 - HEADW)*10*STEP))]
    n = 7; q = np.linspace(-HEADW, HEADW, n + 1); [flat(p, 'Glass', [(a + .03, F - .06, .10), (b - .03, F - .06, .10), (b - .03, F - .06, .98), (a + .03, F - .06, .98)], (0, 1, 0), '9fcabb') for a, b in zip(q[:-1], q[1:])]; [p.rod('Metal', [(a, F - .06, -.1), (a, F - .06, 1.02)], .02, 8, 'c3c7c9') for a in q]; p.rod('Metal', [(-HEADW, F - .06, 1.02), (HEADW, F - .06, 1.02)], .024, 8, 'c3c7c9'); p.hits_box((-HEADW, F - .09, 0), (HEADW, F - .03, 1.)); return p


def nameboard():
    p = Part('BakmilName', 'Blue board with the name, 2.4 m, both sides; hangs under the beams, z = 0 is its lower edge', seed=8, limit=80); u = stones.uv('bname'); p.box('Paint', (-1.21, -.045, -.01), (1.21, .045, .41), 'e4e5e6')
    for s in (1, -1):
        with p.at(turn(z=0 if s > 0 else 180)): st.picture(p, u, -1.2, 1.2, 0, .40, -.0465)
    [p.box('Metal', (x - .012, -.012, .41), (x + .012, .012, .90), 'b9bbbd', skip='zZ') for x in (-.9, .9)]; return p


N = 'Bakmil'
PIECES = {'BakmilBay': bay, 'BakmilGate': lambda: bay(True), 'BakmilEdge': edge, 'BakmilRoom': lambda: house('plain', 'BakmilRoom'), 'BakmilRoomMid': lambda: house('mid', 'BakmilRoomMid'), 'BakmilRoomPath': lambda: house('path', 'BakmilRoomPath'), 'BakmilRoomGate': lambda: house('gate', 'BakmilRoomGate'), 'BakmilRoomFront': lambda: house('front', 'BakmilRoomFront'),
          'BakmilEnd': lambda: gable(1), 'BakmilEnd2': lambda: gable(-1), 'BakmilGreen': green, 'BakmilPortal': portal, 'BakmilStairs': stairs, 'BakmilName': nameboard, 'BakmilSeat': lambda: c.seat('BakmilSeat', 'Bench of grey steel, three seats', 3), 'BakmilExit': lambda: c.board('BakmilExit', 'exit', .98, .42, 'Lit board: the way out to the street', .30), **{k: v for k, v in c.steel_goods(N).items() if 'Fence' not in k}}
