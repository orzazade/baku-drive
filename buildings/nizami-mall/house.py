"""Nizami Mall at the Nizami metro station: a ribbon of flats that follows the street round three bends. South: a dark tower with a corner of gold mirror glass, two wavy bays and a low dome. Then a white front of fourteen floors with stacks of round balconies, and at the metro a round white nose with rows of balconies between grey giant columns, two set-back floors and a crown. Below all of it three high floors of shops.
The model's x runs to the east, y to the north; heights from the pavement at the south-east end. Measured from four street photographs that were solved together (SOURCES.md)."""
import numpy as np
from math import cos, sin, tau, pi
import mason, fonttext, bodies as b, stately as t, highflats as h
from faced import Side, lin

FOOT = -3.2
WHITE, SOFFIT, GREY, COLUMN = lin('dddad2'), lin('cecac0'), lin('85868a'), lin('74777d')
TRIM, NIGHT, JOINT, IRON = lin('8c8d8f'), lin('4a5058'), lin('6a717a'), lin('b4b6b4')
DARK, DEEP, SAND, ORANGE, BROWN = lin('2f353d'), lin('3a3d41'), lin('c8b48a'), lin('e5701c'), lin('5b4535')
GOLD = np.array([lin(k) for k in ('a09870', '938b66', 'aca47e', '837c5a', 'a69e79')])
PANES = np.array([(.085, .105, .118), (.060, .074, .084), (.13, .15, .155), (.30, .29, .26)])
CURTAIN = np.array([lin(k) for k in ('cfc7a4', 'bdb693', 'd8d2b4', '6d6a5c')])
FRAME = lin('e8e8e4')
SE, E, N1 = (41.9, -47.1), (26.1, 15.9), (-7.0, 51.6); SW = (10.5, -55.4)
F, D, S = Side(SE, E), Side(E, N1), Side(SW, SE)
P = 3.235; ROW = [12.78 + P*k for k in range(15)]; ROOF = 58.25                                      # the floors behind the balconies
Q = 3.2; NIGHTROW = [13.25 + Q*k for k in range(12)]; TOP = 51.75; FLAT = 55.2                      # the dark tower
EDGE = 27.05                                                                                       # where dark ends and white begins
SHOPS = ((1.95, 4.72), (5.80, 8.20), (9.22, 11.30)); BANDS = ((4.72, 5.80), (8.20, 9.22))


# ---------------------------------------------------------------- ways round bends
class Way:
    """A smooth line with the outside to its right; at(s, o): s metres along, o metres before it."""
    def __init__(w, L):
        w.P = np.array(L, float); d = np.diff(w.P, axis=0); l = np.hypot(*d.T); w.S = np.concatenate([[0], np.cumsum(l)]); w.L = w.S[-1]; n = np.stack([d[:, 1], -d[:, 0]], 1)/l[:, None]
        m = np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]]); w.N = m/np.hypot(*m.T)[:, None]
    def at(w, s, o=0.):
        n = np.array([np.interp(s, w.S, w.N[:, i]) for i in (0, 1)]); return np.array([np.interp(s, w.S, w.P[:, i]) for i in (0, 1)]) + n/np.hypot(*n)*o
    def near(w, p): s = np.linspace(0, w.L, 2000); return float(s[np.argmin([np.hypot(*(w.at(k) - p)) for k in s])])
    def cut(w, a, c, o=0., step=1.6): n = max(1, int(np.ceil((c - a)/step))); return [tuple(w.at(s, o)) for s in np.linspace(a, c, n + 1)]


def smooth(L, n=2):
    L = [np.array(p, float) for p in L]
    for _ in range(n): L = [L[0]] + [q for a, c in zip(L[:-1], L[1:]) for q in (a*.75 + c*.25, a*.25 + c*.75)] + [L[-1]]
    return L


def bulge(u0, u1, deep, n=12, sharp=2.8, base=0.):
    """A balcony's front: round at both ends, nearly straight between them. Points (u, o)."""
    x = -np.cos(np.linspace(0, pi, n + 1)); return [((u0 + u1)/2 + (u1 - u0)/2*k, base + deep*max(0., 1 - abs(k)**sharp)**.5) for k in x]


def on(s, L): return [tuple(s.at(u, o)) for u, o in L]
def ring(L, z0, z1, o0, o1, tone, mat='HeroPaint'): h.rim(L, z0, z1, o0, o1, mat, tone, close=False)


def lace(L, z0, z1, o, step=.62, tone=None, plain=False):
    """The grey band with its pattern of lighter diamonds, and a white line above and below."""
    ring(L, z0, z1, o - .10, o, GREY); w = Way(L); n = int((w.L - .3)/step)
    if n < 1 or plain: return
    x = (np.arange(n) + .5)*step + (w.L - n*step)/2; T = lin('a6a7a9') if tone is None else tone; m, r = (z0 + z1)/2, (z1 - z0)*.36; q = []
    for s in x:
        a, c = w.at(s - r*.8, o + .012), w.at(s + r*.8, o + .012); k = (a + c)/2; q.append([(*a, m), (*k, m - r), (*c, m), (*k, m + r)])
    q = np.array(q); d = q[:, 2, :2] - q[:, 0, :2]; d /= np.hypot(*d.T)[:, None]; b.quads(q, np.column_stack([d[:, 1], -d[:, 0], 0*d[:, 0]]), 'HeroPaint', T)


def rail(L, z, o=-.06): ring(L, z, z + .05, o - .025, o + .025, IRON)


