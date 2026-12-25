"""The bud in the middle: a white core, a bell of blue glass with its cap, four red sheets of metal mesh round it and four white sails of bars above them."""
import numpy as np
import shape as S
import curtain as cw
from curtain import unit
from shape import ring, spline
from shells import grid
from fronts import _quad, WHITE

RED, RIB, SAIL, BLUE, FRAME, CORE = (.350, .118, .088), (.46, .19, .145), (.76, .75, .72), (.115, .175, .215), (.70, .67, .62), (.74, .69, .62)
UP = np.array([0, 0, 1.]); TURN = -47.9             # where the sheets begin, against shell 0
# Edges of one sheet and one sail: angle to the right seen from outside, height
LEFT = [(-114, 28.), (-112, 31.), (-103, 35.4), (-95, 40.1), (-86.5, 44.4), (-74, 49.), (-60, 52.9), (-44, 55.4), (-24, 57.2), (-12, 57.75), (-6.5, 57.6)]
RIGHT = [(-38, 28.), (-36, 31.), (-33, 35.4), (-29, 40.1), (-20.5, 44.4), (-14.5, 49.), (-9, 52.9), (-5, 55.4), (-3.4, 56.8), (-4.2, 57.4), (-6.5, 57.6)]
SAIL_L = [(15.5, 50.6), (17, 51.8), (21.5, 53.3), (31.6, 56.2), (43, 59.), (62, 62.6), (78, 65.2), (90, 66.1), (99, 66.2)]
SAIL_R = [(106, 50.6), (106, 52.5), (109, 55.2), (113.5, 58.1), (117, 61.), (116.5, 63.6), (111, 65.5), (105, 66.1), (99, 66.2)]


def smooth(L, n, r):
    """n points along a line of (angle, height), evenly spread over its length."""
    L = np.array(L, float); d = np.diff(L, axis=0); t = np.concatenate([[0], np.cumsum(np.hypot(np.radians(d[:, 0])*r, d[:, 1]))]); s = np.linspace(0, t[-1], n); return np.stack([spline(np.stack([t, L[:, i]], 1), s) for i in (0, 1)], 1)


def on(T, a, z, turn, d=0.): a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float)); return ring(np.stack([a, spline(T, z) + d, z], -1), turn)
def away(P): return unit(P*[1, 1, 0])


def sheet(turn):
    l, r = smooth(LEFT, 40, 15.), smooth(RIGHT, 40, 15.); s = np.linspace(0, 1, 27)[None, :, None]; Q = l[:, None]*(1 - s) + r[:, None]*s; Q = Q[:-1]
    O, I = on(S.PETAL, Q[..., 0], Q[..., 1], turn, .0), on(S.PETAL, Q[..., 0], Q[..., 1], turn, -.14); uv = np.stack([np.radians(Q[..., 0])*15, Q[..., 1]], 2)/2.4; f = away(O)
    grid('Mesh', O, uv, RED, f); grid('Mesh', I, uv, np.array(RED)*.55, -f)
    for A, B in ((O[:, 0], I[:, 0]), (O[:, -1], I[:, -1]), (O[-1], I[-1])): P = (A + B)/2; t = unit(np.gradient(P, axis=0)); n = away(P); e = unit(np.cross(t, n)); cw.strip(P, e, n, ((-.12, .12), (-.17, .17)), mat='Frame', tone=(.60, .36, .29))
    for A, B, w in ((O[:, 0], I[:, 0], -1), (O[:, -1], I[:, -1], 1), (O[-1], I[-1], 0), (O[0], I[0], 2)):
        f = -UP if w == 2 else UP if w == 0 else unit(np.cross(UP, away(A)))*w; grid('Mesh', np.stack([A, B]), np.zeros((2, len(A), 2)), np.array(RED)*.6, f)
    for a in np.arange(-110, -4, 4.1):                                  # upright ribs on the outside
        zl, zr = np.interp(a, l[:, 0], l[:, 1]), np.interp(a, r[:-6, 0], r[:-6, 1]) if a > r[0, 0] else 28.; z0, z1 = max(28., zr) + .1, zl - .1
        if z1 - z0 < .8: continue
        z = np.linspace(z0, z1, max(2, int((z1 - z0)/1.6) + 1)); P = on(S.PETAL, a, z, turn); t = unit(np.gradient(P, axis=0)); n = away(P); cw.strip(P, unit(np.cross(t, n)), n, ((-.045, .045), (-.02, .13)), mat='Mesh', tone=RIB)
    for z in np.arange(31.5, 57., 2.6):                                 # rings inside that carry them
        a0, a1 = np.interp(z, l[:-4, 1], l[:-4, 0]), np.interp(z, r[:-6, 1], r[:-6, 0])
        if a1 - a0 < 6: continue
        a = np.linspace(a0 + .8, a1 - .8, max(3, int((a1 - a0)/5))); P = on(S.PETAL, a, z, turn, -.14); cw.strip(P, np.tile(UP, (len(P), 1)), away(P), ((-.08, .08), (-.22, .0)), mat='Mesh', tone=np.array(RED)*.7)


