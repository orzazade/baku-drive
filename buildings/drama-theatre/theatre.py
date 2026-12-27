"""The Academic National Drama Theatre of Baku, stone by stone. Sizes are in sizes.py. Walls are laid in the local axes of mason.py (u to the right seen from outside, d out of the wall, z up from the floor before the doors)."""
import numpy as np
from math import pi, hypot
import mason as m, carve as c, finestone as f, girih, letters, cladding as k, figure
from sizes import *

SAND = np.array([.660, .492, .362]); TRIMS = np.array([.660, .478, .342]); ROSE = np.array([1.05, .975, .92])          # ROSE: the wall behind the columns, always in the shade, is a little redder
CARPET = np.array([.235, .082, .058]); DARK = np.array([.055, .048, .040]); STEP = np.array([.335, .305, .280]); WOOD = np.array([.040, .026, .020]); SHEET = np.array([.50, .52, .52]); BRONZE = np.array([.120, .070, .045]); WHITE = np.array([.72, .72, .70])
front = lambda: m.at(0, FRONT, 0, F)
def side(s): return m.at(s*W, FRONT, 1 if s > 0 else 3, F)          # u = s*Y
def rear(y): return m.at(0, FRONT + y, 2, F)                         # u = -x
span = lambda s, a, b: tuple(sorted((s*a, s*b)))

_r = np.random.default_rng(1960); ROWS = np.cumsum(np.tile([.62, .50, .66, .56, .60, .52], 12)) - 7.5; ROWS = np.sort(np.append(ROWS[abs(ROWS - 7.2) > .2], 7.2))
def look(n, u, z, rng):
    """Smooth limestone, cream with some grey and some warm stones."""
    t = SAND*(1 + rng.normal(0, .035, n))[:, None]*(1 + rng.normal(0, 1, n)[:, None]*np.array([.008, 0, -.018])); old = rng.random(n); t[old < .13] *= rng.uniform(.80, .92, (old < .13).sum())[:, None]; t[old > .93] *= 1.06; return t, rng.normal(.0, .0008, n)
def inside(n, u, z, rng): t, o = look(n, u, z, rng); return t*.97*ROSE*np.where(rng.random(n) < .16, .84, 1.)[:, None], o

seed = [0]
def wall(u0, u1, z0, z1, d=0., holes=(), core=(0., 0.), looks=look, drips=(), length=(.65, 1.45), zs=None):
    if u1 - u0 < .02 or z1 - z0 < .02: return
    seed[0] += 1; near = [h for h in holes if min(p[0] for p in h) < u1 and max(p[0] for p in h) > u0 and min(p[1] for p in h) < z1 and max(p[1] for p in h) > z0]
    f.wall(u0, u1, z0, z1, d, near, zs=ROWS if zs is None else zs, length=length, look=looks, seed=seed[0], bevel=.004, sink=.004, core=core, drips=drips)


def tone(n=None, base=TRIMS, even=.03): q = 1 + _r.normal(0, even, n or 1)[:, None]; return (base*q) if n else (base*q)[0]
def ledge(u0, u1, prof, path=None, mat='HeroStone', closed=False, stone=1.5): m.moulding(path or [(u0, 0.), (u1, 0.)], prof, closed=closed, stone=stone, mat=mat, even=.035)
def reveal(poly, d, deep, foot=True, t=None): m.around([tuple(p) for p in poly], [(0, -deep), (0, 0)], d, skip_foot=not foot, tone=tone() if t is None else t)
def pane(poly, d, cols=(.5,), bars=(.62,), frame=.06, sash=.045): m.window([tuple(p) for p in poly], d, cols=cols, bars=bars, frame=frame, sash=sash, wood=WOOD)


# ---------------------------------------------------------------------------------------------------------------- the grooved ground floor
def grooved(u0, u1, d=0., z1=LEDGE - .05, z0=-.06, ends=(0, 0)):
    """Big smooth stones with four deep level lines."""
    g = .028; zz = [z0] + [q for z in GROOVES if z < z1 - .1 for q in (z - g, z + g)] + [z1]
    for a, b in zip(zz[::2], zz[1::2]): wall(u0, u1, a, b, d, zs=[a, b], length=(1.5, 2.6))


def ground():
    h, top = DOOR; jamb = .34; set_ = .35
    with front():
        for s in (-1, 1): grooved(*span(s, P*3 + 1.31, W))
        g = .028; deep = -set_ - .75; E = P*3 + 1.31; L = [[(-W, 0), (-E, 0)]] + [[(P*(i - 2.5) - PIER, 0), (P*(i - 2.5) + PIER, 0)] for i in range(6)] + [[(E, 0), (W, 0)]]          # the grooves, from door to door
        for i, (l, r) in enumerate(L):
            for z in GROOVES:
                f_ = -set_ if z > top else deep; q = ([(P*(i - 4) + h, f_)] + ([(P*(i - 4) + h, -set_)] if z < top else []) + [(l[0], -set_)] if i else []) + [l, r] + ([(r[0], -set_)] + ([(P*(i - 3) - h, -set_)] if z < top else []) + [(P*(i - 3) - h, f_)] if i < 7 else [])
                if z > top: q = [(l[0], -set_)]*(i > 0) + [l, r] + [(r[0], -set_)]*(i < 7)
                ledge(0, 0, [(0, z - g), (-.045, z - g*.6), (-.045, z + g*.6), (0, z + g)], path=q, stone=4.)
        for i in range(6): x = P*(i - 2.5); grooved(x - PIER, x + PIER, z1=LEDGE - .003)
        for i in range(7):
            x = P*(i - 3); a, b = (x - P/2 + PIER if i else -(P*3 + 1.31)), (x + P/2 - PIER if i < 6 else P*3 + 1.31)
            for u, t in ((a, 1), (b, 3)):          # the sides of the piers
                with m.at(u, 0, t): grooved(*((0, set_) if t == 1 else (-set_, 0)), z1=LEDGE - .003)
            for q, t in ((x - h, 1), (x + h, 3)):
                m.box(*sorted((q, q + (.07 if t == 3 else -.07))), -1.14, -1.03, -.05, top, tone=SAND*.7, bevel=0)          # ends the grooves behind the door frame
                lo, hi = sorted((a if t == 1 else b, q)); grooved(lo, hi, -set_, z1=top)
                with m.at(q, set_, t): grooved(*((0, .75) if t == 1 else (-.75, 0)), z1=top)
            wall(a, b, top, LEDGE - .02, -set_, zs=[top, LEDGE - .02], length=(1.2, 1.9)); m.under([(a, b)], -set_, -1.1, top, tone=tone()*.8)
            ledge(a, b, [(-set_, top - .001), (-set_ + .03, top + .02), (-set_ + .03, top + .05), (-set_, top + .07)], stone=3.)
            m.box(a, b, -set_ - .02, -.002, LEDGE - .09, LEDGE + .004, tone=tone(), bevel=0); door(x, -1.02)
            if 0 <= i < 6: u = P*(i - 2.5); lamp(u + PIER*.35)


def lamp(u):
    m.box(u - .11, u + .11, .03, .30, LEDGE - .10, LEDGE + .03, mat='HeroMetal', tone=WHITE*.95, bevel=.01); m.box(u - .05, u + .05, -.02, .06, LEDGE - .20, LEDGE - .11, mat='HeroMetal', tone=WHITE*.5, bevel=.004)



