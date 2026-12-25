"""The Multani caravanserai: a low stone house round a court, with one tall pointed portal to the lane. x to the right along the front, y to the back, z up from the paving; metres.
The portal comes from five photographs whose cameras were solved together (README.md, "How the sizes were found"). Stones, copings and doors are those of ../shirvanshah-palace/parts.py."""
import numpy as np
from math import sin, cos, pi, tau, sqrt
import mason as m, finestone as fs, worn
import parts as p
from parts import side, Opening, GOLD, SAND, PALE, GREY, BROWN, IRON, DARK
from mason import lin

F = -7.97                                        # the long wall to the lane, as in the first model
CX, PY = 3.60, F - 1.53                          # middle of the portal, its front
TOP, WING, HIGH = 4.10, 4.31, 4.42               # upper edges of the copings: long walls, wings, portal
FLOOR = .05
DOORWOOD, SIGNWOOD = lin('4a2012'), lin('a85a26')
HALL = .43                                       # the face of the front rooms to the court
COURT = [(15.60, HALL), (-11.40, HALL), (-13.60, 2.40), (-14.70, 7.45), (17.96, 5.87), (17.80, 2.60)]          # clockwise, so that `side` looks into the court
OUTER = [(-21.42, -7.77), (-.83, F), (8.30, F), (23.78, F), (24.18, 6.03), (17.98, 6.43), (-14.82, 8.03), (-23.82, 7.23), (-24.02, 5.83)]
PITCH = 3.35
ROOF = SAND*.60; COPE = .63                     # the copings are the darkest stones up there


def old(seed):
    """The old stones low down: grey with soot and salt, some nearly black, some still sandy; none quite in line."""
    f = p.look('rough', seed)
    def g(n, u, z, rng):
        T, off = f(n, u, z, rng); a = np.clip(rng.normal(.73, .11, n), .46, 1.0)[:, None]; g = np.clip(rng.normal(.42, .20, n), 0, .85)[:, None]; grey = T.mean(1, keepdims=True)*np.array([1.10, 1., .80]); return (T*(1 - g) + grey*g)*a, np.clip(off*1.5, -.012, .012)
    return g

def newer(kind, seed, foot):
    """The smooth stones above; in the lowest rows some old ones were left standing."""
    f, h = p.look(kind, seed), old(seed + 7)
    def g(n, u, z, rng):
        (T, off), (To, oo) = f(n, u, z, rng), h(n, u, z, rng); k = rng.random(n) < np.clip(.72 - (z - foot)*.75, .03, 1); return np.where(k[:, None], To*.72 + T*.26, T), np.where(k, oo*.8, off)
    return g

def wall(u0, u1, z0, z1, d=0., holes=(), kind='smooth', seed=1, core=(.04, .04), split=None, length=(.32, .88), drip=True):
    """A stretch of wall in two parts: old stones up to `split`, newer ones above."""
    parts_ = [(z0, z1, kind)] if split is None else [(z0, split, 'old'), (split, z1, kind)]
    for i, (a, b, k) in enumerate(parts_):
        low = k == 'old'; dr = [(u0, u1, z1, .35, .75)] if drip and b == z1 else []
        with worn.faces(lambda z: low and z > -.1, seed + i, swell=.021, pits=.9): fs.wall(u0, u1, a, b, d, holes, zs=fs.heights(a, b, *((.19, .31) if low else (.27, .37)), seed + i), look=old(seed) if low else newer(k, seed, split) if split else p.look(k, seed), seed=seed*13 + i, bevel=.013 if low else .0055, sink=.014 if low else .0065, length=length, drips=dr, deep=0. if a < -2 and not low else None, core=core)

def above(A, z):
    """Which corners of an arch stand clear above its foot, and the points where the arch meets the foot on the right and on the left."""
    Q = np.array(A[1:] + A[:1], float); i = [k for k in range(len(Q)) if Q[k, 1] > z + .09]; cut = lambda p, q: (p[0] + (q[0] - p[0])*(z - p[1])/(q[1] - p[1]), z)
    lo = max(k for k in range(i[0]) if Q[k, 1] <= z + 1e-9); hi = min(k for k in range(i[-1] + 1, len(Q)) if Q[k, 1] <= z + 1e-9); return [(k + 1) % len(Q) for k in i], cut(Q[lo], Q[lo + 1]), cut(Q[hi], Q[hi - 1])

