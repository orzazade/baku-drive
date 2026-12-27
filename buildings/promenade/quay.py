"""The pieces of the walk along the sea: lamp, bench, bin, flower box, sea wall with its rail. One function each.
Sizes come from photographs, see README.md. Closed bodies from street-life/shapes.py; what is new here are the bodies of loops (`loops`), fluted posts and the scrolls of the lamp's arms."""
import numpy as np
from math import sin, cos, pi, tau, radians, atan2, degrees, sqrt
from shapes import Piece, turn, ears, circle

IRON, BRONZE, CAP = '1c2433', '5e4c36', '18202d'                        # the lamp: blue-black paint, rings with worn bronze paint
STEEL, BARS, REDWOOD, TERRAZZO = 'f3f4f6', 'd2d3d3', '6a3024', 'b6b3ab'                   # the bench
CONCRETE, DARK, PLINTH = 'e8dfcf', '1b1a1a', '33353a'     # bin and flower box
LIMESTONE = 'f0e4d8'                                                      # the sea wall
GLASS = 'ffffff'


def loops(p, mat, R, tint, smooth=True, caps=(True, True)):
    """A closed body from loops of corners (m loops, k corners, 3), the corners against the clock seen from the side the loops run to. Edges between the k sides stay hard."""
    R = np.asarray(R, float); k = R.shape[1]
    for i in range(k): p.grid(mat, np.stack([R[:, i], R[:, (i + 1) % k]], 1), tint)
    if caps[0]: p.poly(mat, R[0][::-1], None, tint)
    if caps[1]: p.poly(mat, R[-1], None, tint)


def fluted(p, mat, profile, n, tint, depth=.12, fine=4):
    """A post with n hollow flutes: (radius, height) from below; the ends stay open, they go into rings."""
    a = np.arange(n*fine + 1)/(n*fine)*tau; a[-1] = 0; hollow = np.abs(np.sin(a*n/2))**.8
    p.grid(mat, np.array([np.stack([r*(1 - depth*hollow)*np.cos(a), r*(1 - depth*hollow)*np.sin(a), np.full(len(a), z)], 1) for r, z in profile]), tint)


def scroll(cx, cz, r, start, turns, way=1, inner=.22, step=26):
    """Points of a scroll in the plane of an arm: from its outside to its eye. Angles in degrees."""
    n = max(6, int(abs(turns)*360/step)); t = np.linspace(0, 1, n + 1); a = np.radians(start) + way*turns*tau*t; q = r*(1 - (1 - inner)*t**.85); return np.stack([cx + q*np.cos(a), np.zeros(n + 1), cz + q*np.sin(a)], 1)


# ---- the lamp
ARM, BAR, EYE = 1.40, 10.40, 9.84           # from the middle to the bowls, height of the arms, height of the rim of a bowl


