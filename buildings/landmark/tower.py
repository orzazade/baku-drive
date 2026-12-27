"""III: a low block of six storeys over two glass ones that stand back, a storey of glass, a white band, two storeys of dark glass, eight storeys behind a white grid, a glass screen round the top."""
import numpy as np
import curtain as cw, bays, mason
from bays import Way, boxes, panes, rods
from way import band, wall
from shape import *

WHITE, SHADE, DARK, LINE = np.array([.690, .565, .475]), np.array([.44, .385, .35]), (.013, .014, .016), (.040, .042, .046)
GLASS = np.array([.92, .94, .96])
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]          # sides: 0 to 1 north (front), 1 to 2 west, 2 to 3 south, 3 to 4 east


def grid(w, u0, u1, z0, rows, corners=(True, True), odds=(.36, .40, .24), last=True, combs=False):
    """Storeys behind white bands and white posts; no two storeys have their posts in the same places. corners: glass goes round the corner there, so no post stands at that end."""
    r = cw.rng; back = -.24
    wall(w, u0, u1, z0 + .1, z0 + rows*F + .3, back - .5, 'Dark', DARK)
    for k in range(rows + last):
        z = z0 + k*F; band(w, u0, u1, z, z + .52, back - .1, .24, 'White', WHITE, 4.4, .012, .004); boxes(w, u0, u1, z - .16, z - .004, back - .05, .02, 'Frame', LINE)
        if k == rows: break
        a, b = z + .52, z + F - .16; m = u0 + bays.divide(u1 - u0, (1.28, 1.95, 2.75), odds); p = m[1:-1]; boxes(w, p - .17, p + .17, a - .004, b + .004, back - .1, .08, 'White', WHITE, .012, own=True)
        for s, e in ((u0, corners[0]), (u1, corners[1])):
            if not e: boxes(w, s - .0 if s == u0 else s - .24, s + .24 if s == u0 else s, a - .004, b + .004, back - .1, .08, 'White', WHITE)
        lo, hi = m[:-1], m[1:]; panes(w, lo, hi, a, b, back, tone=GLASS, cells=[*range(13)]*4 + [*range(13, 20)]); big = hi - lo > 2.2; q = (lo + hi)[big]/2; boxes(w, q - .03, q + .03, a, b, back - .02, back + .06, 'Frame', LINE)
        boxes(w, lo + .2, hi - .2, b - .07, b - .001, back - .01, back + .12, 'Frame', LINE); some = r.random(len(lo)) < .72; boxes(w, (lo + .28)[some], (hi - .28)[some], a + .001, a + .40, back + .06, back + .085, 'White', WHITE*.86)          # low plates at the foot of most panes
        for s, e in ((u0, corners[0]), (u1, corners[1])):
            if e: boxes(w, s if s == u0 else s - .04, s + .04 if s == u0 else s, a, b, back - .02, back + .05, 'Frame', LINE)
    if combs:                                      # grilles to walk on in front of the east side
        for k in range(1, rows + last):
            z = z0 + k*F + .40; rods(w, u0 + .3, u1 - .3, z, .26 + .13*np.arange(1, 6), .045); n = int((u1 - u0)/2.4); t = u0 + (np.arange(n) + .5)*(u1 - u0)/n; boxes(w, t - .03, t + .03, z - .12, z - .03, .20, .96, 'Frame', LINE)


def sheet(w, u0, u1, z0, z1, wide, rows, d, tone=GLASS, kind='room', line=.05, rare=.03, dark=True, cells=None):
    """Plain glass between thin dark lines."""
    n = max(1, round((u1 - u0)/wide)); U = np.linspace(u0, u1, n + 1); Z = np.linspace(z0, z1, rows + 1)
    for a, b in zip(Z[:-1], Z[1:]): panes(w, U[:-1], U[1:], a, b, d, tone=tone, kind=kind, rare=rare, cells=cells)
    boxes(w, U[1:-1] - line/2, U[1:-1] + line/2, z0, z1, d - .04, d + .055, 'Frame', LINE); [boxes(w, u0, u1, z - .009, z + .009, d - .04, d + .02, 'Frame', LINE) for z in Z[1:-1]]
    for s in (u0, u1): boxes(w, s if s == u0 else s - line/2, s + line/2 if s == u0 else s, z0, z1, d - .04, d + .07, 'Frame', LINE)
    if dark: wall(w, u0, u1, z0 - .05, z1 + .05, d - .25, 'Dark', DARK)