def tunnel(A, z, deep, d=0., seed=1, kind='court', row=.30):
    """Stones on the inside of an arch, in rows that run into the depth. A: outline (against the clock, foot first) whose part above z is lined; the arch looks along the wall's d."""
    i_, R, L_ = above(A, z); P = np.array([R, *(A[k] for k in i_), L_], float); t = np.diff(P, axis=0); ln = np.linalg.norm(t, axis=1); ok = ln > 1e-6; P = np.concatenate([P[:1], P[1:][ok]]); t = t[ok]/ln[ok][:, None]; s = np.concatenate([[0], np.cumsum(ln[ok])]); n = np.stack([-t[:, 1], t[:, 0]], 1); o, eu, ed = m.here[-1]
    def bend(V, N):
        i = np.clip(np.searchsorted(s, V[:, 2], 'right') - 1, 0, len(t) - 1); q = P[i] + t[i]*(V[:, 2] - s[i])[:, None] + n[i]*V[:, 1:2]; Q = N[:, 1:2]*n[i] + N[:, 2:]*t[i]
        return o + q[:, :1]*eu + (d - V[:, :1])*ed + q[:, 1:]*[[0, 0, 1.]], Q[:, :1]*eu - N[:, :1]*ed + Q[:, 1:]*[[0, 0, 1.]]
    zs = [0.]
    for a, b in zip(s[:-1], s[1:]):                     # rows end where the arch bends
        k = max(1, round((b - a)/row)); zs += list(a + (b - a)*np.arange(1, k + 1)/k)
    keep, m.warp = m.warp, bend
    try: fs.wall(0, deep, 0, s[-1], 0., zs=np.array(zs), look=p.look(kind, seed), seed=seed, bevel=.007, sink=.008, length=(.35, .8), core=(0., 0.))
    finally: m.warp = keep

def voussoirs(A, z, wide, d=0., seed=1, tone=None):
    """The ring of wedge stones round an arch, flush with the wall. Returns its outer line, for the hole in the wall."""
    B = [tuple(q) for q in m.grow(A, wide)]; i, R, L_ = above(A, z); a = [np.array(q, float) for q in [R, *(A[k] for k in i), L_]]; b = [np.array(q, float) for q in [(R[0] + wide, z), *(B[k] for k in i), (L_[0] - wide, z)]]; r = np.random.default_rng(seed); P = []
    out = lambda k: b[k]
    for k in range(len(a) - 1):
        l = np.linalg.norm(a[k + 1] - a[k]); c = max(1, round(l/.40))
        if l < 1e-5: continue
        for j in range(c): f, g = j/c, (j + 1)/c; P.append(np.array([a[k]*(1 - f) + a[k + 1]*f, out(k)*(1 - f) + out(k + 1)*f, out(k)*(1 - g) + out(k + 1)*g, a[k]*(1 - g) + a[k + 1]*g]))
    P = [q if m.area([tuple(x) for x in q]) > 0 else q[::-1] for q in P]; n = len(P); T, off = p.look('smooth', seed)(n, np.array([q[:, 0].mean() for q in P]), np.array([q[:, 1].mean() for q in P]), r); fs.stones(P, off + .003, T*.97 if tone is None else T*tone, d, .0065, .0055, 'HeroStone', r.random((n, 2))*7)
    return [tuple(q) for q in b]

def corbel(u, s, J, H, z, deep, d=0., high=.30, tone=SAND):
    """The stepped shelf an arch stands on, all along the side of the niche. s: -1 left, 1 right; J: how far the side wall is from the middle, H: how far the foot of the arch."""
    w = J - H; q = [(J + .03, 0), (J + .03, -high), (J - .02, -high), (J - .04, -high*.80), (J - .05, -high*.62), (J - w*.45, -high*.52), (J - w*.62, -high*.36), (J - w*.66, -high*.26), (H + .005, -high*.16), (H, -high*.06), (H, 0)]
    m.solid([(u + s*x, z + y) for x, y in q], d - deep, d + .017, tone=tone*.93); m.box(*sorted((u + s*(H + .014), u + s*(H + .034))), d - deep + .002, d - .02, z - .05, z + .05, tone=tone*.5, bevel=0)          # behind the joint between shelf and arch

