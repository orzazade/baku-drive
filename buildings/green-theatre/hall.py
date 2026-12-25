"""The Green Theatre in Baku: stage with tower, arches and lamp bridge, rows of green seats on the hill, white gallery above them."""
import numpy as np
from math import pi, tau, sin, cos, atan2, hypot
import mason as m, bodies as b, ring
from bodies import box, hexa, turned, bars, prism, upright, along, surface, quads
from curtain import lay, unit
from shape import *

dice = np.random.default_rng(1966)
b.SIZE.update(HeroStone=2.4, HeroStep=2.4, HeroWood=2.4, HeroLawn=2.0)
STONE = np.array([.66, .575, .445]); PAVE = np.array([.36, .345, .33]); GREY = np.array([.50, .47, .42]); WOOD = np.array([.67, .41, .215]); WHITE = np.array([.80, .80, .78]); LAWN = np.array([.085, .165, .035]); GREEN = np.array([.012, .205, .075])
SHADE = np.array([.015, .30, .235]); DARK = np.array([.03, .032, .034]); FROST = np.array([.52, .66, .64]); STEEL = np.array([.55, .56, .57]); NIGHT = np.array([.05, .075, .09])
S = STAGE

def arc(uc, r, spring, n=14): return [(uc + r*cos(pi*i/n), spring + r*sin(pi*i/n)) for i in range(n + 1)]

# --- rows ------------------------------------------------------------------------------------------------------------------------------------
def fan(f0, f1, prof, mat, tone, step=2., caps=True, tops=None):
    """A body with the section prof [(radius, height)] turned round the middle of the rows from f0 to f1. radius may be a function of the angle. tops: (material, tone) of level faces."""
    n = max(int(np.ceil(np.degrees(f1 - f0)/step)), 1); F = np.linspace(f0, f1, n + 1); G = np.stack([pt(r(F) if callable(r) else r, F, z) for r, z in prof], 1); k = len(prof); mid = pt(0., F)[:, None]
    for i in range(k):
        j = (i + 1) % k; dz = prof[j][1] - prof[i][1]; Q = np.stack([G[:-1, i], G[1:, i], G[1:, j], G[:-1, j]], 1); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1]))
        if abs(dz) < 1e-6:
            if prof[i][1] <= DEEP + 1e-6: continue
            up = 1. if (prof[j][0] if not callable(prof[j][0]) else 99) > (prof[i][0] if not callable(prof[i][0]) else 99) else -1.; g = np.where((g[:, 2:]*up) < 0, -g, g); mm, tt = tops if tops and up > 0 else (mat, tone)
        else:
            d = Q.mean(1) - pt(0., .5*(F[1:] + F[:-1]), 0.); w = (d[:, :2]*g[:, :2]).sum(1); s = -1. if dz > 0 else 1.; g = np.where((w*s < 0)[:, None], -g, g); mm, tt = mat, tone
        quads(Q, g, mm, tt)
    if caps:
        from mathutils.geometry import tessellate_polygon
        for V, w, f in ((G[0], -1., f0), (G[-1], 1., f1)):
            t = np.array([w*cos(f + AXIS), -w*sin(f + AXIS), 0.]); r = np.array([(q[0](f) if callable(q[0]) else q[0], q[1]) for q in prof], float); T = np.array(tessellate_polygon([[(*q, 0.) for q in r]])); c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])@t; T = np.where((c < 0)[:, None], T[:, ::-1], T)[np.abs(c) > 1e-9]
            N = np.tile(t, (k, 1)); lay(mat, V, N, T, b.place(V, N, mat), np.tile(np.asarray(tone, float), (k, 1)))

def rows():
    prof = [(R0, DEEP), (R0, .02)]
    for k in range(1, LOWER): r, z = tier(k); prof += [(r, prof[-1][1]), (r, z)]
    prof += [(RM, prof[-1][1]), (RM, ZM), (RU, ZM)]; z = ZM
    for j in range(UPPER):
        z = ZM + (j + 1)*RISE; prof += [(RU + j*PITCH, z), (RU + (j + 1)*PITCH, z)]
    prof += [(RL, DEEP)]; fan(*PHI, prof, 'HeroStep', GREY, tops=('HeroStep', GREY*1.04))
    fan(PHI[0], PHI[1], [(RL, DEEP), (RL, LAND), (lambda f: back(f) - .10, LAND), (lambda f: back(f) - .10, DEEP)], 'HeroStep', GREY, tops=('HeroStep', GREY*1.04))

def floor_of(k): return tier(k)[0], (.02 if k == 0 else (tier(k)[1] if k < LOWER else ZM + (k - LOWER + 1)*RISE))

