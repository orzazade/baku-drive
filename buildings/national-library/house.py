"""The National Library in Baku (Mikayil Useynov, 1960), as in January 2026. Sizes come from shape.py. Walls are drawn in local axes: u to the right seen from
outside, d out of the wall, z up; `front(y)`, `east(x)`, `back(y)`, `west(x)` set them up so that u is x, y, -x, -y."""
import itertools
import numpy as np
from math import sin, cos, pi, tau, radians, hypot
import mason as m, carve as c, finestone as fs, painted as P, gothic as g, hotel, figure
from mason import at, box, boxes, rect, lin, around, moulding, window, under, trim
from shape import *

STONES = ((.33, 'b5ab97'), (.30, 'aca595'), (.06, 'b09e7b'), (.15, '9e978a'), (.16, 'bdb6a6'))
m.SHARE = np.array([s for s, _ in STONES]); m.TONES[:] = np.array([lin(h) for _, h in STONES]); m.TRIM = lin('bfb9ab'); m.MORTAR = lin('8d877b')
WHITE, PLASTER, CLAY, GRANITE, STAIRS, CONCRETE = lin('cbc6ba'), lin('a39d8f'), np.array([.165, .092, .050]), np.array([.086, .031, .023]), np.array([.135, .080, .066]), np.array([.215, .222, .220])
BROWN, PIPE, IRON, COOLER, LEAD = np.array([.105, .034, .019]), lin('a9a394'), np.array([.028, .028, .028]), lin('c9cac4'), lin('6d6c69')
BLINDS, CURTAINS, DARK = list(range(12)), list(range(12, 18)), list(range(18, 32)); DAY = BLINDS + CURTAINS + DARK
dice = np.random.default_rng(1960); seeds = itertools.count(1)
ROWS = fs.heights(DEEP, 26., .30, .37, 7)
OGIVE = lambda u, w, z0, tip, n=9: [tuple(q) for q in c.gothic(u, w, z0, z0 + (tip - z0)*.09, (tip - z0)*.91, n)]
UPPER = lambda u, w, z0, spring, tip, n=9: [tuple(q) for q in c.gothic(u, w, z0, spring, tip - spring, n)]
front, east, back, west = (lambda y: at(0, y, 0)), (lambda x: at(x, 0, 1)), (lambda y: at(0, y, 2)), (lambda x: at(x, 0, 3))


def stone(u0, u1, z0, z1, d=0., holes=(), plain=False, **k):
    """Smooth stones in level rows; the rows are the same all round the house, so they meet at the corners. plain: larger stones where nobody comes near."""
    if u1 - u0 < .02: return
    if min(u1 - u0, z1 - z0) < .5: k.setdefault('length', (.3, .7))
    fs.wall(u0, u1, z0, z1, d, holes, zs=ROWS[::2] if plain else ROWS, length=k.pop('length', (.7, 1.5) if plain else (.24, .56)), seed=next(seeds), deep=0. if z0 < -1 else None, **k)


def oblong(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def wider(h, o=.012): return [tuple(q) for q in m.grow(h, o)]          # the hole in the wall: it ends behind the frame
def flip(path): return [(x, -y) for x, y in path]          # from the plan (x, y) to the axes of a moulding (u, d)
def ledge(path, prof, tone=None, closed=False, **k): moulding(flip(path), prof, closed=closed, stone=k.pop('stone', 1.4), tint=1. if tone is None else tone, **k)
def brown(): return BROWN*dice.uniform(.8, 1.25)


# --- openings ---------------------------------------------------------------------------------------------------------------------------------------
def framed(u, w, z0, z1, d=0., kind=None, cols=(.5,), bars=(.70,), sill=True, grille=False, cooler=0., big=.27, deep=.24):
    """A window in a stone frame of three steps, as they sit in the lower storeys. Returns the hole."""
    h = rect(u, w, z0, z1); t = trim(1)[0]*(.80, .775, .72)
    around(h, [(0, -deep - .05), (0, .035), (big*.30, .035), (big*.34, .065), (big*.72, .065), (big*.78, .105), (big, .105), (big, 0)], d, skip_foot=False, stone=9, tone=t); window(h, d - deep + .04, cols, bars, .07, .05, brown(), kind or DAY)
    if sill: box(u - w/2 - big - .05, u + w/2 + big + .05, d - .03, d + .19, z0 - big - .10, z0 - big + .03, tone=trim(1)[0]*.93)
    if grille:
        for a in np.arange(u - w/2 + .08, u + w/2, .135): m.tube([(a, d - .07, z0 + .01), (a, d - .07, z1 - .01)], .010, 5, 'HeroPaint', IRON)
        for z in np.linspace(z0 + .12, z1 - .12, 4): box(u - w/2, u + w/2, d - .085, d - .060, z - .010, z + .010, mat='HeroPaint', tone=IRON, bevel=0)
    if dice.random() < cooler: a = u + dice.choice((-.2, .2))*w; cool(a, d - .10, z0 + .05)
    return wider(h)


def cool(u, d, z):
    """The box of a cooler standing in a window."""
    box(u - .33, u + .33, d - .1, d + .30, z, z + .42, mat='HeroPaint', tone=COOLER*dice.uniform(.7, 1.), bevel=.01)
    for i in range(7): box(u - .28, u + .28, d + .29, d + .306, z + .05 + i*.05, z + .07 + i*.05, mat='HeroPaint', tone=COOLER*.35, bevel=0)


def fan(u, w, z0, tip, d, n=2, kind=None):
    """A pointed window with upright bars."""
    h = OGIVE(u, w, z0, tip); window(h, d, [(i + 1)/(n + 1) for i in range(n)], (), .085, .085, brown(), kind or DARK, foot=True); return h


# --- carving ----------------------------------------------------------------------------------------------------------------------------------------
def lattice(u0, u1, z0, z1, d, high=.030, step=.030, tone=None):
    """The band of the capitals: a zigzag with a heart of two curls in each triangle."""
    H = z1 - z0; n = max(1, round((u1 - u0)/(H*.92))); w = (u1 - u0)/n
    zig = [(u0 + w*i/2, z0 + (H*.06 if i % 2 == 0 else H*.94)) for i in range(2*n + 1)]
    marks = []
    for i in range(2*n + 1):
        u = u0 + w*i/2; up = i % 2 == 1; s = 1 if up else -1; zb = z0 + (H*.10 if up else H*.90)
        for e in (-1, 1):
            if u0 - .01 < u + e*w*.2 < u1 + .01: marks += [[(u, zb + s*H*.52), (u + e*w*.10, zb + s*H*.40), (u + e*w*.19, zb + s*H*.20), (u + e*w*.15, zb + s*H*.05), (u + e*w*.06, zb + s*H*.10), (u + e*w*.07, zb + s*H*.20)]]
    def f(Q):
        h = c.stroke(Q, zig, H*.055, 1., .35)
        for q in marks: h = np.maximum(h, c.stroke(Q, q, H*.042, .85, .4))
        for z in (z0 + H*.025, z1 - H*.025): h = np.maximum(h, c.stroke(Q, [(u0, z), (u1, z)], H*.035, .8, .3))
        return h
    c.relief(u0 + .004, u1 - .004, z0 + .004, z1 - .004, f, d, high, step, tone=WHITE*.93 if tone is None else tone, dark=.45)


ABACUS = [(.02, 0), (.045, .02), (.045, .05), (.075, .07), (.13, .15), (.155, .17), (.155, .26), (.13, .28)]
def capital(x0, x1, y0, y1, z0, z1, sides='sewn', step=.030):
    """The head of a pier: a carved band and a wide slab, in the plan of the house. sides: the ones people see."""
    zb = z1 - .28*(z1 - z0)/.78; k = (z1 - zb)/.28; q = .035; box(x0 - q, x1 + q, -y1 - q, -y0 + q, z0 + .03, z1 - .012, tone=WHITE*.62, bevel=0)
    ledge(oblong(x0, x1, y0, y1), [(0, z0 - .02), (.055, z0), (.075, z0 + .03), (.055, z0 + .06), (0, z0 + .06)], closed=True, stone=3.); ledge(oblong(x0, x1, y0, y1), [(0, zb)] + [(o, zb + h*k) for o, h in ABACUS] + [(0, zb + .28*k)], closed=True, stone=3.); P.deck(oblong(x0 - .131, x1 + .131, y0 - .131, y1 + .131), z1 - .001, WHITE*.55)
    for s in sides:
        with {'s': front(y0), 'n': back(y1), 'e': east(x1), 'w': west(x0)}[s]: a, b = {'s': (x0, x1), 'n': (-x1, -x0), 'e': (y0, y1), 'w': (-y1, -y0)}[s]; lattice(a - q + .008, b + q - .008, z0 + .06, zb, q, step=step)


def drops(x, y, z, r=.075, tone=None):
    """The carved end of the round moulding on the edge of a pier: three knots and a point, below the capital."""
    t = WHITE*.95 if tone is None else tone; R = [(r*.3, z - .92), (r*1.15, z - .80), (r*.9, z - .70), (r*1.1, z - .66)]
    for i in range(3): a = z - .62 + i*.20; R += [(r*.8, a), (r*1.7, a + .09), (r*.9, a + .17)]
    m.turned(x, -y, R + [(r*1.5, z), (.004, z)], 8, True, tone=t)


def pier(x0, x1, y0, y1, z0, z1, high=CAPITAL, sides='sewn', rope=False, step=.030, foot=True):
    """A square pier with round mouldings on its edges and a carved head."""
    q = .03; X0, X1, Y0, Y1 = x0 + q, x1 - q, y0 + q, y1 - q; zc = z1 - high
    for s in 'sewn':
        k = dict(length=(.28, .58)); a, b, w = {'s': (X0, X1, front(Y0)), 'n': (-X1, -X0, back(Y1)), 'e': (Y0, Y1, east(X1)), 'w': (-Y1, -Y0, west(X0))}[s]
        if s in sides:
            with w: stone(a, b, z0, zc + .05, **k)
    for x, y in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):
        if not ((x == X0 and 'w' in sides) or (x == X1 and 'e' in sides)) or not ((y == Y0 and 's' in sides) or (y == Y1 and 'n' in sides)): continue
        if rope: c.rope([(x, -y, z0 + .02), (x, -y, zc - .62)], .085, .34, 3, .34, .052, 3, tone=WHITE*.93); drops(x, y, zc + .02, .085)
        else: m.tube([(x, -y, z0 + .01), (x, -y, zc - .60)], .062, 10, 'HeroStone', trim(1)[0]*(.93, .88, .78)); drops(x, y, zc + .02, .058)
        if foot: m.turned(x, -y, [(.05, z0 + .02), (.115, z0 + .10), (.115, z0 + .16), (.05, z0 + .27)], 6, True, tone=WHITE*.9)
    capital(X0, X1, Y0, Y1, zc, z1, sides, step)


