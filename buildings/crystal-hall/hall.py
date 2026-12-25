"""The hall behind the skin: the ruby red wall with its doors, the white roof with roof lights and machines, the walk between wall and skin with steps and ramps."""
import numpy as np
from math import hypot, atan2, cos, sin, pi, tau
import shape as S
import mason, mosque as mq, glb
import curtain as cw
from curtain import unit
from skin import tube, STEEL, UP

RED, ROOF, PAVE, KERB, DARK, FRAME = (.215, .018, .020), (.80, .79, .77), (.52, .45, .40), (.42, .40, .37), (.02, .02, .022), (.10, .105, .11)
n_ = 4*S.N; s_ = np.arange(n_)/n_; DOORS = (0, 9, 18, 27); LEVEL = .45        # the bays with the four main entrances (ends and long sides); height of the floor behind the skin


def ringed(rows, mat, tone, soft=.8, size=2.4, n=None):
    """A band all round. rows: (out, height) from the foot up; tone may be one colour or one for each row."""
    s = s_ if n is None else np.arange(n)/n; P = [S.plan(s, o)[0]*[1, -1] for o, _ in rows]; z = [z for _, z in rows]; m = len(s); run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P[0], P[0][:1]]), axis=0), axis=1))]); run *= round(run[-1]/size)/(run[-1]/size); up = np.concatenate([[0], np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(rows[:-1], rows[1:])])])
    t = np.asarray(tone, float); t = np.broadcast_to(t if t.ndim == 1 else t[:, None], (len(rows), m + 1, 3)); mq.loft(P, z, mat=mat, col=np.array(t), soft=soft, top=False, uv=np.stack(np.broadcast_arrays((run/size)[None], (up/size)[:, None]), 2))


