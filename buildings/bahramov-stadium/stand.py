"""The straight main stand on the south side: seats, the front wall with its rooms, two storeys of press boxes with the big screen and the clock, the rear side with its stairs."""
import numpy as np
import shape as sh, ring, mason, carve, finestone as fs
from curtain import unit
from ring import tubes
from wall import LIME, look, trim, box, bars, IRON, FLOOR, leaves
import bowl
from bowl import BLUE, STEELY, CREAM, NIGHT, quad, boxes, rail, shells, glass
W, Y0, Y1 = sh.STAND; LOW, HIGH = -6.72, .30; ROWS = 17; RISE = (HIGH - LOW)/ROWS; TREAD = (Y1 - 1.1 - Y0 - .5)/ROWS
SLATE = np.array([.060, .078, .098]); GATES = (-28.6, 28.6); AISLES = (-47.7, -38.1, -28.6, -19.2, -9.6, 0., 9.6, 19.2, 28.6, 38.1, 47.7); BOARD = np.array([.60, .62, .66]); RED = np.array([.34, .022, .022])


def z(r): return LOW + RISE*np.asarray(r, float)
def y(r): return Y0 + .5 + TREAD*np.asarray(r, float)
def under_boxes(x): return abs(x) < 26.95


def seats():
    LAST = 10                                                 # rows before the press boxes
    for r in range(ROWS):
        for a, b, on in ((-W + .5, -26.95, True), (-26.95, 26.95, r < LAST), (26.95, W - .5, True)):
            if on: quad('HeroPave', [[[a, y(r), z(r)], [b, y(r), z(r)], [b, y(r + 1), z(r)], [a, y(r + 1), z(r)]]], LIME*.9, 4.); quad('HeroPave', [[[a, y(r), z(r - 1) if r else z(0) - .3], [b, y(r), z(r - 1) if r else z(0) - .3], [b, y(r), z(r)], [a, y(r), z(r)]]], LIME*.85, 4., up=[0, -1., 0])
    quad('HeroPave', [[[a, y(ROWS), HIGH], [b, y(ROWS), HIGH], [b, Y1, HIGH], [a, Y1, HIGH]] for a, b in ((-W + .5, -26.95), (26.95, W - .5))], LIME*.9, 4.)
    for a, b in ((-W + .5, -26.95), (26.95, W - .5)): quad('HeroPave', [[[a, y(ROWS), z(ROWS - 1)], [b, y(ROWS), z(ROWS - 1)], [b, y(ROWS), HIGH], [a, y(ROWS), HIGH]]], LIME*.85, 4., up=[0, -1., 0])
    P, Z = [], []
    for r in range(ROWS):
        for a, b in zip(AISLES[:-1], AISLES[1:]):
            if r >= LAST and abs(a + b)/2 < 26.95: continue
            if 4 <= r and abs(a + b)/2 < 26.95 and r % 2: continue                     # press rows: tables between the seats
            lo, hi = a + .65, b - .65; n = int((hi - lo)/.50); x = (lo + hi)/2 + (np.arange(n) - (n - 1)/2)*.50; P.append(np.column_stack([x, 0*x + y(r) + TREAD - .58])); Z.append(0*x + z(r))
    P, Z = np.concatenate(P), np.concatenate(Z); shells(P, np.tile([0, -1.], (len(P), 1)), Z, BLUE*1.05); print(len(P), 'seats in the main stand')
    for a, b in zip(AISLES[2:-3], AISLES[3:-2]):                 # the tables of the press
        for r in (5, 7, 9): boxes([[(a + b)/2, y(r) + .35]], [[0, -1.]], b - a - 1.4, .5, z(r) + .70, z(r) + .75, 'HeroPave', [.55, .55, .54]); boxes([[(a + b)/2, y(r) + .12]], [[0, -1.]], b - a - 1.4, .04, z(r) + .15, z(r) + .70, 'HeroPave', [.50, .50, .49])
    for a in AISLES[1:-1]:
        m = LAST if under_boxes(a) else ROWS; r = np.arange(m); boxes(np.column_stack([0*r + a, y(r + 1) - TREAD*.25]), np.tile([0, -1.], (m, 1)), 1.1, TREAD*.5, z(r) - .01, z(r) + RISE/2, 'HeroPave', LIME*.98)
        for q in range(1, m - 2, 4): rail([[a, y(q), z(q)], [a, y(min(q + 3, m - 1)), z(min(q + 3, m - 1))]], .95, 1.6)
    for a, b in zip(AISLES[:-1], AISLES[1:]):                   # bent rails above the front wall
        for u, v in ((a + .75, (a + b)/2 - .25), ((a + b)/2 + .25, b - .75)): tubes([[u, Y0 + .3, LOW], [v, Y0 + .3, LOW], [u, Y0 + .3, LOW + 1.05], [u, Y0 + .3, LOW + .55]], [[u, Y0 + .3, LOW + 1.05], [v, Y0 + .3, LOW + 1.05], [v, Y0 + .3, LOW + 1.05], [v, Y0 + .3, LOW + .55]], [.033, .034, .036, .035], 'HeroSteel', [.55, .55, .54], 8)
    for s in (-1, 1): rail([[s*(W - .7), Y1 - .15, HIGH], [s*27.4, Y1 - .15, HIGH]], 1.05, 1.9)


