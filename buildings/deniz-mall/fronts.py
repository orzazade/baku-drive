"""The eight leaning glass fronts with their white bars, and the eight white legs between them."""
import numpy as np
import shape as S
import curtain as cw, lattice as lt
from curtain import unit
from shape import out
from shells import grid

WHITE, BAR, POST, SLAT = (.80, .795, .78), (.70, .70, .68), (.10, .11, .115), (.19, .185, .18)
ROW, COL = 1.33, 2.0; UP = np.array([0, 0, 1.])


def front(k):
    n0 = 1/np.hypot(1, S.LEAN); up = np.array([0, S.LEAN*n0, n0]); o = np.array([0, n0, -S.LEAN*n0]); at = lambda a, b: out(np.stack([a, S.GLASS_Y + up[1]*b, S.DECK + up[2]*b], -1), k)
    h = lambda b: S.DECK + up[2]*np.asarray(b)
    def inside(a, b): z = h(b); y = S.GLASS_Y + up[1]*np.asarray(b); return np.minimum(S.shell(a, np.clip(y, 0, None)) - 1.12 - z, S.leg_x(z) + .06 - np.abs(a))
    f = lt.Face(at, out(o, k), inside); A = np.arange(-11, 12)*COL; m = int(31/ROW); b = np.arange(m + 1)*ROW
    lt.panes(f, A, b[:-1], b[1:], mat='Glass', kind='room', tilt=.0016, bow=.0022, even=.05)
    lt.uprights(f, A, b[:-1], b[1:], wide=.05, out=.02, deep=.06, mat='Frame', tone=POST); lt.ledges(f, A, b[:-1], wide=.13, out=.36, deep=.05, mat='White', tone=BAR)
    if k % 2:                                            # behind every second front a long stair runs down from the left to the right: its pale under side shows as a slanting band
        q = lambda x, z: out(np.array([x, S.glass_y(z) + .045, z]), k)
        for u in np.linspace(0, .9, 10): x0, x1 = -9.5 + 23.5*u, -9.5 + 23.5*(u + .1); z = lambda x: 31.7 - .59*(x + 9.5); _quad([q(x0, z(x0) - 2.3), q(x1, z(x1) - 2.3), q(x1, z(x1)), q(x0, z(x0))], out(o, k), 'Glass', (1., 1., 1.), uv=((.80, .78), (.84, .78), (.84, .97), (.80, .97)))
    for x in (-8., 6.):                                  # glass doors to the terrace, in white frames
        P = lambda a, z, d=0.: out(np.array([a, S.glass_y(z) + d, z]), k); e = out(np.array([1., 0, 0]), k); q = out(np.array([0, 1., 0]), k); z0, z1 = S.DECK - .1, S.DECK + 2.5
        for c in (0., 1.5, 3.): cw.strip([P(x + c, z0, .3), P(x + c, z1, -.3)], [e]*2, [q]*2, ((-.07, .07), (-.5, .28)), mat='White', tone=BAR)
        cw.strip([P(x - .07, z1, -.3), P(x + 3.07, z1, -.3)], [[0, 0, 1.]]*2, [q]*2, ((-.07, .07), (-.5, .30)), mat='White', tone=BAR)
        for c in (.07, 1.57): cw.plate([P(x + c, z0, .42), P(x + c + 1.36, z0, .42), P(x + c + 1.36, z1 - .07, -.18), P(x + c, z1 - .07, -.18)], out(o, k), 'Glass', (.9, .9, .9), uv=np.array([(.255, .01), (.37, .01), (.37, .24), (.255, .24)]))