def balcony(L, back, f, posts=True):
    """One round balcony: floor with a white front, patterned band, thin rail. L: its front (x, y); back: the points that close it inside the wall."""
    b.prism(list(L) + list(back), f - .92, f + .04, 'HeroStone', WHITE*float(t.dice.uniform(.97, 1.02)), below=True); lace(L, f + .04, f + .76, -.03, plain=f > 34.); ring(L, f + .76, f + .80, -.14, -.01, WHITE); rail(L, f + .98)
    if posts: w = Way(L); X = np.arange(.4, w.L, 2.3); A = np.array([[*w.at(s, -.06), f + .79] for s in X]); b.bars(A, A + [0, 0, .20], .03, .03, 'HeroPaint', IRON)


def win(s, m, w, z0, z1, o=-.2, n=3, light=True, tones=PANES, tone=FRAME, bar=.075):
    """White window: one sheet of glass for each light, bars before it."""
    a, c = m - w/2, m + w/2; X = np.linspace(a, c, n + 1); k = t.dice.integers(0, len(tones), n)
    for i in range(n): s.box(X[i], X[i + 1], o - .04, o - .01 + .003*(i % 2), z0 - .02, z1 + .02, 'Glazing', tones[k[i]]*float(t.dice.uniform(.85, 1.15)), skip=(0, 1, 3, 4, 5))
    Y = X.copy(); Y[0] += bar/2; Y[-1] -= bar/2; s.box(Y - bar/2, Y + bar/2, o - .02, o + .05, z0, z1, 'HeroPaint', tone, skip=(0, 1, 4)); s.box(a, c, o - .02, o + .045, [z0, z1 - bar], [z0 + bar, z1], 'HeroPaint', tone, skip=(3, 4, 5))
    if light: z = z0 + (z1 - z0)*.70; s.box(a, c, o - .02, o + .04, z - bar/2, z + bar/2, 'HeroPaint', tone, skip=(3, 4, 5))


def wall(s, u0, u1, z0, z1, H, tone=WHITE, mat='HeroStone', deep=.45, **k):
    """A flat wall; H: windows (middle, width, foot, head)."""
    t.wall(s, u0, u1, z0, z1, [(*q[:4], None) for q in H], o0=-deep, mat=mat, tone=tone)
    for q in H: win(s, *q[:4], **k)


def joints(s, u0, u1, z0, z1, nu, step, o=.004, tone=None):
    """Thin joints between the wall tiles."""
    T = WHITE*.62 if tone is None else tone; X = np.linspace(u0, u1, nu + 1)[1:-1]
    if len(X): s.box(X - .012, X + .012, o - .02, o, z0, z1, 'HeroPaint', T, skip=(0, 1, 3, 4, 5))
    Z = np.arange(z0 + step, z1 - .05, step); s.box(u0, u1, o - .02, o, Z - .012, Z + .012, 'HeroPaint', T, skip=(0, 1, 3, 4, 5))


def pillar(p, r, z0, z1, cap=True):
    """A giant round column of grey plates, with a flat round lid."""
    prof = [(0, z0), (r, z0), (r, z1), (0, z1)]; t.turn((*p, 0.), prof, 'HeroPaint', COLUMN, n=20); Z = np.arange(z0 + 1.6, z1 - .4, P)
    for z in Z: t.turn((*p, 0.), [(0, z), (r + .006, z), (r + .006, z + .03), (0, z + .03)], 'HeroPaint', COLUMN*.6, n=20)
    if cap: t.turn((*p, 0.), [(0, z1 - .02), (r + .12, z1 - .02), (r + .6, z1 + .3), (r + .6, z1 + .85), (0, z1 + .85)], 'HeroStone', WHITE, n=24)


# ---------------------------------------------------------------- the white front
S1, S2, S3, S4 = (34.75, 43.3), (49.7, 59.4), (-.9, 10.4), (16.0, 27.4)
DEEP2 = 2.1


def zone(s, A, B):
    """The way of the shop front and of the two lowest floors: out at the two stacks, half back between them."""
    L, R = bulge(*A, DEEP2, 14), bulge(*B, DEEP2, 14); m0, m1 = [q for q in L if q[0] < A[1] - .9], [q for q in R if q[0] > B[0] + .9]; g = 1.15
    return m0 + [(A[1] + .1, g + .25), (A[1] + .9, g), (B[0] - .9, g), (B[0] - .1, g + .25)] + m1


def front(s, A, B, split=None):
    """Two stacks of balconies with the strip of paired windows between them, over all fourteen floors."""
    Z = zone(s, A, B); L = on(s, Z); back = [tuple(s.at(Z[-1][0], -.3)), tuple(s.at(Z[0][0], -.3))]
    for f in ROW[:2]: balcony(L, back, f)
    for u0, u1 in (A, B):
        for f in ROW[2:14]: balcony(on(s, bulge(u0, u1, DEEP2)), [tuple(s.at(u1, -.3)), tuple(s.at(u0, -.3))], f)
        G = bulge(u0, u1, DEEP2 + .1); b.prism(on(s, G) + [tuple(s.at(u1, -.3)), tuple(s.at(u0, -.3))], ROW[14] - .92, ROW[14] - .12, 'HeroStone', WHITE, below=True)
        w = (u1 - u0 - .9)/2; m = (u0 + u1)/2; H = [(m + k*(w/2 + .15), w - .35, f + .15, f + 2.28) for k in (-1, 1) for f in ROW[:14]]; wall(s, max(u0, .15), u1, 11.9, ROOF, H, tone=SOFFIT, n=3)
    a, c = A[1], B[0]; m = (a + c)/2; H = [(m + k*1.42, 1.95, f + .85, f + 2.85) for k in (-1, 1) for f in ROW[:14]]; wall(s, a, c, 11.9, ROOF, H, n=2)
    s.box([a + .3, c - .42], [a + .42, c - .3], -.02, .10, 12.9, ROOF, 'HeroStone', WHITE*.97, skip=(4,)); joints(s, a + .45, c - .45, ROW[1] + 1., ROOF, 3, P/2)


