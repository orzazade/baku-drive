"""Curved concrete house of the design institutes between Zardabi avenue and Moscow avenue: ten floors, the long bent side to the south with rows of cast half-round shields before the windows, a tall blank stair block before its middle, bare concrete end walls higher than the roof, the west one with one row of narrow windows, a thin mast.
x along the house (to the east), y to the back (north), z up from the yard. The front is the bent south side; from Moscow avenue one sees it together with the east end wall."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, F, N, EAVE, BLADE, TOWER = -3.3, 3.55, 10, 36.0, 38.7, 39.4          # height of a floor, floors, roof edge, end walls, stair block
SOUTH = [(-37.94, 2.43), (-30.19, -2.77), (-23.15, -5.62), (-17.91, -7.59), (-12.76, -8.99), (-3.22, -9.9), (3.4, -9.3), (10.6, -7.36), (24.6, -2.1), (37.94, 2.47)]
NORTH = [(33.19, 14.49), (20.27, 9.99), (10.74, 6.5), (3.5, 5.39), (-3.5, 4.75), (-11.23, 4.66), (-16.78, 5.77), (-24.03, 9.2), (-30.36, 13.23)]
STAIR = [(-13.3, -13.34), (-3.92, -14.49), (-3.22, -9.6), (-12.76, -8.6)]; DRUM, RD, HALL = (-3.6, 5.0), 7.35, 8.2       # the stair block, the round hall at the back: middle, radius, height
C, GLASS, FRAME = lin('cbbfa6')*.74, np.array([.040, .048, .054]), np.array([.20, .19, .17])


def curve(P):
    """A smooth line through the points, and the length along it."""
    P = [np.array(p, float) for p in P]; n = len(P); T = [P[1] - P[0]] + [(P[i + 1] - P[i - 1])/2 for i in range(1, n - 1)] + [P[-1] - P[-2]]; o = []
    for i in range(n - 1): v = np.linspace(0, 1, 17)[:-1, None]; o += list((2*v**3 - 3*v**2 + 1)*P[i] + (v**3 - 2*v**2 + v)*T[i] + (3*v**2 - 2*v**3)*P[i + 1] + (v**3 - v**2)*T[i + 1])
    Q = np.array(o + [P[-1]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return (lambda u: np.array([np.interp(u, L, Q[:, k]) for k in (0, 1)])), float(L[-1])


south, LS = curve(SOUTH); north, LN = curve(NORTH)
where = lambda x: float(np.interp(x, [south(u)[0] for u in np.linspace(0, LS, 400)], np.linspace(0, LS, 400)))
S0, S1 = where(-13.1), where(-3.5)                                         # the stair block along the front
END = 1.3; SLOT = 1.7; PIER = 1.5                                          # at both ends: the thick end wall, the dark window strip, the plain pier


def shield(s, z, w, k):
    """One cast piece of a floor: a panel with a round lower edge, a hook on its right, two small blocks under it."""
    q = w/3.2; a, c, m = .14*q, 2.0*q, 1.07*q; r = (c - a)/2; e = np.linspace(pi, tau, 11); P = [(m + r*cos(v), z + 1.55 + .92*sin(v)) for v in e] + [(c, z + 2.95), (a, z + 2.95)]; g = 1 + t.dice.normal(0, .035)
    s.plate(P, .16, .62, 'HeroStone', C*1.06*g); e = np.linspace(0, -pi/2, 5); s.plate([(c - .02, z + 2.944), (c - .02, z + 2.50), (c + .30*q, z + 2.36), (c + .34*q, z + 1.98)] + [(c + .52*q + .30*q*cos(v), z + 2.1 + .30*sin(v)) for v in e[::-1]] + [(c + .82*q, z + 2.944)], .18, .52, 'HeroStone', C*1.0*g)
    s.box([a + .1, c - .45*q], [a + .5*q, c - .05], .0, .40, z + .06, z + .34, 'HeroStone', C*.96); s.box(m - .5*q, m + .5*q, -.06, .17, z + 1.2, z + 2.7, 'HeroStone', C*.7)


def bays(a, c, n):
    """The south front between two points of the curve: spandrels, dark glass and shields on every floor over the first."""
    U = np.linspace(a, c, n + 1)
    for i in range(n):
        e = .007*(i % 2); s = Side(south(U[i]), south(U[i + 1])).part(0., np.linalg.norm(south(U[i + 1]) - south(U[i])), -e); L = s.L; z = F*np.arange(1, N) - e
        s.box(-.02, L + .02, -.45, .0, z - .42, z + .72, 'HeroStone', C*.93); s.box(.0, L, -.05, .68, z + 2.95, z + 3.12, 'HeroStone', C*1.0); s.box(.0, L, -.36, -.28, z + .71, z + 3.14, 'Glazing', (GLASS*t.dice.choice([.8, 1., 1.5], len(z))[:, None])); s.box([-.09, L*.68], [.09, L*.68 + .06], -.40, -.02, .5 + F, F*N - .4, 'HeroPaint', FRAME); s.box(.0, L, -.285, -.22, z + 1.7, z + 1.76, 'HeroPaint', FRAME)
        [shield(s, v, L, i) for v in z]
        s.box(-.02, L + .02, -.45, .02, FOOT, .9 - e, 'HeroStone', C*.86); s.box(-.02, L + .02, -.45, .0, 3. - e, F - .42 - e, 'HeroStone', C*.93); s.box([.0, L - .5], [.5, L], -.45, .0, .9 - e, 3.0 - e, 'HeroStone', C*.93); s.box(.5, L - .5, -.34, -.27, .88, 3.02, 'Glazing', GLASS); s.box(L/2 - .04, L/2 + .04, -.28, -.2, .9, 3.0, 'HeroPaint', FRAME)
        s.box(-.02, L + .02, -.45, .72, F*N - .41 - e, EAVE - e, 'HeroStone', C*1.02)


def ends(a, c, slot):
    """The plain pier and the strip of dark windows beside an end wall. a, c: along the front; slot: 1 when the strip lies at c, 0 at a."""
    m = c - SLOT if slot else a + SLOT; p, q = ((a, m), (m, c)) if slot else ((m, c), (a, m)); s = Side(south(p[0]), south(p[1])); s.box(-.03, s.L + .03, -.442, .70, FOOT, EAVE + .004, 'HeroStone', C)
    s = Side(south(q[0]), south(q[1])); z = F*np.arange(N) + .05; s.box(0., s.L, -.5, -.42, z + .95, z + 3.0, 'Glazing', GLASS*.8); s.box(0., s.L, -.55, -.12, np.append(z + 3.0, FOOT), np.append(z + F + .95, 1.0), 'HeroStone', C*.62); s.box(s.L/2 - .04, s.L/2 + .04, -.43, -.36, z + .95, z + 3.0, 'HeroPaint', FRAME)


def blade(p, q, slits=()):
    """A bare end wall: boards of the mould as fine lines, joints of the floors; it stands out over both long sides. p is the south corner on the right hand when seen from outside for the west wall."""
    s = Side(p, q); L = s.L; H = [(m, .55, F*i + 1.0 + d, F*i + 2.2 + d*.7, None) for m in slits for i in range(1, N) for d in (0., 1.35)] + [(m, .8, .9, 2.9, None) for m in slits]; t.wall(s, -1.05, L + .9, FOOT, BLADE, H, o0=-END, tone=C*.95)
    for i in range(N + 1):
        z0, z1 = (F*i + .02 if i else .02), min(F*(i + 1) - .02, BLADE - .03); t.courses(s, -1.03, L + .88, z0, z1, h=.40, o=.018, gap=.014, holes=[(m, w + .02, f - .01, e + .01, None) for m, w, f, e, _ in H], tone=C)
    for m, w, f, e, _ in H: s.box(m - w/2, m + w/2, -.40, -.34, f, e, 'Glazing', GLASS*.7)
    if slits: u = np.array([L*.36, L*.75]); s.box(u - .05, u + .05, .0, .05, .1, BLADE - .1, 'HeroStone', C*.55)


def stair():
    """The tall blank block before the middle, one strip of narrow windows on its front, the way in on its east side."""
    P = STAIR; n = [Side(P[i], P[(i + 1) % 4]) for i in range(4)]; f, e, w = n[0], n[1], n[3]; H = [(f.L*.72, .7, F*i + 1.1, F*i + 2.9, None) for i in range(1, N + 1)]; t.wall(f, 0., f.L, FOOT, TOWER, H, tone=C*.95); D = (e.L*.46, 2.4, .2, 3.0, None); t.wall(e, .46, e.L, FOOT, TOWER, [D], tone=C*.95); w.box(0., w.L - .46, -.45, .0, FOOT, TOWER, 'HeroStone', C*.95)
    for s, a, c, h in ((f, .0, f.L, H), (e, .02, e.L - .4, [D]), (w, .4, w.L - .02, [])): t.courses(s, a, c, .05, TOWER - .05, h=1.18, o=.02, gap=.02, holes=[(m, x + .02, z0, z1, None) for m, x, z0, z1, _ in h], tone=C)
    for m, x, z0, z1, _ in H: f.box(m - x/2, m + x/2, -.34, -.28, z0, z1, 'Glazing', GLASS*.8)
    m, x, z0, z1, _ = D; e.box(m - x/2, m + x/2, -.34, -.28, z0, z1, 'Glass', (.03, .036, .038)); e.box([m - x/2, m - .04, m + x/2 - .07], [m - x/2 + .07, m + .04, m + x/2], -.28, -.2, z0, z1, 'HeroMetal', FRAME*.4); e.box(m - 2., m + 2., -.05, 2.2, 3.25, 3.5, 'HeroStone', C); e.box(m - 1.9, m + 1.9, -.44, 2.0, FOOT, .195, 'HeroStep', C*.8); e.box(m - 1.9, m + 1.9, 2.0, 2.35, FOOT, .03, 'HeroStep', C*.76)
    q = Side(P[2], P[3]); q.box(.47, q.L - .47, -.45, .0, EAVE - .6, TOWER - .004, 'HeroStone', C*.95); b.prism([np.array(p)*.97 + np.mean(P, 0)*.03 for p in P], TOWER - .7, TOWER - .4, 'HeroRoof', (.25, .24, .23))


def rear():
    """The north side: glass in bands and upright concrete slats; the low round hall before it."""
    n = 40; U = np.linspace(1.0, LN - 1.0, n + 1); z = F*np.arange(N)
    for i in range(n):
        e = .007*(i % 2); s = Side(north(U[i]), north(U[i + 1])); L = s.L; s.box(-.02, L + .02, -.45 - e, -e, np.append(z[1:] - .5, [FOOT, F*N - .4]) - e, np.append(z[1:] + .85, [.95, EAVE]) - e, 'HeroStone', C*.92); s.box(.0, L, -.36, -.28, z + .84, z + F - .49, 'Glazing', (GLASS*t.dice.choice([.8, 1., 1.6], N)[:, None])); s.box(-.13, .13, -.40, .62, .0, EAVE - .02, 'HeroStone', C*1.04)
    x, y = DRUM; a = np.linspace(-.05, pi + .05, 25); p = lambda v, r=RD: (x + r*cos(v), y + r*sin(v))
    for i, (v, w) in enumerate(zip(a, a[1:])): e = .007*(i % 2); s = Side(p(v), p(w)); L = s.L; s.box(-.02, L + .02, -.4, -e, np.array([FOOT, 3.5, 6.9]) - e, np.array([.8, 4.5, HALL]) - e, 'HeroStone', C*.95); s.box(0., L, -.34, -.27, [.79, 4.49], [3.51, 6.91], 'Glazing', GLASS); s.box(-.07, .07, -.35, .12, .0, HALL - .02, 'HeroStone', C)
    b.prism([p(v, RD - .3) for v in a], HALL - .6, HALL - .35, 'HeroRoof', (.25, .24, .23))


def roof():
    k = [south(u) for u in np.linspace(.6, LS - .6, 30)] + [north(u) for u in np.linspace(.6, LN - .6, 30)]; m = lambda P, q, n: [np.array(p) for p in P]
    P = [np.array(p) + (0, .3) for p in k[:30]] + [np.array(p) - (0, .3) for p in k[30:]]; b.prism(P, EAVE - .9, EAVE - .55, 'HeroRoof', (.25, .24, .23)); b.box([-26., 14.], [-19., 22.], [-1.5, 0.], [3.5, 5.], EAVE - .6, EAVE + 1.9, 'HeroStone', C*.9)
    x, y, z, h = -14.8, -3.4, EAVE - .56, 8.; r = .28; A = [(x + r*cos(v), y + r*sin(v)) for v in (.3, .3 + tau/3, .3 + 2*tau/3)]; L = np.linspace(z, z + h, 11)
    b.bars([(*p, z) for p in A], [(*p, z + h) for p in A], .06, .06, 'HeroMetal', (.35, .35, .35)); [b.bars([(*A[i], L[j])], [(*A[(i + 1) % 3], L[j + 1])], .035, .035, 'HeroMetal', (.35, .35, .35)) for j in range(10) for i in range(3)]
    b.bars([(x - 1.2, y, z + h - 1.2), (x - .9, y + .3, z + h - 2.6)], [(x + 1.2, y, z + h - 1.2), (x + .9, y + .3, z + h - 2.6)], .05, .05, 'HeroMetal', (.35, .35, .35)); [b.box(x + d - .10, x + d + .10, y - .1, y + .1, z + h - 2., z + h - .3, 'HeroMetal', (.55, .55, .55)) for d in (-1.2, 1.2)]
    b.bars([(x, y, z + h - .1)]*3, [(x - 4., y + 2., z + .3), (x + 3.5, y + 3., z + .3), (x + 1., y - 3.8, z + .3)], .02, .02, 'HeroMetal', (.3, .3, .3))


def lay():
    t.dice = np.random.default_rng(44); t.STONE = C; e = END - .1; bays(e + SLOT + PIER, S0, 7); bays(S1, LS - e - SLOT - PIER, 13); ends(e, e + SLOT + PIER, 0); ends(LS - e - SLOT - PIER, LS - e, 1); s = Side(south(S0 - .1), south(S1 + .1)); s.box(0., s.L, -.5, -.05, FOOT, EAVE - .011, 'HeroStone', C*.9)
    blade(NORTH[-1], SOUTH[0], slits=(7.6,)); blade(SOUTH[-1], NORTH[0]); stair(); rear(); roof()


def hull():
    mason.hull.clear(); U = np.linspace(0, LS, 9); V = np.linspace(0, LN, 9); c = [np.array([south(u), north(LN - v)]) for u, v in zip(U, V)]
    for i in range(8): mason.hull_prism([tuple(c[i][0]), tuple(c[i + 1][0]), tuple(c[i + 1][1]), tuple(c[i][1])], FOOT, EAVE)
    mason.hull_prism(STAIR, FOOT, TOWER); x, y = DRUM; mason.hull_prism([(x + RD*cos(v), y + RD*sin(v)) for v in np.linspace(0, pi, 9)], FOOT, HALL)
    for p, q in ((NORTH[-1], SOUTH[0]), (SOUTH[-1], NORTH[0])): s = Side(p, q); mason.hull_prism([tuple(s.at(-1.05, .0)), tuple(s.at(s.L + .9, .0)), tuple(s.at(s.L + .9, -END)), tuple(s.at(-1.05, -END))], FOOT, BLADE)
