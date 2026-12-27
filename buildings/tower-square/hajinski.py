"""The house of Isa bey Hajinski, 1912, east of the Maiden Tower (OpenStreetMap w152191374): five storeys of pale stone, a gable with a pierced crown, a round stone bay with a balcony on it, and the corner tower with its open lantern under a dome of lead."""
from house import *
from row import face, plate
OX, OY = -398., -410.; q = lambda *P: [(x - OX, y - OY) for x, y in P]
P = q((-412.8, -406.5), (-414.1, -416.0), (-384.2, -420.2), (-381.6, -401.2), (-390.8, -399.9), (-401.7, -398.4), (-403.0, -407.8))
F, Z, TOP = .45, (.45, 4.65, 9.15, 13.75, 18.05), 22.6         # storeys: shops, four of flats
LEAD = lin('6d757c'); TILE = [lin(c) for c in ('34548a', '4a72a6', 'a08a4e')]; size = lambda i: float(np.hypot(P[(i + 1) % 7][0] - P[i][0], P[(i + 1) % 7][1] - P[i][1]))
def tiles(u, w, z, h, d=.012):
    """A field of blue glazed tiles in a thin stone frame."""
    n = max(1, round(w/.28)); k = max(1, round(h/.28)); r = np.random.default_rng(int(u*31 + z*17)); m.box(u - w/2 - .05, u + w/2 + .05, -.02, d + .01, z - .05, z + h + .05, tone=PALE*.95, bevel=.004)
    for i in range(n):
        for j in range(k): m.box(u - w/2 + w*i/n + .008, u - w/2 + w*(i + 1)/n - .008, d, d + .018, z + h*j/k + .008, z + h*(j + 1)/k - .008, mat='HeroPlain', tone=TILE[(i + j) % 2 if (i*j) % 3 else 2]*r.uniform(.9, 1.1), bevel=.003)
def w1(u, k, w, h, rise=0., sill=.95, **o): return win(u, Z[k] + sill, w, h, rise, wood=1, **o)
def frame(u, k, w, h, rise=0., sill=.95, wide=.13): surround(u, Z[k] + sill, w, h, rise, wide=wide if w > .9 else .09, out=.045)
def side_front(i, n, seed):
    """The plainer fronts to the lane and the avenue: pairs and single windows in turn, shops below."""
    W = size(i); us = [W*(j + .5)/n for j in range(n)]; H, S = [], []
    for j, u in enumerate(us):
        H.append(shopwin(u, F + .35, 2.0, 2.75, .0, wood=2) if j % 3 != 1 else door(u, F + .12, 1.5, 2.9, .0, 1))
        for k in (1, 2, 3, 4):
            r = (.12, .0, .37, .37)[k - 1]
            if j % 2: H.append(w1(u, k, 1.15, 2.15, .3 if k < 3 else .57)); S.append((u, k, 1.15, 2.15, .3 if k < 3 else .57))
            else:
                for s in (-1, 1): H.append(w1(u + s*.52, k, .74, 2.0, r)); S.append((u + s*.52, k, .74, 2.0, r))
    return H, S, us
def main_front():
    """What stands where on the front to the sea, from photographs taken square to the wall. u from the west corner."""
    W = size(1); H, S, T, B_ = [], [], [], []; add = lambda u, k, w, h, r=0., sill=.95, fr=True: (H.append(w1(u, k, w, h, r, sill)), S.append((u, k, w, h, r, sill)) if fr else None)
    for k in (1, 2, 3, 4): add(1.75, k, .72, 1.85, .0 if k < 4 else .36)
    for k in (1, 2, 3, 4):
        for s in (-1, 1): add(4.75 + s*.5, k, .74, 2.05, (0., 0., .37, .37)[k - 1]); add(19.1 + s*.52, k, .78, 2.05, (0., 0., .39, .39)[k - 1]) if k > 1 else None
    add(19.1, 1, 1.6, 2.3, .8); T += [(u + s*.52, .74, Z[3] - .62, 1.2) for u in (4.75, 19.1) for s in (-1, 1)] + [(23.2 + s*.62, .58, Z[1] + .12, .6) for s in (-1, 1)] + [(23.3 + s*.95, .42, Z[3] + 1.15, 1.2) for s in (-1, 1)]
    for s in (-1, 1): add(23.2 + s*.62, 1, .62, 2.35, .31)
    add(23.3, 2, 1.35, 2.75, .67, .55); add(23.3, 3, .95, 1.75); add(23.1, 4, .95, 2.5, .47, .15); B_.append((23.6, 4, 3.4))
    for u in (8.35, 15.55):          # the middle stands out: here only what is seen above it
        add(u, 4, .85, 1.95, .42)
    H.append(win(11.95, Z[4] + .3, 2.5, 2.6, 1.25, wood=1, cols=(.25, .5, .75))); S.append((11.95, 4, 2.5, 2.6, 1.25, .3))
    for u, w in ((1.9, 1.5), (5.2, 2.6), (19.1, 2.7), (23.4, 2.6)): H.append(shopwin(u, F + .3, w, 3.0, 0., wood=2, cols=(.5,)))
    return H, S, T, B_
