"""Building of the Heydar Aliyev Foundation at Azneft square: two fronts of grooved honey stone that meet in a round corner tower with a drum and a silver dome; in the middle of each front a portal under a tall stone lattice.
x along the north front as seen from the avenue (to the west), y to the back (south), z up from the pavement at the tower."""
import numpy as np
from math import cos, sin, pi, tau, radians, atan2
import mason, bodies as b, stately as t, classic as c, highflats as h, girih
from faced import Side, lin

FOOT = -3.4
PLINTH, BELT1, BELT2, BELT3, FRIEZE, TOP = 1.45, 6.35, 17.3, 27.2, 31.3, 33.75                      # upper sides of the plinth and foot of each belt, top of the cornice
F2, F3, F4, F5, F6 = (8.05, 10.6), (13.3, 15.85), (18.45, 21.0), (23.7, 26.1), (28.55, 30.6)        # foot and head of the windows, floor by floor
GROUND, PORTAL, ATTIC, RIDGE = (2.05, 5.05), 34.75, 38.4, 41.2
NW, SW, NE = np.array([-25.59, -21.45]), np.array([-23.53, 20.66]), np.array([14.66, -21.45])        # OpenStreetMap: the corner of the tower and the far ends of both fronts
REST = [(15.72, -8.26), (11.66, -8.33), (13.0, 18.98), (-5.93, 19.85)]                             # the sides away from the avenues
OUT, R, BULGE = 1.3, 4.7, .85                                                                       # how far the portals stand out; radius of the tower and how far it stands out
E = (SW - NW)/np.linalg.norm(SW - NW); EN = np.array([-E[1], E[0]])                                  # along the east front (to the back), and outwards from it
PN, HN = -5.0, 6.2; PE, HE = 20.4, 4.8                                                            # middle and half width of the north portal (x) and of the east portal (metres from the corner)
STONE, PALE, WOOD, IRON, TIN = lin('cda976')*1.0, lin('d6b688')*1.0, lin('5d3b28')*.9, np.array([.035, .034, .034]), np.array([.40, .43, .46])
DARK = lin('5a4a34')*.42


def centre():
    k = (R - BULGE)/(1 - 0); a = np.array([[0., 1.], EN]); return np.linalg.solve(a, [NW[1] + k, NW@EN - k])
MID = centre()


def meet(p, d):
    """Where the tower meets the line of a front, seen from its corner p along d."""
    q = p - MID; m = q@d; return p + d*(-m + (m*m - q@q + R*R)**.5)
JN, JE = meet(NW, np.array([1., 0.])), meet(NW, E)
A0, A1 = atan2(*(JE - MID)[::-1]) % tau, atan2(*(JN - MID)[::-1]) % tau; AM = (A0 + A1)/2; HALF = (A1 - A0)/2
CUTS = np.r_[-HALF, radians(-70), radians(-60), radians(-51), radians(-29), radians(-20.5), radians(-12)]; CUTS = np.r_[CUTS, -CUTS[::-1]]
ring = lambda r, a: tuple(MID + r*np.array([cos(AM + a), sin(AM + a)]))
TOWER = [tuple(JE)] + [ring(R, a) for a in CUTS[1:-1]] + [tuple(JN)]


def pointed(u, w, top, r, n=0, grow=0.):
    """The arch of the house: round shoulders and a point."""
    k = 1 + grow/(w/2); q = [(-1, 0), (-.97, .30), (-.82, .55), (0, 1), (.82, .55), (.97, .30), (1, 0)]; return [(u + x*w/2*k, top - r + z*(r + grow*1.25)) for x, z in q]


# ---- pieces
def frame3(s): return np.r_[s.a, 0.], np.r_[s.d, 0.], np.r_[s.n, 0.]


def lace(s, a, c, z0, z1, o, size, strap=.05, deep=.05, tone=None, name='eight', floor=True):
    """A field of star pattern, its straps at o."""
    mason.here.append(frame3(s))
    try: girih.carve(girih.cells([(a, z0), (c, z0), (c, z1), (a, z1)], size, name), o, strap, deep, 'HeroStone', PALE if tone is None else tone, slope=.2, floor=floor, dark=.55, uv0=np.zeros(2))
    finally: mason.here.pop()


def cross(s, a, c, z0, z1, o, step=.30, tone=None, ground=.60):
    """A small carved field: a row of stars, each of two crossed squares, on a dark ground."""
    k = PALE*1.03 if tone is None else tone; n = max(1, round((c - a)/step)); u = a + (np.arange(n) + .5)*(c - a)/n; m, r_ = (z0 + z1)/2, min((z1 - z0)/2, (c - a)/n/2); s.box(a, c, o - .02, o, z0, z1, 'HeroStone', k*ground, skip=(4,)); q = r_*.62
    s.box(u - q, u + q, o - .01, o + .025, m - q, m + q, 'HeroStone', k, skip=(4,)); [s.plate([(x - r_*.95, m), (x, m - r_*.95), (x + r_*.95, m), (x, m + r_*.95)], o - .01, o + .035, 'HeroStone', k*1.02) for x in u]
    v = a + np.arange(1, n)*(c - a)/n; s.box(v - .025, v + .025, o - .01, o + .022, z0, z1, 'HeroStone', k, skip=(4,))


