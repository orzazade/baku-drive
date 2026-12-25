"""The car of 2012: a black glass box with sky-blue edges on a slope. 0 is the top of the rails, -y looks uphill. Its posts lean, so that they stand upright on a climb of 10.5 degrees."""
import numpy as np
import mason as m, cladding as cl
from shell import dice, STEEL, SILVER
from rails import GAUGE, SLOPE
L, BLUE, INK = 4.15, np.array([.012, .30, .60]), np.array([.012, .012, .014])
# half of the section: (x, z)
HALF = [(1.00, .44), (1.09, .62), (1.155, .90), (1.19, 1.25), (1.205, 1.70), (1.205, 2.20), (1.19, 2.62), (1.165, 2.84), (1.10, 2.93)]
SEC = np.array(HALF + [(-x, z) for x, z in HALF[::-1]]); at = lambda x, y, z: (x, y - (z - 1.6)*SLOPE, z)
bx = lambda x0, x1, y0, y1, z0, z1, tone, mat='HeroPaint', bevel=.0: cl.box(x0, x1, y0, y1, z0, z1, np.asarray(tone, float), mat, bevel)


def ring(y0, y1, grow, tone, mat, parts=None):
    """The section drawn along the car, as flat strips with smooth sides. grow: metres outside the body."""
    k = len(SEC); T = np.roll(SEC, -1, 0) - SEC; n = cl.unit(np.stack([T[:, 1], -T[:, 0]], 1)); v = cl.unit(n + np.roll(n, 1, 0)); P = SEC + v*grow
    for i in range(k):
        j = (i + 1) % k
        if parts is not None and i not in parts: continue
        q = [at(P[i][0], y0, P[i][1]), at(P[j][0], y0, P[j][1]), at(P[j][0], y1, P[j][1]), at(P[i][0], y1, P[i][1])]; a, b = (n[i], n[i]) if i in (len(HALF) - 1, k - 1) else (v[i], v[j]); cl.put(mat, q, [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], m.quads(1), np.zeros((4, 2)), tone)
    return P


def plate(P, n, tone, mat='HeroPaint', uv=None): P = np.asarray(P, float); cl.put(mat, P, np.tile(np.asarray(n, float), (len(P), 1)), [[0, i, i + 1] for i in range(1, len(P) - 1)], np.zeros((len(P), 2)) if uv is None else uv, tone)


def side_glass(s, y0, y1, z0, z1, out=.012, tone=1.):
    """Panes that follow the bulge of the side."""
    Z = [z0] + [z for x, z in HALF if z0 + .05 < z < z1 - .05] + [z1]; X = lambda z: np.interp(z, [q[1] for q in HALF], [q[0] for q in HALF]) + out; u0 = dice.random()
    for a, b in zip(Z[:-1], Z[1:]): q = [at(s*X(a), y0, a), at(s*X(a), y1, a), at(s*X(b), y1, b), at(s*X(b), y0, b)]; n = cl.unit(np.array([s*(b - a), 0, -(X(b) - X(a))])); plate(q, n, np.full(3, tone*.55), 'HeroGlass', [(u0 + y/24., (z - .3)/10.5 + .05) for y, z in ((y0, a), (y1, a), (y1, b), (y0, b))])