def door(x, d):
    """Two dark leaves with eight small panes in each, a dark curtain of glass above."""
    h, top = DOOR; m.flat([(x - h, -.05), (x + h, -.05), (x + h, top), (x - h, top)], d - .03, 'HeroWood', WOOD*.35)
    m.boxes(np.array([(x - h + .05, d, top/2), (x + h - .05, d, top/2)]), (.10, .10, top), 'HeroWood', WOOD, .008); m.boxes(np.array([(x, d, top - .06), (x, d, 2.42)]), (2*h - .2, .10, .12), 'HeroWood', WOOD, .008); m.flat([(x - h + .1, 2.48), (x + h - .1, 2.48), (x + h - .1, top - .12), (x - h + .1, top - .12)], d + .01, 'HeroGlass', (.012, .012, .012))
    for s in (-1, 1):
        a, b = sorted((x + s*.015, x + s*(h - .10))); w = b - a; mid = (a + b)/2; m.boxes(np.array([(a + .06, d, 1.18), (b - .06, d, 1.18)]), (.12, .06, 2.34), 'HeroWood', WOOD*1.2, .006); m.boxes(np.array([(mid, d, .30), (mid, d, 1.0), (mid, d, 2.27)]), (w - .24, .055, .18), 'HeroWood', WOOD*1.2, .006); m.boxes(np.array([(mid, d - .005, .62)]), (w - .24, .04, .50), 'HeroWood', WOOD*1.05, .02)
        us, zs = np.linspace(a + .12, b - .12, 3), np.linspace(1.09, 2.18, 5); m.boxes(np.array([(us[1], d, 1.64)]), (.035, .05, 1.1), 'HeroWood', WOOD, 0); m.boxes(np.array([(mid, d, z) for z in zs[1:-1]]), (w - .24, .05, .035), 'HeroWood', WOOD, 0)
        for i in range(2):
            for j in range(4): e = _r.normal(0, .003, 2); m.put('HeroGlass', [(us[i], d + .004 + e[0], zs[j]), (us[i + 1], d + .004 + e[1], zs[j]), (us[i + 1], d + .004 - e[0], zs[j + 1]), (us[i], d + .004 - e[1], zs[j + 1])], np.tile([0, 1., 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), np.array([.060, .044, .026])*_r.uniform(.5, 1.4))
        m.boxes(np.array([(x + s*.10, d + .06, 1.05)]), (.03, .05, .42), 'HeroMetal', (.42, .30, .12), .008)


# ---------------------------------------------------------------------------------------------------------------- the front above
def ribbon(line, wide, n=5):
    """Outline of a bent groove: a soft line through the points, as wide as `wide` says at each of them."""
    L = np.array(line, float); w = np.asarray(wide, float); k_ = len(L); e = np.vstack([2*L[0] - L[1], L, 2*L[-1] - L[-2]]); out, ww = [], []
    for i in range(k_ - 1):
        for t in np.arange(n if i < k_ - 2 else n + 1)/n: a, b, c_, d_ = e[i:i + 4]; out.append(.5*(2*b + (c_ - a)*t + (2*a - 5*b + 4*c_ - d_)*t*t + (3*b - 3*c_ + d_ - a)*t**3)); ww.append(w[i] + (w[i + 1] - w[i])*t)
    q = np.array(out); g = np.gradient(q, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; nn = np.stack([-g[:, 1], g[:, 0]], 1)*np.array(ww)[:, None]/2; return np.vstack([q - nn, (q + nn)[::-1]])


# grooves of one carved stone, .74 wide and .36 high, seen on the parapet beside the right stairs
CURL = [([(.070, .185), (.052, .260), (.098, .318), (.150, .285), (.148, .232), (.112, .222), (.104, .252)], [.010, .020, .024, .024, .020, .016, .010]), ([(.150, .030), (.235, .110), (.340, .180), (.460, .222), (.570, .215), (.645, .165), (.650, .100), (.600, .062), (.560, .085)], [.008, .022, .030, .034, .034, .032, .028, .022, .012]),
        ([(.262, .055), (.335, .108), (.415, .142), (.500, .145)], [.014, .044, .050, .012]), ([(.290, .022), (.370, .042), (.460, .022)], [.010, .040, .010]), ([(.200, .335), (.262, .290), (.330, .335)], [.012, .034, .012]), ([(.380, .335), (.470, .288), (.560, .300), (.590, .338)], [.012, .036, .040, .012]), ([(.640, .335), (.690, .275), (.712, .215)], [.012, .034, .010]), ([(.030, .030), (.048, .090), (.036, .150)], [.040, .030, .010]), ([(.205, .235), (.255, .205), (.330, .235)], [.008, .030, .008])]
def scroll(u, z, w, h, d, flip=1.):
    """One stone with a small curl and a long bent leaf, their outlines cut deep. (u, z): its left lower corner; d: its face."""
    f_ = np.array([w/.74, h/.36]); X = lambda q: (lambda v: v if flip > 0 else (v*[-1, 1] + [2*u + w, 0])[::-1])(q*f_ + [u, z])
    c.plate([(u, z), (u + w, z), (u + w, z + h), (u, z + h)], [X(ribbon(a, b, 3)) for a, b in CURL], d - .060, d, .005, tone=tone()*1.02)


def rail(u0, u1, z0, z1, d0, d1, n=None, post=.05, flip=1.):
    """A low parapet of carved stones between d0 and d1 with a plain top."""
    cap = .085; n = n or max(1, round((u1 - u0)/.80)); w = (u1 - u0 - 2*post)/n; e = .045
    m.box(u0, u1, d0, d1 - .066, z0, z1 - cap, tone=tone()*.34, bevel=0.); m.box(u0, u1, d1 - .070, d1, z0, z0 + e, tone=tone(), bevel=.004); m.box(u0, u1, d1 - .070, d1, z1 - cap - e, z1 - cap, tone=tone(), bevel=.004)
    for i in range(n + 1): x = u0 + post + w*i; m.box(x - (post if i in (0, n) else .022), x + (post if i in (0, n) else .022), d1 - .070, d1 - .002, z0 + e, z1 - cap - e, tone=tone(), bevel=.004)
    for i in range(n): scroll(u0 + post + w*i + .02, z0 + e, w - .04, z1 - z0 - cap - 2*e, d1 - .012, flip)
    m.box(u0 - .02, u1 + .02, d0 - .03, d1 + .045, z1 - cap, z1, tone=tone()*1.03, bevel=.012)


def clipped(q, x0, x1, y0, y1):
    """A hole cut off at the frame; None when hardly anything is left."""
    for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []; v = (q[:, ax] - lim)*sg
        for i in range(len(q)):
            j = (i + 1) % len(q)
            if v[i] >= 0: out.append(q[i])
            if (v[i] >= 0) != (v[j] >= 0): out.append(q[i] + (q[j] - q[i])*v[i]/(v[i] - v[j]))
        if len(out) < 3: return None
        q = np.array(out)
    x, y = q.T; return q if abs(x@np.roll(y, -1) - y@np.roll(x, -1))/2 > 6e-4 else None


def lattice():
    """Holes of one square of the screen, side 1: a star of eight points at (0, 0), its eight petals, a round hole at (.5, .5) and four darts round that."""
    turn = lambda q, a, x, y: np.array([(u*np.cos(a) - v*np.sin(a) + x, u*np.sin(a) + v*np.cos(a) + y) for u, v in q]); a = pi*np.arange(16)/8; r = np.where(np.arange(16) % 2, .150, .088)
    axis = [(.142, 0), (.212, -.058), (.395, -.058), (.466, -.026), (.466, .026), (.395, .058), (.212, .058)]; slant = [(.142, 0), (.212, -.058), (.400, -.058), (.474, -.024), (.486, 0), (.474, .024), (.400, .058), (.212, .058)]
    dart = [(-.168, -.388), (0, -.360), (.168, -.388), (.072, -.298), (.040, -.212), (-.040, -.212), (-.072, -.298)]; w = 2*pi*np.arange(14)/14
    return [np.stack([r*np.cos(a), r*np.sin(a)], 1)] + [turn(slant if i % 2 else axis, pi*i/4, 0, 0) for i in range(8)] + [np.stack([.5 + .152*np.cos(w), .5 + .152*np.sin(w)], 1)] + [turn(dart, pi*i/2, .5, .5) for i in range(4)]
STAR = lattice()


def screen(u0, u1):
    """The tall niche: deep sides, a plain frame, a star screen, darkness behind."""
    z0, z1 = NICHE[2], HEAD; R = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]; reveal(R, 0., SCREEN, t=tone(base=SAND)); e = .20; I = [(u0 + e, z0 + e), (u1 - e, z0 + e), (u1 - e, z1 - e), (u0 + e, z1 - e)]
    c.plate(R, [I], -SCREEN - .13, -SCREEN, .012, tone=tone()); c.edge(I, [(0, 0), (.0, .03), (.05, .03), (.06, 0)], -SCREEN, tone=tone())
    p = .775; x0, x1, y0, y1 = u0 + e, u1 - e, z0 + e, z1 - e; n = round((y1 - y0)/p); q_ = (y1 - y0)/n
    H = [clipped(h*[p, q_] + [(x0 + x1)/2 + p*i, y0 + q_*j], x0 + .016, x1 - .016, y0 + .016, y1 - .016) for j in range(-1, n + 1) for i in range(-2, 3) for h in STAR]
    c.plate(I, [h for h in H if h is not None], -SCREEN - .13, -SCREEN - .03, .008, tone=tone()*1.02, rim=False)
    b = .85; reveal(I, -SCREEN - .13, b, t=SAND*.30); m.flat(I, -SCREEN - .13 - b, 'HeroStone', SAND*.10)


def stage():
    """Pylons with their screens, the beam with the name."""
    with front():
        wall(-W, W, HEAD, WALL + .1, 0., drips=[(-W, W, WALL, .10, .9)]); a, b, z = NICHE
        for s in (-1, 1):
            for p, q in ((OPEN, a), (b, W)): wall(*span(s, p, q), LEDGE - .05, HEAD, 0.)
            u0, u1 = span(s, a, b); wall(u0, u1, LEDGE - .05, z, 0.); screen(u0, u1); x = s*OPEN
            with m.at(x, 0, 3 if s > 0 else 1): wall(*((-1.0, 0) if s > 0 else (0, 1.0)), LEDGE - .02, HEAD, 0.)
        ledge(-OPEN - .30, OPEN + .30, [(0, HEAD - .055), (.05, HEAD - .05), (.05, HEAD + .012), (0, HEAD + .02)], stone=2.2)
        for word, a, b in (('AZƏRBAYCAN', -13.71, -8.09), ('DÖVLƏT', -7.06, -3.27), ('AKADEMİK', -2.21, 2.58), ('MİLLİ', 3.60, 6.12), ('DRAM', 6.90, 9.64), ('TEATRI', 10.63, 13.65)): letters.writing(word, a, b, 17.02, .48, .0, out=.135, mat='HeroStone', tone=TRIMS*[.92, .90, .86], ends=True)
        m.box(-15.95, -15.50, -.02, .045, 1.35, 2.05, mat='HeroMetal', tone=WHITE, bevel=.008)          # the plate beside the doors, without its words


def columns():
    zs = [LEDGE, 4.75] + list(np.arange(5.55, 14.3, .86)) + [14.90]; wide = lambda z: np.interp(z, [4., 7.5, 11., 14.9], [.585, .560, .490, .405])
    for i in range(6):
        x = P*(i - 2.5); y = COL; R = lambda z, j, o=0.: (x + (wide(z) + o)/np.cos(pi/8)*np.cos(pi/8 + j*pi/4), y + (wide(z) + o)/np.cos(pi/8)*np.sin(pi/8 + j*pi/4), z)
        Q = [np.array([R(a, j), R(a, j + 1), R(b, j + 1), R(b, j)]) for a, b in zip(zs[:-1], zs[1:]) for j in range(8)]; t = SAND*(1 + _r.normal(0, .035, len(Q)))[:, None]; t[_r.random(len(Q)) < .15] *= .88; k.plates(Q, t, gap=.003, bevel=.003, thick=.03)
        for a, b in zip(zs[:-1], zs[1:]): k.body([R(a, j, -.022)[:2] for j in range(8)], lambda p, q, w: ((x + (p - x)*(1 + w*((wide(b) - .022)/(wide(a) - .022) - 1))), y + (q - y)*(1 + w*((wide(b) - .022)/(wide(a) - .022) - 1)), a + (b - a)*w), 0, 1, SAND*.6)
        with front(): capital(x, -y, 14.88, HEAD)


def capital(u, d, z0, z1):
    """A bell that grows from the eight sides of the column to a square, under a flat slab. Three rows of pointed arches stand on it, each row further out than
    the one below; between the arches the stone is cut deep, in every arch lies a leaf."""
    m.turned(u, d, [(.0, z0 - .02), (.49, z0 - .02), (.565, z0 + .02), (.565, z0 + .075), (.54, z0 + .11), (.0, z0 + .11)], 8, True, tone=tone(), start=pi/8); h = z1 - z0 - .11 - .19; nt, nz = 288, 72; zb = z0 + .10
    w, t = np.meshgrid(2*pi*np.arange(nt + 1)/nt, np.linspace(0, 1, nz + 1)); sq = 1/np.maximum(abs(np.cos(w)), abs(np.sin(w))); x = np.tan((w + pi/4) % (pi/2) - pi/4)
    base = np.interp(t, [0, .32, .34, .64, .66, 1], [.465, .555, .60, .665, .705, .765])*(1 + (np.minimum(sq, 1.34) - 1)*np.interp(t, [0, .12, .30, .7, 1], [0, .45, .85, 1, 1])); cut, lit = np.zeros_like(t), np.ones_like(t)
    for lo, hi, n, sh in ((0., .33, 3, 0.), (.33, .65, 3, .5), (.65, 1.0001, 4, 0.)):
        on = (t >= lo) & (t < hi); g = (t - lo)/(hi - lo); v = ((x + 1)/2*n + sh) % 1 - .5; half = .47*np.where(g < .30, 1, np.sqrt(np.clip(1 - ((np.clip(g, .30, 1) - .30)/.66)**1.9, 0, 1))); e = half - abs(v)          # e: how far inside the arch
        rim = np.clip(1 - abs(e - .055)/.055, 0, 1)**.5; field = e > .11; li = .24*np.sqrt(np.clip(1 - ((g - .36)/.36)**2, 0, 1)); leaf_ = np.clip(1 - (v/np.maximum(li, 1e-3))**2, 0, 1)**.5*(li > .02); vein = np.exp(-(v/.025)**2)*(li > .05)
        k = np.where(e < 0, -.060, np.where(field, -.036 + .052*leaf_ - .016*vein*leaf_, .024*rim)); cut += on*k; lit *= np.where(on, np.where(e < 0, .50, np.where(field, .62 + .36*leaf_, 1.)), 1.)
    q = base + cut; X = np.stack([u + q*np.cos(w), d + q*np.sin(w), zb + h*t], 2); N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)); N /= np.linalg.norm(N, axis=2)[..., None]; N[:, [0, -1]] = (N[:, [0]] + N[:, [-1]])/2; N *= np.sign((N[..., 0]*np.cos(w) + N[..., 1]*np.sin(w)).sum())
    F = m.grid_faces(nt + 1, nz + 1); fn = np.cross(X.reshape(-1, 3)[F[0][1]] - X.reshape(-1, 3)[F[0][0]], X.reshape(-1, 3)[F[0][2]] - X.reshape(-1, 3)[F[0][0]]); F = F if fn@N.reshape(-1, 3)[F[0][0]] > 0 else F[:, ::-1]
    m.put('HeroStone', X.reshape(-1, 3), N.reshape(-1, 3), F, np.stack([w*.6, h*t], 2).reshape(-1, 2)/m.TILE, (tone()*lit[..., None]).reshape(-1, 3)); zt = zb + h
    m.boxes(np.array([(u, d, zt + .10)]), (1.66, 1.66, .19), tone=tone(), bevel=.02); m.boxes(np.array([(u, d, zt + .001)]), (1.62, 1.62, .05), tone=tone()*.9, bevel=.005)