def lamp():
    p = Piece('LampQuay', 'Lamp of the walk along the sea, 11 m: cast iron post with three rings on a fluted foot, four arms in a cross with iron scrolls, a dome with a glass bowl under each', limit=25000, hit=((0, 0, 1.), (.94, .94, 2.)), seed=3); M = 'StreetMetal'
    # foot: eight sides, a plain shaft on a plinth, a cushion, a fluted bell up to the post
    e = pi/8
    p.lathe(M, [(0, -.05), (.47, -.05), (.47, .10), (.445, .13), (.40, .16), (.375, .19)], 8, IRON, sharp=20, start=e)
    p.lathe(M, [(.375, .19), (.352, .24), (.340, 1.02), (.352, 1.05), (.395, 1.09), (.42, 1.13), (.42, 1.17), (.40, 1.20), (.33, 1.235), (.20, 1.24)], 8, IRON, sharp=20, start=e)
    for i in range(8):                       # a raised panel on each side of the shaft
        with p.at(z=i*45): p.box(M, (.300, -.085, .32), (.334, .085, .94), IRON, bevel=.012, skip='x')
    fluted(p, M, [(.312, 1.222), (.296, 1.29), (.250, 1.40), (.215, 1.52), (.200, 1.66)], 16, IRON, .14)
    p.lathe(M, [(.12, 1.63), (.205, 1.635), (.222, 1.655), (.222, 1.69), (.205, 1.71), (.165, 1.725), (.165, 1.76), (.150, 1.785), (.10, 1.79)], 20, BRONZE, sharp=40)
    # post in three lengths, each thinner, with a ring at each joint
    fluted(p, M, [(.135, 1.77), (.128, 3.2), (.120, 4.70)], 12, IRON, .13)
    fluted(p, M, [(.105, 4.92), (.100, 6.5), (.095, 8.16)], 12, IRON, .12)
    p.lathe(M, [(.082, 8.36), (.078, 9.76)], 16, IRON)
    ring = lambda z, r, h: p.lathe(M, [(r*.60, z), (r*.98, z + .01*h), (r*1.06, z + .10*h), (r*.98, z + .20*h), (r*1.0, z + .26*h), (r*1.22, z + .40*h), (r*1.26, z + .54*h), (r*1.18, z + .70*h), (r*.92, z + .80*h), (r*.97, z + .88*h), (r*.90, z + .98*h), (r*.45, z + h)], 20, BRONZE, sharp=40)
    ring(4.63, .134, .36); ring(8.12, .108, .30); ring(9.70, .094, .18)
    # middle of the arms and the crown above it
    p.lathe(M, [(.05, 9.86), (.100, 9.865), (.105, 9.90), (.092, 9.94), (.092, 10.30), (.112, 10.34), (.118, 10.46), (.100, 10.50), (.066, 10.53), (.060, 10.58), (.088, 10.61), (.092, 10.64), (.064, 10.67), (.074, 10.72), (.102, 10.78), (.104, 10.83), (.074, 10.89), (.044, 10.93), (.050, 10.96), (.036, 10.985), (.026, 11.02), (.030, 11.045), (.016, 11.075), (0, 11.10)], 18, IRON, sharp=48, tints=[IRON]*8 + [BRONZE]*4 + [IRON]*12)
    for i in range(4):
        with p.at(z=45 + 90*i): arm(p, M)
    p.about['lights'] = [[round(ARM*cos(radians(45 + 90*i)), 3), round(ARM*sin(radians(45 + 90*i)), 3), round(EYE - .15, 3)] for i in range(4)]
    p.about['light_material'] = 'LightBowl'; return p


def arm(p, M):
    """One arm along +x, with its scrolls, bowl and finial."""
    p.box(M, (.07, -.024, BAR - .03), (ARM - .02, .024, BAR + .03), IRON, bevel=.008)
    p.box(M, (.09, -.034, BAR + .028), (ARM - .05, .034, BAR + .046), IRON, bevel=.006)
    S = lambda P, r=.0145, n=5: p.rod(M, P, r, n, IRON)
    t = np.linspace(0, 1, 15); low = np.stack([.09 + 1.19*t, 0*t, 9.86 + .49*t**1.12 - .055*np.sin(pi*t)], 1); S(low, .024, 6)      # lower edge of the lace
    lace = [(.315, 10.140, .205, 215, 2.1, -1, .0195), (.665, 10.195, .150, 205, 1.9, -1, .0180), (.930, 10.262, .096, 200, 1.7, -1, .0155), (1.115, 10.302, .058, 190, 1.4, -1, .0135),
            (.500, 10.020, .070, 60, 1.4, 1, .0150), (.495, 10.315, .050, 250, 1.3, 1, .0135), (.800, 10.120, .050, 60, 1.3, 1, .0135), (.800, 10.330, .036, 250, 1.2, 1, .0120), (.150, 9.945, .058, 80, 1.3, 1, .0140), (.140, 10.325, .044, 250, 1.2, 1, .0130)]
    for x, z, r, a, turns, way, thick in lace:
        P = scroll(x, z, r - thick*.6, a, turns, way, max(.20, 1.7*thick/(r - thick*.6)), 22 if r > .09 else 30); S(P, thick)
        with p.at(at=P[-1]): p.blob(M, (thick*2.0, thick*1.3, thick*2.0), 6, 4, IRON)
    for x, z, a, L in ((.205, 10.215, 60, .075), (.255, 10.02, -40, .075), (.415, 10.235, 130, .070), (.40, 10.02, 215, .070), (.60, 10.265, 60, .055), (.62, 10.115, -40, .055), (.745, 10.25, 130, .050), (.89, 10.305, 60, .038), (1.02, 10.215, 25, .050), (.09, 10.11, 90, .080)):       # leaves on the scrolls
        with p.at(y=-a, at=(x, 0, z)): p.blob(M, (L, .017, L*.36), 6, 4, IRON)
    with p.at(at=(ARM, 0, 0)):
        S(scroll(-.115, BAR - .10, .062, 80, 1.2, 1, .32), .011)
        p.lathe(M, [(0, 10.10), (.026, 10.105), (.026, 10.20), (.040, 10.215), (.040, 10.24), (.026, 10.255), (.030, BAR - .05), (.050, BAR - .04), (.052, BAR + .05), (.034, BAR + .065), (.026, BAR + .10), (.048, BAR + .125), (.050, BAR + .15), (.030, BAR + .175), (.026, BAR + .20), (.046, BAR + .235), (.050, BAR + .27), (.034, BAR + .31), (.016, BAR + .345), (.024, BAR + .365), (.010, BAR + .40), (0, BAR + .45)], 12, IRON, sharp=48)
        # dome: a dark half ball with a rim, the glass closes it from below
        q = np.linspace(0, pi/2, 8)[:-1]; R = .305
        p.lathe(M, [(.29, EYE - .022), (.326, EYE - .022), (.336, EYE - .010), (.336, EYE + .010), (.322, EYE + .022), (R, EYE + .028)] + [(R*cos(a), EYE + .028 + .245*sin(a)) for a in q[1:]] + [(.040, EYE + .272), (.040, EYE + .285), (0, EYE + .29)], 24, CAP, sharp=40)
        b = np.linspace(-pi/2, 0, 8); p.lathe('LightBowl', [(.312*cos(a) if i else 0, EYE - .012 + .335*sin(a)) for i, a in enumerate(b)], 24, GLASS)


