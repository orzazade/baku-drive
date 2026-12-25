"""The turbine of the old power station on its block of stone before the left hall, and the fenced yard for the cooling plant behind it."""
import numpy as np
import mason as m, bodies as b
from curtain import lay, unit
from lites import rect, rim, flat
import shape as S
from hall import STONE, ASH, TRIM, IRON, GREY, WHITE, RUST, sheet, boxes

BLACK, DECK, SHINE = [np.array(c) for c in ((.036, .038, .043), (.24, .155, .105), (.42, .43, .44))]


def lathe(at, axis, prof, mat='Iron', t=BLACK, n=36, a0=0., a1=2*np.pi):
    """A turned body: prof [(along, radius)] round an axis ('x', 'y' or 'z') through `at`. Each step of the profile keeps a sharp edge."""
    e, f, g = {'x': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'y': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'z': ((0, 0, 1), (1, 0, 0), (0, 1, 0))}[axis]; e, f, g = [np.array(q, float) for q in (e, f, g)]; a = np.linspace(a0, a1, n + 1); C = f[None]*np.cos(a)[:, None] + g[None]*np.sin(a)[:, None]; at = np.array(at, float)
    for (s, p), (u, q) in zip(prof[:-1], prof[1:]):
        w = np.array([u - s, q - p]); w = w/np.linalg.norm(w); V = np.concatenate([at + e*s + C*p, at + e*u + C*q]); N = np.tile(C*w[0] - e*w[1], (2, 1)); i = np.arange(n); F = np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])
        T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-7]; T = V[F]; bad = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])*N[F[:, 0]]).sum(1) < 0; F = np.where(bad[:, None], F[:, ::-1], F); used, new = np.unique(F, return_inverse=True)
        lay(mat, V[used], N[used], new.reshape(-1, 3), b.place(V[used], N[used], mat), np.broadcast_to(np.asarray(t, float), (len(used), 3)))


def bolts(at, axis, r, n, size=.05, out=.05):
    a = np.arange(n)/n*2*np.pi; c, s = r*np.cos(a), r*np.sin(a); o = np.zeros(n); P = np.array(at) + {'x': np.stack([o, c, s], 1), 'y': np.stack([s, o, c], 1)}[axis]; h = np.array([size/2]*3); h[0 if axis == 'x' else 1] = out; b.box(*[v for k in range(3) for v in (P[:, k] - h[k], P[:, k] + h[k])], 'Iron', BLACK*1.2)


def eyebolt(x, y, z):
    b.box(x - .035, x + .035, y - .035, y + .035, z - .1, z + .10, 'Iron', BLACK); a = np.arange(8)/8*2*np.pi; c, s = np.cos(a), np.sin(a); P = np.stack([x + .10*c, np.full(8, y), z + .19 + .10*s], 1); b.bars(P, np.roll(P, -1, 0), .05, .045, 'Iron', BLACK)


