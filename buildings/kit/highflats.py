"""Parts of tall houses of flats on a wide base: outlines with round corners, ledges and parapets along them, corner loggias with a round front, balconies, rows of windows.
Outlines are lists of (x, y) against the clock, so the outside lies to the right of the way, as in faced.Side. dice, STONE and FRAME of kit/stately.py are used; set them there."""
import numpy as np
from math import cos, sin, tan, atan2, pi
import bodies as b, stately as t
from faced import Side


def unit(a, c): d = np.array(c, float) - np.array(a, float); return d/np.linalg.norm(d)
def out(d): return np.array([d[1], -d[0]])


def sides(P, close=True): n = len(P); return [Side(P[i], P[(i + 1) % n]) for i in range(n if close else n - 1)]


def grown(P, d):
    """The outline moved outwards by d, one number or one for each side."""
    n = len(P); d = [d]*n if np.ndim(d) == 0 else d; R = []
    for i in range(n):
        u, v = unit(P[i - 1], P[i]), unit(P[i], P[(i + 1) % n]); a, c = np.array(P[i], float) + out(u)*d[i - 1], np.array(P[i], float) + out(v)*d[i]; k = u[0]*v[1] - u[1]*v[0]
        R.append(tuple(a + u*(((c - a)[0]*v[1] - (c - a)[1]*v[0])/k)) if abs(k) > 1e-6 else tuple(a))
    return R


def corner(p, q, r, R, n=8):
    """The points of a round corner at q between p and r."""
    u, v = unit(q, p), unit(q, r); w = np.arccos(np.clip(u@v, -1, 1)); l = R/tan(w/2); a = np.array(q) + u*l; m = np.array(q) + (u + v)/np.linalg.norm(u + v)*(R/sin(w/2)); s = atan2(*(a - m)[::-1]); e = pi - w; k = np.sign(-u[0]*v[1] + u[1]*v[0]); return [tuple(m + R*np.array([cos(s + k*e*i/n), sin(s + k*e*i/n)])) for i in range(n + 1)]


def rounded(P, R, n=8):
    """The outline with round corners; R: one radius or one for each corner, 0 keeps it sharp."""
    m = len(P); R = [R]*m if np.ndim(R) == 0 else R; return [q for i in range(m) for q in (corner(P[i - 1], P[i], P[(i + 1) % m], R[i], n) if R[i] else [tuple(map(float, P[i]))])]


def rim(P, z0, z1, o0, o1, mat, tone, close=True):
    """A straight band along an outline, from o0 to o1 before it."""
    A = np.array(P, float)
    if close: m = (A[-1] + A[0])/2; A = np.concatenate([[m], A, [m]])
    b.along([(*p, 0.) for p in A[::-1]], [(o0, z0), (o1, z0), (o1, z1), (o0, z1)], mat, tone)


def notch(P, d, deep):
    """An outline whose corners are cut out for loggias: d: how far along both sides (0: none). Gives the outline and, for each corner, its (A, B, back corner)."""
    Q, C, n = [], {}, len(P)
    for i in range(n):
        if not d[i]: Q.append(tuple(P[i])); continue
        u, v = unit(P[i - 1], P[i]), unit(P[i], P[(i + 1) % n]); p = np.array(P[i], float); A, B = p - u*d[i], p + v*d[i]; a, c = -out(u)*deep, -out(v)*deep; k = u[0]*v[1] - u[1]*v[0]; g = (B + c) - (A + a); I = A + a + u*((g[0]*v[1] - g[1]*v[0])/k); Q += [tuple(A), tuple(A + a), tuple(I), tuple(B + c), tuple(B)]; C[i] = (A, B, A + a, I, B + c)
    return Q, C


def parapet(path, z, tone, high=1.05, thick=.13, mat='HeroStone', low=.26): rim(path, z - low, z + high, -thick, 0., mat, tone, close=False)


def glazed(path, z0, z1, tone, mat='HeroPane', every=1, o=-.06, bar=.05):
    """A loggia closed with windows along its round front."""
    for i, s in enumerate(sides(path, False)):
        if s.L < .02: continue
        k = int(t.dice.integers(0, 24)); s.pane(-.005, s.L + .005, z0, z1, o - .02, k) if mat == 'HeroPane' else s.box(0, s.L, o - .05, o - .02, z0, z1, mat, (.03, .034, .036))
        if s.L > 1.3: n = round(s.L/.75); x = np.arange(1, n)*s.L/n; s.box(x - bar/2, x + bar/2, o - .04, o + .03, z0, z1, 'HeroPaint', tone)
        if i % every == 0: s.box(-bar/2, bar/2, o - .05, o + .035, z0, z1, 'HeroPaint', tone)
    for a, c in ((z0, z0 + .06), (z0 + (z1 - z0)*.68, z0 + (z1 - z0)*.68 + .045), (z1 - .06, z1)): rim(path, a, c, o - .045, o + .025, 'HeroPaint', tone, close=False)