def tall(x, d):
    """A pointed window behind the columns with its frame of carved stone."""
    w, z0, spring, high = 2.38, LEDGE + .08, 9.05, 1.71; G = c.gothic(x, w, z0, spring, high, 14); reveal(G, d, .32); D = d - .30; pane(G, D, (.29, .5, .71), tuple((z - z0)/(spring + high - z0) for z in (5.08, 6.42, 7.72, 9.02)), .07, .055)
    I = c.gothic(x, 1.02, 9.02, 9.05, .90, 8); c.bars([(I[2:], False)], .055, D + .012, .05, 'HeroWood', WOOD)
    arch = c.gothic(x, w + .02, z0, spring + .10, high, 14); line = [p for p in arch if p[1] > spring + .09]; line = sorted(line, key=lambda p: -p[0]) if line[0][0] < line[-1][0] else line
    c.edge(line, [(.02, 0), (.02, .05), (.07, .07), (.10, .045), (.29, .045), (.31, .10), (.37, .11), (.40, .07), (.40, 0)], d, tone=tone(), shut=False)
    n = 13; L = np.array(line); run = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; t = (np.arange(2*n) + .5)/(2*n)*run[-1]; mid = np.stack([np.interp(t, run, L[:, i]) for i in (0, 1)], 1); out = mid - [x, spring - .3]; mid = mid + out/np.linalg.norm(out, axis=1)[:, None]*.195
    for p in mid: stamp(rose(.075, 6), [p], d + .044, d + .064, tone()*.95)
    for s in (-1, 1):
        a, b = sorted((x + s*(w/2 + .05), x + s*(w/2 + .36))); m.box(a, b, d - .02, d + .05, LEDGE, 8.36, tone=tone(), bevel=.01); m.box(a + .07, b - .07, d + .04, d + .075, LEDGE + .2, 8.26, tone=tone()*.93, bevel=.012)
        for z in np.arange(LEDGE + .45, 8.2, .27): stamp(rose(.06, 4), [((a + b)/2, z)], d + .074, d + .09, tone()*.9)


