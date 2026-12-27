"""Group 3: street trade."""
import numpy as np
from math import cos, sin, pi, tau, radians
from shapes import Piece, turn, rounded, circle, lin, weldnormals
from textures import spot, SIGNS, GOODS
WOOD, OLDWOOD, WHITE, GREEN, DARK, BLACK = 'd9b98c', 'a98a66', 'f1efe9', '1f5138', '2c2f31', '1b1c1d'
ICO = None


def ball(p, x, y, z, r, tint, squash=1., mat='StreetGoods'):
    """A fruit of 20 triangles."""
    global ICO
    if ICO is None:
        g = (1 + 5**.5)/2; V = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)])/(1 + g*g)**.5
        ICO = V, np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    V, F = ICO; q = p.r.normal(0, 1, (3, 3)); q, _ = np.linalg.qr(q); W = V@q; u0, v0, u1, v1 = spot('skin', 3); c = lin(tint)*p.r.uniform(.82, 1.12); p.oriented(mat, W*[r, r, r*squash] + [x, y, z], W/[1, 1, squash], np.stack([u0 + (u1 - u0)*(.5 + .5*W[:, 0]), v0 + (v1 - v0)*(.5 + .5*W[:, 1])], 1), F, np.minimum(c, 1.))


def mound(p, x0, y0, x1, y1, z, h, tint='ffffff', row='balls', nx=4, ny=3, rough=.012, low=.05):
    """Goods heaped in a box: a bent sheet whose rim lies inside the boards."""
    X, Y = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); g = GOODS[row]; u0, v0, v1 = p.r.random(), (g[1] + 4)/1024, (g[3] - 4)/1024; Q, UV = np.zeros((ny + 1, nx + 1, 3)), np.zeros((ny + 1, nx + 1, 2)); k = 1/1.2
    for j, y in enumerate(Y):
        for i, x in enumerate(X):
            s, t = 2*i/nx - 1, 2*j/ny - 1; e = 0 < i < nx and 0 < j < ny; Q[j, i] = (x, y, z - low if not e else z + h*(1.08 - .5*s*s - .5*t*t) + p.r.normal(0, rough)); UV[j, i] = (u0 + (x - x0)*k, v0 + (v1 - v0)*j/ny*min(1, (y1 - y0)/.3))
    R, C = Q.shape[:2]; i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + C + 1], 1), np.stack([q, q + C + 1, q + C], 1)]); V = Q.reshape(-1, 3); p.add('StreetGoods', V, weldnormals(V, F, np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])), UV.reshape(-1, 2), F, tint); return Q


def tray(p, x0, y0, x1, y1, z0, z1, tint=WOOD, mat='StreetWood', t=.014, floor=True):
    """A crate of four boards."""
    p.box(mat, (x0, y0, z0), (x1, y0 + t, z1), tint, skip='' if floor else 'z'); p.box(mat, (x0, y1 - t, z0), (x1, y1, z1), tint, skip='' if floor else 'z'); p.box(mat, (x0, y0 + t*.9, z0), (x0 + t, y1 - t*.9, z1 - .002), tint); p.box(mat, (x1 - t, y0 + t*.9, z0), (x1, y1 - t*.9, z1 - .002), tint)
    if floor: p.box(mat, (x0 + t*.5, y0 + t*.5, z0 + .004), (x1 - t*.5, y1 - t*.5, z0 + .012), tint)


def slats(p, x0, x1, y, z0, z1, n, tint, t=.016, gap=.35):
    w = (x1 - x0)/n
    for i in range(n): c = lin(tint)*p.r.uniform(.8, 1.1); p.box('StreetWood', (x0 + i*w + w*gap*.5, y - t, z0), (x0 + (i + 1)*w - w*gap*.5, y, z1 - p.r.uniform(0, .01)), np.minimum(c, 1))


def armudu(p, x, y, z, glass=8):
    """The pear glass with tea on its saucer."""
    with p.at(at=(x, y, z)):
        p.lathe('StreetMetal', [(0, 0), (.054, .012), (0, .008)], glass, 'f4f1ea', sharp=60)
        p.lathe('StreetMetal', [(0, .006), (.017, .009), (.027, .020), (.030, .036), (.0205, .062), (.0265, .088), (.029, .096), (0, .089)], glass, sharp=70, tints=['7d2a0c', '7d2a0c', '9c3a10', 'a5400f', '8f350f', 'c9a98a', 'efe9df', 'a0410f'])


def tea_table():
    p = Piece('TeaTable', 'Tea house table with a cloth, a tray, a tea pot, sugar and two pear glasses', limit=400); w, h = .40, .74
    c, d = '8c2a2c', '6d2022'; o, e = w + .012, w - .003; p.poly('StreetCloth', [(-w, -w, h), (w, -w, h), (w, w, h), (-w, w, h)], None, c); p.poly('StreetCloth', [(-e, e, h - .006), (e, e, h - .006), (e, -e, h - .006), (-e, -e, h - .006)], None, d); v = w + .008
    for k in range(4):
        with p.at(z=90*k): p.poly('StreetCloth', [(-o, -o, h - .13), (o, -o, h - .13), (w, -w, h), (-w, -w, h)], None, c); p.poly('StreetCloth', [(v, -v, h - .13), (-v, -v, h - .13), (-e, -e, h - .006), (e, -e, h - .006)], None, d); p.poly('StreetCloth', [(-v, -v, h - .13), (v, -v, h - .13), (o, -o, h - .13), (-o, -o, h - .13)], None, d); p.box('StreetWood', (-w + .03, -w + .03, -.02), (-w + .075, -w + .075, h - .004), '6b4a30', skip='z')
    with p.at(z=12, at=(.02, .05, h)): p.lathe('StreetMetal', [(0, .001), (.15, .002), (.165, .014), (0, .006)], 9, 'c9ccd0')
    with p.at(at=(.05, .11, h + .006)):
        p.lathe('StreetMetal', [(.035, 0), (.062, .035), (.058, .075), (.030, .10), (.012, .112), (0, .125)], 8, 'f3efe6', sharp=60, tints=['f3efe6', 'b3202c', 'f3efe6', 'b3202c', 'f3efe6', 'c9a03a'])
        p.rod('StreetMetal', [(.050, 0, .035), (.088, 0, .060), (.105, 0, .100)], [.013, .009, .006], 4, 'f3efe6'); p.rod('StreetMetal', [(-.040, 0, .085), (-.092, 0, .072), (-.088, 0, .035), (-.045, 0, .022)], .006, 4, 'f3efe6', caps=(False, False))
    armudu(p, -.06, -.02, h + .006, 6); armudu(p, .19, -.22, h, 6); p.box('StreetMetal', (-.10, .09, h + .006), (-.055, .13, h + .034), 'fbfaf6', skip='z'); return p


