"""The round mall under the flats: the canopy that runs round it like the hull of a boat, the shop fronts in its shade, the entrance hall with two forked columns, the round glass drum with
light rods, the long wall of brown fins to the side street, and the garden on the roof."""
import numpy as np
import shape as S, flats, shops
from towers import inside
from base import *
from shape import DECK, ab

CREAM, BROWN, COAL, SOIL = (.62, .535, .43), (.125, .092, .074), (.022, .022, .026), (.10, .08, .06)
SOFFIT = 13.75
FRONT = Way(S.ARC, smooth=True)              # from the west end to the east end, metres along it as u
EAST = Way([S.SE, S.E1, S.NE]); NORTH = Way([S.NE, S.NW]); WEST = Way([S.NW, S.SW])


def smooth_ring(p, n=3):
    """Rounds a drawn outline off."""
    p = np.asarray(p, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p*.75 + q*.25, p*.25 + q*.75], 1).reshape(-1, 2)
    return p if S.area(p) > 0 else p[::-1]


def canopy():
    """One skin from the glass up over the nose to the garden; it fades out round both corners."""
    a = FRONT.at(np.linspace(2.2, FRONT.long - 2.6, 110), 0.)[:, :2]; e, w = EAST.at(np.array([2.6, 5., 8., 11.]), 0.)[:, :2], WEST.at(WEST.long - np.array([11., 8., 5., 2.6]), 0.)[:, :2]; line = Way(np.vstack([w, a, e]), smooth=True, step=1.1); u = np.linspace(0, line.long, 170); L = line.long
    k = np.clip(np.minimum(u, L - u)/12., 0, 1); k = np.sin(k*np.pi/2)**.8; out = [(-8.5, SOFFIT), (-4., SOFFIT), (-1., SOFFIT + .03), (.5, SOFFIT + .10), (1.6, SOFFIT + .30), (2.7, SOFFIT + .68), (3.5, SOFFIT + 1.12), (4.1, SOFFIT + 1.56), (4.40, SOFFIT + 1.85), (4.46, SOFFIT + 1.97), (4.36, SOFFIT + 2.07), (3.8, S.RIM - .02), (1.2, S.RIM - .01), (-1.8, S.RIM - .01)]
    full = [0., 0., .03, .20, .50, .88, 1.28, 1.56, 1.78, 1.98, 2.09, 2.13, 2.14, 2.14]          # where the nose fades out at both ends the skin stands upright, with even steps
    R = np.stack([line.at(u, z*k + (SOFFIT + f)*(1 - k), d*k if d > 0 else d) for (d, z), f in zip(out, full)], 1); loft(R, 'Plate', CREAM, size=3.4); skin(line, 0, L, SOFFIT, S.RIM - .1, -8.45)
    for j in range(0, 169, 6):                 # the joints between the plates of the nose, halfway between the corners of the skin: on them they would throw their shade on it
        P = (R[j, 3:12] + R[j + 1, 3:12])/2; t = unit(line.at(u[j + 1], 0.) - line.at(u[j], 0.)); c = R[j].mean(0); n = unit(np.cross(np.gradient(P, axis=0), t)); n = n if (n*(P - R[j, 0])).sum() > 0 else -n
        if k[j] > .3: cw.strip(P, np.tile(t, (len(P), 1)), n, ((-.012, .012), (-.02, .004)), mat='Dark', tone=(.10, .095, .085), caps=False)
    x = np.arange(14., L - 12., 3.1); lamp(line, x, SOFFIT + .01, -1.4, .16); lamp(line, x[::2] + .8, SOFFIT + .01, -4.6, .16); rail(line, 3., L - 3., S.RIM, 1.1, 1.15, 1.9)


def wall_box(w, u0, u1, z0, z1, d, mat, tone, wide=1.4, back=1.6): k = w.cut(u0, u1, wide); boxes(w, k[:-1], k[1:], z0, z1, d - back, d, mat, tone, .05, gap=.008); skin(w, u0, u1, z0 + .01, z1 - .01, d - .06)


NAMES = ('SƏDƏF', 'KƏPƏNƏK', 'BADAM', 'LALƏ', 'DURNA', 'TURAC', 'SUMAQ', 'NAR EVİ', 'İPƏK YOLU', 'NARINC'.replace('I', 'İ'), 'MİRVARİ', 'SANDIQ')          # invented


