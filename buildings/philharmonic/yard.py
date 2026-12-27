"""What stands round the hall and what the street falls away under: the terrace before the arcade at the back, the wall and the stage house towards the park,
the stairs of the porch, the kerb of the flower bed, bust and flag poles. Heights count as in hall.py, .35 m below the paving at the entrance."""
import numpy as np
from math import sin, cos, pi, tau, hypot
import mason as m, carve as c, land
from mason import boxes, box, flat, tube, rect, arch, lin
from painted import side, turned, rust, string, cornice, skin, deck, pier, bowl
import hall as h, figure
from hall import Y, W, STONE, BROWN, SCALE, IRON, RED, LIFT, GOLD, plainwin, lowarch, wedges, pipe, right, left, YB

GREEN = lin('1f4a34')                       # railings and awnings
SLAB = lin('a7a39b'); T = -6.40             # floor of the terrace
XL, XR, YF = left(YB) - .15, right(YB) + .03, 50.15
S0, S1, YS = -6.4, .6, 45.2                 # the steps down to the drive: between, from
RISER, TREAD, NST = .155, .29, 17
ground = lambda x, y: float(land.land(x, y)) - LIFT


def blind(u, r=.78, s=-8.12):
    """A blind arch with a white rim in the terrace wall."""
    q = arch(u, r, -11., s, 16); flat(m.grow(q, .03), -.14, tone=Y*.96); c.edge(q, [(0, -.18), (0, .012), (.03, .012), (.03, -.05)], 0, tone=W)
    c.edge([(u + r, s), *map(tuple, c.arc((u, s), r, 0, 180, 16)[1:-1]), (u - r, s)], [(-.006, -.05), (-.006, .03), (.03, .055), (.13, .055), (.15, .08), (.20, .08), (.20, -.05)], 0, tone=W, shut=False)
    [h.skin_box(*sorted((u + g*(r - .01), u + g*(r + .34))), s - .22, s + .02, .10) for g in (-1, 1)]; return m.grow(q, .016)


def railing(u0, u1, d, z):
    """Green iron: two rails, upright bars, a ring in every third field."""
    box(u0, u1, d - .018, d + .018, z + .70, z + .735, mat='HeroPaint', tone=GREEN, bevel=0); box(u0, u1, d - .014, d + .014, z + .08, z + .105, mat='HeroPaint', tone=GREEN, bevel=0); box(u0, u1, d - .014, d + .014, z + .56, z + .582, mat='HeroPaint', tone=GREEN, bevel=0)
    n = max(2, round((u1 - u0)/.13)); us = u0 + (np.arange(n) + .5)*(u1 - u0)/n; boxes([(u, d, z + .42) for u in us], (.016, .016, .72), 'HeroPaint', GREEN, bevel=0)
    for u in us[1:-1:3]: t = np.linspace(0, tau, 11); tube(np.stack([u + .055*np.cos(t), 0*t + d, z + .64 + .055*np.sin(t)], 1), .009, 4, tone=GREEN)


def fence(l, d=-.20, z=T, posts=4., bowls=True, ends=(True, True), gap=(0, 0)):
    """A low yellow wall with a white cap, white posts with bowls, green railings between them, as along the bed beside the drive."""
    a, b = gap[0], l - gap[1]; box(a, b, d - .15, d + .15, z - .02, z + .34, tone=Y); box(a - .02*(a == 0), b + .02*(b == l), d - .19, d + .19, z + .33, z + .42, tone=W, bevel=.012); k = max(1, round(l/posts)); us = np.linspace(.20, l - .20, k + 1)
    for i, u in enumerate(us):
        if i in (0, k) and not ends[i > 0]: continue
        pier(u, d, .36, .36, z, z + 1.26, tone=W, over=.045)
        if bowls and l > 3: bowl(u, d, z + 1.255, .36, tone=W)
    for a, b in zip(us[:-1], us[1:]): railing(a + .17, b - .17, d, z + .42)


def gatepost(u, d, z):
    """A yellow post with white panels and a lantern."""
    pier(u, d, .58, .58, z, z + 1.95, tone=Y, over=.06)
    for t in range(4):
        with m.at(u, -d, t): box(-.17, .17, .27, .302, z + .45, z + 1.68, tone=W)
    h.lamp(u, d, z + 1.94, 1.25)


