"""Wedding palace beside the raised Moscow avenue: a yellow stone house of four floors that step out over each other, a row of thirteen narrow windows, over it five round topped windows, a low gable, and large roof letters on an iron frame.
x along the avenue (to the north-west), y to the back, z up from the ground at the house. The front looks north-east to the avenue, the left side is of paler stone."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h, fonttext
from faced import Side, lin

W, D = 11.85, 15.19; FOOT, F1, F2, F3, EAVE, GABLE = -3.3, 3.75, 7.15, 10.55, 14.5, 15.55       # floors, eave, top of the low gable
IN1, IN0 = .75, 1.35                                                                           # how far the second and the ground floor stand back
S, PALE, WHITE, IRON = lin('e2c98d')*.84, lin('cfc6b0')*.82, np.array([.68, .68, .66]), np.array([.10, .10, .11]); BLUE, RED, SLATE = np.array([.025, .150, .270]), np.array([.420, .035, .030]), (.20, .195, .19)
ARCH = (2.45, 6.65, 11.85, 17.05, 21.25); SLIM = (9.25, 14.45); ROW = tuple(1.95 + 1.65*i for i in range(13))
BELT = [(0, 0), (.08, .02), (.08, .12), (.20, .20), (.20, .34), (.26, .38), (.26, .46), (0, .50)]


def gothic(s, q, tone=WHITE):
    """A round topped window with three lights and a small gable of bars in its head."""
    m, w, f, e, r = q; t.window(s, q, split=(3, 1), o=-.22, tone=tone, bar=.07); z = e - r; s.bars([(m - w/2 + .05, z - .12), (m, e - .30), (m + w/2 - .05, z - .12)], .07, .07, -.19, 'HeroPaint', tone); t.surround(s, q, .16, .05, tone=S*1.05, key=False)


def plain(s, q, split=(1, 1), cross=.70):
    """A narrow window: dark glass, a thin white frame, one bar high up."""
    m, w, f, e, _ = q; t.window(s, q, split=split, o=-.22, tone=WHITE, bar=.05); s.box(m - w/2, m + w/2, -.265, -.185, f + (e - f)*cross, f + (e - f)*cross + .07, 'HeroPaint', WHITE)


def sills(s, H, tone): [s.box(m - w/2 - .10, m + w/2 + .10, -.05, .12, f - .13, f - .005, 'HeroStone', tone) for m, w, f, _, _ in H]


def slabs(s, a, c, z0, z1, H, tone): t.courses(s, a, c, z0, z1, h=.42, o=.02, gap=.013, holes=[(m, w + .012, f - .003, e, r) for m, w, f, e, r in H], tone=tone)


def front():
    s = Side((-W, -D), (W, -D)); L = s.L; A = [(m, 1.35, F3 + .85, F3 + 3.05, .675) for m in ARCH]; B = [(m, .85, F3 + .85, F3 + 2.95, None) for m in SLIM]; R = [(m, .72, F2 + .85, F2 + 2.75, None) for m in ROW]
    t.wall(s, 0., L, F2 - .25, F3, R, tone=S*.95); t.wall(s, 0., L, F3, EAVE, A + B, tone=S*.95); slabs(s, .0, L, F2 + .30, F3 - .02, R, S); slabs(s, .0, L, F3 + .30, EAVE - .32, A + B, S)
    [gothic(s, q) for q in A]; [plain(s, q, cross=.52) for q in B]; [plain(s, q) for q in R]; sills(s, A + B, S*1.05); s.box(ROW[0] - .5, ROW[-1] + .5, -.05, .13, F2 + .70, F2 + .845, 'HeroStone', S*1.05)
    t.moulding(s, -.0, L, F3 - .05, prof=BELT, deep=.7, high=.7, tone=S*1.04); t.moulding(s, .0, L, EAVE - .32, prof=BELT, deep=1.3, high=.68, tone=S*1.05); t.moulding(s, .0, L, F2 - .26, prof=BELT, deep=.8, high=1., tone=S*1.02)
    P = [(L*.20, EAVE + .02), (L*.80, EAVE + .02), (L*.80, EAVE + .30), (L*.5, GABLE), (L*.20, EAVE + .30)]; s.plate(P, -.45, .0, 'HeroStone', S); [s.bars([p, q], .12, .14, .02, 'HeroStone', S*1.05) for p, q in (((L*.20 - .1, EAVE + .33), (L*.5, GABLE + .05)), ((L*.5, GABLE + .05), (L*.80 + .1, EAVE + .33)))]
    # the floors that stand back
    s = Side((-W + .3, -D + IN1), (W, -D + IN1)); L1 = s.L; G = [(m + d*1.0 - .3, .72, F1 + .85, F1 + 2.65, None) for m in ARCH for d in (-1, 0, 1)]; t.wall(s, 0., L1, F1 - .25, F2 - .24, G, tone=S*.95); slabs(s, .0, L1, F1 + .26, F2 - .27, G, S); [plain(s, q) for q in G]; [s.box(m - 1.95, m + 1.35, -.05, .12, F1 + .71, F1 + .845, 'HeroStone', S*1.04) for m in ARCH]; t.moulding(s, .0, L1, F1 - .26, prof=BELT, deep=.8, high=1., tone=S*1.02)
    b.box(-W + .3, W - .006, -D + .44, -D + IN1 + .1, F2 - .251, F2 - .04, 'HeroStone', S*.9); b.box(-W + .3, W - .006, -D + IN1 + .44, -D + IN0 + .1, F1 - .251, F1 - .04, 'HeroStone', S*.9)
    s = Side((-W + .3, -D + IN0), (W, -D + IN0)); G = [(m - .3, 1.7, .85, 3.0, .5) for m in ARCH if m != ARCH[2]]; C = (ARCH[2] - .3, 2.6, .12, 3.0, .7); t.wall(s, 0., L1, FOOT, F1 - .24, G + [C], tone=S*.95); slabs(s, .0, L1, .5, F1 - .27, G + [C], S*.98); [gothic(s, q) for q in G]; sills(s, G, S*1.04); m, w, f, e, r = C
    s.box(m - w/2, m + w/2, -.34, -.28, f, e, 'Glass', (.034, .040, .042)); s.box([m - w/2, m - .05, m + w/2 - .1], [m - w/2 + .1, m + .05, m + w/2], -.28, -.18, f, e, 'HeroPaint', WHITE*.8); s.box(m - w/2, m + w/2, -.28, -.185, 2.2, 2.3, 'HeroPaint', WHITE*.8); t.surround(s, C, .20, .08, tone=S*1.06, key=True); s.box(m - 2.4, m + 2.4, -.44, .95, FOOT, .115, 'HeroStep', S*.6); s.box(m - 2.4, m + 2.4, .95, 1.25, FOOT, .02, 'HeroStep', S*.56)
    e = [.0, m - w/2 - .004, m + w/2 + .004, L1]; [s.box(p, q, .0, .08, FOOT, .5, 'HeroStone', S*.75) for p, q in zip(e[::2], e[1::2])]


def flank():
    """The paler side to the south-east: pairs of windows in the two upper floors, bare stone below; the side to the neighbour and the back plain."""
    s = Side((-W, D), (-W, -D)); L = s.L; g = L/6; a, c = .0, L - .46; X = [(i + .5)*g + d for i in range(6) for d in (-1.05, 1.05)]; A = [(m, 1.25, F3 + .75, F3 + 3.05, .625) for m in X]; R = [(m, 1.15, F2 + .75, F2 + 2.75, None) for m in X]; N = [((i + .5)*g, .42, F3 + 1.7, F3 + 2.7, None) for i in range(6)]
    t.wall(s, a, c, F2 - .25, F3, R, tone=PALE*.95); t.wall(s, a, c, F3, EAVE, A + N, tone=PALE*.95); slabs(s, .0, L, F2 + .06, F3 - .02, R, PALE); slabs(s, .0, L, F3 + .02, EAVE - .32, A + N, PALE); [gothic(s, q) for q in A]; [plain(s, q, split=(3, 1)) for q in R]; [plain(s, q) for q in N]; sills(s, A + R, PALE*1.05)
    for i in range(6): m = (i + .5)*g; s.box(m - 1.9, m + 1.9, .0, .05, F2 + .10, F2 + .42, 'HeroStone', PALE*1.03)
    l = Side((-W + .3, D), (-W + .3, -D + IN0)); Q = [((i + .5)*g + .2, .6, f, f + 1.4, None) for i in range(5) for f in (1.3, F1 + 1.0)]; t.wall(l, .0, l.L - .46, FOOT, F2 - .24, Q, tone=PALE*.93); slabs(l, .0, l.L, .1, F2 - .27, Q, PALE*.98); [plain(l, q) for q in Q]; b.box(-W + .001, -W + .75, -D + .02, D - .02, F2 - .252, F2 - .03, 'HeroStone', PALE*.9); l = Side((-W + .3, -D + IN0 + .1), (-W + .3, -D + IN1)); l.box(-.3, l.L - .452, -.45, .0, F1 - .24, F2 - .25, 'HeroStone', S*.95)
    for s, n, H0 in ((Side((W, -D), (W, D)), 6, F1), (Side((W, D), (-W, D)), 5, 0.)):
        g = s.L/n; Q = [((i + .5)*g, 1.2, f + .85, f + 2.55, None) for i in range(n) for f in (.0, F1, F2, F3) if not (n == 6 and f < F2 and i == 0)]; a = .46 if n == 5 else 2.0; t.wall(s, .46, s.L - (.46 if n == 5 else 0.), F2 - .25, EAVE, [q for q in Q if q[2] > F2], tone=PALE*.93); t.wall(s, a if n == 6 else .46, s.L - (.76 if n == 5 else 0.), FOOT, F2 - .25, [q for q in Q if q[2] < F2], tone=PALE*.93); [plain(s, q, split=(2, 1)) for q in Q]; sills(s, Q, PALE)
    s = Side((W, -D + IN0 + .1), (W, D)); s.box(.0, .66, -.45, -.004, FOOT, F2 - .253, 'HeroStone', S*.93)


def roof():
    for s, o, e in ((Side((W, -D), (W, D)), .35, .0), (Side((W, D), (-W, D)), .35, .004), (Side((-W, D), (-W, -D)), .55, .008)): s.box(-.0 if e != .004 else -.345, s.L + (.0 if e != .004 else .55), -.44, o, EAVE + .001 + e, EAVE + .16 + e, 'HeroRoof', SLATE)
    b.box(-W + .4, W - .4, -D + .3, D - .4, EAVE - .4, EAVE - .1, 'HeroRoof', SLATE); s = Side((-W, -D), (W, -D)); [s.box(p, q, -.45, .0, EAVE + .003, EAVE + .30, 'HeroStone', S) for p, q in ((.46, s.L*.20 + .001), (s.L*.80 - .001, s.L - .46))]
    b.box([-6., 5.], [-2., 8.], [2., 6.], [6., 9.], EAVE - .2, [EAVE + 2.1, EAVE + 1.4], 'HeroMetal', (.42, .42, .42))


def signs():
    """ŞADLIQ and SARAYI in blue with a gap between them where the name was; RESTORAN downwards at the corner."""
    y = -D + .9; z = GABLE + .55; foot = EAVE - .12
    for m, word, w in ((-7.1, 'ŞADLIQ', 7.4), (7.1, 'SARAYI', 7.4)): fonttext.write(word, (m, y, z), (1., 0., 0.), 1.45, BLUE, out=.09, most=w)
    x = np.linspace(-10.8, 10.8, 13); b.bars([(-11., y + .16, v) for v in (z + .12, z + 1.25)], [(11., y + .16, v) for v in (z + .12, z + 1.25)], .06, .06, 'HeroPaint', IRON); b.bars([(v, y + .22, foot) for v in x], [(v, y + .22, z + 1.4) for v in x], .06, .06, 'HeroPaint', IRON); b.bars([(v, y + 1.5, foot) for v in x], [(v, y + .24, z + .9) for v in x], .05, .05, 'HeroPaint', IRON)
    s = Side((-W, D), (-W, -D)); u = s.L - .75; s.box(u - .40, u + .40, .03, .16, 4.6, 13.6, 'HeroPaint', lin('30406e')*.8); s.box(u - .1, u + .1, -.35, .04, [5., 9., 13.], [5.1, 9.1, 13.1], 'HeroPaint', IRON)
    for i, c in enumerate('RESTORAN'): p = s.at(u, .16); fonttext.write(c, (p[0], p[1], 12.62 - 1.1*i), (0., -1., 0.), .74, WHITE*1.1, out=.03, most=.6)


def lay():
    t.dice = np.random.default_rng(45); t.STONE = S; t.FRAME = WHITE; h.plain_panes(((.040, .046, .048), (.030, .036, .040), (.060, .066, .066))); front(); flank(); roof(); signs()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, -D, D, F2 - .25, EAVE + .2); mason.hull_box(-W + .3, W, -D + IN1, D, F1 - .25, F2 - .25); mason.hull_box(-W + .3, W, -D + IN0, D, FOOT, F1 - .25); mason.hull_box(-11., 11., -D + .6, -D + 1.3, EAVE + .2, GABLE + 2.)
