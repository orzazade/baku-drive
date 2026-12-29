"""Entrance halls 1, 3 and 4 of the metro station Dernegul (Dərnəgül): a stair under a white roof that swings down to the ground behind, between two walls of blue glass on a foot of brown granite.
x to the right of the open front, y to the back, z up; zero is the middle of the hall, z = 0 the paving. The photograph of June 2011 was solved to about one pixel; README.md has the numbers."""
import numpy as np
import mason as m, bodies as bd, curtain as cw, ring, folded
from curtain import lay, unit

dice = np.random.default_rng(1972)
DEEP = -1.1                                               # how far everything reaches into the ground: the passages of the station begin 1.4 m under it
FLOOR = -.7                                               # the unseen block one walks on: the map may put the hall 0.3 m lower than its passage
# The opening of the stairs to the passages (underpass/places.json, laid by its own map), seen from above, against the clock. The stairs with their walls come from there.
WELLS = {1: [(-2.90, -7.07), (2.31, -7.30), (2.70, 1.37), (-2.52, 1.60)], 3: [(-2.69, .30), (2.53, .07), (2.91, 8.74), (-2.31, 8.97)], 4: [(-2.43, -1.24), (2.79, -1.46), (3.16, 7.21), (-2.06, 7.43)]}
WIDE, LONG = 6.74, 18.56                                  # granite foot
SILL, TOP, EDGE, HIGH = .82, 5.63, 5.13, 5.60             # top of the foot; top and lower edge of the roof in front; height of the picture of the glass
OVER, SIDE = .46, .19                                     # how far the roof stands out in front and at the sides
POSTS = .24 + 2.849*np.arange(6)                          # metres behind the front
JOINT = 1.97                                              # the lying joint of the glass
Y0, X1 = -LONG/2, WIDE/2
WALL = .42
WELL, STEPS, RISE, TREAD = 2.35, 20, .155, .31            # the stair: where it begins, its steps

CREAM, GRANITE, STEEL, PALE = np.array([.68, .68, .61]), np.array([.205, .153, .138]), np.array([.40, .41, .41]), np.array([.60, .57, .51])
CEILING, DARK, RED, WHITE, CHROME = np.array([.97, .95, .84]), np.array([.018, .020, .024]), np.array([.50, .02, .025]), np.array([.72, .73, .72]), np.array([.50, .51, .51])
LAMP, GOLD, WOOD, IRON, CONCRETE = np.array([.020, .032, .034]), np.array([.40, .27, .08]), np.array([.150, .042, .030]), np.array([.045, .028, .020]), np.array([.46, .45, .41])

# the roof line, read from the photograph on the plane of its side: metres behind the front, height
_T = np.array([(-.46, 5.63), (.09, 5.36), (.70, 5.07), (1.77, 4.69), (3.09, 4.25), (4.17, 3.92), (5.30, 3.63), (6.81, 3.37), (8.30, 3.12), (9.86, 2.91), (11.39, 2.65), (12.46, 2.49), (13.56, 2.34), (14.71, 2.155), (15.90, 1.88), (16.83, 1.54), (17.62, 1.15), (18.19, .83)])
_L = np.array([(-.46, 5.13), (-.06, 4.89), (.76, 4.46), (1.65, 4.08), (2.71, 3.66), (4.02, 3.32), (5.56, 3.01), (6.97, 2.78), (8.39, 2.57), (9.77, 2.39), (11.22, 2.205), (12.61, 2.01), (14.00, 1.805), (15.16, 1.535), (16.21, 1.19), (17.14, .82)])


def _smooth(P):
    s = np.linspace(P[0, 0], P[-1, 0], 400); z = np.interp(s, P[:, 0], P[:, 1]); k = np.exp(-(np.arange(-24, 25)/11.)**2); k /= k.sum(); q = np.pad(z, 24, mode='reflect', reflect_type='odd'); return s, np.convolve(q, k, 'valid')


_ST, _ZT = _smooth(_T); _SL, _ZL = _smooth(_L)
def top(s): return np.interp(s, _ST, _ZT)
def low(s): return np.interp(s, _SL, _ZL)


def at(x, s, z): x, s, z = np.broadcast_arrays(*[np.asarray(v, float) for v in (x, s, z)]); return np.stack([x, s + Y0, z], -1)