# ---- the bench
WAVE = -.11           # how far the bench swings to and fro: its left end comes forward, its right end goes back


def bench():
    p = Piece('BenchQuay', 'Long bench of the walk along the sea, 3.1 m: seat and back of thin steel bars in a slow wave, dark red boards at the ends, on four half balls of ground stone', limit=12000, seed=5); T, W, B = 'StreetMetal', 'StreetWood', 'StreetStone'
    half = 1.47; y = lambda x: WAVE*sin(x*tau/3.1); x = np.linspace(-half, half, 23)
    def along(s, z, xs):
        """A line at the distance s behind the middle line of the wave, at height z."""
        d = WAVE*tau/3.1*np.cos(xs*tau/3.1); L = np.hypot(1, d); return np.stack([xs - s*d/L, WAVE*np.sin(xs*tau/3.1) + s/L, np.full(len(xs), z)], 1)
    seat = [(-.235 + .041*i, .418 - .030*(i/10) + .012*(1 - min(i, 1))*-1) for i in range(11)]; back = [(.200 + .0125*i, .468 + .0268*i) for i in range(12)]
    for i, (s, z) in enumerate(seat): p.rod(T, along(s, z, x), .0125 if i else .016, 6, BARS)
    for i, (s, z) in enumerate(back): p.rod(T, along(s, z, x), .0105 if i < 11 else .014, 6, BARS)
    slope = degrees(atan2(.0268, .0125))
    for e in (-1, 1):
        d = WAVE*tau/3.1*cos(half*tau/3.1); c = along(np.array(-.03), 0, np.array([e*half]))[0]; c2 = along(np.array(.269), 0, np.array([e*half]))[0]
        leaf = lambda a, b, n=18: [(a*np.sign(cos(t))*abs(cos(t))**.85, b*np.sign(sin(t))*abs(sin(t))**.95) for t in np.arange(n)/n*tau]
        with p.at(z=degrees(atan2(d, 1)), at=(c[0] + e*.012, c[1], .402)): p.prism(W, leaf(.265, .050), -.019, .019, 'x', REDWOOD)
        with p.at(z=degrees(atan2(d, 1)), at=(c2[0] + e*.012, c2[1], .616)):
            with p.at(x=slope): p.prism(W, leaf(.205, .052), -.019, .019, 'x', REDWOOD)
    for bx in (-1.185, -.395, .395, 1.185):
        d = WAVE*tau/3.1*cos(bx*tau/3.1)
        with p.at(z=degrees(atan2(d, 1)), at=(bx, y(bx), 0)):
            a = np.linspace(.10, pi/2 - .30, 8); p.lathe(B, [(0, -.04), (.188, -.04), (.199, .0), (.200, .02)] + [(.200*cos(t), .02 + .200*sin(t)) for t in a] + [(0, .2145)], 26, TERRAZZO, sharp=30)
            p.lathe(T, [(.0, .205), (.075, .205), (.075, .226), (.070, .231), (0, .232)], 16, 'b4b7ba', sharp=30)
            # sheet steel stand: narrow on the ball, wide under the seat, one arm up behind the back
            under = [(-.040, .225), (.045, .225), (.075, .285), (.150, .345), (.215, .392), (.290, .520), (.356, .742), (.338, .752), (.262, .545), (.190, .4085 - .034), (-.215, .4085 - .012), (-.215, .385), (-.115, .345), (-.060, .290)]
            for off in (-.045, .045): p.prism(T, under, off - .006, off + .006, 'x', 'b9bcbf')
            p.box(T, (-.040, -.036, .229), (.040, .036, .30), 'b4b7ba', skip='z')
    p.about['seat'] = .42; return p


