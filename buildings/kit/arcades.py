"""The long stone houses of the 1950s on Inshaatchilar and Bakikhanov avenues: rows of three pointed arches and a door, over the middle arch a tiny round balcony and a loggia two floors high with a round top, iron balconies on both sides, a red stone belt and a red eave.
A front is made of upright rows, four of them in a group: arch, middle arch, arch, door. Everything is laid on a faced.Side (u along, o outwards, z up)."""
import numpy as np
from math import pi, cos, sin
import bodies as b, stately as t, highflats as h
from faced import Side, lin

F2, F3, F4, F5, WALL, EAVE = 4.95, 8.35, 11.80, 15.25, 18.55, 19.25; FOOT = -3.3
S, RED, IRON, WHITE, WOOD = lin('ddcfad')*.86, lin('a87566')*.80, np.array([.055, .055, .06]), np.array([.64, .64, .62]), np.array([.17, .075, .030]); GLASS = (.034, .041, .044)
EDGE = [(0, 0), (.10, .02), (.10, .16), (.22, .24), (.22, .34), (.52, .42), (.52, .58), (.66, .62), (.66, .74), (0, .78)]
BELT = [(0, 0), (.10, .02), (.10, .12), (.20, .17), (.20, .33), (0, .36)]


def pointed(m, w, foot, top, grow=0., n=6):
    """Outline (u, z) of a pointed arch from its left foot over the top to its right foot."""
    r = w*.80 + grow; spring = top - ((w*.80)**2 - (w*.30)**2)**.5; e = np.arccos(w*.30/r); a = np.linspace(0, e, n + 1); right = [(m - w*.30 + r*cos(v), spring + r*sin(v)) for v in a]
    left = [(2*m - u, z) for u, z in right]; return [(m - w/2 - grow, foot)] + left + right[::-1][1:] + [(m + w/2 + grow, foot)]


def shop(s, m, w, foot, top, k):
    """A shop window in a pointed arch: moulded edge, glass with a bar where the arch starts."""
    P = pointed(m, w, foot, top); i = len(P)//2; s.plate(P[1:i + 1] + [(m - w/2, top + .002)], -.45, 0., 'HeroStone', S*.93); s.plate(P[i:-1] + [(m + w/2, top + .002)], -.45, 0., 'HeroStone', S*.93)
    for g0, g1, o in ((.0, .15, .10), (.15, .33, .16)): p, q = pointed(m, w, foot - .1, top, g1), pointed(m, w, foot - .1, top, g0); s.plate(p + q[::-1], .0, o, 'HeroStone', S*(1.02 if o > .12 else .92))
    s.plate(P, -.36, -.30, 'Glass', GLASS); p, q = pointed(m, w - .02, foot, top, 0.), pointed(m, w - .16, foot + .07, top - .1); fr = WOOD if k % 3 == 0 else WHITE*.35; s.plate(p + q[::-1], -.30, -.22, 'HeroPaint', fr); z = foot + (top - foot)*.56
    s.box(m - w/2 + .06, m + w/2 - .06, -.30, -.215, z, z + .09, 'HeroPaint', fr); s.box(m - .03, m + .03, -.30, -.225, z + .09, top - .1, 'HeroPaint', fr)


def tiny(s, m, z):
    """The little round stone balcony on its shell."""
    c = s.at(m, .0); r = .92; a0 = np.arctan2(s.d[1], s.d[0]); V = [pi + pi*i/6 for i in range(7)]; ring = lambda q: [(c[0] + q*cos(a0 + v), c[1] + q*sin(a0 + v)) for v in V]
    b.prism(ring(r), z - .16, z, 'HeroStone', RED, below=True)
    for i, (q, d) in enumerate(((.84, .30), (.66, .46), (.42, .60), (.22, .72))): b.prism(ring(q), z - d, z - (.16, .30, .46, .60)[i] + .002, 'HeroStone', S*(.92 - .03*i), below=True)
    P, Q = ring(.86), ring(.72)
    for i in range(6): b.prism([P[i], P[i + 1], Q[i + 1], Q[i]], z, z + .76, 'HeroStone', S*(.80 if i % 2 else .97))
    P, Q = ring(.92), ring(.67); [b.prism([P[i], P[i + 1], Q[i + 1], Q[i]], z + .755, z + .87, 'HeroStone', RED, below=True) for i in range(6)]