def white():
    front(F, S1, S2); front(D, S3, S4)
    m = (S4[0] + S4[1])/2 - .1; D.box(m - .13, m + .13, -.1, DEEP2 - .22, ROW[0], ROW[14] - .5, 'HeroStone', WHITE*.98)          # the wall that parts the fourth stack
    for s, a, c, wm, w, n in ((F, EDGE, S1[0], 31.0, 3.35, 4), (F, S2[1], F.L - .004, 61.95, 2.1, 2), (D, S4[1], 33.4, 29.95, 1.75, 2)):
        wall(s, a, c, 11.9, ROOF, [(wm, w, f + .85, f + 2.85) for f in ROW[:14]], n=n); joints(s, a, c, 12.8, ROOF, 5, P/3)
    D.box(-.004 - .30, .15, -.44, -.004, 11.9, ROOF, 'HeroStone', WHITE*.985)
    # roof edge: a flat lid along the whole front
    L = [F.at(EDGE + .02, 0), F.at(F.L, 0), D.at(33.3, 0)]; t.ledge([tuple(p) for p in L], ROOF - .02, [(0, 0), (.35, .12), (.35, .55), (0, .62)], tone=WHITE*.98); t.ledge([tuple(p) for p in L], ROOF - .32, [(0, 0), (.2, .05), (.2, .28), (0, .30)], tone=DEEP)
    pillar(F.at(33.95, .05), 1.0, FOOT, 58.9); pillar(D.at(28.0, .05), 1.15, FOOT, 58.9)


# ---------------------------------------------------------------- the shops below
def shopfront(L, tones, low=True, words=False):
    """Three high floors of shop windows between white bands, along a way L."""
    w = Way(L); n = max(1, round(w.L/1.75)); X = np.linspace(0, w.L, n + 1)
    for j, (z0, z1) in enumerate(SHOPS):
        if j == 0 and not low: continue
        o = -.35 if j else -.75; k = t.dice.integers(0, len(tones), n)
        for i in range(n):
            q = Side(w.at(X[i], o), w.at(X[i + 1], o)); q.box(-.02, q.L + .02, -.05, 0., z0, z1, 'Glazing', tones[k[i]]*float(t.dice.uniform(.8, 1.2)), skip=(0, 1, 3, 4, 5)); q.box(-.04, .04, -.03, .07, z0, z1, 'HeroPaint', FRAME if j else IRON*.7, skip=(0, 1, 4))
            if j == 0 and i % 3 == 1: q.box(q.L/2 - .03, q.L/2 + .03, -.02, .05, z0, z0 + 2.2, 'HeroPaint', IRON*.7, skip=(0, 1, 4)); q.box(0, q.L, -.02, .05, z0 + 2.2, z0 + 2.28, 'HeroPaint', IRON*.7, skip=(3, 4, 5))
    for z0, z1 in BANDS: h.rim(L, z0, z1, -.9, 0., 'HeroStone', WHITE, close=False); lace(L, z0 + .19, z1 - .20, .025)
    h.rim(L, 11.30, 11.92, -.8, .02, 'HeroStone', WHITE*.9, close=False)


def cornice(L, d=0.): h.rim(L, 11.90 - d, 12.10 - d, -.5, .22, 'HeroStone', DEEP, close=False); h.rim(L, 12.10 - d, 12.52 - d, -.5, .42, 'HeroStone', DEEP*1.15, close=False)


SHOW = np.array([(.085, .10, .105), (.05, .06, .065), (.115, .115, .11), (.25, .245, .23), (.07, .065, .06), (.06, .075, .08)])


def shops():
    f1, f2 = on(F, zone(F, S1, S2)), on(D, zone(D, S3, S4))
    for L in (f1, f2): shopfront(L, SHOW); b.prism([*Way(L).cut(0, Way(L).L, -.85), tuple((F if L is f1 else D).at((S2 if L is f1 else S4)[1], -.4)), tuple((F if L is f1 else D).at((S1 if L is f1 else S3)[0], -.4))], FOOT, 11.9, 'HeroPaint', DARK*.5); cornice(L)
    for L, s, e in ((f1, F, S1[0] + .3), (f1, F, S2[1] - .3), (f2, D, S3[0] + .3), (f2, D, S4[1] - .3)): s.box(e - .28, e + .28, -.2, .62, SHOPS[0][0] - 1.2, 11.92, 'HeroStone', WHITE*.99)
    for s, u in ((F, 58.75), (D, -.25)): pillar(s.at(u, 1.15), 1.0, FOOT, 11.86, cap=False)
    # the flat strips between the round parts
    for s, a, c, m, w in ((F, EDGE, 33.0, 30.6, 3.2), (F, 59.4, F.L - .004, 62.2, 0), (D, 28.7, 33.4, 31.0, 2.6)):
        H = [(m, w, z0 + .1, z1 - .05) for z0, z1 in SHOPS[1:]] if w else []; wall(s, a, c, FOOT, 11.9, H + ([(m, 2.6, 1.95, 4.5)] if w else [(m, 3.4, 1.35, 4.5)]), n=2, tones=SHOW, light=False); s.box(a, c, 0, .05, *BANDS[0], 'HeroStone', WHITE); lace([tuple(s.at(a + .05, .05)), tuple(s.at(c - .05, .05))], BANDS[0][0] + .19, BANDS[0][1] - .2, .025)
        if w: s.box(a, c, 0, .05, *BANDS[1], 'HeroStone', WHITE); lace([tuple(s.at(a + .05, .05)), tuple(s.at(c - .05, .05))], BANDS[1][0] + .19, BANDS[1][1] - .2, .025)
        cornice([tuple(s.at(a + .01, 0)), tuple(s.at(c - .01, 0))], .009)
    D.box(-.3, .15, -.44, -.004, FOOT, 11.9, 'HeroStone', WHITE*.985)
    F.box(60.1, 64.3, .0, .16, [6.0, 8.55], [8.4, 11.1], 'HeroPaint', lin('dedcd8')); F.box(60.1, 64.3, .0, .165, 8.42, 8.53, 'HeroPaint', GREY); F.box(np.arange(60.25, 64.2, .3), np.arange(60.25, 64.2, .3) + .1, .15, .172, 8.7, 9.35, 'HeroPaint', GREY, skip=(4,)); F.box(59.9, 64.5, .05, 1.1, 4.42, 4.66, 'HeroPaint', lin('a02322'))
    # words that are no company's name
    p = np.array([*F.at(33.95, 1.07), 0.]); r = np.array([*F.d, 0.])
    for i, c in enumerate('RESTORAN'): fonttext.write(c, p + [0, 0, 10.65 - i*.80], r, .60, FRAME, 'HeroPaint', out=.10, most=.62)
    fonttext.write('RESTAURANT', np.array([*F.at(46.5, 1.32), 4.93]), r, .68, FRAME, 'HeroPaint', out=.12, most=6.6)