def window(x, z0, w, h):
    q = np.array([[x - w/2, z0], [x + w/2, z0], [x + w/2, z0 + h], [x - w/2, z0 + h]]); carve.edge(q, [(0, -.22), (0, .04), (.03, .07), (.12, .07), (.15, .02), (.15, -.02)], 0., tone=trim()[0]); carve.tiles([q], -.20, lambda P: np.column_stack([((P[:, 0] + 60)/24) % .8, .52 + .46*(P[:, 1] - z0)/h]), 'HeroGlass', (.7, .7, .7)); W_ = np.array([.13, .07, .04]); carve.edge(q, [(-.07, -.2), (-.07, -.12), (0, -.12), (0, -.2)], 0., 'HeroSteel', W_); bars([[x, -.15, z0]], [[x, -.15, z0 + h]], .035, W_); box(x - w/2 - .22, x + w/2 + .22, [(-.02, z0 - .20), (.12, z0 - .20), (.16, z0 - .13), (-.02, z0 - .10)], trim()[0]); return q


def front():
    f = sh.FIELD; T = LOW + .02
    with mason.at(0, Y0, 0):
        C = [-44.6, -40.4, -36.2, -32., -23.8, -20.6, -15., -11.8, -8.6, 8.6, 11.8, 15., 20.6, 23.8, 32., 36.2, 40.4, 44.6]; H = [(x, f + 1.05, 1.9 if abs(x) > 30 else 1.15, 1.25) for x in C]; q = [np.array([[x - w/2, a], [x + w/2, a], [x + w/2, a + h], [x - w/2, a + h]]) for x, a, w, h in H]; D = [np.array([[x - w, f - .5], [x + w, f - .5], [x + w, f + h], [x - w, f + h]]) for x, w, h in ((GATES[0], 1.5, 2.6), (GATES[1], 1.5, 2.6), (0, 3.4, 2.75))]
        xs = [-W, *[v for d in sorted(D, key=lambda d: d[0, 0]) for v in (d[0, 0], d[1, 0])], W]
        for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])): z0 = f - 3. if i % 2 == 0 else (f + 2.6 if i != 3 else f + 2.75); fs.wall(a, b, z0, T, holes=[h for h in q if a < h[:, 0].mean() < b], look=look, length=(.55, 1.2), low=.36, high=.48, seed=120 + i, deep=f - .3)
        for x, a, w, h in H: window(x, a, w, h)
        for i in range(48): a, b = -W + i*2*W/48, -W + (i + 1)*2*W/48; box(a, b, [(-.02, f + 2.72), (.08, f + 2.72), (.16, f + 2.80), (.16, f + 2.90), (-.02, f + 2.946)], trim()[0]); box(a, b, [(-.5, T), (.14, T), (.19, T + .06), (.19, T + .15), (.14, T + .20), (-.5, T + .20)], trim()[0])
        for a, b in ((-46.2, -30.4), (-26.8, -4.2), (4.2, 26.8), (30.4, 46.2)): box(a, b, [(.0, f + 2.96), (.10, f + 2.96), (.10, T - .06), (.0, T - .06)], BOARD, 'HeroSteel')
        for x, w, h in ((GATES[0], 1.5, 2.6), (GATES[1], 1.5, 2.6)): carve.edge([[x + w, f - .4], [x + w, f + h], [x - w, f + h], [x - w, f - .4]], [(0, -1.2), (0, .1), (.1, .14), (.3, .14), (.34, -.02)], 0., tone=LIME*1.04, shut=False); carve.plate([[x - w, f - .4], [x + w, f - .4], [x + w, f + h], [x - w, f + h]], [], -1.25, -1.2, bevel=0, mat='HeroDark', tone=[.03, .03, .032], rim=False, side=False)
        x, w, h = 0, 3.4, 2.75; carve.edge([[w, f - .4], [w, f + h], [-w, f + h], [-w, f - .4]], [(0, -.5), (0, .1), (.1, .14), (.4, .14), (.45, -.02)], 0., tone=LIME*1.04, shut=False); carve.tiles([[[-w, f - .1], [w, f - .1], [w, f + h], [-w, f + h]]], -.45, lambda P: np.column_stack([(P[:, 0] + w)/24, .52 + .46*(P[:, 1] - f)/h]), 'HeroGlass', (.7, .7, .7)); bars([[u, -.42, f - .1] for u in np.linspace(-w, w, 7)], [[u, -.42, f + h] for u in np.linspace(-w, w, 7)], .035, IRON); bars([[-w, -.42, f + 2.1]], [[w, -.42, f + 2.1]], .035, IRON)
        for u in (-36., -26., -13.4, 13.4, 26., 36.): bars([[u, .07, f + .1]], [[u, .07, f + 2.7]], .045, LIME*.8)
        for a, b in ((-17.2, -9.2), (9.2, 17.2)):               # the benches of the two teams: a glazed shell with red seats
            box(a, b, [(1.0, f - .1), (2.6, f - .1), (2.6, f + .06), (1.0, f + .06)], FLOOR, 'HeroPave')
    for a, b in ((-17.2, -9.2), (9.2, 17.2)): x = np.arange(a + .4, b - .3, .62); shells(np.column_stack([x, 0*x + Y0 - 1.9]), np.tile([0, -1.], (len(x), 1)), 0*x + f + .06, RED, .56)
    for s in (-1, 1):                                          # the slanting walls at both ends
        quad('HeroStone', [[[s*(W - .52), Y1 - .01, f - 3.], [s*(W + .03), Y1 - .01, f - 3.], [s*(W + .03), Y1 - .01, HIGH + .8], [s*(W - .52), Y1 - .01, HIGH + .8]]], LIME*.94, up=[0, 1., 0])
        quad('HeroStone', [[[s*(W - .012), Y0 - .003, f - 3.], [s*(W + .012), Y0 - .003, f - 3.], [s*(W + .012), Y0 - .003, LOW + .45], [s*(W - .012), Y0 - .003, LOW + .45]]], LIME*.94, up=[0, -1., 0])
        for x, n, t in ((s*W, s, 0.), (s*(W - .5), -s, .02)): quad('HeroStone', [[[x, Y0 + t, f - 3.], [x, Y1, f - 3.], [x, Y1, HIGH + .8], [x, Y0 + t, LOW + .55]]], LIME*.94, up=[n, 0, 0.])
        A = np.array([[s*(W + .068), Y0 - .073, LOW + .5], [s*(W + .068), Y1, HIGH + .76]]); S = [[[s*(W + .068) - s*d*1., p[1], p[2] + h] for d, h in ((0, 0), (0, .16), (.632, .16), (.632, 0))] for p in A]; ring.loft(np.array(S), 'HeroStone', LIME*1.06); k = 1 if s > 0 else 3
        with mason.at(s*W, (Y0 + Y1)/2, k): h = (Y1 - Y0)/2; p = [(-h, f - 3.), (h, f - 3.), (h, HIGH + .7), (-h, LOW + .45)] if s > 0 else [(-h, f - 3.), (h, f - 3.), (h, LOW + .45), (-h, HIGH + .7)]; fs.wall(-h, h, f - 3., HIGH + .7, d=.012, outline=p, look=look, length=(.55, 1.2), low=.36, high=.48, seed=140 + s, core=None)
        boxes([[s*(W - .25), Y0 + .25]], [[0, -1.]], .62, .62, LOW - .2, LOW + .9, 'HeroStone', LIME*1.02)