def middle():
    """The part that stands out by .7 m through four storeys: wide windows left and right, the round bay between."""
    a, b, d, z1 = 7.0, 16.9, .72, Z[4] - .1; W = b - a; e_ = unit(np.array(P[2]) - P[1]); o_ = np.array([e_[1], -e_[0]]); g = lambda u, dd: np.array(P[1]) + e_*u + o_*dd
    A, B = tuple(g(a, d)), tuple(g(b, d)); H = [shopwin(1.55, F + .3, 1.9, 3.0, 0., wood=2), shopwin(8.35, F + .3, 1.9, 3.0, 0., wood=2), door(4.95, F + .12, 1.8, 3.1, .5, 1)]; S = []
    for k in (1, 2, 3):
        for u in (1.45, 8.45): H.append(win(u, Z[k] + .95, 1.95, 2.35 if k < 3 else 2.1, 0., wood=1, cols=(.33, .67))); S.append((u, Z[k] + .95, 1.95, 2.35 if k < 3 else 2.1))
    ashlar(A, B, F - 1.4, z1, H, seed=211); ashlar(tuple(g(a, 0)), A, F - 1.4, z1, seed=212); ashlar(B, tuple(g(b, 0)), F - 1.4, z1, seed=213)
    with side(A, B) as L_:
        for s in S: surround(*s, 0., wide=.15, out=.05)
        for k in (2, 3):
            for u in (1.45, 8.45): tiles(u, 1.9, Z[k] - .15, .62)
        m.box(-.04, L_ + .04, -.02, .12, Z[1] - .3, Z[1] + .02, tone=PALE*.95, bevel=.015)
        m.box(-.10, L_ + .10, -.70, .14, z1 - .02, z1 + .16, tone=PALE*.95, bevel=.02); bars([(.08, .02, z1 + .16), (3.0, .02, z1 + .16)], .85, True); bars([(L_ - 3.0, .02, z1 + .16), (L_ - .08, .02, z1 + .16)], .85, True)
        # the round bay: seven faces of a half ring
        c, r = L_/2, 1.75; n = 6; Q = [(c - r*cos(pi*i/n), .12 + r*.92*sin(pi*i/n)) for i in range(n + 1)]
        for i in range(n): face(Q[i], Q[i + 1], Z[1] + .1, z1 + .2, [(Z[k] + 1.0, .62, 2.1) for k in (1, 2, 3)])
        for z, h, t in ((Z[1] - .12, .24, .13), (Z[2] + .02, .16, .08), (Z[3] + .02, .16, .08), (z1 + .1, .26, .16)): plate(Q, z, h, t)
        for f in (.80, .56, .32): plate([(c + (x - c)*f, y*f) for x, y in Q], Z[1] - .12 - (1 - f)*1.1, .24, .05)          # the corbel under it
        rail = [(c + (x - c)*.97, y*.97, z1 + .36) for x, y in Q]; bars(rail, .9, True, .11)
