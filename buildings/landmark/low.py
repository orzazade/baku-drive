"""I, a low pale house with hedges on its roof, and the round hall between the houses with its gate, its stone wall and its coloured window."""
import numpy as np
from math import pi, cos, sin
import curtain as cw, bays, mason, clipped
from bays import Way, boxes, panes
from shape import *
from stone import STONE, PALE, FRAME

PINK = np.array([.660, .550, .470])
NEON = [(.85, .10, .12), (.95, .62, .06), (.08, .28, .80), (.70, .10, .55), (.10, .60, .62)]


def ring(cx, cy, r, a, b, n): t = np.linspace(a, b, n + 1); return [(cx + r*cos(q), cy + r*sin(q)) for q in t]


def hall():
    cx, cy, r, h, g = HALL; R = np.radians; k = 288
    w = bays.loop(ring(cx, cy, r, R(-86), R(-86) + 2*pi, k)); s = w.s; L = w.long; at = lambda deg: ((np.asarray(deg, float) - 4) % 360)/360*L          # degrees round from the point that looks to Nizami Street, first towards the west
    for half, top, mat, tone in ((slice(0, k//2), h, 'White', PINK), (slice(k//2, k), g, 'Stone', STONE*[1.0, .95, .92])):          # in low rows, so that the shade of the corners does not run over the whole height
        z = np.r_[-3., 0., .7, np.linspace(.7, top, 7)[1:]]; [boxes(w, s[:-1][half], s[1:][half], a, b, -.4, 0., mat, tone, .0, 3.6, own=False) for a, b in zip(z[:-1], z[1:])]
    [boxes(w, s[:-1][a], s[1:][a], q - .02, q + .14, -.5, .05, 'White', PINK*.95) for a, q in ((slice(0, k//2), h), (slice(k//2, k), g))]; boxes(w, s[:-1][:k//2], s[1:][:k//2], -3., .62, -.1, .09, 'Stone', STONE*.85, .02, 3.6)
    for d in (9.5, 20, 29.5, 49, 68): u = at(d); boxes(w, u - .11, u + .11, 5.85, 6.25, -.05, .015, 'Dark', (.01, .01, .01))          # small slots
    # the window with the coloured pictures, over dark glass
    u0, u1 = at(-16.) , at(2.5); U = np.linspace(u0, u1, 5); panes(w, U[:-1], U[1:], .7, 2.55, .05, kind='bare'); boxes(w, U - .04, U + .04, .66, 5.0, .0, .12, 'Frame', FRAME); [boxes(w, U[0], U[-1], z - .04, z + .04, .0, .11, 'Frame', FRAME) for z in (.7, 2.58, 5.)]
    panes(w, U[:-1], U[1:], 2.6, 4.98, .05, tone=(.55, .75, 1.), kind='bare'); dice = cw.rng
    for a, b in zip(U[1:-1], U[2:]):
        for i in range(9):
            t = np.linspace(0, 1, 21); x0, z0, dx = dice.uniform(.15, .85), dice.uniform(2.9, 4.2), dice.uniform(-.35, .35); px = a + (b - a)*np.clip(x0 + dx*np.sin(t*dice.uniform(1.2, 2.6)), .08, .92); pz = np.clip(z0 + dice.uniform(.4, 1.)*t*np.cos(t*dice.uniform(.5, 1.5)), 2.72, 4.86); p = w.at(px, pz, .08 + .027*i); n = np.tile([sin(-.28), -cos(.28), 0.], (21, 1)); d = np.gradient(p, axis=0); e = np.cross(n, d); e /= np.maximum(np.linalg.norm(e, axis=1), 1e-6)[:, None]; cw.strip(p, e, n, ((-.022, .022), (-.012, .012)), 'White', NEON[(i + int(a)) % 5])
    # the gate beside it: a white box with an open mouth, iron leaves in it
    x, y = 45.2, -10.9; g0 = Way([(x - 3.2, y - 2.6), (x + 2.6, y - 2.6)]); boxes(g0, [0., 5.4], [1.7, 5.8], -3., 8.2, -5., 0., 'White', PINK*1.06); boxes(g0, 1.7, 5.4, 3.35, 8.2, -5., 0., 'White', PINK*1.06); boxes(g0, 1.7, 5.4, -3., .05, -5., 0., 'White', PINK*.5); boxes(g0, 1.7, 5.4, .05, 3.36, -5., -4.5, 'White', PINK*.8)
    q = np.linspace(1.75, 5.35, 25); boxes(g0, q - .014, q + .014, .10, 2.45 + .18*np.sin(np.linspace(0, 2*pi, 25)), -.35, -.32, 'Frame', (.03, .03, .03)); [boxes(g0, 1.72, 5.38, z - .02, z + .02, -.36, -.31, 'Frame', (.03, .03, .03)) for z in (.2, 1.3, 2.2)]
    # the roof: a hedge round the edge, inside it the white drum
    d = bays.loop(ring(cx, cy, 12.2, R(-90), R(-90) + 2*pi, 72)); boxes(d, d.s[:-1], d.s[1:], g - .3, h + 1.2, -.3, 0., 'White', PINK*1.08); cw.top(ring(cx, cy, 12.12, 0, 2*pi, 72)[:-1], h + 1.15, 'Pave', (.50, .49, .47), True, 2.4); cw.top(ring(cx, cy, r - .1, 0, 2*pi, 72)[:-1], g - .05, 'Pave', (.12, .13, .07), True, 2.4)
    boxes(w, s[:-1][:k//2], s[1:][:k//2], g - .1, h, -.48, -.401, 'White', PINK*.8); boxes(w, s[[0, k//2]] + .07, s[[0, k//2]] + .25, g - .1, h, -.46, -.02, 'White', PINK*.8); [clipped.hedge([(p[0], p[1], z) for p in ring(cx, cy, r - 1.4, a, b, 36)], 1.2, up, each=110) for a, b, z, up in ((R(-84), R(92), g, 2.2), (R(96), R(-88) + 2*pi, g, 1.25))]


def one():
    x0, x1, y0, y1, h = ONE; w = bays.loop([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]); s = w.s; st = lambda a, b, d=0.: boxes(w, a, b, -3., h, -.4, d, 'Stone', STONE*[1.0, .95, .92], .02, 3.6, own=False); st(s[2], s[3]); st(s[3], s[4])
    boxes(w, s[1], s[2], -3., h, -.4, 0., 'White', PINK); boxes(w, s[0], s[1], -3., h, -.4, 0., 'White', PINK); boxes(w, s[0] + .03, s[2] - .03, -3., .62, -.1, .08, 'Stone', STONE*.85, .02, 3.6)
    for u in s[1] + np.array([9., 16., 23., 30.]): boxes(w, u - .11, u + .11, h - 2.3, h - 1.9, -.05, .015, 'Dark', (.01, .01, .01))
    U = s[1] + 4.5 + np.arange(6)*1.6; panes(w, U[:-1], U[1:], .7, 2.3, .03, kind='room'); boxes(w, U - .04, U + .04, .65, 2.37, -.02, .09, 'Frame', FRAME); [boxes(w, U[0], U[-1], z - .04, z + .04, -.02, .085, 'Frame', FRAME) for z in (.7, 2.32)]          # a low row of windows
    U = s[0] + 6. + np.arange(7)*1.4; panes(w, U[:-1], U[1:], .1, 2.7, .03); boxes(w, U - .04, U + .04, .06, 2.76, -.02, .09, 'Frame', FRAME); boxes(w, U[0], U[-1], 2.68, 2.78, -.02, .085, 'Frame', FRAME); boxes(w, U[0] - .4, U[-1] + .4, 2.78, 3.0, -.05, 1.3, 'White', PINK*1.05)
    boxes(w, s[:-1], s[1:], h - .02, h + .13, -.5, .05, 'White', PINK*.95); cw.top([(x0 + .1, y0 + .1), (x1 - .1, y0 + .1), (x1 - .1, y1 - .1), (x0 + .1, y1 - .1)], h - .05, 'Pave', (.13, .14, .08), True, 2.4)
    o = 1.1; clipped.hedge([(x1 - o - 3, y0 + o, h), (x1 - o, y0 + o, h), (x1 - o, y1 - o, h), (x0 + o, y1 - o, h)], 1.3, 1.0, each=150); clipped.hedge([(x0 + o, y0 + o, h), (x1 - o - 3.4, y0 + o, h)], 1.3, .95, each=150)
