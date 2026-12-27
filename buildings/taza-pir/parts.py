"""Pieces of the Taza Pir Mosque that are used many times: walls, windows, the hanging cornice, battlements, golden pinnacles, pierced screens, lanterns."""
import numpy as np
from math import sin, cos, pi, tau, hypot, atan2
import mason as m, finestone, carve, girih, mosque as q
r_ = np.random.default_rng(41)
STONE = np.array([.475, .385, .288])                                 # the plain stone; every shade below comes from it (README.md, "Colour")
m.TRIM[:] = STONE; m.TONES[:] = STONE*np.array([1., .93, .96, 1.06, .88])[:, None]           # the shared mouldings and slabs take the colour of this house
DOME = np.array([.452, .364, .284])                                 # its stone is a little more grey and pink than the walls
finestone.JOINT = .84                                              # thin joints, filled nearly level
CUT = np.array([1.27, 1.22, 1.12])                                  # the pictures of the carving are dark in their hollows; this brings them back to the stone
P = lambda k=1., even=.03: STONE*k*(1 + r_.normal(0, even))
DARK, WOOD, GOLD, IRON = np.array([.012, .011, .010]), np.array([.060, .034, .026]), np.array([.80, .50, .13]), np.array([.035, .035, .038])
STEEL, STEP = np.array([.42, .42, .42]), np.array([.115, .080, .076])      # the hand rails; the dark red granite of the steps
BAND = dict(stem=0, oval=1, scroll=2, rose=3)


def look(n, u, z, rng):
    """Limestone from several quarries, cut flat: most stones close to one shade, some ochre, some greyer. The shade parts them, not the shape."""
    k = rng.random(n); c = STONE*(1 + rng.normal(0, .024, n))[:, None]; c[k < .13] *= (.985, .935, .84); c[(k > .13) & (k < .21)] *= (.96, .965, .98); c[k > .93] *= (1.04, 1.035, 1.03); return c, rng.normal(0, .0004, n)


def calm(n, u, z, rng): return DOME*(1 + rng.normal(0, .016, n))[:, None], np.zeros(n)            # the dome: smooth


def wall(u0, u1, z0, z1, d=0., holes=(), seed=1, **k): finestone.wall(u0, u1, z0, z1, d, holes, look=look, seed=seed, low=.40, high=.46, length=(.60, 1.25), bevel=.0018, sink=.0014, **k)


def flat(line, d, col, mat='HeroStone'): m.flat(line, d, mat, col)


def box(u0, u1, z0, z1): return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def loop(line): return np.array(line[1:] + [line[0]])               # from the right foot over the top to the left foot


def segments(path):
    """Frames along a line of points (u, d): (length, frame) for each piece, u along it, d outwards (to the right of the walk)."""
    for a, b in zip(path[:-1], path[1:]):
        t = np.subtract(b, a); l = hypot(*t); yield l, m.at(a[0], -a[1], atan2(-t[1]/l, t[0]/l)/(pi/2))


def bead(p, d, r=.045, shut=True, col=None, mat='HeroStone', ends=True):
    carve.edge(p, [(-r, 0), (-r*.9, r*.6), (-r*.4, r), (r*.4, r), (r*.9, r*.6), (r, 0)], d, tone=P() if col is None else col, shut=shut, soft=.5, ends=ends, mat=mat)


