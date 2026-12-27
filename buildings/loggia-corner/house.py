"""Yellow stone house of six floors on the corner of Neftchilar avenue, sea side: an end block standing forward with a glazed bay and a high arched loggia, between plain windows pairs of loggias with rounded iron balconies, arches on the fifth floor, thin columns on the sixth, two cornices with teeth, shops under a flat stone roof.
x along the avenue (to the north-east), y to the back, z up from the pavement. An L: the wing on the avenue and the one on the lane to the old town."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h, arcades as k
from faced import Side, lin

W, D, WY, WX = 20.1, 24.4, -9.0, -5.7                              # half sizes; the back of the avenue wing, the inner side of the lane wing
BACK = 1.0                                                         # how far the long part stands behind the end block
FOOT, F2, F3, F4, F5, F6, WALL, EAVE = -3.3, 4.7, 7.95, 11.15, 14.35, 18.45, 21.75, 23.5
S = lin('d6c498')*.86; SHOP = (.034, .041, .044); IRON = k.IRON; END = 9.6
TOOTH = [(0, 0), (.10, .02), (.10, .30), (.30, .34), (.30, .50), (.42, .58), (.42, .66), (0, .70)]


def round_balcony(s, m, z, w=2.7, belly=.75, base=.12):
    """A slab with a rounded front on a moulding, and an iron rail along it."""
    A = np.linspace(-1, 1, 9); C = lambda g: [(m + (w/2 - g)*a, base + (belly - g)*(1 - a*a)**.5*.9 + (0. if abs(a) < 1 else 0.)) for a in A]; ring = lambda g: [tuple(s.at(m - w/2 + g, .002))] + [tuple(s.at(u, o)) for u, o in C(g)] + [tuple(s.at(m + w/2 - g, .002))]
    for g, z0, z1, q in ((0., z - .14, z, 1.03), (.10, z - .26, z - .138, .98), (.24, z - .36, z - .258, .93)): P = ring(g); P = [p for i, p in enumerate(P) if i == 0 or np.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > 1e-3]; b.prism(P, z0, z1, 'HeroStone', S*q, below=True)
    P = np.array([s.at(u, o) for u, o in C(.07)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = round(L[-1]/.17); v = np.linspace(0, L[-1], n + 1); X = np.interp(v, L, P[:, 0]); Y = np.interp(v, L, P[:, 1])
    lo = np.column_stack([X, Y, np.full(n + 1, z)]); b.bars(lo, lo + [0, 0, .95], .018, .018, 'HeroPaint', IRON)
    for zz, q in ((z + .12, .03), (z + .95, .05)): e = np.column_stack([P, np.full(len(P), zz)]); b.bars(e[:-1], e[1:], q, q, 'HeroPaint', IRON)


def teeth(s, a, c, z, step=.42):
    """The row of small blocks under a cornice."""
    n = max(2, round((c - a)/step)); x = a + (np.arange(n) + .5)*(c - a)/n; s.box(x - .11, x + .11, .05, .24, z + .06, z + .30, 'HeroStone', S*1.02)


def pair(s, a, seed):
    """Two loggias side by side from the third floor to the sixth, 6 m wide from a."""
    out = []
    for i in (0, 1):
        m = a + 1.55 + 2.9*i; w = 2.55; r = w/2
        q = s.part(m - w/2, m + w/2, -1.5); K = [(w/2 + (.35 if i else -.35)*(j % 2), 1.35, f + .04, f + 2.35, None) for j, f in enumerate((F3, F4, F5, F6))]; t.wall(q, 0., w, F3 - .1, WALL, [(w/2, 1.36, f + .04, f + 2.35, None) for f in (F3, F4, F5, F6)], o0=-.25, tone=S*.95)
        for f in (F3, F4, F5, F6): t.window(q, (w/2, 1.36, f + .04, f + 2.35, None), split=(2, 1), o=-.12, tone=k.WHITE if D1.random() < .6 else k.WOOD)
        s.box([m - w/2 - .15, m + w/2 + .003], [m - w/2 - .003, m + w/2 + .15], -1.5, -.455, F3 - .1, WALL, 'HeroStone', S*.93)
        for f in (F3, F4, F5): s.box(m - w/2, m + w/2, -1.5, -.02, f - .212, f - .012, 'HeroStone', S*.96); round_balcony(s, m, f)
        s.box(m - w/2, m + w/2, -1.5, -.455, F6 - .5, F6, 'HeroStone', S*.96); k.rail(s, m - w/2, m + w/2, -.12, F6, high=.95); s.box(m - w/2, m + w/2, -1.5, -.455, WALL - .3, WALL, 'HeroStone', S*.9)
        t.surround(s, (m, w, F5 + .3, F5 + 2.85, r), .16, .07, tone=S*1.03, key=False); out += [(m, w, F3, F4 - .22, None), (m, w, F4, F5 - .22, None), (m, w, F5, F5 + 2.85, r), (m, w, F6, WALL - .35, None)]
    for u in (a + .14, a + 3.0, a + 5.86): t.column(s, u, .10, F6 - .02, WALL - .06, .13, tone=S*1.05, n=12)
    return out


def shops(s, a, c, n, w, roof):
    """The ground floor: shop windows between flat pillars, a flat stone roof over them."""
    H = [(a + (i + .5)*(c - a)/n, w, .65, 3.75, None) for i in range(n)]
    for m, w, f, e, _ in H: s.box(m - w/2, m + w/2, -.36, -.30, f, e, 'Glass', SHOP); x = np.array([m - w/2 + .04, m, m + w/2 - .04]); s.box(x - .035, x + .035, -.30, -.22, f, e, 'HeroPaint', k.WOOD*.3); s.box(m - w/2, m + w/2, -.30, -.225, [f, e - .75, e - .08], [f + .08, e - .67, e], 'HeroPaint', k.WOOD*.3); s.box(m - w/2 - .1, m + w/2 + .1, -.05, .14, f - .10, f - .005, 'HeroStone', S*.97)
    if roof: s.box(a + .02, c - .02, .0, 1.7, 4.15, 4.42, 'HeroStone', S*1.03); s.box(a + .12, c - .12, .0, 1.5, 3.99, 4.148, 'HeroStone', S*.9)
    return H


def face(s, parts, a, c, ends, roof=True):
    """The long part of a side. parts: letters from a: W a row of windows (2.1 m), L a pair of loggias (6 m)."""
    H, u, shopn = [], a, 0
    for p in parts:
        if p == 'L': H += pair(s, u, 1); [H.append((u + 1.55 + 2.9*i, 1.9, F2 + .75, F2 + 2.55, None)) for i in (0, 1)]; u += 6.
        else: m = u + 1.05; H += [(m, 1.05, f + (.75 if f < F6 else .8), f + 2.5, None) for f in (F2, F3, F4, F5, F6)]; u += 2.1
    assert abs(u - c) < .02, (u, c); G = shops(s, a, c, round((c - a)/3.4), 2.5, roof); t.wall(s, a, c, FOOT, F2 - .3, G, tone=S*.86); t.wall(s, a, c, F2 - .3, WALL, H, tone=S*.93)
    for q in H:
        if q[1] > 2.: continue
        if q[1] > 1.5 : t.window(s, q, split=(3, 1), o=-.22, tone=k.WHITE); t.balusters(s, q[0] - 1.1, q[0] + 1.1, q[2] - .72, q[2] - .02, .02, .20, tone=S, step=.27); t.surround(s, q, .14, .06, tone=S*1.03, key=False, foot=True)
        else:
            t.window(s, q, split=(2, 1), o=-.22, tone=k.WHITE if D1.random() < .6 else k.WOOD); s.box(q[0] - .66, q[0] + .66, -.05, .13, q[2] - .11, q[2] - .004, 'HeroStone', S)
            if D1.random() < .22 and q[2] < F6: h.cooler(s, q[0], q[2] - .85)
    finish(s, ends)


def finish(s, ends, low=True):
    """Courses on the foot, the belt over the ground floor and the two cornices with teeth."""
    a, c = ends; s.box(a, c, .0, .10, FOOT, .52, 'HeroStone', S*.75)
    if low: t.moulding(s, a, c, F2 - .30, prof=[(0, 0), (.12, .02), (.12, .14), (.24, .20), (.24, .32), (0, .36)], tone=S*1.02)
    t.moulding(s, a, c, F6 - .92, prof=TOOTH, tone=S*1.02); teeth(s, a + .1, c - .1, F6 - .92); t.moulding(s, a, c, WALL - .10, prof=[(0, 0), (.12, .02), (.12, .32), (.46, .38), (.46, .58), (.62, .68), (.62, .78), (0, .84)], tone=S*1.02); teeth(s, a + .1, c - .1, WALL - .10)


def endblock(s, r):
    """The block at the corner: s its side to the avenue, r (the last END metres) to the lane."""
    m, w = 6.2, 2.7; H = [(m, w, F3, F4 - .22, None), (m, w, F4, F5 - .22, None), (m, w, F5, F5 + 2.85, w/2), (m, w, F6, WALL - .35, None), (2.55, 2.3, F2 + .75, F2 + 2.55, None), (m, 2.3, F2 + .75, F2 + 2.55, None)]; G = [(2.55, 2.4, .65, 3.75, None), (m, 2.4, .65, 3.75, None)]
    B = (2.55, 2.9); bay = [(B[0], B[1], F3 + .02, F6 - 1.0, None)]; up = [(1.75, 1.05, F6 + .8, F6 + 2.5, None), (3.35, 1.05, F6 + .8, F6 + 2.5, None)]
    t.wall(s, 0., END, FOOT, F2 - .3, G, tone=S*.86); t.wall(s, 0., 4.3, F2 - .3, F6 - .3, [H[4]] + bay, tone=S*.93); t.wall(s, 0., 4.3, F6 - .3, WALL, up, tone=S*.93); t.wall(s, 4.3, END, F2 - .3, WALL, H[:4] + H[5:], tone=S*.93)
    for g in G: s.box(g[0] - 1.2, g[0] + 1.2, -.36, -.30, .65, 3.75, 'Glass', SHOP); s.box(np.array([g[0] - 1.16, g[0], g[0] + 1.16]) - .035, np.array([g[0] - 1.16, g[0], g[0] + 1.16]) + .035, -.30, -.22, .65, 3.75, 'HeroPaint', k.WOOD*.3); s.box(g[0] - 1.35, g[0] + 1.35, -.05, .14, .55, .645, 'HeroStone', S*.97)
    for q in H[4:]: t.window(s, q, split=(3, 1), o=-.22, tone=k.WHITE); t.surround(s, q, .14, .06, tone=S*1.03, key=False); t.balusters(s, q[0] - 1.2, q[0] + 1.2, q[2] - .72, q[2] - .02, .02, .2, tone=S, step=.27)
    for q in up: t.window(s, q, split=(2, 1), o=-.22, tone=k.WHITE); s.box(q[0] - .66, q[0] + .66, -.05, .13, q[2] - .11, q[2] - .004, 'HeroStone', S)
    # the high loggia
    q = s.part(m - w/2, m + w/2, -1.5); K = [(w/2, 1.4, f + .04, f + 2.35, None) for f in (F3, F4, F5, F6)]; t.wall(q, 0., w, F3 - .1, WALL, K, o0=-.25, tone=S*.95); [t.window(q, v, split=(2, 1), o=-.12, tone=k.WHITE) for v in K]; s.box([m - w/2 - .15, m + w/2 + .003], [m - w/2 - .003, m + w/2 + .15], -1.5, -.455, F3 - .1, WALL, 'HeroStone', S*.93)
    for f in (F3, F4, F5, F6): s.box(m - w/2, m + w/2, -1.5, -.02 if f < F6 else -.455, f - (.212 if f < F6 else .5), f - (.012 if f < F6 else 0.), 'HeroStone', S*.96)
    s.box(m - w/2, m + w/2, -1.5, -.455, WALL - .3, WALL, 'HeroStone', S*.9); [t.balusters(s, m - w/2, m + w/2, f, f + .85, -.30, -.10, tone=S, step=.27) for f in (F3, F4)]; [k.rail(s, m - w/2, m + w/2, -.14, f) for f in (F5, F6)]; t.surround(s, (m, w, F3 + .1, F5 + 2.85, w/2), .22, .09, tone=S*1.03, key=False); [t.column(s, m + v, .10, F6 - .02, WALL - .06, .15, tone=S*1.05, n=12) for v in (-w/2 - .12, w/2 + .12)]
    # the glazed bay
    x0, x1, o = B[0] - 1.45, B[0] + 1.45, .95; P = [(x0, -.1), (x0, .06), (x0 + .7, o), (x1 - .7, o), (x1, .06), (x1, -.1)]; R = lambda g: [tuple(s.at(B[0] + (u - B[0])*(1 + g/1.45), v if v < .1 else v + g)) for u, v in P]
    b.prism(R(.16), F3 - .16, F3 + .02, 'HeroStone', S*1.03, below=True); b.prism(R(.02), F3 - .34, F3 - .158, 'HeroStone', S*.97, below=True); b.prism(R(-.2), F3 - .52, F3 - .338, 'HeroStone', S*.92, below=True)
    for f, e in ((F3, F4), (F4, F5), (F5, F6 - .95)):
        for i in range(1, 4):
            e0, e1 = [s.at(*P[j]) for j in (i, i + 1)]; g = Side(e0, e1); a, c = .004, g.L - .004; g.box(0., g.L, -.12, 0., f + .02, f + .82, 'HeroStone', S*.98); g.box(0., g.L, -.12, 0., e - .34, e + .02, 'HeroStone', S*.98); g.pane(.03, g.L - .03, f + .82, e - .34, -.07, int(D1.integers(0, 24))); n = 3 if i == 2 else 2; x = np.linspace(.05, g.L - .05, n + 1); g.box(x - .045, x + .045, -.10, -.02, f + .82, e - .34, 'HeroPaint', k.WHITE); g.box(.0, g.L, -.10, -.025, [f + .82, e - .95], [f + .90, e - .88], 'HeroPaint', k.WHITE); g.box(.05, g.L - .05, .001, .05, f + .74, f + .83, 'HeroStone', S*1.03)
    b.prism(R(.12), F6 - .97, F6 - .80, 'HeroStone', S*1.03, below=True)
    finish(s, (-.03, END))
    # the same block to the lane: three rows of windows
    L = r.L; H = [(L - v, 1.05 if f else 1.7, f + (.75 if f else .65), f + (2.5 if f else 3.6), None) for v in (1.9, 4.8, 7.7) for f in (0., F2, F3, F4, F5, F6)]; t.wall(r, L - END, L - .46, FOOT, WALL, H, tone=S*.93)
    for q in H: t.window(r, q, split=(2, 1), o=-.22, tone=k.WHITE); r.box(q[0] - q[1]/2 - .14, q[0] + q[1]/2 + .14, -.05, .13, q[2] - .11, q[2] - .004, 'HeroStone', S)


def lay():
    global D1
    D1 = np.random.default_rng(41); t.dice = np.random.default_rng(42); t.STONE, t.FRAME = S, k.WHITE; k.S = S; h.plain_panes(((.060, .072, .080), (.042, .052, .058), (.085, .100, .110)))
    s = Side((-W, -D), (W, -D)); r = Side((-W, D), (-W, -D)); endblock(s, r); f = Side((-W + END, -D + BACK), (W, -D + BACK)); face(f, 'WLWWLWWLW', 0., f.L, (.0, f.L + .03)); n = Side((-W + END, -D), (-W + END, -D + BACK)); n.box(.005, BACK + .46, -.45, .004, FOOT, WALL, 'HeroStone', S*.93)
    lane = 'WLWWWLWWWLW'; g = r.L - END - (3*6. + 8*2.1); face(Side((-W, D - g), (-W, -D)), lane, 0., 34.8, (-g, r.L - g - .004), roof=False); r.box(0., g, -.45, 0., FOOT, WALL, 'HeroStone', S*.93)
    for a, c in (((W, -D + BACK), (W, WY)), ((W, WY), (WX, WY)), ((WX, WY), (WX, D)), ((WX, D), (-W, D))):
        q = Side(a, c); n = max(3, round(q.L/3.3)); H = [((i + .5)*q.L/n, 1.15, z + .8, z + 2.45, None) for i in range(n) for z in (.4, F2, F3, F4, F5, F6)]; inner = c == (WX, WY) or a == (WX, WY); u0, u1 = (.46 if a != (WX, WY) else .0), q.L - (.46 if c != (WX, WY) else .0); t.wall(q, u0 if a != (W, WY) else .0, u1 if c != (W, WY) else q.L - .46 , FOOT, WALL, H, tone=S*.88)
        for v in H: t.window(q, v, split=(2, 1), o=-.2, tone=k.WHITE if D1.random() < .6 else k.WOOD)
    P = [(-W, D), (-W, -D), (-W + END, -D), (-W + END, -D + BACK), (W, -D + BACK), (W, WY), (WX, WY), (WX, D)]; b.prism([(x + (.3 if x < 0 and x != WX and x != -W + END else -.3 if x != -W + END else -.3), y + (.3 if y < WY else -.3)) for x, y in P], WALL - .2, WALL + .35, 'HeroRoof', (.24, .235, .23), below=True)
    I = lambda d: [(-W + d, D - d), (-W + d, -D + d), (-W + END - d, -D + d), (-W + END - d, -D + BACK + d), (W - d, -D + BACK + d), (W - d, WY - d), (WX - d, WY - d), (WX - d, D - d)]
    o, i = I(.0), I(.35)
    for j in range(8): u = (j + 1) % 8; b.prism([o[j], o[u], i[u], i[j]], WALL, EAVE - .12, 'HeroStone', S*.95)
    o, i = I(-.10), I(.45); [b.prism([o[j], o[(j + 1) % 8], i[(j + 1) % 8], i[j]], EAVE - .13, EAVE, 'HeroStone', lin('b98a62')*.8, below=True) for j in range(8)]
    for x, y in ((-12., -10.), (5., -17.), (13., -15.)): b.box(x - .7, x + .7, y - .5, y + .5, WALL + .3, EAVE + 1.0, 'HeroStone', S*.9)


def hull(): mason.hull.clear(); mason.hull_box(-W, W, -D + BACK, WY, FOOT, EAVE); mason.hull_box(-W, -W + END, -D, -D + BACK, FOOT, EAVE); mason.hull_box(-W, WX, WY, D, FOOT, EAVE)
