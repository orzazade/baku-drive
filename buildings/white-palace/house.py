"""White palace of flats round a courtyard, Izmir street: a high open ground floor under a terrace with balusters, round bays with golden panels, wide bays of three windows between grooved piers, big arches and curved gables on top.
x along Izmir street (to the north), y to the back (west), z up from the pavement. Parts from kit/highflats.py and kit/stately.py; capitals from kit/carve.py."""
import numpy as np
from math import pi, sin, cos, asin
from contextlib import contextmanager
import mason, carve, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, D, YARD = 34.2, 34.85, (-20.5, 19.6, -19.0, 17.8)              # half the front, half the depth, the courtyard; way 1068315063
P = [(-W, -D), (W, -D), (W, D), (-W, D)]
FOOT, TER, F0, HIGH, PAIR = -3.2, 8.0, 8.2, 3.3, 6.6              # floors: F0 + k*HIGH, k = 0 .. 7
F = [F0 + k*HIGH for k in range(9)]; EAVE = 35.4
t.STONE = lin('e2d8c4')*.84; t.FRAME = np.array([.70, .70, .69]); S = t.STONE; CREAM, WHITE, IRON, GOLD, TURQ, DARK = lin('ddd0b4')*.84, lin('ece8df')*.84, np.array([.52, .52, .51]), np.array([.36, .25, .085]), np.array([.13, .27, .30]), np.array([.03, .03, .032])
BIG = [(0, 0), (.10, .02), (.10, .16), (.24, .24), (.24, .38), (.40, .46), (.40, .60), (.58, .68), (.58, .84), (0, .92)]; LINE = [(0, 0), (.10, .02), (.10, .12), (.22, .18), (.22, .30), (0, .36)]
RIN, SAG = 3.1, 1.9; RR = (RIN**2 + SAG**2)/(2*SAG); HALF = asin(RIN/RR); BAYW = [(.5, 0), (.5, 0), (.85, 1), (.45, 0), (.45, 0), (2.15, 2), (.45, 0), (.45, 0), (.85, 1), (.5, 0), (.5, 0)]


@contextmanager
def on(s, o=0.):
    """kit/carve.py lays its parts on this side: u along, d outwards."""
    mason.here.append((np.array([*(s.a + s.n*o), 0.]), np.array([*s.d, 0.]), np.array([*s.n, 0.])))
    try: yield
    finally: mason.here.pop()


def places(L): w = (L - 5*PAIR)/4; return [(k*(PAIR + w) + PAIR/2) for k in range(5)], [(k*(PAIR + w) + PAIR + w/2) for k in range(4)], w


def rail(s, a, c, o, z, bow=0.):
    """A balcony of white stone with a rail of iron, straight or bent outwards."""
    n = 9 if bow else 2; x = np.linspace(a, c, n); f = lambda u, e: e + bow*(1 - ((2*u - a - c)/(c - a))**2); top = [tuple(s.at(u, f(u, o))) for u in x]; b.prism([tuple(s.at(a, 0.))] + top + [tuple(s.at(c, 0.))], z - .20, z - .004, 'HeroStone', WHITE, below=True)
    g = [tuple(s.at(a + .05, .01))] + [tuple(s.at(min(max(u, a + .05), c - .05), f(u, o) - .06)) for u in x] + [tuple(s.at(c - .05, .01))]
    for z0, z1 in ((z + .06, z + .11), (z + .74, z + .78), (z + .95, z + 1.0)): h.rim(g, z0, z1, -.02, .02, 'HeroPaint', IRON, close=False)
    for q in h.sides(g, False):
        k = max(1, round(q.L/.17)); u = (np.arange(k) + .5)*q.L/k; q.box(u - .011, u + .011, -.011, .011, z - .01, z + .97, 'HeroPaint', IRON)
        if q.L > .6: k = max(1, round(q.L/.5)); [q.disc(v, z + .42, .13, -.012, .012, 'HeroPaint', IRON, 8, .20) for v in (np.arange(k) + .5)*q.L/k]


