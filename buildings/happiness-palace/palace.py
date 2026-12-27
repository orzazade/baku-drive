"""The Happiness Palace in Baku (the house of Murtuza Mukhtarov, 1911-1912, Jozef Ploszko), measured in photographs (README.md, "How the sizes were found").
x to the right along the corner front with the door, y to the back, z up from the pavement at the door; metres; the same middle as the first model."""
import numpy as np
from math import sin, cos, pi, tau, atan2, hypot, sqrt, radians
from functools import lru_cache
from figure import egg
import mason as m, carve as c, gothic as g, baroque as b, painted
from mason import window, boxes, box, rib, tube, at, rect, disc, lin, trim, under
from carve import arc, join, closed, gothic, inset, plate, balls, relief, stroke, leaf, curl
from gothic import turned, edge, sheet, level, cheek, blocks, shaft, pinnacle, post, carved, labyrinth, crockets, grow

T = np.array([lin(h) for h in ('dfcfac', 'dac8a2', 'd5c7a7', 'e4d6b6', 'd2be97')]); m.TONES[:] = list(T*.34 + T.mean(0)*.66); m.TRIM = lin('e1d1ae'); m.MORTAR = m.TRIM*.93; m.GAP = .0018
dice = np.random.default_rng(1912)
WOODS, OAK, IRON, SILVER, PIPE, GOLD, WHITE = lin('5a3622'), lin('8a5226'), lin('24262a'), lin('9aa0a2'), lin('dccfae'), lin('b3924e'), lin('b6bbb0')
SLATE = lin('acb3b5'); EDGE = lin('62747a')/m.TRIM
DARK, CURTAIN = tuple(range(16)), tuple(range(8, 24))       # rooms on textures/pane: 0 to 15 dark, 16 to 23 with white curtains at the sides, 24 to 31 pale blinds

ROOT = dict(x=-11.7, y=-22.5, turn=-4.2/90, z=-.08)       # the middle of the corner front in the axes of the first model
HALF = 4.20                                                # half the width of the corner front
RIGHT = dict(x=7.50, y=3.38, turn=41.4/90)                 # the two wings start at the first column of their first gable
LEFT = dict(x=-7.50, y=3.20, turn=-38.1/90)
BAY = (5.18, 2.38, 1.54)                                   # the eight-sided bays: middle, half width
DEEP = -3.
UP = np.array([1., 1., 1.])                               # moves the colour of all stone, set against photographs (README.md, "Colour")
LEDGE, LINE, CAP, EAVE = 7.76, 15.88, 16.55, 17.85         # ledge over the ground floor, thin line, capitals, gutter
G, GH, PL, PR = 5.85, 2.925, 4.15, 3.95                    # width of a gable bay and half of it, width of an open bay on the left and on the right
SINK = m.SINK
SILL, RISERS = .78, 5                                      # floor at the door above the pavement, steps up to it

def wall(u0, u1, z0, z1, d, holes=(), **k):
    """As in mason.py; low down, where the stones have worn edges, a sheet of mortar behind them."""
    if k.get('bevel', 1): k['bevel'] = .0016
    m.wall(u0, u1, z0, z1, d, holes, **k)
    if z0 < m.NEAR - .5 and k.get('bevel', 1): H = [[tuple(map(float, p)) for p in h] for h in holes]; m.mortar(u0, u1, z0, min(z1, m.NEAR + .08), d - m.DEEP - .002, [h if m.area(h) > 0 else h[::-1] for h in H])

def run(u0, u1, d, prof, **k):
    """A moulding along a wall from u0 to u1."""
    m.moulding([(u0, d), (u1, d)], prof, **k)

def strip(u0, u1, z0, z1, d0, d1):
    wall(u0, u1, z0, z1, d1); [cheek(u, d0 - .02, d1, z0, z1, s) for u, s in ((u0, -1), (u1, 1))]

LIP = [(0, LEDGE - .34), (.05, LEDGE - .32), (.07, LEDGE - .22), (.15, LEDGE - .14), (.20, LEDGE - .10), (.20, LEDGE - .03), (.06, LEDGE + .05), (0, LEDGE + .06)]
CROWN = [(0, CAP - .22), (.04, CAP - .20), (.06, CAP - .12), (.13, CAP - .06), (.16, CAP - .03), (.16, CAP + .02), (.05, CAP + .07), (0, CAP + .08)]
THIN = [(0, LINE - .06), (.05, LINE - .045), (.06, LINE), (.04, LINE + .04), (0, LINE + .05)]
FOOT = [(.0, 1.50), (.10, 1.50), (.10, 1.58), (.07, 1.62), (.05, 1.72), (0, 1.76)]

def meet(A, B, da=0., db=0.):
    """Where two walls meet, da and db metres before them: how far along the one and along the other."""
    def line(F, d): t = F['turn']*pi/2; U, D = np.array([cos(t), sin(t)]), np.array([sin(t), -cos(t)]); return np.array([F['x'], F['y']]) + D*d, U
    (p, u), (q, v) = line(A, da), line(B, db); s = np.linalg.solve(np.stack([u, -v], 1), q - p); return float(s[0]), float(s[1])

def chamfer(s):
    """The slanting wall between the front and a wing, with a small window and the great bracket above it. Its u = 0 lies under the middle of the bay."""
    n = 20.7; k = np.array([sin(radians(n)), -cos(radians(n))]); return dict(x=s*(BAY[0] + k[0]*.15), y=BAY[1] + k[1]*.15, turn=s*n/90)

def plinth(u0, u1, holes=(), d=0., drips=()):
    wall(u0, u1, DEEP, 1.52, d + .085, holes, drips=drips); run(u0 - .004*(u0 == -END_L), u1 + .004*(u1 == END_R), d, FOOT)          # at the ends of the wings the foot stands a hair before the side wall


# --- windows ---------------------------------------------------------------------------------------------------------------------------------
def star(u, z, r, d):
    """Six bent bars that make a star in a round window."""
    for i in range(6):
        a, b = radians(90 + 60*i), radians(90 + 60*i + 120); p, q = np.array([cos(a), sin(a)])*r, np.array([cos(b), sin(b)])*r; mid = (p + q)/2*.66; t = np.linspace(0, 1, 9)[:, None]; L = (1 - t)**2*p + 2*t*(1 - t)*mid + t**2*q; rib(L + [u, z], .055, d, .03, 'HeroWood', WOODS)

