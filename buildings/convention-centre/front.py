"""The glass mouth over the square: big leaning window, hall of blue glass below it, porch, canopy, stone feet."""
import numpy as np
import curtain as cw, cladding as cl
from curtain import lay, unit
from mason import quads
import shape as S, shell
from shell import cell
from wings import bars

dice = np.random.default_rng(7); BRONZE, STEEL = np.array([.105, .095, .080]), np.array([.13, .14, .145]); STONE = np.array([.60, .585, .545])


def glass(a, b):
    """A point of the window: a from left to right, b from the foot to the upper edge, which swells out."""
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); p = lambda P, Q, t: P + (Q - P)*t[..., None]; q = p(p(S.BL, S.BR, a), p(S.TL, S.TR, a), b); q = q.copy(); q[..., 1] -= S.SWELL*4*a*(1 - a)*b**1.3 + .55*4*b*(1 - b)*4*a*(1 - a); q[..., 2] += .5*4*a*(1 - a)*b*(1 - b); return q


def window():
    A, B = np.linspace(0, 1, 15), np.linspace(0, 1, 12)
    for j in range(11):
        for i in range(14):
            q = glass(np.array([A[i], A[i + 1], A[i + 1], A[i]]), np.array([B[j], B[j], B[j + 1], B[j + 1]])); n = unit(np.cross(q[1] - q[0], q[3] - q[0])); n = n if n[1] < 0 else -n; k = int(dice.integers(24, 28)) if j > 7 or dice.random() < .3 else int(dice.integers(0, 20)); t = dice.uniform(.42, .52)
            for w in ((0, 1, 2), (0, 2, 3)):          # a bent field is two flat ones
                m = unit(np.cross(q[w[1]] - q[w[0]], q[w[2]] - q[w[0]])); m = m if m@n > 0 else -m; m = unit(m*.35 + n*.65 + dice.normal(0, .004, 3)); lay('Glass', q[list(w)], np.tile(m, (3, 1)), [[0, 1, 2]], cell(k, 4)[list(w)], (t,)*3)
    def line(P, face, out, deep, tone, mat='Frame'):
        t = unit(np.gradient(P, axis=0)); n = np.stack([glass_normal(p) for p in P]); s = unit(np.cross(t, n)); R = np.stack([P + s*x*face/2 + n*y for x, y in ((-1, -deep), (1, -deep), (1, out), (-1, out))], 1); bars(R[:-1], R[1:], tone, mat)
    b = np.linspace(0, 1, 23)
    for a in A[1:-1]: line(glass(np.full(23, a), b), .11, .05, .06, STEEL*.55)
    a = np.linspace(0, 1, 43)
    for k in B[1:-1]: line(glass(a, np.full(43, k)), .075, .085, .06, BRONZE*1.5)
    for x, tone in ((0., shell.GREEN*.9), (1., shell.GREEN*1.05)):          # the broad metal edge beside it
        P = glass(np.full(23, x), b); d = np.array([.27 if x == 0 else -.27, 0, 0]); line(P + d*.9, .62, .10, .25, tone)
    line(glass(a, np.ones(43)) - [0, 0, .1], .30, .10, .30, BRONZE*1.6); line(glass(a, np.zeros(43)) + [0, 0, .10], .34, .10, .30, STEEL*1.1)


def glass_normal(p): return unit(np.array([-.06, -.62, -.78]))