def gable():
    """The crown over the middle: a stepped gable with pierced slots, finials and two turrets at its foot."""
    u0, u1, c = 8.1, 15.8, 11.95; z = TOP - .35; O = [(u0, TOP - 1.45), (u1, TOP - 1.45), (u1, z + 1.3), (u1 - 1.0, z + 1.55), (u1 - 1.45, z + 3.1), (c + 1.25, z + 3.6), (c + 1.05, z + 5.1), (c + .45, z + 5.5), (c, z + 6.3), (c - .45, z + 5.5), (c - 1.05, z + 5.1), (c - 1.25, z + 3.6), (u0 + 1.45, z + 3.1), (u0 + 1.0, z + 1.55), (u0, z + 1.3)]
    m.solid(O, -.40, .47, tone=SAND*1.02); m.box(u0 + .02, u1 - .02, .0, .46, TOP - 1.65, TOP - 1.44, tone=SAND, bevel=.02)
    for i in range(6): x = c - 1.25 + .5*i; m.box(x - .09, x + .09, .46, .474, z + 2.55, z + 3.15, mat='HeroDark', tone=DARK, bevel=0)
    for (x0, y0), (x1, y1) in zip(O[2:-1], O[3:]): m.tube([(x0, .40, y0), (x1, .40, y1)], .12, 7, 'HeroStone', SAND)
    for u, y, s in ((c, z + 6.3, 1.), (u0 + 1.45, z + 3.1, .6), (u1 - 1.45, z + 3.1, .6), (c - 1.05, z + 5.1, .5), (c + 1.05, z + 5.1, .5)): m.turned(u, .04, [(.002, y - .1), (.22*s, y - .1), (.25*s, y + .1*s), (.12*s, y + .2*s), (.20*s, y + .45*s), (.10*s, y + .7*s), (.03, y + .85*s), (.02, y + (2.1 if s == 1. else 1.1)*s), (.002, y + (2.12 if s == 1. else 1.12)*s)], 10, flat_sides=False, mat='HeroStone', tone=SAND)
    for u in (u0 - .25, u1 + .25):          # the two turrets
        m.turned(u, .30, [(.002, z - 1.9), (.12, z - 1.9), (.34, z - 1.3), (.42, z - 1.1), (.42, z + 1.5), (.52, z + 1.6), (.52, z + 1.8), (.40, z + 1.85), (.40, z + 2.5), (.50, z + 2.6), (.50, z + 2.75), (.12, z + 3.15), (.03, z + 3.25), (.02, z + 4.4), (.002, z + 4.42)], 14, flat_sides=False, mat='HeroStone', tone=PALE*.95)
        for a in np.arange(7)*tau/7: m.boxes([(u + .40*cos(a), .30 + .40*sin(a), z + 2.18)], (.02, .13, .42), 'HeroDark', DARK, 0, turn=a)
def corbels(W, skip=()):
    """The row of small arches under the roof."""
    n = round(W/.62)
    for i in range(n):
        u = W*(i + .5)/n
        if any(a < u < b for a, b in skip): continue
        m.box(u - .11, u + .11, -.02, .20, TOP - 1.35, TOP - .82, tone=SAND, bevel=.02); m.box(u - .15, u + .15, -.02, .28, TOP - .98, TOP - .74, tone=PALE*.95, bevel=.015)
