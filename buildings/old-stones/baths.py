"""Two baths. Gasim bey: rough old walls, a terrace of slabs with stone domes on it, a pointed door in a corner. The underground bath: a terrace with plastered domes behind a low wall, a glazed ditch in it that one enters from the lane in the east."""
from stones import *
import worn
# --- the bath of Gasim bey -------------------------------------------------------------------------------------------------------------------------
CX, CY = -700.3, -684.9          # before the door
cq = lambda *P: [(x - CX, y - CY) for x, y in P]
C_OUT = cq((-716.1, -700.9), (-698.1, -712.5), (-688.7, -693.5), (-698.6, -682.4), (-701.1, -686.2), (-705.2, -684.3)); C_TOP = 3.35
C_DOMES = ((-694.6, -692.4, 2.55, 1.75), (-700.0, -696.6, 2.85, 2.0), (-704.7, -690.2, 2.35, 1.6), (-706.6, -698.9, 1.75, 1.15), (-697.4, -703.6, 2.15, 1.45), (-703.3, -704.6, 1.30, .85), (-692.9, -698.6, 1.10, .75), (-701.9, -701.2, 1.0, .65))
def gasim():
    P = C_OUT; r = dict(kind='rough', low=.15, high=.29, length=(.22, .68)); L.JOINT[:] = (.010, .013); hc = lambda q: street(q[0] + CX, q[1] + CY) - street(CX, CY)
    with motley(.06, .22), worn.faces(lambda z: z > -1., 78, step=.16, swell=.020, pits=.55):
        l = way(P, 3, 4); ashlar(P[3], P[4], -2.4, C_TOP, [gate_door(l - 1.45)], seed=301, **r)
        for k, H in ((4, []), (0, [small(5., 1.9, .5, .5), small(14., 1.9, .5, .5)]), (1, [small(6., 1.3, .5, .5), small(13., 1.3, .5, .5)]), (2, [small(7., 1.8, .5, .5)])): ashlar(P[k], P[(k + 1) % 6], -3.4, C_TOP, H, seed=302 + k, **r)
        # the long wall to the paved court, with a pillar of stone before it
        w = way(P, 5, 0); ashlar(P[5], P[0], -2.2, C_TOP, seed=310, **r); a, b = np.array(P[5]), np.array(P[0]); t = (b - a)/w; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(a + t*u + n*d); B = [at_(4.3, 0), at_(4.3, .85), at_(6.3, .85), at_(6.3, 0)]; [ashlar(B[k], B[k + 1], -2.2, C_TOP - .1, seed=311 + k, **r) for k in range(3)]; coping(B, C_TOP - .1, out=.05, high=.11, deep=.3, closed=True); lid(B, C_TOP - .085, SAND*.7)
        # steps to the terrace and the rubble pier with the iron gate beside them
        G = [at_(w - .2, .05), at_(w - .2, 3.4), at_(w + 1.3, 3.4), at_(w + 1.3, .05)]; z0 = hc(at_(w - .5, 2.)); g_ = 3.4 - .05; T = z0 + 4.4
        ashlar(G[0], G[1], z0 - 1.5, T, [boards(g_*.5, z0 + .05, 1.5, 2.75, 'dark', .3, 5)], seed=315, **r); [ashlar(G[k], G[(k + 1) % 4], z0 - 1.5, T, seed=315 + k, **r) for k in (1, 2, 3)]; coping(G, T, out=.05, high=.15, deep=.3, closed=True, inner=T - .4); lid(G, T - .35, SAND*.7)
    with side(P[5], P[0]):
        top = C_TOP; n_ = 9; z1 = hc(at_(w - 4., 1.)) - .16; s = (top - z1)/n_
        for i in range(n_): m.box(w - .4 - .32*(i + 1), w - .4 - .32*i, .02, 1.05 - .004*(i % 2), z1 - 1.2, top - i*s - s + .02, tone=SAND*(.80 - .02*(i % 3)), bevel=.02)
        spouts([2.2, 8.6, 12.4], C_TOP - .45, .4)
    L.JOINT[:] = (.004, .006); coping(P, C_TOP, out=.10, high=.17, deep=.40, closed=True, inner=C_TOP - .2, tone=SAND*.78); [slabs([P[k] for k in q], C_TOP + .02, size=(.45, .95), row=(.40, .60), seed=320 + i) for i, q in enumerate(((0, 1, 4, 5), (1, 2, 3, 4)))]
    for k, (x, y, q, h) in enumerate(C_DOMES): dome(x - CX, y - CY, q, C_TOP + .02, h, 330 + k, lantern=False, size=(.34, .56)); lightcap(x - CX, y - CY, C_TOP + h - .02, .11 + .05*q, SAND*.62, 'HeroStone')
    for k, (x, y, c) in enumerate(((-709.6, -697.2, 1), (-712.0, -701.8, 0), (-708.6, -703.0, 1), (-700.4, -707.8, 1), (-710.6, -693.4, 0), (-702.2, -688.5, 0), (-696.2, -707.6, 0))): lightbox(x - CX, y - CY, C_TOP + .02, .3*k, .8, bool(c), k)
    for x, y in ((-701.6, -691.9), (-697.6, -699.6)): m.boxes([(x - CX, -(y - CY), C_TOP + .55)], (.42, .42, 1.1), 'HeroStone', SAND*.72, .02, turn=.5); m.boxes([(x - CX, -(y - CY), C_TOP + 1.14)], (.56, .56, .10), 'HeroStone', PALE*.80, .02, turn=.5)