def niche(u, J, H, z, apex, deep, d=0., seed=1, back=(), foot=FLOOR, kind='court', ring=.21, step=0., low=-.25, turn=48., rise=1.08):
    """A pointed niche in the wall one stands before: side walls, corbels, vault, back wall with its doors. Returns the holes it needs in that wall."""
    A = m.point(u, 2*H, z, apex, 8, turn, rise); B = voussoirs(A, z, ring, d, seed); tunnel(A, z, deep, d, seed, kind)
    for s in (-1, 1): corbel(u, s, J, H, z, deep, d)
    split = 1.25 if kind != 'smooth' else None
    with m.at(u - J, -d, 1): wall(.006, deep, low, z - .02, kind=kind, seed=seed + 1, split=split, drip=False)
    with m.at(u + J, -d, 3): wall(-deep, -.006, low, z - .02, kind=kind, seed=seed + 2, split=split, drip=False)
    if back is not None:
        wall(u - J - .02, u + J + .02, low, apex + .03, d - deep, [o.poly for o in back], kind, seed + 3, split=split, drip=False)
        with m.at(0, -(d - deep)): p.EDGE[0] = .0065; [o.fill() for o in back]; p.EDGE[0] = .007
    if step: m.box(u - J - .0, u + J + .0, d - deep, d - .0, low, foot + step, mat='HeroPave', tone=p.SAND*.72, bevel=.015)
    return [m.rect(u, 2*J, low - 9, z), B]


# --- the front ----------------------------------------------------------------------------------------------------------------------------------------------
def slit(u, z0=2.31, h=.57, w=.13):
    o = p.slit(u, z0, h, w); f = o._f
    def g(q): f(q); m.box(u - w/2 - .16, u + w/2 + .10, -.02, .055, z0 - .034, z0 - .006, mat='HeroIron', tone=(.10, .10, .10), bevel=0)
    o._f = g; return o

def plain(a, b, top, slits=(), seed=1, kind='smooth', low=-3., split=.9, core=(.04, .04), others=()):
    with side(a, b) as L:
        O = [slit(u) for u in slits] + list(others); wall(0, L, low, top, 0, [o.poly for o in O], kind, seed, core, split); p.EDGE[0] = .0065; [o.fill() for o in O]; p.EDGE[0] = .007

def door_arch(u): return m.point(u, 2.16, -.3, 3.10, 8, 46., .84)

def portal():
    x0, x1 = CX - 2.6, CX + 2.6; back = -6.9; J, H = 1.68, 1.55; C = 1.62; body = HIGH - .27; through = p.through(CX - x0, -.3, 2.16, 3.4, .50, door_arch(CX - x0)); u = CX - x0
    with side((x0, PY), (x1, PY)) as L:
        holes = niche(u, J, H, 1.90, 3.67, C, -.045, 201, [through], kind='smooth', ring=.20, turn=43., rise=.82); f0, zf = .73, 3.93                                # a sunk field round the arch, flat posts beside it, a band above
        for a, b, k in ((0, f0, 202), (L - f0, L, 203)): wall(a, b, -3., body, 0, (), 'smooth', k, core=(.04, 0.) if a == 0 else (0., .04), split=1.62, length=(.40, .74), drip=False)
        wall(f0, L - f0, zf, body, 0, (), 'smooth', 204, core=(0, 0), length=(.45, .95)); wall(f0 - .01, L - f0 + .01, -3., zf + .01, -.045, holes, 'smooth', 205, core=(0, 0), split=1.62, length=(.40, .9), drip=False)
        for a, s in ((f0, 1), (L - f0, 3)):
            with m.at(a, 0, s): m.flat([(0, -.4), (.06, -.4), (.06, zf), (0, zf)] if s == 1 else [(-.06, -.4), (0, -.4), (0, zf), (-.06, zf)], 0, tone=GOLD*.8)
        m.under([(f0, L - f0)], -.06, 0., zf, tone=GOLD*.7); m.box(u - J - .02, u + J + .02, -C - .1, -.05, -.6, .035, mat='HeroPave', tone=GREY*.62, bevel=.01); m.box(u - J + .0, u + J, -.08, -.045, -3., .034, mat='HeroPave', tone=GREY*.62, bevel=0)
        board(u, -.42, 2.66); plate12(.42, 2.71)
    for a, b, k in (((x1, PY), (x1, back), 206), ((x0, back), (x0, PY), 207), ((x1, back), (x0, back), 208)):
        with side(a, b) as L: wall(0, L, -3. if k < 208 else 3.6, body, 0, (), 'smooth', k, split=1.62 if k < 208 else None, length=(.35, .75))
    P = [(x0, PY), (x1, PY), (x1, back), (x0, back)]; p.coping(P, body, .06, .27, .34, body + .1, tone=COPE); p.lid(P, body + .1, ROOF)