def frame(s, q, o=.07, w=.14): t.window(s, q, split=(3, 1) if q[1] > 2. else (2, 1), o=-.24, bar=.06); t.surround(s, q, w, o, tone=WHITE, key=False)


def pairs(s, m, bay, cut=0.):
    """A column of two windows a floor; arched ones on top under an oval light and a curved gable."""
    a, c = m - PAIR/2, m + PAIR/2; H = []
    for k in range(3 if bay else 0, 8):
        z = F[k]
        for e in (-1.12, 1.12): H.append((m + e, 1.55, z + .32, z + 2.62, None) if k not in (1, 7) else (m + e, 1.35, z + .25, z + 2.7, .675))
    t.wall(s, max(a, cut), min(c, s.L - cut), F0, EAVE, H, o0=-.5, tone=CREAM if not bay else S); [frame(s, q, .07, .13) for q in H]
    for k in (2, 3, 4, 5) if not bay else (3, 4, 5): rail(s, m - 2.25, m + 2.25, .62, F[k] + .10)
    if not bay: rail(s, m - 2.35, m + 2.35, .45, F[1] + .10, .55)
    s.box(m - 2.5, m + 2.5, 0., .26, F[6] - .16, F[6] + .06, 'HeroStone', WHITE); s.box(m - 2.4, m + 2.4, 0., .16, F[7] - .10, F[7] + .10, 'HeroStone', WHITE)
    for e in (-2.24, 0., 2.24): t.column(s, m + e, .12, F[7] + .11, F[7] + 2.05, .13, tone=WHITE, n=12)
    for g in (-1, 1):
        for k in range(5): z = F[6] + .5 + k*1.12; s.plate([(m + g*2.85, z - .42), (m + g*2.85 + .23, z), (m + g*2.85, z + .42), (m + g*2.85 - .23, z)], .0, .05, 'HeroPaint', TURQ*(.9 + .3*(k % 2)))
        s.box(m + g*2.85 - .30, m + g*2.85 + .30, 0., .025, F[6] + .02, F[6] + 5.6, 'HeroStone', WHITE)
    s.disc(m, 35.05, .86, 0., .12, 'HeroStone', WHITE, 24, .55); s.disc(m, 35.05, .66, .05, .125, 'Glazing', (.07, .085, .095), 24, .38)          # the oval light
    x = np.linspace(-1, 1, 17); top = [(m - 3.2, EAVE - .02)] + [(m - 3.2, EAVE + .75)] + [(m + 2.4*v, EAVE + .75 + 1.55*(cos(v*pi) + 1)/2) for v in x] + [(m + 3.2, EAVE + .75), (m + 3.2, EAVE - .02)]; s.plate(top[::-1], -.45, .10, 'HeroStone', S)
    for j in range(len(top) - 3): p, q = np.array(top[j + 1]) - (.05*(j == 0), 0), np.array(top[j + 2]) + (.05*(j == len(top) - 4), 0); s.plate([tuple(p + (0, -.17)), tuple(q + (0, -.17)), tuple(q + (0, .06)), tuple(p + (0, .06))], -.50, .26 + .0012*(j % 2), 'HeroStone', WHITE)
    for g in (-1, 1): s.box(m + g*2.95 - .28, m + g*2.95 + .28, -.40, .20, EAVE + .8, EAVE + 1.35 - .01*cut, 'HeroStone', WHITE); t.turn(tuple(s.at(m + g*2.95, -.10)), [(.0, EAVE + 1.34), (.12, EAVE + 1.35), (.12, EAVE + 1.45), (.26, EAVE + 1.68), (.20, EAVE + 1.92), (.0, EAVE + 2.02)], 'HeroStone', WHITE, 12)
    s.disc(m, EAVE + 1.35, .34, .09, .22, 'HeroStone', WHITE, 16)