def ring(h, d, wide, deep, tone=None):
    """The white band round an arch and its soffit."""
    t = WHITE if tone is None else tone; around(h, [(0, -deep), (0, -deep*.5), (0, .035), (.04, .055), (.06, .035), (wide*.80, .035), (wide*.84, .060), (wide, .060), (wide, 0)], d, tone=t, stone=9)


def zigzag(u0, u1, z0, z1, d=0., out=.10, pitch=.36):
    """The row of cut teeth under the ledge of the loggias, each a small three-sided point."""
    n = max(1, round((u1 - u0)/pitch)); w = (u1 - u0)/n; a = u0 + w*np.arange(n); b, k = a + w, a + w/2; o = np.ones(n); T = trim(n)*.98
    A, B, K, X = (np.stack([q, o*(d + e), o*z], 1) for q, e, z in ((a, -.012, z1), (b, -.012, z1), (k, -.012, z0), (k, out, z1)))
    for p, q, r in ((A, K, X), (K, B, X), (A, B, X)):
        V = np.stack([p, q, r], 1); N = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); N *= np.where((r is X) & (p is A) & (q is B), np.sign(N[:, 2]), np.sign(N[:, 1]))[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]
        m.put('HeroStone', V.reshape(-1, 3), np.repeat(N, 3, 0), np.arange(3*n).reshape(-1, 3), V.reshape(-1, 3)[:, [0, 2]]/m.TILE, np.repeat(T, 3, 0))


SHELF = [(0, LEDGE0), (.05, LEDGE0 + .01), (.06, LEDGE0 + .07), (.12, LEDGE0 + .10), (.19, LEDGE0 + .16), (.23, LEDGE0 + .19), (.23, LEDGE - .02), (.20, LEDGE), (0, LEDGE)]
FOOT = [(0, DEEP), (.30, DEEP), (.30, BASE - .22), (.25, BASE - .16), (.16, BASE - .13), (.10, BASE - .02), (.06, BASE), (0, BASE)]
WTOP = [(0, WCORN - .34), (.03, WCORN - .33), (.045, WCORN - .16), (.10, WCORN - .13), (.10, WCORN - .02), (.13, WCORN), (.13, WCORN + .10), (.15, WCORN + .30), (.20, WCORN + .52), (.29, WCORN + .70), (.36, WCORN + .78), (.38, WCORN + .84), (.47, WCORN + .87), (.47, WLIP - .03), (.45, WLIP), (.12, WLIP + .05), (.12, WROOF - .13), (.17, WROOF - .11), (.17, WROOF - .02), (.15, WROOF)]
def fret(path, z, d, size=.075):
    """The row of small teeth in a cornice."""
    for a, b in zip(path[:-1], path[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1])
        if L < .6: continue
        n = int(L/(size*2)); t = (np.arange(n) + .5)/n; k = ((b[0] - a[0])/L, (b[1] - a[1])/L); N = (k[1], -k[0]); boxes(np.stack([a[0] + (b[0] - a[0])*t + N[0]*d, -(a[1] + (b[1] - a[1])*t + N[1]*d), np.full(n, z)], 1), (size, .06, .07) if abs(k[0]) > .5 else (.06, size, .07), tone=trim(n)*.95, bevel=0.)


def loggia(ground, U, w, walls, bottom=()):
    """What lies in one plane of an open arcade, d = 0 the wall over the arches: the storeys below with their windows, the ledge, the arches. ground: (u0, u1) of the wall; U: middles of the arches."""
    u0, u1 = ground; H = []
    for i, u in enumerate(U): H += [framed(u, 1.05, 4.77, 6.80, kind=DAY, cooler=.45), framed(u, 1.05, 1.42, 2.85, kind=DARK + BLINDS[:3], bars=(), grille=True)]
    stone(u0, u1, DEEP, LEDGE0 + .06, 0., H); A = [OGIVE(u, w, IMPOST, TIP) for u in U]; stone(u0, u1, IMPOST, WCORN + .06, 0., [wider(h) for h in A])
    for h in A: ring(h, 0., min(RING, float(np.diff(sorted(U)).min() - w)/2 - .004), THICK + .003)
    with at(0, THICK, 2): g.sheet([(-u1, IMPOST), (-u0, IMPOST), (-u0, CEILING + .35), (-u1, CEILING + .35)], [[(-a, b) for a, b in h] for h in A], 0., tone=PLASTER)
    zigzag(u0, u1, LEDGE0 - .27, LEDGE0 + .02)
    for u in U:                                                    # breastwork of small arches, the block for the statue in the middle
        e = w/2 - (SHAFT - (LEFT[0] - LEFT[1] - 3.30))/2 + .02
        for a, b in ((u - e, u - .43), (u + .43, u + e)): c.arcade(a, b, LEDGE - .01, RAIL, 4, -.12, .20, .050)
        box(u - .43, u + .43, -.80, .02, LEDGE - .02, 9.42, tone=m.tones(1)[0], bevel=.015); box(u - .37, u + .37, -.74, -.04, 9.41, 9.60, tone=CONCRETE*1.1, bevel=.02)
        box(u - .33, u + .33, .015, .040, 8.62, 9.20, mat='HeroPaint', tone=LEAD, bevel=.004)
        W_ = [(q, 9.055 - i*.135) for i, k in enumerate((4, 6, 5)) for q in (np.arange(2*k + 1) - k)*.040 + u if dice.random() < .93]; boxes([(q, .0425, z) for q, z in W_], [(dice.choice((.012, .024, .026)), .007, .058) for _ in W_], 'HeroGold', tone=GOLD*.75, bevel=0)          # too small to read from the street


