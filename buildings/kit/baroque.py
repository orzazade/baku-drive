"""Carved ornament of the years round 1900, modelled as clay with figure.py: lion masks, dragons, coats of arms, leaves, scrolls, garlands, capitals.

Each function gives one closed skin (corners, triangles, normals) in metres: x to the right seen from the street, y out of the wall (the wall is y = 0,
the piece goes a little into it), z up. It is made once and kept; `put` sets it into the house as often as needed, mirrored, larger or tipped.

    import baroque as b
    b.put(b.lion(), u, d, z, scale=1.1, tone=STONE)
"""
import numpy as np
from math import sin, cos, pi, tau, atan2, hypot
from functools import lru_cache
import carve, figure
from figure import Clay, egg, limb, bend, block, turn

FINE = 1.     # above 1: coarser clay, for trials


laid = []                                                             # (material, first corner, how many) of each piece put on a house

flat = {}
def unfolded(part):
    """Thinning a skin out can lay it in a tiny fold, two layers in one plane, which flickers. The corners of such spots move to the middle of their neighbours until none is left."""
    if id(part) in flat: return flat[id(part)][1]
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, F, N = np.array(part[0], float), np.asarray(part[1]), part[2]; E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); moved = False
    spots = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (3, 3, 1), (1, 3, 3), (3, 1, 3)], float); spots /= spots.sum(1)[:, None]
    for _ in range(20):
        A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; g = np.cross(B - A, C - A); l = np.linalg.norm(g, axis=1); g /= np.maximum(l, 1e-12)[:, None]; tree = BVHTree.FromPolygons(V.tolist(), F.tolist()); bad = set()
        for w in spots:
            Q = w[0]*A + w[1]*B + w[2]*C
            for i in np.nonzero(l > 1e-6)[0]:
                for _, _, j, _ in tree.find_nearest_range(Vector(Q[i]), .0012):
                    if j == i or g[j]@g[i] < .998: continue
                    T = V[F[j]]
                    if all(np.dot(np.cross(y - x, Q[i] - x), g[j])/max(np.linalg.norm(y - x), 1e-9) > .0015 for x, y in ((T[0], T[1]), (T[1], T[2]), (T[2], T[0]))): bad |= {*F[i], *F[j]}
        if not bad: break
        S, n = np.zeros_like(V), np.zeros(len(V)); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); np.add.at(n, E[:, 0], 1); np.add.at(n, E[:, 1], 1); k = np.array(sorted(bad)); V[k] = S[k]/n[k][:, None]; moved = True
    flat[id(part)] = (part, (V, F, figure.normals(V, F)) if moved else part); return flat[id(part)][1]


def put(part, u, d, z, scale=1., tone=(1., 1., 1.), mat='HeroStone', mirror=False, tip=0., turned=0., dirt=.0):
    """tip: radians the top leans out of the wall; turned: about the upright line; scale: one number or (x, y, z). dirt: hollows and undersides darker."""
    import mason
    V, F, N = unfolded(part); s = np.ones(3)*scale; V = V*s; N = N/s; N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; q = np.array([-1. if mirror else 1., 1, 1]); V, N = V*q, N*q
    if tip: c, k = cos(tip), sin(tip); R = np.array([[1, 0, 0], [0, c, -k], [0, k, c]]); V, N = V@R, N@R
    if turned: c, k = cos(turned), sin(turned); R = np.array([[c, k, 0], [-k, c, 0], [0, 0, 1]]); V, N = V@R, N@R
    C = np.tile(np.asarray(tone, float), (len(V), 1))*(1 - dirt*(.55*np.clip(-N[:, 2:], 0, 1) + .45*np.clip(1 - V[:, 1:2]/max(V[:, 1].max(), 1e-6), 0, 1)))
    laid.append((mat, mason.store[mat]['n'] if mat in mason.store else 0, len(V)))
    V = V + [u, d, z]; mason.put(mat, V, N, F, np.stack([V[:, 0] + V[:, 1]*.7, V[:, 2]], 1)/mason.TILE, C)


def clay(lo, hi, step): return Clay(lo, hi, step*FINE)
def many(b, shapes, k=.01):
    for q in shapes: b.add(q, k)
    return b
def way(pts, r, n=3, **k):
    """A bar through the points in a smooth line."""
    P = np.array(pts, float); r = np.broadcast_to(np.asarray(r, float), (len(P),))
    if len(P) < 3: return bend(P, r, **k)
    Q = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); s = np.linspace(0, 1, n, endpoint=False)[:, None]; L = []
    for i in range(len(P) - 1): a, b, c, d = Q[i:i + 4]; L.append(.5*(2*b + (c - a)*s + (2*a - 5*b + 4*c - d)*s*s + (3*b - a - 3*c + d)*s**3))
    return bend(np.vstack(L + [P[-1:]]), np.interp(np.linspace(0, len(P) - 1, (len(P) - 1)*n + 1), range(len(P)), r), **k)
def coil(c, r, a0, turns, y, thick, hand=1, end=.18, n=14, k_=None):
    """A spiral roll lying on the wall, thinner towards its eye."""
    p = carve.curl(c, r, a0, turns, n, hand, end); return way([(x, y + .4*thick*i/n, z) for i, (x, z) in enumerate(p)], np.linspace(thick, thick*.62, len(p)))
