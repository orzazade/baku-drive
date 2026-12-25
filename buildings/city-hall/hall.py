"""The City Hall in Baku (the old Duma), laid out from photographs whose cameras were worked out (README.md, "How the sizes were found").
World: x to the right along the front, y to the back, z up from the street; metres; zero like the first model. The tower stands on x = AX.
Most parts are written from there: `at(AX, Y0)`, u to the right of the axis, d out towards the street."""
import numpy as np
from math import sin, cos, pi, tau, hypot
import mason as m, carve, plaster, baroque as b
from mason import at, rect, arch, disc, moulding, box, boxes, turned, window, tube, lin
from plaster import sheet, quad, pier

STONE = np.array((.735, .625, .465)); PALE, DARKER, ROUGH = STONE*1.03, STONE*.90, STONE*np.array((.66, .68, .71))
BRICK, ZINC, GUTTER = np.array((1., 1, 1)), np.array((.735, .735, .73)), np.array((.60, .56, .47))
BROWN, WOOD, IRON, WHITE = lin('43201c'), lin('5a2a14'), lin('1e1f20'), np.array((.72, .72, .69))
m.TRIM = STONE; m.TONES = np.array([STONE*f for f in (1., .97, 1.03, .985, .93)]); m.MORTAR = STONE*.5
AX, Y0 = .90, -28.40
R, L, M, PO, PV, W_ = 38.60, 40.40, 11.56, 4.04, 30.70, -.12                       # half widths: right end, left end, middle part, porch; where the corner pavilions begin; the wings lie 12 cm back
DM, DP = 4.14, 10.43                                                               # how far the middle part and the porch stand out
BR, BL = -53.6, -59.4                                                               # the backs of the two wings
SILL, RUST, LEDGE, PED, BAND, F2, ARCH, TOP = 3.30, 6.28, 7.74, 8.70, 12.42, 13.92, 16.88, 18.60
dice = np.random.default_rng(1904)
BAYS = [14.25 + 4.65*i for i in range(4)]; BAYL = [14.35 + 5.10*i for i in range(4)]
C1 = .5*(PV + R)                                                                     # middle of a pavilion


def tone(t=STONE, k=.03): return t*(1 + dice.normal(0, k))
def seams(z): return [(-1e3, 1e3, z, .30, 1.1)]


# --- stones --------------------------------------------------------------------------------------------------------------------------------------------------
def stones(S, d, t=STONE, c=.028, deep=.036, mat='HeroStone', even=.045, drips=()):
    """Blocks with sunk joints between them. S: (left low, left high, right low, right high, z0, z1, left end, right end); an end is 0 at a joint, 1 cut flat
    (at an opening, against another wall), 2 at an outer corner, where the block runs on round it."""
    A = np.array(S, float)
    if not len(A): return
    on = d - (DM if d > DM - .2 else 0); A[:, :2] -= np.where(A[:, 6] == 2, on, 0)[:, None]; A[:, 2:4] += np.where(A[:, 7] == 2, on, 0)[:, None]   # a corner stands as far out as the faces beside it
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

def rustic(u0, u1, z0, z1, d, holes=(), ends=(1, 1), n=None, length=.98, high=.42, **k):
    """A wall of blocks in bond round square openings (left, right, foot, top); the courses are set so that they end at the openings."""
    zs = sorted({z0, z1, *[z for h in holes for z in h[2:] if z0 < z < z1]}); Z = [z0]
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


# --- parts ----------------------------------------------------------------------------------------------------------------------------------------------------
def column(u, d, z0, z1, r, cap=.40):
    """A round column on a block, slimmer towards the top, with a leafy capital."""
    t = tone(PALE); box(u - r*1.42, u + r*1.42, d - r*1.42, d + r*1.42, z0, z0 + .13, tone=t, bevel=.01); turned(u, d, [(r*1.36, z0 + .13), (r*1.42, z0 + .17), (r*1.36, z0 + .22), (r*1.14, z0 + .235), (r*1.10, z0 + .265), (r*1.24, z0 + .29), (r*1.20, z0 + .33), (r*1.03, z0 + .35)], 20, False, tone=t)
    h = z1 - cap; turned(u, d, [(r*1.03, z0 + .35), (r, z0 + .42), (r, z0 + (h - z0)*.36), (r*.955, z0 + (h - z0)*.7), (r*.90, h - .09)], 20, False, tone=t); turned(u, d, [(r*.90, h - .09), (r*1.03, h - .075), (r*1.03, h - .045), (r*.90, h - .03), (r*.90, h + .02)], 20, False, tone=t); b.put(b.composite(.19), u, d, h, (r*.90/.19, r*.90/.19, cap/.40), tone=t, dirt=.15)

def pilaster(u, w, d0, d1, z0, z1, cap=.42, foot=True):
    t = tone(PALE); f = .20 if foot else 0
    if foot: box(u - w/2 - .05, u + w/2 + .05, d0 - .02, d1 + .05, z0, z0 + .12, tone=t, bevel=.008); box(u - w/2 - .02, u + w/2 + .02, d0 - .02, d1 + .025, z0 + .12, z0 + .20, tone=t, bevel=.015)
    pier(u - w/2, u + w/2, d0, d1, z0 + f, z1 - cap + .03, t, worn=.008); pier(u - w/2 + .004, u + w/2 - .004, d0, d1 - .07, z1 - cap, z1, t, worn=0); b.put(b.flat_capital(.44, .42, .10), u, d1 - .09, z1 - cap, (w/.44*1.015, 1.05, cap/.42), tone=t, dirt=.15)

def reveal(o, d, deep, t=DARKER, front=0.): carve.edge(o, [(0, -deep), (0, front)], d, tone=t)

def glass(c, w, z0, z1, d, split=.68, wood=BROWN):
    """One wide pane on top, two sashes below."""
    z = z0 + (z1 - z0)*split; w += .012; window(rect(c, w, z, z1), d, cols=(), bars=(), frame=.06, wood=wood, foot=True); window(rect(c, w, z0, z), d, cols=(dice.choice([.5, .5, .5, .56]),), bars=(), frame=.06, sash=.07, wood=wood, foot=True)

def cooler(u, d, z):
    """The box of an air conditioner in the foot of a window."""
    t = np.array((.62, .62, .58))*dice.uniform(.75, 1.05); box(u - .32, u + .32, d - .12, d + .30, z, z + .42, mat='HeroPaint', tone=t, bevel=.012)
    for i in range(6): box(u - .28, u + .10, d + .30, d + .308, z + .05 + i*.055, z + .085 + i*.055, mat='HeroPaint', tone=t*.35, bevel=0)

def low_window(c, w, d, z0=SILL, z1=None, ac=True):
    z1 = z1 or RUST - (RUST - SILL)/7; o = rect(c, w, z0, z1); reveal(o, d, .34, front=-.036); glass(c, w, z0, z1, d - .24, .66)
    if ac and dice.random() < .4: cooler(c + dice.choice([-1, 1])*(w/2 - .36), d - .12, z0 + .02)

def cellar(c, d, w=1.15, z0=.62, z1=1.55):
    """A barred cellar window, shallow, in the foot of the wall."""
    m.around(rect(c, w, z0, z1), [(0, -.004), (0, .012), (.07, .012), (.075, -.04)], d, tone=STONE*.85, skip_foot=False); quad([(c - w/2, d + .004, z0), (c + w/2, d + .004, z0), (c + w/2, d + .004, z1), (c - w/2, d + .004, z1)], (0, 1, 0), IRON*.6, 'HeroPaint')
    for x in np.linspace(c - w/2, c + w/2, 9)[1:-1]: box(x - .009, x + .009, d + .002, d + .022, z0, z1, mat='HeroPaint', tone=IRON, bevel=0)
    for z in np.linspace(z0, z1, 5)[1:-1]: box(c - w/2, c + w/2, d + .002, d + .017, z - .009, z + .009, mat='HeroPaint', tone=IRON, bevel=0)

def balusters(us, d, z0, z1, r=.085, t=STONE):
    us = np.asarray(us, float); h = z1 - z0
    if len(us): turned(us, np.full(len(us), d), [(r*.95, z0), (r*.95, z0 + h*.07), (r*.55, z0 + h*.11), (r*.70, z0 + h*.20), (r, z0 + h*.36), (r*.80, z0 + h*.52), (r*.45, z0 + h*.74), (r*.42, z0 + h*.82), (r*.80, z0 + h*.88), (r*.85, z0 + h)], 8, False, tone=tone(t))

def gable(c, half, z, rise, d, out, top=None, prof=None):
    """A curved gable: a piece of a circle, seen as a heavy moulding that stands out."""
    R_ = (half*half + rise*rise)/(2*rise); a = np.arcsin(half/R_); P = [(c + R_*sin(x), z + rise - R_ + R_*cos(x)) for x in np.linspace(a, -a, 19)]
    carve.edge(P, prof or [(-.05, -.03), (-.05, out*.70), (.0, out*.74), (.0, out*.86), (.06, out*.90), (.10, out*.98), (.17, out), (.20, out), (.23, -.03)], d, tone=tone(PALE), shut=False, ends=True); return P

def tympanum(P, z, d, t=STONE): sheet([*[(p[0], p[1]) for p in P][::-1][::-1], (P[-1][0], z), (P[0][0], z)], [], d, t, .6)

def fine_window(c, d0, k=0, balcony=False, brick=True, half=None):
    """A window of the main floor: columns on consoles, a block over each, a curved gable with a carved shield in it."""
    w, x = 1.56, 1.14; d = d0
    for e in (-1, 1):
        a, q = sorted((c + e*w/2, c + e*(x + .33))); pier(a, q, d - .02, d + .10, PED, 11.90, tone(), sides=(e < 0, e > 0), top=True); u = c + e*x
        box(u - .29, u + .29, d - .02, d + .62, 8.44, PED + .018, tone=tone(PALE), bevel=.012); box(u - .33, u + .33, d - .02, d + .67, 8.60, PED - .02, tone=tone(PALE), bevel=.012); b.put(b.bracket(.34, .66, .46, False), u, d, 7.80, tone=tone(PALE), dirt=.2)
        column(u, d + .335, PED, 11.90, .185); box(u - .25, u + .25, d - .02, d + .60, 11.895, 12.36, tone=tone(PALE), bevel=.012); box(u - .29, u + .29, d - .02, d + .64, 12.02, 12.09, tone=tone(PALE), bevel=.012)
        box(u - .36, u + .36, d - .02, d + .72, 12.36, 12.45, tone=tone(PALE), bevel=.012); box(u - .43, u + .43, d - .02, d + .80, 12.45, 12.57, tone=tone(PALE), bevel=.015)
    pier(c - w/2 - .02, c + w/2 + .02, d - .02, d + .16, 11.40, 11.90, tone(PALE), foot=True, top=True); box(c - .70, c + .70, d + .10, d + .20, 11.74, 11.80, tone=tone(PALE), bevel=.01)
    quad([(c - 1.5, d + .008, 11.86), (c + 1.5, d + .008, 11.86), (c + 1.5, d + .008, 12.52), (c - 1.5, d + .008, 12.52)], (0, 1, 0), STONE*.9)
    P = gable(c, 1.60, 12.56, .62, d, .80); sheet([(c + 1.36, 11.88), (c + 1.36, 12.40), (c + 1.55, 12.50), *[(p[0], p[1]) for p in P], (c - 1.55, 12.50), (c - 1.36, 12.40), (c - 1.36, 11.88)], [], d + .07, tone(), .6); b.put(b.cartouche(k % b.EMBLEMS), c, d + .07, 11.86, (1.02, 1., 1.06), tone=tone(PALE), dirt=.35)
    o = rect(c, w, PED, 11.41); reveal(o, d + .10, .42); glass(c, w, PED, 11.41, d - .22, .70); quad([(c - w/2, d - .3, PED + .001), (c + w/2, d - .3, PED + .001), (c + w/2, d + .002, PED + .001), (c - w/2, d + .002, PED + .001)], (0, 0, 1), STONE*.8)
    box(c - w/2 - .08, c + w/2 + .08, d - .1, d + .125, 8.58, PED + .022, tone=tone(PALE), bevel=0)
    if balcony: box(c - x + .25, c + x - .25, d + .28, d + .50, 7.82, 7.95, tone=tone(PALE)); box(c - x + .25, c + x - .25, d + .25, d + .53, 8.50, 8.66, tone=tone(PALE)); balusters(np.linspace(c - .72, c + .72, 6), d + .39, 7.95, 8.50)
    elif dice.random() < .5: cooler(c + .38, d - .04, PED + .02)

