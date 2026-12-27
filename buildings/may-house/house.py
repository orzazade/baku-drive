"""Rich old house of 1896 on 28 May street 7: a middle of three bays between fluted columns under a curved gable, a long iron balcony, wings with grooved stone, a tin roof with round dormers, shops below.
x to the right of the front (south-west), y to the back, z up from the pavement. The parts come from kit/stately.py; what is richer is here."""
import numpy as np
from math import pi, sin, cos, tau
import mason, bodies as b, stately as t
from faced import Side, lin

HX, HY, FOOT = 13.5, 21.3, -3.2                        # half the front, half the depth, way 206867496
PX, OUT, BAY = 6.15, .35, 4.0                          # half the middle, how far it stands forward, one bay of it
FLOOR, SLAB, MID, TOP, EAVE = 5.3, 5.55, 11.0, 14.25, 17.0
t.STONE = np.array([.410, .325, .205]); t.FRAME = np.array([.66, .66, .64])
S, FINE, TIN, IRON, CLOTH, WOOD = t.STONE, np.array([.44, .36, .24]), np.array([.150, .205, .235]), np.array([.022, .022, .024]), np.array([.018, .017, .02]), np.array([.10, .045, .022])
BAND = [(0, 0), (.07, .03), (.07, .16), (.20, .24), (.20, .36), (0, .42)]; LOW = [(0, 0), (.10, .03), (.10, .14), (.22, .22), (.22, .34), (0, .40)]
EDGE = [(0, 0), (.10, .02), (.10, .22), (.24, .30), (.24, .40), (.62, .46), (.62, .66), (.74, .78), (.74, .88), (0, .95)]


def ball(s, u, z, o, r, tone, n=7): t.turn(s.at(u, o), [(0, z - r), (r*.8, z - r*.6), (r, z), (r*.8, z + r*.6), (0, z + r)], 'HeroStone', tone, n)


def garland(s, a, c, z, sag, r=.095, o=.05, first=True):
    """A hanging row of fruit, thick in the middle, with a knot at each end."""
    n = max(9, int((c - a)/.13)); v = np.linspace(-1, 1, n)
    for i, q in enumerate(v if first else v[1:], 0 if first else 1): ball(s, (a + c)/2 + q*(c - a)/2, z - sag*(1 - q*q), o, r*(.62 + .5*(1 - q*q))*(1.1 if i % 2 else .9), FINE)
    for u in (a, c)[0 if first else 1:]: ball(s, u, z + .02, o, r*1.25, FINE); s.plate([(u - .05, z), (u + .05, z), (u + .08, z - .42), (u, z - .5), (u - .08, z - .42)], 0., .06, 'HeroStone', FINE)


def fluted(s, u, z0, z1, r=.40, o=.12):
    """A tall column: smooth and ringed below, fluted above, a head of two rows of leaves."""
    at = s.at(u, o); h = z1 - z0; low = z0 + h*.27; s.box(u - .56, u + .56, 0., o + .56, z0 - .02, z0 + .42, 'HeroStone', FINE); t.turn(at, [(.52, z0 + .41), (.54, z0 + .50), (.50, z0 + .58), (.44, z0 + .62), (.47, z0 + .70), (r + .02, z0 + .78), (r + .02, low - .34), (r + .06, low - .30), (r + .06, low - .02), (r + .09, low + .02), (r + .09, low + .10), (r - .02, low + .16)], 'HeroStone', FINE, 24)
    n = 40; a = np.arange(n)*tau/n; k = np.where(np.arange(n) % 2, r*.87, r*.97); cap = z1 - .78; mid = low + (cap - low)*.52
    for p, q, g in ((low + .12, mid, 1.), (mid + .14, cap, .94)): b.prism([(at[0] + d*g*cos(v), at[1] + d*g*sin(v)) for d, v in zip(k, a)], p, q, 'HeroStone', FINE)
    t.turn(at, [(r*.9, mid - .02), (r + .05, mid), (r + .05, mid + .13), (r*.9, mid + .16)], 'HeroStone', FINE, 24); t.turn(at, [(r*.88, cap - .05), (r + .03, cap - .03), (r + .03, cap + .03), (r*.84, cap + .06), (r*.86, cap + .4), (r*1.1, z1 - .14)], 'HeroStone', FINE, 24)
    for m, z, up, w in ((10, cap + .04, .30, .17), (10, cap + .26, .34, .16)):
        for v in (np.arange(m) + (.5 if z > cap + .1 else 0))*tau/m: d = np.array([cos(v), sin(v)]); P = [(*(np.array(at) + d*(r*.86 + e)), z + q) for e, q in ((.02, 0), (.05, up*.7), (.13, up), (.15, up*.86))]; [b.bars(np.array(P[i:i + 1]), np.array(P[i + 1:i + 2]), w - .008*i, .05, 'HeroStone', FINE*1.04) for i in range(3)]
    s.box(u - .54, u + .54, 0., o + .54, z1 - .14, z1, 'HeroStone', FINE)


