"""The houses north and west of the sunken court, as photographs from the tower show them (OpenStreetMap w505549056, w1416581100, w624702751, w335253152, w1416581102, w1416581098, w1416581095)."""
from house import *
OX, OY = -508., -385.; q = lambda *P: [(x - OX, y - OY) for x, y in P]
CREAM = lin('b9a98c'); CHALK = lin('b8b3a6')
A = q((-497.2, -385.3), (-485.8, -379.1), (-490.6, -370.4), (-484.5, -366.7), (-485.2, -362.9), (-483.3, -361.4), (-487.8, -354.2), (-492.8, -359.0), (-497.0, -361.9), (-503.8, -365.7), (-499.3, -374.9), (-501.7, -376.0))
B = q((-507.4, -387.5), (-500.2, -384.4), (-504.4, -373.9), (-506.4, -368.4), (-515.8, -365.5), (-514.0, -373.7))
C = q((-527.1, -402.0), (-517.7, -399.0), (-514.5, -393.7), (-520.9, -387.7), (-530.0, -390.9)); D = q((-513.6, -391.3), (-509.2, -385.5), (-515.8, -375.9), (-517.9, -369.7), (-531.3, -374.2), (-527.5, -386.6), (-520.5, -384.1))
E_ = q((-538.7, -406.0), (-527.7, -403.2), (-532.5, -384.4), (-529.6, -383.6), (-531.0, -377.9), (-545.0, -381.4)); G_ = q((-529.2, -419.4), (-518.5, -416.3), (-521.3, -406.3), (-532.1, -409.4)); K = q((-533.9, -426.7), (-527.6, -424.9), (-529.2, -419.4), (-532.1, -409.4), (-538.3, -411.2))
size = lambda P, i: float(np.hypot(P[(i + 1) % len(P)][0] - P[i][0], P[(i + 1) % len(P)][1] - P[i][1]))
def even(P, i, n, what, skip=()): W = size(P, i); return [(W*(j + .5)/n, what(j) if callable(what) else what) for j in range(n) if j not in skip]
def big():
    """Five storeys of cream stone over the court: arches below, a stone bay through three storeys, flat pairs of windows."""
    W = size(A, 0); f = [4.1, 3.6, 3.6, 3.7]; z0 = 4.05; arch = ('shop', 1.55, 2.75, .77); p_ = ('pair', .82, 2.2, 0., .75); w_ = ('win', .95, 2.2, 0., .75)
    F0 = [(1.35, [('door', 1.2, 2.7, .6), w_, w_, w_]), (3.95, [arch, p_, p_, p_]), (6.75, [arch, None, None, ('win', 1.2, 2.3, .6, .7)]), (9.35, [arch, p_, p_, p_]), (11.7, [None, w_, w_, w_])]
    t = town(A, z0, f, {0: F0, 1: even(A, 1, 4, [arch, w_, p_, w_]), 10: even(A, 10, 1, [None, w_, w_, w_]), 11: even(A, 11, 3, [('win', 1., 1.7, .2), w_, w_, w_])}, seed=101, blind=(2, 3, 4, 5, 6, 7, 8, 9), crown=.45)
    with side(A[0], A[1]):          # the stone bay
        u, z1, z2 = 6.75, z0 + 4.1, z0 + 4.1 + 7.2; Q = [(u - 1.35, .0), (u - .8, .85), (u + .8, .85), (u + 1.35, .0)]
        for a, b, w in ((Q[1], Q[2], 1.05), (Q[0], Q[1], .55), (Q[2], Q[3], .55)):
            face(a, b, z1 - .1, z2, [(z1 + .75, w, 2.2), (z1 + 4.35, w, 2.2)])
        for z in (z1 - .28, z1 + 3.44, z2 - .02): plate(Q, z, .2, .09)
    return t