def top_window(c, d0, w=1.44):
    """A window of the second floor between two pilasters."""
    d = d0; z0, z1 = F2 + .10, 16.44; x = w/2 + .30
    for e in (-1, 1): pilaster(c + e*x, .44, d - .02, d + .13, F2, ARCH)
    sheet(rect(c, 2*x + .43, F2 - .04, ARCH + .02), [rect(c, w, z0, z1)], d + .03, STONE, 1.); o = rect(c, w, z0, z1); reveal(o, d + .03, .34); glass(c, w, z0, z1, d - .16, .66); box(c - w/2 - .02, c + w/2 + .02, d - .2, d + .09, z0 - .10, z0 + .012, tone=tone(PALE))
    if dice.random() < .35: cooler(c + .3, d, z0 + .02)

def step(u, s, lo=-.2):
    """Shuts the end of a pavilion's blocks where the wall beside it lies deeper; s: which way the step looks."""
    for z0, z1, d in ((SILL - .1, RUST + .03, .046), (PED - .03, ARCH + .02, .026)): quad([(u, lo, z0), (u, d, z0), (u, d, z1), (u, lo, z1)], (s, 0, 0), STONE*.9)

def fields(xs, a, q, d, z0, z1, half):
    """Brick between the windows at xs."""
    e = [a] + [v for x in xs for v in (x - half, x + half)] + [q]
    for p, r in zip(e[::2], e[1::2]):
        if r - p > .03: quad([(p, d, z0), (r, d, z0), (r, d, z1), (p, d, z1)], (0, 1, 0), BRICK, 'HeroBrick', 2.)


# --- the long lines round the house --------------------------------------------------------------------------------------------------------------------------------
FOOTP = [(-.45, -3.), (.30, -3.), (.30, .45), (.26, .50), (.22, 2.46), (.17, 2.52), (.15, 3.08), (.21, 3.12), (.21, 3.23), (.10, SILL + .005), (-.45, SILL + .012)]
LEDGEP = [(-.05, RUST - .01), (.07, RUST), (.07, 6.35), (.03, 6.39), (.03, 6.98), (.07, 6.99), (.07, 7.27), (.20, 7.28), (.20, 7.33), (.26, 7.38), (.26, 7.52), (.33, 7.57), (.35, 7.68), (.12, 7.76), (.12, 7.90), (.06, 7.95), (.06, 8.52), (.11, 8.56), (.11, 8.66), (.06, 8.70), (.0, 8.712), (-.3, 8.716)]
BANDP = [(-.07, BAND - .02), (.05, BAND), (.09, 12.50), (.09, 12.62), (.045, 12.66), (.045, 13.52), (.10, 13.57), (.15, 13.68), (.15, 13.80), (.03, 13.91), (-.3, 13.925)]
CORNP = [(-.12, ARCH - .006), (.09, ARCH), (.09, 17.00), (.12, 17.01), (.12, 17.12), (.17, 17.14), (.17, 17.20), (.07, 17.22), (.07, 17.66), (.12, 17.68), (.16, 17.77), (.12, 17.83), (.12, 18.06), (.68, 18.065), (.68, 18.10), (.76, 18.11), (.76, 18.28), (.81, 18.31), (.90, 18.45), (.90, 18.52), (-.45, 18.66)]
PLAINC = [(-.16, 16.83), (.075, 16.84), (.08, 17.18), (.12, 17.22), (.05, 17.26), (.05, 17.72), (.14, 17.78), (.14, 17.90), (.34, 18.02), (.36, 18.20), (.44, 18.30), (.44, 18.40), (.10, 18.47), (.03, 18.62), (-.5, 18.64)]

def lines(e, path_only=False):
    """The outer line of one half from the porch round to the back, for e = 1 (right) or -1 (left, mirrored)."""
    B = BR if e > 0 else BL; r = R if e > 0 else L; pv = r - (R - PV); s = -6.75
    P = [(PO - .4, DM), (M, DM), (M, W_), (pv, W_), (pv, 0), (r, 0), (r, s), (r - .12, s), (r - .12, B + 6.4), (r, B + 6.4), (r, B - .012)]
    return P if e > 0 else [(-u, d) for u, d in P][::-1]

def dentils(path, off, z0, z1, w=.13, pitch=.27, deep=.13):
    P = np.array(path, float)
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        l = np.linalg.norm(q - p); t = (q - p)/l; n = np.array([-t[1], t[0]]); k = int(l/pitch)
        if k < 1: continue
        s = (np.arange(k) + .5)*l/k; before, after = (P[i - 1] if i else None), (P[i + 2] if i + 2 < len(P) else None)
        if before is not None and (before - p)@n > 0: s = s[s > off + deep + .1]                                   # none stands in another one where two walls meet
        if after is not None and (after - q)@n > 0: s = s[s < l - off - deep - .1]
        k = len(s); c = p + t*s[:, None] + n*(off + deep/2); C = np.concatenate([c, np.full((k, 1), (z0 + z1)/2)], 1); size = (w, deep + .02, z1 - z0) if abs(t[0]) > .5 else (deep + .02, w, z1 - z0); boxes(C, size, tone=np.tile(PALE, (k, 1))*(1 + dice.normal(0, .03, k))[:, None], bevel=0)

def cornice(path, heads, dz=0.):
    """The main cornice with egg moulding, blocks and lions' heads. heads: for each side of the path, where the lions sit (metres from its start)."""
    moulding(path, [(o, z + dz) for o, z in CORNP], False, wet=.5, caps=True); P = np.array(path, float)
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        l = np.linalg.norm(q - p); t = (q - p)/l; n = np.array([-t[1], t[0]]); a = -np.arctan2(t[1], t[0])
        if l < .5: continue
        H = np.array(heads[i] if i < len(heads) and heads[i] is not None else []); prev, nxt = (P[i - 1] if i else None), (P[i + 2] if i + 2 < len(P) else None); turn_ = lambda o, x: 0 if o is None else np.sign((o - x)@n)          # an outer corner goes on past the end, an inner one stops short
        lo, hi = (-.30 if turn_(prev, p) < 0 else .55 if turn_(prev, p) > 0 else .1), (l + .30 if turn_(nxt, q) < 0 else l - .55 if turn_(nxt, q) > 0 else l - .1)
        for h in H: c = p + t*h + n*.05; b.put(b.bracket(.32, .82, .50), c[0], c[1], 17.24, tone=tone(PALE), turned=a, dirt=.3)
        E = np.r_[lo, np.sort(H), hi]
        for x, y in zip(E[:-1], E[1:]):
            y0, y1 = x + (.30 if x > lo else .12), y - (.30 if y < hi else .12); k = max(1, round((y1 - y0)/.46)) if y1 - y0 > .25 else 0
            for j in range(k): s = y0 + (j + .5)*(y1 - y0)/k; c = p + t*s + n*.115; b.put(b.modillion(.21, .22, .46), c[0], c[1], 17.845, tone=tone(PALE), turned=a, dirt=.3)
        k = int((l + .1)/.135); s = (np.arange(k) + .5)*l/k; c = p + t*s[:, None] + n*.155; carve.balls([(x, y, 17.745) for x, y in c], .055, 6, tone=PALE*.97)

def rail(u0, u1, d, z0=TOP - .02, group=1.95):
    """The balustrade on the cornice from u0 to u1."""
    t = .30; box(u0, u1, d - t, d, z0, 18.90, tone=tone(PALE), bevel=.01); box(u0, u1, d - t - .05, d + .05, 19.76, 19.97, tone=tone(PALE), bevel=.02); n = max(1, round((u1 - u0)/(group + .45))); w = (u1 - u0)/n; us = []
    for i in range(n + 1): x = u0 + i*w; a, c = max(u0, x - .22), min(u1, x + .22); box(a, c, d - t + .01, d - .01, 18.90, 19.76, tone=tone(PALE), bevel=.01)
    for i in range(n): k = max(2, round((w - .5)/.27)); us += list(u0 + i*w + .25 + (np.arange(k) + .5)*(w - .5)/k)
    balusters(us, d - t/2, 18.90, 19.76)

def parapet(u0, u1, d, z1, ped=((0, 0),)):
    """A closed parapet with raised blocks that carry garlands. ped: (from, to) of each block."""
    box(u0, u1, d - .42, d, TOP - .04, z1 - .14, tone=tone(PALE), bevel=.01); box(u0 - .04, u1 + .04, d - .47, d + .05, z1 - .14, z1, tone=tone(PALE), bevel=.02)
    for i, (a, q) in enumerate(ped):
        if q - a < .3: continue
        box(a, q, d - .44, d + .07, TOP - .03, z1 + .06, tone=tone(PALE), bevel=.012); box(a - .05, q + .05, d - .49, d + .12, z1 + .06, z1 + .20, tone=tone(PALE), bevel=.02); b.put(b.garland(1.2, .42, i % 3), (a + q)/2, d + .07, z1 - .28, ((q - a)/1.62, 1.1, 1.15), tone=tone(PALE), dirt=.3)


# --- the front -------------------------------------------------------------------------------------------------------------------------------------------------------
def mirrored(e, *u): return sorted(e*x for x in u)

def wing(e):
    """Four windows between the middle part and the corner pavilion."""
    r = R if e > 0 else L; pv = r - (R - PV); xs = [e*x for x in (BAYS if e > 0 else BAYL)]; a, q = mirrored(e, M, pv); d = W_; zt = RUST - (RUST - SILL)/7
    rustic(a, q, SILL, RUST, d + .08, [(x - .62, x + .62, SILL, zt) for x in xs], length=.92)
    for x in xs: low_window(x, 1.24, d + .08); cellar(x, d + .262)
    for x, y in zip(sorted(xs)[:-1], sorted(xs)[1:]): box((x + y)/2 - .34, (x + y)/2 + .34, d, d + .15, SILL + .78, RUST - .62, tone=tone(PALE), bevel=.02); box((x + y)/2 - .22, (x + y)/2 + .22, d, d + .18, SILL + .90, RUST - .74, tone=tone(), bevel=.02)
    fields(sorted(xs), *mirrored(e, M - .15, pv), d, PED - .05, BAND + .05, 1.45); fields(sorted(xs), *mirrored(e, M - .15, pv), d, F2 - .05, ARCH + .05, 1.10)
    for i, x in enumerate(xs): fine_window(x, d, i + (0 if e > 0 else 3)); top_window(x, d)
    rail(a + (.1 if e > 0 else 0), q - (0 if e > 0 else .1), d)

def pavilion(e):
    r = R if e > 0 else L; c = e*(r - (R - C1)); half = (R - PV)/2; a, q = c - half, c + half; s = 1.56; d = 0.; zt = RUST - (RUST - SILL)/7; outer = (1, 2) if e > 0 else (2, 1)
    rustic(a, q, SILL, RUST, d + .08, [(c + k*.98 - .60, c + k*.98 + .60, SILL, zt) for k in (-1, 1)], ends=outer, length=.92); [low_window(c + k*.98, 1.20, d + .08) for k in (-1, 1)]; [cellar(c + k*.98, d + .262) for k in (-1, 1)]
    zs = np.linspace(PED, ARCH, 20)
    for k in (-1, 1): u0, u1 = sorted((c + k*half, c + k*(half - s))); bands(u0, u1, zs, d + .06, ends=(2 if k < 0 and e < 0 else 1, 2 if k > 0 and e > 0 else 1)); pier(*sorted((c + k*(half - s) - k*.03, c + k*(half - s))), d - .1, d + .024, PED, ARCH, STONE*.9, worn=0); b.put(b.lyre(), c + k*(half - s/2), d + .058, 14.10, (1.12, 1.05, 1.02), tone=tone(PALE), dirt=.35)
    x = half - s; fields([c], c - x, c + x, d - .02, PED - .05, BAND + .05, 1.45); fine_window(c, d - .02, 2 + (e > 0), True)
    # three windows of the second floor
    sheet(rect(c, 2*x, F2 - .05, ARCH + .02), [rect(c + p, w, F2 + .10, 16.44) for p, w in ((-1.76, .74), (0, 1.52), (1.76, .74))], d, STONE, 1.)
    for p, w in ((-1.76, .74), (0, 1.52), (1.76, .74)): o = rect(c + p, w, F2 + .10, 16.44); reveal(o, d, .32); (glass if w > 1 else lambda c_, w_, z0, z1, d_, s_: window(rect(c_, w_, z0, z1), d_, cols=(), bars=(.66,), frame=.06, wood=BROWN))(c + p, w, F2 + .10, 16.44, d - .18, .66)
    for p in (-2.22, -1.07, 1.07, 2.22): pilaster(c + p, .40, d - .02, d + .13, F2, ARCH)
    # roof: rail, dormer with the arms
    for k in (-1, 1): rail(*sorted((c + k*1.92, c + k*(half - .02 if k == e else half))), d)
    dormer(c, d); step(c - e*half, -e)

