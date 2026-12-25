"""The five turned blocks with their terraces, and the podium under them. A block is a coat of slats open at two ends; the ends are glass, set back a little. The next block has its
ends on the other two sides. Sides are counted 0 front, 1 right, 2 back, 3 left; `u` runs from -1 to 1 along a side seen from outside, `o` is how far inside the coat a point lies."""
import numpy as np
import mason, shape, slats
import curtain as cw, lattice
from curtain import unit
from slats import beams, Line, screen, profile, bush
from twisted import Body

WHITE, COAT, BEIGE, STEEL = (.74, .73, .705), (.76, .73, .685), (.60, .55, .485), (.33, .335, .34)
LINE, BLACK = (.022, .025, .030), (.012, .014, .018)
NONE = lambda a, z: np.zeros(np.shape(a), bool)               # for lines that run through, with closed ends
longer = lambda A: np.concatenate([[A[0] - .06], A[1:-1], [A[-1] + .06]])
ROUND = 2.1                                                    # radius of the corners of the coat


TOWER = Body(shape.half, shape.half, shape.turn)
PODIUM = Body(shape.side, lambda z: np.full_like(np.asarray(z, float), shape.DEEP))


def coat(b, k, L, seams, T, storey, slat=(.042, .085), fin=(-.26, .03), **more):
    """A screen of slats on side k along the line L (how far in, height)."""
    def at(u, t):
        q, w = L.at(t), .03; P = b.at(k, u, q[..., 0], q[..., 1]); lo, hi = L.at(np.maximum(t - w, 0)), L.at(np.minimum(t + w, L.long)); e = unit(b.at(k, u, hi[..., 0], hi[..., 1]) - b.at(k, u, lo[..., 0], lo[..., 1])); a = b.at(k, u + .01, q[..., 0], q[..., 1]) - b.at(k, u - .01, q[..., 0], q[..., 1]); return P, unit(np.cross(a, e)), e
    if len(T): screen(at, np.asarray(seams), T, storey, gap=.075/float(b.size(k, 40.)[0]), slat=slat, fin=fin, **more)
    return at


def rows(L, marks, pitch):
    """The places of the slats along L between the heights in `marks`, and the marks themselves."""
    s = np.linspace(0, L.long, 4000); z = L.at(s)[:, 1]; up = np.gradient(L.at(s)[:, 1], s) > .9; M = [float(s[up][np.argmin(abs(z[up] - m))]) for m in marks]; E = [0.] + M + [L.long]; T, S = [], []
    for i, (a, b) in enumerate(zip(E[:-1], E[1:])):
        n = max(1, int((b - a - .12)/pitch)); t = (a + b)/2 + (np.arange(n) - (n - 1)/2)*pitch; T.append(t); S.append(np.full(n, i))
    T = np.concatenate(T); return T, (lambda t, E=np.array(E[1:-1]): np.searchsorted(E, t)), M


def skin(b, z, o, mat='Dark', tone=BLACK, sides=(0, 1, 2, 3), across=3, along=None):
    """The closed wall of the body, smaller by o (by `along` at the sides 1 and 3)."""
    z = np.asarray(z, float); a = o if along is None else along
    for k in sides:
        mine, other = (o, a) if k % 2 == 0 else (a, o); w, _ = b.size(k, z); P = np.stack([b.at(k, u*(w - other)/w, mine, z) for u in np.linspace(-1, 1, across)], 1); lattice.sheet(P, np.repeat(b.out(k, z)[:, None], across, 1), mat, tone)


def glass(b, k, o, lines, n, edge, thick=None, tone=(1., 1., 1.), kinds=None, line=.055, pick=None):
    """A glass wall on side k, set back by o, `edge` metres smaller at each end. thick: (column, line) of the heavy joint."""
    W = float(b.size(k, 60.)[0]) if b is TOWER else 20.; f = lattice.Face(lambda a, z: b.at(k, a/W*(1 - edge/W), o, z), lambda P: np.broadcast_to(b.out(k, np.mean(P[..., 2])), P.shape)); A = np.linspace(-W, W, n + 1); lines = np.asarray(lines, float)
    lattice.panes(f, A, lines[:-1], lines[1:], kind=kinds or 'room', tone=tone, tilt=.0012, bow=.0024, even=.05, pick=pick); lattice.uprights(f, A[1:-1], lines[:-1], lines[1:], line, .05, .05, tone=LINE); lattice.ledges(f, longer(A), lines, .075, .06, .07, tone=LINE, skip=NONE, ends=True)
    if thick: c, r = thick; lattice.uprights(f, A[c:c + 1], lines[r:-1], lines[r + 1:], .20, .062, .08, tone=BLACK); lattice.ledges(f, A[c:] if c < n/2 else A[:c + 1], lines[r:r + 1], .20, .072, .09, tone=BLACK, skip=NONE, ends=True)
    return f


