"""The Lutheran Church of the Saviour in Baku (Adolf Eichler, 1896 to 1899), measured in photographs (README.md, "How the sizes were found").
Tower: local axes round its middle (u to the right, d out from the middle, z up from the paving at the door), four times by quarter turns. Hall and side rooms: the same
axes, d for the long walls counted from the middle line of the church. Metres."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot, atan2, sqrt
import mason as m, gothic as g, carve as c, baroque as b
from mason import lin, moulding, around, rect, box, boxes, tube, rib
from carve import gothic, plate, edge, foils
from gothic import level, sheet, blocks

T = np.array([lin(h) for h in ('c7b699', 'beaa8c', 'b5a48a', 'cfc0a7', 'a7967b')]); m.TONES[:] = list(T*.65 + T.mean(0)*.35); m.TRIM = lin('c7b699')*1.; m.MORTAR = T.mean(0)*.80
dice = np.random.default_rng(1899)
WOOD, IRON, BRONZE, GOLD, ZINC, LEAD = lin('4a3a2c'), lin('17191a'), lin('a08258'), lin('c79a3a'), lin('96918a'), lin('57514b')
RED = lin('93402f')
CLAY = [lin(h) for h in ('ab5c38', '9e5132', 'b86a45', '914930', 'b0633f')]
DARK = (0, 1, 8, 9, 16)
COURSE = .285
DEEP = -3.
TY = -14.6                                   # middle of the tower, y of the model
W = 2.94                                     # half the tower between its buttresses
B0, B1 = 1.98, 2.84                          # a buttress from the middle line
STRING, SILL, LEDGE, CORNICE, RAIL = 9.72, 11.06, 15.76, 18.95, 21.08
AP, A = 2.83, 1.61                           # belfry: middle to a wide face, half a wide face
VALLEY, PEAK, PEAK2 = 27.83, 31.03, 29.86
AX, AY, NY, NE, NX = 7.30, -.62, 3.67, 32.41, 7.58     # side rooms and hall, from the middle of the tower
EAVE, RIDGE, AEAVE = 11.55, 17.34, 10.0
BAY = 5.52; BUT = [4.24 + BAY*i for i in range(6)]; WIN = [7.0 + BAY*i for i in range(5)]
at = lambda k=0: m.at(0, TY, k)
SIDES = ((1, 1), (-1, 3))


# --- small makers -----------------------------------------------------------------------------------------------------------------------------------
def wall(u0, u1, z0, z1, d, holes=(), **k): m.wall(u0, u1, z0, z1, d, [list(map(tuple, h)) for h in holes], course=COURSE, **{'length': (.38, .95), **k})


def pier(u0, u1, dw, prof, mat='HeroStone', sides=(1, 1), drips=()):
    """A buttress. prof: (d, z) of its front from the foot up; steep parts are laid as walls, the others as sloping stones."""
    P = np.array(prof, float)
    for (d0, z0), (d1, z1) in zip(P[:-1], P[1:]):
        if abs(d1 - d0) < .02: wall(u0, u1, z0, z1, d0, drips=drips); m.solid([(u0 + .02, z0 + .01), (u1 - .02, z0 + .01), (u1 - .02, z1 - .01), (u0 + .02, z1 - .01)], dw, d0 - .02, mat, m.MORTAR); continue        # a core behind the joints
        n = max(1, round(hypot(d1 - d0, z1 - z0)/.36)); t = np.linspace(0, 1, n + 1); nn = np.array([0, z1 - z0, d0 - d1]); nn = nn/np.linalg.norm(nn)*(1 if d0 > d1 else 1)
        for a, e in zip(t[:-1], t[1:]):
            q = [(u, d0 + (d1 - d0)*x, z0 + (z1 - z0)*x) for u, x in ((u0, a), (u1, a), (u1, e), (u0, e))]; m.put(mat, q, [nn]*4, m.quads(1), (np.array(q)[:, [0, 2]] + dice.random(2)*4)/m.TILE, m.tones(1)[0]*(.86 if nn[2] > .4 else .95))
    Z = np.unique(np.concatenate([[p[1] for p in prof]] + [np.linspace(z0, z1, max(1, round((z1 - z0)/.32)) + 1) for (_, z0), (_, z1) in zip(P[:-1], P[1:])]).round(5)); D = lambda z: np.interp(z, P[:, 1], P[:, 0])
    for u, s, on in ((u0, -1, sides[0]), (u1, 1, sides[1])):
        if not on: continue
        V = []
        for a, e in zip(Z[:-1], Z[1:]):
            x0, x1 = D(a + 1e-7), D(e - 1e-7); k = 2 if min(x0, x1) - dw > .75 else 1; f = [0, dice.uniform(.35, .65), 1] if k == 2 else [0, 1]
            for i in range(k): V.append([(u, dw + (x0 - dw)*f[i], a), (u, dw + (x0 - dw)*f[i + 1], a), (u, dw + (x1 - dw)*f[i + 1], e), (u, dw + (x1 - dw)*f[i], e)])
        V = np.array(V).reshape(-1, 3); n = len(V)//4; m.put(mat, V, [(s, 0, 0)]*len(V), m.quads(n), (V[:, 1:] + np.repeat(dice.random((n, 2))*4, 4, 0))/m.TILE, np.repeat(m.tones(n), 4, 0)*.97)


LIP = lambda z, o=.07, h=.17: [(0, z - h), (o*.35, z - h*.80), (o*.35, z - h*.62), (o, z - h*.38), (o, z - .015), (o*.1, z + .035), (0, z + .035)]
def lip(u0, u1, dw, d, z, o=.07, h=.17): moulding([(u0, dw), (u0, d), (u1, d), (u1, dw)], LIP(z, o, h), stone=1.3, wet=.25)
BASE = [(0, DEEP), (.10, DEEP), (.10, .80), (.075, .83), (.085, .88), (.05, .92), (.025, .99), (-.004, 1.02)]
def base(path): moulding(path, BASE, stone=.95, wet=.35)


def slope(P, tone=None, mat='HeroStone'):
    """One flat face through points (u, d, z), looking up."""
    P = np.array(P, float); n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); n = n/np.linalg.norm(n); n = -n if n[2] < 0 else n
    m.put(mat, P, [n]*len(P), [(0, i, i + 1) for i in range(1, len(P) - 1)], (P[:, :2] + dice.random(2)*4)/m.TILE, m.trim(1)[0]*.85 if tone is None else tone)


def arcade(u0, u1, top, foot, n, d, thick=.13, leg=.13, high=.62, trefoil=False, corbel=True):
    """A row of small pointed arches on brackets under a ledge. top, foot: height of the upper edge and of the brackets, as numbers or functions of u."""
    F = foot if callable(foot) else (lambda u: foot); Z = top if callable(top) else (lambda u: top); w = (u1 - u0 - leg)/n; low = []
    for i in range(n):
        a = u0 + leg/2 + w*i; mid = a + w/2; q = (g.trefoil_light if trefoil else None); r = w - leg; f = F(mid)
        p = g.trefoil_light(mid, r, f, f + high, 5) if trefoil else gothic(mid, r, f, f + high*.38, high*.62, 7)
        k = np.argmin(np.abs(p[:, 0] - (mid - r/2)) + np.abs(p[:, 1] - f)); p = np.roll(p, -k, 0); p = p if p[1][1] > f + 1e-3 else np.roll(p[::-1], 1, 0); low += [tuple(x) for x in p]
        if i < n - 1 and abs(F(mid + w) - f) > .02: e = mid + w/2; low += [(e, f), (e, F(mid + w))]
    outer = [(u0, F(u0 + w/2)), *low, (u1, F(u1 - w/2)), (u1, Z(u1)), (u0, Z(u0))]; plate(outer, [], d - .02, d + thick, .012)
    if corbel:
        for i in range(n + 1):
            x = u0 + leg/2 + w*i; x = min(max(x, u0 + leg/2), u1 - leg/2); f = F(min(max(x, u0 + w/2), u1 - w/2)) - .001
            for a, e, o in ((.0, .07, .10), (.07, .14, .065), (.14, .20, .03)): box(x - leg*.55, x + leg*.55, d - .02, d + thick*o/.10*.98, f - e, f - a, tone=m.TRIM*dice.uniform(.9, 1.03), bevel=0)


def bronze(part, u, d, z, scale=1., turned=0., tone=None): b.put(part, u, d, z, scale=scale, tone=BRONZE*dice.uniform(.8, 1.15) if tone is None else tone, mat='HeroGold', turned=turned, dirt=.45)


def buds(p0, p1, d, n, scale, side, ends=(.14, .90)):
    """Tufts of leaves in gilded cast stone along a sloping edge: a curled bud in a wreath."""
    p0, p1 = np.array(p0, float), np.array(p1, float); v = (p1 - p0)/np.linalg.norm(p1 - p0); o = np.array([v[1], -v[0]])*side; a = atan2(-o[0], o[1])
    for t in np.linspace(*ends, n):
        q = p0 + (p1 - p0)*t; tone = BRONZE*dice.uniform(.75, 1.2); s = scale*dice.uniform(.92, 1.08); spin = dice.uniform(0, 1.5)
        for part, size, up in ((g.fleuron(520), (.62, .62, .36), -.03), (g.crocket(), (.85, 1.35, .72), .02)):
            V, F, N = b.unfolded(part); f = np.array([1. if side < 0 else -1., 1, 1]); z = np.array(size)*s
            if size[0] == size[1]: w = np.array([[cos(spin), sin(spin), 0], [-sin(spin), cos(spin), 0], [0, 0, 1]]); V, N = V@w, N@w
            N = N*f/z; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; R = np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]]).T; V, N = (V*f*z + [0, 0, up*s])@R + [q[0], d, q[1]], N@R
            m.put('HeroGold', V, N, F, V[:, [0, 2]], tone*(1 - .5*np.clip(-N[:, 2:], 0, 1)))


def finial(u, d, z, h, w=.13):
    """The gilded cross flowers: a square stem with two knots and a crown of leaves."""
    for a, e, r in ((0, 1, .30), (.08, .16, .62), (.10, .14, .75), (.44, .54, .62), (.46, .52, .78), (.80, .86, .55)): g.turned(u, d, [(w*r, z + h*a), (w*r*(.82 if e == 1 else 1), z + h*(.9 if e == 1 else e))], 8, True, 'HeroGold', BRONZE*dice.uniform(.85, 1.1))
    bronze(g.fleuron(700), u, d, z + h*.72, (w*3.3, w*3.3, h*.30), dice.uniform(0, .3))


# --- the tower ------------------------------------------------------------------------------------------------------------------------------------------
def arch_hole(half, z0, spring, high, n=10): return gothic(0, 2*half, z0, spring, high, n)
REVEAL = [(0, -.55), (.03, -.52), (.03, -.40), (.08, -.35), (.13, -.36), (.13, -.24), (.18, -.19), (.24, -.20), (.24, -.09), (.29, -.03), (.35, .045), (.42, .05), (.43, 0)]
FRONT = [(3.87, 1.0), (3.87, 1.80), (3.83, 2.25), (3.83, 5.90), (3.78, 6.40), (3.78, 9.86), (3.46, 10.97), (3.46, LEDGE), (3.42, LEDGE + .02), (3.02, 18.42)]


def tower():
    for k in range(4):
        with at(k):
            sill = SILL if k in (0, 2) else 12.2; H = arch_hole(.97, sill, 15.45, 1.46); out = m.grow([tuple(p) for p in H], .42)
            drips = [(-W, W, 18.4, .25, 1.6), (-.6, .6, sill, .2, 1.2)]
            wall(-W, W, DEEP, STRING, W, [m.grow([tuple(p) for p in arch_hole(1.09, .30, 4.30, 1.36, 14)], .20)] if k == 0 else []); wall(-W, W, STRING, 18.45, W, [out], drips=drips)
            around([tuple(p) for p in H], REVEAL, W, stone=.6, skip_foot=False)
            slope([(-.97, W - .55, sill + .01), (.97, W - .55, sill + .01), (1.36, W + .05, sill - .34), (-1.36, W + .05, sill - .34)])
            for s in (-1, 1):
                u0, u1 = sorted((s*B0, s*B1)); a0, a1 = sorted((s*(B0 - .05), s*(B1 + .11)))
                pier(a0, a1, W - .05, [(3.87, 1.0), (3.87, 1.80), (3.835, 2.25)] + ([(3.835, 5.90)] if k else [(3.60, 2.27), (3.60, 5.90)]))
                base([(a0, W - .05), (a0, 3.87), (a1, 3.87), (a1, W - .05)]); lip(a0, a1, W - .05, 3.87, 1.80); lip(a0, a1, W - .05, 3.84, 5.92, .08, .22)
                if k == 0: m.solid(rect((a0 + a1)/2, a1 - a0 - .01, 5.66, 5.93), 3.50, 3.82)
                slope([(a0, 3.84, 5.95), (a1, 3.84, 5.95), (u1, 3.78, 6.40), (u0, 3.78, 6.40)])
                for x0, x1, q in ((a0, u0, -1), (a1, u1, 1)): V = np.array([(x0, W - .05, 5.95), (x0, 3.84, 5.95), (x1, 3.78, 6.40), (x1, W - .05, 6.40)]); m.put('HeroStone', V, [(q, 0, .2)]*4, m.quads(1), V[:, 1:]/m.TILE, m.trim(1)[0]*.92)
                pier(u0, u1, W - .05, [(3.78, 6.38), (3.78, 9.86), (3.46, 10.97), (3.46, LEDGE), (3.42, LEDGE + .02), (3.02, 18.42)])
                lip(u0, u1, W - .05, 3.78, 9.86, .07, .2); lip(u0, u1, W - .05, 3.46, LEDGE, .08, .2)
                for z in (10.3, LEDGE + .13): lamp(s*(B0 + B1)/2, 3.60 if z < 12 else 3.43, z, bar=z > 12)
            # the sloping ledge under the window
            moulding([(-B0, W), (B0, W)], [(0, STRING - .20), (.06, STRING - .16), (.06, STRING - .12), (.17, STRING - .04), (.17, STRING + .03), (.10, STRING + .42), (0, STRING + .46)], stone=1.4, caps=False, wet=.3)
            moulding([(-B0, W), (B0, W)], [(0, 17.72), (.05, 17.78), (.05, 17.84), (0, 17.90)], stone=1.4, caps=False)
            window(H, W - .55, sill, 14.66, 5, k)
    corn = [(0, 18.36), (.03, 18.40), (.03, 18.50), (.10, 18.62), (.10, 18.72), (.19, 18.84), (.19, 18.93), (.06, 19.02), (0, 19.02)]
    q = [(-W, -W), (-W, W), (W, W), (W, -W)]
    with at(0):
        moulding(q, corn, closed=True, stone=1.5, wet=.3); level(q, 19.02 - .02)
        for x in (-1, 1):
            for y in (-1, 1): e0, e1 = B0 - .06, 3.02; p = [(x*e0, y*e0), (x*e1, y*e0), (x*e1, y*e1), (x*e0, y*e1)]; p = p if m.area(p) < 0 else p[::-1]; moulding(p, [(o_, z + .007) for o_, z in corn], closed=True, stone=1.2, wet=.3); level(p, 19.012)


def lamp(u, d, z, bar=False):
    """The small floodlights on the ledges."""
    if bar: box(u - .30, u + .30, d - .02, d + .10, z + .05, z + .12, mat='HeroPaint', tone=lin('3c3e40'), bevel=0); [box(u + x - .02, u + x + .02, d - .02, d + .05, z - .10, z + .06, mat='HeroPaint', tone=IRON, bevel=0) for x in (-.2, .2)]
    else: g.turned(u, d, [(.03, z - .28), (.03, z + .02), (.075, z + .06), (.085, z + .22), (.07, z + .24)], 10, False, 'HeroPaint', lin('4a4c4c'))


def rings(uc, zc, R, d, inner, w=.030):
    """Round tracery of thin bars: a flower in the middle, rings of circles round it, one large ring outside."""
    put = lambda p, k=1.: g.inside(np.mean(p, 0), inner) and all(g.inside(q, inner) for q in p) and rib(p, w*k, d - .025, .045 + dice.uniform(0, .006), 'HeroWood', WOOD*dice.uniform(1.0, 1.35), closed=True)
    at_ = lambda r, a: (uc + r*cos(a), zc + r*sin(a)); put(c.arc((uc, zc), R, 0, 350, 35), 1.3); put(foils((uc, zc), R*.17, 6, 30, .42, 3))
    for i in range(6): put(foils(at_(R*.33, pi/6 + i*pi/3), R*.135, 4, 45, .56, 3)); put(c.arc(at_(R*.33, pi/6 + i*pi/3), R*.165, 0, 330, 11))
    for i in range(12): put(c.arc(at_(R*.62, i*pi/6), R*.145, 0, 324, 9)); put(c.arc(at_(R*.86, pi/12 + i*pi/6), R*.115, 0, 315, 7), .9)


def window(H, d, sill, trans, rows, k):
    """A tall window: panes in a wooden frame below, pierced tracery above."""
    P = [tuple(p) for p in H]; lo, hi = np.min(P, 0), np.max(P, 0); h = hi[1] - lo[1]; t = (trans - lo[1])/h
    m.window(P, d + .02, cols=(.25, .5, .75), bars=tuple(t*i/rows for i in range(1, rows)) + (t,), frame=.07, sash=.045, wood=WOOD*.9, kind=DARK, deep=.09)
    box(-.05, .05, d - .06, d + .06, lo[1], trans, mat='HeroWood', tone=WOOD, bevel=0); box(lo[0] + .02, hi[0] - .02, d - .06, d + .07, trans - .05, trans + .05, mat='HeroWood', tone=WOOD, bevel=0)
    w = (hi[0] - lo[0])/1.94; inner = c.closed(m.shrink(P, .05)); R = .84*w; zc = hi[1] - 1.22*w; rings(0, zc, R, d, inner)
    for sg in (-1, 1):
        for x, z in ((.27*w, zc - R - .16*w), (.70*w, zc - R*.66)):
            r = .205*w; rib(c.arc((sg*x, z), r, 0, 342, 19), .036, d - .025, .055, 'HeroWood', WOOD*1.2, closed=True); rib(foils((sg*x, z), r*.90, 4, 45, .56, 5), .026, d - .025, .042, 'HeroWood', WOOD*1.1, closed=True)
    for a in np.radians((28, 50, 72, 108, 130, 152)):
        line = [q for q in (np.array([0, zc]) + (R + x)*np.array([cos(a), sin(a)]) for x in np.linspace(.01, .7, 24)) if g.inside(q, inner)]
        if len(line) > 1: rib([line[0], line[-1]], .03, d - .02, .045, 'HeroWood', WOOD)


def gallery():
    """The row of blind arches round the foot of the belfry, and the four small gabled posts."""
    z0, z1 = 18.98, RAIL
    with at(0):
        for x in (-1, 1):
            for y in (-1, 1): post(x, y)
    for k in range(4):
        with at(k):
            u = 2.05; n = 9; w = 2*u/n; H = [gothic(-u + w*(i + .5), w - .10, z0 + .28, z0 + 1.30, .33, 6) for i in range(n)]
            wall(-u, u, z0, z1, 2.66); plate(rect(0, 2*u, z0, z1 - .20), H, 2.65, 2.82, .012)
            moulding([(-u, 2.66), (u, 2.66)], [(.16, z1 - .28), (.19, z1 - .24), (.19, z1 - .19), (.30, z1 - .08), (.30, z1), (.24, z1 + .035), (-.4, z1 + .05)], stone=1.4, caps=False, wet=.3)
            for i in (-1, 0, 1): box(i*1.36 - .60, i*1.36 + .60, 3.00, 3.07, 19.09, 19.15, mat='HeroPaint', tone=lin('4a4c4e'), bevel=0)
            for u_ in (-1.35, 1.35): lamp(u_, 2.78, 21.42)
    with at(0): level([(-2.7, -2.7), (2.7, -2.7), (2.7, 2.7), (-2.7, 2.7)], z1 - .02, tone=LEAD)


def post(x, y):
    e0, e1 = 2.03, 2.84; mid = (e0 + e1)/2; h = (e1 - e0)/2; u, d = x*mid, y*mid; z0 = 18.98
    box(u - h, u + h, d - h, d + h, z0, 21.0, bevel=0)
    moulding([(u - h, d + h), (u + h, d + h), (u + h, d - h), (u - h, d - h)], [(0, z0), (.06, z0), (.06, z0 + .16), (0, z0 + .24)], closed=True, stone=1.)
    for k in range(4):
        with m.at(u, -d, k):
            G = [(-h - .06, 20.93), (h + .06, 20.93), (0, 21.70)]; N = gothic(0, .34, z0 + .34, 20.5, .30, 6)
            plate([(-h, z0 + .22), (h, z0 + .22), (h, 20.95), (0, 21.62), (-h, 20.95)], [N], h - .01, h + .07, .01)
            edge([G[1], G[2], G[0]], [(-.10, 0), (-.08, .05), (0, .07), (0, -h*.9)], h + .06, shut=False, ends=True)
            m.solid([(u_, z - .02 - .003*k) for u_, z in G], 0, h + .05)
    g.turned(u, d, [(h*1.05, 21.2), (.20, 22.1), (.085, 22.72), (.075, 22.76)], 4, True); finial(u, d, 22.70, 1.06, .11)


def belfry():
    B = (AP + A)/sqrt(2); h2 = (AP - A)/sqrt(2)
    for k in range(8):
        wide = k % 2 == 0; half, d, top = (A, AP, PEAK) if wide else (h2, B, PEAK2); z0 = RAIL - .1
        with at(k/2):
            if wide: H = arch_hole(.80, 21.86, 26.59, 1.35); prof = [(o*1.05, e*1.05) for o, e in REVEAL]; wide_ = .43*1.05
            else: H = arch_hole(.36, 21.9, 26.2, .55, 8); prof = [(0, -.20), (.04, -.17), (.04, -.08), (.10, -.03), (.10, .0)]; wide_ = .065
            blocks([(-half, z0), (half, z0), (half, VALLEY), (0, top - .12), (-half, VALLEY)], [m.grow([tuple(p) for p in H], wide_)], d, COURSE, length=(.38, .95), drips=[(-half, half, VALLEY, .18, 2.2)]); around([tuple(p) for p in H], prof, d, stone=.6, skip_foot=False)
            for s in (-1, 1): m.turned(s*half, d - .02, [(.055, z0), (.055, VALLEY - .15)], 8, False)
            f = .13 if wide else .10; e = [(half + .08, VALLEY - .14), (0, top + .02), (-half - .08, VALLEY - .14)]
            edge(e, [(-f*1.7, 0), (-f*1.6, .05), (-f*.7, .08), (-f*.5, .13), (0, .14), (0, -.88 if wide else -.30)], d, shut=False, ends=True, stone=.9)
            m.solid([(-half - .05, VALLEY - .15), (half + .05, VALLEY - .15), (0, top - .02)], .75 if wide else 1.1, d - (.84 if wide else .24), 'HeroZinc', LEAD*1.25)
            for s in (-1, 1): buds((s*(half + .08), VALLEY - .14), (0, top + .02), d + .02, 4 if wide else 3, 1.08 if wide else .95, s)
            finial(0, d - .02, top - .02, 1.62, .15)
            if wide:
                sheet_ = [foils((.255*cos(a), 29.12 + .255*sin(a)), .165, 3, np.degrees(a), .56, 4) for a in np.arange(6)*pi/3 + pi/2]; ring = c.closed(c.arc((0, 29.12), .50, 0, 345, 24)); plate(ring, sheet_ + [c.arc((0, 29.12), .07, 0, 300, 6)], d - .01, d + .05, .008)
                slope([(-.80, d - .58, 21.87), (.80, d - .58, 21.87), (1.2, d + .02, 21.60), (-1.2, d + .02, 21.60)]); louvre(H, d - .56)
                box(-.62, .62, d - .1, d - .03, 21.80, 21.87, mat='HeroPaint', tone=lin('4a4c4e'), bevel=0)
            else: sheet(m.grow([tuple(p) for p in H], .02), [], d - .20)


def louvre(H, d):
    """Wooden slats, and a star of bars over them."""
    P = [tuple(p) for p in H]; z0, zt, top = 21.86, 26.16, 27.94; back = m.clip(P, (0, zt), (1, zt), True)
    m.flat([(-.8, z0), (.8, z0), (.8, zt), (-.8, zt)], d - .10, 'HeroWood', WOOD*.12)
    for a, e in ((-.80, -.72), (-.035, .035), (.72, .80)): box(a, e, d - .11, d + .03, z0, zt, mat='HeroWood', tone=WOOD, bevel=0)
    for z in (z0 + .05, 23.90, zt): box(-.80, .80, d - .11, d + .035, z - .05, z + .05, mat='HeroWood', tone=WOOD*1.05, bevel=0)
    Z = [z for z in np.arange(z0 + .14, zt - .12, .135) if abs(z - 23.9) > .11]; V, N, C = [], [], []
    for u0, u1 in ((-.72, -.035), (.035, .72)):
        for z in Z:
            t = WOOD*dice.uniform(.75, 1.5)*np.array([1, dice.uniform(.94, 1.03), dice.uniform(.9, 1.1)]); w = dice.normal(0, .006); q = np.array([(u0, d + .015, z + w), (u1, d + .015, z - w), (u1, d - .075, z + .10 - w), (u0, d - .075, z + .10 + w)]); lo = q[[0, 1]] - [0, 0, .022]
            V += [*q, lo[0], lo[1], q[1], q[0], (u0, d - .075, z + .075), (u1, d - .075, z + .075), lo[1], lo[0]]; N += [(0, .72, .69)]*4 + [(0, 1, 0)]*4 + [(0, -.6, -.8)]*4; C += [t]*8 + [t*.4]*4
    m.put('HeroWood', V, N, m.quads(len(V)//4), np.array(V)[:, [0, 2]], np.array(C))
    m.window(back, d + .01, cols=(), bars=(), frame=.06, wood=WOOD, kind=DARK, deep=.08); zc, R = zt + .72, .60
    star = [(R*cos(pi/2 + tau*i*3/8), zc + R*sin(pi/2 + tau*i*3/8)) for i in range(8)]; rib(star, .035, d - .03, .06, 'HeroWood', WOOD*1.1, closed=True)
    for r in (R, R*.40): rib(c.arc((0, zc), r, 0, 337.5, 15), .035, d - .035, .055, 'HeroWood', WOOD*1.1, closed=True)
    for s in (-1, 1): rib(c.arc((s*.62, zt + .17), .10, 0, 315, 7), .03, d - .035, .055, 'HeroWood', WOOD*1.1, closed=True)


def spire():
    ap = lambda z: .51 + .168*(40.75 - z); hf = lambda z: .32 + .088*(40.75 - z); z0, z1 = 28.5, 40.75
    ring = lambda z: [(x, y) for q in range(4) for x, y in [(-hf(z), ap(z)), (hf(z), ap(z))] for x, y in [(x*cos(-q*pi/2) - y*sin(-q*pi/2), x*sin(-q*pi/2) + y*cos(-q*pi/2))]]
    with at(0):
        lo, hi = ring(z0), ring(z1)
        for i in range(8):
            j = (i + 1) % 8; metal([(*lo[i], z0), (*lo[j], z0), (*hi[j], z1), (*hi[i], z1)]); tube([(*[(x + (y - x)*t)*1.004 for x, y in zip(lo[i], hi[i])], z0 + (z1 - z0)*t) for t in (0, .5, 1)], .032, 6, 'HeroZinc', ZINC*1.08)
        # the bell at the top, eight-sided, with the gilded rod
        k = 1/cos(pi/8)*1.02; turn = lambda R, tone: g.turned(0, 0, [(r*k, z) for r, z in R], 8, True, 'HeroZinc', tone)
        turn([(.47, 40.55), (.62, 40.70), (.63, 40.98), (.55, 41.12), (.62, 41.20), (.64, 41.28), (.50, 41.38), (.48, 41.72), (.58, 41.86), (.63, 41.92), (.63, 42.10), (.60, 42.26), (.30, 42.42), (.12, 42.50)], LEAD)
        g.turned(0, 0, [(.115, 42.44), (.105, 42.6), (.055, 44.55), (.075, 44.58), (.075, 44.64), (.03, 44.68)], 4, True, 'HeroGold', GOLD)
        with m.at(0, 0, 0): around([tuple(p) for p in c.arc((0, 44.87), .115, 0, 345, 20)], [(0, -.035), (.02, -.05), (.07, 0), (.02, .05), (0, .035), (0, -.035)], 0, 'HeroGold', False, GOLD); rib([(-.06, 44.80), (0, 44.92), (.06, 44.80)], .02, -.01, .02, 'HeroGold', GOLD)
        for i in range(32): a = tau*(i + .5)/32; r = .44 if i % 2 else .37; tube([(.17*cos(a), .012*(-1)**i, 44.87 + .17*sin(a)), (r*cos(a), .03*(-1)**i, 44.87 + r*sin(a))], .0055, 3, 'HeroGold', GOLD*.5)
    for q in range(4):
        with at(q):          # the small dark dormers
            z, h, w = 33.65, 1.10, .31; d = ap(z) + .16; out = [(-w, z), (w, z), (0, z + h)]; m.solid(out, ap(z + h) - .1, d, 'HeroZinc', ZINC*.7); m.flat([(-w*.62, z + .07), (w*.62, z + .07), (0, z + h*.80)], d + .004, 'HeroPaint', IRON*.4)
            edge([out[1], out[2], out[0]], [(-.05, 0), (-.04, .04), (.03, .04), (.03, -.5)], d, 'HeroZinc', ZINC*1.05, shut=False, ends=True); box(-w - .05, w + .05, d - .4, d + .07, z - .05, z + .02, mat='HeroZinc', tone=ZINC*.8, bevel=0)


def metal(P, row=.285, length=.46):
    """Sheets of zinc in rows, each row over the one below, on a flat face with four corners: two below, two above."""
    P = np.array(P, float); a, b_, c_, d_ = P; n = np.cross(b_ - a, d_ - a); n /= np.linalg.norm(n); n = -n if n[2] < 0 else n; h = np.linalg.norm((c_ + d_)/2 - (a + b_)/2); k = max(1, round(h/row)); V, N, F, C, o = [], [], [], [], 0
    m.put('HeroZinc', P - n*.012, [n]*4, m.quads(1), P[:, :2], ZINC*.45); shift = 0
    for i in range(k):
        t0, t1 = i/k, (i + 1)/k; l0, r0, l1, r1 = a + (d_ - a)*t0, b_ + (c_ - b_)*t0, a + (d_ - a)*t1, b_ + (c_ - b_)*t1; w = np.linalg.norm(r0 - l0); x = -length*(.5 if i % 2 else 0)
        while x < w:
            f0, f1 = max(0, x + .004)/w, min(w, x + length - .004)/w; x += length
            if f1 - f0 < 1e-3: continue
            q = np.array([l0 + (r0 - l0)*f0 + n*.014, l0 + (r0 - l0)*f1 + n*.014, l1 + (r1 - l1)*f1 + n*.002, l1 + (r1 - l1)*f0 + n*.002]); tone = ZINC*dice.normal(1, .055)*(.90 if dice.random() < .08 else 1)
            down = (l0 - l1)/np.linalg.norm(l0 - l1); V += [*q, q[0], q[1], q[1] - n*.024, q[0] - n*.024]; tilt = n + dice.normal(0, .012, 3); N += [tilt]*4 + [down]*4; F += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o + 4, o + 5, o + 6), (o + 4, o + 6, o + 7)]; C += [tone]*4 + [tone*.35]*4; o += 8
    V = np.array(V); m.put('HeroZinc', V, N, F, V[:, :2], np.array(C))


# --- the door -------------------------------------------------------------------------------------------------------------------------------------------
def portal():
    dg, back = 3.73, 2.72; H = arch_hole(1.09, .64, 4.30, 1.36, 14); P = [tuple(p) for p in H]
    prof = [(0, -1.01), (0, -.90), (.045, -.85), (.10, -.86), (.10, -.74), (.15, -.68), (.17, -.62), (.23, -.62), (.23, -.52), (.28, -.45), (.31, -.40), (.37, -.41), (.37, -.31), (.42, -.24), (.46, -.19), (.52, -.20), (.52, -.10), (.58, -.03), (.66, .035), (.74, .04), (.76, 0)]
    with at(0):
        foot, peak, half = 5.22, 9.18, 1.92; big = m.grow(P, .755); big = np.array([(u, max(z, .60)) for u, z in big])
        g.sheet([(-1.94, .62), (-1.86, .62)] + [tuple(p) for p in arch_line(big)] + [(1.86, .62), (1.94, .62), (1.94, foot - .02), (0, peak - .10), (-1.94, foot - .02)], [], dg, tone=m.TRIM*.98)
        around(P, prof, dg, stone=.62)
        foot_ = [(.18, DEEP), (.18, .80), (.16, .84), (.16, .90), (.09, 1.02), (.09, 1.62), (.15, 1.70), (.15, 1.78), (.09, 1.83), (.0, 2.24)]
        moulding([(1.07, back - .1), (1.07, 2.86), (1.90, dg - .02), (1.96, dg - .02)], foot_, stone=.8, wet=.2); moulding([(-1.96, dg - .02), (-1.90, dg - .02), (-1.07, 2.86), (-1.07, back - .1)], foot_, stone=.8, wet=.2)
        edge([(half + .12, foot - .16), (0, peak + .06), (-half - .12, foot - .16)], [(-.30, 0), (-.29, .05), (-.17, .06), (-.15, .11), (-.03, .13), (0, .13), (0, -.85)], dg, shut=False, ends=True, stone=1.0)
        F = field(big, half, foot, peak); T3 = [foils((.235*cos(a), 7.42 + .235*sin(a)), .20, 3, np.degrees(a), .56, 7) for a in (pi/2, pi/2 + tau/3, pi/2 + 2*tau/3)]
        edge(F, [(-.09, 0), (-.08, .03), (-.02, .035), (0, 0)], dg)
        for a in (pi/2, pi/2 + tau/3, pi/2 + 2*tau/3): plate(c.closed(c.arc((.235*cos(a), 7.42 + .235*sin(a)), .262, 0, 345, 24)), [foils((.235*cos(a), 7.42 + .235*sin(a)), .215, 3, np.degrees(a), .56, 7)], dg - .005, dg + .045 + .002*a, .008)
        for s in (-1, 1): buds((s*(half + .12), foot - .16), (0, peak + .06), dg - .12, 4, 1.25, s, (.30, .90))
        finial(0, dg - .25, peak, 1.90, .17)
        for s in (-1, 1): panel(s)
        for i, (z, d) in enumerate(((.16, 4.05), (.32, 3.79), (.48, 3.53), (.64, 3.27))): g.terrace([(-1.89, 2.6), (1.89, 2.6), (1.89, d), (-1.89, d)], DEEP if i == 0 else z - .19, z, tone=m.TRIM*dice.uniform(.80, .92))
        # blind arches above, behind the gable
        w = 2*B0/6; plate([(-B0, 4.9), (-1.32, 4.9), (-1.32, 5.80), (1.32, 5.80), (1.32, 4.9), (B0, 4.9), (B0, STRING - .16), (-B0, STRING - .16)], [g.trefoil_light(-B0 + w*(i + .5), w - .13, 5.2 if i in (0, 5) else 5.95, 9.12) for i in range(6)], W - .01, W + .10, .012)
        leaves(H, back)


def arch_line(big):
    """The outer line of the arch from its left foot over the tip to its right foot."""
    p = c.closed(big); lo = p[:, 1].min() + .03; q = [x for x in p if x[1] > lo]; q.sort(key=lambda x: x[0]); a = [(q[0][0], .62)]; return np.array(a + [tuple(x) for x in q] + [(q[-1][0], .62)])


def field(big, half, foot, peak):
    """The sunk field between the arch and the gable."""
    top = [tuple(x) for x in arch_line(big) if x[1] > 5.55]; k = (peak - foot)/half; return c.closed([(x, z + .12) for x, z in top] + [(0, peak - .95)])


def panel(s):
    """The front of a buttress beside the door: two thin columns, a niche, a gable."""
    a, e = B0 - .05, B1 + .11; mid, h = s*(a + e)/2, (e - a)/2; d = 3.83
    N = gothic(mid, 2*h - .40, 2.27, 4.72, .52, 9); plate([(mid - h, 2.253), (mid + h, 2.253), (mid + h, 5.20), (mid, 6.02), (mid - h, 5.20)], [N], 3.601, d, .012)
    pr = [(-.10, 0), (-.09, .05), (-.02, .07), (0, .07), (0, -.35)]; edge([(mid + h + .10, 5.12), (mid, 6.13), (mid - h - .10, 5.12)], pr, d, shut=False, ends=True); m.solid([(mid - h - .08, 5.12), (mid + h + .08, 5.12), (mid, 6.09)], 3.4, d - .012)
    plate([(mid - .10, 5.52), (mid + .10, 5.52), (mid, 5.72)], [], d - .01, d + .02, .006)
    for q in (-1, 1): u = mid + q*(h - .11); m.turned(u, d + .01, [(.10, 2.24), (.10, 2.36), (.075, 2.42), (.075, 3.98)], 8, False); boxes([(u, d + .01, 4.02), (u, d + .01, 4.09), (u, d + .01, 4.16)], [(.19, .19, .06), (.24, .24, .06), (.29, .29, .07)])


def leaves(H, d):
    """Two leaves of dark wood with iron bars before the glass, and two pointed lights over them."""
    P = [tuple(p) for p in H]; z0, zt = .64, 3.19; dk = WOOD*.26; m.window(P, d - .06, cols=(), bars=(), frame=.05, wood=dk, kind=DARK, deep=.05)
    head = m.clip(P, (0, zt), (1, zt), True); L = [gothic(s*.50, .76, zt + .20, 3.95, 1.05, 9) for s in (-1, 1)]; L = [np.array(m.clip([tuple(x) for x in q], *cut, True)) for q, cut in zip(L, (((0, 0), (0, 1)), ((0, 1), (0, 0))))]
    inn = c.closed(m.shrink(P, .13)); L = [cutin(q, inn) for q in L]; plate(head, L, d - .08, d + .03, .01, 'HeroWood', dk); box(-1.09, 1.09, d - .08, d + .10, zt - .06, zt + .09, mat='HeroWood', tone=dk*1.2, bevel=.01)
    for q in L: lace(q, d - .02)
    for s in (-1, 1):
        a, e = sorted((s*.02, s*1.10)); g_ = rect((a + e)/2, e - a - .34, 1.72, zt - .22); plate([(a, z0 + .02), (e, z0 + .02), (e, zt - .06), (a, zt - .06)], [g_], d - .08, d + .04, .012, 'HeroWood', dk); lace(c.closed(g_), d - .01, .16)
        mid = (a + e)/2; plate(rect(mid, e - a - .20, z0 + .12, 1.52), [], d + .03, d + .065, .015, 'HeroWood', dk*1.1)
        for i in range(3): w = pi/2 + tau*i/3; rib(c.arc((mid + .13*cos(w), 1.14 + .13*sin(w)), .17, 0, 340, 18), .028, d + .06, .022 + .004*i, 'HeroWood', dk*1.5, closed=True)
        tube([(s*.10, d + .10, 1.62), (s*.52, d + .10, 1.62)], .014, 6, 'HeroGold', lin('6b5a3a')); boxes([(s*.10, d + .07, 1.62), (s*.52, d + .07, 1.62)], (.03, .08, .03), 'HeroGold', lin('6b5a3a'))
    box(-.035, .035, d + .02, d + .10, z0 + .02, zt - .05, mat='HeroWood', tone=dk*1.3, bevel=.008)


def cutin(q, inn):
    p = [tuple(x) for x in c.closed(q)]
    for a, e in zip(inn, np.roll(inn, -1, 0)): p = m.clip(p, a, e, True)
    return c.closed(np.array(p))


def lace(q, d, step=.15):
    """Iron bars and rings in an opening."""
    q = c.closed(q); lo, hi = q.min(0), q.max(0); E = list(zip(q, np.roll(q, -1, 0)))
    def span(ax, v): x = [a[1 - ax] + (v - a[ax])/(e[ax] - a[ax])*(e[1 - ax] - a[1 - ax]) for a, e in E if (a[ax] - v)*(e[ax] - v) < 0]; return (min(x), max(x)) if len(x) > 1 else None
    n = max(3, round((hi[0] - lo[0])/step))
    for u in np.linspace(lo[0], hi[0], n + 2)[1:-1]:
        s = span(0, u + 1e-5)
        if s: tube([(u, d, s[0]), (u, d, s[1])], .009, 4, 'HeroPaint', IRON)
    for i, z in enumerate(np.arange(lo[1] + step*.7, hi[1] - .05, step*1.7)):
        s = span(1, z)
        if s: tube([(s[0], d + .012, z), (s[1], d + .012, z)], .008, 4, 'HeroPaint', IRON); w = (s[1] - s[0]); k = max(1, int(w/.13)); [rib(c.arc((s[0] + w*(j + .5)/k, z + .075), .048, 0, 315, 7), .012, d + .004, .012, 'HeroPaint', IRON, closed=True) for j in range(k) if span(1, z + .13) and span(1, z + .13)[0] < s[0] + w*(j + .5)/k - .05 and span(1, z + .13)[1] > s[0] + w*(j + .5)/k + .05]


# --- side rooms, hall ----------------------------------------------------------------------------------------------------------------------------------------
HOOD = [(0, -.24), (.04, -.20), (.04, -.10), (.10, -.04), (.13, .05), (.19, .05), (.20, 0)]
EAVES = lambda z: [(0, z - .34), (.05, z - .30), (.05, z - .22), (.13, z - .13), (.17, z - .06), (.17, z), (0, z + .02)]


def light(H, d, rows, trans=None, cols=(.25, .5, .75), hood=HOOD, tint=.9):
    P = [tuple(p) for p in H]; around(P, hood, d, stone=.6, skip_foot=False); lo, hi = np.min(P, 0), np.max(P, 0); t = ((trans or hi[1]*.75 + lo[1]*.25) - lo[1])/(hi[1] - lo[1])
    m.window(P, d + hood[0][1] + .02, cols=cols, bars=tuple(t*i/rows for i in range(1, rows + 1)), frame=.06, sash=.04, wood=WOOD*tint, kind=DARK, deep=.08)


def tracery(H, d, spring):
    """The head of a hall window: four pointed lights, two trefoils, a flower with six leaves."""
    P = [tuple(p) for p in H]; lo, hi = np.min(P, 0), np.max(P, 0); u, w = (lo[0] + hi[0])/2, hi[0] - lo[0]; q = m.clip([tuple(x) for x in m.shrink(P, .03)], (0, spring), (1, spring), True); inn = c.closed(m.shrink(P, .07)); r = w*.205; zc = hi[1] - w*.37
    L = [gothic(u + w*x, w*.185, spring + .05, spring + .22*w, w*.15, 5) for x in (-.36, -.125, .125, .36)]; L += [foils((u, zc), r, 6, 30, .40, 5)] + [foils((u + s*w*.235, spring + w*.50), w*.105, 3, 90, .56, 5) for s in (-1, 1)]
    plate(q, [cutin(x, inn) if i < 4 else x for i, x in enumerate(L)], d - .05, d + .04, 0, 'HeroWood', WOOD*.95)


def sides():
    for s, k in SIDES:
        with at(0):          # the front of the side room
            a, e = sorted((s*2.9, s*AX)); X = [s*4.95, s*5.70]; lights = [gothic(x, .49, 6.98, 8.12, .51, 8) for x in X]; blind = gothic(s*5.29, 1.12, 2.08, 5.00, .73, 10)
            wall(a, e, DEEP, AEAVE, -AY, [m.grow([tuple(p) for p in q], .10) for q in lights] + [m.grow([tuple(p) for p in blind], .10)], drips=[(a, e, AEAVE, .2, 1.4)])
            for q in lights: light(q, -AY, 4, 8.0, (.5,), [(0, -.26), (.03, -.22), (.03, -.10), (.07, -.03), (.085, .05), (.12, .05), (.125, 0)])
            around([tuple(p) for p in blind], [(0, -.24), (.03, -.21), (.03, -.10), (.07, -.05), (.12, 0)], -AY, skip_foot=False); m.flat([(s*5.29 - .60, 2.0), (s*5.29 + .60, 2.0), (s*5.29 + .60, 5.75), (s*5.29 - .60, 5.75)], -AY - .24)
            sill(s*5.29, .76, 2.10, -AY, .24); ends = sorted((s*3.7, s*(AX - .70)))
            moulding([(ends[0], -AY), (ends[1], -AY)], [(0, 6.10), (.05, 6.13), (.05, 6.18), (0, 6.24)], caps=False, stone=1.4)
            c0, c1 = sorted((s*3.55, s*(AX - .72))); arcade(c0, c1, AEAVE - .32, 8.95, 5, -AY, .10, .10, .55, True)
            p0, p1 = sorted((s*(AX - .72), s*AX)); pier(p0, p1, -AY - .001, [(-AY + .50, 1.), (-AY + .50, 1.80), (-AY + .42, 2.25), (-AY + .42, 6.30), (-AY + .28, 6.75), (-AY + .28, 8.55), (-AY + .001, 9.35)]); lip(p0, p1, -AY, -AY + .50, 1.80); lip(p0, p1, -AY, -AY + .42, 6.30); lip(p0, p1, -AY, -AY + .28, 8.55); lamp((p0 + p1)/2, -AY + .44, 6.45, True)
            q = [(p0, -AY + .50), (p1, -AY + .50)]; m.solid(rect((a + e)/2, e - a - .1, DEEP, .97), -AY - .15, -AY - .03, 'HeroStone', m.MORTAR); base([(a, -AY), (p0, -AY), *q, (p1, -AY)] if s > 0 else [(p0, -AY), *q, (p1, -AY), (e, -AY)]); moulding([(a, -AY), (e, -AY)], EAVES(AEAVE), stone=1.4, mitre=False, wet=.25)
        with at(k):          # its long side; u runs to the back on the right side of the church and to the front on the left
            y0, y1 = sorted((s*AY, s*NY)); H = gothic(s*1.45, 1.10, 2.84, 5.55, .87, 10)
            wall(y0, y1, DEEP, AEAVE, AX, [m.grow([tuple(p) for p in H], .165)], drips=[(y0, y1, AEAVE, .22, 1.5), (s*1.45 - .5, s*1.45 + .5, 2.8, .2, 1.)]); light(H, AX, 6, 5.45); tracery(H, AX - .22, 5.45); sill(s*1.45, .66, 2.86, AX, .22)
            a0, a1 = sorted((s*(AY + .08), s*(NY - .02))); arcade(a0, a1, AEAVE - .32, 8.95, 7, AX, .10, .10, .55, True); base([(y0, AX), (y1, AX)]); moulding([(y0, AX), (y1, AX)], EAVES(AEAVE), stone=1.4, wet=.25)
        # its roof: two sides of a low pyramid that leans on tower and hall
        with at(0):
            o = .34; z = AEAVE + .04; E = (s*(AX + o), -AY + o, z); top = (s*2.6, -NY - .05, 12.30); F = (s*2.6, -AY + o, z); G = (s*(AX + o), -NY - .05, z); m.put('HeroRoof', *closed_roof([E, F, top, G], z - .06), CLAY[1]*.5); tiles([F, E, top]); tiles([E, G, top]); m.tube([tuple(np.array(E) + [0, 0, .05]), tuple(np.array(top) + [0, 0, .05])], .10, 8, 'HeroRoof', CLAY[0]*.9)
            gutter([F, E, G], s); pipe(s*(AX - .02), AY + .52, AEAVE, s)


def closed_roof(P, low):
    """A dark closed body under the tiles: the outline of the roof pulled a little down."""
    P = np.array(P, float); Q = P.copy(); Q[:, 2] -= .05; L = P.copy(); L[:, 2] = low; V, N, F = [], [], []; mid = P.mean(0)
    def face(p, look): b_ = len(V); V.extend(p); N.extend([look]*len(p)); F.extend([(b_, b_ + i, b_ + i + 1) for i in range(1, len(p) - 1)])
    E, Fr, top, G = Q; n = lambda a, b_, c_: (lambda v: v/np.linalg.norm(v)*(1 if v[2] > 0 else -1))(np.cross(b_ - a, c_ - a)); face([E, Fr, top], n(E, Fr, top)); face([E, G, top], n(E, G, top)); face(list(L), (0, 0, -1.))
    for i in range(4):
        j = (i + 1) % 4; d = Q[j] - Q[i]; k = np.array([d[1], -d[0], 0]); k = k/max(np.linalg.norm(k), 1e-9); k = k if k@(Q[i] - mid) > 0 else -k; face([Q[i], Q[j], L[j], L[i]], k)
    return np.array(V), np.array(N), F, np.array(V)[:, :2]/m.TILE


def sill(u, half, z, d, deep):
    """A steep sloping sill that stands out a little, with a ledge below."""
    slope([(u - half + .1, d - deep, z + .02), (u + half - .1, d - deep, z + .02), (u + half, d + .10, z - .40), (u - half, d + .10, z - .40)]); m.solid([(u - half, z - .52), (u + half, z - .52), (u + half, z - .395), (u - half, z - .395)], d - .02, d + .10)
    for s in (-1, 1): V = np.array([(u + s*half, d - .02, z - .40), (u + s*half, d + .10, z - .40), (u + s*(half - .1), d - deep, z + .02), (u + s*(half - .1), d - .02 - deep, z - .4)]); m.put('HeroStone', V[:3], [(s, 0, .2)]*3, [(0, 1, 2)], V[:3, 1:]/m.TILE, m.trim(1)[0]*.9)


def gutter(P, s):
    P = [np.array(p, float) for p in P]; tube([tuple(p + [0, 0, -.03]) for p in through(P)], .075, 8, 'HeroPaint', IRON)
def through(P):
    """The same line with a tight pair of points at each corner, so that a pipe keeps its width there."""
    out = [P[0]]
    for a, q, e in zip(P[:-2], P[1:-1], P[2:]): out += [q + (a - q)/np.linalg.norm(a - q)*.06, q, q + (e - q)/np.linalg.norm(e - q)*.06]
    return out + [P[-1]]
def pipe(x, y, z, s):
    """A black rain pipe down a long side. x: the wall, y: from the middle of the tower to the back."""
    d = -y; tube([(x + s*.36, d, z), (x + s*.34, d, z - .12), (x + s*.12, d, z - .75), (x + s*.10, d, z - .95), (x + s*.10, d, z - 4.), (x + s*.10, d, .75), (x + s*.13, d, .55), (x + s*.22, d, .45)], .055, 8, 'HeroPaint', IRON)
    boxes([(x + s*.06, d, h) for h in np.arange(1.6, z - 1.2, 2.1)], (.12, .15, .05), 'HeroPaint', IRON)


def tiles(P, row=.345, wide=.232):
    """Red roof tiles with a wave, row over row, on a flat face: its first two corners are the lower edge."""
    P = np.array(P, float); a, b_ = P[0], P[1]; r = (b_ - a)/np.linalg.norm(b_ - a); n = np.cross(r, P[2] - a); n /= np.linalg.norm(n)
    if n[2] < 0: n = -n
    s = np.cross(n, r); s = s if s[2] > 0 else -s; q = np.stack([(P - a)@r, (P - a)@s], 1); hi = q.max(0); lo = q.min(0); k = np.array([0, .25, .5, .75, 1.]); wave = np.array([.012, .046, .034, .010, .012]); VV, NN, FF, CC, UU, o = [], [], [], [], [], 0
    E = [(q[i], q[(i + 1) % len(q)]) for i in range(len(q))]
    def span(y): x = [u[0] + (y - u[1])/(v[1] - u[1])*(v[0] - u[0]) for u, v in E if (u[1] - y)*(v[1] - y) <= 0 and abs(u[1] - v[1]) > 1e-9]; return (min(x), max(x)) if len(x) > 1 else (0, 0)
    for j in range(int(np.ceil(hi[1]/row))):
        y0, y1 = j*row, min((j + 1)*row + .05, hi[1]); x0, x1 = span(min(y0 + .001, hi[1] - .001)); e0, e1 = span(max(min(y1, hi[1] - .002), .001)); L = min(x0, e0) + .004*(j % 2) if len(P) == 4 else x0; R = max(x1, e1) - .004*(j % 2) if len(P) == 4 else x1; cnt = max(1, round((R - L)/wide)); w = (R - L)/cnt
        if R - L < .05: continue
        i = np.arange(cnt); X = L + (i[:, None] + k)*w; F_ = lambda y: np.clip(X, span(y)[0], span(y)[1]) if len(P) == 3 else X; X1 = F_(max(min(y1, hi[1] - .002), .001)); lift = dice.normal(0, .003, (cnt, 1))*np.array([0, 1, 1.3, 1, 0]); up0, up1 = wave + .030 + lift, wave*.9 + .004 + lift
        V0 = a + X[..., None]*r + y0*s + up0[..., None]*n; V1 = a + X1[..., None]*r + y1*s + up1[..., None]*n; low = a + X[..., None]*r + (y0 + .004)*s - .012*n; tn = np.array([.9, .1, -.65, -.4, .5])*.55; Nn = n + tn[None, :, None]*r; T_ = np.array(CLAY)[dice.integers(0, len(CLAY), cnt)]*dice.normal(1, .07, cnt)[:, None]
        V = np.stack([V0, V1, V0, low], 1); N = np.stack([np.broadcast_to(Nn, V0.shape), np.broadcast_to(Nn, V0.shape), np.broadcast_to(-s, V0.shape), np.broadcast_to(-s, V0.shape)], 1); C = np.repeat(np.repeat(T_[:, None, None], 4, 1), 5, 2)*np.array([1, .92, .45, .35])[None, :, None, None]
        f = np.array([t for z in (0, 10) for x in range(4) for t in ((z + x, z + x + 1, z + x + 6), (z + x, z + x + 6, z + x + 5))]); VV.append(V.reshape(-1, 3)); NN.append(N.reshape(-1, 3)); CC.append(C.reshape(-1, 3)); FF.append((f[None] + i[:, None, None]*20).reshape(-1, 3) + o); o += cnt*20
        for g_, c_, look in ((0, 0, -r), (-1, 4, r)):          # the end of the row is closed
            below = V1[g_, c_] - (up1[g_, c_] + .012)*n; VV.append(np.array([V0[g_, c_], V1[g_, c_], below, low[g_, c_]])); NN.append(np.array([look]*4)); CC.append(np.array([T_[g_]*.6]*4)); FF.append(np.array([(0, 1, 2), (0, 2, 3)]) + o); o += 4
    V = np.concatenate(VV); m.put('HeroRoof', V, np.concatenate(NN), np.concatenate(FF), np.stack([V@r, V@s], 1)/m.TILE, np.concatenate(CC))


def hall():
    long = NE - NY
    for s, k in SIDES:
        with at(k):
            y0, y1 = sorted((s*NY, s*NE)); Hs = [gothic(s*y, 1.34, 2.93, 6.85, 1.22, 11) for y in WIN]
            wall(y0, y1, DEEP, EAVE, NX, [m.grow([tuple(p) for p in H], .27) for H in Hs], drips=[(y0, y1, EAVE, .22, 1.8)] + [(s*y - .7, s*y + .7, 2.4, .18, 1.2) for y in WIN])
            for H, y in zip(Hs, WIN): light(H, NX, 7, 6.35, hood=[(0, -.42), (.04, -.38), (.04, -.26), (.10, -.20), (.10, -.11), (.17, -.04), (.21, .06), (.28, .06), (.30, 0)]); tracery(H, NX - .40, 6.35); sill(s*y, .92, 2.95, NX, .40)
            for i, y in enumerate(BUT):
                a, e = sorted((s*(y - .39), s*(y + .39))); D = NX + .54; pier(a, e, NX - .02, [(D, 1.), (D, 1.80), (D - .08, 2.25), (D - .08, 5.90), (D - .26, 6.45), (D - .26, 9.30), (NX + .001, 9.95)])
                for d, z in ((D, 1.80), (D - .08, 5.90), (D - .26, 9.30)): lip(a, e, NX, d, z)
                lamp(s*y, D - .07, 6.02, True); base([(a, NX - .02), (a, D), (e, D), (e, NX - .02)])
            base([(y0, NX), (y1, NX)])
            for p, q in zip(BUT[:-1], BUT[1:]): a, e = sorted((s*(p + .39), s*(q - .39))); arcade(a, e, EAVE - .32, 10.05, 7, NX, .14, .13, .62)
            moulding([(y0, NX), (y1, NX)], EAVES(EAVE), stone=1.5, wet=.25, mitre=False)
            for y in (WIN[0] - 1.9, WIN[1] + 1.9 - BAY*.0): lantern(s*y, NX)
        with at(0):
            for y in (BUT[0] + .52, BUT[3] + .52): pipe(s*(NX + .0), y, EAVE - .02, s)
    slopeof = lambda u: EAVE + (RIDGE - EAVE)*(1 - abs(u)/NX)
    for k, d in ((0, -NY), (2, NE)):
        with at(k):
            G = [(-NX, DEEP), (NX, DEEP), (NX, EAVE + .125), (0, RIDGE + .125), (-NX, EAVE + .125)]; H = [] if k == 0 else [c.closed(c.arc((0, 13.2), .95, 0, 350, 30))]
            blocks(G, H, d, COURSE, length=(.38, .95)); 
            for s in (-1, 1):
                a, e = sorted((s*(3.0 if k == 0 else .1), s*(NX - .80))); arcade(a, e, lambda u: slopeof(u) - .42, lambda u: slopeof(u) - 1.62, 7 if k == 0 else 10, d, .14, .13, .62)
                edge([(s*NX, EAVE + .08), (0, RIDGE + .08)][::s], [(-.44, 0), (-.42, .05), (-.30, .06), (-.20, .16), (-.02, .18), (-.02, -.1)], d, shut=False, ends=True, stone=1.2)
                a, e = sorted((s*(NX - .78), s*NX)); pier(a, e, d - .001, [(d + .54, 1.), (d + .54, 1.8), (d + .46, 2.25), (d + .46, 5.9), (d + .28, 6.45), (d + .28, 9.3), (d + .001, 9.95)]); [lip(a, e, d, q, z) for q, z in ((d + .54, 1.8), (d + .46, 5.9), (d + .28, 9.3))]; base([(a, d - .001), (a, d + .54), (e, d + .54), (e, d - .001)])
            base([(-NX, d), (NX, d)])
            if k == 2:
                around([tuple(p) for p in H[0]], [(0, -.35), (.05, -.30), (.05, -.18), (.14, -.08), (.20, .05), (.27, .05), (.28, 0)], d, skip_foot=False); m.window([tuple(p) for p in H[0]], d - .33, cols=(), bars=(), frame=.05, wood=WOOD, kind=DARK, deep=.06)
                plate(H[0], [foils((.56*cos(a), 13.2 + .56*sin(a)), .24, 3, np.degrees(a), .56, 5) for a in np.arange(6)*pi/3] + [c.arc((.27*cos(a), 13.2 + .27*sin(a)), .10, 0, 330, 11) for a in np.arange(6)*pi/3 + pi/6] + [c.arc((0, 13.2), .10, 0, 330, 11)], d - .34, d - .26, 0, 'HeroWood', WOOD)
    with at(0):
        o, v = .34, .22; z = EAVE + .02; rz = z + (RIDGE - EAVE)*(NX + o)/NX; f, e = -NY + v, -NE - v
        for s in (-1, 1):
            P = [(s*(NX + o), f, z), (s*(NX + o), e, z), (0, e, rz), (0, f, rz)]; tiles([(x, y + (.02 + .002*s)*(1 if y == e else -1), z_) for x, y, z_ in P]); Q = np.array(P) - [0, 0, .05]; slope(Q, CLAY[1]*.5, 'HeroRoof'); n = np.cross(Q[1] - Q[0], Q[2] - Q[0]); n /= np.linalg.norm(n); n = -n if n[2] > 0 else n; U = Q - [0, 0, .10]; m.put('HeroWood', U, [n]*4, m.quads(1), U[:, :2], WOOD*.7)
            for a, b_, look in ((0, 3, (0, 1, 0)), (1, 2, (0, -1, 0)), (0, 1, (s, 0, 0))): V = np.array([Q[a] + [0, 0, .06], Q[b_] + [0, 0, .06], U[b_], U[a]]); m.put('HeroRoof', V, [look]*4, m.quads(1), V[:, :2], CLAY[0]*.8)
            gutter([(s*(NX + o + .04), f, z), (s*(NX + o + .04), e, z)], s)
            for y in (BUT[1] + 1.9, BUT[3] + 1.2): dormer(s, y, z, rz, o)
        n = 60; Y = np.linspace(f, e, n + 1)
        for a, b_ in zip(Y[:-1], Y[1:]): tube([(0, a, rz + .02), (0, b_ - .03, rz + .045)], .125, 8, 'HeroRoof', CLAY[dice.integers(0, 5)]*dice.normal(.95, .06))
        for s in (-1, 1):
            for y in (NY + .42, NE - .42): turret(s*(NX - .38), -y)


def dormer(s, y, z, rz, o):
    """A small gable with a window on the roof."""
    k = (rz - z)/(NX + o); x0 = 5.45; zb = z + (NX + o - x0)*k; w, h = .68, 1.22
    with m.at(0, y, 1 if s > 0 else 3):
        T3 = [(-w, zb - .1), (w, zb - .1), (w, zb + .12), (0, zb + h), (-w, zb + .12)]; m.solid(T3, 2.7, x0, 'HeroRoof', RED); m.flat([(-w*.42, zb + .10), (w*.42, zb + .10), (w*.42, zb + .32), (0, zb + .72), (-w*.42, zb + .32)], x0 + .005, 'HeroPaint', IRON*.6)
        edge([(w + .16, zb + .04), (0, zb + h + .10), (-w - .16, zb + .04)], [(-.10, 0), (-.10, .12), (0, .14), (.03, .10), (.03, -2.6)], x0, 'HeroRoof', RED*1.15, shut=False, ends=True)


def turret(u, d):
    """The small stone lanterns on the corners of the hall."""
    z = EAVE - .1; h = .40; box(u - h, u + h, d - h, d + h, z, 13.05, bevel=0); q = lambda r: [(u - r, d + r), (u + r, d + r), (u + r, d - r), (u - r, d - r)]
    moulding(q(h), [(0, z + .35), (.10, z + .35), (.10, z + .62), (0, z + .80)], closed=True, stone=1.); moulding(q(h), [(0, 12.78), (.04, 12.82), (.13, 12.95), (.13, 13.03), (0, 13.08)], closed=True, stone=1.); level(q(h), 13.07)
    for k in range(4):
        with m.at(u, -d, k):
            plate(rect(0, .60, z + .92, 12.70), [rect(0, .40, z + 1.02, 12.60)], h - .01, h + .035, .008); w = .33 - .004*(k % 2); low = 13.62 - .003*k
            plate([(-w, 13.05), (w, 13.05), (w, 13.62), (0, 14.12), (-w, 13.62)], [gothic(0, .30, 13.12, 13.45, .24, 6)], w - .12, w, .008); edge([(w + .06, 13.60), (0, 14.20), (-w - .06, 13.60)], [(-.07, -.32), (-.07, 0), (-.06, .04), (0, .05), (0, -.33)], w, shut=False, ends=True); m.solid([(-w + .02, low), (w - .02, low), (0, 14.10)], 0, w - .02)
    box(u - .208, u + .208, d - .208, d + .208, 13.05, 13.68, tone=m.TRIM*.30, bevel=0); g.turned(u, d, [(.33, 13.80), (.07, 14.70), (.10, 14.72), (.10, 14.78), (.05, 14.82), (.06, 14.86), (.01, 14.92)], 4, True)


def lantern(u, d):
    """An iron lantern on a curved arm."""
    z = 4.35; tube([(u, d, z), (u, d + .20, z + .06), (u, d + .42, z), (u, d + .46, z - .10)], .014, 6, 'HeroPaint', IRON); tube([(u, d + .46, z - .1), (u, d + .46, z - .62)], .007, 4, 'HeroPaint', IRON); box(u - .03, u + .03, d - .02, d + .025, z - .25, z + .16, mat='HeroPaint', tone=IRON, bevel=0)
    g.turned(u, d + .46, [(.03, z - .60), (.15, z - .68), (.13, z - .72), (.085, z - 1.0), (.05, z - 1.04), (.01, z - 1.12)], 8, True, 'HeroPaint', IRON*1.6)


def apse():
    """The low choir behind the hall. Its shape is a guess: the photographs show it only from inside."""
    R, top, y = 3.3, 8.6, NE; V = [(-R, 0), (-R*.98, .95), (-R*.45, 2.55), (R*.45, 2.55), (R*.98, .95), (R, 0)]
    with at(2):
        P = [(u, y + d) for u, d in V]
        moulding(P, BASE, stone=.95, caps=False); moulding(P, EAVES(top), stone=1.4, caps=False)
        for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
            p, q = np.array(p), np.array(q); l = np.linalg.norm(q - p); t = (q - p)/l; a = atan2(-t[1], t[0]); mid = (p + q)/2
            with m.at(mid[0], -mid[1], a/(pi/2)):
                H = [gothic(0, .80, 3.1, 6.2, .75, 9)] if l > 1.5 else []; wall(-l/2 - .001, l/2 + .001, DEEP, top, 0, [m.grow([tuple(x) for x in h], .165) for h in H], drips=[(-l/2, l/2, top, .2, 1.4)])
                for h in H: light(h, 0, 6, 6.1, (.5,)); sill(0, .56, 3.12, 0, .22)
        O = [(u*1.09, y + d*1.10) for u, d in V]; tip = (0, y - .1, 11.4)
        for p, q in zip(O[:-1], O[1:]): slope([(*p, top + .0), (*q, top + .0), tip], CLAY[1]*.5, 'HeroRoof'); tiles([(*p, top + .04), (*q, top + .04), (0, y - .1, 11.44)])
        for p in O[1:-1]: tube([(*p, top + .08), (0, y - .1, 11.47)], .085, 8, 'HeroRoof', CLAY[0]*.9)
        level(O, top - .02, 'HeroWood', WOOD*.6, up=False); gutter([(*p, top + .03) for p in O], 1)


def hull():
    h = m.hull_prism; X = lambda a, e, y0, y1, z0, z1: m.hull_box(a, e, TY + y0, TY + y1, z0, z1)
    X(-3.1, 3.1, -3.97, NY + .5, DEEP, 19.); X(-NX - .1, NX + .1, NY, NE + .1, DEEP, EAVE); [X(*sorted((s*2.9, s*(AX + .1))), AY - .1, NY + .5, DEEP, 10.) for s in (-1, 1)]; X(-2.95, 2.95, -2.95, 2.95, 18.5, 28.)
    m.hull_box(-1.89, 1.89, TY - 4.05, TY - 3.2, DEEP, .5)
    y0, y1 = TY + NY, TY + NE + .1
    for s in (-1, 1): h([(0, y0), (0, y1), (s*(NX + .1), y1), (s*(NX + .1), y0)], EAVE - .6, [RIDGE, RIDGE, EAVE, EAVE])
    for s in (-1, 1):
        for y in BUT: X(*sorted((s*NX, s*(NX + .64))), y - .45, y + .45, DEEP, 9.3)
    h([(-3.3, y1 - .2), (3.3, y1 - .2), (1.5, y1 + 2.5), (-1.5, y1 + 2.5)], DEEP, 8.6); h([(-1.9, TY - 1.9), (1.9, TY - 1.9), (1.9, TY + 1.9), (-1.9, TY + 1.9)], 27.5, 36.)


PARTS = dict(tower=tower, gallery=gallery, belfry=belfry, spire=spire, portal=portal, sides=sides, hall=hall, apse=apse)