def inner(u0, u1, bays, pil, low=0.):
    """The painted back wall of a loggia, d = 0: a door and a six-sided or arched window in each bay, flat pilasters with carved heads and blind arches between them."""
    H = []; zp = 11.95 - low
    for u, kind in bays:
        H.append(framed(u, 1.35, LEDGE + .05, 10.75, kind=CURTAINS + BLINDS[:4] + DARK[:4], cols=(.5,), bars=(.74,), sill=False, big=.24))
        if kind == 'six':
            h = [(u + .62*cos(tau*(i + .5)/6)*1.0, 13.25 + .72*sin(tau*(i + .5)/6)) for i in range(6)]; around(h, [(0, -.25), (0, .03), (.10, .03), (.11, .06), (.22, .06), (.24, .0)], 0., skip_foot=False, tone=PLASTER*1.04); window(h, -.18, (.5,), (), .06, .05, brown(), DARK); H.append(h)
        elif kind == 'arch': h = fan(u, 1.9, 12.3, 14.7, -.20); around(h, [(0, -.25), (0, .03), (.10, .03), (.11, .06), (.22, .06), (.24, .0)], 0., skip_foot=False, tone=PLASTER*1.04); H.append(h)
    g.sheet([(u0, LEDGE - .02), (u1, LEDGE - .02), (u1, CEILING + .35), (u0, CEILING + .35)], H, 0., tone=PLASTER)
    for a in pil:
        if u0 - .4 < a < u1 + .4: b0, b1 = max(u0, a - .42), min(u1, a + .42); stone(b0, b1, LEDGE, zp - .60, .16, length=(.3, .6)); [g.cheek(q, 0., .16, LEDGE, zp - .60, s) for q, s in ((b0, -1), (b1, 1))]; box(b0 - .04, b1 + .04, -.02, .185, zp - .60, zp - .16, tone=PLASTER, bevel=0); lattice(b0 - .04, b1 + .04, zp - .56, zp - .18, .185, .022, .03, PLASTER*1.05); box(b0 - .12, b1 + .12, -.02, .30, zp - .17, zp, tone=PLASTER*1.05, bevel=.03)
    for a, b in zip(pil[:-1], pil[1:]):
        h = c.gothic((a + b)/2, abs(b - a) - .50, zp, zp + .2, 2.25); k = [tuple(q) for q in h if q[1] > zp + .01]; c.edge([k[0]][:0] + k, [(-.05, -.01), (-.05, .05), (0, .07), (.05, .05), (.05, -.01)], 0., tone=PLASTER*1.06, shut=False, ends=True)


def lamp(x, y): m.turned(x, -y, [(.02, CEILING - .20), (.16, CEILING - .17), (.24, CEILING - .09), (.27, CEILING - .03), (.27, CEILING + .01)], 14, False, 'HeroPaint', tone=IRON*2)


STATUES = {}          # filled by statues.py: name -> maker
def stand(name, x, y, turned):
    if name in STATUES: s = {'s': 0., 'e': 1.}[turned]; w = at(x, y, s); w.__enter__(); figure.lay(STATUES[name](), 0, 0, 9.585, 2.78/1.80, CONCRETE*dice.uniform(.93, 1.07)); w.__exit__(None, None, None)


# --- the parts ---------------------------------------------------------------------------------------------------------------------------------------
def left():
    """The arcade with seven statues and the pavilion at its end."""
    x0, x1 = END[1], MX0
    with front(WY): loggia((x0, x1), LEFT, 3.30, None)
    edges = [a - 2.01 for a in LEFT] + [LEFT[0] + 2.01]; yb = WY + LOGGIA
    for x in edges:
        a, b = max(x0 - .05, x - SHAFT/2), min(x1 + .05, x + SHAFT/2); pier(a, b, WY, WY + SHAFT, LEDGE - .01, IMPOST, sides='s' + 'e'*(b < x1 - .1) + 'w'*(a > x0 + .1) + 'n')
    with front(yb): inner(x0, x1, [(x, 'six') for x in LEFT], sorted(edges))
    with east(x0): stone(WY + .016, yb + .02, LEDGE - .02, CEILING + .35, 0.)          # the wall of the end pavilion ends at WY + .02, in the same plane
    with west(x1): stone(-yb - .02, -WY - .016, LEDGE - .02, CEILING + .35, 0.)          # the wall of the tall block begins at WY + .02, in the same plane
    P.deck(oblong(x0 - .02, x1 + .02, WY + .003, yb + .02), LEDGE - .003, PLASTER*.7); P.deck(oblong(x0 - .2, x1 + .2, WY + THICK - .2, yb + .2), CEILING, CLAY, up=False)
    ledge([(x1, yb), (x0, yb)][::-1], [(0, CEILING - .55), (.05, CEILING - .53), (.07, CEILING - .30), (.24, CEILING - .12), (.24, CEILING + .01)], .72)
    for x in LEFT: lamp(x, (WY + yb)/2 + .35)
    for n, x in zip(('nizami', 'rustaveli', 'pushkin', 'mahsati', 'mendeleev', 'zardabi', 'gorky'), LEFT[::-1]): stand(n, x, WY + .40, 's')
    a, b, y, mid = END
    with front(y): niches(a, b, [mid], w=2.40, door=(mid, 2.2))
    with east(b): u0, u1 = y, WY + .02; stone(u0, u1, DEEP, WCORN + .06); 
    ledge([(a, COURT[1]), (a, y), (b, y), (b, WY), (x1 + .1, WY)], SHELF); ledge([(a, COURT[1]), (a, y), (mid - 1.75, y)], FOOT); ledge([(mid + 1.75, y), (b, y), (b, WY), (x1 + .1, WY)], FOOT)
    pipe(x0 + .16, WY, 's'); pipe(x1 - .16, WY, 's')


def pipe(x, y, side, z1=WCORN - .5, z0=.25):
    """A rain pipe with its head."""
    with {'s': front(y), 'e': east(x), 'n': back(y), 'w': west(x)}[side]:
        u = {'s': x, 'e': y, 'n': -x, 'w': -y}[side]; m.tube([(u, .40, z0), (u, .36, z0 + .5), (u, .36, LEDGE0 - .55), (u, .36, LEDGE + .10), (u, .12, LEDGE + .45), (u, .12, z1)], .062, 9, 'HeroPaint', PIPE); m.turned(u, .16, [(.07, z1 - .02), (.19, z1 + .26), (.19, z1 + .38), (.02, z1 + .38)], 4, True, 'HeroPaint', tone=PIPE)
        for z in np.arange(1.2, z1, 1.9): e = .36 if z < LEDGE + .1 else .12; m.turned(u, e, [(.055, z), (.078, z), (.078, z + .05), (.055, z + .05)], 9, False, 'HeroPaint', tone=PIPE*.9); box(u - .012, u + .012, -.02, e - .04, z + .01, z + .04, mat='HeroPaint', tone=PIPE*.8, bevel=0)


