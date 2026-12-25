"""Parts both stations share: glass walls with thin frames, stone walls of large blocks, steps, rails of steel."""
import numpy as np
import mason as m, cladding as cl
from shell import dice, STEEL, SILVER

FRAME, GRANITE = np.array([.050, .066, .064]), np.array([.40, .405, .385])
STONE = np.array([.68, .585, .415])                                            # pale yellow limestone of Baku
DEEP = -3.4


def box(x0, x1, y0, y1, z0, z1, tone, mat='HeroStone', bevel=.0): cl.box(x0, x1, y0, y1, z0, z1, np.asarray(tone, float), mat, bevel)


class Side:
    """A wall from a to b with its outside to the right of the walk; u along it, d out of it."""
    def __init__(s, a, b): s.a, s.b = np.array(a, float), np.array(b, float); d = s.b - s.a; s.L = float(np.hypot(*d)); s.t = d/s.L; s.n = np.array([s.t[1], -s.t[0]])
    def at(s, u, d, z): p = s.a + s.t*u + s.n*d; return np.array([p[0], p[1], z])
    def bar(s, u0, u1, d0, d1, z0, z1, tone, mat='HeroFrame'):
        c = s.at((u0 + u1)/2, (d0 + d1)/2, (z0 + z1)/2); cl.boxes([c], [(u1 - u0, d1 - d0, z1 - z0)], tone, mat, .0, turn=np.arctan2(s.t[1], s.t[0]))
    def face(s, Q, tone, mat, uv, d=0.):
        """Q: (u, z) corners against the clock seen from outside."""
        P = np.array([s.at(u, d, z) for u, z in Q]); cl.put(mat, P, np.tile([*s.n, 0.], (len(P), 1)), [[0, i, i + 1] for i in range(1, len(P) - 1)], uv, tone)


def glazed(s, bays, rows, roof=None, tone=1., doors=(), skip=(), thin=.055, base=0.):
    """A glass wall: posts between the bays, bars at the heights in rows; with `roof` the top row climbs to that height. The painted hall behind runs on from bay to bay.
    doors: bays with two leaves. skip: (first bay, last bay, height): left open below that height."""
    U = np.linspace(0, s.L, bays + 1) if np.isscalar(bays) else np.asarray(bays, float); n = len(U) - 1; Z = list(rows); top = [max(Z[-1] + .02, roof(*s.at(u, 0, 0)[:2])) if roof else Z[-1] for u in U]; start = dice.integers(0, 4)*.25; F = FRAME
    uv = lambda q: np.stack([start + q[:, 0]/24., np.clip((q[:, 1] - Z[0])/10.5, .01, .99)], 1)
    for i in range(n):
        a, b = U[i], U[i + 1]; low = max([h for f, l, h in skip if f <= i <= l] or [-99.]); cuts = [(p, q) for p, q in zip(Z[:-1], Z[1:])]
        for p, q in cuts:
            if q <= low + 1e-6: continue
            k = np.array([(a, max(p, low)), (b, max(p, low)), (b, q), (a, q)]); t = dice.normal(0, .0022, 2); f = np.clip(tone*dice.normal(1, .05), 0, 1); P = np.array([s.at(u, (u - (a + b)/2)*t[0] + (z - (p + q)/2)*t[1], z) for u, z in k]); g = np.cross(P[1] - P[0], P[3] - P[0]); g /= np.linalg.norm(g); cl.put('HeroGlass', P, np.tile(g, (4, 1)), [[0, 1, 2], [0, 2, 3]], uv(k), np.full(3, f))
        if roof: k = np.array([(a, Z[-1]), (b, Z[-1]), (b, top[i + 1]), (a, top[i])]); s.face(k, np.full(3, np.clip(tone*dice.normal(1, .05), 0, 1)), 'HeroGlass', uv(k))
        for z in Z[1:]:
            if z >= low - 1e-6: s.bar(a, b, -.05, .035, z - thin/2, z + thin/2, F)
        s.bar(a, b, -.06, .05, Z[0] - .02 if low < -9 else low - .06, (Z[0] if low < -9 else low) + .07, F)
        if i in doors:
            h, mid = base + 2.55, (a + b)/2; s.bar(a + .02, b - .02, -.05, .07, h, h + .09, SILVER*.8, 'HeroSteel')
            for p, q in ((a + .05, mid - .01), (mid + .01, b - .05)):
                for x0, x1, z0, z1 in ((p, p + .08, base + .02, h), (q - .08, q, base + .02, h), (p + .08, q - .08, base + .02, base + .14), (p + .08, q - .08, h - .09, h)): s.bar(x0, x1, .0, .075, z0, z1, SILVER*.85, 'HeroSteel')
                x = q - .13 if p < mid - .1 else p + .13; m.tube([(lambda v: (v[0], -v[1], v[2]))(s.at(x, .12, z)) for z in (base + .8, base + 1.35)], .015, 6, 'HeroSteel', SILVER)
    for i, u in enumerate(U):
        low = max([h for f, l, h in skip if f < i <= l] or [-99.]); e = .004*(i == n); s.bar(u - thin/2, u + thin/2 - e, -.10 + e, .06 - e, max(Z[0] - .02, low), top[i] - e, F)
    if roof:
        for i in range(n): A, B = s.at(U[i], .0, top[i] + .02), s.at(U[i + 1], .0, top[i + 1] + .02); cl.beam(A, B, .16 + .005*(i % 2), .20, SILVER*.8, 'HeroSteel')