def loggia(P, i, cut, R, Z, high, tone, frame, share=.45, bulge=.3, n=8, under=None):
    """The round fronts of the loggias at corner i of the outline P, one for each floor height in Z; `share` of them are closed with glass."""
    A, B, a, I, c = cut; p, q, r = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = unit(p, q), unit(q, r); g = grown(P, bulge); path = [tuple(A + out(u)*bulge)] + corner(g[i - 1], g[i], g[(i + 1) % len(P)], R, n) + [tuple(B + out(v)*bulge)]; k = bulge - .015; g = grown(P, k); y = A + u*.004; x = B - v*.004; flat = [tuple(y)] + [tuple(y + out(u)*k)] + corner(g[i - 1], g[i], g[(i + 1) % len(P)], R - .015, n) + [tuple(x + out(v)*k)] + [tuple(x), tuple(c - v*.004), tuple(I), tuple(a + u*.004)]
    for k, z in enumerate(Z):
        b.prism(flat, z - .2, z, 'HeroStone', tone*.93, top=('HeroStone', tone*.7), below=True); parapet(path, z, tone)
        for e, w in ((A, u), (B, v)): g = out(w)*(bulge - .006); s = Side(e, e + g) if w is u else Side(e + g, e); s.box(0, s.L, -.12, .001, z - .255, z + 1.045, 'HeroStone', tone)
        if t.dice.random() < share: glazed(path, z + 1.05, z + high - .26, frame, every=2)
    return path


def balcony(s, m, w, deep, R, Z, tone, high=3., frame=None, share=0., n=6):
    """Balconies with round corners on a flat wall: middle m, width w."""
    A, B, C, D = (tuple(s.at(m + x, o)) for x, o in ((-w/2, 0.), (-w/2, deep), (w/2, deep), (w/2, 0.))); path = [A] + corner(A, B, C, R, n) + corner(B, C, D, R, n) + [D]; k = .015; A, B, C, D = (tuple(s.at(m + x, o)) for x, o in ((k - w/2, 0.), (k - w/2, deep - k), (w/2 - k, deep - k), (w/2 - k, 0.))); flat = [A] + corner(A, B, C, R - k, n) + corner(B, C, D, R - k, n) + [D]
    for z in Z:
        b.prism(flat, z - .2, z, 'HeroStone', tone*.93, top=('HeroStone', tone*.7), below=True); parapet(path, z, tone)
        if frame is not None and t.dice.random() < share: glazed(path, z + 1.05, z + high - .26, frame, every=2)


def cooler(s, u, z): s.box(u - .42, u + .42, .06, .36, z, z + .58, 'HeroPaint', (.62, .62, .60)); s.disc(u - .10, z + .29, .21, .355, .375, 'HeroPaint', (.12, .12, .12), 12)


def row(s, z0, z1, n, pier, bottom, top, tone, frame, o=-.3, split=(3, 1), mat='HeroStone', a=0., c=None, bar=.06):
    """A wall with n wide windows from `bottom` to `top`."""
    c = s.L if c is None else c; w = (c - a)/n; H = [(a + (i + .5)*w, w - pier, bottom, top, None) for i in range(n)]; t.wall(s, a, c, z0, z1, H, o0=-.45, mat=mat, tone=tone); [t.window(s, h, split=split, o=o, tone=frame, bar=bar) for h in H]; return H


def recess(s, m, w, z0, z1, deep, tone, frame, holes, mat='HeroPaint', o0=-.45, wall=.448, soffit=None):
    """The room behind an open balcony: an opening w wide from z0 to z1 in a wall `wall` thick gets a rear wall `deep` behind the front, cheeks, floor and ceiling. holes: openings of the rear wall counted from its left end, heights over z0."""
    q = s.part(m - w/2, m + w/2, -deep); K = [(u, v, z0 + f, z0 + e, None) for u, v, f, e in holes]; t.wall(q, .004, w - .004, z0 - .1, z1 + .1, K, o0=-.2, mat=mat, tone=tone); [t.window(q, k, split=(2, 1), o=-.08, tone=frame, bar=.07) for k in K]
    s.box([m - w/2 - .2, m + w/2], [m - w/2, m + w/2 + .2], -deep - .1, o0, z0 - .1, z1 + .1, mat, tone); s.box(m - w/2, m + w/2, -deep - .02, -wall, [z0 - .15, z1], [z0, z1 + .15], mat, tone*.9 if soffit is None else soffit); return q


def plain_panes(tones=((.085, .105, .118), (.060, .074, .084), (.115, .135, .145)), mat='Glazing'):
    """From now on Side.pane lays closed panes of one plain material instead of the pictures of darkpanes.py: for houses whose glass has a colour of its own."""
    T = np.array(tones)
    def pane(s, u0, u1, z0, z1, o, k, tone=.30): s.box(u0, u1, o - .03, o, z0, z1, mat, T[k % len(T)] if k % 11 else T[k % len(T)]*1.35)
    Side.pane = pane
