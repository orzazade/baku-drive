"""The prayer hall: walls of cut stone with pairs of round-headed windows, strips and pilasters, the mouldings that run round it, the flat roof with its dome, the low block towards the minaret."""
import numpy as np
from math import cos, sin, pi, tau
import mason as m, carve, finestone as fs, shape as sh, parts as p
from parts import LIME, WOOD, box, around, frieze, bow, flat, face, plain, trim, shaped

ROWS = np.concatenate([[-1.8, -1., -.2, .6, 1.2, 1.75, 2.29], 2.29 + .39*np.arange(1, 11), [6.52, 6.85, 7.15, 7.4, 7.70, 8.0, 8.24]]); LOWZ, HIGHZ = -1.8, 8.26


def wall(u0, u1, d=0., holes=(), seed=1, z1=HIGHZ, z0=LOWZ, core=(.04, .04)):
    """Deep joints up to 6.2 m, smooth courses over them."""
    k = dict(look=p.look, core=core, d=d)
    fs.wall(u0, u1, z0, 2.29, zs=ROWS, length=(.7, 1.3), seed=seed, bevel=.0022, sink=.004, **k)
    if z1 > 2.3: fs.wall(u0, u1, 2.29, min(z1, 6.19), zs=ROWS, holes=holes, length=(.56, .86), seed=seed + 100, bevel=.0065, sink=.012, **k)
    if z1 > 6.2: fs.wall(u0, u1, 6.19, z1, zs=ROWS, length=(.5, 1.0), seed=seed + 200, bevel=.0022, sink=.004, **k)


def window(uc, d=-sh.IN, w=sh.W2, sill=sh.SILL, spring=sh.SPRING, ring=True, room=0):
    """Reveal, dark wooden frame, painted room behind; round it a carved band between two rolls."""
    h = p.arched(uc, w, sill, spring); carve.edge(h, [(-.010, -.34), (-.010, .007), (.03, .007), (.03, -.03)], d, tone=LIME*.95); D = d - .22; f = p.arched(uc, w, sill, spring, 14)
    carve.edge(f, [(-.075, -.10), (-.075, -.01), (-.055, .0), (0., .0)], D, 'HeroWood', WOOD); top = lambda u: spring + np.sqrt(np.maximum((w - .02)**2 - np.minimum(abs(u), w - .02)**2, 0)); u0 = room/6
    p.slices('HeroPane', uc, w - .02, sill, top, D - .07, np.ones(3), lambda u, z: np.stack([u0 + .01 + (u + w)/(2*w)*(1/6 - .02), .02 + (z - sill)/(spring + w - sill)*.96], -1))
    bar = lambda a, b, z0, z1, o=.0: box(a, b, D - .08, D + o, z0, z1, WOOD, 'HeroWood', 'udDzZ'); t = spring - .14
    bar(uc - w + .03, uc + w - .03, t - .06, t + .06, .02); bar(uc - .045, uc + .045, sill, t, .015); bar(uc - .025, uc + .025, t, spring + w - .04, .0)
    for s in (-1, 1): bar(uc + s*w/2 - w/2 + .06, uc + s*w/2 + w/2 - .06, sill + (t - sill)*.50, sill + (t - sill)*.50 + .045, -.01); bar(uc + s*.09 - .03, uc + s*.09 + .03, sill, t, -.01); bar(uc + s*(w - .10) - .03, uc + s*(w - .10) + .03, sill, t, -.01)
    box(uc - w - .10, uc + w + .10, d - .06, d + .10, sill - .13, sill + .006, trim()[0], sides=p.ALL)
    if not ring: return
    a = np.linspace(0, pi, 19); arc = lambda r: np.stack([uc + r*np.cos(a), spring + r*np.sin(a)], 1); r0, r1 = w + .02, w + .245
    carve.edge(arc(r0), [(-.02, -.02), (-.02, .05), (.015, .055), (.03, .03)], d, tone=trim()[0], shut=False); carve.edge(arc(r1), [(-.03, .03), (-.02, .06), (.02, .07), (.05, .05), (.055, -.02)], d, tone=trim()[0], shut=False); bow('wave', uc, spring, r0 + .025, r1 - .025, 0, pi, d + .032, LIME*1.02, 20)