def lights(n, w, p, z0, z1, d, bars, sash=.05, kind=None):
    """n tall wooden windows side by side between stone posts; p: from middle to middle."""
    k = (int(dice.choice(CURTAIN)),) if kind is None else kind; e = (n - 1)/2
    for i in range(n): u = (i - e)*p; window(rect(u, w, z0, z1), d - .10, cols=(), bars=bars, frame=.075, sash=sash, wood=WOODS*dice.uniform(.9, 1.1), kind=k)
    for i in range(n - 1): u = (i - e + .5)*p; h = (p - w)/2; m.boxes([(u, d - .16, (z0 + z1)/2)], (2*h + .02, .36, z1 - z0 + .02), bevel=.02); turned(u, d + .02, [(.045, z0), (.045, z1)], 8, False)

GROUP = [(0, -.42), (0, -.14), (.03, -.10), (.075, -.10), (.10, -.14), (.13, -.14), (.17, -.04), (.21, .03), (.26, .03), (.29, -SINK)]
def group(n, w, p, half, z0, z1, bars, top, seeds):
    """The great window of the upper floor: lights between posts, a field of labyrinths above them, all in one moulded frame. The wall stands at d = 0."""
    d = -.18; foot = LEDGE + .02; edge([(half, foot), (half, top), (-half, top), (-half, foot)], GROUP, 0., shut=False, stone=1.1)
    lights(n, w, p, z0, z1, d, bars); box(-half - .01, half + .01, d - .34, d + .026, z1 + .004, z1 + .24, bevel=.01); run(-half, half, d + .02, [(0, z1 + .20), (.05, z1 + .22), (.09, z1 + .28), (.09, z1 + .33), (0, z1 + .38)])
    e = (n*p + w - p)/2
    if half - e > .02: [box(*sorted((s*e, s*(half + .01))), d - .34, d, z0, z1, bevel=0) for s in (-1, 1)]
    sheet(rect(0, 2*half, z1 + .22, top), [], d); lw = (2*half - .10)/n
    for i in range(n): u = -half + .05 + (i + .5)*lw; labyrinth(u - lw/2 + .06, u + lw/2 - .06, z1 + .55, top - .12, d)
    box(-half - .01, half + .01, d - .3, d + .10, z0 - .14, z0, bevel=.01); wall(-half, half, foot, z0 - .10, d, bevel=None); level(rect(0, 2*half + .5, -.55, -.004), LEDGE + .05); return m.grow(rect(0, 2*half, foot - .01, top), .24)

def lobes(half, foot, cz, r, lc, lr):
    """The line round a round window that stands on two half arches: from the right foot over the top to the left foot. lc: middle of a side arch."""
    dx, dz = lc[0], cz - lc[1]; D = hypot(dx, dz); a = (lr*lr - r*r + D*D)/(2*D); h = sqrt(max(lr*lr - a*a, 0)); ex, ez = -dx/D, dz/D; q = [(lc[0] + a*ex + s*h*ez, lc[1] + a*ez - s*h*ex) for s in (1, -1)]; q = max(q, key=lambda t: t[0])
    b = np.degrees(atan2(q[1] - lc[1], q[0] - lc[0])); e = np.degrees(atan2(q[1] - cz, q[0])); R = join([(half, foot)], arc(lc, lr, 0, b, 10), arc((0, cz), r, e, 90, 14)); return join(R, (R*[-1, 1])[::-1][1:])

HOOD = [(0, -.14), (0, -.04), (.04, .02), (.10, .02), (.13, -.03), (.18, .05), (.25, .05), (.28, -SINK)]
def rose(half, cz, r, outer, lc, lr, wins):
    """A round window with a star over a row of small windows, in one sunk field shaped like a clover leaf. Returns the hole for the wall."""
    foot = CAP + .06; level(rect(0, 2*(lc[0] + lr) + .3, -.50, -.004), CAP + .072); L = lobes(half, foot, cz, outer, lc, lr); O = closed(L); d = -.14; L = np.asarray(L, float); far = lambda c_, q: np.abs(np.hypot(*(L - c_).T) - q); i = int(np.argmin(far((0, cz), outer) + far(lc, lr) + (L[:, 0] < 0))); H_ = L[[min(np.hypot(*(q - L[e])) for e in (i, -1 - i)) > .36 or k in (i, len(L) - 1 - i) for k, q in enumerate(L)]];      # long pieces at the two inner corners, or the mitres overlap
    sheet(O, [disc(0, cz, r, 32), *wins], d); edge(H_, HOOD, 0., shut=False, stone=.7)
    window(disc(0, cz, r, 32), d - .14, cols=(), bars=(), frame=.06, wood=WOODS, kind=DARK); star(0, cz, r - .03, d - .15); edge(disc(0, cz, r, 32), [(0, -.24), (0, .0), (.03, .04), (.09, .05), (.13, .0)], d, stone=.6)
    for h in wins: window(h, d - .12, cols=(), bars=(), frame=.06, wood=WOODS, kind=DARK); edge(h, [(0, -.22), (0, .012), (.03, .012), (.035, -.004)], d)
    p = np.array(m.grow(O, .20)); p[np.abs(p[:, 1] - p[:, 1].min()) < 1e-6, 1] = foot; return p if len(p) == len(O) else O


def casement(o, d, rows, wood, kind, thin=(.51,), **k):
    """A wooden window in three parts, each with four small panes at the top. o: (middle, width, foot, head); rows: heights of the strong cross bars as shares, the last one under the small panes."""
    u, w, z0, z1 = o; h = z1 - z0; zs = z0 + rows[-1]*h; window(rect(u, w, z0, z1), d, cols=(1/3, 2/3), bars=(*rows, *thin, (rows[-1] + 1)/2), frame=.085, sash=.05, wood=wood, kind=kind, **k); KW = dict(mat='HeroWood', tone=wood*1.08, bevel=.006)
    [box(u + e*w/6 - .052, u + e*w/6 + .052, d - .03, d + .035, z0 + .04, z1 - .04, **KW) for e in (-1, 1)]; [box(u - w/2 + .04, u + w/2 - .04, d - .03, d + .028, z0 + q*h - .055, z0 + q*h + .055, **KW) for q in rows]
    [box(u + e*w/3 - .016, u + e*w/3 + .016, d - .03, d + .012, zs + .05, z1 - .06, **{**KW, 'bevel': 0}) for e in (-1, 0, 1)]

# --- a bay with a gable -------------------------------------------------------------------------------------------------------------------------------
APEX, SHOULDER = 22.73, (2.80, 17.95)
def slope_u(z): return SHOULDER[0]*(APEX - z)/(APEX - SHOULDER[1])

