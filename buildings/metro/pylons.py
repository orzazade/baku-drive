"""What the deep stations with three tubes share: a middle hall and two platforms with pylons between them, the low hall before the escalators, the round hall upstairs and a short way to the street.

A station gives its section as `Section(...)`: x runs along the track, y to the left, z = 0 the platform; only y > 0 is said, the other side is the mirror. Own things (lamps, art) stand in the station's file."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, tan
import escalator as es, steel, stations as st, columns as c
from core import Part, lin, turn, shapes
from stations import flat

YELLOW, DARK = 'd9a53c', '26282c'
M = lambda x=1, y=1, dx=0., dy=0., dz=0.: np.array([[x, 0, 0, dx], [0, y, 0, dy], [0, 0, 1, dz], [0, 0, 0, 1.]])


class Section:
    """W: pylon towards the hall at the floor and at its top, O: towards the platform, FOOT, TOP: top of the stone foot and of the pylon, FLOOR: where the edge pieces begin.
    face, foot: (material, tint or tints). arch: None for a way through that is as high as the pylon, or f(t) for t from -1 to 1, its height."""
    def __init__(s, **k): s.arch = None; s.FLOOR = 8.45; s.soffit = ('Paint', 'dfe0e0'); s.jamb = None; s.proud = .02; s.__dict__.update(k)
    def inner(s, z): return s.W[0] + (s.W[1] - s.W[0])*np.asarray(z, float)/s.TOP
    def outer(s, z): return s.O[0] + (s.O[1] - s.O[0])*np.asarray(z, float)/s.TOP


def pick(p, t, lo=.95, hi=1.04): t = t if isinstance(t, (list, tuple)) else (t,); return lin(t[int(p.r.integers(len(t)))])*p.r.uniform(lo, hi)


def run(p, mat, X, line, inside, tint, uvk=1.):
    """A line of (y, z) drawn along x, seen from the point inside = (y, z)."""
    X = np.asarray(X, float); T = shapes.TILE[mat]; q = 0.
    for (a, b), (e, f) in zip(line[:-1], line[1:]):
        w = np.hypot(e - a, f - b); n = np.array([-(f - b), e - a])/max(w, 1e-9); n = n if n@np.array([inside[0] - (a + e)/2, inside[1] - (b + f)/2]) > 0 else -n
        p.sheet(mat, lambda A, B: np.stack([A, a + (e - a)*B, b + (f - b)*B], -1), *np.meshgrid(X, [0, 1.]), (0, *n, 0), tint, lambda A, B, q=q, w=w: np.stack([A/T*uvk, (q + w*B)/T*uvk], 2)); q += w


def curve(p, mat, X, f, q, inside, tint, uvk=1.):
    """A bent face f(q) -> (y, z) along x."""
    T = shapes.TILE[mat]; q = np.asarray(q, float); y, z = f(q); s = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(z)))]; X = np.asarray(X, float)
    p.sheet(mat, lambda A, B: np.stack([A, *f(B)], -1), *np.meshgrid(X, q), (float(X.mean()), *inside), tint, lambda A, B: np.stack([A/T*uvk, np.interp(B, q, s)/T*uvk], 2))


def oval(y0, z0, a, b): return lambda q: (y0 + a*np.cos(q), z0 + b*np.sin(q))


# ---- pylons
def sides(S): return ((S.inner, -1, 1), (S.outer, 1, -1))          # line, way it looks, where the foot stands out


def solid(p, S, x0, x1, hit=True):
    """A piece of pylon without a way through, both faces, and what one bumps into."""
    if x1 - x0 < 1e-6: return
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.3) + 1)); m, t = S.face; fm, ft = S.foot
    for f, k, _ in sides(S):
        T = shapes.TILE[m]; h = np.hypot(S.TOP - S.FOOT, f(S.TOP) - f(S.FOOT)); p.sheet(m, lambda A, B: np.stack([A, f(S.FOOT + (S.TOP - S.FOOT)*B), S.FOOT + (S.TOP - S.FOOT)*B], -1), *np.meshgrid(X, [0, 1.]), (0, k, 0, 0), pick(p, t, 1, 1), lambda A, B: np.stack([A/T, B*h/T], 2)); e = k*S.proud
        for a, b in zip(X[:-1], X[1:]): flat(p, fm, [(a, f(0) + e, -.01), (b, f(0) + e, -.01), (b, f(S.FOOT) + e, S.FOOT), (a, f(S.FOOT) + e, S.FOOT)], (0, k, 0), pick(p, ft)); flat(p, fm, [(a, f(S.FOOT), S.FOOT), (b, f(S.FOOT), S.FOOT), (b, f(S.FOOT) + e, S.FOOT), (a, f(S.FOOT) + e, S.FOOT)], (0, 0, 1), pick(p, ft, 1.05, 1.1))
    if hit: p.hits_box((x0, float(S.inner(0)) - S.proud, 0), (x1, float(S.outer(0)) + S.proud, S.TOP))


def jamb(p, S, x, k):
    """The narrow side of a pylon at x, seen from k (1: from +x)."""
    m, t = S.jamb or S.face; e = S.proud; top = S.TOP if S.arch is None else float(S.arch(k)); f, g = S.inner, S.outer
    flat(p, m, [(x, f(S.FOOT), S.FOOT), (x, g(S.FOOT), S.FOOT), (x, g(top), top), (x, f(top), top)], (k, 0, 0), pick(p, t, .97, 1)); X = x + k*e
    flat(p, S.foot[0], [(X, f(0) - e, -.01), (X, g(0) + e, -.01), (X, g(S.FOOT) + e, S.FOOT), (X, f(S.FOOT) - e, S.FOOT)], (k, 0, 0), pick(p, S.foot[1])); flat(p, S.foot[0], [(x, f(S.FOOT) - e, S.FOOT), (x, g(S.FOOT) + e, S.FOOT), (X, g(S.FOOT) + e, S.FOOT), (X, f(S.FOOT) - e, S.FOOT)], (0, 0, 1), pick(p, S.foot[1], 1.05, 1.1))
    for q, s in ((f(0) - e, -1), (g(0) + e, 1)): flat(p, S.foot[0], [(x, q, -.01), (X, q, -.01), (X, q + (f(S.FOOT) - f(0) if s < 0 else g(S.FOOT) - g(0)), S.FOOT), (x, q + (f(S.FOOT) - f(0) if s < 0 else g(S.FOOT) - g(0)), S.FOOT)], (0, s, 0), pick(p, S.foot[1]))


def passage(p, S, x0, x1, left=True, right=True, n=17):
    """A way through the pylons from x0 to x1: both narrow sides, the ceiling, and with an arch the faces over it."""
    if left: jamb(p, S, x0, 1)
    if right: jamb(p, S, x1, -1)
    if S.arch is None: y0, y1 = float(S.inner(S.TOP)), float(S.outer(S.TOP)); flat(p, S.soffit[0], [(x0, y0, S.TOP), (x1, y0, S.TOP), (x1, y1, S.TOP), (x0, y1, S.TOP)], (0, 0, -1), S.soffit[1]); return
    t = -np.cos(np.linspace(0, pi, n)); X = (x0 + x1)/2 + t*(x1 - x0)/2; Z = np.array([float(S.arch(v)) for v in t]); m, tint = S.face; T = shapes.TILE[m]; at = lambda A: np.interp(A, X, Z)
    for f, k, _ in sides(S): p.sheet(m, lambda A, B: np.stack([A, f(at(A) + (S.TOP - at(A))*B), at(A) + (S.TOP - at(A))*B], -1), *np.meshgrid(X, [0, .5, 1.]), (0, k, 0, 0), pick(p, tint, 1, 1), lambda A, B: np.stack([A/T, (at(A) + (S.TOP - at(A))*B - S.FOOT)/T], 2))
    sm, stint = S.soffit; T2 = shapes.TILE[sm]; p.sheet(sm, lambda A, B: np.stack([A, S.inner(at(A))*(1 - B) + S.outer(at(A))*B, at(A)], -1), *np.meshgrid(X, [0, .5, 1.]), ((x0 + x1)/2, float(S.inner(0) + S.outer(0))/2, 1.2), stint, lambda A, B: np.stack([A/T2, B*2.2/T2], 2))


def tactile(p, a, b, w=.30, z=.0035, tint=YELLOW):
    """Yellow ribbed plates on the floor from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); e = (b - a)/L; m = np.array([-e[1], e[0]]); q = lambda s, t, h=z: (*(a + e*s + m*t), h); n = max(1, round(L/.30)); d = L/n; up = '%02x%02x%02x' % tuple(min(255, int(int(tint[i:i + 2], 16)*1.06)) for i in (0, 2, 4))
    for i in range(n): flat(p, 'Paint', [q(i*d + .002, -w/2), q((i + 1)*d - .002, -w/2), q((i + 1)*d - .002, w/2), q(i*d + .002, w/2)], (0, 0, 1), lin(tint)*p.r.uniform(.9, 1.06)); [flat(p, 'Paint', [q(i*d + .02, t - .011, z + .003), q((i + 1)*d - .02, t - .011, z + .003), q((i + 1)*d - .02, t + .011, z + .003), q(i*d + .02, t + .011, z + .003)], (0, 0, 1), up) for t in np.linspace(-w/2 + .045, w/2 - .045, 4)]