def pair(us, d=-sh.IN, room=0, **k):
    """Two windows beside each other with the carved block they share."""
    a, b = sorted(us); w = sh.W2; z = sh.SPRING; [window(u, d, room=(room + i) % 6, **k) for i, u in enumerate((a, b))]
    for u0, u1 in ((a + w, b - w), (a - w - .24, a - w), (b + w, b + w + .24)):
        box(u0 - .03, u1 + .03, d - .01, d + .085, z - .055, z + .005, trim()[0], sides=p.ALL); box(u0 - .014, u1 + .014, d - .01, d + .050, z - .30, z - .055, LIME*.97, sides='Duz'); flat('vine', u0 + .01, u1 - .01, z - .295, z - .06, d + .052, LIME*1.02); n = max(2, int((u1 - u0)/.08)); x = np.linspace(u0 + .02, u1 - .02, n + 1); s = z - .42 if u1 - u0 < .3 else z - .56
        for i in range(n): shaped(x[i] + .012, x[i + 1] - .012, [(d - .01, s), (d + .012, s), (d + .034, s + .03), (d + .034, z - .30), (d - .01, z - .30)], trim()[0])


def holes(us): return [p.arched(u, sh.W2, sh.SILL, sh.SPRING) for u in us]


def field(u0, u1, us=(), seed=1, room=0):
    """A stretch of wall that lies back between two strips."""
    wall(u0, u1, -sh.IN, holes(us), seed, core=(-.03, -.03))
    if len(us): pair(us, room=room)


def strips(L, seed=1):
    """Strips in the front plane; their edges close the step to the field."""
    for i, (a, b) in enumerate(L):
        wall(a, b, 0., (), seed + i*7)
        for u, s in ((a, -1), (b, 1)): plain('HeroStone', [[[u, -sh.IN - .03, 1.], [u, 0., 1.], [u, 0., HIGHZ], [u, -sh.IN - .03, HIGHZ]]], LIME*.93, (s, 0, 0))


def pilaster(c, seed):
    """A wide pilaster with a head of hanging folds."""
    w = .735; o = .35; wall(c - w, c + w, o, (), seed, z1=7.46)
    for s in (-1, 1): a, b = sorted((c + s*(w - .060), c + s*(w - .016))); box(a, b, o - .060, o - .016, LOWZ, 7.46, LIME*.5, sides='udD')      # a post inside each corner: no look slips through a joint
    for s in (-1, 1):
        with m.at(c + s*w, -o/2, 1 if s > 0 else 3): wall(-o/2, o/2, 0., (), seed + 5 + s, z1=7.46)
    box(c - w + .004, c + w - .004, -.05, o - .005, 7.452, 8.26, LIME*.8, sides='uD'); p.drops(c - w, c + w, 6, 7.44, 8.0, o, o + .10, LIME, corner=True)
    for s in (-1, 1):
        with m.at(c + s*w, -o/2, 1 if s > 0 else 3): p.drops(-o/2 + .004, o/2 - .004, 2, 7.44, 8.0, 0., .10, LIME)


def plan(d=0., fold=True):
    """The outline of the hall, against the clock, round its pilasters."""
    X, a, b, c = sh.X, sh.Y0, sh.Y1, sh.CUT; q = [sh.MID + s*k for s in (-1, 1) for k in (sh.PIER if s > 0 else sh.PIER[::-1])]; o = .35; P = [(-X + c, a), (X - c, a), (X, a + c)]
    if fold: P += [(X, q[0]), (X + o, q[0]), (X + o, q[1]), (X, q[1]), (X, q[2]), (X + o, q[2]), (X + o, q[3]), (X, q[3])]
    P += [(X, b - c), (X - c, b), (-X + c, b), (-X, b - c)]
    if fold: P += [(-X, q[3]), (-X - o, q[3]), (-X - o, q[2]), (-X, q[2]), (-X, q[1]), (-X - o, q[1]), (-X - o, q[0]), (-X, q[0])]
    return P + [(-X, a + c)]


CORNICE = [(-.16, 8.24), (.05, 8.24), (.05, 8.31), (.09, 8.33), (.15, 8.41), (.15, 8.48), (.27, 8.52), (.33, 8.56), (.36, 8.62), (.36, 8.72), (-.30, 8.75)]