def tea_chair():
    p = Piece('TeaChair', 'Wooden chair of a tea house, looks to -Y; place it round the table turned inwards', limit=400); c = '7a5232'; s = .21
    for x in (-1, 1): p.box('StreetWood', (x*s - .017, -s - .017, -.02), (x*s + .017, -s + .017, .435), c, skip='zZ'); q = [(x*s - .017, s - .017), (x*s + .017, s + .017)]; p.prism('StreetWood', [(s - .017, -.02), (s + .017, -.02), (s + .017, .45), (s + .085, .90), (s + .055, .90), (s - .017, .45)], q[0][0], q[1][0], 'x', c); p.box('StreetWood', (x*s - .010, -s + .01, .20), (x*s + .010, s - .01, .23), c)
    p.box('StreetWood', (-s - .02, -s - .03, .43), (s + .02, s + .015, .455), 'a4734a', bevel=.008); p.box('StreetWood', (-s + .01, -s - .010, .37), (s - .01, -s + .010, .43), c); p.box('StreetWood', (-s + .003, -.010, .205), (s - .003, .010, .225), c)
    for z, t in ((.60, .05), (.70, .05), (.80, .08)): y = s + (z - .45)*.151; p.prism('StreetWood', [(y - .006, z), (y + .012, z), (y + .012 + t*.151, z + t), (y - .006 + t*.151, z + t)], -s + .012, s - .012, 'x', c)
    return p


def cloth_roof(p, r, z0, z1, n=8, drop=.16, tints=('8f1d24', 'efe6d2'), start=None, mat='StreetCloth', scallop=False, ribs=None, zedge=None):
    """A tent roof over a regular outline: outside, inside and a hanging edge, closed."""
    a = [(pi/n if start is None else start) + i*tau/n for i in range(n)]; k = 1 - .008/(r*cos(pi/n)); O = [np.array([r*cos(q), r*sin(q), z0]) for q in a]; top, low = np.array([0, 0, z1]), np.array([0, 0, z1 - .016]); D = np.array([0, 0, drop]); I = [q*[k, k, 1] - [0, 0, .008] for q in O]; J = [q*[k, k, 1] - D for q in O]
    for i in range(n):
        j = (i + 1) % n; c = tints[i % len(tints)]; dark = lin(c)*.7
        p.poly(mat, [O[i], O[j], top], None, c); p.poly(mat, [I[j], I[i], low], None, dark); p.poly(mat, [O[i] - D, O[j] - D, O[j], O[i]], None, c); p.poly(mat, [J[j], J[i], I[i], I[j]], None, dark); p.poly(mat, [J[i], J[j], O[j] - D, O[i] - D], None, c)


def umbrella():
    p = Piece('CafeUmbrella', 'Square cafe umbrella on a wooden pole with a stone foot, 2.6 m across', limit=400, hit=((0, 0, 1.2), (.5, .5, 2.4))); r = 1.84
    cloth_roof(p, r, 2.22, 2.72, 4, .17, ('ece4d2',), pi/4); p.rod('StreetWood', [(0, 0, .03), (0, 0, 2.70)], .024, 7, 'b58a5a'); p.lathe('StreetWood', [(0, 2.675), (.03, 2.68), (.028, 2.76), (0, 2.79)], 7, 'b58a5a'); p.box('StreetStone', (-.27, -.27, -.03), (.27, .27, .08), '9c9890', bevel=.015, skip='z'); p.lathe('StreetWood', [(.038, .07), (.038, .34), (0, .35)], 7, '4c4a46'); p.lathe('StreetWood', [(0, 1.78), (.045, 1.785), (.045, 1.84), (0, 1.845)], 7, 'b58a5a')
    for i in range(8): a = i*pi/4; R = r*.97 if i % 2 else r*.97*cos(pi/4); u = lambda k: 2.72 - .012 - .5*k/(r if i % 2 else r*cos(pi/4)) - .022; p.rod('StreetWood', [(.02*cos(a), .02*sin(a), u(.02)), (R*cos(a), R*sin(a), u(R))], .009, 3, 'b58a5a'); p.rod('StreetWood', [(.04*cos(a), .04*sin(a), 1.81), (R*.55*cos(a), R*.55*sin(a), u(R*.55))], .008, 3, 'b58a5a')
    return p