def courses(s, *a, skip=(4,), **k):
    """The grooved courses without their backs, which nobody sees."""
    old = Side.box; odd = lambda z: np.round(np.asarray(z, float)*100 - .5)/100 + .005                                    # between the whole centimetres, where no other stone ends
    Side.box = lambda s, u0, u1, o0, o1, z0, z1, *x, **y: old(s, u0, u1, o0, o1, odd(z0), odd(z1), *x, **{'skip': skip, **y})
    try: t.courses(s, *a, **k)
    finally: Side.box = old


def border(s, a, c, z0, z1, o0, o1, w, tone=None, mat='HeroStone'):
    q = PALE if tone is None else tone; s.box([a, c - w], [a + w, c], o0, o1, z0, z1, mat, q, skip=(4,)); s.box(a + w, c - w, o0, o1 - .002, [z0, z1 - w], [z0 + w, z1], mat, q, skip=(3, 4, 5))


def pane(s, m, w, f, e, r=None, o=-.24, cross=.70):
    """A brown window: two leaves below, one light above."""
    k, g = .075, .05; a, c, y = m - w/2, m + w/2, f + (e - f)*cross; s.pane(a - .02, c + .02, f - .02, e + .02, o - .03, int(t.dice.integers(0, 24))); s.box([a - .02, c - k], [a + k, c + .02], o - .05, o + g, f, e, 'HeroPaint', WOOD, skip=(0, 1, 4)); s.box(a + k, c - k, o - .05, o + g - .004, [f - .01, y - .04], [f + k + .02, y + .05], 'HeroPaint', WOOD, skip=(3, 4, 5)); s.box(m - .045, m + .045, o - .05, o + g - .012, f + k, y, 'HeroPaint', WOOD, skip=(0, 1, 4))
    if r: p, q = pointed(m, w, e, r, grow=.02), pointed(m, w, e, r, grow=-k); s.plate(p + q[::-1], o - .05, o + g - .006, 'HeroPaint', WOOD)
    else: s.box(a + k, c - k, o - .05, o + g - .006, e - k, e + .02, 'HeroPaint', WOOD, skip=(1, 3, 4, 5))


def lintel(s, m, w, e, flat=False):
    """A keystone and a stepped frame over a window."""
    s.box(m - .15, m + .15, .0, .15, e + .02, e + .62, 'HeroStone', PALE*1.02)
    for n in (-1, 1):
        x = sorted((m + n*.24, m + n*.42)); s.box(*x, .0, .115, e + .02, e + .62, 'HeroStone', PALE*.99); x = sorted((m + n*.42, m + n*(w/2 + .34))); s.box(*x, .0, .110, e + .36, e + .58, 'HeroStone', PALE); x = sorted((m + n*(w/2 + .16), m + n*(w/2 + .34))); s.box(*x, .0, .105, e - .25, e + .36, 'HeroStone', PALE)


def apron(s, m, w, f, carved=True):
    """Sill and the carved field below it."""
    s.box(m - w/2 - .14, m + w/2 + .14, -.05, .17, f - .13, f - .004, 'HeroStone', PALE*1.03); a, c = m - w/2 - .04, m + w/2 + .04; border(s, a, c, f - .72, f - .13, .0, .10, .09)
    if carved: cross(s, a + .09, c - .09, f - .63, f - .22, .075)
    s.box(m - .42, m + .42, .0, .13, f - .84, f - .73, 'HeroStone', PALE*.97)


def basket(s, m, w):
    """The iron basket before the long windows of the tower."""
    def at(f): c.balcony(s, m - w/2 - .16, m + w/2 + .16, f + .02, out=.42, high=.72, tone=PALE, rail='iron', iron=IRON, brackets_=False); v = np.linspace(m - w/2, m + w/2, 7); s.box(v - .07, v + .07, .345, .362, f + .30, f + .46, 'HeroPaint', IRON)
    return at


def shaft(s, u, o, z0, z1, r=.36, tone=None, cap=1.0):
    """An eight sided column with a foot, and a head of two rows of hanging points under a square plate."""
    k = PALE if tone is None else tone; s.box(u - r*1.45, u + r*1.45, o - r*1.45, o + r*1.45, z0, z0 + .28, 'HeroStone', k); e = z1 - cap; p = s.at(u, o); t.turn(p, [(r*1.36, z0 + .27), (r*1.36, z0 + .40), (r*1.12, z0 + .62), (r, z0 + .72), (r*.94, e - .02), (r*1.12, e), (r*1.12, e + .10), (r*.92, e + .12), (r*.96, e + .30)], 'HeroStone', k, 8)
    for i, (q, y0, y1, n) in enumerate(((1.22, e + .14, e + .46, 8), (1.66, e + .40, z1 - .20, 8))):
        for j in range(n): a = (j + .5*(i % 2))*tau/n; x, y = cos(a), sin(a); g = Side((p[0] + x*r*(q - .42) + y*r*.36, p[1] + y*r*(q - .42) - x*r*.36), (p[0] + x*r*(q - .42) - y*r*.36, p[1] + y*r*(q - .42) + x*r*.36)); L = g.L; g.plate([(0, y1), (0, y0 + (y1 - y0)*.55), (L/2, y0), (L, y0 + (y1 - y0)*.55), (L, y1)], -r*.3, r*.42, 'HeroStone', k*(1.02 - .05*i))
    t.turn(p, [(r*.9, e + .28), (r*1.05, z1 - .18)], 'HeroStone', DARK*2., 8); q = min(r*1.85, .735); s.box(u - q, u + q, o - q, o + q, z1 - .21, z1, 'HeroStone', k*1.03)


