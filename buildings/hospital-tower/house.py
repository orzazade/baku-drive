"""Hospital tower at the corner of Hasan Aliyev avenue and Khan Shushinski street: eleven floors of white square tiles, a round corner of brown glass between two white pillars, a narrow strip of dark glass with the entrance under it on the avenue, brown bands and small windows in pairs.
x along the avenue as seen from it (to the west), y to the back (south), z up from the pavement. The front and the left side are the streets, the corner between them is round."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, BASE, ROW, ROWS, TOP = -3.3, 1.0, 39./44, 44, 40.6; EAVE = BASE + ROW*ROWS       # stone foot, one row of tiles (four to a floor), upper edge
WHITE, BROWN, FRAME, GLASS, DARK = lin('dcdacf')*.88, lin('6a4a40')*.72, np.array([.050, .040, .036]), np.array([.046, .031, .023]), np.array([.022, .022, .024])
LINE = [(-15.69, 13.82), (-16.15, 2.26), (-14.95, -3.62), (-12.18, -8.18), (-9.36, -10.84), (-4.13, -12.97), (2.74, -13.82), (16.14, -13.82), (16.15, 13.49)]     # the outline on the map
A, B, C, D, E, F = 7.2, 14.3, 17.9, 28.7, 31.1, 33.5                                   # where the white wall, the glass strips, the pillar, the round glass, the pillar and the narrow strip end, metres from the back corner


def path():
    """The street line as a smooth curve: points and lengths."""
    P = [np.array(p) for p in LINE[:8]]; d = [None, (0., -1.)] + [None]*4 + [(1., 0.)]; out = [P[0]]; T = {i: np.array(d[i]) if d[i] else (P[i + 1] - P[i - 1])/np.linalg.norm(P[i + 1] - P[i - 1]) for i in range(1, 7)}
    for i in range(1, 6):
        g = np.linalg.norm(P[i + 1] - P[i]); v = np.linspace(0, 1, 21)[:-1, None]; out += list((2*v**3 - 3*v**2 + 1)*P[i] + (v**3 - 2*v**2 + v)*g*T[i] + (3*v**2 - 2*v**3)*P[i + 1] + (v**3 - v**2)*g*T[i + 1])
    Q = np.array(out + [P[6], P[7]]); return Q, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])


PATH, LONG = path(); END = float(LONG[-1]); at = lambda u: np.array([np.interp(u, LONG, PATH[:, i]) for i in (0, 1)])


def cells(line, a, c, n, windows=(), bands=(), lo=0, hi=ROWS, thick=.40, back=False):
    """A wall of square tiles, n across. windows: columns with a window in every floor; bands: rows of brown tiles."""
    U = np.linspace(a, c, n + 1); Z = BASE + ROW*np.arange(ROWS + 1); open_ = lambda i, r: i in windows and r % 4 in (1, 2) and r > 3
    for i in range(n):
        s = Side(line(U[i]), line(U[i + 1])); r = lo; L = s.L
        while r < hi:
            q = r
            while q < hi and open_(i, q) == open_(i, r): q += 1
            if open_(i, r):
                s.box(0., L, -.26, -.20, Z[r], Z[q], 'Glazing', GLASS*(.9 if t.dice.random() < .7 else 2.2)); s.box([.0, L - .06], [.06, L], -.20, -.13, Z[r], Z[q], 'HeroPaint', FRAME); s.box(.0, L, -.20, -.134, [Z[r], Z[q] - .06, Z[r] + ROW*1.3], [Z[r] + .06, Z[q], Z[r] + ROW*1.3 + .05], 'HeroPaint', FRAME); s.box(-.03, L + .03, -.12, .05, Z[r] - .035, Z[r] + .012, 'HeroMetal', WHITE*.75)
            else:
                s.box(0., L, -thick, .0, Z[r] - (.003*(i % 2) if r == lo else 0.), Z[q], 'HeroStone', WHITE*.62)
                if not back: k = np.arange(r, q); T = np.where(np.isin(k, bands)[:, None], BROWN, WHITE)*(1 + t.dice.normal(0, .018, len(k)))[:, None]; s.box(.012, L - .012, .0, .022, Z[k] + .012, Z[k + 1] - .012, 'HeroStone', T, skip=(4,))
            r = q


def glass(a, c, n, tone=GLASS, o=.0, lo=0, hi=ROWS - 2, split=2, spandrel=True):
    """Brown glass: n flat panels along the line, a thin bar at every pane, a dark row in every floor."""
    U = np.linspace(a, c, n + 1); Z = BASE + ROW*np.arange(ROWS + 1)
    for i in range(n):
        s = Side(at(U[i]), at(U[i + 1])); L = s.L; r = np.arange(lo, hi); f = r % 4
        for g in (0, 1, 2, 3):
            k = r[f == g]
            if len(k): s.box(0., L, o - .10, o + .0, Z[k], Z[k + 1], 'Glazing', (tone*(1.9 if g == 0 and spandrel else 1.)*(1 + t.dice.uniform(-.16, .16, len(k)))[:, None]), skip=(4,))
        x = np.arange(split)*L/split + .001; s.box(x - .022, x + .022, o - .06, o + .045, Z[lo], Z[hi], 'HeroMetal', FRAME); s.box(.004, L - .004, o - .055, o + .035, Z[r] - .020, Z[r] + .020, 'HeroMetal', FRAME); s.box(0., L, o - .5, o - .101, Z[lo] - .02, Z[hi], 'HeroPaint', (.03, .024, .02), skip=(4,))
    s = Side(at(c - .02), at(c)); s.box(-.03, .02, o - .06, o + .045, Z[lo], Z[hi], 'HeroMetal', FRAME)


def along(a, c, n, o0, o1, z0, z1, mat, tone):
    U = np.linspace(a, c, n + 1); P = [Side(at(max(u - .05, 0)), at(min(u + .05, END))) for u in U]; m = [p.at(min(.05, u) if u < .05 else .05, 0) for p, u in zip(P, U)]; k = [p.n for p in P]
    for i in range(n): b.prism([m[i] + k[i]*o0, m[i] + k[i]*o1, m[i + 1] + k[i + 1]*o1, m[i + 1] + k[i + 1]*o0], z0, z1, mat, tone, below=True)


def streets():
    n = round((END - F)/.8); cells(at, 0., A, 9, windows=(2, 4, 6)); cells(at, B, C, 5); cells(at, D, E, 3); cells(at, F, END, n, windows=(4, 6, 11, 13, 18, 20), bands=(13, 14, 21, 22, 29, 30, 37, 38))
    glass(A, A + 2.6, 3); glass(B - 2.6, B, 3); glass(C, D, 11, split=1); glass(E, F, 3, tone=DARK*1.5, o=-.25, split=1, lo=4)
    s = Side(at(A + 2.6), at(B - 2.6)); s.box(0., s.L, -.5, .05, BASE + .003, EAVE - 2*ROW, 'HeroMetal', BROWN*.9); z = BASE + ROW*np.arange(4, ROWS - 2, 4); s.box(0., s.L, .04, .062, z - .015, z + .015, 'HeroMetal', FRAME)
    for a, c, k in ((A, B, 4), (C, D, 11), (E, F, 3)):
        U = np.linspace(a, c, k + 1)
        for i in range(k): s = Side(at(U[i]), at(U[i + 1])); s.box(.0, s.L, -.5, .02, EAVE - 2*ROW, EAVE, 'HeroStone', WHITE); 
    along(0., END, 60, -.45, .10, FOOT, BASE - .012, 'HeroStone', WHITE*.80); along(0., END, 60, -.5, .16, EAVE, EAVE + .30, 'HeroStone', WHITE*.97); along(0., END, 60, -.45, .04, EAVE + .30, TOP, 'HeroStone', WHITE*.93)


def others():
    """The side to the green tower and the back."""
    P, Q, R = np.array(LINE[7]), np.array(LINE[8]), np.array(LINE[0])
    for j, (p, q, w) in enumerate(((P, Q, (3, 5, 11, 13, 19, 21, 28, 30)), (Q, R, (4, 6, 12, 14, 24, 26, 33, 35)))):
        L = float(np.linalg.norm(q - p)); n = round(L/.8); f = lambda u, p=p, q=q, L=L: p + (q - p)*u/L; m = Side(p, q); k = np.arange(ROWS); cells(f, .402, L - .402*j, n, windows=w, thick=.40); [m.box(v + .012, v + .39, .0, .022, BASE + ROW*k + .012, BASE + ROW*(k + 1) - .012, 'HeroStone', WHITE) for v in ((0., L - .402) if j else (0.,))]; e = .003*j; m.box(.01, m.L - .01, -.45, .10, FOOT, BASE - .014 - e, 'HeroStone', WHITE*.80); m.box(.01, m.L - .01, -.5, .15, EAVE - .002 - e, EAVE + .298 - e, 'HeroStone', WHITE*.97); m.box(.01, m.L - .01, -.45, .035, EAVE + .298 - e, TOP - .004 - e, 'HeroStone', WHITE*.93)
    k = [at(u) for u in np.linspace(0., END, 40)] + [Q]; c = np.mean(k, 0); b.prism([p + (c - p)/np.linalg.norm(c - p)*.45 for p in k], EAVE - .6, EAVE - .2, 'HeroRoof', (.24, .235, .23))
    b.box([-6., 4.], [1.5, 9.5], [1., 5.], [8., 9.5], EAVE - .3, [EAVE + 3.1, EAVE + 1.9], 'HeroStone', WHITE*.85); b.box([-6.2], [1.7], [.8], [8.2], EAVE + 3.1, EAVE + 3.3, 'HeroMetal', (.42, .42, .42)); b.box([6., 6., 9.5], [8., 8., 11.5], [-7., -3., -7.], [-5., -1., -5.], EAVE - .3, EAVE + .9, 'HeroMetal', (.42, .42, .42))


def doors():
    """The white porch under the narrow strip and the flat roof over the side door."""
    s = Side(at(E - .3), at(F + 2.2)); L = s.L; o = 1.9; s.box([-.1, L - .5], [.4, L + .0], -.05, o, FOOT, 3.7, 'HeroStone', WHITE*.96); s.box(-.12, L + .02, -.1, o + .05, 3.7, 4.75, 'HeroStone', WHITE*1.0); s.box(-.12, L + .02, .0, o + .10, 3.62, 3.70, 'HeroMetal', FRAME*2); s.box(-.3, L + .2, .1, o + 1.2, FOOT, .14, 'HeroStep', WHITE*.6); s.box(-.7, L + .6, .1, o + 1.6, FOOT, .02, 'HeroStep', WHITE*.55)
    s.box(.4, L - .5, .24, .30, .14, 3.62, 'Glass', (.030, .034, .036)); x = np.linspace(.44, L - .54, 5); s.box(x - .04, x + .04, .30, .38, .14, 3.62, 'HeroMetal', FRAME*2); s.box(.4, L - .5, .30, .375, [.14, 2.4], [.22, 2.5], 'HeroMetal', FRAME*2)
    s = Side(at(A + .3), at(B - .3)); s.box(-.1, s.L + .1, .0, 2.2, 3.72, 4.30, 'HeroStone', WHITE); s.box([.1, s.L - .4], [.4, s.L - .1], 1.7, 2.0, FOOT, 3.72, 'HeroStone', WHITE*.95); s.box(-.1, s.L + .1, .1, 2.4, FOOT, .14, 'HeroStep', WHITE*.6); s.box(1.9, s.L - 1.9, .11, .17, .14, 3.4, 'Glass', (.030, .034, .036)); x = np.linspace(1.9, s.L - 1.9, 4); s.box(x - .05, x + .05, .10, .25, .14, 3.4, 'HeroMetal', FRAME*2); s.box(1.85, s.L - 1.85, .10, .245, [2.4, 3.36], [2.5, 3.46], 'HeroMetal', FRAME*2)


def lay():
    t.dice = np.random.default_rng(43); t.STONE = WHITE; streets(); others(); doors()


def hull():
    mason.hull.clear(); mason.hull_prism([tuple(at(u)) for u in np.linspace(0., END, 18)] + [LINE[8]], FOOT, TOP)
    for a, c, o, z in ((E - .3, F + 2.2, 1.9, 4.75), (A + .3, B - .3, 2.2, 4.3)): s = Side(at(a), at(c)); mason.hull_prism([tuple(s.at(0., -.3)), tuple(s.at(0., o)), tuple(s.at(s.L, o)), tuple(s.at(s.L, -.3))], FOOT if o < 2 else 3.6, z)
