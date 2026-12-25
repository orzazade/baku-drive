"""Parts of plain stone palaces of about 1890: rusticated and smooth blocks, columns, pilasters, frames, balusters, friezes, parapets, iron crests, scale roofs.
Local axes of mason.py (u to the right, d out of the wall, z up). The stone work comes from city-hall/hall.py, where it was made for one house; here a building sets its own colours with `dress`.
Examples: `art-museum/`."""
import numpy as np
from math import sin, cos, pi, tau, hypot
import mason as m, carve, plaster, baroque as b
from mason import at, rect, arch, disc, moulding, box, boxes, turned, window, tube, lin
from plaster import sheet, quad, pier

dice = np.random.default_rng(1891)
PAST = 0.          # how far a block that runs on round an outer corner stands past it


PANES = None                    # which pictures of the pane file stand behind the glass (None: any); 6, 14, 22, 30 are dark rooms


def dress(stone, wood=lin('43201c'), iron=lin('1e1f20'), seed=1891):
    """Sets the colours of all parts: stone (linear), window frames, iron. Starts the dice anew."""
    global STONE, PALE, DARKER, BROWN, IRON, dice
    STONE = np.asarray(stone, float); PALE, DARKER, BROWN, IRON = STONE*1.03, STONE*.90, np.asarray(wood), np.asarray(iron); dice = np.random.default_rng(seed)
    m.TRIM = STONE; m.TONES = np.array([STONE*f for f in (1., .95, 1.05, .97, .88)]); m.MORTAR = STONE*.5


def tone(t=None, k=.03): return (STONE if t is None else t)*(1 + dice.normal(0, k))


