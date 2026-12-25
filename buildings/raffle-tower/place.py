"""Where everything stands: one tower on a block of shops. Zero is the middle of the tower on the pavement; -y looks to the main street (south-west), x runs along it (to the south-east).
Tower, shops and bodies come from ../huner-towers, the neighbour of the same design."""
import numpy as np
import mason
import flats, shops, garden
from frame import Frame, poly_slab, round_post
from flats import grey, rail, WHITE, LIGHT, SLATE, WOOD, ALU, LINE as EDGE, STEEL
from shops import rhythm
P = shops.P = garden.P = 10.30                                   # the roof of the shops is higher here
shops.GRANITE = (.30, .29, .265)                                  # the entrance at the back is pale here (picture of the design)
flats.heights(top=58.60, step=3.22, big=62.10, roof=69.40, base=P - .01, win=1.88)
LINE = [(-12.2, -31.75), (42.7, -34.3), (66.5, 20.), (60.8, 27.4), (-12.2, 27.4)]       # the block of shops, against the clock from the west corner on the main street
BLOCK = (15.1, 39.8)                                             # the higher pale part of the front, along the front from the west corner
UP = [('G', 1.7, 8.3, 4), ('C', 8.3, 9.4), ('G', 9.4, 13.9), ('G', 17.2, 23.1, 4), ('C', 23.1, 24.3), ('G', 24.4, 29.9), ('C', 29.9, 31.3), ('G', 31.4, 36.6), ('G', 40.0, 44.4), ('G', 45.7, 48.3, 2), ('G', 49.5, 51.1, 1), ('G', 52.1, 54.5, 2)]
DOWN = [q for q in UP if q[1] < 45.] + [('G', 46.0, 50.9), ('G', 52.1, 54.5, 2)]
NW = [('G', 26.8, 31.0), ('C', 31.0, 31.9), ('G', 31.9, 34.5, 2), ('G', 35.6, 42.0, 4), ('G', 44.3, 51.8, 4), ('G', 53.5, 58.8)]


def belt(f, r, *parts):
    """The pale sill: here it runs only under the windows."""
    a = np.array(parts); f.box(a[:, 0], a[:, 1], -.2, .12, 4.62, 5.10, 'Tile', grey(WHITE, r))


def front(f, L, r):
    a0, a1 = BLOCK; w0, w1 = (a0, 17.1), (38.1, a1); shops.shop_side(f, L, UP, DOWN, r); belt(f, r, (1.6, 13.9), (17.05, 38.15), (39.9, L - .3))
    f.box(a0, a1, -3.4, .30, 7.89, 11.56, 'Tile', WHITE); f.box(a0 - .03, a1 + .03, -3.43, .34, 11.52, 11.64, 'Tile', WHITE); f.box([w0[0], w1[0]], [w0[1], w1[1]], -.5, .297, shops.DEEP, 7.92, 'Tile', WHITE)


def block(r):
    S = shops.sides(LINE); shops.ring(LINE, r, belt=False, skirt=1.94); front(*S[0], r)
    # south-east: the side street
    f, L = S[1]; a = rhythm(1.6, 33.4) + rhythm(35.2, L - 1.4); shops.shop_side(f, L, a, a, r, white=()); belt(f, r, (1.6, 33.4), (35.2, L - 1.4))
    f, L = S[2]; shops.shop_side(f, L, [('G', 1.4, L - 1.4, 4)], [('G', 1.4, L - 1.4, 4)], r, white=()); belt(f, r, (1.4, L - 1.4))
    # north-east: shops, the way to the garage, the entrance of the flats under the tower
    f, L = S[3]; w = 11.4; m = 60.8 - w/2; a, b = rhythm(1.6, 33.6), rhythm(43.2, m - .8); shops.shop_side(f, L, a + [('X', 35.6, 41.4)] + b + [('X', m + w + .8, L - 1.2)], a + [('D', 35.6, 41.4)] + b + [('G', m + w + .8, L - 1.2, 2)], r, white=(), skip=((m + .05, m + w - .05),)); belt(f, r, (1.6, 33.6), (43.2, m - .8)); shops.stone_portal(f, m, r, 0., w)
    # north-west: the street between the two houses
    f, L = S[4]; a = rhythm(1.6, 24.8) + NW; shops.shop_side(f, L, a, [q if q[1] != 31.9 else ('N', 31.93, 34.5) for q in a], r, white=()); belt(f, r, (1.6, 24.8), (26.8, 34.5), (35.6, 42.), (44.3, 51.8), (53.5, 58.8))
    shops.edge_rail(LINE, r, ((0, BLOCK[0] - .1, BLOCK[1] + .1), (3, m + .1, m + w - .1)), lift=.003)


def oval(x, y, a, b, turn=0., n=28):
    t = np.linspace(0, 2*np.pi, n, endpoint=False); c, s = np.cos(turn), np.sin(turn); return [(x + a*np.cos(q)*c - b*np.sin(q)*s, y + a*np.cos(q)*s + b*np.sin(q)*c) for q in t]