def rail(s, a, c, o, z, deep=0., high=.95):
    """Iron bars with a hand rail; deep: the length of the two sides."""
    x = np.linspace(a + .03, c - .03, max(3, round((c - a)/.17))); s.box(x - .010, x + .010, o - .010, o + .010, z, z + high, 'HeroPaint', IRON, skip=(0, 1)); s.box(a, c, o - .025, o + .025, [z + .10, z + high - .02], [z + .13, z + high + .03], 'HeroPaint', IRON)
    if deep:
        y = np.linspace(.08, o - .16, 4)
        for u in (a + .015, c - .015): s.box(u - .010, u + .010, y - .010, y + .010, z, z + high, 'HeroPaint', IRON, skip=(0, 1)); s.box(u - .015, u + .018, 0., o - .026, [z + .10, z + high - .02], [z + .13, z + high + .028], 'HeroPaint', IRON)


def balcony(s, m, z, w=2.5, deep=.95):
    s.box(m - w/2, m + w/2, .0, deep, z - .13, z, 'HeroStone', RED); s.box(m - w/2 + .10, m + w/2 - .10, .0, deep - .10, z - .25, z - .128, 'HeroStone', RED*.92); s.box(m - w/2 + .24, m + w/2 - .24, .0, deep - .24, z - .34, z - .248, 'HeroStone', S*.9); rail(s, m - w/2 + .05, m + w/2 - .05, deep - .07, z, 1.)


def bars(s, q):
    m, w, f, e, _ = q; x = np.linspace(m - w/2 + .04, m + w/2 - .04, 8); s.box(x - .010, x + .010, .04, .06, f - .03, e + .03, 'HeroPaint', IRON); s.box(m - w/2 - .03, m + w/2 + .03, .0, .065, [f + .12, e - .15], [f + .15, e - .12], 'HeroPaint', IRON)