def seats():
    """Folded green seats: frame, back, the seat turned up, arm rests."""
    at, turn = [], []
    for k in range(LOWER + UPPER):
        r, z = floor_of(k); rs = r + .56; gap = [(f, w + .06) for f, w in AISLES] + ([(PHI[0], SIDE + .08), (PHI[1], SIDE + .08)]); ends = sorted([(PHI[0] + (SIDE + .1)/rs), (PHI[1] - (SIDE + .1)/rs)] + [f + s*(w + .06)/rs for f, w in AISLES for s in (-1, 1)])
        for f0, f1 in zip(ends[::2], ends[1::2]):
            n = int((f1 - f0)*rs/.52); q = f0 + (f1 - f0)/2 + (np.arange(n) - (n - 1)/2)*.52/rs; at.append(pt(rs, q, z)); turn.append(-(q + AXIS))
    at, turn = np.concatenate(at), np.concatenate(turn); n = len(at); tone = GREEN*(1 + dice.normal(0, .05, n))[:, None]; dark = tone*.8
    def tilt(x0, x1, y0, z0, y1, z1, t, T, bow=0.):
        for a, c, e0, e1, sk in ((x0, x0*.45, bow, 0., (3,)), (x0*.45, x1*.45, 0., 0., (3, 5)), (x1*.45, x1, 0., bow, (5,))): slab(a, c, y0, z0, y1, z1, t, T, e0, e1, sk)
    def slab(x0, x1, y0, z0, y1, z1, t, T, e0, e1, sk):
        c, s = np.cos(turn), np.sin(turn); p = lambda x, y, z: np.stack([at[:, 0] + x*c - y*s, at[:, 1] + x*s + y*c, at[:, 2] + z], -1)
        hexa(np.stack([p(x0, y0 - e0, z0), p(x1, y0 - e1, z0), p(x1, y0 - e1 + t, z0), p(x0, y0 - e0 + t, z0), p(x0*.97, y1 - e0, z1), p(x1*.97, y1 - e1, z1), p(x1*.97, y1 - e1 + t, z1), p(x0*.97, y1 - e0 + t, z1)], 1), 'HeroPaint', T, sk)
    tilt(-.225, .225, .02, .40, .115, .84, .03, tone, .025); tilt(-.215, .215, -.085, .43, -.045, .80, .04, tone, .012)
    for x in (-.2525, ): turned(at, turn, x - .0175, x + .0175, -.10, .11, 0, .62, 'HeroPaint', dark, skip=(0,)); turned(at, turn, x - .026, x + .026, -.26, .10, .62, .655, 'HeroPaint', DARK*.8)
    turned(at, turn, -.235, .2345, .03, .07, .36, .40, 'HeroPaint', dark); return n

def stairs():
    """Half steps in the aisles and along both ends."""
    lanes = AISLES + [(PHI[0], None), (PHI[1], None)]
    for f, w in lanes:
        k = np.arange(LOWER + UPPER); r = np.array([floor_of(i)[0] for i in k]); z = np.array([floor_of(i)[1] for i in k]); on = np.ones(len(k), bool); on[LOWER] = True; r, z = r[1:], z[1:]
        r = np.r_[r, RL]; z = np.r_[z, LAND]
        if w: g = np.full(len(r), f); x0, x1 = -w, w
        else: s = 1 if f < 0 else -1; g = f + s*(SIDE/2 + .02)/r; x0, x1 = -SIDE/2, SIDE/2
        turned(pt(r, g, z), -(g + AXIS), x0, x1, -.42, .012, -RISE - .01, -RISE/2, 'HeroStep', GREY*1.12, skip=(0,))

def rail(P, high=.95, mat='HeroPaint', tone=WHITE, lines=(1., .55), every=1.5, r=.045):
    """A rail of tubes along the points P (n, 3)."""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(round(d[-1]/every)), 1); t = np.linspace(0, d[-1], n + 1); q = np.stack([np.interp(t, d, P[:, i]) for i in range(3)], 1)
    bars(q - [0, 0, .05], q + [0, 0, high - r/2], r, r, mat, tone)
    for i, l in enumerate(lines): h = [0, 0, high*l]; k = r if i == 0 else r*.7; e = unit(P[1:] - P[:-1])*k*.3; bars(P[:-1] + h - e, P[1:] + h + e, k*(1.15 if i == 0 else 1), k, mat, tone)

def glass_rails():
    """Frosted panes on steel posts before the first row and along the cross aisle."""
    for r, z in ((R0 - .10, .02), (RU + .06, ZM + RISE)):
        ends = sorted([PHI[0] + (SIDE + .15)/r, PHI[1] - (SIDE + .15)/r] + [f + s*(w + .10)/r for f, w in AISLES for s in (-1, 1)])
        for f0, f1 in zip(ends[::2], ends[1::2]):
            n = max(int(round((f1 - f0)*r/1.25)), 1); e = np.linspace(f0, f1, n + 1); g = .5*(e[1:] + e[:-1]); w = (f1 - f0)*r/n/2; rr = r*np.cos((f1 - f0)/n/2)
            turned(pt(rr, g, z), -(g + AXIS), -w + .035, w - .035, -.008, .008, .10, .98, 'HeroGlass', FROST); turned(pt(r, e, z), -(e + AXIS), -.022, .022, .012, .056, -.03, 1.0, 'HeroPaint', STEEL)

def side_rails():
    for f, s in ((PHI[0], -1), (PHI[1], 1)):
        r = np.array([R0 + .3, RM, RU - .1, RL + .1]); z = np.array([.1, ZM, ZM, LAND]); rail(pt(r, f - s*.10/r, z), high=1.0, lines=(1., .68, .36))

# --- land inside the plot --------------------------------------------------------------------------------------------------------------------
def cone(r, f):
    """Height of the ground beside the rows: it climbs with them and runs out behind the stage."""
    a = np.abs((np.degrees(np.asarray(f, float)) + np.degrees(AXIS) + 180) % 360 - 180); k = np.clip((150. - a)/60., 0, 1); k = k*k*(3 - 2*k); return .045 + np.minimum(.36*np.maximum(r - R0 - .3, 0)*k, LAND - .35)

def wall_top(x, y):
    """Top of the walls along the plot: falling from the arches, then always a little above the lawn inside."""
    d = np.stack([x, y], -1) - SC; r = np.hypot(*d.T); return np.maximum(np.interp(y, [-35., -20., -5.], [5.2, 3.6, 2.9]), cone(r, np.arctan2(d[:, 0], d[:, 1]) - AXIS) + .40)