# ---- the bin
def barrel(z, low=.10, high=1.115):
    """Radius of the barrel at a height."""
    t = (z - low)/(high - low); return .335 - .035*t + .150*np.sin(pi*np.clip(t, 0, 1))**.9


def bin_():
    p = Piece('BinQuay', 'Bin of the walk along the sea, 1.22 m: a barrel of dark red-brown boards between four curved ribs of pale concrete, dark inside, under a low iron cap', limit=12000, seed=7); C, W, M = 'StreetStone', 'StreetWood', 'StreetMetal'
    p.box(C, (-.325, -.325, -.05), (.325, .325, .075), PLINTH, bevel=.025); p.box(C, (-.275, -.275, .06), (.275, .275, .115), PLINTH, bevel=.02, skip='z')
    z = np.linspace(.105, 1.13, 15)
    for i in range(4):
        with p.at(z=45 + 90*i):
            R = []
            for h in z:
                r = barrel(h); t = (h - z[0])/(z[-1] - z[0]); w = .046 + .076*sin(pi*t)**1.1; i0 = r - .085; b = .014
                R.append([(r - b, -w, h), (r, -w + b, h), (r, w - b, h), (r - b, w, h), (i0, w*.92, h), (i0, -w*.92, h)])
            loops(p, C, R, CONCRETE)
    edge = np.linspace(.122, .872, 11)
    for i in range(4):                      # boards between the ribs, slightly bent, a dark joint between two
        with p.at(z=90*i):
            for k in range(10):
                a, b = edge[k] + .0035, edge[k + 1] - .0035; ra, rb = barrel(a) - .032, barrel(b) - .032; tone = np.array([.098, .034, .023])*p.r.uniform(.82, 1.15); q = np.radians(np.linspace(-36, 36, 6)); p.along = 1
                P = np.stack([np.stack([r*np.cos(q), r*np.sin(q), np.full(6, h)], 1) for r, h in ((ra, a), (rb, b), (rb - .022, b), (ra - .022, a))], 1)
                loops_wood(p, W, P[:, ::-1][:, [3, 0, 1, 2]], tone)
    n = 28; inner = [(h, barrel(h) - .060) for h in np.linspace(.115, .885, 7)]
    p.lathe(M, [(0, .11)] + [(r, h) for h, r in inner] + [(r - .012, h) for h, r in inner[::-1][:-1]] + [(0, .16)], n, DARK, sharp=50)
    p.lathe(M, [(barrel(.89) - .075, .868), (barrel(.89) - .024, .868), (barrel(.89) - .020, .874), (barrel(.90) - .020, .912), (barrel(.90) - .026, .918), (barrel(.90) - .075, .918), (barrel(.89) - .075, .868)], n, 'c4beb0', sharp=30)
    p.lathe(M, [(0, 1.108), (.345, 1.108), (.356, 1.114), (.356, 1.126), (.318, 1.158), (.235, 1.196), (.120, 1.216), (0, 1.220)], 8, '222b38', sharp=12, start=pi/8)
    return p