def niches(u0, u1, U, w=NICHE, door=None, plain=False):
    """A closed wall in the same order, d = 0: deep niches between carved pilasters, a pointed window over a square one in each, a small balustrade before it."""
    U = sorted(U); H = []; D = .52; lat = .03 if not plain else .04
    for u in U:
        if door and abs(u - door[0]) < .1:
            h = rect(u, door[1], .02, 5.6); around(h, [(0, -.40), (0, .10), (.14, .10), (.16, .16), (.44, .16), (.47, .24), (.58, .24), (.58, 0)], 0., tone=trim(1)[0]*(.85, .82, .77), stone=9); window(h, -.32, (.5,), (.66,), .12, .10, BROWN*.7, DARK, foot=False); box(u - 1.75, u + 1.75, -.02, .34, 5.86, 6.12, tone=trim(1)[0], bevel=.03); H.append(h)
            box(u - 1.70, u + 1.70, .0, .46, DEEP, .15, mat='HeroStep', tone=STAIRS, bevel=.01)
        else: H += [framed(u, 1.05, 4.77, 6.80, kind=DAY, cooler=.35), framed(u, 1.05, 1.42, 2.85, kind=DARK + BLINDS[:3], bars=(), grille=True)]
    stone(u0, u1, DEEP, LEDGE0 + .06, 0., H, plain=plain); A = [OGIVE(u, w, IMPOST, TIP - .10) for u in U]; zc = IMPOST - .62
    stone(u0, u1, IMPOST, WCORN + .06, 0., [wider(h) for h in A], plain=plain); zigzag(u0, u1, LEDGE0 - .27, LEDGE0 + .02)
    for h in A: ring(h, 0., min(RING, (U[1] - U[0] - w)/2 - .004) if len(U) > 1 else RING, D + .02)
    E = [u0] + [q for u in U for q in (u - w/2, u + w/2)] + [u1]
    for a, b in zip(E[::2], E[1::2]):                              # the pilasters between the niches
        stone(a, b, LEDGE - .01, IMPOST, 0., plain=plain)
        for q, s in ((a, -1), (b, 1)):
            if u0 + .01 < q < u1 - .01: g.cheek(q, -D, 0., LEDGE - .01, IMPOST, s)
        q0, q1 = max(a, b - 1.0) if a == u0 else a, min(b, a + 1.0) if b == u1 else b; lattice(q0 + .01, q1 - .01, zc + .06, IMPOST - .20, .03, .028, lat); box(q0, q1, .0006, .03, zc + .02, IMPOST - .16, tone=WHITE*.62, bevel=0)
        for z0, z1, o in ((zc - .02, zc + .06, .06), (IMPOST - .20, IMPOST - .10, .08), (IMPOST - .11, IMPOST + .001, .13)): box(q0 - .5*o, q1 + .5*o, -.012 - o*.2, o, z0, z1, tone=WHITE*.95, bevel=.02)
        for q in ((q0 + .06,) if a == u0 else ()) + ((q1 - .06,) if b == u1 else ()) + ((q0 + .06, q1 - .06) if a != u0 and b != u1 else ()): m.tube([(q, .0, LEDGE), (q, .0, zc - .5)], .055, 8, 'HeroStone', trim(1)[0]*(.93, .88, .78)); m.turned(q, 0., [(.02, zc - .80), (.07, zc - .70), (.055, zc - .58), (.10, zc - .48), (.05, zc - .38), (.10, zc - .26), (.05, zc - .14), (.08, zc + .02)], 6, True, tone=WHITE*.92)
    for u in U:
        h = framed(u, 1.60, 8.98, 11.75, -D, BLINDS[:8] + DARK[:6], (.5,), (.38,), sill=False, big=.16, deep=.16); q = fan(u, w - .10, IMPOST + .02, TIP - .22, -D - .10, 2, DARK + BLINDS[:4]); around(q, [(0, -.14), (0, 0), (.12, 0)], -D, skip_foot=False, tone=PLASTER)
        g.sheet([(u - w/2 - .03, LEDGE - .02), (u + w/2 + .03, LEDGE - .02), (u + w/2 + .03, TIP), (u - w/2 - .03, TIP)], [h, q], -D, tone=PLASTER*1.03); under([(u - w/2, u + w/2)], -D, .003, LEDGE - .004, True, tone=PLASTER*.7)
        c.arcade(u - w/2 + .01, u + w/2 - .01, LEDGE - .01, RAIL, 8, -.10, .20, .050); box(u - w/2 - .01, u + w/2 + .01, -D, -.08, IMPOST - .16, IMPOST, tone=PLASTER, bevel=.02)


def right():
    """The two open pavilions towards Rashid Behbudov street and the wall with seven niches between them."""
    x0, x1 = MX1, RX1; s = SHAFT; T = LOGGIA
    for north in (False, True):
        ya, yb = (WY, RY0) if not north else (RY1, YBACK); mirror = (lambda y: y) if not north else (lambda y: ya + yb - (y - WY + ya))
        yf = WY if not north else YBACK; yi = yf + T if not north else yf - T; ye = RY0 if not north else RY1; S = [mirror(y) if north else y for y in SIDE3]
        if north: S = [RY1 + RY0 - y for y in SIDE3]
        o = 1 if not north else -1; face = front(yf) if not north else back(yf); F2 = FRONT2 if not north else [-x for x in FRONT2]
        with face: loggia((x0, x1) if not north else (-x1, -x0), F2, 3.26, None)
        with east(x1): loggia((ya, yb), S, 3.18, None)
        c0 = x1 - (FRONT2[1] + 1.65) + .05
        for a, b, sd in ((x0 - .05, FRONT2[0] - 1.63 + .05, 'e'), ((FRONT2[0] + FRONT2[1])/2 - s/2, (FRONT2[0] + FRONT2[1])/2 + s/2, 'ew')): Y = sorted((yf, yf + o*s)); pier(a, b, *Y, LEDGE - .01, IMPOST, sides=sd + 'sn')
        Y = sorted((yf, yf + o*c0)); pier(x1 - c0, x1, *Y, LEDGE - .01, IMPOST, sides='sewn')
        for q in ((S[0] + S[1])/2, (S[1] + S[2])/2): pier(x1 - s, x1, q - s/2, q + s/2, LEDGE - .01, IMPOST, sides='sewn')
        q = abs(ye - (S[2] + o*1.59)) + .05; Y = sorted((ye - o*q, ye + o*.02)); pier(x1 - s, x1, *Y, LEDGE - .01, IMPOST, sides='sew' if not north else 'new')
        xi = x1 - T
        with (front(yi) if not north else back(yi)): inner(*((x0, xi) if not north else (-xi, -x0)), [((1 if not north else -1)*x, k) for x, k in ((FRONT2[0], 'arch'), (44.05, 'none'))], sorted([(1 if not north else -1)*x for x in (x0, (FRONT2[0] + FRONT2[1])/2, xi)]))
        with east(xi): a, b = sorted((yi, ye - o*.03)); inner(a, b, list(zip(S[1:], ('arch', 'arch'))), sorted([yi, (S[1] + S[2])/2, ye]), .005)
        with east(x0): a, b = sorted((yf, yi)); inner(a, b, [((a + b)/2 + o*.35, 'six')], [])          # one looks through the open corner to this wall of the tall block
        w = back(ye - o*.35) if north else front(ye - o*.35)                         # the closed end of the gallery
        with w: a, b = (-x1 + .10, -xi + .05) if north else (xi - .05, x1 - .10); g.sheet([(a, LEDGE - .02), (b, LEDGE - .02), (b, CEILING + .35), (a, CEILING + .35)], [], 0., tone=PLASTER)
        box(x1 - .09, x1 - .001, *sorted((-(ye - o*.0045), -(ye - o*.07))), LEDGE - .02, IMPOST - .3, tone=m.tones(1)[0], bevel=0)
        L = [(x0, yf + o*.003), (x1 - .003, yf + o*.003), (x1 - .003, ye - o*.02), (xi, ye - o*.02), (xi, yi), (x0, yi)]; L = L if not north else L[::-1]; P.deck(L, LEDGE - .003, PLASTER*.7)
        L = [(x0 - .2, yf + o*(THICK - .2)), (x1 - THICK + .2, yf + o*(THICK - .2)), (x1 - THICK + .2, ye), (xi - .2, ye), (xi - .2, yi + o*.2), (x0 - .2, yi + o*.2)]; L = L if not north else L[::-1]; P.deck(L, CEILING, CLAY, up=False)
        for x, y in [(x, yf + o*1.85) for x in FRONT2[:1]] + [(x1 - 1.85, y) for y in S]: lamp(x, y)
        with (back(ye) if not north else front(ye)): a, b = (-x1, -x0) if not north else (x0, x1); H = [framed((a + b)/2 + e*2.2, 1.05, z0, z1) for e in (-1, 1) for z0, z1 in ((4.77, 6.8), (9.4, 11.6))]; stone(a, b, DEEP, WCORN + .06, 0., H)
    for n, x in zip(('hajibeyov', 'vurgun'), FRONT2): stand(n, x, WY + .40, 's')
    for n, y in zip(('bulbul', 'niyazi', 'rza', 'sultan', 'ajami', 'sabir'), list(SIDE3) + [RY1 + RY0 - y for y in SIDE3]): stand(n, RX1 - .40, y, 'e')
    with east(MX1): niches(RY0, RY1, SIDEWING)
    pipe(RX1 - .22, WY, 's'); pipe(RX1, RY0 - .20, 'e'); pipe(RX1, RY1 + .20, 'e'); pipe(MX1, RY0 + .35, 'e'); pipe(MX1, RY1 - .35, 'e')