def leafy(b, foot, tip, wide, y0=.0, out=.04, lobes=4, thick=.018, k=.008, droop=.0):
    """An acanthus leaf lying on the wall from foot to tip (x, z): a rib, and broad lobes on both sides that turn up. droop: how far the tip hangs over."""
    a, t = np.array(foot, float), np.array(tip, float); v = t - a; L = np.linalg.norm(v); v /= L; n = np.array([-v[1], v[0]]); y = lambda s: y0 + out*sin(pi*min(s, 1)*.85)**.8 + droop*max(s - .7, 0)/.3
    pt = lambda s, w: (a[0] + v[0]*L*s + n[0]*w, y(s) - .30*out*min(abs(w)/max(wide, 1e-6), 1), a[1] + v[1]*L*s + n[1]*w); g = L/lobes
    for q in bend([pt(s, 0) for s in (0, .5, 1)], [wide*.34, wide*.52, wide*.14], flat=.30): b.add(q, k)
    for i in range(lobes):
        s = (i + .10)/(lobes + .10); w = wide*(.66 + .34*sin(pi*(s*.75 + .2)))*(1 - .50*s*s); r = min(g*.40, wide*.42)
        for e in (-1, 1):
            for q in bend([pt(s, e*w*.15), pt(s + .55/lobes, e*w*.70), pt(s + 1.05/lobes, e*w)], [r*.8, r, r*.38], flat=.38): b.add(q, k*.6)
    many(b, bend([pt(s, 0) for s in (0, .35, .7, 1)], [thick*.9, thick*1.05, thick*.8, thick*.5]), k) if not droop else [b.add(q, k) for q in bend([(p[0], p[1] + thick*.7, p[2]) for p in (pt(s, 0) for s in (0, .35, .7, 1))], thick*.7)]
    return b


@lru_cache(None)
def lion(roar=True, most=1500):
    """A lion's mask, .44 wide and .48 high, middle at the nose. roar=False: calm, closed mouth."""
    b = clay((-.27, -.05, -.31), (.27, .36, .30), .0105); b.add(egg((0, .09, .01), (.150, .13, .175)))
    for i in range(16):                                                          # the mane: locks that swing outwards
        w = tau*(i + .5)/16; e = 1 if cos(w) >= 0 else -1; q = .035 if i % 2 else 0; r1, r2 = .135, .205 + q; many(b, way([(r1*cos(w), .13, r1*sin(w)*1.1 + .01), (r2*.86*cos(w + .10*e), .115 - q, r2*.9*sin(w + .10*e) + .01), (r2*cos(w - .14*e), .055, r2*1.1*sin(w - .14*e))], [.040, .038, .016]), .012)
    b.add(egg((0, .19, .055), (.095, .075, .085)), .03)
    for e in (-1, 1): b.add(egg((e*.047, .245, -.040), (.050, .055, .040)), .02); b.add(egg((e*.115, .12, .135), (.034, .028, .042)), .01); b.add(egg((e*.088, .165, -.02), (.05, .055, .06)), .03)
    many(b, way([(0, .215, .105), (0, .262, .045), (0, .295, .000)], [.028, .030, .034]), .015); b.add(egg((0, .305, -.004), (.042, .022, .020)), .008)
    for e in (-1, 1): b.cut(egg((e*.054, .262, .062), (.032, .038, .021)), .010); b.add(egg((e*.052, .222, .058), (.020, .020, .016)), .003); many(b, way([(e*.018, .262, .088), (e*.060, .258, .104), (e*.105, .205, .085)], [.018, .022, .014]), .010); b.cut(egg((e*.017, .322, -.012), (.008, .012, .007)), .003)
    if roar:
        b.add(egg((0, .17, -.150), (.070, .075, .050)), .02); b.cut(egg((0, .265, -.102), (.058, .10, .040)), .010)
        for e in (-1, 1): b.add(limb((e*.036, .270, -.066), (e*.034, .275, -.100), .010, .004), .003); b.add(limb((e*.030, .245, -.140), (e*.030, .255, -.112), .009, .004), .003)
    else: b.add(egg((0, .20, -.105), (.058, .070, .040)), .02); many(b, way([(-.07, .235, -.082), (0, .285, -.068), (.07, .235, -.082)], .006), .0) if 0 else None
    for x in (-.035, 0, .035): many(b, way([(x, .20, -.175), (x*1.3, .18, -.235), (x*.8, .13, -.285)], [.026, .024, .008]), .010)
    return b.skin(int(most))