def shopfront(w, u0, u1, z0, z1, d, wide=2.2, light=.8, sign=None):
    """A shop window: clear tall panes with the lit shop painted behind, now and then a large picture in it. sign: a name on the band above."""
    r = cw.rng; glass(w, u0, u1, [z0, z1 - .75, z1], -d, wide, ['room', 'bare'], (1., .97, .90), BLACK, .07, .06, .04, cell=lit(light)); k = w.cut(u0, u1, wide)
    for a, b in zip(k[:-1], k[1:]):
        x = r.random(); m = (a + b)/2
        if x < .16 and b - a > 1.4: poster(w, a + .4, b - .4, z0 + .6, z0 + 2.1, d + .11, int(r.integers(4)), .05)
        elif x < .34: boxes(w, m - .035, m + .035, z0 + .1, z0 + 2.4, d + .06, d + .16, 'Frame', (.4, .38, .34))          # a door handle
    boxes(w, u0, u1, S.FOOT, z0, d - .6, d + .10, 'Stone', (.09, .09, .095))
    if sign: name(w, (u0 + u1)/2, z1 + .10, sign, .34, d + .47)


def front():
    w = FRONT; L = w.long; r = cw.rng
    # west part: a high dark wall with shops, light panels and stone
    for a, b, mat, tone, top in ((1.2, 9., 'Clad', STONE, SOFFIT), (9., 26., 'Stone', COAL, SOFFIT), (26., 40., 'Plate', (.33, .34, .35), SOFFIT)): wall_box(w, a, b, 4.8, top + .1, -1., mat, tone); shopfront(w, a, b, .16, 4.3, -1.25); boxes(w, a, b, 4.28, 4.82, -2.6, -.85, 'Frame', BLACK)
    for a, b, c in ((11.5, 17.2, 0), (18.3, 24., 2), (29.4, 37.2, 1)): poster(w, a, b, 6.6, 11.2, -.80, c)
    for u, t in ((5., 'BADAM'), (17.7, 'TURAC'), (33.3, 'LALƏ')): name(w, u, 5.15, t, .62, -.93, (.78, .77, .73) if u > 10 else (.10, .09, .08))
    # the middle: lower boxes of single shops, above them an open terrace behind a glass rail, short round columns
    kinds = [(40., 49., 'Clad', STONE), (49., 58.5, 'Plate', (.30, .305, .31)), (58.5, 66., 'Stone', COAL), (66., 78., 'Clad', STONE), (78., 87.5, 'Plate', (.38, .38, .37)), (87.5, 95., 'Stone', (.32, .32, .325)), (95., 105.6, 'gold', None)]
    for a, b, mat, tone in kinds:
        a, b = a + .06, b - .06; shopfront(w, a, b, .16, 3.5, -.9); boxes(w, a, b, 3.48, 3.75, -2.4, -.55, 'Frame', BLACK)
        if mat == 'gold':
            skin(w, a, b, 3.7, 9.05, -.75, 'Dark', (.05, .035, .02)); x = np.arange(a + .15, b - .1, .62); boxes(w, x, x + .26, 3.76, 9.04, -.9, -.32, 'Plate', (.42, .30, .16), .12); boxes(w, x + .31, x + .52, 3.9, 8.9, -.74, -.62, 'Glow', (.92, .58, .24)); name(w, (a + b)/2, 5.9, 'NAR EVİ', .62, -.28, (.10, .06, .03)); boxes(w, a, b, 9., 9.2, -2.4, -.30, 'Frame', (.2, .15, .09))
        else:
            wall_box(w, a, b, 3.76, 9.0, -.55, mat, tone, 1.5); boxes(w, a, b, 8.98, 9.2, -2.4, -.48, 'Frame', BLACK); m = a + (b - a)*r.uniform(.3, .6); g = r.uniform(1.6, 2.6)
            if mat != 'Clad': poster(w, m - g, m + g, 4.9, 8.2, -.44, int(a) % 4)
            name(w, (a + b)/2 if mat == 'Clad' else m, 5.6 if mat == 'Clad' else 4.05, NAMES[int(a) % 12], .75 if mat == 'Clad' else .5, -.49, (.10, .09, .08) if mat == 'Clad' else (.80, .79, .76))
    k = w.cut(40., 105.6, 5.); q = [np.concatenate([w.at(k, 0., -.6)[:, :2], w.at(k[::-1], 0., -7.2)[:, :2]])][0]; body(q, 8.6, 9.22, 'Pave', (.42, .40, .37)); rail(w, 40.1, 105.5, 9.2, -.75, 1.1); glass(w, 40., 105.6, [9.2, 12.2, SOFFIT + .05], 7., 2.6, ['room', 'bare'], (.6, .62, .60), BLACK, .08, .08, .05)
    for u in np.arange(44.5, 104., 7.6): p = w.at(np.array([u]), 0., -3.3)[0]; column(p[0], p[1], 9.1, SOFFIT + .05, .48, tone=CREAM); u % 2 > 1 or [boxes(w, u + 2. + i, u + 2.6 + i, 9.2, 9.95, -3.2, -2.5, 'Plate', (.35, .24, .17)) for i in (0., 1.5)]
    # the black shop: a smooth dark band above, a rough black panel, a row of black ribs over the lit windows
    band(w, 105.6, 140.2, 8.7, SOFFIT + .08, -2.6, -.55, 'Plate', (.020, .022, .029), 5.6, .03, .004); boxes(w, 105.6, 107., .1, 8.72, -2.6, -.75, 'Stone', COAL); kk = w.cut(107., 119.7, 2.12); [boxes(w, kk[:-1], kk[1:], z, z + 1.44, -2., -.20, 'Plate', (.040, .039, .039), .14, gap=.006) for z in np.arange(.5, 8.6, 1.46)]; boxes(w, 107., 119.7, S.FOOT, .5, -2., -.24, 'Stone', COAL)
    skin(w, 119.7, 140.2, 3.4, 8.72, -.80, 'Stone', (.016, .016, .018)); x = np.arange(119.9, 140.1, .56); s = r.random(len(x)); boxes(w, x, x + .30, 3.45, 8.68, -.9, -.28 + .07*np.sin(np.arange(len(x))*1.7), 'Frame', np.where((s > .72)[:, None], (.075, .075, .08), (.028, .028, .031))); boxes(w, 119.7, 140.2, 3.2, 3.5, -2.6, -.30, 'Frame', COAL); shopfront(w, 119.7, 140.2, .16, 3.22, -1.0, 2.6, .95); name(w, 131.5, 5.9, 'SƏDƏF', 1.05, -.16, (.86, .86, .84)); name(w, 113.4, 1.3, 'SƏDƏF', .34, -.17, (.72, .72, .70)); boxes(w, 119.6, 119.74, 3.5, 8.7, -.6, -.22, 'Glow', (.40, .22, .10))
    entrance(w); drum(w)
    k = w.cut(0., L, 4.); q = np.concatenate([w.at(k, 0., .5)[:, :2], w.at(k[::-1], 0., -9.4)[:, :2]]); body(q, S.FOOT, .06, 'Pave', (.44, .42, .39), size=3.2)