def rear():
    """The back on Nizami street and the plain walls round the court. Nobody's photograph shows them: the order of the side wing goes on, simpler in the court."""
    x0, x1, y = OUT; n = 9; mid = (x0 + x1)/2; U = [-(mid + 3.38*(i - (n - 1)/2)) for i in range(n)]
    with back(y): niches(-x1, -x0, U, door=(-mid, 2.2))
    with back(BY1): niches(-x0, -BX0, [-(x0 - 3.05 - 3.38*i) for i in range(15)], plain=True)
    with back(YBACK): stone(-MX1, -x1, DEEP, WCORN + .06)
    E_ = [(MX1 - .1, WY), (RX1, WY), (RX1, RY0), (MX1, RY0), (MX1, RY1), (RX1, RY1), (RX1, YBACK), (x1, YBACK), (x1, y)]; ledge(E_ + [(x0, y), (x0, BY1), (BX0, BY1), (BX0, BY0 + .012)], SHELF); ledge(E_ + [(mid + 1.75, y)], FOOT); ledge([(mid - 1.75, y), (x0, y), (x0, BY1), (BX0, BY1), (BX0, BY0 + .012)], FOOT)
    with east(x1): stone(YBACK, y, DEEP, WCORN + .06)
    with west(x0): stone(-y, -BY1, DEEP, WCORN + .06)
    cx, cy = COURT
    def plain(u0, u1, n):
        U = [u0 + (u1 - u0)*(i + .5)/n for i in range(n)]; H = [framed(u, 1.3, a, b, bars=(.72,), big=.10, cooler=.12) for u in U for a, b in ((1.5, 3.2), (4.8, 6.8), (9.2, 11.8), (13.6, 15.6))]; stone(u0, u1, DEEP, WCORN + .06, 0., H, plain=True)
    with front(BY0): plain(BX0, MX0, 14)
    with west(BX0): stone(-BY1, -BY0, DEEP, WCORN + .06, plain=True)
    with west(MX0): plain(-BY0, -MY1, 7)
    with back(cy): plain(-MX0, -cx, 9)
    with west(cx): stone(-cy, -END[2], DEEP, WCORN + .06, plain=True)
    pipe(x0 - .2, BY1, 'n'); pipe(BX0 + .3, BY1, 'n'); pipe(x1 - .25, y, 'n'); pipe(x0 + .25, y, 'n')


def tops():
    """Cornices and roofs of the wings."""
    a, b, yf, _ = END; cx, cy = COURT; e = .17
    L = [(MX0 + e, cy), (cx, cy), (cx, yf), (b, yf), (b, WY), (MX0 + e, WY)]
    R = [(MX1 - e, WY), (RX1, WY), (RX1, RY0), (MX1, RY0), (MX1, RY1), (RX1, RY1), (RX1, YBACK), (OUT[1], YBACK), (OUT[1], OUT[2]), (OUT[0], OUT[2]), (OUT[0], BY1), (BX0, BY1), (BX0, BY0), (MX0, BY0), (MX0, MY1 - e)]
    for path in (L, R):
        ledge(path, WTOP); fret(path, WCORN - .08, .115)
        i = np.array(P_in(path, .45)); P.skin([tuple(q) for q in i[::-1]], [(0, WROOF - .55, LEAD), (0, WROOF, LEAD)], mat='HeroRoof', step=3.)          # the inner side of the low wall
        o = P_in(path, -.151)
        for p, q, r, s in zip(o[:-1], o[1:], i[1:], i[:-1]): V = [(*p, WROOF), (*q, WROOF), (*r, WROOF), (*s, WROOF)]; m.put('HeroRoof', flat3(V), [(0, 0, 1)]*4, [[0, 1, 2], [0, 2, 3]], np.array(V)[:, :2]/m.TILE, LEAD*1.15)
    z = WROOF - .30
    hip(cx, MX0 + .1, WY, cy, z, 2.1, (.35, 0, .35, .35)); hip(OUT[0], OUT[1], MY1 - .1, OUT[2], z, 2.6, (.35, .35, 0, .35)); P.deck([(cx, cy), (cx, yf), (b, yf), (b, WY), (MX0 + .1, WY), (MX0 + .1, cy)], z - .12, LEAD, 'HeroRoof'); P.deck([(MX1 - .1, WY), (RX1, WY), (RX1, RY0), (MX1, RY0), (MX1, RY1), (RX1, RY1), (RX1, YBACK), (OUT[1], YBACK), (OUT[1], OUT[2]), (OUT[0], OUT[2]), (OUT[0], BY1), (BX0, BY1), (BX0, BY0), (MX0, BY0), (MX0, MY1 - .1), (MX1 - .1, MY1 - .1)], z - .12, LEAD, 'HeroRoof'); hip(BX0, MX0 + 6, BY0, BY1, z, 2.2, (.35, 0, .35, .35)); hip(MX1 - 7.1, RX1, WY, RY0, z, 2.1, (0, .35, .35, .35)); hip(MX1 - 7.1, RX1, RY1, YBACK, z, 2.1, (0, .35, .35, .35))
    for x, y in ((-8., (WY + cy)/2 - 3.4), (-30., BY1 - 3.6)): dormer(x, y, z + .95, 's' if y < 0 else 'n')
    dormer(44.6, (WY + RY0)/2, z + .6, 'e'); dormer(44.6, (RY1 + YBACK)/2, z + .6, 'e')


def flat3(V): return [(x, -y, z) for x, y, z in V]
def P_in(path, o):
    """An open line in the plan, moved inwards by o (the house lies to the left of the way)."""
    p = np.array(path, float); t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, b = np.concatenate([n[:1], n]), np.concatenate([n, n[-1:]]); v = a + b; v /= np.maximum((v*b).sum(1), .3)[:, None]; return [tuple(q) for q in p + v*o]


def hip(x0, x1, y0, y1, z, rise, gap):
    """A sheet-metal roof with four slopes over an oblong. gap: how far it stays inside each edge (left, right, front, back); 0 where it runs into something: there it ends in a gable."""
    a, b, p, q = x0 + gap[0], x1 - gap[1], y0 + gap[2], y1 - gap[3]; w, d = b - a, q - p; k = min(w, d)/2; long_ = w >= d
    if long_: r0, r1 = (a + (k if gap[0] else 0), (p + q)/2), (b - (k if gap[1] else 0), (p + q)/2)
    else: r0, r1 = ((a + b)/2, p + (k if gap[2] else 0)), ((a + b)/2, q - (k if gap[3] else 0))
    A, B, C, D = (a, p, z), (b, p, z), (b, q, z), (a, q, z); E, F = (*r0, z + rise), (*r1, z + rise)
    for poly in (([A, B, F, E], [B, C, F], [C, D, E, F], [D, A, E]) if long_ else ([A, B, E], [B, C, F, E], [C, D, F], [D, A, E, F])): sheet_metal(poly)


ENDS = [[0, 2, 4], [0, 4, 6], [1, 5, 3], [1, 7, 5]]
def sheet_metal(poly):
    """A slope of metal sheets with raised seams that run down it."""
    V = np.array(poly, float); n = np.cross(V[1] - V[0], V[2] - V[1]); n /= np.linalg.norm(n)
    if n[2] < 0: n = -n
    flat = abs(n[2]) < .05; down = np.array([n[0], n[1], 0.]) if not flat else np.array([0, 0, 1.]); down /= np.linalg.norm(down); s = np.cross([0, 0, 1.], down) if not flat else np.array([n[1], -n[0], 0]); fall = down*n[2] - np.array([0, 0, 1])*hypot(n[0], n[1])
    m.put('HeroRoof', flat3(V), flat3([n]*len(V)), [[0, i, i + 1] for i in range(1, len(V) - 1)], np.stack([V@s, V@fall], 1)/m.TILE, LEAD*dice.uniform(.94, 1.06))
    if flat: return
    u = V@s
    for q in np.arange(u.min() + .4, u.max(), .72):
        cut = []
        for i in range(len(V)):
            j = (i + 1) % len(V)
            if (u[i] - q)*(u[j] - q) < 0: cut.append(V[i] + (V[j] - V[i])*(q - u[i])/(u[j] - u[i]))
        if len(cut) != 2 or np.linalg.norm(cut[0] - cut[1]) < .4: continue
        a, b = cut; h = n*.035; e = s*.012; W = np.array([a - e, b - e, a - e + h, b - e + h, a + e + h, b + e + h, a + e, b + e]); N = [-s, -s, -s + n, -s + n, s + n, s + n, s, s]; m.put('HeroRoof', flat3(W), flat3(N), [[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 7], [4, 7, 6]] + ENDS, np.zeros((8, 2)), LEAD*.95)