# ---- the slanting tunnel with four (or three) narrow lanes, as in Sahil
LANE4, LANE3 = (-2.34, -.78, .78, 2.34), (-1.56, 0., 1.56)


def slopes(N, lane=LANE4, look=None, end=4.66, up=1.20, deck='8d8f99', panel='565866'):
    """The pieces of the tunnel: N + SlopeFoot, Slope, Arrive (two times the length of Slope), SlopeHead (without a vault, stands in the round hall)."""
    A = dict(SPACE=1., LANES=lane, DECK=deck, PANEL=panel); B = dict(A, DECK='a4a6ab'); gaps = [(a + b)/2 for a, b in zip(lane[:-1], lane[1:])]; gaps = gaps[::2] if len(gaps) > 2 else gaps; Z = lambda x: np.asarray(x, float)*tan(es.A30)
    def foot():
        with steel.tunnel(look=look, **A): p = es.foot(N + 'SlopeFoot', 'Lower end of the slanting tunnel, polished steel, narrow lanes with lines of light, a ring round the opening'); steel.lines(p, es.foot_line, np.r_[2.45, [x for x in es.bend(3.0, es.FOOT) if x > 2.5]]); steel.panels(p, es.foot_line, (4.35,), gaps); steel.wall_light(p, es.foot_line, (4.2,)); steel.drums(p, 2.15, -1, 0.); return p
    def middle():
        with steel.tunnel(look=look, **A): p = es.middle(N + 'Slope', 'Five metres of the slope, 2.5 m up, under a vault of polished steel'); steel.lines(p, Z, np.array([0, es.MIDDLE])); steel.panels(p, Z, (es.MIDDLE/2,), gaps); steel.wall_light(p, Z, (es.MIDDLE/2,)); return p
    def arrive():
        with steel.tunnel(look=look, **B): p = steel.arrive(N + 'Arrive', 'The last ten metres below the hall: the vault rises and ends at the back wall of the niche, then the slope lies open', end, up, gaps=gaps); p.limit = 30000; return p
    def head():
        with steel.tunnel(True, look=look, **B): p = es.head(N + 'SlopeHead', 'Upper end of the escalators, without a vault: it stands in the round hall'); steel.lines(p, es.head_line, np.r_[[x for x in es.HEAD - es.bend(3.0, es.HEAD)[::-1] if 0 <= x < 1.9], 1.95]); steel.drums(p, es.HEAD - 2.15, 1, es.RISE_HEAD); return p
    return {N + 'SlopeFoot': foot, N + 'Slope': middle, N + 'Arrive': arrive, N + 'SlopeHead': head}