def press():
    """Dark stone and pale bands in two storeys, glass rooms, the screen in the middle, a clock beside it."""
    y0, y1 = y(10) - .1, Y1 - .15; zf = float(z(9)); base = zf - .6
    for a, b in ((-26.9, -11.6), (10.8, 26.9)):
        m, w = (a + b)/2, b - a; out = a if a < 0 else b; x = np.array([0, -1.]); f = lambda d: np.array([m, y0 + d]); B = lambda d0, d1, z0, z1, mat, c, e=0.: boxes([[m, (y0 + d0 + y1 + d1)/2]], [x], w + 2*e, y1 + d1 - y0 - d0, z0, z1, mat, c)
        B(0, 0, base, zf + 1.15, 'HeroDark', SLATE); B(-.12, .1, zf + 1.15, zf + 1.45, 'HeroPave', CREAM, .1); B(0, 0, zf + 1.45, zf + 1.95, 'HeroDark', SLATE); B(-.12, .1, zf + 1.95, zf + 2.25, 'HeroPave', CREAM, .1)
        B(.55, 0, zf + 2.25, zf + 3.95, 'HeroDark', SLATE); q = np.linspace(a + .4, b - .4, 7)
        for u, v in zip(q[:-1], q[1:]): glass(np.array([(u + v)/2, y0 + .53]), x, v - u - .55, zf + 2.3, zf + 3.9, 3, .75, 1)
        boxes([[u, y0 + .40] for u in q], np.tile(x, (7, 1)), .5, .5, zf + 2.25, zf + 3.95, 'HeroPave', CREAM); B(-1.0, .1, zf + 3.95, zf + 4.30, 'HeroPave', CREAM, .15); B(-.85, 0, zf + 4.30, zf + 5.0, 'HeroDark', SLATE); B(-1.0, .1, zf + 5.0, zf + 5.25, 'HeroPave', CREAM, .15); B(-.6, 0, zf + 5.25, zf + 6.95, 'HeroDark', SLATE); q = np.linspace(a + .15, b - .15, 7)
        for u, v in zip(q[:-1], q[1:]): glass(np.array([(u + v)/2, y0 - .62]), x, v - u - .25, zf + 5.3, zf + 6.9, 3, .7, 1)
        boxes([[u, y0 - .72] for u in q], np.tile(x, (7, 1)), .28, .3, zf + 5.25, zf + 6.95, 'HeroPave', CREAM); B(-1.0, .15, zf + 6.95, zf + 7.45, 'HeroPave', CREAM, .2)
        with mason.at(0, Y1 - .15, 2):                         # doors and windows on the rear side
            for u in np.linspace(a + 1.6, b - 1.6, 5): carve.tiles([[[-u - .6, zf + 2.6], [-u + .6, zf + 2.6], [-u + .6, zf + 3.7], [-u - .6, zf + 3.7]]], .012, lambda P: np.column_stack([(P[:, 0] + 40)/24 % .9, .52 + (P[:, 1] - zf - 2.6)/3]), 'HeroGlass', (.7, .7, .7)); carve.tiles([[[-u - .6, zf + 5.6], [-u + .6, zf + 5.6], [-u + .6, zf + 6.7], [-u - .6, zf + 6.7]]], .012, lambda P: np.column_stack([(P[:, 0] + 47)/24 % .9, .52 + (P[:, 1] - zf - 5.6)/3]), 'HeroGlass', (.7, .7, .7))
    boxes([[-.4, y0 + .9]], [[0, -1.]], 22.4, .7, base, zf + 8.6, 'HeroDark', [.020, .022, .026]); boxes([[-.4, y0 + 1.8]], [[0, 1.]], 22.4, 1.1, base, zf + 8.4, 'HeroSteel', [.30, .31, .32]); S = y0 + .53
    quad('HeroDark', [[[-4.4, S, zf + 1.1], [10.4, S, zf + 1.1], [10.4, S, zf + 8.3], [-4.4, S, zf + 8.3]]], [.010, .010, .012], up=[0, -1., 0]); quad('HeroDark', [[[-10.9, S, zf + 1.1], [-5., S, zf + 1.1], [-5., S, zf + 3.4], [-10.9, S, zf + 3.4]]], [.012, .012, .014], up=[0, -1., 0])
    a = np.arange(60)*np.pi/30; c = np.array([-7.8, zf + 6.]); e = np.column_stack([np.cos(a), np.sin(a)]); L = np.where(np.arange(60) % 5 == 0, .30, .14); P, Q = c + e*1.55, c + e*(1.55 - L[:, None]); tubes(np.column_stack([P[:, 0], 0*a + S, P[:, 1]]), np.column_stack([Q[:, 0], 0*a + S, Q[:, 1]]), .028, 'HeroSteel', [.7, .7, .7], 4); tubes([[c[0], S - .03, c[1]]]*2, [[c[0] + .55, S - .03, c[1] + .5], [c[0] - .35, S - .03, c[1] + 1.05]], .04, 'HeroSteel', [.7, .7, .7], 4)
    for x in np.linspace(-26, 26, 12): boxes([[x, Y1 + .4]], [[0, 1.]], .5, .8, sh.SOUTH - 3., HIGH - .3, 'HeroStone', LIME)