def dormer(x, y, z, side):
    """A small gabled house on the roof with a louvred hatch."""
    k = {'s': 0, 'e': 1, 'n': 2, 'w': 3}[side]
    with at(x, y, k):
        P_ = [(-.62, z - 1.2), (.62, z - 1.2), (.62, z + .95), (0, z + 1.45), (-.62, z + .95)]; m.solid(P_, -2.6, 0., 'HeroRoof', LEAD*.9, 0.); box(-.36, .36, -.02, .02, z + .05, z + .82, mat='HeroWood', tone=(.05, .045, .04), bevel=0)
        for s in (-1, 1): m.solid([(0, z + 1.45), (s*.82, z + .79), (s*.82, z + .84), (0, z + 1.51)][::s], -2.6, .16, 'HeroRoof', LEAD*1.05, 0.)


# --- the tall block ---------------------------------------------------------------------------------------------------------------------------------
def middle():
    x0, x1, y0, y1 = MX0, MX1, MY0, MY1; a, b = PX0, PX1; ya = y0 + BACK; s0, s1 = STRING; W = AW/2
    with front(y0): stone(x0, a, DEEP, s0 + .05); stone(b, x1, DEEP, s0 + .05)
    with east(a): stone(y0, ya + .10, DEEP, s0 + .05)
    with west(b): stone(-ya - .10, -y0, DEEP, s0 + .05)
    with west(x0): stone(-WY - .02, -y0, DEEP, s0 + .05); stone(-y1, -COURT[1], DEEP, s0 + .05)
    with east(x1): stone(y0, WY, DEEP, s0 + .05); 
    A = [OGIVE(u, AW, ASPRING, APEX, 14) for u in ARCHES]
    with front(ya):
        stone(a, b, ASPRING, s0 + .05, 0., [wider(h) for h in A])
        for h in A:
            ring(h, 0., ABAND, ATHICK); k = [q for q in h if q[1] > ASPRING + .001]; i = int(np.argmax([q[0] for q in k])); k = k[i:] + k[:i]; r = [(q[0] + (np.sign(sum(p[0] for p in h)/len(h) - q[0])*.05), -.16, q[1] - .04) for q in k]; c.rope([(r[0][0], -.16, ASPRING)] + r + [(r[-1][0], -.16, ASPRING)], .062, .26, 3, .34, .040, 3, tone=WHITE*.95)
    with at(0, ya + ATHICK, 2): g.sheet([(-b, ASPRING), (-a, ASPRING), (-a, PORCH[3] + .35), (-b, PORCH[3] + .35)], [[(-p, q) for p, q in h] for h in A], 0., tone=PLASTER)
    # the piers under the arches; the outer two stand against the corner piers
    E = [a - .05] + [q for u in ARCHES for q in (u - W, u + W)] + [b + .05]; Y = (ya, ya + ATHICK)
    for i, (p, q) in enumerate(zip(E[::2], E[1::2])): pier(p, q, *Y, FLOOR - .02, ASPRING, 1.10, sides='sn' + 'e'*(i < 3) + 'w'*(i > 0), rope=True, step=.032, foot=False); granite(p - (.10 if i else -.12), q + (.10 if i < 3 else -.12), ya - .10, ya + ATHICK + .06, PLINTH)
    granite(x0 - .06, a + .06, y0 - .13, WY + .30, PLINTH); granite(b - .06, x1 + .06, y0 - .13, WY + .30, PLINTH)
    porch(); storey(); stairs(); letters_()


def granite(x0, x1, y0, y1, top):
    """The red-brown foot: polished slabs with fine joints."""
    n = max(1, round((x1 - x0)/1.3)); Z = [DEEP, .62, 1.62, top]; box(x0 + .012, x1 - .012, -y1 + .012, -y0 - .012, DEEP, top - .012, mat='HeroStep', tone=GRANITE*.55, bevel=0)
    for z0, z1 in zip(Z[:-1], Z[1:]):
        X = np.linspace(x0, x1, n + 1) if n > 1 else [x0, x1]
        for p, q in zip(X[:-1], X[1:]): box(p + .002, q - .002, -y1, -y0, z0 + .002, z1 - .002, mat='HeroStep', tone=GRANITE*dice.uniform(.85, 1.15), bevel=.008)


def porch():
    """The hall behind the three arches: the portal in the middle, windows in two storeys, a pointed window under each vault."""
    x0, x1, y, top = PORCH; ya = MY0 + BACK + ATHICK; H = []; P.deck(oblong(PX0, PX1, FOOT_Y + (STEPS - 1)*TREAD + .5, y + .75), FLOOR, STAIRS*1.05, 'HeroStep'); P.deck(oblong(PX0, PX1, ya - .25, y + .25), top, CLAY, up=False)
    with east(x0): stone(ya - .05, y + .02, FLOOR - .05, top + .35)
    with west(x1): stone(-y - .02, -ya + .05, FLOOR - .05, top + .35)
    for q0, q1 in ((PX0, x0 + .02), (x1 - .02, PX1)): box(q0, q1, -ya - .04, -ya + .06, FLOOR - .02, top, tone=m.tones(1)[0], bevel=0)
    with front(y):
        for i, u in enumerate(ARCHES):
            for e in (-1, 0, 1):                                    # the main storey: three tall windows with small columns between them
                h = rect(u + e*1.48, 1.18, 8.02, 11.86); window(h, -.22, (.5,) if e else (.5,), (.40,), .07, .055, brown(), BLINDS[:8] + BLINDS[:8] + DARK[:4]); H.append(wider(h)); around(h, [(0, -.30), (0, .012), (.03, .012), (.03, 0)], 0., skip_foot=False, tone=trim(1)[0]*.95)
            for e in (-1.5, -.5, .5, 1.5): m.column([u + e*1.48], [.10], 8.0, 11.72, .105) if abs(e) < 1 else box(u + e*1.48 - .13, u + e*1.48 + .13, -.02, .12, 8.0, 11.72, tone=trim(1)[0], bevel=.02)
            box(u - 2.45, u + 2.45, -.02, .20, 11.70, 11.98, tone=trim(1)[0], bevel=.03); box(u - 2.55, u + 2.55, -.02, .26, 11.97, 12.10, tone=trim(1)[0], bevel=.03)
            q = fan(u, 4.75, 13.25, 16.10, -.24, 2, DARK); around(q, [(0, -.32), (0, .03), (.10, .03), (.12, .07), (.20, .07), (.22, 0)], 0., skip_foot=False, tone=trim(1)[0]); H.append(wider(q))
            for e in (-.79, .79): box(u + e - .07, u + e + .07, -.20, -.04, 13.26, 15.85 - .0, mat='HeroWood', tone=PLASTER*.6, bevel=.01)
            box(u - 2.75, u + 2.75, -.02, .16, 13.02, 13.24, tone=trim(1)[0], bevel=.03)
            k = [tuple(q) for q in c.gothic(u, 5.75, 13.2, 13.5, 3.35, 14) if q[1] > 13.21]; o = int(np.argmax([q[0] for q in k])); k = k[o:] + k[:o]; c.rope([(p, .05, q) for p, q in k], .055, .26, 3, .34, .045, 3, tone=trim(1)[0]); c.edge(k, [(.09, -.01), (.09, .06), (.16, .05), (.16, -.01)], 0., tone=trim(1)[0], shut=False, ends=True)
            if i == 1:
                h = rect(u, 2.90, FLOOR, 6.80); H.append(wider(h)); around(h, [(0, -.62), (0, .12), (.20, .12), (.24, .20), (.60, .20), (.64, .28), (.90, .28), (.90, 0)], 0., 'HeroStep', tone=GRANITE*1.05, stone=9); box(u - 2.45, u + 2.45, -.02, .40, 7.68, 7.82, mat='HeroStep', tone=GRANITE, bevel=.02); door(u, 2.90, FLOOR, 6.80, -.52)
            else:
                for e in (-1, 0, 1): h = rect(u + e*1.22, .90, 3.40, 6.55); H.append(wider(h)); around(h, [(0, -.28), (0, .012), (.03, .012), (.03, 0)], 0., skip_foot=False, tone=trim(1)[0]*.95); window(h, -.22, (), (.74,), .07, .05, brown(), DARK)
                for e in (-1.5, -.5, .5, 1.5): box(u + e*1.22 - .13, u + e*1.22 + .13, -.02, .07, 3.38, 6.42, tone=trim(1)[0], bevel=.02); box(u + e*1.22 - .17, u + e*1.22 + .17, -.02, .11, 6.40, 6.60, tone=trim(1)[0], bevel=.03)
                box(u - 2.15, u + 2.15, -.02, .16, 3.20, 3.39, tone=trim(1)[0], bevel=.02); box(u - 2.10, u + 2.10, -.02, .13, 6.59, 6.80, tone=trim(1)[0], bevel=.03)
            box(u - 2.62, u + 2.62, -.02, .62, 7.80, 8.00, tone=trim(1)[0], bevel=.03); c.arcade(u - 2.55, u + 2.55, 7.99, 9.02, 15, .56, .17, .048)
            for s in (-1, 1): box(u + s*2.60 - .10, u + s*2.60 + .10, -.02, .58, 7.99, 9.05, tone=trim(1)[0], bevel=.015)
        stone(x0, x1, FLOOR - .05, top + .35, 0., H)
        for a in ((x0, x0 + .75), (18.02, 19.12), (25.38, 26.48), (x1 - .75, x1)): stone(*a, FLOOR - .05, 12.35, .34); [g.cheek(q, 0., .34, FLOOR - .05, 12.35, s) for q, s in ((a[0], -1), (a[1], 1))]; box(a[0] - .05, a[1] + .05, -.02, .39, 12.33, 13.18, tone=WHITE*.62, bevel=0); lattice(a[0] - .05, a[1] + .05, 12.40, 13.10, .39, .028, .035, WHITE*.8); box(a[0] - .14, a[1] + .14, -.02, .50, 13.16, 13.42, tone=WHITE*.85, bevel=.04)


