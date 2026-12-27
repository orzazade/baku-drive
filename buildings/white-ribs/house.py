"""Brown block of flats with white ribs at the corner of Koroglu Rahimov and Tabriz streets: eight floors over a row of shops, seven stacks of loggias between wide cream ribs with three thin brown grooves, orange brown corners with one row of windows.
x along the front as seen from the street (to the south-east), y to the back (north-east), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, F0, FLOOR, FLOORS = -3.4, 4.6, 3.1, 8                                               # first floor of flats, height of a floor, floors
EAVE = F0 + FLOOR*FLOORS; TOP = EAVE + 1.1
W, D = 15.95, 10.9                                                                        # half length, half depth
END, PLAIN, OPEN, RIB = 2.05, 1.0, 2.15, 1.80                                             # corner strip, plain rib, loggia, rib with grooves
STACKS = 7; X = [END + PLAIN + (OPEN + RIB)*i + OPEN/2 for i in range(STACKS)]            # middles of the loggias from the left
OUT = .40                                                                                 # how far the ribs stand out
ORANGE, BROWN, CREAM, GROOVE, TRIM, WHITE = lin('b58d6d')*.78, lin('9d8472')*.80, lin('ddd6c8')*.86, lin('8a6f58')*.60, lin('cdb79f')*.84, np.array([.70, .70, .69])
DARK, BACK, RAIL, STONE = np.array([.040, .052, .062]), (.022, .022, .024), np.array([.035, .035, .040]), lin('a9947f')*.75
Z = F0 + FLOOR*np.arange(FLOORS)


def window(s, m, w, lo=.75, hi=2.45, parts=2, tone=DARK):
    n, a, e, r = len(Z), m - w/2, m + w/2, .07; s.box(a, e, -.22, -.16, Z + lo - .02, Z + hi + .02, 'Glazing', tone*t.dice.uniform(.6, 1.8, n)[:, None], skip=(4,)); s.box(a, e, -.395, -.221, Z + lo - .02, Z + hi + .02, 'HeroPaint', BACK, skip=(4,))
    for x in np.linspace(a + r/2, e - r/2, parts + 1): s.box(x - r/2, x + r/2, -.17, -.10, Z + lo, Z + hi, 'HeroPaint', WHITE, skip=(4,))
    v = np.concatenate([Z + lo, Z + hi - r, Z + hi - .55]); s.box(a, e, -.17, -.106, v, v + r, 'HeroPaint', WHITE, skip=(3, 4, 5)); s.box(a - .06, e + .06, -.05, .08, Z + lo - .07, Z + lo - .004, 'HeroStone', TRIM); return [(m, w, lo, hi)]


def loggia(s, m, w, deep=1.45):
    """A stack of loggias: brown floor bands, dark upright rails, back wall with a door and a window."""
    a, e, n = m - w/2, m + w/2, FLOORS; s.box([a - .25, e], [a, e + .25], -deep - .2, -.402, Z[0], EAVE, 'HeroStone', BROWN*.95); s.box(a - .25, e + .25, -deep - .4, -deep, Z[0], EAVE, 'HeroStone', BROWN*.85); s.box(a, e, -deep, -.02, np.r_[Z, EAVE] - .42, np.r_[Z + .02, EAVE - .004], 'HeroStone', BROWN*1.08, skip=(4,)); g = DARK*t.dice.uniform(.6, 1.8, n)[:, None]; q = a + w*.44
    for x0, x1, lo in ((a + .15, q, .06), (q + .18, e - .12, .85)):
        s.box(x0, x1, -deep - .02, -deep + .02, Z + lo, Z + 2.35, 'Glazing', g, skip=(4,)); [s.box(k - .04, k + .04, -deep - .01, -deep + .06, Z + lo, Z + 2.35, 'HeroPaint', WHITE, skip=(4,)) for k in (x0, x1)]; s.box(x0 - .04, x1 + .04, -deep - .01, -deep + .055, np.r_[Z + lo - .03, Z + 2.32], np.r_[Z + lo + .05, Z + 2.41], 'HeroPaint', WHITE, skip=(4,))
    k = np.linspace(a + .06, e - .06, max(6, round(w/.19))); s.box(np.repeat(k, n) - .014, np.repeat(k, n) + .014, -.13, -.10, np.tile(Z + .02, len(k)), np.tile(Z + 1.02, len(k)), 'HeroPaint', RAIL, skip=(0, 1)); s.box(a, e, -.15, -.08, np.r_[Z + .10, Z + 1.0], np.r_[Z + .14, Z + 1.05], 'HeroPaint', RAIL, skip=(3, 5)); return [(m, w, 0., FLOOR)]


def wall(s, lo, hi, H, tone):
    H = sorted(H); e = np.r_[lo, np.array([v for m, w, *_ in H for v in (m - w/2, m + w/2)]), hi]
    for a, d in zip(e[::2], e[1::2]):
        if d - a > .01: s.box(a, d, -.4, .0, Z[0] - .02, EAVE, 'HeroStone', tone)
    for m, w, f, h in H:
        if h < FLOOR: s.box(m - w/2, m + w/2, -.4, -.004, np.r_[Z[0] - .02, Z + h], np.r_[Z[0] + f, Z[1:] + f, EAVE], 'HeroStone', tone)


def rib(s, a, e, z0, z1, grooves=True):
    """A cream rib; three thin brown lines run down its middle."""
    if not grooves: s.box(a, e, .0, OUT, z0, z1, 'HeroStone', CREAM); return
    m, g, p = (a + e)/2, .09, .27; x = np.array([a, m - p - g/2, m - p + g/2, m - g/2, m + g/2, m + p - g/2, m + p + g/2, e]); s.box(x[::2], x[1::2], .0, OUT, z0, z1, 'HeroStone', CREAM); s.box(m - p - g, m + p + g, .003, OUT - .07, z0 + .002, z1 - .002, 'HeroStone', GROOVE)


def ribs(s, z0, z1, first, step, n):
    for i in range(n): a = first + step*i; rib(s, a, a + RIB, z0, z1)


def front():
    s = Side((-W, -D), (W, -D)); L = s.L; H = []; wall(s, .0, END, window(s, END/2 + .1, 1.15), ORANGE); wall(s, L - END, L, window(s, L - END/2 - .1, 1.15), ORANGE)
    for m in X: H += loggia(s, m, OPEN)
    wall(s, END, L - END, H, BROWN); top = EAVE + .7
    rib(s, END, END + PLAIN, F0 - .1, top, False); rib(s, L - END - PLAIN, L - END, F0 - .1, top, False); ribs(s, F0 - .1, top, X[0] + OPEN/2, OPEN + RIB, STACKS - 1)
    # the back: four stacks of loggias between ribs and windows
    s = Side((W, D), (-W, D)); H = []; Y = [5.4, 12.0, 19.9, 26.5]
    for m in Y: H += loggia(s, m, 2.6); [rib(s, m + q*1.3 - (.9 if q < 0 else 0.), m + q*1.3 + (.9 if q > 0 else 0.), F0 - .1, top, False) for q in (-1, 1)]
    for m in (1.7, 8.7, 23.2, L - 1.7): H += window(s, m, 1.4)
    H += window(s, L/2, 1.1, 1.2, 2.2, parts=1); wall(s, .0, L, H, BROWN)


def sides():
    """The short sides: orange brown with windows, one stack of loggias between two ribs."""
    for q in (-1, 1):
        s = Side((-W, D), (-W, -D)) if q < 0 else Side((W, -D), (W, D)); L = s.L; H = loggia(s, L/2, 3.0)
        for m in (2.4, 6.4, L - 6.4, L - 2.4): H += window(s, m, 1.5)
        wall(s, .402, L - .402, H, ORANGE); rib(s, L/2 - 2.6, L/2 - 1.5, F0 - .1, EAVE + .7, False); rib(s, L/2 + 1.5, L/2 + 2.6, F0 - .1, EAVE + .7, False)
        s.box(.012, L - .012, -.5, .0, FOOT, F0 - .34, 'HeroStone', STONE); v = np.arange(.35, F0 - .8, .62); s.box(.02, L - .02, -.02, .02, v, v + .60, 'HeroStone', STONE*1.05); x = np.array([3.2, 8.2, 13.6, 18.6]); s.box(x - 1.2, x + 1.2, .0, .05, .9, 3.4, 'Glass', DARK, skip=(4,)); s.box(np.r_[x - 1.25, x - .04, x + 1.17], np.r_[x - 1.17, x + .04, x + 1.25], .0, .09, .85, 3.45, 'HeroMetal', RAIL*1.6); s.box(np.r_[x, x] - 1.17, np.r_[x, x] + 1.17, .0, .086, np.r_[np.full(4, .854), np.full(4, 3.37)], np.r_[np.full(4, .93), np.full(4, 3.446)], 'HeroMetal', RAIL*1.6)


def shops():
    """The foot: glass between stone piers under a dark fascia, a closed wall at the back."""
    s = Side((-W, -D), (W, -D)); L = s.L; n = 8; x = np.linspace(.0, L, n + 1); s.box(.3, L - .3, -.60, -.52, .22, 3.6, 'Glass', DARK, skip=(4,)); s.box(.3, L - .3, -1.3, -1.2, .2, 3.7, 'HeroPaint', BACK, skip=(4,)); s.box(np.maximum(x - .35, .006), np.minimum(x + .35, L - .006), -.75, .006, FOOT, 3.62, 'HeroStone', STONE*1.05); s.box(.02, L - .02, -.75, -.02, FOOT, .24, 'HeroStone', STONE*.7); s.box(.018, L - .018, -.75, .12, 3.6, F0 - .34, 'HeroStone', GROOVE*.55); s.box(.1, L - .1, -1.3, -.74, 3.62, F0 - .4, 'HeroStone', STONE*.6)
    m = (x[:-1] + x[1:])/2; k = np.concatenate([m + v for v in (-1.62, -.55, .55, 1.62)]); s.box(k - .035, k + .035, -.55, -.46, .24, 3.6, 'HeroMetal', RAIL*1.8, skip=(0, 1, 4)); s.box(.3, L - .3, -.55, -.466, [.24, 2.62], [.32, 2.70], 'HeroMetal', RAIL*1.8); s.box(m - .55, m + .55, -.55, -.45, .24, .50, 'HeroMetal', RAIL*1.4); s.box(np.r_[m - .12, m + .06], np.r_[m - .06, m + .12], -.47, -.40, 1.0, 1.5, 'HeroMetal', (.6, .6, .6))
    s = Side((W, D), (-W, D)); s.box(.006, L - .006, -.5, .0, FOOT, F0 - .34, 'HeroStone', STONE*.98); d = np.array([L/2, 7., 25.]); s.box(d - .75, d + .75, .0, .06, .05, 2.5, 'HeroMetal', (.10, .09, .085)); s.box(L/2 - 1.6, L/2 + 1.6, .0, 1.3, 2.75, 2.95, 'HeroStone', TRIM)
    P = np.array([(-W, -D), (W, -D), (W, D), (-W, D)]); sg = np.sign(P)
    for o, z0, z1, tone in ((.30, F0 - .34, F0 - .10, CREAM*.97), (.10, F0 - .10, F0 - .006, TRIM), (.14, EAVE - .006, EAVE + .22, BROWN), (.02, EAVE + .22, TOP - .14, ORANGE), (.12, TOP - .14, TOP, CREAM)):
        A, I = P + sg*o, P - sg*.5
        for i in range(4): j = (i + 1) % 4; b.prism([tuple(p) for p in (I[i], A[i], A[j], I[j])], z0, z1, 'HeroStone', tone, below=True)
    b.box(-W + .4, W - .4, -D + .4, D - .4, EAVE + .02, EAVE + .2, 'HeroRoof', (.34, .33, .32)); b.box([-3.2, 7.], [3.2, 11.], [3.4, 1.], [D + .15, 5.], EAVE + .1, [TOP + 3.4, TOP + 1.2], 'HeroStone', [BROWN*.95, TRIM]); b.box([-3.4, 6.8], [3.4, 11.2], [3.2, .8], [D + .35, 5.2], [TOP + 3.4, TOP + 1.2], [TOP + 3.65, TOP + 1.4], 'HeroStone', CREAM)


def lay(): t.dice = np.random.default_rng(113); t.STONE = BROWN; front(); sides(); shops()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, FOOT, TOP); s = -W
    for m in X[:-1]: mason.hull_box(s + m + OPEN/2, s + m + OPEN/2 + RIB, -D - OUT, -D + .3, F0 - .1, EAVE + .7)
    mason.hull_box(-3.4, 3.4, 3.2, D + .35, EAVE, TOP + 3.65)