def arcpath(s, m, e=0., n=None):
    """The round front of a bay, from its left to its right end, e further out."""
    k = sum(w for w, _ in BAYW); a = (np.cumsum([0] + [w for w, _ in BAYW])/k if n is None else np.linspace(0, 1, n + 1))*2*HALF - HALF; return [tuple(s.at(m + (RR + e)*sin(v), SAG - RR + (RR + e)*cos(v))) for v in a]


def roundbay(s, m):
    """Three floors of a round bay: narrow and wide windows over each other, golden panels between them."""
    p = arcpath(s, m); top = F[3] + .12
    for q, (w, kind) in zip(h.sides(p, False), BAYW):
        L = q.L; v = L - (.10 if kind == 1 else .20); H = [(L/2, v, F[k] + .30, F[k] + 2.45, None) for k in range(3)] if kind else []; t.wall(q, 0, L, F0 - .02, top, H, o0=-.35, tone=CREAM); [t.window(q, k_, split=(2 if kind == 2 else 1, 1), o=-.16, bar=.06) for k_ in H]
        if kind:
            for k in (0, 1): z0, z1 = F[k] + 2.56, F[k + 1] + .20; q.box(L/2 - v/2, L/2 + v/2, 0., .035, z0, z1, 'HeroMetal', GOLD*.8); i, j = np.meshgrid(np.arange(round(v/.21)), np.arange(4)); i, j = i.ravel(), j.ravel(); n = round(v/.21); d = v/n; e = (z1 - z0)/4; o = t.dice.random(len(i)); [q.box(L/2 - v/2 + i[r]*d + .012, L/2 - v/2 + (i[r] + 1)*d - .012, .03, .042 + .012*o[r], z0 + j[r]*e + .012, z0 + (j[r] + 1)*e - .012, 'HeroMetal', GOLD*(.75 + .7*o[r])) for r in range(len(i))]
            q.box(L/2 - v/2 - .04, L/2 + v/2 + .04, 0., .09, [F[k] + .20 for k in range(3)], [F[k] + .29 for k in range(3)], 'HeroStone', WHITE)
    b.prism([tuple(s.at(m - RIN + .02, -.3))] + arcpath(s, m, -.36)[1:-1] + [tuple(s.at(m + RIN - .02, -.3))], F0 - .1, top - .05, 'HeroPaint', DARK); g = arcpath(s, m, 0., 14); g = [tuple(np.array(g[0]) - s.n*.2)] + g + [tuple(np.array(g[-1]) - s.n*.2)]
    t.ledge(g, top - .25, BIG, 1.05, 1.25, tone=WHITE); b.prism([tuple(s.at(m - RIN - .5, -.02))] + arcpath(s, m, .52, 14) + [tuple(s.at(m + RIN + .5, -.02))], top + .7, top + .93, 'HeroStone', WHITE, below=True)


