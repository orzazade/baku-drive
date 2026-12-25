"""The plain hull that cars bump into: every house, wall, court floor and dome as a closed body, nothing smaller than half a metre. No car fits through any gate or arch of the palace, so none is left open."""
from parts import *
from levels import LOW, BATH, EAST
import divankhana as dk, residence as re_, grounds as gr, palace as pa
from residence import SOUTH, EASTG, NORTHG, ROOF, PTOP, WTOP, FTOP, WING, FOOT, PX, PY

box = lambda P, z0, top: m.hull_prism([tuple(map(float, q)) for q in P], z0, top)


def spire(x, y, n, turn, rings):
    """Slices of a dome or a pyramid: (radius, height) from below."""
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        P = [np.array(poly(x, y, r, n, turn)) for r in (r0, r1)]; k = len(P[0]); P = [q[::-1] if m.area([tuple(a) for a in q]) < 0 else q for q in P]
        m.hull.append((np.array([(*a, z0) for a in P[0]] + [(*a, z1) for a in P[1]]), np.array([[0, i + 1, i] for i in range(1, k - 1)] + [[k, k + i, k + i + 1] for i in range(1, k - 1)] + [f for i in range(k) for j in [(i + 1) % k] for f in ([i, j, k + j], [i, k + j, k + i])])))


def dome(x, y, r, z, high, n=10):
    spire(x, y, n, .3, [(r, z), (r*.90, z + high*.45), (r*.55, z + high*.85), (.3, z + high)])


def wall(P, th, foot, tops, closed=False):
    """The same wall as parts.fence, each stretch one body; its top a hand higher for the coping."""
    n = len(P); Q = np.array(P, float) - mitres(P, closed)*th; foot = np.broadcast_to(np.asarray(foot, float), (n,)); tops = np.broadcast_to(np.asarray(tops, float), (n,)) + .2
    for i in range(n if closed else n - 1): j = (i + 1) % n; box([P[i], P[j], Q[j], Q[i]], float(min(foot[i], foot[j])), [tops[i], tops[j], tops[j], tops[i]])


def block(c, e, W, out, back, z0, z1):
    """The block of a portal (see parts.portal)."""
    c, e = np.array(c, float), np.array(e, float); n = np.array([e[1], -e[0]]); a, b = c - e*W/2 + n*out, c + e*W/2 + n*out; box([a, b, b - n*back, a - n*back], z0, z1)


def upper():
    box([(-13.65, 16.55), (-9.75, -7.75), (-6.3, -10.45), (-1.2, -14.2), (12.2, -13.4), (12.2, 16.55)], -9., 0.); box([(-16.7, 39.15), (-13.65, 16.5), (-6.9, 16.5), (-6.9, 39.15)], -6., -.6)
    wall([*gr.TERRACE, re_.foot_corner()], .75, [-5.2, -7.9, -9.3, -9.4, -9.3], 1.); wall([(-7., 39.13), (-16.65, 39.13)], .7, -5., 1.); box(poly(4., 6.1, 2.3, 8, pi/8), -.5, .6)
    # the court of the Divankhana with its galleries, and the pavilion
    G = dk.GTOP + .15; box([(-7., 16.55), (18., 16.55), (18., 39.15), (-7., 39.15)], -4.8, 0.)
    for P in ([(-7., 16.55), (-3.9, 16.55), (-3.9, 39.15), (-7., 39.15)], [(-3.95, 36.), (18., 36.), (18., 39.15), (-3.95, 39.15)], [(15., 16.5), (18., 16.5), (18., 36.05), (15., 36.05)], [(-3.95, 16.55), (12.2, 16.55), (12.2, 17.25), (-3.95, 17.25)]): box(P, -.5, G)
    t = dk.STEP + dk.TOP; x, y = dk.C; box(dk.BASE, -.5, t + .3); spire(x, y, 12, 0., [(3.35, t), (3.35, t + 1.1)]); dome(x, y, 3.35, t + 1.05, 2.5); block((1., 20.92), (0, -1), 4.28, .45, 1.95, -.5, 11.35)
    box([(18., 16.3), (36.15, 16.3), (18., 39.15)], -2., NORTHG)