def tent():
    p = Piece('AwningTent', 'Trader\'s tent, 3 x 3 m, white and red edge, on four steel legs', limit=400, hit=None); r = 1.5*2**.5
    W = 1.5; top = np.array([0, 0, 2.95]); k = np.array([.993, .993, 1]); low = np.array([0, 0, .012]); r0 = spot('stripes'); uv = [(r0[0], r0[1]), (r0[2], r0[1]), (r0[2], r0[3]), (r0[0], r0[3])]
    for i in range(4):
        with p.at(z=90*i):
            A, B = np.array([-W, -W, 2.12]), np.array([W, -W, 2.12]); a, b = A*[.5, .5, 1] + [0, 0, .34], B*[.5, .5, 1] + [0, 0, .34]; D = np.array([0, 0, .22]); s = lambda q: q*k - low
            p.poly('StreetCloth', [A, B, b, a], None, 'f0ede5'); p.poly('StreetCloth', [a, b, top], None, 'f0ede5'); p.poly('StreetCloth', [s(B), s(A), s(a), s(b)], None, 'b9b6ae'); p.poly('StreetCloth', [s(b), s(a), top - low], None, 'b9b6ae')
            p.poly('StreetSigns', [A - D, B - D, B, A], uv); p.poly('StreetSigns', [B*k - D, A*k - D, s(A), s(B)], uv, 'c0c0c0'); p.poly('StreetSigns', [A*k - D, B*k - D, B - D, A - D], [(r0[0], r0[1])]*4)
            p.box('StreetMetal', (-W + .03, -W + .03, -.03), (-W + .065, -W + .065, 2.10), 'dcdcda', skip='z'); p.box('StreetMetal', (-W + .0, -W + .0, -.03), (-W + .10, -W + .10, .012), 'c9c9c6', skip='z'); p.box('StreetMetal', (-W + .06, -W + .035, 2.05), (W - .06, -W + .06, 2.09), 'dcdcda')
    return p


FRUIT = {'tomato': ('c8281c', .034), 'orange': ('ee7a14', .040), 'apple': ('b01f22', .038), 'green': ('9db13a', .038), 'lemon': ('ecc02c', .030), 'pomegranate': ('a3242c', .046), 'plum': ('53264a', .024), 'peach': ('e59a4e', .036), 'cucumber': ('3d6b26', .022), 'potato': ('b08c5c', .032), 'eggplant': ('33203a', .034), 'quince': ('d8b83a', .045)}


def heap(p, x0, y0, x1, y1, z, kind, n=10, h=.05):
    c, r = FRUIT[kind]; Q = mound(p, x0, y0, x1, y1, z, h, np.minimum(lin(c)*1.25, 1), 'balls', 4, 3)
    for i in range(n):
        a, b = p.r.uniform(.75, 2.25), p.r.uniform(.75, 3.25); j, k = int(a), int(b); u, v = a - j, b - k; q = (Q[j, k]*(1 - v) + Q[j, k + 1]*v)*(1 - u) + (Q[j + 1, k]*(1 - v) + Q[j + 1, k + 1]*v)*u; ball(p, *(q + [0, 0, r*.45]), r, c)


def fruit_stand():
    p = Piece('FruitStand', 'Fruit and vegetable stand: three steps of crates on a slatted front, under a cloth roof', limit=2500, hit=((0, .05, .6), (2.5, 1.5, 1.2))); W = 1.2
    slats(p, -W, W, -.60, -.03, .42, 14, 'b58e5e'); p.box('StreetWood', (-W, -.602, .02), (-W + .02, .70, .40), '7a5c3c'); p.box('StreetWood', (W - .02, -.602, .02), (W, .70, .40), '7a5c3c'); p.box('StreetWood', (-W + .015, -.59, -.03), (W - .015, -.57, .42), '2a1d12', skip='z')
    kinds = [['tomato', 'cucumber', 'orange', 'lemon'], ['apple', 'potato', 'green', 'pomegranate'], ['quince', 'eggplant', 'peach', 'tomato']]
    for j in range(3):
        y0, z = -.60 + j*.40, .42 + j*.17
        p.box('StreetWood', (-W, y0 + .01, z - .03), (W, y0 + .43, z), OLDWOOD)
        if j: p.box('StreetWood', (-W + .01, y0 + .02, z - .19), (W - .01, y0 + .035, z - .02), '6d5034')
        for i in range(4):
            x = -W + .015 + i*.5975; k = kinds[j][i]; tray(p, x, y0 + .015, x + .575, y0 + .385, z - .004, z + .115, ('d9b98c', 'c9a271', '2a2c2d', 'e2c79c')[int(p.r.integers(4))], floor=False)
            if j == 2 and i == 1: mound(p, x + .007, y0 + .022, x + .568, y0 + .378, z + .10, .09, 'ffffff', 'herbs', 4, 3)
            else: heap(p, x + .007, y0 + .022, x + .568, y0 + .378, z + .085, k, (7, 5, 3)[j], .085)
    for x in (-W + .03, W - .03):
        p.box('StreetWood', (x - .02, -.72, -.03), (x + .02, -.68, 2.05), WOOD, skip='z'); p.box('StreetWood', (x - .02, .66, -.03), (x + .02, .70, 2.35), WOOD, skip='z')
    L = W + .12; z = lambda y: 2.36 - (.78 - y)*.20; n = 8
    for i in range(n):
        a, b = -L + i*2*L/n, -L + (i + 1)*2*L/n; c = ('2f6b43', 'ece6d6')[i % 2]; y0, y1 = -1.0, .78; F = [(a, y0, z(y0)), (b, y0, z(y0)), (b, y1, z(y1)), (a, y1, z(y1))]; p.poly('StreetCloth', F, None, c); p.poly('StreetCloth', [(b, y0 + .008, z(y0) - .012), (a, y0 + .008, z(y0) - .012), (a, y1, z(y1) - .012), (b, y1, z(y1) - .012)], None, lin(c)*.7)
        p.poly('StreetCloth', [(a, y0, z(y0) - .19), (b, y0, z(y0) - .19), (b, y0, z(y0)), (a, y0, z(y0))], None, c); p.poly('StreetCloth', [(b, y0 + .008, z(y0) - .19), (a, y0 + .008, z(y0) - .19), (a, y0 + .008, z(y0) - .012), (b, y0 + .008, z(y0) - .012)], None, lin(c)*.7); p.poly('StreetCloth', [(a, y0 + .008, z(y0) - .19), (b, y0 + .008, z(y0) - .19), (b, y0, z(y0) - .19), (a, y0, z(y0) - .19)], None, c); p.poly('StreetCloth', [(a, y1, z(y1)), (b, y1, z(y1)), (b, y1, z(y1) - .012), (a, y1, z(y1) - .012)], None, c)
    for x, s in ((-L, -1), (L, 1)): Q = [(x, -1.0, z(-1.) - .19), (x, -.992, z(-1.) - .19), (x, -.992, z(-1.) - .012), (x, .78, z(.78) - .012), (x, .78, z(.78)), (x, -1.0, z(-1.))]; p.oriented('StreetCloth', Q, [(s, 0, 0)]*6, [(0, 0)]*6, [(0, 1, 2), (0, 2, 5), (2, 3, 4), (2, 4, 5)], '2f6b43' if s < 0 else 'ece6d6')
    return p