def threes(s, m, w):
    """A wide bay: three windows a floor between piers, an open balcony on top of them, a frieze and a big arch over it."""
    a, c = m - w/2, m + w/2; pw = 1.12; X = ((0., 2.35), (-2.42, 1.15), (2.42, 1.15)); H = [(m + e, v, F[k] + (.30 if k != 2 else .75), F[k] + 2.62, None) for k in range(5) for e, v in X]; low = [q for q in H if q[2] < F[5]]
    t.wall(s, a, c, F0, F[5], low, o0=-.5, tone=CREAM); [frame(s, q, .06, .11) for q in low]
    for k in (1, 3, 4):
        for e, v in X: rail(s, m + e - v/2 - .2, m + e + v/2 + .2, .50, F[k] + .08, .10 if k == 1 else 0.)
    for g in (-1, 1):          # piers: smooth with a head of leaves, a short grooved piece, grooved stone above
        u = m + g*(w/2 - pw/2); s.box(u - pw/2 + .06, u + pw/2 - .06, 0., .16, F0, F[2] - 1.5, 'HeroStone', S)
        with on(s): carve.capital([u - .25, u + .25], [.22, .22], F[2] - 1.50, F[2] - .62, .22, square=.23, nt=28, nz=10, neck=False)
        for z in (F[2] - .52, F[3] - .52): t.moulding(s, u - pw/2 - .16, u + pw/2 + .16, z, BIG, 1.25, 1.12, tone=WHITE); s.box(u - pw/2 - .02, u + pw/2 + .02, 0., .24, z - .12, z + .02, 'HeroStone', WHITE)
        s.box(u - pw/2 + .05, u + pw/2 - .05, 0., .15, F[2] + .50, F[3] - .60, 'HeroStone', WHITE); x = u + np.array([-.33, -.165, 0., .165, .33]); s.box(x - .045, x + .045, .14, .20, F[2] + .75, F[3] - .85, 'HeroStone', WHITE)
        t.courses(s, u - pw/2 + .01, u + pw/2 - .01, F[3] + .52, F[6] - .72, .42, .16, .04, (), S)
        v = m + g*(w/2 + .08); t.turn(tuple(s.at(v, .06)), [(0., F[3] + .49), (.20, F[3] + .5), (.27, F[3] + .55), (.27, F[3] + .75), (.20, F[3] + .82), (.18, F[6] - 1.1), (.26, F[6] - 1.0), (.26, F[6] - .73), (0., F[6] - .73)], 'HeroStone', WHITE, 14)
        e = m + g*1.5          # brackets with a point between the windows
        s.box(e - .17, e + .17, 0., .34, F[3] + .04, F[3] + .62, 'HeroStone', WHITE); s.box(e - .23, e + .23, 0., .42, F[3] + .62, F[3] + .76, 'HeroStone', WHITE); t.turn(tuple(s.at(e, .17)), [(.15, F[3] + .75), (.10, F[3] + .9), (.13, F[3] + 1.05), (.04, F[3] + 1.5), (.0, F[3] + 1.62)], 'HeroStone', WHITE, 10)
        t.turn(tuple(s.at(e, .10)), [(.13, F[5] + .10), (.13, F[5] + 1.05), (.20, F[5] + 1.08), (.20, F[5] + 1.18), (.09, F[5] + 1.24), (.27, F[5] + 1.42), (.29, F[5] + 1.58), (.20, F[5] + 1.78), (.0, F[5] + 1.86)], 'HeroStone', WHITE, 12)
    t.moulding(s, a + pw + .14, c - pw - .14, F[2] - .52, BIG, .8, 1.0, tone=WHITE)
    # open balcony of the sixth row
    v = w - 2*pw - .1; q = (m, v, F[5] + .06, F[5] + 2.55, None); t.wall(s, a, c, F[5], F[6], [q], o0=-.5, tone=S); h.recess(s, m, v, q[2], q[3], 1.5, CREAM, t.FRAME, [(v*.2, 1.2, .05, 2.2), (v*.5, 2.2, .05, 2.2), (v*.8, 1.2, .05, 2.2)], mat='HeroStone', o0=-.5, wall=.498); rail(s, m - v/2 + .02, m + v/2 - .02, .30, F[5] + .10)
    # the frieze
    s.box(a - .10, c + .10, 0., .34, F[6] - .66, F[6] - .02, 'HeroStone', S); s.box(a - .16, c + .16, 0., .46, F[6] - .04, F[6] + .14, 'HeroStone', WHITE); s.box(a - .14, c + .14, 0., .42, F[6] - .74, F[6] - .62, 'HeroStone', WHITE); n = round(w/.52)
    for i in range(n): x = a + (i + .5)*w/n; s.plate([(x, F[6] - .56), (x + .19, F[6] - .33), (x, F[6] - .10), (x - .19, F[6] - .33)], .33, .40, 'HeroStone', WHITE)
    # the big arch
    r = 1.75; v = 5.3; q = (m, v, F[6] + .22, F[6] + 5.05, r); p = [(m - v/2, q[3] - r)] + [(m + v/2*cos(g), q[3] - r + r*sin(g)) for g in np.linspace(pi, 0, 15)] + [(m + v/2, q[3] - r)]
    s.box([a, m + v/2], [m - v/2, c], -.5, 0., F[6], EAVE, 'HeroStone', S); s.box(m - v/2, m + v/2, -.5, 0., F[6], q[2], 'HeroStone', S)
    for (x0, z0), (x1, z1) in zip(p[1:-2], p[2:-1]): s.plate([(x0, z0), (x1, z1), (x1, EAVE), (x0, EAVE)], -.5, 0., 'HeroStone', S)
    o = [(m + (v/2 + .30)*cos(g), q[3] - r + (r + .30)*sin(g)) for g in np.linspace(pi, 0, 15)]; i = p[1:-1]; s.plate(o + i[::-1], 0., .14, 'HeroStone', WHITE); s.box([m - v/2 - .30, m + v/2], [m - v/2, m + v/2 + .30], 0., .137, q[2], q[3] - r, 'HeroStone', WHITE)
    k = s.part(m - v/2, m + v/2, -2.0); K = [(v/2 + e, y, z + .1, z + 2.35, None) for z in (F[6] + .2, F[7] - .1) for e, y in ((-1.5, 1.2), (0., 1.5), (1.5, 1.2))]; t.wall(k, .004, v - .004, F[6] + .1, EAVE - .1, K, o0=-.2, tone=CREAM); [t.window(k, y, split=(2, 1), o=-.08) for y in K]
    s.box([m - v/2 - .2, m + v/2], [m - v/2, m + v/2 + .2], -2.1, -.5, F[6] + .1, EAVE - .1, 'HeroStone', CREAM); s.box(m - v/2, m + v/2, -2.02, -.498, [F[6] + .02, q[3] + .02], [q[2], q[3] + .3], 'HeroStone', CREAM*.9); s.box(m - v/2 + .02, m + v/2 - .02, -1.99, -.32, F[7] - .34, F[7] - .12, 'HeroStone', WHITE); s.box(m - 1.75, m + 1.75, -.40, .42, F[7] - .36, F[7] - .10, 'HeroStone', WHITE); s.box(m - 1.70, m + 1.70, .22, .36, F[7] - .11, F[7] + .62, 'HeroStone', S); s.box(m - 1.76, m + 1.76, .18, .42, F[7] + .62, F[7] + .74, 'HeroStone', WHITE)
    s.box([m - 1.70, m + 1.56], [m - 1.56, m + 1.70], -.38, .225, F[7] - .11, F[7] + .616, 'HeroStone', S)
    rail(s, m - v/2 + .02, m + v/2 - .02, .20, F[6] + .24)


