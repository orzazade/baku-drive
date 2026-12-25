"""The garden on the roof of the shops, after one photograph from above (README): paths, lawns, hedges in stone edges, a chess board, four small houses over stairs and machines, a pergola. x, y of the model."""
import numpy as np
import curtain as cw
from curtain import lay, unit
from mason import quads
from frame import Frame, poly_slab, round_post
from flats import grey, rail, WHITE, LIGHT, SLATE, WOOD, ALU, LINE, BLACK, LOUVRE, STEEL, LAMP
from shops import P
LAWN, LEAF, TRAV, BLUE, PATH, PLANK = (.060, .100, .022), (.030, .052, .016), (.44, .35, .235), (.115, .130, .155), (.46, .45, .43), (.24, .115, .060)


def blobs(c, r, tone=LEAF, rng=None, flat=1., mat='Green'):
    """Bushes: round bodies with uneven skin. c (n, 3) the feet, r (n,) or (n, 3) radii."""
    rng = rng or cw.rng; c = np.atleast_2d(np.asarray(c, float)); n = len(c); r = np.asarray(r, float); r = np.broadcast_to(r[:, None] if r.ndim == 1 else r, (n, 3)); m, k = 9, 6; t = np.linspace(0, 2*np.pi, m, endpoint=False); s = np.linspace(-.42*np.pi, .5*np.pi, k)
    for i in range(n):
        j = 1 + rng.normal(0, .10, (k, m)); j[-1] = j[-1].mean(); j[0] = j[0]*.9; d = np.stack([np.cos(s)[:, None]*np.cos(t), np.cos(s)[:, None]*np.sin(t), np.repeat(np.sin(s)[:, None], m, 1)], -1); p = c[i] + [0, 0, r[i, 2]*.85] + d*r[i]*j[..., None]
        V = np.concatenate([p, p[:, :1]], 1).reshape(-1, 3); N = unit(np.concatenate([d, d[:, :1]], 1).reshape(-1, 3)/r[i]); I = np.arange(k*(m + 1)).reshape(k, m + 1); a, b, e, f = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel(); F = np.concatenate([np.stack([a, b, e], 1), np.stack([a, e, f], 1)[:-m]]); C = np.tile(np.asarray(tone)*rng.uniform(.75, 1.3), (len(V), 1))*(0.62 + .5*np.clip(N[:, 2:], -1, 1))*(1 + rng.normal(0, .10, (len(V), 1))); lay(mat, V, N, F, V[:, :2]*.7, np.clip(C, .004, 1))


def hedge(f, x0, x1, y0, y1, high, r, z=P + .5):
    """Clipped green with a restless top."""
    f.box(x0, x1, y0, y1, P, z + high*.72, 'Green', np.array(LEAF)*.8); a, b = np.meshgrid(np.arange(x0 + .2, x1 - .1, .42), np.arange(y0 + .2, y1 - .1, .42)); a, b = a.ravel() + r.normal(0, .05, a.size), b.ravel() + r.normal(0, .05, b.size); blobs(np.stack([a, b, np.full(a.size, z + high*.45)], 1), np.stack([r.uniform(.24, .32, a.size), r.uniform(.24, .32, a.size), r.uniform(.17, .26, a.size)], 1), rng=r)


def bed(f, x0, x1, y0, y1, r, high=.55, green=True):
    """A bed with a stone edge, 45 cm high."""
    f.box([x0, x0, x0, x1 - .28], [x1, x1, x0 + .28, x1], [y0, y1 - .28, y0 + .28, y0 + .28], [y0 + .28, y1, y1 - .28, y1 - .28], P, P + .46, 'Tile', TRAV, .03)
    if green: hedge(f, x0 + .28, x1 - .28, y0 + .28, y1 - .28, high, r, P + .40)


def house(f, x0, x1, y0, y1, high, r, grilles=()):
    f.box(x0 + .15, x1 - .15, y0 + .15, y1 - .15, P, P + high - .5, 'Tile', LIGHT); f.box(x0, x1, y0, y1, P + high - .52, P + high, 'Tile', SLATE); f.box(x0 + .45, x1 - .45, y0 + .45, y1 - .45, P + high - .02, P + high + .015, 'Tile', PATH)
    for a0, a1, at, axis, s in grilles:
        g = Frame((0, 0), (1, 0), (0, s)) if axis == 'x' else Frame((0, 0), (0, 1), (s, 0)); d = s*at; z = np.arange(P + .35, P + high - .75, .14); g.box(a0, a1, d - .02, d + .015, P + .25, P + high - .65, 'Dark', BLACK); g.box(a0, a1, d + .01, d + .05, z, z + .05, 'Frame', LOUVRE)


def bench(f, x, y, along, r):
    u, v = ((1, 0), (0, 1)) if along == 'x' else ((0, 1), (1, 0)); g = f.sub((x, y), u, v); g.box(-.85, .85, [-.24, -.07, .10], [-.10, .07, .24], P + .42, P + .47, 'Wood', PLANK); g.box(-.85, .85, .27, .31, [P + .60, P + .75], [P + .71, P + .86], 'Wood', PLANK); g.box([-.72, .66], [-.66, .72], -.24, .27, P, P + .42, 'Frame', (.08, .08, .085)); g.box([-.72, .66], [-.66, .72], .22, .27, P + .42, P + .86, 'Frame', (.08, .08, .085))


