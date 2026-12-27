"""The two-storey house at the corner of the square, behind the bath house (OpenStreetMap w822846455), and the plain house that leans on it in the west."""
from house import *
W1, B, A, N = (-518.5, -436.3), (-501.9, -438.9), (-495.2, -426.7), (-516.9, -420.9); OX, OY = -508., -430.
q = lambda P: [(x - OX, y - OY) for x, y in P]
F, TOP = 2.05, 11.55                              # ground floor and top of the wall, over the zero of the Maiden Tower
HOUSE = q([W1, B, A, N]); BACK = q([(-533.9, -426.7), (-530.3, -440.3), (-518.5, -436.3), (-516.9, -420.9), (-518.5, -416.3), (-529.2, -419.4), (-527.6, -424.9)])

def front(L_, us, doors, balcony_at, seed):
    """Openings of one front: big arched panes below, tall windows above; returns them and what stands before the wall."""
    H = [door(u, F + .45, 1.45, 2.75, .28, 1, step=False) if i in doors else win(u, F + .72, 1.6, 2.35, .34, wood=2, cols=(.5,), bars=(.76,), deep=.24, kind=(2, 5, 9, 13), sill=False) for i, u in enumerate(us)]
    H += [win(u, F + (4.72 if i in balcony_at else 5.35), 1.15, 2.95 if i in balcony_at else 2.32, .20, wood=1, bars=(.66,), sill=i not in balcony_at) for i, u in enumerate(us)]; return H
def trim(L_, us, doors, balcony_at):
    m.box(-.09, L_ + .09, -.02, .09, F - 1.2, F + (.40 if L_ > 15 else .392), tone=SAND*.9, bevel=.015)
    if doors: m.box(us[doors[0]] - .95, us[doors[0]] + .95, -.24, .11, F + .06, F + .452, tone=SAND*.88, bevel=.01)
    for i, u in enumerate(us):
        if i not in doors: m.box(u - .98, u + .98, -.02, .13, F + .60, F + .715, tone=PALE*.95, bevel=.01)
        surround(u, *((F + .45, 1.45, 2.75, .28) if i in doors else (F + .72, 1.6, 2.35, .34)), wide=.30, out=.045)
        surround(u, F + (4.72 if i in balcony_at else 5.35), 1.15, 2.95 if i in balcony_at else 2.32, .20, wide=.14, out=.05, hood='gable')
        if i in balcony_at: balcony(u, F + 4.70, 2.5, 1.0, wood=1, high=.95)
    rustic(L_, F + .42, F + 4.2, ends=(1, 1)); mid = [(a + b)/2 for a, b in zip(us[:-1], us[1:])]
    for u in mid: pilaster(u, F + 4.92, F + 8.55, w=min(.95, (us[1] - us[0]) - 1.75), n=5)
    pilaster(.62, F + 4.92, F + 8.55, w=1.05, n=5); pilaster(L_ - .62, F + 4.92, F + 8.55, w=1.05, n=5)
def house():
    e = np.hypot(B[0] - A[0], B[1] - A[1]); s = np.hypot(B[0] - W1[0], B[1] - W1[1]); ue = [2.05 + (e - 4.1)*i/3 for i in range(4)]; us = [1.9 + (s - 3.8)*i/5 for i in range(6)]; n = np.hypot(N[0] - A[0], N[1] - A[1])
    NH = [win(u, F + 5.3, 1.1, 2.1, .18, wood=2) for u in np.linspace(3., n - 4., 5)]; WH = []
    walls(HOUSE, F - 1.2, TOP, {0: front(s, us, (4,), (3,), 11), 1: front(e, ue, (), (1,), 12), 2: NH}, seed=11, blind=(3,), length=(.42, .9))
    with side(HOUSE[0], HOUSE[1]) as W: trim(W, us, (4,), (3,)); lamp_wall(W - 1.25, F + 3.3); m.box(us[4] + 1.15, us[4] + 1.2, .05, .9, F + 3.1, F + 3.7, mat='HeroIron', tone=BLACK, bevel=.01)
    with side(HOUSE[1], HOUSE[2]) as W: trim(W, ue, (), (1,)); lamp_wall(ue[0] - 1.2, F + 3.4); lamp_wall(ue[3] + 1.2, F + 3.4)
    R = [HOUSE[0], HOUSE[1], HOUSE[2], HOUSE[3]]; belt(R[:4], F + 4.28, out=.14, high=.36); belt(R[:4], F + 4.70, out=.07, high=.16); belt(R[:4], F + 8.60, out=.08, high=.18)
    cornice(R[:4], F + 8.98, out=.30, high=.42); roof(HOUSE, TOP, out=.08, high=.16)
    # the flight at the door: the lane climbs to the west
    d = np.array(HOUSE[1]) - HOUSE[0]; d /= np.hypot(*d); o = np.array([d[1], -d[0]]); c = np.array(HOUSE[0]) + d*us[4]; G = lambda P: street(P[0] + OX, P[1] + OY) + 17.7
    with side(HOUSE[0], HOUSE[1]) as W:
        for i in range(3): m.box(us[4] - 1.3 - .3*i, us[4] + 1.3 + .3*i, .10, .55 + .32*i, F - 1.2, F + .44 - .15*i, mat='HeroPave', tone=SAND*(.9 - .02*i), bevel=.012)
    x, y = (np.array(HOUSE[0]) + HOUSE[2])/2; skylight(x + 1., y + 1.5, TOP - .39, 2.6, 5.5, .5)
    for i, (u, v) in enumerate(((-4., 3.), (-2., -4.6), (3., -5.), (5.2, 1.), (-6., -1.5))): pot(x + u, y + v, TOP - .39, .26, .4, 30 + i, square=True)
    f = np.array(HOUSE[2]) - HOUSE[1]; f /= np.hypot(*f); g = np.array([f[1], -f[0]])
    for i, u in enumerate((3.9, 7.2, 10.4)): v = np.array(HOUSE[1]) + f*u + g*.55; pot(*v, G(v), .24, .36, 40 + i)
def back():
    top = 9.95; L_ = [np.hypot(BACK[(i + 1) % 7][0] - BACK[i][0], BACK[(i + 1) % 7][1] - BACK[i][1]) for i in range(7)]; z = 3.6
    H = {0: [win(u, z + 4., .95, 1.7, .12, 2) for u in (3., 7., 11.)] + [door(5., z + .75, 1.1, 2.2, .15), win(9., z + 1.4, .95, 1.5, .12, 2, grille=True)], 1: [win(u, z + 3.7, .95, 1.7, .12, 2) for u in (2.4, 6.2, 10.)] + [win(2.4, z + .9, .95, 1.5, .12, 2, grille=True), door(6.2, z + .1, 1.15, 2.3, .15), win(10., z + .9, .95, 1.5, .12, 2, grille=True)]}
    walls(BACK, 1.4, top, H, seed=31, blind=(3, 4, 5, 6), open_=(2,)); belt(BACK[:3], z + 3.25, out=.07, high=.16); roof(BACK, top); x, y = BACK[0]; tank(x + 5., y - 6., top - .39); dish(x + 9., y - 8., top - .39, -1.2)
    with side(BACK[1], BACK[2]) as W: aircon(8.1, z + 3.9); pipe(.35, 2., top - .1); lamp_wall(4.2, z + 2.4)
def build(): house(); back()
def hull(): H = m.hull_prism; H(HOUSE, -1., TOP + .16); H(BACK[:4], -1., 10.1); H(BACK[3:], -1., 10.1)