def dormer(c, d):
    """A stone window in the roof with a round light, scrolls at its sides and the arms of the city on its gable."""
    y = d - .20; t = PALE; box(c - 1.92, c + 1.92, y - 1.2, d + .02, TOP - .04, 18.92, tone=tone(t)); box(c - 1.70, c + 1.70, y - 1.4, y + .10, 18.90, 20.02, tone=tone(t)); box(c - 1.95, c + 1.95, y - 1.3, y + .20, 20.0, 20.16, tone=tone(t), bevel=.02); b.put(b.garland(1.2, .42, 1), c, y + .10, 19.72, (1.45, 1.3, 1.45), tone=tone(t), dirt=.3)
    for e in (-1, 1): b.put(b.bracket(.34, .66, .46, False), c + e*1.42, y + .02, 19.32, (1.05, .85, 1.), tone=tone(t), dirt=.2)
    z0, z1 = 20.12, 22.86; o = disc(c, 21.52, .55, 28); sheet(rect(c, 2.5, z0, z1), [o], y - .02, STONE, .8); carve.edge(o, [(-.01, -.30), (-.01, .02), (.03, .06), (.10, .06), (.13, .11), (.20, .11), (.23, .0)], y - .02, tone=tone(t)); window(disc(c, 21.52, .54, 20), y - .22, cols=(), bars=(), frame=.05, wood=BROWN, kind=[6, 14, 22, 30])
    for e in (-1, 1):
        u = c + e*1.42; pier(*sorted((u - e*.26, u + e*.26)), y - 3.0, y + .14, z0, z1, tone(t), step=1.2); box(u - .32, u + .32, y - .1, y + .212, z0 - .01, z0 + .20, tone=tone(t)); b.put(b.bracket(.34, .66, .46, False), u, y + .12, z1 - .60, (1., .6, .92), tone=tone(t), dirt=.2); b.put(b.acanthus(), u, y + .14, 20.75, (.85, .7, 1.4), tone=tone(t), dirt=.2)
        P = [(e*(1.68 + .55*(1 - s)**1.2) + c, z0 + 1.25*s) for s in np.linspace(0, 1, 7)]; carve.plate(carve.closed([*P, (c + e*1.60, z0 + 1.25), (c + e*1.60, z0)]), [], y - .32, y - .04, .02, tone=tone(t), back=True); p = carve.curl((c + e*1.93, z0 + .20), .135, 0, 1.4, 14, e, .2); m.rib(p, .05, y - .045, .035, tone=tone(t)) 
        box(*sorted((c + e*1.10, c + e*1.98)), y - 1.9, y + .36, z1 - .02, z1 + .10, tone=tone(t), bevel=.02); box(*sorted((c + e*1.05, c + e*2.19)), y - 1.9, y + .46, z1 + .10, z1 + .24, tone=tone(t), bevel=.02)
    P = gable(c, 2.02, z1 + .24, .82, y, .50); sheet([(c + 2.02, z1 - .04), *P, (c - 2.02, z1 - .04)], [], y + .02, STONE, .8); box(c - 1.2, c + 1.2, y - .1, y + .08, z1 - .08, z1 + .10, tone=tone(t))
    a = np.array(P)[::-1]; g = (2.02**2 + .82**2)/(2*.82); o = np.array([c, z1 + .24 + .82 - g]); a = o + (a - o)*(1 + .222/g)                                    # its own little roof, back into the slope
    for p, q in zip(a[:-1], a[1:]): quad([(p[0], y + .1, p[1]), (q[0], y + .1, q[1]), (q[0], y - 3.2, q[1]), (p[0], y - 3.2, p[1])], ((p[1] - q[1]), 0, (q[0] - p[0])), ZINC, 'HeroZinc', 4.)
    for p, s in ((a[0], -1), (a[-1], 1)): quad([(p[0], y + .2, z1 + .1), (p[0], y - 3.2, z1 + .1), (p[0], y - 3.2, p[1]), (p[0], y + .2, p[1])], (s, 0, 0), ZINC, 'HeroZinc', 4.)
    b.put(b.arms(), c, y + .22, z1 + .10, (.72, 1.0, .74), tone=tone(t), dirt=.35)

def middle(e):
    """Half of the middle part beside the porch, with one of the three great arched windows."""
    d = DM; c = 7.20*e; a, q = mirrored(e, PO - .35, M); outer = (1, 2) if e > 0 else (2, 1); zt = RUST - (RUST - SILL)/7; lo = [5.98*e, 8.02*e]
    rustic(a, q, SILL, RUST, d + .08, [(x - .64, x + .64, SILL, zt) for x in lo], ends=outer, length=1.0); [low_window(x, 1.28, d + .08) for x in lo]; [cellar(x, d + .262, z0=.70, z1=1.35) for x in lo]
    r, z0, sp = 1.60, PED - .02, 14.32; o = arch(c, r, z0, sp, 24); x0, x1 = c - 2.36, c + 2.36
    sheet(rect(c, 4.84, 8.40, ARCH + .02), [o], d - .02, STONE, .9, drips=seams(ARCH)); quad([(c + e*2.42, d - .09, F2 - .1), (c + e*2.42, d - .02, F2 - .1), (c + e*2.42, d - .02, ARCH + .02), (c + e*2.42, d - .09, ARCH + .02)], (e, 0, 0), STONE*.9); reveal(o, d - .02, .46)
    A = m.arch(c, r, z0, sp, 24)[1:]; arc = [p for p in A[1:]]; carve.edge(arc, [(0, -.002), (0, .05), (.05, .07), (.05, .10), (.30, .10), (.30, .13), (.36, .15), (.42, .15), (.50, .19), (.56, .19), (.58, 0)], d - .02, tone=tone(PALE), shut=False, ends=True); beads(arc, .40, .165, d - .02)
    for k in (-1, 1):
        u = c + k*1.98; column(u, d + .10, PED, 12.74, .20, .46); box(u - .26, u + .26, d - .1, d + .32, 12.735, 13.50, tone=tone(PALE)); box(u - .33, u + .33, d - .1, d + .39, 13.50, 13.62, tone=tone(PALE), bevel=.02); box(u - .40, u + .40, d - .1, d + .46, 13.62, 13.92, tone=tone(PALE), bevel=.04)
        b.put(b.dragon(), c + k*2.34, d - .02, ARCH - .03, (.92, 1.15, 1.06), tone=tone(PALE), mirror=k > 0, dirt=.35)
        box(u - .30, u + .30, d - .1, d + .36, 7.80, PED + .018, tone=tone(PALE), bevel=.012)
    b.put(b.keystone('satyr'), c, d + .02, 15.93, (1., 1., 1.0), tone=tone(PALE), dirt=.3); box(c - 1.72, c + 1.72, d + .04, d + .34, 7.78, 7.95, tone=tone(PALE)); box(c - 1.72, c + 1.72, d + .02, d + .36, 8.52, PED, tone=tone(PALE)); balusters(np.linspace(c - 1.5, c + 1.5, 12), d + .19, 7.95, 8.52)
    great_glass(c, r, z0, sp, d - .30)
    # plain piers with sunk panels
    zone = [(x1 if e > 0 else c + 2.36*0 + e*(PO - .35), M*e) if e > 0 else (-M, c - 2.36), (PO - .35, x0) if e > 0 else (c + 2.36, -(PO - .35))]
    for (p, w_), corner in zip(zone, (True, False)):
        end = (1, 1) if not corner else outer; ash(p, w_, PED, 13.55, d, ends=end)
        if corner: sheet(rect((p + w_)/2, w_ - p, F2 - .06, ARCH + .02), [], d - .06, STONE); u0, u1 = p + .02, w_; [pilaster(x, .40, d - .10, d + .06, F2, ARCH) for x in (u0 + .22, u1 - .20)]; m.around(rect((p + w_)/2, w_ - p - 1.18, F2 + .28, ARCH - .30), [(0, -.004), (0, .035), (.05, .035), (.06, 0)], d - .06, tone=tone(PALE), skip_foot=False)
        else: ash(p, w_, 13.5, ARCH + .02, d, ends=end)
    parapet(*mirrored(e, PO - .2, M), d, 20.24, [mirrored(e, M - 1.75, M + .012)])

def flank_of_middle(e):
    """The short side of the middle part between its corner and the wing: brick in two storeys."""
    with at(e*M, 0, 1 if e > 0 else 3):
        s = 1 if e > 0 else -1; a, q = sorted((s*-DM, s*(-W_ + .05))); o = (2, 1) if e > 0 else (1, 2); f = -DM*s
        rustic(a, q, SILL, RUST, .08, ends=o, length=.95); w = 1.52; p0, p1 = sorted((f, f + s*w)); ash(p0, p1, PED, 13.55, 0, ends=o); sheet(rect((p0 + p1)/2, w, F2 - .06, ARCH + .02), [], -.06, STONE); [pilaster(f + s*x, .40, -.10, .06, F2, ARCH) for x in (.20, 1.28)]
        p0, p1 = sorted((f + s*w, s*(-W_ + .05))); quad([(p0, -.04, PED - .05), (p1, -.04, PED - .05), (p1, -.04, 12.5), (p0, -.04, 12.5)], (0, 1, 0), BRICK, 'HeroBrick', 2.); quad([(p0, -.08, F2 - .05), (p1, -.08, F2 - .05), (p1, -.08, ARCH + .05), (p0, -.08, ARCH + .05)], (0, 1, 0), BRICK, 'HeroBrick', 2.)
        pier(*sorted((f + s*(w - .02), f + s*w)), -.1, -.004, PED, 13.5, STONE, worn=0)
        parapet(*sorted((f + s*.44, s*1.2)), 0, 20.25, [sorted((f + s*.44, f + s*1.55))])

def great_glass(c, r, z0, sp, d, door=False):
    """The tall window: a half round light with a diamond, a carved bar with four round holes, tall sashes below."""
    zb, zt = 13.24, 13.86; X = arch(c, r, zt, sp, 24); window(X, d, cols=(.24, .76), bars=(.36,), frame=.09, sash=.07, wood=BROWN, deep=.08, foot=True); h = r + sp - zt; k = (c, zt + h*.40)
    m.rib([(k[0] - .50, k[1]), (k[0], k[1] + .62), (k[0] + .50, k[1]), (k[0], k[1] - .62)], .07, d - .05, .05, 'HeroWood', BROWN, closed=True); [m.rib([(c, k[1] + e*.62), (c, zt + .06 if e < 0 else sp + r - .06)], .07, d - .05, .05, 'HeroWood', BROWN) for e in (-1, 1)]
    box(c - r, c + r, d - .10, d + .02, zb, zt, mat='HeroWood', tone=BROWN, bevel=.01); box(c - r, c + r, d, d + .07, zb - .06, zb + .06, mat='HeroWood', tone=BROWN, bevel=.02); box(c - r, c + r, d, d + .07, zt - .05, zt + .05, mat='HeroWood', tone=BROWN, bevel=.02)
    for i in range(4): u = c + (i - 1.5)*r*.49; m.flat(disc(u, (zb + zt)/2, .17, 16), d + .026, 'HeroPaint', np.array((.45, .52, .54))); m.around(disc(u, (zb + zt)/2, .17, 16), [(0, 0), (0, .03), (.05, .035), (.07, .0)], d + .02, 'HeroWood', tone=BROWN, skip_foot=False)
    if door:
        window(rect(c, 2*r, 10.6, zb), d, cols=(.22, .78), bars=(), frame=.09, sash=.10, wood=BROWN); window(rect(c, 2*r, z0, 10.6), d, cols=(.22, .5, .78), bars=(.38,), frame=.09, sash=.12, wood=BROWN)
    else: window(rect(c, 2*r, z0, zb), d, cols=(.22, .78), bars=(.15, .82), frame=.09, sash=.09, wood=BROWN, kind=[4, 12, 20, 28, 5, 13], foot=True)