def bucket(p, x, y, z, r, h, tint, n=8, mat='StreetMetal'):
    with p.at(at=(x, y, z)): p.lathe(mat, [(r*.78, 0), (r, h), (r*1.05, h + .004), (r*.93, h + .002), (r*.90, h*.72), (0, h*.72)], n, tint, sharp=50)


def bloom(p, x, y, z, r, tint, mat='StreetGoods'):
    """One flower head: a flat eight-sided drop."""
    t = p.r.uniform(0, 1.5); c = np.minimum(lin(tint)*p.r.uniform(.8, 1.15), 1); V = np.array([(cos(t + i*tau/4)*r, sin(t + i*tau/4)*r, p.r.uniform(-.1, .1)*r) for i in range(4)] + [(0, 0, .55*r), (0, 0, -.7*r)]) + [x, y, z]; F = [(i, (i + 1) % 4, 4) for i in range(4)] + [((i + 1) % 4, i, 5) for i in range(4)]; N = V - [x, y, z - .3*r]; a = spot('skin', 4); p.oriented(mat, V, N, [(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3]), ((a[0] + a[2])/2, (a[1] + a[3])/2), (a[0], a[1])], F, c)


def posy(p, x, y, z, r, h, u, n=7):
    """A bunch of flowers: a rounded cap over stems; u says where in the row of colours."""
    g = GOODS['flowers']; v0, v1 = (g[1] + 6)/1024, (g[3] - 6)/1024; a = np.arange(n + 1)/n*tau; rows = [(.30, 0., .02), (.92, .48, .30), (.80, .82, .62), (0., .95, .95)]; Q, UV = [], []
    for k, t, v in rows: j = 1 + p.r.normal(0, .06, n + 1); j[-1] = j[0]; Q.append(np.stack([x + r*k*j*np.cos(a), y + r*k*j*np.sin(a), np.full(n + 1, z + h*t)], 1)); UV.append(np.stack([u + (Q[-1][:, 0] - x)/1.2, v0 + (v1 - v0)*np.clip((Q[-1][:, 2] - z)/.36*.92 + .04 + .10*np.sin(a)*(k < .5)*(t > .5), 0, 1)], 1))
    Q, UV = np.array(Q), np.array(UV); R, C = Q.shape[:2]; i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + C + 1], 1), np.stack([q, q + C + 1, q + C], 1)]); V = Q.reshape(-1, 3); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-10; sh = np.repeat([.5, .95, 1., 1.], C); p.add('StreetGoods', V, weldnormals(V, F[ok], g[ok]), UV.reshape(-1, 2), F[ok], np.ones(3)*sh[:, None]); c = ('b3122a', 'd8234a', 'f2eee6', 'f4c21b', 'e887ac', 'f0eadf', '8d2a7c', 'e2621e')[int(u*8) % 8]
    for i in range(5): q, k = i*2.4 + p.r.normal(0, .2), r*(.15 + .72*((i + .5)/5)**.5); bloom(p, x + k*cos(q), y + k*sin(q), z + h*(.98 - .42*(k/r)**2), .05, c)


def flower_stand():
    p = Piece('FlowerStand', 'Flower stand: three steps of black buckets with bunches, cloth roof on a steel frame', limit=2500, hit=((0, .0, .6), (2.4, 1.3, 1.2))); W = 1.2; k = 0
    for j, (y, z) in enumerate(((-.42, .16), (0., .42), (.40, .70))):
        p.box('StreetMetal', (-W, y - .20, z - .03), (W, y + .20, z), 'd6d8d6'); p.box('StreetMetal', (-W + .02, y - .19, -.03), (W - .02, y - .17, z - .02), '8f9492', skip='z') if j == 0 else p.box('StreetMetal', (-W + .02, y - .19, z - .29), (W - .02, y - .175, z - .02), '8f9492')
        for i in range(6 - j % 2):
            x = -W + .2 + i*.4 + (j % 2)*.2 + p.r.uniform(-.02, .02); r = p.r.uniform(.10, .125); h = p.r.uniform(.22, .27); bucket(p, x, y + p.r.uniform(-.02, .02), z, r, h, ('1c1e20', '1c1e20', '2f4a3a', 'e6e6e2')[int(p.r.integers(4))], 7); posy(p, x, y, z + h*.70, .185 + p.r.uniform(-.02, .03), .36, (k % 8 + .5)/8); k += 1 + int(p.r.integers(3))
    for x in (-W, W):
        for y, h in ((-.68, 2.0), (.62, 2.3)): p.box('StreetMetal', (x - .015, y - .015, -.03), (x + .015, y + .015, h), 'c9ccca', skip='z')
    a, b = np.array([-W - .1, -.95, 1.98]), np.array([W + .1, .70, 2.34]); c = 'c2405e'; v = lambda x, y, z: np.array([x, y, z]); A, B, C, D = v(a[0], a[1], a[2]), v(b[0], a[1], a[2]), v(b[0], b[1], b[2]), v(a[0], b[1], b[2]); t = v(0, 0, .012); d = v(0, 0, .18); o = v(0, .008, 0)
    p.poly('StreetCloth', [A, B, C, D], None, c); p.poly('StreetCloth', [D - t, C - t, B + o - t, A + o - t], None, '84293e'); p.poly('StreetCloth', [A - d, B - d, B, A], None, 'f0e6e0'); p.poly('StreetCloth', [B + o - d, A + o - d, A + o - t, B + o - t], None, 'a89f9a'); p.poly('StreetCloth', [A + o - d, B + o - d, B - d, A - d], None, c); p.poly('StreetCloth', [C, C - t, D - t, D], None, c)
    for P, s in (((A, D, D - t, A + o - t, A + o - d, A - d), -1), ((B, C, C - t, B + o - t, B + o - d, B - d), 1)): p.oriented('StreetCloth', P, [(s, 0, 0)]*6, [(0, 0)]*6, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], c)
    return p