def leg(k):
    """One leg in the axes of the valley: x across, y outwards, z up. Two wings that fold back to a dark louvred field, a bulging plate, a window, a door."""
    H = S.LIFT; D = S.DECK - H[1]; H = H[1]; w = lambda x, y, z: np.array([S.S_*y - S.C*x, S.C*y + S.S_*x, z])          # from the axes of a front to those of the valley (right side of it)
    pr = .22; O = [w(S.leg_x(z + H), S.glass_y(z + H) + pr, z) for z in (D, 21.5, 25.4)]; O[0][2] = D - .3; z = 26.
    for _ in range(60): z += .4*(float(S.shell(S.leg_x(z + H), S.glass_y(z + H) + pr)) - H - .62 - z)
    O.append(w(S.leg_x(z + H), S.glass_y(z + H) + pr, z))
    roof = lambda t, d: float(S.shell(S.S_*d - S.C*t, S.C*d + S.S_*t)) - H - .62                      # just inside the shell over a point of the leg
    a, b = O[3], np.array([3.6, 62.6, 27.2]); ridge = [np.array([*(a + (b - a)*u)[:2], roof(*(a + (b - a)*u)[:2])]) for u in (.2, .4, .6, .8)]
    I4, I3, K, I1 = np.array([3.6, 62.6, roof(3.6, 62.6)]), np.array([1.68, 61.3, 19.2]), np.array([3.45, 62.5, 15.3]), np.array([2.5, 61.5, D - .3])
    J = np.array([2.6, 62.25, 17.3])             # where the bulging plate bends
    side = np.array([S.S_, S.C, 0])*.6           # straight back into the glass front
    for m in (1, -1):
        M = np.array([m, 1, 1.]); g = lambda p: out(np.array(p)*M + S.LIFT[1]*UP, k + .5)
        for poly in ([O[1], O[2], O[3], *ridge, I4, I3], [O[1], I3, J, K], [O[0], O[1], K, I1]):
            for i in range(1, len(poly) - 1):
                t = [poly[0], poly[i], poly[i + 1]]; q = np.array([g(p) for p in t]); n = np.cross(q[1] - q[0], q[2] - q[0]); f = out(np.array([m*.2, 1., 0]), k + .5)
                if n@f < 0: q = q[::-1]; n = -n
                cw.plate(q, n, 'White', WHITE, size=3.)
                cw.plate((q - unit(n)*.008)[::-1], -n, 'White', np.array(WHITE)*.6, size=3.)            # its inner side, for looks from below on the other side
        back = lambda p, d=1.1: p - np.array([0, d, 0])                     # the edges of the wings run back into the house
        for a, b in ((I4, I3), (I3, J), (J, K), (K, I1)): _quad([g(a), g(b), g(back(b)), g(back(a))], out(np.array([-m*1., .3, 0]), k + .5), 'White', np.array(WHITE)*.94)
        for a, b in zip(O[:-1], O[1:]): _quad([g(a), g(b), g(b - side), g(a - side)], out(np.array([m*1., .1, 0]), k + .5), 'White', np.array(WHITE)*.94)
        c = np.mean(O, 0); inn = lambda p: p + unit(c - p)*.2 - np.array([0, .004, 0]); lo = np.array(WHITE)*.7       # an inner face and a back, seen from below where the wing leans out over the valley
        for a, b in zip(O[:-1], O[1:]): _quad([g(inn(a)), g(inn(b)), g(inn(b) - side), g(inn(a) - side)], out(np.array([-m*1., -.1, 0]), k + .5), 'White', lo); _quad([g(a - side), g(b - side), g(inn(b) - side), g(inn(a) - side)], out(np.array([-m*S.S_, -S.C, 0]), k + .5), 'White', lo)
        for a, b in zip(O[:-1], O[1:]): _quad([g(a), g(b), g(inn(b)), g(inn(a))], out(np.array([0, 1., 0]), k + .5), 'White', lo)
        a = O[-1]; _quad([g(a), g(a - side), g(inn(a) - side), g(inn(a))], UP, 'White', lo)
        _slit(g, O[0], O[1], I1, K, k, m)
    g = lambda p: out(np.array(p) + S.LIFT[1]*UP, k + .5); f = out(np.array([0., 1, 0]), k + .5)
    # dark louvred field at the top, with a seam in the middle
    Y = lambda z: 60.7 + (z - 19.15)/9.85; up = [(t, 61.5, roof(abs(t), 61.5)) for t in (3.55, 2.7, 1.8, .9, 0., -.9, -1.8, -2.7, -3.55)]; T = [np.array([-1.75, 60.7, 19.15]), np.array([1.75, 60.7, 19.15])] + [np.array([t, Y(z), z]) for t, _, z in up]
    for i in range(1, len(T) - 1): q = np.array([g(T[0]), g(T[i]), g(T[i + 1])]); n = np.cross(q[1] - q[0], q[2] - q[0]); cw.plate(q if n@f > 0 else q[::-1], n if n@f > 0 else -n, 'Dark', SLAT)
    for z in np.arange(19.4, 27., .24):
        X = 1.75 + 1.7*(z - 19.15)/8.05; m = max(0., (z - 24.)/3.2*3.45)
        for a, b in ((-X, X),) if m == 0 else ((-X, -m), (m, X)): cw.strip([g((a, Y(z), z)), g((b, Y(z), z))], [[0, 0, 1.]]*2, [f]*2, ((-.05, .05), (-.02, .07)), mat='Dark', tone=np.array(SLAT)*1.35)
    cw.strip([g((0, 60.7, 19.15)), g((0, Y(24.3), 24.3))], [out(np.array([1., 0, 0]), k + .5)]*2, [f]*2, ((-.04, .04), (-.02, .09)), mat='Dark', tone=(.05, .05, .05))
    # the bulging plate
    A = np.array([[(-1.68, 61.3, 19.2), (0, 61.42, 19.2), (1.68, 61.3, 19.2)], [(-2.6, 62.25, 17.3), (0, 62.7, 17.3), (2.6, 62.25, 17.3)], [(-3.45, 62.5, 15.3), (0, 63.1, 15.3), (3.45, 62.5, 15.3)]]); P = out(A + S.LIFT[1]*UP, k + .5)
    for i in range(2):
        for j in range(2): _quad([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]], f, 'White', WHITE)
    u = np.array([(-3.45, 62.5, 15.3), (0, 63.1, 15.3), (3.45, 62.5, 15.3), (2.9, 60.9, 15.3), (-2.9, 60.9, 15.3)]); cw.plate([g(p) for p in u[::-1]], (0, 0, -1.), 'White', np.array(WHITE)*.9)
    # window, sill band, the recess with a door
    _quad([g((-3.1, 61.2, 15.3)), g((3.1, 61.2, 15.3)), g((2.6, 61.0, 13.6)), g((-2.6, 61.0, 13.6))], f, 'Glass', (.8, .8, .8), uv=((.01, .24), (.12, .24), (.12, .01), (.01, .01)))
    cw.strip([g((-2.95, 61.6, 13.35)), g((2.95, 61.6, 13.35))], [[0, 0, 1.]]*2, [f]*2, ((-.24, .24), (-1.4, .25)), mat='White', tone=WHITE)
    _quad([g((-2.8, 60.4, 13.2)), g((2.8, 60.4, 13.2)), g((2.8, 60.4, D - .1)), g((-2.8, 60.4, D - .1))], f, 'White', np.array(WHITE)*.55)
    _quad([g((-1.0, 60.45, 12.5)), g((1.0, 60.45, 12.5)), g((1.0, 60.45, D - .1)), g((-1.0, 60.45, D - .1))], f, 'Glass', (.7, .7, .7), uv=((.13, .24), (.24, .24), (.24, .01), (.13, .01)))