def hall():
    """The storey under the window: leaning blue glass behind posts, its ceiling, the porch and the canopy."""
    F0, F1, T0, T1 = np.array([-37.6, -75.2, 0.]), np.array([24.6, -67.2, 0.]), np.array([-34.6, -70.4, 5.72]), np.array([22.4, -63.2, 5.72]); P = lambda a, b: (F0 + (F1 - F0)*np.asarray(a)[..., None])*(1 - np.asarray(b)[..., None]) + (T0 + (T1 - T0)*np.asarray(a)[..., None])*np.asarray(b)[..., None]
    n = unit(np.cross(F1 - F0, T0 - F0)); n = n if n[1] < 0 else -n; A, B = np.linspace(0, 1, 16), np.array([0, .36, .70, 1.])
    for i in range(15):
        for j in range(3):
            q = P(np.array([A[i], A[i + 1], A[i + 1], A[i]]), np.array([B[j], B[j], B[j + 1], B[j + 1]])); k = int(dice.integers(0, 20)); lay('Glass', q, np.tile(unit(n + dice.normal(0, .004, 3)), (4, 1)), quads(1), cell(k, 4), np.array([.62, .80, 1.])*dice.uniform(.85, 1.))
    for a in A: p, q = P(np.array([a, a]), np.array([0., 1.])); cl.beam(p + n*.02 - [0, 0, .1], q + n*.02, .12, .24, STEEL*.7, 'Frame', up=n)
    for b in B[1:-1]: p, q = P(np.array([0., 1.]), np.array([b, b])); cl.beam(p + n*.05, q + n*.05, .09, .12, STEEL*.9, 'Frame', up=n)
    q = np.array([F0, F1, F1 - [0, 0, 3.2], F0 - [0, 0, 3.2]]); cl.body([(F0[0], F0[1] - .12), (F1[0], F1[1] - .12), (F1[0], F1[1] + .5), (F0[0], F0[1] + .5)], lambda a, b, t: (a, b, t), -3.2, .12, STONE*.55, 'Stone')
    # ceiling between the window's foot and the glass
    Y = [(S.BL[0] + .1, S.BL[1] + .1), (S.BR[0] - .1, S.BR[1] + .1), (28.2, -60.6), (26.5, -58.), (-39.6, -58.), (-41., -60.)]; cl.body(Y, lambda a, b, t: (a, b, t), 5.70, 5.92, (.10, .105, .11), 'Frame')
    # porch: a glass box with eleven door leaves and a slanted white frame at its right
    x0, x1, y0, y1, h = -17., 1.1, -77.7, -70.2, 5.45
    cl.body([(x0 + .06, y0 + .06), (x1 - .06, y0 + .06), (x1 - .06, y1), (x0 + .06, y1)], lambda a, b, t: (a, b, t), -.2, h - .02, (.012, .013, .014), 'Dark')          # behind the panes
    leaf = np.linspace(x0 + .5, x1 - .5, 13)
    for i in range(12):
        for z0, z1, k in ((.10, 2.65, None), (2.85, 4.1, None), (4.2, h, None)): q = np.array([(leaf[i], y0, z0), (leaf[i + 1], y0, z0), (leaf[i + 1], y0, z1), (leaf[i], y0, z1)]); lay('Glass', q, np.tile(unit(np.array([0, -1., 0]) + dice.normal(0, .003, 3)), (4, 1)), quads(1), cell(int(dice.integers(0, 20)), 4), (.9,)*3)
    for x in leaf: cl.beam((x, y0 - .03, -.1), (x, y0 - .03, h), .10, .16, (.30, .31, .31), 'Frame', up=(0, 1, 0))
    for z in (.05, 2.75, 4.15): cl.beam((x0 + .4, y0 - .03, z), (x1 - .4, y0 - .03, z), .20 if z > 1 else .12, .12, (.30, .31, .31), 'Frame')
    for x in leaf[1:-1]: cl.beam((x + .12, y0 - .14, .8), (x + .12, y0 - .14, 1.7), .035, .035, (.55, .55, .55), 'Frame', up=(0, 1, 0))
    for x, o in ((x0, -1), (x1, 1)):
        for a, b in ((0, .5), (.5, 1.)):
            q = np.array([(x, y0 + (y1 - y0)*a, .1), (x, y0 + (y1 - y0)*b, .1), (x, y0 + (y1 - y0)*b, h), (x, y0 + (y1 - y0)*a, h)]); lay('Glass', q, np.tile([o, 0., 0], (4, 1)), quads(1), cell(int(dice.integers(0, 20)), 4), (.62, .80, .95)); cl.beam((x + o*.03, y0 + (y1 - y0)*b, -.1), (x + o*.03, y0 + (y1 - y0)*b, h), .1, .14, STEEL, 'Frame', up=(1, 0, 0))
        cl.beam((x + o*.06, y0 - .1, -.2), (x + o*.06, y0 - .1, h + .1), .42, .42, (.62, .62, .60), 'Frame', up=(0, 1, 0))
        cl.beam((x + o*.12, y1 - .9, -.2), (x + o*.12, y1 + 1.4, h + .1), .34, .5, (.62, .62, .60), 'Frame', up=(1, 0, 0))
    canopy(h)