def block():
    x0, x1, y0, y1, z1 = S.BLOCK; n0, n1, nz, nx = -31.15, -26.90, 2.10, -13.9; t = STONE*(1.04, .95, .82)
    # walls: the north-east one is open where the condenser hangs
    with m.at(x0, 0, 3): sheet([(-y1, -.4), (-y0, -.4), (-y0, z1), (-n0, z1), (-n0, nz), (-n1, nz), (-n1, z1), (-y1, z1)], [], 0., t, .7, 'Rubble')
    d = rect(-13.62, -12.10, -.4, 2.22); d = d[:2] + [(-12.10, 2.05), (-12.27, 2.22), (-13.45, 2.22), (-13.62, 2.05)]
    with m.at(0, y0, 0): sheet(rect(x0, x1, -.4, z1), [d], 0., t, .7, 'Rubble'); rim(d, 0., .16, 'Trim', TRIM*.9); flat(d, .156, 'Frame', IRON*1.3); b.box(-13.5, -12.22, .11, .158, np.arange(1.72, 2.05, .07), np.arange(1.72, 2.05, .07) + .035, 'Frame', IRON*1.8); b.box(-12.95, -12.80, .10, .158, 1.0, 1.05, 'Frame', GREY); b.box(-13.18, -12.60, -.035, .02, 4.80, 5.34, 'Frame', IRON*1.6)
    with m.at(x1, 0, 1): sheet(rect(y0, y1, -.4, z1), [], 0., t, .7, 'Rubble')
    with m.at(0, y1, 2): sheet(rect(-x1, -x0, -.4, z1), [], 0., t, .7, 'Rubble')
    b.box(x0 - .02, x1 + .02, y0 - .02, y1 + .02, S.FOOT, -.38, 'Ashlar', ASH*.9)
    c = np.array([.44, .42, .38]); b.box([x0 + .003, x0 + .003, nx], [x1 - .003]*3, [y0 + .003, n1 + .003, n0], [n0 - .003, y1 - .003, n1], z1 - .02, z1, 'Trim', c, skip=(0,)); b.box(x0 + .003, nx, n0, n1, nz - .3, nz, 'Trim', c*.7, skip=(0,))
    b.quads([[(x0, n0, nz), (nx, n0, nz), (nx, n0, z1), (x0, n0, z1)], [(x0, n1, nz), (nx, n1, nz), (nx, n1, z1), (x0, n1, z1)], [(nx, n0, nz), (nx, n1, nz), (nx, n1, z1), (nx, n0, z1)]], [(0, 1, 0), (0, -1, 0), (-1, 0, 0)], 'Trim', c*.55)
    # deck: a frame of steel beams that reaches over the block, planks and plates on it
    a, e, f, g = -17.15, -9.35, -33.3, -15.85; b.box([a, e - .16, a + .16, a + .16], [a + .16, e, e - .16, e - .16], [f, f, f, g - .16], [g, g, f + .16, g], 6.15, 6.45, 'Iron', BLACK); Y = np.array([-31.4, -26.7, -24.2, -21.6, -19.0, -17.4]); b.box(a + .16, e - .16, Y - .07, Y + .07, 6.16, 6.38, 'Iron', BLACK)
    b.box([a + .17, -10.8], [-15.6, e - .17], [-26.6, -33.], [g - .2, g - .2], 6.38, 6.43, 'Pipe', DECK); b.box(-15.6, -10.8, -26.0, g - .2, 6.381, 6.42, 'Pipe', DECK*.8)
    for y in (-32.2, -25.2, -22., -18.2): b.bars([(x0 + .02, y, 5.35)], [(a + .15, y, 6.2)], .12, .12, 'Iron', BLACK); b.box(x0 - .05, x0 + .05, y - .1, y + .1, 5.2, 6.16, 'Iron', BLACK)