def face(a, b, z0, z1, wins):
    """One face of a stone bay between two points (u, d) of a wall: two jambs, stone between the storeys, panes."""
    a, b = np.array(a, float), np.array(b, float); L_ = np.hypot(*(b - a)); e = (b - a)/L_; n = np.array([-e[1], e[0]]); n = n if n[1] > 0 else -n; ang = atan2(e[1], e[0])
    def bx(t0, t1, zz0, zz1, tone, d0=-.22, d1=0., mat='HeroStone', bev=.008): c = a + e*(t0 + t1)/2 + n*(d0 + d1)/2; m.boxes([(c[0], c[1], (zz0 + zz1)/2)], (t1 - t0, d1 - d0, zz1 - zz0), mat, tone, bev, turn=ang)
    w = wins[0][1]; j = (L_ - w)/2; bx(-.02, j, z0, z1, SAND); bx(L_ - j, L_ + .02, z0, z1, SAND); zs = [z0] + [v for z, _, h in wins for v in (z, z + h)] + [z1]
    for k in range(0, len(zs), 2): bx(j - .001, L_ - j + .001, zs[k], zs[k + 1], PALE*.97, d1=-.012)
    r = np.random.default_rng(int(abs(a[0]*91 + z0*7)))
    for z, w_, h in wins:
        bx(j, L_ - j, z, z + h, DARK, -.21, -.16, 'HeroDark', 0); c = int(r.integers(0, 14)); x, y = (c % 8)/8, (c//8)/4; p0, p1 = a + e*j - n*.15, a + e*(L_ - j) - n*.15; V = np.array([(*p0, z), (*p1, z), (*p1, z + h), (*p0, z + h)]); f = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(V[1] - V[0], V[2] - V[0])@np.array([n[0], n[1], 0])
        m.put('HeroPane', V, np.tile([n[0], n[1], 0.], (4, 1)), f if g > 0 else f[:, ::-1], np.array([(x + .004, y + .004), (x + .121, y + .004), (x + .121, y + .246), (x + .004, y + .246)]), (1., 1., 1.))
        for t0, t1, q0, q1 in ((j, j + .06, z, z + h), (L_ - j - .06, L_ - j, z, z + h), (j, L_ - j, z, z + .06), (j, L_ - j, z + h - .06, z + h), (j, L_ - j, z + h*.7, z + h*.7 + .045)): bx(t0, t1, q0, q1, WOODS[2], -.15, -.10, 'HeroWood', .004)
def plate(Q, z, h, out):
    """A stone plate under or over a bay, standing out a little. Q: points (u, d)."""
    c = np.mean(Q, 0); O = [(x + out*np.sign(x - c[0])*(1 if y < .1 else .7), y + (out if y > .1 else -.02)) for x, y in Q]; n = len(O); T = SAND
    m.put('HeroStone', np.array([(x, y, z + h) for x, y in O]), np.tile([0, 0, 1.], (n, 1)), fan(O, True), np.array(O)/2.2, T); m.put('HeroStone', np.array([(x, y, z) for x, y in O]), np.tile([0, 0, -1.], (n, 1)), fan(O, False), np.array(O)/2.2, T)
    for (x0, y0), (x1, y1) in zip(O[:-1], O[1:]): d = np.array([x1 - x0, y1 - y0]); k = np.array([-d[1], d[0]])/np.hypot(*d); k = k if k@(np.array([(x0 + x1)/2, (y0 + y1)/2]) - c) > 0 else -k; V = np.array([(x0, y0, z), (x1, y1, z), (x1, y1, z + h), (x0, y0, z + h)]); f = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(V[1] - V[0], V[2] - V[0])@np.array([k[0], k[1], 0]); m.put('HeroStone', V, np.tile([k[0], k[1], 0.], (4, 1)), f if g > 0 else f[:, ::-1], np.array([(0, 0), (np.hypot(*d), 0), (np.hypot(*d), h), (0, h)])/2.2, T)
def fan(O, up): return np.array([(0, i, i + 1) if (m.area(O) > 0) == up else (0, i + 1, i) for i in range(1, len(O) - 1)])
def corner_block():
    """The cream house with the blunt end, four storeys, red arched door."""
    p_, w_ = ('pair', .72, 1.95, .1), ('win', .95, 2., .15); f = [3.7, 3.4, 3.4, 3.4]
    town(B, 4.35, f, {0: [(1.7, [('win', 1., 1.9, .5), w_, w_, w_]), (4.0, [('door', 1.3, 2.7, .65), p_, p_, p_]), (6.4, [('win', 1., 1.9, .5), w_, w_, w_])], 1: even(B, 1, 4, lambda j: [('win', 1., 1.9, .5), w_, p_ if j % 2 else w_, w_]), 5: even(B, 5, 4, [('win', 1., 1.7, .2), w_, w_, w_])}, seed=131, blind=(2, 3, 4), crown=.4)
def cafe():
    """One storey of arches with a terrace under vines."""
    n = len(C); t = town(C, 4.6, [3.7], {0: even(C, 0, 4, lambda j: [('door', 1.3, 2.7, .65)] if j == 1 else [('shop', 1.4, 2.5, .7)]), 1: even(C, 1, 2, [('shop', 1.4, 2.5, .7)])}, seed=151, blind=(2, 3, 4), crown=.25)
    P = [tuple(np.array(v)*.94 + np.mean(C, 0)*.06) for v in C]; r = np.random.default_rng(4); c = np.mean(P, 0)
    for i in (0, 1, 2):
        with side(P[i], P[i + 1]) as W: bars([(x, 0., t - .39) for x in np.linspace(0, W, max(2, round(W/2) + 1))], 1.0, True)
    post = [tuple(np.array(v)*.86 + c*.14) for v in P]
    for x, y in post: m.boxes([(x, -y, t + .95)], (.10, .10, 2.7), 'HeroWood', WOODS[2], .01)
    for a, b in zip(post, post[1:] + post[:1]): m.tube([(a[0], -a[1], t + 2.3), (b[0], -b[1], t + 2.3)], .05, 6, 'HeroWood', WOODS[2])
    for k in np.linspace(.08, .92, 9): a, b = np.array(post[0])*(1 - k) + np.array(post[1])*k, np.array(post[4])*(1 - k) + np.array(post[2])*k; m.tube([(a[0], -a[1], t + 2.36), (b[0], -b[1], t + 2.36)], .03, 5, 'HeroWood', WOODS[2])
    k = 2600; w = r.dirichlet(np.ones(5), k); w = w**.5; w /= w.sum(1)[:, None]; xy = w@np.array(post)*1.03 - c*.03; N = r.normal(0, .5, (k, 3)) + [0, 0, .7]; N /= np.linalg.norm(N, axis=1)[:, None]; z = t + 2.42 + .20*r.random(k) - .35*(r.random(k) < .15)*r.random(k); leaves(np.stack([xy[:, 0], xy[:, 1], z], 1), N, .13, r)
    for i in range(4): x, y = c + np.array([cos(i*1.6), sin(i*1.6)])*2.2; m.turned(x, -y, [(.22, t - .39), (.03, t - .35), (.03, t + .32), (.42, t + .33), (.42, t + .37), (.002, t + .37)], 14, flat_sides=False, mat='HeroWood', tone=WOODS[1]); [m.boxes([(x + .65*cos(a), -y - .65*sin(a), t + .05)], (.38, .38, .05), 'HeroWood', WOODS[3], .01, turn=-a) for a in (.4, 2.5, 4.6)]
def others():
    w_, l_ = ('win', .95, 1.75, .15), ('win', .9, 1.5, .1)
    town(D, 5.1, [3.6, 3.4, 3.2], {0: even(D, 0, 2, [l_, w_, w_]), 1: even(D, 1, 4, lambda j: [('door', 1.1, 2.3, .2) if j == 2 else l_, ('bay', 1.9, 2.9) if j == 1 else w_, w_])}, seed=161, blind=(2, 3, 4, 5, 6))
    t = town(E_, 5.0, [3.7, 3.6, 3.5], {0: even(E_, 0, 4, lambda j: [('door', 1.2, 2.4, .3) if j == 1 else l_, ('pair', .7, 1.9, .35), ('pair', .7, 1.9, .35)]), 1: even(E_, 1, 6, lambda j: [l_ if j != 3 else ('door', 1.2, 2.4, .3), ('pair', .7, 1.9, .35), ('win', 1., 1.9, .5)])}, seed=171, coat=CHALK, blind=(2, 3, 4, 5)); tank(*np.mean(E_, 0), t - .39); dish(E_[1][0] - 3., E_[1][1] + 3., t - .39, -1.)
    t = town(G_, 4.0, [3.3, 3.2], {1: even(G_, 1, 3, lambda j: [None if j == 1 else l_, w_]), 2: even(G_, 2, 3, lambda j: [('door', 1.1, 2.3, .2) if j == 1 else l_, w_])}, seed=181, coat=CHALK*1.05, blind=(0, 3)); skylight(*np.mean(G_, 0), t - .39, 1.8, 2.6, .3)
    with side(G_[1], G_[2]) as W: aircon(2., 7.7); aircon(W - 2., 4.6); pipe(.3, 3., t - .2)
    town(K, 4.3, [3.3, 3.2], {3: even(K, 3, 2, lambda j: [('door', 1.1, 2.3, .2) if j else l_, w_]), 4: even(K, 4, 5, lambda j: [l_ if j != 2 else ('door', 1.1, 2.3, .2), ('bay', 1.9, 2.8) if j in (1, 3) else w_])}, seed=191, blind=(0, 1, 2))
def build(): big(); corner_block(); cafe(); others()
def hull():
    H = m.hull_prism
    for I in ((0, 1, 2, 11), (2, 10, 11), (2, 8, 9, 10), (2, 3, 4, 7, 8), (4, 5, 6, 7)): H([A[i] for i in I], 1., 19.9)
    H(B[:4], 1., 19.1); H([B[0], B[3], B[4], B[5]], 1., 19.1); H(C, 1., 9.2); H([D[0], D[1], D[2], D[6]], 1., 16.2); H([D[2], D[3], D[4], D[5], D[6]], 1., 16.2); H([E_[0], E_[1], E_[2], E_[5]], 1., 16.7); H([E_[2], E_[3], E_[4], E_[5]], 1., 16.7); H(G_, 1., 11.4); H(K, 1., 11.7)
