"""II: the yellow stone house between the tower and the old mill. Broad ribs with a ball on top, narrow ribs between two windows, pale panels under the windows, a stepped pattern under the roof."""
import numpy as np
import curtain as cw, bays, mason
from bays import Way, boxes, panes, field
from shape import *

STONE, PALE, FRAME = np.array([.530, .378, .210]), np.array([.665, .505, .390]), (.095, .100, .100)
FLOORS = [3.4] + [LOW + k*F for k in range(6)]


def ribs(w, u, top, ball=True, wide=1.3):
    """Broad ribs: a flat one, on it a narrower one and two thin ones, a stepped head with a ball."""
    if np.size(u) != 1: [ribs(w, x, top, ball, wide) for x in u]; return
    a = np.array(w.p[0]); t = (np.array(w.p[-1]) - a)/w.long; a = a + t*float(np.ravel(u)[0]); w = Way([a - 2*t, a + 2*t]); u = np.array([2.]); st = lambda a, b, z0, z1, d, k=1.: boxes(w, u + a, u + b, z0, z1, -.42 + d*.3, d, 'Stone', STONE*k, .02, 3.6, own=False); h = wide/2
    st(-h, h, -3., top + .30, .30); st(-h*.52, h*.52, .9, top + .62, .46, 1.02); [st(s*h*.76 - .07, s*h*.76 + .07, .9, top - .5, .40, .97) for s in (-1, 1)]; st(-h - .08, h + .08, -3., .9, .52, .92); st(-h*.40, h*.40, top - 1.9, top - .75, .54, 1.04)
    if ball: p = w.at(u, 0., .02); mason.turned(p[:, 0], -p[:, 1], [(0., top + .6), (.30, top + .6), (.34, top + .74), (.22, top + .80), (.32, top + .94), (.40, top + 1.12), (.40, top + 1.30), (.31, top + 1.49), (.10, top + 1.62), (0., top + 1.64)], 14, mat='Stone', tone=STONE*1.02)


def front(w, marks, top, floors=FLOORS, wide=2.55, narrow=1.05, broad=1.3, ends=(True, True), shops=True, ball=True, foot=0.):
    """A front between the broad ribs at `marks`, two windows in each bay."""
    head = floors[-1] + 3.02; r = cw.rng; ribbed = np.asarray(marks, float); marks = ribbed.copy(); marks[0] += .014; marks[-1] -= .014          # two walls that meet at a corner must not share a plane
    boxes(w, marks[0], marks[-1], -3., .75, -.4, .16, 'Stone', STONE*.86, .02, 3.6, own=False)
    for a, b in zip(marks[:-1], marks[1:]):
        m = (a + b)/2; q = (m - narrow/2 - a - broad/2); c = [a + broad/2 + q/2, b - broad/2 - q/2]; ww = min(wide, q - .30); W = [(x - ww/2, x + ww/2, z + .85, z + 3.0) for x in c for z in floors]
        field(w, a, b, 3.35, head + .05, W, .20, 'Stone', STONE*.97, size=3.6, frame=FRAME, bar=.065, split=(.22, .78) if ww > 1.9 else (.72,), cross=(.27,), cells=range(12, 24), silltone=STONE, sill=.04, glass=(.95, .97, .98))
        for x in c: Z = [3.55, *[z for _, _, lo, hi in W[:len(floors)] for z in (lo - .07, hi + .10)][:-1]]; boxes(w, x - ww/2, x + ww/2, Z[0::2], Z[1::2], -.05, .022, 'White', PALE)          # pale panels under the windows
        boxes(w, m - narrow/2, m + narrow/2, 3.5, head + .3, -.1, .13, 'Stone', STONE*.98, .02, 3.6, own=False); p = Way([w.at(m - 1., 0, 0)[:2], w.at(m + 1., 0, 0)[:2]]); L = 1.
        for k in range(3): boxes(w, m - narrow/2 + .13*k, m + narrow/2 - .13*k, 3.5 - .14*(k + 1), 3.5 - .14*k, -.05, .13 - .001*k, 'Stone', STONE*.95)          # the pointed foot of the narrow rib
        boxes(w, a, b, head + .05, top, -.4, .10, 'Stone', STONE, .02, 3.6, own=False)
        for i, x in enumerate((a + broad/2 + .28, m - narrow/2 - .25, m + narrow/2 + .25, b - broad/2 - .28)): boxes(w, x - .30, x + .30, head + .22 - .004*i, head + .72 + .004*i, .05, .15 + .004*i, 'Stone', STONE*1.03)
        for x in c: boxes(w, x - q*.24, x + q*.24, head + .70, head + 1.05, .05, .17, 'Stone', STONE*1.03)
        boxes(w, m - narrow*.8, m + narrow*.8, head + .30, head + 1.05, .05, .20, 'Stone', STONE*1.03)
        # the ground floor: tall windows in stone, a pale field over them
        sw = min(1.7, q - .3)/2; S = [(x - sw, x + sw, .75, 2.75) for x in c] if shops else []; field(w, a, b, .74, 3.345, S, .30, 'Stone', STONE*.95, frame=FRAME, split=(.5,), cross=(.76,), size=3.6, rare=.35, sill=.07)
        for x in c if shops else (): boxes(w, x - sw - .12, x + sw + .12, 2.744, 3.02, -.05, .12, 'Stone', STONE*1.05)
    ribs(w, ribbed[0 if ends[0] else 1:len(marks) if ends[1] else -1], top, ball, broad); boxes(w, marks[0], marks[-1], top, top + .22 + .004*(w.long < 20) + .004*(top < EAVES), -.55, .20, 'Stone', STONE*1.02, .02, 3.6, own=False)