def gate_door(u):
    """The pointed door with a wide ring of smooth stones and a wooden lattice over its boards."""
    d = boards(u, .06, 1.35, 2.45, 'brown', .30, 0, False, 1.5)
    def f(o):
        d.fill(); m.around([tuple(v) for v in m.grow(d.poly, .012)], [(0, -.01), (.01, .03), (.26, .03), (.28, -.01)], 0., stone=.4, tone=SAND*.86); lattice(u, .5, 2.0, 1.15, -.255, wood_of('brown')*1.3, .085, 'HeroWood', .012); m.box(u - .85, u + .85, -.30, .12, -.3, .055, tone=PALE*.76, bevel=.02)
    return Opening(d.u, d.z0, d.w, d.h, f, d.poly)
def gasim_hull():
    H = m.hull_prism; P = C_OUT; Z = -3.4, C_TOP + .1; H([P[0], P[1], P[4], P[5]], *Z); H([P[1], P[2], P[3], P[4]], *Z)
    for x, y, q, h in C_DOMES: H([(x - CX + q*.94*cos(v), y - CY + q*.94*sin(v)) for v in np.linspace(0, tau, 9)[:-1]], C_TOP - .4, C_TOP + h*.72)
    w = way(P, 5, 0); a, b = np.array(P[5]), np.array(P[0]); t = (b - a)/w; n = np.array([t[1], -t[0]]); at_ = lambda u, d: tuple(a + t*u + n*d); hc = lambda q: street(q[0] + CX, q[1] + CY) - street(CX, CY); z0 = hc(at_(w - .5, 2.)); H([at_(4.3, 0), at_(4.3, .85), at_(6.3, .85), at_(6.3, 0)], -2.2, C_TOP); H([at_(w - .2, .05), at_(w - .2, 3.4), at_(w + 1.3, 3.4), at_(w + 1.3, .05)], z0 - 1.5, z0 + 4.5)
    n_ = 9; z1 = hc(at_(w - 4., 1.)) - .16; s = (C_TOP - z1)/n_
    for i in range(n_): H([at_(w - .4 - .32*(i + 1), 0), at_(w - .4 - .32*(i + 1), 1.05), at_(w - .4 - .32*i, 1.05), at_(w - .4 - .32*i, 0)], z1 - 1.2, C_TOP - i*s - s + .02)
# --- the underground bath --------------------------------------------------------------------------------------------------------------------------
UX, UY = -466.4, -154.0          # the lane before the way in
U_OUT = [(x - UX, y - UY) for x, y in ((-513.0, -140.7), (-509.8, -153.7), (-494.9, -152.4), (-489.8, -159.6), (-466.6, -156.8), (-467.1, -151.1), (-470.8, -150.7), (-471.8, -149.6), (-479.3, -141.5), (-487.6, -138.9))]; U_TOP = 2.62; IN = 15.5
U_DOMES = ((-489.6, -147.6, 3.45, 2.35), (-497.6, -146.2, 2.15, 1.45), (-503.9, -147.3, 2.5, 1.65), (-483.7, -146.8, 1.25, .8), (-494.2, -150.5, 1.0, .62), (-507.9, -144.4, 1.1, .7))
def ditch():
    """The way in: its two walls, as corners from the lane inwards."""
    a, b = np.array(U_OUT[4]), np.array(U_OUT[5]); e = (b - a)/np.hypot(*(b - a)); n = np.array([-e[1], e[0]])          # n: inwards
    return a, b, e, n, a + e*.75, b - e*.75