BELT = [(0, 0), (.10, .02), (.10, .30), (.20, .36), (.20, .46), (.42, .56), (.42, .70), (.30, .78), (0, .84)]
CROWN = [(0, 0), (.50, .04), (.50, .22), (.72, .34), (.72, .56), (.80, .62), (.80, .84), (0, .90)]


def breakout(s, u, z, w=.62, o=.62):
    """A belt that steps out over a column."""
    for a, x, y0, y1 in ((-.06, -.06, .0, .33), (.03, .03, .33, .47), (.17, .17, .47, .72), (.08, .08, .72, .86)): s.box(u - w - a, u + w + a, -.02, o + x, z + y0, z + y1, 'HeroStone', PALE*(1.01 if y0 else .98))


def column(s, u, o=.16, ground=True, r=.40, top=True):
    """One bay column from the ground to the frieze: a grooved foot with a slot, two tall orders, a slim one on top."""
    if ground:
        s.box(u - .78, u + .78, .0, .34, FOOT, PLINTH, 'HeroStone', PALE*.95); n = 9
        for z0, z1 in zip(np.linspace(PLINTH, BELT1, n + 1)[:-1], np.linspace(PLINTH, BELT1, n + 1)[1:]): s.box([u - .66, u + .10], [u - .10, u + .66], .0, .28, z0 + .03, z1 - .012, 'HeroStone', PALE*(1 + t.dice.normal(0, .015)), skip=(4,))
        s.box(u - .62, u + .62, .0, .20, PLINTH, BELT1, 'HeroStone', DARK*1.9, skip=(4,))
    breakout(s, u, BELT1, .60, .52); shaft(s, u, o, BELT1 + .85, BELT2, r); breakout(s, u, BELT2, .56, .56); shaft(s, u, o, BELT2 + .85, BELT3, r*.94); breakout(s, u, BELT3, .52, .54)
    if top: s.box(u - .30, u + .30, -.02, .20, BELT3 + .85, BELT3 + 1.15, 'HeroStone', PALE); s.box(u - .24, u + .24, -.02, .15, BELT3 + 1.15, FRIEZE - .45, 'HeroStone', PALE); s.box(u - .34, u + .34, -.02, .24, FRIEZE - .45, FRIEZE + .02, 'HeroStone', PALE*1.02)