def sail(turn):
    l, r = smooth(SAIL_L, 60, 10.), smooth(SAIL_R, 60, 10.)
    for L in (l, r): P = on(S.SAIL, L[:, 0], np.minimum(L[:, 1], 66.1), turn); t = unit(np.gradient(P, axis=0)); n = away(P); e = unit(np.cross(t, n)); cw.strip(P, e, np.cross(e, t), ((-.10, .10), (-.16, .16)), mat='White', tone=SAIL)
    zl, zr = np.maximum.accumulate(l[:, 1]), np.maximum.accumulate(r[:, 1])
    for z in np.arange(51.0, 66., .52):                                 # lying bars
        a0, a1 = np.interp(z, zl, l[:, 0]), np.interp(z, zr, r[:, 0])
        if a1 - a0 < 5: continue
        a = np.linspace(a0, a1, max(3, int((a1 - a0)/7) + 1)); P = on(S.SAIL, a, z, turn); cw.strip(P, np.tile(UP, (len(P), 1)), away(P), ((-.05, .05), (-.05, .30)), mat='White', tone=SAIL)
    for a in np.arange(22, 116, 8.):                                    # and the uprights behind them
        z = np.linspace(50.8, 66., 60); ins = (a > np.interp(z, zl, l[:, 0])) & (a < np.interp(z, zr, r[:, 0])); z = z[ins][::4]
        if len(z) < 2: continue
        P = on(S.SAIL, a, z, turn); t = unit(np.gradient(P, axis=0)); n = away(P); cw.strip(P, unit(np.cross(t, n)), n, ((-.05, .05), (-.16, -.02)), mat='White', tone=np.array(SAIL)*.9)


def triangles(z0, z1, r0, r1, n, shift):
    """A ring of three-cornered panes between two levels, with a thin line on each joint."""
    A = [ring(np.array([360/n*(i + shift), r0, z0]), 0) for i in range(n + 1)]; B = [ring(np.array([360/n*(i + .5 + shift), r1, z1]), 0) for i in range(n + 1)]; r = cw.rng
    for i in range(n):
        for t in ((A[i], A[i + 1], B[i]), (B[i], B[i + 1], A[i + 1])):
            p = np.array(t); n_ = np.cross(p[1] - p[0], p[2] - p[0]); f = away(p.mean(0)); p, n_ = (p, n_) if n_@f > 0 else (p[::-1], -n_); m = unit(n_); m = unit(m + np.cross(m, UP)*r.normal(0, .012) + UP*r.normal(0, .012)); cw.plate(p, m, 'Bud', np.array(BLUE)*r.uniform(.72, 1.25))
        for a, b in ((A[i], B[i]), (B[i], A[i + 1])): t = unit(b - a); f = away(a); f = unit(f - (f@t)*t); cw.strip([a, b], [np.cross(t, f)]*2, [f]*2, ((-.035, .035), (-.05, .05)), mat='Frame', tone=(.42, .44, .45))


def hoop(r, z, size, mat, tone, n=72, turn=0.):
    a = np.linspace(0, 360, n + 1); P = ring(np.stack([a, a*0 + r, a*0 + z], 1), turn); cw.strip(P, np.tile(UP, (n + 1, 1)), away(P), size, mat=mat, tone=tone)


def disc(r, z, mat, tone, n=48, up=True, size=3., turn=0.):
    a = np.arange(n)*360/n; P = ring(np.stack([a, a*0 + r, a*0 + z], 1), turn); f = UP if up else -UP; P = P if np.cross(P[1] - P[0], P[2] - P[0])@f > 0 else P[::-1]; cw.plate(P, f, mat, tone, size=size)