def bow(s, m, w, z, rise, out=.42, th=.26, body=True):
    """A flat curved gable: a ledge, an arc over it, an oval with leaves inside."""
    r = (w*w/4 + rise*rise)/(2*rise); e = np.arcsin(w/2/r); A = np.linspace(-e, e, 15); p = lambda q: [(m + (r + q)*sin(v), z + (r + q)*cos(v) - (r - rise)) for v in A]; s.box(m - w/2 - .06, m + w/2 + .06, 0., out*.8, z - .12, z + .04, 'HeroStone', FINE); P, Q, R = p(0), p(th*.55), p(th)
    for (L, M, o) in ((P, Q, out*.82), (Q, R, out)): [s.plate([L[i], L[i + 1], M[i + 1], M[i]], 0., o, 'HeroStone', FINE) for i in range(14)]
    s.plate([(m - w/2, z + .03)] + P[1:-1] + [(m + w/2, z + .03)], 0., .06, 'HeroStone', S); s.disc(m, z + rise*.52, .19, .05, .22, 'HeroStone', FINE*1.05, 18, r2=.27)
    for k in (-1, 1):
        for i in range(5): x = m + k*(.30 + i*.19); ball(s, x, z + .10 + (rise - .2)*(1 - (abs(x - m)/(w/2))**2)*.42, .07, .10 - .010*i, FINE)


def rail(s, a, c, z, o, h=1.05):
    """Iron railing: two rails, a net of crossed bars and scrolls in every second field."""
    s.box(a, c, o - .035, o + .035, z + h - .05, z + h, 'HeroWood', WOOD*1.3); s.box(a, c, o - .015, o + .015, z + .08, z + .12, 'HeroPaint', IRON); n = max(1, round((c - a)/1.05)); X = np.linspace(a, c, n + 1)
    s.box(X - .02 + .04*(np.arange(n + 1) == 0) - .0, X + .02 - .0*(np.arange(n + 1) == n), o - .02, o + .02, z, z + h - .04, 'HeroPaint', IRON)
    for i in range(n):
        p, q = X[i] + .03, X[i + 1] - .03; w = q - p; y0, y1 = z + .12, z + h - .06; H = y1 - y0
        if i % 2 and w > .5:          # four curls and an oval
            for sx in (-1, 1):
                for sz in (-1, 1): v = np.linspace(0, 1.55*tau, 15); g = np.linspace(1, .16, 15)*min(w, H)*.235; s.bars([(p + w/2 + sx*(w*.25 - .0) + sx*d*cos(k), y0 + H/2 + sz*H*.25 + sz*d*sin(k)) for k, d in zip(v, g)], .026, .022, o, 'HeroPaint', IRON)
        else:
            m = max(2, round(w/.2)); u = np.linspace(p, q, m + 1); k = H/2
            for e in range(m): s.bars([(u[e], y0), (u[e + 1], y0 + k), (u[e], y1)], .018, .016, o - .004, 'HeroPaint', IRON); s.bars([(u[e + 1], y0), (u[e], y0 + k), (u[e + 1], y1)], .018, .016, o + .012, 'HeroPaint', IRON)


