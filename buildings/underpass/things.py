"""What stands in and round the passages: names over the stairs, roofs and rails over the mouths, shops, stalls, signs. Things for a wall stand at y = 0 with their back to it and look to -y, x along the wall."""
from math import sin, cos, radians, pi, hypot
import numpy as np
from parts import *
from pieces import picture
import prints

F_ = .25                          # the wall over the opening lies this far behind the last step

def show(p, name, P, n, tint='ffffff'):
    """A print on any flat four corners: lower left, lower right, upper right, upper left as one reads it."""
    u0, v0, u1, v1 = prints.uv(name); p.oriented('Print', P, [n]*4, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2), (0, 2, 3)], tint)


def letters(p, lines, high, gap, deep=.03, tint='6a665e', mat='Granite', widest=3.7):
    """Raised letters on a wall that looks to -x, the middle at the origin. One reads them walking down the stairs."""
    import bpy
    y = (len(lines) - 1)*gap/2
    for t in lines:
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = high/.72; c.align_x = 'CENTER'; c.align_y = 'BOTTOM_BASELINE'; c.resolution_u = 2; c.offset = high*.02; c.space_character = 1.16; c.space_word = 1.3; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q = np.array([v.co[:2] for v in m.vertices]); T = [tuple(f.vertices) for f in m.polygons]; T = [(f[0], f[i], f[i + 1]) for f in T for i in range(1, len(f) - 1)]
        E = {}
        for f in T:
            for a, b in zip(f, f[1:] + f[:1]): E[a, b] = 1
        k = min(1., widest/np.ptp(Q[:, 0])); Q = Q*k; Q[:, 0] -= (Q[:, 0].max() + Q[:, 0].min())/2; at = lambda q, d: (-d, -q[0], y - high/2 + q[1])
        p.oriented(mat, [at(q, deep) for q in Q], [(-1, 0, 0)]*len(Q), Q, T, tint)
        for a, b in E:
            if (b, a) in E: continue
            d = Q[b] - Q[a]; l = np.linalg.norm(d)
            if l > 1e-5: g = np.array([d[1], -d[0]])/l; p.oriented(mat, [at(Q[a], deep), at(Q[b], deep), at(Q[b], 0), at(Q[a], 0)], [(0, -g[0], g[1])]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], np.asarray(lin(tint))*.8)
        o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c); y -= gap


def name_piece(name, lines, high=.19, gap=.31):
    p = Piece(name, 'raised letters for the wall over the opening: ' + ' '.join(lines), seed=1); letters(p, lines, high, gap); return p


# ---- over the mouth. x = 0 is the first step, built for an opening OPEN long; stretched along x to the real one
OPEN = 11.1


