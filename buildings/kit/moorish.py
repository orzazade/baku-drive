"""Moorish stone fronts, as Baku built them around 1880-1910: horseshoe and keel arches, rings of light and dark wedge stones, raised frames, stepped teeth, star windows, metal scales.

Local axes are those of mason.py: u to the right seen from outside, d out of the wall, z up. An `Opening` knows its convex parts (for the holes in a wall) and its
whole outline (for reveals and frames). Everything takes its colours from the caller."""
import numpy as np
from math import sin, cos, pi, tau, hypot, acos, asin, sqrt, radians
import mason as m, finestone as f

rng = np.random.default_rng(1884)


# --- openings ----------------------------------------------------------------------------------------------------------------------------------------------------
class Opening:
    def __init__(self, uc, line, parts, **k): self.uc, self.line, self.parts = uc, [tuple(map(float, p)) for p in line], parts; self.__dict__.update(k)
    def holes(self, o=0.): return [[tuple(q) for q in m.grow(p, o)] for p in self.parts] if o else self.parts


def box(uc, w, z0, z1): p = m.rect(uc, w, z0, z1); return Opening(uc, p, [p], w=w, z0=z0, z1=z1, top=z1)


def bulb(uc, w, z0, zc, r, tip=0., neck=None, n=40):
    """A horseshoe: jambs w apart from z0 up, then a round of radius r about zc. tip: angle at which the round goes over into two straight lines that meet in a point (a keel arch), 0 for none.
    neck: (width, z where the jambs end, z where the neck is reached): the jambs draw in before the round begins."""
    j = neck[0] if neck else w; a = acos(min(j/2/r, 1.)); zm = zc - r*sin(a)                                        # where the round leaves the neck
    end = radians(tip) if tip else pi/2; t = np.linspace(-a, end, n//2 + 1); right = [(uc + r*cos(x), zc + r*sin(x)) for x in t]; top = zc + r
    if tip: top = zc + r/sin(end); right.append((uc, top))
    left = [(2*uc - x, z) for x, z in right[::-1]][1:]; foot = [(uc + w/2, z0)]
    if neck: k = [(w/2 + (j - w)/2*(1 - cos(x)), neck[1] + (neck[2] - neck[1])*sin(x)) for x in np.linspace(0, pi/2, 5)]; foot += [(uc + x, z) for x, z in k]
    line = [(uc - w/2, z0)] + foot + right + left + [(2*uc - x, z) for x, z in foot[:0:-1]]
    low = -a if a > .02 else 0.; s = [(uc + r*cos(x), zc + r*sin(x)) for x in np.linspace(low, end, n//2 + 1)] + ([(uc, top)] if tip else []); disc = s + [(2*uc - x, z) for x, z in s[::-1]][1:]
    if not tip: q = [(uc + r*cos(x), zc + r*sin(x)) for x in np.linspace(-pi - low, low, 9)[1:-1]] if a > .02 else []; disc = disc + q
    parts = [disc, m.rect(uc, j, neck[2] if neck else z0, zc)] if a > .02 else [disc[:], m.rect(uc, j, z0, zc)]
    if neck: parts += [m.rect(uc, w, z0, neck[1])] + [[(uc - a0/2, za), (uc + a0/2, za), (uc + b0/2, zb), (uc - b0/2, zb)] for (a0, za), (b0, zb) in zip([(2*x, z) for x, z in k], [(2*x, z) for x, z in k[1:]])]
    return Opening(uc, dedupe(line), [dedupe(p) for p in parts], w=w, z0=z0, zc=zc, r=r, top=top, zm=zm, neck=neck)


def dedupe(p):
    out = []
    for q in p:
        if not out or hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-4: out.append((float(q[0]), float(q[1])))
    return out[:-1] if hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-4 else out


def reveal(op, d, deep=.30, lip=.10, back=.06, roll=.03, tone=None, foot=False):
    """The sides of an opening: from the window outwards a splay, a step and a small roll that lies on the wall. The hole in the wall is op.holes(lip). foot: leave the foot open (a door)."""
    m.around(op.line, [(0, -deep), (0, -back - .05), (.045, -back), (lip - .006, -back - .004), (lip - .006, roll*.6), (lip + .02, roll), (lip + .045, roll - .004), (lip + .06, 0)], d, tone=tone, skip_foot=foot)


# --- stones --------------------------------------------------------------------------------------------------------------------------------------------------------
def ring(uc, zc, r0, r1, a0, a1, n, d, light, dark, out=.03, first=True, bevel=.008, seg=3, uneven=.12, sink=.03):
    """Wedge stones round an arch, light and dark by turns, from angle a0 to a1 (radians, 0 to the right, against the clock)."""
    c = np.cumsum(np.concatenate([[0], 1 + rng.uniform(-uneven, uneven, n)])); c = a0 + (a1 - a0)*c/c[-1]
    for i in range(n):
        t = np.linspace(c[i], c[i + 1], seg + 1); e = bevel/((r0 + r1)/2); ti = np.linspace(c[i] + e, c[i + 1] - e, seg + 1); h = out + rng.uniform(-.004, .006); base = light if (i % 2 == 0) == first else dark
        P = lambda r, a, h_: np.stack([uc + r*np.cos(a), np.full(len(a), d + h_), zc + r*np.sin(a)], 1); rows = [P(r0, t, -sink), P(r0, t, h - bevel), P(r0 + bevel, ti, h), P(r1 - bevel, ti, h), P(r1, t, h - bevel), P(r1, t, -sink)]
        w = seg + 1; V = np.concatenate(rows); R = np.stack([np.cos(t), 0*t, np.sin(t)], 1); N = np.concatenate([-R, -R*.7 + [0, .7, 0], np.tile([0, 1., 0], (w, 1)), np.tile([0, 1., 0], (w, 1)), R*.7 + [0, .7, 0], R]); F = m.grid_faces(w, 6)
        V2, N2, F2 = [V], [N], [F]; k = len(V)
        for s, q in ((-1, 0), (1, w - 1)):                                                                             # the two sides that look along the ring
            ix = [q + w*j for j in range(6)]; tan = np.array([-sin(t[q]), 0, cos(t[q])])*s; V2.append(V[ix]); N2.append(np.tile(tan, (6, 1))); F2.append(np.array([[0, 1, 4], [0, 4, 5], [1, 2, 3], [1, 3, 4]]) + k); k += 6
        V, N, F = np.concatenate(V2), np.concatenate(N2), np.concatenate(F2); tone = np.asarray(base)*(1 + rng.normal(0, .05)); m.put('HeroStone', V, N, F, (V[:, [0, 2]] + rng.random(2)*7)/m.TILE, tone)


def strip(path, width, high, d, closed=False, tone=None, mat='HeroStone', soft=.35, sink=.012, caps=True):
    """A raised band along a line on the wall, with mitred corners and rounded edges."""
    p = np.array(dedupe(path) if closed else path, float); keep = np.concatenate([[True], np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-5]); p = p[keep]; n = len(p); k = n if closed else n - 1
    t = np.array([p[(i + 1) % n] - p[i] for i in range(k)]); ln = np.linalg.norm(t, axis=1); t /= ln[:, None]; nr = np.stack([-t[:, 1], t[:, 0]], 1); M = []
    for i in range(n): a = nr[i - 1] if closed or i else nr[0]; b = nr[i] if closed or i < k else nr[-1]; v = a + b; M.append(v/max(v@b, .35))
    M = np.array(M); e = min(width*soft, high); prof = [(-width/2, -sink), (-width/2, high - e*.6), (-width/2 + e, high), (width/2 - e, high), (width/2, high - e*.6), (width/2, -sink)]; tone = m.trim(1)[0] if tone is None else np.asarray(tone); V, N, UV, run = [], [], [], np.cumsum(ln) - ln; off = rng.random(2)*5
    for i in range(k):
        j = (i + 1) % n
        for (o0, h0), (o1, h1) in zip(prof, prof[1:]):
            l = hypot(o1 - o0, h1 - h0); w, up = (h0 - h1)/l, (o1 - o0)/l; nn = (nr[i][0]*w, up, nr[i][1]*w)
            q = [(p[i] + M[i]*o0, h0), (p[j] + M[j]*o0, h0), (p[j] + M[j]*o1, h1), (p[i] + M[i]*o1, h1)]; V += [(a[0], d + h, a[1]) for a, h in q]; N += [nn]*4; UV += [((run[i] + off[0])/m.TILE, (o0 + off[1])/m.TILE), ((run[i] + ln[i] + off[0])/m.TILE, (o0 + off[1])/m.TILE), ((run[i] + ln[i] + off[0])/m.TILE, (o1 + off[1])/m.TILE), ((run[i] + off[0])/m.TILE, (o1 + off[1])/m.TILE)]
    m.put(mat, V, N, m.quads(len(V)//4), UV, tone)
    if caps and not closed:
        for i, s in ((0, -1), (n - 1, 1)): T = t[0] if i == 0 else t[-1]; V = [(p[i][0] + M[i][0]*o, d + h, p[i][1] + M[i][1]*o) for o, h in prof]; m.put(mat, V, [(T[0]*s, 0, T[1]*s)]*6, [[0, 1, 4], [0, 4, 5], [1, 2, 3], [1, 3, 4]], [(0, 0)]*6, tone)


def arc(uc, zc, r, a0, a1, n=28): return [(uc + r*cos(a), zc + r*sin(a)) for a in np.linspace(a0, a1, n)]


def tooth(u, z, d0, d1, w=1.03, high=.86, tone=None, tiers=(1., .78, .57), cap=.44, skirt=0.):
    """One stepped tooth of a parapet. Each step is a block with a thin drip slab on it; the top slab stands out. skirt: how far the lowest block reaches down behind what stands before it."""
    n = len(tiers); h = high/(n + .35); C, S, T = [], [], []; dm, dd = (d0 + d1)/2, d1 - d0; tone = m.trim(1)[0] if tone is None else np.asarray(tone)
    for i, k in enumerate(tiers):
        z0 = z + i*h - (skirt if i == 0 else 0); z1 = z + (i + 1)*h; a = tone*(1 + rng.normal(0, .05)); C += [(u, dm, (z0 + z1 - .035)/2), (u, dm, z1 - .0175)]; S += [(w*k, dd, z1 - .035 - z0), (w*k + .036, dd + .036, .035)]; T += [a, a*1.02]
    C.append((u, dm, z + n*h + h*.175)); S.append((w*cap, dd + .07, h*.35)); T.append(tone); m.boxes(C, S, tone=np.array(T), bevel=.01)


def corner_tooth(u, z, d0, d1, side, w=.95, high=1.25, tone=None):
    """The half tooth at the end of a parapet: upright on the outer side (side = -1: outer side to the left), steps towards the inside."""
    tone = m.trim(1)[0] if tone is None else np.asarray(tone); n = 4; h = high/n; dm, dd = (d0 + d1)/2, d1 - d0; C, S, T = [], [], []
    for i, k in enumerate((1., .82, .66, .56)):
        x = u - side*w*k/2; a = tone*(1 + rng.normal(0, .05)); C += [(x, dm, z + i*h + h/2 - .0175), (x, dm, z + (i + 1)*h - .0175)]; S += [(w*k, dd, h - .035), (w*k + .036, dd + .036, .035)]; T += [a, a*1.02]
    m.boxes(C, S, tone=np.array(T), bevel=.01)


def teeth(u0, u1, z, d0, d1, pitch=1.62, tone=None, ends=(True, True), widest=1.42, **k):
    """Stepped teeth from u0 to u1, at even steps, with a half tooth at each end that asks for one."""
    a, b = u0 + (.95 if ends[0] else 0), u1 - (.95 if ends[1] else 0); n = max(1, round((b - a)/pitch)); w = (b - a)/n; mix = lambda: (m.trim(1)[0] if tone is None else np.asarray(tone))*(1 + rng.normal(0, .05))
    for i in range(n): tooth(a + (i + .5)*w, z, d0, d1, w=min(widest, w*.89), tone=mix(), **k)
    if ends[0]: corner_tooth(u0, z, d0, d1, -1, tone=mix())
    if ends[1]: corner_tooth(u1 - .003, z + .004, d0 + .003, d1 - .003, 1, high=1.239, tone=mix())


# --- wood and glass ----------------------------------------------------------------------------------------------------------------------------------------------------
def pane(polys, d, kind=None, dirt=None, lean=.005):
    """Closed, shiny glass with a painted room behind it (the atlas of mason.window), cut into any outlines. All of them share one picture."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    A = np.concatenate([np.array(p, float) for p in polys]); lo, w = A.min(0), np.ptp(A, axis=0); k = m.rng.integers(0, 32) if kind is None else m.rng.choice(kind); cx, cy = k % m.CELLS[0], k//m.CELLS[0]; dirt = m.rng.uniform(.5, .85) if dirt is None else dirt
    for p in polys:
        a = np.array(dedupe(p), float); c = a.mean(0); tu, tz = m.rng.normal(0, lean, 2); s = np.clip((a - lo)/w, .01, .99); F = [tuple(x) for x in tessellate_polygon([[Vector((x, z, 0)) for x, z in a]])]
        m.put('HeroPane', np.stack([a[:, 0], d + (a[:, 0] - c[0])*tu + (a[:, 1] - c[1])*tz, a[:, 1]], 1), np.tile([-tu, 1, -tz], (len(a), 1)), F, np.stack([(cx + s[:, 0])/m.CELLS[0], (cy + s[:, 1])/m.CELLS[1]], 1), (dirt,)*3)


def frame(line, d, wide=.07, deep=.10, tone=None):
    """The wooden frame that sits in an opening: its face and the inner side that runs back to the glass."""
    inner = m.grow(line, -wide); m.around([tuple(q) for q in inner], [(0, -deep), (0, -.012), (.012, 0), (wide + .02, 0)], d, 'HeroWood', skip_foot=False, tone=tone); return [tuple(q) for q in inner]


def star(uc, zc, r, d, tone, points=8, bar=.045, high=.03, second=True):
    """Bars in a round window: two polygons turned against each other, or one long star line (points = 5 or 7)."""
    k = lambda n, a, q=r: [(uc + q*cos(a + tau*i/n), zc + q*sin(a + tau*i/n)) for i in range(n)]
    if points == 4: strip(k(4, 0.), bar*1.5, high, d, True, tone, 'HeroWood'); [strip(k(4, pi/4, r*.985)[i:i + 2], bar, high*.8, d, False, tone, 'HeroWood') for i in range(3)]; strip([k(4, pi/4, r*.985)[3], k(4, pi/4, r*.985)[0]], bar, high*.8, d, False, tone, 'HeroWood')
    elif points == 8: strip(k(4, 0.), bar, high, d, True, tone, 'HeroWood'); strip(k(4, pi/4), bar, high*.85, d, True, tone, 'HeroWood')
    elif points == 6: strip(k(3, pi/2), bar, high, d, True, tone, 'HeroWood'); strip(k(3, -pi/2), bar, high*.85, d, True, tone, 'HeroWood')
    else: q = k(points, pi/2); s = 2 if points < 7 else 3; strip([q[(i*s) % points] for i in range(points)], bar, high, d, True, tone, 'HeroWood')


# --- metal scales ------------------------------------------------------------------------------------------------------------------------------------------------------
def scales(S, long, rows, wide, tone, mat='HeroZinc', lift=.022, over=.5, inside=None):
    """Diamond-shaped sheets on a smooth surface, tip down, each over the two below. S(a, t) -> points: a in metres along the row, t from 0 (foot) to 1 (top).
    long(t): the length of the row there. inside(a, t): which stay. The surface under them has to be there already."""
    V, N, F, C, k = [], [], [], [], 0; dt = 1/rows
    for i in range(rows + 1):
        t = i*dt; L = long(min(t, 1.)); n = max(3, round(L/wide)); w = L/n; a = (np.arange(n) + (.5 if i % 2 else 0.))*w; a = a[inside(a, np.full(n, t))] if inside else a
        if not len(a): continue
        pts = [(a, t - dt), (a + w/2, t), (a, t + dt*over), (a - w/2, t)]; Q = [S(x, np.clip(np.full(len(a), y), 0, 1)) for x, y in pts]; g = np.cross(Q[1] - Q[3], Q[2] - Q[0]); l = np.linalg.norm(g, axis=1); ok = l > 1e-6; g = g/np.maximum(l, 1e-9)[:, None]
        Q = [q + g*h for q, h in zip(Q, (lift, lift*.55, .002, lift*.55))]; low = [q - g*(lift*.75) for q in Q[:2] + Q[3:]]
        v = np.stack([Q[0], Q[1], Q[2], Q[3], low[0], low[1], low[2]], 1)[ok]; q = len(v); V.append(v.reshape(-1, 3)); N.append(np.repeat(g[ok], 7, 0)); F.append((np.array([[0, 1, 2], [0, 2, 3], [4, 5, 1], [4, 1, 0], [6, 4, 0], [6, 0, 3]])[None] + np.arange(q)[:, None, None]*7).reshape(-1, 3) + k); C.append(np.repeat(np.asarray(tone)*(1 + rng.normal(0, .07, q))[:, None], 7, 0)); k += 7*q
    V = np.concatenate(V); m.put(mat, V, np.concatenate(N), np.concatenate(F), V[:, [0, 2]]/m.TILE, np.concatenate(C))


def drainpipe(u, d, z0, z1, r=.055, tone=(.42, .44, .44), hopper=True):
    """A rain pipe with its box under the cornice and rings that hold it."""
    m.tube([(u, d + r + .02, z0), (u, d + r + .02, z1)], r, 8, 'HeroIron', tone)
    if hopper: m.turned(u, d + r + .03, [(.07, z1 - .02), (.17, z1 + .22), (.17, z1 + .34), (.02, z1 + .34)], 4, mat='HeroIron', tone=tone)
    for z in np.arange(z0 + 1.2, z1, 2.4): m.turned(u, d + r + .02, [(.05, z), (r + .018, z), (r + .018, z + .05), (.05, z + .05)], 8, mat='HeroIron', tone=tone)