def terrace():
    """Before the arcade: a paved terrace, 2 to 3 m over the drive, on yellow walls with white bands and blind arches; wide steps in the middle."""
    P = [(XR, YB - .02), (XR, YF), (S1, YF), (S1, YS), (S0, YS), (S0, YF), (XL, YF), (XL, YB - .02)]; H = {}
    r = [(0, -11.4, Y)] + rust(-10.74, -6.94, .38) + string(-6.94, .34, .12) + [(0, T - .20, Y), (0, T - .19, W), (.05, T - .18, W), (.05, T - .06, W), (0, T, W)]
    for i in (0, 1, 5, 6):
        a, b = P[i], P[i + 1]; l = hypot(b[0] - a[0], b[1] - a[1])
        with side(a, b): k = max(1, round((l - 1.)/3.9)); H[i] = [blind(.5 + (l - 1.)*(j + .5)/k) for j in range(k)]
        with side(a, b): fence(l, ends=(i == 1, i == 5), gap=(.36*(i == 6), .36*(i == 0)))
    skin(P, r, H, drips=[(-6.94, .14, .7)], caps=True)
    for a, b, x in ((XL, S0, 1), (S1, XR, 2), (S0, S1, 3)):
        y1 = YF if x < 3 else YS; x_, y_ = [np.linspace(p, q, max(1, round((q - p)/1.05)) + 1) for p, q in ((a, b), (YB - .6, y1))]; dy = np.random.default_rng(x)
        for i in range(len(x_) - 1):
            for j in range(len(y_) - 1): m.put('HeroStone', [(x_[i], -y_[j + 1], T), (x_[i + 1], -y_[j + 1], T), (x_[i + 1], -y_[j], T), (x_[i], -y_[j], T)], [(0, 0, 1.)]*4, [[0, 1, 2], [0, 2, 3]], dy.random((1, 2))*5 + np.array([(0, 0), (1, 0), (1, 1), (0, 1)])*.45, SLAB*dy.normal(1, .06))
    with side((S1, YS), (S0, YS)):
        l = S1 - S0
        for i in range(NST): box(-.02, l + .02, -.02 if i == 0 else TREAD*i - .03, TREAD*(i + 1), T - RISER*(i + 1) - .5, T - RISER*(i + 1), mat='HeroStep', tone=STONE*1.05*h.dice.uniform(.94, 1.05), bevel=.012)
        box(-.01, l + .01, -.02, .01, -11.3, T - RISER, tone=STONE*.6, bevel=0)
    for a, b in (((S1, YF - .55), (S1, YS - .1)), ((S0, YS - .1), (S0, YF - .55))):
        with side(a, b): fence(YF - YS - .45, bowls=False, posts=3., ends=(a[1] < YS, a[1] > YS))
    with side((S1 + .31, YF), (S0 - .31, YF)): [gatepost(u, -.27, T) for u in (0, S1 - S0 + .62)]
    # green awnings over three doors of the middle part
    x = 5.75
    for k, w in (('pier', .75), ('arch', 3.1), ('round', 1.7), ('arch', 3.1), ('arch', 3.1), ('round', 1.7), ('arch', 3.1)):
        if k == 'arch': awning(x - w/2, YB + .95)
        x -= w


def awning(x, y, r=1.16, z=-2.50):
    """A quarter of a barrel, dark green."""
    with m.at(x, y, 1): m.solid([(-.02, z + .62), (-.02, z - .55)] + [(.95*sin(a), z - .55 + 1.17*cos(a)) for a in np.linspace(pi/2, .05, 9)], -r, r, 'HeroPaint', GREEN*.9)