COPING = [(-.17, -.02), (-.17, .06), (-.11, .10), (-.03, .10), (.04, .05), (.06, .0), (.06, -.50), (-.10, -.52)]
def arched(half, z0, spring, high):
    p = gothic(0, 2*half, z0, spring, high, 14); p = p[p[:, 1] >= spring - 1e-6]; return p[np.argsort(-p[:, 0], kind='stable')]

RING = [(0, -.44), (0, -.16), (.04, -.10), (.10, -.10), (.14, -.16), (.20, -.16), (.25, -.05), (.33, -.03), (.37, -.07), (.42, -.07), (.47, .04), (.54, .05), (.60, -SINK)]
def ground_arch(half=1.10, z0=2.90, spring=5.45, high=1.28, door=False):
    """The pointed window of the ground floor with its rolls, its hood that swings up into a flower, and the hanging shafts beside it."""
    z = DEEP if door else z0; A = arched(half, z, spring, high); L = [(half, z), *map(tuple, A), (-half, z)]; edge(L, RING, 0., shut=False, stone=.7); O = gothic(0, 2*half, .25 if door else z0, spring, high, 14)
    if door:
        zb = 3.35; window(np.array([p for p in gothic(0, 2*half, zb, spring, high, 14)]), -.40, cols=(.25, .5, .75), bars=(.25, .5), frame=.08, wood=WOODS); leaves(half, .22, zb, -.40)
        box(-half - .4, half + .4, -.5, .55, DEEP, .22, mat='HeroStep', bevel=.015); box(-half - .4, half + .4, .5, .90, DEEP, .11, mat='HeroStep', bevel=.015)
    else:
        window(O, -.30, cols=(.33, .67), bars=(.30, .62), frame=.08, sash=.06, wood=WOODS*1.25, kind=DARK); box(-half - .62, half + .62, -.42, .14, z0 - .17, z0, bevel=.02)
    R = half + .66; hi = high + .62; q = arched(R, 0, spring, hi); q = q[q[:, 0] > .52*R]; tip = LEDGE + .34; a = q[-1]; t = q[-1] - q[-2]; t = t/np.hypot(*t); s = np.linspace(0, 1, 9)[1:, None]
    mid = a + t*.55; bend = (1 - s)**2*a + 2*s*(1 - s)*mid + s**2*np.array([.05, tip]); R_ = join([(R, spring)], q, bend); H = join(R_, (R_*[-1, 1])[::-1])
    edge(H, [(-.09, -SINK), (-.09, .08), (-.03, .15), (.04, .15), (.09, .08), (.09, -SINK)], 0., shut=False, stone=.8)
    for x in (-1, 1):
        for i in (3, 8, 13): p = R_[min(i, len(R_) - 3)]; v = R_[min(i + 1, len(R_) - 2)] - p; o = np.degrees(atan2(-v[1], v[0]))*0 + np.degrees(atan2(-(v[1]), -(-v[0]))); o = -np.degrees(atan2(v[1], -v[0]))*.55; grow(g.crocket(), x*p[0], .10, p[1], x*o, .82, mirror=x < 0)
        turned(x*R, .10, [(.12, spring - 1.20), (.085, spring - 1.15), (.09, spring - .16), (.15, spring - .10), (.13, spring - .02)], 10, False); g.set_(g.corbel(), x*R, .09, spring - 1.18, scale=.62, tone=m.TRIM)
    turned(0, .16, [(.10, tip - .10), (.085, tip + .55)], 8, False); g.set_(g.fleuron(), 0, .16, tip + .45, scale=1.05, tone=m.TRIM); o = m.grow(gothic(0, 2*half, z - (1 if door else 0), spring, high, 14), .48); o[:, 1] = np.maximum(o[:, 1], (z - 2 if door else z - .02)); return o

def leaves(half, z0, z1, d):
    """Two carved leaves of a wooden door."""
    box(-half, half, d - .08, d + .04, z1 - .12, z1 + .05, mat='HeroWood', tone=WOODS); box(-.05, .05, d - .085, d - .05, z0, z1 - .09, mat='HeroWood', tone=WOODS*.5, bevel=0)
    for s in (-1, 1):
        a, b = sorted((s*.012, s*half)); box(a, b, d - .09, d - .03, z0, z1 - .10, mat='HeroWood', tone=OAK, bevel=.006); w = b - a; u = (a + b)/2; H = z1 - .1 - z0
        for f0, f1 in ((.06, .20), (.24, .36), (.42, .95)):
            r = rect(u, w - .30, z0 + H*f0, z0 + H*f1); edge(r, [(-.05, -.004), (-.045, .018), (-.015, .03), (.015, .018), (.02, -.004)], d - .03, 'HeroWood', OAK*1.15); lo, hi = r[0], r[2]; relief(lo[0] + .05, hi[0] - .05, lo[1] + .05, hi[1] - .05, g.vine(lo[0] + .05, hi[0] - .05, lo[1] + .05, hi[1] - .05, 5), d - .03, .014, .022, 'HeroWood', OAK*1.15, sink=.003)
        box(s*.10 - .03, s*.10 + .03, d - .03, d + .05, z0 + H*.40, z0 + H*.46, mat='HeroGold', tone=GOLD*.5, bevel=.008)

def balcony(half, n, z0=8.24, z1=9.36, d=-.06):
    """The carved front below a window: pointed lights with a whirl over each pair, a rail, a small spire at both ends."""
    p = 2*half/n; H = [g.trefoil_light(-half + (i + .5)*p, p*.62, z0 + .10, z0 + .66) for i in range(n)]; q = p*.36
    for i in range(1, n, 2): u = -half + i*p; H += g.swirl(u, z0 + .80, q*.72, 2, 60*i, 1, bar=.13, twist=2.6)
    for i in range(0, n + 1, 2): u = -half + i*p; a, b = max(u - q*.62, -half + .03), min(u + q*.62, half - .03); H.append(closed(np.array([(a, z0 + .92), ((a + b)/2 if 0 < i < n else (a if i == 0 else b), z0 + .60), (b, z0 + .92)])))
    plate(rect(0, 2*half + .02, z0, z1 - .10), H, d - .10, d + .02, .012); sheet(rect(0, 2*half + .02, z0, z1 - .08), [], d - .09, tone=m.TRIM*.62)
    box(-half - .22, half + .22, -.30, .13, z1 - .12, z1, bevel=.015); box(-half - .22, half + .22, -.30, .11, z0 - .14, z0 + .02, bevel=.015); [pinnacle(s*(half + .36), .10, z0 - .30, 1.95, .19) for s in (-1, 1)]; [box(s*(half + .36) - .12, s*(half + .36) + .12, -.02, .21, z0 - .42, z0 - .28, bevel=.01) for s in (-1, 1)]