@lru_cache(None)
def satyr(most=1700):
    """A bearded mask with horns and vine leaves for the head of an arch, .42 wide, .62 high."""
    b = clay((-.26, -.05, -.38), (.26, .34, .32), .0105); b.add(egg((0, .09, .05), (.125, .14, .165)))
    many(b, way([(0, .20, .11), (0, .25, .06), (0, .285, .015)], [.020, .024, .030]), .012); b.add(egg((0, .275, .008), (.040, .024, .020)), .008)
    for e in (-1, 1):
        b.add(egg((e*.070, .185, .008), (.042, .040, .035)), .02); b.cut(egg((e*.052, .232, .075), (.032, .034, .019)), .010); b.add(egg((e*.050, .200, .072), (.019, .018, .015)), .003); many(b, way([(e*.012, .228, .108), (e*.055, .235, .124), (e*.105, .180, .098)], [.017, .021, .013]), .010)
        many(b, way([(e*.010, .262, -.030), (e*.060, .245, -.052), (e*.115, .185, -.030), (e*.135, .165, .005)], [.018, .024, .018, .008]), .008)            # moustache
        many(b, way([(e*.075, .14, .185), (e*.135, .165, .255), (e*.205, .12, .245), (e*.215, .10, .175)], [.036, .034, .026, .012]), .012); b.add(egg((e*.155, .08, .055), (.050, .022, .030), turn(0, 0, e*.5)), .01)
        for k in range(3): many(b, way([(e*(.10 + .015*k), .12, .16 - .05*k), (e*(.165 + .02*k), .10, .10 - .06*k), (e*(.185 + .01*k), .04, .02 - .07*k)], [.028, .026, .010]), .010)
    b.cut(egg((0, .255, -.066), (.036, .05, .016)), .008)
    for i in range(7): u = (i - 3)/3; many(b, way([(u*.095, .195 - .06*u*u, -.075 + .03*u*u), (u*.090 + .010*(-1)**i, .205 - .07*u*u, -.165), (u*.040 - .008*(-1)**i, .130, -.300 + .10*u*u)], [.030, .031, .010]), .009)
    leafy(b, (0, .16), (0, .31), .10, .10, .05, 3, .016)
    return b.skin(int(most))


@lru_cache(None)
def bracket(w=.32, h=.78, out=.42, head=True, most=1700):
    """A console: a scroll that swings from the wall at the foot to `out` at the top, a leaf down its front, a lion's mask on top. z = 0 is its foot."""
    b = clay((-w*.95, -.05, -.03), (w*.95, out + .17, h + .02), .0125); r1, r2 = .15*h, .075*h; a = max(w/2 - r1*.80, .02); P = [(0, r2*.9, r2), (0, out*.22, h*.30), (0, out*.42, h*.55), (0, out - r1, h - r1 - .02)]
    for x in np.linspace(-a, a, 5): many(b, way([(x, *p[1:]) for p in P], [r2, r2*.95, r1*.85, r1]), .02)
    b.add(block((0, out*.16, h*.55), (w/2 - .035, out*.18, h*.42), None, .01), .01); b.add(block((0, out*.45, h - .03), (w/2 + .015, out*.50, .035), None, .008), .004)
    for e in (-1, 1):
        for c, r in (((out - r1, h - r1 - .02), r1*.80), ((r2*.95, r2), r2*.8)): p = carve.curl(c, r, .4, 1.25, 10, 1, .2); many(b, way([(e*(w/2 - .004), y, z) for y, z in p], .013), .006)
    f = lambda s: np.interp(s, [0, .33, .66, 1], [r2*1.9, out*.22 + r2, out*.42 + r1*.8, out - .02])
    for i in range(5):
        s = .08 + i*.13; y = f(s)
        for e in (-1, 1): many(b, way([(0, y + .012, h*s), (e*w*.20, y + .022, h*(s + .06)), (e*w*.40, y + .004, h*(s + .13))], [.016, .022, .010]), .008)
    many(b, way([(0, f(s) + .018, h*s) for s in (.04, .25, .5, .70)], [.012, .020, .022, .016]), .008)
    if head:
        L = lion(True, 9e9); V, F, N = b.skin(int(most*.45)); W, G, M = lion(True, int(most*.8)); s = w/.33; return np.concatenate([V, W*s + [0, out - .20, h*.62]]), np.concatenate([F, G + len(V)]), np.concatenate([N, M])
    return b.skin(int(most*.6))