# --- roof -----------------------------------------------------------------------------------------------------------------------------------------------
def strip(P, n, mat, tone):
    """A strip of flat fields between two lines (k, 2, 3), shaded as one curve."""
    P = np.asarray(P, float); k = len(P); N = np.asarray(n, float); V = P.reshape(-1, 3); F = np.concatenate([np.stack([[2*i, 2*i + 1, 2*i + 3], [2*i, 2*i + 3, 2*i + 2]]) for i in range(k - 1)]); q = V[F]; c = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])*N[F[:, 0]//2]).sum(1); F = np.where((c < 0)[:, None], F[:, ::-1], F); NN = np.repeat(N, 2, 0); lay(mat, V, NN, F, bd.place(V, NN, mat), np.broadcast_to(np.asarray(tone, float), V.shape))


def roof():
    x = X1 + SIDE; t = np.linspace(0, 1, 73); s0, s1 = _ST[0] + (_ST[-1] - _ST[0])*t, _SL[0] + (_SL[-1] - _SL[0])*t; A, B = np.stack([s0, top(s0)], 1), np.stack([s1, low(s1)], 1)
    nor = lambda P, up: (lambda g: np.column_stack([0*g[:, 0], -g[:, 1]*up, g[:, 0]*up]))(unit(np.gradient(P, axis=0)))
    cut = np.linspace(-x, x, 6)                                # sheets of metal with sunk joints, side by side and one after the other
    for i in range(5):
        for a, b in zip(range(0, 72, 6), range(6, 73, 6)):
            k = np.arange(a, b + 1); P = np.stack([at(cut[i] + .006, A[k, 0], A[k, 1]), at(cut[i + 1] - .006, A[k, 0], A[k, 1])], 1); P[0, :, 1] += .006; P[-1, :, 1] -= .006; strip(P, nor(A, 1.)[k], 'HeroSteel', CREAM*dice.normal(1, .02))
    strip(np.stack([at(-x + .001, A[:, 0], A[:, 1] - .012), at(x - .001, A[:, 0], A[:, 1] - .012)], 1), nor(A, 1.), 'HeroSteel', CREAM*.35)          # what closes the joints
    strip(np.stack([at(-x, B[:, 0], B[:, 1]), at(x, B[:, 0], B[:, 1])], 1), nor(B, -1.), 'HeroSteel', CEILING)
    for w in (-1, 1): strip(np.stack([at(w*x, B[:, 0], B[:, 1]), at(w*x, A[:, 0], A[:, 1])], 1), np.tile([w, 0., 0.], (73, 1)), 'HeroSteel', CREAM)
    for P, Q, n in ((B[0], A[0], (0, -1., 0)), (B[-1], A[-1], (0, .6, -.8))): bd.quads(np.array([[at(-x, *P), at(x, *P), at(x, *Q), at(-x, *Q)]]), np.array([n]), 'HeroSteel', CREAM)
    for w in (-1, 1): e = np.arange(0, 73, 3); bd.bars(at(w*(x - .03), A[e[:-1], 0], A[e[:-1], 1] + .012), at(w*(x - .03), A[e[1:], 0], A[e[1:], 1] + .012), .06, .05, 'HeroSteel', CREAM*.96)
    # lattice girders across, and rods along
    i = X1 - .34; tone = STEEL*1.5
    for n, s in enumerate(np.arange(.75, 16.2, 1.16)):
        h = low(s) - .035; d = .36 if s < 14 else .24; c = np.linspace(-i, i, 13)
        for z in (h, h - d): bd.bars(at([-i], s, z), at([i], s, z), .06, .06, 'HeroSteel', tone)
        z = np.where(np.arange(13) % 2, h - d + .03, h - .03); bd.bars(at(c[:-1], s, z[:-1]), at(c[1:], s, z[1:]), .032, .032, 'HeroSteel', tone)
        if n % 3 == 1: bd.box([-1.9, .7], [-.7, 1.9], s + Y0 + .10, s + Y0 + .17, h - d - .02, h - d + .05, 'HeroSteel', DARK*2)
    s = np.linspace(.4, 16.6, 19)
    for x_ in np.linspace(-i + .3, i - .3, 6): bd.bars(at(x_, s[:-1], low(s[:-1]) - .055), at(x_, s[1:], low(s[1:]) - .055), .05, .05, 'HeroSteel', tone*.95)


# --- walls ----------------------------------------------------------------------------------------------------------------------------------------------
def walls():
    for w in (-1, 1):
        g = X1 - .055; cuts = [-.02, *(POSTS[1:]), 17.05]
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            for z0, z1 in ((SILL + .02, JOINT), (JOINT, 9.)):
                s = np.linspace(s0 + .004, s1 - .004, 13); up = np.minimum(low(s) + .10, z1 - .004); ok = up > z0 + .02
                if ok.sum() < 2: continue
                s, up = s[ok], up[ok]; lean = np.array([w, dice.normal(0, .004), dice.normal(0, .004)]); tone = np.full(3, dice.normal(.97, .03)); lo = np.full(len(s), z0 + .004)
                for d, v, half in ((0., 1., .5), (-.022, -1., 0.)): P = np.stack([at(w*(g + d), s, lo), at(w*(g + d), s, up)], 1); V = P.reshape(-1, 3); k = len(s); F = np.concatenate([[[2*j, 2*j + 1, 2*j + 3], [2*j, 2*j + 3, 2*j + 2]] for j in range(k - 1)]); F = F if (w*v < 0) else F[:, ::-1]; uv = np.stack([(V[:, 1] - Y0)/LONG, half + np.clip(V[:, 2]/HIGH, 0, .998)*.5], 1); q = V[F[0]]; F = F if np.cross(q[1] - q[0], q[2] - q[0])[0]*w*v > 0 else F[:, ::-1]; lay('HeroGlass', V, np.tile(unit(lean*[v, v, v]), (2*k, 1)), F, uv, tone)
                a, b = at(w*g, s, lo), at(w*(g - .022), s, lo); c, d_ = at(w*g, s, up), at(w*(g - .022), s, up); E = [(a[0], b[0], d_[0], c[0], (0, -1., 0)), (a[-1], b[-1], d_[-1], c[-1], (0, 1., 0))] + [(a[j], a[j + 1], b[j + 1], b[j], (0, 0, -1.)) for j in range(k - 1)] + [(c[j], c[j + 1], d_[j + 1], d_[j], (0, 0, 1.)) for j in range(k - 1)]
                bd.quads(np.array([e[:4] for e in E]), np.array([e[4] for e in E]), 'HeroSteel', np.array([.03, .10, .26]))
                for q in (s0 + .10, s1 - .10):                 # round steel heads that hold the panes
                    for z in ((z0 + .12, z1 - .10) if z1 < 9 else (z0 + .10, (z0 + float(low(q)))/2, float(low(q)) - .14)):
                        if z0 + .05 < z < low(q) - .06: ring.tubes(at([w*(g - .10)], q, z), at([w*(g + .016)], q, z), .024, 'HeroSteel', CHROME, 10)
        i = w*(X1 - .21)
        for n, s in enumerate(POSTS):                          # ladder posts
            h = float(low(s)) - .03; bd.bars(at(i, [s - .13, s + .13], SILL), at(i, [s - .13, s + .13], h), .075, .075, 'HeroSteel', STEEL); z = np.arange(SILL + .30, h - .1, .29); bd.bars(at(i, s - .13, z), at(i, s + .13, z), .05, .05, 'HeroSteel', STEEL*.98); bd.box(i - .13, i + .13, s + Y0 - .22, s + Y0 + .22, SILL, SILL + .045, 'HeroSteel', STEEL)
    # the band over the opening with a dark screen, and a round sign
    x = X1 - .16; bd.box(-x, x, Y0 + .16, Y0 + .30, 3.66, float(low(.2)) + .06, 'HeroSteel', CREAM); y = Y0 - .06; bd.box(-2.90, 2.90, y, Y0 + .17, 3.60, 4.66, 'HeroSteel', STEEL*1.35); a, b = np.meshgrid(np.linspace(-2.82, 2.82, 16)[:-1], np.linspace(3.68, 4.58, 4)[:-1]); bd.box(a.ravel() + .003, a.ravel() + .373, y - .018, y + .01, b.ravel() + .003, b.ravel() + .297, 'HeroSteel', DARK*dice.uniform(.85, 1.35, (45, 1)))
    c = np.array([0., y + .06, 3.28]); ring.tubes(np.array([c - [0, .05, 0]]), np.array([c + [0, .05, 0]]), .31, 'HeroSteel', CHROME*1.1, 40); ring.tubes(np.array([c - [0, .062, 0]]), np.array([c + [0, .062, 0]]), .255, 'HeroSteel', WHITE, 40); bd.bars(np.array([[0, c[1], 3.56]]), np.array([[0, c[1], 3.62]]), .05, .05, 'HeroSteel', STEEL)
    for k, d in ((0, 0.), (2, .0)):
        with m.at(c[0], c[1], k): folded.letters('M', 0., c[2] - .15, .080, .30, .02, RED, 'HeroSteel', middle=True)


# --- granite foot and stair -------------------------------------------------------------------------------------------------------------------------------

def foot(kind):
    rows = (0.02, .21, SILL - .025); inner, outer = X1 - WALL, X1
    for w in (-1, 1):
        bd.box(*sorted((w*inner, w*(outer - .03))), Y0 + .03, -Y0 - .01, DEEP, SILL - .02, 'HeroGranite', GRANITE*.5)
        y = np.linspace(Y0, -Y0, 8)
        for z0, z1 in zip(rows[:-1], rows[1:]):
            for a, b in zip(y[:-1], y[1:]): bd.box(*sorted((w*(outer - .035), w*(outer - (.012 if z0 < .1 else 0.)))), a + .003, b - .003, (z0 if z0 > .1 else -.4) + .003, z1 - .003, 'HeroGranite', GRANITE*dice.normal(1, .07)*(1 + dice.normal(0, .012, 3)))
            bd.box(*sorted((w*(inner + .003), w*(outer - .036))), Y0 + (.012 if z0 < .1 else 0.), Y0 + .035, (z0 if z0 > .1 else -.4) + .003, z1 - .003, 'HeroGranite', GRANITE*dice.normal(.8, .05))
        for a, b in zip(y[:-1], y[1:]): bd.box(*sorted((w*(inner - .035), w*(outer + .018))), a + .002, b - .002 + (.0 if b < 9 else -.0), SILL - .027, SILL, 'HeroGranite', GRANITE*dice.normal(1.15, .05))
        p = np.linspace(Y0 + .004, -Y0 - WALL, 9)              # pale slabs inside, down the stair
        for a, b in zip(p[:-1], p[1:]): bd.box(*sorted((w*(inner - .03), w*(inner + .02))), a + .003, b - .003, DEEP, SILL - .03, 'HeroStone', PALE*dice.normal(1, .035))
    x = np.linspace(-X1 + .04, X1 - .04, 6); bd.box(-X1 + WALL - .05, X1 - WALL + .05, -Y0 - WALL, -Y0 - .035, DEEP, SILL - .02, 'HeroGranite', GRANITE*.5)
    for a, b in zip(x[:-1], x[1:]):
        for z0, z1 in zip(rows[:-1], rows[1:]): bd.box(a + .003, b - .003, -Y0 - .037, -Y0 - (.012 if z0 < .1 else 0.), (z0 if z0 > .1 else -.4) + .003, z1 - .003, 'HeroGranite', GRANITE*dice.normal(1, .07))
        bd.box(a + .002, b - .002, -Y0 - WALL - .03, -Y0 + .017, SILL - .029, SILL - .002, 'HeroGranite', GRANITE*dice.normal(1.15, .05))
    stair(kind)


def stair(kind):
    """The floor of the hall, open where the stairs to the passages go down."""
    i = X1 - WALL - .02; rows = [-.004, .62, 1.5, *np.arange(2.4, LONG - WALL - .5, 1.24), LONG - WALL]; tones = {c: dice.normal(1.02, .03) for c in rows}
    for a, b in zip(np.linspace(-i, i, 5)[:-1], np.linspace(-i, i, 5)[1:]):
        bd.box(a*1.139 + .003, b*1.139 - .003, Y0 - .34 + .003, Y0 - .004, DEEP, .045, 'HeroStone', PALE*dice.normal(1.02, .03))
        for c, d in zip(rows[:-1], rows[1:]):
            for q in m.outside([[(a + .003, Y0 + c + .003), (b - .003, Y0 + c + .003), (b - .003, Y0 + d - .003), (a + .003, Y0 + d - .003)]], WELLS[kind]):
                if abs(m.area(q)) > .004: bd.prism(q, -.35, .045, 'HeroStone', PALE*tones[c])


# --- outside ----------------------------------------------------------------------------------------------------------------------------------------------
YARD = [(-6.5, -21.), (7.5, -21.), (7.5, -13.), (5.9, -6.6), (4.2, 0.), (4.2, 9.9), (-6.5, 9.9)]


def lamp(x, y, arms=2, turn=0.):
    """The iron lamps of the square: 7.6 m, gold rings, arms that curl, a bell over a bowl of glass."""
    P = [(0., .30), (.12, .30), (.12, .23), (.55, .20), (.55, .24), (.63, .24), (.63, .13), (1.05, .10), (1.05, .15), (1.13, .15), (1.13, .072), (3.3, .062), (5.3, .055), (7.45, .035), (7.6, .008)]
    for (a, r0), (b, r1) in zip(P[:-1], P[1:]):
        if b > a: ring.tubes(np.array([[x, y, DEEP if a == 0 else a]]), np.array([[x, y, b]]), r0, 'HeroSteel', LAMP, 14, r2=r1)
    for z, r in ((3.3, .085), (4.35, .08), (5.3, .075), (6.55, .07), (6.95, .07)): ring.tubes(np.array([[x, y, z - .035]]), np.array([[x, y, z + .035]]), r, 'HeroSteel', GOLD, 14)
    c, s = np.cos(turn), np.sin(turn); p = lambda u, z: np.stack([x + c*u, y + s*u, z], 1)
    for w in (1, -1)[:arms]:
        t = np.linspace(np.pi, -.35, 16); u = .40 + .36*np.cos(t); z = 7.05 + .40*np.sin(t); L = p(w*u, z); bd.bars(L[:-1], L[1:], .045, .045, 'HeroSteel', LAMP); bd.bars(p(w*np.array([.04, .04]), np.array([6.15, 6.6])), p(w*np.array([.04, .04]), np.array([6.6, 7.08])), .04, .04, 'HeroSteel', LAMP)
        t = np.linspace(-.35, -4.6, 14); q = np.linspace(.115, .03, 14); L = p(w*(.40 + .36*np.cos(-.35) - .11 + q*np.cos(t)), 7.05 + .40*np.sin(-.35) + .03 + q*np.sin(t)); bd.bars(L[:-1], L[1:], .03, .03, 'HeroSteel', GOLD)
        t = np.linspace(2.6, .3, 9); L = p(w*(.34 + .26*np.cos(t)), 6.82 + .32*np.sin(t)); bd.bars(L[:-1], L[1:], .022, .022, 'HeroSteel', LAMP); e = p(np.array([w*.68]), np.array([0.]))[0]
        for z0, z1, r0, r1, tone in ((6.62, 6.92, .02, .02, LAMP), (6.50, 6.62, .09, .045, LAMP), (6.38, 6.50, .20, .09, LAMP), (6.27, 6.38, .25, .20, LAMP), (6.235, 6.27, .265, .265, LAMP*1.3), (6.13, 6.235, .13, .225, WHITE*.8), (6.07, 6.13, .03, .13, WHITE*.75)): ring.tubes(np.array([[e[0], e[1], z0]]), np.array([[e[0], e[1], z1]]), r0, 'HeroSteel', tone, 18, r2=r1)


def bench(x, y, turn):
    """Seven boards on two curled iron frames. turn: 0 looks to -y."""
    A, a = np.array([[x, y, 0.]]), np.array([turn]); X = lambda *q, tone, mat='HeroSteel': bd.turned(A, a, *q, mat, tone); c, s = np.cos(turn), np.sin(turn)
    for w in (-.80, .80):
        L = np.array([(-.30, -.3), (-.26, .12), (-.10, .22), (.10, .22), (.24, .10), (.30, -.3)]); S = np.array([(-.29, .40), (.17, .37), (.24, .55), (.33, .90)]); R = np.array([(-.29, .40), (-.33, .62), (-.24, .67), (.23, .62)])
        for Q in (L, S, R, np.array([(-.10, .22), (-.22, .39)]), np.array([(.10, .22), (.16, .37)])): P = np.array([(x + c*w - s*u, y + s*w + c*u, z) for u, z in Q]); bd.bars(P[:-1], P[1:], .05, .05, 'HeroSteel', IRON)
    for u in (-.27, -.155, -.04, .075): X(-.95, .95, u, u + .10, .415, .45, tone=WOOD*dice.normal(1, .07))
    for u, z in ((.205, .50), (.245, .62), (.285, .74)): X(-.95, .95, u, u + .035, z, z + .10, tone=WOOD*dice.normal(1, .07))


def bin_(x, y): ring.tubes(np.array([[x, y, .10]]), np.array([[x, y, .62]]), .17, 'HeroSteel', WOOD, 16, r2=.21); ring.tubes(np.array([[x, y, .62]]), np.array([[x, y, .66]]), .23, 'HeroSteel', IRON, 16); bd.bars(np.array([[x - .24, y, 0.], [x + .24, y, 0.]]), np.array([[x - .24, y, .72], [x + .24, y, .72]]), .04, .04, 'HeroSteel', IRON)


def shaft(x, y):
    """The air shaft beside hall 4: eight lattice sides on a stone foot, under a tiled roof."""
    a = np.pi/8 + np.arange(8)*np.pi/4; O = lambda r: np.stack([x + r*np.cos(a), y + r*np.sin(a)], 1); bd.prism(O(2.12), DEEP, 1.42, 'HeroStone', PALE*[.80, .72, .60]); bd.prism(O(2.22), 1.42, 1.54, 'HeroStone', PALE*[.85, .78, .66]); p = O(1.93); q = np.roll(p, -1, 0); bd.prism(O(.9), 1.5, 5.4, 'HeroSteel', DARK*1.5); tone = STEEL*[.34, .31, .27]
    z = lambda P, h: np.column_stack([P, np.full(len(P), h)]); bd.bars(z(p, 1.5), z(p, 5.62), .15, .15, 'HeroSteel', tone)
    for h in (1.62, 2.7, 3.8, 4.9, 5.55): bd.bars(z(p, h), z(q, h), .05, .06, 'HeroSteel', tone)
    d = q - p; ln = np.linalg.norm(d[0])
    for k in range(8):                                          # thin rods crossing twice
        for w in (0, 1):
            for o in np.arange(-ln, 3.9, .27):
                t0, t1 = max(0., -o/ln), min(1., (3.9 - o)/ln)
                if t1 - t0 > .05: f = lambda t: (p[k] + d[k]*(t if not w else 1 - t)); bd.bars(np.array([[*f(t0), 1.62 + o + ln*t0]]), np.array([[*f(t1), 1.62 + o + ln*t1]]), .018, .018, 'HeroSteel', tone*1.1)
    A, B = O(2.36), O(.10); n = 8; j = (np.arange(8) + 1) % 8; bd.prism(A, 5.60, 5.72, 'HeroSteel', DARK*2, below=True)
    for i in range(6):
        u0, u1 = i/6, (i + 1)/6; C0, C1 = A*(1 - u0) + B*u0, A*(1 - u1) + B*u1; z0, z1 = 5.72 + .78*u0 + .03, 5.72 + .78*u1; Q = np.stack([z(C0, z0), z(C0[j], z0), z(C1[j], z1), z(C1, z1)], 1); g = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); bd.quads(Q, np.where(g[:, 2:] < 0, -g, g), 'HeroSteel', np.array([.055, .048, .045])*dice.normal(1, .12)); g = np.column_stack([np.cos(a + np.pi/8), np.sin(a + np.pi/8), 0*a]); bd.quads(np.stack([z(C0, z0 - .035), z(C0[j], z0 - .035), z(C0[j], z0), z(C0, z0)], 1), g, 'HeroSteel', DARK*1.5)
    ring.tubes(np.array([[x, y, 6.45]]), np.array([[x, y, 6.8]]), .07, 'HeroSteel', DARK*2, 10, r2=.02)