@lru_cache(None)
def maiden():
    """A young face in a wreath of vine flowers, .54 wide and .74 high; z = 0 its nose."""
    k = b.clay((-.31, -.05, -.46), (.31, .36, .34), .0115); w = b.way
    b.many(k, [egg((0, .10, .02), (.098, .13, .135)), egg((0, .13, -.085), (.058, .085, .060))], .03)
    b.many(k, w([(0, .222, .055), (0, .240, .015), (0, .262, -.018)], [.012, .013, .019]), .010); b.many(k, [egg((0, .222, -.062), (.026, .012, .008)), egg((0, .216, -.080), (.021, .013, .008))], .005)
    for s in (-1, 1):
        k.cut(egg((s*.042, .238, .034), (.026, .022, .014)), .008); k.add(egg((s*.042, .206, .034), (.018, .016, .011)), .003); b.many(k, w([(s*.014, .226, .056), (s*.045, .226, .066), (s*.082, .185, .052)], [.007, .009, .006]), .006)
        b.many(k, w([(s*.02, .17, .15), (s*.10, .15, .11), (s*.135, .10, .01), (s*.15, .07, -.10)], [.034, .040, .036, .022]), .012)
        for x, z, r in ((.075, .235, .085), (.195, .165, .080), (.225, .035, .078), (.205, -.095, .074), (.125, -.215, .078)):
            for i in range(5): t = tau*i/5 + x*9; k.add(egg((s*x + r*.56*cos(t), .105, z + r*.56*sin(t)), (r*.42, .040, r*.42)), .012)
            k.cut(egg((s*x, .155, z), (r*.24, .035, r*.24)), .006)
    for i in range(5): t = tau*i/5 + .3; k.add(egg((.042*cos(t), .09, -.345 + .042*sin(t)), (.032, .036, .032)), .012)
    b.many(k, w([(0, .06, -.16), (0, .07, -.34)], [.05, .02]), .02); return k.skin(3600)

def column(u, low=True, high=True, d=.0, pin=False):
    """What stands between two bays: a strip with a round shaft, from the ledge past two capitals; a hanging shaft or a flower below the ledge."""
    strip(u - .27, u + .27, LEDGE, EAVE - .02, d - .02, d + .07); shaft(u, d + .20, LEDGE + .04, CAP - .18, .165, cap=.44, base=.42); box(u - .34, u + .34, d, d + .46, CAP - .19, CAP + .02, bevel=.02); box(u - .30, u + .30, d, d + .41, CAP + .01, CAP + .08, bevel=.01)
    shaft(u, d + .17, CAP + .08, EAVE - .10, .13, cap=.34, foot=False); box(u - .30, u + .30, d - .1, d + .38, EAVE - .11, EAVE + .06, bevel=.02); m.moulding([(u - .30, d), (u - .30, d + .40), (u + .30, d + .40), (u + .30, d)], [(o*.9, z) for o, z in LIP], stone=2.); box(u - .29, u + .29, d - .05, d + .39, LEDGE - .335, LEDGE + .05, bevel=0)
    if low: shaft(u, d + .19, 5.20, LEDGE - .30, .12, cap=.36, base=.22); box(u - .24, u + .24, d - .02, d + .42, 5.02, 5.21, bevel=.02); g.set_(g.corbel(), u, d + .18, 5.03, scale=(1.1, 1., 1.), tone=m.TRIM)
    else: g.set_(g.corbel(), u, d + .16, LEDGE - .33, scale=(1.5, 1.25, 1.45), tone=m.TRIM); b.put(maiden(), u, d + .24, LEDGE - .64, tone=m.TRIM, dirt=.45)     # a face among flowers
    if pin: pinnacle(u, d + .066, EAVE + .05, 2.35, .36)
    elif high: post(u, d + .06, EAVE + .05, 21.30, .34)

def gable(u0, seed=0, door=False, low=True):
    """One bay with a pointed gable, 5.85 m wide; its columns are laid by the wing."""
    with at(u0, 0):
        hole = ground_arch(door=door); W = group(3, .88, 1.07, 1.64, 9.50, 13.37, (.20, .40, .60, .645 + .0), 15.62, seed); q = .84
        wins = [closed(join([(s*.69, CAP + .09), (s*(.69 + q), CAP + .09)], [(s*(.69 + q*cos(t)), CAP + .16 + q*sin(t)) for t in np.linspace(0, pi/2, 9)])) for s in (-1, 1)] + [rect(0, .80, CAP + .09, CAP + .90)]
        O = rose(1.94, 18.38, .64, 1.02, (.93, 16.80), 1.01, wins); base = [] if door else [rect(x, .95, .50, 1.02) for x in (-1.0, 1.0)]
        if door: plinth(-GH, -1.55); plinth(1.55, GH)
        else: plinth(-GH, GH, base, drips=[(-1.7, 1.7, 2.7, .5, .7)]); [cellar(h) for h in base]
        wall(-GH, GH, 1.52, CAP - .05, 0., [hole, W], drips=[(-GH, GH, LEDGE - .30, .45, .7), (-GH, GH, CAP - .15, .35, .8), (-1.7, 1.7, 2.75, .5, .6)], salt=seed)
        top = [(-GH, CAP - .05), (GH, CAP - .05), (GH, EAVE), (SHOULDER[0], SHOULDER[1]), (0, APEX), (-SHOULDER[0], SHOULDER[1]), (-GH, EAVE)]; blocks(top, [O], 0., drips=[(-GH, GH, 20.5, .3, .6)], salt=seed + 4)
        run(-GH, GH, 0., LIP); run(-GH, GH, 0., CROWN); run(-GH, GH, 0., THIN)
        for s in (-1, 1): turned(s*2.36, .0, [(.05, LEDGE + .05), (.05, LINE)], 8, False)
        balcony(1.62, 4); P = [(SHOULDER[0] + .02, SHOULDER[1] - .1), (0, APEX), (-SHOULDER[0] - .02, SHOULDER[1] - .1)]; edge(P, COPING, 0., shut=False, stone=.9); sheet([(SHOULDER[0], SHOULDER[1] - .5), (0, APEX), (-SHOULDER[0], SHOULDER[1] - .5)], [], -.46, look=-1); [sheet(rect(s*(GH - .16), .5, 17.45, 18.02), [], -.462, look=-1) for s in (-1, 1)]
        zb = 20.55; e = slope_u(zb); run(-e, e, 0., [(0, zb - .10), (.05, zb - .08), (.08, zb), (.02, zb + .05), (0, zb + .06)]); carved([(-e + .28, zb + .16), (e - .28, zb + .16), (0, APEX - .48)], 0., .07, seed); m.solid([(-.27, zb + .18), (.27, zb + .18), (.27, zb + 1.15), (-.27, zb + 1.15)], 0., .11)
        for s in (-1, 1):
            crockets((s*slope_u(19.0), 19.0), (s*slope_u(APEX - .35), APEX - .35), -.16, 4, .95, s); k = lambda z: slope_u(z) - .05
            plate([(s*x, z) for x, z in ((k(20.66), 20.66), (2.80, 20.66), (2.80, 19.30), (2.70, 19.30), (2.66, 19.72), (2.60, 19.84), (2.46, 19.86), (2.44, 20.12), (2.30, 20.30), (2.08, 20.34), (1.90, 20.24), (1.84, 20.02), (1.80, 19.92), (k(19.86), 19.86))], [], -.24, .0, .012, back=True); box(*sorted((s*k(20.7), s*2.85)), -.28, .05, 20.60, 20.74, bevel=.01)
        turned(0, -.18, [(.20, APEX - .20), (.20, APEX + .10), (.13, APEX + .20), (.12, APEX + .50), (.20, APEX + .58), (.10, APEX + .66)], 8, True); g.set_(g.fleuron(), 0, -.18, APEX + .55, scale=(1.05, 1.05, 1.1), tone=m.TRIM); turned(0, -.18, [(.075, APEX + 1.5), (.02, APEX + 2.25)], 6, False); balls([(0, -.18, APEX + 1.62), (0, -.18, APEX + 1.88)], [.10, .075], 8)