def strip(u0, u1, z0, z1, d, row='stem', upright=False, col=None):
    """A flat band of leaves from the picture. Its height is one row, its length whole or half repeats."""
    col = P(1.12) if col is None else col; w, l = (u1 - u0, z1 - z0) if upright else (z1 - z0, u1 - u0); n = max(1, round(l/w/2))*2/8; v = BAND[row]/4; e = .004; a, b = v + e, v + .25 - e
    uv = [(0, b), (0, a), (n, a), (n, b)] if upright else [(0, a), (n, a), (n, b), (0, b)]; m.put('HeroCarve', [(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], [(0, 1, 0)]*4, [[0, 1, 2], [0, 2, 3]], uv, col)


# --- openings ----------------------------------------------------------------------------------------------------------------------------------
def arched(u, w, z0, zs, tip, n=13):
    """The wide arch of this house: full shoulders, only a slight point."""
    s = np.cos(np.linspace(0, pi/2, n)); s = np.concatenate([s, -s[:-1][::-1]]); z = zs + (tip - zs)*(.93*np.sqrt(np.clip(1 - np.abs(s)**2.7, 0, 1)) + .07*(1 - np.abs(s))); return [(u - w/2, z0), (u + w/2, z0)] + [(u + a*w/2, b) for a, b in zip(s, z)]


def pointed(u, w, z0, tip, rise=None, n=9): h = w*.62 if rise is None else rise; return [tuple(x) for x in q.pointed(u, w, z0, tip - h, h, n)]


def keyhole(u, w, z0, zc, r, n=22):
    """The horseshoe: a round head wider than the door below it. zc: middle of the round; r: its radius."""
    a = np.arccos(min(.999, (w/2)/r)); t = np.linspace(-a, pi + a, n); return [(u - w/2, z0), (u + w/2, z0)] + [(u + r*cos(x), zc + r*sin(x)) for x in t]


def wider(line, o=.012):
    """The hole in the wall: a little larger than the lining, but closed under the sill."""
    p = m.grow(line, o); p[:2, 1] = line[0][1] + .002; return [tuple(x) for x in p]


def glass(p):
    k = int(r_.integers(32)); p = np.array(p); lo, hi = p.min(0), p.max(0); s = np.clip((p - lo)/(hi - lo), .02, .98); return np.stack([(k % 8 + s[:, 0])/8, (k//8 + s[:, 1])/4], 1)


def window(line, d=0., deep=.34, grid=(.36, .46), trim=.0, col=WOOD, rail=None):
    """Dark wood and small panes in an opening. Returns the hole the wall has to leave. trim: width of a plain raised edge round it."""
    A = loop(line); z0 = line[0][1]; a, b = line[0][0], line[1][0]; q.soffit(A, d - deep, d, col=P(.94)); m.under([(a, b)], d - deep, d + .05, z0, True, tone=P(.9)); m.under([(a, b)], d - .02, d + .05, z0 - .001, tone=P(.8))
    flat([(a, z0 - .001), (b, z0 - .001), (b, z0), (a, z0)], d + .05, P(.9)); t = max(trim, .05)
    for x, y, k in ((0., t, .045), (t*1.25, t*1.8, .025)) if trim else ((0., .05, .012),): q.band(q.offset(A, x), q.offset(A, y), d + k, col=P(1.03)); q.soffit(q.offset(A, x), d, d + k, col=P(.97)); q.soffit(q.offset(A, y)[::-1], d - .02, d + k, col=P(.97)); m.under([(a - y, a - x), (b + x, b + y)], d - .02, d + k, z0, tone=P(.8))
    g = d - deep + .10; inner = m.shrink(line, .07); m.around(inner, [(0, -.07), (0, 0), (.075, 0)], g, 'HeroWood', skip_foot=False, tone=col); m.put('HeroPane', [(x, g - .05, y) for x, y in inner], [(0, 1, 0)]*len(inner), [[0, t_, t_ + 1] for t_ in range(1, len(inner) - 1)], glass(inner), (.85,)*3)
    p = np.array(inner); lo, hi = p.min(0), p.max(0); B, S = [], []
    def across(ax, v):
        c = []
        for a_, b_ in zip(p, np.roll(p, -1, 0)):
            if (a_[ax] - v)*(b_[ax] - v) < 0: c.append(a_[1 - ax] + (b_[1 - ax] - a_[1 - ax])*(v - a_[ax])/(b_[ax] - a_[ax]))
        return (min(c), max(c)) if len(c) > 1 else None
    nx, nz = max(2, round((hi[0] - lo[0])/grid[0])), max(2, round((hi[1] - lo[1])/grid[1]))
    for k in range(1, nx):
        x = lo[0] + (hi[0] - lo[0])*k/nx; c = across(0, x)
        if c: B.append((x, g - .03, sum(c)/2)); S.append((.07 if k*2 == nx else .032, .05, c[1] - c[0]))
    for k in range(1, nz):
        z = lo[1] + (hi[1] - lo[1])*k/nz; c = across(1, z)
        if c: B.append((sum(c)/2, g - .032, z)); S.append((c[1] - c[0], .046, .09 if rail and abs(k - rail*nz) < .5 else .032))
    q.cuboids(np.array(B), np.array(S), 'HeroWood', col); return wider(line)


def slit(u, z0, z1, w, d=0., deep=.42, seed=0):
    """A small window with a round head and a dark red-brown frame, as in the bases of the minarets."""
    return window([tuple(v) for v in m.arch(u, w/2, z0, z1 - w/2, 8)], d, deep, (.5, .55), .06, np.array([.090, .040, .028]))


def screen(line, d, size=.62, name='eight plain', strap=.06, thick=.08, col=None): girih.fret(line, size, name, d - thick, d, strap, tone=P(1.03) if col is None else col)


def grille(line, d, pitch=.46, thick=.14, back=False):
    """The great pierced screens: a stone plate with groups of four small square holes on a slanting net, and a flat star between the groups."""
    L = np.array(line); lo, hi = L.min(0), L.max(0); c = (lo + hi)/2; e = .034; H, S = [], []
    def inside(x, z, r):
        a, b = L, np.roll(L, -1, 0); t = np.clip((((x, z) - a)*(b - a)).sum(1)/np.maximum(((b - a)**2).sum(1), 1e-9), 0, 1); near = np.hypot(*(a + (b - a)*t[:, None] - (x, z)).T).min(); cut = (a[:, 1] > z) != (b[:, 1] > z)
        return near > r and np.sum(cut & (x < a[:, 0] + (z - a[:, 1])*(b[:, 0] - a[:, 0])/np.where(cut, b[:, 1] - a[:, 1], 1.)))%2 == 1
    for j in range(-12, 13):
        for i in range(-6, 7):
            x, z = c[0] + (i + (j % 2)/2)*pitch, c[1] + j*pitch/2
            H += [[(x + a - e, z + b), (x + a, z + b - e), (x + a + e, z + b), (x + a, z + b + e)] for a, b in ((-.062, -.062), (.062, -.062), (.062, .062), (-.062, .062)) if inside(x + a, z + b, .05)]
            if inside(x + pitch/2, z, .10): S.append((x + pitch/2, z))
    carve.plate([tuple(x) for x in line], H, d - thick, d, bevel=0., tone=P(1.05), back=back)
    for x, z in S: carve.plate([(x + r*cos(a*pi/8), z + r*sin(a*pi/8)) for a in range(16) for r in ((.092, .066)[a % 2],)], [], d - .01, d + .014, bevel=.004, tone=P(1.07))


def rim(l, h):
    """The row of small stone pyramids on the slanting rim of the fountain."""
    n = max(2, round(l/.17)); w = l/n; V, N = [], []
    for k in range(n):
        x = k*w; a, b, c, d, t = (x, .072, h - .115), (x + w, .072, h - .115), (x + w, -.052, h - .004), (x, -.052, h - .004), (x + w/2, .045, h - .005)
        for i, j in ((a, b), (b, c), (c, d), (d, a)):
            f = np.cross(np.subtract(j, i), np.subtract(t, i)); f = f/np.linalg.norm(f); f = f if f @ (np.array(t) - np.mean([a, b, c, d], 0)) > 0 else -f; V += [i, j, t]; N += [tuple(f)]*3
    m.put('HeroStone', V, N, np.arange(12*n).reshape(-1, 3), np.array(V)[:, [0, 2]]/m.TILE, P(1.04))


def bench(u0, u1, d=0.):
    """The two dark planks on the step of the plinth, on small iron feet. Where the stairs and piers end they end."""
    n = max(2, round((u1 - u0)/1.6)); U = np.linspace(u0 + .25, u1 - .25, n)
    for a, z in ((d + .30, .76), (d + .15, .94)): m.box(u0, u1, a, a + .13, z, z + .05, mat='HeroWood', tone=np.array([[.095, .036, .022]])*(1 + r_.normal(0, .05))); q.cuboids(np.stack([U, np.full(n, a + .06), np.full(n, (z + .58)/2)], 1), (.05, .05, z - .58), 'HeroPaint', IRON, sides='uUdD')


# --- cornice, battlements, pinnacles --------------------------------------------------------------------------------------------------------------
def hanging(u0, u1, z, d=0., pitch=.46, high=1., out=.11, drop=.32, tone=1.):
    """The row under a cornice: a flat band with small pointed niches cut in, its lower edge in a zigzag, a thin drop under each tooth. z: the top of the row, where the slab begins; high: from there to the ends of the drops."""
    n = max(1, round((u1 - u0)/pitch)); w = (u1 - u0)/n; tip = z - high + drop; up = w*.36; e = out*.62; L = [(u0, tip + up)]
    for k in range(n): L += [(u0 + (k + .5)*w, tip), (u0 + (k + 1)*w, tip + up)]
    H = [[tuple(v) for v in pointed(u0 + (k + .5)*w, w*.46, tip + up + .10, min(z - .10, tip + up + .52), w*.34, 4)] for k in range(n)]
    carve.plate(L + [(u1, z), (u0, z)], H, d - .03, d + out, bevel=0., tone=P(1.02*tone)); U = u0 + (np.arange(n) + .5)*w
    q.cuboids(np.stack([U, np.full(n, d + e/2 - .01), np.full(n, tip - drop*.32)], 1), (.055, e + .02, drop*.80), col=P(1.*tone), sides='uUdzZ'); q.cuboids(np.stack([U, np.full(n, d + e/2), np.full(n, tip - drop*.80)], 1), (.085, e + .04, .07), col=P(1.04*tone), sides='uUdzZ')


SLAB = [(.0, -.02), (.20, 0), (.24, .05), (.24, .16), (.34, .24), (.40, .30), (.40, .38), (.60, .46), (.60, .62), (.54, .68), (-.45, .70), (-.47, .55)]


def cornice(path, z, rows=True, closed=False, scale=1., high=1.05, **k):
    """The main cornice: the hanging row and the slab over it. path (u, d); z: where the slab begins. Its top is z + .70."""
    p = [tuple(x) for x in path]
    if rows:
        for l, fr in segments(p + [p[0]] if closed else p):
            with fr: hanging(.02, l - .02, z, high=high, **k)
    m.moulding(p, [(o*scale, z + h*scale) for o, h in SLAB], closed, stone=1.6)


def merlons(u0, u1, z, d0, d1, pitch=.60, high=.62, width=.40):
    """Battlements in the shape of a wedge that stands on a foot."""
    n = max(1, round((u1 - u0)/pitch)); p = (u1 - u0)/n; w = width/2; h = high; m.box(u0, u1, d0 - .02, d1 + .02, z - .04, z + .20, tone=P(1.)[None])
    for k in range(n):
        u = u0 + (k + .5)*p + r_.normal(0, .006); z_ = z + .18; carve.plate([(u - w*.76, z_), (u + w*.76, z_), (u + w*.50, z_ + h*.44), (u + w*.74, z_ + h*.48), (u + w, z_ + h), (u - w, z_ + h), (u - w*.74, z_ + h*.48), (u - w*.50, z_ + h*.44)], [], d0, d1, bevel=.012, tone=P(1.02), back=True)


def onion(u, v, z, r, h, ribs=14, neck=True):
    """A golden bulb with ribs, a ring under it and a small drop on its tip. z: foot of the ring; h: from there to the tip."""
    pl = q.fluted(1., ribs, .09, 3, False); s = lambda t: z + h*t
    if neck: q.turn([(r*.80, s(0)), (r*1.10, s(.03)), (r*1.10, s(.09)), (r*.90, s(.13)), (r*.72, s(.17))], u, v, 16, mat='HeroGold', col=GOLD, foot=True)
    q.loft([pl*x + [u, v] for x in (r*.74, r*.94, r*1.02, r*.98, r*.82, r*.56, r*.30, r*.13, r*.07)], [s(t) for t in (.15, .22, .31, .40, .50, .60, .70, .80, .88)], mat='HeroGold', col=GOLD, soft=.5)
    q.turn([(r*.05, s(.86)), (r*.17, s(.91)), (r*.17, s(.95)), (r*.02, s(1.))], u, v, 8, mat='HeroGold', col=GOLD, foot=True)


def cluster(u, v, z, small=((-.56, 0), (.56, 0)), k=1.):
    """A tall pinnacle with little ones at its feet, each under a golden bulb. z: top of the cornice."""
    q.stacked(.80*k, .80*k, [(0, z - .3), (0, z + .72*k), (-.05, z + .80*k), (-.12, z + .86*k)], u, v, cut=.10, col=P(1.02)); q.shaft(q.fluted(.24*k, 8, .03, 3, False), [(1, z + .84*k), (1, z + 2.0*k)], u, v, col=P(.98), soft=.5)
    for a in range(4):
        x, y = u + .27*k*cos(a*pi/2 + pi/4), v + .27*k*sin(a*pi/2 + pi/4); q.turn([(.075*k, z + .84*k), (.05*k, z + .90*k), (.05*k, z + 1.70*k), (.085*k, z + 1.80*k), (.085*k, z + 1.92*k)], x, y, 8, col=P(1.04), foot=True)
    q.turn([(.33*k, z + 1.92*k), (.36*k, z + 2.0*k), (.36*k, z + 2.16*k), (.32*k, z + 2.24*k)], u, v, 8, start=pi/8, col=P(1.03), foot=True); onion(u, v, z + 2.22*k, .38*k, 1.28*k)
    for a, b in small: q.stacked(.36*k, .36*k, [(.04, z - .3), (.04, z + .52*k), (0, z + .58*k), (0, z + 1.30*k), (.04, z + 1.36*k), (.04, z + 1.44*k)], u + a*k, v + b*k, cut=.08, col=P(1.02)); onion(u + a*k, v + b*k, z + 1.42*k, .20*k, .78*k, 10)


# --- pieces of the front --------------------------------------------------------------------------------------------------------------------------
def bracket(u, w, z0, z1, d0, d1, s):
    """The side of an opening: a hanging block of three folds at the springing, a little column under it, a small console below. s: the side it grows to (+1 right)."""
    c = lambda a, b: (min(u, u + s*b), max(u, u + s*b)) if a == 0 else None; dm, dd = (d0 + d1)/2, d1 - d0
    for k in range(4):
        o = w*(1 - k*.22); a, b = sorted((u - s*.03, u + s*o)); m.box(a, b, d0 + .02*k, d1 - .02*k, z1 - .24*(k + 1), z1 - .24*k + .002, tone=P(1.02 - .02*k)[None])
        n = max(2, round((dd - .04*k)/.24)); x = d0 + .02*k + (np.arange(n) + .5)*(dd - .04*k)/n; q.cuboids(np.stack([np.full(n, u + s*(o - .03)), x, np.full(n, z1 - .24*k - .27)], 1), (.10, .10, .14), col=P(.96), sides='uUdDzZ')
    for x in (d0 + .16, d1 - .16): q.turn([(.09, z0 + .30), (.06, z0 + .40), (.06, z1 - 1.25), (.10, z1 - 1.12), (.12, z1 - .94)], u + s*.12, x, 10, col=P(1.04), foot=True)
    a, b = sorted((u - s*.03, u + s*.26)); m.box(a, b, d0 + .03, d1 - .03, z0 + .16, z0 + .34, tone=P(1.03)[None]); a, b = sorted((u - s*.03, u + s*.18)); m.box(a, b, d0 + .06, d1 - .06, z0, z0 + .17, tone=P(.98)[None])


def lantern(u, z, d=0.):
    """A golden lantern on a curled arm. z: the foot of the arm."""
    G = dict(mat='HeroGold', col=GOLD); q.turn([(.02, z), (.16, z + .10), (.20, z + .22), (.10, z + .34), (.05, z + .42)], u, d + .42, 12, **G); m.tube([(u, d - .02, z + .12), (u, d + .20, z + .02), (u, d + .42, z + .16)], .035, 6, 'HeroGold', GOLD)
    q.turn([(.10, z + .40), (.10, z + .46), (.13, z + .50)], u, d + .42, 6, **G, foot=True); q.turn([(.12, z + .50), (.18, z + .95)], u, d + .42, 6, mat='HeroPaint', col=(.62, .56, .42)); q.turn([(.21, z + .95), (.21, z + 1.0), (.10, z + 1.14), (.03, z + 1.20), (.05, z + 1.26), (.01, z + 1.34)], u, d + .42, 6, **G, foot=True)
    for k in range(6): a = k*tau/6; m.tube([(u + .125*cos(a), d + .42 + .125*sin(a), z + .50), (u + .185*cos(a), d + .42 + .185*sin(a), z + .95)], .012, 4, 'HeroGold', GOLD)


def handrail(p, z_floor, n=4):
    """A steel rail down a stair: posts, a hand bar and thin bars under it. p: points (u, d, z of the step)."""
    p = np.array(p, float); m.tube([(a, b, c + .95) for a, b, c in p], .028, 7, 'HeroPaint', STEEL)
    for h in (.25, .48, .70): m.tube([(a, b, c + h) for a, b, c in p], .012, 5, 'HeroPaint', STEEL)
    for t in np.linspace(0, 1, n): a, b, c = p[0] + (p[-1] - p[0])*t; m.tube([(a, b, c - .12), (a, b, c + .95)], .024, 6, 'HeroPaint', STEEL)