def balcony(s, a, c, z, deep, brackets=(), cut=0.):
    """A stone slab on brackets with a railing round three sides. z: the top of the slab."""
    s.box(a, c, 0., deep, z - .13, z, 'HeroStone', S*.97); s.box(a + .07, c - .07, -.02, deep - .08, z - .25, z - .13, 'HeroStone', S*.93); rail(s, a + .06, c - .06, z, deep - .07)
    for u, k in ((a + .06, -1), (c - .06, 1)): p, q = s.at(u, deep - .10), s.at(u, .02); r = Side(q, p) if k < 0 else Side(p, q); rail(r, .02, r.L - .02, z, 0.)
    for u in brackets:
        s.plate([(u - .15, z - .24), (u - .15, z - 1.0), (u + .15, z - 1.0), (u + .15, z - .24)], 0., .16, 'HeroStone', FINE); s.box(u - .13, u + .13, .15, deep*.72, z - .48, z - .24, 'HeroStone', FINE); s.box(u - .12, u + .12, .15, deep*.45, z - .72, z - .47, 'HeroStone', FINE); ball(s, u, z - .84, .18, .12, FINE)


def shop(s, m, w, door=False, awning=False, h=4.15):
    """A shop front in its opening: one hall behind the glass."""
    a, c, o = m - w/2, m + w/2, -.42; s.box(a, c, o - .10, o + .12, FOOT, .42 if not door else .06, 'HeroStone', S*.7); f = .42 if not door else .06; s.box(a, c, o - .07, o - .04, f, h, 'Glass', np.array([.030, .032, .034])); g = [a, c - .07] + ([m - .75, m + .68, m - .035] if door else [m - .035]); g = np.array(g); s.box(g, g + .07, o - .04, o + .04, f, [h]*len(g), 'HeroPaint', IRON*1.6); s.box(a, c, o - .04, o + .036, 2.75, 2.83, 'HeroPaint', IRON*1.6); s.box(a, c, o - .04, o + .036, h - .09, h, 'HeroPaint', IRON*1.6); s.box(a, c, o - .04, o + .036, f, f + .08, 'HeroPaint', IRON*1.6)
    if door: s.box([m - .13, m + .10], [m - .10, m + .13], o + .04, o + .10, .95, 1.55, 'HeroPaint', np.array([.4, .32, .16]))
    if awning: t.moulding(s, a + .02, c - .02, h - .02, [(0, -.06), (.86, -.80), (.86, -1.02), (.9, -1.02), (.9, -.75), (0, 0)], 1., 1., 'HeroPaint', CLOTH, o=-.2)
    return (m, w, .0, h, None)


def lamp(s, u, z=3.55):
    """A small light on a pier."""
    s.box(u - .06, u + .06, 0.05, .11, z - .1, z + .1, 'HeroPaint', IRON); s.box(u - .05, u + .05, .11, .20, z - .16, z + .16, 'Lamp', np.array([.80, .70, .52]))


def pane(s, h, split, **k): t.window(s, h, k=int(t.dice.integers(0, 24)), split=split, o=-.20, bar=.055, **k)