def terrace():
    """The raised way along the shops: steel rail, steps at its north end, a low restaurant and market under it."""
    L = [(-.4, 5.0), (27.0, 5.0), (30.5, 5.6), (53.5, 5.6)]; X = on(F, L); b.prism(X + [tuple(F.at(53.5, -.2)), tuple(F.at(-.4, -.2))], 1.35, 1.935, 'HeroStep', lin('9a968e'), below=True)
    ring(X[:2], 1.22, 1.99, -.05, .10, ORANGE); ring(X[1:], 1.22, 1.99, -.05, .10, BROWN); b.prism([tuple(F.at(u, o)) for u, o in ((-.2, 4.2), (53.3, 4.6), (53.3, -.1), (-.2, -.1))], FOOT, 1.36, 'HeroStone', DARK, below=True)
    q = Side(F.at(-.2, 4.2), F.at(53.3, 4.6)); U = np.arange(1.0, q.L - 1.5, 2.45)
    for i, u in enumerate(U): q.box(u, u + 1.9, 0, .03, -.6, 1.05, 'Glazing', SHOW[int(t.dice.integers(0, 5))], skip=(0, 1, 3, 4, 5))
    c = ORANGE; V = np.arange(-.2, 27.2, 2.98); F.box(V - .16, V + .16, 4.55, 4.95, FOOT, 1.24, 'HeroPaint', c); V = np.arange(31., 53.4, 3.7); F.box(V - .14, V + .14, 5.1, 5.4, FOOT, 1.24, 'HeroPaint', BROWN)
    for z in (2.35, 2.65, 2.95): ring(X, z, z + .045, -.12, -.075, IRON)
    w = Way(X); K = np.arange(.05, w.L, 1.5); A = np.array([[*w.at(s, -.0975), 1.95] for s in K]); b.bars(A, A + [0, 0, 1.0], .05, .05, 'HeroPaint', IRON)
    for i in range(7): F.box(53.5 + i*.34, 53.84 + i*.34, 2.2, 5.6, FOOT, 1.935 - .17*(i + 1), 'HeroStep', lin('a7a39a')*(1 - .02*(i % 2)), skip=(5,) if i else ())


# ---------------------------------------------------------------- the dark tower
def arc(a, m, c, n=14): a, m, c = map(np.array, (a, m, c)); return [tuple(a*(1 - k)**2 + 2*m*k*(1 - k) + c*k*k) for k in np.linspace(0, 1, n + 1)]


GA, GB = 26.6, 6.65                                                                                # the gold corner on the south side and on the street side
CORNER = arc(S.at(GA, 0), np.array(SE) + (F.n*1.6 + S.n*1.6 + (S.d - F.d)*1.1), F.at(GB, 0))
BAY1, BAY2 = bulge(GB, 13.3, 1.05, 8, 2.), bulge(13.3, EDGE - .05, 1.55, 14, 2.3)


def golden(L, z0, z1, step=.9, up=.86):
    """Mirror glass with a white grid."""
    w = Way(L); n = max(1, round(w.L/step)); X = np.linspace(0, w.L, n + 1); m = round((z1 - z0)/up); Z = np.linspace(z0, z1, m + 1)
    for i in range(n):
        q = Side(w.at(X[i], -.06), w.at(X[i + 1], -.06)); k = t.dice.integers(0, len(GOLD), m); T = GOLD[k]*t.dice.uniform(.8, 1.15, m)[:, None]
        for j in range(m): q.box(-.004, q.L + .004, -.04, 0., Z[j], Z[j + 1], 'Glazing', T[j], skip=(0, 1, 3, 4, 5))
        q.box(-.028, .028, -.02, .06, z0, z1, 'HeroPaint', FRAME*.85, skip=(0, 1, 4)); q.box(0, q.L, -.02, .062, Z[1:-1] - .025, Z[1:-1] + .025, 'HeroPaint', FRAME*.85, skip=(3, 4, 5))
    ring(L, z0 - .1, z0, -.3, .06, FRAME); ring(L, z1, z1 + .1, -.3, .06, FRAME)


def lit(L, z0, z1):
    """The light row of windows that closes the gold corner."""
    h.rim(L, z0, z0 + 1.0, -.4, 0., 'HeroStone', lin('b5ab8a'), close=False); h.rim(L, z1 - .45, z1, -.4, 0., 'HeroStone', lin('b5ab8a'), close=False); w = Way(L); X = np.linspace(0, w.L, 6)
    for i in range(5): h.rim(w.cut(max(0, X[i] - .3), X[i] + .3, 0, .4), z0 + 1.0, z1 - .45, -.4, 0., 'HeroStone', lin('b5ab8a'), close=False); q = Side(w.at(X[i] + .25), w.at(X[i + 1] - .25)); win(q, q.L/2, q.L, z0 + 1.0, z1 - .45, n=3, light=False, tones=CURTAIN)


