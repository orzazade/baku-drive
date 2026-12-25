"""The Pearl cafe on the boulevard: a thin concrete shell of eight petals. Every petal is a tall arch that leans out over its rim; between the
petals the shell runs down to a narrow foot. It stands on a round white terrace over a low stone foot with a shaded groove. The tips and the feet are the map's."""
from base import *

W, W2, W3 = paint('efece5'), paint('dcd6ca'), paint('c4bcad'); RAW, RIM = paint('b3a893'), paint('cdc1aa')
STEP, STEP2 = paint('8f8b84'), paint('9a968e'); DARK, FR = paint('2c2f33'), paint('4a4e52'); GR = paint('a5a39c'); SHADE = paint('77746d'); SEA = [glaze(k) for k in ('3a4a52', '42535b', '354650')]
T = 2.45                                               # the terrace floor
H, MID = 6.6, 4.5                                      # tip and middle of the shell over it
IN, OUT, THICK = 7.55, 11.35, .16                      # how far the feet and the tip of a petal stand from the middle; the shell itself
HALF = pi/8; TERRACE = 11.7

def shell_at(u, p, low=0.):
    """A petal: u runs from the middle to the rim, p from one foot (-1) over the top (0) to the other (1)."""
    c = 1 - p*p; d = u*(IN + (OUT - IN)*c); valley = MID*(1 - u**1.45); ridge = MID + (H - MID)*u**1.8
    return d*tan(HALF)*p*(IN/(IN + (OUT - IN)*c))**.55, -d, T + valley + (ridge - valley)*c - low + .02

def petal():
    us, ps = [i/9 for i in range(10)], steps_(-1, 1, 18)
    for u, v in zip(us, us[1:]):
        for p, q in zip(ps, ps[1:]):
            for k, low, up in ((W, 0., 1), (RAW, THICK, -1)):
                f = [shell_at(a, b, low + .1*a*(low > 0)) for a, b in ((u, p), (v, p), (v, q), (u, q))]; f = f[1:] if u == 0 else f; m.face(k, *(f if up > 0 else f[::-1]))
    a, b = [shell_at(1, p) for p in ps], [shell_at(1, p, THICK + .1) for p in ps]
    for i in range(len(ps) - 1): fit(RIM, [a[i], b[i], b[i + 1], a[i + 1]], (0, -1, .1))

def build(ring):
    n = 64
    # the low foot: a stone wall, a shaded groove, and the thick white edge of the terrace over it
    ring_(W2, TERRACE - .4, -3., TERRACE - .4, .85, n); ring_(W, TERRACE - .4, .85, TERRACE - 1.1, .85, n)
    ring_(SHADE, TERRACE - 1.1, .85, TERRACE - 1.1, 1.45, n)
    for i in range(32):
        with frame(0, 0, tau*i/32):
            with frame(0, -TERRACE + 1.1): slab(W3, 0, 0, .85, .3, .6, .3)
    ring_(W3, TERRACE - 1.1, 1.45, TERRACE, 1.45, n); ring_(W, TERRACE, 1.45, TERRACE, T + .24, n)
    ring_(W, TERRACE, T + .24, TERRACE - .22, T + .24, n); ring_(W2, TERRACE - .22, T + .24, TERRACE - .22, T, n)
    lid(GR, [((TERRACE - .22)*cos(tau*i/n), (TERRACE - .22)*sin(tau*i/n)) for i in range(n)], T)
    # the dark glass room under the shell
    r = 4.4
    for i in range(16):
        a, b = [(r*cos(tau*(j + .5)/16), r*sin(tau*(j + .5)/16)) for j in (i, i + 1)]
        with edge(a, b):
            w = dist(a, b); quad(SEA[i % 3], -w/2, w/2, T, T + 2.25)
            for x in (-w/2, 0): slab(FR, x, 0, T, .1, 2.25, .08)
            slab(FR, 0, 0, T, w, .15, .09); slab(FR, 0, 0, T + 2.1, w, .15, .09)
    lid(DARK, [(r*cos(tau*(i + .5)/16), r*sin(tau*(i + .5)/16)) for i in range(16)], T + 2.25)
    # eight petals and their feet
    for i in range(8):
        with frame(0, 0, tau*i/8 + HALF):
            petal()
            with frame(0, 0, HALF): box(RIM, 0, -IN/cos(HALF) + .12, T, .62, .5, .42)
    # steps up from the town side
    with frame(0, 0, pi + .3):
        for j in range(8): box(STEP if j % 2 else STEP2, 0, -TERRACE - .15 - .32*(7 - j) + .3, -3., 4.4, .34, 3 + T*(j + 1)/8 + .02*(j == 7), 'u')
        for x in (-2.35, 2.35): prism(W2, rect(x - .16, x + .16, -TERRACE - 2.4, -TERRACE + .1), -3., T*.5, W)
