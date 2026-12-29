"""State Maritime Academy, Zərifə Əliyeva street 18: an old house of pale stone, four floors; two floors of round arched windows between small pillars, blocks with deep joints, iron balconies, a smooth upper floor behind the letters DƏNİZ AKADEMİYASI, a stone parapet and a grey metal roof.
x along the front as seen from the street (to the south), y to the back (east), z up from the pavement. Side.u of the front runs from its left corner."""
import numpy as np
import mason, bodies as b, stately as t, highflats as h, classic as c
from faced import Side, lin
import fonttext

O = [(-17.04, -25.79), (20.16, -25.79), (17.94, 25.79), (-20.16, 22.5)]                              # the four corners on the map: front, south, back, north
OUT, FOOT = .25, -3.2                                                                               # the ends and the middle stand out; the walls go down to here
B2, B3, CORN, EAVE, TOP = 5.6, 11.6, 16.95, 20.35, 22.0                                              # belts under floors two and three, main cornice, upper cornice, parapet
W1, W2, W3, W4 = (2.45, 1.3, 4.1), (1.32, 7.05, 10.1), (1.25, 12.8, 15.5), (1.32, 17.72, 19.48)      # width, foot, head on each floor
STONE, PALE, UPPER, BROWN, IRON, WHITE = lin('d8ccb0'), lin('e2d8c1'), lin('d6c7a5'), lin('6a3a26')*.8, np.array([.035, .033, .032]), np.array([.72, .73, .74])
RAIL = lin('8c4a36')*.7
F, S_, K_, N = [Side(O[i], O[(i + 1) % 4]) for i in range(4)]
LF, LN = F.L, N.L
FRONT = [(0, 5.1, OUT, [2.42]), (5.1, 12.25, 0., [6.6, 10.64]), (12.25, 24.4, OUT, [14.67, 18.31, 21.94]), (24.4, 31.7, 0., [26.04, 30.02]), (31.7, LF, OUT, [34.45])]      # from, to, how far out, windows
NORTH = [(0, 5.4, OUT, [2.7]), (5.4, 18.0, 0., [7.6, 11.7, 15.8]), (18.0, 30.4, OUT, [20.1, 24.2, 28.3]), (30.4, 43.0, 0., [32.6, 36.7, 40.8]), (43.0, LN, OUT, [45.8])]


def outline():
    """The house from above with its steps, against the clock."""
    G = h.grown(O, [OUT, 0., 0., OUT]); L = [G[0]]
    for a, e, o, _ in FRONT[:-1]: k = FRONT[[z[0] for z in FRONT].index(e)][2]; L += [tuple(F.at(e, o)), tuple(F.at(e, k))]
    L += [G[1], G[2], G[3]]
    for a, e, o, _ in NORTH[:-1]: k = NORTH[[z[0] for z in NORTH].index(e)][2]; L += [tuple(N.at(e, o)), tuple(N.at(e, k))]
    return L, G


def rail(s, a, e, z, out, high=.95, slab=True):
    """An iron balcony on a stone slab with brackets."""
    if slab:
        s.box(a, e, -.05, out, z - .17, z, 'HeroStone', PALE); n = max(2, round((e - a)/1.9) + 1); u = np.linspace(a + .22, e - .22, n); s.box(u - .13, u + .13, -.05, out*.75, z - .42, z - .165, 'HeroStone', PALE*.97); s.box(u - .12, u + .12, -.05, out*.4, z - .72, z - .415, 'HeroStone', PALE*.95)
    q = out - .06; n = max(2, round((e - a)/.17)); u = np.linspace(a + .05, e - .05, n); s.box(u - .011, u + .011, q - .011, q + .011, z + .06, z + high, 'HeroPaint', IRON, skip=(0, 1)); v = np.linspace(.12, q - .1, max(2, round(q/.17)))
    for x in (a + .05, e - .05): s.box(x - .011, x + .011, v - .011, v + .011, z + .06, z + high, 'HeroPaint', IRON, skip=(0, 1)); s.box(x - .025, x + .025, -.02, q - .025, z + high, z + high + .045, 'HeroPaint', RAIL); s.box(x - .015, x + .015, -.02, q - .015, z + .05, z + .08, 'HeroPaint', IRON)
    s.box(a + .02, e - .02, q - .025, q + .025, z + high, z + high + .047, 'HeroPaint', RAIL); s.box(a + .03, e - .03, q - .015, q + .015, z + .049, z + .081, 'HeroPaint', IRON); u = np.linspace(a + .05, e - .05, max(2, round((e - a)/2.) + 1)); s.box(u - .022, u + .022, q - .022, q + .022, z - .002, z + high, 'HeroPaint', IRON, skip=(0, 1))