def land():
    F = np.radians(np.arange(PHI[1]*180/pi, 360 + PHI[0]*180/pi + 1e-6, 2.)); F = np.unique(np.r_[F, 2*pi + PHI[0]]); E = np.minimum(edge(F), back(F)) - .12
    t = np.r_[np.linspace(0, 1, 7)[:-1]*0]; a = np.linspace(2., R0, 8); G = np.stack([pt(np.minimum(r, E), F, .045) for r in a], 0); surface(G, 'HeroStep', PAVE)
    q = np.linspace(0, 1, 15)[:, None]; r = R0 + q*np.maximum(E - R0, .01)[None]; G = pt(r, F[None], cone(r, F[None])); surface(G, 'HeroLawn', LAWN)
    prism([(-9.0, -3.1), (-12.4, -2.4), (-14.6, -6.), (-14.6, -15.8), (-9.0, -15.8)], -.5, .075, 'HeroStep', GREY, top=('HeroLawn', LAWN))      # lawn between stage and lattice foot
    F = np.linspace(*PHI, 53); surface(np.stack([pt(r, F, .045) for r in (2., 8., 13., R0 + .02)], 0), 'HeroStep', PAVE)

def plot_walls():
    for A, B in (EDGE_L, EDGE_R):
        s = np.linspace(0, 1, 25)[:, None]; L = A + (B - A)*s; w = unit(B - A); n = np.array([-w[1], w[0]]); n = n if n@(np.array([2., -5.]) - A) > 0 else -n; top = wall_top(L[:, 0], L[:, 1])
        for i in range(24):
            p, q = L[i], L[i + 1]; e = w*.0; c = [p + e, q + e, q + e + n*.42, p + e + n*.42]; hexa([[(*v, DEEP) for v in c] + [(*v, z) for v, z in zip(c, (top[i], top[i + 1], top[i + 1], top[i]))]], 'HeroStone', STONE, skip=(0,))
        P = np.column_stack([L - w*0, top]); side = 1 if np.array([-w[1], w[0]])@n > 0 else -1; along(P, [(side*-.08, -.02), (side*.50, -.02), (side*.50, .10), (side*-.08, .10)], 'HeroStone', STONE*1.18, past=.04)

# --- stage -----------------------------------------------------------------------------------------------------------------------------------
def stage_line():
    x, y, r = FRONT; a0 = np.arccos((STAGE_L - x)/r); a1 = np.arccos((STAGE_R - x)/r); a = np.linspace(a0, a1, 41); return np.column_stack([x + r*np.cos(a), y + r*np.sin(a)])
def stage():
    L = stage_line(); back_ = np.vstack([[STAGE_R, -16.], WING_R[::-1, :2], WING_L[:7, :2], [16.9, -16.], [STAGE_L, -13.]]); P = np.vstack([L, back_]); prism(P, DEEP, S, 'HeroStone', STONE*.80, top=('HeroWood', WOOD))
    q = np.vstack([L, [[STAGE_R, -15.9]]]); along(np.column_stack([q[::-1], np.full(len(q), S)]), [(-.06, -.30), (.10, -.30), (.10, .004), (-.06, .004)], 'HeroWood', WOOD*np.array([1.05, .92, .75]))
    along(np.column_stack([L[::-1], np.full(len(L), 0.)]), [(-.95, -.5), (.02, -.5), (.02, .16), (-.95, .16)], 'HeroStep', GREY*.8)
    for x0 in (4.75, -3.55):                                                       # two flights in front
        x, y, r = FRONT; a = np.arccos((x0 - x)/r); d = np.array([cos(a), sin(a)]); t = a - pi/2
        for k in range(4): h = S - .15*(k + 1); p = np.array([x, y]) + d*(r + .061 + .30*k); turned([[*p, 0.]], t, -.68, .68, 0, .30, -.4, h, 'HeroStep', GREY*1.05, skip=(0,))
        for s in (-1, 1): u = np.array([-d[1], d[0]])*s*.62; p0, p1 = np.array([x, y]) + d*(r - .25) + u, np.array([x, y]) + d*(r + 1.05) + u; rail([[*p0, S], [*p1, .15]], high=.95, lines=(1.,), every=1.3)