def busts(d):
    """Six bronze heads of writers on stone brackets between the windows; plain heads, no likeness."""
    rows = [dict(moustache=1.), dict(moustache=0.), dict(moustache=1.1, beard=figure.full_beard(.30, .22)), dict(moustache=.9), dict(moustache=0.), dict(moustache=1.)]
    for i in range(6):
        x = Q*(i - 2.5); a, b = x - (Q/2 - 1.24), x + (Q/2 - 1.24)
        if i == 0: a = x - .62
        if i == 5: b = x + .62
        m.box(a, b, d - .02, d + .16, 8.36, 9.12, tone=tone(), bevel=.012); m.box(a - .03, b + .03, d - .02, d + .21, 9.12, 9.20, tone=tone(), bevel=.01); m.box(x - .40, x + .40, d + .10, d + .42, 8.46, 9.12, tone=tone(), bevel=.02); m.box(x - .44, x + .44, d + .08, d + .47, 9.12, 9.21, tone=tone()*1.02, bevel=.012)
        cl = figure.Clay((-.52, -.34, -.02), (.52, .42, 1.18), .021); cl.add(figure.egg((0, 0, .10), (.40, .20, .20)), .02); cl.add(figure.limb((0, 0, .20), (0, .02, .50), .155, .125), .07); cl.add(figure.limb((-.22, 0, .16), (.22, 0, .16), .15, .15), .08)
        def hair(at_, clay, s, R):
            clay.add(figure.egg(at_(0, -.13, .70), np.array([.400, .430, .375])*s, R), .012*s); [clay.add(figure.egg(at_(e*.33, -.06, .56), np.array([.075, .17, .17])*s, R), .02*s) for e in (-1, 1)]
            clay.add(figure.egg(at_([-.10, .10, -.06][i % 3], .20, .90), np.array([.26, .15, .10])*s, R), .02*s)
        figure.head((0, .05, .42), .62, cl, ((-1)**i*.12, 0, 0), hair, rows[i].get('beard'), rows[i]['moustache'], 1.1); cl.cut(figure.block((0, 0, -.5), (2, 2, .5)), .01); V, F_, N = cl.skin(5200); figure.lay([(V, F_, N)], x, d + .27, 9.21, 1., BRONZE, 'HeroMetal')


def stamp(shape, at, d0, d1, t, mat='HeroStone'):
    """One small raised shape many times. shape: points round zero, against the clock."""
    s = np.asarray(shape, float); n = len(s); A = np.asarray(at, float); K = len(A); q = np.roll(s, -1, 0); e = q - s; en = np.stack([e[:, 1], -e[:, 0]], 1); en /= np.linalg.norm(en, axis=1)[:, None]; t = np.broadcast_to(np.asarray(t, float), (K, 3))
    P2 = (A[:, None] + s[None]); V = np.concatenate([np.stack([P2[..., 0], np.full((K, n), d1), P2[..., 1]], 2), np.stack([A[:, 0] + s[:, 0].mean(), np.full(K, d1), A[:, 1] + s[:, 1].mean()], 1)[:, None]], 1); T = np.array([[j, (j + 1) % n, n] for j in range(n)]); m.put(mat, V.reshape(-1, 3), np.tile([0, 1., 0], (K*(n + 1), 1)), (T[None] + np.arange(K)[:, None, None]*(n + 1)).reshape(-1, 3), V[..., [0, 2]].reshape(-1, 2)/m.TILE, np.repeat(t, n + 1, 0))
    a, b = A[:, None] + s[None], A[:, None] + q[None]; o = lambda p, d: np.stack([p[..., 0], np.full((K, n), d), p[..., 1]], 2); V = np.stack([o(a, d0), o(b, d0), o(b, d1), o(a, d1)], 2).reshape(-1, 3); N = np.repeat(np.tile(np.stack([en[:, 0], np.zeros(n), en[:, 1]], 1), (K, 1)), 4, 0); m.put(mat, V, N, m.quads(K*n), V[:, [0, 2]]/m.TILE, np.repeat(t, 4*n, 0)*.88)
def rose(r, n, deep=.42, turn=0.): a = np.arange(2*n)*pi/n + turn; q = np.where(np.arange(2*n) % 2 == 0, r, r*(1 - deep)); return np.stack([q*np.cos(a), q*np.sin(a)], 1)


def loggia():
    d = -DEEP; up = 13.74
    with front():
        G = [c.gothic(Q*(i - 2), 2.38, LEDGE + .08, 9.05, 1.71, 14) for i in range(5)]; H = [c.gothic(Q*(i - 2) + s*.69, .85, up, 14.91, .78, 9) for i in range(5) for s in (-1, 1)]
        wall(-OPEN, OPEN, LEDGE, 13.2, d, G, looks=inside); wall(-OPEN, OPEN, 13.6, 17.0, d, H, looks=inside)
        for i in range(5): tall(Q*(i - 2), d)
        for h in H: reveal(h, d, .30); pane(h, d - .28, (.5,), (.60,), .05, .035)
        busts(d)
        ledge(-OPEN, OPEN, [(d, 13.18), (d + .05, 13.20), (d + .07, 13.27), (d + .07, 13.50), (d + .13, 13.56), (d + .16, 13.60), (d + .16, 13.68), (d, 13.735)], stone=1.4); A = np.arange(-OPEN + .2, OPEN, .24); stamp(rose(.085, 4), np.stack([A, np.full(len(A), 13.385)], 1), d + .069, d + .088, tone()*.95)
        prof = [(.03, 0), (.03, .05), (.09, .075), (.14, .05), (.20, .05), (.23, .08), (.26, .05), (.26, 0)]
        for i in range(5):
            x = Q*(i - 2)
            for s in (-1, 1): q = np.array(c.gothic(x + s*.69, .87, up, 14.93, .78, 9)); q = q[q[:, 1] > 14.92]; q = q[np.argsort(-q[:, 0])]; c.edge(q, prof, d, tone=tone(), shut=False)
            m.box(x - .26, x + .26, d - .02, d + .06, up, 14.93, tone=tone(), bevel=.008); m.box(x - .28, x + .28, d - .02, d + .095, 14.80, 14.95, tone=tone(), bevel=.008)
            for s in (-1, 1): a, b = sorted((x + s*1.119, x + s*1.28)); m.box(a, b, d - .02, d + .06, up, 14.93, tone=tone(), bevel=.008)
        for i in range(6):          # a string runs from arch to arch
            a = Q*(i - 3) + 1.28 if i else -OPEN; b = Q*(i - 2) - 1.28 if i < 5 else OPEN
            ledge(a, b, [(d, 14.80), (d + .05, 14.82), (d + .07, 14.90), (d + .07, 14.95), (d, 14.985)], stone=1.3); ledge(-OPEN if i == 0 else a, b, [(d, 14.995), (d + .012, 15.0), (d + .012, 15.05), (d, 15.055)], stone=3.)
        for s in (-1, 1):          # the two short walls, a flat pilaster at their inner end
            with m.at(s*OPEN, 0, 3 if s > 0 else 1): u = lambda a, b: (-b, -a) if s > 0 else (a, b); wall(*u(1.0, DEEP), LEDGE - .02, 17.0, 0., looks=inside); m.box(*u(DEEP - 1.15, DEEP - .06), -.02, .09, LEDGE, 16.2, tone=tone(base=SAND), bevel=.01); m.box(*u(DEEP - 1.2, DEEP - .03), -.02, .13, 15.95, 16.22, tone=tone(), bevel=.02)
        m.slab(-OPEN - .1, OPEN + .1, d - .1, -.006, LEDGE, True, size=1.2, tint=.9)
        # ceiling: a beam behind the front, steps up to a flat field
        z = HEAD; m.slab(-OPEN, OPEN, -1.45, 0., z - .001, False, size=1.4); wall_y = -1.45; ledge(0, 0, [(0, z), (.05, z + .01), (.05, z + .10), (.0, z + .16), (0, z + .62)], path=[(OPEN, wall_y), (-OPEN, wall_y)], stone=2.) 
        ledge(0, 0, [(0, 16.22), (.05, 16.24), (.08, 16.34), (.20, 16.44), (.24, 16.50), (.24, 16.60), (.36, 16.72), (.36, 16.80), (0, 16.9)], path=[(-OPEN, d), (OPEN, d)], stone=1.8); m.slab(-OPEN, OPEN, d, wall_y, 17.0, False, size=1.6)
        for i in range(7):          # sunk fields over the bays
            x = P*(i - 3); m.around([(x - 1.35, -1.18), (x + 1.35, -1.18), (x + 1.35, -.28), (x - 1.35, -.28)], [(0, 0), (0, .03), (.06, .03), (.08, 0)], 0, skip_foot=False, tone=tone()) if False else m.boxes(np.array([(x, -.28, z - .015), (x, -1.18, z - .015)]), (2.7, .06, .03), tone=tone(), bevel=.004)
        for i in range(7):
            a = P*(i - 3) - P/2 + wide_at if i else -OPEN; b = P*(i - 3) + P/2 - wide_at if i < 6 else OPEN; rail(a, b, LEDGE, 4.60, -.52, -.14, 4 if 0 < i < 6 else 3)
wide_at = .600