def low(name, what, S, W0, SPR, TOPO, L=8., wall=None, floor=None, steel_='b9bbc0', seam='c9cbcf', frame=('Granite', 'a08a72'), warm=4600, line=True):
    """From the end wall of the hall to the escalators, laid turned round, so x runs away from the platform: a frame of stone with a flat arch, then a vault of steel. W0, SPR, TOPO: half width, foot and top of the arch."""
    D, WL, S0, UP = .95, 3.35, 2.15, 1.95; p = Part(name, what, seed=6, limit=20000); p.length = L; over = lambda y: SPR + (TOPO - SPR)*sqrt(max(0., 1 - (y/W0)**2)); Y = W0*np.sin(np.linspace(0, pi/2, 13)); m, t = wall; fm, ft = frame
    top = lambda v: S0 + UP*sqrt(max(0, 1 - (v/WL)**2))
    for s in (1, -1):
        for a, b in zip(Y[:-1], Y[1:]): flat(p, fm, [(0, s*a, over(a)), (0, s*b, over(b)), (D, s*b, over(b)), (D, s*a, over(a))], (0, -s*(a + b)/12, -1), ft, axes=(0, 1))
        flat(p, fm, [(0, s*W0, -.01), (D, s*W0, -.01), (D, s*W0, SPR), (0, s*W0, SPR)], (0, -s, 0), ft); V = np.unique(np.round(np.r_[Y, np.linspace(W0, WL, 5), WL*np.cos(np.linspace(0, pi/2, 9))], 6))
        for a, b in zip(V[:-1], V[1:]):
            z0, z1 = (over(a), over(b)) if b <= W0 + 1e-9 else (0., 0.); h0, h1 = max(top(a), z0), max(top(b), z1)
            if h0 - z0 > 1e-4 or h1 - z1 > 1e-4: flat(p, fm, [(D, s*a, z0), (D, s*b, z1), (D, s*b, h1), (D, s*a, h0)], (1, 0, 0), ft)
        X = np.linspace(D, L, 6); [flat(p, m, [(a, s*WL, 0), (b, s*WL, 0), (b, s*WL, S0), (a, s*WL, S0)], (0, -s, 0), pick(p, t)) for a, b in zip(X[:-1], X[1:])]; q = sorted((s*WL, s*(WL - .02))); p.box('Granite', (D, q[0], 0), (L, q[1], .16), '3a3836', skip='zxX' + ('Y' if s > 0 else 'y'))
        q = sorted((s*(WL - .008), s*(WL - .055))); p.box('Metal', (D, q[0], S0 - .05), (L, q[1], S0 - .012), seam, skip='xX'); q = sorted((s*(WL - .012), s*(WL - .050))); p.box('Lamp', (D + .02, q[0], S0 - .012), (L - .02, q[1], S0 + .012), skip='zxX'); [p.light((D + (i + .5)*(L - D)/3, s*(WL - .09), S0 + .06), (2.2, .05), 9500, warm, look=[0., -s*.75, .65]) for i in range(3)]
        p.hits_box((0, min(s*W0, s*(W0 + .5)), 0), (D, max(s*W0, s*(W0 + .5)), 3)); p.hits_box((D, min(s*WL, s*(WL + .4)), 0), (L, max(s*WL, s*(WL + .4)), 3))
    P = lambda x, q, o=0.: np.stack([x, (WL - o)*np.cos(q), S0 + (UP - o)*np.sin(q)], -1); q = np.linspace(0, pi, 33); p.sheet('Metal', P, *np.meshgrid(np.linspace(D, L, 5), q), (L/2, 0, 1.6), steel_, lambda A, B: np.stack([A, B*2.8], 2))
    for x in np.arange(D + .55, L - .1, 1.12):
        for (a, b), (e, d), k in (((x - .016, x + .016), (.012, .012), 0), ((x - .016, x - .016), (0, .012), -3), ((x + .016, x + .016), (0, .012), 3)): p.sheet('Metal', lambda A, B, a=a, b=b, e=e, d=d: P(a + (b - a)*A, B, e + (d - e)*A), *np.meshgrid([0, 1.], q), (x + k, 0, 1.6), seam)
    for x in (D + 1.6, D + 4.0, L - 1.0): p.box('Paint', (x - .62, -.10, S0 + UP - .10), (x + .62, .10, S0 + UP - .02), 'c9cacc'); p.box('Lamp', (x - .58, -.075, S0 + UP - .112), (x + .58, .075, S0 + UP - .1), skip='Z'); p.light((x, 0, S0 + UP - .13), (1.1, .14), 9000, warm)
    for a, b, w in ((0, D, W0), (D, L, WL)): c.floor(p, a, b, floor, (.9, .6), w)
    if line: tactile(p, (0, .0), (L - .1, .0))
    return p