def ground(kind):
    def kerb(L): bd.along(np.array([(*p, 0.) for p in L]), [(-.0, DEEP), (.12, DEEP), (.12, .06), (.0, .06)], 'HeroConcrete', CONCRETE)
    y, k, i = Y0 - .36, -Y0 + .02, X1 - .06         # the paving, open where the stair goes down
    for L in ([(-6.5, -21.), (7.5, -21.), (7.5, -13.), (7.5 - 1.6*(y + 13.)/6.4, y), (-6.5, y)], [(-6.5, y), (-i, y), (-i, k), (-6.5, k)], [(i, y), (7.5 - 1.6*(y + 13.)/6.4, y), (5.9, -6.6), (4.2, 0.), (4.2, k), (i, k)], [(-6.5, k), (4.2, k), (4.2, 9.9), (-6.5, 9.9)]): bd.prism(L, DEEP, 0., 'HeroBlocks', np.array([.97, .97, .95]))
    kerb(YARD[1:6][::-1])
    if kind == 1: lamp(9.8, -3.3); bench(10.3, -13.6, np.radians(-62)); bench(18.4, -28.4, np.radians(-62)); bin_(9.7, -12.2)
    if kind == 3: lamp(6.3, 3.4, 1, np.pi); bench(8.2, -17., np.radians(-90)); bin_(8.2, -15.4)
    if kind == 4: lamp(-7.6, -5.6, turn=.2); shaft(-16.2, -9.2); bench(8.2, -17., np.radians(-90)); bin_(8.2, -15.4)