# ---------------------------------------------------------------------------------------------------------------- cornice
OUTLINE = [(-W, 0), (W, 0), (W, B), (BAY[1], B), (BAY[1], B + BAY[2]), (BAY[0], B + BAY[2]), (BAY[0], B), (-W, B)]
def crown(path, prof, z, carved=True, stone=1.6):
    """The cornice round any outline: `path` is walked against the clock, points (x, Y)."""
    P_ = [np.array(p, float) for p in path]; n = len(P_); scale = 1.
    with m.at(0, FRONT, 0, F): m.moulding([(p[0], -p[1]) for p in P_], [(o, z + h) for o, h in prof] + [(-1.0, z + prof[-1][1])], closed=True, stone=stone, even=.03, mitre=False)
    if not carved: return
    for i in range(n):
        a, b = P_[i], P_[(i + 1) % n]; before, after = P_[i - 1], P_[(i + 2) % n]; t = (b - a)/np.linalg.norm(b - a); L = np.linalg.norm(b - a); turn = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[tuple(np.round(t).astype(int))]
        cr = lambda p, q: p[0]*q[1] - p[1]*q[0]; e0 = 1 if cr(a - before, t) > 0 else -1; e1 = 1 if cr(t, after - b) > 0 else -1          # outer corners run on, inner ones stop short
        with m.at(a[0], FRONT + a[1], turn, F):
            def row(o, pitch, inset=.06): lo, hi = -e0*o + inset, L + e1*o - inset; k_ = max(1, int((hi - lo)/pitch)); w = (hi - lo)/k_; return lo + w*(np.arange(k_) + .5), w
            U, w = row(.30, .502); z0, d = 18.27, .30; half = w*.37; arcs = []
            for u in U: arcs.append([(u + half*x, z0 + .31*y) for x, y in ((.55, 0), (1, .0), (1., .40), (.86, .66), (.55, .86), (0, 1.03), (-.55, .86), (-.86, .66), (-1., .40), (-1, 0), (-.55, 0))])
            for q in arcs: strip(q, .046, d - .005, d + .085, TRIMS*1.02); c.plate(np.array(q)*[1, 1], [], d - .004, d + .004, 0, tone=TRIMS*.36, rim=False)
            stamp(rose(.100, 3, .5, pi/2), np.stack([U, np.full(len(U), z0 + .13)], 1), d - .004, d + .060, TRIMS*.98); [stamp([(-.05, 0), (.05, 0), (.075, .05), (0, .15), (-.075, .05)], np.stack([U + w*.5, np.full(len(U), z0 + .16)], 1), d - .004, d + .045, TRIMS*.9)]
            U, w = row(.455, .433); zc, d = 18.98, .455; r = .135; ring = [(-r, -r), (r, -r), (r, r), (-r, r)]
            for q, on in ((U[::2], 0), (U[1::2], 1)):
                if len(q): C = np.stack([q, np.full(len(q), zc)], 1); frame_(C, r, .032, d - .004, d + .075, TRIMS*1.02); stamp([(a*.95, b*.95) for a, b in ring], C, d - .004, d + .004, TRIMS*(.34 if on else .50)); stamp(rose(.095, 4 if on else 6, .52 if on else .25, pi/4), C, d - .002, d + .050, TRIMS*.96)
            U, w = row(.68, .50); f_ = np.stack([[(-e0*.68, 19.60), (L + e1*.68, 19.60), (L + e1*.68, 19.88), (-e0*.68, 19.88)]], 0)[0]; m.flat(f_, .684, tone=TRIMS*.55)
            for o in (0, .5):
                for u in U + w*o:
                    if u + w*.5 < L + e1*.68: strip([(u + w*.5*x, 19.60 + .27*y) for x, y in ((.95, 0), (.87, .45), (.61, .78), (0, 1.0), (-.61, .78), (-.87, .45), (-.95, 0))], .030, .676, .735 + .004*(o > 0), TRIMS*1.02)