def car():
    k = len(SEC); ring(-L, L, 0., INK, 'HeroPaint'); half = len(HALF)
    for e in (-1, 1):                                    # both ends: a dark plate, the great pane, blue edges round it
        E = lambda x, z, d=0.: at(x, e*(L + d), z); n = cl.unit(np.array([0, e, e*SLOPE]) if e > 0 else np.array([0, -1., -SLOPE])); P = [E(x, z) for x, z in SEC]; plate(P, (0, e, 0), INK)
        P = ring(e*(L - .13), e*(L + .055), .022, BLUE, 'HeroPaint', [i for i in range(k) if i != k - 1]); inner = SEC*[.93, 1] + [0, 0]
        for i in range(k - 1):
            a, b, c, d = P[i], P[i + 1], SEC[i + 1]*[.945, 1.] - [0, .05 if SEC[i + 1][1] > 2.8 else 0], SEC[i]*[.945, 1.] - [0, .05 if SEC[i][1] > 2.8 else 0]; plate([E(*a, .055), E(*b, .055), E(*c, .055), E(*d, .055)], (0, e, 0), BLUE); plate([E(*d, .055), E(*c, .055), E(*c, .0), E(*d, .0)], (-np.sign(d[0] + c[0])*1., 0, 0) if abs(c[0] - d[0]) < .3 else (0, 0, -1), BLUE*.8)
            plate([at(*x) for x in ((a[0], e*(L - .13), a[1]), (b[0], e*(L - .13), b[1]), (SEC[i + 1][0], e*(L - .13), SEC[i + 1][1]), (SEC[i][0], e*(L - .13), SEC[i][1]))], (0, -e, 0), BLUE*.8)
        w = 1.075; rows = [(1.16, 1.09), (1.70, 1.10), (2.30, 1.10), (2.84, 1.06)]; u0 = dice.random()
        for (a, xa), (b, xb) in zip(rows[:-1], rows[1:]): plate([E(-xa, a, .03), E(xa, a, .03), E(xb, b, .03), E(-xb, b, .03)], n, np.full(3, .6), 'HeroGlass', [(u0 + x/9., (z - 1.1)/3.2 + .1) for x, z in ((-xa, a), (xa, a), (xb, b), (-xb, b))])
        plate([E(-1.0, .50, .028), E(1.0, .50, .028), E(1.085, 1.12, .028), E(-1.085, 1.12, .028)], n, INK*1.4)
        for x in (-.80, .80): c = np.array(E(x, .72, .03)); d = np.array([0, e, 0]); m.tube([(q*[1, -1, 1]) for q in (c - d*.02, c + d*.02)], .085, 18, 'HeroSteel', SILVER*.7); m.tube([(q*[1, -1, 1]) for q in (c + d*.015, c + d*.032)], .062, 16, 'HeroGlow', np.array([.9, .88, .8]) if e < 0 else np.array([.75, .06, .04]))
        for x in (-.52, .52): c = np.array(E(x, .50, 0.)); m.tube([(q*[1, -1, 1]) for q in (c, c + [0, e*.26, 0])], .055, 12, 'HeroSteel', SILVER*.8); m.tube([(q*[1, -1, 1]) for q in (c + [0, e*.24, 0], c + [0, e*.30, 0])], .10, 14, 'HeroSteel', STEEL*.6)
        cl.beam(E(-.62, .50, .10), E(.62, .50, .10), .10, .09, SILVER*.75, 'HeroSteel'); a, b = np.array(E(.10, 1.2, .06)), np.array(E(.48, 2.15, .05)); cl.beam(a, b, .025, .02, INK*.8, 'HeroPaint', (1, 0, 0)); cl.beam(b - (b - a)*.55 + [.034, e*.014, 0], b + [.034, e*.014, .16], .035, .015, INK*.8, 'HeroPaint', (1, 0, 0))
        for z in (1.42, 1.52, 1.95): cl.beam(E(-1.05, z, .034), E(1.05, z, .034), .004, .022, STEEL*.55, 'HeroSteel')          # the rails inside, seen through the pane
    # sides: windows between dark posts, a door of two leaves in the middle
    Y = [-L + .22, -L + 1.12, -L + 2.02, -L + 2.92, -.66, 0., .66, L - 2.92, L - 2.02, L - 1.12, L - .22]
    for s in (-1, 1):
        for i, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
            door = i in (4, 5); side_glass(s, a + .035, b - .035, .62 if door else 1.15, 2.62)
            if door:
                for y in (a + .012, b - .042): z = [.55, 1.2, 1.9, 2.66]; X = lambda q: np.interp(q, [h[1] for h in HALF], [h[0] for h in HALF]) + .02; [cl.beam(at(s*X(p), y + .015, p), at(s*X(q), y + .015, q), .05, .03, STEEL*.35, 'HeroSteel', (1, 0, 0)) for p, q in zip(z[:-1], z[1:])]
        cl.beam(at(s*1.21, -L + .16, 2.70), at(s*1.21, L - .16, 2.70), .05, .10, SILVER*.75, 'HeroSteel'); cl.beam(at(s*1.05, -L + .16, .50), at(s*1.05, L - .16, .50), .12, .10, STEEL*.5, 'HeroSteel')
    # roof: grey sheet, flaps over the seats and the plate of the machine
    R = lambda x, y, z: at(x, y, z); cl.body([(-1.13, 2.925), (1.13, 2.925), (1.10, 2.965), (0, 3.0), (-1.10, 2.965)], lambda a, b, t: at(a, t, b), -L + .10, L - .10, SILVER*.62, 'HeroSteel')
    for y, tilt in ((-2.9, .10), (-1.0, .0), (1.0, .10), (2.9, .0)):
        for q, z in ((.62, .0),): a = np.array(at(0, y - q, 3.03)); b = np.array(at(0, y + q, 3.03 + tilt)); cl.beam(a, b, 1.66, .035, INK*3, 'HeroPaint'); [cl.beam(a + [x, .02, -.035], b + [x, -.02, -.035 - tilt], .05, .05, SILVER*.5, 'HeroSteel') for x in (-.80, .80)]
    # below: frame, axles, wheels, the clamp of the rope
    for s in (-1, 1): bx(s*.40 - .06, s*.40 + .06, -L + .4, L - .4, .30, .46, STEEL*.35, 'HeroSteel')
    for y in (-2.75, 2.75):
        m.tube([(-.68, -y, .30), (.68, -y, .30)], .05, 10, 'HeroSteel', STEEL*.4)
        for s in (-1, 1): x = s*GAUGE/2; m.tube([(x - .045, -y, .30), (x + .045, -y, .30)], .30, 26, 'HeroSteel', STEEL*.45); m.tube([(x - s*.045 - .012, -y, .30), (x - s*.045 + .012, -y, .30)], .335, 26, 'HeroSteel', STEEL*.4); bx(s*.45 - .05, s*.45 + .05, y - .22, y + .22, .22, .42, STEEL*.3, 'HeroSteel')
    bx(-.25, .27, -L + .6, -L + 1.3, .06, .40, STEEL*.35, 'HeroSteel'); bx(-.8, .8, -1.2, 1.2, .24, .45, INK*2)