def houses():
    r = ROOF + .15; f = SOUTH - 3
    for P in ([(12.1, 16.45), (12.1, -20.6), (25.3, -20.7), (25.3, 16.35)], [(12.1, -20.6), (13.4, -23.1), (17.5, -23.1), (19.9, -20.6)], [(25.2, 16.35), (25.2, -16.6), (30.4, -16.6), (30.4, 16.3)], [(30.3, 16.3), (30.3, -11.), (35.1, -11.), (35.1, 16.25)],
              [(35., 16.25), (35., -4.5), (36., -4.5), (36., 16.2)], [(35.9, -4.5), (39.12, -4.5), (39.2, 2.6), (38., 3.8), (35.9, 3.8)]): box(P, f, r)
    spire(23.6, 6.2, 12, 0., [(4.1, ROOF), (4.1, ROOF + 1.45)]); dome(23.6, 6.2, 4.05, ROOF + 1.4, 3.4, 12); box([(PX, PY[1]), (PX, PY[0]), (PX + 5.2, PY[0]), (PX + 5.2, PY[1])], -3., PTOP + .2); box(WING, -3., WTOP + .2); a = FOOT; q = re_.foot_corner()
    box([q, a[2], a[3], (9.5, -13.3), (-.4, -13.3)], -9.2, FTOP + .15)
    # the lower court: tomb, mosque, minaret
    L = LOW; box(pa.TOMB, L - 3, pa.TOMB_TOP + .2); c = np.mean(pa.TOMB, 0); e = np.array(pa.TOMB[3]) - pa.TOMB[2]; e = e/np.linalg.norm(e); block((np.array(pa.TOMB[2]) + pa.TOMB[3])/2, e, 4.8, .55, 2.2, L - 3, L + 8.45)
    t = pa.TOMB_TOP + .16; x, y = -31.45, -.75; box(poly(x, y, 3.4, 8, .3), t - .3, t + 1.2); dome(x, y, 3.4, t + 1.15, 3.4); block((-33.9 + 1.1, 3.2), (0., 1.), 1.5, 1.1, 2.3, t - .2, t + 1.6)
    box(pa.BLOCK, L - 3, pa.BLOCK_TOP + .15); H = pa.HALL; box([H[0], H[1], H[2], H[3], (-18., -14.7)], L - 3, pa.HALL_TOP + .15); box([(-18.05, -14.7), H[3], H[4], H[5]], L - 3, pa.HALL_TOP + .15)
    dome(-16.75, -17.75, 2.75, pa.HALL_TOP, 4.); dome(-18.9, -11.6, 2.1, pa.BLOCK_TOP, 2.6); x, y = pa.MINARET; z = pa.BLOCK_TOP; spire(x, y, 12, 0., [(1.6, z), (1.6, z + 8.1), (2.1, z + 9.4), (2.1, z + 9.95), (1.2, z + 9.97), (1.2, z + 13.1), (.3, z + 14.1)])


