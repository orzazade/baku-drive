"""The two leaves of a passenger door. They hang on their pivot: x = 0 where the leaves meet, y = 0 in the outer skin, z = 0 at the floor. The leaf follows the bend of the wall."""
import numpy as np
from skin import Skin, rect, ring, offset, flat, drawn, strip
from sizes import *

THICK = .040


def leaf(p, side):
    """side -1: the leaf left of the middle for somebody on the platform, +1: the right one. Made for the left wall (y > 0), where x runs to the left."""
    P = [(y - SIDE, z - FLOOR) for y, z in PROFILE]; f = drawn(P, 1.); g = .005; low, top = LEAF_LOW - FLOOR + g, LEAF_TOP - FLOOR - g; e0, e1 = .009, LEAF - g; R = lambda a0, a1, b0, b1, r=0., k=5: rect(*sorted((side*a0, side*a1))[:1], b0, sorted((side*a0, side*a1))[1], b1, r, k)
    s = Skin(R(e0, e1, low, top, .012, 2), f, 'Paint', LILAC, back=-THICK); s.lines(b=[z - FLOOR for z in KINKS]); t = .02
    s.put(R(e0 + 1e-4, e1 - 1e-4, low + t, 1.97 - FLOOR), 'Paint', DEEP); s.put(R(e0, e1, low, low + t), 'Paint', DEEP); s.put(R(e0, e1, 1.97 - FLOOR, 2.07 - FLOOR), 'Paint', PALE, .0004)
    pane = lambda k, r: R(.165 - k, .675 + k, 1.60 - FLOOR - k, 3.06 - FLOOR + k, r + k)
    s.put(pane(.022, .055), 'Dark', RUBBER, .0025); s.put(pane(0, .055), 'Glass', 'ffffff', -.004, tube=-.021)
    s.put(R(.062, .078, 1.60 - FLOOR, 3.04 - FLOOR, .006, 2), 'Steel', 'c6c6c4', .010)
    s.lay(p)
    # the side to the passengers: bright blue
    b = Skin(R(e0, e1, low, top, .012, 2), f, 'Paint', '1c62c8', THICK, flip=True); b.lines(b=[z - FLOOR for z in KINKS]); b.put(pane(.020, .055), 'Dark', RUBBER, THICK + .003); b.put(pane(0, .055), None, tube=.021)
    b.put(R(.085, .105, 1.50 - FLOOR, 3.02 - FLOOR, .008, 2), 'Paint', '174fa8', THICK + .003)
    c = R(.70, .79, 1.30 - FLOOR, 1.39 - FLOOR, .008, 2); b.put(c, 'Steel', 'b8b9ba', THICK + .003)
    for i in (0, 1): b.put(ring(side*(.72 + i*.05), 1.32 - FLOOR, .006, 8), 'Dark', '303032', THICK + .005)
    b.lay(p)
    # the sticker on the pane, seen from both sides
    import signs
    q = R(.36, .48, 2.63 - FLOOR, 2.80 - FLOOR); Skin(q, f, 'Signs', d=-.0025, back=-.0031).put(q, 'Signs', d=-.0025, uv=signs.AT['nolean']).lay(p); Skin(q, f, 'Signs', d=.0030, flip=True).put(q, 'Signs', d=.0030, uv=signs.AT['nolean']).lay(p)
    # rubber along the edge where the leaves meet
    P_ = np.array(P); y = lambda z: float(np.interp(z, P_[:, 1], P_[:, 0])); Z = [low] + [z - FLOOR for z in KINKS if low < z - FLOOR < top] + [top]
    for z0, z1 in zip(Z[:-1], Z[1:]):
        x0, x1 = sorted((0.0005*-side, -.011*side)); O = lambda z: [(x0, y(z) - .004), (x1, y(z) - .004), (x1, y(z) - THICK + .002), (x0, y(z) - THICK + .002)]; a, c = O(z0), O(z1); V = np.array([(*q, z0) for q in a] + [(*q, z1) for q in c])
        for i in range(4):
            j = (i + 1) % 4; Q = V[[i, j, j + 4, i + 4]]; m = np.cross(Q[1] - Q[0], Q[3] - Q[0]); p.oriented('Dark', Q, [m/np.linalg.norm(m)*np.sign(m@(Q.mean(0) - V.mean(0)))]*4, Q[:, [2, 0]], [(0, 1, 2), (0, 2, 3)], '0c0c0d')
        for V_, n in ((V[:4], -1), (V[4:], 1)):
            if (z0 == low and n < 0) or (z1 == top and n > 0): p.oriented('Dark', V_, [(0, 0, n)]*4, V_[:, :2], [(0, 1, 2), (0, 2, 3)], '0c0c0d')


def left(p): leaf(p, -1)
def right(p): leaf(p, 1)