def lamp(f, x, y): round_post(f, x, y, [(.055, P), (.05, P + .78), (.0, P + .79)], 8, 'Frame', (.42, .42, .42)); f.box([x - .16, x + .01], [x - .01, x + .16], y - .07, y + .07, [P + .74]*2, [P + .92]*2, 'Frame', (.55, .55, .54))


def duct(f, x0, x1, y0, y1, z): f.box(x0, x1, y0, y1, P + .35, P + z, 'Metal', (.42, .43, .44)); k = np.arange(min(x0, x1) + .6, max(x0, x1) - .2, 1.2); f.box(k, k + .06, y0 - .04, y1 + .04, P + .31, P + z + .04, 'Metal', (.50, .50, .50)) if len(k) else None; f.box([x0 + .15, x1 - .27], [x0 + .27, x1 - .15], y0 + .1, y1 - .1, P, P + .36, 'Frame', LINE)


def build(line, towers=(-27.27, 27.27)):
    r = np.random.default_rng(8); f = Frame((0, 0), (1, 0), (0, 1)); from shops import offset
    # lawn everywhere, over it the pale paths round the towers and the blue paving between them
    poly_slab(f, offset(line, -.85), P - .05, P + .05, 'Green', LAWN)
    for c in towers: poly_slab(f, [(c - 13.6, -25.6), (c + 13.6, -25.6), (c + 14.2, -24.6), (c + 14.2, 22.6), (c + 13.4, 23.6), (c - 13.4, 23.6), (c - 14.2, 22.6), (c - 14.2, -24.6)], P - .02, P + .075, 'Tile', PATH)
    f.box(-14.6, 12.9, -30.4, 10.1, P, P + .10, 'Tile', BLUE); f.box([-16.6, 12.8], [-14.5, 16.4], 2.2, 7.3, P, P + .115, 'Tile', BLUE); n = 26; x, y = r.uniform(-14, 12, n), r.choice([5., 8., 3.4, -13, -1.6], n) + r.normal(0, .8, n); s = r.uniform(.5, 1.1, (2, n)); f.box(x, x + s[0], y, y + s[1], P + .09, P + .103 + .0012*np.arange(n), 'Tile', (.085, .105, .105))
    f.box([-14.9, 12.7], [-14.6, 13.0], [-30.4]*2, [2.2]*2, P, P + .48, 'Tile', TRAV); f.box([-14.9, 12.7], [-14.6, 13.0], [7.3]*2, [10.1]*2, P, P + .48, 'Tile', TRAV)
    # the pale deck on the back with two houses and its fence
    f.box(-9.2, 8.9, 10.1, 25.0, P, P + .11, 'Tile', (.42, .40, .36)); house(f, -9.7, -3.2, 13.7, 19.8, 2.9, r, ((-8.8, -4.2, -13.86, 'x', -1),)); house(f, 2.9, 10.0, 10.5, 19.8, 2.9, r, ((3.8, 9.0, 19.67, 'x', 1),)); duct(f, -.4, 2.9, 14.4, 16.6, 1.5); q = np.arange(P + .25, P + 1.7, .17)
    a, b = -9.35, 9.05; f.box([a - .03, b - .03], [a + .03, b + .03], [10.1]*2, [25.]*2, *np.array([[P + z]*2 for z in (1.66, 1.72)]), 'Frame', LOUVRE); [f.box(x - .012, x + .012, 10.1, 25., q, q + .11, 'Frame', LOUVRE) for x in (a, b)]; y = np.arange(10.2, 25.1, 2.1); [f.box(x - .035, x + .035, y - .035, y + .035, P, P + 1.70, 'Frame', LOUVRE) for x in (a, b)]
    # beds and hedges
    bed(f, -11.9, 9.9, .45, 2.1, r, .6); bed(f, -11.9, -9.9, -2.1, .4, r, .6); bed(f, -12.3, -11.1, -9.5, -3.9, r, .35); bed(f, -12.3, -7.2, -12.4, -9.45, r, .6); bed(f, 8.5, 9.7, -13.1, -2.2, r, .55); bed(f, 1.1, 8.45, -13.1, -11.3, r, .6); bed(f, -7.1, 1.05, -13.1, -12.0, r, .3); bed(f, -12.6, 9.2, -22.3, -21.2, r, .7); bed(f, -14.5, -10.9, -26.6, -24.8, r, .8)
    # the chess board, with its pieces
    x0, y0, w = 1.7, -10.1, .62; i, j = [a.ravel() for a in np.meshgrid(range(8), range(8))]; dark = (i + j) % 2 == 0; f.box(x0 - .02, x0 + 8*w + .02, y0 - .02, y0 + 8*w + .02, P + .05, P + .112, 'Tile', (.60, .60, .58)); f.box(x0 + i[dark]*w, x0 + (i[dark] + 1)*w, y0 + j[dark]*w, y0 + (j[dark] + 1)*w, P + .10, P + .122, 'Frame', (.02, .02, .021))
    for k in range(8):
        for col, tone in ((0, (.03, .03, .032)), (1, (.03, .03, .032)), (6, (.62, .62, .60)), (7, (.62, .62, .60))):
            if r.random() < .15: continue
            h = .45 if col in (1, 6) else r.uniform(.6, .9); round_post(f, x0 + (col + .5)*w, y0 + (k + .5)*w, [(.17, P + .11), (.17, P + .17), (.10, P + .24), (.07, P + .1 + h*.7), (.11, P + .1 + h*.78), (.09, P + .1 + h*.95), (0., P + .1 + h)], 10, 'Frame', tone)
    # two houses on the street side with an open stairwell between them
    house(f, -11.4, -4.2, -20.4, -14.4, 3.1, r, ((-10., -5.5, -14.54, 'x', 1),)); house(f, 2.2, 9.3, -21.1, -15.2, 3.1, r, ((3.2, 8.2, -15.34, 'x', 1), (-20.3, -16., 2.34, 'y', -1))); f.box(-4.3, 2.3, -20.4, -15., P, P + .13, 'Dark', BLACK); f.box(-4.2, 2.3, [-20.4, -15.2], [-20.2, -15.], P, P + 1.05, 'Tile', LIGHT); f.box(1.9, 2.32, -20.2, -15.2, P, P + 1.9, 'Wood', PLANK)
    # the pergola: posts of steel, brown slats, a lattice along one side
    a0, a1, b0, b1, z = -10.8, 8.9, -27.6, -22.9, P + 2.75; X = np.linspace(a0 + .1, a1 - .1, 7); f.box(X - .07, X + .07, b0 + .05, b0 + .19, P, z, 'Frame', (.30, .31, .32)); f.box(X - .07, X + .07, b1 - .19, b1 - .05, P, z, 'Frame', (.30, .31, .32)); f.box(X - .06, X + .06, b0, b1, z - .02, z + .16, 'Frame', (.10, .10, .105)); s = np.arange(b0 + .05, b1 - .05, .155); f.box(a0, a1, s, s + .085, z + .15, z + .20, 'Wood', PLANK, .08); s = np.arange(z - .75, z - .05, .13); f.box(a0, a1, b1 - .05, b1 - .01, s, s + .07, 'Wood', PLANK, .08); f.box(a0, a1, b0 + .01, b0 + .05, s, s + .07, 'Wood', PLANK, .08)
    # machines on wood towards the street, behind a dark fence
    f.box(-14.6, 11.4, -33.6, -28.4, P, P + .125, 'Wood', np.array(PLANK)*1.3); f.box([-14.59, -1.6], [-11.2, 3.3], -33.59, -28.41, P, P + .14, 'Tile', PATH); f.box(-14.6, 11.4, -28.44, -28.40, P + .2, P + 1.75, 'Frame', LOUVRE); f.box([-14.62, 11.40], [-14.58, 11.44], -33.4, -28.44, P + .2, P + 1.75, 'Frame', LOUVRE); duct(f, -11., -7.4, -32.4, -30.6, 1.5); duct(f, 5.2, 10.8, -30.6, -28.9, 1.7); duct(f, 5.0, 7., -33., -31.4, 1.3); f.box(-1.5, -.5, -31.5, -29.3, P, P + 1., 'Metal', (.42, .43, .44))
    for x, y, a in ((8.2, -3.2, 'y'), (-6.2, -11.6, 'x'), (0., -11.6, 'x'), (-10.8, -6.2, 'y'), (-6.4, -22.9, 'x'), (2.2, -22.9, 'x')): bench(f, x, y, a, r)
    for x, y in ((-8.5, .2), (-4, .2), (1, .2), (6, .2), (-13.9, -4), (-13.9, -11), (12.2, -4), (12.2, -11), (12.2, -18), (-13.9, -18), (-8, 9.6), (2, 9.6), (8.1, -8), (-3, -13.5)): lamp(f, x, y)
    # single bushes and small trees on the lawns
    S = [(-12.2, 21.3), (-11.8, 14.), (11.5, 24.5), (12.4, 21.), (14., 24.), (11.8, 16.), (-16.2, -29.), (12.6, -27.8), (15., -30.6), (18.6, -30.2), (24., -29.6), (32., -29.), (-24., -31.5), (-31., -32.), (-38., -31.), (-44.4, -20.), (-45., -8.), (-45.6, 6.), (-46., 18.), (-30., 25.), (-20., 25.4), (28., 26.6), (38., 27.), (46., -14.), (50., 2.), (56., 18.)]
    for x, y in S: h = r.uniform(.6, 1.2); blobs([(x, y, P + .1), (x + r.normal(0, .3), y + r.normal(0, .3), P + .3 + h*.4)], [h*.75, h*.55], rng=r)