def slats(L, z0, z1, o=.006, step=.8):
    for z in np.arange(z0 + step, z1 - .05, step): ring(L, z, z + .025, -.05, o, JOINT)


def night():
    golden(CORNER, 5.3, 48.5); lit(CORNER, 48.6, TOP); low = on(F, BAY1) + on(F, BAY2)[1:]; golden(on(F, BAY1), 5.3, 13.1); golden(on(F, BAY2), 5.3, 13.1)
    w1, w2 = Way(on(F, BAY1)), Way(on(F, BAY2)); k1, k2 = w1.L/(13.3 - GB), w2.L/(EDGE - .05 - 13.3)
    W1 = [(k1*(a - GB), k1*(c - GB)) for a, c in ((7.25, 9.45), (10.4, 12.6))]; W2 = [(k2*(a - 13.3), k2*(c - 13.3)) for a, c in ((14.05, 16.5), (17.45, 19.9), (20.9, 26.45))]; low1, high = 1.42, 3.05
    for w, H in ((w1, W1), (w2, W2)):
        z = 13.2
        for i, f in enumerate(NIGHTROW + [TOP]):
            top = f + low1 if i < 12 else TOP; L = w.cut(0, w.L, 0, .9); h.rim(L, z, top, -.4, 0., 'HeroStone', DARK, close=False); slats(L, z, top); z = f + high
            if i == 12: break
            e = [0.] + [v for q in H for v in q] + [w.L]
            for a, c in zip(e[::2], e[1::2]): h.rim(w.cut(a, c, 0, .9), top, z, -.4, 0., 'HeroStone', DARK, close=False); slats(w.cut(a, c, 0, .9), top, z)
            for j, (a, c) in enumerate(H):
                if w is w2 and j == 2:                                                               # the open balcony at the end
                    q = Side(w.at(a, -1.5), w.at(c, -1.5)); q.box(-.1, q.L + .1, -.1, 0., top - .5, z + .1, 'HeroPaint', SAND); q.box([.5, q.L - 2.3], [2.6, q.L - .4], 0, .03, top - .4, z - .3, 'Glazing', PANES[:2], skip=(0, 1, 3, 4, 5)); q.box([.45, 1.5, 2.55, q.L - 2.35, q.L - 1.38, q.L - .45], [.55, 1.6, 2.65, q.L - 2.25, q.L - 1.28, q.L - .35], 0, .06, top - .4, z - .3, 'HeroPaint', FRAME, skip=(4,))
                    ring(w.cut(a, c, 0, .9), top + .30, top + .35, -.22, -.17, IRON); L2 = w.cut(a - .2, c + .2, -.2, 1.5); b.prism(L2 + [tuple(w.at(c + .2, -1.6)), tuple(w.at(a - .2, -1.6))], z - .02, z + .18, 'HeroPaint', SAND*.9, below=True)
                    continue
                q = Side(w.at(a, -.0), w.at(c, -.0)); win(q, q.L/2, q.L, top, z, o=-.2, n=3, light=False, tones=CURTAIN, tone=DARK*1.5)
    # the shops under the gold band
    for L in (CORNER, on(F, BAY1), on(F, BAY2)):
        w = Way(L); n = round(w.L/1.7); X = np.linspace(0, w.L, n + 1)
        for i in range(n): q = Side(w.at(X[i], -.5), w.at(X[i + 1], -.5)); q.box(-.02, q.L + .02, -.05, 0, 1.95, 4.4, 'Glazing', SHOW[int(t.dice.integers(0, 5))], skip=(0, 1, 3, 4, 5)); q.box(-.05, .05, -.03, .08, 1.95, 4.4, 'HeroPaint', IRON*.6, skip=(0, 1, 4))
        h.rim(L, 4.4, 5.22, -.8, -.05, 'HeroPaint', DARK*.8, close=False)
    # south side: a stack of balconies, windows, a silver giant column, windows
    H = [(m, w, f + low1, f + high) for f in NIGHTROW for m, w in ((4.3, 5.0), (11.3, 2.6), (19.3, 2.3), (23.4, 4.6))]; t.wall(S, .012, GA, 5.2, TOP, [(*q, None) for q in H], tone=DARK)
    for m, w, z0, z1 in H: win(S, m, w, z0, z1, o=-.25, n=5 if w > 3 else 3, light=False, tones=CURTAIN, tone=DARK*1.5)
    Z = np.arange(5.6, TOP - .1, .8)
    for a, c in ((7.0, 9.95), (12.7, 18.1), (25.75, GA)): S.box(a, c, -.02, .006, Z, Z + .025, 'HeroPaint', JOINT, skip=(0, 1, 3, 4, 5))
    for f in NIGHTROW: L = on(S, bulge(1.5, 7.1, 1.3)); b.prism(L + [tuple(S.at(7.1, -.2)), tuple(S.at(1.5, -.2))], f + .15, f + .45, 'HeroStone', DARK, below=True); ring(L, f + .45, f + 1.3, -.12, -.0, DARK*1.2); rail(L, f + 1.45)
    pillar(S.at(15.35, .55), 1.35, FOOT, TOP + .1, cap=False)
    t.wall(S, .012, GA, FOOT, 5.2, [(m, 3.6, 1.95, 4.5, None) for m in (3.2, 8.4, 19.6, 24.0)], tone=DARK); [win(S, m, 3.6, 1.95, 4.5, o=-.25, n=3, light=False, tones=SHOW, tone=IRON*.6) for m in (3.2, 8.4, 19.6, 24.0)]
    # the top floor, its two ledges, the low dome on the corner
    R = [tuple(S.at(0, 0)), tuple(S.at(GA - 1, 0))] + CORNER + [tuple(F.at(GB + 1, 0)), tuple(F.at(EDGE - .1, 0))]; PROF = [(0, 0), (.45, .15), (.45, .5), (0, .6)]; t.ledge(R, TOP - .02, PROF, tone=lin('b4b4b0'))
    U = Way(R); I = U.cut(.02, U.L - .02, -.55, 1.6); h.rim(I, TOP + .3, FLAT, -.35, 0., 'HeroStone', lin('b9b7ae'), close=False)
    for s in np.arange(1.6, U.L - 1.8, 2.9): q = Side(U.at(s, -.545), U.at(s + 1.9, -.545)); q.box(0, q.L, -.1, .03, TOP + 1.2, FLAT - .5, 'HeroPaint', FRAME); win(q, q.L/2, q.L - .16, TOP + 1.28, FLAT - .58, o=.05, n=3, light=False)
    t.ledge(I, FLAT - .02, [(0, 0), (.6, .12), (.6, .42), (0, .5)], tone=lin('a9aaa8'))
    c = np.array(SE) + (F.d - S.d)*6.9; a = np.linspace(0, pi/2, 9)[:-1]; t.turn((*c, 0.), [(0, FLAT - .5), (6.6, FLAT - .5), (6.6, FLAT + .55), (7.0, FLAT + .6), (7.0, FLAT + .85)] + [(6.8*cos(k), FLAT + .85 + 2.5*sin(k)) for k in a] + [(0, FLAT + 3.35)], 'HeroRoof', lin('b7b8b6'), n=32); b.box(c[0] - .06, c[0] + .06, c[1] - .06, c[1] + .06, FLAT + 3.3, FLAT + 5.2, 'HeroPaint', IRON)