# ---- the round hall upstairs
def polar(xc, r, a): return np.array([xc + r*cos(a), r*sin(a)])


def rotunda(name, what, R):
    """R: XC, RR middle and radius (x = 0 is the end of the landing, x runs away from the escalators), BOT, TOP the band round the wall, DOME, doors [(angle in degrees, half width)], wall (material, tints), foot (height, material, tint), band (material, tint, print key or None),
    ring (inner and outer radius, height, how high it is) or None, floor (material, tints), end, up as in `slopes`."""
    p = Part(name, what, seed=20, limit=60000); r = p.r; XC, RR, BOT, TOP, DOME = R['XC'], R['RR'], R['BOT'], R['TOP'], R['DOME']; NW, XB = es.WALL, -es.HEAD - 2*es.MIDDLE + R.get('end', 4.66); up = R.get('up', 1.2); wm, wt = R['wall']; fh, fm, ft = R['foot']; warm = R.get('warm', 4600); rad = np.radians
    P = lambda a, q=RR: polar(XC, q, a); an = float(np.arcsin(NW/RR)); gaps = sorted([(float(rad(a % 360)) - float(np.arcsin(h/RR)), float(rad(a % 360)) + float(np.arcsin(h/RR))) for a, h in R['doors']] + [(pi - an, pi + an)]); arcs = [(a[1], b[0]) for a, b in zip(gaps, gaps[1:])] + [(gaps[-1][1], gaps[0][0] + tau)]
    for a, b in arcs:
        q = np.linspace(a, b, max(2, int((b - a)/.075) + 2)); s = 0.
        for u, v in zip(q[:-1], q[1:]):
            A, B = P(u), P(v); m = (u + v)/2; n = (-cos(m), -sin(m), 0); w = float(np.linalg.norm(B - A)); T = shapes.TILE[wm]; p.oriented(wm, [(*A, fh), (*B, fh), (*B, BOT), (*A, BOT)], [n]*4, [(s/T, fh/T), ((s + w)/T, fh/T), ((s + w)/T, BOT/T), (s/T, BOT/T)], [(0, 1, 2), (0, 2, 3)], pick(p, wt)); A, B = P(u, RR - .015), P(v, RR - .015); flat(p, fm, [(*A, -.01), (*B, -.01), (*B, fh), (*A, fh)], n, pick(p, ft)); flat(p, fm, [(*A, fh), (*B, fh), (*P(v), fh), (*P(u), fh)], (0, 0, 1), ft); s += w
            if (len(q) < 6 or int(s/1.2) != int((s - w)/1.2)): p.hits_box(np.r_[np.minimum(P(u, RR + .05), P(v, RR + .05)) - .12, 0], np.r_[np.maximum(P(u, RR + .05), P(v, RR + .05)) + .12, 2.6])
    # the band, light behind it, the dome
    bm, bt, key = R['band']; n = 96; ri = RR - .10; full = np.linspace(-pi, pi, n + 1)
    for i, (e, f) in enumerate(zip(full[:-1], full[1:])):
        A, B, A2, B2, A3, B3 = P(e, ri), P(f, ri), P(e), P(f), P(e, RR + .25), P(f, RR + .25); N = [(-cos(e), -sin(e), 0), (-cos(f), -sin(f), 0), (-cos(f), -sin(f), 0), (-cos(e), -sin(e), 0)]
        if key: u = key; g0, g1 = 1 - (i % 2)/2, .5 - (i % 2)/2; Q = [(u[0] + (u[2] - u[0])*g, z) for g, z in ((g0, u[1]), (g1, u[1]), (g1, u[3]), (g0, u[3]))]
        else: w = RR*tau/n/shapes.TILE[bm]; Q = [(i*w, BOT), ((i + 1)*w, BOT), ((i + 1)*w, TOP), (i*w, TOP)]
        p.oriented(bm, [(*A, BOT), (*B, BOT), (*B, TOP), (*A, TOP)], N, Q, [(0, 1, 2), (0, 2, 3)], bt); flat(p, 'Paint', [(*A, BOT), (*B, BOT), (*B2, BOT), (*A2, BOT)], (0, 0, -1), 'd8cfb4'); flat(p, 'Paint', [(*A, TOP), (*B, TOP), (*B3, TOP), (*A3, TOP)], (0, 0, 1), 'efe9da'); a_, b_, c_, d_ = P(e, RR + .02), P(f, RR + .02), P(e, RR + .10), P(f, RR + .10); flat(p, 'Lamp', [(*a_, TOP + .012), (*b_, TOP + .012), (*d_, TOP + .012), (*c_, TOP + .012)], (0, 0, 1))
    for i in range(32): a = tau*(i + .5)/32; q = P(a, RR + .05); p.light((*q, TOP + .05), (1.5, .06), R.get('cove', 2600), warm + 600, look=[round(-cos(a)*.45, 3), round(-sin(a)*.45, 3), .89], along=[round(-sin(a), 3), round(cos(a), 3), 0.])
    rd = RR + .25; X, A = np.meshgrid(np.linspace(-pi, pi, 65), np.linspace(0, pi/2, 13)); p.sheet('Paint', lambda a, q: np.stack([XC + rd*np.cos(q)*np.cos(a), rd*np.cos(q)*np.sin(a), TOP + (DOME - TOP)*np.sin(q)], -1), X, A, (XC, 0, 1.), R.get('dome', 'eef0f0'), lambda a, q: np.stack([a*3, q*3], 2))
    if R.get('ring'): halo(p, XC, *R['ring'], lambda q: TOP + (DOME - TOP)*sqrt(max(0, 1 - (q/rd)**2)), warm, R.get('halo', 3600))
    # niche of the escalators
    xn = XC - sqrt(RR*RR - NW*NW); shelf = steel.shelf_line; X = np.array(sorted({XB, *[x for x in ((XB + min(xn, -es.HEAD))/2, -es.HEAD) if XB < x < xn], xn})); zc = shelf(XB) + up; full_ = [x for x in full if abs(abs(x) - pi) < an - .01]
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]): flat(p, wm, [(a, s*NW, shelf(a)), (b, s*NW, shelf(b)), (b, s*NW, BOT), (a, s*NW, BOT)], (0, -s, 0), pick(p, wt))
        x0 = max(xn, min(np.linspace(xn, -2.6, 400), key=lambda x: abs(shelf(x) + .02)))          # where the deck comes up through the floor
        for a, b in zip(*(lambda q: (q[:-1], q[1:]))(np.linspace(xn, x0, 5))) if x0 > xn + .02 else (): flat(p, 'Metal', [(a, s*NW, shelf(a)), (b, s*NW, shelf(b)), (b, s*NW, 0), (a, s*NW, 0)], (0, -s, 0), 'b3b4b8')
        P0 = [(x0, s*NW, -.02), (-2.15, s*NW, -.02), (-2.15, s*NW, es.SHELF), *[(x, s*NW, shelf(x)) for x in np.linspace(-2.6, x0, 12)[:-1]], (x0, s*NW, max(shelf(x0), -.015))]; flat(p, 'Metal', P0, (0, s, 0), 'b3b4b8'); p.hits_box((xn, min(s*NW, s*(NW - .3)), 0), (-2.15, max(s*NW, s*(NW - .3)), .95)); p.hits_box((XB, min(s*NW, s*(NW + .4)), -3), (xn - .02, max(s*NW, s*(NW + .4)), 3))
    arc = [(NW*cos(q), zc + es.VAULT*sin(q)) for q in np.linspace(pi, 0, 37)]; ringc = R.get('collar', 'd9dbde')
    for a, b in zip(arc[:-1], arc[1:]):
        flat(p, wm, [(XB, *a), (XB, *b), (XB, b[0], BOT), (XB, a[0], BOT)], (1, 0, 0), wt[0] if isinstance(wt, (list, tuple)) else wt); g = lambda q, o: (q[0]*(1 + o/NW), zc + (q[1] - zc)*(1 + o/es.VAULT)); mid = np.array([0, (a[0] + b[0])/2, (a[1] + b[1])/2 - zc])
        if min(a[1], b[1]) > zc + .2: flat(p, 'Metal', [(XB + .03, *g(a, 0)), (XB + .03, *g(b, 0)), (XB + .03, *g(b, .05)), (XB + .03, *g(a, .05))], (1, 0, 0), ringc); flat(p, 'Metal', [(XB, *g(a, 0)), (XB, *g(b, 0)), (XB + .03, *g(b, 0)), (XB + .03, *g(a, 0))], -mid, ringc, axes=(0, 1)); flat(p, 'Metal', [(XB, *g(a, .05)), (XB, *g(b, .05)), (XB + .03, *g(b, .05)), (XB + .03, *g(a, .05))], mid, ringc, axes=(0, 1))
    line = sorted({(round(float(q[0]), 6), round(float(q[1]), 6)) for q in [P(pi - an), P(pi + an)] + [P(x) for x in full_]}, key=lambda q: q[1])
    for a, b in zip(line[:-1], line[1:]): flat(p, 'Paint', [(XB, a[1], BOT), (XB, b[1], BOT), (*b, BOT), (*a, BOT)], (0, 0, -1), 'e2e0da')
    p.box('Paint', (XB + .5, -1.6, BOT - .05), (XB + .62, 1.6, BOT), 'd9dadb', skip='Z'); p.box('Lamp', (XB + .52, -1.55, BOT - .06), (XB + .60, 1.55, BOT - .049), skip='Z'); p.light((XB + .56, 0, BOT - .08), (.08, 3.0), 3800, warm)
    # floor, plates of ribbed steel before the combs
    gm, gt = R['floor']; grid = [(q, None, i) for i, (q, _, _) in enumerate(st.grid(XC - RR, XC + RR, -RR, RR, .62, .62, 0))]; ends = {round(x % tau, 6) for x in [*full[:-1], *[v for g in gaps for v in g]]}; disc = [P(x) for x in sorted(ends)]
    inn = [(q, None, s) for q, m_, s in st.shape(grid, disc, 'in') if m_ == 'in']; inn = [q for q in st.shape(inn, [(-20, -NW), (0, -NW), (0, NW), (-20, NW)], 'pit') if q[1] is None]; inn = st.shape(inn, [(0, -NW), (1.55, -NW), (1.55, NW), (0, NW)], 'plate')
    st.lay(p, inn, 0., {'plate': ('Metal', lambda: lin('8f9296')*r.uniform(.94, 1.04))}, lambda s: (gm, lin(gt[s*7 % len(gt)])*(1 + .04*((s*13) % 5 - 2)))); Y = np.unique(np.r_[np.linspace(-RR, -NW, 17), np.linspace(-NW, NW, 15), np.linspace(NW, RR, 17)])
    for a, b in zip(Y[:-1], Y[1:]): h = (RR**2 - ((a + b)/2)**2)**.5; p.hits_box((XC - h if abs(a + b)/2 > NW else 0, a, -.3), (XC + h, b, 0))          # strips that end at the round wall: a corner over the ways out would stop people
    for a in np.arange(-1.36, -.01, .34): flat(p, 'Metal', [(a, -NW + .02, .0045), (min(a + .335, -.001), -NW + .02, .0045), (min(a + .335, -.001), NW - .02, .0045), (a, NW - .02, .0045)], (0, 0, 1), lin('a3a6aa')*r.uniform(.94, 1.05))
    for i in range(12): x = .06 + i*.125; p.box('Metal', (x - .012, -NW + .05, 0), (x + .012, NW - .05, .004), 'a9acb0', skip='z')
    # sills of the ways to the street, up to RR + .30
    for a, h in R['doors']:
        with p.at(M(dx=XC)@turn(z=a)):
            ad = float(np.arcsin(h/RR)); e = RR + .30; Y = sorted({round(RR*sin(v), 6) for v in [((x - rad(a) + pi) % tau) - pi for x in full] if abs(v) < ad - .01} | {-h, h}); X = lambda y: sqrt(RR*RR - y*y)
            for u, v in zip(Y[:-1], Y[1:]): flat(p, gm, [(X(u), u, 0), (X(v), v, 0), (e, v, 0), (e, u, 0)], (0, 0, 1), gt[0]); flat(p, 'Paint', [(X(u), u, BOT), (X(v), v, BOT), (e, v, BOT), (e, u, BOT)], (0, 0, -1), 'e2e0da')
            for s in (1, -1): flat(p, wm, [(X(h), s*h, 0), (e, s*h, 0), (e, s*h, BOT), (X(h), s*h, BOT)], (0, -s, 0), pick(p, wt))
        m = np.array([cos(rad(a)), sin(rad(a))]); o = np.array([-m[1], m[0]]); V = np.linspace(-h, h, max(2, round(8*h)) + 1)
        for r0 in (RR - .3, RR):          # small boxes: one box round a slanting sill would lie over the way behind it
            for u, v in zip(V[:-1], V[1:]): Q = np.array([XC, 0.]) + [m*g + o*w for g in (r0, r0 + .3) for w in (u, v)]; p.hits_box((*Q.min(0), -.3), (*Q.max(0), 0))
    return p