def wall():
    w = S.WALL; R = np.array(RED); ringed([(w, S.Z0), (w, .5), (w, 4.4)], 'Siding', [R*.7, R*.85, R]); ringed([(w, 4.38), (w, 9.), (w, 14.), (w, S.EAVE_Z - .5)], 'Siding', R)
    ringed([(w - .1, 4.25), (w + .10, 4.27), (w + .10, 4.47), (w - .1, 4.49)], 'Metal', (.42, .42, .42), .9); ringed([(w - .1, 13.9), (w + .07, 13.92), (w + .07, 14.06), (w - .1, 14.08)], 'Metal', (.42, .42, .42), .9)
    for k in range(S.N):
        s = (k + .5)/S.N; p, n = S.plan(s, w); o = np.array([*n, 0]); e = np.cross(UP, o); c = np.array([*p, 0]); main = k in DOORS or (k + 1) % S.N in DOORS; wide, high = (12.6, 3.9) if main else (5.4, 2.7)
        if not main and k % 3 == 1: continue
        m = int(wide/1.8); g = wide/m; at = lambda x, z, d=0.: c + e*x + UP*z + o*d
        cw.strip([at(-wide/2 - .15, (LEVEL + high)/2 + .1, .02), at(wide/2 + .15, (LEVEL + high)/2 + .1, .02)], [UP]*2, [o]*2, ((-(high - LEVEL)/2 - .25, (high - LEVEL)/2 + .1), (-.2, .10)), mat='Frame', tone=FRAME)
        for i in range(m):
            x = -wide/2 + g*i; q = [at(x + .06, LEVEL + .08, .14), at(x + g - .06, LEVEL + .08, .14), at(x + g - .06, high - .02, .14), at(x + .06, high - .02, .14)]; cell = mason.rng.integers(24); cw.plate(q, unit(o + e*mason.rng.normal(0, .004)), 'Glass', np.array([.9, .9, .9])*mason.rng.uniform(.9, 1.05), uv=(np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + [cell % 8, cell//8])/[8, 4]); cw.strip([at(x + g*.86, 1.2, .16), at(x + g*.86, 1.75, .16)], [e]*2, [o]*2, ((-.02, .02), (-.01, .05)), mat='Metal', tone=(.6, .6, .6))
        for i in range(m + 1): x = -wide/2 + g*i; cw.strip([at(x, LEVEL, .1), at(x, high, .1)], [e]*2, [o]*2, ((-.05, .05), (-.02, .08)), mat='Frame', tone=FRAME)
        cw.strip([at(-wide/2, 2.55, .1), at(wide/2, 2.55, .1)], [UP]*2, [o]*2, ((-.05, .05), (-.02, .09)), mat='Frame', tone=FRAME)
        if main: cw.strip([at(-wide/2 - .4, high + .32, 1.2), at(wide/2 + .4, high + .32, 1.2)], [UP]*2, [o]*2, ((-.14, .14), (-1.3, 1.5)), mat='Metal', tone=(.50, .50, .50)); [tube(at(x, high + .42, 2.4), at(x, high + 2.2, .05), .05) for x in (-5.4, 0., 5.4)]; cw.strip([at(-wide/2, high + .17, 2.3), at(wide/2, high + .17, 2.3)], [UP]*2, [o]*2, ((-.03, .03), (-.12, .12)), mat='Led', tone=(.7, .7, .7))


def roof():
    W = np.array(ROOF); z = S.EAVE_Z; e = S.EAVE; ringed([(S.WALL - .05, z - .75), (e - .15, z - .60), (e, z - .45), (e, z), (e - .12, z + .10), (e - .75, z + .10), (e - .8, z + .02)], 'Roof', [W*.55, W*.55, W*.9, W*.95, W, W*.9, W*.9], .9, 6.)
    P0 = S.plan(s_, e - .75)[0]; F = lambda t: z + .02 + (S.CROWN - z)*(1 - t**2.1); T = np.array([1., .97, .93, .87, .8, .7, .6, .5, .4, .3, .2, .1, .004]); Q = np.stack([np.column_stack([P0*t, np.full(n_, F(t))]) for t in T])
    shade = np.stack([np.broadcast_to(W*(1 - .06*glb.noise3(q, 9., 3) - .04*glb.noise3(q, 2.4, 4))[:, None], (n_, 3)) for q in Q]); shade = np.concatenate([shade, shade[:, :1]], 1); C = np.concatenate([Q, Q[:, :1]], 1); mq.loft([q[:, :2]*[1, -1] for q in Q], Q[..., 2], mat='Roof', col=shade, soft=.6, top=False, uv=C[..., :2]/6.)
    line = lambda x, y: float(np.interp(atan2(y, x) % tau, ang, rad)); a = np.arctan2(P0[:, 1], P0[:, 0]) % tau; o = np.argsort(a); ang, rad = np.concatenate([a[o], [a[o][0] + tau]]), np.concatenate([np.hypot(*P0.T)[o], [np.hypot(*P0[o[0]])]])
    height = lambda x, y: F(hypot(x, y)/line(x, y)); r = mason.rng
    def block(x, y, w, d, h, mat, tone, slope=0., lift=0.):               # a box or a flat pyramid stump that stands on the slope
        z0 = height(x, y) + lift; q = lambda k, z_: [(x + sx*w/2*k, y + sy*d/2*k, z_) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A, B = np.array(q(1, z0 - .35)), np.array(q(1 - slope, z0 + h))
        for i in range(4): j = (i + 1) % 4; g = np.array([A[i], A[j], B[j], B[i]]); cw.plate(g, np.cross(g[1] - g[0], g[3] - g[0]), mat, tone)
        cw.plate(B, UP, mat, np.asarray(tone)*1.04)
        if lift: cw.plate(A[::-1], -UP, mat, tone)              # a lid that stands out has an underside
    # roof lights in rows that run askew, as the photographs show, and the grey ventilation houses round them
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, y = 5.6*(i + (j % 2)*.5), 5.2*j; t = hypot(x, y)/line(x, y)
            if t < .80 and not (abs(x) < 3 and abs(y) < 3): block(x, y, 2.1, 2.1, .62, 'Roof', W*r.uniform(.98, 1.08), .28)
    for i in range(16):
        a_ = tau*(i + .5)/16; q = .885*line(cos(a_), sin(a_)); x, y = q*cos(a_), q*sin(a_); block(x, y, 2.6, 2.2, 1.7, 'Metal', (.50, .49, .47)); block(x, y, 2.9, 2.5, .16, 'Metal', (.62, .61, .59), 0., 1.66)


RAMPS = (0, 4, 9, 13, 18, 22, 27, 31)


def walk():
    """The floor between wall and skin, a step above the plaza; three steps run all round, with a ramp at each of the four entrances and one half way between."""
    P, K = np.array(PAVE), np.array(KERB); out = 1.6; ringed([(out + 1.05, S.Z0), (out + 1.05, .15), (out + .70, .15), (out + .70, .30), (out + .35, .30), (out + .35, LEVEL), (out, LEVEL)], 'Pave', K, .95); ringed([(out, LEVEL), (-4., LEVEL), (S.WALL - .1, LEVEL)], 'Pave', P); ringed([(out + 5.5, S.Z0), (out + 5.5, .02), (out + 5.3, .05), (out + 1.0, .05)], 'Pave', [P*.8, P*.95, P, P], .95)
    for k in RAMPS:
        s = (k + .5)/S.N; p, n = S.plan(s, out + .9); o = np.array([*n, 0]); e = np.cross(UP, o); c = np.array([*p, 0]); w = 1.6; q = lambda x, d, z: c + e*x + o*d + UP*z; L = 5.2; top = LEVEL + .012
        cw.plate([q(-w, -1.1, top), q(w, -1.1, top), q(w, 0, top), q(-w, 0, top)], UP, 'Pave', K*1.1); g = [q(-w, 0, top), q(w, 0, top), q(w, L, .06), q(-w, L, .06)]; cw.plate(g, np.cross(g[3] - g[0], g[1] - g[0]), 'Pave', K*1.1)
        for x in (-w, w): cw.plate([q(x, -1.1, top), q(x, 0, top), q(x, L, .06), q(x, L, S.Z0), q(x, -1.1, S.Z0)], e*np.sign(x), 'Pave', K)
        cw.plate([q(-w, L, S.Z0), q(w, L, S.Z0), q(w, L, .06), q(-w, L, .06)], o, 'Pave', K)
        for x in (-w + .08, w - .08):
            z = lambda d: LEVEL + (.05 - LEVEL)*max(d, 0)/L
            for h in (.55, .95): tube(q(x, -.9, z(-.9) + h), q(x, 0, z(0) + h), .028, (.6, .6, .6)); tube(q(x, 0, z(0) + h), q(x, L - .2, z(L - .2) + h), .028, (.6, .6, .6))
            for d in (-.9, 0., 1.7, 3.4, L - .2): tube(q(x, d, z(d) - .04), q(x, d, z(d) + .95), .028, (.6, .6, .6))
    # low bollards with lamps between the feet
    for k in range(S.N):
        for t in (.30, .70): p, n = S.plan((k + t)/S.N, .6); c = np.array([*p, LEVEL]); f = np.array([*n, 0]); cw.strip([c - UP*.05, c + UP*.78], [np.cross(UP, f)]*2, [f]*2, ((-.09, .09), (-.09, .09)), mat='Steel', tone=STEEL); cw.strip([c + UP*.78, c + UP*.92], [np.cross(UP, f)]*2, [f]*2, ((-.10, .10), (-.10, .10)), mat='Led', tone=(.6, .6, .6))


def build(): wall(); roof(); walk()


def hull():
    s = np.arange(S.N)/S.N; line = lambda o, h=0.: [tuple(S.plan(t + h/S.N, o)[0]) for t in s]; mason.hull_prism(line(S.WALL), S.Z0, S.EAVE_Z)
    p, q = np.array(line(2.1)), np.array(line(3.5)); n = S.N; V = np.concatenate([np.column_stack([q, np.full(n, S.Z0)]), np.column_stack([q, np.zeros(n)]), np.column_stack([p, np.full(n, LEVEL)])]); j = lambda i: (i + 1) % n      # the walk, its steps as one slope
    mason.hull.append((V, np.array([[0, i + 1, i] for i in range(1, n - 1)] + [[2*n, 2*n + i, 2*n + i + 1] for i in range(1, n - 1)] + [f for o in (0, n) for i in range(n) for f in ([o + i, o + j(i), o + n + j(i)], [o + i, o + n + j(i), o + n + i])])))
    for k in RAMPS:
        p, o = S.plan((k + .5)/S.N, 2.5); e = np.array([-o[1], o[0]]); mason.hull_prism([tuple(c) for c in (p - e*1.6 - o*.5, p + e*1.6 - o*.5, p + e*1.6 + o*5.2, p - e*1.6 + o*5.2)], S.Z0, [LEVEL + .04, LEVEL + .04, .06, .06])
    for k in range(S.N):
        a, b = [S.plan((k + t)/S.N, 0.)[0] for t in (-.16, .16)]; n = S.plan(k/S.N)[1]; mason.hull_prism([tuple(a - n*1.2), tuple(b - n*1.2), tuple(b + n*1.6), tuple(a + n*1.6)], S.Z0, 3.9)
        a, b, n0, n1 = *[S.plan((k + t)/S.N, 0.)[0] for t in (-.5, .5)], *[S.plan((k + t)/S.N, 0.)[1] for t in (-.5, .5)]; mason.hull_prism([tuple(a - n0*2.), tuple(b - n1*2.), tuple(b + n1*3.9), tuple(a + n0*3.9)], 3.95, 14.); mason.hull_prism([tuple(a - n0*6.), tuple(b - n1*6.), tuple(b + n1*.5), tuple(a + n0*.5)], 13.9, 22.)