def loop(b, k, z0, z1, r, n=8):
    """The rounded outline of an open end, once round, with the directions inwards and outwards. The uprights are in short pieces, for they turn with the block."""
    w = lambda z: b.size(k, z)[0]; a = np.linspace(0, np.pi/2, n); C = [(1, z0 + r, r*np.sin(a), -r*np.cos(a)), (1, z1 - r, r*np.cos(a), r*np.sin(a)), (-1, z1 - r, r*np.sin(a), r*np.cos(a)), (-1, z0 + r, r*np.cos(a), -r*np.sin(a))]; L = []
    for s, z, dx, dz in C: L += [(s*(w(z + h) - r + g), z + h) for g, h in zip(dx, dz)]
    up = [(w(z), z) for z in np.linspace(z0 + r, z1 - r, 9)[1:-1]]; L = L[:n] + up + L[n:3*n] + [(-x, z) for x, z in up[::-1]] + L[3*n:]; L.append(L[0]); L = np.array(L, float); P = b.at(k, L[:, 0]/w(L[:, 1]), 0., L[:, 1]); t = np.gradient(P, axis=0); t[0] = t[-1] = P[1] - P[-2]; m = b.out(k, L[:, 1]); return P, unit(np.cross(m, t)), m


def block(i):
    z0, z1 = shape.BLOCKS[i]; last = i == 4; b = TOWER; F = shape.FLOOR; coats, ends = ((0, 2), (1, 3)) if i % 2 == 0 else ((1, 3), (0, 2)); n = 14; top = z0 + shape.CROWN if last else z1 - 1.75
    marks = [z0 + 2.2 + j*F for j in range(6 if not last else 4)]; seams = np.linspace(-1, 1, n + 1); body = z0 + .42
    # the coat
    L = Line(profile(z0, z1, ROUND, 1.0, 1.1)); T, S, M = rows(L, marks + ([z0 + 2.2 + 4*F] if last else []), .30)
    for k in coats:
        z = L.at(T)[:, 1]; o = L.at(T)[:, 0]
        if not last: at = coat(b, k, L, seams, T, S, tone=COAT, shift=i//2 % 2)
        else:
            low, high = (z < top - .1) | (T < 5), z > z1 - 1.5; at = coat(b, k, L, seams, T[low], S, tone=COAT)
            for q in (seams[:3], seams[-3:]): coat(b, k, L, q, T[~low & ~high], S, tone=COAT)
            coat(b, k, L, seams, T[high], S, tone=COAT)
        t = np.array(M[:len(marks)]); P, m, e = at(np.full(len(t), -1.), t); Q, m2, e2 = at(np.full(len(t), 1.), t); beams(P, Q, e, m, (-.025, .025), (-.30, -.015), 'Slat', (.24, .235, .235), e2, m2)
        lines = [body, *marks] if not last else [body, *marks[:-1], top]; f = lattice.Face(lambda a, z, k=k: b.at(k, a/17*.925, 1.0, z), lambda P, k=k: np.broadcast_to(b.out(k, z0 + 12), P.shape)); A = np.linspace(-17, 17, n + 1)
        lines = np.array(sorted(set([*lines, top]))); lines = lines[np.concatenate([[True], np.diff(lines) > .3])]; lattice.panes(f, A, lines[:-1], lines[1:], tone=(.92, .95, 1.), tilt=.0012, even=.06); lattice.uprights(f, A[1:-1], lines[:-1], lines[1:], .07, .04, .05, tone=LINE); lattice.ledges(f, longer(A), lines, .5, .05, .07, tone=(.16, .165, .175), skip=NONE, ends=True)
        for u in (-1, 1):                       # cheeks between the coat and the glass behind it stay open: thin steel holds the coat at every floor
            P = b.at(k, np.full(len(t), u*.985), .30, np.array(marks)); Q = b.at(k, np.full(len(t), u*.985), 1.6, np.array(marks)); beams(P, Q, (0, 0, 1.), unit(np.cross([0, 0, 1.], Q - P)), (-.05, .05), (-.04, .04), 'Frame', (.05, .055, .06))
    # the glass ends with their white rim
    lines = [body, *marks, top] if marks[-1] < top - .5 else [body, *marks[:-1], top]
    for k in ends:
        near = 3 if k in (0, 2) else 12; f = glass(b, k, 1.25, lines, 15, 1.12, (near, 1), pick=None); P, e, m = loop(b, k, z0, z1, ROUND); lattice.band(P, e, m, [(-.036, -.40), (.20, -.40), (.20, .05), (-.036, .05)], mat='Slat', tone=np.array(WHITE), caps=False, even=0)
    # the body behind, the terrace on top, the underside
    Z = np.linspace(body, top, 8); a = 1.32; skin(b, Z, a, 'Dark', BLACK); deck = top - (.9 if last else .25); along = lambda big, small: (big, small) if i % 2 else (small, big)
    c, d = along(2.9, .30); R = b.ring(d, z0 + .12, c); cw.slab(R, z0 + .12, z0 + .44, 'Panel', np.array(BEIGE)*.92, 4.8)
    cw.slab(b.ring(.31, z0 + .43), z0 + .43, z0 + .50, 'Dark', BLACK); cw.top(b.ring(1.5, deck), deck, 'Pave', (.36, .35, .33), True, 2.4)
    rim = z1 - .30 if not last else top + .04; Y = np.append(Z, rim - .03)
    for k in range(4): P = b.at(k, 1., 1.20, Y, True); m = b.out(k, Y); beams(P[:-1], P[1:], m[:-1], np.cross([0, 0, 1.], m[:-1]), (-.225, .262), (-.235, .268), 'Dark', BLACK, m[1:], np.cross([0, 0, 1.], m[1:]))          # dark posts where glass and coat meet
    for k in range(4):                          # the wall round the terrace: outside behind the coat, inside plain, a flat top
        for o, u, lo in ((1.30, 1, top - .2), (1.62, -1, deck - .02)):
            s = np.linspace(-1, 1, 5); P = np.stack([b.at(k, s, o, np.full(5, z), True) for z in (lo, rim)]); lattice.sheet(P, u*b.out(k, z1), 'Slat', np.array(WHITE)*(.55 if u > 0 else .8))
        h = rim - .007*(k % 2); o = .96 if k in coats else 1.21; m = (o + 1.64)/2; beams(b.at(k, np.array([-1.]), m, h, True), b.at(k, np.array([1.]), m, h, True), b.out(k, h), (0, 0, 1.), (o - m, m - o), (-.06, 0.), 'Slat', np.array(WHITE)*.9)
        if not last and k in coats: p, q = [b.at(k, np.array([u]), 2.07, z1 - .22, True) for u in (-1.02, 1.02)]; beams(p, q, b.out(k, z1), (0, 0, 1.), (-1.17, 1.17), (-.05, .05), 'Slat', np.array(COAT)*.55)
    if not last: garden(b, deck, z1)
    else: crown(b, top, deck, z1)


def garden(b, z, edge):
    """Boxes with shrubs along the four sides of a terrace, wooden benches between them."""
    r = cw.rng
    for k in range(4):
        for u0, u1 in ((-.80, -.30), (-.10, .28), (.44, .82)):
            m = 3.3; box = lambda o: b.at(k, np.array([u0, u1]), o, z, True)[:, :2]; q = np.concatenate([box(2.55), box(3.75)[::-1]]); cw.slab(q, z - .02, z + .62, 'Slat', np.array(WHITE)*.72); w = np.linalg.norm(q[1] - q[0]); n = int(w/.95)
            for j in range(n):
                p = q[0] + (q[1] - q[0])*(j + .5 + r.uniform(-.2, .2))/n + (q[3] - q[0])*r.uniform(.3, .7); g = r.uniform(.85, 1.35); bush(*p, z + .50, .58*g, 1.15*g + .6*(r.random() < .25), tone=np.array((.050, .088, .030))*r.uniform(.75, 1.4))
        for u in (-.20, .36): P = b.at(k, np.array([u - .035, u + .035]), 2.9, z, True); beams(P[:1] + [0, 0, .44], P[1:] + [0, 0, .44], (0, 0, 1.), b.out(k, z), (-.05, .05), (-.25, .25), 'Slat', (.30, .19, .11))


def drum(z0, z1, r, doors=True):
    """The round core seen between two blocks: beige plates, open joints, some glass doors."""
    f = lattice.Face(lambda a, z: np.stack([r*np.cos(a/r), r*np.sin(a/r), z*np.ones_like(a)], -1), lambda P: P*[1, 1, 0]); A = np.linspace(0, 2*np.pi*r, 49); n = max(1, round((z1 - z0)/2.6)); Z = np.linspace(z0, z1, n + 1); a = np.linspace(0, 2*np.pi, 97); lattice.sheet(np.stack([np.stack([r*np.cos(a), r*np.sin(a), np.full(97, z)], 1) for z in (z0, z1)]), np.stack([np.cos(a), np.sin(a), 0*a], 1)[None], 'Slat', np.array(BEIGE)*.95); joint = dict(out=.004, deep=.03, tone=(.13, .12, .11)); lattice.uprights(f, A[:-1], Z[:-1], Z[1:], .022, **joint); lattice.ledges(f, np.linspace(0, 2*np.pi*r, 97), Z[1:-1], .022, **joint)
    if doors:
        for a in (.35, 1.92, 3.49, 5.06): p = np.array([np.cos(a), np.sin(a), 0]); t = np.array([-np.sin(a), np.cos(a), 0]); w = cw.flat_wall([(r + .06)*p - 1.3*t + [0, 0, z0], (r + .06)*p + 1.3*t + [0, 0, z0], (r + .06)*p + 1.3*t + [0, 0, z0 + 2.7], (r + .06)*p - 1.3*t + [0, 0, z0 + 2.7]], p); cw.panes(w, 1.3, z0 + .02, z0 + 2.7, kind='bare'); cw.uprights(w, 1.3, z0, z0 + 2.7, .08, .05, .2, tone=LINE); cw.ledges(w, 1.3, z0 + 2.7, .10, .06, .2, tone=LINE)


def crown(b, top, deck, z1):
    """The open frame round the roof, its lattice, the round landing place on the core."""
    drum(deck, 164.6, 9.0); mason.turned(0, 0, [(9.0, 163.6), (11.7, 165.0), (12.05, 165.15), (12.05, 167.75), (11.7, 167.85), (11.7, 167.55), (0., 167.55)], 48, mat='Panel', tone=np.array(BEIGE)*1.02); o = np.array([.55, 1.35, 2.2, 3.1, 4.0, 4.9]); z = z1 - .12; s = np.linspace(-1, 1, 15)
    for k in range(4):
        P, Q = b.at(k, -1., o, z, True), b.at(k, 1., o, z, True); beams(P, Q, (0, 0, 1.), b.out(k, z), (-.16, 0.), (-.045, .045), 'Slat', np.array(COAT)*.9); P, Q = b.at(k, s, .35, z - .05), b.at(k, s, 5.0, z - .05); w = np.abs(s)*float(shape.half(z)) < float(shape.half(z)) - 5.; beams(P[w], Q[w], (0, 0, 1.), unit(np.cross([0, 0, 1.], b.out(k, z))), (-.30, 0.), (-.06, .06), 'Slat', np.array(COAT)*.8)
        for u in (-.96, -.714, .714, .96): p, q = b.at(k, u, .75, deck), b.at(k, u, .75, z - .1); beams(p, q, b.out(k, z), unit(np.cross([0, 0, 1.], b.out(k, z))), (-.11, .11), (-.11, .11), 'Slat', np.array(WHITE)*.7)
        P, Q = b.at(k, -.98, .75, np.array([161.6, 164.6])), b.at(k, .98, .75, np.array([161.6, 164.6])); w = [True, True] if k % 2 else [False, False]; beams(P[w], Q[w], (0, 0, 1.), b.out(k, z), (-.05, .05), (-.05, .05), 'Slat', np.array(WHITE)*.6)


def podium():
    """Four floors under the tower: glass to the avenue and to the back in a white frame, the sides leaning and clad, the right one hanging over the drive."""
    b = PODIUM; H = shape.PODIUM; F = 4.35; low = 5.0; sx = shape.side; D = shape.DEEP; seams = np.linspace(-1, 1, 17)
    for k, z0, shut in ((1, low, (True, True)), (3, 0., (False, True))):
        L = Line(profile(z0, H, 1.9, 2.6 if k == 1 else 0, 2.2, shut)); T, S, M = rows(L, [z0 + (1.9 if k == 1 else 4.6) + j*F for j in range(3)], .30); at = coat(b, k, L, seams, T, S, tone=np.array(WHITE)*1.0, slat=(.088, .14), fin=(-.22, .02), dark=(.20, .20, .205))
        q = L.L; s = np.linspace(0, L.long, 40); P, n, e = at(np.full(40, -.97), s); Q, _, _ = at(np.full(40, .97), s); P, Q = P - .47*n, Q - .47*n; g = unit(P[1:] - P[:-1]); h = np.linalg.norm(P[1:] - P[:-1], axis=1); n = unit(np.cross(Q[1:] - P[1:], g)); [beams([(p + p1)/2], [(q0 + q1)/2], [g0], [n0], (-h0/2, h0/2), (-.10, 0.), 'Slat', (.42, .41, .40)) for p, p1, q0, q1, g0, n0, h0 in zip(P[:-1], P[1:], Q[:-1], Q[1:], g, n, h)]
    lattice.sheet(np.stack([b.at(3, np.linspace(-1, 1, 3), .55, z) for z in (-3., .02)]), (-1., 0, .3), 'Slat', np.array(WHITE)*.8)
    # body, terrace, underside, ground floor
    deck = H - 1.5; Z = np.linspace(low + .5, deck, 5); skin(b, Z, 2.25, 'Dark', BLACK, along=.9); w = float(sx(low)); cw.top([(-20., -D + 2.25), (w - 1., -D + 2.25), (w - 1., D - 2.25), (-20., D - 2.25)], low + .45, 'Panel', np.array(WHITE)*.9, False, 4.8)
    w = float(sx(deck)) - .8; cw.top([(-w, -D + .8), (w, -D + .8), (w, D - .8), (-w, D - .8)], deck, 'Pave', (.36, .35, .33), True, 2.4); cw.slab([(-w - .1, -D + .7), (w + .1, -D + .7), (w + .1, D - .7), (-w - .1, D - .7)], deck - .20, deck - .01, 'Dark', BLACK); w = float(sx(H)) - 2.3
    for x0, x1, y0, y1 in ((-w - .2, w + .2, -D + 2.1, -D + 2.3), (-w - .2, w + .2, D - 2.3, D - 2.1), (-w - .2, -w, -D + 2.3, D - 2.3), (w, w + .2, -D + 2.3, D - 2.3)): cw.slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], deck - .1, H - .29, 'Slat', np.array(WHITE)*.8)          # wall round the terrace
    for s in (-1, 1): cw.slab(np.array([(-w - 1.2, -D + .3), (w + 1.2, -D + .3), (w + 1.2, -D + 2.02), (-w - 1.2, -D + 2.02)])[::1 if s < 0 else -1]*[1, -s], H - .36, H - .2, 'Slat', np.array(WHITE)*.95); cw.slab(np.array([(w - .02, -D + 2.1), (w + 1.5, -D + 2.1), (w + 1.5, D - 2.1), (w - .02, D - 2.1)])*[s, s], H - .37, H - .24, 'Slat', np.array(COAT)*.6)
    garden(b, deck, H); drum(deck, shape.FIRST + .5, 9.8)
    for s in (-1, 1):                          # front and back
        out = np.array([0, s, 0.]); y = s*(D - 2.); f = lattice.Face(lambda a, z: np.stack([a*np.ones_like(z), np.full(np.shape(a), y), z*np.ones_like(a)], -1), out, lambda a, z: np.minimum(sx(z) - 1. - np.abs(a), H - 1.35 - z)); A = np.arange(-22, 23)*1.08; Z = np.array([-.4, 2.9, low + .5, 9.6, 13.7, H - 2.3, H - 1.2]); gone = lambda a, z: (a > -1.) & (z < low + .4)
        lattice.panes(f, A, Z[:-1], Z[1:], tone=(.80, .88, .88), even=.06, skip=gone); lattice.uprights(f, A, Z[:-1], Z[1:], .032, .035, .05, tone=LINE, skip=lambda a, z: gone(a - .1, z)); lattice.ledges(f, A, Z[1:-1], .08, .07, .05, tone=LINE, skip=gone, ends=True)
        lattice.sheet(np.array([[(-sx(-3.) + .8, y - s*.12, -3.), (-.9, y - s*.12, -3.)], [(-sx(low + .6) + .8, y - s*.12, low + .6), (-.9, y - s*.12, low + .6)]]), out, 'Dark', BLACK)
        a = np.linspace(0, np.pi/2, 8); r = 1.9; X = [(-sx(z), z) for z in (-3., 0., 6., 12., H - r)] + [(-sx(H - r) + r - r*np.cos(q), H - r + r*np.sin(q)) for q in a[1:]] + [(sx(H - r) - r + r*np.sin(q), H - r + r*np.cos(q)) for q in a] + [(sx(z), z) for z in (12., low + r)] + [(sx(low + r) - r + r*np.cos(q), low + r - r*np.sin(q)) for q in a[1:]] + [(-1., low)]
        X = Line(X); X = X.at(np.linspace(0, X.long, 280)); P = np.stack([X[:, 0], np.full(len(X), s*D), X[:, 1]], 1); t = unit(np.gradient(P, axis=0)); e = np.cross(t, [0, 1., 0]); e = np.where((e*(P - [0, 0, 10.])).sum(1)[:, None] > 0, -e, e); m = np.tile(out, (len(P), 1))
        lattice.band(P, e, m, [(-.04, -2.1), (.42, -2.1), (.42, .02), (-.04, .02)], 2.4, .012, 'Slat', WHITE, .012); lattice.band(P, e, m, [(.42, -2.2), (1.22, -2.2), (1.22, -.10), (.42, -.10)], 2.4, .012, 'Slat', np.array(WHITE)*.97, .012)
        cw.slab(np.array([(-1., -D + .55), (20.4, -D + .55), (20.4, -D + 2.2), (-1., -D + 2.2)])[::1 if s < 0 else -1]*[1, -s], low + .05, low + 1.3, 'Slat', np.array(WHITE)*.95); q = np.array([(-.9, -D + .8), (19.7, -D + .8)])*[1, -s]; cw.railing(q if s < 0 else q[::-1], low + 1.3, 1.05, 1.6, (.45, .5, .5))
        line = np.array([(-1., -D + 2.1), (.2, -14.6), (3.2, -13.2), (7.5, -12.6), (12., -12.9), (15.4, -14.), (17.4, -15.8)])*[1, -s]; P = line if s < 0 else line[::-1]
        for p, q in zip(P[:-1], P[1:]): t = np.array([*(q - p), 0]); cw.shop(cw.flat_wall([(*p, -.4), (*q, -.4), (*q, low + .5), (*p, low + .5)], np.cross(t, [0, 0, 1.])), -.4, low + .5, (1.1, 2.95), .8); cw.plate([(*p, -3.), (*q, -3.), (*q, -.3), (*p, -.3)], np.cross(t, [0, 0, 1.]), 'Slat', (.3, .3, .3))
    p, q = (17.4, -15.8), (17.4, 15.8); cw.shop(cw.flat_wall([(*p, .5), (*q, .5), (*q, low + .5), (*p, low + .5)], (1., 0, 0)), .5, low + .5, (1.9, 2.5), .7); cw.plate([(*p, -3.), (*q, -3.), (*q, .55), (*p, .55)], (1., 0, 0), 'Panel', np.array(WHITE)*.8, size=4.8)
    for y in np.linspace(-14.5, 14.5, 5): beams([(20.3, y, -3.)], [(19.2, y, low + .6)], (1., 0, 0), (0, 1., 0), (-.35, .35), (-.55, .55), 'Slat', np.array(WHITE)*.82)          # the legs that carry the overhang
    r = 1.6; mason.turned(10.2, 13.9, [(r, -.3), (r, 3.1), (r + .12, 3.12), (r + .12, 3.4), (0, 3.42)], 24, mat='Glass', tone=(.5, .55, .56))          # revolving door under the balcony


def build():
    for i in range(5): block(i)
    for i in range(4): drum(shape.BLOCKS[i][1] - 2.1, shape.BLOCKS[i + 1][0] + .5, 9.6 - .15*i)
    podium()


def hull():
    b = TOWER; mason.hull_prism(PODIUM.ring(0., 5.), 5., 18.7); w = 23.; mason.hull_prism([(-23., -18.6), (17.4, -16.), (17.4, 16.), (-23., 18.6)], -3., 5.)
    for z0, z1 in shape.BLOCKS: m = (z0 + z1)/2; mason.hull_prism(b.ring(0., m), z0, m); mason.hull_prism(b.ring(0., z1), m, z1)
    a = np.linspace(0, 2*np.pi, 12, endpoint=False); mason.hull_prism(np.stack([9.5*np.cos(a), 9.5*np.sin(a)], 1), 18., 142.)
