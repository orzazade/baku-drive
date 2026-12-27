"""Tower of flats on a wide glass base, Tabriz street: a dark glass hall under a grey metal belt, a low strip and tall windows over it, a broad sand coloured belt, fourteen floors with round corner loggias, a cream garden wall towards the crossing.
x along Tabriz street to the north-east, y to the back, z up from the pavement at the crossing; the street falls 3 m along the house. The round parts come from kit/highflats.py."""
import numpy as np
from math import pi, sin, cos
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

P = [(-24.4, -11.6), (4.5, -11.6), (25.1, -6.3), (18.8, 15.5), (15.7, 26.4), (-7.4, 16.6), (-28.7, 1.7)]          # way 384858671
UP = [(-24.4, -11.6), (4.5, -11.6), (19.6, -7.72), (10.4, 24.15), (-7.4, 16.6), (-28.7, 1.7)]                      # the upper base ends before a terrace
FLAT = [(-23.4, -10.7), (-1.5, -10.7), (-1.5, 10.6), (-14.6, 10.6), (-27.2, 2.0)]                                   # the tower
GARDEN = [(-32.4, -11.2), (-24.3, -11.2), (-28.9, 2.4), (-33.0, -1.8)]
FOOT, FALL, BELT, SAND, DECK, HIGH, N = -6.6, -3.0, (2.7, 4.35), (10., 11.45), 11.45, 3.1, 14
EAVE = DECK + N*HIGH
t.STONE = lin('bfb096')*.95; t.FRAME = np.array([.60, .60, .585]); S = t.STONE
CREAM, GREY, PANEL, METAL, SHEET, DARK = lin('cbb98d')*.9, lin('8b8b8c')*.8, lin('b9b8b4')*.75, lin('80838a')*.62, lin('b3a27f')*.85, np.array([.035, .036, .038])