def arches():
    """The wall behind the stage: an outline with notches for the arches, ribs before it, a cap on each step."""
    side_ = lambda s: [(s*x, r, top) for x, r, top in ARCH[1:]]; A = sorted(side_(-1) + [ARCH[0]] + side_(1)); U = [(-10.9, DEEP)]
    for u, r, top in A: U += [(u - r, DEEP)] + arc(u, r, S + top - r)[::-1] + [(u + r, DEEP)]
    U += [(10.9, DEEP)]
    for (x, z), (x1, z1) in zip(TIER[::-1], TIER[-2::-1] + [(-TIER[0][0], TIER[0][1])]): U += [(x, S + z), (x1, S + z)]
    for (x, z), (x1, z1) in zip(TIER[1:], TIER[:-1]): U += [(-x1, S + z), (-x, S + z)]
    U = [q for i, q in enumerate(U) if i == 0 or hypot(q[0] - U[i - 1][0], q[1] - U[i - 1][1]) > 1e-6]; upright([(-u, z) for u, z in U], (XC, YW), pi, 0., THICK, 'HeroStone', STONE) if False else None
    upright(U, (XC, YW), pi, 0., THICK, 'HeroStone', STONE, inner=STONE*.95)
    # frames round the arches, ribs between them, caps
    P = lambda u, d, z: (XC - u, YW + d, z)                                        # d: towards the stage
    for u, r, top in A:
        w = .10 if r < .9 else .14; O = arc(u, r + w, S + top - r); I = arc(u, r + .004, S + top - r); n = len(O)
        C = [[P(*o0, 0) for o0 in ()] for _ in ()]; C = []
        for i in range(n - 1):
            (a, z0), (c, z1), (e, z2), (g, z3) = I[i], O[i], O[i + 1], I[i + 1]; C.append([P(a, -.02, z0), P(c, -.02, z1), P(c, .035, z1), P(a, .035, z0), P(g, -.02, z3), P(e, -.02, z2), P(e, .035, z2), P(g, .035, z3)])
        hexa(C, 'HeroStone', STONE*1.05); box([XC - u - r - w, XC - u + r + .004], [XC - u - r - .004, XC - u + r + w], YW - .02, YW + .035, S - .05, S + top - r, 'HeroStone', STONE*1.05, skip=(0,))
    R = []; free = [(0., 0.)]; zt = lambda u: next(z for x, z in TIER if abs(u) <= x + 1e-6)
    for (u0, r0, _), (u1, r1, _) in zip(A[:-1], A[1:]):
        a, c = u0 + r0 + (.24 if r0 > .9 else .16) + .10, u1 - r1 - (.24 if r1 > .9 else .16) - .10; n = max(int(round((c - a + .14)/.44)), 1); p = (c - a + .14)/n; R += [(a + p*i, a + p*i + p - .14) for i in range(n)]
    e = ARCH[-1][0] + ARCH[-1][1] + .26; n = 3; p = (10.86 - e)/n; q = [(e + p*i, e + p*i + p - .14) for i in range(n)]; R += q + [(-y, -x) for x, y in q]
    for a, c in R:
        cuts = [x for t, _ in TIER for x in (t, -t) if a + .02 < x < c - .02]; 
        for lo, hi in zip([a] + cuts, cuts + [c]): e0, e1 = (.008 if lo in cuts and lo < 0 else 0), (.008 if hi in cuts and hi > 0 else 0); box(XC - hi + e1, XC - lo - e0, YW - .02, YW + .17, S - .05, S + zt(.5*(lo + hi)) - .30, 'HeroStone', STONE*1.03, skip=(0,))
    x0 = -TIER[0][0]
    for i, (x, z) in enumerate(TIER):
        spans = [(-x, x)] if i == 0 else [(-x, -TIER[i - 1][0]), (TIER[i - 1][0], x)]
        for a, c in spans: g0 = .12 if (i == 0 or a < 0) else -.004; g1 = .12 if (i == 0 or a > 0) else -.004; box(XC - c - g1, XC - a + g0, YW - THICK - .12, YW + .24, S + z - .02, S + z + .14, 'HeroStone', STONE*1.2)
    # what stands behind the arches: a yard with a banded wall and a stair
    box(-8.6, 12.7, -39.2, -38.6, DEEP, S + 3.6, 'HeroStep', GREY*.72, skip=(0,)); box(-8.7, 12.8, YW - 4.3, YW - THICK - .02, DEEP, S - .02, 'HeroStep', PAVE, skip=(0,))
    for z in (.8, 1.6, 2.4, 3.2): box(-8.5, 12.6, -38.7, -38.42, S + z, S + z + .12, 'HeroStep', GREY*.95)
    box(-6.1, -4.9, -38.7, -38.55, S - .03, S + 2.1, 'HeroDark', DARK, skip=(0,))

def wings():
    """The ribbed walls that run from the arches round the stage."""
    for W, ribs, side in ((WING_R, 1e9, 1), (WING_L, 99, -1)):
        P = W[:, :2]; top = S*0 + W[:, 2] + (0 if side else 0); n = len(P); d = np.gradient(P, axis=0); d = unit(d); o = np.column_stack([d[:, 1], -d[:, 0]])*side; Q = P - o*.55
        for i in range(n - 1):
            c = [P[i], P[i + 1], Q[i + 1], Q[i]]; z = [top[i], top[i + 1], top[i + 1], top[i]]; hexa([[(*v, DEEP) for v in c] + [(*v, h) for v, h in zip(c, z)]], 'HeroStone', STONE, skip=(0,))
        along(np.column_stack([P, top]), [(s*side, h) for s, h in ((-.10, -.02), (.63, -.02), (.63, .12), (-.10, .12))] if side < 0 else [(s, h) for s, h in ((-.10, -.02), (.63, -.02), (.63, .12), (-.10, .12))], 'HeroStone', STONE*1.2, past=.04)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; far = s[-1] - .3 if side > 0 else 7.5; t = np.arange(.45, far, .62)
        x, y, z = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1]), np.interp(t, s, top); g = np.arctan2(np.interp(t, s, o[:, 0]), -np.interp(t, s, o[:, 1])); foot = S - .05 if side > 0 else S - .05
        turned(np.column_stack([x, y, 0*z]), g, -.17, .17, -.17, .06, foot, z - .18, 'HeroStone', STONE*1.03, skip=(0,))