def loops_wood(p, mat, R, tint):
    """As loops, for boards: the grain runs along the loops."""
    R = np.asarray(R, float); k = R.shape[1]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R.mean(1), axis=0), axis=1))]; o = p.r.random(); row = int(p.r.integers(5))*.2 + .012
    for i in range(k):
        j = (i + 1) % k; w = np.linalg.norm(R[0, j] - R[0, i]); Q = np.stack([R[:, i], R[:, j]], 1); m = len(R); V = Q.reshape(-1, 3)
        g = np.cross(Q[-1, 0] - Q[0, 0], Q[0, 1] - Q[0, 0]); n = []
        for s in range(m): a, b = max(s - 1, 0), min(s + 1, m - 1); v = np.cross(Q[s, 1] - Q[s, 0], Q[b, 0] - Q[a, 0]); n += [v/np.linalg.norm(v)]*2
        uv = np.stack([np.repeat(L, 2) + o, np.tile([row, row + min(w, .165)], m)], 1); F = [t for s in range(m - 1) for t in ((2*s, 2*s + 1, 2*s + 3), (2*s, 2*s + 3, 2*s + 2))]; p.add(mat, V, n, uv, F, tint)
    p.along = None; p.poly(mat, R[0][::-1], None, tint); p.poly(mat, R[-1], None, tint)


# ---- the flower box
def flowerbox():
    p = Piece('PlanterQuay', 'Flower box beside the benches, 1.2 m: dark red-brown boards along, pale boards at the ends, four curved corners of pale concrete, on a dark tray with two feet, red and white flowers', limit=12000, seed=9); C, W, G = 'StreetStone', 'StreetWood', 'StreetGoods'
    for s in (-1, 1): p.prism(C, [(-.27, -.05), (.27, -.05), (.30, .10), (-.30, .10)], s*.33 - .11, s*.33 + .11, 'x', PLINTH, caps=(True, True))
    p.box(C, (-.605, -.375, .09), (.605, .375, .175), PLINTH, bevel=.018)
    side = lambda t: .335 + .030*sin(pi*min(t*1.0, 1.)*.9 + .25) - .105*t**1.7        # half depth at the height t (0 to 1)
    end = lambda t: .560 + .018*sin(pi*t*.9 + .25) - .045*t**1.7
    t = np.linspace(0, 1, 9); H = lambda q: .17 + .515*q
    for sx in (-1, 1):
        for sy in (-1, 1):
            R = []
            for q in t:
                w = .150 - .055*q - .0*q; X, Y = end(q) + .022, side(q) + .022; a = [(X - .085, Y - w), (X, Y - w), (X, Y - .016), (X - .016, Y), (X - .085, Y)]; a = [(sx*u, sy*v, H(q)) for u, v in a]; R.append(a if sx*sy > 0 else a[::-1])
            loops(p, C, R, CONCRETE)
    n = 6; e = np.linspace(.02, .97, n + 1)
    for sy in (-1, 1):
        for k in range(n):
            a, b = e[k] + .008, e[k + 1] - .008; tone = np.array([.098, .034, .023])*p.r.uniform(.82, 1.15); xs = np.linspace(-.53, .53, 2)
            P = np.array([[(x, side(a), H(a)), (x, side(b), H(b)), (x, side(b) - .024, H(b)), (x, side(a) - .024, H(a))] for x in xs]); P[..., 1] *= sy; loops_wood(p, W, P[:, ::-1] if sy > 0 else P, tone)
    for sx in (-1, 1):
        for k in range(n):
            a, b = e[k] + .012, e[k + 1] - .012; w = side(b) - .055; ys = np.array([-w, w])
            P = np.array([[(end(a), y, H(a)), (end(b), y, H(b)), (end(b) - .024, y, H(b)), (end(a) - .024, y, H(a))] for y in ys]); P[..., 0] *= sx; loops_wood(p, W, P if sx > 0 else P[:, ::-1], np.array([.80, .74, .61])*p.r.uniform(.94, 1.04))
    p.box(C, (-.53, -.275, .16), (.53, .275, .60), '3a2c20', skip='z')                                    # earth
    for i in range(30):                      # green heaps, and the flower heads on them
        x, y = -.40 + .80*((i*.618) % 1), (-.15, 0., .15)[i % 3] + float(p.r.uniform(-.03, .03)); q = p.r.uniform(.85, 1.15)
        with p.at(z=float(p.r.uniform(0, 360)), at=(x, y, .60)): p.blob(G, (.085*q, .085*q, .105*q), 9, 6, ('c8dcb0', 'b4cc9c', 'dce8c0')[i % 3], rough=.16, uv=(.02, .27, .30, .37))
    for i in range(120):
        x, y = float(p.r.uniform(-.46, .46)), float(p.r.uniform(-.19, .19)); q = p.r.uniform(.75, 1.25); u, v = float(p.r.uniform(.02, .9)), float(p.r.uniform(.52, .68)); red = [(1., .10, .08), (1., .16, .12), (1., .92, .88), (.85, .06, .07)][int(p.r.choice(4, p=(.4, .25, .12, .23)))]
        with p.at(z=float(p.r.uniform(0, 360)), x=float(p.r.normal(0, 18)), at=(x, y, .678 + .030*float(p.r.random()) - 1.1*y*y)): p.blob(G, (.024*q, .024*q, .013*q), 7, 4, np.array(red), rough=.28, uv=(u, v, u + .07, v + .05))
    return p