def low():
    bays.core([(X0 + 3.6, Y0 + 3.6), (X1 - .6, Y0 + 3.6), (X1 - .6, Y1 - .7), (X0 + 3.6, Y1 - .7)], -3., LOW); bays.core([(X0 + 1.3, Y0 + 1.3), (X1 - 1.3, Y0 + 1.3), (X1 - 1.3, Y1 - 1.3), (X0 + 1.3, Y1 - 1.3)], LOW + .1, TOP - .3)
    w = bays.loop(rect(X0, X1, Y0, Y1)); s = w.s; grid(w, s[0], s[1], LOW, 6); grid(w, s[1], s[1] + (V0 - Y0), LOW, 6, (True, False)); grid(w, s[2] + (X1 - U0), s[3], LOW, 6, (False, True)); grid(w, s[3], s[4], LOW, 6, combs=True)
    # the edge of the roof, once more a little farther in
    e = (V0 - Y0); q = [(X1 - .5, V0), (X1 - .5, Y0 + .5), (X0 + .5, Y0 + .5), (X0 + .5, Y0 + STEP + .3)][::-1]; v = Way(q); band(v, 0, v.long, LOW + 6*F + .47, LOW + 6*F + 1.0, -.18, .02, 'White', WHITE*.97, 4.4, .012)
    cw.top([(X0 - .1, Y0 - .1), (X1 + .1, Y0 - .1), (X1 + .1, Y1 + .1), (X0 - .1, Y1 + .1)], LOW + 6*F + .515, 'Pave', (.33, .32, .30), True, 2.4)
    # the two glass storeys that stand back, and the ceiling over the pavement
    i = 2.5; g = bays.loop(rect(X0 + i, X1 - i, Y0 + i, Y1)); s = g.s; cw.top([(X0 - .2, Y0 - .2), (X1 + .02, Y0 - .2), (X1 + .02, Y1), (X0 - .2, Y1)], LOW + .02, 'White', WHITE*.80, False, 2.4)
    for a, b in ((s[0], s[1]), (s[1], s[1] + (V0 - Y0 - i)), (s[3], s[4])):
        sheet(g, a, b, .45, 3.05, 1.55, 1, 0., tone=GLASS, rare=.12); sheet(g, a, b, 3.75, LOW - .02, 1.55, 1, 0., rare=.10); band(g, a, b, 3.05, 3.75, -.2, .07, 'White', WHITE*.93, 1.55, .012, .006); boxes(g, a, b, -3., .45, -.3, .05, 'White', SHADE*.55)
    for x in np.linspace(X0 + .7, X1 - .7, 6): boxes(Way([(x - .35, Y0 + .9), (x + .35, Y0 + .9)]), 0, .7, -3., LOW + .03, -.7, 0., 'White', WHITE*.92)
    p = Way([(X0 + i, Y1), (X0 + i, Y0 + i)]);  boxes(p, .03, .5, -3., LOW, -.3, .10, 'White', WHITE*.9)
    # the entrance: a glass porch with a white roof, a little east of the middle
    x = 4.; d = Way([(x - 3.4, Y0 + i), (x - 3.4, Y0 + .35), (x + 3.4, Y0 + .35), (x + 3.4, Y0 + i)]); s = d.s; [sheet(d, a, b, .06, 2.75, 1.13, 1, 0., tone=GLASS*.95, kind='bare') for a, b in zip(s[:-1], s[1:])]; cw.slab([(x - 3.7, Y0 - .1), (x + 3.7, Y0 - .1), (x + 3.7, Y0 + i + .1), (x - 3.7, Y0 + i + .1)], 2.75, 3.02, 'White', WHITE*.95); boxes(d, s[1], s[2], -3., .06, -1., .3, 'White', SHADE*.6)
    # the south side over the old house next door: closed wall under the grid
    v = Way([(U0, Y1), (X0, Y1)]); boxes(v, 0, v.long, -3., LOW, -.4, 0., 'White', WHITE*.8)