@lru_cache(None)
def dragon(most=6500):
    """A winged dragon in the corner over an arch, its head turned back over the breast, the mouth open. x = 0 is the upright side of the corner, x grows towards the tip of the arch;
    z = 0 is the top. 1.6 by 1.75. The points are read off a photograph (hundreds of its pixels, from the left and from the top)."""
    b = clay((-.05, -.05, -1.80), (1.66, .30, .03), .0105); A = lambda *p: [((x - .65)*.175, y, -(z - .40)*.25) for x, y, z in p]; bar = lambda r, k, *p: many(b, way(A(*p), np.multiply(r, .74)), k)
    bar([.13, .17, .17, .15, .10], .03, (3.0, .04, 1.05), (2.8, .06, 1.9), (2.5, .07, 2.6), (2.3, .06, 3.4), (2.1, .04, 4.2))                              # breast, belly, haunch
    bar([.16, .15, .13, .11], .03, (2.9, .08, 1.2), (3.6, .09, 1.05), (4.3, .10, .95), (5.0, .11, .92)); bar([.11, .115, .11, .10, .09], .02, (5.0, .11, .92), (5.7, .14, .95), (6.0, .17, 1.25), (5.8, .19, 1.55), (5.4, .20, 1.75))      # shoulder, neck, nape
    bar([.10, .075, .050, .034], .012, (5.5, .22, 1.50), (5.1, .235, 1.42), (4.75, .24, 1.48), (4.50, .245, 1.50)); bar([.055, .046, .040, .046, .030], .010, (5.45, .20, 2.00), (5.1, .205, 2.16), (4.8, .21, 2.40), (4.5, .215, 2.55), (4.30, .225, 2.42))      # upper jaw, lower jaw with its hanging lip
    b.add(egg(A((4.62, .275, 1.40))[0], (.026, .018, .018)), .010); b.add(egg(A((5.16, .30, 1.26))[0], (.040, .026, .030)), .006); bar(.017, .006, (4.9, .30, 1.12), (5.2, .32, 1.08), (5.55, .30, 1.22)); bar([.036, .024, .006], .008, (5.45, .26, 1.15), (5.55, .29, .95), (5.45, .30, .74))      # nose, eye, brow, ear
    for i in range(5): x = 4.72 + .15*i; b.add(limb(*A((x, .245, 1.62 + .02*i), (x + .02, .245, 1.84 + .02*i)), .016, .004), .003)                                                                                                      # teeth
    for i in range(3): x = 4.85 + .17*i; b.add(limb(*A((x, .23, 2.20 - .07*i), (x, .235, 2.02 - .06*i)), .014, .004), .003)
    for i in range(9): s = i/8; q = np.interp(s, [0, .5, .8, 1], [3.5, 5.2, 6.05, 6.1]); z = np.interp(s, [0, .5, .8, 1], [.72, .50, .72, 1.25]); b.add(egg(A((q, .10 + .05*s, z))[0], (.042, .036, .032)), .010)                                                   # knobs along the back
    bar([.115, .105, .080], .02, (4.0, .10, 1.7), (4.1, .13, 2.3), (4.5, .12, 2.75)); bar([.075, .060, .050], .02, (4.4, .12, 2.75), (5.0, .12, 2.85), (5.45, .12, 2.80))                                                                    # near fore leg
    for e in (-.22, 0, .22): bar([.032, .028, .010], .006, (5.35, .13, 2.75 + e), (5.75, .15, 2.72 + e), (5.95, .11, 2.85 + e))
    bar([.075, .060, .050], .02, (3.0, .07, 1.9), (3.1, .12, 2.45), (3.05, .13, 2.85))                                                                                                                                                       # far fore leg with its paw
    for e in (-.18, .05, .28): bar([.030, .024, .008], .006, (3.05 + e, .14, 2.75), (3.05 + e*1.2, .15, 3.0), (3.05 + e*1.3, .11, 3.2))
    bar([.15, .135, .105, .075], .03, (2.4, .08, 3.0), (2.7, .13, 3.5), (2.35, .13, 4.2), (2.15, .10, 4.75)); bar([.080, .062, .055], .02, (2.2, .10, 4.75), (2.8, .10, 4.35), (3.4, .10, 3.95))                                                          # hind leg
    for e in (-.18, .02, .22): bar([.034, .028, .008], .006, (3.35, .11, 3.95 + e), (3.65, .13, 3.78 + e), (3.85, .09, 3.88 + e))
    bar([.055, .050, .056, .060, .056, .050, .042, .036], .008, (1.5, .05, 4.0), (1.6, .06, 4.9), (1.75, .07, 5.6), (1.45, .08, 6.1), (.95, .08, 6.0), (.85, .08, 5.55), (1.2, .08, 5.35), (1.45, .08, 5.6)); bar([.044, .036, .030, .022, .010], .008, (1.3, .06, 6.1), (1.05, .06, 6.5), (1.2, .06, 6.8), (.85, .06, 7.0), (.75, .06, 7.3))      # tail with its loop
    def feather(p, q, w, y, dy=-.03, thick=.017):                                                                                                                                            # a flat blade from p to q, its tip nearer to the wall
        (p, q) = A((p[0], y, p[1]), (q[0], y + dy, q[1])); p, q = np.array(p), np.array(q); v = q - p; L = np.linalg.norm(v); v /= L; n = np.cross(v, (0, 1, 0)); n /= np.linalg.norm(n)
        b.add(egg((p + q)/2, (L*.56, w, thick), np.array([v, n, np.cross(v, n)]).T), .002); b.add(limb(p + (0, thick*.8, 0), (p + 3*q)/4 + (0, thick*.8, 0), .010, .005), .004)
    for i, (p, q) in enumerate((((1.95, .75), (1.0, .70)), ((1.9, .9), (.80, 1.85)), ((1.8, 1.1), (.68, 3.3)), ((1.8, 1.3), (.95, 4.15)), ((1.9, 1.4), (1.42, 3.35)), ((2.0, 1.3), (1.88, 2.45)))): feather(p, q, .062, .10 + .022*i)                      # near wing: long feathers
    bar([.075, .110, .100, .070], .02, (1.85, .14, .88), (2.4, .17, .74), (2.9, .16, .88), (3.2, .13, 1.2))
    for i, (x, z, l) in enumerate(((2.10, .95, .95), (2.36, 1.0, .92), (2.60, 1.05, .90), (2.84, 1.05, .92), (3.06, 1.05, .85), (3.24, 1.0, .72))): feather((x, z), (x - .02, z + l), .036, .235 - .004*i, -.02, .020)
    for i, (q, w) in enumerate((((9.35, .98), .040), ((8.8, 1.30), .040), ((8.0, .52), .056), ((7.6, 1.02), .054), ((6.95, 1.85), .050), ((6.5, 2.15), .046), ((6.1, 2.05), .040))): feather((6.05, 1.0), q, w, .075 + .010*i)                                    # far wing
    for i, q in enumerate(((6.85, .50), (6.80, .88), (6.62, 1.28), (6.3, 1.5))): feather((6.0, .95), q, .040, .155 + .008*i, -.02)
    b.add(block((.55, -.02, -.40), (.02, .02, .02), None, .005), .001)
    return b.skin(int(most))


