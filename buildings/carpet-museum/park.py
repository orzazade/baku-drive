"""What people built round the museum: the lawns that climb to its walls, kerbs, stone seats, benches, white tubs with clipped box, the palm bed, the round wall, the posters.
Places come from the solved photographs (README.md, "The ground"). The paving round it and the trees are in ground.json; the map lays them."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, strip

KERB, PALE, TERRAZZO, WOOD, IRON = (.150, .162, .178), (.66, .60, .49), (.70, .69, .66), (.150, .062, .030), (.030, .031, .034)
DOWN = -4.6          # so far down go all the feet


def land(x, y):
    """The paving round the museum: level at the entrance, falling to the sea and towards the end B. From the heights of eight photographers' eyes over the zero of the model, 1.6 m taken off."""
    x, y = np.asarray(x, float), np.asarray(y, float); near = np.interp(x, (30., 52.), (10., -2.)); return np.interp(x, (-92., -45., 0., 24., 72.), (0., -.42, -.5, -.95, -1.75))*np.clip((y - near)/28., 0, 1)


def skin(mat, P, uv, tone, face=(0, 0, 1.)):
    """A smooth closed net of points (rows, columns, 3)."""
    n, m = P.shape[:2]; i = np.arange(n*m).reshape(n, m); a, b, c, d = [q.ravel() for q in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])]; F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = P.reshape(-1, 3); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); f = np.broadcast_to(np.asarray(face, float), P.shape).reshape(-1, 3)
    if (g*f[F[:, 0]]).sum() < 0: F = F[:, ::-1]; g = -g
    F, g = F[np.linalg.norm(g, axis=1) > 1e-9], g[np.linalg.norm(g, axis=1) > 1e-9]; N = np.zeros_like(V); [np.add.at(N, F[:, k], g) for k in range(3)]; t = np.asarray(tone, float); cw.lay(mat, V, unit(N), F, np.asarray(uv, float).reshape(-1, 2), np.broadcast_to(t if t.ndim == 1 else t.reshape(-1, 3), (len(V), 3)))


# --- the two lawns before the building -----------------------------------------------------------------------------------------------------------------------
STAIR = lambda y: np.interp(y, (9., 24.), (2.31, -.45))          # the stair between them
LEFT = lambda y: np.interp(y, (8.9, 13.1, 19., 38.3), (-19.40, -19.40, -24.6, -25.4))
RIGHT = lambda y: np.interp(y, (2.7, 15., 28., 39.), (63.5, 65.6, 64.5, 63.7))


def west(x, y):
    """Height of the lawn before the terrace: it climbs to the sill of the long window."""
    g = land(x, y) + .10; t = np.clip((38.3 - y)/29.2, 0, 1); up = (1.40 - g)*(.25*t + .75*t*t*(3 - 2*t)); z = g + up*np.clip((x - LEFT(y))/7., 0, 1)**.8; w = np.clip((x - 5.)/6., 0, 1); return z*(1 - w) + w*np.maximum(np.minimum(STAIR(y) - .12, 1.55), g)


def east(x, y):
    """Height of the lawn before the pavilion and round the flap."""
    g = land(x, y) + .10; p = np.maximum(np.interp(y, (2.6, 9., 14., 18., 26., 39.), (2.58, 1.53, .76, .12, -.35, -1.3)), g); w = np.clip((59. - x)/20., 0, 1); w = w*w*(3 - 2*w); return g + (p - g)*w


def lawns():
    r = cw.rng
    for f, lo, hi, y0, y1, nx, ny in ((west, LEFT, lambda y: 11.30, 8.9, 38.3, 40, 32), (east, lambda y: 16.28, RIGHT, 2.5, 39., 52, 38)):
        y = np.linspace(y0, y1, ny); X = np.stack([np.linspace(float(lo(v)), float(hi(v)), nx) for v in y]); Y = np.repeat(y[:, None], nx, 1); Z = f(X, Y) + .012*(mason.SALT[(np.arange(nx*ny)*37) % 4096].reshape(ny, nx) - .5); t = np.array([.92, .95, .90])*(1 + .05*np.sin(X*.23 + 1.)*np.cos(Y*.31))[..., None]; skin('Lawn', np.stack([X, Y, Z], 2), np.stack([X, Y], 2)/3., t)
    kerb([(LEFT(v), v) for v in np.linspace(13.2, 38.3, 12)] + [(x, 38.3) for x in np.linspace(-20., 11.2, 9)] + [(11.2, v) for v in np.linspace(35., 24.2, 5)]); kerb([(16.4, v) for v in np.linspace(24.2, 36., 6)] + [(x, 39.) for x in np.linspace(16.4, 63.7, 14)] + [(RIGHT(v), v) for v in np.linspace(36., 2.6, 14)])