def tall():
    bays.core([(X0 + 1.5, Y0 + STEP + 1.5), (X1 - 1.5, Y0 + STEP + 1.5), (X1 - 1.5, Y1 - 1.5), (X0 + 1.5, Y1 - 1.5)], TOP, SCREEN - .5)
    y = Y0 + STEP; R = rect(X0, X1, y, Y1); w = bays.loop(R); s = w.s; z = LOW + 6*F
    v = bays.loop(rect(X0 + .75, X1 - .75, y + .75, Y1 - .75)); q = v.s; [sheet(v, a, b, z + .5, BAND, 1.5, 1, 0., rare=.12) for a, b in zip(q[:-1], q[1:])]
    boxes(w, *zip(*[(a, b) for a, b in zip(s[:-1], s[1:])]), BAND, BAND + .75, -.9, .38, 'White', WHITE) if False else band(w, s[0], s[4], BAND, BAND + .75, -1.2, .38, 'White', WHITE, 4.4, .012, .004); cw.top(R[:4], BAND + .74, 'Pave', (.3, .3, .3))
    cw.top([(X0 - .3, y - .3), (X1 + .3, y - .3), (X1 + .3, Y1 + .3), (X0 - .3, Y1 + .3)], BAND + .01, 'White', WHITE*.8, False)
    [sheet(w, a, b, BAND + .75, GRID, 1.45, 4, -.30, cells=range(13)) for a, b in zip(s[:-1], s[1:])]; cw.top([(X0 - .2, y - .2), (X1 + .2, y - .2), (X1 + .2, Y1 + .2), (X0 - .2, Y1 + .2)], GRID + .01, 'White', WHITE*.8, False)
    for k in range(4): grid(w, s[k], s[k + 1], GRID, ROWS, combs=k == 3)
    # the top: a screen of dark glass on three sides, to the sea an open terrace under a roof on round columns
    z = SCREEN; deck = z - .25; c = bays.loop(rect(X0 + .1, X1 - .1, y + .1, Y1 - .1)); s = c.s; deep = 4.6; L = [(s[0], s[1]), (s[1], s[2]), (s[3] + deep, s[4])]; cw.top(R[:4], deck, 'Pave', (.23, .16, .11), True, 2.4)
    for a, b in L: sheet(c, a, b, z - .05, PEAK - .35, 1.5, 5, 0., tone=GLASS*[.80, .78, .76], kind='strip', dark=True)
    a, b = L[1]; u = np.linspace(a + 7.5, b - 1.44, 11) if b - a > 12 else np.linspace(a, b, 5); boxes(c, u - .33, u + .33, z + 1.85, z + 2.75, .0, .06, 'Frame', LINE); panes(c, u - .27, u + .27, z + 1.91, z + 2.69, .065, tone=(1., 1., 1.), cells=[24, 25, 26])
    boxes(c, *map(np.array, zip(*L)), PEAK - .35, PEAK, -.35, .10, 'White', WHITE*.72); roof = PEAK - 1.1; yb = Y1 - .1 - deep; cw.top([(X0 + .2, y + .2), (X1 - .2, y + .2), (X1 - .2, yb), (X0 + .2, yb)], roof, 'Pave', (.30, .30, .29))
    inn = Way([(X0 + .36, yb + .12), (X0 + .36, y + .36), (X1 - .36, y + .36), (X1 - .36, Y1 - .25)]); wall(inn, 0, inn.long, roof - .75, PEAK - .05, 0., 'White', WHITE*.55, -1.)
    cw.slab([(X1 - .43, yb - .1), (X1 - .12, yb - .1), (X1 - .12, Y1 - .07), (X1 - .43, Y1 - .07)], deck - .05, PEAK - .06, 'White', WHITE*.8)
    cw.slab([(X0 + .13, yb + .03), (X0 + .40, yb + .03), (X0 + .40, yb + .20), (X0 + .13, yb + .20)], deck - .05, PEAK - .06, 'White', WHITE*.8)
    t = Way([(X1 - .44, yb + .014), (X0 + .1, yb + .014)]); sheet(t, 0, t.long, deck, roof - .55, 1.6, 3, 0., rare=.10); cw.slab([(X0 - .1, yb - .3), (X1 - .4, yb - .3), (X1 - .4, Y1 + .1), (X0 - .1, Y1 + .1)], roof - .55, roof + .02, 'White', WHITE*.96); mason.turned(list(np.linspace(X0 + 2.2, X1 - 2.2, 7)), [-(Y1 - 1.7)]*7, [(.44, deck - .05), (.44, roof - .5)], 20, mat='White', tone=WHITE*.92, flat_sides=False)
    cw.railing([(X1 - .45, Y1 - .25), (X0 + .15, Y1 - .25), (X0 + .15, yb + .2)][::-1], deck, 1.15, 1.6, (.45, .47, .48))
    # what stands on the roof
    for x0, x1, y0, y1, h in ((-9., 3., -5., 3.5, 2.3), (7., 12.5, -7., -1., 1.7), (-16., -12., -3., 2., 1.5)): cw.slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], roof - .02, roof + h, 'White', SHADE*.85)
    for yy in (3.0, 4.1): mason.turned(X1 - 2.2, -yy, [(.40, roof - .02), (.40, PEAK + 2.3), (.30, PEAK + 2.3), (.30, PEAK + 1.9), (0., PEAK + 1.9)], 16, mat='Frame', tone=(.30, .30, .30), flat_sides=False)
    for x in (-3., 6.5, 14.): mason.turned(x, 6.5, [(.035, roof), (.02, PEAK + 4.2), (0., PEAK + 4.2)], 6, mat='Frame', tone=(.3, .3, .3), flat_sides=False)
