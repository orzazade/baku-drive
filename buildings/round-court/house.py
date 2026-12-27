"""Long tower with rounded ends on Ataturk avenue: two storeys of jointed limestone with tall round arches, a heavy ledge that carries the flats out over them, twelve floors of flats with open loggias, round corners of solid bands with set-back windows. Three wings round a court.
x along the avenue as seen from it (to the north), y to the back (west), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

FOOT, LEDGE, F0, FLOOR, FLOORS, IN = -3.4, 8.0, 9.35, 3.2, 12, 1.0                        # ledge over the podium, first floor of flats, how far the podium stands back
EAVE = F0 + FLOOR*FLOORS; TOP = EAVE + 1.2
LIME, CREAM, WHITE, DARK, GREY = lin('e6d6b2')*.86, lin('e2d0ae')*.84, np.array([.70, .70, .68]), np.array([.045, .055, .065]), lin('a8a49a')*.75
PAR = 1.10                                                                                # height of the solid bands and of the loggia walls


def curve(p, k, q, n):
    v = np.linspace(0, 1, 200)[:, None]; P = (1 - v)**2*np.array(p) + 2*v*(1 - v)*np.array(k) + v*v*np.array(q); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(u, L, P[:, i]) for i in (0, 1)], 1)


A, B, C, D, E, F, G, H, I, J, K, M = (-32.9, -32.5), (27.5, -32.5), (41.7, -19.0), (29.6, 26.5), (17.2, 38.9), (-32., 29.4), (-40.1, 21.2), (-37.6, 9.3), (13.5, 20.6), (22.8, -14.6), (-40.6, -13.7), (-40.7, -24.5)
# the outline against the clock: straight faces with their pattern, round corners between them. s street, c court
WAY = (('s', A, B), ('r', curve(B, (41.2, -32.3), C, 12)), ('s', C, D), ('r', curve(D, (26.5, 37.8), E, 9)), ('s', E, F), ('r', curve(F, (-39., 28.0), G, 6)), ('s', G, H), ('c', H, I), ('c', I, J), ('c', J, K), ('s', K, M), ('r', curve(M, (-40.6, -32.3), A, 8)))


def outline():
    return np.vstack([np.array(w[1])[:-1] if w[0] == 'r' else [w[1]] for w in WAY])


def inset(P, d):
    e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= (m*n).sum(1)[:, None]; return P - m*d


def window(s, a, c, z, lo, hi, o, full=True):
    """One upright row of windows: panes, white bars."""
    n = len(z); s.box(a, c, o - .05, o, z + lo - .01, z + hi + .01, 'Glazing', DARK*t.dice.uniform(.6, 1.7, n)[:, None], skip=(3, 4, 5)); m = a + (c - a)*.62
    s.box(m - .03, m + .03, o - .01, o + .045, z + lo, z + hi, 'HeroPaint', WHITE, skip=(0, 1, 4))
    if full: s.box([a, c - .055], [a + .055, c], o - .01, o + .05, z[0] + lo, z[-1] + hi, 'HeroPaint', WHITE, skip=(4,)); s.box(a, c, o - .01, o + .044, np.r_[z + lo, z + hi - .06, z + hi - .5], np.r_[z + lo + .06, z + hi, z + hi - .45], 'HeroPaint', WHITE, skip=(3, 4, 5))


Z = F0 + FLOOR*np.arange(FLOORS)


def straight(kind, p, q, first, last):
    """A long face: windows and loggias in turns. first/last: metres to leave free at the ends for the thickness of the neighbour."""
    s = Side(p, q); L = s.L; full = kind == 's'; unit = 9.6; n = max(1, round(L/unit)); U = L/n; cols = []
    for i in range(n): cols += [(i*U + U*.14, 1.35, 'w'), (i*U + U*.40, 3.1, 'l'), (i*U + U*.66, 1.35, 'w'), (i*U + U*.87, 1.05, 'w')] if full else [(i*U + U*.2, 1.35, 'w'), (i*U + U*.55, 3.1, 'l'), (i*U + U*.86, 1.35, 'w')]
    e = np.r_[first, np.array([v for m, w, k in cols for v in (m - w/2, m + w/2)]), L - last]; s.box(e[::2], e[1::2], -.40, 0., F0 - .3, EAVE, 'HeroStone', CREAM)
    for m, w, k in cols:
        a, c = m - w/2, m + w/2
        if k == 'w':
            lo = np.r_[F0 - .3, Z + 2.45]; hi = np.r_[Z + .85, EAVE]; s.box(a, c, -.40, -.003, lo, hi, 'HeroStone', CREAM*.99, skip=(3, 4, 5)); s.box(a, c, -.40, -.27, F0 - .3, EAVE, 'HeroPaint', (.03, .03, .03), skip=(3, 5)); window(s, a, c, Z, .85, 2.45, -.20, full)
            if full: s.box(a - .07, c + .07, -.03, .07, Z + .80, Z + .846, 'HeroMetal', WHITE*.72, skip=(4,))
        else:
            r = -1.45; s.box(a, c, -.16, -.002, Z - .30, Z + PAR, 'HeroStone', CREAM*1.03); s.box(a - .02, c + .02, -.20, .035, Z + PAR, Z + PAR + .06, 'HeroStone', LIME); s.box(a, c, r, -.16, Z - .18, Z, 'HeroStone', CREAM*.75, skip=(3, 5)); s.box(a, c, r, -.002, EAVE - .32, EAVE, 'HeroStone', CREAM*.98)
            s.box([a - .25, c], [a, c + .25], r - .1, -.398, F0 - .3, EAVE, 'HeroStone', CREAM*.92); s.box(a, c, r - .15, r, F0 - .3, EAVE, 'HeroStone', CREAM*.86)
            for u0, u1, lo in ((a + .35, a + 1.15, .05), (a + 1.45, c - .35, .90)): s.box(u0, u1, r, r + .04, Z + lo, Z + 2.35, 'Glazing', DARK*t.dice.uniform(.6, 1.6, FLOORS)[:, None], skip=(4,)); s.box([u0 - .05, u1 - .02], [u0 + .02, u1 + .05], r, r + .07, Z[0] + lo, Z[-1] + 2.35, 'HeroPaint', WHITE*.95) if full else None
            if full: s.box(a + .35, c - .35, r, r + .06, Z + 2.33, Z + 2.40, 'HeroPaint', WHITE)
    return s


def bands(P):
    """A round corner: solid bands, behind them windows set back by a metre and more."""
    n = len(P) - 1; d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([N[:1], N[:-1] + N[1:], N[-1:]]); m /= (m*np.vstack([N[:1], N])).sum(1)[:, None]; at = lambda i, o: P[i] + m[i]*o; r = -1.35
    for i in range(n):
        e = .004*(i % 2); f = lambda a, c: [at(i, a), at(i, c), at(i + 1, c), at(i + 1, a)]
        for z in np.r_[Z, EAVE]:
            top = z + PAR if z < EAVE else TOP; b.prism(f(-.18, .10 - e), z - .42, top - e, 'HeroStone', CREAM*(1.04 - .025*(i % 2)), below=True)
            b.prism(f(r - .1, -.17), z - .22, z - .003*(i % 2), 'HeroStone', CREAM*.75, below=True)
        s = Side(at(i, r), at(i + 1, r)); L = s.L; s.box(-.02, L + .02, -.35, -.06, F0 - .3, EAVE, 'HeroStone', CREAM*.9); w = min(1.5, L*.72)
        if i % 3 != 2: a = L/2 - w/2; lo = .05 if i % 3 == 0 else .85; s.box([-.02, a + w], [a, L + .02], -.07, .0 - e, F0 - .3, EAVE, 'HeroStone', CREAM*.95); s.box(a, a + w, -.07, -.003, np.r_[F0 - .3, Z + 2.4], np.r_[Z + lo, EAVE], 'HeroStone', CREAM*.94, skip=(3, 4, 5)); window(s, a, a + w, Z, lo, 2.4, -.025)
        else: s.box(-.02, L + .02, -.07, .0 - e, F0 - .3, EAVE, 'HeroStone', CREAM*.95)
    for j, i, u in ((0, 0, -1), (n, n - 1, 1)):                                           # the cheeks at both ends
        s = Side(P[i], P[i + 1]); x = 0. if u < 0 else s.L; s.box(x - .30 if u > 0 else x, x if u > 0 else x + .30, r - .3, -.02, F0 - .3, EAVE, 'HeroStone', CREAM*.97)


def podium():
    """Two storeys of limestone: grooved piers, doors below, round arches above."""
    P = inset(outline(), IN); n = len(P); q = np.vstack([P, P[:1]]); kinds = []
    for w in WAY: kinds += ['r']*(len(w[1]) - 1) if w[0] == 'r' else [w[0]]
    for i in range(n):
        s = Side(q[i], q[i + 1]); L = s.L; k = kinds[i]; prev = q[i] - q[i - 1 if i else n - 1]; d = q[i + 1] - q[i]; turn = np.degrees(np.arctan2(prev[0]*d[1] - prev[1]*d[0], prev @ d)); lo = .46 if turn > 60 else 0.
        if k == 'c': c = [] if L < 5 else [(L*(j + .5)/max(1, round(L/6.)), 1.5, 1.1, 3.0, 0.) for j in range(max(1, round(L/6.)))]; c += [(m, 1.5, 4.9, 6.8, 0.) for m, *_ in c]; t.wall(s, lo, L, FOOT, LEDGE + .3, c, o0=-.45, tone=CREAM*.97); [t.window(s, h_, split=(2, 1), o=-.2, tone=WHITE, bar=.07) for h_ in c]; continue
        if k == 'r' and (i + 1) % 2: t.wall(s, lo, L, FOOT, LEDGE + .3, [], o0=-.45, tone=LIME*.97); grooves(s, lo, L); foot(s, [(lo, L)]); continue
        m = 1 if k == 'r' else max(1, round(L/5.03)); U = L/m; X = U*(np.arange(m) + .5); w = min(2.5, L*.8); H = []; e = [lo]
        for j, x in enumerate(X):
            tall = k == 's' and j % 6 == 2; H += [(x, w, .16, 7.35, 0.)] if tall else [(x, w, .16, 3.35, 0.), (x, w, 4.75, 7.55, w/2)]; e += [x - w/2, x + w/2]
        e.append(L); t.wall(s, lo, L, FOOT, LEDGE + .3, H, o0=-.45, tone=LIME*.97); R = [(a, c) for a, c in zip(e[::2], e[1::2]) if c - a > .15]; [grooves(s, a, c) for a, c in R]; foot(s, R)
        for h_ in H:
            x, w, f, top, r = h_; a, c = x - w/2, x + w/2
            if f < 1.: shop(s, a, c, f, top)
            else:
                t.surround(s, h_, .20, .07, tone=LIME*1.05, key=False); p = t.arch(x, w, top, r); s.plate([(a - .02, f), (c + .02, f)] + t.arch(x, w, top, r, grow=.02)[::-1], -.32, -.27, 'Glazing', DARK*1.3); v = np.linspace(a, c, 4)[1:-1]; s.box(v - .03, v + .03, -.28, -.21, f, top - .10, 'HeroPaint', WHITE); s.box(a, c, -.28, -.215, [f, top - r - .03], [f + .07, top - r + .04], 'HeroPaint', WHITE); g = t.arch(x, w, top, r, grow=-.07); s.plate(t.arch(x, w, top, r, grow=.02) + g[::-1], -.28, -.208, 'HeroPaint', WHITE); s.box([a, c - .07], [a + .07, c], -.28, -.209, f, top - r, 'HeroPaint', WHITE)
                s.box(a - .14, c + .14, -.30, .11, f - .13, f - .003, 'HeroStone', LIME*1.02); s.box(a + .12, c - .12, .0, .03, 3.62, f - .30, 'HeroStone', LIME*1.10)


def grooves(s, a, c):
    """Plates of limestone with dark joints between two flat strips."""
    a, c = a + .006, c - .006
    z = np.linspace(1.18, LEDGE - .35, 12); w = c - a; k = .28 if w > 1.4 else 0.
    if k: s.box([a, c - k], [a + k, c], .0, .085, 1.17, LEDGE - .2, 'HeroStone', LIME*1.04)
    s.box(a + k + .02*(k > 0), c - k - .02*(k > 0), .0, .04, z[:-1] + .014, z[1:] - .014, 'HeroStone', LIME*(1 + t.dice.normal(0, .02, 11))[:, None], skip=(4,))


def foot(s, R):
    for a, c in R: s.box(a, c, .0, .10, FOOT, 1.0, 'HeroStone', LIME*.90); s.box(a, c, .0, .15, 1.0, 1.165, 'HeroStone', LIME*1.03)


def shop(s, a, c, f, top):
    """A shop door between two panes in white bars."""
    o = -.25; s.box(a, c, o - .05, o, f, top, 'Glass', (.034, .040, .044)); w = c - a; v = [a + .04, a + w*.3, c - w*.3, c - .04]; s.box(np.array(v) - .04, np.array(v) + .04, o - .02, o + .06, f, top, 'HeroPaint', WHITE*.9); z = [f, 2.45] + list(np.arange(3.6, top - .3, 1.25)) + [top - .08]; s.box(a, c, o - .02, o + .054, z, np.array(z) + .08, 'HeroPaint', WHITE*.9); s.box(c - w*.3 - .16, c - w*.3 - .12, o + .06, o + .11, 1.0, 1.35, 'HeroMetal', (.4, .4, .4)); s.box(a - .1, c + .1, .0, .75, FOOT, .15, 'HeroStep', LIME*.72)
    if top < 4.: s.box(a - .10, c + .10, .0, .10, top, top + .14, 'HeroStone', LIME*1.05)


def ledge():
    """The heavy ledge that leads from the podium out to the flats, the edge of the roof."""
    P = outline(); Q = inset(P, IN); O = np.vstack([Q, Q[:1]]); t.ledge([tuple(p) for p in O], LEDGE, prof=[(0, 0), (.16, .03), (.16, .20), (.34, .30), (.52, .52), (.82, .74), (.82, .86), (1.14, .92), (1.14, 1.12), (.99, 1.16)], tone=LIME*1.02)
    b.prism([tuple(p) for p in inset(P, .012)], F0 - .30, F0 - .20, 'HeroStone', CREAM*.8, below=True)
    k = 0
    for w in WAY:
        if w[0] == 'r': continue
        s = Side(w[1], w[2]); s.box(.0, s.L, -.30, .09 - .004*(k % 2), EAVE, TOP - .005*(k % 3), 'HeroStone', LIME*.99); s.box(.0, s.L, -.36, .16 - .004*(k % 2), TOP - .005*(k % 3), TOP + .10 - .005*(k % 3), 'HeroStone', LIME*1.06); k += 1
    b.prism([tuple(p) for p in inset(P, .25)], EAVE + .05, EAVE + .25, 'HeroRoof', (.28, .275, .265))
    for x, y, a, c in ((-24., -24., 7., 4.5), (2., -24., 7., 4.5), (30., -8., 4.5, 7.), (24., 18., 5., 6.), (-14., 26.5, 7., 4.)): b.box(x - a/2, x + a/2, y - c/2, y + c/2, EAVE + .2, TOP + 2.3, 'HeroStone', CREAM*.95); b.box(x - a/2 - .2, x + a/2 + .2, y - c/2 - .2, y + c/2 + .2, TOP + 2.3, TOP + 2.5, 'HeroStone', LIME*.9)


def lay():
    t.dice = np.random.default_rng(89); t.STONE = LIME; t.FRAME = WHITE; h.plain_panes(((.040, .046, .052), (.030, .036, .042), (.062, .068, .072)))
    for i, w in enumerate(WAY):
        if w[0] == 'r': bands(np.array(w[1])); continue
        sharp = WAY[i - 1][0] != 'r'; a = np.array(w[1]) - np.array(WAY[i - 1][1]) if sharp else 0; c = np.array(w[2]) - np.array(w[1]); convex = sharp and a[0]*c[1] - a[1]*c[0] > 0; straight(w[0], w[1], w[2], .402 if convex else 0., 0.)
    podium(); ledge()


def hull():
    mason.hull.clear(); P = outline(); n = [len(w[1]) - 1 if w[0] == 'r' else 1 for w in WAY]
    for lo, hi, d in ((FOOT, LEDGE + .4, IN), (LEDGE + .4, TOP, 0.)):
        for L in (((-39.5, -32.4), (30., -32.4), (36.5, -30.), (40., -26.), (41.7, -19.), (22.8 + 16., 0.), (18., 0.), (22.8, -14.6), (-40.6, -13.7), (-40.7, -24.5), (-39.5, -29.5)), ((18.7, 0.), (36.6, 0.), (29.6, 26.5), (27., 34.), (17.2, 38.9), (13.5, 20.6)), ((13.5, 20.6), (17.2, 38.9), (-32., 29.4), (-38., 26.5), (-40.1, 21.2), (-37.6, 9.3))): Q = np.array(L, float); c = Q.mean(0); v = Q - c; mason.hull_prism([tuple(p) for p in c + v*(1 - d/np.linalg.norm(v, axis=1)[:, None])], lo, hi)
