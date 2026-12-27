"""Office tower of dark green glass on Hasan Aliyev avenue: ten glass floors with thin dark fins all the way round the front, which swings out in one wide soft curve in the middle, over a set back ground floor behind round posts; a band of brown stone carries the glass.
x along the avenue as seen from it (to the west), y to the back (south), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, UNDER, F0, FLOOR, FLOORS = -3.4, 4.7, 6.0, 3.2, 10                                  # ground, underside of the glass block, top of the stone band, floors
EAVE = F0 + FLOOR*FLOORS; TOP = EAVE + 1.1                                               # roof, its edge
W, D, FLAT, IN = 28.8, 20.6, -17.8, -14.6                                                 # half length, back, flat parts of the front, front of the ground floor
BOW, OUT = 11.5, 2.75                                                                     # half width of the curve and how far it stands out
GREEN, PALE, FIN, BROWN, CREAM, DARK = lin('1f6a54')*.50, lin('4f8c80')*.55, np.array([.040, .050, .055]), lin('8d7259')*.80, lin('d8cdb4')*.85, np.array([.016, .024, .022])
Z = F0 + FLOOR*np.arange(FLOORS); ROW = F0 + FLOOR/2*np.arange(2*FLOORS + 1)


def curve(n=24):
    """The front from left to right: flat, curve, flat."""
    r = (BOW**2 + OUT**2)/(2*OUT); a = np.arcsin(BOW/r); q = np.linspace(-a, a, n + 1); return np.array([(-W, FLAT)] + [(r*sin(v), FLAT - r*cos(v) + r - OUT) for v in q] + [(W, FLAT)])


def ribbon(P, o0, o1, z0, z1, mat, tone):
    """A band along a line, outside is to the right of the way; z0, z1 may be lists."""
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]
    for lo, hi in zip(np.atleast_1d(z0), np.atleast_1d(z1)):
        for i in range(len(P) - 1): b.prism([P[i] + m[i]*o0, P[i] + m[i]*o1, P[i + 1] + m[i + 1]*o1, P[i + 1] + m[i + 1]*o0], lo, hi, mat, tone, below=True)


def glass(s, tone, wide=1.5, bars=.03, spread=.12):
    """Two rows of panes a floor, thin bars between them, dark behind."""
    n = max(1, round(s.L/wide)); x = np.linspace(0., s.L, n + 1); i, k = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(2*FLOORS))]
    s.box(x[i], x[i + 1], -.06, .0, ROW[k], ROW[k + 1], 'Glazing', tone*(np.where(k % 2, .90, 1.06)*(1 + t.dice.uniform(-spread, spread, len(i))))[:, None], skip=(4,)); s.box(.0, s.L, -.30, -.061, F0 - .02, EAVE, 'HeroPaint', DARK, skip=(4,)); s.box(x[1:-1] - bars/2, x[1:-1] + bars/2, -.03, .02, F0, EAVE, 'HeroMetal', FIN)


def front():
    P = curve(); tone = lambda i: GREEN*1.05 + (PALE - GREEN)*.35
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); glass(s, tone(i), wide=1.45 if s.L > 3. else 9.)
    x = P[2:-2:2]; [b.prism([(p[0] + .03*cos(v), p[1] - .012 + .03*sin(v)) for v in np.arange(4)*tau/4], F0, EAVE, 'HeroPaint', FIN) for p in x]
    for k, z in enumerate(ROW[1:-1]): ribbon(P, -.02, .42 if k % 2 else .30, z - .05, z + .05, 'HeroMetal', FIN)
    ribbon(P, -.5, .10, UNDER, F0 - .16, 'HeroStone', BROWN); ribbon(P, -.5, .48, F0 - .16, F0 + .02, 'HeroStone', BROWN*1.12); ribbon(P, -.35, .50, EAVE, EAVE + .22, 'HeroMetal', FIN*1.3); ribbon(P, -.35, .06, EAVE + .22, TOP, 'HeroMetal', lin('5a6b68')*.7)


def ends():
    """The two short sides: flat dark green, thin level lines."""
    for s in (Side((-W, D), (-W, FLAT)), Side((W, FLAT), (W, D))):
        glass(s, GREEN, wide=1.6, bars=.018); s.box(.0, s.L, -.05, .07, ROW[1:-1] - .035, ROW[1:-1] + .035, 'HeroMetal', FIN); s.box(.004, s.L - .004, -.4, .08, UNDER + .006, F0 + .016, 'HeroStone', BROWN); s.box(.0, s.L, -.35, .09, EAVE, EAVE + .216, 'HeroMetal', FIN*1.3); s.box(.004, s.L - .004, -.35, .05, EAVE + .216, TOP - .004, 'HeroMetal', lin('5a6b68')*.7)
    b.box([-W - .03, W - .16], [-W + .16, W + .03], FLAT - .03, FLAT + .16, F0, EAVE, 'HeroMetal', FIN)
    b.box([-W - .03, W - .16], [-W + .16, W + .03], D - .16, D + .03, F0, EAVE, 'HeroMetal', FIN)


def back():
    s = Side((W, D), (-W, D)); n = 12; x = np.linspace(.16, s.L - .16, n + 1); s.box(.16, s.L - .16, -.4, -.008, np.r_[Z, EAVE] - np.r_[.02, np.full(FLOORS, .65)], np.r_[Z + 1.0, TOP - .008], 'HeroStone', CREAM); i, k = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(FLOORS))]
    s.box(x[i] + .45, x[i + 1] - .45, -.22, -.16, Z[k] + .98, Z[k] + 2.57, 'Glazing', GREEN*(1 + t.dice.uniform(-.2, .2, len(i)))[:, None], skip=(4,)); s.box(x[i] + .45, x[i + 1] - .45, -.395, -.221, Z[k] + 1.0, Z[k] + 2.55, 'HeroPaint', DARK, skip=(4,)); s.box(np.maximum(x - .45, .16), np.minimum(x + .45, s.L - .16), -.396, -.012, F0, EAVE - .1, 'HeroStone', CREAM*.97)
    m = np.concatenate([x[:-1] + .45 + (x[1:] - x[:-1] - .9)*q for q in (1/3, 2/3)]); s.box(np.repeat(m, FLOORS) - .025, np.repeat(m, FLOORS) + .025, -.17, -.10, np.tile(Z + 1., len(m)), np.tile(Z + 2.55, len(m)), 'HeroMetal', FIN, skip=(4,)); s.box(.12, s.L - .12, -.4, -.006, FOOT, F0 - .02, 'HeroStone', BROWN*.95); s.box([8., 27.4, 46.], [11., 30.2, 49.], -.05, .03, .02, [2.8, 2.6, 2.8], 'HeroMetal', lin('6c6f6e')*.6)


def ground():
    """The ground floor: glass behind round posts, dark underside, stone end walls."""
    s = Side((-W + .5, IN), (W - .5, IN)); L = s.L; n = 14; x = np.linspace(.0, L, n + 1); s.box(.0, L, -.12, .0, .12, UNDER, 'Glass', GREEN*.55, skip=(4,)); s.box(.0, L, -.5, -.35, .0, UNDER, 'HeroPaint', DARK, skip=(4,)); s.box(np.maximum(x - .20, .0), np.minimum(x + .20, L), -.4, .12, FOOT, UNDER, 'HeroStone', BROWN*1.05); s.box(.0, L, -.4, .07, FOOT, .14, 'HeroStone', BROWN*.8); u = np.concatenate([np.linspace(a, c, 4)[1:-1] for a, c in zip(x, x[1:])]); s.box(u - .03, u + .03, -.05, .05, .14, UNDER, 'HeroMetal', FIN); s.box(.0, L, -.05, .046, 3.05, 3.12, 'HeroMetal', FIN)
    a = np.arange(16)*tau/16; P = curve(); q = np.interp(np.linspace(-26., 26., 9), P[:, 0], P[:, 1])
    for m, y in zip(np.linspace(-26., 26., 9), q): b.prism([(m + .42*cos(v), y + 1.05 + .42*sin(v)) for v in a], FOOT, UNDER + .02, 'HeroStone', BROWN*1.12); b.prism([(m + .52*cos(v), y + 1.05 + .52*sin(v)) for v in a], FOOT, .35, 'HeroStone', BROWN*.85)
    b.prism([tuple(p) for p in np.vstack([P + (0., .3), [(W, IN - .2 + 1.), (-W, IN - .2 + 1.)]])], UNDER + .01, UNDER + .12, 'HeroPaint', (.03, .034, .034), below=True)
    b.prism([tuple(p) for p in np.vstack([P + (0., .12), [(W - .1, IN + .3), (-W + .1, IN + .3)]])], FOOT, .02, 'HeroStep', lin('8f8b84')*.7)
    for s in (Side((-W, D), (-W, IN - .3)), Side((W, IN - .3), (W, D))): s.box(.0, s.L, -.5, .0, FOOT, UNDER + .02, 'HeroStone', BROWN); v = np.arange(1.2, UNDER, .9); s.box(.01, s.L - .01, -.05, .02, v, v + .82, 'HeroStone', BROWN*1.04)
    s = Side((-W, IN), (W, IN)); b.box([-2.7, -1.25, .1, 1.45], [-1.35, -.1, 1.25, 2.6], IN - .10, IN - .04, .14, 2.9, 'Glass', GREEN*.4); b.box(-2.9, 2.9, IN - .09, IN - .01, .1, 3.0, 'HeroMetal', FIN*.8); b.box([-.28, .20], [-.20, .28], IN - .18, IN - .11, 1., 1.5, 'HeroMetal', (.55, .56, .56))


def roof():
    P = curve(); b.prism([tuple(p) for p in np.vstack([P[:1] + (.3, .3), P[1:-1] + (0., .3), P[-1:] + (-.3, .3), [(W - .3, D - .3), (-W + .3, D - .3)]])], EAVE + .05, EAVE + .25, 'HeroRoof', (.33, .33, .32))
    b.box([-14., 4.], [-3., 13.], [2., 4.], [12., 11.], EAVE + .2, [TOP + 2.6, TOP + 1.8], 'HeroStone', CREAM*.9); b.box([-14.2, 3.8], [-2.8, 13.2], [1.8, 3.8], [12.2, 11.2], [TOP + 2.6, TOP + 1.8], [TOP + 2.8, TOP + 2.0], 'HeroStone', CREAM); b.box([-22., 17., 19.5], [-20., 19., 21.5], [4., 6., 6.], [6., 8., 8.], EAVE + .24, EAVE + 1.8, 'HeroMetal', (.5, .51, .51))


def lay(): t.dice = np.random.default_rng(103); t.STONE = CREAM; front(); ends(); back(); ground(); roof()


def hull():
    mason.hull.clear(); P = curve(8); mason.hull_box(-W, W, FLAT, D, UNDER, TOP); mason.hull_prism([tuple(p) for p in P[1:-1]], UNDER, TOP); mason.hull_box(-W, W, IN, D, FOOT, UNDER); q = curve()
    for m in np.linspace(-26., 26., 9): y = float(np.interp(m, q[:, 0], q[:, 1])); mason.hull_box(m - .4, m + .4, y + .65, y + 1.45, FOOT, UNDER)
    mason.hull_box(-14., -3., 2., 12., TOP, TOP + 2.8)