def hall():
    X, c, S = sh.X, sh.CUT, sh.STRIP; e = X - c; g = 9.05; a = sh.PIER[1]
    for y, t in ((sh.Y0, 0), (sh.Y1, 2)):
        with m.at(0, y, t):
            for s in (-1, 1): f = lambda q, r: tuple(sorted((s*q, s*r))); field(*f(a + .36, e - S), [s*u for u in sh.WINDOWS], 11 + t*9 + s, t + s + 1); strips([f(a - .1, a + .36), f(e - S, e)], 21 + 9*t + s*3)
    for x, t in ((X, 1), (-X, 3)):
        with m.at(x, sh.MID, t):
            for s in (-1, 1): f = lambda q, r: tuple(sorted((s*q, s*r))); field(*f(a + .36, 8.55), [s*u for u in sh.WINDOWS], 151 + t*9 + s, t + s + 2); strips([f(a - .02, a + .36), f(8.55, g), f(2.36, sh.PIER[0] + .02)], 61 + 9*t + s*3); pilaster(s*(sum(sh.PIER)/2), 81 + t*3 + s)
            field(-2.36, 2.36, (), 47 + t)
    r = c/2; w = c/np.sqrt(2)
    for x, y, t in ((X - r, sh.Y0 + r, .5), (X - r, sh.Y1 - r, 1.5), (-X + r, sh.Y1 - r, 2.5), (-X + r, sh.Y0 + r, 3.5)):
        with m.at(x, y, t): wall(-w, w, 0., (), 91 + int(t*2))
    P = plan(); around(P, [(-.12, 1.), (.07, 1.), (.07, 2.16), (.05, 2.2), (.03, 2.26), (-.12, 2.30)], piece=1.3); around(P, [(-.16, 6.84), (.03, 6.85), (.055, 6.88), (.055, 6.94), (.02, 6.98), (-.16, 6.99)]); around(P, [(-.16, 7.14), (.03, 7.15), (.05, 7.2), (.05, 7.24), (.09, 7.29), (.10, 7.36), (.10, 7.39), (-.16, 7.42)]); around(P, CORNICE)
    frieze('wave', P, 7.985, 8.225, .018, LIME*.98); around(P, [(-.16, 7.95), (.02, 7.95), (.035, 7.985), (.01, 8.0)], piece=2.); around(P, [(.012, 8.215), (.035, 8.225), (.035, 8.245), (-.05, 8.246)], piece=2.)


def roof():
    """A flat roof of grey felt behind a low white parapet, three small vents, the dome on its low drum."""
    P = np.array(plan(fold=False)); around(P, [(.34, 8.69), (-.28, 8.70), (-.28, sh.ATTIC - .05), (-.24, sh.ATTIC - .04), (-.24, sh.ATTIC), (-.62, sh.ATTIC + .01), (-.62, 8.60)], tone=np.array([.60, .56, .49]), piece=1.6)
    i = [(x*(1 - .42/abs(x)), sh.MID + (y - sh.MID)*(1 - .42/abs(y - sh.MID))) for x, y in P]; n = len(i); c = (0., sh.MID); GREY = np.array([.30, .295, .28]); p.world('HeroPave', [[[*c, 8.69], [*i[k], 8.66], [*(np.array(i[k]) + i[(k + 1) % n])/2, 8.66], [*i[(k + 1) % n], 8.66]] for k in range(n)], np.array([[[x/2.4, y/2.4] for x, y in (c, i[k], (np.array(i[k]) + i[(k + 1) % n])/2, i[(k + 1) % n])] for k in range(n)]), GREY, (0, 0, 1.))
    with m.at(0, sh.MID): dome(2.65, 9.75, 12.9)
    for x, y in ((-6.6, -7.), (6.9, 5.), (-5.4, 6.2)):
        with m.at(x, y): box(-.16, .16, -.16, .16, 8.6, 9.25, np.array([.5, .46, .40]), sides='udD'); box(-.23, .23, -.23, .23, 9.25, 9.33, np.array([.55, .52, .46]), sides=p.ALL)


