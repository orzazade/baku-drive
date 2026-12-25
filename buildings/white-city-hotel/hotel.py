"""The hotel on the boulevard of Baku White City: a long house along the street, four wings to the sea, the entrance court between the two in the middle.
Metres of the finished model: x to the right seen from the sea, y from the sea to the street, z up; 0 is the paving of the entrance court. Every size stands in the first lines."""
import numpy as np
from math import cos, sin, pi, hypot
import mason as m, cladding as cl, curtain as cw

dice = np.random.default_rng(2015)
DEEP = -3.4                                                                    # foot of all walls: the ground falls to the west and to the sea
WINGS = ((-102.3, -80.3, -25.1, -3.5), (-44.0, -22.1, -36.3, -8.7), (16.15, 38.9, -46.2, -17.0), (77.5, 101.4, -54.2, -25.5))   # left, right, end to the sea, where the top storey begins
YB, YK, YN = 31.6, 41.8, 54.8                                                  # wall to the courts; back of the two corner houses; wall to the street
MID = (-41.2, 36.2, .7)                                                        # the middle house on the street: from, to, how far it stands out
SILL, STEP, GLASS = 6.75, 3.22, 2.72                                           # sill of the first row over the ground floor, floor to floor, height of the glass
ZL, ZW, ZH = 16.4, 17.3, 20.6                                                  # top of the white wall under the glass storey, of the wing ends, of the corner and middle houses
ZF, ZT, OVER = 19.25, 20.1, .42                                                # foot and top of the dark roof over the glass storey, how far it hangs over
ZP = 6.45                                                                      # top of the low halls between the wings
IN = .052                                                                      # in an inner corner a wall ends before the panels of the other one
floor = lambda k: (SILL + STEP*k, SILL + STEP*k + GLASS)

WHITE, DARK, FRAME = np.array([.66, .65, .615]), np.array([.030, .033, .038]), np.array([.022, .025, .030])
MINT, STEEL, RUST = np.array([.44, .64, .62]), np.array([.36, .37, .38]), np.array([.20, .060, .026])
ROOF, PAVE, LEAF = np.array([.27, .26, .245]), np.array([.36, .33, .29]), np.array([.035, .070, .018])
TEAL, SHOP = (.40, .80, 1.02), (.36, .52, .55)                                 # what the glass of the rooms and of the ground floor takes from the picture of the panes


def block(x0, x1, y0, y1, z0, z1, tone, mat='HeroStone', bevel=.0): cl.box(x0, x1, y0, y1, z0, z1, np.asarray(tone, float), mat, bevel)
def prism(P, z0, z1, tone, mat): cl.body(P, lambda a, b, t: (a, b, t), z0, z1, tone, mat)
def rod(p, r, tone=STEEL, n=6, mat='HeroSteel'): m.tube([(x, -y, z) for x, y, z in p], r, n, mat, np.asarray(tone)*dice.uniform(.94, 1.05))


class Side:
    """A wall from a to b, its outside to the right of the walk. u runs along it, d stands out of it."""
    def __init__(s, a, b): s.a, s.b = np.array(a, float), np.array(b, float); d = s.b - s.a; s.L = hypot(*d); s.t = d/s.L; s.n = np.array([s.t[1], -s.t[0]])
    def at(s, u, d, z): p = s.a + s.t*u + s.n*d; return (p[0], p[1], z)
    def quad(s, u0, u1, z0, z1, d): return np.array([s.at(u0, d, z0), s.at(u1, d, z0), s.at(u1, d, z1), s.at(u0, d, z1)])
    def box(s, u0, u1, d0, d1, z0, z1, tone, mat='HeroDark'): p, q = s.at(u0, d0, 0), s.at(u1, d1, 0); block(min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), z0, z1, tone, mat)
    def u(s, x=None, y=None): return (np.array([s.a[0] if x is None else x, s.a[1] if y is None else y]) - s.a)@s.t
    def wall(s, u0, u1, z0, z1, d): return cw.flat_wall(s.quad(u0, u1, z0, z1, d), np.array([*s.n, 0.]))