def cellar(h):
    """A low window of the cellar behind iron bars."""
    lo, hi = np.array(h[0]), np.array(h[2]); m.around(h, [(0, -.22), (0, .0)], .085, skip_foot=False); window(h, -.02, cols=(.5,), bars=(), frame=.05, wood=WOODS*.8, deep=.05, kind=DARK)
    for i in range(1, 6): u = lo[0] + (hi[0] - lo[0])*i/6; tube([(u, .05, lo[1] - .02), (u, .05, hi[1] + .02)], .011, 6, tone=IRON)


# --- the open bays ----------------------------------------------------------------------------------------------------------------------------------------
def solid_bars(lines, wide, d, thick, tone=None):
    """Tracery bars closed on all sides. Lines: (points, closed?)."""
    for i, (p, shut) in enumerate(lines): e = .0015*(i % 4); h = wide/2; edge(p, [(-h, -thick - e), (-h, -h*.5 + e), (-h*.35, e), (h*.35, e), (h, -h*.5 + e), (h, -thick - e), (-h, -thick - e)], d, tone=tone, shut=shut)

def loggia(u0, pitch, seed=0):
    """One bay of the gallery: two crossing pointed arches on a thin column with a whirling light between them; a room with a glass door behind; a straight window below."""
    a = pitch/2 - .50; z0, zs, top = LEDGE + .28, 13.40, 15.55; back = -2.0; t = m.TRIM
    with at(u0, 0):
        O = rect(0, 2*a, z0, top); w = rect(0, 2.55, 2.85, 6.50); cel = [rect(x, .95, .50, 1.02) for x in (-.62, .62)]; plinth(-pitch/2, pitch/2, cel, drips=[(-1.5, 1.5, 2.6, .5, .7)]); [cellar(h) for h in cel]
        wall(-pitch/2, pitch/2, 1.52, EAVE + .06, 0., [m.grow(O, .20), m.grow(w, .16)], drips=[(-pitch/2, pitch/2, LEDGE - .30, .45, .7), (-pitch/2, pitch/2, CAP - .15, .35, .7), (-1.5, 1.5, 2.7, .5, .6), (-pitch/2, pitch/2, EAVE - .15, .35, .5)], salt=seed)
        edge(w, [(0, -.32), (0, -.03), (.05, .03), (.10, .03), (.13, -.02), (.19, .05), (.22, -SINK)], 0., stone=.9); casement((0, 2.55, 2.85, 6.50), -.22, (.33, .73), WOODS*1.25, DARK + (2, 3, 10, 26)); box(-1.55, 1.55, -.3, .13, 2.68, 2.86, bevel=.02)
        edge(O, [(0, -.62), (0, -.06), (.05, .0), (.10, .0), (.13, -.05), (.18, .05), (.24, .05), (.27, -SINK)], 0., stone=1.)
        run(-pitch/2, pitch/2, 0., LIP); run(-pitch/2, pitch/2, 0., CROWN); run(-pitch/2, pitch/2, 0., THIN); run(-pitch/2, pitch/2, 0., [(0, EAVE - .34), (.05, EAVE - .30), (.08, EAVE - .20), (0, EAVE - .16)])
        # the room behind
        cheek(-a - .30, back, -.02, z0 - .05, top + .25, 1, tone=t*.86); cheek(a + .30, back, -.02, z0 - .05, top + .25, -1, tone=t*.86); level(rect(0, 2*a + .62, back, -.02), top + .25, tone=t*.8, up=False); level(rect(0, 2*a + .62, back, -.02), z0 + .026, tone=t*.75); D = rect(-.04 if seed % 2 else .04, 2.70, z0 + .02, 12.95); wall(-a - .31, a + .31, z0 - .02, top + .27, back, [m.grow(D, .14)], bevel=None, tint=.90)
        edge(D, [(0, -.26), (0, .02), (.04, .05), (.12, .05), (.16, -.01)], back); window(D, back - .14, cols=(1/3, 2/3), bars=(.27, .52, .77), frame=.12, sash=.05, wood=WOODS*.85, kind=DARK); x_ = D[0][0] + 1.35; KW = dict(mat='HeroWood', tone=WOODS*.8, bevel=.008)
        [box(x_ + e*.45 - .10, x_ + e*.45 + .10, back - .17, back - .08, z0 + .03, 12.92, **KW) for e in (-1, 1)]; box(x_ - 1.32, x_ + 1.32, back - .17, back - .09, z0 + .77*(12.95 - z0) - .10, z0 + .77*(12.95 - z0) + .10, **KW)
        for s in (-1, 1): sheet([(s*a, z0), (s*(a + .31), z0), (s*(a + .31), top + .26), (s*a, top + .26)], [], -.60, look=-1, tone=t*.7)
        sheet(rect(0, 2*a, top, top + .26), [], -.60, look=-1, tone=t*.7)
        # tracery
        L = []; hi = top - .02
        for s in (-1, 1):
            f = lambda x0, x1, bow: [(x0 + (x1 - x0)*(1 - cos(q))*1., zs + (hi - zs)*sin(q)*bow + (hi - zs)*(1 - bow)*q/(pi/2)) for q in np.linspace(0, pi/2, 12)]
            L += [(np.array(f(s*(a - .04), s*a*.20, .9)), False), (np.array(f(s*.05, s*a*.86, .9)), False)]
        solid_bars(L, .155, -.06, .24); q = .40; cz = top - .56; ring = [(arc((0, cz), q + .035, 0, 360, 28), True)]; solid_bars(ring, .10, -.045, .22); plate(arc((0, cz), q, 0, 360, 28), g.swirl(0, cz, q, 4, 30 + 40*(seed % 3), 1 if seed % 2 else -1), -.22, -.08, .012, back=True, rim=False)
        shaft(0, -.18, 9.34, zs + .02, .085, cap=.24, base=.20); box(-.156, .156, -.336, -.024, zs - .006, zs + .10, bevel=.01)
        for s in (-1, 1): shaft(s*(a - .06), -.18, 9.16, zs + .02, .075, cap=.22, base=.16); box(*sorted((s*(a - .206), s*(a + .026))), -.326, -.034, zs - .006, zs + .09, bevel=.01)
        # rail
        box(-.17, .17, -.36, .02, z0 - .026, 9.24, bevel=.012); box(-.20, .20, -.39, .05, 9.22, 9.36, bevel=.012)
        for s in (-1, 1):
            b0, b1 = sorted((s*.16, s*(a + .01))); mid = (b0 + b1)/2; k = (b1 - b0)/2; r = min(.33, k/2 - .02); hz = z0 + .54; H = [h for e in (-1, 1) for h in g.swirl(mid + e*k/2*.98, hz, r, 2, 60*e, e, bar=.10, twist=2.9)]; plate(rect(mid, b1 - b0, z0 + .10, 9.06), H, -.26, -.10, .012, back=True); box(b0, b1, -.30, -.04, 9.04, 9.18, bevel=.012); box(b0, b1, -.32, .0, z0 - .02, z0 + .12, bevel=.012)