def halo(p, XC, R0, R1, ZR, HR, roof, warm=5000, lumen=3600, out='dcc99f', inn='d9d6cc'):
    """A great ring of light on four thin rods. roof(q): height of the ceiling at q from the middle."""
    seg = np.linspace(0, tau, 65); q = lambda a, rr, z: (*polar(XC, rr, a), z)
    for a, b in zip(seg[:-1], seg[1:]):
        n0 = (cos((a + b)/2), sin((a + b)/2), 0); quad = lambda r0, z0, r1, z1, n, t, m='Paint': flat(p, m, [q(a, r0, z0), q(b, r0, z0), q(b, r1, z1), q(a, r1, z1)], n, t)
        quad(R0 + .02, ZR, R1 - .05, ZR, (0, 0, -1), 'ffffff', 'Lamp')
        for rr, s, t in ((R1, 1, out), (R0, -1, inn)): p.oriented('Paint', [q(a, rr, ZR - .015), q(b, rr, ZR - .015), q(b, rr, ZR + HR), q(a, rr, ZR + HR)], [(s*cos(v), s*sin(v), 0) for v in (a, b, b, a)], [(0, 0), (1, 0), (1, .3), (0, .3)], [(0, 1, 2), (0, 2, 3)], t)
        quad(R1 - .05, ZR - .015, R1, ZR - .015, (0, 0, -1), out); quad(R0, ZR - .015, R0 + .02, ZR - .015, (0, 0, -1), out); quad(R0, ZR + HR, R1, ZR + HR, (0, 0, 1), 'e9e6dc'); quad(R1 - .05, ZR - .015, R1 - .05, ZR, tuple(-v for v in n0), 'f2efe6'); quad(R0 + .02, ZR - .015, R0 + .02, ZR, n0, 'f2efe6')
    for i in range(16): a = tau*(i + .5)/16; p.light(q(a, (R0 + R1)/2, ZR - .03), (R1*.3, R1 - R0 - .1), lumen, warm, along=[round(-sin(a), 3), round(cos(a), 3), 0.])
    for i in range(4): a = tau*(i + .4)/4; P = polar(XC, (R0 + R1)/2, a); z = roof((R0 + R1)/2); p.rod('Metal', [(*P, ZR + HR - .01), (*P, z + .02)], .012, 6, '8d9093'); p.rod('Paint', [(*P, z - .05), (*P, z + .02)], .05, 10, 'd9dbdc')