def build():
    [bays.core([(a, c), (b, c), (b, d), (a, d)], -3., EAVES - .7) for a, b, c, d in ((X1 + .1, U1 - .9, V0 + .9, Y1), (U0 + .9, U1 - .9, Y1 + .02, V1 - .9))]
    n = 7; w = Way([(U1, V0), (U1, V1)]); front(w, np.linspace(0, w.long, n + 1), EAVES)
    w = Way([(X1 + .05, V0), (U1, V0)]); front(w, [-.35, w.long], EAVES, wide=1.75, narrow=.8, ends=(False, False)); w = Way([(U1, V1), (U0, V1)]); front(w, [0, w.long], EAVES, ends=(False, True))
    # to the court: a plain pale wall with a few small windows
    w = Way([(U0, V1), (U0, Y1)]); W = [(u - .55, u + .55, z + 1.1, z + 2.5) for z in FLOORS for u in np.arange(3.2, w.long - 2, 4.3)]; field(w, .014, w.long - .014, -3., EAVES + .19, W, .15, 'White', PALE*[.98, 1.06, 1.08], frame=FRAME, split=(.5,), rare=.3)
    x0, x1, y0, y1, h = WING; v = Way([(x0 + .2, y0), (x1, y0)]); front(v, [-.2, v.long], h, FLOORS[:4], wide=1.1, narrow=.5, broad=.8, ends=(False, True), ball=False); s = Way([(x1, y1), (x0 + .2, y1)]); front(s, [0, s.long + .2], h, FLOORS[:4], wide=1.1, narrow=.5, broad=.8, ends=(True, False), ball=False)
    e = Way([(x1, y0), (x1, y1)]); boxes(e, .014, e.long - .014, -3., h + .19, -.43, 0., 'Stone', STONE*.95, .02, 3.6, own=False)
    # roofs: slabs, a parapet's inner side, a rail, the little house on top
    for a, b, c, d, z in ((U0, U1, Y1, V1, EAVES - .55), (X1 - .4, U1, V0, Y1, EAVES - .55), (x0 - .2, x1, y0, y1, h - .4)): cw.top([(a, c), (b, c), (b, d), (a, d)], z, 'Pave', (.36, .34, .30), True, 2.4)
    inn = [(U0 + .4, Y1), (U0 + .4, V1 - .5), (U1 - .5, V1 - .5), (U1 - .5, V0 + .5), (X1, V0 + .5)]
    v = Way(inn); boxes(v, v.s[:-1], v.s[1:], EAVES - .6, EAVES + .205, -.06, .06, 'Stone', STONE*.8)
    r = Way([(X1 + .3, V0 + .7), (U1 - .7, V0 + .7), (U1 - .7, V1 - .7), (U0 + .7, V1 - .7)][::1]); bays.rods(r, 0, r.long, np.array([EAVES + .55, EAVES + .85, EAVES + 1.15]), 0., .045, tone=(.42, .42, .42)); k = np.linspace(.1, r.long - .1, int(r.long/1.8)); boxes(r, k - .025, k + .025, EAVES - .56, EAVES + 1.17, -.03, .03, 'Frame', (.42, .42, .42))
    a, b, c, d = 20.2, 26.2, 7.5, 17.5; w = Way([(a, c), (b, c), (b, d), (a, d), (a, c)]); boxes(w, w.s[:-1], w.s[1:], EAVES - .6, EAVES + 2.9, -.3, 0., 'Stone', STONE*1.02, .02, 3.6); cw.slab([(a - .3, c - .3), (b + .3, c - .3), (b + .3, d + .3), (a - .3, d + .3)], EAVES + 2.9, EAVES + 3.15, 'Stone', STONE*1.03); panes(w, w.s[1] + np.array([1., 4., 7.]), w.s[1] + np.array([3., 6., 9.]), EAVES + .3, EAVES + 2.4, .03)