def kerb(line, wide=.20, high=.15, tone=KERB):
    """Dark stone along a line (x, y), out of the ground by `high`."""
    p = np.array(line, float); z = land(*p.T) + high; t = unit(np.gradient(p, axis=0)); n = np.stack([t[:, 1], -t[:, 0], 0*z], 1); up = np.tile([0, 0, 1.], (len(p), 1)); strip(np.column_stack([p, z]), n, up, ((-wide/2, wide/2), (-3.2, 0.)), mat='Stone', tone=tone)


# --- things that stand there -----------------------------------------------------------------------------------------------------------------------------------
def turned(mat, x, y, prof, tone, n=26):
    """A round body from a line (radius, height), top closed if the last radius is 0."""
    a = np.linspace(0, 2*np.pi, n + 1); q = np.array(prof, float); P = np.stack([x + q[:, :1]*np.cos(a), y + q[:, :1]*np.sin(a), np.repeat(q[:, 1:], n + 1, 1)], 2); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); f = np.stack([np.repeat(np.cos(a)[None], len(q), 0), np.repeat(np.sin(a)[None], len(q), 0), np.full((len(q), n + 1), .3)], 2)
    skin(mat, P, np.stack(np.broadcast_arrays(a[None]*.8/2.4, s[:, None]/2.4), 2), tone, f)


def leaves(x, y, z, r, flat=1., tone=(.42, .47, .34)):
    """A clipped ball of box: round, with a rough skin of leaves."""
    g = cw.rng; n, k = 30, 15; a = np.linspace(0, 2*np.pi, n + 1); e = np.linspace(-1.35, np.pi/2, k); d = 1 + .045*g.normal(size=(k, n + 1)); d[:, -1] = d[:, 0]; d[-1] = 1.; R = r*d; P = np.stack([x + R*np.cos(e)[:, None]*np.cos(a), y + R*np.cos(e)[:, None]*np.sin(a), z + flat*R*np.sin(e)[:, None]], 2); c = np.array(tone)*(.62 + .38*np.clip((np.sin(e)[:, None] + 1)/1.6, 0, 1) + .10*g.normal(size=(k, n + 1)))[..., None]; c[:, -1] = c[:, 0]
    skin('Lawn', P, np.stack(np.broadcast_arrays(a[None]*r*.5, e[:, None]*r*.5), 2), np.clip(c, 0, 1), P - np.array([x, y, z]))


def tub(x, y, ball=True):
    """A white terrazzo tub with a gold line round its waist."""
    z = float(land(x, y)); s = .69; turned('Stone', x, y, [(s*.72, DOWN), (s*.72, z + .05), (s*.76, z + .07), (s*.80, z + .13), (s*.93, z + .18), (s*.99, z + .27), (s, z + .385)], TERRAZZO); turned('Rib', x, y, [(s, z + .385), (s*.975, z + .39), (s*.975, z + .45), (s, z + .455)], (.60, .33, .06))
    turned('Stone', x, y, [(s, z + .455), (s*.995, z + .60), (s*.95, z + .70), (s*.88, z + .755), (s*.78, z + .77), (s*.70, z + .74), (s*.69, z + .66)], TERRAZZO); turned('Dark', x, y, [(s*.70, z + .665), (0., z + .675)], (.035, .024, .016))
    leaves(x, y, z + (1.13 if ball else .80), .52 if ball else .44, 1. if ball else .55)


def seats():
    """The row of cream stone blocks where the paving ends before the west lawn."""
    for y, l in ((24.6, 1.9), (21.1, 3.0), (17.1, 3.1), (13.3, 2.4)): z = float(land(-27.5, y)); tone = np.array(PALE)*(1 + .03*cw.rng.normal()); slab(-27.98, -27.02, y - l/2, y + l/2, z + .17, z + .47, 'Stone', tone); slab(-27.8, -27.2, y - l/2 + .35, y + l/2 - .35, DOWN, z + .18, 'Stone', KERB)


def slab(x0, x1, y0, y1, z0, z1, mat, tone):
    from roll import box
    box(x0, x1, y0, y1, z0, z1, mat, tone)


