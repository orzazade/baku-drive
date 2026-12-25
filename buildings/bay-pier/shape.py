"""The old pier in the bay as numbers. x, y, z in metres as in the finished file: zero is the water of winter 2023/24 and the middle of the round end (40.3652 N, 49.8522 E), +y runs along the pier to the land.
Corners of deck and head are those of OpenStreetMap (ways 25359784, 220425433), the house is measured in three photographs from the hill (README.md)."""
import numpy as np
ALONG = np.array([-.4051, .9143]); ACROSS = np.array([.9143, .4051])                       # y and x of the model as (east, north)
SEEN, ASIDE = np.array([.9524, .3048]), np.array([.3048, -.9524])                          # the way the photographers on the hill looked, and to their right
en = lambda p: np.stack([np.asarray(p, float)@ACROSS, np.asarray(p, float)@ALONG], -1)     # east, north -> model
ab = lambda p: en(np.asarray(p, float)[..., :1]*ASIDE + np.asarray(p, float)[..., 1:]*SEEN)  # metres to the right and away from the eye on the hill -> model
Z0 = -4.
def against(P): return P if (P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]).sum() > 0 else P[::-1]          # corners against the clock
# old pier: deck, its edge, what carries it
DECK, SLAB, KERB, SHEET = 4.8, 3.55, 5.45, 2.45
# the map draws the landing stage as one with the deck; the photographs show it lower: LANDING cuts it off along the deck's own edge
LANDING = [(-218.40, 435.94), (-186.60, 364.89)]
PIER = against(en([(-72.5, 109.5), (-52.7, 118.3), (-185.8, 417.2), (-180.6, 419.5), (-193.3, 447.9), (-186.2, 451.1), (-188.3, 456.), (-200.6, 450.6), (-210.7, 473.3), (-231.1, 464.2), (-220.1, 439.5), (-230.9, 434.7), (-229.3, 431.1), (-225.5, 432.8), LANDING[0], LANDING[1], (-207.2, 355.7), (-203., 346.4), (-182.2, 355.6)]))
STAGE = (31.1, 18.9, 2.55)                       # landing stage: from 31 to 109 m from the shore, out to 18.9 m from the middle, height
STEP, BENT = 5.6, 2.9                           # from one group of piles to the next; one group
# head: steel sheet piles round sand
HEAD = against(en([(-72.5, 109.5), (-47., -34.3), (7.8, -77.8), (79.5, 8.5), (-52.7, 118.3)])); RIM, SAND = 5.35, 4.95
PLINTH = [(-79, -37), (-50, -42), (-20, -46.5), (10, -48.5), (35, -39), (51, -25), (55, -4), (46, 20), (30, 43), (8, 55), (-15, 48), (-38, 20), (-60, -8), (-78, -21)]; FLOOR = 6.35
# the house: edge of the white floors and line of the glass, both (right, away) as the photographs show them
EDGE = [(-28, -4), (-23.5, -18), (-12, -22.5), (-3, -16.7), (6, -14.1), (13.6, -15.3), (18.5, -28), (27, -37.5), (36.5, -34), (40.5, -20), (41, 0), (36, 20), (22, 36), (5, 41), (-12, 36), (-24, 20)]
GLASS = [(-23.6, -4), (-19.5, -14), (-11.5, -18), (-3, -15.6), (6, -13.2), (14.5, -14.2), (20.5, -26), (27.5, -32), (33, -28.5), (35.6, -18), (36.4, 0), (31.8, 17.8), (19.6, 32), (4.6, 36.6), (-10, 32), (-20, 17.5)]
ROOF = [(-28, -4), (-23.5, -18), (-12, -22.5), (-3, -20.5), (6, -18), (13, -18.5), (18.5, -28)] + EDGE[7:]          # the roof runs straighter across the hollow in the middle
FLOORS = [(10.5, 12.3), (16.8, 18.8), (23.3, 25.3)]; TOP = 25.3
PENT = (13.5, 36., -19., 5.); PENT_Z = (29.1, 30.2)
MAST_BACK, MAST_FRONT, MAST_PIER = ab([58.5, 6.]), ab([4.4, -52.5]), 355.          # a white lattice mast behind, a thin one at the edge, and one on the pier, metres from the shore


def spline(P, n):
    """A soft closed line through the points, n steps, against the clock."""
    P = np.asarray(P, float); m = len(P); t = np.linspace(0, m, n, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
    q = .5*(2*b + (c - a)*f + (2*a - 5*b + 4*c - d)*f**2 + (3*b - a - 3*c + d)*f**3); g = np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(q, -1, 0) - q).T))]); s = np.linspace(0, g[-1], n, endpoint=False); q = np.stack([np.interp(s, g, np.append(q[:, k], q[0, k])) for k in (0, 1)], 1)
    return q if (q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]).sum() > 0 else q[::-1]


def grow(L, d):
    """A closed line against the clock moved outwards by d."""
    t = np.roll(L, -1, 0) - np.roll(L, 1, 0); t = t/np.hypot(*t.T)[:, None]; return L + np.stack([t[:, 1], -t[:, 0]], 1)*d


edge, roof, glass, plinth = spline(ab(EDGE), 220), spline(ab(ROOF), 220), spline(ab(GLASS), 220), spline(ab(PLINTH), 200)
SHORE = en([(-220.9, 468.8)])[0]; HEAD_L, HEAD_R = en([(-72.5, 109.5), (-52.7, 118.3)])                       # the pier runs from here straight down to the head


def grow_poly(P, d):
    """A closed line with real corners, against the clock, moved outwards by d with sharp corners."""
    P = np.asarray(P, float); P = P if (P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]).sum() > 0 else P[::-1]; t = np.roll(P, -1, 0) - P; t = t/np.hypot(*t.T)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); a = np.roll(n, 1, 0); return P + (a + n)*d/(1 + (a*n).sum(1))[:, None]


def round_(P):
    """The convex outline round a line, against the clock."""
    def half(q):
        h = []
        for x in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0])*(x[1] - h[-2][1]) - (h[-1][1] - h[-2][1])*(x[0] - h[-2][0]) <= 0: h.pop()
            h.append(x)
        return h[:-1]
    p = sorted(map(tuple, P)); return np.array(half(p) + half(p[::-1]))


def strips():
    """Pier and landing stage as plain four-cornered bodies for the hull."""
    w = (HEAD_L + HEAD_R)/2 - SHORE; t = w/np.hypot(*w); n = np.array([-t[1], t[0]]); at = lambda u, d: SHORE + u*t + d*n
    box = lambda u0, u1, d0, d1, z: ([at(u0, d0), at(u1, d0), at(u1, d1), at(u0, d1)], Z0, z)
    return [box(0, np.hypot(*w) + 2, -11.2, 11.1, DECK), box(31, 109, -STAGE[1], -11, STAGE[2]), box(108.9, 119.1, -33.6, -10.8, DECK), box(30.3, 61.4, 10.8, 16.75, DECK), box(24.9, 30.3, 10.8, 24.6, DECK), box(27.1, 31.05, -23., -11., DECK)]