def wings():
    body = WING - .24; back = -7.3
    for P, first, s, k in (([(-.83, F), (-.37, F - .78), (CX - 2.5, F - .78), (CX - 2.5, back), (-.83, back)], 0, [None, CX - 2.95 + .37], 220), ([(CX + 2.5, F - 1.06), (8.30, F - 1.06), (8.30, back), (CX + 2.5, back)], 1, [3.26 - 2.5], 230)):
        n = len(P)
        for i in range(n):
            o = [s[i]] if i < len(s) and s[i] is not None else []; low = -3. if i < (2 if first == 0 else 2) else 3.7; plain(P[i], P[(i + 1) % n], body, o, k + i, low=low, split=1.3 if low < 0 else None)
        p.coping(P, body, .05, .24, .30, body + .08, tone=COPE); p.lid(P, body + .08, ROOF)

def board(u, d, z):
    """The wooden board over the way in, hung on two chains, with our own lettering."""
    w, h = .76, .36; s = [(-w, 0), (w, 0), (w - .02, .10), (w - .16, .14), (w - .18, .22), (.42, .32), (0, h), (-.42, .32), (-w + .18, .22), (-w + .16, .14), (-w + .02, .10)]; q = [(u + a, z + b) for a, b in s]; m.solid(q, d - .045, d, 'HeroWood', SIGNWOOD*1.35)
    a = np.array([(-.60, .045), (.60, .045), (.60, .225), (-.60, .225)]); m.flat([(u + x, z + y) for x, y in a], d + .004, 'HeroSign', (1.25, 1.2, 1.1), uv=np.array([(0, .5), (1, .5), (1, 1), (0, 1)]))
    for x in (-.55, .55): m.tube([(u + x, d - .02, z + .2), (u + x*.95, d - .1, z + .75)], .008, 5, 'HeroIron', IRON)

def plate12(u, z):
    m.solid(m.disc(u, z, .15, 24), -.01, .035, tone=PALE*1.12)
    m.flat(m.disc(u, z, .125, 20), .0365, 'HeroSign', (1, 1, 1), uv=np.array([(.125 + .11*x[0], .25 + .22*x[1]) for x in m.disc(0, 0, 1., 20)]))

def leaves():
    """The two leaves of the gate, folded back against the sides of the way: planks, iron bands, rows of nails. The left one hides nothing a car needs."""
    y0 = PY + 1.62 + .50
    for s in (-1, 1):
        x = CX + s*1.09; a, b = (x, y0 + .03), (x - s*.17, y0 + 1.05); a, b = (b, a) if s < 0 else (a, b)
        with side(a, b) as L:
            up = [(L, 2.16), (0, 2.16)]; m.solid([(0, FLOOR + .03), (L, FLOOR + .03), *up], -.07, 0., 'HeroWood', DOORWOOD*.9)
            for z in (.35, 1.0, 1.65): m.box(.03, L - .03, -.078, .010, z - .035, z + .035, mat='HeroIron', tone=IRON*np.array(1.6) if hasattr(IRON, 'shape') else [c*1.6 for c in IRON], bevel=0); [m.box(u - .016, u + .016, -.085, .02, z - .016, z + .016, mat='HeroIron', tone=(.05, .045, .04), bevel=0) for u in np.linspace(.09, L - .09, 7)]


def front():
    portal(); wings(); leaves(); a = OUTER
    plain(a[0], a[1], TOP - .22, [13.9 - 3.4*k + 3.4 for k in range(6) if .6 < 13.9 - 3.4*k + 3.4 < 19.4], 240); plain(a[2], a[3], TOP - .22, [1.2 + 3.4*k for k in range(5)], 241)