def entrance(w):
    """The hall stands eight metres back: a high wall of clear glass held by glass fins, a band of doors, lights in the ceiling, two forked columns before it."""
    a, b, back = 140.2, 154.2, 8.; p = w.at(np.array([a + .012, b - .012]), 0., -back)[:, :2]; o = w.at(np.array([a + .012, b - .012]), 0., -.6)[:, :2]; G = Way([p[0], p[1]]); n = round(G.long/1.45); Z = [3.1, 5.6, 8.1, 10.6, SOFFIT + .05]; glass(G, .015, G.long - .015, [.12, 2.95], 0., G.long/8, 'bare', (.75, .72, .66), BLACK, .09, .10, .03, .001, .3); boxes(G, 0, G.long, 2.92, 3.2, -.6, .55, 'Frame', (.07, .07, .075))
    A = np.linspace(0, G.long, n + 1); f = flat(G, 0.); r = cw.rng; lt.panes(f, A, Z[:-1], Z[1:], tone=(1., .90, .72), even=.05, tilt=.001, cell=lambda i, j, c: np.where((i*7 + j*3) % 5 > 0, 21, i*5 % 12)); skin(G, 0, G.long, 0., SOFFIT, -.3, 'Dark', (.05, .04, .03)); sticks(G, A[1:-1], .035, 3.15, SOFFIT, .0, .42, 'Glass', (.55, .62, .62)); [bars(G, 0, G.long, z - .02, z + .02, -.05, .03, 'Frame', BLACK) for z in Z[1:-1]]
    for i, x in enumerate((3.6, 7.6, 11.6)):   # round doors
        if x < G.long - 1: c = G.at(np.array([x]), 0., .5)[0]; tube([(c[0], c[1], .06), (c[0], c[1], 2.9)], 1.35, 'Glass', (.60, .58, .54), 20); tube([(c[0], c[1], 2.5), (c[0], c[1], 2.95)], 1.42, 'Frame', (.08, .08, .085), 20); [tube([(c[0] + 1.37*np.cos(t), c[1] + 1.37*np.sin(t), .06), (c[0] + 1.37*np.cos(t), c[1] + 1.37*np.sin(t), 2.6)], .045, 'Frame', (.10, .10, .105), 6) for t in np.arange(8)*np.pi/4]
    for q, s, tone in ((Way([o[0], p[0]]), 1, (.030, .030, .034)), (Way([p[1], o[1]]), -1, (.10, .095, .09))): k = q.cut(0, q.long, 1.5); boxes(q, k[:-1], k[1:], .06, SOFFIT + .05, -.5, .0, 'Stone', tone, .05, gap=.005)
    side_ = Way([o[0], p[0]]); m = side_.long
    for i in range(16): u0 = r.uniform(.4, m - 1.5); z = r.uniform(.8, 11.); boxes(side_, u0, u0 + r.uniform(.5, 1.3), z, z + .05, .0, .05, 'Glow', (.60, .58, .52))
    k = np.linspace(.2, 1., 5); [lamp(w, np.linspace(142., 152.5, 5), SOFFIT + .01, -d, .18) for d in (2.6, 5.2)]
    for u in (142.7, 152.5):                   # a round trunk that forks into two arms under the canopy
        c = w.at(np.array([u - 2.75, u, u + 2.75]), 0., np.array([.6, 1.1, .6])); x, y = c[1][:2]; tube([(x, y, S.FOOT), (x, y, 9.7)], .50, 'Plate', CREAM, 22); tube([(x, y, 9.68), (x, y, 9.80)], .53, 'Plate', CREAM, 22)
        for e in (0, 2): d = c[e][:2] - c[1][:2]; tube([(x + d[0]*t, y + d[1]*t, 9.5 + (SOFFIT + .3 - 9.5)*t) for t in (.04, .3, .65, 1.)], [.40, .40, .42, .46], 'Plate', CREAM, 18)


