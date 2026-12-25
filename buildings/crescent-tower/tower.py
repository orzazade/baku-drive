"""The glass of the tower: two bulging faces of panes, the seam where they meet (two metal bands with a groove between them), the hall at the foot, the slanting upper edge
with the open steel behind it."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, Wall, strip
from lattice import Face

LINE, BLACK, METAL, WARM = (.075, .095, .105), (.036, .044, .050), (.24, .26, .28), (.30, .265, .245)
CUT, BAND = .60, .52                        # the seam: half its groove, and the metal band on each side, metres along the face
F, S, L0, PITCH = shape.FLOOR, shape.STRIP, shape.LINE, shape.PITCH
UP = np.array([0, 0, 1.])


def walls():
    Z = np.concatenate([np.arange(-4., 196.1, 1.)]); return {k: Wall(lambda z, k=k: shape.line(z, k), Z, (0, 0, 1.), start='middle', step=.2, spare=3.) for k in ('avenue', 'bay')}


def out_from(P): m = shape.middle(P[..., 2]); return np.concatenate([P[..., :2] - m, 0*P[..., :1]], -1)


def face(w, margin=CUT + BAND - .05, low=None):
    def inside(a, z):
        z = np.asarray(z, float); l, h = w.ends(z); P = w.at(a, z); top = shape.edge(np.clip(shape.along(P), 0, 1)) - .28 - z; return np.minimum(np.minimum(a - l, h - a) - margin, top)
    f = Face(lambda a, z: w.at(a, z), out_from, inside); return f


def rows():
    b = [(L0 + k*F, L0 + k*F + S, 'strip') for k in range(43)] + [(L0 + k*F + S, L0 + (k + 1)*F, 'room') for k in range(43)]; b.sort(); return np.array([r[0] for r in b]), np.array([r[1] for r in b]), [r[2] for r in b]


def glass(W):
    r = np.random.default_rng(210); b0, b1, K = rows(); shade = r.normal(1., .028, 200); shade[r.random(200) < .10] = .90; shade[r.random(200) < .16] = 1.10
    for name, w in W.items():
        f = face(w); A = (np.arange(-34, 34) + .5)*PITCH; holes = louvres(name); gone = lambda a, z, H=holes: np.any([(a > x0) & (a < x1) & (z > z0) & (z < z1) for x0, x1, z0, z1 in H], 0) if H else np.zeros(np.shape(a), bool)
        lt.panes(f, A, b0, b1, kind=K, tone=(.95, 1.02, 1.06), tilt=.0013, bow=.0024, even=.075, skip=gone, pick=lambda i, j: shade[j//2])
        lt.uprights(f, A, b0, b1, .040, .030, .10, tone=LINE, skip=gone); lt.ledges(f, A, b1[::2], .040, .024, .10, tone=LINE, skip=gone); lt.ledges(f, A, np.concatenate([b0[::2], b1[-1:]]), .065, .050, .10, tone=BLACK, skip=gone)
        for x0, x1, z0, z1 in holes: louvre(f, x0, x1, z0, z1)
        vents(f, r, A, holes)


def louvres(name):
    """The dark louvres of the plant rooms: a group of five panes on the bay face near the north-east seam, two on the avenue face high up."""
    row = lambda k: (L0 + k*F + S, L0 + (k + 1)*F); x = lambda i: (i + .5)*PITCH
    return [(x(11), x(16), *row(17)), (x(-17), x(-12), *row(33))] if name == 'bay' else [(x(5), x(10), *row(36))]


def louvre(f, a0, a1, b0, b1):
    n = round((a1 - a0)/PITCH); A = np.linspace(a0, a1, n + 1); Z = np.linspace(b0, b1, 17); lt.ledges(f, A, Z[1:-1], .11, -.05, .16, tone=(.045, .045, .048)); lt.uprights(f, A, [b0], [b1], .09, .062, .2, tone=BLACK); lt.ledges(f, A, [b0 + .03, b1 - .03], .07, .055, .2, tone=BLACK)


def vents(f, r, A, holes):
    """Now and then a pane stands open a little at its foot."""
    for _ in range(16):
        i, k = r.integers(8, len(A) - 9), r.integers(1, 38); a0, a1, z0 = A[i], A[i + 1], L0 + k*F + S; z1 = z0 + 1.15
        if f.inside(a0 - 1, z1) < .5 or f.inside(a1 + 1, z1) < .5 or any(a0 < h[1] and a1 > h[0] and z0 < h[3] and z1 > h[2] for h in holes): continue
        a, z = np.array([(a0 + .06, z0 + .06), (a1 - .06, z0 + .06), (a1 - .06, z1), (a0 + .06, z1)]).T; P, N, _ = f.frame(a, z); n = unit(N.mean(0)); q = P + n*np.array([.13, .13, .05, .05])[:, None]; e = unit(q[1] - q[0]); u = unit(q[3] - q[0]); m = unit(np.cross(e, u)); m = m if m@n > 0 else -m
        c = q.mean(0); wide, high = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[3] - q[0]); strip(np.stack([c - e*wide/2, c + e*wide/2]), np.tile(u, (2, 1)), np.tile(m, (2, 1)), ((-high/2, high/2), (-.04, .0)), mat='Frame', tone=BLACK); s = np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]); cell = np.array([20 % 8, 20//8]); cw.lay('Glass', q + m*.012, np.tile(m, (4, 1)), mason.quads(1), (cell + s)/np.array(cw.CELLS), (.92, .97, 1.))


def skin(W):
    """What one sees through an open joint: a dark skin right behind the panes."""
    u = np.linspace(0, 1, 61)
    for name, w in W.items():
        rows_ = []
        t = .5 - .5*np.cos(np.pi*u); high = shape.edge(t) - .5
        for h in np.linspace(0, 1, 60): z = .2 + (high - .2)*h; rows_.append(np.stack([shape.leaf(float(c), np.array([x]), name)[0] for c, x in zip(z, t)]))
        P = np.stack(rows_); o = out_from(P); o = unit(o); P = P - o*.42; lt.sheet(P, o)


def seams(W):
    """Two upright seams. On each side a flat metal band; between them a groove with glass at its back."""
    for end in (0, 1):
        z = np.unique(np.concatenate([np.arange(.5, 200., F/2), [L0]])); top = float(shape.edge(np.array(float(end)))) - .30; z = np.append(z[z < top - .5], top); Q = []
        for name, w in W.items():
            l, h = w.ends(z); s = 1. if end == 0 else -1.; a = (l if end == 0 else h) + s*CUT; P = w.at(a, z); e = unit(w.at(a + s*.6, z) - P); t = unit(np.gradient(P, axis=0)); n = unit(np.cross(e, t)); n = np.where((n*out_from(P)).sum(1)[:, None] < 0, -n, n)
            lt.band(P, e, n, [(0., -.95), (0., .09), (BAND, .09), (BAND, -.22), (.16, -.22), (.16, -.95)], F, .014, 'Metal', WARM, .05); lt.band(P, e, n, [(.02, -.93), (.02, .06), (BAND - .02, .06), (BAND - .02, -.20), (.14, -.20), (.14, -.93)], None, 0., 'Dark', (.02, .02, .022), caps=False); Q.append(P - n*.26 + e*.08)
        L, R = Q; wide = np.linalg.norm(L - R, axis=1).mean(); g = lambda a, h, L=L, R=R: np.stack([np.interp(h, z, L[:, k])*(1 - a/wide) + np.interp(h, z, R[:, k])*a/wide for k in range(3)], -1); f = Face(g, out_from, lambda a, h: top - .05 - h); b0, b1, K = rows(); ok = b0 < top - .3; A = np.array([0., wide]); b0, b1, K = b0[ok], np.minimum(b1[ok], top), [k for k, q in zip(K, ok) if q]
        lt.panes(f, A, np.concatenate([[.5, 5.1], b0]), np.concatenate([[5.1, L0], b1]), kind=['bare', 'bare'] + K, tone=(.86, .95, 1.03)); lt.ledges(f, A, np.concatenate([[5.1], b0]), .08, .05, .1, tone=BLACK)


def hall(W):
    """The entrance hall: tall clear panes from the plinth to the first floor, a stone plinth, a metal band above."""
    for name, w in W.items():
        f = face(w); A = (np.arange(-17, 17) + .5)*PITCH*2; b0, b1 = np.array([.48, 4.95, 8.35]), np.array([4.95, 8.35, L0 - .42]); lt.panes(f, A, b0, b1, kind='bare', tone=(.62, .70, .74), tilt=.0012, bow=.0024, even=.05); lt.uprights(f, A, b0, np.append(b1[:2], L0 - .30), .12, .14, .12, tone=(.06, .065, .07)); lt.ledges(f, A, [4.95, 8.35], .10, .08, .12, tone=(.06, .065, .07))
        l, h = w.ends(L0 - .22); g = CUT + BAND - .16; x = (np.arange(-102, 102) + .5)*PITCH/3; x = np.concatenate([[l + g], x[(x > l + g + .1) & (x < h - g - .1)], [h - g]]); lt.ledges(face(w, 0.), x, [L0 - .22], .42, .16, .15, mat='Metal', tone=METAL, skip=lambda a, z: np.zeros(np.shape(a), bool), ends=True)
        l, h = w.ends(.4); a = np.linspace(l + .05, h - .05, 60); P = w.at(a, 0.) * [1, 1, 0]; n = unit(out_from(w.at(a, .1))); lt.band(P, n, np.tile(UP, (60, 1)), [(-.5, shape.FOOT), (.16, shape.FOOT), (.16, .40), (.10, .48), (-.5, .48)], 1.8, .008, 'Stone', (.085, .085, .088), .05); lt.band(P, n, np.tile(UP, (60, 1)), [(-.45, shape.FOOT + .1), (.13, shape.FOOT + .1), (.13, .42), (-.45, .42)], None, 0., 'Dark', (.02, .02, .02), caps=False)


def crown(W):
    """The slanting edge: a metal coping, the inner side of the glass wall on its steel posts, steel beams over the opening, a roof with machines below."""
    R = 164.; t = .5 - .5*np.cos(np.pi*np.linspace(0, 1, 97))
    for name, w in W.items():
        P = shape.rim(name, 161); o = unit(out_from(P)); lt.band(P, o, np.tile(UP, (len(P), 1)), [(-.62, -.55), (.13, -.55), (.13, .10), (.02, .16), (-.62, .16)], 2.4, .012, 'Metal', METAL, .04); lt.band(P, o, np.tile(UP, (len(P), 1)), [(-.58, -.5), (.10, -.5), (.10, .08), (-.58, .08)], None, 0., 'Dark', (.03, .03, .03), caps=False)
        G = []
        for h in np.linspace(0, 1, 12): z = R + (shape.edge(t) - .4 - R)*h; q = np.stack([shape.leaf(float(c), np.array([x]), name)[0] for c, x in zip(z, t)]); G.append(q - unit(out_from(q))*.60)
        G = np.stack(G); o = -unit(out_from(G)); lt.sheet(G, o, 'Metal', (.155, .165, .175)); k = np.arange(4, 93, 4)          # posts and rails behind the glass
        for i in k: strip(G[:, i] + o[:, i]*.02, np.gradient(G[:, i - 1:i + 2], axis=1)[:, 1]/np.linalg.norm(np.gradient(G[:, i - 1:i + 2], axis=1)[:, 1], axis=1)[:, None], o[:, i], ((-.11, .11), (0., .42)), tone=(.30, .31, .32))
        for z in np.arange(R + 3., 188., F):
            q = np.stack([shape.leaf(z, np.array([x]), name)[0] for x in t]); ok = shape.edge(t) - .9 > z; runs = np.split(np.nonzero(ok)[0], np.nonzero(np.diff(np.nonzero(ok)[0]) > 1)[0] + 1)
            for g in runs:
                if len(g) > 2: o_ = -unit(out_from(q[g])); strip(q[g] + o_*.62, np.tile(UP, (len(g), 1)), o_, ((-.09, .09), (0., .34)), tone=(.33, .34, .35))
    for u in np.linspace(.10, .90, 9):          # beams across, from face to face, and three along
        a, b = (shape.leaf(float(shape.edge(np.array(u))), np.array([u]), k)[0] - [0, 0, .75] for k in ('avenue', 'bay')); e = unit(b - a); strip([a + e*.55, b - e*.55], [UP]*2, [unit(np.cross(e, UP))]*2, ((-.28, .28), (-.145, .145)), tone=(.46, .47, .48))
    for g in (-.45, .05, .5):
        u = np.linspace(.09, .91, 24); L = []
        for x in u: a, b = (shape.leaf(float(shape.edge(np.array(x))), np.array([x]), k)[0] - [0, 0, .75] for k in ('avenue', 'bay')); L.append((a + b)/2 + (b - a)/2*g)
        L = np.array(L); d = unit(np.gradient(L, axis=0)); strip(L, np.tile(UP, (24, 1)), unit(np.cross(d, UP)), ((-.17, .17), (-.10, .10)), tone=(.52, .53, .54))
    p = shape.ring(R, 60); c = shape.middle(R); p = c + (p - c)*.985; cw.top(p, R, 'Roof', (.27, .27, .265)); box(c + shape.D*6, 26., 11., R - .05, R + 9.5, (.30, .31, .32)); box(c + shape.D*7, 15., 7.5, R + 9.4, R + 14.5, (.36, .37, .38)); box(c - shape.D*13 + shape.N*2, 6., 8., R - .05, R + 2.8, (.40, .41, .41)); box(c - shape.D*20 + shape.N*1., 4., 5., R - .05, R + 2.1, (.24, .24, .25))
    for k in range(5): box(c + shape.D*(-3.2*k - 7) + shape.N*8.2, 2.4, 2.4, R - .05, R + 1.9 + .2*(k % 2), (.46, .46, .45))


def turns(q): (ax, ay), (bx, by) = q[1] - q[0], q[2] - q[1]; return ax*by - ay*bx          # above zero: against the clock


def box(c, along, across, z0, z1, tone, mat='Frame'):
    d, n = shape.D, shape.N; q = np.array([c + d*x*along/2 + n*y*across/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); q = q if turns(q) > 0 else q[::-1]; cw.slab(q, z0, z1, mat, tone)


def build():
    W = walls(); glass(W); skin(W); seams(W); hall(W); crown(W)