def tower():
    """Eight sides on a corbel over a column, windows on every storey, the open lantern, the ribbed dome."""
    c = np.array(P[2]); d = unit(c - np.mean(P, 0)); c = c - d*.55; r = 2.15; n = 8; a0 = pi/8; pt = lambda i, k=1.: (c[0] + r*k*cos(a0 + tau*i/n), c[1] + r*k*sin(a0 + tau*i/n)); base = Z[1] + .1; top = 24.6
    keep = m.here; Q = [pt(i) for i in range(n)]
    for i in range(n):
        A, B = Q[i], Q[(i + 1) % n]; mid = (np.array(A) + B)/2; free = unit(mid - c)@d > -.35
        with side(A, B) as L_:
            if free: ashlar(A, B, base, top, [win(L_/2, Z[k] + .9, .72, 2.1, (.0, .0, .0, .36)[k - 1], wood=1, cols=()) for k in (1, 2, 3, 4)], seed=230 + i, length=(.35, .8)); [surround(L_/2, Z[k] + .9, .72, 2.1, (.0, .0, .0, .36)[k - 1], wide=.10, out=.035) for k in (1, 2, 3, 4)]; [tiles(L_/2, .7, Z[k] + .12, .5) for k in (2, 3, 4)]
            else: ashlar(A, B, base, top, seed=230 + i)
    ring = lambda k, z0, z1, tone=PALE*.95: m.turned(c[0], -c[1], [(.01, z0)] + [(r*k*.99, z0), (r*k, z0 + .03), (r*k, z1 - .03), (r*k*.99, z1), (.01, z1)], 8, flat_sides=True, mat='HeroStone', tone=tone)
    m.turned(c[0], -c[1], [(.42, base - 3.0), (.55, base - 2.6), (.9, base - 1.9), (1.0, base - 1.7), (1.45, base - 1.1), (1.55, base - .9), (2.1, base - .3), (2.42, base - .2), (2.42, base + .08), (2.2, base + .12), (1.4, base + .12)], 16, flat_sides=False, mat='HeroStone', tone=SAND); x, y = c + d*.0
    m.turned(x, -y, [(.62, F - 1.2), (.62, F + .35), (.48, F + .5), (.40, F + .7), (.38, base - 3.25), (.52, base - 3.1), (.52, base - 2.9), (.40, base - 2.85)], 18, flat_sides=False, mat='HeroStone', tone=PALE*.93)
    for z, k in ((Z[2] - .1, 1.13), (Z[3] - .1, 1.13), (Z[4] - .1, 1.13), (top - .1, 1.22)): ring(k, z, z + .22)
    for i in range(n):          # the lantern: eight piers with arches
        A, B = pt(i, .96), pt((i + 1) % n, .96)
        with side(A, B) as L_:
            ar = m.arch(L_/2, .46, top + .25, top + 1.75, 9); fs.wall(0, L_, top + .1, top + 2.9, 0., [ar], look=look('smooth', 250 + i), seed=250 + i, bevel=.004, sink=.006); p.around([tuple(v) for v in m.grow(ar, .0013)], [(0, -.32), (0, 0)], 0., both=False, stone=.4)
            m.box(L_/2 - .5, L_/2 + .5, -.18, -.02, top + .1, top + .95, tone=SAND, bevel=.01); m.around(m.grow(ar, .02), [(0, 0), (.01, .04), (.12, .04), (.14, 0)], 0., stone=.4)
        with side(B, A) as L_: ar = m.arch(L_/2, .46, top + .25, top + 1.75, 9); fs.wall(.13, L_ - .13, top + .1, top + 2.9, .32, [ar], look=look('smooth', 260 + i), seed=260 + i, bevel=.004, sink=.006)
    lid(Q, top + 2.75, SAND*.6, up=False); ring(1.18, top + 2.8, top + 3.15); ring(1.05, top + 2.62, top + 2.82)
    for a in np.arange(24)*tau/24: m.boxes([(c[0] + 2.28*cos(a), -c[1] + 2.28*sin(a), top + 2.62)], (.26, .14, .30), 'HeroStone', SAND, .01, turn=a)
    zt = top + 3.13; f = [(2.35, zt), (2.30, zt + .12), (1.95, zt + .30), (1.72, zt + .75), (1.78, zt + 1.15), (1.62, zt + 1.55), (1.15, zt + 1.95), (.55, zt + 2.15), (.34, zt + 2.3), (.36, zt + 2.55), (.20, zt + 2.75), (.05, zt + 2.9), (.035, zt + 4.9), (.002, zt + 4.95)]
    m.turned(c[0], -c[1], f, 32, flat_sides=False, mat='HeroIron', tone=LEAD)
    for a in np.arange(16)*tau/16: m.tube([(c[0] + (r_ + .02)*cos(a), -c[1] + (r_ + .02)*sin(a), z_) for r_, z_ in f[2:8]], .035, 5, 'HeroIron', LEAD*.8)
