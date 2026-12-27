"""Round tower on Alasgar Gayibov street: thirteen floors of blue mirror glass between double beige bands, two round halves with a fold between them, dark blind walls with small windows on the back half, a low black and beige annex along the street.
x along the street as seen from it (to the south), y to the back (east), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, BASE, FLOOR, FLOORS = -3.4, 6.6, 3.2, 13; TOP = BASE + FLOOR*FLOORS; CROWN = TOP + 1.9   # foot, lowest band, floors, last band, parapet
R, CY, CUT = 20.0, 2.0, 71.8                                                                   # both round halves: circle of R round (0, -CY) and (0, CY), cut CUT degrees from the middle
BAND, GAP = .92, 1.1                                                                           # the double band of a floor; how far the glass over the annex stands back
BEIGE, BLUE, FRAME, BLACK = lin('b9ae9c')*.86, lin('5670ae')*.56, np.array([.030, .036, .055]), np.array([.018, .017, .021])
AF, AS, AX0, AX1, DEEP, AH, AB = -31.0, .24, -16.5, 16.0, 18.5, 5.4, 3.7                       # the annex: its front y = AF + AS x, from AX0 to AX1, depth, height, where the black starts


def arc(cy, a0, a1, n, r=R):
    q = np.radians(np.linspace(a0, a1, n + 1)); return np.stack([r*np.sin(q), cy - r*np.cos(q)], 1)


def parts():
    """The outline from the front left, against the clock: (kind, points)."""
    e = np.array([R*sin(np.radians(CUT)), -CY - R*cos(np.radians(CUT))]); m = lambda P: np.asarray(P)[::-1]*[-1, 1]
    fold = np.array([e, [17.2, -6.75], [14.9, -5.9]]); mid = np.array([[14.9 + .75*(1 - ((v - .5)/.5)**2), -5.9 + 10.7*v] for v in np.linspace(0, 1, 10)]); pier = np.array([mid[-1], [14.95, 5.6]]); side = np.array([pier[-1], [e[0], -e[1]]])
    back = lambda a0, a1, n: arc(CY, a0, a1, n); q = 180 - CUT; d = 12.; s = 14.
    return [('glass', arc(-CY, -CUT, CUT, 42)), ('fold', fold), ('glass', mid), ('pier', pier), ('side', side), ('dark', back(q, q + d, 4)), ('light', back(q + d, q + d + s, 5)), ('glass', back(q + d + s, 360 - q - d - s, 27)), ('light', back(360 - q - d - s, 360 - q - d, 5)), ('dark', back(360 - q - d, 360 - q, 4)), ('side', m(side)), ('pier', m(pier)), ('glass', m(mid)), ('fold', m(fold))]


def ribbon(P, o0, o1, z0, z1, mat, tone, step=.0, close=False):
    """A band along a line, outside is to the right of the way."""
    P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if close else P; d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1] + (n[-1:] if close else 0), n[:-1] + n[1:], n[-1:] + (n[:1] if close else 0)]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]
    for i in range(len(P) - 1): e = step*(i % 2); b.prism([P[i] + m[i]*o0, P[i] + m[i]*(o1 - e), P[i + 1] + m[i + 1]*(o1 - e), P[i + 1] + m[i + 1]*o0], z0, z1 - e, mat, tone, below=True)


Z = BASE + FLOOR*np.arange(FLOORS + 1)


def glass(P):
    """Blue mirror glass in every floor: a low row under a high one, thin bars, whole groups a little lighter."""
    n = len(P) - 1; group = np.repeat(t.dice.uniform(.72, 1.25, (n//3 + 2, FLOORS)), 3, 0)[:n]*(1 + t.dice.uniform(-.10, .10, (n, FLOORS)))
    for i in range(n):
        s = Side(P[i], P[i + 1]); L = s.L; k = Z[:-1]
        s.box(0., L, -.10, 0., k + BAND - .05, k + FLOOR + .05, 'Glazing', BLUE*group[i][:, None], skip=(4,)); s.box(-.022, .022, -.05, .035, k + BAND - .04, k + FLOOR + .04, 'HeroMetal', FRAME); s.box(.004, L - .004, -.05, .026, k + BAND + .62, k + BAND + .665, 'HeroMetal', FRAME); s.box(0., L, -.45, -.101, BASE, TOP, 'HeroPaint', (.014, .018, .034), skip=(4,))


def rings(P):
    """The double beige bands."""
    for k in range(FLOORS + 1):
        z = Z[k]; ribbon(P, -.35, .16, z, z + .50, 'HeroStone', BEIGE*(1 + .03*(k % 2)), .005); ribbon(P, -.35, .06, z + .50, z + .60, 'HeroMetal', BEIGE*.30, .004); ribbon(P, -.35, .24, z + .60, z + BAND, 'HeroStone', BEIGE*1.04, .005)


def walls(kind, P):
    if kind == 'pier': ribbon(P, -.5, .30, FOOT, CROWN - .2, 'HeroStone', BEIGE)
    elif kind == 'light':
        for i in range(len(P) - 1):
            s = Side(P[i], P[i + 1]); L = s.L; z = np.arange(BASE, CROWN - .5, FLOOR/3); hi = np.minimum(z + FLOOR/3, CROWN - .15); s.box(0., L, -.45, -.02, FOOT, CROWN - .16, 'HeroStone', BEIGE*.55); s.box(.01, L - .01, -.02, .0, z + .01, hi - .01, 'HeroStone', BEIGE*(1 + t.dice.normal(0, .02, len(z)))[:, None], skip=(4,)); s.box(.0, L, -.02, .0 - .004*(i % 2), FOOT, BASE - .02, 'HeroMetal', BLACK*1.4)
    elif kind == 'dark':
        for i in range(len(P) - 1):
            s = Side(P[i], P[i + 1]); L = s.L; z = np.arange(FOOT, CROWN - .6, FLOOR/2); s.box(0., L, -.45, -.02, FOOT, CROWN - .15, 'HeroStone', BLACK*.6); s.box(.01, L - .01, -.02, .0, z + .01, np.minimum(z + FLOOR/2, CROWN - .15) - .01, 'HeroMetal', BLACK*(1.3 + t.dice.uniform(-.1, .1, len(z)))[:, None], skip=(4,))
    elif kind == 'side':
        s = Side(*P); L = s.L; w = (L/2 - 1.45, L/2 + 1.45); k = Z[:-1]; s.box([.0, w[1]], [w[0], L], -.45, 0., FOOT, CROWN - .18, 'HeroStone', BLACK*1.2); s.box(*w, -.45, .06, np.append(k, TOP), np.append(k + 1.15, CROWN - .17), 'HeroStone', BLACK*1.5); s.box(*w, -.45, -.004, FOOT, BASE - .004, 'HeroStone', BLACK*1.2)
        s.box(*w, -.30, -.20, k + 1.1, k + FLOOR + .05, 'Glazing', BLUE*t.dice.uniform(.9, 1.5, FLOORS)[:, None], skip=(4,)); s.box(*w, -.44, -.302, BASE, TOP, 'HeroPaint', (.014, .018, .034))
        for u in np.linspace(*w, 4): s.box(u - .03, u + .03, -.21, -.13, k + 1.15, k + FLOOR, 'HeroMetal', FRAME)


def tower():
    K = parts(); loop = lambda P: np.vstack(P)
    runs = [loop([K[13][1][:-1], K[0][1][:-1], K[1][1][:-1], K[2][1]]), K[7][1]]; runs[0] = loop([K[12][1][:-1], runs[0]])
    for P in runs:
        glass(P); rings(P); ribbon(P, -.35, .10, TOP + BAND, CROWN - .3, 'HeroStone', BEIGE*.98, .005); ribbon(P, -.4, .26, CROWN - .3, CROWN, 'HeroStone', BEIGE*1.05, .005)
        ribbon(P, -GAP - 1.6, .14, BASE - .22, BASE - .004, 'HeroPaint', BLACK*1.6)                       # the underside of the lowest floor
        n = len(P) - 1; q = np.asarray(P); ribbon(q, -GAP - .1, -GAP, .3, BASE - .2, 'Glass', BLUE*.40); ribbon(q, -GAP - .2, -GAP + .12, FOOT, .3, 'HeroStone', BLACK*1.5)
        for i in range(n):
            s = Side(q[i], q[i + 1]); s.box(-.03, .03, -GAP - .06, -GAP + .05, .3, BASE - .2, 'HeroMetal', FRAME)
            if i % 6 == 3: s.box(-.45, .45, -GAP - .3, -.12, FOOT, BASE - .21, 'HeroStone', BLACK*2.0)
    for kind, P in K:
        if kind in ('pier', 'side', 'dark', 'light'): walls(kind, P)
    c = [p for k, P in K for p in P[:-1]]; L = np.array(c); d = np.diff(np.vstack([L, L[:1]]), axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    b.prism([tuple(p*.985) for p in L], TOP + .35, TOP + .6, 'HeroRoof', (.23, .23, .235)); b.box([-7.], [7.], [-5.], [6.], TOP + .5, TOP + 4.4, 'HeroStone', BEIGE*.9); b.box([-7.2], [7.2], [-5.2], [6.2], TOP + 4.4, TOP + 4.6, 'HeroMetal', BEIGE*.6); b.box([9., 9., -12.], [11.5, 11.5, -9.], [-7., -3., 1.], [-5., -1., 4.], TOP + .5, TOP + 1.7, 'HeroMetal', (.42, .42, .43))
    # the entrance at the back, under a flat black roof
    y = CY + R; b.box([-4.2], [4.2], [y - 1.4], [y + 2.6], 3.5, 4.0, 'HeroMetal', BLACK*1.6); b.box([-3.9, 3.5], [-3.5, 3.9], y + 1.9, y + 2.3, FOOT, 3.5, 'HeroStone', BLACK*2.); b.box(-4.6, 4.6, y - 1.3, y + 3., FOOT, .14, 'HeroStep', BEIGE*.6); b.box(-1.8, 1.8, y - GAP - .1, y - GAP + .16, .14, 2.9, 'Glass', BLUE*.3); x = np.linspace(-1.8, 1.8, 5); b.box(x - .05, x + .05, y - GAP - .1, y - GAP + .22, .14, 2.93, 'HeroMetal', FRAME*.8)


def annex():
    """Beige plates below, a long dark window, a black belt on top, along the street."""
    A = np.array([AX0, AF + AS*AX0]); B = np.array([AX1, AF + AS*AX1]); u = (B - A)/np.linalg.norm(B - A); v = np.array([-u[1], u[0]]); C, D = B + v*DEEP, A + v*DEEP; f = Side(A, B); L = f.L
    w0, w1, z0, z1 = 1.6, L - 1.6, 2.15, 3.15
    def plates(s, a, c, lo, hi, high=.72, wide=1.8):
        n, m = max(1, round((c - a)/wide)), max(1, round((hi - lo)/high)); U, Y = np.linspace(a, c, n + 1), np.linspace(lo, hi, m + 1); i, k = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m))]; s.box(U[i] + .007, U[i + 1] - .007, -.03, .0, Y[k] + .007, Y[k + 1] - .007, 'HeroStone', BEIGE*1.12*(1 + t.dice.normal(0, .015, len(i)))[:, None], skip=(4,))
    f.box(.02, L - .02, -.4, -.03, FOOT, z0, 'HeroStone', BEIGE*.6); f.box([.02, w1], [w0, L - .02], -.4, -.03, z0, AB, 'HeroStone', BEIGE*.6); f.box(w0, w1, -.4, -.03, z1, AB, 'HeroStone', BEIGE*.6); plates(f, 0., L, -.6, z0); plates(f, 0., w0, z0, z1, 1.); plates(f, w1, L - .9, z0, z1, 1.); plates(f, 0., L - .9, z1, AB, .6)
    f.box(w0, w1, -.24, -.16, z0 - .02, z1 + .02, 'Glass', (.030, .034, .042)); x = np.linspace(w0, w1, 17); f.box(x - .03, x + .03, -.17, -.08, z0, z1, 'HeroMetal', FRAME*.8); f.box(L - .9, L + .0, -.03, .06, z0, AB - .02, 'Glass', BLUE*.5); f.box([L - .92, L - .48], [L - .86, L - .42], .05, .09, z0, AB - .02, 'HeroMetal', FRAME)
    for s in (Side(B, C), Side(D, A)): s.box(.41, s.L - .02, -.4, -.03, FOOT, AB, 'HeroStone', BEIGE*.6); plates(s, .0, s.L - .02, -.6, AB)
    s = Side(C, D); s.box(.01, s.L - .01, -.4, .0, FOOT, AB, 'HeroStone', BEIGE)
    ribbon([A, B, C, D], -.45, .10, AB, AH, 'HeroMetal', BLACK*1.25, close=True)
    for s in (f, Side(B, C), Side(D, A)): x = np.arange(1.2, s.L - .3, 1.2); s.box(x - .008, x + .008, .09, .106, AB + .02, AH - .02, 'HeroMetal', BLACK*.6)
    k = .4; b.prism([tuple(A + u*k + v*k), tuple(B - u*k + v*k), tuple(C - u*k - v*k), tuple(D + u*k - v*k)], AH - .9, AH - .6, 'HeroRoof', (.10, .10, .105)); return A, B, C, D


def lay(): t.dice = np.random.default_rng(67); t.STONE = BEIGE; tower(); annex()


def hull():
    mason.hull.clear(); L = [tuple(p) for k, P in parts() for p in P[:-1][::(3 if len(P) > 12 else 1)]]; mason.hull_prism(L, FOOT, CROWN); u = np.array([1, AS])/np.hypot(1, AS); v = np.array([-u[1], u[0]]); A, B = np.array([AX0, AF + AS*AX0]), np.array([AX1, AF + AS*AX1]); mason.hull_prism([tuple(p) for p in (A, B, B + v*DEEP, A + v*DEEP)], FOOT, AH); mason.hull_box(-7., 7., -5., 6., CROWN, TOP + 4.5); mason.hull_box(-4.2, 4.2, CY + R - 1.4, CY + R + 2.6, 3.5, 4.0)
