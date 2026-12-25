"""The ground floor, set back under the walls: shop windows, grey plates with groups of dark upright fins, two entrances on the avenue with revolving doors and glass canopies; the soffit; the paving round the house.
Also `hull`, the plain bodies cars bump into."""
import numpy as np
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
import mason, shape as S
import curtain as cw, lattice as lt
from way import Way, boxes, band, wall
from walls import NAVY, BLACK, GREY, LIGHT, GLASSY, RED_HIGH, RED_LOW, face, free

PLATE, POST, STONE, PAVE, KERB = (.190, .195, .225), (.36, .44, .44), (.20, .19, .18), (.40, .385, .365), (.60, .60, .58); APRON, TOPS = .12, 6.1
r = np.random.default_rng(12); D = S.RECESS
def back(way, d): return Way(way.at(way.s, 0., -d)[:, :2])



def recessed():
    lines = [(np.delete(S.line(S.FRONT, 0, S.FRONT.long, 90), (1, 2, 3), 0), D['front']), (np.array([S.NW, S.SW]), D['west']), (np.array([S.SW, S.SE]), D['south']), (np.array([S.SE, S.KINK, S.NE]), D['east'])]; p = np.concatenate([l[:-1] for l, _ in lines]); d = np.concatenate([np.full(len(l) - 1, x) for l, x in lines]); q = cw.inset(p, d); n = np.cumsum([0] + [len(l) - 1 for l, _ in lines]); q = np.concatenate([q, q[:1]]); return [Way(q[a:b + 1]) for a, b in zip(n[:-1], n[1:])], q[:-1]


def shop(w, a, b):
    """One wide shop window between light posts, a dark panel over it."""
    n = max(2, round((b - a - .7)/1.95)); A = np.linspace(a + .36, b - .36, n + 1); Z = [.42, 3.56, 5.24]; lt.panes(face(w, -.05), A, Z[:-1], Z[1:], kind='bare', tone=np.array(GLASSY)*r.uniform(.90, 1.25), tilt=.0012, bow=.0022, even=.07); boxes(w, A[1:-1] - .03, A[1:-1] + .03, .42, 5.24, -.15, .03, 'Frame', BLACK)
    [boxes(w, A[:-1], A[1:], x, y, -.15, .045, 'Frame', BLACK) for x, y in ((3.53, 3.59), (.36, .46), (5.20, 5.28))]; boxes(w, [a, b - .36], [a + .36, b], .1, 5.28, -.15, .10, 'Frame', POST, .03); boxes(w, a + .012, b - .012, .02, .40, -.15, .12, 'Stone', (.085, .085, .09)); k = w.cut(a, b, 2.4); boxes(w, k[:-1], k[1:], 5.28, TOPS, -.12, .02, 'Plate', NAVY, .05, gap=.006)


def dark(w, a, b, fins=True, e=0.):
    """Grey plates with groups of dark upright fins in front."""
    k = w.cut(a, b, 1.5); boxes(w, k[:-1], k[1:], .02, 5.6 - e, -.12, 0., 'Plate', PLATE, .05, gap=.006); boxes(w, k[:-1], k[1:], 5.6 - e, TOPS - e, -.12, .02, 'Plate', NAVY, .05, gap=.006); x = a + .3
    while fins and x < b - 1.2:
        n = int(r.integers(2, 6)); u = x + np.arange(n)*.36; u = u[u < b - .2]; boxes(w, u, u + .13, .02, TOPS, .0, .42, 'Frame', NAVY); x += n*.36 + r.choice([1.1, 1.7, 2.6])