def drum(w):
    """The round shop at the corner: three floors of curved glass between two ledges, a frame of thin light rods before it."""
    L = w.long; pts = np.vstack([w.at(np.linspace(154.2, L - 4.4, 9), 0., -.6)[:, :2], EAST.at(np.array([3.4, 5.4]), 0., -.15)[:, :2]]); D = Way(pts, smooth=True, step=.5); M = D.long; wide = M/16
    for z0, z1, back, kind, t in ((.14, 3.5, .35, 'room', (.80, .74, .62)), (4.5, 9.4, .12, 'bare', (.86, .94, .95)), (10.6, SOFFIT + .05, .12, 'bare', (.86, .94, .95))): glass(D, 0, M, [z0, z1], back, wide, kind, t, (.10, .11, .115), .07, .07, .04, .0012, .25, cell=lit(.95) if kind == 'room' else None)
    for z0, z1, d, t in ((3.4, 4.55, .16, (.20, .235, .25)), (9.35, 10.65, .14, (.23, .265, .28))): band(D, 0, M, z0, z1, -.5, d, 'Plate', t, wide, .03, .004); band(D, 0, M, z0 + .32, z1 - .32, -.45, d - .05 + .07, 'Frame', (.10, .11, .12), 40., 0., 0.)
    boxes(D, 0, M, S.FOOT, .15, -.8, .12, 'Stone', (.09, .09, .095)); name(D, M*.60, 8.3, 'DURNA', 1.15, .60, (.80, .84, .84), upright=True); r = np.random.default_rng(77); pink = lambda n: np.array((1., .66, .84))*r.uniform(.75, 1., (n, 1))
    x = np.arange(.25, M - .2, .52); n = len(x); z = r.uniform(2.6, 9.5, n); h = r.uniform(1.4, 6.4, n); boxes(D, x, x + .032, z, np.minimum(z + h, 13.4), .42, .475, 'Neon', pink(n)); z2 = r.uniform(2., 8., n); boxes(D, x[::2] + .25, x[::2] + .28, z2[::2], z2[::2] + h[::2]*.5, .42, .475, 'Neon', pink(len(x[::2])))
    n = 34; a = r.uniform(.2, M - 2.8, n); q = r.uniform(3.2, 13.2, n); boxes(D, a, a + r.uniform(.7, 2.6, n), q, q + .038, .49, .545, 'Neon', pink(n)); [boxes(D, u, u + .03, 3., 13.5, .47, .49, 'Frame', (.12, .12, .125)) for u in np.linspace(.3, M - .3, 9)]
    for z in (4.6, 9.3, 13.1): boxes(D, np.linspace(.3, M - .3, 9), np.linspace(.3, M - .3, 9) + .03, z, z + .04, .1, .49, 'Frame', (.12, .12, .125))