def rear():
    """The south side: a plain wall with doors and windows, a walk on top, two stairs up to it."""
    g = sh.SOUTH
    with mason.at(0, Y1, 2):
        C = [x for x in np.arange(-44.8, 45, 5.6)]; H = [np.array([[x - .8, g + 1.2], [x + .8, g + 1.2], [x + .8, g + 2.7], [x - .8, g + 2.7]]) for x in C] + [np.array([[x - .55, g + 4.6], [x + .55, g + 4.6], [x + .55, g + 5.7], [x - .55, g + 5.7]]) for x in C]; fs.wall(-W, W, g - 3., HIGH - .3, holes=H, look=look, length=(.55, 1.2), low=.36, high=.48, seed=150, deep=g - .3)
        for h in H: window(h[:, 0].mean(), h[0, 1], h[1, 0] - h[0, 0], h[2, 1] - h[0, 1])
        for i in range(48): a, b = -W + i*2*W/48, -W + (i + 1)*2*W/48; box(a, b, [(-.02, g + 3.7), (.10, g + 3.7), (.14, g + 3.78), (.14, g + 3.9), (-.02, g + 3.95)], trim()[0]); box(a, b, [(-.4, HIGH - .3), (.15, HIGH - .3), (.30, HIGH - .15), (.30, HIGH + .02), (-.4, HIGH + .02)], trim()[0])
        for s in (-1, 1):                                       # two flights that rise towards the middle
            x0, x1, d0, d1 = s*44., s*30.5, 1.4, 3.6; m = 40; v = np.linspace(0, 1, m + 1); top = HIGH - .02
            for k in range(m): a, b = sorted((x0 + (x1 - x0)*v[k], x0 + (x1 - x0)*v[k + 1])); t = g + (top - g)*v[k + 1]; box(a, b, [(d0, max(g - 3. if k < 6 else t - .75, g - 3.)), (d1, max(g - 3. if k < 6 else t - .75, g - 3.)), (d1, t), (d0, t)], FLOOR, 'HeroPave')
            a, b = sorted((x1, x1 - s*3.2)); box(a, b, [(-.05, top - .3), (d1, top - .3), (d1, top), (-.05, top)], FLOOR, 'HeroPave')
            for u in (x1 - s*.4, x1 - s*2.8, x0 + (x1 - x0)*.55): t = top - .3 if u != x0 + (x1 - x0)*.55 else g + (top - g)*.55 - .7; box(u - .22, u + .22, [(d1 - .5, g - 3.), (d1 - .06, g - 3.), (d1 - .06, t), (d1 - .5, t)], LIME)
            for d in (d0 + .06, d1 - .06): p, q = [[-x0, Y1 + d, g + .1], [-x1, Y1 + d, top]]; rail([p, q], 1., 1.6)
            rail([[-x1 + s*.07, Y1 + d1 - .06, top], [-x1 + s*3.2, Y1 + d1 - .06, top], [-x1 + s*3.2, Y1 + .1, top]], 1., 1.6)
    # nothing to see through under the stand
    quad('HeroStone', [[[-W + .5, Y1 - .1, g - 3.], [W - .5, Y1 - .1, g - 3.], [W - .5, Y1 - .1, HIGH], [-W + .5, Y1 - .1, HIGH]]], LIME*.5, up=[0, 1., 0])


def build(): seats(); front(); press(); rear()