def fan(s, m, w, z0, z1, n=13):
    """Wedge stones in a fan over a wide opening."""
    a = np.linspace(-1, 1, n + 1); low, high = m + a*(w/2 + .10), m + a*(w/2 + .42)
    for i in range(n): k = .10 + .02*(i % 2) + (.05 if i == n//2 else 0); s.plate([(low[i] + .012, z0), (low[i + 1] - .012, z0), (high[i + 1] - .012, z1), (high[i] + .012, z1)], .0, k, 'HeroStone', PALE*(1 + .02*(i % 2)))


def triple(s, m, w=3.75, f=GROUND[0], e=GROUND[1]):
    """The wide window of the ground floor with two stone posts."""
    x = [m - w/2 + .06, m - .92, m + .92, m + w/2 - .06]
    for a, d in zip(x, x[1:]): pane(s, (a + d)/2, d - a - .12, f, e, cross=.74)
    s.box([x[1] - .13, x[2] - .13], [x[1] + .13, x[2] + .13], -.30, -.02, f, e, 'HeroStone', PALE); s.box(m - w/2 - .2, m + w/2 + .2, -.05, .2, f - .16, f - .004, 'HeroStone', PALE*1.03); border(s, m - w/2 - .13, m + w/2 + .13, f - .002, e + .13, .0, .07, .13); fan(s, m, w, e + .14, e + .95)


def shell(s, low, first, second, top, tone=None, ext=(0, 0), fine=1.):
    """The grooved wall of one side with its openings, floor by floor."""
    k = STONE if tone is None else tone; L = s.L; kw = dict(o=.05, gap=.055, back=.62); e0, e1 = ext
    i0, i1 = .004*(e0 > -.05), .004*(e1 > -.05); t.wall(s, i0, L - i1, FOOT, PLINTH, [], o0=-.45, o1=.0, tone=k); s.box(-e0*1.9, L + e1*1.9, .0, .12, FOOT, PLINTH - .14, 'HeroStone', PALE*.93)
    for z0, z1, H, n in ((PLINTH, BELT1 + .02, low, .41), (BELT1 + .80, BELT2 + .02, first, .41), (BELT2 + .80, BELT3 + .02, second, .41), (BELT3 + .80, FRIEZE + .02, top, .38)):
        t.wall(s, i0, L - i1, z0 - .78 if z0 > 2 else z0, z1, H, tone=k*kw['back'])
        courses(s, -e0, L + e1, z0, z1 - .02, h=n*fine, o=.065, gap=.07, holes=[(m, w + .012, f - .003, e, r) for m, w, f, e, r in H], tone=k, skip=() if e1 > 0 else (4,))
    s.box(-e0*.6, L + e1*.6, -.45, .05, FRIEZE + (.016 if e1 > 0 else .02), TOP - .92, 'HeroStone', PALE)


AR = .62                                                                                  # height of the pointed arches
def flat_bays(s, singles, triples, ext=(0, 0)):
    """A straight piece of front: pairs of windows over wide ground windows."""
    w = 1.32; q = [(m, w, *F2, None) for m in singles] + [(m, w, *F3, None) for m in singles]; p = [(m, w, *F4, None) for m in singles] + [(m, w, F5[0], F5[1], AR) for m in singles]; r = [(m, w, *F6, None) for m in singles]; g = [(m, 3.75, *GROUND, None) for m in triples]
    shell(s, g, q, p, r, ext=ext); [triple(s, m) for m in triples]
    for m in singles: windows(s, m, w)
    vents(s, triples)


def vents(s, at):
    for m in at: s.box(m - 1.25, m + 1.25, .10, .125, .42, 1.12, 'HeroStone', DARK*.7); cross(s, m - 1.25, m + 1.25, .42, 1.12, .14, step=.5, ground=.12); border(s, m - 1.35, m + 1.35, .32, 1.22, .10, .18, .10)


def windows(s, m, w, long=False):
    """The five upper windows over each other."""
    for f, e in (F2, F3, F4): pane(s, m, w, f, e); lintel(s, m, w, e)
    pane(s, m, w, *F5, r=AR); t.surround(s, (m, w, *F5, AR), .13, .09, tone=PALE*1.02, key=False); cross(s, m - w/2 - .22, m + w/2 + .22, F5[1] + .20, F5[1] + .74, .085, step=.42); border(s, m - w/2 - .30, m + w/2 + .30, F5[1] + .12, F5[1] + .82, .0, .105, .08)
    pane(s, m, w, *F6); s.box(m - w/2 - .16, m + w/2 + .16, .0, .10, F6[1] + .02, F6[1] + .30, 'HeroStone', PALE)
    for i, f in enumerate((F2[0], F3[0], F4[0], F5[0], F6[0])):
        if long and i in (0, 2): basket(s, m, w)(f - .06)
        else: apron(s, m, w, f)


def tower():
    """The round corner: three windows, four columns, the drum and the dome."""
    P = TOWER; n = len(P) - 1; W = {5: 1.18, 3: 1.18}; k = n//2; wide = {k: 1.40, k - 3: 1.12, k + 3: 1.12}
    for i in range(n):
        s = Side(P[i], P[i + 1]); m, w = s.L/2, wide.get(i)
        if w is None: shell(s, [], [], [], []); continue
        g = (m, w, GROUND[0] - .1, GROUND[1], None); shell(s, [g], [(m, w, *F2, None), (m, w, *F3, None)], [(m, w, *F4, None), (m, w, *F5, AR)], [(m, w, *F6, None)]); windows(s, m, w, True); pane(s, m, w, GROUND[0] - .1, GROUND[1]); fan(s, m, w - .1, GROUND[1] + .06, GROUND[1] + .8, 7); s.box(m - w/2 - .14, m + w/2 + .14, -.05, .17, GROUND[0] - .24, GROUND[0] - .104, 'HeroStone', PALE)
        s.box(m - w/2, m + w/2, .10, .125, .42, 1.12, 'HeroStone', DARK*.7); cross(s, m - w/2, m + w/2, .42, 1.12, .14, step=.5, ground=.12); border(s, m - w/2 - .08, m + w/2 + .08, .34, 1.20, .10, .18, .08)
    for a in (-20.5, 20.5): p = np.array(ring(R*cos(radians(4.2)), radians(a))); d = np.array([-sin(AM + radians(a)), cos(AM + radians(a))]); column(Side(p - d, p + d), 1., r=.42)
    drum()


def drum():
    n = 32; r = 4.45; z0, z1 = TOP - .3, 37.15; Q = [ring(r, radians(5.625) + i*tau/n) for i in range(n)]; k = STONE*1.03
    for i in range(n):
        s = Side(Q[i], Q[(i + 1) % n]); m = s.L/2
        if i % 4 == 3:
            q = (m, .80, 34.25, 35.95, .5); t.wall(s, 0, s.L, z0, z1 - .7, [q], tone=k); pane(s, m, .80, 34.25, 35.95, r=.5, cross=.6); t.surround(s, q, .10, .08, tone=PALE*1.03, key=False); s.box(m - .5, m + .5, .0, .12, 34.11, 34.25, 'HeroStone', PALE)
        else: t.wall(s, 0, s.L, z0, z1 - .7, [], tone=k)
        if i % 4 == 1: s.box(m - .20, m + .20, .0, .10, TOP, z1 - .7, 'HeroStone', PALE)
    q = Q + [Q[0]]; round_ledge(Q, TOP - .02, [(0, 0), (.16, 0), (.16, .28), (0, .36)]); round_ledge(Q, z1 - .72, [(0, 0), (.14, .02), (.14, .26), (.30, .34), (.30, .52), (.46, .62), (.46, .78), (0, .86)])
    for i in range(n): s = Side(Q[i], Q[(i + 1) % n]); v = np.array([.25, .75])*s.L; s.box(v - .11, v + .11, .10, .27, z1 - .44, z1 - .30, 'HeroStone', PALE*.95)
    b.prism(Q, z1 - .1, z1 + .1, 'HeroRoof', TIN)
    prof = [(4.30, z1 + .08), (4.20, z1 + .6), (3.88, z1 + 1.5), (3.30, z1 + 2.5), (2.50, z1 + 3.4), (1.70, z1 + 4.0), (1.32, z1 + 4.15), (1.34, z1 + 4.4), (1.20, z1 + 4.95), (.80, z1 + 5.5), (.34, z1 + 5.8), (.14, z1 + 6.0), (.05, z1 + 8.8), (.0, z1 + 8.85)]
    t.turn(MID, prof[:12], 'HeroRoof', TIN, 32); t.turn(MID, prof[11:], 'HeroMetal', TIN*.55, 8)
    g = np.array(prof[:11])
    for j in range(8):
        a = AM + (j + .5)*tau/8; d = np.array([cos(a), sin(a)]); L = np.column_stack([MID + d*x for x in (g[:, 0] + .02)] ).reshape(2, -1).T; b.bars(np.column_stack([L[:-1], g[:-1, 1]]), np.column_stack([L[1:], g[1:, 1]]), .09, .07, 'HeroRoof', TIN*.86)
        p = MID + d*4.02; b.box(p[0] - .03, p[0] + .03, p[1] - .03, p[1] + .03, z1 + .85, z1 + 1.35, 'HeroMetal', TIN*.3)


def round_ledge(P, z, prof, tone=None):
    A = np.array(P, float); m = (A[-1] + A[0])/2; t.ledge([tuple(p) for p in np.concatenate([[m], A, [m]])], z, prof, tone=PALE if tone is None else tone)


def portal(s, twin):
    """The middle of a front. twin: two columns on each side (north), else one (east)."""
    L = s.L; m = L/2; col = [m - 4.9, m - 3.42, m + 3.42, m + 4.9] if twin else [m - 3.55, m + 3.55]; w = 3.1; k = STONE
    # wall, plinth, grooves beside the columns
    t.wall(s, .004, L - .004, FOOT, 13.5, [(m, w, .30, 6.3, None), (m, w, 7.7, 10.45, None)], tone=k*.62, o0=-.5); t.wall(s, .004, L - .004, 13.5, PORTAL - .9, [], tone=k*.62, o0=-.5)
    for a, d in ((-.05, m - 2.25), (m + 2.25, L + .05)): s.box(a, d, .0, .10, FOOT, PLINTH - .14, 'HeroStone', PALE*.93); [courses(s, a, d, z0, z1, h=.39, o=.065, gap=.07, tone=k) for z0, z1 in ((PLINTH, 11.5), (13.55, BELT3), (BELT3 + .84, FRIEZE))]
    # frame of door and window
    border(s, m - 2.25, m + 2.25,   .28, 11.5, .0, .16, .6, tone=PALE); s.box([m - 1.65, m + 1.42], [m - 1.42, m + 1.65], .0, .10, .30, 11.0, 'HeroStone', PALE*1.02); s.box(m - 1.42, m + 1.42, .0, .097, [6.3, 7.3, 10.45], [6.47, 7.71, 11.0], 'HeroStone', PALE*1.02); cross(s, m - 1.42, m + 1.42, 6.47, 7.3, .11, step=.47)
    [pane(s, m + x, .95, 7.7, 10.45, cross=.72) for x in (-1.05, 0., 1.05)]; s.box([m - .62, m + .43], [m - .43, m + .62], -.28, .02, 7.7, 10.45, 'HeroStone', PALE)
    # the way in: steps, a deep niche, a wooden door
    s.box([m - w/2 - .3, m + w/2], [m - w/2, m + w/2 + .3], -2.4, -.499, -.2, 6.65, 'HeroStone', k); s.box(m - w/2 - .3, m + w/2 + .3, -2.4, -.499, 6.3, 6.65, 'HeroStone', k*.9); s.box(m - w/2 - .3, m + w/2 + .3, -2.7, -2.4, -.2, 6.65, 'HeroStone', k); s.box(m - w/2, m + w/2, -2.41, -.0, FOOT, .75, 'HeroStep', (.42, .40, .37)); [s.box(m - w/2 - .25, m + w/2 + .25, .0, 1.42 - .34*i, FOOT if i == 0 else .15*i - .03, .15*(i + 1), 'HeroStep', (.44, .42, .39)) for i in range(4)]
    s.box(m - 1.05, m + 1.05, -2.41, -2.30, .75, 4.35, 'HeroPaint', WOOD*.8); s.box([m - .92, m + .06], [m - .06, m + .92], -2.31, -2.25, .95, 3.2, 'HeroPaint', WOOD*1.15); s.box(m - .92, m + .92, -2.31, -2.25, 3.4, 4.2, 'HeroPaint', WOOD*1.15); s.box([m - 1.32, m + 1.05], [m - 1.05, m + 1.32], -2.41, -2.22, .75, 4.62, 'HeroStone', PALE); s.box(m - 1.05, m + 1.05, -2.41, -2.224, 4.35, 4.62, 'HeroStone', PALE)
    # lower columns and the balcony ledge they carry
    for u in ([(col[0] + col[1])/2, (col[2] + col[3])/2] if twin else col): v = 1.36 if twin else .72; s.box(u - v, u + v, .0, 1.16, FOOT, PLINTH - .1, 'HeroStone', PALE*.95); s.box(u - v - .05, u + v + .05, .0, 1.22, PLINTH - .1, PLINTH + .05, 'HeroStone', PALE)
    [shaft(s, u, .58, PLINTH + .04, 11.52, .43, cap=1.25) for u in col]; x = .28; s.box(-x + .1, L + x - .1, .0, 1.12, 11.5, 12.1, 'HeroStone', PALE); s.box(-x, L + x, .0, 1.2, 12.05, 12.17, 'HeroStone', PALE*1.02)
    teeth(s, -x + .05, L + x - .05, 12.77, 1.2, .55); way = [tuple(s.at(-x + .1, -OUT + .02)), tuple(s.at(-x + .1, 1.12)), tuple(s.at(L + x - .1, 1.12)), tuple(s.at(L + x - .1, -OUT + .02))]; s.box(-x + .1, L + x - .1, -OUT + .02, 1.12, 12.15, 13.5, 'HeroStone', PALE*.96); t.ledge(way, 12.75, [(0, 0), (.42, .03), (.42, .2), (.58, .32), (.58, .62), (.50, .70), (0, .76)], tone=PALE*1.02)
    for q in (Side(way[0], way[1]), Side(way[2], way[3])): teeth(q, .1, q.L - .1, 12.77, .0, .55)
    # upper order: blocks with a slot, tall columns, slim pillars
    for i, u in enumerate([(col[0] + col[1])/2, (col[2] + col[3])/2] if twin else col):
        v = 1.22 if twin else .62; z = np.linspace(13.55, 17.35, 9); [s.box([u - v, u + .10], [u - .10, u + v], .0, .62, a + .03, d - .02, 'HeroStone', PALE*(1 + t.dice.normal(0, .015))) for a, d in zip(z, z[1:])]; s.box(u - v + .03, u + v - .03, .0, .50, 13.5, 17.35, 'HeroStone', DARK*1.9); s.box(u - v - .10, u + v + .10, .0, .74, 17.3, 17.62, 'HeroStone', PALE*1.02); breakout(s, u, BELT3 - .12, v - .02, .62)
        for q in ((-.74, .74) if twin else (0.,)): s.box(u + q - .22, u + q + .22, .0, .42, BELT3 + .74, FRIEZE - .35, 'HeroStone', PALE); s.box(u + q - .34, u + q + .34, .0, .54, FRIEZE - .4, FRIEZE + .02, 'HeroStone', PALE*1.03)
    [shaft(s, u, .36, 17.6, BELT3 - .1, .34) for u in col]
    # the stone lattice
    z0, z1, a, d = 13.6, FRIEZE - .02, m - 2.05, m + 2.05; s.box(a, d, .0, .10, z0, z1, 'HeroStone', DARK*.45); border(s, a - .17, d + .17, z0 - .03, z1, .0, .40, .17, tone=PALE*1.03); i, j = m - 1.08, m + 1.08; border(s, i - .13, j + .13, z0 + .80, z1 - .80, .09, .34, .13, tone=PALE*1.04); s.box(i, j, .10, .13, z0 + .93, z1 - .93, 'HeroStone', DARK*.16); lace(s, i, j, z0 + .93, z1 - .93, .29, 1.24, .12, .10, tone=PALE*1.02, name='eight', floor=False)
    y = np.arange(z0 + .2, z1 - .1, .40); y = z0 + .2 + (y - y[0])*(z1 - z0 - .4)/(y[-1] - y[0]); u = np.concatenate([np.full(len(y), a + .24), np.full(len(y), a + .62), np.full(len(y), d - .24), np.full(len(y), d - .62)]); v = np.concatenate([y, y, y, y]); X = np.arange(a + 1.0, d - .9, .40); u, v = np.r_[u, X, X, X, X], np.r_[v, np.full(len(X), z0 + .2), np.full(len(X), z0 + .58), np.full(len(X), z1 - .2), np.full(len(X), z1 - .58)]
    s.box(u - .135, u + .135, .09, .19, v - .135, v + .135, 'HeroStone', PALE, skip=(4,)); s.box(u - .06, u + .06, .18, .196, v - .06, v + .06, 'HeroStone', DARK*.5, skip=(0, 1, 3, 4, 5)); s.box(u - .03, u + .03, .09, .16, v - .195, v + .195, 'HeroStone', PALE*.97, skip=(0, 1, 4))
    # frieze, teeth and the high cornice
    s.box(-.068, L + .068, .0, .30, FRIEZE, PORTAL - 1.0, 'HeroStone', PALE); q = [tuple(s.at(-.08, -OUT - 1.2)), tuple(s.at(-.08, .33)), tuple(s.at(L + .08, .33)), tuple(s.at(L + .08, -OUT - 1.2))]; b.prism([q[0], q[1], q[2], q[3]], TOP - 1.2, PORTAL - .05, 'HeroStone', PALE*.98); t.ledge(q, PORTAL - .92, CROWN, tone=PALE*1.03); teeth(s, .0, L, PORTAL - .90, .33, .62)
    for g in (Side(q[0], q[1]), Side(q[2], q[3])): teeth(g, .1, g.L - .05, PORTAL - .90, .0, .62)


def teeth(s, a, c, z, o, out=.5, step=.84, high=.80):
    """Hanging stone teeth under a cornice: a block, a smaller one, a point."""
    n = max(1, round((c - a)/step)); u = a + (np.arange(n) + .5)*(c - a)/n; s.box(u - .27, u + .27, o - .02, o + out*.95, z - high*.34, z + .06, 'HeroStone', PALE*1.02, skip=(4,)); s.box(u - .19, u + .19, o - .02, o + out*.62, z - high*.70, z - high*.33, 'HeroStone', PALE*.97, skip=(1, 4)); s.box(u - .10, u + .10, o - .02, o + out*.30, z - high, z - high*.69, 'HeroStone', PALE*.93, skip=(1, 4))


def fronts():
    N = lambda x, o=0.: (x, NW[1] - o); Ea = lambda u, o=0.: tuple(NW + E*u + EN*o)
    pe = [Ea(PE + HE), Ea(PE + HE, OUT), Ea(PE - HE, OUT), Ea(PE - HE)]; pn = [N(PN - HN), N(PN - HN, OUT), N(PN + HN, OUT), N(PN + HN)]; far = float(np.linalg.norm(SW - NW)); je = float((JE - NW)@E); jn = float(JN[0])
    s = Side(tuple(SW), pe[0]); u = lambda x: far - x; flat_bays(s, [u(x) for x in (28.1, 30.9, 35.8, 38.6)], [u(29.5), u(37.2)], ext=(.004, 0)); [column(s, u(x)) for x in (33.2, 41.3)]
    s = Side(pe[3], tuple(JE)); u = lambda x: PE - HE - x; flat_bays(s, [u(x) for x in (10.2, 13.2)], [u(11.7)], ext=(0, -.052)); column(s, u(je + .55))
    s = Side(tuple(JN), pn[0]); u = lambda x: x - jn; flat_bays(s, [u(x) for x in (-15.85, -13.1)], [u(-14.3)], ext=(-.052, 0)); column(s, u(jn + .8))
    s = Side(pn[3], tuple(NE)); u = lambda x: x - PN - HN; flat_bays(s, [u(x) for x in (3.15, 5.9, 10.05, 12.75)], [u(4.5), u(11.3)], ext=(0, .064)); [column(s, u(x)) for x in (7.7, 14.0)]
    for p, twin in ((pe, False), (pn, True)):
        portal(Side(p[1], p[2]), twin)
        for i, j in ((0, 1), (2, 3)): g = Side(p[i], p[j]); shell(g, [], [], [], [], ext=(-.066, -.012) if i == 0 else (-.012, -.066)); g.box(.006, g.L - .006, -.44, .012, FRIEZE - .1, PORTAL - 1., 'HeroStone', PALE)
    run1 = [pe[3]] + TOWER + [pn[0]]; run2 = [pn[3], tuple(NE)] + REST + [tuple(SW), pe[0]]
    halves = []
    for q in (pe, pn): f = Side(q[1], q[2]); halves += [[q[0], q[1], tuple(f.at(f.L/2 - 2.24, 0.))], [tuple(f.at(f.L/2 + 2.24, 0.)), q[2], q[3]]]
    for run in (run1, run2, *halves):
        for z in (BELT1, BELT2, BELT3): t.ledge(run, z, BELT, tone=PALE)
        t.ledge(run, PLINTH - .16, [(0, 0), (.20, .02), (.20, .12), (.08, .18), (0, .2)], tone=PALE)
    for run in (run1, run2):
        t.ledge(run, TOP - .90, CROWN, tone=PALE*1.03)
        for p, q in zip(run, run[1:]): s = Side(p, q); g = [.80 if x == REST[1] else .12 if s.L > 3 else .0 for x in (p, q)]; teeth(s, g[0], s.L - g[1], TOP - .88, .05, .62, step=.84 if s.L > 3 else s.L)
    return pe, pn, run1, run2


def away():
    """The two sides away from the avenues: the same floors, pairs of windows, flat pillars."""
    P = [tuple(NE)] + REST + [tuple(SW)]; plan = {0: (2.2, 5.0, 9.6), 2: (3.0, 5.9, 11.6, 14.5, 20.3, 23.2), 3: (3.4, 6.3, 12.0, 14.9), 4: (3.4, 6.3, 11.2, 14.2)}
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); M = plan.get(i, ()); w = 1.3; mk = lambda f, r=None: [(m, w, *f, r) for m in M]
        shell(s, mk(GROUND), mk(F2) + mk(F3), mk(F4) + mk(F5, AR), mk(F6), ext=(.004 if i in (0, 1, 3) else 0, (.064, -.066, .064, 0, .064)[i]), fine=1.8)
        for m in M: [pane(s, m, w, *f) for f in (GROUND, F2, F3, F4, F6)]; pane(s, m, w, *F5, r=AR); t.surround(s, (m, w, *F5, AR), .13, .09, tone=PALE*1.02, key=False); s.box(m - w/2 - .14, m + w/2 + .14, -.05, .15, np.array([f[0] for f in (GROUND, F2, F3, F4, F5, F6)]) - .14, np.array([f[0] for f in (GROUND, F2, F3, F4, F5, F6)]) - .004, 'HeroStone', PALE)
        for a, d in zip(M, M[1:]):
            if d - a > 3.5: u = (a + d)/2; s.box(u - .30, u + .30, .0, .16, PLINTH, FRIEZE, 'HeroStone', PALE)