def base():
    """Hall, belt, strip, tall windows, sand belt."""
    hall = h.grown(P, [-1.0, -1.0, -.7, -.7, -.05, -.05, -.05])
    for i, s in enumerate(h.sides(hall)):
        L = s.L
        if i < 3:           # one tall hall behind glass, thin posts, doors to the street
            s.box(0, L, -.45, 0., FOOT, FALL + .12, 'HeroPaint', DARK*2); s.box(0, L, -.30, -.2, FALL + .12, BELT[0] + .1, 'Glass', (.022, .024, .026)); n = round(L/1.15); x = np.arange(n + 1)*L/n; s.box(np.maximum(x - .035, 0), np.minimum(x + .035, L), -.24, -.08, FALL + .12, BELT[0] + .1, 'HeroPaint', DARK); s.box(0, L, -.24, -.10, [FALL + .12, -.45, BELT[0] - .3], [FALL + .22, -.37, BELT[0] + .1], 'HeroPaint', DARK)
            q = np.arange(1, round(L/6.9))*6.9
            if len(q): s.box(q - .28, q + .28, -.32, .06, FALL, BELT[0] + .1, 'HeroPaint', GREY)
        else: t.wall(s, 0, L, FOOT, BELT[1] + .1, [((j + .5)*L/round(L/4.6), 2.7, .6, 2.6, None) for j in range(round(L/4.6))] if i > 3 else [], o0=-.45, tone=PANEL, mat='HeroPaint'); [t.window(s, ((j + .5)*L/round(L/4.6), 2.7, .6, 2.6, None), split=(4, 1), o=-.25, tone=DARK*2) for j in range(round(L/4.6)) if i > 3]
    d = Side(*[h.sides(hall)[0].at(u, 0.) for u in (0, h.sides(hall)[0].L)])
    for m in (9.2, 17.3, 24.1): d.box([m - 1.0, m - .03], [m - .94, m + .03], -.09, .0, FALL + .22, -.45, 'HeroPaint', GREY); d.box(m + .94, m + 1.0, -.09, .0, FALL + .22, -.45, 'HeroPaint', GREY); d.box([m - .16, m + .12], [m - .12, m + .16], .0, .06, FALL + 1.0, FALL + 1.9, 'HeroPaint', (.4, .4, .4))
    # the grey belt, round at the far end, with joints and a round lower edge
    edge = h.rounded(P, [.6, 6., 4.6, 0, 0, 0, .5]); b.prism(h.rounded(h.grown(P, -.02), [.6, 6., 4.6, 0, 0, 0, .5]), BELT[0] + .06, BELT[1] - .05, 'HeroPaint', METAL*.8, top=('HeroPaint', lin('8d8a84')*.6), below=True); path = edge[:edge.index((18.8, 15.5)) + 1]
    A = [(.10, BELT[0] + .22), (.02, BELT[0] + .06), (-.6, BELT[0]), (-.6, BELT[1]), (.0, BELT[1]), (.10, BELT[1] - .10)]; b.along([(*p, 0.) for p in path[::-1]], A[::-1], 'HeroMetal', METAL)
    for s in h.sides(path, False):
        if s.L > 2: n = round(s.L/1.2); x = np.arange(1, n)*s.L/n; s.box(x - .012, x + .012, .06, .112, BELT[0] + .24, BELT[1] - .12, 'HeroPaint', METAL*.45); s.box(0, s.L, .06, .110, (BELT[0] + BELT[1])/2, (BELT[0] + BELT[1])/2 + .02, 'HeroPaint', METAL*.45)
    rail(h.rounded(h.grown(P, -.25), [.6, 6., 4.4, 0, 0, 0, .5]), BELT[1])
    # low strip and tall windows between stone posts
    for i, s in enumerate(h.sides(UP)):
        L = s.L; street = i in (0, 1, 5) ; n = max(2, round(L/(2.75 if i == 5 else 3.6))); w = L/n; a = [((j + .5)*w, w - .62, z0, z1, None) for j in range(n) for z0, z1 in (((3.95, 6.75), (7.15, 9.85)) if i == 5 else ((4.75, 5.75), (6.95, 9.85)))]; o = 0. if i != 3 else -.0
        t.wall(s, 0, L, BELT[1] - .06 if i != 5 else 3.4, SAND[0] + .1, a, o0=-.5, tone=PANEL, mat='HeroPaint')
        for k in a: t.window(s, k, split=(4 if w > 3 else 3, 1) if k[3] > 6 and i != 5 else (4, 1) if i != 5 else (3, 2), o=-.32, tone=DARK*1.6, bar=.05)
        x = np.arange(1, n)*w; s.box(x - .2, x + .2, 0., .07, BELT[1] + .02 if i != 5 else 3.72, SAND[0] - .02, 'HeroPaint', PANEL*1.12); s.box(0.01, L - .01, 0., .10, 6.05 if i != 5 else 6.80, 6.62 if i != 5 else 7.10, 'HeroMetal', METAL*1.15)
    # sand belt of ribbed sheet metal
    R = [2.6, 5., 2.2, 0, 0, 1.6]; q = h.rounded(h.grown(UP, [.75, .75, .3, .05, .05, .75]), R); b.prism(q, SAND[0], SAND[1] - .02, 'HeroMetal', SHEET, top=('HeroPaint', lin('8d8a84')*.6), below=True); h.rim(q, SAND[1] - .16, SAND[1] + .02, -.3, .05, 'HeroMetal', SHEET*1.1); h.rim(q, SAND[0] - .03, SAND[0] + .08, -.3, .04, 'HeroMetal', SHEET*.8)
    for i, s in enumerate(h.sides(q)):
        n = max(1, round(s.L/.42)); x = (np.arange(n) + .5)*s.L/n; s.box(x - .03, x + .03, -.01, .022, SAND[0] + .1, SAND[1] - .18, 'HeroMetal', SHEET*.86)
    # what is seen on the narrow street: gas pipes, a small roof of red tiles over a side door
    s = Side(P[5], P[6]); [s.box(u - .05, u + .05, .04, .14, FOOT, SAND[0] - .06, 'HeroPaint', lin('d9a93a')*.8) for u in (6.1, 13.4)]; s.box(.4, s.L - 4., .05, .13, 9.86, 9.95, 'HeroPaint', lin('d9a93a')*.8); u = 17.2; s.box(u - .8, u + .8, .0, .08, -.6, 1.75, 'HeroPaint', DARK*1.5)
    t.moulding(s, u - 1.7, u + 1.7, 2.0, [(0, 0), (1.5, -.55), (1.56, -.47), (0, .12)], tone=lin('8a2f2b')*.8, mat='HeroRoof'); x = u - 1.6 + np.arange(17)*.2; [b.bars(np.array([[*s.at(k, .03), 2.10]]), np.array([[*s.at(k, 1.5), 1.555]]), .06, .05, 'HeroRoof', lin('8a2f2b')*.9) for k in x]