@lru_cache(None)
def keystone(kind='satyr', most=2000):
    """The head stone of an arch: a tapering scroll with a mask. .46 wide, .95 high, z = 0 its foot."""
    b = clay((-.27, -.06, -.03), (.27, .30, .98), .0125)
    for e in (-1, 1): many(b, way([(e*.12, .05, .06), (e*.145, .07, .45), (e*.17, .10, .86)], [.045, .05, .055]), .015)
    b.add(block((0, .04, .46), (.14, .07, .44), None, .02), .02); many(b, way([(-.11, .08, .06), (.11, .08, .06)], .055), .01); b.add(block((0, .08, .92), (.21, .14, .035), None, .008), .004); b.add(block((0, .07, .85), (.185, .115, .03), None, .008), .004)
    V, F, N = b.skin(int(most*.3)); W, G, M = satyr(int(most*.8)) if kind == 'satyr' else lion(kind == 'roar', int(most*.8)); s = 1.0 if kind == 'satyr' else 1.08
    return np.concatenate([V, W*s + [0, .06, .44]]), np.concatenate([F, G + len(V)]), np.concatenate([N, M])


EMBLEMS = 6
def emblem(b, k, y, c=(0., 0.), s=1.):
    """What stands on a shield: anchor, crossed hammers, book, scales, lamp, wheel with wings."""
    X = lambda *p: [(c[0] + x*s, y, c[1] + z*s) for x, z in p]; T = lambda r, *p: many(b, bend(X(*p), r*s), .004)
    if k == 0: T(.014, (0, -.13), (0, .13)); T(.013, (-.07, .07), (.07, .07)); T(.015, (-.11, -.05), (-.06, -.12), (0, -.14), (.06, -.12), (.11, -.05)); b.add(egg(X((0, .15))[0], (.03*s, .02*s, .03*s)), .004)
    elif k == 1:
        for e in (-1, 1): T(.013, (-e*.09, -.13), (e*.08, .09)); b.add(block(X((e*.085, .10))[0], (.045*s, .022*s, .024*s), turn(0, 0, e*.9), .005), .004)
    elif k == 2:
        for e in (-1, 1): b.add(block(X((e*.055, 0))[0], (.055*s, .020*s, .075*s), turn(-e*.35, 0, 0), .006), .003)
        T(.010, (-.08, .12), (.08, .12))
    elif k == 3:
        T(.012, (0, -.13), (0, .13)); T(.011, (-.10, .08), (.10, .08))
        for e in (-1, 1): T(.008, (e*.10, .08), (e*.10, -.02)); b.add(egg(X((e*.10, -.04))[0], (.042*s, .025*s, .018*s)), .003)
    elif k == 4: b.add(egg(X((0, -.02))[0], (.075*s, .03*s, .035*s)), .006); T(.012, (.06, 0), (.11, .04)); many(b, way(X((-.05, 0), (-.07, .06), (-.05, .12)), [.022*s, .02*s, .006*s]), .004); T(.014, (0, -.05), (0, -.10)); T(.014, (-.05, -.11), (.05, -.11))
    else:
        p = [(.062*cos(w), .062*sin(w)) for w in np.linspace(0, tau, 13)]; T(.013, *p); [T(.008, (.05*cos(w), .05*sin(w)), (-.05*cos(w), -.05*sin(w))) for w in (0, pi/3, 2*pi/3)]
        for e in (-1, 1): [T(.013 - .002*i, (e*.07, .02 - .02*i), (e*(.15 - .02*i), .07 - .045*i)) for i in range(3)]