def gutter(u0, u1, d=.0):
    """The zinc gutter along the eaves of the open bays."""
    m.moulding([(u0, d), (u1, d)], [(-.45, EAVE - .02), (.16, EAVE - .02), (.24, EAVE + .06), (.24, EAVE + .15), (.19, EAVE + .15), (.17, EAVE + .09), (-.45, EAVE + .22), (-.45, EAVE - .02)], mat='HeroRoof', stone=4., tint=EDGE)

def pipe(u, d, z1=EAVE - .15, foot=.12):
    """A drainpipe with its zinc head like a vase, bending round the ledge."""
    tube([(u, d + .13, z1), (u, d + .13, LEDGE + .55), (u, d + .34, LEDGE + .12), (u, d + .34, LEDGE - .40), (u, d + .12, LEDGE - .75), (u, d + .12, 1.95), (u, d + .22, 1.65), (u, d + .22, .35), (u, d + .34, foot)], .058, 8, tone=PIPE); [turned(u, d + y, [(.075, z), (.075, z + .05)], 8, True, 'HeroPaint', PIPE*.8) for z, y in ((14.4, .13), (12.2, .13), (10., .13), (5.6, .12), (3.6, .12))]
    turned(u, d + .15, [(.06, z1 - .30), (.10, z1 - .10), (.17, z1 + .30), (.21, z1 + .42), (.16, z1 + .50), (.19, z1 + .72), (.21, z1 + .84), (.13, z1 + .92), (.10, z1 + 1.05), (.03, z1 + 1.25)], 12, False, 'HeroPaint', lin('78878c'))

def attic(u0, u1, mids, depth, back=-.95, z1=20.62):
    """The low storey behind the gutter: three-part wooden windows, a dark zinc edge, a strip of zinc before the windows."""
    H = [rect(x, 1.50, 18.24, 20.36) for x in mids]; wall(u0, u1, EAVE, z1, back, [m.grow(h, .1) for h in H], bevel=None);
    for x, h in zip(mids, H): casement((x, 1.50, 18.24, 20.36), back - .12, (.66,), WOODS*1.2, DARK + (2, 10), thin=(.33,)); m.around(h, [(0, -.24), (0, .03), (.10, .03), (.13, 0)], back, skip_foot=False, stone=1.)
    m.moulding([(u0 - .02, back), (u1 + .02, back)], [(0, z1 - .08), (.10, z1), (.30, z1 + .06), (.34, z1 + .20), (.28, z1 + .22), (-.4, z1 + .26)], mat='HeroRoof', stone=4., tint=EDGE)
    # the roof of zinc sheets climbs to the back; two small chimneys stand on it
    top = z1 + 1.7; mid = back - 7.; seamed(u0, u1, back + .28, z1 + .23, mid, top); level([(u0, mid + .02), (u1, mid + .02), (u1, depth), (u0, depth)], top, 'HeroRoof', SILVER*.8, tile=3.); seamed(u0, u1, -.25, EAVE + .17, back + .06, EAVE + .36)
    for x in (u0 + (u1 - u0)*.18, u0 + (u1 - u0)*.72): box(x - .22, x + .22, mid - .3, mid + .2, top - .6, top + .55, mat='HeroRoof', tone=SILVER, bevel=0); box(x - .14, x + .14, mid - .2, mid + .1, top + .5, top + .95, mat='HeroRoof', tone=SILVER*.4, bevel=0); box(x - .20, x + .20, mid - .27, mid + .17, top + .95, top + 1.02, mat='HeroRoof', tone=SILVER*.6, bevel=0)
    for u, e in ((u0, -1), (u1, 1)): P = [(back, EAVE), (back, z1 + .22), (back + .28, z1 + .225), (mid, top - .002), (depth, top - .002), (depth, EAVE)]; m.put('HeroRoof', [(u, *q) for q in P], [(e, 0, 0)]*6, [(0, 1, 3), (1, 2, 3), (0, 3, 4), (0, 4, 5)], np.array(P)/m.TILE, SILVER*.75)
    with at((u0 + u1)/2, -depth, 2):
        a = (u1 - u0)/2; H = [rect((i - 1)*a*.62, 1.3, 18.3, 20.1) for i in range(3)]; wall(-a, a, 17.5, top, 0., H, bevel=None, joint=False, tint=.9)
        for h in H: window(h, -.18, cols=(.5,), bars=(.7,), wood=WOODS); m.around(h, [(0, -.28), (0, .0)], 0., stone=2., skip_foot=False)