# --- the court ------------------------------------------------------------------------------------------------------------------------------------------------------
def cell_door(u, seed): r = np.random.default_rng(seed); return p.leaf_door(u + r.uniform(-.25, .25), FLOOR + .15, .95, 1.80, .22, lin(('4a2a18', '5b2a1a', '3d2618')[seed % 3]))

def bays(P0, P1, us, z=1.62, apex=3.42, J=1.30, H=1.17, deep=2.2, seed=300, way=None, blind=(), kind='court', top=TOP - .22, foot=-.3):
    """A wall to the court with its pointed niches. us: their middles; way: the one that is the passage to the street; blind: only sunk a hand deep."""
    with side(P0, P1) as L:
        holes = []
        for i, u in enumerate(us):
            k = seed + 10*i; j, h = (J, H) if not isinstance(J, dict) else (J[i], H[i])
            if i == way:
                t = Opening(u, -.3, 2.16, 3.4, lambda o: None, door_arch(u)); holes += niche(u, j, h, z, apex, HALL - (PY + 1.62 + .50), 0., k, [t], kind='court')
            elif i in blind: holes += niche(u, j, h, z, apex, .16, 0., k, [], kind=kind)
            else: holes += niche(u, j, h, z, apex, deep, 0., k, [cell_door(u, k), p.lattice(u + (.1 if i % 2 else -.1), 2.42, .46, .56, 'square', .10)], step=.15)
        wall(0, L, foot, top, 0, holes, kind, seed + 7, split=None, core=(.0, .0))

def court():
    n = 9; us = [15.60 - (CX + PITCH*(4 - k) - (0. if k != 0 else 0)) for k in range(n)]; us = [u for u in us if 1.4 < u < 25.6]; way = min(range(len(us)), key=lambda i: abs(us[i] - (15.60 - CX))); C = COURT
    bays(C[0], C[1], us, way=way, seed=300)
    for i, (a, b) in enumerate(((C[1], C[2]), (C[5], C[0]))): L = np.hypot(b[0] - a[0], b[1] - a[1]); bays(a, b, [L/2], J=1.0, H=.88, apex=3.15, seed=420 + 20*i, deep=1.9)
    for i, (a, b) in enumerate(((C[2], C[3]), (C[4], C[5]))): L = np.hypot(b[0] - a[0], b[1] - a[1]); bays(a, b, [L/2] if L < 6 else [L/2 - 1.6, L/2 + 1.6], seed=460 + 30*i)
    L = np.hypot(C[4][0] - C[3][0], C[4][1] - C[3][1]); k = 9; bays(C[3], C[4], [L*(i + .5)/k for i in range(k)], blind=range(k), kind='pale', seed=520, z=1.75, apex=3.35)
    p.floor([(15.60, HALL), (17.80, 2.60), (17.97, 6.07), (-14.71, 7.65), (-13.60, 2.40), (-11.40, HALL)], FLOOR, size=(.5, 1.0), row=(.40, .62), seed=8, tint=.62)
    p.floor([(CX - 1.30, PY + 1.60), (CX + 1.30, PY + 1.60), (CX + 1.30, HALL + .02), (CX - 1.30, HALL + .02)], FLOOR - .003, size=(.4, .8), row=(.36, .5), seed=9, tint=.55)
    x, y = -4.6, 3.9                                                                                      # the eight-sided stone stand in the court
    m.turned(x, -y, [(.44, 0.), (.44, .10), (.38, .12), (.38, .52), (.52, .56), (.54, .60), (.54, .74), (.0, .76)], 8, tone=SAND*.8)
    for k in range(8):                                                                                     # two small openings in each of its sides
        with m.at(x, y, k/2):
            for u in (-.065, .065): m.flat(m.point(u, .085, .17, .43, 4), .38*cos(pi/8) + .003, 'HeroDark', tone=DARK)