def hamam():
    P = U_OUT; hu = lambda q: street(q[0] + UX, q[1] + UY) - street(UX, UY); r = dict(kind='rough', low=.16, high=.30, length=(.22, .66)); L.JOINT[:] = (.009, .012); a, b, e, n, A, B = ditch(); A1, B1 = A + n*IN, B + n*IN; l = np.hypot(*(b - a)); wide = l - 1.5
    with motley(.10, .06), worn.faces(lambda z: z > -1., 79, step=.17, swell=.016, pits=.45):
        for k in range(len(P)):
            if k == 4: continue
            ashlar(P[k], P[(k + 1) % len(P)], -1.8, U_TOP, seed=401 + k, **r)
        ashlar(tuple(a), tuple(A), -1.8, U_TOP, seed=420, **r); ashlar(tuple(B), tuple(b), -1.8, U_TOP, seed=421, **r)
        arch_ = lambda u: recess(u, .75, 1.0, 1.55, .5, (), 'rough', 430, .14, .16, .28, False)
        ashlar(tuple(A), tuple(A1), -1.2, U_TOP, [arch_(4.4), arch_(11.2)], seed=422, **r); ashlar(tuple(B1), tuple(B), -1.2, U_TOP, [arch_(IN - 6.2), small(IN - 2.6, .9, .7, .7)], seed=423, **r); ashlar(tuple(A1), tuple(B1), -1.0, U_TOP, [boards(wide/2, hu(A1*.5 + B1*.5) + .06, 1.05, 1.95, 'teak', .3, 3)], seed=424, **r)
    L.JOINT[:] = (.004, .006); R = [*P[:5], tuple(A), tuple(A1), tuple(B1), tuple(B), *P[5:]]
    coping(R, U_TOP, out=.07, high=.17, deep=.33, closed=True, inner=U_TOP - .15, tone=SAND*.86); [slabs([tuple(v) for v in q], U_TOP + .02, size=(.5, 1.0), row=(.42, .62), seed=440 + i) for i, q in enumerate(([P[0], P[1], P[2], P[9]], [P[2], P[3], A1, B1, P[9]], [P[3], a, A, A1], [B1, B, b, P[6]], [B1, P[6], P[7], P[8], P[9]]))]
    # the floor of the ditch: it climbs with the ground of the game
    with tilt(tuple(B), tuple(B1), hu(B) + .05, hu(B1) + .07, max(hu(A) - hu(B), hu(A1) - hu(B1))/wide) as q: paving(q, wide, seed=441, tone=SAND*.80)
    # ruined walls inside, a rail and the gate
    with side(tuple(A + n*2.2), tuple(B + n*2.2)): m.box(0., 1.15, -.55, 0., -1., 1.25, mat='HeroRough', tone=SAND*.78, bevel=.05); m.box(wide - .75, wide, -.55, 0., -1., .95, mat='HeroRough', tone=SAND*.72, bevel=.05); [m.box(1.15 + .13*i, 1.17 + .13*i, -.30, -.28, .10, 1.10, mat='HeroIron', tone=STEEL, bevel=.002) for i in range(int((wide - 1.9)/.13) + 1)]; m.box(1.15, wide - .75, -.31, -.27, 1.08, 1.13, mat='HeroIron', tone=STEEL, bevel=.004)
    with side(tuple(A), tuple(A1)): board(2.2, 1.5, .7, .95, 'brown', .03); board(3.2, 1.5, .55, .75, 'white', .03); lamp_wall(7.6, 1.75)
    # glass on steel
    o = A + n*.6; m_ = lambda u, d, z: (float((o + n*u + e*d)[0]), -float((o + n*u + e*d)[1]), z); gz = lambda d: U_TOP + .42 + .60*(1 - d/wide); g_ = IN - .6; N_ = 9; WHITE = lin('c9ccca')
    for i in range(N_ + 1): u = g_*i/N_; m.tube([m_(u, -.25, gz(-.25)), m_(u, wide + .25, gz(wide + .25))], .045, 6, 'HeroIron', WHITE); [m.tube([m_(u, d, U_TOP + .02), m_(u, d, gz(d))], .035, 6, 'HeroIron', WHITE) for d in (-.12, wide + .12)]
    for d in (-.2, wide*.33, wide*.66, wide + .2): m.tube([m_(-.1, d, gz(d) + .05), m_(g_ + .1, d, gz(d) + .05)], .03, 6, 'HeroIron', WHITE)
    for x, y, q, h in U_DOMES: bead_dome(x - UX, y - UY, q, U_TOP + .02, h)
    for k, (x, y, s) in enumerate(((-486.0, -151.0, .9), (-500.6, -150.2, .8), (-493.6, -143.2, .8), (-481.2, -149.4, .7))): m.boxes([(x - UX, -(y - UY), U_TOP + .22)], (s, s*1.3, .48), 'HeroRough', SAND*.82, .04, turn=.3*k); m.boxes([(x - UX, -(y - UY), U_TOP + .465)], (s*.55, s*.8, .02), 'HeroDark', np.array(DARK), 0, turn=.3*k)
    q = np.array(P); [bars_on(q[i], q[i + 1], U_TOP + .17) for i in (5, 7, 8)]
def bars_on(a, b, z):
    with side(tuple(a), tuple(b)) as l: bars([(.1, -.2, z), (l - .1, -.2, z)], .75, False)
def hamam_hull():
    H = m.hull_prism; P = U_OUT; a, b, e, n, A, B = ditch(); A1, B1 = A + n*IN, B + n*IN; Z = -1.8, U_TOP + .1; T = tuple
    H([P[0], P[1], P[2], P[9]], *Z); H([P[2], P[3], T(A1), T(B1), P[9]], *Z); H([P[3], T(a), T(A), T(A1)], *Z); H([T(B1), T(B), T(b), P[6]], *Z); H([T(B1), P[6], P[7], P[8], P[9]], *Z)
    H([T(A - e*.2), T(A1 - e*.2), T(B1 + e*.2), T(B + e*.2)][::-1], U_TOP + .40, U_TOP + 1.0)
    for x, y, q, h in U_DOMES: H([(x - UX + q*.94*cos(v), y - UY + q*.94*sin(v)) for v in np.linspace(0, tau, 9)[:-1]], U_TOP - .4, U_TOP + h*.72)