def core():
    n, R = 8, 7.7; at = lambda i, r, z: ring(np.array([45.*i - 25.4, r, z]), 0)
    for i in range(n):
        a, b = at(i, R, 0.), at(i + 1, R, 0.); f = away(a + b); e = unit(b - a); q = lambda x, z, d=0.: a + (b - a)*x + UP*z + f*d
        _quad([q(0, 44.), q(1, 44.), q(1, 52.6), q(0, 52.6)], f, 'White', CORE)
        for u in range(2):                                              # a window of two by three panes in white bars
            for v in range(3): _quad([q(.10 + .4*u + .01, 45.9 + 1.3*v, .03), q(.10 + .4*u + .39, 45.9 + 1.3*v, .03), q(.10 + .4*u + .39, 47.1 + 1.3*v, .03), q(.10 + .4*u + .01, 47.1 + 1.3*v, .03)], f, 'Bud', np.array(BLUE)*cw.rng.uniform(.25, .6))
        for u in (.10, .5, .90): cw.strip([q(u, 45.8), q(u, 49.8)], [e]*2, [f]*2, ((-.09, .09), (-.02, .16)), mat='White', tone=CORE)
        _quad([q(0, 28., -.9), q(1, 28., -.9), q(1, 44.2, -.9), q(0, 44.2, -.9)], f, 'Bud', np.array(BLUE)*.55)                      # below it dark glass behind white struts
        P = lambda x, z: q(x, z, .35)
        for j, (s, t) in enumerate(((P(0, 28.), P(0, 44.)), (P(0, 33.), P(.5, 38.5)), (P(1, 33.), P(.5, 38.5)), (P(0, 44.), P(.5, 38.5)), (P(1, 44.), P(.5, 38.5)), (P(0, 38.5), P(1, 38.5)))): t_ = unit(t - s); g = unit(f - (f@t_)*t_); cw.strip([s, t], [np.cross(t_, g)]*2, [g]*2, ((-.17, .17), (-.17 - .013*j, .17 + .013*j)), mat='White', tone=np.array(CORE)*1.05)
    for i in range(16):                                                 # spokes that hold the red sheets, on three levels
        for z in (38.5, 44.7, 50.6): a, b = ring(np.array([22.5*i + 3, R - .3, z]), 0), ring(np.array([22.5*i + 3, float(spline(S.PETAL, z + .8)) - .5, z + .8]), 0); e = unit(np.cross(UP, b - a)); cw.strip([a, b], [e]*2, [UP]*2, ((-.09, .09), (-.09, .09)), mat='White', tone=CORE)
    hoop(R, 51.2, ((-.95, .95), (-.4, .55)), 'White', CORE, 8, -25.4); hoop(R, 44.7, ((-.7, .7), (-.4, .8)), 'White', CORE, 8, -25.4); disc(12.6, 32.75, 'Dark', (.10, .10, .10))


def bell():
    r = lambda z: float(spline(S.BELL, z)); triangles(52.6, 57.4, r(52.6), r(57.4), 24, 0.); triangles(57.9, 62.9, r(57.9), r(62.9), 24, .5)
    hoop(r(57.65), 57.65, ((-.32, .32), (-.35, .12)), 'White', FRAME); hoop(r(52.6), 52.45, ((-.25, .25), (-.6, .12)), 'White', CORE); hoop(r(62.9), 63.0, ((-.16, .16), (-.5, .12)), 'White', FRAME); disc(r(52.6) - .4, 52.3, 'White', np.array(CORE)*.8, up=False); disc(r(62.9) - .3, 63.05, 'White', np.array(FRAME)*.8)
    for a in np.arange(0, 360, 30): c = ring(np.array([a, 4.9, 63.]), 0); f = away(c); e = np.cross(UP, f); h = cw.rng.uniform(.7, 1.3); cw.strip([c, c + UP*h], [e]*2, [f]*2, ((-.55, .55), (-.6, .6)), mat='White', tone=np.array(CORE)*cw.rng.uniform(.8, 1.05))
    n = 16; A = [[ring(np.array([360/n*i, q, z]), 0) for i in range(n + 1)] for q, z in ((3.42, 63.), (3.17, 65.2), (2.78, S.CAP_TOP))]
    for lo, hi in zip(A[:-1], A[1:]):
        for i in range(n): _quad([lo[i], lo[i + 1], hi[i + 1], hi[i]], away(lo[i] + lo[i + 1]), 'Bud', np.array(BLUE)*cw.rng.uniform(.75, 1.2)); t = unit(hi[i] - lo[i]); f = away(lo[i]); f = unit(f - (f@t)*t); cw.strip([lo[i], hi[i]], [np.cross(t, f)]*2, [f]*2, ((-.05, .05), (-.05, .07)), mat='White', tone=FRAME)
    hoop(3.17, 65.2, ((-.07, .07), (-.1, .09)), 'White', FRAME, 16); hoop(2.78, S.CAP_TOP - .10, ((-.09, .09), (-.4, .10)), 'White', FRAME, 16); disc(2.78, S.CAP_TOP, 'White', FRAME, 16)


def flues():
    """Three steel flues on the roof by the foot of the bud, on the side of the old city."""
    for a, r in ((38., 18.4), (45., 18.6), (52., 18.4)):
        c = ring(np.array([a - 90., r, 32.]), 0); A = [c + np.array([np.cos(t), np.sin(t), 0])*.62 for t in np.linspace(0, 2*np.pi, 13)]
        for p, q in zip(A[:-1], A[1:]): _quad([p, q, q + UP*4.2, p + UP*4.2], (p + q)/2 - c, 'Frame', (.55, .55, .53))
        P = np.array(A[:-1]) + UP*4.2; cw.plate(P, UP, 'Dark', (.05, .05, .05))


def build():
    core(); bell(); flues()
    for i in range(4): sheet(TURN + 90*i); sail(TURN + 90*i)
