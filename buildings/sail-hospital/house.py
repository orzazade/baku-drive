"""White hospital on Heydar Aliyev avenue: a tower like a sail whose narrow front leans back as it rises and whose roof falls to the back, between two low wings of white bands that widen upwards, long strips of blue glass and glass boxes that stick out.
x along the avenue as seen from it (to the south-west), y to the back (south-east), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, X0, X1, Y0, Y1 = -3.4, -57.8, -40.5, -50.6, 40.9                                     # the tower on the map
BASE, FLOOR, ROWS, APEX, FALL = .4, 3.55, 19, 70.0, 60.0                                   # first floor, height of a floor, rows of windows in the front, its top, the roof at the back
YV, YH, HT = -26.5, -11.5, 53.6                                                            # on the long side: where the fins begin, where the level bands begin and how high they go
LIFT = (-58.6, -37.4, 40.95, 54.5, 57.0)                                                   # the stair block at the back: x, y, top
STRIP, BAND, EAVE, SET, TOP = .9, 2.75, BASE + 4*FLOOR + .9, 3.2, 19.0                     # the glass strip in a floor from .9 to 2.75 m; edge of the wings, set back top floor
WHITE, WARM, BLUE, DEEP, FRAME, STONE = lin('ebe9e1')*.86, lin('d9d6c8')*.84, lin('3f73a8')*.50, lin('2c4a78')*.42, np.array([.20, .23, .26]), lin('cdbb98')*.82
BOXES = (('front', -30.8, 8.4, 3), ('side', 2., 8.5, 2), ('side', 24., 7.5, 3), ('side', 62., 7., 1))         # glass boxes: wing side, middle, width, floor
DOOR = (-25.4, -14.6)                                                                      # the tall entrance in the front


def lean(z): return Y0 + .22*np.maximum(z, 0) + .0017*np.maximum(z, 0)**2
def roof(y): return APEX + (FALL - APEX)*(y - lean(APEX))/(Y1 - lean(APEX))
def height(y): z = np.linspace(0, APEX, 700); return float(np.interp(y, lean(z), z))     # the height at which the front has come back to y


def slab(x0, x1, z0, z1, d0, d1, mat, tone, skip=()):
    """A piece of the leaning front: d0, d1 behind its surface."""
    q = [np.atleast_1d(np.asarray(v, float)) for v in np.broadcast_arrays(x0, x1, z0, z1, d0, d1)]; x0, x1, z0, z1, d0, d1 = q; s = lambda x, z, d: np.stack([x, lean(z) + d, z], -1)
    b.hexa(np.stack([s(x0, z0, d0), s(x1, z0, d0), s(x1, z0, d1), s(x0, z0, d1), s(x0, z1, d0), s(x1, z1, d0), s(x1, z1, d1), s(x0, z1, d1)], 1), mat, tone, skip)


def front():
    """The narrow front: three upright rows of windows, the middle one in a deep channel."""
    Z = BASE + FLOOR*np.arange(ROWS); W = X1 - X0; m = (X0 + X1)/2; lo, hi = Z + 1.0, Z + 2.65; k = np.r_[FOOT, Z[1:], APEX]
    for a, c in ((X0, X0 + 2.6), (X0 + 5.6, m - 1.9), (m + 1.9, X1 - 5.6), (X1 - 2.6, X1)): slab(a, c, k[:-1], k[1:], 0., 1.6, 'HeroStone', WARM)
    for a in (X0 + 2.6, X1 - 5.6): slab(a, a + 3.0, np.r_[FOOT, hi], np.r_[lo, APEX], .004, 1.6, 'HeroStone', WARM*.99); slab(a, a + 3.0, lo[:-1] - .02, hi[:-1] + .02, .75, .85, 'Glazing', DEEP*t.dice.uniform(.8, 1.3, ROWS - 1)[:, None], skip=(4,)); slab(a + 1.46, a + 1.54, lo[:-1], hi[:-1], .68, .80, 'HeroMetal', FRAME); slab(a, a + 3.0, lo[-1:] - .02, hi[-1:] + .02, .75, .85, 'HeroMetal', WHITE*.8)
    d = 1.25; slab(m - 1.9, m + 1.9, np.r_[FOOT, Z + 2.75], np.r_[Z + .45, APEX], d, 1.75, 'HeroStone', WARM*.93); slab(m - 1.9, m + 1.9, Z[:-1] + .43, Z[:-1] + 2.77, 1.55, 1.65, 'Glazing', BLUE*t.dice.uniform(.8, 1.25, ROWS - 1)[:, None], skip=(4,)); slab(m - 1.9, m + 1.9, Z[-1:] + .43, Z[-1:] + 2.77, 1.55, 1.65, 'HeroMetal', WHITE*.8)
    for x in (m - .65, m + .65): slab(x - .05, x + .05, Z[:-1] + .45, Z[:-1] + 2.75, 1.48, 1.60, 'HeroMetal', FRAME)
    slab(m - 1.86, m + 1.86, Z[3:-1] + .40, Z[3:-1] + 1.35, .70, .74, 'Glazing', BLUE*1.7); slab(m - 1.9, m + 1.9, Z[3:-1] + 1.35, Z[3:-1] + 1.41, .67, .77, 'HeroMetal', WHITE*.7)
    slab(X0, X1, APEX - 3.4, APEX - .02, -.05, 1.5, 'HeroStone', WARM*1.02)
    slab(X0 + .3, X1 - .3, k[:-1], k[1:], 1.76, 2.1, 'HeroPaint', (.03, .035, .045), skip=(4,))


def side(sg):
    """The long side: the blade of the front, tall windows between it and the fins, level bands behind, upright slats under the falling roof. sg: 1 to the wing with the entrance, -1 to the other."""
    x = X1 if sg > 0 else X0; Q = lambda y0, y1, z0, z1, o0, o1, mat, tone, skip=(): b.box(*((x + np.asarray(o0), x + np.asarray(o1)) if sg > 0 else (x - np.asarray(o1), x - np.asarray(o0))), y0, y1, z0, z1, mat, tone, skip)
    def tilt(p, q, o0, o1, mat, tone):                                                    # p, q: two edges [(y, z), (y, z)] below and above
        X = sorted((x + sg*o0, x + sg*o1)); b.hexa([[(X[0], *p[0]), (X[1], *p[0]), (X[1], *p[1]), (X[0], *p[1]), (X[0], *q[0]), (X[1], *q[0]), (X[1], *q[1]), (X[0], *q[1])]], mat, tone)
    K = np.r_[FOOT, 0., BASE + FLOOR*np.arange(1, ROWS), APEX - 1.2]
    for a, c in zip(K, K[1:]): tilt([(lean(a) + .02, a), (lean(a) + 2.7, a)], [(lean(c) + .02, c), (lean(c) + 2.7, c)], -.6, .32, 'HeroStone', WHITE*1.02)
    # tall windows in a white grid
    col = np.arange(YV - 1.75, Y0, -1.75); Z = BASE + FLOOR*np.arange(ROWS)
    for j, y in enumerate(col):
        top = min(height(y - .15) - .6, roof(y) - 3.); n = int((top - BASE)/FLOOR) + 1; z = Z[:n]
        if top < 3.: continue
        Q(y + .55, y + 1.75, z + .02, np.minimum(z + FLOOR + .02, top + 1.), -.36, -.26, 'Glazing', DEEP*t.dice.uniform(.7, 1.5, n)[:, None]); Q(y, y + .55, FOOT, top + .6, -.6, .02, 'HeroStone', WHITE); Q(y + .55, y + 1.75, z - .35, z + .55, -.6, -.004, 'HeroStone', WHITE*.99)
    y = YV - .45; Q(y, YV + .55, FOOT, roof(YV) - 2.2, -.5, -.25, 'Glazing', BLUE*.9)
    # the fins
    Q(YV + .55, YH, FOOT, roof(YH) - 2.2, -.6, -.22, 'HeroStone', WHITE*.72); f = np.linspace(YV + .75, YH - .05, 10); [Q(p, p + 1.05, FOOT, roof(p + 1.05) - 2.1, -.3, .16, 'HeroStone', WHITE*1.01) for p in f[:-1]]
    # level bands
    n = int((HT - BASE)/FLOOR); z = Z[:n]; Q(YH, Y1, np.r_[FOOT, z + 2.55], np.r_[z[0] + 1.0, z[1:] + 1.0, HT + 1.3], -.6, .0, 'HeroStone', WHITE); L = np.arange(YH, Y1 - .5, 2.62)
    for p in L: Q(p, min(p + 1.75, Y1), z[3:] + .98, z[3:] + 2.57, -.42, -.32, 'Glazing', DEEP*t.dice.uniform(.6, 1.4, n - 3)[:, None]); Q(p + 1.75, min(p + 2.62, Y1), z[3:] + 1.0, z[3:] + 2.55, -.6, -.12, 'HeroStone', WHITE*.97)
    Q(YH, Y1 - .012, 1.0, z[2] + 2.6, -.6, -.35, 'HeroStone', WHITE*.8)
    # slats under the roof
    p = np.arange(YH + .1, Y1 - .4, 1.18); tilt([(YH, HT + 1.25), (Y1 - .012, HT + 1.25)], [(YH, roof(YH) - 1.5), (Y1 - .012, roof(Y1) - 1.5)], -.6, -.38, 'HeroPaint', (.07, .085, .11)); [Q(v, v + .62, HT + 1.25, roof(v + .62) - 1.9, -.42, .06, 'HeroStone', WHITE*.98) for v in p]
    # the edge of the roof
    a, c = lean(APEX - 2.6) + .1, Y1; tilt([(a, APEX - 2.6), (c, FALL - 2.35)], [(lean(APEX) + .06, APEX), (c, FALL)], -.62, .34, 'HeroStone', WHITE*1.03)


def roofs():
    a, c = lean(APEX) + .05, Y1; v = lambda x, y, d: (x, y, roof(y) - d); b.hexa([[v(X0 + .6, a, .5), v(X1 - .6, a, .5), v(X1 - .6, c, .5), v(X0 + .6, c, .5), v(X0 + .6, a, .06), v(X1 - .6, a, .06), v(X1 - .6, c, .06), v(X0 + .6, c, .06)]], 'HeroRoof', (.55, .56, .56))
    b.box(X0 + .55, X1 - .55, Y1 - .7, Y1 - .05, FOOT, FALL - .3, 'HeroStone', WHITE*.98)
    x0, x1, y0, y1, top = LIFT; b.box(x0, x1, y0, y1, EAVE - .5, top, 'HeroStone', WHITE*.98); z = BASE + FLOOR*np.arange(5, 13)
    for s in (Side((x1, y0), (x1, y1)), Side((x1, y1), (x0, y1)), Side((x0, y1), (x0, y0))):
        L = s.L; m = L*.52
        for u0, u1 in ((.05, m - .55), (m + .55, L - .05)): s.box(u0, u1, .001, .05, z + 1.25, z + 2.6, 'Glazing', DEEP*1.3, skip=(4,)); s.box(u0, u1, .001, .16, np.r_[EAVE - .4, z + 2.6], np.r_[z + 1.25, z[-1] + 3.4], 'HeroStone', WHITE)
        s.box(m - .5, m + .5, .001, .06, EAVE, z[-1] + 5.6, 'Glazing', DEEP*.9, skip=(4,))
    s = Side((x0, y0), (x1, y0)); s.box(.0, s.L, .0, .10, FALL - 3.2, top - .02, 'HeroStone', WHITE); b.box(x0 - .16, x1 + .16, y0 - .12, y1 + .16, top, top + .3, 'HeroStone', WHITE*1.02); b.box(-53., -45., 44., 51., top + .3, top + 2.2, 'HeroMetal', WHITE*.7)


# ---- the wings
def bend(p, k, q, n): v = np.linspace(0, 1, n + 1)[:, None]; return (1 - v)**2*np.array(p) + 2*v*(1 - v)*np.array(k) + v*v*np.array(q)


MAIN = np.vstack([[(X1 + .1, -38.5)], [(DOOR[0], -38.5)], [(DOOR[1], -38.5)], [(-6., -38.5)], bend((.5, -38.5), (17.6, -38.4), (17.6, -19.), 14), [(17.5, y) for y in (-5., 20., 45., 70., 92.)], [(17.4, 112.6), (-1.4, 113.1), (-1.6, 60.), (-1.7, -19.2), (X1 + .1, -19.1)]])
BACK = np.array([(LIFT[1] + .2, 40.3), (-4.9, 40.3), (-4.7, 59.9), (-74.7, 61.2), (-75.4, 10.), (-76.1, -43.8), (X0 - .1, -44.)], float)


def ways(P):
    d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); return m/(m*np.vstack([n[:1], n])).sum(1)[:, None]


def band(P, M, i, q, mat, tone):
    """One stretch of a band; q: its outline, four points (o, z): below inside, below outside, above outside, above inside."""
    p = lambda j, o, z: (*(P[j] + M[j]*o), z); (a, z0), (c, z1), (d, z2), (e, z3) = q; b.hexa([[p(i, a, z0), p(i, c, z1), p(i + 1, c, z1), p(i + 1, a, z0), p(i, e, z3), p(i, d, z2), p(i + 1, d, z2), p(i + 1, e, z3)]], mat, tone)


OUT = [-3.2, -2.4, -1.6, -.8, 0.]                                                         # how far the upper edge of every band reaches, counted from the outline on the map


def wing(P, main):
    M = ways(P); n = len(P) - 1; front = lambda i: main and P[i][1] < -38. and P[i + 1][1] < -38.
    for i in range(n):
        L = float(np.linalg.norm(P[i + 1] - P[i])); door = main and i == 1; e = .004*(i % 2)
        for k in range(4):
            z = BASE + FLOOR*k; o = OUT[k] - .55
            if not (door and k < 2):
                A, C = P[i] + M[i]*o, P[i + 1] + M[i + 1]*o; s = Side(A, C); m = max(1, round(s.L/1.7)); u = np.linspace(0, s.L, m + 1); g = np.arange(m); s.box(u[:-1], u[1:], -.10, .0, z + STRIP - .02, z + BAND + .02, 'Glazing', BLUE*t.dice.choice([.55, .9, 1.0, 1.15, 1.3], m)[:, None], skip=(4,)); s.box(u[:-1] - .03, u[:-1] + .03, -.05, .05, z + STRIP, z + BAND, 'HeroMetal', FRAME, skip=(0, 1, 4)); s.box(.0, s.L, -.05, .035, [z + STRIP + .45, z + BAND - .5], [z + STRIP + .49, z + BAND - .46], 'HeroMetal', FRAME, skip=(3, 4, 5)); s.box(.0, s.L, -.5, -.42, z + STRIP - .1, z + BAND + .1, 'HeroPaint', (.03, .04, .055), skip=(0, 1, 4))
            if not (door and k < 1):
                zb, zt = z + BAND, z + FLOOR + STRIP; band(P, M, i, [(OUT[k] - 1.2, zb), (OUT[k + 1] - .75, zb), (OUT[k + 1] - e, zt - .003*(i % 2)), (OUT[k] - 1.2, zt - .003*(i % 2))], 'HeroStone', WHITE*(1.0 - .012*(i % 2)))
        band(P, M, i, [(OUT[0] - 1.2, FOOT), (OUT[0] - .35 - e, FOOT), (OUT[0] - .1 - e, BASE + STRIP - .003*(i % 2)), (OUT[0] - 1.2, BASE + STRIP - .003*(i % 2))], 'HeroStone', WARM*.8) if not door else None
        # the set back top floor
        band(P, M, i, [(-SET - .5, EAVE - .6), (-SET - .25, EAVE - .6), (-SET - .25, EAVE + .85), (-SET - .5, EAVE + .85)], 'Glazing', DEEP*.8); band(P, M, i, [(-SET - 1., EAVE + .85), (-SET - .2, EAVE + .85), (-SET + .35 - e, TOP - .003*(i % 2)), (-SET - 1., TOP - .003*(i % 2))], 'HeroStone', WHITE*.99)
    for i in range(1, n):
        if np.linalg.norm(M[i]) > 1.2:
            for k in range(4): x, y = P[i] + M[i]*(OUT[k] - .57); z = BASE + FLOOR*k; b.box(x - .09, x + .09, y - .09, y + .09, z + STRIP - .03, z + BAND + .03, 'HeroMetal', FRAME)
    inner = [tuple(P[i] + M[i]*-.4) for i in range(n + 1)]; b.prism(inner, EAVE - .75, EAVE - .55, 'HeroRoof', (.42, .43, .43)); b.prism([tuple(P[i] + M[i]*(-SET - .3)) for i in range(n + 1)], TOP - .45, TOP - .25, 'HeroRoof', (.42, .43, .43))
    if main:
        i = 1; s = Side(P[1], P[2]); L = s.L; o = OUT[0] - .9; top = BASE + FLOOR + BAND; s.box(.0, L, o - .12, o, .30, top + .05, 'Glass', DEEP*.45, skip=(4,)); u = np.linspace(.05, L - .05, 8); s.box(u - .05, u + .05, o - .06, o + .10, .30, top, 'HeroMetal', FRAME*.6); z = np.array([.32, 2.9, 4.7]); s.box(.0, L, o - .06, o + .085, z, z + .09, 'HeroMetal', FRAME*.6); s.box([-.45, L - .15], [.15, L + .45], -4.4, -1.65, FOOT, top + .02, 'HeroStone', WARM); s.box(.0, L, o - .6, o - .5, .2, top, 'HeroPaint', (.02, .025, .035), skip=(4,))
        k = np.arange(3); s.box(-.8, L + .8, -5., .4 + .40*k, FOOT, .30 - .10*k, 'HeroStep', np.outer(1 - .03*k, STONE*.95)); s.box(L/2 - .1, L/2 + .1, o + .10, o + .16, 1.2, 1.6, 'HeroMetal', (.6, .6, .6))


def boxes():
    """Glass boxes in thick white frames that stick out of the bands."""
    for kind, m, w, k in BOXES:
        s = Side((X1, -38.5), (17., -38.5)) if kind == 'front' else Side((17.55, -10.), (17.45, 100.)); u = m - X1 if kind == 'front' else m + 10.; z0, z1 = BASE + FLOOR*k + .15, BASE + FLOOR*k + 3.5; a, c = u - w/2, u + w/2; o = OUT[k + 1] + 1.0; r = .42
        s.box([a, c - r], [a + r, c], -3., o, z0, z1, 'HeroStone', WHITE*1.03); s.box(a + r, c - r, -3., o - .003, [z0, z1 - r], [z0 + r, z1], 'HeroStone', WHITE*1.03); s.box(a + r, c - r, o - .75, o - .65, z0 + r, z1 - r, 'Glazing', BLUE*.95, skip=(4,)); s.box(a + r, c - r, -3., o - .95, z0 + r, z1 - r, 'HeroPaint', (.03, .04, .05)); v = np.linspace(a + r, c - r, 6)[1:-1]; s.box(v - .035, v + .035, o - .70, o - .58, z0 + r, z1 - r, 'HeroMetal', FRAME*1.4); y = np.array([.9, 1.7]) + z0 + .1; s.box(a + r, c - r, o - .70, o - .595, y, y + .05, 'HeroMetal', FRAME*1.4)


def yard():
    """The stone wall along the avenue in front of the tower and the left wing: big blocks, fluted pilasters on a rough foot, a ledge."""
    y = -61.; s = Side((-92., y), (-43., y)); L = s.L; s.box(.0, L, -.45, .0, FOOT, 2.75, 'HeroStone', STONE*.86); s.box(-.06, L + .06, -.5, .12, FOOT, .72, 'HeroStone', STONE*.72); s.box(-.08, L + .08, -.52, .17, .72, .86, 'HeroStone', STONE*.92); s.box(-.10, L + .10, -.56, .20, 2.75, 2.88, 'HeroStone', STONE*.98); s.box(-.16, L + .16, -.62, .27, 2.88, 3.04, 'HeroStone', STONE)
    P = np.arange(.45, L, 4.86)
    for u in P:
        s.box(u - .34, u + .34, .0, .20, .86, 1.0, 'HeroStone', STONE*.98); s.box(u - .40, u + .40, .0, .24, FOOT, .74, 'HeroStone', STONE*.78); s.box(u - .30, u + .30, .0, .07, 1.0, 2.75, 'HeroStone', STONE*.80); f = u + np.linspace(-.255, .255, 6); s.box(f - .032, f + .032, .065, .13, 1.0, 2.62, 'HeroStone', STONE*.97); s.box(u - .33, u + .33, .0, .17, 2.60, 2.752, 'HeroStone', STONE)
    for a, c in zip(P, P[1:]):
        for r, z in enumerate((.88, 1.51, 2.14)): e = np.r_[a + .36, a + (1.2 if r % 2 else 2.4), a + (3.4 if r % 2 else 4.5) if r % 2 else c - .36, c - .36]; e = np.unique(e); s.box(e[:-1] + .008, e[1:] - .008, .0, .02, z + .01, z + .60, 'HeroStone', STONE*(1 + t.dice.normal(0, .025, len(e) - 1))[:, None], skip=(4,))


def lay(): t.dice = np.random.default_rng(97); t.STONE = STONE; front(); side(1); side(-1); roofs(); wing(MAIN, True); wing(BACK, False); boxes(); yard()


def hull():
    mason.hull.clear(); Z = np.array([FOOT, 8., 20., 32., 44., 56., APEX])
    for a, c in zip(Z, Z[1:]): y = float(lean((a + c)/2)); back = Y1 if c < 59 else float(np.interp((max(a, 60.) + c)/2, [FALL, APEX], [Y1, lean(APEX)])); mason.hull_box(X0, X1, y, back, a, c)
    mason.hull_box(LIFT[0], LIFT[1], LIFT[2], LIFT[3], EAVE, LIFT[4]); mason.hull_box(-92., -43., -61.2, -60.5, FOOT, 3.)
    for lo, hi, d in ((FOOT, 8.4, 2.4), (8.4, EAVE, .0), (EAVE, TOP, 3.)): mason.hull_prism([(X1, -38.5 + d), (.5, -38.5 + d), (9.5, -35.5 + d), (15. - d*.7, -29.5 + d*.5), (17.6 - d, -19.), (17.6 - d, -5.), (X1, -19.2)], lo, hi); mason.hull_box(-1.6 + d, 17.5 - d, -20., 113. - d, lo, hi); mason.hull_box(-75.8 + d, X0, -43.9 + d, 61. - d, lo, hi); mason.hull_box(-74. + d, -4.8 - d, 40.3 + d, 60. - d, lo, hi)
