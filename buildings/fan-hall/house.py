"""Dark hall between Azad Humbatov and Zaur Nudiraliyev streets: like an open fan of tall blind blades of dark metal, one behind the other, with upright strips of glass in the steps between them; the long outer blade is one curved wall.
x to the east, y to the north, z up from the ground at the hall."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, SILL, TOP = -3.3, 1.2, 17.5; BAND, HEAD, EDGE = 1.35, .95, 1.0; BAR = 1.72      # height; the smooth wall and the dark band over the glass; the solid edge of a blade; distance of the bars
OUTER = [(5.2, 17.2), (-.4, 16.2), (-7.6, 12.6), (-13.7, 6.8), (-18.2, 0.)]          # the long curved blade
WEST = [(-18.2, 0.), (-12.2, -.4), (-14.2, -3.8), (-9.1, -4.6), (-11.2, -8.3), (-6.5, -8.9), (-7.1, -12.6)]      # glass, blind, glass, blind, glass, blind
SOUTH = [(-7.1, -12.6), (-3., -14.2), (1.4, -14.6), (3.5, -11.7), (6.1, -11.), (7.4, -9.7), (8.8, -7.), (13.6, -5.2), (13.6, 3.3)]
EAST = [(13.6, 3.3), (10.4, 3.3), (10.6, 7.5), (7.4, 7.1), (7.6, 12.3), (4.7, 11.5), (5.2, 17.2)]          # glass, blind, glass, blind, glass, blind
DARK, PALE, BLACK, GLASS = lin('5f5a58')*.62, lin('7b756e')*.62, np.array([.018, .018, .020]), (.030, .040, .042)


STEP = [0]                                                                 # counts the walls, so that no two tops lie in one plane


def smooth(P, n=9):
    P = [np.array(p, float) for p in P]; T = [P[1] - P[0]] + [(P[i + 1] - P[i - 1])/2 for i in range(1, len(P) - 1)] + [P[-1] - P[-2]]; o = []
    for i in range(len(P) - 1): v = np.linspace(0, 1, n)[:-1, None]; o += list((2*v**3 - 3*v**2 + 1)*P[i] + (v**3 - 2*v**2 + v)*T[i] + (3*v**2 - 2*v**3)*P[i + 1] + (v**3 - v**2)*T[i + 1])
    return o + [P[-1]]


ARC = smooth(OUTER); TIP = smooth(SOUTH[:3], 6)


def plates(s, a, c, z0, z1, n=1, tone=DARK, high=1.46, o=.03):
    """Flat metal plates with fine joints."""
    m = max(1, round((z1 - z0)/high)); z = np.linspace(z0, z1, m + 1); u = np.linspace(a, c, n + 1); A, Z = np.meshgrid(np.arange(n), np.arange(m)); A, Z = A.ravel(), Z.ravel(); s.box(u[A] + .008*(A > 0), u[A + 1] - .008*(A < n - 1), .0, o, z[Z] + .008, z[Z + 1] - .008, 'HeroMetal', tone*(1 + t.dice.normal(0, .025, len(A)))[:, None], skip=(4,))


def blind(p, q, tone=DARK, n=None):
    """A blind wall from the ground to the top."""
    s = Side(p, q); STEP[0] = (STEP[0] + 1) % 5; e = .004*STEP[0]; s.box(-.003 - e/4, s.L + .003 + e/4, -.40 - e, -.004 - e, FOOT, TOP - e, 'HeroMetal', tone*.6); plates(s, .0, s.L, .02, TOP - .02, n or max(1, round(s.L/1.6)), tone)


def strip(p, q, edge):
    """A step between two blades: glass with bars in a frame, the solid edge of the blade at the outer end (edge 0: at p, 1: at q), a dark band and a smooth wall over it."""
    s = Side(p, q); L = s.L; a, c = (EDGE, L + .02) if edge == 0 else (-.02, L - EDGE); e = (.0, EDGE) if edge == 0 else (L - EDGE, L); g1 = TOP - BAND - HEAD
    s.box(e[0] + .008*(edge == 0), e[1] - .008*(edge == 1), -.43, .0, FOOT, TOP - .022, 'HeroMetal', PALE*.6); plates(s, *e, .02, TOP - .02, 1, PALE); r = (a, c); s.box(*r, -.385, -.004, TOP - BAND, TOP - .026, 'HeroMetal', PALE*.6); plates(s, r[0] + .01, r[1] - .01, TOP - BAND + .01, TOP - .02, 1, PALE, high=2.)
    j = (L + .003, L + .36) if edge == 0 else (-.36, -.003); s.box(*j, -.50, -.03, FOOT, TOP - .031, 'HeroMetal', DARK*.7)          # the inner corner beside the glass
    s.box(*r, -.44, -.10, g1, TOP - BAND + .002, 'HeroMetal', BLACK*2.2); s.box(*r, -.40, -.02, FOOT, SILL, 'HeroMetal', DARK*.8); s.box(*r, -.48, -.42, SILL - .02, g1 + .02, 'Glass', GLASS); z = np.arange(SILL + .06, g1, BAR); s.box(*r, -.42, -.18, z - .06, z + .06, 'HeroMetal', BLACK); n = max(1, round((r[1] - r[0])/1.5)); u = np.linspace(*r, n + 1); u = np.clip(u, r[0] + .035, r[1] - .035); s.box(u - .03, u + .03, -.42, -.30, SILL, g1, 'HeroMetal', BLACK)


def lay():
    t.dice = np.random.default_rng(48); STEP[0] = 0
    for p, q in zip(ARC, ARC[1:]): blind(p, q, n=1)
    for i in (0, 2, 4): strip(WEST[i], WEST[i + 1], 0); blind(WEST[i + 1], WEST[i + 2]); strip(EAST[i], EAST[i + 1], 0); blind(EAST[i + 1], EAST[i + 2])
    for p, q in zip(TIP, TIP[1:]): blind(p, q, PALE, 1)
    for i in range(2, len(SOUTH) - 1):
        if i == 6: strip(SOUTH[i], SOUTH[i + 1], 1)
        else: blind(SOUTH[i], SOUTH[i + 1], DARK if i > 6 else PALE)
    # the door in the south step
    s = Side(SOUTH[6], SOUTH[7]); s.box(.8, 3.6, -.1, 1.5, 3.05, 3.25, 'HeroMetal', BLACK*2); s.box(.9, 3.5, -.38, -.04, .1, 3.0, 'HeroMetal', BLACK*1.5); s.box([1.0, 2.24], [2.16, 3.4], -.05, -.01, .2, 2.9, 'Glass', GLASS); s.box(.7, 3.7, -.05, 1.6, FOOT, .10, 'HeroStep', (.22, .21, .20))
    R = ring(); c = np.mean(R, 0); b.prism(inset(R, .3), TOP - .75, TOP - .42, 'HeroRoof', (.16, .155, .15)); b.box([-6., 2.], [-2.5, 5.], [2., -4.], [5., -1.], TOP - .5, TOP + .8, 'HeroMetal', (.30, .30, .30))


def ring(): return [tuple(p) for p in ARC[:-1]] + WEST[:-1] + [tuple(p) for p in TIP[:-1]] + SOUTH[2:-1] + EAST[:-1]


def inset(R, d):
    R = np.array(R); n = len(R); o = []
    for i in range(n):
        a, c = R[i] - R[i - 1], R[(i + 1) % n] - R[i]; a /= np.linalg.norm(a); c /= np.linalg.norm(c); m, k = np.array([-a[1], a[0]]), np.array([-c[1], c[0]]); o.append(R[i] + (m + k)*d/max(.35, 1 + m@k))
    return o


def hull():
    mason.hull.clear(); A = smooth(OUTER, 3); g = [tuple(p) for p in A]
    # the blades one by one: each from its west end to its east end
    B = [(WEST[1], EAST[5]), (WEST[3], EAST[3]), (WEST[5], EAST[1])]; mason.hull_prism(g + [WEST[1], EAST[5]], FOOT, TOP); mason.hull_prism([WEST[1], WEST[2], WEST[3], EAST[3], EAST[4], EAST[5]], FOOT, TOP); mason.hull_prism([WEST[3], WEST[4], WEST[5], EAST[1], EAST[2], EAST[3]], FOOT, TOP); mason.hull_prism([WEST[5], WEST[6], (1.4, -14.6), (3.5, -11.7), (7.4, -9.7), (8.8, -7.), (13.6, -5.2), (13.6, 3.3), EAST[1]], FOOT, TOP)