# ---------------------------------------------------------------- the round nose
def convex(L):
    """Only the points that keep the line bending one way."""
    Q = []
    for p in [np.array(q, float) for q in L]:
        while len(Q) > 1 and (Q[-1] - Q[-2])[0]*(p - Q[-1])[1] - (Q[-1] - Q[-2])[1]*(p - Q[-1])[0] < 1e-6: Q.pop()
        Q.append(p)
    return Q


RIM = Way(smooth(convex([D.at(33.0, -.4), D.at(33.7, .45), D.at(35.4, 1.05), D.at(38.5, 1.45), D.at(43., 1.6), (-6.7, 52.7), (-10.8, 55.4), (-14.4, 56.5), (-18.4, 56.8), (-24.6, 56.2), (-30.7, 54.1), (-35.0, 51.4), (-38.7, 47.6), (-40.7, 43.4), (-41.6, 40.2), (-42.4, 39.2)])))
GIANTS = [(-18.4, 56.7), (-30.7, 54.1), (-41.1, 42.6)]; PARTS = [(-.6, 46.1), (-3.9, 49.7), (-6.9, 52.8), (-11.0, 55.5), (-14.4, 56.5), (-18.4, 56.7), (-24.6, 56.1), (-30.7, 54.1), (-35.0, 51.4), (-37.3, 49.3), (-39.4, 46.5)]
WEST = [(-42.45, 39.2), (-42.5, 16.9)]; COURT = [(-22.5, 16.2), (-21.9, 29.3), (-12.4, 31.6), (-9.5, 28.4)]
UP = (61.25, 64.75, 68.6, 70.15, 72.2)                                                              # two set-back floors, the big ledge, the crown, its roof