def canopy(h):
    """A wide flat wedge: thin and high at its front, thick over the doors."""
    top = [(-19.2, -88., 6.62), (1.2, -87.6, 6.95), (4.4, -70.6, 6.30), (-23.4, -71.6, 5.70 + .4)]; low = [(-19., -87.7, 6.22), (1., -87.3, 6.52), (3.7, -78.4, 5.62), (4.2, -70.8, 5.42), (-23.2, -71.8, 5.42), (-19.8, -78.4, 5.58)]; tone = np.array([.56, .56, .54])
    T = np.array(top, float); L = np.array(low, float); f = lambda Q, n, t, mat='Frame': (lambda q: lay(mat, q, np.tile(n, (len(q), 1)), [[0, j, j + 1] for j in range(1, len(q) - 1)], np.zeros((len(q), 2)), t))(np.array(Q, float))
    def tri(a, b, c, up, t): n = unit(np.cross(b - a, c - a)); n = n if n[2]*up > 0 or abs(n[2]) < 1e-6 else -n; f([a, b, c], n, t)
    tri(T[0], T[1], T[2], 1, tone); tri(T[0], T[2], T[3], 1, tone); U = np.array([.17, .165, .155]); tri(L[0], L[1], L[2], -1, U); tri(L[0], L[2], L[5], -1, U); tri(L[5], L[2], L[3], -1, U); tri(L[5], L[3], L[4], -1, U)
    c = T.mean(0)
    def side(*q): q = [np.array(p, float) for p in q]; n = unit(np.cross(q[1] - q[0], q[2] - q[0])); m = np.mean(q, 0) - c; f(q, n if n@(m*[1, 1, .2]) > 0 else -n, tone*1.08)
    side(L[0], L[1], T[1], T[0]); side(L[1], L[2], T[1]); side(L[2], T[2], T[1]); side(L[2], L[3], T[2]); side(L[3], L[4], T[3], T[2]); side(L[4], L[5], T[3]); side(L[5], T[0], T[3]); side(L[5], L[0], T[0])
    for i in range(4):          # joints on the under side and slots of light
        for k in range(5): a = np.array([-16.5 + 4.1*k + .5*i, -85.8 + 2.4*i, 0.]); g = lambda y: np.interp(y, [-87.5, -78.4, -71.], [6.36, 5.60, 5.42]); b = a + [1.5, .55, 0]; cl.beam((a[0], a[1], g(a[1]) - .012 + .008*(a[0] + 9)/10), (b[0], b[1], g(b[1]) - .012 + .008*(b[0] + 9)/10), .16, .04, (1., .95, .85), 'Lamp')


def block(foot, top, z0, z1, tone, mat='Stone', course=1.2, split_=1.8):
    """A closed stone body between two outlines, clad with big slabs."""
    n = len(foot); F, T = np.array(foot, float), np.array(top, float); at = lambda i, a, b: np.append(((F[i]*(1 - a) + F[(i + 1) % n]*a)*(1 - b) + (T[i]*(1 - a) + T[(i + 1) % n]*a)*b), z0 + (z1 - z0)*b); c = np.append(F.mean(0), (z0 + z1)/2); Q, O = [], []
    for i in range(n):
        l = np.linalg.norm(F[(i + 1) % n] - F[i]); r = max(1, round((z1 - z0)/course)); m = max(1, round(l/split_))
        for j in range(r):
            s = .5/m if j % 2 else 0.; k = np.unique(np.clip(np.concatenate([[0], np.linspace(0, 1, m + 1) + s, [1]]), 0, 1))
            for a, b in zip(k[:-1], k[1:]):
                if b - a < .04/m: continue
                q = np.array([at(i, a, j/r), at(i, b, j/r), at(i, b, (j + 1)/r), at(i, a, (j + 1)/r)]); Q.append(q); O.append((q.mean(0) - c)*[1, 1, .0])
    shell.clad(Q, [tone]*len(Q), O, mat, gap=.010, bevel=.004, thick=.06, tilt=.0004, core=(.10, .098, .092))
    lid = np.column_stack([T, np.full(n, z1)]); lay(mat, lid, np.tile([0, 0, 1.], (n, 1)), cl.ears(T), T/2.4, tone)


def feet():
    """The stone feet left and right of the hall. They lean, and the left one has two narrow windows."""
    f, t = [(24.8, -67.4), (38., -66.), (40.6, -40.), (24.8, -40.)], [(22.7, -63.4), (33.4, -65.2), (37.4, -40.), (22.7, -40.)]; block(f, t, 0., 5.72, STONE); cl.body([(x + (.08 if x < 30 else -.08), y + (.08 if y < -50 else -.08)) for x, y in f], lambda a, b, z: (a, b, z), -3.2, .0, STONE*.7, 'Stone')
    f, t = [(-46., -73.8), (-37.8, -75.5), (-37.8, -45.), (-48.5, -45.)], [(-41.8, -71.6), (-34.8, -70.7), (-34.8, -45.), (-44., -45.)]; block(f, t, 0., 5.72, STONE); cl.body([(x + (.08 if x < -42 else -.08), y + (.08 if y < -50 else -.08)) for x, y in f], lambda a, b, z: (a, b, z), -3.2, .0, STONE*.7, 'Stone')
    for x in (-42.9, -40.6):
        q = np.array([(x, -74.45 + .0, 2.7), (x + .62, -74.58, 2.7), (x + .62 + .85, -73.1, 4.7), (x + 1.35, -72.95, 4.7)]); n = unit(np.cross(q[1] - q[0], q[3] - q[0])); n = n if n[1] < 0 else -n; lay('Dark', q + n*.45, np.tile(n, (4, 1)), quads(1), np.zeros((4, 2)), (.016, .018, .02))


def build(): window(); hall(); feet()