def way(name, what, L, H, W, wall, foot, floor, frame=.25, warm=4600, ceiling='f1f2f1', lumen=6000, seed=22):
    """A straight way from a round hall to the street: x = 0 at the hall, x runs outwards, open at both ends. W: half width."""
    p = Part(name, what, seed=seed, limit=9000); p.length = L; fh, fm, ft = foot; X = np.linspace(frame, L, max(2, round((L - frame)/1.2) + 1))
    for s in (1, -1):
        q = sorted((s*W, s*(W - .03))); p.box('Metal', (0., q[0], 0), (frame, q[1], H), 'c2c5c8', skip='zZ' + ('Y' if s > 0 else 'y')); q = sorted((s*W, s*(W - .02)))
        for a, b in zip(X[:-1], X[1:]): flat(p, wall[0], [(a, s*W, fh), (b, s*W, fh), (b, s*W, H), (a, s*W, H)], (0, -s, 0), pick(p, wall[1])); p.box(fm, (a, q[0], 0), (b, q[1], fh), pick(p, ft), skip='zxX' + ('Y' if s > 0 else 'y'))
        p.hits_box((0, min(s*W, s*(W + .3)), 0), (L, max(s*W, s*(W + .3)), H))
    flat(p, 'Paint', [(0, -W, H), (L, -W, H), (L, W, H), (0, W, H)], (0, 0, -1), ceiling); c.floor(p, 0, L, floor[1], (.62, .62), W, mat=floor[0]); tactile(p, (.35, 0), (L - .3, 0)); n = max(1, round(L/2.4))
    for i in range(n): x = (i + .5)*L/n; c.panel(p, x, 0, H - .03, .58, .58, lumen, warm, d=.03, deep=.03)
    return p