# --- other sides and the roof -------------------------------------------------------------------------------------------------------------------------------------------
def rest():
    a = OUTER; top = TOP - .22; S = {3: [3.2, 7.0, 10.8], 4: [], 5: [], 6: [2.2, 5.6], 7: [], 8: [3., 6.6, 10.2]}
    for i, s in S.items():
        A, B = a[i], a[(i + 1) % 9]; plain(A, B, top, s, 260 + i, kind='court' if i != 5 else 'pale')
    # copings: once round the outside, once round the court
    p.coping([a[0], a[1], a[2], *a[3:]], top, .06, .22, .27, top + .06, tone=COPE); p.coping(COURT, top, .06, .22, .27, top + .06, tone=COPE); z = top + .06
    for i, P in enumerate(([a[0], a[1], a[2], a[3], (24.02, HALL), COURT[0], COURT[1], (-22.99, HALL)], [(-22.99, HALL), COURT[1], COURT[2], COURT[3], a[6], a[7], a[8]], [COURT[0], (24.02, HALL), a[4], a[5], COURT[4], COURT[5]], [COURT[3], COURT[4], a[5], a[6]])): p.lid(P, z, ROOF)
    # the backs of the vaults show as low humps, as behind the left wing in the photograph of 2016; three chimneys
    k = 0
    for x in np.arange(-19., 23., 3.9):
        if abs(x - CX) > 3.6: k += 1; hump(x + (.2 if k % 2 else -.1), -4.2, 1.30 + .12*(k*7 % 4), z, .20 + .04*(k*5 % 4), 600 + k)
    for x, y, s in ((9.8, -6.3, 1), (-8.4, -1.6, 2), (20.4, 2.9, 3)):
        m.box(x - .24, x + .24, -y - .24, -y + .24, z - .05, z + .80, tone=GOLD*.8, bevel=.02); m.box(x - .30, x + .30, -y - .30, -y + .30, z + .80, z + .88, tone=SAND*.8, bevel=.01); m.turned(x, -y, [(.27, z + .87), (.24, z + 1.05), (.12, z + 1.20), (.0, z + 1.24)], 8, tone=GOLD*.75)
    for u, a_, b_ in ((6.0, a[2], a[3]), (3.2, COURT[0], COURT[1]), (20.2, COURT[0], COURT[1])):
        with side(a_, b_): p.spout(u, top + .04, .42)

def hump(x, y, r, z, high, seed): fs.spun(x, -y, lambda t: (r*max(cos(t*pi/2), .02), z - .03 + high*sin(t*pi/2)), 5, lambda n, u, z, rng: (np.tile(ROOF*1.04, (n, 1))*(1 + rng.normal(0, .05, n))[:, None], np.zeros(n)), seed, size=(.5, .9), bevel=.004, sink=.003)


PARTS = dict(front=front, court=court, rest=rest)
def build(only=None):
    for k, f in PARTS.items():
        if not only or k in only: f()


def hull():
    B = m.hull_box; w = 1.08; y1 = F - 1.53 - .04
    def body(P, z0, z1): m.hull_prism(P, z0, z1)
    body([(-21.42, -7.77), (CX - 1.2, F), (CX - 1.2, HALL), (-22.99, HALL)], -3., TOP); body([(CX + 1.2, F), (23.78, F), (24.02, HALL), (CX + 1.2, HALL)], -3., TOP); body([(CX - 1.2, F), (CX + 1.2, F), (CX + 1.2, HALL), (CX - 1.2, HALL)], 3.1, TOP)
    body([(-22.99, HALL), (-11.4, HALL), (-13.6, 2.4), (-14.7, 7.45), (-14.82, 8.07), (-23.82, 7.23), (-24.06, 5.83)], -3., TOP); body([(15.6, HALL), (24.02, HALL), (24.22, 6.03), (17.98, 6.43), (17.96, 5.87), (17.8, 2.6)], -3., TOP); body([(-14.7, 7.45), (17.96, 5.87), (17.98, 6.43), (-14.82, 8.07)], -3., TOP)
    body([(-.83, F), (-.37, F - .78), (CX - 2.6, F - .78), (CX - 2.6, F)], -3., WING); body([(CX + 2.6, F), (CX + 2.6, F - 1.06), (8.3, F - 1.06), (8.3, F)], -3., WING)
    B(CX - 2.6, CX - 1.66, y1, F, -3., HIGH); B(CX + 1.66, CX + 2.6, y1, F, -3., HIGH); B(CX - 1.66, CX + 1.66, y1, F, 3.2, HIGH)