def stone(s, u0, u1, z0, z1, d=0., thick=.5, back=False, tone=STONE, wide=1.15, high=.45, slope=None, cap=.12, seen=-1.8):
    """A wall of long smooth blocks with open joints and a coping. slope: height of the top at u1, if it is not level. seen: courses begin at this height, one tall plate stands below."""
    z2 = z1 if slope is None else slope; line = [(u0, z0), (u1, z0), (u1, z2), (u0, z1)]; e = .03
    at = lambda k, d_: (lambda a, b: s.at(a, d_, b)); core = [(u0 + .003, z0), (u1 - .003, z0), (u1 - .003, z2 - .01), (u0 + .003, z1 - .01)]; cl.body(core, lambda a, b, t: s.at(a, d - e - t*(thick - 2*e), b), 0., 1., tone*.42, 'HeroStone')
    lo, hi = min(z0, z0), max(z1, z2); Z = np.concatenate([[z0], np.arange(np.ceil(max(z0, seen)/high)*high, hi - .05, high), [hi]]) if hi - max(z0, seen) > high else np.array([z0, hi]); Z = Z[np.concatenate([[True], np.diff(Z) > .06])]; Z[-1] = hi
    faces = [(lambda a, b: s.at(a, d, b), False)] + ([(lambda a, b: s.at(a, d - thick, b), True)] if back else [])
    for f, turn in faces:
        Q = cl.grid(cl.lines(u0, u1, wide), Z, f, line, bond=.5); Q = [q[::-1] for q in Q] if turn else Q; cl.plates(Q, np.clip(tone*dice.normal(1, .045, (len(Q), 1))*(1 + dice.normal(0, .012, (len(Q), 3))), 0, 1), 'HeroStone', gap=.010, bevel=.006, thick=e)
    if cap:
        A, B = s.at(u0 - .03, d - thick/2, z1 + cap/2), s.at(u1 + .03, d - thick/2, z2 + cap/2); n = max(1, round(np.linalg.norm(B - A)/1.3))
        for i in range(n): a, b = A + (B - A)*(i/n + .0015), A + (B - A)*((i + 1)/n - .0015); cl.beam(a, b, thick + .10, cap, tone*1.06*dice.normal(1, .03), 'HeroStone')


def steps(s, u0, u1, d0, z0, n, rise, run, tone=GRANITE, deep=DEEP):
    """A flight that goes down and out from the edge d0 at the height z0."""
    for i in range(n):
        zt, d1 = z0 - rise*i, d0 + run*i; e = .004*(i % 2); s.bar(u0 + e, u1 - e, d0 - .3 if i == 0 else d1 - run - .06, d1 - .012 if i else d0 - .012, zt - rise - .02 if i < n - 1 else deep, zt - .035, tone*.72, 'HeroStone')
        for a, b in zip(cl.lines(u0, u1, 1.6)[:-1], cl.lines(u0, u1, 1.6)[1:]): c = s.at((a + b)/2, d1 - (run + .05)/2, zt - .02); cl.boxes([c], [(b - a - .006, run + .05, .04)], tone*dice.normal(1, .05), 'HeroStone', .004, turn=np.arctan2(s.t[1], s.t[0]))


def railing(P, high=1.0, glass=True, step=1.4, tone=SILVER):
    """Round steel rail on posts, with panes below it."""
    P = np.asarray(P, float); X = lambda q: (q[0], -q[1], q[2])
    m.tube([X(p + [0, 0, high]) for p in P], .025, 8, 'HeroSteel', tone)
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, round(np.linalg.norm(b - a)/step))
        for i in range(n + 1): q = a + (b - a)*i/n; m.tube([X(q - [0, 0, .05]), X(q + [0, 0, high - .02])], .018, 6, 'HeroSteel', tone*.9)