def dome(r, z0, z1):
    """Sixteen faces of light stone with a soft bend, a roll at the foot, a drum with blind arches, a turned finial."""
    n = 16; a = (np.arange(n + 1) + .5)*tau/n; t = np.linspace(0, 1, 11)*pi/2; R = r*np.cos(t)**.92; Z = z0 + (z1 - z0)*np.sin(t); TONE = np.array([.655, .565, .43]); R[-1] = .10
    for k in range(10):
        q = lambda i, j: np.column_stack([R[j]*np.cos(a[i]), R[j]*np.sin(a[i]), np.full(len(i), Z[j])]); i = np.arange(n); Q = np.stack([q(i, k), q(i + 1, k), q(i + 1, k + 1), q(i, k + 1)], 1); h = (a[1:] + a[:-1])/2; nz = (R[k] - R[k + 1])/(Z[k + 1] - Z[k]); N = np.column_stack([np.cos(h), np.sin(h), 0*h + nz])
        soft = np.stack([np.stack([np.column_stack([np.cos(h), np.sin(h), 0*h + min(12, (r/(z1 - z0))*np.tan(t[j])*1.0)]) for j in (k, k, k + 1, k + 1)], 1)]).reshape(-1, 3); soft /= np.linalg.norm(soft, axis=1)[:, None]; uv = np.stack([np.column_stack([o*R[j]*tau/n + i*1.37, 0*i + (r*t[j])]) for o, j in ((0, k), (1, k), (1, k + 1), (0, k + 1))], 1)/2.2
        face('HeroStone', Q, uv, TONE*(1 + m.rng.normal(0, .035, (n, 1))), N, soft)
    ring = lambda prof, tone: p.turned(0, 0, prof, tone, n, tau/32, tau + tau/32); ring([(r + .06, 8.6), (r + .06, z0 - .26), (r + .10, z0 - .22), (r + .14, z0 - .10), (r + .10, z0 - .04), (r - .02, z0 + .02)], TONE*.96)
    for i in range(n):                                       # blind arches on the drum
        b = i*tau/n; rr = (r + .06)*cos(tau/32)
        with m.at(rr*cos(b), -rr*sin(b), 1 - b/(pi/2)): carve.edge(p.arched(0, .30, 8.72, 9.12, 8), [(-.02, -.10), (-.02, .03), (.03, .03), (.05, -.10)], 0., tone=TONE*1.02)
    p.turned(0, 0, [(.24, z1 - .06), (.20, z1 + .02), (.07, z1 + .07), (.09, z1 + .12), (.17, z1 + .20), (.18, z1 + .28), (.10, z1 + .38), (.05, z1 + .42), (.10, z1 + .46), (.05, z1 + .50), (.03, z1 + .56), (.05, z1 + .62), (.01, z1 + .72)], TONE*.9, 12)
    for b in np.arange(4)*pi/2: shaped_leaf(b, z1 + .55, TONE*.9)


def shaped_leaf(b, z, tone):
    c, s = cos(b), sin(b); q = [(.02, 0), (.08, .02), (.12, .08), (.09, .10), (.02, .06)]; Q = [[[c*x - s*o, s*x + c*o, z + h] for x, h in q] for o in (-.015, .015)]
    for k, F in enumerate(Q): F = np.array(F); plain('HeroStone', [[F[0], F[1], F[2], F[3]], [F[0], F[3], F[4], F[4]*.999 + F[0]*.001]], tone, (s*(1 if k == 0 else -1), -c*(1 if k == 0 else -1), 0.))
    A, B = map(np.array, Q); n = len(q); mid = (A + B).mean(0)/2; plain('HeroStone', [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n)], tone, [(A[i] + A[(i + 1) % n])/2 - mid for i in range(n)])


def block():
    """The low block between the hall and the minaret."""
    x, a, b, top = sh.BLOCK; w = (x - sh.X)/2; L = (b - a)/2; z = ROWS[ROWS < 6.3]; k = dict(look=p.look, bevel=.0065, sink=.012, length=(.56, .86), zs=np.r_[z, top - .5])
    for cx, cy, t, h, s in ((sh.X + w, a, 0, w, 121), (sh.X + w, b, 2, w, 123), (x, (a + b)/2, 1, L, 125)):
        with m.at(cx, cy, t): fs.wall(-h, h, LOWZ, top - .45, seed=s, **k); [fs.wall(e*(h - .36) - .36 - .07*(e < 0), e*(h - .36) + .36 + .07*(e > 0), 2.29, top - .9, d=.07, seed=s + 7 + e, **k) for e in ((-1, 1) if t == 1 else (1,) if t == 0 else (-1,))]
    P = [(sh.X - .2, a), (x, a), (x, b), (sh.X - .2, b)]; around(P, [(-.12, 1.), (.07, 1.), (.07, 2.16), (.03, 2.26), (-.12, 2.30)], shut=False); around(P, [(-.12, top - .95), (.05, top - .94), (.09, top - .86), (.09, top - .82), (-.10, top - .8)], shut=False); around(P, [(-.16, top - .46), (.05, top - .46), (.05, top - .40), (.14, top - .30), (.14, top - .24), (.28, top - .17), (.32, top - .12), (.32, top), (-.4, top + .03)], shut=False)
    p.world('HeroPave', [[[sh.X - .2, a + .3, top + .02], [x - .3, a + .3, top + .02], [x - .3, b - .3, top + .02], [sh.X - .2, b - .3, top + .02]]], [[[0, 0], [1.4, 0], [1.4, 1.6], [0, 1.6]]], np.array([.30, .295, .28]), (0, 0, 1.))


def build(): hall(); roof(); block()