# --- the tower -------------------------------------------------------------------------------------------------------------------------------
def tower():
    x0, x1, y0, y1, top = TOWER; g = .35; box(x0 + g, x1, y0, y1 - .30, DEEP, top, 'HeroStone', STONE, skip=(0,))
    # face to the rows: a thin plate with tall panels, a deeper one with round-headed niches
    w = x1 - x0; N = [x1 - v for v in (14.93, 13.17, 11.35)]; at = (x1, y1)                       # u runs from the far corner to the stage
    low, mid_, spring, r = S + 1.5, S + 5.64, S + 7.34, .28
    def plate(z0, z1, cuts, d0, d1): U = [(0., z0)] + [q for u, h, zs in cuts for q in [(u - h, z0)] + arc(u, h, zs)[::-1] + [(u + h, z0)]] + [(w - .001, z0), (w - .001, z1), (0., z1)]; upright(U, at, pi, d0, d1, 'HeroStone', STONE)
    C = [(u, r, spring) for u in N]; W = [(u, r + .10, spring) for u in N]
    box(x0 + .001, x1, y1 - .07, y1, DEEP, low, 'HeroStone', STONE, skip=(0,)); box(x0 + .001, x1, y1 - .302, y1 - .07, DEEP, mid_, 'HeroStone', STONE*.97, skip=(0,)); plate(low, top, W, 0., .07); plate(mid_, top, C, .07, .302)
    for u in N:                                                                   # the ledge that climbs over each niche
        O = arc(u, r + .24, spring); I = arc(u, r + .12, spring); X = lambda u, z, d: (x1 - u, y1 + d, z); hexa([[X(*I[i], -.01), X(*O[i], -.01), X(*O[i], .06), X(*I[i], .06), X(*I[i + 1], -.01), X(*O[i + 1], -.01), X(*O[i + 1], .06), X(*I[i + 1], .06)] for i in range(len(O) - 1)], 'HeroStone', STONE*1.1)
    e = [0.] + [v for u in N for v in (u - r - .24, u + r + .24)] + [w]
    for a, c in zip(e[::2], e[1::2]): box(x1 - c, x1 - a, y1 - .01, y1 + .06, spring - .07, spring + .05, 'HeroStone', STONE*1.1)
    # side to the stage: two piers, dark slits in the first
    box(x0, x0 + g + .01, y0 + .004, -11.40, DEEP, top, 'HeroStone', STONE*1.02, skip=(0,)); box(x0 + .06, x0 + g + .01, -11.41, -10.59, S + 8.55, top, 'HeroStone', STONE); box(x0 + .06, x0 + g + .01, -8.16, -7.09, S + 8.55, top, 'HeroStone', STONE)
    a, c = -10.60, -8.15; u = lambda y: y - a; slit = [(S + .95, S + 2.75), (S + 3.95, S + 5.75), (S + 7.0, S + 8.70)]; z = DEEP
    for i, (z0, z1) in enumerate(slit):
        end = slit[i + 1][0] if i < 2 else top; h = .17; v = c - a; mid = 1.30
        box(x0, x0 + g + .01, a, c, z, z0, 'HeroStone', STONE*1.03, skip=(0,)) if i == 0 else None
        U = [(0., z0), (mid - h, z0)] + arc(mid, h, z1 - h, 8)[::-1] + [(mid + h, z0), (v, z0), (v, end), (0., end)]; upright(U, (x0, c), -pi/2, 0., g + .01, 'HeroStone', STONE*1.03, inner=STONE*.8)
        O, I = arc(mid, h + .16, z1 - h, 10), arc(mid, h + .06, z1 - h, 10); X = lambda q, zz, d: (x0 - d, c - q, zz); hexa([[X(*I[k], -.01), X(*O[k], -.01), X(*O[k], .06), X(*I[k], .06), X(*I[k + 1], -.01), X(*O[k + 1], -.01), X(*O[k + 1], .06), X(*I[k + 1], .06)] for k in range(10)], 'HeroStone', STONE*1.12)
        box(x0 + g - .03, x0 + g + .005, c - mid - h - .01, c - mid + h + .01, z0 - .01, z1 + .02, 'HeroDark', DARK)
        box(x0 - .06, x0 + .01, [c - v + .006, c - mid + h + .16], [c - mid - h - .16, c - .006], z1 - h - .10, z1 - h + .02, 'HeroStone', STONE*1.12)
    box(x0 - .03, x1 + .08, y0 - .08, y1 + .08, top - .01, top + .12, 'HeroStone', STONE*1.15)