def low():
    L = LOW; box([(-46., 8.6), (-41.4, -16.8), (-35.9, -21.9), (-11.9, -21.), (-12.2, -8.3), (-15.1, 12.35)], L - 3, L); s = [-5., -6.1, -6.1, -5.]; box([(-15.2, 12.4), (-12.4, -8.3), (-9.7, -7.9), (-13., 13.)], L - 1, s)
    box([(-11.8, -20.9), (.9, -21.1), (4.4, -18.4), (-6.3, -10.4), (-9.7, -7.8), (-11.8, -7.8)], L - 2, -6.2)
    e = np.array([-33.2, -5.4]); e /= np.linalg.norm(e); g0, g1 = pa.NG - e*1.75, pa.NG + e*1.75; z = lambda x: L + 4.9 + (x + 23.6)/(-46 + 23.6)*(-1.7)
    wall([tuple(g1), (-43.3, 7.8), (-46., 8.6)], .75, L - 4., [z(-23.6), z(-43.3), z(-46.)]); wall([(-46., 8.6), (-41.4, -16.8), (-39.5, -15.7), (-35.9, -21.9), (-22.4, -22.2), (-21.35, -22.15)], .85, [BATH - 3.1]*2 + [L - 4.1]*4, L + 3.2)
    wall([(-15.1, 12.35), tuple(g0)], .7, L - 1.8, L + 5.); block(pa.NG, e, 3.6, .28, 1.15, L - 3.2, L + 7.2); wall(pa.TEETH[::-1], .5, L - 2., L + 4.1)
    b, a = np.array(pa.TEETH[1]), np.array(pa.TEETH[2]); t = (a - b)/np.linalg.norm(a - b); w = np.array([-abs(t[1]), t[0]*np.sign(t[1])]) if t[1] else np.array([-1., 0]); w = w if abs(w@t) < .01 else np.array([t[1], -t[0]]); w = w if w[0] < 0 else -w; box([b + w*3.1, a + w*3.1, a + w*.4, b + w*.4], L - 2, L + 5.2)
    # the outside stair and the baths
    p, q, a, b, n, h, t, w = gr.STAIR; e = (np.array(q) - p)/np.linalg.norm(np.array(q) - p); o = np.array([e[1], -e[0]]); s = lambda u, d: np.array(p) + e*u + o*d; box([s(a, 0), s(a, w), s(b, w), s(b, 0)], BATH - .5, LOW + .1); box([s(a - n*t, 0), s(a - n*t, w), s(a, w), s(a, 0)], BATH - .5, [BATH, BATH, LOW + .1, LOW + .1])
    Z = BATH; box([(-46., 8.6), (-41.4, -16.8), (-44.4, -18.3), (-48.9, 8.8)], Z - 3., Z); box([(-48.8, 9.), (-50.2, 9.8), (-64.8, 6.8), (-58.3, -16.8), (-53.2, -23.6), (-44.2, -18.4)], gr.PIT - 1., gr.PIT)
    wall([(-46., 9.35), (-50.2, 10.3), (-65.2, 7.2), (-58.7, -16.9), (-53.4, -24.2), (-41., -17.3)], .7, Z - 3.6, [L + .6, L + .4, Z + 1.1, Z + 1.1, Z + 1.6, L + .5]); [wall(P, .85, gr.PIT - .4, [gr.PIT + x - .15 for x in h]) for P, h in gr.RUINS]


def south():
    S, E = SOUTH, EASTG; k = S - 4.4; box([(.8, -21.2), (8.4, -44.8), (31.4, -40.3), (31.4, -22.)], k, S); box([(.8, -21.2), (12.2, -21.6), (12.2, -13.3), (9.5, -13.4)], k, S); box([(31.4, -40.3), (53.9, -28.1), (54.1, -24.2), (31.4, -24.2)], k, S); box([(12., -24.2), (54.1, -24.2), (54.6, -9.3), (36., 16.2), (12., -20.)], k, E)
    P = [(-11.9, -20.8), (.8, -21.2), (8.4, -44.8), (31.4, -40.3), (53.9, -28.1), (54.24, -19.45)]; wall(P, .8, [-10.1, -9.8, -8.8, -7.4, -5., -4.7], [-3., -1., .9, 2., 2.4, 2.4]); wall([(54.43, -15.55), (54.7, -9.3), (36., 16.2)], .8, [-4.8, -4.6, -1.6], [2.4, 2.6, 5.]); wall([(4.45, -18.35), (.75, -20.95)], .5, -6.9, S + .9)
    # the gate of Murad and the two walls that fall away behind it
    a = -.045; e = np.array([-sin(a), cos(a)]); c = np.array([54.35, -17.5]); n = np.array([cos(a), sin(a)]); block(c, e, 4.05, .35, 1.95, EAST - 3.2, EAST + 8.5)
    for s in (-1, 1): p, q = c - n*1.55 + e*s*2.025, c - n*1.55 + e*s*1.275; box([p, p - n*4.65, q - n*4.65, q], EAST - 3, [EAST + 8.25, EAST + 3.45, EAST + 3.45, EAST + 8.25])
    x, y = gr.MAUS; t = radians(23) + pi/8; box(poly(x, y, 2.48, 8, t), S - 3, S + 4.9); spire(x, y, 8, t, [(2.45, S + 4.85), (.3, S + 9.)]); box(poly(16.5, -33., 2.9, 8, pi/8), S - .5, S + 1.); wall(*gr.mosque_remains(), closed=True)
    K = [np.array(p, float) for p in gr.KEY]; e = (K[2] - K[1])/np.linalg.norm(K[2] - K[1]); n = np.array([e[1], -e[0]]); a = K[1] - n*.8 + e*.1; b = a + e*3.3; box([a, b, b - n*2.75, a - n*2.75], S + 3.6, S + 4.8)
    for p in (a, b - e*.6): box([p - n*2.1, p + e*.6 - n*2.1, p + e*.6 - n*2.75, p - n*2.75], S - .5, S + 3.7)


def hull(): upper(); houses(); low(); south()