def long_wall(w, u0, u1, seed, first=0.):
    """Shops between stone piers, a grey band, a row of windows, and above a coat of upright brown plates of many widths."""
    r = np.random.default_rng(seed); n = round((u1 - u0)/10.2); P = np.linspace(u0, u1, n + 1); skin(w, u0, u1, 10.2, 15.7, -.35, 'Dark', (.03, .027, .025)); half = .65
    clad = flats.clad
    for i, p in enumerate(P): a, b = max(p - half, u0), min(p + half, u1); clad(w, a, b, [S.FOOT, 5.2], [5.2, 10.32], -1.2, .16, STONE)
    for a, b in zip(P[:-1], P[1:]):
        a, b = a + half, b - half; shopfront(w, a, b, .16, 4.4, -.5, (b - a)/4, .85, NAMES[r.integers(12)]); boxes(w, a, b, 4.38, 5.0, -1., -.05, 'Frame', (.09, .095, .10)); band(w, a, b, 5.0, 6.05, -1., -.08, 'Plate', (.135, .15, .165), 2.95, .04, .006); x = r.random(); c = np.linspace(a, b, 5)
        if x < .28: boxes(w, a, b, 6.05, 10.3, -.7, -.30, 'Frame', BLACK); boxes(w, c[:-1], c[1:], 6.15, 10.2, -.4, -.24, 'Plate', (.55, .57, .585), .03, gap=.02)
        else: glass(w, a, b, [6.05, 10.3], .42, (b - a)/6, 'room', (.62, .64, .62) if x < .8 else (.95, .84, .66), BLACK, .07, .10, .06, cell=(lambda i, j, c: c*0 + HALL) if x > .8 else None)
        boxes(w, a, b, 10.28, 10.5, -.9, .05, 'Clad', STONE)
    u = u0
    while u < u1 - .3:                          # the plates
        g = r.uniform(.42, 1.15); e = min(u + g, u1); hi = 15.7 - (0 if r.random() < .8 else r.uniform(.1, .5)); lo = 10.75 - r.uniform(0, .55); out = r.uniform(.30, .52); boxes(w, u, e, lo, hi, .02, out, 'Plate', np.array(BROWN)*r.uniform(.72, 1.35), 0.); gap = r.uniform(.22, .62)
        if e + gap < u1: boxes(w, e + .02, e + gap - .02, 10.9, 15.3, -.3, .03, *(('Clad', STONE) if r.random() < .30 else ('Frame', (.035, .035, .04))))
        u = e + gap
    boxes(w, u0, u1, 10.5, 10.92, -.9, .02, 'Clad', STONE); boxes(w, u0, u1, 15.25, S.RIM + .02, -1.9, .10, 'Plate', (.16, .135, .12)); rail(w, u0 + .1, u1 - .1, S.RIM + .02, -.5, 1.1, 2.4)


def north_wall():
    """The side to the back street: stone, doors for goods, a row of small windows."""
    w = NORTH; L = w.long; r = np.random.default_rng(8); c = np.arange(7., L - 5., 9.4); wide = 1.7; clad = flats.clad; marks = [0.] + [x for q in c for x in (q - wide, q + wide)] + [L]
    for a, b in zip(marks[::2], marks[1::2]): clad(w, a, b, [S.FOOT, 6.], [6., S.RIM - .1], -2., 0., BEIGE)
    for q in c:
        a, b = q - wide, q + wide; clad(w, a, b, [4.2, 10.4], [7.4, S.RIM - .1], -2., 0., BEIGE); clad(w, a, b, S.FOOT, .1, -2., 0., BEIGE); glass(w, a, b, [7.4, 10.4], .3, 1.14, 'room', (.6, .64, .65), BLACK, .07, .04)
        if r.random() < .5: k = np.arange(.1, 4.2, .28); boxes(w, a, b, k, k + .27, -.6, -.22, 'Frame', (.24, .25, .26))
        else: shopfront(w, a, b, .16, 4.2, -.3, 1.14, .3)
    boxes(w, 0, L, S.RIM - .12, S.RIM + .75, -.4, .06, 'Clad', PALE_)