def fridge(p, x, y0, y1, z=.10, w=.62, h=1.95):
    """Upright drinks fridge with a glass door."""
    p.box('StreetMetal', (x - w/2, y0, z), (x + w/2, y1, z + h), '17191c', bevel=.012); u0, v0, u1, v1 = spot('shelf'); f = .5; p.box('StreetSigns', (x - w/2 + .05, y0 - .004, z + .24), (x + w/2 - .05, y0 + .01, z + h - .26), 'ffffff', faces={'y': ((u0 + .01, v0 + .004, u0 + .16, v1 - .004), None, None)}, shift=(.4, .1))
    p.box('StreetMetal', (x - w/2 + .02, y0 - .012, z + h - .22), (x + w/2 - .02, y0 + .01, z + h - .03), '1d4f9c'); p.box('StreetMetal', (x + w/2 - .045, y0 - .035, z + .8), (x + w/2 - .025, y0 - .012, z + 1.25), 'd0d3d5'); p.box('StreetMetal', (x - w/2 + .03, y0 + .03, -.03), (x + w/2 - .03, y1 - .03, z + .02), '101112', skip='z')


def fridge_piece():
    p = Piece('DrinksFridge', 'Upright drinks fridge before a shop or beside a kiosk, glass door to -Y', limit=400); fridge(p, 0, -.32, .32); return p