def arched(s, q, rich):
    """A round arched window between two small pillars, with a panel under it."""
    m, w, f, e, r = q; a, d = m - w/2, m + w/2; t.window(s, q, split=(2, 2), tone=BROWN, bar=.055, o=-.24); t.surround(s, q, .30, .10, tone=PALE, key=rich); z = e - r
    s.box([a - .36, d + .02], [a - .02, d + .36], .0, .17, z - .20, z + .035, 'HeroStone', PALE*1.02, skip=(4,)); s.box([a - .33, d + .05], [a - .05, d + .33], .0, .13, f + .25, z - .20, 'HeroStone', PALE, skip=(0, 1, 4)); s.box([a - .36, d + .02], [a - .02, d + .36], .0, .17, f - .10, f + .25, 'HeroStone', PALE, skip=(4,))
    s.box(a - .42, d + .42, -.23, .20, f - .22, f - .10, 'HeroStone', PALE, skip=(4,))
    if f > int(f) + .7 or rich is None: s.box(a - .2, d + .2, .0, .07, f - .66, f - .22, 'HeroStone', PALE*.97, skip=(4,))
    if rich:                                                                                       # carved corners over the arch
        for k in (-1, 1): L = [(m + k*(r + .36), z + .30), (m + k*(r + .36), e + .36), (m + k*.34, e + .36), (m + k*(r*.72 + .24), z + r*.72 + .26)]; s.plate(L if k < 0 else L[::-1], .0, .075, 'HeroStone', PALE*.93)


def zone(p, at, L, i, last, doors=(), tall=(), rich=False, first=False):
    """One stretch of a street front: p its own side, at: windows on it, L its length. tall: windows that open to a balcony (floor, number)."""
    a, e = (.45 if first else .004), (L - .45 if last else L - .004); G, H, V, U = [], [], [], []
    for j, m in enumerate(at):
        G.append((m, *doors[j], None) if j < len(doors) and doors[j] else (m, *W1, None)); f = 6.3 if (2, j) in tall else W2[1]; H.append((m, W2[0], f, W2[2], W2[0]/2)); f = 12.25 if (3, j) in tall else W3[1]; V.append((m, W3[0], f, W3[2], W3[0]/2)); U.append((m, *W4, None))
    t.wall(p, a, e, FOOT, B2 + .02, G, tone=STONE*.60); t.wall(p, a, e, B2 + .02, CORN + .02, H + V, tone=STONE*.60); t.wall(p, a, e, CORN + .02, TOP - .02, U, tone=UPPER)
    k = .003; X = lambda Q, g, up: [(m, w + g, f - .3, z + up, (r + g/2) if r else None) for m, w, f, z, r in Q]; n0 = -.05 if last else k
    t.courses(p, k, L - (k if not last else -.0), .02, B2, h=.47, o=.055, gap=.035, holes=[(m, w + .42, f - .02, z + .22, r) for m, w, f, z, r in G], tone=STONE, back=False); t.courses(p, k, L - k, B2 + .5, B3, h=.42, o=.055, gap=.035, holes=X(H, .64, .30), tone=STONE); t.courses(p, k, L - k, B3 + .5, CORN - .02, h=.42, o=.055, gap=.035, holes=X(V, .64, .30), tone=STONE)
    for m, w, f, z, r in G:
        if f > .5: t.window(p, (m, w, f, z, r), split=(3, 2), tone=BROWN, bar=.07, o=-.24); p.box(m - w/2 - .2, m + w/2 + .2, -.05, .14, f - .15, f - .004, 'HeroStone', PALE, skip=(4,)); p.box([m - w/2 - .2, m + w/2], [m - w/2, m + w/2 + .2], .0, .07, f, z, 'HeroStone', PALE, skip=(4,)); p.box(m - w/2 - .2, m + w/2 + .2, .0, .075, z, z + .22, 'HeroStone', PALE, skip=(4,))
        else:
            t.window(p, (m, w, f + .02, z, r), split=(4 if w > 2 else 2, 3), tone=BROWN, bar=.09, o=-.26); p.box(m - w/2 - .3, m + w/2 + .3, -.3, .45, FOOT, .045, 'HeroStep', (.42, .41, .39))
            if w < 2: c.frame(p, (m, w, f, z, r), .34, .14, head='gable', gable=.55, tone=PALE)
            else: c.frame(p, (m, w, f, z, r), .22, .08, tone=PALE)
    for Q in (H, V): [arched(p, q, rich) for q in Q]
    for q in U: t.window(p, q, split=(2, 1), tone=BROWN, bar=.06, o=-.22); c.frame(p, q, .17, .06, tone=PALE); m, w, f, z, _ = q; p.box(m - w/2 - .22, m + w/2 + .22, -.05, .11, f - .13, f - .004, 'HeroStone', PALE, skip=(4,))
    u = [.45 - .2, L - .25] if L < 6 or rich else []                                                    # quoins of the upper floor
    for v in u: z = np.arange(CORN + .7, EAVE - .35, .52); p.box(v - .24, v + .24, .0, .05, z, z + .46, 'HeroStone', UPPER*1.03, skip=(4,))