def front(s, u0, p, kinds, a, c, ends, seed=5):
    """u0: where the first row starts, p: width of a row, kinds: one letter a row (A arch, M middle arch, D door), a, c: ends of the wall, ends: of the grooved stone on it."""
    d = np.random.default_rng(seed); U = [u0 + (i + .5)*p for i in range(len(kinds))]; H, W = [], []; w = min(2.45, p*.70)
    for m, k in zip(U, kinds):
        H.append((m, w, .45, 4.25, None) if k != 'D' else (m, 1.7, .30, 3.35, None))
        if k == 'M': W += [(m, .80, F2 + .85, F2 + 2.45, .40)]; H += [W[-1], (m, 2.5, F3 + .80, F4 + 2.65, 1.25)] + [(m, 1.98, F5 + .85, F5 + 2.65, None)]
        else:
            r = [(m, 1.15, F2 + .75, F2 + 2.45, None)] + [(m, 1.15, f + (.04 if k == 'A' else .85), f + 2.55, None) for f in (F3, F4, F5)]; W += r; H += r
    t.wall(s, a, c, FOOT, WALL, H, tone=S*.86); G = [(q[0], q[1] + (.62 if q[2] < .5 and q[1] > 2 else .012), q[2] - .2, q[3] + (.3 if q[2] < .5 and q[1] > 2 else 0.), w*.75 if q[2] < .5 and q[1] > 2 else q[4]) for q in H]
    t.courses(s, *ends, .62, F3 - .36, h=.56, o=.03, gap=.022, holes=G, tone=S); t.courses(s, *ends, F3 + .02, WALL - .02, h=.56, o=.03, gap=.022, holes=G, tone=S)
    for q in (np.array(sorted([(q[0], q[1]) for q in H if q[2] < .4])),):          # the plinth, open at the doors
        e = [ends[0]] + [v for m, x in q for v in (m - x/2, m + x/2)] + [ends[1]]; [s.box(x0, x1, .0, .09, FOOT, .60, 'HeroStone', S*.80) for x0, x1 in zip(e[::2], e[1::2]) if x1 - x0 > .05]
    t.moulding(s, *ends, F3 - .36, prof=BELT, tone=RED)
    for q in W:
        m, x, f, e, r = q; t.window(s, q, split=(2, 1), o=-.22, tone=WHITE if d.random() < .7 else WOOD); z = d.random(); door = abs((f - F2) % 3.45 - .04) < .1 or abs(f - F3 - .04) < .01 or abs(f - F4 - .04) < .01 or abs(f - F5 - .04) < .01
        if r: t.surround(s, q, .13, .07, tone=S*1.02, key=False)
        elif not door: s.box(m - x/2 - .14, m + x/2 + .14, -.05, .15, f - .12, f - .005, 'HeroStone', S*.96)
        if not r and f < F3 and z < .3: bars(s, q)
        if not r and f > F3 and .45 < z < .72: h.cooler(s, m + (1.05 if door else 1.10), f + (1.55 if door else .1))
    for i, (m, k) in enumerate(zip(U, kinds)):
        if k == 'A': [balcony(s, m, f) for f in (F3, F4, F5)]
        if k != 'D': shop(s, m, w, .45, 4.25, i//4)
        else:
            s.box(m - .85, m + .85, -.34, -.27, .30, 3.35, 'HeroPaint', WOOD*.35); s.box([m - .74, m + .05], [m - .05, m + .74], -.28, -.24, .45, 2.45, 'HeroPaint', WOOD*.75); s.box(m - .74, m + .74, -.28, -.245, 2.60, 3.22, 'HeroPaint', GLASS); s.box(m - 1.15, m + 1.15, .0, .60, FOOT, .15, 'HeroStep', S*.62); s.box(m - .85, m + .85, -.44, .30, FOOT, .306, 'HeroStep', S*.66); s.box([m - 1.12, m + .855], [m - .855, m + 1.12], .0, .09, .60, 3.36, 'HeroStone', S*1.02); s.box(m - 1.25, m + 1.25, .0, .28, 3.36, 3.56, 'HeroStone', S*1.02)
            [t.turn(s.at(v, .11), [(0., .3), (.055, .3), (.055, WALL), (0., WALL)], 'HeroPaint', S*.8, 6) for v in (m - p*.5, m + p*.5) if ends[0] + .3 < v < ends[1] - .3]
        if k == 'M': tiny(s, m, F2 + .72); loggia(s, m, i//4)


def loggia(s, m, i):
    """Two floors high, a round top; some glazed, some open; over it a pair of round windows on one ledge."""
    q = (m, 2.5, F3 + .80, F4 + 2.65, 1.25); t.surround(s, q, .20, .10, tone=S*1.03, key=False, foot=True); o = -.24; a, c = m - 1.25, m + 1.25
    for f, e, r, shut in ((F3 + .82, F4 - .22, None, i % 3 != 1), (F4 + .02, F4 + 2.65, 1.25, i % 3 != 2)):
        if shut: t.window(s, (m, 2.5, f, e, r), split=(4, 2), o=o, tone=WHITE)
        else:
            r1 = s.part(a, c, -1.35); k = (1.25, 1.15, f + (.0 if r else -.75), f + (2.25 if r else 1.7), None); t.wall(r1, .0, 2.5, f - (.02 if r else .85), e + .05, [k], o0=-.2, tone=S*.95); t.window(r1, k, split=(2, 1), o=-.1, tone=WHITE)
            s.box([a - .15, c + .002], [a - .002, c + .15], -1.35, -.452, f - .85, e + .05, 'HeroStone', S*.93); s.box(a, c, -1.35, -.452, e + .05, e + .2, 'HeroStone', S*.93)
            if not r: s.box(a, c, -1.35, -.452, F3 - .1, F3, 'HeroStone', S*.8)
    s.box(a, c, -1.35 if i % 3 else -.45, .02, F4 - .22, F4 + .02, 'HeroStone', S); rail(s, a + .04, c - .04, .06, F4 + .02, high=.85)
    s.box(a - .22, c + .22, .0, .16, F3 + .70, F3 + .83, 'HeroStone', S*1.02); x = np.linspace(a - .1, c + .1, 5); s.box(x - .10, x + .10, .03, .12, F3, F3 + .70, 'HeroStone', S*1.02); s.box(x[:-1] + .16, x[1:] - .16, .03, .055, F3 + .12, F3 + .58, 'HeroStone', S*.62)
    f, e = F5 + .85, F5 + 2.65; s.box(m - .164, m + .164, -.448, .035, f, e, 'HeroStone', S*.97)
    for v in (m - .575, m + .575):
        k = (v, .83, f, e, .415); P = t.arch(v, .83, e, .415); n = len(P)//2; [s.plate(z, -.45, .0, 'HeroStone', S*.9) for z in ([(v - .415, e + .002)] + P[:n + 1], P[n:] + [(v + .415, e + .002)])]; t.window(s, k, split=(1, 1), o=-.22, tone=WHITE); t.surround(s, k, .12, .08, tone=S*1.03, key=False)
    s.box(m - 1.30, m + 1.30, .0, .20, f - .14, f - .005, 'HeroStone', S*1.02); s.box(m - 1.18, m + 1.18, .0, .13, f - .34, f - .20, 'HeroStone', S*1.02)


def plain(s, n, a, c, balconies=(), seed=3):
    """A side to the yard: plain windows, a few iron balconies."""
    d = np.random.default_rng(seed); U = [(i + .5)*s.L/n for i in range(n)]; H = [(m, 1.2, f + (.04 if j and i in balconies else .85), f + 2.5, None) for i, m in enumerate(U) for j, f in enumerate((.9, F2, F3, F4, F5))]; t.wall(s, a, c, FOOT, WALL, H, tone=S*.88)
    for q in H: t.window(s, q, split=(2, 1), o=-.2, tone=WHITE if d.random() < .7 else WOOD); s.box(q[0] - .72, q[0] + .72, -.05, .1, q[2] - .1, q[2] - .004, 'HeroStone', S*.9)
    [balcony(s, U[i], f) for i in balconies for f in (F2, F3, F4, F5)]


def top(W, D, over=.60, chimneys=()):
    """Red eave and a low roof with white chimneys; W, D: half the length and half the depth."""
    t.ledge([(0., D), (-W, D), (-W, -D), (W, -D), (W, D), (0., D)], WALL - .04, prof=EDGE, tone=RED); b.box(-W + .4, W - .4, -D + .4, D - .4, WALL - .15, WALL + .1, 'HeroPaint', (.08, .08, .08)); o = [(-W - over, -D - over), (W + over, -D - over), (W + over, D + over), (-W - over, D + over)]; ROOF = np.array([.20, .19, .185])
    t.steep(o, EAVE - .02, EAVE + 1.6, D*.86, mat='HeroRoof', tone=ROOF)
    for a, c in zip(o, o[1:] + o[:1]): k = Side(a, c); k.box(.095, k.L + .05, -.10, .05, EAVE - .06, EAVE + .06, 'HeroRoof', RED*.7)
    for x, y in chimneys: b.box(x - .55, x + .55, y - .35, y + .35, EAVE + .1, EAVE + 2.1, 'HeroStone', S*1.02); b.box(x - .65, x + .65, y - .45, y + .45, EAVE + 2.1, EAVE + 2.24, 'HeroStone', S)
