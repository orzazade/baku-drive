"""Sixteen floors over a market and a hotel, Jeyhun Hajibeyli street: sand stone with round half columns and high shop glass below, a floor of grooved stone, pink flats with cream balconies above, a white canopy on round columns at the corner.
x along the street front (north), y to the back (west), z up from the pavement at the canopy. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
import mason, bodies as b, stately as t, highflats as h
from fonttext import write
from faced import Side, lin

W, D = 10.12, 25.2                                                # half the front, half the long side; way 135542559
P = [(-W, -D), (W, -D), (W, D), (-W, D)]
FOOT, TOP, SECOND, FIRST, HIGH, N = -3.2, 4.05, 5.2, 8.9, 3.1, 14
EAVE = FIRST + N*HIGH; FLOORS = [(SECOND, FIRST - SECOND)] + [(FIRST + k*HIGH, HIGH) for k in range(N)]
t.STONE = lin('cdb98f')*.82; t.FRAME = lin('5a3423')*.8; S = t.STONE; TRIM, CREAM, PINK, WHITE, DARK = lin('d8c79f')*.86, lin('ddd2b8')*.84, lin('d3a596')*.80, np.array([.62, .62, .60]), np.array([.03, .03, .032])
PAVE = np.array([.23, .225, .215])
BAND = [(0, 0), (.10, .02), (.10, .14), (.22, .20), (.22, .32), (.36, .40), (.36, .52), (0, .58)]
CROWN = [(0, 0), (.10, .02), (.10, .20), (.30, .32), (.30, .46), (.62, .54), (.62, .76), (0, .84)]
LONG = [('W', 2.3), ('B', 8.0), ('W', 14.0), ('W', 18.4), ('B', 24.2), ('W', 30.0), ('W', 34.4), ('B', 40.2), ('W', 46.0), ('W', 48.9)]
OPEN, DEEP, OUT = 6.2, 1.25, 1.35


def parts(i):
    """What stands on side i: windows W and balconies B with their middles, counted along the side."""
    L = 2*W if i % 2 == 0 else 2*D
    return [('W', 2.6), ('B', L/2), ('W', L - 2.6)] if i % 2 == 0 else LONG if i == 1 else [(k, L - u) for k, u in LONG][::-1]


def glass(s, a, c, z0, z1, n, tone, door=None, bar=.035):
    """High glass of one hall with thin posts; door: the pane that is a door down to the pavement."""
    x = np.linspace(a, c, n + 1); s.box(a, c, -.40, -.34, z0, z1, 'Glass', (.042, .052, .052)); s.box(np.maximum(x - bar, a), np.minimum(x + bar, c), -.38, -.27, z0, z1, 'HeroPaint', tone); s.box(a, c, -.38, -.274, [z0, z0 + (z1 - z0)*.64, z1 - .08], [z0 + .08, z0 + (z1 - z0)*.64 + .06, z1], 'HeroPaint', tone)
    if door is not None:
        p, q = x[door] + bar, x[door + 1] - bar; s.box(p, q, -.40, -.345, .16, z0, 'Glass', (.042, .052, .052)); s.box([p - .07, (p + q)/2 - .03, q], [p, (p + q)/2 + .03, q + .07], -.38, -.262, .16, z0 + 1.9, 'HeroPaint', tone); s.box([(p + q)/2 - .12, (p + q)/2 + .09], [(p + q)/2 - .09, (p + q)/2 + .12], -.27, -.21, .9, 1.9, 'HeroPaint', (.5, .5, .5))
        s.box(p - .1, q + .1, -.3, .55, FOOT, .155, 'HeroStep', PAVE*1.1); return p, q


def halls():
    """The ground floor: shops to the street, market glass round the corner, darker shops on the side of the hotel."""
    for i, s in enumerate(h.sides(P)):
        L = s.L; a0, c0 = (0, L) if i % 2 == 0 else (.45, L - .45); H = []; E = []
        if i == 0:
            M = np.array([.45, 5.28, 10.12, 14.96, 19.79]); E = [((M[j] + M[j + 1])/2, 3.86, .62, TOP, None) for j in range(4)]
        elif i == 3: E = [(L - 2.75 - 4.4*j, 3.7, 1.15, TOP, None) for j in range(3)]; H = [(L - u, 1.7, 1.5, 3.5, None) for u in (18.4, 24.2, 30.0, 34.4, 40.2, 46.0)]
        elif i == 1: M = .45 + np.arange(13)*(L - .9)/12; E = [((M[j] + M[j + 1])/2, 3.3, .45, 3.75, None) for j in range(12)]
        else: H = [(u, 1.6, 1.5, 3.5, None) for u in (2.6, 7.4, 12.8, 17.6)]
        doors = {j: 1 for j in ((0, 2) if i == 0 else (1, 5, 9) if i == 1 else ())}; cut = [(m, w, .16 if j in doors else f, u, r) for j, (m, w, f, u, r) in enumerate(E)] + H
        t.wall(s, a0, c0, FOOT, SECOND, cut, o0=-.45)
        for j, (m, w, f, u, _) in enumerate(E):
            n = 3; q = glass(s, m - w/2, m + w/2, f, u, n, WHITE*.75 if i == 3 else DARK*2 if i == 1 else np.array([.20, .22, .21]), doors.get(j))
            for x0, x1 in (((m - w/2, q[0] - .07), (q[1] + .07, m + w/2)) if q else ((m - w/2, m + w/2),)):
                if q: s.box(x0, x1, -.448, -.002, .158, f - .012, 'HeroStone', S)
                s.box(x0 + (.004 if q else -.06), x1 - (.004 if q else -.06), -.27, .10, f - .16, f - .003, 'HeroStone', TRIM)
            if i == 3: s.box([m - w/2 - .16, m + w/2], [m - w/2, m + w/2 + .16], 0., .075, f, u, 'HeroStone', TRIM); s.box(m - w/2 - .16, m + w/2 + .16, 0., .078, u, u + .16, 'HeroStone', TRIM)
        for k in H: t.window(s, k, split=(3, 1), o=-.20); t.surround(s, k, .16, .08, tone=TRIM, key=False); t.sill(s, k, .2, tone=TRIM)
        if i in (0, 1):
            for j, u in enumerate(M):
                r = .29 if i == 0 else .20
                if i == 0: t.column(s, u, .10, .004, TOP + .28, r, tone=TRIM, plinth=True)
                else: s.box(u - .24, u + .24, 0., .13, .3, TOP + .28, 'HeroStone', TRIM); s.box(u - .30, u + .30, 0., .19, TOP + .10, TOP + .284, 'HeroStone', TRIM)
        else: t.courses(s, -.05 if i == 2 else 0, L + .05 if i == 2 else L, .32, TOP + .25, .46, .05, .03, [(m, w + .36, f - .17, u + .17, r) for m, w, f, u, r in E + H], S)
        n = round(L/.34); x = (np.arange(n) + .5)*L/n; s.box(x - .085, x + .085, 0., .20, SECOND - .56, SECOND - .40, 'HeroStone', TRIM)
    ring(SECOND - .40, BAND, 1.1, .8); h.rim(P, FOOT, .30, -.3, .09, 'HeroStone', S*.72)


def ring(z, prof, deep, high): t.ledge([(0., D)] + P[3:] + P[:3] + [(0., D)], z, prof, deep, high, tone=TRIM)


def floors():
    """A floor of grooved stone and fourteen of pink plaster; loggias with cream balconies before them."""
    for i, s in enumerate(h.sides(P)):
        L = s.L; a0, c0 = (0, L) if i % 2 == 0 else (.45, L - .45); w = 1.75
        for lower in (True, False):
            F = FLOORS[:1] if lower else FLOORS[1:]; H = [(u, w, z + .85, z + g - (.95 if lower else .6), None) for k, u in parts(i) if k == 'W' for z, g in F]; B = [(u, OPEN, z, z + g - .38, None) for k, u in parts(i) if k == 'B' for z, g in F]
            t.wall(s, a0, c0, SECOND if lower else FIRST, FIRST if lower else EAVE, H + B, o0=-.45, mat='HeroStone' if lower else 'HeroPaint', tone=S if lower else PINK)
            for k in H: t.window(s, k, split=(3, 1) if lower else (2, 1), o=-.18, bar=.07); t.sill(s, k, .14 if lower else .08, tone=TRIM if lower else CREAM); t.surround(s, k, .17, .085, tone=TRIM, key=False) if lower else None
            if lower: t.courses(s, -.05 if i % 2 == 0 else 0, L + .05 if i % 2 == 0 else L, SECOND + .20, FIRST - .22, .46, .05, .03, [(m, v + .36, f - .15, u + .18, r) for m, v, f, u, r in H] + [(m, v + .5, f - .3, u + .5, r) for m, v, f, u, r in B], S)
            for m, v, f, u, _ in B:          # the room behind the balcony
                q = s.part(m - v/2, m + v/2, -DEEP); e = u - f; tone = S*.9 if lower else PINK*.95; K = [(v*.27, 2.0, f + .10, f + 2.35, None), (v*.73, 1.5, f + .85, f + 2.35, None)]
                t.wall(q, .004, v - .004, f - .1, u + .1, K, o0=-.2, mat='HeroPaint', tone=tone); [t.window(q, k, split=(2, 1), o=-.08, bar=.07) for k in K]
                s.box([m - v/2 - .2, m + v/2], [m - v/2, m + v/2 + .2], -DEEP - .1, -.45, f - .1, u + .1, 'HeroPaint', tone); s.box(m - v/2, m + v/2, -DEEP - .02, -.448, [f - .15, u], [f, u + .15], 'HeroPaint', CREAM*.8)
                if t.dice.random() < .3: h.cooler(q, v*.5 + .12, f + 1.7)
        for k, u in parts(i):
            if k == 'B':
                Z = np.array([z for z, _ in FLOORS]); h.balcony(s, u, 7.1, OUT, .62, Z[:1], TRIM, FIRST - SECOND); h.balcony(s, u, 6.9, OUT - .06, .62, Z[1:], CREAM, HIGH, t.FRAME, .14)
                s.box([u - 3.42, u + 3.1], [u - 3.1, u + 3.42], 0., .26, FIRST + .005, EAVE - .02, 'HeroPaint', CREAM); s.box([u - 3.46, u + 3.1], [u - 3.1, u + 3.46], 0., .32, SECOND + .005, FIRST - .21, 'HeroStone', TRIM)
                for x in (u - 1.25, u + 1.25):
                    s.box(x - .17, x + .17, OUT - .45, OUT - .09, FIRST + .01, EAVE - .02, 'HeroPaint', CREAM)
                    for z in np.arange(SECOND + .96, FIRST - .3, .5): s.box(x - .27, x + .27, OUT - .56, OUT + .05, z, min(z + .47, FIRST - .205), 'HeroStone', TRIM*(.97 + .06*t.dice.random()))
            else:
                for z, g in FLOORS:
                    if t.dice.random() < .22: h.cooler(s, u + (1.45 if u + 1.95 < L and i != 0 else -1.45 if i != 0 else 0.), z + .10)
    ring(FIRST - .22, [(0, 0), (.10, .02), (.10, .12), (.18, .16), (.18, .26), (0, .30)], 1., .9); ring(EAVE - .25, CROWN, 1., 1.)
    s = h.sides(P)[1]; write('HOTEL', (*s.at(16.2, .055), SECOND + 1.45), (*s.d, 0.), .62, lin('7a4524')*.8, 'HeroPaint', .09, most=2.35)


def top():
    b.prism(h.grown(P, -1.5), FOOT, EAVE - .1, 'HeroPaint', DARK); b.prism(h.grown(P, -.05), EAVE, EAVE + .3, 'HeroPaint', lin('8d8a84')*.6); h.rim(P, EAVE + .28, EAVE + 1.35, -.3, -.02, 'HeroPaint', PINK); h.rim(P, EAVE + 1.33, EAVE + 1.47, -.36, .05, 'HeroStone', TRIM)
    for y in (-11., 11.):
        q = [(-3., y - 4.), (3., y - 4.), (3., y + 4.), (-3., y + 4.)]
        for i, s in enumerate(h.sides(q)): L = s.L; K = [(L/2, 1.2, EAVE + 1.2, EAVE + 2.3, None)]; t.wall(s, 0 if i % 2 == 0 else .3, L if i % 2 == 0 else L - .3, EAVE + .28, EAVE + 3.2, K, o0=-.3, mat='HeroPaint', tone=CREAM); [t.window(s, k, split=(2, 1), o=-.14) for k in K]
        b.prism(h.grown(q, -.31), EAVE + .2, EAVE + 3.1, 'HeroPaint', DARK); b.prism(h.grown(q, .3), EAVE + 3.18, EAVE + 3.42, 'HeroStone', TRIM, below=True)


CX, CY = (-10.3, -1.6), (-D - 4.1, -D - .02)


def canopy():
    """The white roof on round columns before the door of the market."""
    (x0, x1), (y0, y1) = CX, CY; b.box(x0, x1, y0, y1, 4.42, 4.50, 'HeroPaint', WHITE*.8); s = Side((x0, y0), (x1, y0)); L = s.L
    for q in (s, Side((x1, y0), (x1, y1)), Side((x0, y1), (x0, y0))): q.box(.003 if q is not s else 0, q.L - (.003 if q is not s else 0), -.12, 0. if q is s else -.004, 4.10, 4.56, 'HeroPaint', WHITE)
    X, Y = np.linspace(x0 + .13, x1 - .13, 15), np.linspace(y0 + .13, y1, 7)
    for i in range(14): b.box(X[i] + .006, X[i + 1] - .006, y0 + .125, y1 - .003, 4.16, 4.42, 'HeroPaint', WHITE*(.94 + .06*t.dice.random()))
    for x in (X[3], X[7], X[11]):
        for y in (Y[:-1] + Y[1:])/2: b.box(x + .10, x + .44, y - .06, y + .06, 4.145, 4.165, 'Lamp', (.82, .80, .72))
    for x in (-9.35, -2.5):
        t.column(s, x - x0, -.62, .10, 4.17, .36, tone=TRIM, n=28); c = s.at(x - x0, -.62); [t.turn(c, [(.27, z), (.375, z + .005), (.375, z + .07), (.27, z + .075)], 'HeroMetal', (.35, .36, .36), 28) for z in (2.55, 3.25)]
    write('MARKET', (*s.at(L/2, -.10), 4.68), (*s.d, 0.), .78, (.05, .22, .52), 'Lamp', .12, most=5.6); s.box(1.4, L - 1.4, -.20, -.14, [4.62, 5.2], [4.66, 5.24], 'HeroPaint', DARK*2); x = np.linspace(1.5, L - 1.5, 5); s.box(x - .025, x + .025, -.2, -.14, 4.5, 5.3, 'HeroPaint', DARK*2)


def pavement():
    """Slabs before the shops, two steps up at half way, a low wall with a bed of earth to the street."""
    y0, y1 = -D - 4.3, -D - .05; b.box(-W - .2, .2, y0, y1, FOOT, .10, 'HeroStep', PAVE); b.box(.2, W, y0 + .9, y1, FOOT, .385, 'HeroStep', PAVE); b.box(-.15, .197, y0 + .9, y1, .0, .243, 'HeroStep', PAVE*1.08)
    s = Side((.2, y0 + .35), (W, y0 + .35)); s.box(0, s.L, -.55, -.25, FOOT, .95, 'HeroStone', S*.85); s.box(-.03, s.L + .03, -.58, -.22, .95, 1.03, 'HeroStone', TRIM)


def lay(): t.dice = np.random.default_rng(55); h.plain_panes(); halls(); floors(); top(); canopy(); pavement()


def hull():
    mason.hull.clear(); mason.hull_prism(P, FOOT, EAVE + 1.4); (x0, x1), (y0, y1) = CX, CY; mason.hull_box(x0, x1, y0, y1, 4.02, 4.56); [mason.hull_box(x - .4, x + .4, y0 + .22, y0 + 1.02, FOOT, 4.02) for x in (-9.35, -2.5)]
    mason.hull_box(-W - .2, .2, -D - 4.3, -D, FOOT, .10); mason.hull_box(.2, W, -D - 3.4, -D, FOOT, .385); mason.hull_box(.2, W, -D - 4.0, -D - 3.4, FOOT, 1.03)
    for y in (-11., 11.): mason.hull_box(-3.3, 3.3, y - 4.3, y + 4.3, EAVE + 1.4, EAVE + 3.42)