def kiosk_old():
    p = Piece('KioskOld', 'Old press kiosk: green tin roof like a tent with a scalloped edge, white window grid, green wall, shelf and boxes of sweets', limit=2500, hit=((0, 0, 1.15), (2.2, 2.2, 2.3))); R = 1.12; n = 8; a = [-pi/2 - pi/8 + i*pi/4 for i in range(n)]; P = lambda r, i, z: np.array([r/cos(pi/8)*cos(a[i % n]), r/cos(pi/8)*sin(a[i % n]), z])
    pl = lambda r, z0, z1, c, m='StreetMetal': [p.poly(m, [P(r, i, z0), P(r, i + 1, z0), P(r, i + 1, z1), P(r, i, z1)], None, c) for i in range(n)]
    pl(R + .04, -.05, .14, '4a4a47', 'StreetMetal'); [p.poly('StreetMetal', [P(R + .04, i, .14), P(R + .04, i + 1, .14), P(R - .05, i + 1, .14), P(R - .05, i, .14)], None, '5a5a56') for i in range(n)]
    pl(R, .10, 2.35, GREEN); [p.poly('StreetMetal', [P(R, i, .10), P(R, i + 1, .10), np.array([0, 0, .10])][::-1], None, GREEN) for i in range(n)]; [p.poly('StreetMetal', [P(R, i, 2.35), P(R, i + 1, 2.35), np.array([0, 0, 2.35])], None, GREEN) for i in range(n)]
    W = 2*R*np.tan(pi/8)
    for i in range(n):
        with p.at(z=45*i):
            p.box('StreetMetal', (-W/2 - .025, -R - .022, .10), (-W/2 + .03, -R + .05, 2.36), 'eceae4')
            if i in (3, 4, 5):       # the back: closed panels
                p.box('StreetMetal', (-W/2 + .10, -R - .012, .30), (W/2 - .10, -R + .01, 1.02), '2a6446'); p.box('StreetMetal', (-W/2 + .10, -R - .012, 1.12), (W/2 - .10, -R + .01, 2.10), '2a6446'); continue
            u0, v0, u1, v1 = spot('shelf2' if i % 2 else 'news'); k = .33*(i % 3) if i % 2 else .0
            f = (u0 + (u1 - u0)*k, v0, u0 + (u1 - u0)*(k + .33), v1) if i % 2 else (u0, v0, u0 + (u1 - u0)*.8, v1)
            p.box('StreetSigns', (-W/2 + .03, -R - .006, 1.06), (W/2 - .03, -R + .01, 2.12), 'ffffff' if i % 2 else 'e0e0e0', faces={'y': (f, None, None)}, shift=(.4, .1))
            for z, h in ((1.02, .05), (1.55, .035), (2.10, .06)): p.box('StreetMetal', (-W/2 + .02, -R - .030, z), (W/2 - .02, -R + .02, z + h), 'eceae4')
            p.box('StreetMetal', (-.018, -R - .028, 1.05), (.018, -R + .02, 2.12), 'eceae4')
            p.box('StreetMetal', (-W/2 + .08, -R - .010, .22), (W/2 - .08, -R + .01, .92), '2a6446')
    # roof: slightly hollow, with letters on three sides of the hanging edge
    r0, z0, zt = 1.62, 2.30, 2.98; dark = '184330'
    for i in range(n):
        A, B, C, D = P(r0, i, z0), P(r0, i + 1, z0), P(r0*.5, i + 1, z0 + .36), P(r0*.5, i, z0 + .36); top = np.array([0, 0, zt]); I = lambda q: q*[.985, .985, 1] - [0, 0, .012]; c = ('2a6a49', '245f41')[i % 2]
        p.poly('StreetMetal', [A, B, C, D], None, c); p.poly('StreetMetal', [D, C, top], None, c); p.poly('StreetMetal', [I(B), I(A), I(D), I(C)], None, dark); p.poly('StreetMetal', [I(C), I(D), top - [0, 0, .03]], None, dark)
        m = 6; E = [A*(1 - t) + B*t for t in np.linspace(0, 1, m + 1)]; hang = lambda t: .20; lo = [E[j] - [0, 0, .20] for j in range(m + 1)]
        if i in (7, 0, 1): b = spot('bandC'); p.poly('StreetSigns', [lo[0], lo[-1], B, A], [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])])
        else: p.poly('StreetMetal', [lo[0], lo[-1], B, A], None, c)
        p.poly('StreetMetal', [lo[-1]*[.985, .985, 1], lo[0]*[.985, .985, 1], I(A), I(B)], None, dark)
        for j in range(m):      # scallops
            u, v = lo[j], lo[j + 1]; w = [u, u*.85 + v*.15 - [0, 0, .042], u*.5 + v*.5 - [0, 0, .062], u*.15 + v*.85 - [0, 0, .042], v]; k = np.array([.985, .985, 1]); p.poly('StreetMetal', w[:1] + w[1:], None, c); p.poly('StreetMetal', [q*k for q in w[::-1]], None, dark); [p.poly('StreetMetal', [q*k, r_*k, r_, q], None, c) for q, r_ in zip(w[:-1], w[1:])]; p.poly('StreetMetal', [w[0], w[-1], w[-1]*k, w[0]*k], None, c)
        p.poly('StreetMetal', [lo[0]*[.985, .985, 1], lo[-1]*[.985, .985, 1], lo[-1], lo[0]], None, c)
    for i in range(7, 10):       # lamps on a wire under the edge
        A, B = P(r0*.97, i, z0 - .27), P(r0*.97, i + 1, z0 - .27)
        for t in (.14, .5, .86): q = A*(1 - t) + B*t; ball(p, *q, .036, 'fbfaf4', mat='StreetMetal')
    for x, z, w, h in ((-.36, .80, .10, .13), (-.22, .76, .13, .09), (.20, .78, .11, .15), (.35, .60, .09, .12)): p.box('StreetMetal', (x - w/2, -R - .018, z - h/2), (x + w/2, -R - .005, z + h/2), ('e9e7df', 'cfd8dc', 'f2efe6', 'd9d2b8')[int(w*100) % 4])
    p.lathe('StreetMetal', [(.09, zt - .05), (.05, zt + .03), (.06, zt + .07), (0, zt + .12)], 8, '2a6a49')
    # shelf before the window, boxes of sweets below it
    p.box('StreetMetal', (-.62, -R - .40, .97), (.62, -R + .01, 1.0), 'eceae4')
    for x in (-.5, .5): p.prism('StreetMetal', [(-R - .34, .97), (-R + .01, .62), (-R + .01, .66), (-R - .29, .97)], x - .012, x + .012, 'x', 'eceae4')
    r = p.r; cols = ('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e6e0d0', '9a3f8c', 'e47f22'); x = -.58
    while x < .40: w, h = r.uniform(.09, .2), r.uniform(.05, .16); p.box('StreetMetal', (x, -R - .36, 1.0), (x + w, -R - .36 + r.uniform(.12, .28), 1.0 + h), cols[r.integers(7)], skip='z'); x += w + r.uniform(.005, .03)
    p.box('StreetMetal', (-.80, -R - .62, .34), (.80, -R - .08, .37), '7a7d7b')
    for x in (-.74, .74):
        for y in (-R - .56, -R - .14): p.box('StreetMetal', (x - .014, y - .014, -.03), (x + .014, y + .014, .35), 'e4e4e0', skip='z')
    for i in range(4):
        x = -.78 + i*.39; c = cols[r.integers(7)]; tray(p, x, -R - .60, x + .37, -R - .12, .366, .50, c, 'StreetMetal', floor=False); u = spot('cases'); s = r.uniform(0, .3); X = (x + .008, x + .362); Y = (-R - .592, -R - .128); p.box('StreetSigns', (X[0], Y[0], .38), (X[1], Y[1], .475), 'ffffff', skip='z', faces={'Z': ((s, u[1], s + .16, u[3]), None, None)}, shift=(.1, .02))
    return p