# --- the bridge of lamps and its lattice foot ------------------------------------------------------------------------------------------------
def bridge():
    P, Q, big = [], [], []; n = 22; T = WHITE*.97
    def go(a, c, w): P.append(a); Q.append(c); big.append(w)
    X = np.linspace(LEFT, LEG, n + 1); mid = lambda i: .5*(X[i] + X[i + 1])
    for k, y in enumerate(FRAMES):
        z0, z1 = CHORD + .09, TOP; go((LEFT + .05, y, z0), (RIGHT, y, z0), .13); go((LEFT_TOP, y, z1), (CORNER, y, z1), .10); go((LEFT_TOP, y, z1), (LEFT, y, z0), .08)
        t = [LEFT_TOP - .02] + [mid(i) for i in range(n)]
        for i in range(n): go((X[i], y, z0), (mid(i), y, z1), .07); go((mid(i), y, z1), (X[i + 1], y, z0), .07)
        go((LEG, y, z0), (CORNER, y, z1), .08); go((LEG, y, z0), (LEG, y, z1), .08)
        # the foot: an upright leg, a slanting one that goes on to the corner, lattice between
        zf = PLINTH[4] - .03; f = lambda z: np.interp(z, [zf, z0], [FOOT, LEG]); s = lambda z: np.interp(z, [zf, z0], [FOOT - .42, RIGHT + .02]); go((FOOT, y, zf), (LEG, y, z0), .16); go((FOOT - .42, y, zf), (RIGHT + .02, y, z0), .10); go((RIGHT + .02, y, z0), (CORNER, y, z1), .10); H = np.linspace(zf + .35, z0 - .1, 9)
        for i, h in enumerate(H[:-1]): go((f(h), y, h), (s(h), y, h), .06); go(*(((f(h), y, h), (s(H[i + 1]), y, H[i + 1])) if i % 2 else ((s(h), y, h), (f(H[i + 1]), y, H[i + 1]))), .05)
        box(FOOT - .62, FOOT + .20, y - .22, y + .22, zf + .02, zf + .07, 'HeroPaint', STEEL*.8)
    for y0, y1 in zip(FRAMES[:-1], FRAMES[1:]):
        for i in range(0, n + 1, 1): go((X[i], y0, CHORD + .09), (X[i], y1, CHORD + .09), .05)
        for i in range(0, n, 2): go((mid(i), y0, TOP), (mid(i), y1, TOP), .05); go((mid(i), y0, TOP), (mid(i + 1), y1, TOP), .045)
        for x, z in ((RIGHT, CHORD + .09), (CORNER, TOP), (LEFT_TOP, TOP)): go((x, y0, z), (x, y1, z), .07)
        zf = PLINTH[4] - .03; H = np.linspace(zf + .35, CHORD - .01, 9)
        for i in (1, 3, 5, 7):
            x = np.interp(H[i], [zf, CHORD + .09], [FOOT, LEG]); xs = np.interp(H[i], [zf, CHORD + .09], [FOOT - .42, RIGHT + .02]); go((x, y0, H[i]), (x, y1, H[i]), .05); go((xs, y0, H[i]), (xs, y1, H[i]), .05)
    P, Q, big = np.array(P), np.array(Q), np.array(big); bars(P, Q, big[:, None], big[:, None], 'HeroPaint', T)
    # box lattices across the beam, over both ends, that carry the hoists
    for x in (-7.9, -9.8, 13.3, 14.9):
        a, c = -5.6, -15.9; h = .92; w = .46; z = TOP + .10; Y = np.linspace(a, c, 12); L = []
        for sx in (-w, w):
            for zz in (z, z + h): L.append(((x + sx, a, zz), (x + sx, c, zz)))
            for i in range(12): L.append(((x + sx, Y[i], z), (x + sx, Y[i], z + h)))
            for i in range(11): L.append(((x + sx, Y[i], z), (x + sx, Y[i + 1], z + h)))
        for i in range(12): L += [((x - w, Y[i], z), (x + w, Y[i], z)), ((x - w, Y[i], z + h), (x + w, Y[i], z + h))]
        L += [((x - w, Y[i], z), (x + w, Y[i], z + h)) for i in (0, 11)]; bars([q[0] for q in L], [q[1] for q in L], .05, .05, 'HeroPaint', WHITE*.9)
    x0, x1, y0, y1, z = PLINTH; box(x0, x1, y0, y1, DEEP, z, 'HeroStone', STONE*.95, skip=(0,)); box(x0 - .06, x1 + .06, y0 - .06, y1 + .06, z - .10, z + .001, 'HeroStone', STONE*1.15)