def middle():
    s = Side((-PX, -HY - OUT), (PX, -HY - OUT)); L = s.L; M = [L/2 + i*BAY for i in (-1, 0, 1)]; C = [L/2 + i*BAY for i in (-1.5, -.5, .5, 1.5)]; C[0] += .28; C[3] -= .28; C = np.array(C); BACK = -.80
    H = [shop(s, m, 2.55, door=i == 2, awning=i == 0) for i, m in enumerate(M)]; t.wall(s, 0, L, FOOT, FLOOR, [(m, w, FOOT, x, r) for m, w, f, x, r in H], o0=BACK); t.courses(s, .003, L - .003, .75, 4.72, .44, .10, .06, H); e = np.array([0.] + [x for m in M for x in (m - 1.275, m + 1.275)] + [L]); s.box(e[::2] + .002, e[1::2] - .002, 0., .16, FOOT, .72, 'HeroStone', S*.85); s.box(0, L, 0., .12, 4.74, FLOOR - .12, 'HeroStone', FINE*.98)
    for u in C[1:3]: lamp(s.part(0, L, .10), u)
    # first floor: a door between small columns under a curved gable in each bay
    D = [(m, 1.35, SLAB, 9.0, None) for m in M]; W = [(m + k*.88, .98, 11.25, 13.55, None) for m in M for k in (-1, 1)]; t.wall(s, 0, L, FLOOR, MID, D, o0=BACK); t.wall(s, 0, L, MID, EAVE + .9, W, o0=BACK); K = [(m, 2.95, SLAB, 9.95, None) for m in M] + [(m + k*.88, 1.3, 11.2, 13.75, None) for m in M for k in (-1, 1)]; t.courses(s, .003, L - .003, SLAB + .5, 14.2, .43, .035, .03, K)
    for d in D:
        m = d[0]; pane(s, d, (2, 3)); t.surround(s, d, .16, .07, tone=FINE, key=False)
        for k in (-1, 1): x = m + k*1.13; s.box(x - .24, x + .24, 0., .34, SLAB, SLAB + .75, 'HeroStone', FINE); t.column(s, x, .17, SLAB + .74, 9.24, .15, FINE, 14)
        s.box(m - 1.42, m + 1.42, 0., .30, 9.24, 9.42, 'HeroStone', FINE); s.box(m - 1.36, m + 1.36, 0., .24, 9.42, 9.86, 'HeroStone', S); s.plate([(m + x, 9.64 + z) for x, z in ((-1.1, 0), (-1., -.12), (1., -.12), (1.1, 0), (1., .12), (-1., .12))], .235, .29, 'HeroStone', FINE); bow(s, m, 3.0, 10.0, .82)
        for k in (-1, 1): w = (m + k*.88, .98, 11.25, 13.55, None); pane(s, w, (2, 2)); t.surround(s, w, .12, .055, tone=FINE, key=False); s.box(w[0] - .62, w[0] + .62, 0., .10, 11.09, 11.242, 'HeroStone', FINE)
        # little figure on a bracket between the two windows: only its mass
        s.plate([(m - .17, 11.6), (m + .17, 11.6), (m + .20, 13.4), (m - .20, 13.4)], 0., .10, 'HeroStone', FINE); s.box(m - .22, m + .22, 0., .22, 13.4, 13.56, 'HeroStone', FINE); ball(s, m, 13.18, .15, .15, FINE, 10); ball(s, m, 12.86, .13, .19, FINE, 10); s.plate([(m - .13, 12.8), (m - .07, 12.0), (m + .07, 12.0), (m + .13, 12.8)], .09, .22, 'HeroStone', FINE)
        garland(s, m - 1.25, m, 15.42, .34); garland(s, m, m + 1.25, 15.42, .34, first=False); s.box(m - .62, m + .62, 0., .06, 14.32, 14.40, 'HeroPaint', IRON)
    for u in C:
        fluted(s, u, SLAB, 14.25); s.box(u - .50, u + .50, 0., .50, 14.25, 14.46, 'HeroStone', FINE); s.box(u - .44, u + .44, 0., .44, 14.46, EAVE - .94, 'HeroStone', S); ball(s, u, 15.65, .46, .17, FINE, 10); s.plate([(u - .2, 15.5), (u - .1, 14.75), (u + .1, 14.75), (u + .2, 15.5)], .43, .56, 'HeroStone', FINE); ball(s, u, 15.35, .47, .16, FINE, 10)
    t.moulding(s, 0., L, 14.26, BAND, .8, .5, tone=FINE); ledges(s, 0, L, C); balcony(s, .02, L - .02, SLAB, 1.35, C)
    crown(s, L/2); urn = lambda u: t.turn(s.at(u, .02), [(.30, 18.2), (.30, 18.32), (.14, 18.40), (.20, 18.55), (.36, 18.9), (.40, 19.06), (.30, 19.12), (0, 19.16)], 'HeroStone', FINE, 16)
    for u in C: s.box(u - .46, u + .46, -.5, .42, EAVE - .02, 18.0, 'HeroStone', FINE); s.box(u - .52, u + .52, -.56, .48, 18.0, 18.2, 'HeroStone', FINE)
    for u in C[[0, 3]]: urn(u)
    for a, c in ((C[0] + .46, C[1] - .46), (C[2] + .46, C[3] - .46)): s.box(a, c, -.42, .10, EAVE - .03, 17.86, 'HeroStone', S); s.box(a, c, -.48, .18, 17.86, 18.02, 'HeroStone', FINE)
    for u, d in ((0., 1), (L, -1)): p = Side(s.at(0, -OUT), s.at(0, 0)) if d > 0 else Side(s.at(L, 0), s.at(L, -OUT))