PALE_ = (.62, .565, .48)
# the garden, drawn after the air photograph of 2019 (README.md)
LAWNS = [[(-128., 64.2), (-121.2, 61.0), (-115.1, 59.2), (-113.2, 53.4), (-113.4, 48.4), (-125., 59.6)], [(-111.0, 60.9), (-102.4, 63.6), (-97.7, 60.9), (-99.5, 53.1), (-94.5, 42.6), (-97.6, 40.2), (-104.7, 44.7), (-102.4, 52.4), (-104.2, 58.1)], [(-97.4, 55.4), (-91.4, 58.1), (-83.5, 53.3), (-77.3, 46.6), (-71.2, 46.9), (-67.1, 39.1), (-61.1, 37.4), (-44.8, 38.0), (-38.6, 37.3), (-37.4, 34.6), (-41.4, 33.), (-55.7, 32.2), (-63.6, 33.), (-75.2, 35.2), (-89.1, 37.8), (-91.4, 43.3), (-96.4, 47.9)], [(-91.7, 60.5), (-85.5, 63.4), (-85.4, 57.0)], [(-91.3, 65.0), (-87.2, 72.7), (-76.9, 72.5), (-74.9, 67.8)],
    [(-77.7, 66.4), (-66.5, 69.8), (-46.8, 70.7), (-36.8, 67.5), (-32.5, 72.9), (-33.3, 79.2), (-45.5, 80.3), (-59.7, 76.8)], [(-40.2, 62.0), (-37.5, 64.2), (-34.2, 61.4), (-35.3, 59.4), (-39.0, 58.8)], [(-31.4, 59.7), (-25.2, 63.5), (-13.5, 65.1), (-12.7, 68.9), (-4.2, 71.5), (1.3, 67.4), (2.9, 61.9), (-2.3, 55.6), (-6.6, 58.0), (-11.6, 55.7), (-12.8, 50.5), (-9.5, 45.9), (-12.4, 41.9), (-24.5, 37.2), (-27.2, 38.8), (-24.4, 47.8), (-24.2, 53.4), (-27.5, 57.1)], [(-29.4, 70.5), (-20.3, 73.9), (-9.2, 76.0), (1.9, 78.3), (7.6, 74.), (9.6, 65.2), (7.6, 57.4), (-0.2, 49.6), (-2.3, 51.8), (4.0, 59.9), (3.8, 66.8), (-1.9, 72.1), (-13.0, 70.7), (-22.7, 66.5), (-27.6, 66.6)]]
REDS = [[(-85.8, 48.1), (-82.7, 51.7), (-80.8, 49.2), (-82.5, 44.3), (-80.2, 36.), (-83.1, 36.), (-85.3, 40.3)], [(-32.1, 56.6), (-27.7, 57.7), (-23.9, 53.4), (-23.7, 46.9), (-27.0, 40.9), (-27.9, 42.8), (-27.0, 50.5)], [(-77.8, 41.0), (-75.5, 42.6), (-73.3, 37.7), (-76.4, 37.0)], [(-76.0, 67.6), (-71.7, 68.9), (-69.7, 67.2), (-74.3, 66.5)], [(-52.0, 68.3), (-44.0, 69.0), (-43.1, 66.9), (-50.1, 66.1)]]
POOL = [(-82.6, 61.4), (-76.1, 62.4), (-63.1, 63.0), (-51.6, 62.7), (-42.8, 63.0), (-41.9, 60.8), (-51.7, 58.2), (-61.9, 57.5), (-72.7, 58.3), (-78.4, 58.4)]
LOUNGE = [(-83.6, 57.8), (-78.8, 58.1), (-72.9, 57.9), (-61.9, 57.1), (-51.6, 57.8), (-41.8, 60.4), (-40.9, 57.5), (-51.6, 53.2), (-64.0, 52.6), (-74.0, 53.8), (-81.5, 56.2)]
SQUARE = [(-69.2, 44.1), (-62.0, 47.4), (-50.3, 49.6), (-41.3, 50.5), (-39.1, 41.3), (-43.1, 38.9), (-49.1, 39.6), (-58.0, 41.2), (-61.3, 38.8), (-66.4, 39.9)]
TREES = [(-120.8, 64.4), (-105.5, 66.8), (-97.9, 68.0), (-84.7, 74.8), (-80.2, 70.4), (-62.3, 71.6), (-41.5, 71.5), (-46.6, 86.9), (-25.1, 71.6), (-15.2, 73.6), (4.6, 70.4), (6.0, 60.6), (-60.0, 46.2), (-51.4, 48.2), (-47.7, 51.9), (-59.1, 36.), (-75.6, 45.2), (-92.2, 46.5), (-15.7, 48.2), (-87.1, 44.6), (-74.5, 40.4), (-35.8, 76.0)]


