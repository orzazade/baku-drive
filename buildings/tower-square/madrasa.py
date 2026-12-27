"""The little mosque of the old madrasa at the corner of the square, a stone cube under a low dome, with the broken gate beside it; and the pale house with wooden bays behind it (OpenStreetMap w299418021)."""
from house import *
OX, OY = -511., -455.; q = lambda *P: [(x - OX, y - OY) for x, y in P]
M = q((-503.6, -443.6), (-511.6, -442.8), (-513.6, -450.9), (-504.2, -451.9)); HOUSE = q((-522.4, -462.3), (-517.5, -469.5), (-504.1, -451.6), (-514.1, -450.6))
F, TOP = 1.75, 5.65; G = lambda P: street(P[0] + OX, P[1] + OY) + 17.7
def mosque():
    P = M if m.area(M) > 0 else M[::-1]; i0 = [i for i in range(4) if np.allclose(P[(i + 1) % 4], M[0]) and np.allclose(P[i], M[3])][0]; e = np.hypot(M[0][0] - M[3][0], M[0][1] - M[3][1]); H = {i0: [door(2.4, F + .35, 1.05, 2.15, .52, 1, light=False)], (i0 + 1) % 4: [win(4.6, F + 1.7, .6, .95, .3, 2, cols=(), grille=True)]}
    walls(P, F - 1.4, TOP, H, seed=3, low=.32, high=.46, length=(.45, 1.05)); roof(P, TOP, out=.08, high=.18)
    with side(P[i0], P[(i0 + 1) % 4]) as W: surround(2.4, F + .35, 1.05, 2.15, .52, wide=.2, out=.07); m.box(1.5, 3.3, .05, .75, F - 1., F + .18, mat='HeroPave', tone=SAND*.85, bevel=.012); m.box(4.7, 5.05, .0, .03, F + 1.7, F + 1.95, mat='HeroIron', tone=BLACK, bevel=.004); lamp_wall(6.6, F + 2.7)
    c = np.mean(P, 0); m.turned(c[0], -c[1], [(3.25, TOP - .4), (3.25, TOP + .28), (3.12, TOP + .34), (3.0, TOP + .34)], 28, flat_sides=False, mat='HeroStone', tone=SAND*.9); dome(*c, 3.05, TOP + .30, high=2.05, seed=6, lantern=False)
    m.turned(c[0], -c[1], [(.40, TOP + 2.22), (.36, TOP + 2.38), (.18, TOP + 2.46), (.10, TOP + 2.55), (.13, TOP + 2.68), (.03, TOP + 2.8), (.025, TOP + 3.1), (.002, TOP + 3.12)], 12, flat_sides=False, mat='HeroStone', tone=SAND)
def pale():
    """Three storeys, whitewashed, wooden bays over the lane."""
    P = HOUSE if m.area(HOUSE) > 0 else HOUSE[::-1]; top = 12.4; f = [2.24, 5.65, 9.0]; W = [np.hypot(P[(i + 1) % 4][0] - P[i][0], P[(i + 1) % 4][1] - P[i][1]) for i in range(4)]; H, B_ = {}, {}
    for i in range(4):
        n = max(2, round(W[i]/3.1)); us = [W[i]*(j + .5)/n for j in range(n)]; H[i] = []; B_[i] = []
        for k, z in enumerate(f):
            for j, u in enumerate(us):
                if k and j % 3 == 1: B_[i].append((u, z)); continue
                if k == 0 and j % 3 == 1: H[i].append(door(u, z + .1, 1.2, 2.5, .3, 1)); continue
                H[i].append(win(u, z + .95, 1.0, 1.75, .2, wood=(1, 3)[k % 2], grille=k == 0))
    walls(P, .6, top, H, seed=21); belt(P, f[1] - .15, out=.08, high=.2, closed=True); belt(P, f[2] - .15, out=.08, high=.2, closed=True); cornice(P, top - .5, out=.3, high=.42, closed=True); roof(P, top)
    for i, L_ in B_.items():
        with side(P[i], P[(i + 1) % 4]):
            for u, z in L_: bay(u, z, 1.9, 2.95, .85, wood=1)
        with side(P[i], P[(i + 1) % 4]) as w: lamp_wall(w*.5 + 1.2, f[0] + 2.7); aircon(w*.5 - 1.55, f[1] + .1) if i != 2 else None
    c = np.mean(P, 0); skylight(c[0], c[1], top - .39, 1.8, 2.6, .9); tank(c[0] + 2.5, c[1] + 1.5, top - .39); dish(c[0] - 2.2, c[1] - 1.4, top - .39, 1.)
def build(): mosque(); pale()
def hull(): H = m.hull_prism; H(M, -1., TOP + .18); c = np.mean(M, 0); H([(c[0] + 2.4*cos(tau*i/8), c[1] + 2.4*sin(tau*i/8)) for i in range(8)], TOP - .5, TOP + 1.7); H(HOUSE, -1., 12.6)