def nose():
    w = RIM; a0, a1 = .9, w.L - .5; cuts = [a0 + .9] + [w.near(np.array(p)) for p in PARTS] + [a1 - .6]; back = [tuple(w.at(s, -1.15)) for s in np.linspace(a1, a0, 26)]; edge = w.cut(a0, a1, 0, 1.75)
    for f in ROW[:15]: balcony(edge, back, f)
    for s in cuts[1:-1]:
        q = Side(w.at(s - .11, 0), w.at(s + .11, 0)); q.box(0, q.L, -1.2, -.2, ROW[0], ROW[14] + 2.6, 'HeroStone', WHITE*.985)
    for a, c in zip(cuts[:-1], cuts[1:]):                                                            # the wall behind
        q = Side(w.at(a, -1.0), w.at(c, -1.0)); n = 2 if q.L > 4.6 else 1; e = q.L/n; H = [(e*(i + .5), min(e - .7, 3.3), f + .12, f + 2.35) for i in range(n) for f in ROW[:15]]; wall(q, -.1, q.L + .1, 12.2, ROW[14] + 3., H, tone=lin('d6d0bd'), n=3)
    for i, p in enumerate(GIANTS): s = w.near(np.array(p)); pillar(w.at(s, .35 - 1.1*(i == 2)), 1.2, FOOT, 59.6)
    # the two floors above, set back, with long rails
    for f, z1 in zip(UP[:2], UP[1:3]):
        b.prism(w.cut(a0, a1, .15) + back, f - .95, f + .05, 'HeroStone', WHITE, below=True); L = w.cut(a0, a1, .12); lace(L, f + .05, f + .62, -.05, plain=True); rail(L, f + .95)
        g = np.linspace(a0 + 1., a1 - 1., 13)
        for i in range(12): q = Side(w.at(g[i], -1.5), w.at(g[i + 1], -1.5)); wall(q, -.1, q.L + .1, f, z1, [(q.L/2, q.L - (1.9 if i % 3 == 2 else .7), f + .55, z1 - .75)], tone=lin('d6d0bd'), n=3)
    K = w.cut(a0, a1, .1); z = UP[2]; t.ledge(K, z, [(0, 0), (.5, .25), (.95, .45), (.95, .7), (1.15, .78), (1.15, 1.25), (0, 1.35)], tone=WHITE); h.rim(K, z + .72, z + .80, .9, 1.2, 'HeroPaint', GREY, close=False)
    g = np.linspace(a0 + 1.2, a1 - 1.2, 15)
    for i in range(14): q = Side(w.at(g[i], -1.9), w.at(g[i + 1], -1.9)); wall(q, -.08, q.L + .08, UP[3] - .2 - .006*(i % 2), UP[4] - .006*(i % 2), [(q.L/2, q.L - .45, UP[3] + .35, UP[4] - .25)], n=3)
    t.ledge(w.cut(a0 + 1, a1 - 1, -1.9), UP[4] - .02, [(0, 0), (.7, .1), (.7, .42), (0, .5)], tone=WHITE)
    b.prism(K + back, z + .06, UP[3] - .02, 'HeroStone', SOFFIT, below=True)
    # the shops and the flat roof on forked columns at the metro side
    L = w.cut(a0, a1, .0); shopfront(L, SHOW); cornice(L); b.prism(w.cut(a0, a1, -.85) + back, FOOT, 11.9, 'HeroPaint', DARK*.5)
    s0, s1 = w.near(np.array((-12., 55.7))), w.near(np.array((-31., 54.))); o = w.cut(s0, s1, 4.6); b.prism(o + [tuple(w.at(s, -.2)) for s in np.linspace(s1, s0, 12)], 9.7, 10.25, 'HeroStone', WHITE, below=True)
    for s in np.linspace(s0 + 2.5, s1 - 2.5, 3):
        c = w.at(s, 3.4); t.turn((*c, 0.), [(0, FOOT), (.42, FOOT), (.42, 7.4), (0, 7.4)], 'HeroPaint', COLUMN, n=14); e0, e1 = w.at(s - 1.3, 3.4), w.at(s + 1.3, 3.4); b.bars([(*c, 7.3)]*2, [(*e0, 9.75), (*e1, 9.75)], .16, .16, 'HeroPaint', COLUMN)
    m = w.near(np.array((-26.5, 55.6))); q = Side(w.at(m - 2.9, 4.75), w.at(m + 2.9, 4.75)); q.box(0, q.L, -.25, .1, 5.6, 9.3, 'HeroPaint', DARK*.6); q.box(.15, q.L - .15, .05, .12, 5.75, 9.15, 'Glazing', lin('7e8fa8'), skip=(4,))
    # the small gabled house on the roof
    c = np.array((-37.4, 45.6)); d = np.array((-.78, .626)); k = np.array((-d[1], d[0]))*4.3; g = Side(c + k, c - k)
    if g.n@d < 0: g = Side(c - k, c + k)
    y = UP[4]; g.plate([(0, y - .2), (8.6, y - .2), (8.6, y + 1.3), (4.3, y + 3.7), (0, y + 1.3)], -8., 0., 'HeroStone', WHITE); g.plate([(-.5, y + 1.05), (4.3, y + 3.75), (9.1, y + 1.05), (9.1, y + 1.5), (4.3, y + 4.2), (-.5, y + 1.5)], -8.2, .6, 'HeroStone', WHITE*.97); g.plate([(1.5, y + 1.4), (7.1, y + 1.4), (4.3, y + 2.95)], 0., .03, 'Glazing', PANES[0])


# ---------------------------------------------------------------- bodies, the sides to the yard, roofs
def yard(a, c, z1, tone, first=0., P0=ROW, skip=()):
    """A plain side: rows of windows in a smooth wall."""
    s = Side(a, c); n = max(1, round(s.L/3.9)); e = s.L/n
    for i in range(n):
        for f in P0:
            if f + 2.9 < z1: m = (i + .5)*e; s.box(m - .95, m + .95, -.02, .045, f + .85, f + 2.75, 'HeroPaint', FRAME, skip=(4,)); s.box([m - .86, m + .04], [m - .04, m + .86], .02, .055, f + .94, f + 2.66, 'Glazing', PANES[t.dice.integers(0, 3, 2)], skip=(0, 1, 3, 4, 5))