def ledges(s, a, c, over=()):
    """The main cornice with small teeth, stepping forward over the columns."""
    z = EAVE - .95; t.moulding(s, a, c, z, EDGE, 1., 1., tone=FINE)
    for u in over: t.moulding(s, u - .50, u + .50, z - .006, EDGE, 1.12, 1.012, tone=FINE, o=.42)
    n = int((c - a)/.34); u = a + (np.arange(n) + .5)*(c - a)/n; u = np.array([x for x in u if all(abs(x - v) > .62 for v in over)]); s.box(u - .085, u + .085, .05, .52, z + .26, z + .44, 'HeroStone', FINE)


def crown(s, m):
    """The curved gable with its round topped window, scrolls at the sides, a shield in the broken arc."""
    h = (m, 1.15, 17.3, 19.75, .575); a, c = m - 1.25, m + 1.25; t.wall(s, a, c, EAVE - .02, 20.3, [h], o0=-.7, o1=.16); q = s.part(0, s.L, .16); pane(q, h, (2, 3)); t.surround(q, h, .15, .06, tone=FINE)
    for k in (-1, 1):
        x = m + k*.98; q.box(x - .19, x + .19, 0., .16, 17.2, 20.0, 'HeroStone', FINE); q.box(np.array([x - .12, x - .03, x + .06]), np.array([x - .06, x + .03, x + .12]), .155, .20, 17.6, 19.6, 'HeroStone', FINE*1.04); q.box(x - .25, x + .25, 0., .24, 20.0, 20.22, 'HeroStone', FINE); q.box(x - .25, x + .25, 0., .24, 17.0, 17.2, 'HeroStone', FINE)
        v = np.linspace(0, pi/2, 9); s.plate([(m + k*1.24, EAVE - .02)] + [(m + k*(1.26 + 1.35*(1 - sin(w))), EAVE + 2.3 - 1.75*cos(w)) for w in v][::1] + [(m + k*1.24, EAVE + 2.3)], -.5, .10, 'HeroStone', S)
        for u, z, r in ((m + k*2.38, EAVE + .62, .36), (m + k*1.42, EAVE + 2.25, .24)):
            w = np.linspace(0, 1.6*tau, 21); g = np.linspace(1, .15, 21)*r; s.disc(u, z, r + .04, -.42, .13, 'HeroStone', S, 20); C = [(u - k*d*cos(e), z + d*sin(e)) for e, d in zip(w, g)]; [s.bars(C[i:i + 2], .085, .08, .16 + .002*(i % 3), 'HeroStone', FINE) for i in range(20)]
        # the two horns of the broken arc
        A = np.linspace(.42, 1.42, 9); P = lambda R: [(m + k*(R*sin(e)), 20.05 + (R - .45)*cos(e)*.9) for e in A]; L0, L1, L2 = P(1.52), P(1.70), P(1.86); [q.plate([X[i], X[i + 1], Y[i + 1], Y[i]], -.75, o, 'HeroStone', FINE) for X, Y, o in ((L0, L1, .26), (L1, L2, .40)) for i in range(8)]
    B = np.linspace(-1.42, 1.42, 19); q.plate([(m + 1.53*sin(e), 20.05 + 1.08*cos(e)*.9) for e in B], -.72, .03, 'HeroStone', S); q.disc(m, 20.75, .36, .02, .24, 'HeroStone', FINE, 20, r2=.46); q.disc(m, 20.75, .24, .23, .30, 'HeroStone', FINE*1.05, 18, r2=.33)
    for k in (-1, 1): garland(q, *sorted((m + k*.38, m + k*.98)), 20.62, .16, .07); ball(q, m + k*.2, 21.22, .12, .16, FINE)
    ball(q, m, 21.36, .12, .22, FINE, 10)