def kiosk_new():
    p = Piece('KioskNew', 'New kiosk of steel and glass, 2.6 x 1.9 m, dark case, glass on three sides, lit band with letters', limit=2500, hit=((0, 0, 1.4), (2.6, 1.9, 2.8))); W, D = 1.3, .95; S = 'b9bdc0'
    p.box('StreetMetal', (-W + .05, -D + .05, -.05), (W - .05, D - .05, .12), '2a2b2c', skip='z'); p.box('StreetMetal', (-W + .03, -D + .03, .10), (W - .03, D - .03, 2.40), '34383b'); p.box('StreetMetal', (-W - .10, -D - .22, 2.36), (W + .10, D + .05, 2.80), '1c1e20', bevel=.02)
    b = spot('bandB'); p.box('StreetSigns', (-W + .05, -D - .235, 2.41), (W - .05, -D - .20, 2.75), 'ffffff', faces={'y': (b, None, None)}, shift=(.02, .27)); p.box('StreetMetal', (-W - .115, -D - .10, 2.44), (-W - .08, D - .2, 2.72), 'e8e6de'); p.box('StreetMetal', (W + .08, -D - .10, 2.44), (W + .115, D - .2, 2.72), 'e8e6de')
    s = spot('shelf'); t = spot('shelf2'); y = -D + .03
    for x0, x1, q in ((-W + .06, -.36, s), (.36, W - .06, t)): p.box('StreetSigns', (x0, y - .006, .86), (x1, y + .01, 2.30), 'ffffff', faces={'y': ((q[0], q[1], q[0] + (q[2] - q[0])*.72, q[3]), None, None)}, shift=(.4, .1))
    p.box('StreetSigns', (-.33, y - .006, 1.12), (.33, y + .01, 2.30), 'b8b4aa', faces={'y': ((t[0] + .1, t[1] + .12, t[0] + .22, t[3]), None, None)}, shift=(.4, .1))
    for x in (-W + .03, -.345, .345, W - .03): p.box('StreetMetal', (x - .03, y - .045, .10), (x + .03, y + .02, 2.37), S)
    for z in (.80, 2.29): p.box('StreetMetal', (-W + .05, y - .035, z), (W - .05, y + .02, z + .06), S)
    p.box('StreetMetal', (-.335, y - .035, 1.06), (.335, y + .02, 1.11), S); p.box('StreetMetal', (-.42, y - .30, 1.02), (.42, y + .01, 1.055), 'd8dadb', bevel=.008); p.box('StreetMetal', (-.012, y - .030, 1.12), (.012, y + .01, 2.30), S)
    for i in range(9): x = -W + .12 + i*.135; p.box('StreetMetal', (x, y - .012, .16), (x + .10, y + .01, .77), '8d3f24') if x < -.45 else None
    for i in range(9): x = .40 + i*.135; p.box('StreetMetal', (x, y - .012, .16), (x + .10, y + .01, .77), '8d3f24') if x < W - .15 else None
    for i in range(5): x = -.31 + i*.125; p.box('StreetMetal', (x, y - .012, .16), (x + .10, y + .01, .77), '8d3f24')
    for sx in (-1, 1):
        x = sx*(W - .03); a = sorted((x + sx*.006, x - sx*.01)); f = {('X' if sx > 0 else 'x'): ((s[0], s[1], s[2], s[3]) if sx < 0 else (t[0], t[1], t[2], t[3]), None, None)}; p.box('StreetSigns', (a[0], -D + .1, .86), (a[1], .28, 2.30), 'ffffff', faces=f, shift=(.4, .1))
        for yy in (-D + .05, .32, D - .065): a = sorted((x + sx*.035, x - sx*.02)); p.box('StreetMetal', (a[0], yy - .03, .10), (a[1], yy + .03, 2.37), S)
        for z in (.80, 2.29): a = sorted((x + sx*.028, x - sx*.02)); p.box('StreetMetal', (a[0], -D + .06, z), (a[1], D - .07, z + .06), S)
    p.box('StreetMetal', (.2, D - .045, .16), (1.0, D - .012, 2.2), '5a5f62'); p.box('StreetMetal', (.88, D - .02, 1.05), (.93, D + .03, 1.2), S); p.box('StreetSigns', (-.95, D - .04, 1.5), (-.35, D + .22, 2.0), 'd9dbd9', faces={'Y': (spot('vent'), None, None)}, shift=(.4, .1)); p.box('StreetMetal', (-.5, -.2, 2.79), (.4, .5, 2.98), 'a9adad', bevel=.02)
    return p


def ice_fridge():
    p = Piece('IceFridge', 'Chest fridge for ice cream with a bent glass lid, before a shop', limit=400); u = spot('fridge'); W, D = .62, .34
    p.box('StreetMetal', (-W + .03, -D + .03, -.03), (W - .03, D - .03, .09), '222426', skip='z'); p.box('StreetMetal', (-W, -D, .07), (W, D, .80), 'eef1f2', bevel=.02, faces={'y': (u, 'StreetSigns', None)}); pr = [(-D + .015, .79), (D - .015, .79), (D - .015, .93), (D - .06, .955), (.05, .93), (-.16, .89), (-D + .03, .83)]
    p.prism('StreetGlass', pr, -W + .015, W - .015, 'x', '2f4650'); 
    for x in (-W + .012, 0, W - .012): p.prism('StreetMetal', [(y*1.0 + (.004 if y > 0 else -.004), z + .008 if z > .8 else z) for y, z in pr], x - .012, x + .012, 'x', 'c9d0d4')
    p.box('StreetMetal', (-.10, -D - .018, .74), (.10, -D + .01, .77), 'c9d0d4')
    return p


def seller():
    p = Piece('StreetSeller', 'What an old seller has on the pavement: black crates with feijoa, a green bucket of nuts, apples and nuts on white trays', limit=400, hit=((0, 0, .25), (1., .6, .5)))
    for z in (-.02, .20): tray(p, -.42, -.05, .08, .32, z, z + .21, '232527', 'StreetMetal', .02, floor=True)
    c = lin('5f7d3a'); mound(p, -.41, -.04, .07, .31, .36, .05, c, 'balls', 3, 3); bucket(p, .27, -.14, -.02, .165, .36, '1d4a3c', 9); 
    with p.at(at=(.27, -.14, .32)): p.lathe('StreetGoods', [(.155, -.06), (.14, .03), (.07, .075), (0, .085)], 9, 'c39a68', uv=(.1, 4/1024, .9, 200/1024), sharp=80)
    for x, y, k in ((-.24, .20, 'c98a4a'), (-.10, .0, 'd9a86a')): p.box('StreetMetal', (x - .11, y - .075, .39), (x + .11, y + .075, .425), 'f4f2ec'); mound(p, x - .10, y - .065, x + .10, y + .065, .425, .02, k, 'balls', 2, 2, .004, .01)
    for i in range(3): ball(p, -.33 + i*.07, .03 + p.r.uniform(-.03, .05), .43, .034, 'a8261f')
    return p