def beads(arc, o, h, d, pitch=.13, r=.030):
    a = np.array(arc, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; k = int(s[-1]/pitch); t = (np.arange(k) + .5)*s[-1]/k; p = np.stack([np.interp(t, s, a[:, 0]), np.interp(t, s, a[:, 1])], 1); g = np.gradient(p, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; n = np.stack([g[:, 1], -g[:, 0]], 1); p = p + n*o
    carve.balls([(x, d + h, z) for x, z in p], r, 6, tone=PALE)


# --- the porch under the tower ---------------------------------------------------------------------------------------------------------------------------------------------
FL = 7.72                                                                           # floor of the open hall upstairs
WALLT = .92                                                                          # thickness of its walls
def porch_face(u0, u1, c, r, ends, k=0):
    """One of the three open sides of the porch: an arch at street level, one upstairs with columns, a balcony between them."""
    lo = [0, .28, .56, .84] if 0 else None; w = r + .56; zg = 5.47 - r; cut = ring(c, r + .60, zg, 0); g = 1.65 if r > 1.62 else r
    # street level: smooth foot that leans, rough band, long courses
    a = arch(c, r, -3., zg, 26); foot = lambda z: .46 - .16*z/1.85
    for p, q, s, en in ((u0, c - r - .30, -1, ends[0]), (c + r + .30, u1, 1, ends[1])):
        l = lambda z, x=(u0 if s < 0 else u1), en=en: x + s*foot(z)*(en == 2); inner = q if s < 0 else p
        for za, zb in ((-3., 0.), (0., .62), (.62, 1.24), (1.24, 1.85)):
            oz = lambda z: foot(max(z, 0)); n = max(1, round(abs(l(0) - inner)/1.05)); cuts = [0, *[(i + (.22 if round(za/.62) % 2 else -.12))/n for i in range(1, n)], 1]                # big smooth blocks, each of its own shade
            for f0, f1 in zip(cuts[:-1], cuts[1:]): g = lambda f, z: l(max(z, 0)) + (inner - l(max(z, 0)))*f; P = [(g(f0, za), oz(za), za), (g(f1, za), oz(za), za), (g(f1, zb), oz(zb), zb), (g(f0, zb), oz(zb), zb)]; quad(P, (0, 1, .08), tone(STONE*np.array((.95, .945, .93)), .085), step=.8)
        quad([(l(1.85), foot(1.85), 1.85), (inner, foot(1.85), 1.85), (inner, 0, 1.905), (l(1.85) - s*.28*(en == 2), 0, 1.905)], (0, .2, 1), STONE*.8); quad([(inner, 0, 0), (inner, foot(0), 0), (inner, foot(1.85), 1.85), (inner, 0, 1.906)], (-s, 0, 0), STONE*.9); quad([(inner, 0, -3.), (inner, foot(0), -3.), (inner, foot(0), 0), (inner, 0, 0)], (-s, 0, 0), STONE*.9)
        x0, x1 = sorted((inner, (u0 if s < 0 else u1))); stones([(x0, x0, x1, x1, 1.88, 2.62, en if s < 0 else 1, 1 if s < 0 else en)], .13, ROUGH, c=.04, deep=.10)
    L_ = ends[0] == 2; R_ = ends[1] == 2; stones([(u0, u0, c - r - .3, c - r - .3, 2.62, 2.88, ends[0], 1), (c + r + .3, c + r + .3, u1, u1, 2.62, 2.88, 1, ends[1])], .18, PALE, c=.03, deep=.15)
    bands(u0, u1, np.linspace(2.88, RUST + .0, 9), .06, cut, ends); A = a[2:]; 
    sheet([(c - r - .62, -3.), (c + r + .62, -3.), (c + r + .62, RUST), (c - r - .62, RUST)], [a], -.02, STONE, .8)
    # rings: fluted band, laurel roll
    J = carve.join([(c + r, 1.85)], [tuple(p) for p in A], [(c - r, 1.85)]); carve.edge(J, [(0, -.002), (0, .10), (.05, .12), (.05, .09), (.34, .15), (.34, .19), (.38, .19), (.40, .0)], -.02, tone=tone(), shut=False, ends=True); flutes(J, .07, .32, .115, .165, -.02); laurel(J, .50, .13, -.02)
    for e in (-1, 1):
        u = c + e*3.12*(4.04/4.04); 
        if u0 + .5 < u < u1 - .5: carve.edge(disc(u, 4.77, .40, 26), [(-.40, .004), (-.24, .014), (-.10, .05), (.0, .14), (.05, .165), (.10, .15), (.12, .10), (.17, .09), (.19, -.05)], .06, tone=tone(PALE)) 
    reveal([*a], -.02, WALLT + .1, STONE*.86, front=0.); b.put(b.keystone('calm'), c, .10, 5.42, (1.1, 1.25, 1.02), tone=tone(PALE), dirt=.3)
    # upstairs
    e_ = 2.40; zs = np.linspace(PED, ARCH, 21); cw = max(c - e_, u0); cx = min(c + e_, u1)
    if cw - u0 > .1: bands(u0, cw, zs, .06, ends=(ends[0], 1)); pier(cw - .03, cw, -.4, .024, PED, ARCH, STONE*.9, worn=0)
    if u1 - cx > .1: bands(cx, u1, zs, .06, ends=(1, ends[1])); pier(cx, cx + .03, -.4, .024, PED, ARCH, STONE*.9, worn=0)
    ru, sp = 1.79 if r > 1.62 else 1.66, 16.0 - (1.79 if r > 1.62 else 1.66); o = arch(c, ru, FL, sp, 26); sheet([(cw, FL - 1.5), (cx, FL - 1.5), (cx, ARCH + .02), (cw, ARCH + .02)], [o], -.10, STONE, .9); reveal(o, -.10, WALLT, STONE*.9)
    arc = o[2:]; carve.edge(arc, [(0, -.002), (0, .05), (.05, .07), (.05, .10), (.24, .10), (.24, .13), (.30, .15), (.34, .15), (.42, .19), (.48, .19), (.50, 0)], -.10, tone=tone(PALE), shut=False, ends=True); beads(arc, .33, .165, -.10)
    for e in (-1, 1):
        u = c + e*2.04; column(u, .0, PED, 12.72, .205, .46); box(u - .24, u + .24, -.75, .20, 12.715, 13.55, tone=tone(PALE)); box(u - .32, u + .32, -.80, .28, 13.55, 13.68, tone=tone(PALE), bevel=.02); box(u - .39, u + .39, -.86, .35, 13.68, 13.98, tone=tone(PALE), bevel=.04); box(u - .335, u + .335, -.70, .30, FL - .2, PED + .018, tone=tone(PALE)); column(u, -.62, PED, 12.72, .19, .46)
        b.put(b.dragon(), c + e*(e_ - .02), -.10, ARCH - .03, (.94, 1.15, 1.0), tone=tone(PALE), mirror=e > 0, dirt=.35)
    b.put(b.keystone('satyr'), c, -.06, 15.93, tone=tone(PALE), dirt=.3); b.put(b.garland(1.0, .30, 2, ribbons=False), 0 + c - 1.7, .07, 17.60, (.75, .5, .6), tone=tone(PALE), dirt=.3); b.put(b.garland(1.0, .30, 1, ribbons=False), c + 1.7, .07, 17.60, (.75, .5, .6), tone=tone(PALE), dirt=.3)
    for e, en in ((-1, ends[0]), (1, ends[1])):
        if en == 2: b.put(b.arms(), (u0 + .80 if e < 0 else u1 - .80), .055, 13.36, (1.03, 1.1, 1.02), tone=tone(PALE), dirt=.35)
    balcony(c)

def flutes(J, o0, o1, h0, h1, d, pitch=.105):
    """Short round staves lying across a band, close together, as on the fluted ring of the street arch."""
    a = np.array(J, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; k = int(s[-1]/pitch); t = (np.arange(k) + .5)*s[-1]/k; p = np.stack([np.interp(t, s, a[:, 0]), np.interp(t, s, a[:, 1])], 1); g = np.stack([np.interp(t + .02, s, a[:, 0]) - np.interp(t - .02, s, a[:, 0]), np.interp(t + .02, s, a[:, 1]) - np.interp(t - .02, s, a[:, 1])], 1); g /= np.linalg.norm(g, axis=1)[:, None]; n = np.stack([g[:, 1], -g[:, 0]], 1)
    V, N, w = [], [], pitch*.40
    for i in range(k):
        q = lambda x, o, h: (p[i, 0] + g[i, 0]*x + n[i, 0]*o, d + h, p[i, 1] + g[i, 1]*x + n[i, 1]*o); b0, b1 = h0 - .03, h1 - .03; v = lambda x, y: (g[i, 0]*x, y, g[i, 1]*x)
        for (xa, ya), (xb, yb) in (((-w, 0), (-w*.5, .045)), ((-w*.5, .045), (w*.5, .045)), ((w*.5, .045), (w, 0))): V += [q(xa, o0, b0 + ya), q(xb, o0, b0 + yb), q(xb, o1, b1 + yb), q(xa, o1, b1 + ya)]; N += [v((xa + xb)*12, 1.)]*4
        for o, h, s in ((o0, b0, -1), (o1, b1, 1)): V += [q(-w, o, h - .03), q(w, o, h - .03), q(w*.5, o, h + .045), q(-w*.5, o, h + .045)]; N += [(s*n[i, 0], 0, s*n[i, 1])]*4
    m.put('HeroStone', V, N, m.quads(len(V)//4), np.array(V)[:, [0, 2]]/m.TILE, PALE*.93)

def laurel(J, o, r, d):
    """A thick roll bound with leaves round the street arch."""
    a = np.array(J, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; k = int(s[-1]/.17); t = np.linspace(0, s[-1], k*3 + 1); p = np.stack([np.interp(t, s, a[:, 0]), np.interp(t, s, a[:, 1])], 1); g = np.gradient(p, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; n = np.stack([g[:, 1], -g[:, 0]], 1); c = p + n*o; W = np.linspace(-.35, pi + .35, 11); V, N = [], []
    ph = (np.arange(len(t)) % 3)/3; up = np.where(t < s[-1]/2, 1, -1); ph = np.where(up > 0, ph, (3 - np.arange(len(t)) % 3) % 3/3)
    for j, w in enumerate(W): rr = r*(1 + .44*(1 - np.abs(((ph + .5*(j//2 % 2)) % 1)*2 - 1)) - .20); V.append(np.stack([c[:, 0] + n[:, 0]*rr*cos(w), d + .10 + rr*sin(w), c[:, 1] + n[:, 1]*rr*cos(w)], 1)); N.append(np.stack([n[:, 0]*cos(w), np.full(len(t), sin(w)), n[:, 1]*cos(w)], 1))
    V, N = np.concatenate(V), np.concatenate(N); m.put('HeroStone', V, N, m.grid_faces(len(t), len(W)), V[:, [0, 2]]/m.TILE, PALE*.95)

def balcony(c):
    """A bowed balcony on a fluted bowl; its rim carries a row of leaves."""
    n = 41; T = np.linspace(0, pi, n); sg = lambda x, p: np.sign(x)*np.abs(x)**p
    def line(a, q, f=None): r = 1 if f is None else f; return np.stack([c + a*sg(np.cos(T), .72)*r, q*sg(np.sin(T), .72)*r], 1)[::-1]
    def skin(rows, t, dark=1., inward=False):
        P = [np.concatenate([line(a, q, f), np.full((n, 1), z)], 1) for a, q, z, f in rows]; V = np.stack(P); du = np.gradient(V, axis=1); dv = np.gradient(V, axis=0); N = np.cross(du, dv); N *= np.where((N[..., :2]*(V[..., :2] - [c, 0])).sum(-1, keepdims=True) >= 0, 1, -1)*(-1 if inward else 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[0], axis=0), axis=1))]
        m.put('HeroStone', V.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(n, len(rows)), np.stack([np.tile(s, len(rows)), V[..., 2].ravel()], 1)/m.TILE, t*dark)
    fl = 1 + .035*np.cos(T*30)
    skin([(.62 + 1.30*sin(x), .34 + .84*sin(x), 6.10 + .82*(1 - cos(x)), 1 + (fl - 1)*sin(x*1.0)) for x in np.linspace(.05, pi/2, 9)], PALE, .92); skin([(.01, .01, 6.095, None), (.62 + 1.30*sin(.05), .34 + .84*sin(.05), 6.10 + .82*(1 - cos(.05)), 1 + (fl - 1)*sin(.05))], PALE, .85)
    A, Q = 1.98, 1.22; pr = [(.02, 6.915), (.02, 6.98), (-.02, 6.99), (-.02, 7.20), (.10, 7.21), (.12, 7.27), (.12, 7.34), (.05, 7.40), (.01, 7.44), (.0, 7.74), (.03, 7.76), (.03, 7.82), (-.02, 7.84), (-.05, 8.26), (.05, 8.30), (.07, 8.36), (.05, 8.44), (-.04, 8.46), (-.26, 8.46)]
    i0, i1 = line(A - .3, Q - .3), line(A + .02, Q + .02); [quad([(*i0[i], 6.915), (*i0[i + 1], 6.915), (*i1[i + 1], 6.915), (*i1[i], 6.915)], (0, 0, -1), PALE*.9) for i in range(n - 1)]
    skin([(A + o, Q + o, z, None) for o, z in pr], PALE); skin([(A - .26, Q - .26, 8.46, None), (A - .26, Q - .26, FL, None)], STONE, .9, True); V = np.concatenate([line(A - .26, Q - .26), [[c, 0]]]); m.put('HeroStep', np.concatenate([V, np.full((n + 1, 1), FL)], 1), np.tile([0, 0, 1.], (n + 1, 1)), [[i, i + 1, n] for i in range(n - 1)], V/m.TILE, STONE*.8)
    l = line(A - .02, Q - .02); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]
    for k, off, f in ((15, 0, 'dent'), (12, 0, 'leaf')):
        for i in range(k):
            t = (i + .5)*s[-1]/k; p = np.array([np.interp(t, s, l[:, 0]), np.interp(t, s, l[:, 1])]); q = np.array([np.interp(t + .05, s, l[:, 0]), np.interp(t + .05, s, l[:, 1])]) - [np.interp(t - .05, s, l[:, 0]), np.interp(t - .05, s, l[:, 1])]; a = -np.arctan2(q[1], q[0])
            if f == 'dent': boxes([(p[0], p[1], 7.10)], (.15, .22, .17), tone=PALE, bevel=.01, turn=[-a]) if 1 else None
            else: b.put(b.acanthus(), p[0], p[1], 7.83, (1.05, .85, .88), tone=tone(PALE), turned=a, dirt=.3)
    b.put(b.acanthus(), c, .55, 6.15, (1.2, 1.5, 1.35), tone=tone(PALE), tip=.45, dirt=.3)

def porch():
    zc = 13.72; r1, r2 = 2.62, 2.42
    with at(AX, YP_()): porch_face(-PO, PO, 0, 1.65, (2, 2))
    c = 35.45                                                                         # middle of the side arches, -y
    with at(AX + PO, 0, 1): porch_face(-38.83, -32.54, -c, 1.60, (2, 1))
    with at(AX - PO, 0, 3): porch_face(32.54, 38.83, c, 1.60, (1, 2))
    # the back faces of the three walls, and the hall between them
    y0, y1 = 38.83 - WALLT - .1, 32.54; x = PO - WALLT - .1; H1, H2 = arch(0, 1.79, FL, 14.21, 26), 0
    for f, a, q, cc, ru, rg in (((AX, -y0, 2), -x, x, 0, 1.79, 1.65), ((AX + x, 0, 3), y1, y0, c, 1.66, 1.60), ((AX - x, 0, 1), -y0, -y1, -c, 1.66, 1.60)):
        with at(*f): sheet([(a, FL), (q, FL), (q, 16.5), (a, 16.5)], [arch(cc, ru, FL + .0, 16. - ru, 26)], 0, STONE*.95, 1.); sheet([(a, -3), (q, -3), (q, 6.05), (a, 6.05)], [arch(cc, rg, -3., 5.47 - rg, 26)], 0, STONE*.8, 1.)
    with at(AX, 0):
        quad([(-x, y1, FL), (x, y1, FL), (x, y0, FL), (-x, y0, FL)], (0, 0, 1), np.array((.42, .42, .40)), 'HeroStep', 1.5); quad([(-x, y1 - .02, 6.0), (x, y1 - .02, 6.0), (x, y0, 6.0), (-x, y0, 6.0)], (0, 0, -1), STONE*.75, step=1.5)
        # the vault: two round tunnels that cross
        nu = 24; U, D = np.linspace(-x, x, nu + 1), np.linspace(y1, y0, nu + 1); G, E = np.meshgrid(U, D); mid, h2 = (y0 + y1)/2, (y0 - y1)/2; za = 13.75 + 2.65*np.sqrt(np.clip(1 - (G/x)**2, 0, 1)); zb = 13.75 + 2.65*np.sqrt(np.clip(1 - ((E - mid)/h2)**2, 0, 1)); Zv = np.maximum(za, zb); V = np.stack([G, E, Zv], -1); N = -np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); N *= np.where(N[..., 2:] > 0, -1, 1); m.put('HeroStone', V.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(nu + 1, nu + 1), np.stack([G, E], -1).reshape(-1, 2)/m.TILE, lin('c9b291'))
        for s in (-1, 1): P = [(s*(-x + 2*x*t), y1 + 2*h2*t) for t in np.linspace(0, 1, 25)]; tube([(u, d, 13.72 + 2.65*np.sqrt(max(1 - (u/x)**2, 0))) for u, d in P], .055, 6, mat='HeroStone', tone=PALE)
        lamp(0, mid, 16.25, 1.2)
        quad([(-PO - .05, 32.4, .10), (PO + .05, 32.4, .10), (PO + .05, 36.6, .10), (-PO - .05, 36.6, .10)], (0, 0, 1), np.array((.30, .22, .19)), 'HeroStep', 1.2) if 0 else None
    with at(AX, Y0):
        # the wall of the house at the back of the porch: the door below, a tall window with a door upstairs
        r = 1.28; a = arch(0, r, 0, 2.95, 24); sheet([(-PO, -3), (PO, -3), (PO, FL), (-PO, FL)], [a], DM, STONE, .9); reveal(a, DM, .6, STONE*.8); J = carve.join([(r, 0)], [tuple(p) for p in a[2:]], [(-r, 0)]); carve.edge(J, [(0, -.002), (0, .06), (.05, .08), (.30, .11), (.34, .15), (.38, .15), (.40, 0)], DM, tone=tone(), shut=False, ends=True); flutes(J, .07, .29, .085, .115, DM)
        door(0, r, 2.95, DM - .42); o = arch(0, 1.60, FL, 13.6, 24); sheet([(-PO, FL), (PO, FL), (PO, ARCH), (-PO, ARCH)], [o], DM, STONE, .9); reveal(o, DM, .5); great = (0, 1.60, FL, 13.6 if 0 else 13.6, DM - .3); hall_glass(DM - .3)
        carve.edge(o[2:], [(0, -.002), (0, .06), (.06, .08), (.24, .08), (.30, .12), (.36, .12), (.38, 0)], DM, tone=tone(PALE), shut=False, ends=True)

def YP_(): return Y0 - DP

def hall_glass(d):
    """The window with the door in the open hall."""
    zb, zt, sp, r = 12.5, 13.1, 13.6, 1.60; X = arch(0, r, zt, sp, 24); window(X, d, cols=(.24, .76), bars=(.42,), frame=.09, sash=.07, wood=BROWN, deep=.08); box(-r, r, d - .10, d + .02, zb, zt, mat='HeroWood', tone=BROWN); box(-r, r, d, d + .07, zb - .06, zb + .06, mat='HeroWood', tone=BROWN); box(-r, r, d, d + .07, zt - .05, zt + .05, mat='HeroWood', tone=BROWN); k = 14.0
    m.rib([(-.46, k), (0, k + .55), (.46, k), (0, k - .55)], .07, d - .05, .05, 'HeroWood', BROWN, closed=True)
    for i in range(4): u = (i - 1.5)*r*.49; m.flat(disc(u, (zb + zt)/2, .17, 16), d + .026, 'HeroPaint', np.array((.30, .35, .37)))
    window(rect(0, 2*r, 10.3, zb), d, cols=(.24, .76), bars=(), frame=.09, sash=.10, wood=BROWN); window(rect(0, 2*r, FL, 10.3), d, cols=(.24, .5, .76), bars=(.40,), frame=.09, sash=.12, wood=BROWN)

def door(c, r, sp, d):
    """The street door: four leaves with glass above, a lattice of round holes, a half round light."""
    z = sp - .30; window(arch(c, r, z + .42, sp + .0 if sp > z + .42 else z + .43, 22), d, cols=(.27, .73), bars=(), frame=.08, sash=.07, wood=WOOD, deep=.08, kind=[6, 14, 22, 30]) if 0 else None
    X = arch(c, r, z + .20, sp, 22); window(X, d, cols=(.27, .73), bars=(), frame=.08, sash=.07, wood=WOOD, deep=.08, kind=[6, 14, 22, 30]); box(c - r, c + r, d - .10, d + .04, z - .16, z + .20, mat='HeroWood', tone=WOOD); box(c - r, c + r, d, d + .09, z + .14, z + .22, mat='HeroWood', tone=WOOD*.9)
    for i in range(4):
        u = c + (i - 1.5)*r*.5; m.flat(disc(u, z + .02, .10, 14), d + .046, 'HeroPaint', np.array((.22, .20, .15))); w = r*.505; window(rect(u, w, .95, z - .16), d - .02, cols=(), bars=(), frame=.10, wood=WOOD*dice.uniform(.9, 1.1), kind=[6, 14, 22, 30]); box(u - w/2, u + w/2, d - .1, d - .02, .0, .95, mat='HeroWood', tone=WOOD*dice.uniform(.9, 1.1)); box(u - w/2 + .10, u + w/2 - .10, d - .05, d + .01, .14, .82, mat='HeroWood', tone=WOOD*.95, bevel=.02)
    for e in (-1, 1): tube([(c + e*.07, d + .06, 1.05), (c + e*.07, d + .09, 1.12), (c + e*.07, d + .09, 1.45), (c + e*.07, d + .06, 1.52)], .014, 8, tone=lin('8a6a33'))

def lamp(u, d, z, h):
    """The iron lantern under the vault."""
    tube([(u, d, z), (u, d, z - .35)], .015, 6, tone=IRON)
    for i in range(6): w = tau*i/6; tube([(u + r*cos(w), d + r*sin(w), z - .35 - s*h) for r, s in ((.05, 0), (.26, .06), (.30, .22), (.20, .40), (.24, .55), (.10, .85), (.02, 1.))], .014, 5, tone=IRON)


# --- the clock tower ------------------------------------------------------------------------------------------------------------------------------------------------------------
YT = -35.30
def tower():
    # parapet of the porch, a step, then the tower
    x = PO - .02; d0, d1 = 38.83 - .02, 32.0
    with at(AX, 0):
        for f in ((0, 0),):
            box(-x + .25, x - .25, d1, d0 - .10, TOP - .05, 20.30, tone=tone(PALE), bevel=.02); box(-x + .15, x - .15, d1 - .008, d0 - .02, 20.26, 20.40, tone=tone(PALE), bevel=.03)
        for e in (-1, 1): a, q = sorted((e*(x + .02), e*(x - 1.50))); box(a, q, d0 - 1.50, d0 + .02, TOP - .04, 20.62, tone=tone(PALE), bevel=.015); box(a - .06, q + .06, d0 - 1.56, d0 + .08, 20.62, 20.78, tone=tone(PALE), bevel=.025); b.put(b.garland(1.2, .42, 0), (a + q)/2, d0 + .02, 20.36, (.98, 1.2, 1.3), tone=tone(PALE), dirt=.3); box(a, q, d1 - .012, d1 + 1.0, TOP - .04, 20.62, tone=tone(PALE), bevel=.015); box(a - .06, q + .06, d1, d1 + 1.06, 20.62, 20.78, tone=tone(PALE), bevel=.025)
    for e, q in ((1, 1), (-1, 3)):
        with at(AX + e*x, 0, q): b.put(b.garland(1.2, .42, 1), -e*(d0 - .74), .02, 20.36, (.98, 1.2, 1.3), tone=tone(PALE), dirt=.3)
    k = 2.30
    for q in range(4):
        with at(AX, YT, q):
            sheet(rect(0, 2*k, 20.3, 26.2), [disc(0, 22.88, .70, 28)], k, STONE, .8); pier(-k - .06, -k + .50, k - .1, k + .06, 21.0, 26.1, tone(PALE), sides=(False, True), worn=0); pier(k - .50, k + .06, k - .1, k + .06, 21.0, 26.1, tone(PALE), sides=(True, False), worn=0)
            box(-2.0, 2.0, k - .3, k + .62, 20.38, 20.95, tone=tone(PALE), bevel=.02); box(-2.05, 2.05, k - .3, k + .67, 20.93, 21.04, tone=tone(PALE), bevel=.02); f = k + .30; sheet(rect(0, 3.2, 20.9, 24.1), [disc(0, 22.88, .70, 28)], f, STONE, .8); [quad([(e*1.6, k - .1, 20.9), (e*1.6, f, 20.9), (e*1.6, f, 24.1), (e*1.6, k - .1, 24.1)], (e, 0, 0), STONE) for e in (-1, 1)]
            carve.edge(disc(0, 22.88, .70, 28), [(0, -.34), (0, .03), (.05, .06), (.10, .06), (.13, .11), (.20, .11), (.24, .02)], f, tone=tone(PALE)); clock(0, 22.88, .70, f - .10)
            for e in (-1, 1):
                u = e*1.44; box(u - .30, u + .30, f - .1, f + .26, 21.02, 21.32, tone=tone(PALE)); pilaster(u, .44, f - .05, f + .18, 21.30, 23.98, .46, False); box(u - .32, u + .32, f - .5, f + .30, 23.97, 24.30, tone=tone(PALE)); box(u - .42, u + .42, f - .5, f + .42, 24.30, 24.40, tone=tone(PALE), bevel=.02); box(*sorted((e*1.0, e*2.12)), f - .5, f + .52, 24.40, 24.53, tone=tone(PALE), bevel=.02)
                P = [(e*(1.62 + .72*(1 - s)**1.2), 21.0 + 1.5*s) for s in np.linspace(0, 1, 7)]; carve.plate(carve.closed([*P, (e*1.5, 22.5), (e*1.5, 21.0)]), [], k + .02, k + .24, .02, tone=tone(PALE), back=True); m.rib(carve.curl((e*1.99, 21.23), .15, 0, 1.4, 14, e, .2), .05, k + .235, .035, tone=tone(PALE))
            P = gable(0, 2.05, 24.52, .92, k, .82); sheet([(2.05, 23.95), *P, (-2.05, 23.95)], [], f + .04, STONE, .8); b.put(b.garland(1.2, .42, 2), 0, f, 22.02, (1.35, 1.2, 1.0), tone=tone(PALE), dirt=.35); b.put(b.keystone('satyr'), 0, f + .06, 23.58, (.85, 1., .55), tone=tone(PALE), dirt=.3); b.put(b.arms(), 0, f + .14, 24.42, (.62, .95, .60), tone=tone(PALE), dirt=.35); [b.put(b.garland(1.0, .30, 1, ribbons=False), e*.95, f + .04, 24.76, (.80, .8, .7), tone=tone(PALE), dirt=.3) for e in (-1, 1)]
    with at(AX, YT):
        P = [(-k, k), (k, k), (k, -k), (-k, -k)]; moulding(P, [(.02, 26.06), (.08, 26.08), (.08, 26.20), (.12, 26.24), (.12, 26.50), (.50, 26.505), (.50, 26.56), (.58, 26.57), (.58, 26.70), (.70, 26.80), (.70, 26.86), (-1.2, 26.98)], True, wet=.4)
        for q in range(4):
            with at(0, 0, q): [b.put(b.modillion(.21, .22, .46), u, k + .115, 26.285, (1.1, .8, 1.), tone=tone(PALE), dirt=.3) for u in np.linspace(-k - .15, k + .15, 11)]
    lantern()

def clock(u, z, r, d):
    m.flat(disc(u, z, r + .012, 32), d, 'HeroPaint', np.array((.42, .60, .53)))
    for i in range(12): w = tau*i/12; g = (sin(w), cos(w)); m.rib([(u + g[0]*r*.74, z + g[1]*r*.74), (u + g[0]*r*.90, z + g[1]*r*.90)], .035 if i % 3 else .06, d, .008, 'HeroPaint', IRON)
    for w, l, t in ((np.radians(155), .46, .05), (np.radians(208), .72, .035)): m.rib([(u - sin(w)*r*.12, z - cos(w)*r*.12), (u + sin(w)*r*l, z + cos(w)*r*l)], t, d + .015, .012, 'HeroPaint', IRON)

def ngon(r, a=pi/8, n=8): return [(r/cos(pi/n)*cos(a + tau*i/n), r/cos(pi/n)*sin(a + tau*i/n)) for i in range(n)][::-1]            # r: to the middle of a side
def octa(rings, mat='HeroStone', t=STONE, uvh=None):
    """An eight-sided body, flat sides to the four walls. rings: (distance of a side from the middle, z)."""
    P = np.array([[(x, y, z) for x, y in ngon(r)] for r, z in rings]); Z = [z for _, z in rings]
    for i in range(8):
        j = (i + 1) % 8; run = np.r_[0, np.cumsum([hypot(rings[k + 1][0] - rings[k][0], rings[k + 1][1] - rings[k][1]) for k in range(len(rings) - 1)])]
        for k in range(len(rings) - 1): q = [P[k, i], P[k, j], P[k + 1, j], P[k + 1, i]]; g = np.cross(q[1] - q[0], q[3] - q[0]) if np.linalg.norm(q[1] - q[0]) > 1e-6 else np.cross(q[2] - q[3], q[3] - q[0]); mid = sum(q)/4; g = g/np.linalg.norm(g); o = np.array([mid[0], mid[1], 0]); g = g if (g@o > 1e-6 or (abs(g@o) <= 1e-6 and g[2] > 0)) else -g; w0, w1 = np.linalg.norm(q[1] - q[0])/2, np.linalg.norm(q[2] - q[3])/2; m.put(mat, q, [g]*4, [[0, 1, 2], [0, 2, 3]], np.array([(-w0, run[k]), (w0, run[k]), (w1, run[k + 1]), (-w1, run[k + 1])])/m.TILE + i*.37, t)

def lantern():
    with at(AX, YT):
        octa([(2.12, 26.90), (2.12, 27.34), (2.05, 27.40), (1.98, 27.42), (1.98, 27.86), (2.04, 27.90), (2.04, 27.98), (1.90, 28.06), (1.88, 28.12), (.4, 28.13)], t=PALE); R_ = 1.62
        for i in range(8):
            w = pi/8 + tau*i/8; u, d = 1.76*cos(w), 1.76*sin(w); column(u, d, 28.10, 31.30, .15, .42)
        octa([(.01, 31.255), (1.76, 31.27), (1.76, 31.48), (1.80, 31.52), (1.74, 31.54), (1.74, 31.80), (1.84, 31.84), (1.84, 31.98), (2.0, 32.0), (2.0, 32.12), (2.12, 32.24), (2.12, 32.32), (1.72, 32.42), (1.72, 32.62), (1.62, 32.68)], t=PALE)
        # sheet zinc dome with ribs and four round windows
        D = [(1.60, 32.66), (1.585, 33.05), (1.53, 33.5), (1.43, 33.9), (1.27, 34.25), (1.05, 34.58), (.82, 34.85), (.66, 35.06)]; octa(D, 'HeroRoof', ZINC)
        for i in range(8): w = pi/8 + tau*i/8; tube([(r/cos(pi/8)*cos(w), r/cos(pi/8)*sin(w), z) for r, z in D], .055, 6, mat='HeroZinc', tone=ZINC)
        octa([(.60, 34.98), (.82, 34.99), (.82, 35.10), (.72, 35.16), (.72, 35.42), (.80, 35.46), (.80, 35.54), (.2, 35.56)], 'HeroZinc', ZINC)
        for i in range(8): w = pi/8 + tau*i/8; turned(.60*cos(w), .60*sin(w), [(.065, 35.54), (.065, 35.62), (.045, 35.66), (.042, 36.16), (.07, 36.24), (.07, 36.30)], 8, False, mat='HeroZinc', tone=ZINC)
        turned(0, 0, [(.24, 35.5), (.24, 36.4)], 10, False, mat='HeroZinc', tone=ZINC*.35)
        octa([(.2, 36.27), (.62, 36.28), (.62, 36.40), (.76, 36.50), (.76, 36.60), (.56, 36.64), (.545, 36.92), (.47, 37.18), (.32, 37.38), (.12, 37.48), (.05, 37.52)], 'HeroZinc', ZINC); carve.balls([(0, 0, 37.60)], .085, 12, 'HeroZinc', tone=ZINC); turned(0, 0, [(.045, 37.5), (.04, 40.0), (.028, 42.6)], 8, False, mat='HeroPaint', tone=WHITE); carve.balls([(0, 0, 42.62)], .05, 8, 'HeroPaint', tone=lin('8a6a33'))
    for q in range(4):                                                                 # the arches between the columns: four straight sides, four slanting ones
        with at(AX, YT, q): bell_side(); eye(0, 1.80, 33.55, .30, .9, 'HeroZinc')
    m.here.append(m.here[-1]); o, u, d = m.here.pop()
    for q in range(4):
        w = pi/4 + q*pi/2; m.here.append((np.array([AX, YT, 0.]), np.array([cos(w), sin(w), 0]), np.array([sin(w), -cos(w), 0])))
        try: bell_side()
        finally: m.here.pop()
    flag()

def bell_side():
    r = 1.50; h = r*np.tan(pi/8); o = arch(0, .36, 28.62, 30.25, 14); sheet(rect(0, 2*h, 28.08, 31.30), [o], r, STONE, .9); q = r - .34; hq = q*np.tan(pi/8); sheet(rect(0, 2*hq, 28.08, 31.30), [o], q, STONE*.7, .9, back=True); reveal(o, r, .34, STONE*.8); carve.edge(o[2:], [(0, -.002), (0, .04), (.04, .05), (.12, .05), (.14, 0)], r, tone=PALE, shut=False, ends=True)
    for e in (-1, 1): box(*sorted((e*.34, e*.54)), r - .30, r + .05, 30.10, 30.26, tone=PALE)
    box(-.09, .09, r - .05, r + .10, 30.60, 30.90, tone=PALE)

def flag():
    """The flag of the state, waving to the right."""
    n, k = 28, 10; w, h = 2.3, 1.15; s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); y = .16*np.sin(s*7.5 + t*.8)*s**.6; V = np.stack([.05 + s*w, y, 42.45 - h*t - .22*s*s], -1); g = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); g /= np.linalg.norm(g, axis=-1, keepdims=True); col = [lin('0092bc'), lin('d8202c'), lin('3a8f3c')]
    with at(AX, YT):
        for side in (1, -1):
            for b_ in range(3):
                T = np.linspace(b_/3, (b_ + 1)/3, 5); Y = np.stack([np.stack([.05 + s[0]*w, .16*np.sin(s[0]*7.5 + q*.8)*s[0]**.6 + side*.006, 42.45 - h*q - .22*s[0]**2], -1) for q in T]); G = np.cross(np.gradient(Y, axis=1), np.gradient(Y, axis=0)); G = G/np.linalg.norm(G, axis=-1, keepdims=True); G = G*np.sign(G[..., 1:2])*side; m.put('HeroPaint', Y.reshape(-1, 3), G.reshape(-1, 3), m.grid_faces(n, 5), np.zeros((n*5, 2)), col[b_])


# --- roofs ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def slope(P, n, t=ZINC, mat='HeroRoof'): quad(P, n, t*(1 + dice.normal(0, .02)), mat, 1.6)

def eye(u, d, z, r, back=1.6, mat='HeroZinc'):
    """A round light in the roof: a moulded ring with ears that stands upright on the slope."""
    o = disc(u, z, r, 22); carve.edge(o, [(-.01, -.25), (0, .03), (.05, .06), (.12, .06), (.17, .02), (.19, -.06), (.19, -back)], d, mat, tone=ZINC*1.05); m.flat(disc(u, z, r + .01, 22), d - .18, 'HeroPaint', np.array((.035, .04, .045)))
    box(u - r*.42, u + r*.42, d - .3, d + .10, z + r + .10, z + r + .10 + r*.55, mat=mat, tone=ZINC, bevel=.03); box(u - r*.8, u + r*.8, d - .2, d + .10, z - r - .34*r - .12, z - r - .10, mat=mat, tone=ZINC, bevel=.03)
    for e in (-1, 1): box(*sorted((u + e*(r + .12), u + e*(r + .12 + r*.42))), d - .25, d + .05, z - r*.42, z + r*.42, mat=mat, tone=ZINC, bevel=.04)

def hat(x0, x1, d0, d1, z0, tx, td0, td1, z1, crest=True, hip=1.0):
    """A steep roof on four sides: foot x0..x1, d0 (back)..d1 (front); its top edge tx = (from, to), td0..td1; then a flat hipped lid."""
    a, q = tx; A = [(x0, d1, z0), (x1, d1, z0), (x1, d0, z0), (x0, d0, z0)]; B = [(a, td1, z1), (q, td1, z1), (q, td0, z1), (a, td0, z1)]
    for i, n in enumerate(((0, 1, .4), (1, 0, .4), (0, -1, .4), (-1, 0, .4))): j = (i + 1) % 4; slope([A[i], A[j], B[j], B[i]], n)
    for i in range(4): tube([A[i], B[i]], .07, 6, mat='HeroZinc', tone=ZINC)
    lid = [(a - .28, td1 + .28), (q + .28, td1 + .28), (q + .28, td0 - .28), (a - .28, td0 - .28)]; z = z1
    if crest: P = [(a, td1), (q, td1), (q, td0), (a, td0)]; moulding(P, [(-.05, z - .34), (.05, z - .32), (.05, z - .24), (.02, z - .22), (.02, z + .10), (.20, z + .12), (.20, z + .18), (.28, z + .26), (-.3, z + .30)], True, mat='HeroZinc', tint=ZINC/STONE); [crest_teeth(p, r_, z) for p, r_ in zip(P, P[1:] + P[:1])]; z += .27
    w = min((q - a)/2, (td1 - td0)/2)*.98; mid = (td0 + td1)/2; e = [(a + w, mid), (q - w, mid)] if (q - a) >= (td1 - td0) else [((a + q)/2, td0 + w), ((a + q)/2, td1 - w)]; zt = z + hip; C = [(*p, z) for p in lid]
    if (q - a) >= (td1 - td0): E0, E1 = (*e[0], zt), (*e[1], zt); F = [([C[0], C[1], E1, E0], (0, 1, 2)), ([C[1], C[2], E1, E1], (1, 0, 2)), ([C[2], C[3], E0, E1], (0, -1, 2)), ([C[3], C[0], E0, E0], (-1, 0, 2))]
    else: E0, E1 = (*e[0], zt), (*e[1], zt); F = [([C[0], C[1], E1, E1], (0, 1, 2)), ([C[1], C[2], E0, E1], (1, 0, 2)), ([C[2], C[3], E0, E0], (0, -1, 2)), ([C[3], C[0], E1, E0], (-1, 0, 2))]
    for P_, n in F: quad(P_, n, ZINC*.92, 'HeroZinc', 2.)

def crest_teeth(p, q, z):
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); t = (q - p)/l; n = np.array([-t[1], t[0]]); k = int(l/.42); s = (np.arange(k) + .5)*l/k; c = p + t*s[:, None] + n*.09; size = (.13, .15, .24) if abs(t[0]) > .5 else (.15, .13, .24); boxes(np.concatenate([c, np.full((k, 1), z - .02)], 1), size, mat='HeroZinc', tone=ZINC, bevel=0)

def roofs():
    with at(AX, Y0):
        # low roofs over everything, behind the parapets
        poly = [(x*1., d*1.) for x, d in COURT_]; rings = [carve.closed(poly)]; Q, F = carve.fill(rings); m.put('HeroZinc', np.concatenate([Q, np.full((len(Q), 1), 18.61)], 1), np.tile([0, 0, 1.], (len(Q), 1)), F, Q/m.TILE, ZINC*.8)
        # middle part
        hat(-M + .35, M - .35, -13.5, DM - .85, 20.18, (-8.95, 8.95), -11.3, DM - 2.35, 26.10, hip=.7); quad([(-M + .1, DM - .3, 20.17), (M - .1, DM - .3, 20.17), (M - .1, DM - 1.0, 20.19), (-M + .1, DM - 1.0, 20.19)], (0, 0, 1), GUTTER, 'HeroZinc'); [quad([(e*(M - .02), DM - .3, 20.17), (e*(M - .5), DM - .3, 20.17), (e*(M - .5), -13.5, 20.19), (e*(M - .02), -13.5, 20.19)], (0, 0, 1), GUTTER, 'HeroZinc') for e in (-1, 1)]
        for e in (-1, 1): quad([(e*(M - .35), -13.5, 18.55), (e*(M - .35), DM - .85, 18.55), (e*(M - .35), DM - .85, 20.19), (e*(M - .35), -13.5, 20.19)], (e, 0, 0), ZINC*.8, 'HeroZinc'); quad([(e*(M - .36), DM - .86, 18.55), (0, DM - .86, 18.55), (0, DM - .86, 20.19), (e*(M - .36), DM - .86, 20.19)], (0, 1, 0), ZINC*.8, 'HeroZinc')
        quad([(-M + .35, -13.5, 18.55), (M - .35, -13.5, 18.55), (M - .35, -13.5, 20.19), (-M + .35, -13.5, 20.19)], (0, -1, 0), ZINC*.8, 'HeroZinc')
        for e in (-1, 1): eye(e*7.35, DM - 1.45, 23.35, .42, 1.6)
        for e in (-1, 1):
            r = R if e > 0 else L; pv = r - (R - PV); f0, f1, zf, zt = -.95, -2.15, 20.35, 23.55; a, q = M - 1.2, pv + 2.2; n = 6; G = lambda x, d, z: (e*x, d, z)
            slope([G(a, f0, zf), G(q, f0, zf), G(q, f1, zt), G(a, f1, zt)], (0, 1, .4)); quad([G(a, f0 + .001, 18.55), G(q, f0 + .001, 18.55), G(q, f0 + .001, zf), G(a, f0 + .001, zf)], (0, 1, 0), ZINC*.8, 'HeroZinc')
            P = [(a - .012, f1), (q + .012, f1)] if e > 0 else [(-q - .012, f1), (-a + .012, f1)]; moulding(P, [(-.05, zt - .30), (.05, zt - .28), (.05, zt - .20), (.02, zt - .18), (.02, zt + .08), (.18, zt + .10), (.18, zt + .16), (.26, zt + .23), (-.3, zt + .27)], False, mat='HeroZinc', tint=ZINC/STONE); crest_teeth(*P, zt - .02)
            quad([G(a, f1 + .1, zt + .22), G(q, f1 + .1, zt + .22), G(q, -9.0, 25.0), G(a, -9.0, 25.0)], (0, .2, 1), ZINC*.92, 'HeroZinc', 2.); quad([G(a, -9.0, 25.0), G(q, -9.0, 25.0), G(q, -17.6, 18.55), G(a, -17.6, 18.55)], (0, -.7, 1), ZINC*.85, 'HeroZinc', 2.)
            quad([G(q, f1 + .1, zt + .22), G(q, -9.0, 25.0), G(q, -17.6, 18.55), G(q, f1 + .1, 18.55)], (e, 0, 0), ZINC*.8, 'HeroZinc', 2.); quad([G(a, f1 + .1, zt + .22), G(a, -9.0, 25.0), G(a, -17.6, 18.55), G(a, f1 + .1, 18.55)], (-e, 0, 0), ZINC*.8, 'HeroZinc', 2.)
            for x in (BAYS if e > 0 else BAYL)[:4]: 
                if x < pv - 1.2: eye(e*x, f0 - .50, 21.95, .34, 1.3)
            c = e*(r - (R - C1)); half = (R - PV)/2; x0, x1 = c - half + .55, c + half - .55; hat(x0, x1, -6.2, -.95, 20.35, (c - 1.95, c + 1.95), -4.75, -2.35, 25.05, hip=.45); quad([(x0, -.95, 18.55), (x1, -.95, 18.55), (x1, -.95, 20.36), (x0, -.95, 20.36)], (0, 1, 0), ZINC*.8, 'HeroZinc'); [quad([(x, -.95, 18.55), (x, -6.2, 18.55), (x, -6.2, 20.36), (x, -.95, 20.36)], (s, 0, 0), ZINC*.8, 'HeroZinc') for x, s in ((x0, -1), (x1, 1))]; quad([(x0, -6.2, 18.55), (x1, -6.2, 18.55), (x1, -6.2, 20.36), (x0, -6.2, 20.36)], (0, -1, 0), ZINC*.8, 'HeroZinc')
            # side parapet of the pavilion
            with at(e*r, 0, 1 if e > 0 else 3): parapet(*sorted((e*.05, e*6.6)), .01, 19.95)
            # long low roof over the side wing
            B = BR if e > 0 else BL; near, far, step = (22.7, 16.5, -29.7) if e > 0 else (-27.8, -20.1, -37.2); hip_roof(*sorted((near, e*(r + .30))), B - .30, -6.9, 18.62, 22.3); hip_roof(*sorted((far, e*(r - 2.6))), B - .28, step, 18.625, 22.0)

def hip_roof(x0, x1, d0, d1, z0, z1):
    c = (x0 + x1)/2; h = (x1 - x0)/2; A = [(x0, d1, z0), (x1, d1, z0), (x1, d0, z0), (x0, d0, z0)]; E1, E0 = (c, d1 - h*.8, z1), (c, d0 + h*.8, z1)
    for P, n in (([A[0], A[1], E1, E1], (0, 1, 2)), ([A[1], A[2], E0, E1], (1, 0, 2)), ([A[2], A[3], E0, E0], (0, -1, 2)), ([A[3], A[0], E1, E0], (-1, 0, 2))): quad(P, n, ZINC*.85*(1 + dice.normal(0, .02)), 'HeroZinc', 2.5)
    zu = z0 - .20; B = [(x, d, zu) for x, d, _ in A]; quad(B, (0, 0, -1), GUTTER*.8, 'HeroZinc')                                      # the edge and what one sees from below
    for i, n in enumerate(((0, 1, 0), (1, 0, 0), (0, -1, 0), (-1, 0, 0))): quad([B[i], B[(i + 1) % 4], A[(i + 1) % 4], A[i]], n, GUTTER, 'HeroZinc')


# --- sides, back, court -------------------------------------------------------------------------------------------------------------------------------------------------------
COURT_ = [(-L, 0), (R, 0), (R, BR), (16.8, BR), (16.8, -30.), (23., -30.), (23., -24.), (17.8, -24.), (17.8, -20.7), (12.9, -20.7), (12.9, -26.9), (-2.6, -26.9), (-2.6, -22.9), (-8.7, -22.9), (-8.7, -18.4), (-28.1, -18.4), (-28.1, -37.5), (-20.4, -37.5), (-20.4, BL), (-L, BL)]

def side(e):
    """The long sides: a pavilion like those of the front at both ends, simple windows between them."""
    r = R if e > 0 else L; B = BR if e > 0 else BL; s = e
    with at(e*r, 0, 1 if e > 0 else 3):
        U = lambda d: -s*d                                                               # d of the front frame -> along the wall
        for d0, d1, corner, k in ((0, -6.75, 0, 1), (B + 6.4, B, 1, 4)):
            a, q = sorted((U(d0), U(d1))); c = (a + q)/2; half = (q - a)/2; first = (U(d0 if corner == 0 else d1) < c); ends = ((2, 1) if first else (1, 2)) if corner == 0 else (1, 1); sg = 1 if U(d1) > U(d0) else -1; step(U(d1), sg, -.002 if corner else -.2); (step(U(d0), -sg) if corner else None); zt = RUST - (RUST - SILL)/7
            rustic(a, q, SILL, RUST, .08, [(c - .62, c + .62, SILL, zt)], ends=ends, length=.92); low_window(c, 1.24, .08); cellar(c, .262); zs = np.linspace(PED, ARCH, 20); w = 1.42
            bands(a, a + w, zs, .06, ends=(ends[0], 1)); bands(q - w, q, zs, .06, ends=(1, ends[1])); [pier(*sorted((x, x + g*.03)), -.1, .024, PED, ARCH, STONE*.9, worn=0) for x, g in ((a + w, -1), (q - w, 1))]
            fields([c], a + w, q - w, -.02, PED - .05, BAND + .05, 1.45); fields([c], a + w, q - w, -.02, F2 - .05, ARCH + .05, 1.10); fine_window(c, -.02, k, True); top_window(c, -.02)
        a, q = sorted((U(-6.75), U(B + 6.4))); n = round((q - a - 1.2)/3.52); xs = [a + .6 + (i + .5)*(q - a - 1.2)/n for i in range(n)]; d = -.12; zt = RUST - (RUST - SILL)/7
        rustic(a, q, SILL, RUST, d + .08, [(x - .62, x + .62, SILL, zt) for x in xs], length=.95, ends=(1, 1)); [low_window(x, 1.24, d + .08) for x in xs]; [cellar(x, d + .262) for x in xs]
        simple_windows(xs, a, q, d, ((PED + .10, 11.35), (F2 + .12, 16.35)), PED, ARCH + .12, True)

def simple_windows(xs, a, q, d, rows_, z0, z1, consoles=False, w=1.36):
    """Plain ashlar with framed windows."""
    ash(a, q, z0, z1, d, [(x - w/2, x + w/2, p, r) for x in xs for p, r in rows_])
    for x in xs:
        for j, (p, r) in enumerate(rows_):
            o = rect(x, w, p, r); reveal(o, d, .30, front=-.004); glass(x, w, p, r, d - .2, .66); m.around(o, [(.002, -.0045), (.002, .05), (.05, .07), (.15, .07), (.19, .10), (.21, -.012)], d, tone=tone(PALE)); box(x - w/2 - .32, x + w/2 + .32, d - .1, d + .18, p - .14, p + .012, tone=tone(PALE), bevel=.01)
            if consoles: [b.put(b.bracket(.34, .66, .46, False), x + e*(w/2 + .16), d, p - .56, (.55, .36, .66), tone=tone(PALE), dirt=.2) for e in (-1, 1)]; box(x - w/2 - .28, x + w/2 + .28, d - .02, d + .12, r + .16, r + .26, tone=tone(PALE), bevel=.015); (box(x - w/2 - .36, x + w/2 + .36, d - .02, d + .22, r + .26, r + .36, tone=tone(PALE), bevel=.02) if j == 0 else None)
            if dice.random() < .28: cooler(x + .25, d + .05, p + .01)

def back_and_court():
    """The backs of the wings and the walls round the court: plain stone, three rows of windows."""
    P = COURT_[2:]                                                                       # from the back corner on the right to the back corner on the left
    W = [(b_[0] - a_[0], b_[1] - a_[1]) for a_, b_ in zip(P[:-1], P[1:])]; turns = [1, *[0 if v[0]*w[1] - v[1]*w[0] < 0 else 1 for v, w in zip(W[:-1], W[1:])], 1]      # 0 where the house has an outer corner
    for i, ((x0, d0), (x1, d1)) in enumerate(zip(P[:-1], P[1:])):
        t = (np.sign(round(x1 - x0, 6)), np.sign(round(d1 - d0, 6))); turn = {(-1, 0): 2, (0, 1): 3, (1, 0): 0, (0, -1): 1}[t]            # walking with the house on the right hand
        with at(AX, Y0): 
            with at(x0, -d0, turn):
                l = abs(x1 - x0) + abs(d1 - d0); n = max(1 if l > 2.6 else 0, round((l - .8)/3.6)); xs = [.4 + (i + .5)*(l - .8)/n for i in range(n)]; end = P[:2] if 0 else None
                plain_wall(0, l, xs, (turns[i], turns[i + 1]))
    with at(AX, Y0): moulding(P, [(o*.8, z) for o, z in PLAINC], False, tint=.95); moulding(P, [(-.2, -3), (.16, -3), (.16, 2.9), (.05, 3.0), (-.02, 3.05)], False)

def plain_wall(a, q, xs, ends):
    ash(a, q, 2.95, 17.02, 0, [(x - .62, x + .62, p, r) for x in xs for p, r in ((3.6, 6.0), (8.8, 11.4), (13.9, 16.2))], ends=ends, high=.60, length=1.6)
    for x in xs:
        for p, r in ((3.6, 6.0), (8.8, 11.4), (13.9, 16.2)): o = rect(x, 1.24, p, r); reveal(o, 0, .26, front=-.004); glass(x, 1.24, p, r, -.17, .66); box(x - .75, x + .75, -.1, .10, p - .12, p + .012, tone=tone(PALE), bevel=0)


# --- all of it ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def long_lines():
    with at(AX, Y0):
        for e in (-1, 1):
            P = lines(e); moulding(P, FOOTP, False, wet=.3); moulding(P, LEDGEP, False, wet=.4); dentils(P, .055, 7.03, 7.27); r = R if e > 0 else L; pv = r - (R - PV); B = abs(BR if e > 0 else BL); o = lambda L_: [None if h is None else sorted(l - x for x in h) for h, l in L_] if e < 0 else [h for h, l in L_]
            # band between the floors: from the great window round the corner to the back
            Q = [(9.57, DM), *P[1:]] if e > 0 else [*P[:-1], (-9.57, DM)]; moulding(Q, BANDP, False, wet=.3); moulding([(PO - .1, DM), (4.83, DM)] if e > 0 else [(-4.83, DM), (-PO + .1, DM)], BANDP, False)
            S = [(PO - .4, DM), (M, DM), (M, W_), (pv, W_), (pv, 0), (r, 0), (r, -6.75)]; w = [x - M for x in (BAYS if e > 0 else BAYL)]; half = (R - PV)/2
            H = [([2.0, 4.0 - 1.2, 9.71 + .22 - PO + .4, M - .22 - PO + .4], M - PO + .4), ([.24, 1.30, 3.4], DM - W_), ([x + k*1.02 for x in w for k in (-1, 1)], pv - M), (None, .12), ([.20, 1.40, half - 1.07, half + 1.07, 2*half - 1.40, 2*half - .20], 2*half), ([.22, 1.30, 2.35, 4.40, 5.45, 6.5], 6.75)]; H[0] = ([1.10, 9.93 - PO + .4, M - .22 - PO + .4], M - PO + .4)
            if e > 0: cornice(S, o(H))
            else: cornice([(-u, d) for u, d in S][::-1], o(H)[::-1])
            T = P[6:]; moulding([(T[0][0] - .0, T[0][1]), *T[1:]] if e > 0 else P[:5], PLAINC, False, wet=.4)
        # porch
        P = [(-PO, DM - .3), (-PO, DP), (PO, DP), (PO, DM - .3)]; k = [z for _, z in LEDGEP].index(7.76); moulding(P, [(o, z + .003) for o, z in LEDGEP[:k]] + [(.12, FL - .006), (-.3, FL - .004)], False, wet=.4); dentils(P, .055, 7.03, 7.27); l = DP - DM + .3; cornice(P, [[l - .20, l - 1.35, .75], [.20, 1.35, 2*PO - 1.35, 2*PO - .20], [.20, 1.35, l - .75]], .006)
        s0, s1 = 35.45 + Y0 - 2.04, 35.45 + Y0 + 2.04                     # the foot of the upper floor stops at the openings: one walks out on the balconies
        for Q in ([(-PO, DM - .3), (-PO, s0)], [(-PO, s1), (-PO, DP), (-2.04, DP)], [(2.04, DP), (PO, DP), (PO, s1)], [(PO, s0), (PO, DM - .3)]): moulding(Q, [(-.1, FL - .03), (.12, FL - .02), *LEDGEP[k + 1:]], False, wet=.4)
    # rain pipes
    with at(AX, Y0):
        for e in (-1, 1): 
            r = R if e > 0 else L
            for u, d in ((M + .16, W_), (r - (R - PV) - .16, W_)): drain(e*u, d)
        for e, B in ((1, BR), (-1, BL)):
            with at(e*(R if e > 0 else L), 0, 1 if e > 0 else 3): [drain(-e*d, -.12) for d in (-7.0, B/2, B + 6.7)]

def drain(u, d):
    """A rain pipe that swings round the ledges."""
    P = [(u, d + 1.02, 18.42), (u, d + .98, 18.2), (u, d + .30, 17.05), (u, d + .20, 16.7), (u, d + .20, 14.1), (u, d + .29, 13.75), (u, d + .29, 12.55), (u, d + .20, 12.2), (u, d + .20, 9.0), (u, d + .26, 8.6), (u, d + .48, 7.7), (u, d + .48, 7.2), (u, d + .22, 6.7), (u, d + .22, 3.5), (u, d + .40, 3.05), (u, d + .42, .2)]; tube(P, .062, 8, tone=GUTTER)
    for z in (4.6, 5.8, 9.6, 11.2, 14.8, 16.2): turned(u, d + .20 + (.02 if z < 7 else 0), [(.075, z), (.075, z + .05)], 8, False, mat='HeroPaint', tone=GUTTER*.8)

def front():
    with at(AX, Y0):
        for e in (-1, 1): wing(e); pavilion(e); middle(e); flank_of_middle(e)

def build(parts=None):
    todo = dict(front=front, porch=porch, tower=tower, sides=lambda: with_axis(lambda: [side(1), side(-1)]), back=back_and_court, lines=long_lines, roofs=roofs)
    for k in parts or todo: todo[k]()

def with_axis(f):
    with at(AX, Y0): f()


def hull():
    hb = m.hull_box; X = lambda u: AX + u; Y = lambda d: Y0 - d; g = .30
    hb(X(-L - g), X(R + g), Y(g), Y(-17.), -3., 18.5); hb(X(16.8), X(R + g), Y(-17.), Y(BR), -3., 18.5); hb(X(-L - g), X(-20.4), Y(-17.), Y(BL), -3., 18.5); hb(X(-8.7), X(16.8), Y(-17.), Y(-22.), -3., 18.5)
    hb(X(-M - g), X(M + g), Y(DM + g), Y(0), -3., 20.2); hb(X(-L), X(-M), Y(-1.), Y(-16.), 18.5, 23.6); hb(X(M), X(R), Y(-1.), Y(-16.), 18.5, 23.6); hb(X(-9.6), X(9.6), Y(2.4), Y(-12.), 20.2, 26.2)
    b0, t = PO + .46, 1.65
    for e in (-1, 1): hb(X(min(e*b0, e*t)), X(max(e*b0, e*t)), Y(DP + .46), Y(DP - 1.78), -3., 4.6); hb(X(min(e*b0, e*(PO - .9))), X(max(e*b0, e*(PO - .9))), Y(35.45 - 1.6 + Y0), Y(DM), -3., 4.6)
    hb(X(-PO - .9), X(PO + .9), Y(DP + .9), Y(DM), 4.6, 20.6); hb(X(-2.9), X(2.9), -38.2, -32.4, 20.6, 27.); hb(X(-1.7), X(1.7), YT - 1.7, YT + 1.7, 27., 37.5)
    # cornices and balconies, out of reach of cars, so that the outer lines are those of the house
    hb(-40.46, 40.46, Y(.9), Y(-7.), 17.8, 18.5); hb(-40.46, X(-20.4), Y(-7.), 31.35, 17.8, 18.5); hb(X(16.8), 40.46, Y(-7.), 25.55, 17.8, 18.5); hb(X(-2.1), X(2.1), -40.18, -38., 6.1, 8.5); hb(X(-5.3), X(5.3), -37.5, -33.4, 6.1, 8.5)