# --- the gallery -----------------------------------------------------------------------------------------------------------------------------
def gallery():
    """Two storeys of posts round the top of the rows, a terrace with a green sunshade on them."""
    n = 17; a0, a1 = GA; d1, d2 = LAND + 2.95, LAND + 6.05; deep = 3.4; Rb, Rf = GR, GR - deep; A = np.linspace(a0, a1, n + 1); p = lambda r, a, z=0.: np.stack(np.broadcast_arrays(GC[0] + r*np.sin(a), GC[1] + r*np.cos(a), z), -1).astype(float); fine = np.linspace(a0, a1, 4*n + 1)
    def band(r0, r1, z0, z1, mat, tone, F=fine, top=None):
        I, O = p(r0, F), p(r1, F); c = np.stack([O[:-1], O[1:], I[1:], I[:-1]], 1); C = np.concatenate([np.concatenate([c[..., :2], np.full((len(c), 4, 1), z)], -1) for z in (z0, z1)], 1); k = len(c)
        for i, s in ((0, True), (k - 1, True)): pass
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)]; Q = C[:, f]; mid = C.mean(1)[:, None]; g = unit(np.cross(Q[:, :, 2] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 1])); g = np.where(((Q.mean(2) - mid)*g).sum(-1, keepdims=True) < 0, -g, g); quads(Q.reshape(-1, 4, 3), g.reshape(-1, 3), mat, tone)
        for i, f, s in ((0, (3, 0, 4, 7), -1), (k - 1, (1, 2, 6, 5), 1)): q = C[i][list(f)]; w = unit(np.cross(q[2] - q[0], q[3] - q[1])); m_ = C[i].mean(0); w = w if (q.mean(0) - m_)@w > 0 else -w; quads(q[None], w[None], mat, tone)
    band(Rb - .28, Rb + .05, DEEP, LAND - .3, 'HeroStone', STONE); band(Rb - .28, Rb, LAND - .301, d2 - .34, 'HeroPaint', WHITE*.96)                                                                         # the wall to the street
    for z in (d1, d2): band(Rf - .06, Rb + .06, z - .34, z, 'HeroPaint', WHITE)
    for z in (d1, d2): band(Rf - .16, Rf + .16, z - .62, z + .004, 'HeroPaint', WHITE)
    band(Rf + .5, Rb - .3, LAND - .2, LAND + .02, 'HeroStep', GREY)
    t = -A; q = p(Rf + .14, A)
    for z0, z1 in ((LAND - .3, d1 - .60), (d1 - .01, d2 - .60)): turned(q + [0, 0, 0], t, -.19, .19, -.19, .19, z0, z1, 'HeroPaint', WHITE, skip=(0,)); turned(p(Rf + 1.75, A), t, -.15, .15, -.15, .15, z0, z1 + .28, 'HeroPaint', WHITE*.95, skip=(0,))
    mids = .5*(A[1:] + A[:-1]); half = Rf*(A[1] - A[0])/2; solid = range(7, 10)
    for i, a in enumerate(mids):
        w = half - .20
        if i in solid:                                                             # the three closed bays in the middle, with dark windows
            for (z0, z1) in ((d1, d2 - .6),):
                at = p(Rf + .10, a); y0, y1 = z0 + .75, z0 + 2.05; ww = 1.05
                turned([at], -a, -w - .02, w + .02, -.06, .10, z0 - .01, y0, 'HeroPaint', WHITE); turned([at], -a, -w - .02, w + .02, -.06, .10, y1, z1 + .02, 'HeroPaint', WHITE)
                for s in (-1, 1): turned([at], -a, *sorted((s*ww, s*(w + .02))), -.06, .10, y0 - .001, y1 + .001, 'HeroPaint', WHITE)
                turned([at], -a, -ww - .01, ww + .01, .04, .07, y0 - .01, y1 + .01, 'HeroGlass', NIGHT); turned([at], -a, [-.03], [.03], -.01, .05, y0, y1, 'HeroPaint', WHITE*.9)
        else:
            at = p(Rf + .06, a); turned([at], -a, -w, w, -.01, .01, d1 + .10, d1 + 1.0, 'HeroGlass', FROST); turned([at], -a, -w - .02, w + .02, -.03, .03, d1 + 1.0, d1 + 1.05, 'HeroPaint', STEEL)
        at = p(Rb - .30, a)                                                        # doors and windows in the wall behind
        for z in (LAND, d1): turned([at], -a, -1.0, 1.0, -.03, .02, z + .01, z + 2.25, 'HeroGlass', NIGHT); turned([at], -a, [-1.08, 1.0, -1.08, -.03], [-1.0, 1.08, 1.08, .03], -.06, .01, [z, z, z + 2.25, z], [z + 2.25, z + 2.25, z + 2.33, z + 2.25], 'HeroPaint', STEEL*.9)
        if i in (3, 8, 13):
            at = p(Rb, a); turned([at], -a, -1.0, 1.0, -.02, .03, LAND - .28, LAND + 2.3, 'HeroGlass', NIGHT); turned([at], -a, [-1.12, 1., -1.12, -.04], [-1., 1.12, 1.12, .04], -.01, .08, [LAND - .29]*2 + [LAND + 2.3, LAND - .29], [LAND + 2.3, LAND + 2.3, LAND + 2.42, LAND + 2.3], 'HeroPaint', STEEL*.9); turned([at], -a, -1.5, 1.5, -.02, 1.3, LAND + 2.6, LAND + 2.72, 'HeroPaint', WHITE)
        if True:                                                                   # and to the street
            at = p(Rb, a); turned([at], -a, -.9, .9, -.02, .03, d1 + .9, d1 + 2.2, 'HeroGlass', NIGHT); turned([at], -a, [-1., .9, -1., -1., -.03], [-.9, 1., 1., 1., .03], -.01, .07, [d1 + .8, d1 + .8, d1 + .8, d1 + 2.2, d1 + .9], [d1 + 2.3, d1 + 2.3, d1 + .9, d1 + 2.3, d1 + 2.2], 'HeroPaint', WHITE*.9)
    # terrace: rail at the front, at the back and round the ends
    F = np.linspace(a0 + .002, a1 - .002, 2*n + 1); H = 1.08
    for r in (Rf + .02, Rb - .12):
        L = p(r, F, d2); rail(L, high=H, lines=(1., .76, .52, .28), every=1.35, r=.042)
    for a in (a0 + .002, a1 - .002): rail(p(np.linspace(Rf + .02, Rb - .12, 3), a, d2), high=H, lines=(1., .76, .52, .28), every=1.1, r=.042)
    # the sunshade: over all bays but the last two at each end
    U = np.linspace(A[2], A[-3], 4*(n - 4) + 1); z0, z1 = d2 + 2.25, d2 + 2.75; I, O = p(Rf - .10, U, z0), p(Rf + 2.7, U, z1); C = np.stack([I[:-1], I[1:], O[1:], O[:-1]], 1); T = SHADE*(1 + .06*np.sin(np.arange(len(C))*2.4))[:, None]; up = np.array([0, 0, .04])
    k = np.concatenate([C, C + up], 1); f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)]; Q = k[:, f]; mid = k.mean(1)[:, None]; g = unit(np.cross(Q[:, :, 2] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 1])); g = np.where(((Q.mean(2) - mid)*g).sum(-1, keepdims=True) < 0, -g, g); quads(Q.reshape(-1, 4, 3), g.reshape(-1, 3), 'HeroPaint', np.repeat(T, 4, 0))
    for i, f, s in ((0, (3, 0, 4, 7), -1), (len(k) - 1, (1, 2, 6, 5), 1)): q = k[i][list(f)]; w = unit(np.cross(q[2] - q[0], q[3] - q[1])); w = w if (q.mean(0) - k[i].mean(0))@w > 0 else -w; quads(q[None], w[None], 'HeroPaint', T[:1])
    band(Rf - .13, Rf - .09, z0 - .42, z0 + .035, 'HeroPaint', SHADE, F=U); B = A[2:-2]; bars(p(Rf - .02, B, d2 - .02), p(Rf - .02, B, z0 + .01), .06, .06, 'HeroPaint', WHITE*.9); bars(p(Rf + 2.6, B, d2 - .02), p(Rf + 2.6, B, z1 - .0), .06, .06, 'HeroPaint', WHITE*.9)

