"""Trade centre on Ziya Bunyadov avenue: deep blue half round glass bays between strips of white tile, a wine red stone band below and a wine red edge above; at the east end a wide curved wall of blue grey glass in a wine red frame over a dark entrance.
x along the avenue as seen from it (to the west), y to the back (south), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, LOW, G0, G1, CAP, TOP = -3.4, 1.9, 3.0, 13.2, 14.3, 15.2                            # wine red band, glass, cream band, wine red edge
ROWS = 5; EAVE = 16.0                                                                     # rows of glass; edge of the flat walls and of the entrance
XE, XA, XB, XW = -23.1, -8.1, 1.6, 31.2                                                   # east end, entrance part | first bay | long part, west end
YE, YA, YB, BACK = -4.3, -6.6, -9.9, 14.0                                                 # their fronts, the back
WINE, WINE2, WHITE, CREAM, BLUE, GREY, BAR, LINE = lin('6e2f30')*.62, lin('4a2a2c')*.60, lin('d9d8d0')*.84, lin('dcd5ae')*.84, lin('1f3fae')*.50, lin('4f7aa0')*.46, np.array([.40, .41, .41]), np.array([.018, .024, .045])
DARK, BACKC = np.array([.030, .034, .040]), (.016, .018, .024)
BAY = [(-3.35, 3.95, 3.15, YA)] + [(XB + 1.95 + 2.5 + i*(5.0 + 1.87), 2.5, 1.75, YB) for i in range(4)]     # middle, half width, how far it stands out, its wall


def arc(m, h, out, y, n=14):
    """A round front from left to right."""
    r = (h*h + out*out)/(2*out); a = np.arcsin(min(1., h/r)); a = a if out <= h else pi - a; q = np.linspace(-a, a, n + 1); return np.array([(m + r*sin(v), y - r*cos(v) + r - out) for v in q])


def off(P, o):
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]; return P + m*o


def band(P, o0, o1, z0, z1, tone, mat='HeroStone', joints=False):
    """A band along a line; with joints every piece is a little shorter than its place."""
    A, B = off(P, o0), off(P, o1)
    for i in range(len(P) - 1): b.prism([tuple(p) for p in (A[i], B[i], B[i + 1], A[i + 1])], z0, z1, mat, tone*(t.dice.uniform(.96, 1.04) if joints else 1.), below=True)


def tiles(s, a, c, z0, z1, tone, holes=(), wide=.95, high=.95):
    """Tiles with thin dark joints; holes: (middle, width, foot, head)."""
    H = sorted(holes); e = np.r_[a, np.array([v for m, w, *_ in H for v in (m - w/2, m + w/2)]), c]; s.box(e[::2], e[1::2], -.4, -.02, z0, z1, 'HeroStone', tone*.45)
    def lay(u0, u1, v0, v1):
        if u1 - u0 < .04 or v1 - v0 < .04: return
        n, m = max(1, round((u1 - u0)/wide)), max(1, round((v1 - v0)/high)); U, V = np.linspace(u0, u1, n + 1), np.linspace(v0, v1, m + 1); i, k = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m))]; s.box(U[i] + np.where(i == 0, 0., .010), U[i + 1] - np.where(i == n - 1, 0., .010), -.02, .0, V[k] + .010, V[k + 1] - .010, 'HeroStone', tone*(1 + t.dice.normal(0, .02, len(i)))[:, None], skip=(4,))
    for u0, u1 in zip(e[::2], e[1::2]): lay(u0, u1, z0, z1)
    for m, w, f, h in H:
        for v0, v1 in ((z0, f), (h, z1)): s.box(m - w/2, m + w/2, -.4, -.02, v0, v1, 'HeroStone', tone*.45); lay(m - w/2, m + w/2, v0, v1)
        s.box(m - w/2, m + w/2, -.26, -.20, f - .01, h + .01, 'Glazing', DARK*1.6, skip=(4,)); s.box(m - w/2, m + w/2, -.39, -.261, f, h, 'HeroPaint', BACKC, skip=(4,)); n = max(1, round(w/.8)); x = np.linspace(m - w/2 + .03, m + w/2 - .03, n + 1); s.box(x - .03, x + .03, -.21, -.14, f, h, 'HeroPaint', (.55, .55, .53), skip=(4,)); s.box(m - w/2, m + w/2, -.21, -.146, [f, h - .06], [f + .06, h], 'HeroPaint', (.55, .55, .53), skip=(4,))


def curtain(P, z0, z1, tone, split=1):
    """Glass along a line: rows of panes, dark level lines, light round bars that stand out."""
    z = np.linspace(z0, z1, ROWS + 1)
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); L = s.L; x = np.linspace(0., L, split + 1); u, k = [q.ravel() for q in np.meshgrid(np.arange(split), np.arange(ROWS))]; s.box(x[u], x[u + 1], -.08, .0, z[k], z[k + 1], 'Glazing', tone*(1 + t.dice.uniform(-.14, .14, len(u)))[:, None], skip=(4,)); s.box(-.02, L + .02, -.36, -.25, z0, z1, 'HeroPaint', BACKC, skip=(4,)); s.box(-.004, L + .004, -.04, .035, z - .035, z + .035, 'HeroMetal', LINE)
        for v in x[:-1] if i < len(P) - 2 else x: p = s.at(v, .075); b.prism([(p[0] + .045*cos(a), p[1] + .045*sin(a)) for a in np.arange(6)*tau/6], z0 - .06, z1 + .06, 'HeroMetal', BAR, below=True)


def bays():
    """The five half round bays."""
    for i, (m, h, out, y) in enumerate(BAY):
        P = arc(m, h, out, y, 12 if i else 16); curtain(P, G0, G1, BLUE); band(P, -.36, .02, G1, CAP, WHITE, joints=True); band(P, -.36, .10, CAP, TOP, WINE2, joints=True); band(P, -.33, .16, TOP - .10, TOP + .02, WINE2*1.2)
        b.prism([tuple(p) for p in off(P, -.3)], CAP + .1, TOP - .3, 'HeroRoof', (.33, .33, .32))
        if i == 0: band(P, -.36, .06, LOW, G0, WINE, joints=True); band(P, -.36, .03, FOOT, LOW, WHITE, joints=True)
        else: band(P, -.36, .05, G0 - .62, G0, WHITE*1.02, joints=True); b.prism([tuple(p) for p in off(P, -.2)], G0 - .60, G0 - .45, 'HeroStone', WHITE*.8, below=True)


def front():
    # the return beside the entrance, the wall behind the first bay, the return of the long part
    for k, (p, q, lo) in enumerate((((XA, YE + .3), (XA, YA), 0.), ((XA, YA), (BAY[0][0] - BAY[0][1] + .1, YA), .2), ((BAY[0][0] + BAY[0][1] - .1, YA), (XB, YA), 0.), ((XB, YA), (XB, YB), 0.))):
        s = Side(p, q); L = s.L; E = L - .296 if p == (XA, YE + .3) else L; tiles(s, lo, E, G0, EAVE - .7, WHITE); s.box(lo, L, -.4, .05, LOW, G0 - .002, 'HeroStone', WINE); tiles(s, lo, L, FOOT, LOW, WHITE*.98, high=2.7); j = .003*k; s.box(lo, L, -.4 + j, .06, EAVE - .7, EAVE - j, 'HeroStone', WINE2)
    s = Side((XA, YE + .3), (XA, YA)); s.box(1.2, 2.2, .0, .05, .0, 1.86, 'HeroMetal', DARK)
    # wine red upright strips at the corners
    b.box(XA - .10, XA + .55, YA - .10, YA + .295, FOOT, EAVE - .01, 'HeroStone', WINE); b.box(XB - .10, XB + .62, YB - .10, YB + .55, FOOT, EAVE - .01, 'HeroStone', WINE2)
    b.box(XW - .5, XW + .07, YB - .07, YB + .55, FOOT, EAVE - .012, 'HeroStone', WINE2)
    # the long part: strips of tile between the bays, shops below
    s = Side((XB, YB), (XW, YB)); X = [m - XB for m, *_ in BAY[1:]]; e = np.r_[.62, np.array([v for m in X for v in (m - 2.42, m + 2.42)]), s.L - .5]
    for a, c in zip(e[::2], e[1::2]): tiles(s, a, c, G0, EAVE - .7, WHITE, wide=.65)
    for m in X: s.box(m - 2.42, m + 2.42, -.4, -.02, CAP - .2, EAVE - .7, 'HeroStone', WHITE*.95)
    s.box(.62, s.L - .4, -.4, .06, EAVE - .7, EAVE - .004, 'HeroStone', WINE2); s.box(.62, s.L - .4, -.4, .04, G0 - .607, G0, 'HeroStone', WINE2*1.1); g = Side((XB, YB + .9), (XW, YB + .9)); L = g.L; g.box(.3, L - .3, -.10, .0, .12, G0 - .5, 'Glass', DARK*1.4, skip=(4,)); g.box(.3, L - .3, -.6, -.5, .0, G0 - .4, 'HeroPaint', BACKC, skip=(4,)); g.box(.3, L - .3, -.4, .06, FOOT, .14, 'HeroStone', WINE2); x = np.linspace(.35, L - .35, 25); g.box(x - .035, x + .035, -.03, .05, .14, G0 - .5, 'HeroMetal', BAR*.8, skip=(0, 1, 4)); g.box(.3, L - .3, -.6, .9, G0 - .56, G0 - .42, 'HeroStone', WHITE*.7)
    x = np.r_[.36, [m + 3.43 for m in X[:-1]], L - .36]; g.box(x - .35, x + .35, -.4, .88, FOOT, G0 - .5, 'HeroStone', WHITE*.96)


def entrance():
    """The wide curved glass wall in its wine red frame, the dark portal below it."""
    a, c = XE + 1.1, XA - 1.0; m, h = (a + c)/2, (c - a)/2; P = arc(m, h, 1.55, YE, 12); z0, z1 = 3.75, 13.6; curtain(P, z0, z1, GREY); band(P, -.36, .02, z1, z1 + 1.15, WHITE, joints=True); band(P, -.36, .16, z1 + 1.15, EAVE + .1, WINE, joints=True); band(P, -.36, .08, z0 - .5, z0, WINE2)
    b.box([XE, c], [a, XA], YE - .12, YE + .5, FOOT, EAVE + .10, 'HeroStone', WINE); b.box(a - .1, c + .1, YE, YE + .493, z1, EAVE + .096, 'HeroStone', WINE); b.prism([tuple(p) for p in off(P, -.3)], EAVE - .5, EAVE - .3, 'HeroRoof', (.33, .33, .32))
    # the white arched screen over the edge
    q = np.linspace(-1., 1., 15); f = lambda v: 1.35*(1 - v*v)**.5 if abs(v) < 1 else 0.; R = arc(m, h - .5, 1.2, YE + .35, 14)
    for i in range(14): s = Side(R[i], R[i + 1]); L = s.L; s.plate([(.012, EAVE), (L - .012, EAVE), (L - .012, EAVE + .25 + f(q[i + 1])), (.012, EAVE + .25 + f(q[i]))], -.12, .0, 'HeroStone', WHITE)
    # portal: a dark stone frame, a wide door, a side opening with round upper corners
    y = YE - 2.0; s = Side((XE + .2, y), (XA - .15, y)); L = s.L; s.box(.0, L, -2.4, .0, 2.75, 3.62, 'HeroStone', WINE2); s.box(.0, L, -2.4, .10, 3.62, 3.76, 'HeroStone', WINE2*1.25); s.box(.8, L - 5.0, -.02, .06, 2.88, 3.48, 'HeroStone', CREAM); x = np.array([.46, L - 4.2, L - .46]); s.box(x - .435, x + .435, -2.4, .0, FOOT, 2.76, 'HeroStone', WINE2); v = np.array([.6, 1.1, 1.6, 2.1]); [s.box(k - .455, k + .455, -.6, .012, v, v + .07, 'HeroStone', CREAM*.8) for k in x]
    s.box(.02, L - .02, -2.4, -.02, FOOT, .06, 'HeroStep', lin('77706a')*.7)
    u, w, r = L - 3.75, 2.85, .5; s.plate([(u, 2.77), (u, 2.76 - r)] + [(u + r - r*cos(k), 2.76 - r + r*sin(k)) for k in np.linspace(0, pi/2, 6)[1:]], -.5, -.004, 'HeroStone', WINE2); s.plate([(u + w, 2.77)] + [(u + w - r + r*sin(k), 2.76 - r + r*cos(k)) for k in np.linspace(0, pi/2, 6)], -.5, -.004, 'HeroStone', WINE2)
    g = Side((XE + .3, YE + .1), (XA - .2, YE + .1)); L = g.L; g.box(.0, L, -.1, .0, .06, 3.3, 'Glass', DARK, skip=(4,)); g.box(.0, L, -.6, -.5, .0, 3.4, 'HeroPaint', BACKC, skip=(4,)); x = np.linspace(.04, L - .04, 15); g.box(x - .04, x + .04, -.04, .05, .06, 2.8, 'HeroMetal', BAR*.35, skip=(0, 1, 4)); g.box(.0, L, -.04, .044, 2.3, 2.38, 'HeroMetal', BAR*.35)


def others():
    """West end, back and east end: cream tiles with few windows."""
    s = Side((XW, YB), (XW, BACK))
    def grid(s, H, lo, hi):
        """Openings in one column lie over each other: cut the wall into columns first."""
        L = s.L; C = sorted({m for m, *_ in H}); mids = [lo] + [(p + q)/2 for p, q in zip(C, C[1:])] + [L - hi]
        for m, u0, u1 in zip(C, mids, mids[1:]):
            h = sorted((q for q in H if q[0] == m), key=lambda q: q[2]); z = [FOOT] + [(p[3] + q[2])/2 for p, q in zip(h, h[1:])] + [EAVE - .2]
            for q, v0, v1 in zip(h, z, z[1:]): tiles(s, u0, u1, v0, v1, CREAM, [q], wide=1.15, high=1.15)
        s.box(lo, L - hi, -.4, .06, EAVE - .2, EAVE - .008, 'HeroStone', WHITE)
    H = [(m, w, z, z + h) for m in (4., 12., 20.) for w, z, h in ((1.0, 14.3, .5), (1.9, 10.7, 1.35), (1.0, 7.3, 1.35), (1.0, 4.0, 1.35))]; grid(s, H, .5, .0)
    s = Side((XW, BACK), (XE, BACK)); n = 9; grid(s, [(m, 1.9, z, z + 1.3) for m in s.L*(np.arange(n) + .5)/n for z in (.9, 4.2, 7.5, 10.8)], .402, .402)
    s = Side((XE, BACK), (XE, YE + .5)); grid(s, [(m, 1.6, z, z + 1.3) for m in (3.6, 9., 14.4) for z in (4.2, 7.5, 10.8)], .0, .0)


def roof():
    for x0, x1, y0, d in ((XE + .3, XA + .1, YE + .4, 0.), (XA + .1, XB + .1, YA + .3, .004), (XB + .1, XW - .3, YB + .3, .008)): b.box(x0, x1, y0, BACK - .3, EAVE - .75, EAVE - .55 + d, 'HeroRoof', (.36, .36, .35))
    b.box([-4., 14.], [3., 20.], [6., 5.], [11., 10.], EAVE - .6, [EAVE + 2.2, EAVE + 1.6], 'HeroStone', CREAM*.9); b.box([-4.2, 13.8], [3.2, 20.2], [5.8, 4.8], [11.2, 10.2], [EAVE + 2.2, EAVE + 1.6], [EAVE + 2.4, EAVE + 1.8], 'HeroStone', WHITE); x = np.array([-16., -13., 24., 26.8]); b.box(x - 1., x + 1., 2., 3.6, EAVE - .56, EAVE + .7, 'HeroMetal', (.5, .51, .51))


def lay(): t.dice = np.random.default_rng(131); t.STONE = WHITE; bays(); front(); entrance(); others(); roof()


def hull():
    mason.hull.clear(); mason.hull_box(XE, XA, YE, BACK, FOOT, EAVE); mason.hull_box(XA, XB, YA, BACK, FOOT, EAVE); mason.hull_box(XB, XW, YB, BACK, G0 - .6, EAVE); mason.hull_box(XB, XW, YB + .9, BACK, FOOT, G0 - .6)
    for i, (m, h, out, y) in enumerate(BAY): mason.hull_prism([tuple(p) for p in arc(m, h, out, y, 6)], FOOT if i == 0 else G0 - .6, TOP)
    P = arc((XE + XA + .1)/2, 6.4, 1.55, YE, 5); mason.hull_prism([tuple(p) for p in P], 3.2, EAVE); mason.hull_box(XE + .2, XA - .15, YE - 2., YE, 2.75, 3.76); L = XA - .15 - XE - .2
    for k in (.45, L - 4.2, L - .45): mason.hull_box(XE + .2 + k - .45, XE + .2 + k + .45, YE - 2., YE, FOOT, 2.76)
