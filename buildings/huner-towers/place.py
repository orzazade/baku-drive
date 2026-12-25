"""Where everything stands: two towers on one block of shops. Zero is the middle between the towers on the pavement; x runs along the main street (to the south-east), -y looks to it."""
import numpy as np
import mason
import flats, shops, garden
from frame import Frame
from shops import P, rhythm
HALF = 27.27                                                     # from the zero to the middle of each tower
LINE = [(-42.8, -36.8), (42.5, -33.7), (47.0, -23.6), (56.5, 2.5), (67.0, 30.0), (13.9, 29.5), (-49.6, 26.0)]     # the block of shops, against the clock from the west corner on the main street
fall = lambda a: -1.15*np.clip(a/85., 0, 1)                      # the main street falls to the south-east
STREET = [('G', 2.4, 8.7), ('C', 8.7, 9.8), ('G', 9.8, 14.6), ('G', 15.6, 20.1), ('C', 20.1, 21.1), ('G', 21.1, 25.9), ('G', 26.9, 29.9, 2), ('G', 31.2, 32.3, 1), ('G', 58.5, 60.7, 2), ('C', 60.7, 61.8), ('G', 61.8, 68.0), ('G', 69.3, 74.3), ('C', 74.3, 75.6), ('G', 75.6, 81.3)]
SIDE = [('G', 1.8, 8.1, 4), ('C', 8.1, 9.1), ('G', 9.1, 15.1, 4), ('C', 15.1, 16.2), ('G', 16.2, 20.3), ('C', 20.3, 21.2), ('G', 21.2, 27.8, 4), ('C', 27.8, 28.7), ('G', 28.7, 35.9, 4), ('C', 35.9, 36.8), ('X', 36.8, 39.2), ('X', 40.3, 44.5), ('G', 45.7, 50.0), ('G', 51.6, 56.2)]


def block(r):
    S = shops.sides(LINE); shops.ring(LINE, r)
    f, L = S[0]; shops.shop_side(f, L, STREET, [q for q in STREET if q[1] != 31.2] + [('N', 31.2, 32.6), ('N', 53.6, 55.2)], r, fall, ((0., 2.4), (30.5, 34.6), (52.6, 58.5), (81.9, L)), skip=((34.55, 52.65),)); shops.seam_portal(f, 34.5, r, fall(43.))
    # south-east: a side street, glass towards the corner, then the way to the garage and doors for goods
    f, L = S[1]; e = lambda a: -1.15 + 0*a; shops.shop_side(f, L, [('G', 1.6, 9.2, 4)], [('G', 1.6, 9.2, 4)], r, e, ((0., 1.6), (9.2, L)))
    f, L = S[2]; e = lambda a: -1.15 + .8*a/28.; a = rhythm(1.2, 14.2); shops.shop_side(f, L, a + [('X', 16., 20.), ('X', 21.2, 25.6)], a + [('D', 16., 20.4), ('D', 22., 23.4)], r, e, ((0., 1.2),))
    f, L = S[3]; e = lambda a: -.35 + .35*a/29.; a = rhythm(8., L - 2.6); shops.shop_side(f, L, [('X', 1.6, 6.4)] + a, [('D', 1.6, 6.6)] + a, r, e, ((L - 2.6, L),))
    # north-east: the back street with the stone entrance
    f, L = S[4]; a = rhythm(2.4, L - 1.2); shops.shop_side(f, L, a, a, r, white=((0., 2.4),))
    f, L = S[5]; w = 11.4; m = 15.3; a = rhythm(1.2, m - w/2 - .1)[:] + rhythm(m + w/2 + .1, 53.4) + [('G', 55., 60.4)]; shops.shop_side(f, L, a, a, r, white=((L - 2.4, L),), skip=((m - w/2 + .05, m + w/2 - .05),)); shops.stone_portal(f, m - w/2, r, 0., w)
    f, L = S[6]; d = lambda a: L - a; turn = lambda Q: [(q[0], L - q[2], L - q[1], *q[3:]) for q in Q]; low = [q for q in SIDE if q[1] != 40.3] + [('D', 40.3, 41.9), ('G', 42.9, 44.6, 2)]; shops.shop_side(f, L, turn(SIDE), turn(low), r, white=((L - 1.8, L), (0., 2.4)))
    shops.edge_rail(LINE, r, ((0, 34.6, 52.3), (5, 9.6, 21.)))


def build():
    r = np.random.default_rng(12); block(r)
    # the walls to the courtyard are alike in the mirror, and so are the walls to the streets
    flats.tower(Frame((-HALF, 0.), (1, 0), (0, 1)), flats.ONE, flats.TWO, r); flats.tower(Frame((HALF, 0.), (1, 0), (0, 1)), flats.TWO, flats.ONE, r); garden.build(LINE)


def hull():
    H = lambda q, a, b: mason.hull_prism([(float(x), float(y)) for x, y in q], a, b); H(shops.offset(LINE, .22), -3., P)
    for c in (-HALF, HALF): R = lambda x, a, b: [(c - x, a), (c + x, a), (c + x, b), (c - x, b)]; H(R(flats.HW, -22.9, 20.6), P - .2, 60.78); H(R(flats.HW + .72, flats.Y0 - 2.3, flats.Y1 + 2.75), 60.5, flats.ROOF); H([(c - 10.4, -3.2), (c - 2.2, -3.2), (c - 2.2, 10.7), (c - 10.4, 10.7)], 67.2, 71.84)
    f, L = shops.sides(LINE)[0]; q = f.P([34.5, 52.66, 52.66, 34.5], [-.6, -.6, 1., 1.], 0.)[:, :2]; H(q, -3., 10.7); q = f.P([41., 49.1, 49.1, 41.], [.9, .9, 2.7, 2.7], 0.)[:, :2]; H(q, 4.3, 4.85)
    f, L = shops.sides(LINE)[5]; q = f.P([9.6, 21., 21., 9.6], [-.6, -.6, .75, .75], 0.)[:, :2]; H(q, -3., 11.15); q = f.P([9.45, 21.15, 21.15, 9.45], [.7, .7, 2.4, 2.4], 0.)[:, :2]; H(q, 4.1, 4.65)
