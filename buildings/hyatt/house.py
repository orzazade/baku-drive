"""The three houses, the terrace, the entrance roof and the low wing at the pool. Axes and numbers in shape.py."""
import numpy as np
from math import sin, cos, pi, tau, radians
import mason as m, painted as P, carve as c, bodies, hotel as h
from hotel import front, bands, window, french, quad, box, rect
from shape import *

dice = np.random.default_rng(1033); bodies.SIZE['HeroStone'] = m.TILE
CREAM, PALE = np.array([.600, .490, .315]), np.array([.625, .535, .420])            # A: fields and bands
SAND, ROSE = np.array([.595, .455, .245]), np.array([.625, .515, .385])             # B and C: walls, and the pale stepped field on them
GOLD, GOLDB = np.array([.420, .285, .125]), np.array([.390, .260, .100])            # frames round the windows of A, of B
WHITE, TEAL, IRON, STEEL, OAK = (.70, .69, .65), (.020, .070, .060), (.016, .016, .018), (.40, .41, .42), (.50, .39, .20)
SLATE, GRAVEL, DECK, TILE, NAVY = np.array([.055, .058, .065]), (.33, .325, .31), (.50, .46, .41), (.52, .185, .085), (.020, .024, .034)
ROOMS, CLEAR, NIGHT, HALL = list(range(0, 16)), [16, 17, 18, 20, 21], [22, 23], list(range(24, 32))
IN = .55                                                                              # the pale strip along each corner


# --- cells -------------------------------------------------------------------------------------------------------------------------------------------
def aw(u, z): return window(u, 2.06, z - .67, z + .67, GOLD, WHITE, ROOMS, (.52,), (), .21, .20, .05, .07, .07)
def ad(u, z): return french(u, 1.66, z - 1.47, z + .56, GOLD, WHITE, ROOMS, PALE, IRON, .21, over=.62, out=.74, cols=(.5,), bar=.09, edge=.07)
def bw(u, z, w=1.34): return window(u, w, z - 1.0, z + 1.0, GOLDB, TEAL, ROOMS + CLEAR, (), (), .20, .16, .05, .05, .075)
def bd(u, z, balcony=True, w=1.95):
    k = dict(cols=(.5,), bar=.10, edge=.08)
    return french(u, w, z - 1.50, z + 1.15, GOLDB, TEAL, ROOMS + CLEAR, GOLDB*1.15, IRON, .20, over=.68, out=.80, **k) if balcony else window(u, w, z - 1.50, z + 1.15, GOLDB, TEAL, ROOMS, (.5,), (), .20, .20, .05, .10, .08)


def a_rows(z0, z1, field, band):
    """The painted bands of A between two heights: a field round each row of windows, pale between them."""
    cuts, tones = [z0], []
    for i, z in enumerate(AZ):
        a, b = z - 1.50, z + (1.53 if i == 7 else .66); a = a if i < 7 else 27.02
        if b <= z0 or a >= z1: continue
        if a > cuts[-1] + .01: cuts.append(a); tones.append(band)
        cuts.append(min(b, z1)); tones.append(field)
    if z1 > cuts[-1] + .01: cuts.append(z1); tones.append(band)
    return bands(cuts, tones)


# --- A -------------------------------------------------------------------------------------------------------------------------------------------------
def a_front(garden):
    """One of the two long fronts. garden: the one to the garden, else the one to the street."""
    s = 1 if garden else -1; y = AY1 if garden else AY0; yi = y - s*A_DEEP; yg = AG1 if garden else AG0
    X = (AX1, AX0) if garden else (AX0, AX1); I = A_IN[::-1] if garden else A_IN; go = np.sign(X[1] - X[0])
    def piece(x0, x1, y_, z0, z1, cells, plain=False):
        """cells: (x, storey, kind)."""
        f = PALE if plain else CREAM; make = [(aw if k == 'W' else ad)(abs(x - x0), AZ[r]) for x, r, k in cells]; front((x0, y_), (x1, y_), a_rows(z0, z1, f, PALE), make + extra.pop((x0, z0), []))
    extra = {}; kinds = {i: ('D' if i in ((3, 10, 6, 7) if garden else (3, 5, 8, 10)) else 'W') for i in range(1, 13)}
    # the two upper storeys, over the whole length
    x0, x1 = X[0] + go*IN, X[1] - go*IN; b0, b1, z0, z1 = BAY; cols = [(AC[i - 1], i) for i in range(1, 13) if i not in (6, 7)]
    extra[(x0, A_STEP)] = [bay(abs((b0 + b1)/2 - x0), b1 - b0, z0, z1)]
    piece(X[0], x0, y, A_STEP, A_WALL, [], True); piece(x1, X[1], y, A_STEP, A_WALL, [], True); piece(x0, x1, y, A_STEP, A_WALL, [(x, r, 'D' if i in ((3, 10) if garden else (3, 5, 8, 10)) else 'W') for x, i in cols for r in (6, 7)])
    # six storeys below: the outer strips stand forward, the middle is set back
    piece(X[0], x0, y, A_FOOT, A_STEP, [], True); piece(x1, X[1], y, A_FOOT, A_STEP, [], True)
    e0, e1 = (0, 11) if garden else (11, 0)
    piece(x0, I[0], y, A_FOOT, A_STEP, [(AC[e0], r, 'W') for r in range(6)]); piece(I[1], x1, y, A_FOOT, A_STEP, [(AC[e1], r, 'W') for r in range(6)])
    for x, a, b in ((I[0], y, yi), (I[1], yi, y)): front((x, a), (x, b), a_rows(A_FOOT, A_STEP, CREAM, PALE))
    inner = [i for i in range(2, 12) if garden or i not in (6, 7)]
    if garden: piece(I[0], I[1], yi, A_FOOT, A_STEP, [(AC[i - 1], r, kinds[i]) for i in inner for r in range(6)])
    else:                                                                               # on the street the middle bulges out in every storey
        g0, g1 = 51.5, 60.9; piece(I[0], g0, yi, A_FOOT, A_STEP, [(AC[i - 1], r, kinds[i]) for i in inner if i > 7 for r in range(6)]); piece(g1, I[1], yi, A_FOOT, A_STEP, [(AC[i - 1], r, kinds[i]) for i in inner if i < 6 for r in range(6)]); piece(g0, g1, yi, A_FOOT, A_STEP, []); scoops(g0, g1, yi)
    lo, hi = sorted((y, yi)); quad([(A_IN[0], lo, A_STEP), (A_IN[1], lo, A_STEP), (A_IN[1], hi, A_STEP), (A_IN[0], hi, A_STEP)], (0, 0, -1), 'HeroStone', CREAM*.95)
    for a, b, q in ((AX0, A_IN[0], y), (*A_IN, yi), (A_IN[1], AX1, y)): lo, hi = sorted((q, yg)); quad([(a, lo, A_FOOT), (b, lo, A_FOOT), (b, hi, A_FOOT), (a, hi, A_FOOT)], (0, 0, -1), 'HeroStone', PALE*.95)
    with P.side((X[0], yi), (X[1], yi)):                                               # brackets under the upper storeys, between the columns
        for x in (73.94, 69.62, 65.16, 60.69, 56.2, 51.65, 47.2, 42.85, 38.49):
            if not garden and 51.6 < x < 60.6: continue
            u = abs(x - X[0]); h.side_view([(-.02, A_STEP - .02), (-.02, A_STEP - 1.02), (.20, A_STEP - 1.02), (.20, A_STEP - 1.42), (.36, A_STEP - 1.42), (.36, A_STEP - 1.02), (A_DEEP - .03, A_STEP - .98), (A_DEEP - .03, A_STEP - .02)], u - .16, u + .16, CREAM*1.02)
    if garden:
        u = abs(MID - X[0])
        with P.side((X[0], y), (X[1], y)): arc_balcony(u, 9.4, 23.98, 1.15, PALE, IRON)