@lru_cache(None)
def cartouche(k=0, most=3000):
    """A shield in curling leather with a lion's mask on top and oak leaves on both sides: 1.30 wide, .86 high, z = 0 its foot."""
    b = clay((-.68, -.05, -.02), (.68, .32, .90), .0125); b.add(egg((0, .02, .36), (.25, .13, .31)), .01); b.add(block((0, .0, .52), (.20, .10, .12), None, .04), .05)
    for e in (-1, 1):
        many(b, way([(e*.10, .06, .70), (e*.22, .10, .66), (e*.27, .13, .52), (e*.23, .13, .34), (e*.15, .11, .16), (e*.02, .10, .06)], [.030, .034, .036, .034, .030, .026]), .008)
        many(b, coil((e*.33, .60), .095, 0 if e > 0 else pi, 1.4, .10, .021, 1 if e > 0 else -1), .008); many(b, coil((e*.17, .075), .055, 0 if e > 0 else pi, 1.2, .08, .017, -1 if e > 0 else 1), .004)
        for i, (a, L) in enumerate(((62, .24), (38, .31), (14, .34), (-10, .30), (-34, .24))): g = np.radians(a); f = np.array([e*(.25 - .02*i), .40 - .055*i]); leafy(b, f, f + L*np.array([e*cos(g), sin(g)*.9 - .10]), .062, .02 + .012*i, .055, 3, .014)
        many(b, way([(e*.05, .09, .03), (e*.18, .08, -.005 + .02), (e*.30, .05, .06)], [.022, .020, .008]), .008)
    emblem(b, k, .150, (0, .36), 1.05); V, F, N = b.skin(int(most*.78)); W, G, M = lion(False, int(most*.24)); return np.concatenate([V, W*.62 + [0, .07, .74]]), np.concatenate([F, G + len(V)]), np.concatenate([N, M])


@lru_cache(None)
def arms(most=4200):
    """The city arms of 1883 in a scrolled frame: three flames on a shield, a wall crown on top, ears of wheat below. 1.25 wide, 2.25 high, z = 0 its foot."""
    b = clay((-.66, -.05, -.02), (.66, .36, 2.28), .0145); b.add(egg((0, .02, 1.10), (.36, .13, .52)), .02); b.add(block((0, .02, 1.12), (.30, .10, .36), None, .05), .05)
    b.add(block((0, .125, 1.10), (.185, .035, .205), None, .012), .008); b.add(limb((0, .10, .92), (0, .10, .86), .14, .03, flat=.4), .01); b.cut(block((0, .175, 1.10), (.160, .030, .180), None, .008), .004)
    for x, z in ((0, 1.17), (-.075, .99), (.075, .99)):                                                                                                              # the flames
        for e, h, o in ((-1, .09, .030), (0, .15, 0), (1, .10, .028)): many(b, way([(x + e*.025, .150, z - .03), (x + o*e*1.4, .165, z + h*.35), (x + o*e*.6, .150, z + h)], [.030, .028, .006]), .006)
    for e in (-1, 1):
        many(b, way([(e*.16, .08, 1.62), (e*.33, .12, 1.58), (e*.42, .15, 1.40), (e*.37, .15, 1.15), (e*.40, .15, .95), (e*.33, .13, .75), (e*.16, .11, .60)], [.040, .046, .048, .044, .046, .042, .036]), .010)
        many(b, coil((e*.45, 1.50), .125, 0 if e > 0 else pi, 1.4, .12, .026, 1 if e > 0 else -1), .010); many(b, coil((e*.43, .74), .11, 0 if e > 0 else pi, 1.3, .11, .024, -1 if e > 0 else 1), .010)
        for i in range(3): leafy(b, (e*.45, 1.36 - .13*i), (e*(.62 - .02*i), 1.44 - .16*i), .045, .02, .05, 2, .013)
        for i in range(4):                                                                                                                                            # ears of wheat
            g = np.radians(28 + 17*i); f = np.array([e*.20, .52]); q = lambda s: (f[0] + e*s*cos(g)*.46, .07 + .05*sin(pi*s) + .012*i, f[1] + s*sin(g)*.42 - .16*s*s); many(b, way([q(0), q(.5), q(1)], [.012, .016, .010]), .004)
            for j in range(5): s = .5 + j*.11; c = q(s); [b.add(egg((c[0] + k_*.022, c[1] + .012, c[2]), (.017, .016, .030), turn(0, 0, e*.6)), .004) for k_ in (-1, 1)]
    many(b, way([(-.50, .06, .30), (-.36, .10, .22), (0, .12, .30), (.36, .10, .22), (.50, .06, .30)], [.03, .045, .06, .045, .03]), .012); b.add(block((0, .05, .42), (.24, .08, .055), None, .015), .01)
    for e in (-1, 1): many(b, coil((e*.42, .17), .11, 0 if e > 0 else pi, 1.3, .08, .024, -1 if e > 0 else 1), .010); many(b, way([(0, .10, .20), (e*.13, .11, .07), (e*.30, .09, .10)], [.04, .038, .025]), .010)
    for i in range(5): g = np.radians(90 + (i - 2)*30); many(b, way([(0, .16, 1.60), (.16*cos(g), .20, 1.60 + .17*sin(g))], [.026, .040]), .006)                      # shell
    b.add(egg((0, .10, 1.66), (.20, .10, .17)), .02); b.add(limb((0, .05, 1.55), (0, .05, 1.92), .15, .19, flat=.5), .02); b.add(block((0, .03, .52), (.20, .06, .16), None, .02), .02)
    for i in range(7): w = pi*(i + .0)/6; b.add(block((-.235*cos(w), .06 + .16*sin(w), 1.98), (.050, .045, .085), turn(-(w - pi/2) if 0 else (pi/2 - w)*-1, 0, 0), .006), .012)                              # wall crown
    for i in range(6): w = pi*(i + .5)/6; b.add(block((-.250*cos(w), .06 + .175*sin(w), 2.12), (.036, .035, .055), turn((w - pi/2), 0, 0), .005), .004)
    many(b, way([(-.24*cos(w), .05 + .17*sin(w), 1.90) for w in np.linspace(0, pi, 9)], .035), .006); b.add(block((0, .06, 1.98), (.20, .09, .09), None, .01), .01)
    return b.skin(int(most))


