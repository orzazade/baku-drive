"""House of a bank, Bakikhanov avenue: two high panes of glass between piers of cream stone, in the middle a bay of blue metal that curls out under the roof and rises over it, a blue belt, a glass top floor set back under a wavy white roof edge.
x along the avenue (to the west), y to the back (south), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

XE, XW, YF, YB = -12.45, 13.45, -15.25, 15.03                       # east and west end of the front, front, rear; way 282647521
OUT = [(XE, YF), (XW, YF), (13.2, YB), (-13.4, YB), (-5.38, 8.0), (-5.25, -8.7)]
FOOT, DOOR, PANE, BAND, FLAT, EDGE = -3.3, 3.2, 12.2, 13.05, 14.4, 16.6; TOP = 18.45        # doors, end of the high panes, cream ledge, end of the blue belt, wavy edge
PIER, BAY0, BAY1 = 1.35, 8.1, 17.8                                  # along the front, metres from the east end
t.STONE = lin('e3d3ac')*.86; t.FRAME = np.array([.52, .55, .58]); S = t.STONE; BLUE, NIGHT, WHITE, BROWN, DARK = np.array([.022, .045, .255]), np.array([.014, .026, .120]), lin('e8e6de')*.88, np.array([.105, .060, .050]), np.array([.03, .03, .032])
CURVE = [(1.75, 2.95), (1.25, 3.25), (.98, 3.75), (.90, 4.4), (.90, 10.3), (1.02, 11.0), (1.35, 11.8), (1.80, 12.5), (1.98, 13.2), (2.0, 16.2), (1.88, 17.1), (1.50, 17.85), (.85, 18.32), (.0, TOP), (-2.2, TOP + .05)]    # (metres before the front, height)


def quad(V, mat, tone): V = np.asarray(V, float); n = np.cross(V[2] - V[0], V[3] - V[1]); b.quads(V[None], (n/np.linalg.norm(n))[None], mat, tone)


def strip(s, a, c, o0, o1, mat, tone, cut=(0, None)):
    """A skin that follows the curve of the bay, from o0 to o1 off it."""
    C = np.array(CURVE); d = np.gradient(C, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; P, Q = C + n*o0, C + n*o1
    for i in list(range(len(C) - 1))[slice(*cut)]: b.along([(*s.at(c, 0.), 0.), (*s.at(a, 0.), 0.)], [tuple(P[i]), tuple(Q[i]), tuple(Q[i + 1]), tuple(P[i + 1])][::1], mat, tone)


def lamellae(s, a, c):
    """Thin blue slats, one over the other, along the whole curve."""
    C = np.array(CURVE); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for v in np.arange(.12, l[-1] - .1, .215):
        i = min(np.searchsorted(l, v) - 1, len(C) - 2); f = (v - l[i])/(l[i + 1] - l[i]); p = C[i] + (C[i + 1] - C[i])*f; d = (C[i + 1] - C[i])/(l[i + 1] - l[i]); n = np.array([d[1], -d[0]]); q = [p - n*.20 - d*.02, p - n*.02 - d*.05, p - n*.02 + d*.05, p - n*.20 + d*.02]; b.along([(*s.at(c, 0.), 0.), (*s.at(a, 0.), 0.)], [tuple(x) for x in q], 'HeroMetal', BLUE*1.25)


def bay(s):
    a, c, w = BAY0, BAY1, 1.05; strip(s, a, a + w, -.45, 0., 'HeroMetal', BLUE); strip(s, c - w, c, -.45, 0., 'HeroMetal', BLUE); strip(s, a + w, c - w, -.50, -.40, 'Glazing', np.array([.022, .036, .075])); lamellae(s, a + w, c - w)
    C = np.array(CURVE); m = np.linspace(a + w, c - w, 7)[1:-1]
    for u in m: strip(s, u - .035, u + .035, -.41, -.20, 'HeroMetal', np.array([.30, .34, .42]), (2, 10))
    s.box(a + .02, c - .02, -.4, 1.70, 2.45, 2.98, 'HeroMetal', BLUE*.9); s.box([a, c - .45], [a + .45, c], -.4, .55, FOOT, 2.5, 'HeroPaint', NIGHT)                       # canopy over the doors
    for z in (4.4, 7.4, 10.3): s.box(a + w, c - w, .30, .56, z - .16, z + .16, 'HeroMetal', NIGHT)
    p = [(o - .44 if z < 17 else o, z) for o, z in CURVE[3:]]; top = [(-2.2, 4.4)] + [(.44, 4.4), (.44, 10.3), (1.4, 12.6), (1.4, 16.4), (.6, 17.6), (-.2, 17.95), (-2.2, 17.98)]
    for u in (a + .06, c - .10): s.plate([(0, 0)], 0, 0, 'HeroMetal', BLUE) if False else b.along([(*s.at(u + .04, 0.), 0.), (*s.at(u, 0.), 0.)], top, 'HeroMetal', NIGHT*1.4)
    s.box(a + .02, c - .02, -2.12, -1.9, FLAT, TOP - .05, 'HeroMetal', NIGHT*1.4)
    x0, x1 = a + .45, c - .45; s.box(x0, x1, -.30, -.24, .16, 2.45, 'Glass', (.045, .055, .062)); k = np.linspace(x0, x1, 7); s.box(np.maximum(k - .04, x0), np.minimum(k + .04, x1), -.26, -.14, .16, 2.45, 'HeroMetal', t.FRAME*.6); s.box(x0, x1, -.26, -.145, [.16, 2.36], [.24, 2.45], 'HeroMetal', t.FRAME*.6); s.box(x0, x1, -.3, .3, FOOT, .16, 'HeroStep', (.17, .165, .16))


def pane(s, a, c):
    """The high glass between a pier and the bay, over a low shop."""
    m, n = 5, 7; s.box(a, c, -.36, -.28, DOOR, PANE, 'Glazing', (.050, .092, .115)); x, z = np.linspace(a, c, m + 1), np.linspace(DOOR, PANE, n + 1); s.box(np.maximum(x - .022, a), np.minimum(x + .022, c), -.31, -.235, DOOR, PANE, 'HeroPaint', WHITE*.75); s.box(a, c, -.31, -.24, np.maximum(z - .022, DOOR), np.minimum(z + .022, PANE), 'HeroPaint', WHITE*.75)
    s.box(a, c, -.40, .06, DOOR - .42, DOOR, 'HeroPaint', BROWN); s.box(a, c, -.36, -.30, .16, DOOR - .42, 'Glass', (.040, .048, .052)); k = np.linspace(a, c, 5); s.box(np.maximum(k - .04, a), np.minimum(k + .04, c), -.32, -.20, .16, DOOR - .42, 'HeroPaint', BROWN*.7); s.box(a, c, -.32, -.205, [.16, 2.2], [.26, 2.28], 'HeroPaint', BROWN*.7); s.box(a, c, -.40, .02, FOOT, .16, 'HeroStep', (.17, .165, .16))


def pier(s, a, c):
    s.box(a, c, -.45, .0, FOOT, PANE, 'HeroStone', S)
    for z in (.25, 3.4, 6.45, 9.5): s.box(a - (.0 if a < .1 else .09), c + (.09 if a < .1 else 0.), .0, .13, z, z + .36, 'HeroStone', S); s.box(a, c, .0, .20, z + .355, z + .52, 'HeroStone', S)
    s.box(a + .12, c - .12, .0, .05, [.95, 4.1, 7.15, 10.2], [3.2, 6.25, 9.3, PANE - .1], 'HeroStone', S)


def wavy(s, a, c, side):
    """The white edge of the roof: it dips towards the bay and swings up at the end of the house."""
    n = 14; x = np.linspace(a, c, n + 1); f = (x - a)/(c - a); f = f if side > 0 else 1 - f; z = 15.95 + .50*(f**2)*1.3 - .32*np.sin(pi*f); o = 1.0 + .25*np.sin(pi*f)
    for i in range(n):
        A, B, C_, D = s.at(x[i], o[i]), s.at(x[i + 1], o[i + 1]), s.at(x[i + 1], -3.), s.at(x[i], -3.); lo, hi = np.array([z[i], z[i + 1], z[i + 1], z[i]]), .62; P = np.array([A, B, C_, D]); V = np.r_[np.c_[P, lo], np.c_[P, lo + hi]]
        for q in ((0, 1, 5, 4), (4, 5, 6, 7), (3, 2, 1, 0)): quad(V[list(q)], 'HeroPaint', WHITE)
    for e, i in ((a, 0), (c, n)): r = [(-3., z[i]), (o[i], z[i]), (o[i], z[i] + .62), (-3., z[i] + .62)]; V = np.array([[*s.at(e, k), v] for k, v in r]); quad(V if i else V[::-1], 'HeroPaint', WHITE)
    return z


def front():
    s = Side((XE, YF), (XW, YF)); L = s.L
    for a, c, q0, q1, side in ((0., PIER, PIER, BAY0, -1), (L - PIER, L, BAY1, L - PIER, 1)):
        pier(s, a, c); pane(s, q0, q1); u, v = min(a, q0), max(c, q1); s.box(u, v, -.45, .0, PANE, FLAT - .012, 'HeroStone', S*.9); t.moulding(s, u, v, PANE - .02, prof=[(0, 0), (.14, .01), (.14, .16), (.30, .26), (.30, .44), (.50, .58), (.50, .80), (0, .86)], tone=S); s.box(u - (.35 if side < 0 else 0), v + (.35 if side > 0 else 0), -.44, .62, BAND, FLAT, 'HeroPaint', BLUE)
        g = s.part(0., L, -1.5); p, r = (u + 2.0, v) if side < 0 else (u, v - 2.0); g.box(p, r, -.12, -.05, FLAT, 16.2, 'Glazing', (.045, .065, .082)); k = np.linspace(p, r, 6); g.box(np.maximum(k - .03, p), np.minimum(k + .03, r), -.10, .0, FLAT, 16.2, 'HeroPaint', WHITE*.8); g.box(p, r, -.10, -.005, [FLAT, 15.3], [FLAT + .06, 15.35], 'HeroPaint', WHITE*.8); e = (u + .3, u + 2.0) if side < 0 else (v - 2.0, v - .3); g.box(*e, -.3, .02, FLAT, 16.1, 'HeroPaint', WHITE*.95); s.box(u, v, -1.6, -.44, FLAT - .1, FLAT - .004, 'HeroPaint', WHITE*.5); wavy(s, u - (.5 if side < 0 else 0), v + (.5 if side > 0 else 0), side)
    bay(s); s.box(BAY0, BAY1, -.9, -.42, FOOT, FLAT, 'HeroPaint', NIGHT)


def rest():
    P = OUT; n = len(P)
    for i in range(1, n):
        s = Side(P[i], P[(i + 1) % n]); L = s.L; a = .46 if i in (1, 2, 3) else 0.; e = L if i != 5 else L; m = max(1, round(L/4.2)); H = [((j + .5)*L/m, 1.8, z, z + 1.7, None) for j in range(m) for z in (1.1, 4.4, 7.6, 10.7)] if i in (1, 2) else []; t.wall(s, a, L, FOOT, FLAT - .008, H, tone=S*.95); [t.window(s, q, split=(2, 1), o=-.18, tone=WHITE*.7) for q in H]; s.box(a, L, -.40, .05, FLAT + .001, FLAT + .5 + .004*i, 'HeroStone', S)
    b.prism(h.grown(P, -.42), FLAT - .3, FLAT + .06, 'HeroPaint', lin('8d8a84')*.6)
    # the set back top floor
    x0, x1, y0, y1 = -4.6, 11.9, YF + 1.8, 9.; b.box(x0, x1, y0, y1, FLAT, 16.0, 'HeroPaint', WHITE*.9); b.box(XE + .35, x0 + .02, y0, -9.2, FLAT, 15.98, 'HeroPaint', WHITE*.9); b.box(x0 - .3, x1 + .3, y0 + .9, y1 + .3, 16.0, 16.2, 'HeroPaint', WHITE*.8); b.box(XE + .2, x0, y0 + .9, -9., 15.98, 16.18, 'HeroPaint', WHITE*.8)
    for u, v in ((0., -2.), (6., 3.)): b.box(u, u + 2.4, v, v + 1.6, 16.2, 17.5, 'HeroPaint', (.55, .55, .54))


def lay(): t.dice = np.random.default_rng(85); h.plain_panes(((.050, .066, .078), (.036, .048, .056), (.070, .090, .104))); front(); rest()


def hull():
    mason.hull.clear(); mason.hull_box(-5.3, 13.2, YF, YB, FOOT, EDGE); mason.hull_box(XE, -5.2, YF, -8.7, FOOT, EDGE); mason.hull_prism([(-5.4, 8.), (-5.2, 8.), (-5.2, YB), (-13.4, YB)], FOOT, FLAT); mason.hull_box(XE + BAY0, XE + BAY1, YF - 1.9, YF + 2., 2.5, TOP)