def bodies():
    Q1 = [tuple(F.at(EDGE + .02, -.3)), tuple(F.at(F.L, -.3)), tuple(D.at(33.6, -.3)), COURT[-1], (9.3, 7.2), (17.5, -24.6)]; b.prism(Q1, FOOT, ROOF + .03, 'HeroStone', WHITE*.96, top=('HeroRoof', lin('8d8c88')))
    G = CORNER; w = Way([tuple(S.at(0, 0))] + G + [tuple(F.at(EDGE, 0))]); fr = [tuple(S.at(.0, -.3)), tuple(S.at(GA, -.3))] + Way(G).cut(.3, Way(G).L - .3, -.35, 2.) + [tuple(F.at(GB, -.3)), tuple(F.at(20.5, -.3)), tuple(F.at(20.5, -1.0)), tuple(F.at(EDGE + .01, -1.0))]
    b.prism(fr + [(17.5, -24.6), (9.8, -26.7), (11.3, -33.2), (5.1, -35.0)], FOOT, TOP + .3, 'HeroStone', DARK*1.6, top=('HeroRoof', lin('8d8c88')))
    b.prism([tuple(S.at(.9, -.85)), tuple(S.at(GA - .5, -.85))] + Way(G).cut(1., Way(G).L - 1., -.9, 2.) + [tuple(F.at(GB + .5, -.85)), tuple(F.at(EDGE + .01, -.85)), (17.55, -24.7), (10.7, -26.6), (12.2, -33.1), (6.2, -34.9)], TOP + .2, FLAT + .02, 'HeroStone', lin('b0aea5'), top=('HeroRoof', lin('8d8c88')))
    N = RIM.cut(1.2, RIM.L - .7, -1.75, 2.); b.prism(N + [WEST[0], WEST[1]] + COURT, FOOT, ROW[14] + 2.9, 'HeroStone', WHITE*.96); b.prism(RIM.cut(1.9, RIM.L - 1.2, -2.25, 2.) + [(-42.44, 38.8), (-42.48, 16.95), (-22.55, 16.25), (-21.95, 29.35), (-12.42, 31.65), (-9.55, 28.6)], ROW[14] + 2.8, UP[3], 'HeroStone', WHITE*.96, top=('HeroRoof', lin('8d8c88'))); b.prism(RIM.cut(2.6, RIM.L - 1.8, -2.55, 2.) + [(-41.0, 38.6), (-41.0, 18.4), (-24.0, 17.8), (-23.4, 30.2), (-12.6, 32.9), (-9.6, 30.4)], UP[3] - .1, UP[4] + .2, 'HeroStone', WHITE*.95, top=('HeroRoof', lin('8d8c88')))
    more = ROW + [UP[0], UP[1]]
    for a, c in ((WEST[0], WEST[1]), (WEST[1], COURT[0]), (COURT[0], COURT[1]), (COURT[1], COURT[2])): yard(a, c, UP[2] + .6, WHITE, P0=more)
    yard(COURT[-1], tuple(D.at(33.0, 0)), UP[2] + .6, WHITE, P0=[UP[0], UP[1]]); yard(COURT[-1], (9.3, 7.2), ROOF, WHITE); yard((9.3, 7.2), (17.5, -24.6), ROOF, WHITE); yard((11.3, -33.2), (5.1, -35.0), TOP + .9, DARK, P0=NIGHTROW); yard((5.1, -35.0), SW, TOP + .9, DARK, P0=NIGHTROW)
    for x, y, z, l in ((14., -2., ROOF, 3.), (22., -12., ROOF, 2.4), (16., -42., FLAT, 3.2), (-25., 38., UP[4] + .2, 2.6)): b.box(x - l, x + l, y - 2.2, y + 2.2, z - .1, z + 2.7, 'HeroStone', WHITE*.9)


def lay():
    t.dice = np.random.default_rng(383798607); t.STONE = WHITE
    bodies(); white(); shops(); terrace(); night(); nose()


def hull():
    mason.hull.clear(); h_ = mason.hull_prism; f = lambda s, u, o=0.: tuple(s.at(u, o)); I = COURT[-1]; J, K_ = (9.3, 7.2), (17.5, -24.6)
    h_([f(F, EDGE), f(F, F.L), J, K_], FOOT, ROOF); h_([f(F, F.L), f(D, 33.2), I, J], FOOT, ROOF)
    R = [tuple(p) for p in RIM.cut(.6, RIM.L - .2, .2, 3.4)]; h_(R + [(-42.5, 29.3), (-21.9, 29.3), I], FOOT, UP[4] + .4); h_([(-42.5, 29.4), (-42.5, 16.9), (-22.5, 16.2), (-21.9, 29.4)], FOOT, UP[4] + .4)
    h_([tuple(S.at(0, 0))] + CORNER[::3] + [CORNER[-1], f(F, 13.3, .5), f(F, EDGE), K_, (11.3, -33.2)], FOOT, FLAT); h_([K_, (9.8, -26.7), (11.3, -33.2)], FOOT, FLAT); h_([(11.3, -33.2), (5.1, -35.), SW], FOOT, FLAT)
    c = np.array(SE) + (F.d - S.d)*6.9; h_([(c[0] + 6.*cos(k), c[1] + 6.*sin(k)) for k in np.arange(10)*tau/10], FLAT - .2, FLAT + 2.6)
    for s, a, c in ((F, S1[0], S1[1]), (F, S2[0], S2[1]), (D, S3[0] + 1., S3[1]), (D, *S4)): h_([f(s, a, -.1), f(s, a + .7, 1.6), f(s, a + 2.4, 2.1), f(s, c - 2.4, 2.1), f(s, c - .7, 1.6), f(s, c, -.1)], ROW[0] - .9, ROW[13] + .9)
    for s, a, c in ((F, S1[0], S2[1]), (D, .2, S4[1])): h_([f(s, a, -.1), f(s, a + .7, 1.6), f(s, a + 2.4, 2.1), f(s, c - 2.4, 2.1), f(s, c - .7, 1.6), f(s, c, -.1)], FOOT, 12.4)
    h_([f(F, -.4, -.1), f(F, -.4, 5.), f(F, 27., 5.), f(F, 27., -.1)], FOOT, 1.95); h_([f(F, 26.9, -.1), f(F, 26.9, 5.), f(F, 30.5, 5.6), f(F, 53.5, 5.6), f(F, 53.5, -.1)], FOOT, 1.95)
    s0, s1 = RIM.near(np.array((-12., 55.7))), RIM.near(np.array((-31., 54.))); h_([tuple(RIM.at(s, 4.6)) for s in np.linspace(s0, s1, 5)] + [tuple(RIM.at(s1, .1)), tuple(RIM.at(s0, .1))], 9.7, 10.25)


def outline():
    return [SW] + [tuple(p) for p in CORNER[::4]] + [tuple(F.at(GB, 0)), E, tuple(D.at(32.9, 0))] + [tuple(p) for p in RIM.cut(1.5, RIM.L - .1, 0, 5.)] + [WEST[1]] + COURT[:-1] + [(9.3, 7.2), (17.5, -24.6), (9.8, -26.7), (11.3, -33.2), (5.1, -35.)]