def ground(s, Mp, Mt, w, front):
    """The high hall behind white pillars, the terrace over it."""
    L = s.L; H = [(m, 4.6, .15, 6.7, None) for m in Mp] + [(m + e, v, .15, 6.7, None) for m in Mt for e, v in ((0., 2.7), (-2.62, 1.6), (2.62, 1.6))]; H.sort(); t.wall(s, .5*front, L - .5*front, FOOT, F0, H, o0=-.5, tone=S)
    for j, (m, v, f, u, _) in enumerate(H):
        n = max(2, round(v/1.2)); x = np.linspace(m - v/2, m + v/2, n + 1); s.box(m - v/2, m + v/2, -.42, -.36, f, u, 'Glass', (.045, .056, .060)); s.box(np.maximum(x - .035, m - v/2), np.minimum(x + .035, m + v/2), -.41, -.28, f, u, 'HeroPaint', WHITE*.8); s.box(m - v/2, m + v/2, -.41, -.284, [f, 2.7, 4.7, u - .08], [f + .08, 2.78, 4.78, u], 'HeroPaint', WHITE*.8)
        s.box(m - v/2 - .1, m + v/2 + .1, -.3, .30, FOOT, .145, 'HeroStep', S*.7)
    for m in Mp[::2]: s.box([m - .15, m + .11], [m - .11, m + .15], -.29, -.2, .95, 2.1, 'HeroMetal', (.5, .46, .36)); s.box([m - 1.15, m + 1.08], [m - 1.08, m + 1.15], -.40, -.27, .15, 2.72, 'HeroPaint', WHITE*.8)
    for m in Mt:
        for g in (-1, 1): u = m + g*(w/2 - .1); s.box(u - .52, u + .52, 0., .34, FOOT, .9, 'HeroStone', S*.92); s.box(u - .42, u + .42, 0., .24, .9, 6.55, 'HeroStone', WHITE); s.box(u - .5, u + .5, 0., .32, 6.55, 6.9, 'HeroStone', WHITE)
    s.box(-.0, L, 0., 1.98, TER - .62, TER - .02, 'HeroStone', S); o = 2.0; ends = [Mp[0], Mp[2], Mp[4]]; path = [tuple(s.at(-o, o))]
    for m in ends: path += [tuple(s.at(m - RIN - .55, o))] + [tuple(s.at(m + (RR + o - .55)*sin(v), SAG - RR + (RR + o - .55)*cos(v))) for v in np.linspace(-.72, .72, 9)] + [tuple(s.at(m + RIN + .55, o))]; b.prism([tuple(s.at(m - RIN - .55, .02))] + path[-11:] + [tuple(s.at(m + RIN + .55, .02))], TER - .60 + .004*front, TER - .008 - .004*front, 'HeroStone', S, below=True)
    path.append(tuple(s.at(L + o, o))); t.ledge(path, TER - .80, BIG, .8, .95, tone=WHITE); cut = [-o + .3]
    for m in ends: cut += [m - RIN - .75, m + RIN + .75]
    cut.append(L + o - .3); s.box(L - .02, L + o - .003, .0, 1.975, TER - .612, TER - .03, 'HeroStone', S)          # the corner of the terrace
    for i in range(0, 8, 2):
        a, c = cut[i], cut[i + 1]
        if c - a > 1.: k = max(1, round((c - a)/4.4)); y = np.linspace(a, c, k + 1); [t.balusters(s, y[j] + .22, y[j + 1] - .22, TER + .02, TER + 1.0, o - .32, o - .06, WHITE, .27) for j in range(k)]; s.box(y - .22, y + .22, o - .42, o + .02, TER - .03, TER + 1.08 - .006*front, 'HeroStone', WHITE)
    for m in ends: q = path[1:-1][ends.index(m)*11:ends.index(m)*11 + 11]; h.rim(q, TER - .03, TER + .98, -.26, -.08, 'HeroStone', S, close=False); h.rim(q, TER + .95, TER + 1.09, -.32, .0, 'HeroStone', WHITE, close=False)