def garden():
    r = cw.rng; k = np.linspace(1.6, FRONT.long - 1.6, 90); edge_ = np.vstack([FRONT.at(k, 0., -1.5)[:, :2], EAST.at(np.array([1.6, 20.74, EAST.long - .8]), 0., np.array([-1.5, -1.5, -1.5]))[:, :2], WEST.at(np.array([.8, WEST.long - 1.6]), 0., -1.5)[:, :2]]); body(edge_, SOFFIT + .07, DECK, 'Plate', (.5, .47, .42), 'Pave', (.50, .47, .43), size=3.2)
    for i, q in enumerate(LAWNS): p = smooth_ring(q); body(p, DECK - .05, DECK + .13 + .009*i, 'Plate', (.55, .53, .49), 'Roof', (.060, .105, .030)); [lump(x, y, DECK + .12, r.uniform(.5, 1.1), r.uniform(.6, 1.3), np.array((.05, .085, .03))*r.uniform(.8, 1.5), 7, 4) for x, y in p[::9] + r.normal(0, .15, p[::9].shape)*0]
    for q in REDS:
        q = np.array(q); lo, hi = q.min(0), q.max(0); m = r.uniform(lo, hi, (int(np.prod(hi - lo)*1.1), 2)); m = m[inside(q, m)]; [lump(x, y, DECK + .1, r.uniform(.5, .85), r.uniform(.7, 1.15), np.array((.20, .035, .030))*r.uniform(.6, 1.5), 7, 4) for x, y in m]
    body(smooth_ring(SQUARE, 2), DECK - .05, DECK + .05, 'Pave', (.42, .31, .29)); p = np.array(LOUNGE); body(p, DECK - .05, DECK + .45, 'Pave', (.52, .50, .47)); p = np.array(POOL); body(p, DECK - .05, DECK + .62, 'Stone', (.40, .40, .40)); m = p.mean(0); body(m + (p - m)*.955, DECK, DECK + .66, 'Glass', (.22, .62, .72))
    a = Way([(-79., 56.4), (-73.5, 54.9), (-64., 53.6), (-52., 54.2), (-43., 58.2)], smooth=True); boxes(a, 0, a.long, DECK + 2.75, DECK + 2.95, -2.6, -2.45, 'Plate', WHITE, back=True) ; boxes(a, 0, a.long, DECK + 2.75, DECK + 2.95, .1, .25, 'Plate', WHITE, back=True); x = np.arange(.3, a.long, .8); boxes(a, x, x + .10, DECK + 2.78, DECK + 2.92, -2.45, .1, 'Plate', WHITE, back=True); x = np.arange(.4, a.long, 4.6); [boxes(a, x, x + .14, DECK + .4, DECK + 2.76, d, d + .14, 'Plate', WHITE, back=True) for d in (-2.59, .1)]; x = np.arange(1.2, a.long - 1, 2.3); boxes(a, x, x + .75, DECK + .45, DECK + .75, -2.1, -.3, 'Plate', (.68, .66, .62), .06, back=True)
    for x, y in ((-108.5, 54.9), (-7.3, 52.3)):   # the two round lights over the halls: a white ring wall with glass inside
        tube([(x, y, DECK - .05), (x, y, DECK + 1.15), (x, y, DECK + 1.25)], [3.5, 3.5, 3.3], 'Plate', WHITE, 34); tube([(x, y, DECK + 1.2), (x, y, DECK + 1.32)], 2.6, 'Glass', (.40, .46, .48), 30)
        t = np.linspace(.6, 4.4, 26); b = Way(np.column_stack([x - 6.*np.cos(t), y + 6.*np.sin(t)])[::-1], smooth=True); band(b, 0, b.long, DECK - .05, DECK + .55, -.25, .25, 'Plate', WHITE, 1.2, .01, 0.)
    q = np.array([(-36.4, 47.2), (-34.0, 49.4), (-29.9, 48.7), (-28.9, 46.3), (-32.8, 45.4)]); q = smooth_ring(q, 2); body(q, DECK - .05, DECK + .7, 'Plate', WHITE); m = q.mean(0); body(m + (q - m)*.8, DECK, DECK + .74, 'Roof', (.06, .10, .035))
    for i, (x, y) in enumerate(TREES): (leafy if x > -16 or y < 47 else lambda *a, pot: tree(*a, pot))(x, y, DECK + .1, r.uniform(3.4, 6.2) if i not in (4, 14) else 7., r.uniform(1.4, 2.4), np.array((.055, .10, .035))*r.uniform(.8, 1.3) if i not in (5, 6, 13, 18) else np.array((.17, .19, .035)), **({} if x > -16 or y < 47 else {'pot': i % 3 == 0}))
    for x, y, h, r_ in ((-14.2, 46.4, 3.4, 2.3), (-10.4, 47.2, 4.2, 2.5), (-6.6, 50.2, 3.3, 2.2), (-2.4, 53.4, 2.9, 1.9), (-88., 40.6, 3.6, 2.1), (-99.5, 45.8, 4.4, 1.9), (-70.6, 37.2, 3.2, 1.8), (-38.4, 35.2, 3.0, 1.7), (-24.6, 39.8, 3.8, 1.9)): leafy(x, y, DECK + .1, h, r_, (.045, .062, .026))          # dark pines and bushes that look over the rail
    for x, y in ((-64.5, 43.), (-62.5, 41.), (-56., 45.), (-46., 44.), (-44., 41.5), (-52.5, 43.)): body(np.array([(x, y), (x + 1.8, y), (x + 1.8, y + .8), (x, y + .8)]), DECK, DECK + .45, 'Plate', (.16, .03, .035) if x > -50 else (.66, .64, .60))
    for a0, a1, b0 in ((-57.8, -34.4, 6.), (-116.5, -89.5, 18.)):          # the gardens between the houses, a path winds through each
        t = np.linspace(b0, 132.6, 60); mid = (a0 + a1)/2 + 4.4*np.sin((t - b0)/17.); W = 1.25; L = ab(0, 0); left = np.array([ab(a, b) for a, b in zip(mid - W, t)]); right = np.array([ab(a, b) for a, b in zip(mid + W, t)]); l0 = np.array([ab(a0 + 2.4, b) for b in t]); r0 = np.array([ab(a1 - 2.4, b) for b in t]); body(np.vstack([l0, left[::-1]]), DECK - .05, DECK + .16, 'Plate', (.5, .48, .45), 'Roof', (.050, .088, .028)); body(np.vstack([right, r0[::-1]]), DECK - .05, DECK + .16, 'Plate', (.5, .48, .45), 'Roof', (.050, .088, .028))
        for b in np.arange(b0 + 4, 130., 5.2):
            i = int(np.argmin(np.abs(t - b)))
            for lo, hi in ((a0 + 3.6, mid[i] - 2.4), (mid[i] + 2.4, a1 - 3.6)):
                x = r.uniform(lo, hi)
                if r.random() < .55: tree(*ab(x, b), DECK + .1, r.uniform(3.4, 6.5), r.uniform(1.4, 2.4), np.array((.045, .085, .03))*r.uniform(.8, 1.4))
                [lump(*ab(r.uniform(lo, hi), b + r.uniform(-2, 2)), DECK + .1, r.uniform(.5, 1.1), r.uniform(.6, 1.4), np.array((.05, .085, .03))*r.uniform(.7, 1.5), 7, 4) for _ in range(2)]