def pipes(s, U):
    for u in U:
        for z0, z1 in ((.35, B2 - .02), (B2 + .5, B3 - .02), (B3 + .5, CORN - .02), (CORN + .66, EAVE)): t.turn(s.at(u, .13), [(.068, z0), (.068, z1)], 'HeroPaint', WHITE*.85, 8)
        t.turn(s.at(u, .15), [(0, EAVE - .38), (.10, EAVE - .38), (.16, EAVE - .06), (0, EAVE - .06)], 'HeroPaint', WHITE*.85, 8)


def street(s, Z, name):
    """A street front with its five stretches."""
    P = []; g = outline()[1][0]
    for i, (a, e, o, at) in enumerate(Z):
        p0 = s.at(a, o); p1 = s.at(e, o); f = name == 'front'
        if f and i == 0: p0 = np.array(g)
        if not f and i == 4: p1 = np.array(g)
        p = Side(tuple(p0), tuple(p1)); d = float((np.array(p0) - s.a)@s.d); at = [m - d for m in at]; mid = i == 2; end = i in (0, 4)
        doors = [(2.2, .0, 3.9), (1.5, .0, 3.35), None] if mid and f else [None, (2.2, .0, 3.9), None] if mid else []
        tall = {(2, j) for j in range(3)} if mid else {(2, 0), (3, 0)} if end else set()
        if mid: tall |= {(3, 2), (3, 0)}
        zone(p, at, p.L, i, not f and i == 4, doors, tall, rich=mid or end)
        if mid: rail(p, at[0] - 1.35, at[2] + 1.35, B2 + .62, 1.15); rail(p, at[2] - 1.6, at[2] + 1.6, B3 + .62, 1.1); rail(p, at[0] - .95, at[0] + .95, B3 + .62, .55)
        if end:
            m = at[0]; big = (i == 4) == f; w = 2.05 if big else .85; [rail(p, m - w, m + w, z + .62, 1.1 if big else .5) for z in (B2, B3)]
            if big: x = [m - 2.28, m - 1.62, m + 1.62, m + 2.28]; [t.column(p, u, .22, z + .55, y - .02, .20, tone=PALE, n=12, plinth=True) for u in x for z, y in ((B2, B3), (B3, CORN))]
            else: [c.pillar(p, u, z + .52, y - .02, w=.42, o=.13, tone=PALE, foot=.35, head=.55, lines=False) for u in (m - 2.0, m - 1.36, m + 1.36, m + 2.0) for z, y in ((B2, B3), (B3, CORN))]
        if i in (1, 3):
            for x, y in list(zip(at, at[1:]))[:1]: m = (x + y)/2; q = (m, .62, 7.35, 9.2, None); p.box(m - .31, m + .31, .0, .075, 7.35, 9.2, 'HeroStone', PALE*.72, skip=(4,)); c.frame(p, q, .16, .16, head='gable', gable=.34, tone=PALE); p.box(m - .55, m + .55, .0, .2, 7.12, 7.345, 'HeroStone', PALE, skip=(4,)); p.box(m - .10, m + .10, .06, .28, 8.1, 8.5, 'HeroMetal', (.12, .11, .10))
            for u in [(x + y)/2 for x, y in zip(at, at[1:])]: p.box(u - .5, u + .5, .0, .09, 12.9, 13.0, 'HeroStone', PALE, skip=(4,))
        P.append((p, at))
    pipes(s, [Z[1][0] + .16, Z[1][1] - .16, Z[3][0] + .16, Z[3][1] - .16]); return P