def glass(p, P, tint='ffffff', mat='GreenGlass'):
    P = np.asarray(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n = n/np.linalg.norm(n)
    for g in (1, -1): p.face(mat, P + n*g*.004, n*g, tint)


def beam(p, a, b, w, h, tint='55595a', mat='Steel'):
    """A bar of steel from a to b, w wide and h high."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a)/np.linalg.norm(b - a); s = np.cross(d, (0, 0, 1.)); s = s/np.linalg.norm(s) if np.linalg.norm(s) > 1e-3 else np.array([0, 1., 0]); u = np.cross(s, d); C = [a + s*i*w/2 + u*j*h/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; D = [c + b - a for c in C]
    for i in range(4): j = (i + 1) % 4; p.face(mat, [C[i], C[j], D[j], D[i]], (C[i] + C[j])/2 - a, tint)
    p.face(mat, C, -d, tint); p.face(mat, D, d, tint)


def roof_green():
    """Azadlıq prospekti: a slanting roof of green glass on a steel frame, high over the street, low over the foot of the stairs; glass at the sides, posts of red granite in front."""
    p = Piece('RoofGreen', 'mouth with a slanting roof of green glass on steel', seed=5); y = B + THICK/2; z0 = TOP + CAP; up = lambda x: 3.35 - 1.05*(x + .9)/(OPEN + .9); n = 7; X = np.linspace(-.1, OPEN - .15, n); a, b = -.95, OPEN + .15; steel = '6c7274'
    for g in (1, -1):
        beam(p, (a, g*(y + .12), up(a)), (b, g*(y + .12), up(b)), .09, .16, steel)
        for i, x in enumerate(X):
            beam(p, (x, g*y, z0 - .02), (x + (.0 if i else -.28), g*(y + .02), up(x) - .07), .10 if i in (0, n - 1) else .07, .10 if i in (0, n - 1) else .07, steel)
            if i: q = X[i - 1]; glass(p, [(q + .04, g*y, z0 + .06), (x - .04, g*y, z0 + .06), (x - .04, g*y, up(x) - .10), (q + .04, g*y, up(q) - .10)]); beam(p, (q, g*y, z0 + .04), (x, g*y, z0 + .04), .05, .04, steel); m = (z0 + up(x))/2; beam(p, (q, g*y, m + .1), (x, g*y, m), .035, .035, steel)
        lo, hi = sorted((g*(B - .10), g*(B + THICK + .10))); p.box('Granite', (-.62, lo, -1.2), (.02, hi, 1.2), '7d5148', bevel=.012, skip='z'); p.solid((-.62, lo, -1.2), (.02, hi, 1.2))
    for x in np.linspace(a + .05, b - .05, 11): beam(p, (x, -y - .12, up(x) + .01), (x, y + .12, up(x) + .01), .06, .12, steel)
    for i in range(10):
        x0, x1 = a + .05 + (b - a - .1)*i/10, a + .05 + (b - a - .1)*(i + 1)/10
        for v0, v1 in ((-y - .2, 0), (0, y + .2)): glass(p, [(x0 + .008, v0 + .008, up(x0) + .10), (x1 - .008, v0 + .008, up(x1) + .10), (x1 - .008, v1 - .008, up(x1) + .10), (x0 + .008, v1 - .008, up(x0) + .10)])
    beam(p, (X[-1], -y, up(X[-1]) - .12), (X[-1], y, up(X[-1]) - .12), .08, .12, steel); glass(p, [(X[-1], -y + .05, z0 + .03), (X[-1], y - .05, z0 + .03), (X[-1], y - .05, up(X[-1]) - .18), (X[-1], -y + .05, up(X[-1]) - .18)])
    beam(p, (a + .02, -y - .15, up(a) - .02), (a + .02, y + .15, up(a) - .02), .06, .22, 'dfe2e0'); [p.solid((a + (b - a)*i/4, -y - .2, up(a + (b - a)*(i + 1)/4) - .12), (a + (b - a)*(i + 1)/4, y + .2, up(a + (b - a)*i/4) + .15)) for i in range(4)]; p.lamp((2., 0, up(2.) - .1), (.2, 1.2), 5000, 1800); p.box('Lamp', (1.9, -.6, up(2.) - .10), (2.1, .6, up(2.) - .07), 'ffffff'); return p


def roof_point():
    """Avtovağzal: cheeks of grey stone that grow out of the ground, between them two planes of glass that meet in a ridge and rise to a point over the street."""
    p = Piece('RoofPoint', 'mouth with a pointed roof of glass between cheeks of grey stone', seed=6); y = B + THICK + .02; st = STYLES[1]; a, b = -1.1, OPEN + .3; e = lambda x: 2.75 - 1.55*max(0, x - .4)/(b - .4); r = lambda x: 5.6 - 3.4*(x + 2.1)/(b + 2.1); grey = '9b9d9b'; N = 9; X = np.linspace(.4, b, N); steel = '4d5254'
    for g in (1, -1):
        i, o = g*(y - .02), g*(y + .42); O = [(a, -1.2), (b, -1.2), (b, e(b)), (.4, e(.4)), (a, e(.4) - .35)]
        for v, s in ((i, -g), (o, g)): p.face('Stone', [(x, v, z) for x, z in O], (0, s, 0), grey)
        for (x0, z0), (x1, z1) in zip(O[1:], O[2:] + O[:1]): m = np.array([z1 - z0, 0, x0 - x1]); m = m if m@np.array([(x0 + x1)/2 - 5, 0, (z0 + z1)/2]) > 0 else -m; p.face('Stone', [(x0, i, z0), (x1, i, z1), (x1, o, z1), (x0, o, z0)], m, 'a9aba9')
        for x in np.arange(0.4, b, 1.5): p.face('Granite', [(x - .004, o + g*.001, -.1), (x + .004, o + g*.001, -.1), (x + .004, o + g*.001, e(x) - .02), (x - .004, o + g*.001, e(x) - .02)], (0, g, 0), '5b5d5e')
        p.solid((a, min(i, o), -1.2), (b, max(i, o), 1.4)); w = g*(y + .1)
        R = lambda x: np.array([x, 0, r(x)]); E = lambda x: np.array([x, w, e(x) + .05]); tip = np.array([-2.1, 0, 5.6]); beam(p, E(.4), tip, .10, .16, steel)
        for k in range(N):
            x = X[k]; beam(p, E(x), R(x), .06, .10, steel)
            if k: q = X[k - 1]; glass(p, [E(q), E(x), R(x), R(q)] if g > 0 else [E(x), E(q), R(q), R(x)], '5f8a86', 'Glass'); beam(p, E(q)*.5 + R(q)*.5, E(x)*.5 + R(x)*.5, .045, .06, steel); beam(p, E(q), (R(x) + E(x))/2, .035, .05, steel); beam(p, (E(q) + R(q))/2, R(x), .035, .05, steel); beam(p, E(q), E(x), .06, .08, steel)
        glass(p, [E(.4), R(.4), tip], '5f8a86', 'Glass')
    beam(p, tip, (b, 0, r(b)), .12, .16, steel); p.face('Lamp', [(-1.9, -.03, r(-1.9) - .10), (b - .5, -.03, r(b - .5) - .10), (b - .5, .03, r(b - .5) - .10), (-1.9, .03, r(-1.9) - .10)], (0, 0, -1)); p.lamp((2., 0, r(2.) - .14), (4., .06), 5600, 2600); p.lamp((7., 0, r(7.) - .14), (4., .06), 5600, 2600)
    glass(p, [(b, -y, e(b)), (b, y, e(b)), (b, 0, r(b))], '5f8a86', 'Glass'); m = np.array([-1.35, 0, 3.9]); return p


def rail_iron():
    """Nəsimi: posts of pale stone and a wrought iron rail with rings and scrolls, bronze and black, on the parapet."""
    p = Piece('RailIron', 'wrought iron rail on the parapet', seed=7); y = B + THICK/2; z0 = TOP + CAP; dark = '4a3a22'; n = 6; X = np.linspace(.25, OPEN - .3, n + 1)
    def run(P, Q):
        P, Q = np.array(P, float), np.array(Q, float); L = np.linalg.norm(Q - P); d = (Q - P)/L; at = lambda u, h: tuple(P + d*u + np.array([0, 0, h]))
        for h, t in ((.06, .012), (.60, .016), (.50, .009), (.16, .009)): p.rod('Steel', [at(0, h), at(L, h)], t, 6, dark, caps=(False, False))
        m = max(2, round(L/.24)); s = L/m
        for i in range(m):
            c = (i + .5)*s; R = .072
            for h in (.25, .41): p.rod('Steel', [at(c + R*cos(q), h + R*sin(q)) for q in np.arange(10)/10*2*pi], .008, 4, '6b5325', close=True)
            p.rod('Steel', [at(i*s, .06), at(i*s, .60)], .009, 5, dark, caps=(False, False)); p.rod('Steel', [at(c + R*(1 - q)*cos(q*9)*.8, .33 + R*(1 - q)*sin(q*9)*.8) for q in np.linspace(0, .85, 9)], .006, 4, '8a6d33')
    def post(x, v): p.lathe_at((x, v, z0), [(.035, 0), (.045, .02), (.03, .05), (.026, .62), (.042, .66), (.03, .70), (.05, .76), (.045, .81), (.012, .86), (0, .87)], dark)
    for g in (1, -1):
        for a, b in zip(X[:-1], X[1:]): run((a, g*y, z0), (b, g*y, z0))
        for x in X: post(x, g*y)
    run((X[-1], -y, z0), (X[-1], 0, z0)); run((X[-1], 0, z0), (X[-1], y, z0)); post(X[-1], 0); return p


def lathe_at(p, at, prof, tint, n=8, mat='Steel'):
    with p.at(at=at): p.lathe(mat, prof, n, tint)


Piece.lathe_at = lathe_at


# ---- signs
def pole_sign(name, what, spot, size=.62, high=2.9):
    p = Piece(name, what, seed=8); p.lathe_at((0, 0, 0), [(.09, 0), (.09, .02), (.04, .05), (.034, .06), (.034, high), (0, high + .005)], '8d9194', 12); a = size/2
    p.box('Steel', (-a, -.052, high - size - .05), (a, -.036, high - .05), '9fa3a6'); d = .0525
    zz = high - size - .05; show(p, spot, [(-a + .01, -d, zz + .01), (a - .01, -d, zz + .01), (a - .01, -d, zz + size - .01), (-a + .01, -d, zz + size - .01)], (0, -1, 0))
    p.solid((-.1, -.1, 0), (.1, .1, high)); return p


def metro_post(size=1.2, high=6.2, ground='b40008', ink='ffffff'):
    """The way in of the metro, to be seen from 100 m and from every side: a tall post with a lit red box, a plain white M on its four faces. A red M on white turned pink from 60 m on, the red box stays red. It stands free over kiosks, parked cars and heads."""
    p = Piece('SignMetro', 'lit red box with a white M on all four faces, on a tall post', seed=8); a = size/2; z = high - size
    p.lathe_at((0, 0, 0), [(.20, 0), (.20, .03), (.10, .09), (.085, .12), (.085, z - .03), (0, z - .03)], '8d9194', 16); p.box('Steel', (-a - .03, -a - .03, z - .05), (a + .03, a + .03, z), '3a3d40', bevel=.01); p.box('Steel', (-a - .03, -a - .03, high), (a + .03, a + .03, high + .05), '3a3d40', bevel=.01)
    for x in (-1, 1):
        for y in (-1, 1): p.box('Steel', (x*a - .025, y*a - .025, z), (x*a + .025, y*a + .025, high), '3a3d40')
    half = [[(.07, .13), (.23, .13), (.385, .87), (.25, .87)], [(.3243, .58), (.5, .32), (.5, .60), (.385, .87)]]; letter = half + [[(1 - u, v) for u, v in q[::-1]] for q in half]
    for r in ((1, 0), (0, 1), (-1, 0), (0, -1)):          # r: to the right as one looks at this face
        n = (r[1], -r[0], 0.); at = lambda u, v, o: tuple(n[k]*(a + o) + (r + (0,))[k]*(u - .5)*size for k in (0, 1)) + (z + v*size,)
        for q, o, tint in [([(0, 0), (1, 0), (1, 1), (0, 1)], 0., ground)] + [(q, .012, ink) for q in letter]: p.oriented('GlowSign', [at(u, v, o) for u, v in q], [n]*4, q, [(0, 1, 2), (0, 2, 3)], tint)
    p.solid((-.1, -.1, 0), (.1, .1, high)); return p


def exit_sign():
    p = Piece('SignExit', 'lit box "way out", hangs under a beam; the arrow points along x', seed=9); p.box('Steel', (-.55, -.05, H - .36), (.55, .05, H - .06), 'd9dadb'); [p.rod('Steel', [(x, 0, H - .06), (x, 0, H)], .008, 6, 'c0c0c0', caps=(False, False)) for x in (-.4, .4)]
    z0, z1 = H - .35, H - .07; show(p, 'exit', [(-.54, -.051, z0), (.54, -.051, z0), (.54, -.051, z1), (-.54, -.051, z1)], (0, -1, 0)); show(p, 'exit', [(.54, .051, z0), (-.54, .051, z0), (-.54, .051, z1), (.54, .051, z1)], (0, 1, 0)); return p


def board(): p = Piece('SignBoard', 'board with the streets, for a wall', seed=10); p.box('Steel', (-.62, -.10, 1.25), (.62, -.05, 2.20), 'b9bcbe'); p.box('Steel', (-.5, -.05, 1.5), (.5, 0, 1.9), '8d8f91', skip='Y'); show(p, 'board', [(-.6, -.101, 1.27), (.6, -.101, 1.27), (.6, -.101, 2.18), (-.6, -.101, 2.18)], (0, -1, 0)); return p


# ---- shops
def shop_window(k):
    """A shop that is a cupboard in the wall: frame of steel, lit shelves behind glass, the name over it."""
    w, d = 3., .46; a = w/2; sign, shelf_, name = (('sign1', 'shelf1', 'ShopWindow1'), ('sign3', 'shelf2', 'ShopWindow2'))[k]; p = Piece(name, 'shop window for a wall, 3 m', seed=20 + k); t = 'c9cccf'
    p.box('Steel', (-a, -d, 0), (a, 0, .34), '5f6468', skip='zY'); p.box('Steel', (-a, -d - .02, 2.08), (a, 0, 2.44), 'd8dadb', skip='Y'); show(p, sign, [(-a + .03, -d - .021, 2.10), (a - .03, -d - .021, 2.10), (a - .03, -d - .021, 2.42), (-a + .03, -d - .021, 2.42)], (0, -1, 0))
    for x in (-a, -a/3, a/3, a): x0 = min(max(x - .025, -a), a - .05); p.box('Steel', (x0, -d, .34), (x0 + .05, -d + .05, 2.08), t, skip='zZ')
    p.box('Steel', (-a, -d, .34), (a, -d + .05, .38), t, skip='yY') if False else None
    for g in (1, -1): x = g*(a - .012); lo, hi = sorted((g*a, g*(a - .024))); p.box('Steel', (lo, -d + .05, .34), (hi, 0, 2.08), 'e1e2e2', skip='zZY')
    for i, z in enumerate(np.linspace(.36, 2.08, 5)[1:-1]): p.box('White', (-a + .024, -d + .10, z - .012), (a - .024, -.135, z + .012), 'f0f0ee')
    show(p, shelf_, [(-a + .024, -.14, .34), (a - .024, -.14, .34), (a - .024, -.14, 2.08), (-a + .024, -.14, 2.08)], (0, -1, 0)); p.face('White', [(-a, -d, .341), (a, -d, .341), (a, -.14, .341), (-a, -.14, .341)], (0, 0, 1), 'e8e8e4')
    r = p.r; C = ['c8202a', '1d6fb8', 'f0b91c', '2f8f4a', 'e6e6e2', '7c3b8c', 'e88a2a', '222428']         # things that really stand on the shelves
    for z in (.342, .802 - .0, 1.232, 1.662):
        z = z if z < .5 else np.linspace(.36, 2.08, 5)[1:-1][int((z - .5)/.43)] + .012; x = -a + .10
        while x < a - .22:
            ww, hh, dd = r.uniform(.05, .14), r.uniform(.10, .30), r.uniform(.05, .11); c = C[int(r.integers(len(C)))]; y = -d + .12 + r.uniform(0, .06)
            if r.random() < .3: p.lathe_at((x + ww/2, y + ww/2, z), [(ww*.42, 0), (ww*.42, hh*.7), (ww*.16, hh*.82), (ww*.16, hh), (0, hh)], c, 9, 'White')
            else: p.box('White', (x, y, z), (x + ww, y + dd, z + hh), c, skip='z')
            x += ww + r.uniform(.015, .10)
    for x0, x1 in ((-a, -a/3), (-a/3, a/3), (a/3, a)): glass(p, [(x0 + .02, -d + .02, .34), (x1 - .02, -d + .02, .34), (x1 - .02, -d + .02, 2.08), (x0 + .02, -d + .02, 2.08)], '39423f', 'Glass')
    p.face('Lamp', [(-a + .1, -d + .14, 2.078), (a - .1, -d + .14, 2.078), (a - .1, -d + .20, 2.078), (-a + .1, -d + .20, 2.078)], (0, 0, -1)); p.face('White', [(-a, -d, 2.0795), (a, -d, 2.0795), (a, 0, 2.0795), (-a, 0, 2.0795)], (0, 0, -1), 'f4f4f2'); p.lamp((0, -d + .17, 2.05), (2.7, .06), 5600, 1500); p.solid((-a, -d, 0), (a, 0, 2.44)); return p


def kiosk():
    """The little shop beside the doors: rounded corners, glass on three sides, shelves to the top, rails of steel against bags."""
    w, d, a = 2.6, 1.05, 1.3; p = Piece('Kiosk', 'kiosk of glass with rounded corners, back to the wall', seed=30); r = .42; O = [(-a, 0), *[(-a + r - r*cos(q), -d + r - r*sin(q)) for q in np.linspace(0, pi/2, 5)], *[(a - r + r*sin(q), -d + r - r*cos(q)) for q in np.linspace(0, pi/2, 5)], (a, 0)]; n = len(O)
    for (z0, z1, m, t, out) in ((0, .30, 'Steel', '6b7074', 0), (1.02, 1.06, 'Steel', 'd0d3d5', .012), (2.02, 2.06, 'Steel', 'd0d3d5', .012)):
        Q = [(x*(1 + out/a), y*(1 + out/d)) for x, y in O]; p.prism(m, Q, z0, z1, 'z', t, caps=(z0 > 0, True), closed=False, smooth=True)
    band_ = [(x*1.015, y*1.03) for x, y in O]; p.prism('Steel', band_, 2.06, 2.42, 'z', 'e7e8e6', caps=(True, True), closed=False, smooth=True); show(p, 'sign2', [(-a + r, -d*1.03 - .002, 2.09), (a - r, -d*1.03 - .002, 2.09), (a - r, -d*1.03 - .002, 2.39), (-a + r, -d*1.03 - .002, 2.39)], (0, -1, 0))
    for i in range(n - 1):
        (x0, y0), (x1, y1) = O[i], O[i + 1]; [glass(p, [(x0, y0, lo), (x1, y1, lo), (x1, y1, hi), (x0, y0, hi)], '39423f', 'Glass') for lo, hi in ((.30, 1.02), (1.06, 2.02))]
        if i in (0, 1, 5, 6, 10) or i == n - 2: pass
        if i in (1, 5, 6, n - 2): p.rod('Steel', [(x0, y0, .3), (x0, y0, 2.02)], .018, 8, 'c9ccce', caps=(False, False))
    show(p, 'shelf1', [(-a + .05, -.12, .3), (a - .05, -.12, .3), (a - .05, -.12, 2.02), (-a + .05, -.12, 2.02)], (0, -1, 0)); show(p, 'flowers', [(-a + .3, -d + .35, .305), (a - .3, -d + .35, .305), (a - .3, -d + .36, .98), (-a + .3, -d + .36, .98)], (0, -1, 0)); show(p, 'papers', [(a - .3, -d + .37, .305), (-a + .3, -d + .37, .305), (-a + .3, -d + .37, .98), (a - .3, -d + .37, .98)], (0, 1, 0)); p.box('White', (-a + .3, -d + .33, .98), (a - .3, -d + .62, 1.01), 'dcdcd6')
    for z in (.42, .60): q = [(x*1.06, y*1.07, z) for x, y in O]; p.rod('Steel', q, .014, 6, 'dcdedf')
    p.face('Lamp', [(-.8, -.65, 2.018), (.8, -.65, 2.018), (.8, -.5, 2.018), (-.8, -.5, 2.018)], (0, 0, -1)); p.lamp((0, -.58, 1.99), (1.6, .15), 5200, 1700); p.solid((-a, -d, 0), (a, 0, 2.42)); return p


def stall():
    """A flower seller: buckets on two steps of wood, a folding table with papers, a stool."""
    p = Piece('Stall', 'flowers in buckets and a table with papers, for a wall', seed=31); r = p.r; wood = '8a6a45'; p.box('White', (-1.5, -.40, .38), (.2, -.06, .42), wood); p.box('White', (-1.5, -.78, .16), (.2, -.42, .20), wood); [p.box('White', (x, y0, 0), (x + .04, y1, z), wood, skip='zZ') for x in (-1.46, -.68, .12) for y0, y1, z in ((-.38, -.08, .38), (-.76, -.44, .16))]
    C = ['c8142a', 'f2f0ea', 'f3b7c6', 'f5cf35', 'e2571d', 'b03a8c']
    for z, y in ((.42, -.23), (.20, -.60)):
        for i in range(5):
            x = -1.32 + .34*i; t = ['3c5f8a', '4a4a4c', 'a83232', '2f6b4a'][int(r.integers(4))]; p.lathe_at((x, y, z), [(.095, 0), (.125, .25), (.118, .25), (.09, .16), (0, .16)], t, 10, 'White'); c = C[int(r.integers(6))]
            for _ in range(11):
                u, v, h = r.normal(0, .075), r.normal(0, .07), r.uniform(.36, .52); p.rod('White', [(x + u*.3, y + v*.3, z + .17), (x + u, y + v, z + h)], .005, 3, '3f7a34', caps=(False, False))
                with p.at(at=(x + u, y + v, z + h)): p.blob('White', (.034, .034, .028), 6, 4, c, rough=.25)
            for _ in range(5):
                u, v, h = r.normal(0, .1), r.normal(0, .09), r.uniform(.26, .40)
                with p.at(at=(x + u, y + v, z + h)): p.blob('White', (.05, .02, .035), 5, 3, '2f5f2a', rough=.3)
    p.box('White', (.45, -.72, .70), (1.5, -.12, .73), 'c9b48c'); [p.rod('Steel', [(x, y, 0), (x + g*.0, y, .70)], .014, 6, '777a7c', caps=(False, False)) for x, g in ((.5, 1), (1.45, -1)) for y in (-.68, -.16)]; show(p, 'papers', [(.48, -.70, .7315), (1.47, -.70, .7315), (1.47, -.14, .7315), (.48, -.14, .7315)], (0, 0, 1))
    p.box('White', (.62, -1.12, .40), (.94, -.80, .43), '8f3a2c'); [p.rod('Steel', [(x, y, 0), (x*.97 + .02, y, .40)], .011, 5, '6a6d70', caps=(False, False)) for x in (.64, .92) for y in (-1.10, -.82)]; p.solid((-1.5, -.8, 0), (1.5, 0, .8)); return p


def names():
    import importlib.util
    q = importlib.util.spec_from_file_location('every', os.path.join(HERE, 'all.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m.NAMES


def things():
    seen = set(); yield lambda: name_piece('NamePassage', ['YERALTI', 'PİYADA KEÇİDİ'], .17, .30)
    for s, n in names().items():
        if n not in seen: seen.add(n); yield lambda s=s, n=n: name_piece(n, ['BAKI METROPOLİTENİ', f'“{upper(s.replace("-2", ""))}”', 'STANSİYASI'] if len(s) > 12 else ['BAKI METROPOLİTENİ', f'“{upper(s.replace("-2", ""))}” STANSİYASI'])
    yield roof_green; yield roof_point; yield rail_iron; yield lambda: pole_sign('SignWay', 'blue sign of a passage under the street, on a pole', 'way'); yield metro_post; yield exit_sign; yield board; yield lambda: shop_window(0); yield lambda: shop_window(1); yield kiosk; yield stall


def upper(t): return t.replace('i', 'İ').replace('ı', 'I').upper()