def entrance(w, a, b, u0, u1):
    """A deep porch: stone cheeks, a glass wall at its back and a revolving door in the middle. w: the set-back line, a to b on it; u0 to u1: the canopy on the front line."""
    deep, high = 3.2, 5.5; boxes(w, [a - .7, b], [a, b + .7], .02, TOPS, -deep - .3, .22, 'Stone', (.115, .11, .105), size=3.4); boxes(w, a, b, high, TOPS, -deep - .3, .10, 'Plate', NAVY); boxes(w, a, b, S.FOOT, APRON + .02, -deep - .4, .2, 'Stone', STONE)
    m = (a + b)/2; A = np.array([a, a + (b - a)*.17, m - 1.75, m, m + 1.75, b - (b - a)*.17, b]); Z = [APRON, 2.55, high]; lt.panes(face(w, -deep), A, Z[:-1], Z[1:], kind='bare', tone=(.50, .52, .50), even=.06); wall(w, a, b, 0., high, -deep - .2); q = np.array([A[1] + .3, A[4] + .3]); boxes(w, q, q + .5, .9, 4.6, -deep + .02, -deep + .06, 'Plate', (.95, .62, .28)); boxes(w, A - .05, A + .05, APRON, high, -deep - .1, -deep + .08, 'Frame', BLACK); boxes(w, a, b, [2.5, high - .12], [2.62, high], -deep - .1, -deep + .10, 'Frame', BLACK)
    c, o = w.at(m, 0., -deep + 1.25), w.at(m, 0., 1.) - w.at(m, 0.); t = np.linspace(0, 2*np.pi, 25)[:-1]; ring = lambda R: np.stack([c[0] + R*np.cos(t), c[1] + R*np.sin(t)], 1)
    q = ring(1.85); cw.slab(q, 2.55, 3.55, 'Frame', (.10, .10, .105)); cw.slab(ring(1.80), APRON, APRON + .06, 'Frame', (.3, .3, .3)); d = Way(np.concatenate([ring(1.74), ring(1.74)[:1]])); lt.panes(face(d), d.s[:], [APRON + .06], [2.55], kind='bare', tone=(.70, .74, .74), even=.06); boxes(d, d.s[:-1:3] - .0 + .02, d.s[:-1:3] + .10, APRON + .06, 2.55, -.02, .06, 'Frame', BLACK)
    f = S.FRONT; z = 6.62; x = np.linspace(u0, u1, 7); boxes(f, x[:-1] + .01, x[1:] - .01, z, z + .07, .10, 2.85, 'Glass', (.55, .62, .62), size=1e9); boxes(f, u0 - .05, u1 + .05, z - .12, z + .20, 2.85, 3.00, 'Frame', LIGHT); boxes(f, x - .05, x + .05, z - .22, z - .005, .05, 2.84, 'Frame', LIGHT); boxes(f, u0, u1, z - .20, z - .02, [1.4], [1.5], 'Frame', LIGHT)
    y = np.linspace(u0 + .6, u1 - .6, 6); P, Q = f.at(y, z + .08, 2.5), f.at(y, 10.6, .36); import slats; e = np.tile([1., 0, 0], (6, 1)); slats.beams(P, Q, e, cw.unit(np.cross(cw.unit(Q - P), e)), (-.022, .022), (-.022, .022), 'Frame', (.5, .5, .5))


def ground():
    W, plan = recessed(); f, we, so, ea = W
    k = f.long/S.FRONT.long; red = [(RED_LOW[0] + .4, RED_LOW[1] - .4, 10.6, 20.0), (RED_HIGH[0] - .4, RED_HIGH[1] - 1.2, 147.0, 156.0)]
    for a, b, c, d in red: entrance(f, a*k, b*k, c, d)
    [wall(w, 0, w.long, S.FOOT, TOPS + .1, -.16, 'Stone', (.10, .10, .10)) for w in W[1:]]; [wall(f, a, b, S.FOOT, TOPS + .1, -.16, 'Stone', (.10, .10, .10)) for a, b in free(0., f.long, [(a*k, b*k) for a, b, _, _ in red])]
    shops = [(2.2, 9.6), (21.2, 31.2), (45., 55.4), (56.2, 66.4), (67.2, 77.6), (84.6, 93.6), (94.4, 102.6), (103.6, 110.9), (111.7, 119.), (161., 169.4), (170.2, 177.4), (178.2, 185.), (193., 201.6), (202.4, 210.2), (222., 231.), (231.8, 239.)]
    for a, b in shops: shop(f, a*k, b*k)
    for a, b in free(0., f.long, [(a*k, b*k) for a, b in shops] + [(a*k - .7, b*k + .7) for a, b, _, _ in red]): dark(f, a, b, b - a > 2.4)
    L = we.long; shop(we, 6., 15.); shop(we, 16., 25.); [dark(we, a, b, b - a > 2.4, .008) for a, b in free(0, L, [(6., 15.), (16., 25.)])]
    L = ea.long; x = [(L - 14., L - 4.8), (L - 24., L - 14.8), (L - 34., L - 24.8), (12., 21.), (1.4, 11.2)]; [shop(ea, a, b) for a, b in x]; [dark(ea, a, b, b - a > 2.4, .008) for a, b in free(0, L, x)]
    P = [(78. - 2., 105. - 2.), (197. - 2., 222. - 2.)]; x = [(3. + i*10.4, 12.6 + i*10.4) for i in range(7)] + [(106. + i*10.4, 115.6 + i*10.4) for i in range(8)] + [(222.4, 230.)]; [shop(so, a, b) for a, b in x]; [dark(so, a, b, b - a > 2.4) for a, b in free(0, so.long, x + P)]
    for a, b, _ in ((78., 105., 0), (197., 222., 0)): boxes(S.SOUTH, a + .02, b - .02, S.FOOT, S.SOFFIT - .1, -2.3, -.15, 'Stone', (.10, .10, .10))
    # the soffit, and the paving under and round it
    out = S.outline(); cw.top(cw.inset(out, .30), S.SOFFIT - .10, 'Plate', (.17, .175, .185), up=False); apron(plan)


