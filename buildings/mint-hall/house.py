"""Hall with the curved glass front on Ahmad Rajabli street: grey blue glass in two bowed halves over a set-back foot of mint glass with a black belt between them, a tall eight-sided stair shaft of green glass in the middle.
x along the street as seen from it (to the south-east), y to the back (north-east), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, PLINTH, BELT, G0, FLOOR, FLOORS, LOW = -3.4, 1.0, 5.7, 6.5, 3.25, 4, .95           # stone foot, black belt, first floor of blue glass, the low row in every floor
EAVE, WINGTOP, SHAFT, CAP = G0 + FLOOR*FLOORS, G0 + FLOOR*3, 22.4, 23.6                   # edge of the front, the lower piece on the right, the shaft and its glass cap
SET = .75                                                                                 # how far the foot stands back
BLUE, MINT, FRAME, BLACK, STONE, PLASTER = lin('74829a')*.50, lin('9cc0b1')*.42, np.array([.035, .042, .055]), np.array([.016, .015, .017]), lin('b9a68a')*.85, lin('b8b5ae')*.82
A, B, C, D = np.array([-23.7, -5.2]), np.array([-3.3, -11.5]), np.array([3.3, -11.5]), np.array([21.8, -4.2])
WING = np.array([[20.2, -7.0], [23.0, -6.75], [25.8, -6.5]])
BACK = [(25.8, 1.9), (20.7, 6.), (17.1, 6.2), (18., 27.7), (-14.1, 28.8), (-15., 7.9), (-21.2, 4.4), (-23.7, -.3)]


def curve(p, c, q, n):
    v = np.linspace(0, 1, 200)[:, None]; P = (1 - v)**2*p + 2*v*(1 - v)*np.array(c) + v*v*q; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(u, L, P[:, i]) for i in (0, 1)], 1)


LEFT, RIGHT = curve(A, (-15.5, -12.2), B, 16), curve(C, (16., -12.6), D, 16)
OCT = np.array([[-3.3, -11.0], [-3.3, -12.4], [-1.7, -14.0], [1.7, -14.0], [3.3, -12.4], [3.3, -11.0]])


def ribbon(P, o0, o1, z0, z1, mat, tone, step=.0):
    """A band along a line, outside is to the right of the way."""
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]
    for i in range(len(P) - 1): e = step*(i % 2); b.prism([P[i] + m[i]*o0, P[i] + m[i]*(o1 - e), P[i + 1] + m[i + 1]*(o1 - e), P[i + 1] + m[i + 1]*o0], z0, z1 - e, mat, tone, below=True)


def blue(P, floors):
    """Grey blue glass: a high and a low row in every floor, thin bars."""
    k = G0 + FLOOR*np.arange(floors); hi = FLOOR - LOW; end = G0 + FLOOR*floors
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); L = s.L; q = lambda a, c: (1 + t.dice.uniform(a, c, floors))[:, None]
        s.box(0., L, -.10, 0., k, k + hi, 'Glazing', BLUE*q(-.22, .30), skip=(4,)); s.box(0., L, -.10, 0., k + hi, k + FLOOR, 'Glazing', BLUE*1.12*q(-.06, .06), skip=(4,)); s.box(-.028, .028, -.05, .045, G0, end, 'HeroMetal', FRAME)
        z = np.sort(np.r_[k, k + hi, end - .03]); s.box(.004, L - .004, -.05, .032, z - .026, z + .026, 'HeroMetal', FRAME); s.box(0., L, -.5, -.101, G0 - .02, end, 'HeroPaint', (.020, .024, .032), skip=(4,))
    s = Side(P[-2], P[-1]); s.box(s.L - .028, s.L + .028, -.05, .045, G0, end, 'HeroMetal', FRAME)


def foot(P, split=1):
    """Mint glass on point fittings over the stone plinth, round pillars behind it, the black belt above."""
    ribbon(P, -SET - .4, -SET + .25, FOOT, PLINTH, 'HeroStone', STONE, .004); ribbon(P, -SET - .1, -SET, PLINTH, BELT + .02, 'Glass', MINT); z = np.linspace(PLINTH, BELT, 4)
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); L = s.L; o = -SET; s.box(-.012, .012, o - .05, o + .015, PLINTH, BELT, 'HeroMetal', FRAME*.9); s.box(.0, L, o - .05, o + .010, z[1:3] - .012, z[1:3] + .012, 'HeroMetal', FRAME*.9)
        s.box(-.10, .10, o - .02, o + .045, z[1:3] - .10, z[1:3] + .10, 'HeroMetal', (.10, .10, .10))
        s.box(.0, L, o - 1.4, o - 1.3, PLINTH, BELT, 'HeroPaint', (.030, .045, .042), skip=(4,)) if i % 1 == 0 else None
        if i % 4 == 2: c = s.at(0., o - .65); a = np.arange(14)*tau/14; b.prism([tuple(c + .33*np.array([cos(v), sin(v)])) for v in a], PLINTH - .05, BELT + .1, 'HeroStone', (.62, .64, .60))
    ribbon(P, -SET - 1.4, .22, BELT, G0 - .14, 'HeroMetal', BLACK*1.5, .005); ribbon(P, -.5, .40, G0 - .14, G0 - .02, 'HeroMetal', BLACK*2.2, .005)


def front():
    blue(LEFT, FLOORS); blue(RIGHT, FLOORS); foot(LEFT); foot(RIGHT[:-2])
    for P in (LEFT, RIGHT):
        ribbon(P, -.5, .06, EAVE, EAVE + .16, 'HeroMetal', FRAME*2.5, .004); ribbon(P, -.38, -.34, EAVE + .74, EAVE + .78, 'HeroMetal', (.5, .5, .5))
        for i in range(len(P)): s = Side(P[max(i - 1, 0)], P[max(i, 1)]); u = s.L if i else .03; s.box(u - .02, u + .02, -.38, -.34, EAVE + .15, EAVE + .75, 'HeroMetal', (.5, .5, .5))
    # the lower piece on the right with its dark edge
    blue(WING, 3); s = Side(WING[0], WING[-1]); ribbon(WING, -.5, .06, WINGTOP, WINGTOP + .15, 'HeroMetal', FRAME*2.5); s.box(s.L - .16, s.L + .10, -.6, .10, FOOT, WINGTOP + .2, 'HeroMetal', BLACK*2); s.box(.0, s.L - .165, -.35, -.02, FOOT, PLINTH - .03, 'HeroStone', STONE*.96)
    z = np.linspace(PLINTH, G0 - .03, 4); s.box(.0, s.L - .16, -.10, -.03, PLINTH - .03, G0 - .03, 'Glass', MINT*.8); s.box(np.array([1.4, 2.8, 4.2]) - .03, np.array([1.4, 2.8, 4.2]) + .03, -.08, .02, PLINTH, G0 - .03, 'HeroMetal', FRAME); s.box(.0, s.L - .17, -.08, .012, z[1:] - .03, z[1:] + .03, 'HeroMetal', FRAME); s.box(.0, s.L - .2, -.6, -.101, PLINTH - .02, G0, 'HeroPaint', (.030, .045, .042), skip=(4,))
    s = Side(BACK[-1], A); s.box(.0, s.L + .05, -.4, .0, FOOT, EAVE + .15, 'HeroMetal', BLACK*2); e = Side(LEFT[0], LEFT[1]); e.box(-.12, -.03, -.5, .08, FOOT, EAVE + .165, 'HeroMetal', BLACK*2)


def shaft():
    """The stair shaft: green glass on five sides, landings and flights inside, a flared cap of steel and glass."""
    P = OCT; Z = np.linspace(3.9, SHAFT, 9); m = (0., -11.8)
    for i in range(5):
        s = Side(P[i], P[i + 1]); L = s.L; n = max(1, round(L/1.15)); s.box(0., L, -.05, .0, 3.9, SHAFT, 'Glass', MINT*(.85 + .1*(i % 2)), skip=(4,)); x = np.linspace(0, L, n + 1)[:-1]; s.box(x - .022, x + .022, -.08, .03, 3.9, SHAFT, 'HeroMetal', lin('9fb8ac')*.6); s.box(.004, L - .004, -.08, .02, Z - .02, Z + .02, 'HeroMetal', lin('9fb8ac')*.6)
        s.box(.0, L, -.36, -.30, 3.9, SHAFT, 'HeroPaint', MINT*.75, skip=(4,))
        if i in (1, 2): s.box(L*.2, L*.8, -.299, -.28, np.arange(4)*FLOOR + G0 + .5, np.arange(4)*FLOOR + G0 + 2.7, 'HeroPaint', (.03, .045, .042))
    # the cap: the panes lean out, white steel under a glass roof
    N = [np.array([.45*np.sign(p[0]), -.45 if p[1] < -12 else 0.]) for p in P]; T = [np.array([*(p + n), CAP]) for p, n in zip(P, N)]; Q = [np.array([*p, SHAFT]) for p in P]
    for i in range(5):
        n = np.cross(Q[i + 1] - Q[i], T[i] - Q[i]); n /= np.linalg.norm(n); b.quads([[Q[i], Q[i + 1], T[i + 1], T[i]]], [n], 'Glass', MINT*1.2); b.bars([Q[i], T[i], Q[i]], [T[i], T[i + 1], Q[i + 1]], .09, .09, 'HeroMetal', (.55, .60, .57))
    b.bars([Q[5], T[5]], [T[5], T[0]], .09, .09, 'HeroMetal', (.55, .60, .57)); b.prism([tuple(q[:2]) for q in T], CAP - .02, CAP + .08, 'HeroMetal', (.50, .55, .53), below=True); b.prism([tuple(p) for p in P], SHAFT - .1, SHAFT, 'HeroPaint', MINT*.6)
    b.box([-3.46, 3.29], [-3.29, 3.46], -12.3, -10.2, FOOT, BELT + .1, 'HeroStone', PLASTER*.9); q = RIGHT[-3]; b.box(q[0] - .1, 20.6, -7.1, -5.4, FOOT, G0 - .15, 'HeroStone', PLASTER*.9)
    b.box(-3.25, 3.25, -11.4, -8.5, EAVE - .6, SHAFT + .01, 'HeroStone', PLASTER)
    # the doors, the flat roof over them, the steps
    b.box(-3.28, 3.28, -12.55, -12.5, PLINTH, 3.75, 'Glass', MINT*.6); x = np.array([-3.2, -1.8, -.9, .0, .9, 1.8, 3.2]); b.box(x - .04, x + .04, -12.62, -12.46, PLINTH, 3.75, 'HeroMetal', FRAME); b.box(-3.25, 3.25, -12.61, -12.47, [PLINTH, 3.1], [PLINTH + .1, 3.2], 'HeroMetal', FRAME); b.box([-.13, .08], [-.08, .13], -12.72, -12.68, 1.9, 2.4, 'HeroMetal', (.5, .5, .5)); b.box(-3.28, 3.28, -12.29, -11.9, FOOT, 3.9, 'HeroPaint', (.03, .045, .042))
    b.box(-3.9, 3.9, -16.2, -12.0, 3.62, 3.88, 'HeroMetal', (.20, .23, .22)); b.box([-3.6, 3.45], [-3.45, 3.6], -15.8, -15.65, .5, 3.63, 'HeroMetal', (.40, .42, .41))
    k = np.arange(6); b.box(-4.2 - .0*k, 4.2, -14.4 - .32*(k + 1), -11.2 - .003*k, FOOT, PLINTH - k/6, 'HeroStep', np.outer(1 - .02*k, STONE*.8))


def plain(p, q, n, zt, holes=True, lo=.0, hi=.0):
    """A plastered side: n windows in every floor."""
    s = Side(p, q); L = s.L; k = PLINTH + .9 + np.r_[0., FLOOR*1.55 + FLOOR*np.arange(FLOORS)][:4 if zt < 18 else 5]; k = k[k + 1.7 < zt - .3]; w = 1.7; U = L*(np.arange(n) + .5)/n; e = np.r_[lo, np.c_[U - w/2, U + w/2].ravel(), L - hi]
    if n == 0: s.box(lo, L - hi, -.4, 0., FOOT, zt, 'HeroStone', PLASTER); return
    s.box(e[::2], e[1::2], -.4, 0., FOOT, zt, 'HeroStone', PLASTER)
    for u in U:
        s.box(u - w/2, u + w/2, -.4, -.003, np.r_[FOOT, k + 1.7], np.r_[k, zt - .003], 'HeroStone', PLASTER*.99); s.box(u - w/2, u + w/2, -.24, -.18, k - .02, k + 1.72, 'Glazing', BLUE*t.dice.uniform(.7, 1.2, len(k))[:, None], skip=(4,)); s.box(u - w/2, u + w/2, -.4, -.241, k - .02, k + 1.72, 'HeroPaint', (.020, .024, .032), skip=(4,)); s.box(u - .03, u + .03, -.19, -.12, k, k + 1.7, 'HeroPaint', (.7, .7, .7))
        s.box(u - w/2, u + w/2, -.19, -.125, np.r_[k, k + 1.64], np.r_[k + .06, k + 1.7], 'HeroPaint', (.7, .7, .7)); s.box(u - w/2 - .1, u + w/2 + .1, -.05, .08, k - .06, k - .004, 'HeroMetal', (.45, .45, .45))


def rest():
    H = EAVE - .5; W = [tuple(WING[-1])] + BACK
    for i, (p, q) in enumerate(zip(W, W[1:])): n = [0, 0, 0, 5, 9, 5, 0, 0][i]; plain(np.array(p), np.array(q), n, (WINGTOP if i < 2 else H) - .004*i, lo=.402 if i in (4, 5) else .05 if i == 0 else 0., hi=.0)
    b.prism([tuple(p) for p in LEFT[1:-1]*[.99, .97]] + [(-3.2, -11.2), (3.2, -11.2)] + [tuple(p) for p in RIGHT[1:-1]*[.99, .97]] + [(20.9, -4.), (16.85, 6.), (17.75, 27.5), (-13.9, 28.6), (-14.8, 7.9), (-21., 4.2), (-23.4, -.3)], EAVE - 1.1, EAVE - .85, 'HeroRoof', (.25, .25, .255))
    b.prism([(20.4, -6.6), (25.6, -6.2), (25.6, 1.8), (20.6, 5.8), (17.3, 5.9), (17.3, -4.)], WINGTOP - .6, WINGTOP - .4, 'HeroRoof', (.25, .25, .255)); s = Side((21.6, -4.4), (17.2, 6.1)); s.box(.0, s.L, -.4, .0, WINGTOP - .6, H - .01, 'HeroStone', PLASTER)
    b.box([-9., 5., 9.], [-3., 7.5, 11.5], [8., 14., 14.], [14., 16.5, 16.5], EAVE - 1., [EAVE + 1.9, EAVE + .7, EAVE + .7], 'HeroMetal', (.42, .42, .43))


def lay(): t.dice = np.random.default_rng(71); t.STONE = STONE; front(); shaft(); rest()


def hull():
    mason.hull.clear(); L = [tuple(p) for p in LEFT[::2]] + [tuple(p) for p in RIGHT[::2]] + BACK[1:]; mason.hull_prism(L, FOOT, EAVE); mason.hull_prism([tuple(p) for p in (WING[0], WING[-1])] + BACK[:2] + [(19., 0.)], FOOT, WINGTOP); mason.hull_prism([tuple(p) for p in OCT[1:5]] + [(3.3, -9.), (-3.3, -9.)], FOOT, CAP); mason.hull_box(-3.9, 3.9, -16.2, -13.9, 3.6, 4.15); mason.hull_box(-4.2, 4.2, -16.3, -13.9, FOOT, .5)