# --- stones --------------------------------------------------------------------------------------------------------------------------------------------------
def stones(S, d, t=None, c=.028, deep=.036, mat='HeroStone', even=.045, drips=()):
    """Blocks with sunk joints between them. S: (left low, left high, right low, right high, z0, z1, left end, right end); an end is 0 at a joint, 1 cut flat
    (at an opening, against another wall), 2 at an outer corner, where the block runs on round it."""
    A = np.array(S, float); t = STONE if t is None else t
    if not len(A): return
    on = PAST; A[:, :2] -= np.where(A[:, 6] == 2, on, 0)[:, None]; A[:, 2:4] += np.where(A[:, 7] == 2, on, 0)[:, None]   # a corner stands as far out as the faces beside it
    a0, a1, b0, b1, z0, z1, el, er = A.T; n = len(A); fl, fr = np.where(el == 0, c, 0), np.where(er == 0, c, 0); bl, br = np.where(el == 2, deep, 0), np.where(er == 2, deep, 0)
    f = lambda u, dd, z: np.stack([u, np.full(n, dd), z], 1); s0, s1 = (a1 - a0)*c/(z1 - z0), (b1 - b0)*c/(z1 - z0)
    Fr = [f(a0 + s0 + fl, d, z0 + c), f(b0 + s1 - fr, d, z0 + c), f(b1 - s1 - fr, d, z1 - c), f(a1 - s0 + fl, d, z1 - c)]; Bk = [f(a0 + bl, d - deep, z0), f(b0 - br, d - deep, z0), f(b1 - br, d - deep, z1), f(a1 + bl, d - deep, z1)]
    T = t*(1 + dice.normal(0, even, n))[:, None]*np.array(m.TONES/STONE)[dice.integers(0, 5, n)]; off = dice.random((n, 1, 2))*7; V, N, U, C = [], [], [], []
    def face(q, nn, dark=1., on=None):
        P = np.stack(q, 1); k = np.arange(n) if on is None else np.nonzero(on)[0]
        if not len(k): return
        P = P[k]; V.append(P.reshape(-1, 3)); N.append(np.tile(nn, (len(k)*4, 1))); U.append(((np.stack([P[..., 0] + P[..., 1], P[..., 2]], -1) + off[k])/m.TILE).reshape(-1, 2)); C.append(np.repeat(T[k]*dark, 4, 0))
    face(Fr, (0, 1, 0)); face([Bk[0], Bk[1], Fr[1], Fr[0]], (0, c, -deep), .80); face([Fr[3], Fr[2], Bk[2], Bk[3]], (0, c, deep), .74); face([Bk[0], Fr[0], Fr[3], Bk[3]], (-1, .7, 0), .82, el != 2); face([Bk[1], Bk[2], Fr[2], Fr[1]], (1, .7, 0), .82, er != 2)
    V, C = np.concatenate(V), np.concatenate(C); C = m.soiled(C, m.drip(V[:, 0], V[:, 2], drips, 3)) if len(drips) else C; m.put(mat, V, np.concatenate(N), m.quads(len(V)//4), np.concatenate(U), C)

def without(u0, u1, e0, e1, cut):
    """What is left of u0..u1 when the spans in cut are taken out: (from, to, end, end)."""
    out, a, e = [], u0, e0
    for p, q in sorted(cut):
        if q <= a or p >= u1: continue
        if p > a + .02: out.append((a, p, e, 1))
        a, e = max(a, q), 1
    if a < u1 - .02: out.append((a, u1, e, e1))
    return out

def rustic(u0, u1, z0, z1, d, holes=(), ends=(1, 1), at=(), length=.98, high=.42, **k):
    """A wall of blocks in bond round square openings (left, right, foot, top); the courses are set so that they end at the openings
    and at the heights in `at` (those of the wall round the corner, so that the joints meet there)."""
    zs = sorted({z0, z1, *[z for h in (*holes, (0, 0, *at)) for z in h[2:] if z0 < z < z1]}); Z = [z0]
    for a, c in zip(zs[:-1], zs[1:]): q = max(1, round((c - a)/high)); Z += [a + (c - a)*(i + 1)/q for i in range(q)]
    S = []
    for i, (a, c) in enumerate(zip(Z[:-1], Z[1:])):
        for p, q, e, g in without(u0, u1, *ends, [h[:2] for h in holes if h[2] < c - .01 and h[3] > a + .01]):
            r = max(1, round((q - p)/length)); x = np.linspace(p, q, r + 1); x = x if i % 2 == 0 else np.r_[p, (x[1:] + x[:-1])/2, q]
            for j in range(len(x) - 1): S.append((x[j], x[j], x[j + 1], x[j + 1], a, c, e if j == 0 else 0, g if j == len(x) - 2 else 0))
    stones(S, d, **k)

def ash(*a, **k): return rustic(*a, **{**dict(c=.005, deep=.006, length=1.05, high=.46, even=.03), **k})       # smooth ashlar with hair joints

def bands(u0, u1, zs, d, cut=None, ends=(1, 1), **k):
    """Long flat courses with sunk lines between them. cut(z) -> (left, right) of an arch at that height, or None."""
    S = []
    for a, c in zip(zs[:-1], zs[1:]):
        p, q = (cut(a), cut(c)) if cut else (None, None)
        if p is None and q is None: S.append((u0, u0, u1, u1, a, c, *ends)); continue
        p = p or ((q[0] + q[1])/2,)*2; q = q or ((p[0] + p[1])/2,)*2
        if p[0] - u0 > .05 or q[0] - u0 > .05: S.append((u0, u0, p[0], q[0], a, c, ends[0], 1))
        if u1 - p[1] > .05 or u1 - q[1] > .05: S.append((p[1], q[1], u1, u1, a, c, 1, ends[1]))
    stones(S, d, **{**dict(even=.025), **k})

def ring(c, r, spring, z0): 
    def cut(z):
        if z <= spring: return (c - r, c + r)
        h = z - spring; return None if h >= r - .02 else (c - (r*r - h*h)**.5, c + (r*r - h*h)**.5)
    return cut

def column(u, d, z0, z1, r, cap=.40):
    """A round column on a block, slimmer towards the top, with a leafy capital."""
    t = tone(PALE); box(u - r*1.42, u + r*1.42, d - r*1.42, d + r*1.42, z0, z0 + .13, tone=t, bevel=.01); turned(u, d, [(r*1.36, z0 + .13), (r*1.42, z0 + .17), (r*1.36, z0 + .22), (r*1.14, z0 + .235), (r*1.10, z0 + .265), (r*1.24, z0 + .29), (r*1.20, z0 + .33), (r*1.03, z0 + .35)], 20, False, tone=t)
    h = z1 - cap; turned(u, d, [(r*1.03, z0 + .35), (r, z0 + .42), (r, z0 + (h - z0)*.36), (r*.955, z0 + (h - z0)*.7), (r*.90, h - .09)], 20, False, tone=t); turned(u, d, [(r*.90, h - .09), (r*1.03, h - .075), (r*1.03, h - .045), (r*.90, h - .03), (r*.90, h + .02)], 20, False, tone=t); b.put(b.composite(.19), u, d, h, (r*.90/.19, r*.90/.19, cap/.40), tone=t, dirt=.15)

def pilaster(u, w, d0, d1, z0, z1, cap=.42, foot=True):
    t = tone(PALE); f = .20 if foot else 0
    if foot: box(u - w/2 - .05, u + w/2 + .05, d0 - .02, d1 + .05, z0, z0 + .12, tone=t, bevel=.008); box(u - w/2 - .02, u + w/2 + .02, d0 - .02, d1 + .025, z0 + .12, z0 + .20, tone=t, bevel=.015)
    pier(u - w/2, u + w/2, d0, d1, z0 + f, z1 - cap + .03, t, worn=.008); pier(u - w/2 + .004, u + w/2 - .004, d0, d1 - .07, z1 - cap, z1, t, worn=0); b.put(b.flat_capital(.44, .42, .10), u, d1 - .09, z1 - cap, (w/.44*1.015, 1.05, cap/.42), tone=t, dirt=.15)

def reveal(o, d, deep, t=None, front=0.): carve.edge(o, [(0, -deep), (0, front)], d, tone=DARKER if t is None else t)

def glass(c, w, z0, z1, d, split=.68, wood=None):
    """One wide pane on top, two sashes below."""
    wood = BROWN if wood is None else wood; z = z0 + (z1 - z0)*split; w += .012; window(rect(c, w, z, z1), d, cols=(), bars=(), frame=.06, wood=wood, kind=PANES, foot=True); window(rect(c, w, z0, z), d, cols=(dice.choice([.5, .5, .5, .56]),), bars=(), frame=.06, sash=.07, wood=wood, kind=PANES, foot=True)

def cooler(u, d, z):
    """The box of an air conditioner in the foot of a window."""
    t = np.array((.62, .62, .58))*dice.uniform(.75, 1.05); box(u - .32, u + .32, d - .12, d + .30, z, z + .42, mat='HeroPaint', tone=t, bevel=.012)
    for i in range(6): box(u - .28, u + .10, d + .30, d + .308, z + .05 + i*.055, z + .085 + i*.055, mat='HeroPaint', tone=t*.35, bevel=0)

def balusters(us, d, z0, z1, r=.085, t=None):
    us = np.asarray(us, float); h = z1 - z0
    if len(us): turned(us, np.full(len(us), d), [(r*.95, z0), (r*.95, z0 + h*.07), (r*.55, z0 + h*.11), (r*.70, z0 + h*.20), (r, z0 + h*.36), (r*.80, z0 + h*.52), (r*.45, z0 + h*.74), (r*.42, z0 + h*.82), (r*.80, z0 + h*.88), (r*.85, z0 + h)], 8, False, tone=tone(t))

def dentils(path, off, z0, z1, w=.13, pitch=.27, deep=.13):
    P = np.array(path, float)
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        l = np.linalg.norm(q - p); t = (q - p)/l; n = np.array([-t[1], t[0]]); k = int(l/pitch)
        if k < 1: continue
        s = (np.arange(k) + .5)*l/k; before, after = (P[i - 1] if i else None), (P[i + 2] if i + 2 < len(P) else None)
        if before is not None and (before - p)@n > 0: s = s[s > off + deep + .1]                                   # none stands in another one where two walls meet
        if after is not None and (after - q)@n > 0: s = s[s < l - off - deep - .1]
        k = len(s); c = p + t*s[:, None] + n*(off + deep/2); C = np.concatenate([c, np.full((k, 1), (z0 + z1)/2)], 1); size = (w, deep + .02, z1 - z0) if abs(t[0]) > .5 else (deep + .02, w, z1 - z0); boxes(C, size, tone=np.tile(PALE, (k, 1))*(1 + dice.normal(0, .03, k))[:, None], bevel=0)