def behind(k):
    """A dark wall inside, behind the glass and the legs: no look through a joint gets into the empty house."""
    x = np.linspace(-1, 1, 49)*S.X_V; u = np.clip((np.abs(x)/S.X_V - .72)/.28, 0, 1)**1.5*5.4 + .9; z = np.full(49, 28.)
    for _ in range(40): z = z + .5*(S.shell(x, S.glass_y(z) - u) - .45 - z)
    s = np.linspace(0, 1, 9)[:, None]; Z = S.DECK - .1 + (z - S.DECK + .1)*s; X = np.broadcast_to(x, Z.shape); grid('Dark', out(np.stack([X, S.glass_y(Z) - u, Z], 2), k), np.stack([X/3., Z/3.], 2), (.03, .032, .035), out(np.array([0, 1., 0]), k))


def _slit(g, a, b, c, d, k, m):
    """The dark slanting slot in the foot of a wing."""
    P = lambda s, t: (a + (b - a)*t)*(1 - s) + (c + (d - c)*t*1.9)*s
    q = [P(.28, .02), P(.50, .02), P(.44, .42), P(.24, .42)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = unit(n if n[1] > 0 else -n); _quad([g(p + n*.02) for p in q], out(np.array([m*n[0], n[1], n[2]]), k + .5), 'Dark', (.045, .045, .05))


def _quad(p, f, mat, tone, uv=None):
    p = np.array(p); n = np.cross(p[2] - p[0], p[3] - p[1]); uv = None if uv is None else np.array(uv)
    if n@np.asarray(f) < 0: p = p[::-1]; n = -n; uv = None if uv is None else uv[::-1]
    cw.plate(p, n, mat, tone, uv=uv, size=3.)


def build():
    for k in range(8): front(k); leg(k); behind(k)