@lru_cache(None)
def lyre(most=3000):
    """A curling frame with two boughs of laurel and a plate with the year 1870 (the first town council): 1.0 wide, 1.9 high."""
    b = clay((-.54, -.05, -.02), (.54, .26, 1.92), .0135)
    for e in (-1, 1):
        many(b, way([(e*.05, .06, .52), (e*.24, .10, .60), (e*.36, .12, .82), (e*.36, .12, 1.10), (e*.25, .12, 1.36), (e*.23, .12, 1.54)], [.034, .042, .050, .048, .042, .036]), .012); many(b, coil((e*.14, 1.57), .115, 0 if e > 0 else pi, 1.3, .10, .025, -1 if e < 0 else 1), .010)
        many(b, coil((e*.41, 1.28), .095, 0 if e > 0 else pi, 1.3, .09, .021, 1 if e > 0 else -1), .010); many(b, coil((e*.39, .50), .105, 0 if e > 0 else pi, 1.3, .08, .023, -1 if e > 0 else 1), .010)
        S = [(e*.03, .60), (e*.13, .74), (e*.18, .93), (e*.14, 1.12)]; many(b, way([(x, .10, z) for x, z in S], .012), .004)
        for i in range(7): s = i/6; x = np.interp(s, [0, .33, .66, 1], [p[0] for p in S]); z = np.interp(s, [0, .33, .66, 1], [p[1] for p in S]); [b.add(egg((x + j*.045, .115, z + .045), (.020, .018, .058), turn(0, 0, j*.7)), .005) for j in (-1, 1)]
        many(b, way([(0, .10, .46), (e*.18, .10, .36), (e*.36, .07, .42)], [.045, .040, .020]), .012)
    b.add(egg((0, .02, .95), (.30, .07, .46)), .02); leafy(b, (0, 1.55), (0, 1.86), .15, .07, .06, 3, .022); b.add(egg((0, .12, .50), (.085, .06, .085)), .01)
    b.add(block((0, .05, .14), (.30, .075, .115), None, .012), .008)
    for e in (-1, 1): b.add(limb((e*.31, .07, .05), (e*.31, .07, .26), .035), .01)
    W = lambda x, *P: many(b, bend([(x + p*.085, .135, .055 + q*.17) for p, q in P], .0165), .002)
    W(-.215, (.2, .8), (.6, 1), (.6, 0)); W(-.125, *[(.5 + .42*cos(w), .75 + .22*sin(w)) for w in np.linspace(0, tau, 9)]); W(-.125, *[(.5 + .48*cos(w), .26 + .26*sin(w)) for w in np.linspace(0, tau, 9)]); W(.015, (0, 1), (1, 1), (.35, 0)); W(.125, *[(.5 + .5*cos(w), .5 + .5*sin(w)) for w in np.linspace(0, tau, 11)])
    return b.skin(int(most))


@lru_cache(None)
def garland(w=1.2, h=.42, seed=0, most=1700, ribbons=True):
    """Fruit and leaves hanging between two knots, x from -w/2 to w/2, z = 0 at the knots."""
    g = np.random.default_rng(seed + 40); b = clay((-w/2 - .16, -.05, -h - .10), (w/2 + .16, .25, .14), .0125); n = int(w/.075); y = lambda x: -h*.72*(1 - (2*x/w)**2)
    for i in range(n + 1):
        x = -w/2 + w*i/n; t = 1 - abs(2*x/w)**1.6; r = .032 + .034*t
        for j in range(2 + int(2.6*t)): b.add(egg((x + g.normal(0, .014), .05 + .05*t + g.uniform(-.02, .03), y(x) + g.normal(0, .030 + .035*t)), np.array([1, 1, 1.])*r*g.uniform(.8, 1.15)), .005)
        if i % 2: e = g.choice([-1, 1]); f = np.array([x, y(x) + e*.03]); leafy(b, f, f + [g.uniform(-.07, .07), e*(.09 + .08*t)], .045, .05, .035, 2, .012, .004)
    if ribbons:
        for e in (-1, 1): x = e*w/2; many(b, coil((x, .04), .055, 0, 1.2, .07, .022, e), .006); many(b, way([(x, .06, 0), (x + e*.05, .05, -.14), (x + e*.02, .05, -.26), (x + e*.08, .03, -.36)], [.028, .026, .022, .012]), .006)
    return b.skin(int(most))