def terrace():
    """The roof of the shops after the picture of the design: pale paving, lawns, a round pavilion of wood, beds at the foot of the tower."""
    r = np.random.default_rng(21); f = Frame((0, 0), (1, 0), (0, 1)); poly_slab(f, shops.offset(LINE, -.85), P - .05, P + .05, 'Tile', garden.PATH)
    for k, q in enumerate((oval(24., -12., 6.5, 10., .3), oval(31., 14., 9., 5.5, .15), oval(48., 15.5, 6., 4., -.3), oval(24., 3.6, 5.6, 2.6, .1))): poly_slab(f, q, P, P + .09 + .004*k, 'Green', garden.LAWN); poly_slab(f, oval(*[(24., -12., 6.75, 10.25, .3), (31., 14., 9.25, 5.75, .15), (48., 15.5, 6.25, 4.25, -.3), (24., 3.6, 5.85, 2.85, .1)][k]), P, P + .068 + .004*k, 'Tile', garden.TRAV)
    x, y = 42., -6.; poly_slab(f, oval(x, y, 9., 8.4), P, P + .062, 'Tile', garden.TRAV); poly_slab(f, oval(x, y, 6.4, 6.4), P, P + .22, 'Wood', np.array(garden.PLANK)*1.3); t = np.linspace(0, 2*np.pi, 11)[:-1]
    for u in t: round_post(f, x + 4.6*np.cos(u), y + 4.6*np.sin(u), [(.11, P + .2), (.11, P + 3.05)], 8, 'Frame', (.30, .28, .26))
    round_post(f, x, y, [(0., P + 3.0), (5.5, P + 3.0), (5.5, P + 3.42), (5.2, P + 3.50), (0., P + 3.56)], 28, 'Wood', np.array(garden.PLANK)*1.5)
    for u in t[::2]: garden.bench(f, x + 2.6*np.cos(u + .3), y + 2.6*np.sin(u + .3), 'x' if abs(np.sin(u + .3)) > .7 else 'y', r)
    garden.bed(f, -10.6, -2.2, -29.8, -27.4, r, .6); garden.bed(f, 2.2, 10.6, -29.8, -27.4, r, .6); garden.bed(f, -10.4, -2.4, 23.9, 25.9, r, .6); garden.bed(f, 2.4, 10.4, 23.9, 25.9, r, .6); garden.bed(f, 14.2, 16., -18., -4., r, .5); garden.bed(f, 14.2, 16., 5., 17., r, .5)
    for x, y in ((20., -12.), (27., -16.), (25., -6.), (28., 14.), (35., 15.), (31., 11.), (48., 15.5), (45.5, 16.5), (23., 3.6), (20., -29.), (31., -28.), (36., -29.6), (52., 3.), (56., 14.), (46., -18.)): h = r.uniform(.6, 1.2); garden.blobs([(x, y, P + .1), (x + r.normal(0, .3), y + r.normal(0, .3), P + .3 + h*.4)], [h*.75, h*.55], rng=r)
    for x, y, a, b, n in ((24., -12., 5., 7.5, 16), (31., 14., 7., 4., 14), (48., 15.5, 4.5, 2.8, 8), (24., 3.6, 4., 1.6, 7)):
        t, d = r.uniform(0, 6.28, n), r.uniform(.35, 1., n)**.5; h = r.uniform(.28, .62, n); garden.blobs(np.stack([x + a*d*np.cos(t), y + b*d*np.sin(t), np.full(n, P + .1)], 1), np.stack([h, h, h*.8], 1), rng=r)
    for x, y in ((18., -22.), (30., -22.), (33.4, -14.), (33.2, 4.), (20., 10.), (41., 6.), (40., 20.), (52., -10.), (18.5, 22.)): garden.lamp(f, x, y)
    for x, y, a in ((18.6, -1., 'x'), (30., 6.6, 'x'), (24., -24.6, 'x'), (41.5, 9.6, 'x')): garden.bench(f, x, y, a, r)
    garden.house(f, 46., 53.5, 22., 25.4, 2.9, r, ((47., 52.5, -22.16, 'x', -1),)); garden.duct(f, 37., 43., 22.4, 24.2, 1.4)


def build():
    r = np.random.default_rng(31); block(r); flats.tower(Frame((0., 0.), (1, 0), (0, 1)), flats.THREE, flats.THREE, r); terrace()


def hull():
    H = lambda q, a, b: mason.hull_prism([(float(x), float(y)) for x, y in q], a, b); R = lambda x, a, b: [(-x, a), (x, a), (x, b), (-x, b)]; H(shops.offset(LINE, .22), -3., P)
    H(R(flats.HW, -22.9, 20.6), P - .2, flats.BIG); H(R(flats.HW + .72, flats.Y0 - 2.3, flats.Y1 + 2.75), flats.BIG - .3, flats.ROOF); H([(-10.4, -3.2), (2.2, -3.2), (2.2, 10.7), (-10.4, 10.7)], flats.ROOF - .2, flats.ROOF + 4.42)
    f, L = shops.sides(LINE)[0]; q = f.P([*BLOCK, *BLOCK[::-1]], [-3.4, -3.4, .3, .3], 0.)[:, :2]; H(q, -3., 11.64)
    f, L = shops.sides(LINE)[3]; a, b = 55.1, 66.5; q = f.P([a, b, b, a], [-.6, -.6, .75, .75], 0.)[:, :2]; H(q, -3., 11.15); q = f.P([a - .15, b + .15, b + .15, a - .15], [.7, .7, 2.4, 2.4], 0.)[:, :2]; H(q, 4.1, 4.65)
    H(oval(42., -6., 5.4, 5.4, 0., 12), P - .2, P + 3.5)