def seamed(u0, u1, d0, z0, d1, z1, step=.55):
    """A sloping roof of zinc sheets with standing seams, from the edge (d0, z0) up to (d1, z1) behind it."""
    n = np.array([z1 - z0, d0 - d1]); n = n/np.hypot(*n); k = max(1, round((u1 - u0)/step)); X = np.linspace(u0, u1, k + 1); T = SILVER*.85
    for a_, b_ in zip(X[:-1], X[1:]): m.put('HeroRoof', [(a_, d0, z0), (b_, d0, z0), (b_, d1, z1), (a_, d1, z1)], [(0, n[0], n[1])]*4, [(0, 1, 2), (0, 2, 3)], np.array([(a_, 0), (b_, 0), (b_, 3), (a_, 3)])/m.TILE + dice.random(2), T*dice.uniform(.90, 1.08))
    m.put('HeroRoof', [(u, d - n[0]*.015, z - n[1]*.015) for u, d, z in ((u0, d0, z0), (u1, d0, z0), (u1, d1, z1), (u0, d1, z1))], [(0, *n)]*4, [(0, 1, 2), (0, 2, 3)], np.zeros((4, 2)), T*.4)
    for x in X[1:-1]:
        A, B = np.array([d0, z0]), np.array([d1, z1]); h = n*.045; w = .013; P = lambda s_, q, up: (x + s_*w, *(q + h*up - n*.004*(1 - up)))
        for s_ in (-1, 1): m.put('HeroRoof', [P(s_, A, 0), P(s_, B, 0), P(s_, B, 1), P(s_, A, 1)], [(s_, 0, 0)]*4, [(0, 1, 2), (0, 2, 3)], np.zeros((4, 2)), T*.8)
        m.put('HeroRoof', [P(-1, A, 1), P(1, A, 1), P(1, B, 1), P(-1, B, 1)], [(0, *n)]*4, [(0, 1, 2), (0, 2, 3)], np.zeros((4, 2)), T); [m.put('HeroRoof', [P(-1, Q, 0), P(1, Q, 0), P(1, Q, 1), P(-1, Q, 1)], [(0, e, 0)]*4, [(0, 1, 2), (0, 2, 3)], np.zeros((4, 2)), T*.8) for Q, e in ((A, 1), (B, -1))]

def end_pier(u0, u1):
    """The narrow end of the left wing: two columns, a small gabled field and an open arch high up between them."""
    c_ = (u0 + u1)/2; plinth(u0, u1); wall(u0, u1, 1.52, EAVE + .1, 0., salt=9, drips=[(u0, u1, LEDGE - .3, .4, .7)]); run(u0, u1, 0., LIP); run(u0, u1, 0., CROWN); run(u0, u1, 0., THIN); run(u0, u1, 0., [(0, EAVE - .14), (.10, EAVE - .08), (.14, EAVE + .02), (0, EAVE + .08)])
    level([(u0, -.46), (u1, -.46), (u1, 0), (u0, 0)], EAVE + .003); a = (u1 - u0)/2 - .02; blocks([(c_ - a, EAVE), (c_ + a, EAVE), (c_ + a, 18.75), (c_, 19.35), (c_ - a, 18.75)], [], -.02); edge([(c_ + a, 18.70), (c_, 19.32), (c_ - a, 18.70)], [(-.12, -.02), (-.12, .05), (-.02, .08), (.04, .04), (.05, -.36), (-.05, -.38)], -.02, shut=False); sheet([(c_ - a, EAVE), (c_ + a, EAVE), (c_ + a, 18.75), (c_, 19.35), (c_ - a, 18.75)], [], -.36, look=-1); [cheek(c_ + s*a, -.36, -.02, EAVE - .1, 18.76, s) for s in (-1, 1)]
    h = gothic(c_, 2*a - .50, 19.0, 19.62, .55, 8); low = [p for p in h if p[1] > 19.55]; low = sorted(low, key=lambda p: -p[0]); plate([(c_ - a, 20.78), (c_ - a, 19.2), *[(2*c_ - x, z) for x, z in low], (c_ + a, 19.2), (c_ + a, 20.78)][::1], [], -.24, 0., .012, back=True); box(c_ - a - .1, c_ + a + .1, -.28, .05, 20.70, 20.86, bevel=.01)


# --- the wings --------------------------------------------------------------------------------------------------------------------------------------------
END_R, END_L = 3*G + 6*PR + .36, G + 2*PL + 1.38 + .36; DEPTH_R, DEPTH_L = 19.4, 17.9
def core(u, d, z0=DEEP, z1=EAVE - .02):
    """Mortar behind the line where two walls meet, so that no look slips through the open joint."""
    turned(u, d, [(.09, z0), (.09, z1)], 8, False, tone=m.MORTAR)

def right_wing():
    with at(**RIGHT):
        X = [0, G, G + PR, G + 2*PR, G + 3*PR, 2*G + 3*PR, 2*G + 4*PR, 2*G + 5*PR, 2*G + 6*PR, 3*G + 6*PR]
        for i, u in enumerate(X): column(u, low=i in (0, 1, 4, 5, 8, 9), pin=i in (2, 3, 6, 7))
        for i, (a, door) in enumerate(((0, False), (G + 3*PR, False), (2*G + 6*PR, True))): gable(a + GH, 11 + i, door)
        for j, a in enumerate((G, 2*G + 3*PR)):
            for i in range(3): loggia(a + (i + .5)*PR, PR, 20 + 3*j + i)
            gutter(a + .32, a + 3*PR - .32); attic(a - .2, a + 2.45*PR, [a + 1.35, a + 3.2, a + 5.15, a + 7.0], -11.); pipe(a + .40, .02); pipe(a + 3*PR - .40, .02)
        e = 3*G + 6*PR; plinth(e, END_R); wall(e, END_R, 1.52, EAVE, 0.); run(e, END_R + .012, 0., LIP); run(e, END_R + .012, 0., CROWN); a, b = meet(chamfer(1), RIGHT)[1], meet(chamfer(1), RIGHT, .085, .085)[1]; plinth(b, 0); wall(a, 0, 1.52, EAVE, 0.); [run(a - .02, 0, 0., q) for q in (LIP, CROWN, THIN)]; pipe(-.55, .02)
        cheek(END_R, 0, -DEPTH_R, DEEP, EAVE, 1); cheek(END_R, 0, .085, DEEP, 1.52, 1); level([(e - .35, -.45), (END_R, -.45), (END_R, 0), (e - .35, 0)], EAVE); [core(u, -.092) for u in (*X, END_R - .092)]