@lru_cache(None)
def composite(r=.19, h=.40, most=1500):
    """A round capital: leaves below, four curling corners above, a hollow-sided slab. z = 0 is the ring under it."""
    k = r/.19; R = .36*k; b = clay((-R, -R, -.05), (R, R, h + .01), .0130*k); b.add(limb((0, 0, .0), (0, 0, h*.55), r*.98, r*1.02), .01); b.add(limb((0, 0, h*.55), (0, 0, h*.86), r*1.02, r*1.16), .02)
    many(b, way([(r*1.02*cos(w), r*1.02*sin(w), -.012) for w in np.linspace(0, tau, 17)], .020*k), .004)
    for j, (n, z0, z1, o) in enumerate(((8, .0, .42, .0), (8, .10, .60, .5))):
        for i in range(n): w = tau*(i + o)/n; c, s = cos(w), sin(w); q = lambda ro, z, a=0.: (ro*cos(w + a), ro*sin(w + a), z*h); many(b, way([q(r*1.02, z0), q(r*1.12, (z0 + z1)*.55), q(r*1.34, z1), q(r*1.42, z1 - .07)], [.030*k, .036*k, .030*k, .014*k]), .006); [many(b, way([q(r*1.05, z0 + .05), q(r*1.17, (z0 + z1)*.60, e*.20), q(r*1.24, z1 - .05, e*.26)], [.018*k, .022*k, .010*k]), .005) for e in (-1, 1)]
    for i in range(4):                                                             # the curling corners
        w = pi/4 + i*pi/2; c, s = cos(w), sin(w); p = carve.curl((r*1.50, h*.74), .070*k, pi/2, 1.35, 10, -1, .2)
        for o in (-.030, 0., .030): many(b, way([(x*c - o*k*s, x*s + o*k*c, z) for x, z in p], .020*k), .004)
        many(b, way([(r*c, r*s, h*.55), (r*1.2*c, r*1.2*s, h*.80), (r*1.45*c, r*1.45*s, h*.88)], [.03*k, .035*k, .035*k]), .01)
    b.add(block((0, 0, h - .030*k), (r*1.55, r*1.55, .030*k), None, .008), .006)
    for i in range(4): w = i*pi/2; b.cut(egg((r*3.05*cos(w), r*3.05*sin(w), h - .03*k), (r*1.62, r*1.62, 2.)), .004); b.add(egg((r*1.42*cos(w), r*1.42*sin(w), h*.88), (.045*k, .045*k, .045*k)), .008)
    return b.skin(int(most))


@lru_cache(None)
def flat_capital(w=.56, h=.42, out=.12, most=1100):
    """The head of a pilaster: a fan of leaves between two curls, a slab. z = 0 its foot."""
    b = clay((-w*.72, -.04, -.03), (w*.72, out + .14, h + .01), .0115); b.add(block((0, out*.35, h*.45), (w/2, out*.55, h*.45), None, .01), .01); b.add(limb((-w/2, out*.9, .0), (w/2, out*.9, .0), .018), .004)
    for x, a in ((0, 0), (-.3, -.30), (.3, .30), (-.42, -.62), (.42, .62)): f = np.array([x*w*.35, .02]); L = h*.74*(1 - .35*abs(a)); leafy(b, f, f + L*np.array([sin(a), cos(a)]), .058, out*.80, .045, 3, .014, .005, .03)
    for e in (-1, 1): many(b, coil((e*w*.46, h*.74), .070, 0 if e > 0 else pi, 1.4, out*.95, .024, -1 if e > 0 else 1), .006); many(b, way([(e*w*.18, out*.9, h*.45), (e*w*.30, out*1.0, h*.80), (e*w*.44, out*1.0, h*.86)], [.014, .020, .022]), .006)
    b.add(block((0, out*.55, h - .032), (w*.60, out*.55 + .055, .032), None, .008), .005); b.add(egg((0, out + .06, h - .03), (.045, .035, .045)), .006)
    return b.skin(int(most))


@lru_cache(None)
def acanthus(w=.34, h=.50, out=.13, most=700):
    """One upright leaf whose tip hangs over, for friezes and bowls."""
    b = clay((-w*.62, -.04, -.02), (w*.62, out + .12, h + .04), .0115); b.add(block((0, .0, h*.40), (w*.30, .025, h*.38), None, .01), .02); leafy(b, (0, .0), (0, h*.92), w*.52, .02, out*.75, 5, .016, .006, out*.45)
    b.add(egg((0, out*1.02, h*.90), (.060, .050, .038)), .02); return b.skin(int(most))


@lru_cache(None)
def modillion(w=.20, h=.22, out=.44, most=260):
    """The small block under a cornice with a leaf under it. z = 0 its foot at the wall, y = 0 the frieze."""
    b = clay((-w*.62, -.04, -.03), (w*.62, out + .03, h + .02), .0155); b.add(block((0, out*.47, h*.72), (w*.42, out*.50, h*.26), None, .010), .004); b.add(block((0, out*.48, h - .018), (w*.55, out*.52, .018), None, .005), .002)
    for x, r in ((0, .034), (-.05, .024), (.05, .024)): many(b, way([(x*.9, .02, h*.30), (x, out*.35, h*.26), (x*1.1, out*.72, h*.40), (x*.8, out*.86, h*.52)], [r*.8, r*1.2, r, r*.5]), .008)
    return b.skin(int(most))
