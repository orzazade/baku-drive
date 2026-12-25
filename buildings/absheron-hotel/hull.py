"""What cars bump into: the body, the hall, the low wings, the tower with its round ends, the roof."""
import numpy as np
import mason
import shape as S


def bent(q):
    """Only the corners of an outline: a point on a straight line between its neighbours would make a triangle without area."""
    q = np.asarray(q, float); a, b = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q; k = np.abs(a[:, 0]*b[:, 1] - a[:, 1]*b[:, 0])/(np.hypot(*a.T)*np.hypot(*b.T)); return [tuple(v) for v in q[k > 1e-4]]


def build():
    p = lambda q, *z: mason.hull_prism(bent(q), *z); x0, x1, y0, y1 = S.BODY; L = S.LOW; W = 15.
    for a, b in ((y0, -S.WING_Y), (-S.WING_Y, S.WING_Y), (S.WING_Y, y1)): p([(x0, a), (x1, a), (x1, b), (x0, b)], L, S.BODY_Z)
    p([(x0 + 1, y0 + 1.1), (x1 - 1, y0 + 1.1), (x1 - 1, -30.4), (x0 + 1, -30.4)], S.BODY_Z - .6, S.TIER_Z); p([(x0 + 1, 30.4), (x1 - 1, 30.4), (x1 - 1, y1 - 1.1), (x0 + 1, y1 - 1.1)], S.BODY_Z - .6, S.TIER_Z)
    for a, b in ((S.WING_X, -1), (-62., 1)): lo, hi = sorted((b*42.3, b*S.WING_Y)); p([(a, lo), (x0 + .5, lo), (x0 + .5, hi), (a, hi)], L, S.WING_Z)
    d = float(S.bow(S.DECK, 0.)); p([(d + 3.6, -S.WING_Y), (x0 + .5, -S.WING_Y), (x0 + .5, S.WING_Y), (d + 3.6, S.WING_Y)], L, 8.4); p([(d + 3.7, -24.5), (x0 + .5, -24.5), (x0 + .5, 26.), (d + 3.7, 26.)], 3.8, 8.4)
    Y = (-28.6, -14., 0., 16., 32.2)
    for a, b in zip(Y[:-1], Y[1:]): p([(float(S.bow(S.DECK, a)), a), (x0 + .5, a), (x0 + .5, b), (float(S.bow(S.DECK, b)), b)], 7.95, S.BOX_Z0)
    Y = (-26.1, -8., 10., 28.6)
    for a, b in zip(Y[:-1], Y[1:]): p([(float(S.box_x(a)), a), (x0 + .5, a), (x0 + .5, b), (float(S.box_x(b)), b)], 8.5, S.BOX_Z1 + .2)
    Y = (-29.9, -16., -2., 10., 22., 35.4)
    for a, b in zip(Y[:-1], Y[1:]): p([(float(S.bow(S.CANOPY, a)), a), (-22., a), (-22., b), (float(S.bow(S.CANOPY, b)), b)], S.BOX_Z1, S.CANOPY_Z)
    p([(S.WEST, -W), (S.EAST, -W), (S.EAST, W), (S.WEST, W)], 14., S.EAST_TOP); p([(S.STONE_W, -S.STONE_Y), (S.STONE_E, -S.STONE_Y), (S.STONE_E, S.STONE_Y), (S.STONE_W, S.STONE_Y)], 14., S.EAST_TOP); p([(S.WEST, -W), (-2., -W), (-2., W), (S.WEST, W)], S.TOP, S.ROOF); p([(S.STONE_W, -S.STONE_Y), (-2., -S.STONE_Y), (-2., S.STONE_Y), (S.STONE_W, S.STONE_Y)], S.TOP, S.ROOF)
    p([(x1 - .5, -S.STONE_Y), (S.LANE_X, -S.STONE_Y), (S.LANE_X, S.STONE_Y), (x1 - .5, S.STONE_Y)], L, S.DECK_A)
    for s in (-1, 1):
        q = S.end(s, S.FOOT_GLASS, 21); p([tuple(v) for v in q], L, S.DECK_A); q = S.end(s, S.FOOT, 21); [p([tuple(v) for v in q], a - .6, a) for a in (S.DECK_A, S.DECK_B)]; q = S.end(s, S.SLAB, 21); p([tuple(v) for v in q], S.DECK_A, S.TOP); q = S.eye(s, S.LOFT, S.STONE_Y, 15); p([tuple(v) for v in q], S.TOP - .5, S.ROOF - .5); ya, yb = sorted((s*46.7, s*47.35)); p([(-20., ya), (4., ya), (4., yb), (-20., yb)], L, 1.05)
        q = S.end(s, S.WIDE, 21); z = S.FLOOR0 + S.FLOOR*(S.FLOORS - 1); p([tuple(v) for v in q], z - .55, z + .05)
        import roof; q = roof.line(s, 25); p([tuple(v) for v in q], S.SOFFIT, S.ROOF)
    p([(-30.1, -W), (2.5, -W), (2.5, W), (-30.1, W)], S.SOFFIT, S.ROOF); p([(-22, -17), (-1, -17), (-1, 17), (-22, 17)], S.ROOF - .5, 93.45); p([(-16, -7), (-5, -7), (-5, 10), (-16, 10)], 93., 95.5)