def turbine():
    x, z = -13.0, 7.50
    b.box(-15.0, -11.0, -33.0, -27.45, 6.40, 6.72, 'Iron', BLACK); b.box(-14.75, -11.25, -32.4, -27.6, 6.72, z - .06, 'Iron', BLACK); b.box(-15.05, -10.95, -32.0, -27.5, z - .06, z + .06, 'Iron', BLACK*1.1); Y = np.arange(-31.9, -27.55, .32); boxes([[-15.02], [-11.10]], [[-14.90], [-10.98]], Y - .04, Y + .04, z + .03, z + .125, 'Iron', BLACK*1.3)
    lathe((x, -32.75, z), 'y', [(-.02, 0.), (-.02, .20), (.0, .20), (.0, .50), (-.05, .50), (-.05, .56), (.0, .56), (.0, .78), (-.09, .78), (-.09, .88), (.04, .94), (.04, 1.14), (.24, 1.36), (.60, 1.48), (.95, 1.48), (1.30, 1.36), (1.52, 1.10)]); bolts((x, -32.72, z), 'y', 1.04, 20)       # front end
    lathe((x, 0, z), 'y', [(-31.6, 1.05), (-31.2, 1.12), (-30.9, 1.52), (-30.35, 1.80), (-29.8, 1.88), (-29.2, 1.80), (-28.7, 1.52), (-28.4, 1.20), (-27.4, 1.12), (-27.4, .72), (-26.7, .72)])                                                                                       # exhaust, bulging
    b.box(-14.15, -11.85, -31.0, -28.5, 8.6, 9.28, 'Iron', BLACK); b.box(-14.28, -11.72, -31.13, -28.37, 9.28, 9.36, 'Iron', BLACK*1.1); X = np.arange(-14.2, -11.7, .24); boxes(X - .03, X + .03, [[-31.10], [-28.46]], [[-31.04], [-28.40]], 9.36, 9.41, 'Iron', BLACK*1.4); [eyebolt(p, q, 9.44) for p in (-14.1, -11.9) for q in (-30.9, -28.6)]; [eyebolt(p, -32.0, 8.75) for p in (-13.75, -12.25)]
    for s in (-1, 1): b.bars([(x + s*1.2, -32.5, 6.95)], [(x + s*1.2, -28., 6.95)], .55, .5, 'Iron', BLACK); lathe((x + s*1.62, -30.0, 7.2), 'x', [(-.3, .46), (.25, .46), (.25, .52), (.33, .52), (.33, .0)] if s > 0 else [(-.33, 0.), (-.33, .52), (-.25, .52), (-.25, .46), (.3, .46)], n=20)
    b.box(-15.08, -14.7, -29.0, -28.0, 6.80, 7.32, 'Iron', BLACK*1.15); b.box(-14.05, -12.0, -34.75, -33.75, S.BLOCK[4], 6.55, 'Iron', BLACK*1.2); b.box(-14.2, -11.85, -34.9, -33.6, 6.55, 6.62, 'Iron', BLACK*1.2); X = np.arange(-14., -12., .3); b.box(X, X + .12, -34.7, -33.8, 6.62, 6.86, 'Iron', BLACK*1.2)
    # generator: round back, straight sides, a bell at the end
    g0, g1, r, zc = -26.75, -22.30, 1.62, 7.42; q = np.linspace(0, np.pi, 19); P = [(x + r*np.cos(a), zc + r*np.sin(a)) for a in q]; L = [(x + r, 6.40)] + P + [(x - r, 6.40)]
    G = np.array([[(p, y, h) for y in (g0, g1)] for p, h in P]); C = np.array([[(np.cos(a), 0, np.sin(a))]*2 for a in q]).reshape(-1, 3); V = G.reshape(-1, 3); i = np.arange(18)*2; lay('Iron', V, C, np.concatenate([np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)]), b.place(V, C, 'Iron'), np.broadcast_to(BLACK, V.shape))
    b.quads([[(x + s*r, g0, 6.40), (x + s*r, g1, 6.40), (x + s*r, g1, zc), (x + s*r, g0, zc)] for s in (-1, 1)], [(-1, 0, 0), (1, 0, 0)], 'Iron', BLACK)
    for y, s, in ((g0, 0), (g1, 2)):
        with m.at(0, y, s): flat([(p*(1 if s == 0 else -1), h) for p, h in L], 0., 'Iron', BLACK*.9)
    for y in (g0 + .02, -25.2, -23.8, g1 - .12): R = r + .05; O = [(x + R*np.cos(a), y, zc + R*np.sin(a)) for a in q]; O = [(x + R, y, 6.42)] + O + [(x - R, y, 6.42)]; b.bars([(p, y + .05, h) for p, _, h in O[:-1]], [(p, y + .05, h) for p, _, h in O[1:]], (.10 - .008*(np.arange(len(O) - 1) % 2))[:, None], .09, 'Iron', BLACK*1.1)
    lathe((x, g1, zc), 'y', [(-.05, 0.), (-.05, 1.35), (0., 1.35), (.28, 1.28), (.45, .95), (.50, .55), (.95, .50), (.95, 0.)]); lathe((x, g0, zc), 'y', [(-.30, 0.), (-.30, 1.05), (-.02, 1.3), (.05, 1.3), (.05, 0.)]); b.box([x - r - .12, x + r - .22], [x - r + .22, x + r + .12], g0 - .1, g1 + .1, 6.40, 6.56, 'Iron', BLACK)
    b.box(x - r - .015, x - r + .02, [-26.4, -23.0], [-26.05, -22.65], 6.72, 7.05, 'Frame', IRON*.5)


def condenser():
    y, z, r = -29.05, 3.72, 1.78; x = -17.30
    lathe((0, y, z), 'x', [(x + .02, 0.), (x + .02, r), (x + .22, r), (x + .22, r - .07), (-16.4, r - .07), (-16.4, r + .02), (-16.28, r + .02), (-16.28, r - .10), (-14.6, r - .22)], n=48); bolts((x + .03, y, z), 'x', r - .09, 40, .06, .05)
    b.box(x - .16, x + .03, y - .13, y + .13, z - r + .1, z + r - .1, 'Iron', BLACK*1.1)
    for s in (-1, 1):
        for k in (-.95, -.35, .35, .95): w = np.sqrt(max((r - .22)**2 - k*k, .1)); b.box(x - .10, x + .03, *sorted((y + s*.13, y + s*w)), z + k - .05, z + k + .05, 'Iron', BLACK)
        for k in (.55, 1.05): w = np.sqrt((r - .25)**2 - k*k); b.box(x - .07, x + .03, y + s*k - .04, y + s*k + .04, z - w, z + w, 'Iron', BLACK)
        b.box(x - .13, x + .03, *sorted((y + s*.32, y + s*.86)), z - 1.32, z - .98, 'Iron', BLACK*1.2); b.box(x - .28, x - .16, y + s*.95 - .06, y + s*.95 + .06, z - 1.35, z + 1.35, 'Iron', BLACK); b.box(x - .24, x + .02, y + s*.95 - .05, y + s*.95 + .05, [z - 1.2, z + .91], [z - 1.06, z + 1.05], 'Iron', BLACK)
    b.box(-17.05, -16.35, y - 1.0, y + .25, z + r - .35, z + r + .22, 'Iron', BLACK); b.box(-17.02, -16.38, y - .92, y + .17, z + r + .215, z + r + .26, 'Frame', IRON*.6); b.box(-16.9, -14.6, y - 1.35, y + 1.35, 4.6, 6.16, 'Iron', BLACK); b.box(-16.6, -14.7, y - .75, y + .75, 1.86, 2.5, 'Iron', BLACK)
    # the black steam pipe with its elbow
    q = np.linspace(0, np.pi/2, 6); u, w = -21.9, 4.0; P = np.array([(-17.35, u, 8.1), (-17.35, u, w + .5)] + [(-17.35, u - .5 + .5*np.cos(t), w + .5 - .5*np.sin(t)) for t in q[1:]] + [(-17.35, y + r - .2, w)]); n = len(P) - 1; k = (.27 - .008*(np.arange(n) % 2))[:, None]; b.bars(P[:-1], P[1:] + .02*unit(P[1:] - P[:-1]), k, k, 'Iron', BLACK*.8); b.box(-17.52, -17.18, u - .17, u + .17, 8.14, 8.19, 'Iron', BLACK); b.box([-17.48, -17.26], [-17.44, -17.22], u - .02, u + .02, 8.05, 8.15, 'Iron', BLACK)