def put(mat, quads, n, tone, scale=2.2):
    V = np.concatenate(quads); cl.put(mat, V, np.repeat(np.atleast_2d(n), len(V)//len(np.atleast_2d(n)), 0), m.quads(len(V)//4), np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1)/scale, tone)


def skin(s, z0, z1, holes=(), u0=0., u1=None, wide=1.62, high=.80, tone=WHITE, cuts=()):
    """White stone panels on a wall with holes (from, to, low, high); joints meet the edges of the holes. Behind them a dark sheet, in each hole the four sides of the cut."""
    u1 = s.L if u1 is None else u1; fill = lambda k, w: np.unique(np.concatenate([np.linspace(a, b, max(1, round((b - a)/w)) + 1) for a, b in zip(k[:-1], k[1:]) if b - a > 1e-6]).round(4))
    ks = lambda lo, hi, more: np.unique(np.clip(np.array([lo, hi, *more], float), lo, hi).round(4)); U, Z = fill(ks(u0, u1, [x for h in holes for x in h[:2]]), wide), fill(ks(z0, z1, [x for h in holes for x in h[2:4]] + list(cuts)), high); Q, B = [], []
    for a, b in zip(U[:-1], U[1:]):
        run = [h for h in holes if h[0] - .01 < (a + b)/2 < h[1] + .01]
        for c, d in zip(Z[:-1], Z[1:]):
            if not any(h[2] - .01 < (c + d)/2 < h[3] + .01 for h in run): Q.append(s.quad(a, b, c, d, .05)); B.append(s.quad(a, b, c, d, -.012))
    if Q: tones = np.clip(tone*dice.normal(1, .022, (len(Q), 1))*(1 + dice.normal(0, .007, (len(Q), 3))), 0, 1); cl.plates(Q, tones, 'HeroStone', gap=.012, bevel=.004, thick=.045, tilt=.0007); put('HeroDark', B, (*s.n, 0), DARK*1.5)
    for u, k in ((u0 + .001, -1), (u1 - .001, 1)): q = np.array([s.at(u, d, z) for d, z in ((.046, z0), (-.20, z0), (-.20, z1), (.046, z1))]); put('HeroDark', [q if k < 0 else q[::-1]], (*(s.t*k), 0), DARK*1.5)          # closes the slit behind the panels at the ends
    V, N = [], []; e = -.004
    for a, b, c, d in [h[:4] for h in holes]:
        for p, q, n in (((a, e, c), (a, -.30, c), s.t), ((b, -.30, c), (b, e, c), -s.t)): V.append(np.array([s.at(p[0], p[1], c), s.at(q[0], q[1], c), s.at(q[0], q[1], d), s.at(p[0], p[1], d)])); N.append((*n, 0))
        V.append(np.array([s.at(a, e, c), s.at(b, e, c), s.at(b, -.30, c), s.at(a, -.30, c)])); N.append((0, 0, 1)); V.append(np.array([s.at(a, -.30, d), s.at(b, -.30, d), s.at(b, e, d), s.at(a, e, d)])); N.append((0, 0, -1))
    if V: put('HeroStone', V, N, WHITE*.80)


def glass(s, u0, u1, z0, z1, d, tone=TEAL, split=None, kind='room'):
    """One window: a narrow and a broad pane, the line between them, a thin frame."""
    split = split if split is not None else dice.choice([.34, .66]); c = u0 + (u1 - u0)*split
    cw.panes(s.wall(u0, u1, z0, z1, d), u1 - u0, z0, z1, 'HeroGlass', kind, tone=np.clip(np.asarray(tone)*dice.uniform(.84, 1.08), 0, 1.3), tilt=.003)
    s.box(c - .03, c + .03, d - .02, d + .045, z0, z1, FRAME)


def bay(s, u0, u1, rows, cols=None, lo=None, hi=None, d=-.13, tone=TEAL):
    """A high dark bay: windows over each other, dark metal between the floors. cols: (from, to) of the glass inside the bay, 0 to 1 metre wise from u0."""
    cols = cols or ((0., u1 - u0),); lo, hi = rows[0][0] if lo is None else lo, rows[-1][1] if hi is None else hi; Z = [lo] + [z for r in rows for z in r] + [hi]
    for a, b in zip(Z[0::2], Z[1::2]):
        if b - a > .02: s.box(u0, u1, d - .12, d + .07, a, b, DARK*dice.uniform(.9, 1.15))
    edge = [0.] + [x for c in cols for x in c] + [u1 - u0]
    for a, b in zip(edge[0::2], edge[1::2]):
        if b - a > .02: s.box(u0 + a, u0 + b, d - .12, d + .062, lo, hi, DARK*dice.uniform(.9, 1.1))
    for r in rows:
        for c in cols: glass(s, u0 + c[0], u0 + c[1], *r, d, tone)


def carved(s, u0, u1, z0, z1):
    """A pillar of carved stone."""
    q = s.quad(u0 + .006, u1 - .006, z0 + .006, z1 - .006, .045); put('HeroCarve', [q], (*s.n, 0), np.minimum(WHITE*1.34, 1), 2.6)


def stair(s, u0, u1, z0, z1, d=-.10):
    """The strip of pale green glass before the stairs, with dark lines at uneven heights."""
    put('HeroMint', [s.quad(u0, u1, z0, z1, d)], (*s.n, 0), MINT*.92); z = z0 + .3
    while z < z1 - .1: s.box(u0, u1, d - .02, d + .05, z, z + .05, FRAME); z += dice.choice([.32, .55, .95, 1.25])
    for u in (u0, (u0 + u1)/2, u1): s.box(max(u0, u - .04), min(u1, u + .04), d - .02, d + .06, z0, z1, FRAME)


def rowlow(k): return [floor(i) for i in k]


# --- the kinds of walls ---------------------------------------------------------------------------------------------------------------------------------
def gable(s, ground, rows=(0, 1, 2), carve=False):
    """The end of a wing to the sea and the corner houses on the street: five high bays."""
    lo, hi = floor(rows[0])[0], floor(rows[-1])[1] + .32; mid = s.L/2; w, pitch = 2.75, s.L*.187; H, top = [], ZH if rows[-1] == 3 else ZW
    for i in range(5): c = mid + (i - 2)*pitch; H.append((c - w/2, c + w/2, lo, hi))
    pil = [(a[1] + .30, b[0] - .30, lo, hi) for a, b in zip(H[:-1], H[1:])] if carve else []; ground = [(s.L*a, s.L*b, c, d) for a, b, c, d in ground]; skin(s, DEEP, top, H + pil + ground)
    for h in H: bay(s, h[0], h[1], rowlow(rows), hi=hi)
    for p in pil: carved(s, *p)
    for g in ground: shop(s, *g)


def shop(s, u0, u1, z0, z1, d=-.2, wide=1.75):
    """Large panes of the ground floor, with a line over the doors."""
    W = s.wall(u0, u1, z0, z1, d); w = (u1 - u0)/max(1, round((u1 - u0)/wide)); z = max(z0, 0.); mid = z + (z1 - z)*.66
    for a, b in ((z0, z), (z, mid), (mid, z1)):
        if b - a > .05: cw.panes(W, w, a, b, 'HeroGlass', 'room' if a >= 0 else 'strip', tone=SHOP)
    cw.uprights(W, w, z0, z1, .07, .07, .06, 'HeroDark', FRAME); [cw.ledges(W, w, q, .08, .08, .06, 'HeroDark', FRAME) for q in (z + .05, mid, z1 - .05)]


def small(s, u0, u1, rows, more=(), unit=3.0, pitch=4.07, z0=DEEP, z1=ZL, stairs=(), low=()):
    """The quiet walls: one window and one dark panel side by side in each opening, changing places from floor to floor. more: further openings."""
    H, S = [], [(a, b, SILL - 6.4 if q is None else q, z1) for a, b, q in stairs]; k = 0
    for a, b in spans(u0, u1, [(x, y) for x, y, _ in stairs]):
        n = max(1, round((b - a + 1.)/pitch)); p = (b - a)/n; w = min(unit, p - .95)
        for i in range(n): c = a + p*(i + .5); H += [(c - w/2, c + w/2, *floor(r), k + i, r) for r in rows]
        k += n
    skin(s, z0, z1, [h[:4] for h in H] + S + list(low))
    for a, b, c, d, i, r in H:
        g = (b - a)*.60; left = (i + r + dice.integers(0, 2)*(dice.random() < .3)) % 2; g0, p0 = (a, a + g) if left else (b - g, a); glass(s, g0, g0 + g, c, d, -.13)
        s.box(p0, p0 + b - a - g, -.25, -.06, c, d, DARK*dice.uniform(.85, 1.2)); s.box(p0 + (b - a - g)/2 - .012, p0 + (b - a - g)/2 + .012, -.07, -.045, c, d, DARK*.5)
    for q in S: stair(s, *q)
    for q in low: shop(s, *q)


def spans(a, b, cut):
    out = []; lo = a
    for x, y in sorted(cut):
        if x - lo > 1.5: out.append((lo, x - .5))
        lo = y + .5
    return out + ([(lo, b)] if b - lo > 1.5 else [])


def high(s, u0, u1, z0=DEEP, z1=ZL, stairs=(), low=(), carve=True, w=2.35, pitch=4.1, first=SILL):
    """The walls to the entrance court: high dark bays over three floors, every second pier carved."""
    S = [(a, b, first if q is None else q, z1) for a, b, q in stairs]; H, P = [], []; lo, hi = floor(0)[0], floor(2)[1] + .30
    for a, b in spans(u0, u1, [(x, y) for x, y, _ in stairs]):
        n = max(1, round((b - a + 1.6)/pitch)); p = (b - a + pitch - w - .4)/n if n > 1 else 0; c = [a + w/2 + .1 + p*i for i in range(n)]; c = [x for x in c if x + w/2 < b + .3]; H += [(x - w/2, x + w/2, lo, hi) for x in c]
        if carve: P += [(x + w/2 + .12, y - w/2 - .12, lo, hi) for i, (x, y) in enumerate(zip(c[:-1], c[1:])) if i % 2 == 0 and y - x < 5.5]
    skin(s, z0, z1, H + P + S + list(low))
    for h in H: bay(s, h[0], h[1], rowlow((0, 1, 2)), hi=hi)
    for p in P: carved(s, *p)
    for q in S: stair(s, *q)
    for q in low: shop(s, *q)


def topfloor(s, u0, u1, stairs=()):
    """The glass storey: windows, and between them pale green panels with standing fins, under the dark edge of the roof."""
    d = -.16; z0, z1 = ZL, ZF; n = max(1, round((u1 - u0)/4.07)); p = (u1 - u0)/n; put('HeroMint', [s.quad(u0, u1, z0, z1, d - .04)], (*s.n, 0), MINT)
    for i in range(n):
        a = u0 + p*i; g = p*.47; e = a if dice.random() < .85 else a + p - g
        glass(s, e + .05, e + g - .05, z0 + .10, z1 - .05, d, split=.5); s.box(e, e + .06, d - .05, d + .08, z0, z1, FRAME); s.box(e + g - .06, e + g, d - .05, d + .08, z0, z1, FRAME)
        lo, hi = (e + g, a + p) if e - a < .1 else (a, e)
        for u in np.linspace(lo, hi, 5)[1:-1]: s.box(u - .02, u + .02, d - .03, d + .11, z0 + .02, z1, MINT*.75, 'HeroMint')
    s.box(u0, u1, d - .1, d + .12, z0 - .02, z0 + .09, FRAME)


def cap(s, z, u0=0., u1=None, tone=WHITE*.94, d0=-.34, d1=.12, high=.20):
    """The coping: a white band with a line of shade under it."""
    u1 = s.L if u1 is None else u1; s.box(u0 - max(0, d1), u1 + max(0, d1), d0, d1, z - .02, z + high, tone, 'HeroStone')


# --- the parts ------------------------------------------------------------------------------------------------------------------------------------------
def cores():
    """Dark bodies behind the walls, so that nothing shines through, and the flat roofs."""
    i = .31
    for x0, x1, y0, t in WINGS:
        block(x0 + i, x1 - i, y0 + i, YK, DEEP, ZL - .06, DARK, 'HeroDark'); block(x0 + i - .02, x1 - i + .02, y0 + i - .02, t + .1, ZL - .10, ZL + .14, ROOF, 'HeroRoof')
    for a, b in ((WINGS[0][1], MID[0]), (MID[1], WINGS[3][0])): block(a - 1, b + 1, YB + i, YN - i, DEEP, ZL - .05, DARK*1.02, 'HeroDark')
    for w in (WINGS[0], WINGS[3]): block(w[0] + i, w[1] - i, YK + i, YN - i, DEEP, ZH - .3, DARK*1.01, 'HeroDark'); block(w[0] + i - .02, w[1] - i + .02, YK + i - .02, YN - i + .02, ZH - .4, ZH - .1, ROOF, 'HeroRoof')
    block(MID[0] + i, MID[1] - i, YB + i + .02, YN + MID[2] - i, DEEP, ZH - .31, DARK*1.03, 'HeroDark'); block(MID[0] + i - .02, MID[1] - i + .02, YB + i, YN + MID[2] - i + .02, ZH - .42, ZH - .11, ROOF*.98, 'HeroRoof')


def gravel(x0, x1, y0, y1, z, step=1.9):
    """The top of a flat roof in small squares: patches of light and dark gravel, dust, a path of slabs, seams."""
    X, Y = np.linspace(x0, x1, max(2, round((x1 - x0)/step) + 1)), np.linspace(y0, y1, max(2, round((y1 - y0)/step) + 1)); P = np.array([[(x, y, z) for x in X] for y in Y]); big = np.kron(dice.normal(0, 1, (len(Y)//4 + 1, len(X)//4 + 1)), np.ones((4, 4)))[:len(Y), :len(X)]; t = 1 + .07*big + dice.normal(0, .06, big.shape) - .25*(dice.random(big.shape) > .985)
    cl.sheet(P, np.clip(ROOF*t[..., None], 0, 1).reshape(-1, 3), 'HeroRoof', P[..., :2]/2.2, (0, 0, 1))
    if x1 - x0 > 9 and y1 - y0 > 9:
        c = x0 + (x1 - x0)*dice.uniform(.2, .3)
        for y in np.arange(y0 + 1., y1 - 1.2, 1.02): block(c, c + .9, y, y + .92, z - .02, z + .05, PAVE*dice.uniform(.9, 1.15), 'HeroRoof')


def tops():
    for x0, x1, y0, t in WINGS: gravel(x0 + .33, x1 - .33, y0 + .33, t - .05, ZL + .165); gravel(x0 + .2, x1 - .2, t + .2, YK - .2 if x0 in (WINGS[0][0], WINGS[3][0]) else YB - .5, ZT + .055)
    gravel(WINGS[0][1] + .1, WINGS[1][0] - .1, -7.6, YB - .1, ZP - .01); gravel(WINGS[2][1] + .1, WINGS[3][0] - .1, -33.4, YB - .1, ZP - .02); gravel(MID[0] + .5, MID[1] - .5, YB + .5, YN + .2, ZH - .08)
    gravel(WINGS[0][1] + .2, MID[0] - .1, YB + .2, YN - .1, ZT + .05); gravel(MID[1] + .1, WINGS[3][0] - .1, YB + .2, YN - .1, ZT + .05); gravel(WINGS[1][1] + .1, -13.8, -4.1, YB - .1, ZP - .02); gravel(7.9, WINGS[2][0] - .1, -4.1, YB - .1, ZP - .02); gravel(-13.6, 7.7, 24.5, YB - .1, ZP - .025)


def wings():
    ends = ([], [], [(.28, .56, 0., 3.05)], [(.36, .80, 0., 3.05)])
    for k, (x0, x1, y0, t) in enumerate(WINGS):
        yn = YK if k in (0, 3) else YB; W, E = Side((x0, yn), (x0, y0)), Side((x1, y0), (x1, yn)); S = Side((x0, y0), (x1, y0)); gable(S, ends[k], (-1, 0, 1, 2) if k == 0 else (0, 1, 2), carve=k in (1, 2)); y = lambda s, *a: [s.u(y=q) for q in a]
        # the wall to the west, and the one to the east; the outer walls of the row and those round the garden courts are the quiet ones
        if k == 0: a = y(W, 41.4, -13.4); small(W, *a, (-1, 0, 1, 2), stairs=[(*y(W, 9.8, 6.9), -1.3), (*y(W, -6.6, -9.4), -1.3)], low=[(*y(W, -15.3, -17.3), -.4, 2.3), (*y(W, -20.3, -22.5), -.4, 2.3)])
        elif k == 3: small(W, *y(W, 31.2, -42.5), (0, 1, 2)); small(E, *y(E, -44., 41.4), (0, 1, 2), stairs=[(*y(E, -21., -18.), None), (*y(E, 5., 8.), None)])
        elif k == 1: high(W, *y(W, 31.2, -23.4), carve=False); high(E, *y(E, -23.6, 31.0), stairs=[(*y(E, 5.3, 7.7), ZP)], low=[(*y(E, q, q + 2.4), 0., 3.3) for q in (-22.4, -17.6, -12.8, -8.)])
        elif k == 2: high(W, *y(W, 31.0, -34.4), stairs=[(*y(W, 7.7, 5.3), ZP), (*y(W, -24.6, -27.7), 0.)], low=[(*y(W, q + 2.4, q), 0., 3.3) for q in (-22.4, -17.6, -12.8, -8.)]); high(E, *y(E, -35.4, 31.2), carve=False)
        if k == 0: small(E, *y(E, -13.4, 31.2), (0, 1, 2))
        # the higher edge round the open terrace on the end, and the glass storey behind it
        for s in (W, E): u0, u1 = sorted((s.u(y=y0), s.u(y=t))); skin(s, ZL, ZW, u0=u0, u1=u1); cap(s, ZW, u0, u1); s.box(u0, u1, -.32, -.02, ZL - .1, ZW - .03, WHITE*.85, 'HeroStone')
        S.box(.3, S.L - .3, -.32, -.02, ZL - .1, ZW - .03, WHITE*.85, 'HeroStone'); cap(S, ZW, .46, S.L - .46)
        for s in (W, E): u0, u1 = sorted((s.u(y=t), s.u(y=yn))); topfloor(s, u0, u1); s.box(u0 + .02, u1, -.30, .10, ZL - .04, ZL + .02, WHITE*.95, 'HeroStone')
        F = Side((x0 + .16, t + .16), (x1 - .16, t + .16)); topfloor(F, 0., F.L); block(x0 + .22, x1 - .22, t + .4, YK + .3, ZL - .1, ZF + .1, DARK, 'HeroDark')
        roof(x0 - OVER, x1 + OVER, t - OVER, YK if k in (0, 3) else YB + .3)
        for q in np.arange(x0 + 2., x1 - 1.4, 2.6):                 # boxes with green on the terraces
            if dice.random() < .75: block(q, q + 1.5, y0 + .9, y0 + 1.5, ZL + .1, ZL + .66, WHITE*.6, 'HeroStone'); hedge(q + .1, q + 1.4, y0 + 1., y0 + 1.4, ZL + .6, .55)


def roof(x0, x1, y0, y1):
    """The dark roof over the glass storey: a sharp edge, a metal face of long plates that leans back, gravel on top."""
    block(x0, x1, y0, y1, ZF, ZF + .10, DARK*.9, 'HeroDark'); i = .10; block(x0 + i, x1 - i, y0 + i, y1, ZF + .06, ZT - .10, DARK*1.25, 'HeroDark'); block(x0 - .03, x1 + .03, y0 - .03, y1, ZT - .13, ZT, DARK, 'HeroDark'); block(x0 + .5, x1 - .5, y0 + .5, y1 - .01, ZT - .05, ZT + .03, ROOF, 'HeroRoof')
    for s in (Side((x0, y0), (x1, y0)), Side((x1, y0), (x1, y1)), Side((x0, y1), (x0, y0))): [s.box(u - .012, u + .012, -.2, -i + .012, ZF + .10, ZT - .13, DARK*.45) for u in np.arange(1.35, s.L - .5, 1.35)]


def street():
    """The side to the street: two corner houses, the middle house with its high bays, the quiet walls with the glass storey between them."""
    w = ((.0, .0),); g = []
    for k in (0, 3):
        x0, x1 = WINGS[k][:2]; N = Side((x1, YN), (x0, YN)); c = N.L/2; p = N.L*.187; gable(N, [((c + (i - 2)*p - 1.38)/N.L, (c + (i - 2)*p + 1.38)/N.L, 0., 4.55) for i in range(5)], (0, 1, 2, 3))
        O = Side((x0, YN), (x0, YK)) if k == 0 else Side((x1, YK), (x1, YN)); skin(O, DEEP, ZH); I = Side((x1, YK), (x1, YN)) if k == 0 else Side((x0, YN), (x0, YK)); u = sorted((I.u(y=YK), I.u(y=YN))); skin(I, ZL - .2, ZH)
        B = Side((x0, YK), (x1, YK)); skin(B, ZT - .2, ZH)
        for s in (N, O, I, B): s.box(.0 if s in (O, I) else .3, s.L - (.0 if s in (O, I) else .3), -.30, -.015, ZH - .4, ZH - .03, WHITE*.85, 'HeroStone')
        for s in (O, I): cap(s, ZH)
        for s in (N, B): cap(s, ZH, .46, s.L - .46)
    for a, b in ((WINGS[0][1], MID[0]), (MID[1], WINGS[3][0])):
        right = a > 0; N = Side((b - (0 if right else IN), YN), (a + (IN if right else 0), YN)); st = [(.12, 2.45, 0.)] if not right else [(N.L - 2.45, N.L - .12, 0.)]
        doors = [(9.5, 15.5, 0., 4.4), (18.5, 24.5, 0., 4.4), (26.5, 32.5, 0., 4.4)] if right else [(8., 14., 0., 4.4), (20., 24., 0., 4.4), (28., 32., 0., 4.4)]
        small(N, .5 if right else .1, N.L - (.1 if right else .5), (0, 1, 2), unit=3.1, stairs=st, low=doors); topfloor(N, 0. if right else 2.5, N.L - (2.5 if right else 0.)); N.box(0, N.L, -.30, .092, ZL - .046, ZL + .014, WHITE*.95, 'HeroStone')
        u = (N.L - 2.45, N.L - .02) if right else (.02, 2.45); stair(N, u[0], u[1], ZL, ZF)
        x0, x1 = (a + 0., WINGS[1][0]) if not right else (WINGS[2][1], b); S = Side((x0 + IN, YB), (x1 - IN, YB)); small(S, .6, S.L - .6, (0, 1, 2)); topfloor(S, 0., S.L); S.box(0, S.L, -.30, .092, ZL - .046, ZL + .014, WHITE*.95, 'HeroStone')
        block(a - .3, b + .3, YB + .4, YN - .4, ZL - .1, ZF + .1, DARK*1.01, 'HeroDark')
        c, d = a - (.0 if right else -.0), b; block(c, d, YB - OVER, YN + OVER, ZF, ZF + .10, DARK*.9, 'HeroDark'); block(c, d, YB - OVER + .1, YN + OVER - .1, ZF + .06, ZT - .1, DARK*1.25, 'HeroDark'); block(c, d, YB - OVER - .03, YN + OVER + .03, ZT - .13, ZT - .005, DARK, 'HeroDark'); block(c + .01, d - .01, YB, YN - .1, ZT - .05, ZT + .025, ROOF, 'HeroRoof')
        for s in (Side((d, YN + OVER), (c, YN + OVER)),): [s.box(u - .012, u + .012, -.2, -.088, ZF + .10, ZT - .13, DARK*.45) for u in np.arange(1.35, s.L - .5, 1.35)]
    middle()


def middle():
    y = YN + MID[2]; N = Side((MID[1], y), (MID[0], y)); c = N.L/2; lo, hi = SILL - .1, floor(3)[1] + .32; H, P = [], []
    for o, w in ((0, 7.1), (8.9, 7.1), (17.8, 7.1), (24.6, 3.0), (31.4, 7.1)):
        for q in ({c + o, c - o}): H.append((q - w/2, q + w/2, lo, hi))
    H.sort(); P = [(a[1] + .14, b[0] - .14, lo, hi) for a, b in zip(H[:-1], H[1:])]; low = [(c + q - 2.9, c + q + 2.9, 0., 4.3) for q in (-26.4, -17.6, -8.8, 0., 8.8, 17.6, 26.4)]; skin(N, DEEP, ZH, H + P + low)
    for a, b, _, _ in H: w = b - a; bay(N, a, b, rowlow((0, 1, 2, 3)), ((.42, 3.18), (3.92, 6.68)) if w > 5 else ((.2, w - .2),), lo=lo, hi=hi)
    for p in P: carved(N, *p)
    for q in low: shop(N, *q)
    # to the entrance court: three broad bays, half ones at the ends, five carved pillars
    S = Side((WINGS[1][1] + IN, YB), (WINGS[2][0] - IN, YB)); u = lambda x: S.u(x=x); top = floor(3)[1] + .32; bays = [(-17.75, -15.2), (-13.75, -7.0), (-5.6, 1.2), (2.6, 9.3), (10.75, 13.3)]; bays = [(u(a - .6), u(b - .6)) for a, b in bays]
    H = [(a, b, SILL, top) for a, b in bays]; P = [(a[1] + .06, b[0] - .06, SILL, top) for a, b in zip(H[:-1], H[1:])]; skin(S, DEEP, ZH, H + P)
    for a, b, _, _ in H: w = b - a; bay(S, a, b, rowlow((0, 1, 2, 3)), ((.45, 3.05), (w - 3.05, w - .45)) if w > 5 else ((.0, w),), lo=SILL, hi=top)
    for p in P: carved(S, *p)
    W, E = Side((MID[0], y), (MID[0], YB)), Side((MID[1], YB), (MID[1], y))
    for s in (W, E): u = sorted((s.u(y=YN - .25), s.u(y=y))); skin(s, DEEP, ZT - .4, u0=u[0], u1=u[1]); skin(s, ZT - .4, ZH); s.box(0, s.L, -.30, -.015, ZH - .4, ZH - .03, WHITE*.85, 'HeroStone'); cap(s, ZH)
    for a, b in ((MID[0], WINGS[1][1]), (WINGS[2][0], MID[1])): s = Side((a, YB), (b, YB)); skin(s, ZT - .4, ZH)
    F = Side((MID[0], YB), (MID[1], YB))
    for s in (N, F): s.box(.3, s.L - .3, -.30, -.015, ZH - .4, ZH - .03, WHITE*.85, 'HeroStone'); cap(s, ZH, .46, s.L - .46)


def screens():
    """Dark lattice walls round the machines on the roof, and a low one along the street."""
    def fence(x0, x1, y0, y1, z0, z1, fill=1.):
        for s in (Side((x0, y0), (x1, y0)), Side((x1, y0), (x1, y1)), Side((x1, y1), (x0, y1)), Side((x0, y1), (x0, y0))):
            n = max(1, round(s.L/1.45)); w = s.L/n
            for i in range(n + 1): s.box(max(0, i*w - .035), min(s.L, i*w + .035), -.09, .0, z0, z1, DARK*1.1)
            for z in np.linspace(z0 + .05, z1 - .06, 4): s.box(.036, s.L - .036, -.075, -.015, z, z + .06, DARK*1.2)
            Q = [s.quad(i*w + .04, i*w + w - .04, z0 + .04, z1 - .05, -.05) for i in range(n) if dice.random() < fill]
            if Q: put('HeroDark', Q, (*s.n, 0), DARK*1.7); put('HeroDark', [q[::-1] for q in Q], (*-s.n, 0), DARK*1.4)
    fence(-99.5, -83., 4., 40., ZT, 22.5); fence(-80.0, MID[0] - .3, 36., 53.2, ZT, 21.6); fence(MID[1] + .3, 77.2, 36., 53.2, ZT, 21.6); fence(66., 77., 38., 52., ZT, 22.4); fence(MID[0] + .9, MID[1] - .9, YB + 2.2, YN - .4, ZH - .1, 22.5)
    for k in (0, 3): fence(WINGS[k][0] + 1., WINGS[k][1] - .6, 43.0, YN - 1.1, ZH - .1, 21.7)
    for x, y, a, b, h, z in ((-92, 20, 5, 8, 1.7, ZT), (-94, 34, 4, 3, 1.4, ZT), (-66, 43, 9, 5, 1.6, ZT), (-52, 44, 6, 4, 1.4, ZT), (-24, 42, 12, 6, 2., ZH - .1), (-3, 43, 9, 5, 1.8, ZH - .1), (20, 42, 13, 6, 1.9, ZH - .1), (48, 43, 8, 5, 1.5, ZT), (64, 44, 7, 4, 1.5, ZT), (90, 48, 8, 5, 1.6, ZH - .1), (28, 6, 4, 3, 1.2, ZT), (-33, 8, 4, 3, 1.2, ZT), (89, -4, 4, 3, 1.2, ZT)):
        block(x - a/2, x + a/2, y - b/2, y + b/2, z - .05, z + h, STEEL*.8, 'HeroSteel', .02)
        for q in np.arange(x - a/2 + 1.2, x + a/2 - .8, 2.2): m.turned(q, -y, [(.62, z + h - .02), (.62, z + h + .25), (.5, z + h + .25), (.5, z + h + .1), (0, z + h + .1)], 14, True, 'HeroSteel', STEEL*.7)


def halls():
    """The low houses between the wings: dining hall with the rust red pergola, arms of the entrance court, ballroom."""
    # west: glass to the garden, a flat roof, the pergola before it
    x0, x1, y = WINGS[0][1], WINGS[1][0], -8.; S = Side((x0, y), (x1, y)); block(x0 - .2, x1 + .2, y + .35, YB + .2, DEEP, ZP - .1, DARK, 'HeroDark'); shop(S, .05, S.L - .05, DEEP, 5.35, -.02, 1.9); S.box(0, S.L, -.34, .06, 5.35, ZP, WHITE*.92, 'HeroStone'); block(x0 - .1, x1 + .1, y + .3, YB + .1, ZP - .2, ZP - .04, ROOF, 'HeroRoof')
    for yy in (y - .5, y - 3.2, y - 5.9): block(x0 + .1, x1 - .4, yy - .10, yy + .10, 5.05, 5.45, RUST, 'HeroPaint')
    for x in np.arange(x0 + .4, x1 - .4, .62): block(x - .04, x + .04, y - 6.2, y - .1, 5.45, 5.68, RUST*dice.uniform(.8, 1.2), 'HeroPaint')
    for x in np.linspace(x0 + 1., x1 - 1.4, 7): block(x - .10, x + .10, y - 6., y - 5.8, DEEP, 5.05, RUST*.9, 'HeroPaint')
    # east: the ballroom, a high white band over glass
    x0, x1, y = WINGS[2][1], WINGS[3][0], -34.; S = Side((x0 + IN, y), (x1 - IN, y)); block(x0 - .2, x1 + .2, y + .5, YB + .2, DEEP, ZP - .1, DARK, 'HeroDark'); shop(S, .05, S.L - .05, DEEP, 3.8, -.28, 1.9); skin(S, 3.8, ZP); S.box(0, S.L, -.5, -.015, 3.78, ZP - .03, WHITE*.7, 'HeroStone'); S.box(0, S.L, -.36, .12, ZP - .02, ZP + .16, WHITE*.94, 'HeroStone'); block(x0 - .1, x1 + .1, y + .45, YB + .1, ZP - .2, ZP - .05, ROOF, 'HeroRoof')
    for q in (S.L*.25, S.L*.5, S.L*.75): S.box(q - .35, q + .35, -.5, .0, DEEP, 3.8, WHITE*.9, 'HeroStone')
    # the entrance court: two arms along the wings and the hall behind them
    a0, a1, b0, b1, y0, y1 = WINGS[1][1], -13.3, 7.4, WINGS[2][0], -4.6, 24.; L = [Side((a0 + IN, y0), (a1, y0)), Side((a1, y0), (a1, y1)), Side((a1 + IN, y1), (b0 - IN, y1)), Side((b0, y1), (b0, y0)), Side((b0, y0), (b1 - IN, y0))]
    block(a0 - .2, a1 - .42, y0 + .42, YB + .2, DEEP, ZP - .1, DARK, 'HeroDark'); block(b0 + .42, b1 + .2, y0 + .42, YB + .2, DEEP, ZP - .1, DARK, 'HeroDark'); block(a1 - .5, b0 + .5, y1 + .42, YB + .2, DEEP, ZP - .11, DARK, 'HeroDark')
    block(a0 - .1, a1 - .3, y0 + .3, YB + .1, ZP - .2, ZP - .05, ROOF, 'HeroRoof'); block(b0 + .3, b1 + .1, y0 + .3, YB + .1, ZP - .2, ZP - .05, ROOF, 'HeroRoof'); block(a1 - .31, b0 + .31, y1 + .3, YB + .1, ZP - .21, ZP - .055, ROOF, 'HeroRoof')
    for k, s in enumerate(L):
        inn = (0. if k in (0, 3) else -.28), (s.L if k in (1, 4) else s.L + .28); shop(s, .06, s.L - .06, DEEP, 3.85, -.30, 1.75); grille = [(1.2, 6.4, 4.35, 5.75)] if k == 1 else [(s.L - 6.4, s.L - 1.2, 4.35, 5.75)] if k == 3 else []; skin(s, 3.85, ZP, grille)
        for u0, u1, z0, z1 in grille: s.box(u0, u1, -.3, -.2, z0, z1, DARK); [s.box(u - .02, u + .02, -.21, .0, z0, z1, WHITE*.75, 'HeroSteel') for u in np.arange(u0 + .1, u1, .16)]; [s.box(u0, u1, -.20, -.03, z, z + .03, WHITE*.7, 'HeroSteel') for z in np.arange(z0 + .15, z1, .2)]
        s.box(0 if k in (0, 4) else -.0, s.L, -.44, -.31, 3.84, ZP - .03, WHITE*.7, 'HeroStone'); s.box((0, .34, -.34, .12, -.12)[k], s.L + (.12, -.12, .34, -.34, 0)[k], -.34, .12, ZP - .02, ZP + .16, WHITE*.94, 'HeroStone')
        s.box(0., s.L, -.42, .046, 3.80 + .005*k, 3.86, WHITE*.8, 'HeroStone')


def court():
    """Steel and glass over the way in, and what stands in the court for good: long beds with rough white edges, the black basin."""
    P = lambda x0, x1, y0, y1, z, ribs, side: canopy(x0, x1, y0, y1, z, ribs, side)
    P(-13.2, -10.2, 1.5, 23.9, 4.25, 1.5, .16); P(4.3, 7.3, 1.5, 23.9, 4.25, 1.5, .16); P(-10.1, -9.0, 20.6, 23.9, 4.25, 1.5, .16); P(3.1, 4.2, 20.6, 23.9, 4.25, 1.5, .16); P(-8.9, 3.0, -2.6, 23.9, 5.25, 1.45, .30)
    for x in (-10.3, 4.4):
        for y in (1.7, 9., 16.4): block(x - .10, x + .10, y - .10, y + .10, DEEP, 4.2, STEEL, 'HeroSteel')
    for x in (-8.3, 2.4):
        for y in (-1.2, 7., 15.4): block(x - .16, x + .16, y - .16, y + .16, DEEP, 5.2, STEEL, 'HeroSteel')
        block(x - .14, x + .14, -1.34, -1.06, 5.5, 7.3, STEEL*1.1, 'HeroSteel'); rod(((x, -1.2, 7.2), (x, 6.5, 5.55)), .035); rod(((x, -1.2, 7.2), (x, -2.4, 5.55)), .035)
    beds = ((-20.9, -15.4, -33.5, -6.4), (10., 14.95, -33.5, -6.4)); [bed(*b, .62) for b in beds]; bed(-4.7, 3.3, -25.5, -14.2, .42)          # inside the loop where cars turn
    block(-2.6, 1.2, -22.6, -17.1, .1, .95, DARK*.8, 'HeroDark', .02); put('HeroGlass', [np.array([(-2.5, -22.5, .955), (1.1, -22.5, .955), (1.1, -17.2, .955), (-2.5, -17.2, .955)])], (0, 0, 1), np.array([.2, .25, .28]), 30.)


def canopy(x0, x1, y0, y1, z, ribs, high):
    """A frame of steel beams with glass on it."""
    for a in ((x0, x1, y0, y0 + .16), (x0, x1, y1 - .16, y1), (x0, x0 + .16, y0 + .16, y1 - .16), (x1 - .16, x1, y0 + .16, y1 - .16)): block(*a, z, z + high, STEEL, 'HeroSteel')
    for y in np.arange(y0 + ribs, y1 - .4, ribs): block(x0 + .16, x1 - .16, y - .05, y + .05, z + .02, z + high - .03, STEEL*.95, 'HeroSteel')
    n = max(1, round((x1 - x0)/1.5))
    for i in range(1, n): x = x0 + (x1 - x0)*i/n; block(x - .025, x + .025, y0 + .16, y1 - .16, z + high - .10, z + high - .025, STEEL*.9, 'HeroSteel')
    block(x0 + .08, x1 - .08, y0 + .08, y1 - .08, z + high - .02, z + high + .012, MINT*.8, 'HeroMint')


def bed(x0, x1, y0, y1, h):
    """A raised bed: rough white blocks round it, a smooth edge on top, a clipped hedge and low green inside."""
    t = .32; z = -.05
    while z < h - .1:
        for k, s in enumerate((Side((x0, y0), (x1, y0)), Side((x1, y0), (x1, y1)), Side((x1, y1), (x0, y1)), Side((x0, y1), (x0, y0)))):
            u = t*(k % 2); end = s.L - u
            while u < end - .2: w = min(dice.uniform(.5, .95), end - u); w = end - u if end - u - w < .3 else w; s.box(u + .004, u + w - .004, -t, dice.uniform(-.03, .02), z + .004, z + .186, WHITE*dice.uniform(.84, 1.04), 'HeroStone'); u += w
        z += .19
    for a in ((x0 - .05, x1 + .05, y0 - .05, y0 + t), (x0 - .05, x1 + .05, y1 - t, y1 + .05), (x0 - .05, x0 + t, y0 + t, y1 - t), (x1 - t, x1 + .05, y0 + t, y1 - t)): block(*a, h - .06, h + .02, WHITE*.97, 'HeroStone')
    block(x0 + .1, x1 - .1, y0 + .1, y1 - .1, DEEP + 2, h - .14, np.array([.075, .052, .033]), 'HeroPaint'); hedge(x0 + .5, x1 - .5, y0 + .5, y0 + 1.2, h - .16, .62); hedge(x0 + .5, x1 - .5, y1 - 1.2, y1 - .5, h - .16, .62)
    if y1 - y0 > 8: x = x1 - .5 if x0 < 0 else x0 + 1.2; hedge(x - .7, x, y0 + 1.4, y1 - 1.4, h - .16, .62)


def hedge(x0, x1, y0, y1, z, h):
    """A clipped hedge: a dark body with leaves standing off its faces."""
    block(x0 + .06, x1 - .06, y0 + .06, y1 - .06, z - .05, z + h - .06, LEAF*.45, 'HeroPaint'); A = [((x1 - x0)*(y1 - y0), 0), (2*(x1 - x0)*h, 1), (2*(y1 - y0)*h, 2)]; P, T = [], []
    for area, k in A:
        n = int(area*46); a, b, sgn = dice.random(n), dice.random(n), dice.choice([-1, 1], n)
        c = np.stack([x0 + a*(x1 - x0), y0 + b*(y1 - y0), np.full(n, z + h - .03)], 1) if k == 0 else np.stack([x0 + a*(x1 - x0), np.where(sgn > 0, y1 - .03, y0 + .03), z + b*h], 1) if k == 1 else np.stack([np.where(sgn > 0, x1 - .03, x0 + .03), y0 + a*(y1 - y0), z + b*h], 1)
        o = np.array([[0, 0, 1.]]*n) if k == 0 else np.stack([0*a, sgn, 0*a], 1) if k == 1 else np.stack([sgn, 0*a, 0*a], 1); v = dice.normal(0, 1, (n, 3)); v -= (v*o).sum(1)[:, None]*o; v /= np.linalg.norm(v, axis=1)[:, None]; w = np.cross(o, v); r = dice.uniform(.05, .10, (n, 1)); P.append(np.stack([c - v*r, c + v*r, c + w*r*1.5 + o*r*.8], 1)); T.append((o, sgn))
    P = np.concatenate(P); o = np.concatenate([t[0] for t in T]); f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); flip = (f*o).sum(1) < 0; P[flip] = P[flip][:, ::-1]; k = len(P); cl.put('HeroPaint', P.reshape(-1, 3), np.repeat(o, 3, 0), np.arange(3*k).reshape(-1, 3), P.reshape(-1, 3)[:, :2], np.repeat(LEAF*dice.uniform(.6, 1.7, (k, 1)), 3, 0))


def porches():
    """Flat roofs of steel and glass over the two doors to the street, on thin rods."""
    for x0, x1, out in ((43., 67., 4.6), (-43.5, -4., 5.2)):
        y = YN + (MID[2] if x0 < 0 else 0.) + .08; canopy(x0, x1, y, y + out, 4.75, 1.5, .26)
        for x in np.linspace(x0 + 2.5, x1 - 2.5, 4 if x0 > 0 else 6): rod(((x, y + out - .5, 5.0), (x, y - .02, 6.35)), .03); block(x - .11, x + .11, y + out - .75, y + out - .53, DEEP, 4.76, STEEL, 'HeroSteel') if x0 < 0 else None


def hull():
    b = m.hull_box
    for k, (x0, x1, y0, t) in enumerate(WINGS): b(x0, x1, y0, YK if k in (0, 3) else YB, DEEP, ZW + .1); b(x0 - .3, x1 + .3, t - .3, YK if k in (0, 3) else YB, ZW - 1., ZT)
    for k in (0, 3): b(WINGS[k][0], WINGS[k][1], YK - .2, YN, DEEP, ZH + .1)
    b(MID[0], MID[1], YB, YN + MID[2], DEEP, ZH + .1); b(WINGS[0][1] - .2, MID[0] + .2, YB, YN, DEEP, ZT); b(MID[1] - .2, WINGS[3][0] + .2, YB, YN, DEEP, ZT)
    b(WINGS[0][1] - .2, WINGS[1][0] + .2, -8., YB + .2, DEEP, ZP); b(WINGS[2][1] - .2, WINGS[3][0] + .2, -34., YB + .2, DEEP, ZP); b(WINGS[1][1] - .2, -13.3, -4.6, YB + .2, DEEP, ZP); b(7.4, WINGS[2][0] + .2, -4.6, YB + .2, DEEP, ZP); b(-13.5, 7.6, 24., YB + .2, DEEP, ZP)
    b(-8.9, 3., -2.6, 24.2, 5.0, 5.6); b(-13.4, -10.2, 1.5, 24.2, 3.95, 4.5); b(4.3, 7.5, 1.5, 24.2, 3.95, 4.5); b(WINGS[0][1], WINGS[1][0], -14.2, -7.8, 5., 5.7); b(43., 67., YN - .2, YN + 4.7, 4.5, 5.05); b(-43.5, -4., YN, YN + MID[2] + 5.3, 4.5, 5.05)
    for q in ((-20.9, -15.4, -33.5, -6.4), (10., 14.95, -33.5, -6.4), (-4.7, 3.3, -25.5, -14.2)): b(*q, -1.4, .95)
    for x in (-8.3, 2.4):
        for y in (-1.2, 7., 15.4): b(x - .26, x + .26, y - .26, y + .26, -1.4, 5.2)
    b(-79., MID[1], 36., 50., ZT - .5, 22.); b(MID[1] - .3, 76., 36., 50., ZT - .5, 22.); b(-99.5, -83., 4., 40., ZT - .5, 22.5)


PARTS = dict(cores=cores, tops=tops, wings=wings, street=street, screens=screens, halls=halls, court=court, porches=porches)