def hull(kind):
    """What cars and people bump into: the side walls, the roof, the floor with the opening of the stairs, lamps, benches."""
    s = np.array([0., 1.8, 4., 7., 10.5, 14., 16.5, 18.56]); up = np.maximum(top(s), SILL); box = lambda x0, x1, y0, y1, z0, z1: m.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    for w in (-1, 1):
        a, b = sorted((w*(X1 - .5), w*X1))
        for i in range(len(s) - 1): m.hull_prism([(a, Y0 + s[i]), (b, Y0 + s[i]), (b, Y0 + s[i + 1]), (a, Y0 + s[i + 1])], FLOOR, [up[i], up[i], up[i + 1], up[i + 1]])
    k = X1 - .49
    # The roof; below it one walks in. In short pieces: the underside of each is flat, and a long one hangs over the stairs lower than the glass. What it needs to be thick lies above the glass.
    f = np.unique(np.concatenate([np.linspace(s[i], s[i + 1], max(2, int(np.ceil((s[i + 1] - s[i])/.8)) + 1)) for i in range(1, len(s) - 1)])); h = np.interp(f, s, up)
    for i in range(len(f) - 1): m.hull_prism([(-k, Y0 + f[i]), (k, Y0 + f[i]), (k, Y0 + f[i + 1]), (-k, Y0 + f[i + 1])], h[i + 1] - .12, [v + .4 for v in (h[i], h[i], h[i + 1], h[i + 1])])
    box(-k, k, -Y0 - WALL, -Y0, FLOOR, SILL)
    for q in m.outside([[(-k, Y0 - .34), (k, Y0 - .34), (k, -Y0 - WALL), (-k, -Y0 - WALL)]], WELLS[kind]):
        if abs(m.area(q)) > .01: m.hull_prism(q, FLOOR, .045)
    m.hull_prism([(-X1 - SIDE, Y0 - OVER), (X1 + SIDE, Y0 - OVER), (X1 + SIDE, Y0 + .3), (-X1 - SIDE, Y0 + .3)], 3.6, TOP); [m.hull_prism(q, FLOOR, 0.) for q in m.outside([YARD], WELLS[kind]) if abs(m.area(q)) > .01]; pole = lambda x, y, r, h: m.hull_prism([(x + r*np.cos(t), y + r*np.sin(t)) for t in np.pi/8 + np.arange(8)*np.pi/4], DEEP, h)
    seat = lambda x, y: box(x - .5, x + .5, y - .9, y + .9, DEEP, .9)
    for x, y in {1: [(9.8, -3.3)], 3: [(6.3, 3.4)], 4: [(-7.6, -5.6)]}[kind]: pole(x, y, .30, 7.6)
    for x, y in {1: [(10.3, -13.6), (18.4, -28.4)], 3: [(8.2, -17.)], 4: [(8.2, -17.)]}[kind]: seat(x, y)
    if kind == 4: pole(-16.2, -9.2, 2.25, 6.5)


def parts(kind): return dict(roof=roof, walls=walls, foot=lambda: foot(kind), ground=lambda: ground(kind)), lambda: hull(kind)