def build():
    H, S, T, B_ = main_front(); W = size(1); W0, S0, U0 = side_front(0, 3, 1); W2, S2, U2 = side_front(2, 6, 2); zs = None
    keep = [h for h in H]; walls(P, F - 1.4, TOP, {0: W0, 1: keep, 2: W2}, seed=201, blind=(3, 4, 5, 6), low=.30, high=.40, length=(.45, 1.0))
    with side(P[1], P[2]):
        for s in S: surround(s[0], Z[s[1]] + s[5], *s[2:5], wide=.12 if s[2] > .9 else .09, out=.045)
        for t in T: tiles(*t)
        for u, k, w in B_: m.box(u - w/2, u + w/2, -.02, 1.05, Z[k] - .12, Z[k] + .06, tone=PALE*.93, bevel=.02); bars([(u - w/2 + .05, .02, Z[k] + .06), (u - w/2 + .05, 1.0, Z[k] + .06), (u + w/2 - .05, 1.0, Z[k] + .06), (u + w/2 - .05, .02, Z[k] + .06)], .95, True); [m.solid([(x - .1, Z[k] - .12), (x - .1, Z[k] - .7), (x + .1, Z[k] - .7), (x + .1, Z[k] - .12)], 0., .35, tone=SAND) for x in (u - w/2 + .4, u + w/2 - .4)]
        middle(); gable(); corbels(W, ((7.3, 16.6), (W - 2.4, W)))
        for u in (2.0, 21.2): aircon(u + 1.3, Z[2] + .4)
        lamp_wall(21.4, F + 3.1)
    for i, S_ in ((0, S0), (2, S2)):
        with side(P[i], P[i + 1]) as L_:
            for u, k, w, h, r in S_: frame(u, k, w, h, r)
            corbels(L_, ((-1, 2.4),) if i == 2 else ())
    for i, us in ((2, U2),):
        with side(P[i], P[i + 1]):
            for j in (1, 3, 5): balcony(us[j], Z[2] + .93, 2.1, .85); balcony(us[j], Z[3] + .93, 2.1, .85)
    belt([P[0], P[1]], Z[1] - .3, out=.12, high=.32); belt([P[2], P[3]], Z[1] - .3, out=.12, high=.32)
    for a, b in ((0., 6.98), (16.92, W)):
        with side(P[1], P[2]): m.box(a, b, -.02, .12, Z[1] - .3, Z[1] + .02, tone=PALE*.95, bevel=.015)
    cornice([tuple(np.array(P[0]) + unit(np.array(P[0]) - P[1])*.012), P[1], P[2], tuple(np.array(P[3]) + unit(np.array(P[3]) - P[2])*.012)], TOP - .72, out=.42, high=.5, teeth=False); roof(P, TOP, out=.10, high=.18); x, y = np.mean(P, 0)
    m.boxes([(x - 7., -y, TOP + .6)], (6., 3., 2.2), 'HeroIron', LEAD, .02); tank(x + 2., y + 4., TOP - .39); dish(x + 5., y + 3., TOP - .39, -1.2); tower()
def hull():
    H = m.hull_prism; H([P[0], P[1], P[2], P[3], P[4]][1:4] + [P[6]], -2., TOP + .2); H([P[6], P[3], P[4], P[5]], -2., TOP + .2); H([P[0], P[1], P[6]], -2., TOP + .2); c = np.array(P[2]); d = unit(c - np.mean(P, 0)); c = c - d*.55; ring = lambda r: [(c[0] + r*cos(tau*i/8 + pi/8), c[1] + r*sin(tau*i/8 + pi/8)) for i in range(8)]
    H(ring(2.3), 3.8, 29.8); H(ring(.6), -2., 4.); e = unit(np.array(P[2]) - P[1]); o = np.array([e[1], -e[0]]); H([tuple(np.array(P[1]) + e*u + o*v) for u, v in ((7., .72), (16.9, .72), (16.9, -.5), (7., -.5))], -2., Z[4]); H([tuple(np.array(P[1]) + e*u + o*v) for u, v in ((8.1, .1), (15.8, .1), (15.8, -.45), (8.1, -.45))], TOP, TOP + 3.); H([tuple(np.array(P[1]) + e*u + o*v) for u, v in ((10.3, 2.3), (13.6, 2.3), (13.6, .6), (10.3, .6))], Z[1] - .5, Z[4] + .3)