def rail(path, z, high=1.0):
    for a, c in ((z + .12, z + .16), (z + high - .05, z + high)): h.rim(path, a, c, -.02, .02, 'HeroPaint', DARK)
    for s in h.sides(path): n = max(1, round(s.L/.14)); x = np.arange(n)*s.L/n; s.box(x - .009, x + .009, -.009, .009, z, z + high - .03, 'HeroPaint', DARK)


def garden():
    """The cream wall at the crossing and the terrace on it."""
    q = h.rounded(GARDEN, [1.2, 0, 0, 1.4]); b.prism(q, FOOT, 3.62, 'HeroStone', CREAM, top=('HeroStone', lin('9a968c')*.8)); e = q[-9:] + q[:10]; h.rim(e, 3.50, 3.78, -.42, .09, 'HeroStone', CREAM*1.05, close=False); h.rim(e, 2.35, 2.47, -.1, .05, 'HeroStone', CREAM*.95, close=False); h.rim(e, FOOT, .55, -.1, .05, 'HeroStone', CREAM*.82, close=False)
    for a, c in ((3.90, 3.94), (4.74, 4.80)): h.rim(e, a, c, -.19, -.15, 'HeroPaint', DARK, close=False)
    for s in h.sides(e, False): n = max(1, round(s.L/.14)); x = np.arange(n)*s.L/n; s.box(x - .009, x + .009, -.179, -.161, 3.7, 4.76, 'HeroPaint', DARK)
    s = Side(e[-2], e[-1]); s.box(1.0, 2.3, .05, .12, 2.6, 3.3, 'HeroPaint', DARK)