def yard():
    """Low stone wall with a fence on it between the block and the halls; grey boxes and silver ducts of the cooling plant."""
    x0, x1, y0, y1, h = -14.90, S.IN, -11.20, S.FL, 2.95; t = ASH
    with m.at(0, y0, 0):
        v = rect(-2.62, -1.72, 1.50, 1.90); sheet(rect(x0, x1 - .3, -.4, h), [v], 0., t, .7, 'Ashlar'); rim(v, 0., .12, 'Trim', TRIM); flat(v, .116, 'Frame', IRON*.7); b.box(-2.62, -1.72, .05, .118, np.arange(1.55, 1.88, .09), np.arange(1.55, 1.88, .09) + .03, 'Frame', IRON*2)
    with m.at(x0, 0, 3): sheet(rect(-y1 - .3, -y0, -.4, h), [], 0., t, .7, 'Ashlar')
    b.box(x0 - .06, x1 - .3, y0 - .06, y0 + .45, h - .04, h + .07, 'Trim', TRIM); b.box(x0 - .06, x0 + .45, y0 + .45, y1 - .3, h - .04, h + .07, 'Trim', TRIM); b.box(x0 - .10, x1 - .3, y0 - .12, y1, S.FOOT, .36, 'Ashlar', ASH); b.box(x0 + .3, x1 - .2, y0 + .3, y1, 1.9, 2.0, 'Trim', TRIM*.45)
    z0, z1 = h + .07, 4.90; X = np.linspace(x0 + .1, x1 - .45, 9); Y = np.linspace(y0 + .1, y1 - .4, 4); f = GREY*1.1
    b.box(X - .03, X + .03, y0 + .07, y0 + .13, z0 - .02, z1, 'Frame', f); b.box(x0 + .07, x0 + .13, Y[1:] - .03, Y[1:] + .03, z0 - .02, z1, 'Frame', f)
    for z in (z0 + .04, .5*(z0 + z1), z1 - .06): b.box(X[0], X[-1], y0 + .075, y0 + .125, z, z + .05, 'Frame', f); b.box(x0 + .075, x0 + .125, Y[0], Y[-1], z + .003, z + .047, 'Frame', f)
    b.box(X[:-1] + .05, X[1:] - .05, y0 + .092, y0 + .108, z0 + .11, z1 - .08, 'Mesh', np.array([.62, .62, .62])); b.box(x0 + .092, x0 + .108, Y[:-1] + .05, Y[1:] - .05, z0 + .11, z1 - .08, 'Mesh', np.array([.62, .62, .62]))
    b.box([-13.6, -10.9, -8.2], [-11.4, -8.7, -6.4], -9.8, -7.0, 1.95, [4.5, 4.5, 4.1], 'Roof', WHITE*.72); b.box([-13.3, -10.6], [-11.7, -9.0], -9.5, -7.3, 4.48, 4.72, 'Frame', GREY*.5)
    b.box(-6.0, -2.2, -7.4, -6.2, 3.6, 4.6, 'Roof', SHINE); b.box(-2.45, -.95, -10.4, -8.4, 4.75, 5.72, 'Roof', SHINE); b.box(-2.45, -1.2, -6.6, -5.3, 4.6, 5.72, 'Roof', SHINE); b.box(-3.6, -2.3, -10.2, -9.0, 3.4, 5.1, 'Roof', SHINE*.9)


def build(): block(); turbine(); condenser(); yard()