def face(s, front):
    """One of the rich sides."""
    Mp, Mt, w = places(s.L); [pairs(s, m, i in (0, 2, 4), .5*front) for i, m in enumerate(Mp)]; [threes(s, m, w) for m in Mt]; [roundbay(s, Mp[i]) for i in (0, 2, 4)]; ground(s, Mp, Mt, w, front)
    for m in Mt: t.moulding(s, m - w/2 + .03, m + w/2 - .03, EAVE - .95, BIG, .9, 1.0, tone=WHITE); s.box(m - w/2 - .13, m + w/2 + .13, -.42, -.04, EAVE - .02, EAVE + .72, 'HeroStone', S); s.box(m - w/2 - .115, m + w/2 + .115, -.47, .03, EAVE + .70, EAVE + .84, 'HeroStone', WHITE)


def plain(s, z0=FOOT, top=EAVE, trim=.5, n=None, dz=0.):
    """The rear and the courtyard: windows in rows."""
    L = s.L; n = n or round(L/3.7); H = [((j + .5)*L/n, 1.5, z, z + 2.0, None) for j in range(n) for z in [1.4, 5.0] + [f + .6 for f in F[:8]]]; t.wall(s, trim, L - trim, z0, top, H, o0=-.5, tone=CREAM); [(t.window(s, q, split=(2, 1), o=-.2), t.sill(s, q, .12, tone=WHITE)) for q in H]
    for z in (F0 - .3, F[3] - .1, F[6] - .1): s.box(.01, L - .01, 0., .14, z + dz, z + .24 + dz, 'HeroStone', WHITE)