# ---- the sea wall
def seawall():
    L = 5.; p = Piece('RailQuay', 'Sea wall of the walk: low wall of pale limestone, a post with a cap every 5 m, three steel tubes between the posts', kind='run', length=L, limit=12000, hit=((0, 0, .65), (L, .62, 1.3)), seed=11); C, T = 'StreetStone', 'StreetSteel'; h = L/2; o = (0., 0.)
    p.box(C, (-h, -.285, -.59), (h, .285, .185), LIMESTONE, skip='xX', shift=o); p.box(C, (-h, -.279, .18), (h, .279, .195), 'a89c86', skip='xXzZ', shift=o); p.box(C, (-h, -.285, .19), (h, .285, .395), LIMESTONE, skip='xX', shift=o)
    p.prism(C, [(-.300, .392), (.300, .392), (.300, .455), (.288, .467), (-.288, .467), (-.300, .455)], -h, h, 'x', LIMESTONE, caps=(False, False))
    x = -h/2                                 # the post stands a quarter of the way, so that no joint falls on a post or a steel upright
    p.box(C, (x - .300, -.312, -.59), (x + .300, .312, .298), LIMESTONE); p.box(C, (x - .294, -.306, .290), (x + .294, .306, .312), 'a89c86', skip='zZ'); p.box(C, (x - .300, -.312, .304), (x + .300, .312, 1.172), LIMESTONE, bevel=.012)
    p.box(C, (x - .345, -.357, 1.165), (x + .345, .357, 1.30), LIMESTONE, bevel=.018)
    for z, r in ((.655, .021), (.845, .021), (1.045, .031)):
        with p.at(at=(0, 0, z)):
            tube(p, T, -h, x - .29, r); tube(p, T, x + .29, h, r)
            for s in (-1, 1):
                with p.at(at=(x + s*.300, 0, 0)):
                    with p.at(y=90*s): p.lathe(T, [(.02, -.004), (r + .026, -.004), (r + .026, .012), (r + .018, .020), (r*.8, .022)], 16, 'e4e6e8', sharp=30)
    with p.at(at=(h/2, 0, 0)): p.lathe(T, [(.02, .460), (.048, .460), (.048, .474), (.040, .480), (.019, .482), (.019, 1.05)], 12, 'e8eaec', sharp=30)
    return p


def tube(p, mat, x0, x1, r, n=14):
    """A straight tube along x without end caps."""
    a = np.arange(n + 1)/n*tau; a[-1] = 0; c, s = np.cos(a), np.sin(a); N = np.stack([0*c, c, s], 1); V = np.concatenate([np.stack([np.full(n + 1, x), r*c, r*s], 1) for x in (x0, x1)]); uv = np.concatenate([np.stack([np.full(n + 1, x), np.arange(n + 1)/n*.2], 1) for x in (x0, x1)])
    p.add(mat, V, np.concatenate([N, N]), uv, [t for i in range(n) for t in ((i, i + 1, i + n + 2), (i, i + n + 2, i + n + 1))], STEEL)


PIECES = [lamp, bench, bin_, flowerbox, seawall]