def strip(line, wide, d0, d1, t):
    """A thin raised line without ends, cheap."""
    p = np.asarray(line, float); q = np.gradient(p, axis=0); q /= np.linalg.norm(q, axis=1)[:, None]; e = np.stack([-q[:, 1], q[:, 0]], 1)*wide/2; a, b = p + e, p - e; n = len(p); V, N = [], []
    for i in range(n - 1):
        for x, y, d_, e_, nn in ((a, b, d1, d1, (0, 1, 0)), (a, a, d1, d0, (e[i][0], 0, e[i][1])), (b, b, d1, d0, (-e[i][0], 0, -e[i][1]))): V += [(x[i][0], d_, x[i][1]), (x[i + 1][0], d_, x[i + 1][1]), (y[i + 1][0], e_, y[i + 1][1]), (y[i][0], e_, y[i][1])]; N += [nn]*4
    for i, sg in ((0, -1), (n - 1, 1)): V += [(a[i][0], d0, a[i][1]), (b[i][0], d0, b[i][1]), (b[i][0], d1, b[i][1]), (a[i][0], d1, a[i][1])]; N += [(sg*q[i][0], 0, sg*q[i][1])]*4
    m.put('HeroStone', V, N, m.quads(len(V)//4), np.array(V)[:, [0, 2]]/m.TILE, t)
def frame_(C, r, w, d0, d1, t):
    for q in ([(-r, -r), (r, -r), (r, -r + w), (-r, -r + w)], [(-r, r - w), (r, r - w), (r, r), (-r, r)], [(-r, -r + w), (-r + w, -r + w), (-r + w, r - w), (-r, r - w)], [(r - w, -r + w), (r, -r + w), (r, r - w), (r - w, r - w)]): stamp(q, C, d0, d1, t)


# ---------------------------------------------------------------------------------------------------------------- long sides and back
HOOD = [(.02, 0), (.02, .06), (.08, .10), (.13, .07), (.18, .07), (.22, .13), (.27, .13), (.30, .0)]
def small_arch(u, w, z0, spring, high, blind=False):
    """A small round-pointed window: hood on two brackets."""
    G = c.gothic(u, w, z0, spring, high, 9); reveal(G, 0., .26); m.flat(G, -.25, 'HeroStone', SAND*.9) if blind else pane(G, -.24, (.5,) if w > .8 else (), (.60,), .05, .035)
    q = np.array(c.gothic(u, w, z0, spring, high, 9)); q = q[q[:, 1] > spring - .01]; q = q[np.argsort(-q[:, 0])]; c.edge(q, HOOD, 0., tone=tone(), shut=False)
    for s in (-1, 1): m.box(*sorted((u + s*(w/2 + .004), u + s*(w/2 + .32))), -.02, .17, spring - .17, spring + .02, tone=tone(), bevel=.02); m.box(*sorted((u + s*(w/2 + .03), u + s*(w/2 + .27))), -.02, .11, spring - .27, spring - .17, tone=tone()*.96, bevel=.015)
def sill(u0, u1, z, out=.30):
    """A ledge under a window on two brackets."""
    m.box(u0, u1, -.02, out, z - .11, z, tone=tone(), bevel=.015); m.box(u0 + .05, u1 - .05, -.02, out*.72, z - .20, z - .11, tone=tone()*.97, bevel=.02)
    for u in (u0 + .16, u1 - .16): m.box(u - .09, u + .09, -.02, out*.55, z - .40, z - .20, tone=tone()*.95, bevel=.025)
def square(u, w, z0, z1, blind=False, ledge_=True):
    R = m.rect(u, w, z0, z1); reveal(R, 0., .26); m.flat(R, -.25, 'HeroStone', SAND*.9) if blind else pane(R, -.24, (.5,) if w > .8 else (), (.62,), .05, .035)
    if ledge_: sill(u - w/2 - .22, u + w/2 + .22, z0 - .02, .24)
A_, B_, C_, D_ = (14.90, 15.92, .55), (12.03, 13.30), (9.45, 10.75), (7.42, 8.40)          # rows of windows: sill, spring, rise; sill, top
BIG = (2.05, 11.05, 12.45, 1.12)
def holes_side(s):
    H = []
    for y in GROUPS: H += [c.gothic(s*y + q*.68, .70, A_[0], A_[1], .50, 9) for q in (-1, 1)] + [c.gothic(s*y, BIG[0], *BIG[1:], 12)]
    for i, y in enumerate(GROUPS): H += [m.rect(s*y, 1.10, 7.42, 9.75)] if i % 2 else [m.rect(s*y + q*.90, .66, 7.75, 9.70) for q in (-1, 1)]
    for y in SINGLE: H += [c.gothic(s*y, .90, *A_, 9), m.rect(s*y, .86, *B_), m.rect(s*y, .64, *C_), m.rect(s*y, .64, *D_)]
    return H


def big_arch(u):
    """Two lancets under one arch, a round flower between their heads."""
    w, z0, spring, high = BIG; G = c.gothic(u, w, z0, spring, high, 12); reveal(G, 0., .30); D = -.27; L = [c.gothic(u + q*.52, .86, z0 + .02, spring + .02, .52, 8) for q in (-1, 1)]
    c.plate(G, [m.shrink([tuple(p) for p in q], .02) for q in L], D - .02, D + .09, .01, tone=tone())
    for q in L: pane(m.shrink([tuple(p) for p in q], .02), D + .0, (), (.45, .80), .04, .03)
    m.turned(u, D + .10, [(.0, z0), (.10, z0), (.10, z0 + .10), (.065, z0 + .16), (.060, spring - .28), (.10, spring - .16), (.11, spring - .04), (0, spring - .04)], 10, False, tone=tone()); stamp(rose(.24, 6, .30), [(u, spring + .60)], D + .085, D + .13, tone()); stamp(rose(.12, 6, .3), [(u, spring + .60)], D + .128, D + .15, tone()*.9)
    q = np.array(c.gothic(u, w, *BIG[1:], 12)); q = q[q[:, 1] > spring - .01]; q = q[np.argsort(-q[:, 0])]; c.edge(q, [(o*1.25, h*1.2) for o, h in HOOD], 0., tone=tone(), shut=False)
    for t in (-1, 1): m.box(*sorted((u + t*(w/2 + .004), u + t*(w/2 + .42))), -.02, .20, spring - .24, spring + .02, tone=tone(), bevel=.02); m.box(*sorted((u + t*(w/2 + .04), u + t*(w/2 + .32))), -.02, .13, spring - .40, spring - .24, tone=tone()*.96, bevel=.02)
    sill(u - w/2 - .55, u + w/2 + .55, z0 - .02, .36)


def plinth(u0, u1, e=(0, 0)):
    """The foot of the house: big blocks with open joints. e: how much further the blocks run at each end, to meet round the corners."""
    zz = np.array([-4.5, -1.4, -.3, .8, 1.9, 3.0, 4.05, 5.10, 6.15, 7.05]); g = .025
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        l, h = u0 + e[0], u1 + e[1]; us = k.lines(l, h, 1.9 if a > -1 else 4.); off = (us[1] - us[0])/2*(i % 2); us = np.unique(np.concatenate([[l], us + off, [h]]).clip(l, h)); us = us[np.r_[True, np.diff(us) > .2]]; us[-1] = h; C = np.stack([(us[:-1] + us[1:])/2, np.full(len(us) - 1, .0), np.full(len(us) - 1, (a + b)/2)], 1)
        for q, w in zip(C, np.diff(us)): m.boxes(q[None], (w - g, .16, b - a - g), tone=tone(base=SAND, even=.05), bevel=.022)
    m.flat([(u0, -4.5), (u1, -4.5), (u1, 7.1), (u0, 7.1)], .015, tone=SAND*.55)


def flank(s):
    y0 = 5.4; n0, n1 = 1.60, 3.72; H = holes_side(s)
    with side(s):
        u = lambda a, b: span(s, a, b); z = NICHE[2]
        for a, b in ((0, n0), (n1, y0)): wall(*u(a, b), -.06 if a == 0 else -.06, WALL + .1, 0., H)
        wall(*u(n0, n1), -.06, z, 0.); wall(*u(n0, n1), HEAD, WALL + .1, 0.); wall(*u(y0, B), 7.20, WALL + .1, 0., H, drips=[(*u(y0, B), WALL, .10, .9)]); screen(*u(n0, n1)); plinth(*u(y0, B), e=(0, -.085) if s > 0 else (.085, 0)); m.box(*u(-.0, y0), -.35, -.0, -4.5, -.05, tone=SAND*.8, bevel=0)
        r = np.random.default_rng(5)
        for y in GROUPS:
            for q in (-1, 1): small_arch(s*y + q*.68, .70, A_[0], A_[1], .50)
            sill(s*y - 1.62, s*y + 1.62, A_[0] - .02); big_arch(s*y)
        for i, y in enumerate(GROUPS):
            if i % 2:          # a balcony door between two pilasters under the big arch
                square(s*y, 1.10, 7.42, 9.75, ledge_=False)
                for q in (-1, 1): a, b = sorted((s*y + q*.95, s*y + q*1.45)); m.box(a, b, -.02, .20, 7.24, 9.62, tone=tone(base=SAND), bevel=.015); m.box(a - .04, b + .04, -.02, .25, 9.62, 9.80, tone=tone(), bevel=.02); m.box(a + .03, b - .03, -.02, .18, 9.80, 10.62, tone=tone(base=SAND), bevel=.01)
                m.box(s*y - 1.40, s*y + 1.40, -.02, .16, 9.80, 10.55, tone=tone(base=SAND), bevel=.012)
            else:
                for q in (-1, 1): square(s*y + q*.90, .66, 7.75, 9.70, ledge_=False)
                sill(s*y - 1.5, s*y + 1.5, 7.73, .24)
        for i, y in enumerate(SINGLE): small_arch(s*y, .90, *A_); sill(s*y - .94, s*y + .94, A_[0] - .02); square(s*y, .86, *B_, blind=i == 0); square(s*y, .64, *C_, blind=i == 0 or r.random() < .2); square(s*y, .64, *D_, blind=i == 0, ledge_=False)


def behind():
    b0, b1, out = BAY; X = (-7.7, -5.1, -2.35, .1, 2.55, 5.1, 7.6); mid = .6
    def windows(xs, u):
        for x in xs: small_arch(u(x), .90, *A_); sill(u(x) - .94, u(x) + .94, A_[0] - .02); square(u(x), .86, *B_); square(u(x), .64, *C_)
    holes = lambda xs, u: [h for x in xs for h in (c.gothic(u(x), .90, *A_, 9), m.rect(u(x), .86, *B_), m.rect(u(x), .64, *C_))]
    with rear(B + out): u = lambda x: -x; wall(-b1, -b0, 7.20, WALL + .1, 0., holes(X, u)); plinth(-b1, -b0, (-.08, .08)); windows(X, u); back_door(-mid)
    with front(): ledge(0, 0, [(0, 7.02), (.10, 7.03), (.15, 7.08), (.15, 7.16), (.10, 7.21), (0, 7.24)], path=[(x, -y) for x, y in ((W, 5.4), (W, B), (b1, B), (b1, B + out), (b0, B + out), (b0, B), (-W, B), (-W, 5.4))], stone=1.9)
    for a, b, x in ((-W, b0, -15.2), (b1, W, 16.0)):
        with rear(B): u = lambda x: -x; wall(-b, -a, 7.20, WALL + .1, 0., holes((x,), u)); plinth(-b, -a, (.085, .08) if a < 0 else (-.08, -.085)); windows((x,), u)
    for x, t in ((b0, 3), (b1, 1)):
        s = 1 if t == 1 else -1
        with m.at(x, FRONT + B, t, F): u = lambda y: s*y; wall(*span(s, 0, out), 7.20, WALL + .1, 0., holes((out/2,), u)); plinth(*span(s, 0, out), (0, -.085) if s > 0 else (.085, 0)); windows((out/2,), u)


def back_door(u):
    """The wide door for the scenery: steel leaves between two pilasters, at the height of the yard."""
    z0 = 3.0; m.box(u - 1.7, u + 1.7, .06, .12, z0, 6.2, tone=(.20, .21, .21), mat='HeroMetal', bevel=.01); [m.box(u + q - .01, u + q + .01, .11, .125, z0, 6.2, tone=(.06, .06, .06), mat='HeroMetal', bevel=0) for q in (-.85, 0, .85)]
    for q in (-1, 1): a, b = sorted((u + q*1.7, u + q*2.2)); m.box(a, b, .0, .28, -1.4, 6.35, tone=tone(base=SAND), bevel=.02)
    m.box(u - 2.35, u + 2.35, .0, .38, 6.35, 6.70, tone=tone(), bevel=.03)


# ---------------------------------------------------------------------------------------------------------------- terraces and stairs
def terraces():
    g = 2.88
    for s in (-1, 1):
        fl = 1. if s < 0 else -1.
        with front():
            u = lambda a, b: span(s, a, b); lift = .58
            # the wall behind the side stairs, its parapet comes down in steps
            for i, (a, b, z) in enumerate(UPPER):
                p = a + (.98 if i == 0 else 0.); wall(*u(a, b), -.06, z - lift, 0.); m.box(*u(a, b), -.36, -.012, -4.5, z - lift, tone=SAND*.8, bevel=0); rail(*u(p, b), z - lift, z, -.34, .03, 1, flip=fl)
                if i == 0: wall(*u(a, p), z - lift, z - .085, 0.); m.box(*u(a, p), -.34, -.012, z - lift, z - .086, tone=SAND*.8, bevel=0); m.box(*u(a, p), -.37, .075, z - .085, z, tone=tone()*1.03, bevel=.012)
            for q in GROOVES: m.box(*u(W, UPPER[-1][1]), .0, .006, q - .012, q + .012, tone=SAND*.45, bevel=0)
            # the wall before them: big blocks, carved parapet in steps, level further out
            with m.at(0, CHEEK):
                for i, (a, b, z) in enumerate(LOWER):
                    top = z - lift + .02 if i else .06; blocks(*u(a, b), top) if top > .3 else None; m.box(*u(a, b - (.024 if i == len(LOWER) - 1 else 0)), -.40, -.02, -4.5, max(top, .06), tone=SAND*.7, bevel=0)
                    n = 1 if i < len(LOWER) - 1 else None; rail(*u(a + (.0 if i else .10), b), z - lift, z, -.38, .03, n, post=.05 if i else .06, flip=fl)
                    if i < len(LOWER) - 1: m.box(*u(a + .0, b + .06), -.02, .035, z - lift - .10, z - lift, tone=tone(), bevel=.008)
                    if 0 < i < len(LOWER) - 1: m.box(*u(a - .06, a + .04), -.02, .032, z - lift - .46, z - lift - .10, tone=tone(), bevel=.006)
                blocks(*u(WING, SIDE), .02, -4.5)
            # the end of the terrace
        with m.at(s*SIDE, FRONT, 1 if s > 0 else 3, F):
            blocks(*span(s, CHEEK, BACK), 3.40 - lift + .02, -4.5); m.box(*span(s, CHEEK + .05, BACK - .032), -.40, -.02, -4.5, 3.40 - lift + .006, tone=SAND*.7, bevel=0); rail(*span(s, CHEEK + .44, BACK - .012), 3.40 - lift, 3.40, -.38, .03, flip=fl)
        with rear(BACK): u = lambda a, b: span(-s, a, b); blocks(*u(W, SIDE), LANDING - .05, -4.5); m.box(*u(W, SIDE - .032), -.40, -.02, -4.5, LANDING - .05, tone=SAND*.7, bevel=0)
        # floors
        X = lambda a, b: span(s, a, b); at = lambda a, b: (a, b, LANDING); up = lambda Q: Q; A = 16.76; top = 22.90
        for (x0, x1), (y0, y1) in ((X(W, SIDE - .38), (-.02, BACK - .05)), (X(top, SIDE - .38), (CHEEK + .38, -.02))): Q = k.grid(k.lines(x0, x1, .9), k.lines(y0, y1, .6), at); k.plates(Q, STEP*1.25*(1 + _r.normal(0, .06, len(Q)))[:, None], 'HeroStep', gap=.005, bevel=.003, thick=.03); k.box(x0, x1, y0, y1, -4.5, LANDING - (.012 if y1 > 0 else .022), STEP*.5, 'HeroStep', 0)
        n = 19; t = (top - A)/n; r = LANDING/n
        for i in range(n): x0, x1 = X(A + t*i, A + t*(i + 1) + (.03 if i < n - 1 else -.004)); z = r*(i + 1); k.box(x0, x1, CHEEK + .36, .0, z - r - .02 if i else -.5, z, STEP*(1 + _r.normal(0, .05)), 'HeroStep', .008); k.box(*X(A + t*i + .05, top + .02), CHEEK + .37, -.01, z - r - .25, z - r - .015, STEP*.5, 'HeroStep', 0) if i else None


def blocks(u0, u1, z1, z0=.0):
    """Large stones with soft edges."""
    zz = [z0] + [z for z in (-3., -1.55, -.80, -.03, .78, 1.55, 2.30) if z0 + .1 < z < z1 - .12] + [z1]; g = .02
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        w = 1.32; j0 = int(np.floor(u0/w - .5*(i % 2))); us = np.array([u0] + [x for x in (np.arange(j0, j0 + int((u1 - u0)/w) + 3) + .5*(i % 2))*w if u0 + .15 < x < u1 - .15] + [u1])
        for p, q in zip(us[:-1], us[1:]): m.box(p + g/2, q - g/2, -.03, .015, a + g/2, b - g/2, tone=tone(base=SAND*1.01, even=.03), bevel=.018)


def stairs():
    """Ten granite steps before the doors, turned round both ends."""
    J = 1.45; T, Rr = [], []
    def lay(Q, bright): k.plates(Q, STEP*bright*(1 + _r.normal(0, .06, len(Q)))[:, None], 'HeroStep', gap=.004, bevel=.007, thick=.03)
    ys = k.lines(EDGE + .374, CHEEK + .0, .62); lay(k.grid(k.lines(-WING + .43, WING - .43, .95), ys, lambda a, b: (a, b, 0.)), 1.2); lay(k.grid(k.lines(-16.7, 16.7, .95), k.lines(CHEEK, 1.4, .62), lambda a, b: (a, b, 0.)), 1.2)
    k.box(-WING + .02, WING - .02, EDGE + .02, CHEEK + .02, -RISE*2, -.032, STEP*.5, 'HeroStep', 0); k.box(-16.72, 16.72, CHEEK, 1.6, -.6, -.022, STEP*.5, 'HeroStep', 0)
    for n in range(STEPS):
        X, Y, z = WING + .40*n, EDGE - TREAD*n, -RISE*n; X2, Y2, low = X, Y, z - RISE if n < STEPS - 1 else -4.5
        inX, inY = X - .40 - .04, Y + TREAD + .04
        us = k.lines(-X, X, J); us[0], us[-1] = -X, X; tr = [np.array([(a if a > -X else -X, Y, z), (b, Y, z), (min(b, inX) if b == X else b, inY, z), (max(a, -inX) if a == -X else a, inY, z)]) for a, b in zip(us[:-1], us[1:])]; lay(tr, 1.12)
        lay([np.array([(a, Y, low), (b, Y, low), (b, Y, z - .004), (a, Y, z - .004)]) for a, b in zip(us[:-1], us[1:])], .92); vs = k.lines(Y, CHEEK, J)
        for s in (-1, 1):
            tq = [np.array([(s*X, a, z), (s*X, b, z), (s*inX, b, z), (s*inX, max(a, inY) if a == Y else a, z)]) for a, b in zip(vs[:-1], vs[1:])]; rq = [np.array([(s*X, a, low), (s*X, b, low), (s*X, b, z - .004), (s*X, a, z - .004)]) for a, b in zip(vs[:-1], vs[1:])]; lay(tq if s > 0 else [q[::-1] for q in tq], 1.12); lay(rq if s > 0 else [q[::-1] for q in rq], .92)
        k.box(-X + .012, X - .012, Y + .012, CHEEK + .1, low - (.02 if n < STEPS - 1 else 0), z - .012, STEP*.45, 'HeroStep', 0)
        if n < STEPS:
            for i in range(6): x = P*(i - 2.5); k.box(x - .13, x + .13, Y - .006, Y + .01, z - .105, z - .045, (.30, .38, .36), 'HeroGlass', 0)


BEDS = [(-6.0, 3.6, -45.2, -43.1), (-5.6, 18., -56.6, -51.6)]          # x, x, y, y: the bed with palms, the long lawn
def forecourt():
    """Two red strips on the stairs (photographs of 2012 to 2017) and the kerbs of the two beds before them. The paving and the lawn are in ground.json."""
    for x in (.1, 3.2):
        for n in range(STEPS): y, z = EDGE - TREAD*n, -RISE*n; t = CARPET*(1 + _r.normal(0, .05)); k.box(x - .68, x + .68, y - .012, y + TREAD + .02 if n else CHEEK + .3, z - .012 if n else -.012, z + .012, t, 'HeroStep', 0); k.box(x - .68, x + .68, y - .013, y + .01, z - RISE + (.012 if n < STEPS - 1 else -.02), z - .012, t*.9, 'HeroStep', 0)
    for x0, x1, y0, y1 in BEDS:
        a, b = y0 - FRONT, y1 - FRONT
        for p, q, r_, s_ in ((x0, x1, a, a + .16), (x0, x1, b - .16, b), (x0, x0 + .16, a + .16, b - .16), (x1 - .16, x1, a + .16, b - .16)):
            n = max(1, round(max(q - p, s_ - r_)/1.2)); L = np.linspace(0, 1, n + 1); long = q - p > s_ - r_
            for u, v in zip(L[:-1], L[1:]): e = [p + (q - p)*u + .003, p + (q - p)*v - .003, r_, s_] if long else [p, q, r_ + (s_ - r_)*u + .003, r_ + (s_ - r_)*v - .003]; k.box(*e, -F - 1.2, -F + .17, STEP*1.7*(1 + _r.normal(0, .05)), 'HeroStep', .012)


# ---------------------------------------------------------------------------------------------------------------- roofs
def roofs():
    x0, x1, y0, y1, zt = TOWER; e = W - .85; z0 = TOP - .22; yr, zr = RIDGE; slope = (zr - z0)/e; H = lambda x: z0 + (e - abs(x))*slope; yb = B - .85
    with m.at(0, FRONT, 0, F): m.box(-W + .02, W - .02, -B + .02, -.02, WALL - .6, z0 - .01, mat='HeroStone', tone=SAND*.4, bevel=0); m.box(BAY[0] + .02, BAY[1] - .02, -B - BAY[2] + .02, -B + .3, WALL - .6, z0 - .03, tone=SAND*.4, bevel=0)
    def field(q, n):          # sheets with standing seams from the eaves to the ridge
        a, b, c_, d = [np.array(p, float) for p in q]; ts = np.linspace(0, 1, n + 1); Q = [np.array([a + (b - a)*t, a + (b - a)*u, d + (c_ - d)*u, d + (c_ - d)*t]) for t, u in zip(ts[:-1], ts[1:])]; Q = [p if np.cross(p[1] - p[0], p[3] - p[0])[2] > 0 else p[::-1] for p in Q]; k.plates(Q, SHEET*(1 + _r.normal(0, .03, len(Q)))[:, None], 'HeroRoof', gap=.002, bevel=0, thick=.03)
        for t in ts[1:-1]: p, r = a + (b - a)*t, d + (c_ - d)*t; r = p + (r - p)*(.93 if np.allclose(c_, d) else 1.); k.beam(p + [0, 0, .02], r + [0, 0, .02], .03, .05, SHEET*.95, 'HeroRoof') if np.linalg.norm(p - r) > .3 else None
    g = .85
    for s in (-1, 1): field([(s*e, g, z0), (s*e, yb, z0), (0, yb, H(0)), (0, yr, H(0))] if False else [(s*e, yr, z0), (s*e, y0, z0), (0, y0, zr), (0, yr, zr)], 30); field([(s*e, g, z0), (s*e, yr, z0), (0, yr, zr), (0, yr, zr)], 18); field([(s*e, y0, z0), (s*e, yb, z0), (s*11.5, y1 + .2, H(11.5)), (s*11.5, y0, H(11.5))], 34)
    field([(-e, g, z0), (e, g, z0), (0, yr, zr), (0, yr, zr)], 40); field([(-e, yb, z0), (e, yb, z0), (11.5, y1, H(11.5)), (-11.5, y1, H(11.5))], 40); k.beam((0, yr, zr + .03), (0, y0, zr + .03), .22, .08, SHEET*.9, 'HeroRoof'); k.box(-.20, .20, yr - .22, yr + .22, zr - .15, zr + .085, SHEET*.9, 'HeroRoof', .02)
    for s in (-1, 1): k.beam((s*e, g, z0 + .02), (0, yr, zr + .03), .18, .07, SHEET*.9, 'HeroRoof')
    k.box(BAY[0] + .85, BAY[1] - .85, B - .9, B + BAY[2] - .85, z0 - .02, z0 + .03, SHEET*.9, 'HeroRoof', 0)
    # the tower over the stage
    prof = [(o*.8, (z - 18.02)*.62) for o, z in CORNICE]; zc = zt - prof[-1][1]
    with m.at(0, FRONT + y0, 0, F): wall(x0, x1, z0 + .3, zc + .1, 0.)
    with m.at(0, FRONT + y1, 2, F): wall(-x1, -x0, z0 + .3, zc + .1, 0.)
    with m.at(x1, FRONT, 1, F): wall(y0, y1, z0 + .3, zc + .1, 0.)
    with m.at(x0, FRONT, 3, F): wall(-y1, -y0, z0 + .3, zc + .1, 0.)
    crown([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], prof, zc, False); k.box(x0 + .02, x1 - .02, y0 + .02, y1 - .02, z0 - .5, zt - .12, SHEET*.8, 'HeroRoof', 0)
    for x, y in ((-W + 1.6, 1.4), (-W + 9.2, 1.6), (-W + 9.9, 1.6)): k.box(x - .25, x + .25, y - .2, y + .2, TOP - .3, TOP + .45, WHITE*.8, 'HeroMetal', .02)          # small aerials, seen on every photograph
    for dx in (-.28, .28): k.beam((-W + 1.6 + dx, 1.4, TOP), (-W + 1.6 + dx, 1.4, TOP + 1.3), .04, .04, WHITE*.7)
    k.beam((3.2, 1.8, TOP - .2), (3.2, 1.8, TOP + 1.6), .05, .05, WHITE*.6)


def shell():
    """A closed dark body inside, so that no look goes through the house."""
    a = W - .34; q = [(1.2, -.5), (1.2, LEDGE - .10), (DEEP + .395, LEDGE - .10), (DEEP + .395, 17.02), (1.6, 17.02), (1.6, WALL), (B - .3, WALL), (B - .3, -4.4), (1.2, -4.4)]
    inner = OPEN + .3; k.body(q, lambda y, z, t: (t*inner, y, z), -1, 1, DARK, 'HeroStone')
    for s in (-1, 1): k.box(*span(s, inner - .1, a), 2.4 + .0, 5.2, -4.4, WALL, DARK, bevel=0) if False else None; k.box(*span(s, inner - .05, a), 4.2, B - .3, -4.4, WALL, DARK, bevel=0)
    for s in (-1, 1): k.box(*span(s, OPEN + .045, NICHE[0] - .06), .06, 4.3, LEDGE - .3, WALL, DARK, bevel=0)
    for s in (-1, 1): k.box(*span(s, NICHE[1] + .02, W - .045), .045, 1.585, LEDGE - .3, WALL, DARK, bevel=0)
    k.box(BAY[0] + .3, BAY[1] - .3, B - .5, B + BAY[2] - .3, -4.4, WALL, DARK, bevel=0)


PARTS = dict(ground=ground, stage=stage, columns=columns, loggia=loggia, cornice=lambda: crown(OUTLINE, CORNICE, 0.), flank=lambda: [flank(s) for s in (-1, 1)], behind=behind, terraces=terraces, stairs=stairs, roofs=roofs, shell=shell, forecourt=forecourt)
def build(only=None):
    global _r
    k.set_origin(0, FRONT, F)
    for i, (n, g) in enumerate(PARTS.items()):
        if only and n not in only: continue
        k.reseed(1960 + i); m.rng = np.random.default_rng(200 + i); c._seed = np.random.default_rng(300 + i); _r = np.random.default_rng(400 + i); seed[0] = 1000*i; g()


def hull():
    m.hull.clear(); y = lambda v: FRONT + v; z = lambda v: v + F; H = m.hull_box
    H(-W, W, y(5.1), y(B), -3, z(TOP)); H(BAY[0], BAY[1], y(B), y(B + BAY[2]), -3, z(TOP)); H(-W, W, y(0), y(5.1), z(HEAD), z(TOP)); H(TOWER[0], TOWER[1], y(TOWER[2]), y(TOWER[3]), z(19.5), z(TOWER[4])); H(-OPEN, OPEN, y(1.), y(5.1), z(3.1), z(LEDGE))
    for s in (-1, 1): H(*span(s, OPEN, W), y(0), y(5.1), -3, z(HEAD))
    for i in range(6): x = P*(i - 2.5); H(x - PIER, x + PIER, y(0), y(1.2), z(-.1), z(HEAD))
    H(-OPEN, OPEN, y(1.02), y(5.1), z(-.1), z(3.1)); H(-WING, WING, y(EDGE), y(CHEEK + .3), -3, z(0)); H(-16.7, 16.7, y(CHEEK), y(1.1), -3, z(0)); run = TREAD*STEPS; X = WING
    for x0, x1, y0, y1 in BEDS: H(x0, x1, y0, y1, -3, .17)
    m.hull_ramp(-X, X, y(EDGE - run), y(EDGE), -3, .02, z(0), 'y')
    for s in (-1, 1):
        a, b = span(s, X, X + .4*STEPS); m.hull_ramp(a, b, y(EDGE), y(CHEEK), -3, *((z(0), .02) if s > 0 else (.02, z(0))), 'x'); H(*span(s, 22.9, SIDE), y(CHEEK), y(BACK), -3, z(LANDING)); H(*span(s, W, 22.9), y(-.34), y(BACK), -3, z(LANDING))
        a, b = span(s, 16.76, 22.9); m.hull_ramp(a, b, y(CHEEK), y(-.34), -3, *((z(0), z(LANDING)) if s > 0 else (z(LANDING), z(0))), 'x'); H(*span(s, SIDE - .38, SIDE), y(CHEEK), y(BACK), z(LANDING), z(3.4)); H(*span(s, 21.98, SIDE), y(CHEEK), y(CHEEK + .4), z(LANDING - .5), z(3.4)); H(*span(s, W, 21.9), y(-.34), y(0), z(LANDING), z(4.4))