# ---- vaults with openings that cut into them (Elmlər Akademiyası)
class Cut:
    """What cuts into the foot of a vault: middle x, half width, height over the springing as h(t), t from -1 to 1."""
    def __init__(s, x, half, h): s.x, s.half, s.h = x, half, h
    def at(s, x): t = np.clip((np.asarray(x, float) - s.x)/s.half, -1, 1); return np.array([s.h(v) for v in np.atleast_1d(t)])
    def grid(s, n=15): t = np.unique(np.r_[-np.cos(np.linspace(0, pi, n)), 0.]); return s.x + s.half*t


def round_top(r): return lambda t: r*sqrt(max(0., 1 - t*t))
def pointed(h, e=1.45): return lambda t: h*(1 - abs(t)**e)**.62 if abs(t) < 1 else 0.


def cut_vault(p, mat, x0, x1, y0, z0, a, b, cuts, inside, tint, n=26, near=True, far=True):
    """An oval vault (middle y0, foot z0, half width a, height b) from x0 to x1 whose foot rises over the cuts, at +y (far) and at -y (near). uv in metres."""
    X = np.unique(np.round(np.r_[np.linspace(x0, x1, max(2, round((x1 - x0)/1.2) + 1)), *[c_.grid() for c_ in cuts]], 5)); X = X[(X > x0 - 2e-5) & (X < x1 + 2e-5)]; H = np.zeros(len(X))
    for c_ in cuts: H = np.maximum(H, c_.at(X))
    q0 = np.arcsin(np.clip(H/b, 0, .98)); lo = q0 if far else 0*q0; hi = pi - (q0 if near else 0*q0); T = shapes.TILE[mat]; at = lambda A: (np.interp(A, X, lo), np.interp(A, X, hi))
    def f(A, B): l, h = at(A); q = l + (h - l)*B; return np.stack([A, y0 + a*np.cos(q), z0 + b*np.sin(q)], -1)
    def uv(A, B): l, h = at(A); q = l + (h - l)*B; return np.stack([A/T, q*(a + b)/2/T], 2)
    p.sheet(mat, f, *np.meshgrid(X, np.linspace(0, 1, n)), ((x0 + x1)/2, *inside), tint, uv); return X, H