def wing(k):
    """A wing of two windows to a floor, a balcony to each floor, two shops."""
    s = Side((-HX, -HY), (-PX, -HY)) if k < 0 else Side((PX, -HY), (HX, -HY)); L = s.L; M = [L*.25, L*.75]; H = [shop(s, m, 2.35, door=(i == 0) == (k > 0), awning=k < 0 and i == 1) for i, m in enumerate(M)]
    t.wall(s, 0, L, FOOT, FLOOR, [(m, w, FOOT, x, r) for m, w, f, x, r in H], o0=-.45); t.courses(s, .006, L - .006, .75, 4.72, .44, .08, .06, H); e = np.array([0.] + [x for m in M for x in (m - 1.175, m + 1.175)] + [L]); s.box(e[::2] + .002, e[1::2] - .002, 0., .14, FOOT, .72, 'HeroStone', S*.85); s.box(0, L, 0., .10, 4.74, FLOOR - .12, 'HeroStone', FINE*.98); lamp(s.part(0, L, .08), L/2)
    i = 0 if k < 0 else 1; A = [(m, 1.32, SLAB + (.0 if j == i else .75), 8.95, None) for j, m in enumerate(M)]; W = [(m, 1.12, 11.25, 13.55, None) for m in M]; t.wall(s, 0, L, FLOOR, MID, A, o0=-.45); t.wall(s, 0, L, MID, EAVE + .5, W, o0=-.45); t.courses(s, .006, L - .006, SLAB + .5, 14.2, .43, .035, .03, [(m, w + .4, f, x + .5, None) for m, w, f, x, r in A + W])
    for h in A: pane(s, h, (2, 3)); t.surround(s, h, .18, .07, tone=FINE); t.hood(s, h, up=.34, past=.30, out=.24, tone=FINE)
    for h in W: pane(s, h, (2, 2)); t.surround(s, h, .16, .06, tone=FINE, key=False); t.hood(s, h, up=.26, past=.30, out=.26, tone=FINE)
    # niche between the lower windows, a leaf ornament between the upper ones
    m = L/2; s.box([m - .5, m + .42], [m - .42, m + .5], 0., .08, 6.4, 9.0, 'HeroStone', FINE); s.box(m - .5, m + .5, 0., .10, 9.0, 9.14, 'HeroStone', FINE); s.box(m - .5, m + .5, 0., .10, 6.26, 6.4, 'HeroStone', FINE); [ball(s, m + x, z, .05, r, FINE) for x, z, r in ((0, 12.9, .13), (-.14, 12.68, .11), (.14, 12.68, .11), (-.2, 12.42, .12), (0, 12.45, .15), (.2, 12.42, .12), (0, 12.15, .13), (0, 13.12, .08))]
    for u in (.35, L - .35, L/2): s.box(u - .16, u + .16, 0., .13, 9.5, 10.5, 'HeroStone', FINE); ball(s, u, 10.1, .15, .15, FINE)
    t.moulding(s, 0., L, 10.55, BAND, .9, .9, tone=FINE); t.moulding(s, 0., L, 14.30, BAND, .8, .5, tone=FINE); t.moulding(s, 0., L, FLOOR - .14, LOW, .9, .95, tone=FINE); ledges(s, 0, L); [garland(s, a, a + L/6, 15.45, .26, .075) for a in ()]
    balcony(s, .45, L - .45, 11.22, .95, (M[0] - .7, M[1] + .7)); w = M[i]; balcony(s, w - 1.35, w + 1.35, SLAB, .95, (w - 1.05, w + 1.05))
    for m in M: dormer(s, m, -1.0)


def dormer(s, m, o):
    """A round topped window that looks out of the tin roof."""
    f = EAVE + .45; h = (m, .95, f + .35, f + 1.85, .475); q = t.arch(m, 1.48, f + 2.14, .74); s.plate([(m - .74, f)] + q + [(m + .74, f)], o - 2.2, o - .32, 'HeroRoof', TIN); t.wall(s, m - .75, m + .75, f, f + 1.40, [(m, .95, f + .35, f + 1.40, None)], o0=o - .4, o1=o); p = t.arch(m, 1.5, f + 2.15, .75); w = t.arch(m, .95, f + 1.875, .475)
    [s.plate([p[i], p[i + 1], w[i + 1], w[i]], o - .4, o, 'HeroStone', S) for i in range(len(p) - 1)]; d = t.arch(m, 1.5, f + 2.15, .75, grow=.10); [s.plate([p[i], p[i + 1], d[i + 1], d[i]], o - 2.25, o + .12, 'HeroRoof', TIN*.9) for i in range(len(p) - 1)]; t.window(s.part(0, s.L, o), h, split=(2, 2), o=-.16, bar=.05)