def door(u, w, z0, z1, d):
    """Dark carved wood with glass, a round light over the leaves."""
    t = BROWN*.42; zt = z0 + 2.75; window(rect(u, w, z0, z1), d, (.31, .69), ((zt - z0)/(z1 - z0), .80), .11, .10, t, DARK, foot=False); f = d + .01
    for s in (-1, 1):
        for a, b in ((.10, .52), (.60, 1.35)): box(u + s*(a + b)/2 - (b - a)/2 + .03, u + s*(a + b)/2 + (b - a)/2 - .03, f - .10, f + .03, z0 + .02, z0 + 1.02, mat='HeroWood', tone=t, bevel=.02); box(u + s*(a + b)/2 - (b - a)/2 + .10, u + s*(a + b)/2 + (b - a)/2 - .10, f + .02, f + .05, z0 + .16, z0 + .88, mat='HeroWood', tone=t*1.2, bevel=.015)
        m.tube([(u + s*.09, f + .08, z0 + .95), (u + s*.09, f + .08, z0 + 1.55)], .017, 7, 'HeroGold', GOLD*.7)
    c.edge(c.arc((u, zt + .10), .50, 0, 180, 18), [(-.05, -.03), (-.05, .03), (.05, .03), (.05, -.03)], f, 'HeroWood', t, shut=False, ends=True); box(u - w/2, u + w/2, f - .06, f + .06, zt - .09, zt + .10, mat='HeroWood', tone=t, bevel=.02)


def stairs():
    """Fourteen steps whose ends run out to both sides in a soft curve."""
    n = STEPS; (a0, a1), (b0, b1) = STAIR
    for i in range(n):
        q = (i/(n - 1)); w = 1 - (1 - q)**1.35; x0, x1 = a0 + (a1 - a0)*w, b0 + (b1 - b0)*w; y = FOOT_Y + TREAD*i; z = RISE*(i + 1); yb = MY0 - .10 if i < n - 1 else FOOT_Y + (n - 1)*TREAD + .5
        r = .30; L = [(x0, yb), (x0, y + r)] + [(x0 + r - r*cos(t), y + r - r*sin(t)) for t in np.linspace(.3, pi/2, 5)] + [(x1 - r + r*sin(t), y + r - r*cos(t)) for t in np.linspace(0, pi/2 - .3, 5)] + [(x1, y + r), (x1, yb)]
        zb = z - RISE - .02 if i else DEEP; t = STAIRS*dice.uniform(.9, 1.1); P.skin(L, [(-.03, zb, t*.55), (-.03, z - .045, t*.55), (0, z - .040, t), (0, z - .008, t*1.12), (-.008, z, t*1.2)], mat='HeroStep', step=1.5, smooth=.8)
        I = c.inset(c.closed(L), -.008); y2 = min(yb, y + TREAD + .06) if i < n - 1 else yb; X = np.linspace(x0 + .3, x1 - .3, 23)
        P.deck([tuple(p) for p in I], z, t*1.12, 'HeroStep')


def storey():
    """The upper storey: twelve small pointed windows between the corner piers, a frieze of stalactites, the cornice, the roof."""
    x0, x1, y0, y1 = MX0, MX1, MY0, MY1; a, b = PX0, PX1; s0, s1 = STRING; u = UP; top = CORN + .30; ya = y0 + BACK
    path = [(x0, y0), (a, y0), (a, ya), (b, ya), (b, y0), (x1, y0), (x1, y1), (x0, y1)]; ledge(path, [(0, s0), (.04, s0 + .02), (.06, s0 + .16), (.10, s0 + .19), (.16, s0 + .27), (.22, s0 + .32), (.22, s0 + .46), (.18, s1 - .04), (-u - .02, s1 + .02)], closed=True)
    X0, X1, Y0, Y1, YA = x0 + u, x1 - u, y0 + u, y1 - u, ya + u; z = s1 - .06
    def single(q, tip=21.95): h = UPPER(q, .92, 19.72, tip - .68, tip); around(h, [(-.0, -.30), (0, .0), (.02, .03), (.14, .03), (.16, .055), (.25, .055), (.27, 0)], 0., skip_foot=False, tone=trim(1)[0]*(.95, .92, .86)); window(h, -.22, (.5,), (.62,), .06, .05, brown(), DAY); return wider(h)
    with front(Y0):
        for p, q, w in ((X0, a, SINGLE[0]), (b, X1, SINGLE[1])): stone(p, q, z, top, 0., [single(w)])
    with east(a): stone(Y0, YA + .02, z, top)
    with west(b): stone(-YA - .02, -Y0, z, top)
    F0, F1 = 22.28, CORN - .08
    with front(YA):
        H = []
        for i, q in enumerate(GALLERY):
            w = UPPER(q, 1.02, 19.56, 21.06, 21.74); h = wider(w, .17); H.append(wider(h, .010)); t = trim(1)[0]; around(w, [(0, -.42), (0, -.24), (.06, -.22), (.12, -.13), (.20, -.12)], 0., skip_foot=False, tone=t); around(h, [(0, -.16), (0, .02), (.03, .035), (.10, .035), (.12, 0)], 0., skip_foot=False, tone=WHITE*.97); window(w, -.36, (.5,), (.60,), .06, .05, brown(), BLINDS[:6] + CURTAINS[:2] + DARK[:8])
            if i == 4: cool(q + .1, -.05, 19.48)
        for q in [GALLERY[0] - .895] + [p + .895 for p in GALLERY]:
            box(q - .10, q + .10, -.02, .085, s1 - .03, 21.02, tone=trim(1)[0], bevel=.02); box(q - .15, q + .15, -.02, .12, 20.98, 21.10, tone=WHITE*.95, bevel=.02); box(q - .13, q + .13, -.02, .10, 21.09, 21.20, tone=WHITE*.95, bevel=.02); box(q - .14, q + .14, -.02, .11, s1 - .03, s1 + .13, tone=trim(1)[0], bevel=.02)
        stone(a, b, z, top, 0., H)
        n = 44; U = np.linspace(a, b, n + 1); hh = (F1 - F0)/3; D = np.linspace(.03, BACK - .02, 4); mid = (U[:-1] + U[1:])/2; V = np.concatenate([[a], mid, [b]]); T = []
        for r in range(3): L = V if r % 2 else U; T.append((np.stack([L, np.full(len(L), D[r])], 1), np.stack([L, np.full(len(L), D[r + 1])], 1), F0 + r*hh, F0 + (r + 1)*hh))
        fs.stalactite(T, fine=(3, 4), tone=trim(1)[0]*.97, hollow=.18); c.edge([(a, F0 - .06), (b, F0 - .06)], [(-.07, -.01), (-.07, .05), (.0, .075), (.05, .05), (.05, -.01)], 0., tone=trim(1)[0], shut=False); under([(a, b)], -.02, BACK + .02, CORN - .101, False)
    with east(X1): stone(Y0, Y1, WCORN - .3, top, 0., [single(q) for q in (-27.55, -18.4, -15.0)]); cool(-26.6, .12, 20.4)
    with west(X0): stone(-Y1, -Y0, WCORN - .3, top, 0., [single(q) for q in (27.55, 18.4, 15.0)])
    with back(Y1): stone(-X1, -X0, WCORN - .3, top, 0., [single(-q) for q in np.linspace(x0 + 3.5, x1 - 3.5, 8)], plain=True)
    q = oblong(X0, X1, Y0, Y1); k = CORN; ledge(q, [(0, k - .10), (.03, k - .09), (.05, k), (.10, k + .03), (.10, k + .13), (.16, k + .17), (.24, k + .30), (.30, k + .36), (.34, k + .42), (.50, k + .46), (.50, LIP - .03), (.48, LIP), (.15, LIP + .05), (.15, ROOF - .10), (.20, ROOF - .08), (.20, ROOF - .02), (.18, ROOF)], closed=True); fret(q + q[:1], k + .08, .115)
    hotel.flat_roof(P.cut(q, .181), ROOF - .5, ROOF, LEAD, LEAD, .45, 'HeroRoof'); hip(X0, X1, Y0, Y1, ROOF - .30, 2.7, (.35,)*4); mid = (Y0 + Y1)/2
    dormer(X1 - 5.5, mid, ROOF + .75, 'e'); dormer(X0 + 5.5, mid, ROOF + .75, 'w'); dormer(22.3, Y1 - 4.2, ROOF + .75, 'n')
    pipe2(X1, Y0 + 5.4); [box(p, p + .5, -mid - .3, -mid + .3, ROOF - .2, ROOF + 2.9, tone=m.tones(1)[0], bevel=.02) for p in (14., 30.)]