def lay():
    t.dice = np.random.default_rng(68); mason.TRIM[:] = WHITE; h.plain_panes(((.090, .125, .145), (.068, .092, .108), (.125, .165, .185))); E = h.sides(P); face(E[0], 0); face(E[1], 1); plain(E[2], trim=0.); face(E[3], 1)
    x0, x1, y0, y1 = YARD; yard = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; [plain(s, top=EAVE - .003, trim=0., dz=.004*(i % 2)) for i, s in enumerate(h.sides(yard))]
    e = .52; g = 2.2; ROOF = lin('9a968e')*.6
    for i, (a, c, u, v) in enumerate(((-W, W, -D, y0), (-W, W, y1, D), (-W, x0, y0, y1), (x1, W, y0, y1))):          # dark inside and the roof
        long = i < 2; k = [a + g, c - g, u + g if i == 0 else u + e, v - e if i == 0 else v - g] if long else [a + (g if i == 2 else e), c - (e if i == 2 else g), u - e - .1, v + e + .1]; b.box(k[0], k[1], k[2], k[3], FOOT, EAVE - .15 - .01*long, 'HeroPaint', DARK)
        k = [a + .3, c - .3, u + .3, v - .3] if long else [a + .3, c - .3, u - .3, v + .3]; b.box(k[0], k[1], k[2], k[3], EAVE - .14, EAVE + .12 - .006*long, 'HeroPaint', ROOF)
    s = E[2]; s.box(0, s.L, -.42, -.02, EAVE - .02, EAVE + .72, 'HeroStone', S); s.box(-.1, s.L + .1, -.47, .05, EAVE + .70, EAVE + .836, 'HeroStone', WHITE); t.moulding(s, .02, s.L - .02, EAVE - .95, BIG, .9, 1.0, tone=WHITE)
    for q in h.sides(yard): q.box(.0, q.L, -.40, -.01, EAVE + .10, EAVE + .62, 'HeroStone', S)
    for x, y in ((-27., -27.), (27., -27.), (-27., 27.), (27., 27.), (0., -27.)): b.box(x - 2.6, x + 2.6, y - 2., y + 2., EAVE + .05, EAVE + 2.6, 'HeroStone', CREAM); b.box(x - 2.8, x + 2.8, y - 2.2, y + 2.2, EAVE + 2.6, EAVE + 2.8, 'HeroStone', WHITE)


def hull():
    mason.hull.clear(); x0, x1, y0, y1 = YARD
    for a, c, u, v in ((-W, W, -D, y0), (-W, W, y1, D), (-W, x0, y0, y1), (x1, W, y0, y1)): mason.hull_box(a, c, u, v, FOOT, EAVE + .85)
    for i, s in enumerate(h.sides(P)):
        if i == 2: continue
        Mp = places(s.L)[0]; mason.hull_prism([tuple(s.at(-2.1 if i != 1 else 0, .0)), tuple(s.at(-2.1 if i != 1 else 0, 2.1)), tuple(s.at(s.L + (2.1 if i != 3 else 0), 2.1)), tuple(s.at(s.L + (2.1 if i != 3 else 0), .0))], TER - .8, TER + 1.05)
        for j in (0, 2, 4): mason.hull_prism([tuple(s.at(Mp[j] - RIN, 0))] + arcpath(s, Mp[j], .1, 6) + [tuple(s.at(Mp[j] + RIN, 0))], TER, F[3] + 1.0)
        for m in Mp: mason.hull_prism([tuple(s.at(m - 2.6, -.4)), tuple(s.at(m - 2.6, .1)), tuple(s.at(m + 2.6, .1)), tuple(s.at(m + 2.6, -.4))], EAVE + .5, EAVE + 2.0)