def goods():
    p = Piece('ShopGoods', 'Household goods put out before a shop: shelf with basins and buckets, brooms, brushes, boxes', limit=2500, hit=((0, 0, .6), (2.0, .8, 1.2))); r = p.r; cols = ('c8372d', '2f6db3', '3f9a52', 'e9b02a', 'd9d6cc', 'd65f8c', '3aa6a0')
    for x in (-.98, .98):
        for y in (-.36, .36): p.box('StreetMetal', (x - .015, y - .015, -.03), (x + .015, y + .015, .5 if y < 0 else 1.15), 'a9adad', skip='z')
    p.box('StreetWood', (-1.0, -.38, .30), (1.0, .02, .325), OLDWOOD); p.box('StreetWood', (-1.0, .0, .68), (1.0, .38, .705), OLDWOOD)
    for i in range(5): x = -.80 + i*.40; n = 1 + int(r.integers(3)); c = cols[i % 7]; [bucket(p, x, -.18, .325 + k*.05, .165, .15, cols[(i + k) % 7], 8) for k in range(n)]
    for i in range(6):
        x = -.84 + i*.335; n = 1 + int(r.integers(3))
        for k in range(n): bucket(p, x, .19, .705 + k*.045, .125, .22, cols[(i*2 + k + 3) % 7], 7)
    for i in range(6):
        x = .50 + i*.085; p.rod('StreetWood', [(x, .44, .30), (x + r.uniform(-.02, .02), .42, r.uniform(1.35, 1.5))], .011, 4, ('d3ad78', 'b8372d', '2f6db3')[i % 3]); p.prism('StreetWood', [(x - .06, -.02), (x + .06, -.02), (x + .03, .26), (x + .013, .33), (x - .013, .33), (x - .03, .26)], .405 + i*.004, .459 + i*.004, 'y', 'd9b46a')
    for x0, z, w, h in ((-.92, -.02, .42, .28), (-.46, -.02, .36, .22), (-.05, -.02, .44, .27), (.45, -.02, .40, .24)): p.box('StreetWood', (x0, -.34, z), (x0 + w, .0, z + h), 'c79a62'); 
    p.box('StreetWood', (-.42, -.30, .20), (-.14, -.02, .285), 'b88a55')
    for i in range(3): p.rod('StreetMetal', [(-1.04, -.30 + i*.22, 0.0), (-1.04, -.30 + i*.22, .62)], .07, 8, ('8a2a2c', '2d4a7a', 'c9b58a')[i])
    return p


def melons():
    p = Piece('MelonHeap', 'Heap of water melons with a few yellow ones on the pavement in summer, planks round it, a price board', limit=2500, hit=((0, 0, .35), (2.2, 1.4, .7))); g = GOODS['melon']; n, m = 7, 4; a = np.arange(n + 1)/n*tau; b = np.linspace(-pi/2, pi/2, m + 1); r = p.r; spots = []
    for z, nx, ny in ((.13, 7, 4), (.345, 6, 3), (.555, 4, 2), (.76, 2, 1)): spots += [((i - (nx - 1)/2)*.272 + r.normal(0, .015), (j - (ny - 1)/2)*.272 + r.normal(0, .015), z + r.normal(0, .006)) for i in range(nx) for j in range(ny)]
    for i, (x, y, z) in enumerate(spots):
        R = r.uniform(.128, .150); s = np.array([1, 1, r.uniform(1.0, 1.18)])*R; yellow = i in (3, 24, 31, 41, 46); q, _ = np.linalg.qr(r.normal(0, 1, (3, 3))); u0 = (704 if yellow else 128*r.integers(5))/1024; W = np.array([[(cos(v)*cos(u), cos(v)*sin(u), sin(v)) for u in a] for v in b]); W[:, -1] = W[:, 0]; W[0], W[-1] = [0, 0, -1], [0, 0, 1]
        UV = np.stack(np.meshgrid(u0 + np.arange(n + 1)/n*.12, (g[1] + 3 + np.linspace(0, 1, m + 1)*122)/1024), 2); C = n + 1; k, l = np.meshgrid(np.arange(m), np.arange(n), indexing='ij'); o = (k*C + l).ravel(); F = np.concatenate([np.stack([o, o + 1, o + C + 1], 1)[n:], np.stack([o, o + C + 1, o + C], 1)[:-n]]); V = (W*s).reshape(-1, 3)@q; p.oriented('StreetGoods', V + [x, y, max(z, .11)], (W/s).reshape(-1, 3)@q, UV.reshape(-1, 2), F, ('ffffff', 'e9f2d8', 'f6f0dc')[i % 3])
    for y, s in ((-.60, 0), (.60, 0)): p.box('StreetWood', (-1.12, y - .015, -.03), (1.12, y + .015, .15), OLDWOOD, skip='z')
    for x in (-1.10, 1.10): p.box('StreetWood', (x - .015, -.59, -.03), (x + .015, .59, .15), OLDWOOD, skip='z')
    u = spot('price'); p.box('StreetWood', (-.86, -.655, -.03), (-.82, -.625, .62), WOOD, skip='z'); p.box('StreetSigns', (-1.02, -.668, .50), (-.66, -.650, .76), 'ffffff', faces={'y': (u, None, None)}, shift=(.4, .2)); return p


def menu():
    p = Piece('MenuBoard', 'Folding board with the menu before a cafe, red frame', limit=400); u = spot('menu'); h, w = 1.12, .32; t = .16
    for s in (0, 180):
        with p.at(z=s):
            with p.at(x=-13, at=(0, -.27, 0)): p.box('StreetMetal', (-w, -.012, -.02), (w, .012, h), 'b3202a'); p.box('StreetSigns', (-w + .04, -.017, .20), (w - .04, -.008, h - .05), 'ffffff', faces={'y': (u, None, None)}, shift=(.4, .1))
    return p


PIECES = [tea_table, tea_chair, umbrella, tent, fruit_stand, flower_stand, kiosk_old, kiosk_new, fridge_piece, ice_fridge, seller, goods, melons, menu]