def flats():
    d = [3.9]*5; core, C = h.notch(FLAT, d, 1.55); Z = DECK + np.arange(N)*HIGH; tone = S
    for i, s in enumerate(h.sides(FLAT)):          # the flat part of each side
        L = s.L; q = s.part(3.9, L - 3.9); l = q.L; W = []
        if i in (0, 2, 4) and l > 9: M = [(1.35, 1.25), (l - 1.35, 1.25)]; bal = (l/2, 4.4)
        elif i == 3 and l > 6: M = [(1.2, 1.2), (l/2, 1.5), (l - 1.2, 1.2)]; bal = None
        else: M = [(l/2 - 1.95, 1.05), (l/2 - .52, .78), (l/2 + .52, .78), (l/2 + 1.95, 1.05)] if l > 5 else [(l/2, 1.4)]; bal = None
        if bal: M += [(bal[0] - 1.05, 1.3), (bal[0] + 1.05, .95)]
        for m, w in M:
            for k, z in enumerate(Z): W.append((m, w, z + (.05 if bal and abs(m - bal[0]) < 2 else .85), z + 2.45, None))
        t.wall(q, .006, l - .006, DECK, EAVE, W, o0=-.4, tone=tone)
        for w in W: t.window(q, w, split=(2 if w[1] > .9 else 1, 1), o=-.16, bar=.055); t.sill(q, w, .08, tone=tone*.95) if w[3] - w[2] < 2 else None
        for z in Z[1:]: q.box(0.009, l - .009, 0., .05, z - .30, z - .16, 'HeroStone', tone*1.05)
        if i == 4:          # the light strips up the middle of the side to the crossing
            for u in (l/2 - 1.18, l/2 + 1.18): q.box(u - .17, u + .17, 0., .16, DECK, EAVE + .5, 'HeroStone', S*1.18)
            q.box(l/2 - .09, l/2 + .09, 0., .10, DECK, EAVE - .1, 'HeroStone', S*1.18)
        if bal: h.balcony(q, bal[0], bal[1], 1.25, 1.0, Z, tone, HIGH, t.FRAME, .4)
        for w in W:
            if w[1] > 1 and w[3] - w[2] < 2 and t.dice.random() < .28: h.cooler(q, w[0] + (.0 if t.dice.random() < .5 else .15), w[2] - .78)
    for i, c in C.items():
        A, B, a, I, e = c
        for p, q in ((A, a), (a, I), (I, e), (e, B)):
            s = Side(p, q); L = s.L; W = [(L/2 + .35, 1.5, z + .04, z + 2.35, None) for z in Z] if L > 2.2 else []; t.wall(s, .006 if p is A or p is I and q is not e else -.006 if p is I else .006 if p is e else 0, L - .006 if q is a or q is B else L + .006 if q is I else L, DECK, EAVE, W, o0=-.3, tone=tone*.97); [t.window(s, w, split=(2, 1), o=-.14, bar=.06) for w in W]
        h.loggia(FLAT, i, c, 2.7, Z, HIGH, tone, t.FRAME)
    # the lid over the last floor, a low wall, a house for the lifts
    q = h.rounded(h.grown(FLAT, .42), 2.7); b.prism(q, EAVE - .22, EAVE + .18, 'HeroStone', S*1.05, top=('HeroPaint', lin('8d8a84')*.6), below=True); h.rim(q, EAVE + .02, EAVE + .30, -.3, .12, 'HeroStone', S*1.1); h.rim(h.rounded(h.grown(FLAT, .05), 2.5), EAVE + .16, EAVE + 1.25, -.22, 0., 'HeroStone', S); h.rim(h.rounded(h.grown(FLAT, .05), 2.5), EAVE + 1.22, EAVE + 1.36, -.28, .07, 'HeroStone', S*1.1)
    b.box(-15.5, -7., -4.5, 4.5, EAVE + .15, EAVE + 3.3, 'HeroStone', S*.96); b.box(-15.8, -6.7, -4.8, 4.8, EAVE + 3.3, EAVE + 3.55, 'HeroStone', S*1.05); s = Side((-15.5, -4.5), (-7., -4.5)); [s.box(u - .5, u + .5, .0, .05, EAVE + 1.2, EAVE + 2.6, 'HeroPaint', DARK*2) for u in (1.6, 4.25, 6.9)]
    core = h.grown(core, -.34); b.prism(core, DECK - .05, EAVE - .1, 'HeroPaint', DARK)


def lay(): t.dice = np.random.default_rng(38); base(); garden(); flats(); roofs()


def roofs():
    """Machines on the roof of the base."""
    for x, y in ((6.5, 4.), (6.5, 8.2), (4.2, 13.)): b.box(x - 1.1, x + 1.1, y - .8, y + .8, DECK, DECK + 1.5, 'HeroPaint', lin('a8a8a4')*.8); t.turn((x, y), [(.55, DECK + 1.49), (.55, DECK + 1.62), (0, DECK + 1.62)], 'HeroPaint', DARK, 16)


def hull():
    mason.hull.clear(); mason.hull_prism(h.grown(P, -.2), FOOT, BELT[1]); mason.hull_prism(UP, BELT[1], SAND[1]); mason.hull_prism(GARDEN, FOOT, 4.6); mason.hull_prism(h.rounded(h.grown(FLAT, .3), 2.7, 3), SAND[1], EAVE + 1.3); mason.hull_box(-15.8, -6.7, -4.8, 4.8, EAVE + 1.3, EAVE + 3.5)