def parkwall(el, streetr):
    """The wall of the garden storey towards the park: lines, two white bands, square windows and arched ones below."""
    P = [(el, 40.8), (el - .1, 13.), (el + 3., 13.)]; r = [(0, -10.2, Y)] + rust(-9.9, -4.30, .39) + string(-4.30, .32, .11) + rust(-3.98, .05, .39) + cornice(.05, .55, .32) + [(0, .62, Y), (0, .64, Y)]; H = []
    with side(P[0], P[1]):
        for y in (37.2, 32., 27.6, 22.6, 18.6, 15.): H.append(plainwin(40.8 - y, 1.08, -2.75, -.95, cols=(.5,), bars=(.66,), tone=W*.8)); wedges(40.8 - y, 1.08, -.95)
        for y in (37.2, 32., 27.6): H.append(lowarch(40.8 - y, .92, -6.25, -4.95, .24))
        for y in (24.9, 39.7): pipe(40.8 - y, -10., -.1)
    skin(P, r, {0: H}, drips=[(.05, .16, .8), (-4.3, .12, .6)], caps=True)


def stagehouse(a, b, r):
    """The back of the open-air stage: two windows, a brown wooden bay under a round gable, two little towers with caps on its corners."""
    l = a[1] - b[1]; y = lambda v: a[1] - v; H = []
    with side(a, b):
        for v in (37.35, 26.5): H.append(plainwin(y(v), 1.06, 1.25, 3.0, tone=W*.9)); box(y(v) - .75, y(v) + .75, -.05, .10, 3.12, 3.24, tone=W)
        for u in (.32, l - .32): box(u - .30, u + .30, -.05, .10, h.FLOOR, 3.34, tone=W); box(u - .36, u + .36, -.05, .15, 3.26, 3.40, tone=W)
    skin([a, b], r, {0: H}, caps=True); w = 6.9; o = y(31.95) - w/2; D = .80
    with side(a, b):
        with m.at(o, 0, 0, -7.62):
            h.woodbay(w, 3, d=D); box(-.012, w + .012, -.2, D - .16, 6.42, 6.70, mat='HeroWood', tone=BROWN*.7); box(-.006, w + .006, -.1, D - .20, 6.7, 11.70, mat='HeroWood', tone=BROWN*.6); boxes([(u, D*.5, 6.40) for u in np.linspace(.4, w - .4, 6)], (.16, D*.9, .34), 'HeroWood', BROWN)
            box(-.16, w + .16, -.3, D + .22, 11.72, 11.86, mat='HeroWood', tone=BROWN)
        z = 4.23; R = 3.1; k = w/2; g = np.radians(np.linspace(-46, 46, 15)); A = [(o + k + R*sin(x), z - R*cos(g[0]) + R*cos(x)) for x in g[::-1]]
        m.solid([(A[0][0], z - .02)] + A[1:-1] + [(A[-1][0], z - .02)], D - .55, D + .02, 'HeroStone', Y*1.02); c.edge(A, [(-.14, -.30), (-.14, .06), (-.02, .12), (.05, .12), (.05, -.60)], D, 'HeroWood', BROWN, shut=False)
        for u in (o + .55, o + w - .55):
            d = D - .42; turned(u, d, [(.60, z - .02), (.60, z + .16), (.53, z + .20), (.53, z + 1.12), (.62, z + 1.18), (.70, z + 1.28), (.70, z + 1.34)], 8, True, 'HeroWood', BROWN*1.1)
            for i in range(8):
                x, q = u + .492*cos(i*pi/4), d + .492*sin(i*pi/4)
                with m.at(u, -d, i/2): e = [(.115*cos(t), z + .66 + .27*sin(t)) for t in np.linspace(0, tau, 15)[:-1]]; flat(rect(0, .30, z + .26, z + 1.08), .494, tone=Y*1.02); flat(e, .500, 'HeroPane', lin('3c4650')); c.edge(e, [(0, -.02), (0, .02), (.035, .02), (.035, -.02)], .497, 'HeroWood', BROWN)
            turned(u, d, [(.70, z + 1.33), (.68, z + 1.50), (.56, z + 1.74), (.36, z + 1.92), (.12, z + 2.02), (.05, z + 2.10), (.05, z + 2.22), (.015, z + 2.42)], 8, True, 'HeroRoof', SCALE*1.15)