def core():
    """The dark body behind the fronts."""
    k = np.linspace(1., FRONT.long - 1., 60); u = k; back = np.where((u > 139.) & (u < 155.5), 8.5, np.where((u > 38.) & (u < 107.), 7.4, 2.5)); a = FRONT.at(k, 0., -back)[:, :2]; low = FRONT.at(k, 0., -np.where((u > 139.) & (u < 155.5), 8.5, 2.5))[:, :2]; rest = np.vstack([EAST.at(np.array([7., 20.7, EAST.long]), 0., np.array([-1.1, -1.1, -1.1]))[:, :2], NORTH.at(np.array([1.1, NORTH.long - 1.1]), 0., -1.1)[:, :2], WEST.at(np.array([WEST.long - 3.]), 0., -1.1)[:, :2]]); body(np.vstack([a, rest]), 8.998, SOFFIT + .3, 'Dark', (.02,)*3); body(np.vstack([low, rest]), S.FOOT, 9.0, 'Dark', (.02,)*3)


def build():
    S.use('PortBakuMall'); core(); canopy(); front(); long_wall(EAST, 5.3, EAST.long - .013, 21); long_wall(WEST, .013, WEST.long - 1.2, 22); north_wall(); garden(); flats.build(); shops.build()


def hull():
    out = flats.hull(); k = np.array([1., 20., 40., 60., 80., 100., 120., 139.5]); f = lambda u, d: FRONT.at(np.asarray(u, float), 0., d)[:, :2]
    Q = lambda b, d: np.array([ab(b[0], d[0]), ab(b[1], d[0]), ab(b[1], d[1]), ab(b[0], d[1])]); arc = f(k, -.6)
    out.append((np.vstack([arc, f([140.2], -8.), f([154.2], -8.), EAST.at(np.array([20.7]), 0.)[:, :2], WEST.at(np.array([WEST.long - 2.]), 0.)[:, :2]]), S.FOOT, S.RIM)); out.append((np.vstack([f([154.2, 160., 166.], -.6), EAST.at(np.array([3., 20.7]), 0.)[:, :2], f([154.2], -8.)]), S.FOOT, S.RIM))
    out.append((np.array([WEST.at(np.array([WEST.long - 2.]), 0.)[0, :2], S.E1, S.NE, S.NW]), S.FOOT, S.RIM))
    for a, b in zip((1., 40., 80., 120., 145.), (40., 80., 120., 145., 170.)): out.append((np.vstack([f(np.linspace(a, b, 5), 4.3), f([b, a], -1.)]), SOFFIT + .5, S.RIM + .9))
    for u in (142.7, 152.5): c = FRONT.at(np.array([u]), 0., 1.1)[0, :2]; out.append((c + np.array([(np.cos(t), np.sin(t)) for t in np.arange(8)*np.pi/4])*.5, S.FOOT, SOFFIT + .6))
    return out + shops.hull()