def apron(plan):
    """Grey slabs from the walls out to three metres past the house, with a low light kerb."""
    q = cw.inset(S.outline(), -3.)
    for tri in tessellate_polygon([[Vector((*p, 0)) for p in q], [Vector((*p, 0)) for p in cw.inset(plan, .1)[::-1]]]):
        A = np.concatenate([q, cw.inset(plan, .1)[::-1]])[list(tri)]
        if abs(S.area(A)) > 1e-4: A = A if S.area(A) > 0 else A[::-1]; cw.lay('Pave', np.column_stack([A, np.full(3, APRON)]), np.tile([0, 0, 1.], (3, 1)), [[0, 1, 2]], A/2.4, PAVE)
    w = Way(np.concatenate([q, q[:1]])); band(w, 0, w.long, S.FOOT, APRON + .03, -.02, .28, 'Stone', KERB, 1.6, .03, .004); wall(w, 0, w.long, S.FOOT, APRON - .02, .02, 'Dark')


def hull():
    """Low part, high part, roof house, glass tower, portals, canopies: plain prisms."""
    import roof; mason.hull.clear(); thin = lambda w, a, b, n: S.line(w, a, b, n)
    def prisms(p, z0, z1):
        for t in tessellate_polygon([[Vector((*v, 0)) for v in p]]):
            q = np.asarray(p)[list(t)]
            if abs(S.area(q)) > .3: mason.hull_prism([tuple(v) for v in (q if S.area(q) > 0 else q[::-1])], z0, z1)
    c = thin(S.CURVE, 0, S.CURVE.long, 12); f0, f1 = thin(S.FRONT, 0, S.STEP, 7), thin(S.FRONT, S.STEP, S.FRONT.long, 8); high = np.concatenate([f1, [S.SW], c[:-1]]); low = np.concatenate([f0[:-1], c[::-1], [S.SE, S.KINK]]); _, plan = recessed(); prisms(np.concatenate([plan[:89:11], plan[89:]]), S.FOOT, S.SOFFIT - .1); prisms(high, S.SOFFIT - .1, S.CAP); prisms(low, S.SOFFIT - .1, S.BOXCAP)
    p = roof.plan(2.); prisms(p[::4], S.DECK, S.PENT); t = S.tower(9); n = len(t); V = np.concatenate([np.column_stack([t, np.full(n, S.DECK)]), np.column_stack([t, S.top(t)])]); F = [(0, j + 1, j) for j in range(1, n - 1)] + [(n, n + j, n + j + 1) for j in range(1, n - 1)] + [x for j in range(n) for k in [(j + 1) % n] for x in ((j, k, n + k), (j, n + k, n + j))]; mason.hull.append((V, np.array(F)))
    for a, b, h, out in ((78., 105., 17., 6.), (197., 222., 16., 4.5)):
        for x, y, z in ((a, a + 1.5, S.FOOT), (b - 1.5, b, S.FOOT), (a + 1.5, b - 1.5, h - 1.5)): mason.hull_prism([tuple(v) for v in (S.SOUTH.at(q, 0., d)[:2] for q, d in ((x, 0.), (x, out), (y, out), (y, 0.)))], z, h)
    for a, b in ((10.6, 20.), (147., 156.)): mason.hull_prism([tuple(v) for v in (S.FRONT.at(q, 0., d)[:2] for q, d in ((a, 0.), (a, 3.), (b, 3.), (b, 0.)))], 6.4, 7.)


def build(): ground()
