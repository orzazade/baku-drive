"""Tower of green blue glass, Nizami street behind the old church: a curved front of glass over a set back hall of dark granite with round columns, a pier of light stone, a tall strip of glass over the entrance, a lower lying west part of light stone with one wide window on each floor.
x along Nizami street (to the east), y to the back (north), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import sin, cos, atan2
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

FOOT, HALL, HIGH, N = -3.2, 7.4, 3.4, 9                            # way 384668009
EAVE = HALL + N*HIGH; Z = HALL + np.arange(N)*HIGH; TOP = EAVE + 1.1
XW, XE, X1, X2, YW, YE, YB, YG = -20.9, 21.6, -7.2, 2.6, -5.9, -10.2, 6.1, -8.7          # west, east, edges of the stone pier; fronts of the west part and of the pier, the rear, where the curved glass begins
A, B_, C = np.array([X2, YG]), np.array([9.2, -10.0]), np.array([15.9, -8.4])
t.STONE = lin('d9d6ce')*.80; t.FRAME = lin('4a5458')*.6; S = t.STONE; DARK, GRANITE, STEEL, FIN, GOLD = np.array([.03, .03, .032]), np.array([.045, .045, .05]), np.array([.30, .32, .33]), np.array([.17, .155, .145]), np.array([.42, .31, .11])
TEAL, LIGHT, BLUE, BLUE2 = np.array([.026, .105, .120]), np.array([.060, .200, .205]), np.array([.060, .100, .135]), np.array([.085, .135, .170])


def circle(p, q, r, n, o=0.):
    """n + 1 points of the arc from p over q to r, o further out."""
    M = 2*np.array([q - p, r - p]); c = np.linalg.solve(M, [q@q - p@p, r@r - p@p]); R = np.linalg.norm(p - c); a, e = (atan2(*(k - c)[::-1]) for k in (p, r)); return [tuple(c + (R + o)*np.array([cos(v), sin(v)])) for v in np.linspace(a, e, n + 1)]


ROUND = circle(A, B_, C, 10); EAST = [(XE, -4.6), (XE, YB)]
EPART = [(X1, YE), (X2, YE)] + ROUND + EAST + [(X1, YB)]; WPART = [(XW, YW), (X1, YW), (X1, YB), (XW, YB)]


def curtain(s, a, c, z, n, high=HIGH, tone=TEAL, light=LIGHT, o=0., band=.92, mull=True):
    """One floor of glass: tall panes, a lighter band at the floor, thin dark lines."""
    x = np.linspace(a, c, n + 1)
    for i in range(n):
        k = .82 + .36*t.dice.random(); s.box(x[i], x[i + 1], o - .16, o - .06, z + band, z + high, 'Glazing', tone*k); s.box(x[i], x[i + 1], o - .16, o - .05, z, z + band, 'Glazing', light*(.9 + .2*t.dice.random()))
    s.box(a, c, o - .14, o - .035, [z + .002, z + band - .025, z + band + (high - band)*.70], [z + .05, z + band + .025, z + band + (high - band)*.70 + .035], 'HeroPaint', t.FRAME)


def posts(s, a, c, z0, z1, n, o=0., w=.045): x = np.linspace(a, c, n + 1); s.box(np.maximum(x - w/2, a), np.minimum(x + w/2, c), o - .14, o - .025, z0, z1, 'HeroPaint', t.FRAME)


def slabs(s, a, c, z0, z1, holes=(), o=.035):
    """Large plates of light stone with thin dark joints."""
    n = max(1, round((z1 - z0)/1.133)); E = np.linspace(z0, z1, n + 1); m = max(1, round((c - a)/2.3)); X = np.linspace(a, c, m + 1)
    for i in range(n):
        lo, hi = E[i] + .008, E[i + 1] - .008; cut = [(u - w/2 + .004, u + w/2 - .004, f + .004, e - .004) for u, w, f, e, _ in holes if f < hi and e > lo]
        if not cut: s.box(X[:-1] + .007, X[1:] - .007, -.02, o, lo, hi, 'HeroStone', S*(1 + t.dice.normal(0, .02, m))[:, None]); continue
        q = sorted(cut); g = [a + .007] + [v for u0, u1, *_ in q for v in (u0, u1)] + [c - .007]; s.box(np.array(g[::2]), np.array(g[1::2]), -.02, o, lo, hi, 'HeroStone', S)
        for u0, u1, f, e in q:
            if f - lo > .02: s.box(u0, u1, -.02, o, lo, f, 'HeroStone', S)
            if hi - e > .02: s.box(u0, u1, -.02, o, e, hi, 'HeroStone', S)


def fins(s, a, c, z0, z1, step=.85, deep=.42):
    """Sun blades lying before the glass, with thin uprights."""
    z = np.arange(z0 + .3, z1 - .05, step); s.box(a, c, .02, deep, z, z + .07, 'HeroMetal', FIN); n = max(1, round((c - a)/2.2)); x = np.linspace(a + .06, c - .06, n + 1); s.box(x - .03, x + .03, -.02, deep - .08, z0, z1, 'HeroMetal', FIN*.8)


def stonewall(s, a, c, z0, z1, H=(), joints=True):
    t.wall(s, a, c, z0, z1, H, o0=-.45); slabs(s, a, c, max(z0, .02), z1, H) if joints else None


def west():
    s = Side((XW, YW), (X1, YW)); L = s.L; u = 4.4; m = u + (L - u)/2 - .1          # blue glass at the corner, light stone with one window on each floor
    H = [(m, 5.6, z + 1.05, z + 2.05, None) for z in [HALL - HIGH] + list(Z)]; stonewall(s, u, L, FOOT, EAVE, H); [(t.window(s, q, split=(4, 1), o=-.16, bar=.05)) for q in H]
    n = 4; [curtain(s, 0.02, u, z, n, tone=BLUE, light=BLUE2) for z in [HALL - HIGH] + list(Z)]; posts(s, .02, u, HALL - HIGH, EAVE, n); stonewall(s, 0, u, FOOT, HALL - HIGH)
    s = Side((XW, YB), (XW, YW)); L = s.L; k = L - 6.2; stonewall(s, .45, k, FOOT, EAVE, [(k/2, 2.2, z + 1.0, z + 2.3, None) for z in Z]); [t.window(s, (k/2, 2.2, z + 1.0, z + 2.3, None), split=(2, 1), o=-.16) for z in Z]
    [curtain(s, k, L - .02, z, 5, tone=BLUE, light=BLUE2) for z in [HALL - HIGH] + list(Z)]; posts(s, k, L - .02, HALL - HIGH, EAVE, 5); fins(s, k, L, HALL - HIGH, EAVE); stonewall(s, k, L - .45, FOOT, HALL - HIGH)
    s = Side((X1, YW), (X1, YE)); stonewall(s, 0, s.L - .45, FOOT, EAVE, joints=False); slabs(s, .04, s.L - .45, .02, EAVE)
    b.box(XW + .05, X1, YW + .05, YB - .05, EAVE - .1, EAVE + .1, 'HeroPaint', lin('8d8a84')*.6)


def pier():
    """The light pier, the narrow edge on the left and the tall strip of glass between them, with the entrance at its foot."""
    s = Side((X1, YE), (X2, YE)); a, c = 1.0, 6.0; L = s.L; o = -1.0; stonewall(s, 0, a, FOOT, EAVE); stonewall(s, c, L, FOOT, EAVE)
    q = Side(s.at(a, -.45), s.at(a, -1.3)); q.box(0, q.L, -.3, 0., FOOT, EAVE, 'HeroStone', S*.95); q = Side(s.at(c, -1.3), s.at(c, -.45)); q.box(0, q.L, -.3, 0., FOOT, EAVE, 'HeroStone', S*.95)
    [curtain(s, a, c, z, 4, tone=BLUE*1.1, light=BLUE2, o=o) for z in [HALL - HIGH] + list(Z)]; posts(s, a, c, HALL - HIGH, EAVE, 4, o=o); s.box(a, c, o + .0, o + .42, np.append(Z, [HALL - .9*HIGH])[:, None].ravel() + 1.6, np.append(Z, [HALL - .9*HIGH]).ravel() + 1.67, 'HeroMetal', FIN*1.3)
    # entrance: a round door of glass with golden frames
    s.box(a, c, o - .16, o - .06, .15, HALL - HIGH, 'Glass', (.042, .055, .058)); m = (a + c)/2; s.box([a, m - 1.65, m + 1.57, c - .08], [a + .08, m - 1.57, m + 1.65, c], o - .1, o + .02, .15, HALL - HIGH, 'HeroMetal', GOLD); s.box(a, c, o - .1, o + .015, [3.0, HALL - HIGH - .12], [3.1, HALL - HIGH], 'HeroMetal', GOLD)
    p = tuple(s.at(m, o + .25)); t.turn(p, [(0., 2.62), (1.42, 2.62), (1.42, 2.98), (0., 2.98)], 'HeroMetal', GOLD, 28)
    for k in range(12):
        v = 2*np.pi*k/12; x, y = p[0] + 1.34*cos(v), p[1] + 1.34*sin(v); t.turn((x, y), [(0., .15), (.03, .15), (.03, 2.63), (0., 2.63)], 'HeroMetal', GOLD, 6)
        if k % 6 not in (4, 5, 3): b.prism([(p[0] + 1.33*cos(v), p[1] + 1.33*sin(v)), (p[0] + 1.33*cos(v + .52), p[1] + 1.33*sin(v + .52)), (p[0] + 1.30*cos(v + .52), p[1] + 1.30*sin(v + .52)), (p[0] + 1.30*cos(v), p[1] + 1.30*sin(v))], .16, 2.62, 'Glass', (.05, .065, .068))
    s.box(a - .003, c + .003, -1.3, .9, FOOT, .145, 'HeroStep', GRANITE*2.2)


def front():
    """The curved glass, the sun blades at its end, the hall below."""
    q = Side((X2, YE), (X2, YG + .3)); stonewall(q, .45, q.L, HALL - .02, EAVE); q.box(.45, q.L + 2.4, -.45, .0, FOOT, HALL - .03, 'HeroStone', S)
    W = h.sides(ROUND, False)
    for i, s in enumerate(W): [curtain(s, 0, s.L, z, 1) for z in Z]; posts(s, -.022, s.L + .022, HALL, EAVE, 1)
    for s, n in ((Side(ROUND[-1], EAST[0]), 5), (Side(EAST[0], EAST[1]), 8)):
        [curtain(s, 0.02, s.L - .02, z, n) for z in Z]; posts(s, .02, s.L - .02, HALL, EAVE, n); fins(s, .05, s.L - .05, HALL, EAVE, .85, .55); s.box(.03, s.L - .03, -.05, .62, Z[1:] - .10, Z[1:] + .10, 'HeroPaint', lin('8f8a80')*.6)
    b.prism([(X2 + .02, YG + .02)] + ROUND[1:] + [EAST[0], (XE, YB - .455), (X2 + .02, YB - .455)], HALL - .32, HALL + .004, 'HeroMetal', STEEL*.8, below=True)
    # the hall: dark granite and tall glass, 2.5 m back
    g = circle(A + (.0, 2.5), B_ + (0., 2.5), C + (-.9, 2.5), 5) + [(XE - 2.4, -3.4), (XE - 2.4, YB - .213)]; Q = h.sides(g, False)
    for i, s in enumerate(Q):
        L = s.L; n = max(1, round(L/3.)); w = L/n; H = [((j + .5)*w, w - .5, .30, 6.3, None) for j in range(n)]; t.wall(s, 0, L, FOOT, HALL - .1, H, o0=-.4, mat='HeroStep', tone=GRANITE)
        for m, v, f, u, _ in H: s.box(m - v/2, m + v/2, -.34, -.28, f, u, 'Glass', (.032, .040, .042)); x = np.linspace(m - v/2, m + v/2, 3); s.box(np.maximum(x - .03, m - v/2), np.minimum(x + .03, m + v/2), -.33, -.22, f, u, 'HeroMetal', STEEL*.7); s.box(m - v/2, m + v/2, -.33, -.225, [f, 1.7, 3.2, 4.7, u - .06], [f + .06, 1.76, 3.26, 4.76, u], 'HeroMetal', STEEL*.7)
    for p in circle(A + (.0, .95), B_ + (0., .95), C + (0., .95), 14)[2:13:5] + [(XE - .9, -3.6), (XE - .9, 2.6)]: t.turn(p, [(.0, .0), (.62, .0), (.62, .12), (.54, .14), (.54, HALL - .31), (.0, HALL - .31)], 'HeroStone', S*.93, 28)
    for k, (z, d) in enumerate(((.15, .9), (.0, 1.25))): b.prism([(X2 + .01, YB - 1.)] + [(X2 + .01, YG - d)] + circle(A, B_, C, 8, d)[1:] + [(XE + d*.6, -4.9), (XE + d*.6, YB - 1.)], FOOT, .15 if k == 0 else .02, 'HeroStep', GRANITE*(2.4 - .3*k))


def rest():
    s = Side((XE, YB), (XW, YB)); L = s.L; n = 11; H = [((j + .5)*L/n, 2.0, z + 1.0, z + 2.5, None) for j in range(n) for z in [.4, 3.8] + list(Z)]; t.wall(s, 0, L, FOOT, EAVE, H, o0=-.45); [t.window(s, q, split=(2, 1), o=-.16) for q in H]; s.box(0.02, L - .02, 0., .03, np.append(Z, EAVE - .05) - .02, np.append(Z, EAVE - .05) + .02, 'HeroPaint', S*.5)
    b.prism(h.grown(EPART, -.5)[2:3] + h.grown(EPART, -.5)[3:], HALL - .1, EAVE - .1, 'HeroPaint', DARK); b.box(X1 + .46, X2 - .46, YE + 1.35, YB - .46, FOOT, EAVE - .1, 'HeroPaint', DARK); b.box(XW + .46, X1 - .46, YW + .46, YB - .46, FOOT, EAVE - .15, 'HeroPaint', DARK); b.box(X1 - .5, X1 + .5, YW + 1., YB - .46, FOOT, EAVE - .12, 'HeroPaint', DARK); g = circle(A + (.0, 3.), B_ + (0., 3.), C + (-.9, 3.), 5) + [(XE - 2.9, -3.2), (XE - 2.9, YB - .46), (X2 - .5, YB - .46)]; b.prism(g, FOOT, HALL - .05, 'HeroPaint', DARK)
    b.prism(h.grown(EPART, -.10), EAVE - .05, EAVE + .12, 'HeroPaint', lin('8d8a84')*.6)
    # edges of the roof: stone, over the curve a wall of glass
    for a, c in (((XW, YB), (XW, YW)), ((XW, YW), (X1, YW)), ((X1, YW), (X1, YE)), ((X1, YE), (X2, YE)), ((XE, YB), (XW, YB))): s = Side(a, c); s.box(.005, s.L - .005, -.42, -.012, EAVE - .02, TOP, 'HeroStone', S) if a != (XW, YB) and a != (X1, YW) else s.box(.43, s.L - .43, -.42, -.012, EAVE - .02, TOP, 'HeroStone', S)
    for a, c in (((XW, YW), (X1, YW)), ((X1, YE), (X2, YE)), ((XE, YB), (XW, YB))): s = Side(a, c); s.box(-.03, s.L + .03, -.47, .05, TOP - .02, TOP + .10, 'HeroMetal', STEEL)
    for i, s in enumerate(h.sides(ROUND + EAST, False)): j = .004*(i % 2); n = max(1, round(s.L/1.35)); x = np.linspace(0, s.L, n + 1); s.box(.012, s.L - .012, -.12, -.07, EAVE + .02, EAVE + 1.7, 'Glazing', LIGHT*1.15); s.box(np.maximum(x - .02, 0), np.minimum(x + .02, s.L), -.13, -.045, EAVE - .02, EAVE + 1.72, 'HeroPaint', t.FRAME); s.box(-.01, s.L + .01, -.14 - j, -.04 + j, [EAVE - .03 - j, EAVE + 1.70 - j], [EAVE + .05 + j, EAVE + 1.77 + j], 'HeroMetal', STEEL)
    for x0, x1, y0, y1, z in ((-17., -10., -1.5, 4., 2.8), (-3., 5., -4.5, 3.5, 3.6), (9., 16., -3.5, 3., 2.4)): b.box(x0, x1, y0, y1, EAVE + .05, EAVE + z, 'HeroPaint', lin('b9b7b0')*.7); b.box(x0 - .12, x1 + .12, y0 - .12, y1 + .12, EAVE + z, EAVE + z + .16, 'HeroMetal', STEEL)


def lay(): t.dice = np.random.default_rng(72); h.plain_panes(((.040, .055, .062), (.030, .042, .048), (.060, .080, .088))); west(); pier(); front(); rest()


def hull():
    mason.hull.clear(); mason.hull_box(XW, X1 + .1, YW, YB, FOOT, TOP); mason.hull_box(X1, X2, YE, YB, FOOT, TOP); mason.hull_prism([(X2 - .1, YG)] + circle(A, B_, C, 4) + EAST + [(X2 - .1, YB)], HALL - .3, EAVE + 1.7); mason.hull_prism([(X2 - .1, YG + 2.5)] + circle(A + (.0, 2.5), B_ + (0., 2.5), C + (-.9, 2.5), 3)[1:] + [(XE - 2.4, -3.4), (XE - 2.4, YB), (X2 - .1, YB)], FOOT, HALL)
    for x, y in circle(A + (.0, .95), B_ + (0., .95), C + (0., .95), 14)[2:13:5] + [(XE - .9, -3.6), (XE - .9, 2.6)]: mason.hull_box(x - .5, x + .5, y - .5, y + .5, FOOT, HALL)
