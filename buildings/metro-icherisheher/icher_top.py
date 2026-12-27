"""İçərişəhər: the slanting tunnel with its three escalators, the hall under the glass pyramid with the gate of split stone, the porch at the street, and what stands and hangs in the station.

Upstairs x = 0 is the end of the landing, x runs away from the escalators to the front door, y to the left of that way."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, tan, acos, ceil
import escalator as es, steel
from core import Part, lin, turn, shapes
import stations as st
from stations import flat, rail
from icher_print import uv, RED, BLUE
from icher import split, plates, upright, field, ground, BLACK, GREY, PALE, CREAM, SAND, SLATE

DARK = dict(steel='b0b4b8', seam='70757b', ring='c4c7cb', cheek='9a9da2')
GAPS = (-1.03, 1.03)                    # the decks with lit panels, between the three lanes
UPPER = dict(DECK='a4a6ab')


# ---- escalators
def collar(p, x, s, tint=None):
    """The ring at the foot of the tunnel is made of radial strips."""
    steel.collar(p, x, s, tint); z0 = (float(es.RISE_HEAD) if s > 0 else 0.) + es.SHELF; d = x + s*.0015; n = 44
    for i in range(1, n):
        a = pi*i/n; u = np.array([-sin(a), cos(a)])*.004; P = lambda k: np.array([(es.WALL + k)*cos(a), z0 + (es.VAULT + k)*sin(a)]); q = [P(.055) - u, P(1.05) - u, P(1.05) + u, P(.055) + u]; flat(p, 'Paint', [(d, *c) for c in q], (s, 0, 0), '4e5359')


def crown(p, Z, xs, lumen=3600):
    """Small lamps under the crown of the tunnel."""
    for x in xs:
        up = Z(x + .1) - Z(x - .1) > .05; t = np.array([cos(es.A30), 0, sin(es.A30)]) if up else np.array([1., 0, 0]); n = np.array([t[2], 0, -t[0]]); c = np.array([x, 0, float(Z(x)) + es.SHELF + es.VAULT]) + n*.06; p.bar('Metal', c - t*.5, c + t*.5, .22, .05, n, 'd5d8da', caps=True); p.bar('Lamp', c - t*.46 + n*.004, c + t*.46 + n*.004, .15, .003, n, caps=True); p.light(tuple((c + n*.04).round(4)), (.9, .14), lumen, 5000, look=n.round(4).tolist(), along=t.round(4).tolist())


def foot():
    with steel.tunnel(look=DARK), es.other(collar=collar): p = es.foot('IcherSlopeFoot', 'Lower end of the slanting tunnel: three lanes, dark steel sheets, a broad ring of radial strips round the opening'); steel.panels(p, es.foot_line, (4.35,), GAPS); crown(p, es.foot_line, (4.2,)); steel.drums(p, 2.15, -1, 0.); return p
def middle():
    with steel.tunnel(look=DARK): p = es.middle('IcherSlope', 'Five metres of the slope, 2.5 m up: three lanes under a vault of dark steel'); Z = lambda x: np.asarray(x, float)*tan(es.A30); steel.panels(p, Z, (es.MIDDLE/2,), GAPS); crown(p, Z, (es.MIDDLE/2,)); return p
ARR_END, ARR_UP = 5.6, 1.30             # where the vault of the last piece ends, and how much it has risen over the slope by then
def arrive():
    with steel.tunnel(look=dict(DARK, led=False), **UPPER): return steel.arrive('IcherArrive', 'The last ten metres below the upper hall: the vault rises and ends in the gate of IcherTop, then the slope lies open', ARR_END, ARR_UP, gaps=GAPS)
def head():
    with steel.tunnel(True, look=DARK, **UPPER): p = es.head('IcherSlopeHead', 'Upper end of the escalators, without a vault: it stands in the gate'); steel.drums(p, es.HEAD - 2.15, 1, es.RISE_HEAD); return p


# ---- the hall under the glass
XF, XC, YA, YB, YC, HIGH, LOWZ = 14.5, -16.4, -30.8, 33.5, -1.7, 14.0, .45          # front edge, tip (x), the corners' y, the tip's height, height of the glass at the front edge
SL = (HIGH - LOWZ)/(XF - XC)
DX, NY = 7.8, 4.4                       # the front door stands in a notch of the slope: its x, half its width
roof = lambda x: LOWZ + SL*(XF - np.asarray(x, float))
left = lambda x: YC + (YA - YC)*(np.asarray(x, float) - XC)/(XF - XC)
right = lambda x: YC + (YB - YC)*(np.asarray(x, float) - XC)/(XF - XC)
NW, XB = es.WALL, -es.HEAD - 2*es.MIDDLE + ARR_END      # half width of the pit, the wall in which the tunnel ends
GX, GY, GZ, RY, RZ = -4.5, 5.0, 6.5, 6.3, 7.7           # the gate: its front, half width, height; half width and height of the taller part behind it
HY, HS, HR = 3.95, 3.45, .38            # its opening: half width, where the flat arch begins, its rise
LIGHTSTONE = ('d9cdb4', 'cfc2a6', 'e2d8c2', 'c6bba4', 'd4c8b2')


def beam(p, a, b, w, h, tint='dfe3e6', mat='Paint', up=(0, 0, 1), ends=False):
    """A bar with four sides from a to b (middle of its upper side), w wide, h high downwards."""
    a, b, up = (np.asarray(v, float) for v in (a, b, up)); t = b - a; L = np.linalg.norm(t); t = t/L; s = np.cross(t, up); s = s/np.linalg.norm(s); u = np.cross(s, t); c = [s*w/2, s*w/2 - u*h, -s*w/2 - u*h, -s*w/2]
    for i, n in enumerate((s, -u, -s, u)): q, r_ = c[i], c[(i + 1) % 4]; p.oriented(mat, [a + q, b + q, b + r_, a + r_], [n]*4, [(0, 0), (L, 0), (L, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], tint)
    for e, n in ((a, -t), (b, t)) if ends else (): p.oriented(mat, [e + q for q in c], [n]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], tint)


def inside(P):
    """An outline (x, y) cut to the ground plan of the pyramid, without the notch of the door: a list of convex pieces."""
    P = np.asarray(P, float)
    for a, b in (((XF, YA), (XC, YC)), ((XC, YC), (XF, YB))):
        a, b = np.array(a), np.array(b); e = b - a; n = np.array([e[1], -e[0]])/np.linalg.norm(e); n = n if n@(np.array([5., 0]) - a) < 0 else -n; P = st.halves(P, n, n@a)[0]
        if P is None: return []
    out = []; low, rest = st.halves(P, np.array([0, 1.]), -NY); out += [low]
    if rest is not None:
        mid, high = st.halves(rest, np.array([0, 1.]), NY); out += [high]
        if mid is not None: out += [st.halves(mid, np.array([1., 0]), DX)[0]]
    ok = []
    for q in out:
        if q is None or len(q) < 3: continue
        q = q[[i for i in range(len(q)) if np.linalg.norm(q[i] - q[i - 1]) > 1e-4]]; ar = abs(sum(q[i][0]*q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0]*q[i][1] for i in range(len(q))))/2
        if len(q) > 2 and ar > 1e-3: ok.append(q)
    return ok


ROWS, COL = 14, 2.9


def glass():
    """The pyramid itself: one sloping plane of glass over the triangle, two upright walls of glass behind, white steel."""
    p = Part('IcherGlass', 'The glass pyramid over the upper hall: one sloping plane from the kerb at the street up to a tip 14 m high, two upright walls behind it, white bars, tubes and girders, ball lamps; the same x and y as IcherTop', seed=20, limit=60000); X = np.linspace(XF, XC, ROWS + 1); n = np.array([SL, 0, 1.]); n = n/np.linalg.norm(n); T = lambda x, y, d=0.: np.array([x, y, float(roof(x))]) + n*d; ys = np.arange(-11, 13)*COL; blue = 'a9c8d4'
    for a, b in zip(X[:-1], X[1:]):
        for y in ys[:-1]:
            for q in inside([(b, y), (a, y), (a, y + COL), (b, y + COL)]): flat(p, 'Glass', [T(*c) for c in q], n, blue)
    for j, x in enumerate(X[:-1]):          # level bars, every third one stronger
        lo, hi = float(left(x)), float(right(x)); spans = [(lo, -NY), (NY, hi)] if x > DX - .05 else [(lo, hi)]; big = j % 3 == 0
        for u, v in spans: beam(p, T(x, u, -.02), T(x, v, -.02), .11 if big else .055, .24 if big else .10, up=n); beam(p, T(x, u, .045), T(x, v, .045), .09 if big else .05, .04, 'f2f4f5', up=n)
    for y in ys:          # bars up the slope
        x1 = XF if abs(y) > NY else DX; k = (y - YC)/((YA if y < YC else YB) - YC); x0 = XC + (XF - XC)*max(k, 0)
        if x1 - x0 > .3: beam(p, T(x1, y, -.021), T(x0, y, -.021), .05, .09, up=n); beam(p, T(x1, y, .040), T(x0, y, .040), .045, .035, 'f2f4f5', up=n)
    C = np.array([XC, YC])
    for Y, k in ((YA, 1), (YB, -1)):          # the two upright walls
        A = np.array([XF, Y]); L = float(np.linalg.norm(C - A)); e = (C - A)/L; o = np.array([-e[1], e[0]]); o = o if o@(A - [0, 0]) > 0 else -o; top = lambda s: LOWZ + (HIGH - LOWZ)*s/L; m = round(L/2.35); S = np.linspace(0, L, m + 1); at = lambda s, z, d=0.: np.array([*(A + e*s + o*d), z]); up = np.array([*o, 0.])
        for a, b in zip(S[:-1], S[1:]): flat(p, 'Glass', [at(a, .30), at(b, .30), at(b, top(b)), at(a, top(a))], (*o, 0), '9fc0bd')
        for s in S[1:]: beam(p, at(s, .30, -.02), at(s, top(s) - .02, -.02), .08, .16, up=up); beam(p, at(s, .30, .03), at(s, top(s), .03), .06, .028, 'eef1f2', up=up)
        for z in np.arange(1.75, HIGH - .2, 1.45): s = max(0, (z - LOWZ)/(HIGH - LOWZ)*L); beam(p, at(s, z, -.021), at(L, z, -.021), .06, .10, up=up); beam(p, at(s, z, .025), at(L, z, .025), .05, .022, 'eef1f2', up=up)
        beam(p, at(0, LOWZ + .02), at(L, HIGH + .02), .20, .26, 'eef1f2', ends=True)          # the edge
        for z0, z1, s0, s1 in ((0, .30, 0, L),):          # low foot of stone
            for d, l in ((.16, 1), (-.16, -1)): flat(p, 'Split', [at(s0, z0 - (.3 if l > 0 else 0), d), at(s1, z0 - (.3 if l > 0 else 0), d), at(s1, z1, d), at(s0, z1, d)], (*(o*l), 0), 'd8c7a4')
            flat(p, 'Granite', [at(s0, z1, -.16), at(s1, z1, -.16), at(s1, z1, .16), at(s0, z1, .16)], (0, 0, 1), 'd8cdb6')
        for f, g in zip(np.linspace(0, 1, 9)[:-1], np.linspace(0, 1, 9)[1:]): u, v = A + (C - A)*f, A + (C - A)*g; p.hits_box((min(u[0], v[0]), min(u[1], v[1]), 0), (max(u[0], v[0]), max(u[1], v[1]), 3)) if False else None
        for q in np.linspace(.01, .99, 30): u = A + (C - A)*q + o*.45; p.hits_box((u[0] - .5, u[1] - .5, 0), (u[0] + .5, u[1] + .5, 3.))
    # tubes and girders
    for y in (-15., -9., 9., 15., 21.):
        k = (y - YC)/((YA if y < YC else YB) - YC); x0 = XC + (XF - XC)*k + .5; p.rod('Paint', [tuple(T(XF - 1.4, y, -.42)), tuple(T(x0, y, -.42))], .17, 10, 'cfd6da')
    for y in (-3.2, 3.2): p.rod('Paint', [tuple(T(DX - .2, y, -.42)), tuple(T(-13.6, y*.35, -.42))], .17, 10, 'cfd6da')
    for y in (-9., 9.):          # girders of plate with round holes, each on a column
        a, b = T(6.9, y, -.62), T(-4.2, y, -.62); beam(p, a, b, .14, .62, 'd3dade', up=n, ends=True); t = (b - a)/np.linalg.norm(b - a)
        for f in (.12, .20, .42, .50, .72, .80):
            c = a + (b - a)*f - n*.31
            for s in (-1, 1): q = [c + np.array([0, s*.0715, 0]) + (t*cos(w) + n*sin(w))*.17 for w in np.linspace(0, tau, 15)[:-1]]; p.oriented('Paint', q, [(0, s, 0)]*14, [(0, 0)]*14, [(0, i, i + 1) for i in range(1, 13)], '39595f')
        for x in (3.4,): z = float(roof(x)) - 1.35; p.rod('Metal', [(x, y, .02), (x, y, z)], .19, 14, 'c3c7ca'); p.rod('Metal', [(x, y, 0), (x, y, .03)], .30, 14, 'aeb2b5'); p.hits_box((x - .2, y - .2, 0), (x + .2, y + .2, 3))
    # ball lamps on thin rods
    for x in (10.6, 6.2, 1.8, -2.6, -11.):
        for y in np.arange(-20, 25, 5.):
            if not (left(x) + 1.6 < y < right(x) - 1.6) or (x > DX - 1 and abs(y) < NY + 1): continue
            z = float(roof(x)) - (1.05 if x > 8 else 1.35); p.rod('Metal', [(x, y, z + .12), (x, y, float(roof(x)) - .12)], .010, 5, 'd5d8da')
            with p.at(turn(at=(x, y, z - .15))): p.blob('Lamp', (.30, .30, .30), 10, 6)
            p.light((x, y, z - .20), (.28, .28), 14000, 4800)
    return p


def arch(y): return HS + HR*(1 - (np.asarray(y, float)/HY)**2)


def gate(p):
    """The tall gate of split slate in which the escalators come up."""
    zc = float(steel.shelf_line(XB)) + ARR_UP; hole = lambda u, v: [(GY - HY, GY + HY)] if v <= HS else ([] if (u + v)/2 >= HS + HR else [(GY - HY*sqrt(1 - ((u + v)/2 - HS)/HR), GY + HY*sqrt(1 - ((u + v)/2 - HS)/HR))]); k = dict(h=.088, w=(.16, .52), tints=SLATE)
    split(p, (GX, -GY), (GX, GY), 0, GZ, (1, 0), holes=hole, **k)
    for s in (1, -1): split(p, (XB, s*GY), (GX, s*GY), 0, GZ, (0, s), h=.13, w=(.3, .8), tints=SLATE); split(p, (XB, s*GY), (XB, s*RY), 0, RZ, (1, 0), h=.12, w=(.2, .6), tints=SLATE); flat(p, 'Split', [(XB - 1.1, s*RY, 0), (XB, s*RY, 0), (XB, s*RY, RZ), (XB - 1.1, s*RY, RZ)], (0, s, 0), 'dde2d6')
    split(p, (XB, -GY), (XB, GY), GZ, RZ, (1, 0), h=.12, w=(.2, .6), tints=SLATE); flat(p, 'Granite', [(XB, -GY, GZ), (GX, -GY, GZ), (GX, GY, GZ), (XB, GY, GZ)], (0, 0, 1), 'a3a89d'); flat(p, 'Granite', [(XB - 1.1, -RY, RZ), (XB, -RY, RZ), (XB, RY, RZ), (XB - 1.1, RY, RZ)], (0, 0, 1), 'a3a89d')
    for y0, y1, z0 in ((-RY, -3.6, 0), (3.6, RY, 0), (-3.6, 0, 3.1), (0, 3.6, 3.1)): flat(p, 'Split', [(XB - 1.1, y0, z0), (XB - 1.1, y1, z0), (XB - 1.1, y1, RZ), (XB - 1.1, y0, RZ)], (-1, 0, 0), 'dde2d6')
    x0, x1, w = XB - 3.8, XB - 1.1, 3.6; q = 'a3a89d'          # over the back of the tunnel
    flat(p, 'Granite', [(x0, -w, 3.1), (x1, -w, 3.1), (x1, w, 3.1), (x0, w, 3.1)], (0, 0, 1), q); flat(p, 'Granite', [(x0, -w, 0), (x0, w, 0), (x0, w, 3.1), (x0, -w, 3.1)], (-1, 0, 0), q); [flat(p, 'Granite', [(x0, s*w, 0), (x1, s*w, 0), (x1, s*w, 3.1), (x0, s*w, 3.1)], (0, s, 0), q) for s in (-1, 1)]; p.hits_box((x0, -w, 0), (x1, w, 3.1))
    # the opening: smooth sides and arch, the lighter wall at its back with the mouth of the tunnel
    Y = np.linspace(-HY, HY, 17); t = 'c9c3b0'
    for s in (1, -1): upright(p, 'Marble', (XB, s*HY), (GX + .04, s*HY), 0, HS, (0, -s), t)
    for a, b in zip(Y[:-1], Y[1:]):
        za, zb = float(arch(a)), float(arch(b)); flat(p, 'Marble', [(XB, a, za), (XB, b, zb), (GX + .04, b, zb), (GX + .04, a, za)], (0, .1*(a + b)/2, -1), t, axes=(0, 1)); flat(p, 'Marble', [(GX + .041, a, za), (GX + .041, b, zb), (GX + .041, b, zb + .13), (GX + .041, a, za + .13)], (1, 0, 0), 'd9d3c2')
    for s in (1, -1): upright(p, 'Marble', (GX + .041, s*HY), (GX + .041, s*(HY + .10)), 0, HS + .13, (1, 0), 'd9d3c2')
    mouth = lambda u, v: [(HY - w, HY + w)] if (w := NW*sqrt(max(0, 1 - (max(0, (u + v)/2 - zc)/es.VAULT)**2))) > .05 and (u + v)/2 < zc + es.VAULT else []; split(p, (XB, -HY), (XB, HY), 0, HS, (1, 0), h=.082, w=(.14, .42), tints=LIGHTSTONE, holes=mouth)
    for a, b in zip(Y[:-1], Y[1:]): flat(p, 'Split', [(XB, a, HS), (XB, b, HS), (XB, b, max(float(arch(b)), HS)), (XB, a, max(float(arch(a)), HS))] if min(float(arch(a)), float(arch(b))) > HS + 1e-6 else ([(XB, a, HS), (XB, b, HS), (XB, b, float(arch(b)))] if a < -HY + 1e-6 else [(XB, a, HS), (XB, b, HS), (XB, a, float(arch(a)))]), (1, 0, 0), 'c4b9a0')
    A = [(NW*cos(q), zc + es.VAULT*sin(q)) for q in np.linspace(pi, 0, 41)]; g = lambda q, o: (q[0]*(1 + o/NW), zc + (q[1] - zc)*(1 + o/es.VAULT))
    for a, b in zip(A[:-1], A[1:]):
        if min(a[1], b[1]) < 0: continue
        m = np.array([0, (a[0] + b[0])/2, (a[1] + b[1])/2 - zc]); d = XB + .05; flat(p, 'Metal', [(d, *g(a, 0)), (d, *g(b, 0)), (d, *g(b, .11)), (d, *g(a, .11))], (1, 0, 0), 'd3d6d9'); flat(p, 'Metal', [(XB, *g(a, 0)), (XB, *g(b, 0)), (d, *g(b, 0)), (d, *g(a, 0))], -m, 'd3d6d9', axes=(0, 1)); flat(p, 'Metal', [(XB, *g(a, .11)), (XB, *g(b, .11)), (d, *g(b, .11)), (d, *g(a, .11))], m, 'd3d6d9', axes=(0, 1))
    p.box('Lamp', (GX - .60, -3.0, HS - .02), (GX - .50, 3.0, HS + .02)); [p.light((GX - .55, y, HS - .05), (.08, 1.9), 5200, 4300, look=[-.35, 0., -1.]) for y in (-2., 0., 2.)]
    # sides of the pit
    X = np.linspace(XB, -es.HEAD, 6); sh = steel.shelf_line; T = .55; e = -2.15
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]):
            za, zb = float(sh(a)), float(sh(b))
            if za < T: flat(p, 'Granite', [(a, s*NW, za), (b, s*NW, zb), (b, s*NW, T), (a, s*NW, T)] if zb < T else [(a, s*NW, za), (a + (b - a)*(T - za)/(zb - za), s*NW, T), (a, s*NW, T)], (0, -s, 0), 'b7ae9c')
        xs = [x for x in np.arange(-5.2, e, .4) if float(sh(x)) > T]; flat(p, 'Metal', [(XB, s*(NW + .06), 0), (e, s*(NW + .06), 0), (e, s*(NW + .06), T), (XB, s*(NW + .06), T)], (0, s, 0), 'b3b5b8'); flat(p, 'Metal', [(XB, s*NW, T), (e, s*NW, T), (e, s*(NW + .06), T), (XB, s*(NW + .06), T)], (0, 0, 1), 'b3b5b8'); P = [(xs[0], s*NW, T), (e, s*NW, T), (e, s*NW, es.SHELF), *[(x, s*NW, float(sh(x))) for x in xs[::-1][:-1]]]; flat(p, 'Metal', P, (0, s, 0), 'b3b5b8'); flat(p, 'Metal', [(e, s*NW, 0), (e, s*(NW + .06), 0), (e, s*(NW + .06), T), (e, s*NW, T)], (1, 0, 0), 'b3b5b8')
        p.hits_box((XB, min(s*(NW - .3), s*(NW + .06)), 0), (e, max(s*(NW - .3), s*(NW + .06)), .95)); p.hits_box((XB, min(s*HY, s*RY), 0), (GX, max(s*HY, s*RY), 4)); p.hits_box((XB, min(s*NW, s*(NW + .4)), -3), (XB + 1.5, max(s*NW, s*(NW + .4)), .5))
    with p.at(turn(z=90, at=(GX + .045, 0, 4.55))): p.writing('içərişəhər', (0, 0, 0), .50, 'Metal', 'e8b63c', .06, wide=3.6)
    [p.light((GX + 1.6, y, 5.6), (.3, .3), 5200, 4600, look=[-.8, 0., -.4]) for y in (-2.6, 2.6)]
    for y in (-2.6, 2.6): p.rod('Metal', [(GX + 1.6, y, 5.66), (GX + 1.6, y, float(roof(GX + 1.6)) - .15)], .012, 5, 'd5d8da'); p.box('Paint', (GX + 1.5, y - .12, 5.62), (GX + 1.72, y + .12, 5.72), 'd5d8da'); p.box('Lamp', (GX + 1.52, y - .1, 5.605), (GX + 1.70, y + .1, 5.62), skip='Z')


def top(shut=False):
    """shut: all eight leaves of the front are closed (metro-pyramid/ takes it so)."""
    p = Part('IcherTop', 'Hall under the glass pyramid: floor, gate of split slate over the escalators, front with four pairs of doors in a notch of the slope, stone kerb', seed=21, limit=60000); r = p.r; gate(p)
    # floor of pale speckled granite
    K = st.grid(XC, XF, YA, YB, .90, .90, 0); I = [(P, None, s) for P, m, s in st.shape(K, [(XF, YA), (XF, YB), (XC, YC)], 'in') if m == 'in']; I = [q for q in st.shape(I, [(XB - 3.7, -NW), (0, -NW), (0, NW), (XB - 3.7, NW)], 'pit') if q[1] is None]; I = st.shape(I, [(0, -NW), (1.5, -NW), (1.5, NW), (0, NW)], 'plate')
    st.lay(p, I, 0., {'plate': ('Metal', lambda: lin('9b9ea2')*r.uniform(.94, 1.04))}, lambda s: ('Granite', lin(('fafbfb', 'f0f2f3', 'ffffff')[s*7 % 3])*(1 + .03*((s*13) % 5 - 2)))); XE = XF + .8; field(p, XF, XE, -NY, NY, .9, .4, 'c9cdce', .05)
    for i in range(12): x = .06 + i*.125; p.box('Metal', (x - .012, -NW + .05, 0), (x + .012, NW - .05, .004), 'b4b7bb', skip='z')
    p.hits_box((0, YA, -.3), (XE, YB, 0)); p.hits_box((XC, NW, -.3), (0, YB, 0)); p.hits_box((XC, YA, -.3), (0, -NW, 0)); p.hits_box((XC, -NW, -.3), (XB - 3.7, NW, 0))
    # kerb of split stone under the glass at the street
    for a, b in ((YA - 1.2, -NY - .30), (NY + .30, YB + 1.2)):
        split(p, (XE, a), (XE, b), 0, .40, (1, 0), h=.10, w=(.16, .42), tints=SAND); flat(p, 'Granite', [(XF - .12, a, LOWZ - .03), (XE + .05, a, .40), (XE + .05, b, .40), (XF - .12, b, LOWZ - .03)], (.05, 0, 1), 'ddceb2'); flat(p, 'Granite', [(XF - .12, a, 0), (XF - .12, b, 0), (XF - .12, b, LOWZ - .03), (XF - .12, a, LOWZ - .03)], (-1, 0, 0), 'c9bfa8'); flat(p, 'Granite', [(XE + .05, a, .355), (XE + .05, b, .355), (XE + .05, b, .40), (XE + .05, a, .40)], (1, 0, 0), 'ddceb2'); flat(p, 'Granite', [(XE, a, .355), (XE, b, .355), (XE + .05, b, .355), (XE + .05, a, .355)], (0, 0, -1), 'b8aa90')
        for y, s in ((a, -1), (b, 1)): flat(p, 'Split', [(XF - .12, y, 0), (XE, y, 0), (XE, y, .40), (XF - .12, y, LOWZ - .03)], (0, s, 0), 'd8c7a4')
        p.hits_box((XF - .12, a, 0), (XE, b, .45)); p.hits_box((XF - 2.5, a, .6), (XF - .5, b, 1.6))
    # sides of the notch: a low wall of stone, glass over it up to the slope
    H = .78; xm = XF - (H - LOWZ)/SL
    for s in (1, -1):
        plates(p, (DX, s*NY), (XE, s*NY), 0, H, (0, -s), .9, .8, 'd9a878', mat='Granite'); plates(p, (DX - .02, s*(NY + .30)), (XE, s*(NY + .30)), 0, H, (0, s), .9, .8, 'cbb596', mat='Granite'); flat(p, 'Granite', [(DX - .02, s*NY, H), (XE, s*NY, H), (XE, s*(NY + .30), H), (DX - .02, s*(NY + .30), H)], (0, 0, 1), 'ddceb2'); [upright(p, 'Granite', (x, s*NY), (x, s*(NY + .30)), 0, H, (l, 0), 'd9a878') for x, l in ((XE, 1), (DX - .02, -1))]
        y = s*(NY + .06); flat(p, 'Glass', [(DX, y, H), (xm, y, H), (DX, y, float(roof(DX)))], (0, -s, 0), '9fc0bd'); beam(p, (DX, y, float(roof(DX)) + .03), (xm, y, H + .03), .09, .10, 'eef1f2', ends=True); [beam(p, (x, y, H), (x, y, float(roof(x)) - .03), .05, .06, 'dfe3e6', up=(1, 0, 0)) for x in (DX + 1.5, DX + 3.0, DX + 4.4)]; z = 1.65; beam(p, (DX, y, z), (XF - (z - LOWZ)/SL, y, z), .05, .05, 'dfe3e6'); p.hits_box((DX, min(s*NY, s*(NY + .3)), 0), (XE, max(s*NY, s*(NY + .3)), 2.))
    # front: four pairs of doors under the board with the name
    z1, zt = 2.42, float(roof(DX)); fr = 'd3d6d8'; u = uv('beam'); p.box('Paint', (DX - .10, -NY, 2.46), (DX + .12, NY, 3.12), 'd9d5c9', faces={'X': (u, 'Print', 'ffffff')}, skip='yY'); p.box('Glass', (DX - .004, -NY, 3.12), (DX + .004, NY, zt - .04), skip='yYzZ'); beam(p, (DX, -NY, zt + .03), (DX, NY, zt + .03), .10, .10, 'eef1f2')
    lw = (NY - .20)/4; p.box('Paint', (DX - .12, -.14, 0), (DX + .10, .14, 2.46), 'e3e2dc', skip='zZ'); [p.box('Metal', (DX - .05, y - .03, 0), (DX + .05, y + .03, 2.46), fr, skip='zZ') for y in (-NY + .03, -.14 - 2*lw, .14 + 2*lw, NY - .03)]; p.box('Metal', (DX - .045, -NY, z1), (DX + .045, NY, 2.46), fr, skip='yYZ')
    for s in (1, -1):
        for i in range(4):
            y0 = s*(.17 + i*lw + (.02 if i > 1 else 0)); d = s*(lw - .06); hinge, way = (y0, 1) if i % 2 == 0 else (y0 + d, -1); open_ = not shut and i in ((0, 1) if s < 0 else (2, 3)); w = abs(d)
            with p.at(turn(z=(-s*way*82 if open_ else 0), at=(DX, hinge, 0))):
                a, b = sorted((0., s*way*w))
                for y in (a + .04, b - .04): p.box('Metal', (-.022, y - .04, .02), (.022, y + .04, z1 - .02), 'dcdfe1')
                for z, h in ((.09, .07), (1.02, .05), (z1 - .07, .05)): p.box('Metal', (-.020, a + .08, z - h), (.020, b - .08, z + h), 'dcdfe1', skip='yY')
                p.box('Glass', (-.004, a + .08, .16), (.004, b - .08, .97), skip='yYzZ'); p.box('Glass', (-.004, a + .08, 1.07), (.004, b - .08, z1 - .12), skip='yYzZ')
            if not open_: p.hits_box((DX - .05, min(y0, y0 + d), 0), (DX + .05, max(y0, y0 + d), 2.2))
    p.more['way_on'] = [XE, 0., 0.]; return p


# ---- the porch
PX0, PX1, PY = DX + .35, 18.3, 4.95
pz = lambda x: 3.42 + .29*(np.asarray(x, float) - PX0) + .006*(np.asarray(x, float) - PX0)**2


def porch():
    p = Part('IcherPorch', 'Porch before the doors: a roof that rises towards the street, its underside patterned like a carpet, on four steel columns with white masts and ties; the same x and y as IcherTop', seed=22, limit=6000); X = np.linspace(PX0, PX1, 9); u = uv('carpet'); t = .28; f = lambda x: (x - PX0)/(PX1 - PX0)
    for a, b in zip(X[:-1], X[1:]):
        za, zb = float(pz(a)), float(pz(b)); n = np.array([zb - za, 0, -(b - a)]); n = n/np.linalg.norm(n); p.oriented('Print', [(a, -PY, za), (b, -PY, zb), (b, PY, zb), (a, PY, za)], [n]*4, [(u[0], u[1] + (u[3] - u[1])*f(a)), (u[0], u[1] + (u[3] - u[1])*f(b)), (u[2], u[1] + (u[3] - u[1])*f(b)), (u[2], u[1] + (u[3] - u[1])*f(a))], [(0, 1, 2), (0, 2, 3)], 'ffffff'); flat(p, 'Paint', [(a, -PY, za + t), (b, -PY, zb + t), (b, PY, zb + t), (a, PY, za + t)], -n, 'b9bfc3')
        for s in (-1, 1): flat(p, 'Metal', [(a, s*PY, za), (b, s*PY, zb), (b, s*PY, zb + t), (a, s*PY, za + t)], (0, s, 0), '9aa0a5')
    for x, l in ((PX0, -1), (PX1, 1)): z = float(pz(x)); flat(p, 'Metal', [(x, -PY, z), (x, PY, z), (x, PY, z + t), (x, -PY, z + t)], (l, 0, 0), '9aa0a5')
    for x, y in ((DX + 1.75, 3.75), (XF + 2.3, 4.15)):
        for s in (-1, 1): z = float(pz(x)); p.rod('Metal', [(x, s*y, .02), (x, s*y, z + .03)], .20, 16, 'cfcdc9'); p.rod('Metal', [(x, s*y, 0), (x, s*y, .025)], .32, 16, 'aeb2b5'); p.rod('Metal', [(x, s*y, z - .06), (x, s*y, z + .02)], .27, 16, 'b9bcbf'); p.hits_box((x - .2, s*y - .2, 0), (x + .2, s*y + .2, 3))
    for s in (-1, 1):          # masts with ties
        for x, h in ((DX + 3.2, 2.0), (XF + 1.2, 1.5)):
            y = s*(PY + .12); z = float(pz(x)); O = [(x - .16, z - .5), (x + .16, z - .5), (x + .05, z + h), (x - .05, z + h)]; p.prism('Paint', [(a, b) for a, b in O], *sorted((y - .035, y + .035)), 'y', 'f0f2f3') if False else [beam(p, (x - .13, y, z - .4), (x - .02, y, z + h), .05, .05, 'f0f2f3', up=(1, 0, 0), ends=True), beam(p, (x + .13, y, z - .4), (x + .02, y, z + h), .05, .05, 'f0f2f3', up=(1, 0, 0), ends=True)]; [beam(p, (x - .10, y, z + k), (x + .10, y, z + k), .04, .03, 'f0f2f3') for k in np.arange(0, h - .2, .35)]; [p.rod('Metal', [(x, y, z + h - .1), (x + d, y, float(pz(min(max(x + d, PX0 + .1), PX1 - .1))) + t)], .014, 5, 'd9dcde') for d in (-2.2, 2.0)]
        q = s*(NY - .34); x1 = XF + 1.0; rail(p, [(DX + .9, q, 1.0), (x1, q, 1.0), (x1 + .14, q, .86), (x1 + .14, q, 0)], .024, 'd3d5d7', posts=[(x, q, 1.0) for x in np.arange(DX + .95, x1, 1.7)], second=.42); p.hits_box((DX + .9, q - .04, 0), (x1 + .15, q + .04, 1.0))
    for x in (DX + 2.6, XF + .6):
        for y in (-2.4, 2.4): z = float(pz(x)); p.box('Lamp', (x - .12, y - .12, z - .035), (x + .12, y + .12, z - .012), skip='Z'); p.light((x, y, z - .06), (.22, .22), 3000, 4300)
    return p


# ---- things. A front looks to -y, y = 0 is the wall
def bench():
    p = Part('IcherBench', 'Bench of orange-brown slats on two black legs, 1.5 m, before a pillar; y = 0 is the wall', seed=31, limit=300)
    for x in (-.55, .55): p.box('Paint', (x - .09, -.50, 0), (x + .09, -.12, .40), '1d1e20', skip='z')
    for i in range(6): p.box('Paint', (-.78, -.545 + i*.078, .40), (.78, -.545 + i*.078 + .064, .445), lin('a8642f')*p.r.uniform(.85, 1.15), .004)
    p.hits_box((-.78, -.55, 0), (.78, -.06, .45)); return p


def screen():
    p = Part('IcherScreen', 'Two screens back to back on two rods from the strip of lamps; z = 0 is their lower edge', seed=32, limit=200); w, h = 1.14, .68
    for a in (0, 180):
        with p.at(turn(z=a)): p.box('Paint', (-w/2 - .02, -.07, -.03), (w/2 + .02, 0, h + .02), '15181c', skip='Y'); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0715); p.light((0, -.12, .34), (1.05, .6), 330, 7000, look=[0., -1., 0.])
    [p.rod('Metal', [(x, 0, h), (x, 0, 4.032 - 2.62)], .016, 8, 'd5d7d9') for x in (-.21, .21)]; return p


def wall_screen(): p = Part('IcherWallScreen', 'One screen that hangs in the mouth of the tunnel upstairs', seed=39, limit=60); p.box('Paint', (-.52, -.07, -.02), (.52, 0, .62), '15181c'); st.picture(p, uv('screen'), -.5, .5, 0, .6, -.0715); p.light((0, -.12, .3), (.95, .55), 300, 7000, look=[0., -1., 0.]); p.rod('Metal', [(0, -.03, .62), (0, -.03, .86)], .012, 6, 'b9bcbf'); return p


def sign(name, k, w, h, what, d=.06, both=True, rods=0., light=0):
    p = Part(name, what, seed=33, limit=120); u = uv(k); F = {'y': (u, 'Print', 'ffffff')}; F.update({'Y': (u, 'Print', 'ffffff')} if both else {}); p.box('Paint', (-w/2, -d, 0), (w/2, 0, h), '2a4f8c' if k == 'info' else 'e6e7e6', faces=F)
    if rods: [p.rod('Metal', [(x, -d/2, h), (x, -d/2, h + rods)], .010, 6, 'b9bcbf') for x in (-w*.35, w*.35)]
    if light: p.light((0, -d - .05, h/2), (w*.9, h*.8), light, 6500, look=[0., -1., 0.])
    return p


def kiosk():
    """Curved grey stand with a small screen; it looks to -y."""
    p = Part('IcherKiosk', 'Stand for information, grey, curved like a sail, with a small screen, 1.6 m', seed=34, limit=300); z = np.linspace(0, 1.62, 11); f = lambda h: -.20 + .30*(h/1.62)**2; n = 10
    P = [(f(h) - (.0 if i else .08), h) for i, h in enumerate(z)] + [(f(h) + .11 + .07*(1 - h/1.62), h) for h in z[::-1]]; p.prism('Metal', [(a, b) for a, b in P[::-1]], -.24, .24, 'x', 'c9ccd0', smooth=False)
    a, b = np.array([0, f(1.10) - .006, 1.10]), np.array([0, f(1.46) - .006, 1.46]); e = np.array([.18, 0, 0]); nn = np.cross([1., 0, 0], b - a); nn = nn/np.linalg.norm(nn); nn = nn if nn[1] < 0 else -nn; u = uv('plans'); a, b = a + nn*.012, b + nn*.012; p.oriented('Print', [a - e, a + e, b + e, b - e], [nn]*4, [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff'); p.box('Paint', (-.30, -.34, 0), (.30, .24, .02), '8f9499', skip='z'); p.hits_box((-.3, -.34, 0), (.3, .24, 1.6)); return p


def leaf():
    """One leaf of the gates in the passages: a frame of steel tube with a pointed top, a dark red field in it."""
    p = Part('IcherLeaf', 'Leaf of a gate in a passage: frame of steel tube with a pointed top round a dark red field, .55 m wide; it hangs at x = -.28', seed=35, limit=1500); c = 'd9dbdd'; w, h, t = .27, 1.62, 1.90
    for o, r in ((0., .017), (.075, .010)): p.rod('Metal', [(-w + o, 0, .10 + o), (-w + o, 0, h - o*.3), (0, 0, t - o*1.3), (w - o, 0, h - o*.3), (w - o, 0, .10 + o)], r, 7, c, close=True)
    for z in (.35, .75, 1.15, 1.5): [p.rod('Metal', [(s*w, 0, z), (s*(w - .075), 0, z)], .008, 5, c) for s in (-1, 1)]
    O = [(-.13, .30), (.13, .30), (.13, 1.42), (0, 1.58), (-.13, 1.42)]; p.prism('Paint', O, -.012, .012, 'y', '7a2320'); p.rod('Metal', [(-.13, 0, .30), (.13, 0, .30), (.13, 0, 1.42), (0, 0, 1.58), (-.13, 0, 1.42)], .013, 6, c, close=True); [p.rod('Metal', [(s*w, 0, z), (s*(w + .05), 0, z)], .02, 7, 'b9bcbf') for s in (-1,) for z in (.35, 1.35)]
    p.hits_box((-w, -.03, 0), (w, .03, 1.8)); return p


def drum():
    p = Part('IcherDrum', 'Round pale counter, 1.1 m across, 1.35 m high', seed=36, limit=400); a = np.linspace(0, tau, 25); R0, R1, h = .52, .57, 1.35
    for u, v in zip(a[:-1], a[1:]): p.oriented('Paint', [(R0*cos(u), R0*sin(u), 0), (R0*cos(v), R0*sin(v), 0), (R1*cos(v), R1*sin(v), h), (R1*cos(u), R1*sin(u), h)], [(cos(u), sin(u), 0), (cos(v), sin(v), 0), (cos(v), sin(v), 0), (cos(u), sin(u), 0)], [(u*.4, 0), (v*.4, 0), (v*.4, 1), (u*.4, 1)], [(0, 1, 2), (0, 2, 3)], 'd8d6cc'); p.poly('Paint', [(0, 0, h), (R1*cos(u), R1*sin(u), h), (R1*cos(v), R1*sin(v), h)], None, 'e2e0d6')
    p.hits_box((-R1, -R1, 0), (R1, R1, h)); return p


def hydrant(): p = Part('IcherHydrant', 'Red box for the fire hose, stands on the floor', seed=37, limit=60); p.box('Paint', (-.55, -.24, .03), (.55, 0, .82), 'cf3322', .01); p.box('Paint', (-.22, -.246, .36), (.22, -.24, .56), 'f2f2f0', skip='Y'); p.hits_box((-.55, -.24, 0), (.55, 0, .85)); return p


def name_(): p = Part('IcherName', 'The name on the wall behind the track, letters of dull bronze 20 cm high between two niches', seed=38, limit=4000); p.writing('İçərişəhər', (0, 0, 0), .19, 'Metal', '94743f', .022, wide=1.62); return p


def lines(): import linemap; return linemap.red_end('IcherLines', 'Map of the lines on the wall behind the track, 11.4 m wide, and over it the name in letters of dull bronze', 'İçərişəhər', (('Sahil', .0), ('İçərişəhər', .85)))


PIECES = {'IcherSlopeFoot': foot, 'IcherSlope': middle, 'IcherArrive': arrive, 'IcherSlopeHead': head, 'IcherTop': top, 'IcherGlass': glass, 'IcherPorch': porch, 'IcherBench': bench, 'IcherScreen': screen, 'IcherExit': lambda: sign('IcherExit', 'exit', 2.16, .80, 'Board over the way out to the escalators, on two rods', rods=.45, light=380), 'IcherWallScreen': wall_screen, 'IcherInfo': lambda: sign('IcherInfo', 'info', .50, .65, 'Blue lit sign on the side of a pillar', .12, light=220), 'IcherKiosk': kiosk, 'IcherLeaf': leaf, 'IcherName': name_, 'IcherLines': lines, 'IcherTurnstile': lambda: steel.gate('IcherTurnstile', uv('reader')), 'IcherFence': lambda: steel.fence('IcherFence'), 'IcherCell': lambda: steel.cell('IcherCell', uv('guard')), 'IcherDrum': drum, 'IcherHydrant': hydrant}