def attic():
    """The set back top floor with pointed windows and the grey metal roof."""
    P = [(-16.6, -13.4), (11.0, -13.4), (12.45, 18.4), (-5.9, 19.2), (-15.4, 19.65)]; n = len(P); z0, z1 = TOP - .4, ATTIC
    for i in range(n):
        s = Side(P[i], P[(i + 1) % n]); k = int(s.L//4.6) if s.L > 6 else 0; M = [x for j in range(k) for x in ((j + .5)*s.L/k - .85, (j + .5)*s.L/k + .85)]
        H = [(m, .92, TOP + 1.0, TOP + 2.95, .5) for m in M]; t.wall(s, .02, s.L - .02, z0, z1 - .7, H, tone=STONE*1.03)
        for q in H: pane(s, *q[:4], r=.5, cross=.62); t.surround(s, q, .11, .10, tone=PALE*1.03, key=False); s.box(q[0] - .62, q[0] + .62, .0, .13, q[2] - .14, q[2] - .004, 'HeroStone', PALE)
        teeth(s, .1, s.L - .1, z1 - .42, .0, .28, step=.62, high=.3)
    round_ledge(P, z1 - .72, [(0, 0), (.12, .02), (.12, .28), (.30, .36), (.30, .54), (.44, .62), (.44, .78), (0, .84)]); O = h.grown(P, .30); t.steep(O, z1 + .10, RIDGE, 5.2, 'HeroRoof', TIN, under=.14)


def lay():
    t.dice = np.random.default_rng(133); t.STONE = STONE; t.FRAME = WOOD; t.arch = pointed; girih._seed = np.random.default_rng(1914); h.plain_panes(((.070, .044, .034), (.058, .038, .031), (.084, .055, .042)))
    pe, pn, *_ = fronts(); tower(); away(); attic(); O = [tuple(SW)] + pe + TOWER + pn + [tuple(NE)] + REST; b.prism(h.grown(O, -.2), TOP - .5, TOP - .25, 'HeroRoof', (.30, .29, .27))


def hull():
    mason.hull.clear(); N = lambda x, o=0.: (x, NW[1] - o); Ea = lambda u, o=0.: tuple(NW + E*u + EN*o)
    mason.hull_prism([tuple(SW), tuple(JE)] + TOWER[1:-1:2] + [tuple(JN), tuple(NE)] + REST, FOOT, TOP); mason.hull_prism([Ea(PE + HE + .2, -.6), Ea(PE + HE + .2, OUT + 1.1), Ea(PE - HE - .2, OUT + 1.1), Ea(PE - HE - .2, -.6)], FOOT, PORTAL); mason.hull_prism([N(PN - HN - .2, -.6), N(PN - HN - .2, OUT + 1.1), N(PN + HN + .2, OUT + 1.1), N(PN + HN + .2, -.6)], FOOT, PORTAL)
    mason.hull_prism([(-16.6, -13.4), (11., -13.4), (12.4, 18.4), (-15.4, 19.6)], TOP - 1, ATTIC + 1.)