# --- hull for cars ---------------------------------------------------------------------------------------------------------------------------
def hull():
    x0, x1, y0, y1, top = TOWER; m.hull_box(x0, x1 + .08, y0 - .08, y1 + .08, DEEP, top + .12)
    x0, x1, y0, y1, z = PLINTH; m.hull_box(x0 - .06, x1 + .06, y0 - .06, y1 + .06, DEEP, z); m.hull_box(RIGHT, LEG + .1, y0 + .3, y1 - .5, z - .1, CHORD); m.hull_box(CORNER, LEFT_TOP, FRAMES[-1], FRAMES[0], CHORD, TOP)
    L = stage_line()[::4]; m.hull_prism([tuple(q) for q in np.vstack([L, [[STAGE_R, -16.], [STAGE_L, -16.]]])], DEEP, S); m.hull_prism([(-14.2, -16.), (-8.9, -35.), (13., -35.), (17.5, -16.)][::1], DEEP, S)
    a, c = ARCH[-1][0] + .5, TIER[-1][0]; m.hull_box(XC - c - .12, XC + c + .12, YW - THICK - .12, YW + .24, DEEP, S + TIER[-1][1] + .14); m.hull_box(XC - TIER[1][0] - .12, XC + TIER[1][0] + .12, YW - THICK - .12, YW + .24, S + TIER[-1][1], S + TIER[0][1] + .14); m.hull_box(-8.7, 12.8, -39.3, YW - THICK, DEEP, S - .02); m.hull_box(-8.6, 12.7, -39.2, -38.42, S - .1, S + 3.6)
    for W, side in ((WING_R, 1), (WING_L, -1)):
        for p, q in zip(W[:-1], W[1:]):
            d = unit(q[:2] - p[:2]); o = np.array([d[1], -d[0]])*side; c = [p[:2], q[:2], q[:2] - o*.6, p[:2] - o*.6]; m.hull_prism([tuple(v) for v in (c if side < 0 else c[::-1])], DEEP, max(p[2], q[2]) + .1)
    for A, B in (EDGE_L, EDGE_R):
        t = np.linspace(0, 1, 13)[:, None]; L = A + (B - A)*t; w = unit(B - A); n = np.array([-w[1], w[0]]); n = n if n@(np.array([2., -5.]) - A) > 0 else -n; h = wall_top(L[:, 0], L[:, 1])
        for p, q, z in zip(L[:-1], L[1:], np.maximum(h[:-1], h[1:])): c = [p - n*.08, q - n*.08, q + n*.5, p + n*.5]; x = np.cross(np.r_[c[1] - c[0], 0], np.r_[c[2] - c[1], 0])[2]; m.hull_prism([tuple(v) for v in (c if x > 0 else c[::-1])], DEEP, z + .1)
    F = np.linspace(*PHI, 9)
    for f0, f1 in zip(F[:-1], F[1:]):
        for a, c, z in ((R0, R0 + 4*PITCH, 3*RISE), (R0 + 4*PITCH, R0 + 9*PITCH, 8*RISE), (R0 + 9*PITCH, RM, 13*RISE), (RM, RL, LAND)): m.hull_prism([tuple(q) for q in (pt(a, f1)[:2], pt(c, f1)[:2], pt(c, f0)[:2], pt(a, f0)[:2])], DEEP, z)
        m.hull_prism([tuple(q) for q in (pt(RL, f1)[:2], pt(back(f1) - .1, f1)[:2], pt(back(f0) - .1, f0)[:2], pt(RL, f0)[:2])], DEEP, LAND)
    for i in (3, 8, 13): a = GA[0] + (GA[1] - GA[0])*(i + .5)/17; o, u = np.array([sin(a), cos(a)]), np.array([cos(a), -sin(a)]); q = GC + GR*o; m.hull_prism([tuple(q + u*x + o*y) for x, y in ((-1.5, -.1), (1.5, -.1), (1.5, 1.3), (-1.5, 1.3))], LAND + 2.4, LAND + 2.95)
    A = np.linspace(*GA, 35); p = lambda r, a: (GC[0] + r*sin(a), GC[1] + r*cos(a))
    for a0, a1 in zip(A[:-1], A[1:]): m.hull_prism([p(GR - 3.56, a1), p(GR + .06, a1), p(GR + .06, a0), p(GR - 3.56, a0)], LAND + 2.3, LAND + 6.05); m.hull_prism([p(GR - .6, a1), p(GR + .05, a1), p(GR + .05, a0), p(GR - .6, a0)], DEEP, LAND + 2.4)

def build(parts):
    if 'rows' in parts: rows(); stairs(); glass_rails(); side_rails(); print('seats', seats())
    if 'land' in parts: land(); plot_walls()
    if 'stage' in parts: stage(); arches(); wings()
    if 'tower' in parts: tower()
    if 'bridge' in parts: bridge()
    if 'gallery' in parts: gallery()