PX0, PX1, PY1 = -20.05, -12.0, -18.95       # stairs of the porch
def stairs():
    """Red granite steps from the three doors of the porch down into the court, a low yellow wall at their free side."""
    n = 18; z = .38; t = .31; ris = .147
    with side((PX0, PY1), (PX1, PY1)):
        l = PX1 - PX0
        for i in range(n): box(0, l, t*i - .05 if i else -.2, t*(i + 1), z - ris*(i + 1) - .6, z - ris*(i + 1), mat='HeroStep', tone=RED*h.dice.uniform(.93, 1.06), bevel=.01)
        L = t*15.6; f = lambda q: z - ris*(q/t); q = [(-.4, -5.), (-.4, f(0) + .55), (.3, f(0) + .55), (L, f(L) + .50), (L + .45, f(L) + .50), (L + .45, -5.)]
        with m.at(l + .15, 0, 3): m.solid(c.closed(q), -.16, .16, tone=Y); w = q[1:5]; m.solid(c.closed(w + [(a, b + .09) for a, b in w[::-1]]), -.21, .21, tone=W)


BED = [(-10.9, -20.4), (-11.6, -25.0), (-13.4, -31.6), (-12.6, -32.9), (-1.4, -30.7), (.55, -28.9)]
def kerb():
    """A pale stone kerb round the bed before the round hall; it follows the ground."""
    for a, b in zip(BED[:-1], BED[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(l/.8))
        with side(a, b):
            for i in range(n): u0, u1 = l*i/n, l*(i + 1)/n; g = ground(*(np.array(a) + (np.array(b) - a)*(i + .5)/n)); box(u0 + .003, u1 - .003 + .12*(i == n - 1), -.16, .10, g - 1.6, g + .34, tone=SLAB*1.12*h.dice.uniform(.95, 1.05), bevel=.014)


def small():
    """The white bust on its pillar and five flag poles."""
    x, y = -10.3, -28.6; z = ground(x, y)
    with m.at(x, y, 0, z):
        turned(0, 0, [(.40, -1.), (.40, .16), (.33, .20), (.30, .26), (.27, .34), (.25, 1.30), (.30, 1.36), (.34, 1.44), (.34, 1.52)], 20, False, tone=W); cl = figure.Clay((-.52, -.34, -.02), (.52, .42, 1.18), .024); cl.add(figure.egg((0, 0, .10), (.40, .20, .20)), .02); cl.add(figure.limb((0, 0, .20), (0, .02, .50), .155, .125), .07); cl.add(figure.limb((-.24, 0, .16), (.24, 0, .16), .16, .16), .08)
        def hair(at_, clay, s, R): clay.add(figure.egg(at_(0, -.13, .72), np.array([.39, .42, .36])*s, R), .012*s); clay.add(figure.egg(at_(.05, .20, .92), np.array([.27, .15, .10])*s, R), .02*s)
        figure.head((0, .05, .42), .60, cl, (.1, 0, 0), hair, None, 0., 1.1); cl.cut(figure.block((0, 0, -.5), (2, 2, .5)), .01); V, F, N = cl.skin(3600); figure.lay([(V, F, N)], 0, 0, 1.48, 1.05, W, 'HeroStone')
    for i in range(5): x, y = -8.6 + 1.6*i, -28.3 - .35*i; z = ground(x, y); turned(x, -y, [(.055, z - .6), (.055, z + .1), (.045, z + 3.), (.030, z + 7.6), (.05, z + 7.62), (.05, z + 7.70), (.01, z + 7.74)], 8, False, 'HeroPaint', lin('b9bcbd'))


def build(): terrace(); stairs(); kerb(); small()


def hull(H, B):
    B(XL, S0, YB, YF, -10.5, T); B(S1, XR, YB, YF, -10.5, T); B(S0, S1, YB, YS, -10.5, T); [B(a, b, YF - .55, YF + .06, T - .5, T + 1.1) for a, b in ((XL, S0), (S1, XR))]; [B(a, a + .55, YB, YF, T - .5, T + 1.1) for a in (XL, XR - .55)]
    m.hull_ramp(S0, S1, YS, YS + TREAD*NST, -11., T + LIFT, T - RISER*NST + LIFT, 'y'); m.hull_ramp(PX0, PX1, PY1 - .31*18, PY1, -4., .38 - .147*18 + LIFT, .38 + LIFT, 'y')
    B(left(31.9) - .35, -27., 28.5, 35.4, -1.1, 5.2)