def endwall(p, x, look, a, z0, b, W0, spr, top, mat, tint, n=27):
    """The end of a hall with an oval vault (half width a, foot z0, height b) round an opening with a flat arch (W0 = 0: none)."""
    q = np.linspace(0, pi, n); Y = sorted({round(float(v), 5) for v in a*np.cos(q)} | ({round(float(v), 5) for v in W0*np.cos(q)} if W0 else set())); up = lambda y: z0 + b*sqrt(max(0., 1 - (y/a)**2)); low_ = lambda y: spr + (top - spr)*sqrt(max(0., 1 - (y/W0)**2)) if W0 else 0.
    for u, v in zip(Y[:-1], Y[1:]):
        if v - u > 1e-4: z = (low_(u), low_(v)) if abs(u + v)/2 < W0 else (-.01, -.01); flat(p, mat, [(x, u, z[0]), (x, v, z[1]), (x, v, up(v)), (x, u, up(u))], (look, 0, 0), tint)


def strap(p, mat, pts, w, h, y0, z0, a, b, tint='ffffff', v=(0., 1.), side='241614', uvlen=1.):
    """A raised band on the inside of an oval vault along pts = [(x, angle)]; w wide (number or one for each point), h thick."""
    P = np.asarray(pts, float); Q = np.linspace(0, pi, 361); S = np.r_[0, np.cumsum(np.hypot(np.diff(a*np.cos(Q)), np.diff(b*np.sin(Q))))]; s = np.interp(P[:, 1], Q, S); C = np.stack([P[:, 0], s], 1); w = np.broadcast_to(np.asarray(w, float), len(P)); d = np.gradient(C, axis=0); d = d/np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); run_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    def pt(c, o): q = np.interp(c[1], S, Q); m = np.array([cos(q)/a, sin(q)/b]); m = m/np.linalg.norm(m); return np.array([c[0], y0 + a*cos(q) - m[0]*o, z0 + b*sin(q) - m[1]*o])
    for i in range(len(P) - 1):
        A, B, D, E = C[i] - n[i]*w[i]/2, C[i] + n[i]*w[i]/2, C[i + 1] + n[i + 1]*w[i + 1]/2, C[i + 1] - n[i + 1]*w[i + 1]/2; k = [pt(q, h) for q in (A, B, D, E)]; g = [pt(q, -.02) for q in (A, B, D, E)]; m = pt((C[i] + C[i + 1])/2, 1.) - pt((C[i] + C[i + 1])/2, 0.); u0, u1 = run_[i]/uvlen, run_[i + 1]/uvlen
        p.oriented(mat, k, [m]*4, [(u0, v[0]), (u0, v[1]), (u1, v[1]), (u1, v[0])], [(0, 1, 2), (0, 2, 3)], tint)
        for (e, f), s_ in (((0, 3), -1), ((1, 2), 1)): N = np.append(n[i]*s_, 0); t = pt(C[i] + n[i]*s_*.01, 0.) - pt(C[i], 0.); flat(p, 'Paint', [g[e], g[f], k[f], k[e]], t, side, axes=(0, 1) if abs(t[2]) > max(abs(t[0]), abs(t[1])) else None)