def bay(u, w, z0, z1):
    """The window of two storeys, a fine white grid."""
    n = 6; return window(u, w, z0, z1, GOLD, WHITE, [19], tuple(i/n for i in range(1, n)), tuple(i/6 for i in range(1, 6)), .24, .22, .06, .05, .08)


def scoops(x0, x1, y):
    """The middle of the street front: in each storey the wall swells out downwards and ends in a curved edge that throws a shadow."""
    n, k = 28, 8; t = np.linspace(-1, 1, n + 1); x = (x0 + x1)/2 + t*(x1 - x0)/2; bow = np.sqrt(np.maximum(1.75**2 - (t*1.35)**2, 0)) - np.sqrt(1.75**2 - 1.35**2); bow = np.maximum(bow/bow.max(), 0)
    for i in range(6):
        a, b = AZ[i] + .95, min(AZ[i] + 4.0, A_STEP - .02); s = np.linspace(0, 1, k + 1); out = A_DEEP*.86*(1 - s)**1.5; Y = y - .004 - out[:, None]*bow[None]; X_, Z_ = np.broadcast_to(x, Y.shape), np.broadcast_to((a + (b - a)*s)[:, None], Y.shape); G = np.stack([X_, Y, Z_], 2)
        du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2)[..., None]; N = np.where(N[..., 1:2] > 0, -N, N); tone = np.where(((Z_ > AZ[i] + 1.68))[..., None], CREAM, PALE)
        h.world('HeroStone', G.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(n + 1, k + 1), tone.reshape(-1, 3)); q = G[0]; back = q.copy(); back[:, 1] = y; h.world('HeroStone', np.concatenate([q, back]), (0, 0, -1), m.grid_faces(n + 1, 2), CREAM*.9)