def bench(x, y, turn=0.):
    """Two brown planks on a dark leaning foot: a seat and a higher rest."""
    z = float(land(x, y)); u, v = np.array([np.cos(turn), np.sin(turn), 0]), np.array([-np.sin(turn), np.cos(turn), 0]); o = np.array([x, y, z]); up = np.array([0, 0, 1.]); strip([o - v*.02 + up*(DOWN - z), o - v*.02 + up*.0, o - v*.18 + up*.80], [u]*3, [v]*3, ((-.26, .26), (-.24, .24)), mat='Dark', tone=IRON)
    for d, h, w in ((.22, .43, .23), (-.30, .82, .16)):
        for i, a in enumerate((-1, 1)): m = o + v*(d + a*w*.52) + up*(h + .002*i); strip([m - u*1.22, m + u*1.22], [v]*2, [up]*2, ((-w*.48, w*.48), (-.035, .035)), mat='Stone', tone=np.array(WOOD)*(1 + .1*cw.rng.normal()))


def palms():
    """The bed on the lawn at the avenue: a clipped hedge round earth and flowers. The palms themselves are trees of the map."""
    x, y, turn = BED; r = cw.rng; a = np.linspace(0, 2*np.pi, 73); c, s = np.cos(turn), np.sin(turn); at = lambda k, w=0.: np.stack([x + (k*7.2 + w)*np.cos(a)*c - (k*4.6 + w)*np.sin(a)*s, y + (k*7.2 + w)*np.cos(a)*s + (k*4.6 + w)*np.sin(a)*c], 1); z = float(land(x, y)); rough = lambda: .035*np.concatenate([(q := r.normal(size=72)), q[:1]])
    P = np.stack([np.column_stack([at(1., w) + rough()[:, None]*.6, np.full(73, h) + (rough() if h > z + .1 else 0)]) for w, h in ((.05, DOWN), (.05, z), (.08, z + .35), (.05, z + .62), (-.12, z + .70), (-.42, z + .70), (-.58, z + .62), (-.60, z + .05))]); f = P - np.array([x, y, z]); f[..., 2] = .2; f[4:6] = (0, 0, 1.); f[6:, :, :2] *= -1
    k = np.array([.55, .6, .8, 1., 1.08, 1.08, .9, .5])[:, None, None]*np.array([.52, .56, .38]); skin('Lawn', P, np.stack(np.broadcast_arrays(np.linspace(0, 12, 73)[None], np.linspace(0, .7, 8)[:, None]), 2), np.clip(k*(1 + .06*r.normal(size=(8, 73, 1))), 0, 1), f)
    rim = at(1., -.55); V = np.concatenate([[[x, y, z + .30]], np.column_stack([rim[:-1], np.full(72, z + .12)])]); i = np.arange(72); cw.lay('Dark', V, np.tile([0, 0, 1.], (73, 1)), np.stack([0*i, i + 1, (i + 1) % 72 + 1], 1), np.zeros((73, 2)), (.040, .030, .020))
    for _ in range(300):          # flowers in patches of one colour
        t, k = r.uniform(0, 2*np.pi), np.sqrt(r.uniform(.30, .80)); u, v = k*7.0*np.cos(t), k*4.4*np.sin(t); px, py = x + u*c - v*s, y + u*s + v*c; q = [(.60, .05, .10), (.75, .70, .60), (.78, .50, .05), (.62, .16, .30)][int((t*1.3 + k*4) % 4)]; h = z + .30 - .16*k + r.uniform(.12, .30); w = r.uniform(.10, .20); T = np.array([(px, py, h + w*.5), (px + w, py, h), (px, py + w, h), (px - w, py, h), (px, py - w, h), (px, py, h - .30)]); F = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]); cw.lay('Dark', T, unit(T - np.array([px, py, h - .06])), F, np.zeros((6, 2)), np.stack([np.array(q)]*5 + [np.array([.03, .06, .015])]))


BED, ROUND = (-88.5, 21.5, -.62), (53.4, 33.2)
TUBS = [(-122.4, 43.9, 1), (-122.0, 40.2, 1), (67.0, 38.9, 0), (64.9, 40.2, 0)]
BENCHES = [(21., 39.7, np.pi), (6.2, 39.0, np.pi), (37., 39.7, np.pi), (-13., 39.0, np.pi)]


def around():
    """The low round wall on the east lawn; a plane tree of the map stands in it."""
    x, y = ROUND; z = float(east(np.array(x), np.array(y))); turned('Stone', x, y, [(2.62, DOWN), (2.62, z + .47), (2.72, z + .48), (2.72, z + .58), (2.30, z + .58), (2.30, z + .15)], PALE, 48); turned('Lawn', x, y, [(2.31, z + .28), (0., z + .33)], (.80, .84, .72), 48)
    for i in range(64):          # the row of small holes in it
        a = i*2*np.pi/64; d = np.array([np.cos(a), np.sin(a), 0]); e = np.array([-d[1], d[0], 0])
        for h in (.14, .30): c = np.array([x, y, z + h]) + d*2.623; q = np.array([c - e*.055 - [0, 0, .045], c + e*.055 - [0, 0, .045], c + e*.055 + [0, 0, .045], c - e*.055 + [0, 0, .045]]); cw.lay('Dark', q, np.tile(d, (4, 1)), mason.quads(1), np.zeros((4, 2)), (.10, .075, .05))
    slab(x + 2.45, x + 3.35, y - .45, y + .45, DOWN, z + .56, 'Stone', PALE)