def plain(s, at, first):
    """The two sides away from the streets: the same floors, smooth."""
    H = [(m, *q, None) for m in at for q in ((1.3, 1.5, 3.9), (1.3, 7.05, 9.9), (1.25, 12.8, 15.3), W4)]; t.wall(s, .45, s.L - (.004 if first else .45), FOOT, TOP - .02, H, tone=UPPER*.97)
    for q in H: t.window(s, q, split=(2, 2), tone=BROWN, bar=.06); c.frame(s, q, .14, .05, tone=PALE); m, w, f, *_ = q; s.box(m - w/2 - .18, m + w/2 + .18, -.05, .1, f - .13, f - .004, 'HeroStone', PALE, skip=(4,))


def lay():
    t.dice = np.random.default_rng(18); t.STONE = STONE; t.FRAME = BROWN; h.plain_panes(((.030, .034, .038), (.045, .050, .054), (.024, .026, .030)))
    L, G = outline(); front = street(F, FRONT, 'front'); street(N, NORTH, 'north'); plain(S_, list(np.linspace(3., S_.L - 3., 12)), True); plain(K_, list(np.linspace(3., K_.L - 3., 9)), False)
    for z, prof, high, deep in ((B2 + .005, c.BELT, 1., 1.), (B3 + .005, c.BELT, 1., 1.), (CORN + .005, c.EDGE, .6, .9), (EAVE + .005, c.BELT, .8, 1.3), (TOP - .195, [(0, 0), (.12, .02), (.12, .18), (0, .2)], 1., 1.)): q = L + [L[0]]; m = tuple((np.array(L[0]) + np.array(L[1]))/2); t.ledge([m] + L[1:] + [L[0], m], z, prof, deep=deep, high=high, tone=PALE)
    for s, Z in ((F, FRONT), (N, NORTH)):                                                            # posts of the parapet
        U = [z[0] for z in Z] + [z[1] for z in Z]; O_ = [z[2] for z in Z]*2; [s.box(u + (.02 if j < 5 else -.92), u + (.92 if j < 5 else -.02), o - .2, o + .085, EAVE + .42, TOP - .2, 'HeroStone', PALE, skip=(4,)) for j, (u, o) in enumerate(zip(U, O_))]
    i = h.grown(O, -.43); b.prism(i, EAVE + .3, EAVE + .5, 'HeroRoof', (.40, .41, .42)); t.steep(h.grown(O, -.8), EAVE + .52, 23.7, 9.5, tone=(.47, .48, .49))
    for u in (12.6, 26.5): p = F.at(u, -4.6); b.box(p[0] - .9, p[0] + .9, p[1] - .2, p[1] + 2.2, 21.2, 22.95, 'HeroPaint', WHITE*.8); b.box(p[0] - .7, p[0] + .7, p[1] - .23, p[1] - .19, 22.1, 22.8, 'Glazing', (.03, .035, .04))
    for u, k in ((30.5, 6.), (8.5, 14.), (29., 30.)): p = F.at(u, -k); b.box(p[0] - .45, p[0] + .45, p[1] - .45, p[1] + .45, 21.5, 24.6, 'HeroStone', UPPER)
    p, at = front[2]; fonttext.write('DƏNİZ AKADEMİYASI', (*p.at(5.55, .72), CORN - .16), (*p.d, 0.), .83, WHITE, out=.06, most=10.8)
    for u in (12.95, 16.75, 19.9): F.box(u - .27, u + .27, .28, .34, 1.45, 2.1, 'HeroPaint', IRON, skip=(4,))
    for (q, at), x, z in ((front[2], -.75, 12.24), (front[2], 1.15, 6.24), (front[2], 4.7, 6.24), (front[4], 1.2, 12.24)): h.cooler(q.part(0, q.L, .2), at[-1 if z > 12 else 0] + x, z)
def hull():
    mason.hull.clear(); G = h.grown(O, OUT); mason.hull_prism(G, FOOT, TOP); mason.hull_prism(h.grown(O, -5.), TOP - .5, 23.7)
    for z in (B2, B3): p = F.part(13., 23.6, OUT); mason.hull_prism([tuple(p.at(0, -.1)), tuple(p.at(0, 1.15)), tuple(p.at(p.L, 1.15)), tuple(p.at(p.L, -.1))], z, z + 1.6)