def pipe2(x, y):
    with east(x): m.tube([(y, .10, WLIP + .4), (y, .10, CORN - .35)], .062, 9, 'HeroPaint', PIPE); m.turned(y, .14, [(.07, CORN - .37), (.19, CORN - .14), (.19, CORN - .02), (.02, CORN - .02)], 4, True, 'HeroPaint', tone=PIPE)


GOLD = lin('cf9a45')
GLYPH = {'M': (1.0, [[(0, 0), (0, 1), (.27, 1), (.5, .45), (.73, 1), (1, 1), (1, 0), (.77, 0), (.77, .68), (.58, .2), (.42, .2), (.23, .68), (.23, 0)]]), 'I': (.24, [[(0, 0), (0, 1), (.24, 1), (.24, 0)], [(.02, 1.09), (.02, 1.27), (.22, 1.27), (.22, 1.09)]]), 'L': (.70, [[(0, 0), (0, 1), (.24, 1), (.24, .2), (.7, .2), (.7, 0)]]),
         'K': (.92, [[(0, 0), (0, 1), (.24, 1), (.24, .60), (.60, 1), (.90, 1), (.50, .56), (.92, 0), (.62, 0), (.34, .40), (.24, .30), (.24, 0)]]), 'T': (.86, [[(.31, 0), (.31, .8), (0, .8), (0, 1), (.86, 1), (.86, .8), (.55, .8), (.55, 0)]]), 'N': (.90, [[(0, 0), (0, 1), (.25, 1), (.67, .36), (.67, 1), (.90, 1), (.90, 0), (.65, 0), (.23, .64), (.23, 0)]]),
         'X': (.98, [[(0, 0), (.35, .51), (.03, 1), (.31, 1), (.49, .70), (.67, 1), (.95, 1), (.63, .51), (.98, 0), (.70, 0), (.49, .32), (.28, 0)]]), 'A': (1.0, [[(0, 0), (.38, 1), (.62, 1), (1, 0), (.75, 0), (.68, .2), (.32, .2), (.25, 0)], [(.38, .37), (.62, .37), (.5, .72)]]), 'B': (.86, [[(0, 0), (0, 1), (.58, 1), (.74, .95), (.80, .82), (.80, .68), (.70, .55), (.82, .44), (.86, .30), (.82, .10), (.66, 0)], [(.24, .18), (.56, .18), (.62, .24), (.62, .34), (.56, .41), (.24, .41)], [(.24, .60), (.52, .60), (.57, .66), (.57, .77), (.52, .82), (.24, .82)]])}
def letters_():
    """The name over the arches, as it stands on the house: it is a public library, no shop."""
    with front(MY0 + BACK):
        for word, x0, x1 in (('MILLI', 18.30, 20.45), ('KITABXANA', 21.75, 26.45)):
            gap = .20; w = sum(GLYPH[q][0] for q in word) + gap*(len(word) - 1); k = (x1 - x0)/w; x = x0
            for q in word:
                a, S = GLYPH[q]; hh = .50; Q = [[(x + p*k, 17.80 + r*hh) for p, r in s] for s in S]; holes = Q[1:] if q in 'AB' else []
                for s in ([Q[0]] if q in 'AB' else Q): c.plate(s, holes, .03, .11, .008, 'HeroGold', GOLD, back=True)
                x += (a + gap)*k


PARTS = {'middle': middle, 'left': left, 'right': right, 'rear': rear, 'tops': tops}
def build(parts=None):
    for k in parts or PARTS: PARTS[k]()


def hull():
    """What cars bump into: solid houses, the porch open between its piers, a slope for the stairs."""
    B = m.hull_box; o = .47; T = WROOF
    B(END[0], MX0 + .5, WY, COURT[1], DEEP, T); B(END[0], END[1], END[2], WY + .5, DEEP, T); B(MX1 - .5, RX1, WY, RY0, DEEP, T); B(MX1 - .5, RX1, RY1, YBACK, DEEP, T); B(BX0, MX1, BY0, BY1, DEEP, T); B(OUT[0], OUT[1], BY1 - .5, OUT[2], DEEP, T); B(MX0, MX1, MY1 - .5, BY0 + .5, DEEP, T)
    B(MX0, MX1, PORCH[2], MY1, DEEP, ROOF); B(MX0, MX1, MY0, PORCH[2] + .5, ASPRING, ROOF); y = MY0 + BACK; E = [PX0] + [q for u in ARCHES for q in (u - AW/2, u + AW/2)] + [PX1]
    B(MX0 - .06, E[1], MY0 - .13, PORCH[2] + .5, DEEP, ASPRING + .5); B(E[-2], MX1 + .06, MY0 - .13, PORCH[2] + .5, DEEP, ASPRING + .5)
    for a, b in zip(E[2:-2:2], E[3:-2:2]): B(a - .1, b + .1, y - .1, y + ATHICK, DEEP, ASPRING + .5)
    B(PX0, PX1, MY0 - .3, PORCH[2] + .5, DEEP, FLOOR); (a0, a1), (b0, b1) = STAIR; ys = FOOT_Y + (STEPS - 1)*TREAD
    m.hull_prism([(a0, FOOT_Y), (b0, FOOT_Y), (b1 + 1., ys), (a1 - 1., ys)], DEEP, [RISE, RISE, FLOOR, FLOOR]); m.hull_prism([(a1 - 1., ys), (b1 + 1., ys), (b1 + 1., MY0 - .1), (a1 - 1., MY0 - .1)], DEEP, FLOOR)