def rest():
    """Party walls, rear, roofs."""
    y1 = -HY + 13.
    for i, (a, c) in enumerate((((HX, -HY), (HX, HY)), ((HX, HY), (-HX, HY)), ((-HX, HY), (-HX, -HY)))):
        s = Side(a, c); L = s.L; M = [(j + .5)*L/8 for j in range(8)] if i == 1 else [2.5 + j*3.4 for j in range(8)] if i == 2 else []; H = [(m, 1.1, z, z + 2.3, None) for m in M for z in (1.6, 6.6, 11.4)]; u, v = (.45, L) if i == 0 else (0, L) if i == 1 else (0, L - .45); u, v = (u, v - .45) if i == 0 else (u + .45, v) if i == 2 else (u, v); t.wall(s, u, v, FOOT, EAVE - .4 if i == 1 else EAVE - .4, H, o0=-.45)
        for h in H: t.window(s, h, split=(2, 2)); t.sill(s, h, .12, tone=S)
        s.box(u, v, -.45, .0, EAVE - .4, EAVE - .1 - .004*i, 'HeroStone', S*.95)
        if i == 1: s.box(0, L, .0, .12, EAVE - .5, EAVE - .15, 'HeroStone', S)
    b.box(-HX + .42, HX - .42, -HY + .60, HY - .42, FOOT, EAVE - .7, 'HeroPaint', IRON); b.box(-HX + .40, HX - .40, y1 - .3, HY - .40, EAVE - .72, EAVE - .45, 'HeroPaint', lin('8d8a84')*.7)
    O = [(-HX + .02, -HY + .42), (HX - .02, -HY + .42), (HX - .02, y1), (-HX + .02, y1)]; t.steep(O, EAVE + .1, EAVE + 2.9, 2.1, tone=TIN, under=.4); O = [(-PX + .3, -HY + .44), (PX - .3, -HY + .44), (PX - .3, y1 - 2.), (-PX + .3, y1 - 2.)]; t.steep(O, EAVE + .94, EAVE + 3.9, 1.7, tone=TIN, under=.94)
    for x, y in ((-9., y1 - 1.2), (9.6, y1 - 1.4), (-4.2, 6.), (6., 12.)): b.box(x - .55, x + .55, y - .35, y + .35, EAVE - .5, EAVE + (4. if y < y1 else 1.4), 'HeroStone', S*.85); b.box(x - .63, x + .63, y - .43, y + .43, EAVE + (4. if y < y1 else 1.4), EAVE + (4.15 if y < y1 else 1.55), 'HeroStone', S*.8)
    for x in (-HX, HX): b.box(x - (.0 if x < 0 else .4), x + (.4 if x < 0 else .0), -HY + .5, y1 - .03, EAVE - .1, EAVE + .55, 'HeroStone', S*.95)


def lay(): t.dice = np.random.default_rng(28); middle(); wing(-1); wing(1); rest()


def hull():
    mason.hull.clear(); y = -HY; mason.hull_box(-HX, HX, y - .1, HY, FOOT, EAVE - .2); mason.hull_box(-PX, PX, y - OUT - .5, y + 1., FOOT, EAVE + 1.); mason.hull_box(-PX, PX, y - OUT - 1.35, y, SLAB - .3, SLAB + 1.05); mason.hull_box(-1.4, 1.4, y - OUT - .2, y + .4, EAVE, 21.4); mason.hull_box(-HX + 1.2, HX - 1.2, y + 1.6, y + 11.9, EAVE - .2, EAVE + 2.8)
    for k in (-1, 1): a, c = sorted((k*(PX + .4), k*(HX - .4))); mason.hull_box(a, c, y - .95, y, 10.95, 12.27)