def left_wing():
    with at(**LEFT):
        E = G + 2*PL; X = [0, G, G + PL, E, E + 1.38]
        for i, u in enumerate(X): column(-u, low=i in (0, 1), pin=i == 2)
        gable(-GH, 14)
        for i in range(2): loggia(-(G + (i + .5)*PL), PL, 30 + i)
        gutter(-E + .32, -G - .32); attic(-E - .2, -G + .2, [-G - 1.85, -G - 3.72, -G - 5.60], -11.); pipe(-G - .40, .02); pipe(-E + .40, .02); end_pier(-E - 1.38, -E)
        e = E + 1.38; plinth(-END_L, -e); wall(-END_L, -e, 1.52, EAVE, 0.); run(-END_L - .012, -e, 0., LIP); run(-END_L - .012, -e, 0., CROWN); a, b = meet(chamfer(-1), LEFT)[1], meet(chamfer(-1), LEFT, .085, .085)[1]; plinth(0, b); wall(0, a, 1.52, EAVE, 0.); [run(0, a + .02, 0., q) for q in (LIP, CROWN, THIN)]; pipe(.55, .02)
        cheek(-END_L, 0, -DEPTH_L, DEEP, EAVE, -1); cheek(-END_L, 0, .085, DEEP, 1.52, -1); level([(-END_L, -.45), (-e + .35, -.45), (-e + .35, 0), (-END_L, 0)], EAVE); [core(-u, -.092) for u in (*X, END_L - .092)]

def spot(*F):
    """From the axes of a wall (u along it, y behind it) to those of the first model, through all the frames around it."""
    def f(u, y):
        for w in F[::-1]: t = w['turn']*pi/2; u, y = w['x'] + u*cos(t) - y*sin(t), w['y'] + u*sin(t) + y*cos(t)
        return u, y
    return f

def hull():
    """The plain shape that cars bump into."""
    o = spot(ROOT); r, l = spot(ROOT, RIGHT), spot(ROOT, LEFT); P = lambda f, pts, z0, z1: m.hull_prism([f(*q) for q in pts], z0, z1); R = lambda f, a, b, y0, y1, z0, z1: P(f, [(a, y0), (b, y0), (b, y1), (a, y1)], z0, z1)
    R(o, -HALF - .09, HALF + .09, -.09, 6., DEEP, 18.); P(o, [(-4.13, .0), (4.13, .0), (4.13, 1.), (-4.13, 1.)], 18., 19.9); R(o, -3.1, 3.1, -.2, .8, 19.9, 22.2); R(o, -3.1, -2.5, -.25, .6, 22.2, 25.3); R(o, 2.5, 3.1, -.25, .6, 22.2, 25.3); R(o, -.5, .5, -.35, .6, 22.2, 27.5)
    for s in (-1, 1): f = spot(ROOT, chamfer(s)); P(f, [(s*-1.3, -.09), (s*1.72, -.09), (s*1.5, 5.), (s*-1.3, 5.)][::s], DEEP, 18.); c_ = [((BAY[2] + .2)/cos(pi/8)*sin(radians(s*(40 + 22.5 + 45*i))), -(BAY[2] + .2)/cos(pi/8)*cos(radians(s*(40 + 22.5 + 45*i)))) for i in range(8)]; m.hull_prism([o(s*BAY[0] + x, BAY[1] + y) for x, y in c_], 6.9, 21.); m.hull_prism([o(s*BAY[0] + x*.3, BAY[1] + y*.3) for x, y in c_], 21., 24.6)
    R(r, -1.0, END_R, -.09, DEPTH_R, DEEP, EAVE); R(r, 0, END_R, -.45, .3, LEDGE - .3, CAP); R(l, -END_L, 1., -.09, DEPTH_L, DEEP, EAVE); m.hull_prism([l(-END_L, DEPTH_L), l(1, DEPTH_L), o(8.5, 22), o(7.59, 28.88)], DEEP, EAVE); R(l, -END_L, 0, -.45, .3, LEDGE - .3, CAP); m.hull_prism([o(-6, 5), o(6, 5), o(7, 13), o(-7, 13)], DEEP, EAVE)
    for f, U in ((r, (GH, 2*GH + 3*PR + GH, 4*GH + 6*PR + GH)), (l, (-GH,))):
        for u in U: R(f, u - 2.8, u + 2.8, -.1, 8.5, EAVE, 19.6); R(f, u - 1.8, u + 1.8, -.1, 8.5, 19.6, 21.2); R(f, u - .7, u + .7, -.1, 8.5, 21.2, 22.7)
    for a in (G, 2*G + 3*PR): R(r, a - .1, a + 3*PR + .1, .9, 11.9, EAVE, 20.7)
    R(l, -G - 2*PL - .1, -G + .1, .9, 11.9, EAVE, 20.7); R(l, -G - 2*PL - 1.6, -G - 2*PL + .2, -.25, .35, EAVE, 21.2)
    f = lambda q, z0, z1: m.hull_prism([o(-.15 + q/cos(pi/8)*sin(radians(22.5 + 45*i)), 6.12 - q/cos(pi/8)*cos(radians(22.5 + 45*i))) for i in range(8)], z0, z1); f(4.6, 17.9, 21.); f(3.4, 21., 24.); f(3.0, 24., 30.); f(1.4, 30., 33.); f(.7, 33., 37.)
    n = RISERS
    for i in range(n): a_, b_ = 2.62 + .34*i, 1.42 + .34*i; m.hull_prism([o(a_*cos(t), -b_*sin(t)) for t in np.linspace(0, pi, 9)] + [o(-a_, .6), o(a_, .6)], -1. if i < n - 1 else DEEP, SILL*(1 - i/n) - .08)
    for i, (x0, d0, z) in enumerate(((1.6, .55, .22), (1.6, .9, .11))): R(r, 4*GH + 6*PR + GH - x0, 4*GH + 6*PR + GH + x0, -d0, .4, DEEP, z - .08)