def arc_balcony(u, w, z, out, tone, iron, high=1.0, thick=.30, n=20, rail=True, start=0.):
    """A flat curved slab on a wall and its rail. start: how far before the wall its straight part ends."""
    r = ((w/2)**2 + out**2)/(2*out); a = np.arcsin(w/2/r); t = np.linspace(-a, a, n + 1); L = np.stack([u + r*np.sin(t), start + r*np.cos(t) - (r - out)], 1); S = [(L[0, 0], start - .06)] + [tuple(q) for q in L] + [(L[-1, 0], start - .06)]
    d = np.array(S); e = c.inset(c.closed(d), -.10)
    for lo, hi, q, f in ((z - thick + .10, z, d, 1.), ): V, F = c.fill([c.closed(q)]); m.put('HeroStone', np.stack([V[:, 0], V[:, 1], np.full(len(V), hi)], 1), np.tile([0, 0, 1.], (len(V), 1)), F, V/m.TILE, tone*.78)
    m.moulding([tuple(q) for q in L[::-1]], [(-.12, z - thick), (0., z - thick + .10), (0., z - .10), (.03, z - .09), (.03, z), (-.02, z)], caps=False, stone=9., tint=1.) if False else None
    ring = np.array(S[1:-1]); V, F = c.fill([c.closed(d)]); m.put('HeroStone', np.stack([V[:, 0], V[:, 1], np.full(len(V), z - thick)], 1), np.tile([0, 0, -1.], (len(V), 1)), F, V/m.TILE, tone*.95)
    E = np.concatenate([[d[0]], ring, [d[-1]]]); t_ = np.gradient(E, axis=0); nn = np.stack([-t_[:, 1], t_[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; V = np.concatenate([np.column_stack([E, np.full(len(E), q)]) for q in (z - thick, z)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    m.put('HeroStone', V, np.tile(np.column_stack([nn, 0*s]), (2, 1)), m.grid_faces(len(E), 2), np.column_stack([np.tile(s, 2), V[:, 2]])/m.TILE, tone)
    if rail: q = c.inset(c.closed(d), -.07)[:]; k = L[1:-1] - .07*np.stack([np.sin(t[1:-1]), np.cos(t[1:-1])], 1); h.bellied([(k[0, 0], start), *map(tuple, k), (k[-1, 0], start)], z, high, iron, soft=True)


def a_end(south):
    """The end walls of A: fields between pale bands, no window."""
    x, a, b = (AX1, AY0, AY1) if south else (AX0, AY1, AY0); s = np.sign(b - a); cut = [a, a + s*IN, b - s*IN, b]
    for z0, z1 in ((A_FOOT, A_STEP), (A_STEP, A_WALL)):
        for i in range(3): front((x, cut[i]), (x, cut[i + 1]), a_rows(z0, z1, CREAM if i == 1 else PALE, PALE))
    with P.side((x, a), (x, b)):                                                       # each field is framed once more by a thin line
        L = b - a if s > 0 else a - b; lim = (abs(SHAFT[2] - a) - .12, abs(SHAFT[3] - a) + .12) if south else (L/2 - .02, L/2 + .02)
        for i, z in enumerate(AZ):
            lo, hi = (z - 1.50 if i < 7 else 27.02), z + (1.53 if i == 7 else .66)
            for u0, u1 in ((IN + .45, lim[0] - .9), (lim[1] + .9, L - IN - .45)):
                for q in (u0, u1): m.box(q - .007, q + .007, -.03, .004, lo + .02, hi - .02, tone=CREAM*.55, bevel=0)
    lo, hi = sorted((x, x - .5 if south else x + .5)); quad([(lo, AG0, A_FOOT), (hi, AG0, A_FOOT), (hi, AG1, A_FOOT), (lo, AG1, A_FOOT)], (0, 0, -1), 'HeroStone', PALE*.95)


CORN = lambda z, t: [(0., z, t), (.10, z + .02, t), (.10, z + .17, t*.8), (.055, z + .19, t*.6), (.055, z + .23, t), (.21, z + .25, t), (.21, z + .40, t*.8), (.165, z + .42, t*.6), (.165, z + .46, t), (.32, z + .48, t), (.32, z + .64, t*.85), (.27, z + .67, t), (.27, z + 1.10, t), (.36, z + 1.13, t), (.46, z + 1.24, t), (.50, z + 1.30, t), (.50, z + 1.53, t*.9), (.48, z + 1.55, t)]
def crown(shape, z, tone, roof, high=1.55, floor=.75):
    """The cornice round a flat roof."""
    f = high/1.55; P.skin(c.closed(shape), [(o, z + (q - z)*f, t) for o, q, t in CORN(z, tone)], closed=True, step=2.); h.flat_roof(P.cut(shape, .48), z + high - floor, z + high, tone, roof, .30)


def oblong(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def posts(xs, ys, z0, z1, tone):
    """A thin post inside each corner: where the joints of two walls meet, one would look through the corner. xs, ys: (place, way inwards)."""
    for x, i in xs:
        for y, j in ys: box(*sorted((x + i*.014, x + i*.06)), *sorted((y + j*.014, y + j*.06)), z0, z1, tone*.6)


def a_house():
    posts([(AX0, 1), (AX1, -1)], [(AY0, 1), (AY1, -1)], A_FOOT + .05, A_WALL + .3, PALE); posts([(A_IN[0], -1), (A_IN[1], 1)], [(AY0, 1), (AY1, -1)], A_FOOT + .05, A_STEP + .1, PALE); posts([(A_IN[0], -1), (A_IN[1], 1)], [(AY0 + A_DEEP, 1), (AY1 - A_DEEP, -1)], A_FOOT + .05, A_STEP - .05, PALE)
    for g in (True, False): a_front(g)
    a_end(True); a_end(False); crown(oblong(AX0, AX1, AY0, AY1), A_WALL, PALE, GRAVEL)
    # the little tower with its arch, on both long sides alike; where a name stood, there is a clock as on the older photographs
    x0, x1, y0, y1, zc, zt, tip = TOWER; q = oblong(x0, x1, y0, y1); G = GOLD*np.array([1.05, 1.1, 1.2]); P.skin(q, [(0, 31.2, PALE), (0, zc, PALE)], closed=True); crown(q, zc, PALE, GRAVEL, zt - zc, .4)
    for a, b in (((x1, y1), (x0, y1)), ((x0, y0), (x1, y0))):
        with P.side(a, b):
            w = x1 - x0; m.box(.38, w - .38, -.02, .035, 32.4, zc - .10, tone=G, bevel=0); clock(w/2, 34.15, 1.18)
            r = 4.4; a_ = radians(52); t = np.linspace(-a_, a_, 61); top = [(w/2 + r*sin(v), tip - r + r*cos(v)) for v in t]; m.solid([(top[0][0], zt - .06), (top[-1][0], zt - .06)] + [p for p in top[::-1] if p[1] > zt - .05], -.55, .40, tone=PALE, bevel=0)
            m.around([(w/2 + (r - .30)*sin(v), tip - r + (r - .30)*cos(v)) for v in t[::-1] if tip - r + (r - .30)*cos(v) > zt - .34], [(0, .30), (0, .42), (.10, .42), (.12, .465), (.28, .465), (.28, .28)], 0., skip_foot=True, tone=PALE, stone=9.)
    # the shaft on the south wall and the lofts of the lifts
    s = SHAFT
    with P.side((s[1] - .6, s[2]), (s[1] - .6, s[3])): pass
    P.skin(oblong(AX1 - .3, s[1], s[2], s[3]), [(0, A_FOOT, PALE), (0, 31.2, PALE)], closed=True); quad([(AX1, s[2], A_FOOT), (s[1], s[2], A_FOOT), (s[1], s[3], A_FOOT), (AX1, s[3], A_FOOT)], (0, 0, -1), 'HeroStone', PALE*.9)
    P.skin(oblong(s[0], s[1], s[2], s[3]), [(0, 31.2, PALE), (0, s[4], PALE)], closed=True); crown(oblong(s[0], s[1], s[2], s[3]), s[4], PALE, GRAVEL, s[5] - s[4], .3)
    for X0, X1 in (LOFT[:2], (32.4, 44.5)): q = oblong(X0, X1, LOFT[2], LOFT[3]); P.skin(q, [(0, 31.2, CREAM), (0, LOFT[4], CREAM)], closed=True); crown(q, LOFT[4], PALE, GRAVEL, LOFT[5] - LOFT[4], .25)
    machines([(47, 3), (48.9, 3), (62.5, 0), (64.2, 0), (64.4, 6.5)], A_TOP - .75)
    # ground floor: ruled plaster to the street, smooth to the terrace
    rust = lambda z0: P.rust(z0, A_FOOT + .02, .41, PALE*.97, .020, .026) + [(0, A_FOOT + .02, PALE*.97)]
    B0, B1 = AX0 + .5, AX1 - .5; low = [(x, 1.9, .98, 2.42) for x in (36.3, 40.7, 45.1, 49.4)]; doors = [(63.55, 1.35), (72.15, 1.35)]
    cells = [window(x - B0, w, a, b, PALE*.9, WHITE, NIGHT + CLEAR, (.5,), (), .20, .16, .04, .06, .06) for x, w, a, b in low] + [window(x - B0, w, .01, 2.75, PALE*.95, OAK, HALL, (.18, .5, .82), (.2, .38, .56, .74, .88), .22, .22, .05, .05, .11, foot=True) for x, w in doors] + [window(MIDC - B0, 4.0, .01, 3.05, PALE*.95, (.05, .05, .05), HALL, (.12, .5, .88), (.76,), .10, .60, .03, .06, .08, foot=True)]
    front((B0, AG0), (B1, AG0), rust(FOOT), cells); front((B1, AG0), (B1, AG1), rust(LOW)); front((B0, AG1), (B0, AG0), rust(FOOT))
    with P.side((B0, AG0), (B1, AG0)):                                                # the drum of the revolving door
        u = MIDC - B0; t = np.linspace(-pi/2, pi/2, 17); r = 1.62
        for a, b in zip(t[:-1], t[1:]):
            q = [(u + r*sin(a), -.35 + r*cos(a)*.9), (u + r*sin(b), -.35 + r*cos(b)*.9)]; n = (sin((a + b)/2), cos((a + b)/2), 0); k = dice.choice(HALL); f = lambda z0, z1, mat, tone: m.put(mat, [(*q[0], z0), (*q[1], z0), (*q[1], z1), (*q[0], z1)], np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]], (np.array([(.03, .02), (.97, .02), (.97, .98), (.03, .98)]) + [k % 8, k//8])/[8, 4], tone)
            f(.12, 2.35, 'HeroPane', (.6,)*3); f(2.35, 2.85, 'HeroPaint', (.30, .24, .16)); f(-.3, .12, 'HeroPaint', (.20, .18, .15)); m.tube([(*q[0], .1), (*q[0], 2.4)], .022, 4, 'HeroPaint', (.16, .15, .13))
        V, F = c.fill([c.closed([(u + r*sin(a), -.35 + r*cos(a)*.9) for a in t])]); m.put('HeroPaint', np.column_stack([V, np.full(len(V), 2.85)]), np.tile([0, 0, 1.], (len(V), 1)), F, V, (.1, .1, .1))
    terrace(); canopy()
    for s_, y in ((1, AY0),):                                                          # floodlights on small arms, on the street
        for i in (0, 2, 3, 7, 8, 10):
            x = (AC[i] + AC[i + 1])/2
            for z in AZ[1:6:2]:
                yy = y + s_*(A_DEEP if A_IN[0] < x < A_IN[1] else 0); box(x - .13, x + .13, *sorted((yy - s_*.24, yy - s_*.12)), z - 1.78, z - 1.71, (.30, .30, .29), 'HeroPaint'); box(x - .02, x + .02, *sorted((yy - s_*.13, yy + s_*.05)), z - 1.77, z - 1.73, (.25, .25, .25), 'HeroPaint')


def clock(u, z, r):
    """A white face with hands in a gilded ring."""
    t = tau*np.arange(41)/40; ring = [(u + r*cos(a), z + r*sin(a)) for a in t[:-1]]; m.flat(ring, .045, 'HeroPaint', (.62, .61, .57)); m.around(ring, [(-.02, .03), (-.02, .075), (.04, .10), (.12, .10), (.14, .02)], 0., 'HeroPaint', False, (.22, .15, .05), 9.)
    for i in range(12): a = tau*i/12; l = .10 if i % 3 else .19; p = np.array([sin(a), cos(a)]); q = np.array([cos(a), -sin(a)])*.022; e = [(np.array([u, z]) + p*(r - .10) + q), (np.array([u, z]) + p*(r - .10) - q), (np.array([u, z]) + p*(r - .10 - l) - q), (np.array([u, z]) + p*(r - .10 - l) + q)]; m.flat([tuple(x) for x in e], .050, 'HeroPaint', (.02, .02, .02))
    for a, l, w in ((radians(305), .62, .045), (radians(60), .92, .03)): p = np.array([sin(a), cos(a)]); q = np.array([cos(a), -sin(a)])*w; o = np.array([u, z]); m.flat([tuple(x) for x in (o - p*.12 + q, o - p*.12 - q, o + p*l*r*.85 - q*.4, o + p*l*r*.85 + q*.4)], .055 + w*.1, 'HeroPaint', (.02, .02, .02))


def machines(spots, z):
    """Air machines on a roof."""
    for x, y in spots: w = dice.uniform(1.2, 1.6); box(x, x + w, y, y + 1.0, z + .12, z + 1.25, (.42, .42, .41), 'HeroPaint'); box(x + .1, x + w - .1, y + .1, y + .9, z - .02, z + .12, (.2, .2, .2), 'HeroPaint'); m.turned([x + w/2], [-(y + .5)], [(.36, z + 1.25), (.36, z + 1.33), (.30, z + 1.33), (.30, z + 1.28)], 14, False, 'HeroPaint', (.12, .12, .12))


# --- terrace ------------------------------------------------------------------------------------------------------------------------------------------
def lantern(u, z):
    """A wall lamp in an iron cage, in the axes of the wall."""
    m.tube([(u, -.02, z + .30), (u, .16, z + .36), (u, .17, z + .30)], .014, 5, 'HeroPaint', IRON)
    m.turned([u], [.17], [(.055, z - .18), (.085, z + .12)], 6, True, 'HeroGlow', (.62, .60, .52)); m.turned([u], [.17], [(.105, z + .12), (.105, z + .15), (.045, z + .26), (.012, z + .33)], 6, True, 'HeroPaint', IRON); m.turned([u], [.17], [(.02, z - .26), (.062, z - .20), (.062, z - .18)], 6, True, 'HeroPaint', IRON)


def terrace():
    x0, x1, ye, z = TERRACE; g = GARDENWALL; B0, B1 = AX0 + .5, AX1 - .5
    # the wall of the restaurant on the terrace, doors and wide windows between pale piers
    cells, X = [], [(80.35, 'd')] + [(x, 'd' if i in (2, 6, 9) else 'w') for i, x in enumerate(AC[1:11])] + [(32.3, 'd')]
    for x, k in X:
        u = B1 - x
        if k == 'd': cells.append(window(u, 2.25, z + .02, 3.05, GOLD, OAK, HALL, (.22, .5, .78), (.16, .30, .44, .58, .72, .86), .22, .22, .05, .05, .10, foot=True))
        else: cells.append(window(u, 2.45, z + .12, 3.05, GOLD, WHITE, HALL + ROOMS[:6], (.33, .67), (), .22, .22, .05, .05, .08))
    front((B1, AG1), (B0, AG1), [(0, LOW, CREAM), (0, A_FOOT + .02, CREAM)], cells)
    with P.side((B1, AG1), (B0, AG1)):
        for a, b in zip(AC[:-1], AC[1:]): u = B1 - (a + b)/2; m.box(u - .28, u + .28, -.03, .26, z - .02, A_FOOT, tone=PALE, bevel=.01); lantern(u + .75, 2.35)
    # its floor, the edge with four round balconies, the rail
    deck = [(x0, AG1 - .02), (x1, AG1 - .02), (x1, ye), (x0, ye)]; P.deck(deck, z, DECK, 'HeroStone', step=1.4); P.deck(deck, z - .52, PALE*.9, 'HeroStone', up=False); P.skin([(B1 - .05, AG1 - .02), (x1, AG1 - .02), (x1, ye), (x0, ye), (x0, AG1 - .02)], [(0, z - .52, PALE), (.02, z - .10, PALE*.9), (.06, z - .08, PALE), (.06, z - .002, PALE), (0, z, PALE)])
    with P.side((x1, ye), (x0, ye)):
        line = [0.]
        for x in ROUND: arc_balcony(x1 - x, 4.0, z + .004, 1.35, PALE, IRON, 1.0, .46, 18); line += [x1 - x - 2.0, x1 - x + 2.0]
        line.append(x1 - x0)
        for a, b in zip(line[::2], line[1::2]): h.bellied([(a + (.06 if a == 0 else 0), -.07), (b - (.06 if b == line[-1] else 0), -.07)], z, 1.0, IRON, posts=2.4)
        h.bellied([(.06, -(ye - AG1) + .1), (.06, -.07)], z, 1.0, IRON, posts=2.4); h.bellied([(x1 - x0 - .06, -.07), (x1 - x0 - .06, -(ye - AG1) + .1)], z, 1.0, IRON, posts=2.4)
        for x in (75.4, 66.6, 57.5, 46.0, 37.0): planter(x1 - x, .06 if min(abs(x - r) for r in ROUND) > 2 else 1.12, z + .72)
    # the storey under it, on the level of the garden
    zb, zt = GARDEN + .06, -1.18; G = [(80.4, 1.8, 'v'), (71.75, 1.55, 'd'), (67.6, 1.75, 'd'), (63.15, 1.95, 'd'), (49.55, 1.85, 'd'), (45.2, 1.75, 'd'), (40.8, 1.85, 'd'), (36.35, 1.6, 'd'), (32.1, 1.7, 'v')]
    cells = [window(x1 - .3 - x, w, zb, zt, GOLD, WHITE, ROOMS[:8] if k == 'd' else [22], (.5,) if k == 'd' else (), () if k == 'd' else (.55,), .24, .22, .05, .07, .09, foot=True) for x, w, k in G] + [window(x1 - .3 - 56.3, 8.4, zb, zt, GOLD, WHITE, [2, 6, 7], (.25, .5, .75), (), .24, .22, .05, .10, .09, foot=True)]
    front((x1 - .3, g), (BX1 + .8 + .01, g), [(0, LOW, SLATE), (0, GARDEN + .10, SLATE), (0, GARDEN + .102, CREAM), (0, z - .50, CREAM)], cells); front((x1 - .3, AG1 - .02), (x1 - .3, g), [(0, LOW, CREAM), (0, z - .50, CREAM)])
    P.skin([(BX1 + .81, g), (BX1 + .81, g - .3)], [(0, LOW, CREAM), (0, z - .50, CREAM)])
    with P.side((x1 - .3, g), (x0, g)):
        for x, w, k in G:
            if k == 'v':          # a white blind above a plastered panel
                u = x1 - .3 - x
                for i in range(11): h.side_view([(-.20, zt - .10 - i*.105), (-.12, zt - .145 - i*.105), (-.12, zt - .165 - i*.105), (-.20, zt - .12 - i*.105)], u - w/2 + .04, u + w/2 - .04, np.array(WHITE), 'HeroPaint')
                m.box(u - w/2 + .01, u + w/2 - .01, -.25, -.10, zb - .02, zb + 1.50, tone=CREAM, bevel=0)
        for x in (81.9, 78.0, 73.6, 69.7, 65.4, 61.7, 51.0, 47.4, 43.0, 38.6, 34.2): lantern(x1 - .3 - x, -1.75)
    P.deck([(BX1 + .82, 13.2), (x0 + .01, 13.2), (x0 + .01, g), (BX1 + .82, g)], z - .50, PALE*.8, 'HeroStone')          # the ledge beside the terrace
    with P.side((x0, g), (BX1 + .8, g)): h.bellied([(.1, -.08), (x0 - BX1 - .9, -.08)], z - .50, 1.0, IRON, posts=2.4)
    veranda()


def planter(u, d, z):
    """A white box with red flowers, hung on the rail."""
    m.box(u - .45, u + .45, d - .12, d + .10, z, z + .22, mat='HeroPaint', tone=(.62, .60, .56), bevel=0); n = 26; x, y = dice.uniform(-.42, .42, n), dice.uniform(-.10, .10, n)
    m.boxes(np.column_stack([u + x, d + y, z + .22 + dice.uniform(.0, .10, n)]), (.09, .09, .10), 'HeroPaint', np.where(dice.random(n)[:, None] < .6, [[.42, .030, .015]], [[.05, .10, .025]]), bevel=0, turn=dice.uniform(0, 3, n))


def veranda():
    """The roof of cloth between dark beams over the terrace, its posts, some panes, chairs and tables."""
    x0, x1, yf, yb, ze, zt = VERANDA; n = 14; X = np.linspace(x0, x1, n + 1); s = (zt - ze)/(yf - yb); zf = TERRACE[3]; D = np.array(NAVY); cloth = np.array([.56, .50, .40])
    for a, b in zip(X[:-1], X[1:]):                                                   # cloth in thin folds
        k = 13; y = np.linspace(yb + .85, yf - .02, k); z = ze + (yf - y)*s - .02 - .012*(np.arange(k) % 2); t = cloth*dice.uniform(.95, 1.04)
        for i in range(k - 1):
            q = [(a + .06, y[i], z[i]), (b - .06, y[i], z[i]), (b - .06, y[i + 1], z[i + 1]), (a + .06, y[i + 1], z[i + 1])]; quad(q, (0, .15, 1), 'HeroPaint', t*(1 - .05*(i % 2))); quad([(p[0], p[1], p[2] - .012) for p in q], (0, -.15, -1), 'HeroPaint', t*.8)
    for x in X: bodies.bars([(x, yb - .02, zt + .02)], [(x, yf + .06, ze - .01)], .12, .17, 'HeroPaint', D); box(x - .06, x + .06, yf - .10, yf + .04, zf - .01, ze - .03, D, 'HeroPaint')
    box(x0 - .08, x1 + .08, yf - .06, yf + .10, ze - .17, ze + .03, D, 'HeroPaint'); V = [(x0 - .06, yb - .03, zt + .10), (x1 + .06, yb - .03, zt + .10), (x1 + .06, yb + .95, zt - .02), (x0 - .06, yb + .95, zt - .02)]
    with P.side((x1 + .06, yb), (x0 - .06, yb)): h.side_view([(-.03, zt + .02), (.95, zt - .08), (.95, zt - .02), (-.03, zt + .12)], 0., x1 - x0 + .12, SLATE*1.6, 'HeroPaint')
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):                                   # some panes are pushed aside, the end bays are closed
        for f0, f1 in ([(0, 1.)] if i in (0, 13) else [(0, .34)] if i % 3 == 0 else [(.68, 1.)] if i % 3 == 1 else []):
            p, q = a + .08 + (b - a - .16)*f0, a + .08 + (b - a - .16)*f1; k = dice.choice(HALL)
            with P.side((q, yf - .06), (p, yf - .06)):
                w = q - p; put_pane([(0, 0., zf + .04), (w, 0., zf + .04), (w, 0., ze - .18), (0, 0., ze - .18)], (0, 1, 0), k); put_pane([(0, -.012, zf + .04), (w, -.012, zf + .04), (w, -.012, ze - .18), (0, -.012, ze - .18)], (0, -1, 0), k); [m.box(u - .02, u + .02, -.025, .02, zf, ze - .17, mat='HeroPaint', tone=D*2, bevel=0) for u in (0, w)]
    for x, s_ in ((x0, -1), (x1, 1)):
        k = dice.choice(HALL); q = [(x, yb + .1, zf + .04), (x, yf - .1, zf + .04), (x, yf - .1, ze - .05), (x, yb + .1, zt - .15)]; UV = (np.array([(.02, .02), (.98, .02), (.98, .85), (.02, .98)]) + [k % 8, k//8])/[8, 4]
        for o in (1, -1): h.world('HeroPane', [(p[0] + o*.008, p[1], p[2]) for p in q], (o, 0, 0), [[0, 1, 2], [0, 2, 3]], (.7,)*3, UV)
    P.deck([(x0 + .1, yb - .85), (x1 - .1, yb - .85), (x1 - .1, yf - .12), (x0 + .1, yf - .12)], zf + .015, (.20, .105, .055), 'HeroRoof')
    for i in range(n):
        for y in (15.6, 17.7):
            x = (X[i] + X[i + 1])/2 + dice.uniform(-.3, .3); seat = [(.44, .10, .03), (.42, .06, .025), (.045, .10, .085), (.10, .07, .05)][i*4//n if dice.random() < .8 else dice.integers(4)]; table(x, y + dice.uniform(-.2, .2), zf + .015, seat)


def put_pane(q, n, k): m.put('HeroPane', q, np.tile(np.array(n, float), (4, 1)), [[0, 1, 2], [0, 2, 3]], (np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + [k % 8, k//8])/[8, 4], (.7,)*3)


def table(x, y, z, tone):
    """A round table and two or four chairs."""
    m.turned([x], [-y], [(.20, z), (.20, z + .03), (.03, z + .05), (.03, z + .70), (.42, z + .71), (.42, z + .745)], 12, False, 'HeroPaint', (.10, .075, .055)); n = int(dice.choice([2, 3, 4])); w0 = dice.uniform(0, tau)
    for i in range(n):
        a = w0 + tau*i/n + dice.normal(0, .12); at = [(x + .78*cos(a), y + .78*sin(a), z)]; t = np.array(tone)*dice.uniform(.85, 1.15); k = a - pi/2
        bodies.turned(at, k, -.25, .25, -.24, .24, .36, .46, 'HeroPaint', t); bodies.turned(at, k, -.25, .25, .20, .28, .46, .92, 'HeroPaint', t)
        for u in (-.22, .18): bodies.turned(at, k, u, u + .04, -.22, -.18, 0, .36, 'HeroPaint', (.05, .04, .035)); bodies.turned(at, k, u, u + .04, .20, .24, 0, .36, 'HeroPaint', (.05, .04, .035)); bodies.turned(at, k, u - .02, u + .05, -.20, .22, .58, .63, 'HeroPaint', t)


def canopy():
    """The flat roof over the drive: a square set on its corner, half of it before the wall, on beams and square columns."""
    x0, x1, y0, zb, zt = CANOPY; yw = AG0 + .06; T = PALE*.96; q = [(x0, yw), (x0, AY0), (MIDC - .5, y0 + .5), (MIDC + .5, y0 + .5), (x1, AY0), (x1, yw)]
    P.skin(q, [(-.10, zb, T), (.04, zb + .012, T), (.04, zb + .10, T*.9), (0, zb + .12, T), (0, zt - .30, T), (.05, zt - .28, T), (.05, zt - .20, T), (.13, zt - .12, T), (.16, zt - .10, T), (.16, zt - .01, T*.9), (0, zt, T)]); P.deck(c.closed(q), zt - .001, GRAVEL, 'HeroRoof')
    i = [tuple(v) for v in c.inset(c.closed(q), -.10)]; i[0], i[-1] = (i[0][0], yw), (i[-1][0], yw); P.deck(c.closed(i), zb + .30, T*.9, 'HeroStone', up=False); P.skin(i[::-1], [(0, zb, T*.85), (0, zb + .30, T*.85)], step=3.)
    foot = [(MIDC + s*2.6, y0 + 3.55) for s in (-1, 1)]; wall = [(MIDC + s*o, -7.98) for s in (-1, 1) for o in (2.3, 6.35, 9.1)]
    for s in (-1, 1): bodies.bars([(MIDC + s*2.6, y0 + 3.55, zb + .19 + s*.006)], [(MIDC - s*4.9, yw - .3, zb + .19 + s*.006)], .34, .28, 'HeroStone', T*.9)                                           # two beams cross under it
    box(MIDC - 6.2, MIDC + 6.2, AY0 - 3.9, AY0 - 3.6, zb + .08, zb + .34, T*.92)
    for x, y in foot + wall:
        with m.at(x, y): column(.36, zb)
    g = [(x0 + .2, AG0), (x0 + .2, AY0), (MIDC - .4, y0 + .7), (MIDC + .4, y0 + .7), (x1 - .2, AY0), (x1 - .2, AG0)]; P.deck(g, .02, (.30, .29, .27), 'HeroStone'); P.skin(g, [(0, FOOT, (.24, .23, .22)), (0, .02, (.28, .27, .25))], step=3., high=9.)
    for x in (48.3, 51.3, 53.8, 78.3, 80.0, 81.9): tub(x, -9.1, 0.)
    for x, y in ((MIDC - 1.6, -15.3), (MIDC + 1.6, -15.3), (MIDC - 5.6, -11.4), (MIDC + 5.6, -11.4)): lamp_post(x, y, .02)


def column(w, z):
    t = PALE*.98; m.box(-w - .05, w + .05, -w - .05, w + .05, FOOT, .30, tone=t*.8, bevel=.01); m.box(-w, w, -w, w, .28, z + .02, tone=t, bevel=.012); m.box(-w - .05, w + .05, -w - .05, w + .05, z - .16, z + .06, tone=t, bevel=.01)


def tub(x, y, z):
    """A white wooden tub with a clipped bush."""
    box(x - .36, x + .36, y - .36, y + .36, z + .08, z + .78, (.60, .60, .57), 'HeroPaint'); [box(x + a - .05, x + a + .05, y + b - .05, y + b + .05, z, z + .90, (.62, .62, .59), 'HeroPaint') for a in (-.36, .36) for b in (-.36, .36)]
    n = 520; p = dice.normal(0, 1, (n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p = p*np.array([.41, .41, .36])*dice.uniform(.75, 1.02, n)[:, None]; m.boxes(np.column_stack([x + p[:, 0], -(y + p[:, 1]), z + 1.22 + p[:, 2]]), (.085, .10, .07), 'HeroPaint', np.array([.035, .070, .018])*dice.uniform(.6, 1.5, n)[:, None], bevel=0, turn=dice.uniform(0, 3, n))


def lamp_post(x, y, z): m.tube([(x, -y, z - .1), (x, -y, z + .88)], .045, 8, 'HeroPaint', STEEL)


# --- B and C ------------------------------------------------------------------------------------------------------------------------------------------
def office(x0, x1, y0, y1, mid, garden_cols, street_cols, steps, garden_foot, entrance):
    """One of the two houses with the stepped pale field. Columns: (distance from the axis, kind), on both sides of it."""
    both = lambda L: sorted({(s*d, k) for d, k in L for s in (1, -1)}); posts([(x0, 1), (x1, -1)], [(y0, 1), (y1, -1)], FOOT, LINES[-1] + .3, SAND)
    for side in (1, -1):
        y = y1 if side > 0 else y0; a, b = (x1, x0) if side > 0 else (x0, x1); go = np.sign(b - a); cols = both(garden_cols if side > 0 else street_cols)
        for r, z in enumerate(BZ):
            w = steps[r]; cut = [a, b] if w is None else [a, mid - go*w, mid + go*w, b]; z0, z1 = LINES[r], LINES[r + 1]
            for i, (p, q) in enumerate(zip(cut[:-1], cut[1:])):
                t = ROSE if w is not None and i == 1 else SAND; lo, hi = sorted((p, q)); cells = [(bw(abs(mid + d - p), z) if k == 'W' else bd(abs(mid + d - p), z, r > 0 or side < 0)) for d, k in cols if lo < mid + d < hi]
                rows = [(0., z0, t*.8), (-.012, z0 + .004, t*.45), (-.012, z0 + .013, t*.45), (0., z0 + .018, t), (0., z1, t)]; front((p, y), (q, y), rows, cells)
        if side < 0: street_floor(x0, x1, y0, mid, cols, entrance)
        else: front((x1, y1), (x0, y1), [(0, garden_foot, SAND), (0, LINES[0], SAND)])
    for x, a, b in ((x1, y0, y1), (x0, y1, y0)):                                        # the end walls: balconies at both corners, one window between
        L = y1 - y0; cy = [(y1 - 1.75, 'D'), (y0 + 1.75, 'D'), (-1.0, 'W')]
        for r, z in enumerate(BZ): z0, z1 = LINES[r], LINES[r + 1]; front((x, a), (x, b), [(0., z0, SAND*.8), (-.012, z0 + .004, SAND*.45), (-.012, z0 + .013, SAND*.45), (0., z0 + .018, SAND), (0., z1, SAND)], [bw(abs(v - a), z, 1.1) if k == 'W' else bd(abs(v - a), z, True, 1.75) for v, k in cy])
        front((x, a), (x, b), [(0, FOOT, SAND), (0, LINES[0], SAND)])
    crown(oblong(x0, x1, y0, y1), LINES[-1], ROSE*.98, GRAVEL, B_TOP - LINES[-1]); machines([(mid + d, dice.uniform(-3, 4)) for d in (-14, -9, 5, 8, 12)], B_TOP - .75)
    q = oblong(mid - 5.5, mid + 1.5, 0., 6.); P.skin(q, [(0, 27.6, SAND), (0, 29.6, SAND)], closed=True); crown(q, 29.6, ROSE, GRAVEL, .8, .25)


def street_floor(x0, x1, y0, mid, cols, entrance):
    """The ground floor to the street in ruled plaster, with a glazed entrance under a small roof."""
    T = ROSE*.96; w = 5.2; cells = [window(mid + d - x0, 1.7, 1.05, 3.05, GOLDB, TEAL, NIGHT + ROOMS[:8], (.5,), (), .20, .18, .05, .06, .07) for d, k in cols if abs(d) > 5]
    cells.append(window(mid - x0, w, .03, 3.35, GOLDB, (.05, .055, .055), HALL, (.2, .4, .6, .8), (.74,), .22, .35, .05, .07, .09, foot=True)); front((x0, y0), (x1, y0), P.rust(FOOT, LINES[0], .41, T, .020, .026) + [(0, LINES[0], T)], cells)
    a, b = mid - w/2 - .9, mid + w/2 + .9; q = [(a, y0 + .02), (a, y0 - 2.4), (b, y0 - 2.4), (b, y0 + .02)]; P.skin(q, [(0, 3.70, T), (.05, 3.72, T), (.05, 4.08, T), (.12, 4.12, T), (.12, 4.20, T), (0, 4.21, T)]); P.deck(c.closed(q), 4.209, GRAVEL, 'HeroRoof'); P.deck(c.closed(q), 3.70, T*.9, up=False)
    for x in (a + .35, b - .35):
        with m.at(x, y0 - 2.0): m.box(-.24, .24, -.24, .24, FOOT, 3.72, tone=T, bevel=.012)
    P.deck([(a, y0 + .0), (a, y0 - 2.8), (b, y0 - 2.8), (b, y0 + .0)], .02, (.30, .29, .27)); P.skin([(a, y0), (a, y0 - 2.8), (b, y0 - 2.8), (b, y0)], [(0, FOOT, (.24, .23, .22)), (0, .02, (.28, .27, .25))], step=3., high=9.)
    with P.side((x0, y0), (x1, y0)):
        for d in (-w/2 - .7, w/2 + .7): lantern(mid + d - x0, 2.55)


def link():
    """The narrow house between B and C and the steel stair before it."""
    x0, x1, y0, y1, top = LINK; W = x1 - x0
    for y, a, b in ((y0, x0, x1), (y1, x1, x0)):
        front((a, y), (b, y), [(0, FOOT, SAND), (0, LINES[0], SAND)], [window(W/2, 2.0, .05, 2.6, GOLDB, TEAL, NIGHT, (.5,), (.75,), .2, .2, .05, .07, .08, foot=True)])
        for r, z in enumerate(BZ): z0, z1 = LINES[r], LINES[r + 1]; front((a, y), (b, y), [(0., z0, SAND*.8), (-.012, z0 + .004, SAND*.45), (-.012, z0 + .013, SAND*.45), (0., z0 + .018, SAND), (0., z1, SAND)], [bw(W/2 + d, z, 1.2) for d in (-3.1, 0, 3.1)])
    crown([(x0 + .0, y0), (x1, y0), (x1, y1), (x0, y1)], LINES[-1], ROSE*.98, GRAVEL, .9, .4) if False else (P.skin([(x0, y0), (x1, y0)], [(0, LINES[-1], ROSE), (.1, LINES[-1] + .02, ROSE), (.1, top, ROSE), (0, top + .01, ROSE)]), P.skin([(x1, y1), (x0, y1)], [(0, LINES[-1], ROSE), (.1, LINES[-1] + .02, ROSE), (.1, top, ROSE), (0, top + .01, ROSE)]), P.deck(oblong(x0 - .05, x1 + .05, y0, y1), top + .009, GRAVEL, 'HeroRoof'))
    # the stair: four posts, a landing at each storey, two flights between them
    S = np.array(STEEL); a, b, c0, c1 = x1 - 6.2, x1 - 2.3, 12.0, 14.6; Z = [0.] + [z - 1.45 for z in BZ]
    for x in (a, b, x1 - .35):
        for y in (c0, c1): box(x - .05, x + .05, y - .05, y + .05, FOOT if y > 0 else 0, 26.6, S, 'HeroPaint')
    for i, z in enumerate(Z[1:]):
        for y0_, y1_ in ((c0, c1),): box(b, x1 - .05, y0_, y1_, z - .10, z, S*.7, 'HeroPaint'); box(a - .9, a, y0_, y1_, z - 1.97, z - 1.87, S*.7, 'HeroPaint')
        for (p, q), y in (((b, Z[i]), 13.9), ((a, Z[i] + (z - Z[i])/2), 12.6)):
            n = 9; zz = (z - Z[i])/2; d = -1 if p == b else 1; t = np.arange(n) + .5; X = p + d*(b - a)*t/n; bodies.box(X - .14, X + .14, y - .5, y + .5, q + zz*(t + .3)/n, q + zz*(t + .3)/n + .03, 'HeroPaint', S*.75)
            for e in (-.52, .52): bodies.bars([(p, y + e, q)], [(p + d*(b - a), y + e, q + zz)], .04, .20, 'HeroPaint', S); bodies.bars([(p, y + e, q + 1.0)], [(p + d*(b - a), y + e, q + zz + 1.0)], .035, .035, 'HeroPaint', S)
        for y in (c0, c1): bodies.bars([(b, y, z + 1.0), (b, y, z + .5)], [(x1 - .05, y, z + 1.0), (x1 - .05, y, z + .5)], .035, .035, 'HeroPaint', S)
        for y in (c0, c1): bodies.bars([(a, y, z)], [(b, y, z - 1.8)], .03, .03, 'HeroPaint', S)


# --- the low wing at the pool ----------------------------------------------------------------------------------------------------------------------------
def annex():
    x0, x1, y, ze, zt = ANNEX; T = SAND; U = lambda x: x1 - x
    up = [18.0, 14.4, 11.5, 8.0, 5.1, 1.6, -4.8, -7.7, -11.3, -14.2, -17.7, -20.7, -24.2, -27.1, -31.7, -34.7, -38.9]; doors = [18.0, -4.8, -14.2, -24.2, -34.7]; mosaic = [14.4, 11.4, 8.0, 5.05, 1.6, -7.75, -11.3, -17.7, -31.8, -38.9]; niche = [-20.65, -27.4]
    cells = [window(U(x), 1.15, 3.32, 4.02, GOLDB, TEAL, NIGHT + CLEAR, (), (), .16, .14, .045, .05, .06) for x in up] + [window(U(x), 1.45, .03, 2.12, GOLDB*.9, TEAL, NIGHT, (.5,), (), .05, .16, .02, .08, .09, foot=True) for x in doors] + [window(U(-1.9), 1.9, .03, 2.75, TEAL, TEAL, NIGHT, (.5,), (), .05, .16, .02, .08, .09, foot=True)]
    def blind(x, w, a, b, tone): p = rect(U(x), w, a, b); return h.Cell(p, lambda: (h.surround(p, GOLDB, .10, .03, .10), m.flat(p, -.10, 'HeroStone', tone)))
    cells += [blind(x, 1.2, .10, 2.05, (.34, .27, .20)) for x in mosaic] + [blind(x, 1.9, 1.0, 1.95, SAND*.9) for x in niche]
    front((x1, y), (x0, y), [(0, FOOT, T*.8), (0, .12, T*.8), (0, .122, T), (0, ze + .02, T)], cells)
    for (a, ya), (b, yb), f in (((x0, y), (x0, BY1), FOOT), ((x1, BY1 - .02), (x1, y), LOW)): P.skin([(a, ya), (b, yb)], [(0, f, T), (0, ze + .02, T)])
    P.skin([(x0, BY1), (x0 + 2.61, BY1)], [(0, FOOT, T), (0, zt, T)]); P.skin([(x1 - .82, BY1 - .02), (x1, BY1 - .02)], [(0, LOW, T), (0, ze - .05, T)])
    with P.side((x1, y), (x0, y)):
        for x in mosaic:                                                               # pebbles set in the panels
            gu, gz = np.meshgrid(np.arange(14), np.arange(23)); n = gu.size; u, z = U(x) - .54 + (gu.ravel() + dice.uniform(.38, .62, n))*.077, .15 + (gz.ravel() + dice.uniform(.36, .64, n))*.080; s = dice.uniform(.048, .070, n); m.boxes(np.column_stack([u, np.full(n, -.092) + dice.uniform(0, .012, n), z]), np.column_stack([s, np.full(n, .02), s*dice.uniform(.7, 1.05, n)]), 'HeroStone', np.array([.50, .42, .31])*dice.uniform(.35, 1.35, n)[:, None], bevel=0)
        for a, b in ((x1 + .1, -.6), (-3.2, x0 - .1)): h.side_view([(-.03, 2.60), (.80, 2.62), (.80, 2.72), (.76, 2.76), (-.03, 2.78)], U(a), U(b), ROSE)
        m.box(U(.05), U(-.45), -.03, .10, -.1, ze - .2, tone=T, bevel=0) if False else None
        for x in (16.3, 12.9, 9.8, 6.6, 3.3, .2, -3.6, -6.2, -9.5, -12.8, -15.9, -19.2, -22.5, -25.7, -29.6, -33.2, -36.8): lantern(U(x), 2.05); lantern_spot(U(x + .1), 3.75)
        for x in niche: m.box(U(x) - 1.05, U(x) + 1.05, -.10, .22, .92, 1.0, tone=(.05, .045, .04), bevel=0)
    # the eave of tiles and the flat roof behind it, the terrace of the first storey
    e = y + .55; h.round_tiles((x1 + .35, y), (x0 - .35, y), .55, ze + .02, -.56, zt, np.array(TILE), rows=4, mat='HeroTile'); quad([(x0 - .35, y - .02, ze - .06), (x1 + .35, y - .02, ze - .06), (x1 + .35, e, ze - .06), (x0 - .35, e, ze - .06)], (0, 0, -1), 'HeroStone', ROSE*.9); quad([(x0 - .35, e, ze - .06), (x1 + .35, e, ze - .06), (x1 + .35, e, ze + .03), (x0 - .35, e, ze + .03)], (0, 1, 0), 'HeroStone', ROSE*.9)
    for x, s in ((x1 + .35, 1), (x0 - .35, -1)): q = [(x, e, ze - .06), (x, e, ze + .03), (x, y - .56, zt), (x, y - .56, ze - .06)]; quad(q, (s, 0, 0), 'HeroStone', ROSE*.9)
    quad([(x0 - .35, y - .56, ze - .06), (x1 + .35, y - .56, ze - .06), (x1 + .35, y - .02, ze - .06), (x0 - .35, y - .02, ze - .06)], (0, 0, -1), 'HeroStone', ROSE*.8)
    P.deck([(x0 - .35, BY1 - .02), (x1 + .35, BY1 - .02), (x1 + .35, y - .56), (x0 - .35, y - .56)], zt, (.55, .50, .44), step=1.6)
    for a, b, s in ((x0 - .35, x0, -1), (x1, x1 + .35, 1)): quad([(a, BY1 - .02, ze - .06), (b, BY1 - .02, ze - .06), (b, y - .56, ze - .06), (a, y - .56, ze - .06)], (0, 0, -1), 'HeroStone', ROSE*.8); x = a if s < 0 else b; quad([(x, BY1 - .02, ze - .06), (x, y - .56, ze - .06), (x, y - .56, zt), (x, BY1 - .02, zt)], (s, 0, 0), 'HeroStone', ROSE*.9)
    for x in (x0 - .35, x1 + .35): a, b = sorted((x, x + (.82 if x > 0 else 2.96)*(-1 if x > 0 else 1))); quad([(a, BY1 - .02, ze - .06), (b, BY1 - .02, ze - .06), (b, BY1 - .02, zt), (a, BY1 - .02, zt)], (0, -1, 0), 'HeroStone', ROSE*.9)
    duct(x1)


def lantern_spot(u, z): m.box(u - .07, u + .07, -.02, .14, z - .05, z + .06, mat='HeroPaint', tone=(.05, .05, .055), bevel=0)


def duct(x):
    """The grey air duct on the south end of the wing: along the wall, then down."""
    S = np.array([.36, .38, .40]); y = 15.4; box(x + .02, x + .82, 13.6, 17.0, 3.55, 4.35, S, 'HeroPaint'); box(x + .02, x + .82, 16.1, 17.0, -2.6, 3.56, S*.97, 'HeroPaint')
    for z in np.arange(-2.2, 3.4, .95): box(x + .01, x + .86, 16.06, 17.04, z, z + .05, S*.8, 'HeroPaint')
    for y in (14.4, 15.3): box(x + .01, x + .86, y, y + .05, 3.51, 4.39, S*.8, 'HeroPaint')


def join():
    """The single storey between B and A."""
    x0, x1, y0, y1, top = JOIN; T = PALE*.97; g = [window(5.6, 3.4, .03, 3.0, GOLD, (.12, .12, .12), NIGHT, (.5,), (.33, .66), .22, .2, .05, .05, .08, foot=True)]
    front((x0, y0), (x1 + .5, y0), P.rust(FOOT, top, .41, T, .020, .026) + [(0, top, T)], g); P.skin([(x1 + .75, y1 - .3), (x1 + .75, y1)], [(0, LOW, SAND), (0, top, SAND)]); front((x1 + .75, y1), (x0, y1), [(0, LOW, SAND), (0, top, SAND)], [window(8.65, 1.3, .2, 2.5, GOLDB, TEAL, NIGHT, (.5,), (), .18, .2, .05, .06, .08)])
    P.skin([(x0, y0), (x1 + .5, y0)], [(0, top, T), (.10, top + .01, T), (.10, top + .30, T), (0, top + .31, T)]); P.skin([(x1 + .5, y1), (x0, y1)], [(0, top, T), (.10, top + .01, T), (.10, top + .30, T), (0, top + .31, T)]); P.deck(oblong(x0 - .02, x1 + .52, y0, y1), top + .309, GRAVEL, 'HeroRoof')


def build(parts=None):
    todo = dict(a=a_house, b=lambda: office(BX0, BX1, BY0, BY1, BM, BC, BC, BSTEP, FOOT, True), c=lambda: office(CX0, CX1, CY0, CY1, CM, CC, CC[:3] + [(4.6, 'D')], CSTEP, FOOT, True), link=link, annex=annex, join=join)
    for k, f in todo.items():
        if not parts or k in parts: f()


def hull():
    H = m.hull_box; H(AX0, AX1, AG0, AY1, FOOT, A_TOP); H(AX0, AX1, AY0, AG0 + 1, A_FOOT, A_TOP); H(BX0, BX1, BY0, BY1, FOOT, B_TOP); H(CX0, CX1, CY0, CY1, FOOT, B_TOP); H(LINK[0] - .3, LINK[1] + .3, LINK[2], LINK[3], FOOT, LINK[4]); H(JOIN[0] - .3, JOIN[1] + .8, JOIN[2], JOIN[3], LOW, JOIN[4]); H(ANNEX[0], ANNEX[1], BY1 - .5, ANNEX[2], LOW, ANNEX[4])
    for x0, x1, y0, y1, z in ((AX0, AX1, AY0, AY1, A_TOP), (BX0, BX1, BY0, BY1, B_TOP), (CX0, CX1, CY0, CY1, B_TOP)): H(x0 - .5, x1 + .5, y0 - .5, y1 + .5, z - .8, z)
    for x in ROUND: H(x - 1.5, x + 1.5, TERRACE[2] - .5, TERRACE[2] + 1.35, -.4, 1.1)
    H(TERRACE[0], TERRACE[1], AY1 - .5, GARDENWALL, LOW, TERRACE[3]); H(TERRACE[0], TERRACE[1], GARDENWALL - .5, TERRACE[2], -.5, 1.15); H(LINK[1] - 6.4, LINK[1] - .2, 11.9, 14.7, FOOT, 26.6)
    x0, x1, y0, zb, zt = CANOPY
    for i in range(5): d = 2.05*i; H(x0 + d, x1 - d, max(AY0 - d - 2.06, y0 + .34), AY0 - d + (.75 if i == 0 else .02), zb, zt)
    for x, y in [(MIDC + s*2.6, y0 + 3.55) for s in (-1, 1)] + [(MIDC + s*o, -7.98) for s in (-1, 1) for o in (2.3, 6.35, 9.1)]: H(x - .42, x + .42, y - .42, y + .42, FOOT, zb + .5)
    for mid, y in ((BM, BY0), (CM, CY0)):
        H(mid - 3.5, mid + 3.5, y - 2.4, y + .6, 3.7, 4.3); [H(x - .26, x + .26, y - 2.26, y - 1.74, FOOT, 4.) for x in (mid - 3.15, mid + 3.15)]
    H(TOWER[0], TOWER[1], TOWER[2], TOWER[3], A_TOP - .6, TOWER[5]); H(SHAFT[0], SHAFT[1], SHAFT[2], SHAFT[3], A_FOOT, SHAFT[5]); H(SHAFT[0] - .5, SHAFT[1] + .5, SHAFT[2] - .5, SHAFT[3] + .5, SHAFT[4], SHAFT[5])