def picture(p, q, z0, z1, cell, out, frame=True):
    """A flat picture on a wall from p to q (x, y), outside to the right of the way. cell: its place in the poster picture, pixels from the lower left corner."""
    p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); d = (q - p)/l; n = np.array([d[1], -d[0], 0.]); P = np.array([(*(p + n[:2]*out), z0), (*(q + n[:2]*out), z0), (*(q + n[:2]*out), z1), (*(p + n[:2]*out), z1)]); u0, v0, u1, v1 = np.array(cell, float)/1024; cw.lay('Poster', P, [n]*4, mason.quads(1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (1., 1., 1.))
    if frame: t = np.array([d[0], d[1], 0.]); up = np.array([0, 0, 1.]); [strip([a, b], [e]*2, [n]*2, ((-.03, .03), (-out - .01, .02)), tone=(.30, .31, .31)) for a, b, e in ((P[0] - t*.03, P[1] + t*.03, up), (P[3] - t*.03, P[2] + t*.03, up), (P[0] + up*.03, P[3] - up*.03, t), (P[1] + up*.03, P[2] - up*.03, t))]


def posters():
    x = -58.2; [picture((x, a), (x, b), .12, 2.70, c, .035) for a, b, c in ((3.5, -1.65, (2, 514, 510, 1022)), (-2.75, -5.15, (516, 514, 756, 1022)), (-6.4, -11.1, (2, 202, 508, 510)), (-11.55, -15.75, (516, 202, 1022, 510)))]
    a, b = np.array([-39.07, 11.45]), np.array([-59.0, 12.25]); d = unit(b - a); picture(a + d*9.7, a + d*13.6, 1.10, 2.25, (764, 851, 1020, 927), .02, False)          # the name beside the door
    picture((10.2, 8.12), (5.93, 8.12), 2.05, 4.62, (762, 514, 1022, 766), .05, False)


def build(): lawns(); seats(); [tub(*t) for t in TUBS]; [bench(*b) for b in BENCHES]; palms(); around(); posters()


def hull(push, prism, solid):
    """For cars: the lawns as slopes, tubs, seats, the bed and the round wall."""
    for f, lo, hi, Y in ((west, LEFT, lambda y: 11.3, np.array([8.9, 13., 18., 23., 28., 33., 38.3])), (east, lambda y: 16.3, RIGHT, np.array([2.5, 7., 12., 17., 22., 28., 34., 39.]))):
        n = 9; X = np.stack([np.linspace(float(lo(v)), float(hi(v)), n) for v in Y]); Yy = np.repeat(Y[:, None], n, 1); top = np.stack([X, Yy, f(X, Yy)], 2).reshape(-1, 3); low = top*[1, 1, 0] + [0, 0, DOWN]; m = len(Y); i = np.arange(m*n).reshape(m, n); a, b, c, d = [q.ravel() for q in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])]; T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        ring = np.concatenate([i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]); nx = np.roll(ring, -1); k = m*n; push(np.concatenate([top, low]), np.concatenate([T, T[:, ::-1] + k, np.stack([ring, ring + k, nx + k], 1), np.stack([ring, nx + k, nx], 1)]))
    rnd = lambda x, y, r, n=8: [(x + r*np.cos(t), y + r*np.sin(t)) for t in np.linspace(0, 2*np.pi, n + 1)[:-1]]
    for x, y, _ in TUBS: solid(rnd(x, y, .7), DOWN, float(land(x, y)) + 1.2)
    solid([(-27.98, 12.1), (-27.02, 12.1), (-27.02, 25.55), (-27.98, 25.55)], DOWN, float(land(-27.5, 19.)) + .47); x, y, t = BED; solid([(x + 7.2*np.cos(a)*np.cos(t) - 4.6*np.sin(a)*np.sin(t), y + 7.2*np.cos(a)*np.sin(t) + 4.6*np.sin(a)*np.cos(t)) for a in np.linspace(0, 2*np.pi, 17)[:-1]], DOWN, .7); x, y = ROUND; solid(rnd(x, y, 2.7, 12), DOWN, float(east(np.array(x), np.array(y))) + .58)
