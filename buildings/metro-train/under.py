"""What runs and hangs under the car: wheel sets, bogies, boxes, tanks, cables, the coupler."""
import numpy as np
from math import cos, sin, pi, tau
from skin import Skin, rect, ring, flat
from sizes import *
import signs

IRON, DARKER, LIGHT = '4a4e51', '2b2d2f', 'a9afb2'


def bolt(p, at, turn, r=.014, h=.012, tint='77797a'):
    with p.at(at=at, **turn): p.lathe('Steel', [(r, 0), (r, h), (0, h)], 6, tint)


def wheels(p):
    """A wheel set; its pivot is the middle of the axle, it turns about y."""
    out = dict(x=-90)                                                  # z of the lathe becomes +y
    with p.at(x=-90):
        p.lathe('Steel', [(0, -1.10), (.055, -1.10), (.065, -1.09), (.065, -.93), (.085, -.93), (.085, -.60), (.078, -.55), (.078, .55), (.085, .60), (.085, .93), (.065, .93), (.065, 1.09), (.055, 1.10), (0, 1.10)], 20, '6b6d6e')
        for g in (1, -1):
            W = [(.08, .865), (.17, .865), (.195, .835), (.33, .805), (.352, .845), (.368, .852), (.418, .852), (.4265, .845), (.4285, .80), (.4305, .755), (.438, .748), (.457, .738), (.458, .728), (.450, .720), (.36, .720), (.345, .745), (.20, .770), (.17, .735), (.08, .735)]
            for (i, j), mat, tint in (((0, 4), 'Dark', '4b4f52'), ((3, 7), 'Paint', 'd6d6cf'), ((6, 14), 'Steel', '8f9090'), ((13, 19), 'Dark', '45484a')): Q = W[i:j]; p.lathe(mat, Q[::-1] if g > 0 else [(r, -z) for r, z in Q], 48, tint)
        p.lathe('Dark', [(.085, -.24), (.30, -.24), (.31, -.22), (.31, -.08), (.30, -.06), (.085, -.06)], 28, IRON)           # the gear's housing
    for g in (1, -1):
        for i in range(8): a = i/8*tau; bolt(p, (.145*cos(a), g*.866, .145*sin(a)), dict(x=-90*g))


def spring(p, x, y, z0, z1, r=.095, wire=.017, turns=4.5):
    n = int(turns*14); a = np.linspace(0, turns*tau, n + 1); p.rod('Dark', np.stack([x + r*np.cos(a), y + r*np.sin(a), np.linspace(z0 + wire, z1 - wire, n + 1)], 1), wire, 7, '26282a')
    for z in (z0 - .012, z1): 
        with p.at(at=(x, y, z)): p.lathe('Dark', [(0, 0), (r + .03, 0), (r + .03, .014), (0, .014)], 18, IRON)


def bogie(p):
    """The frame with its springs, motors, brakes and shoes. Pivot: the middle, on top of the rail; the wheel sets turn at x = -1.1 and +1.1, z = 0.43."""
    for g in (1, -1):
        y0, y1 = sorted((g*.955, g*1.115)); O = [(-1.62, .69), (-1.30, .64), (-.72, .60), (-.42, .50), (.42, .50), (.72, .60), (1.30, .64), (1.62, .69), (1.62, .775), (1.32, .80), (.78, .765), (.46, .70), (-.46, .70), (-.78, .765), (-1.32, .80), (-1.62, .775)]
        p.prism('Dark', O, y0, y1, 'y', IRON); O2 = [(x*.997, z + (.012 if z > .66 else -.012)) for x, z in O]
        for k in (y0 - .001, y1 + .001 - .012): p.prism('Dark', O2, k, k + .012, 'y', '515558')
        for s in (1, -1):
            c = s*AXLE; arm = [(c - .10, .33), (c + .10, .33), (c + .13, .43), (c + .09, .54), (c - s*0 - .06, .545), (c - .13, .45)]; y2, y3 = sorted((g*.93, g*1.09))
            p.prism('Dark', arm, y2, y3, 'y', '3e4245'); link = [(c - s*.10, .36), (c - s*.62, .46), (c - s*.62, .56), (c - s*.05, .53)]; link = link if s < 0 else link[::-1]; p.prism('Dark', link, y2 + .02, y3 - .02, 'y', '45494c')
            with p.at(x=-90*g, at=(c, g*1.09, .43)): p.lathe('Dark', [(.125, 0), (.125, .035), (.105, .055), (.05, .06), (.045, .085), (0, .085)], 20, '383b3d')
            for i in range(6): a = i/6*tau; bolt(p, (c + .10*cos(a), g*1.13, .43 + .10*sin(a)), dict(x=-90*g), .012)
            with p.at(x=-90*g, at=(c - s*.62, g*(1.115), .51)): p.lathe('Dark', [(.07, 0), (.07, .03), (.03, .04), (0, .04)], 14, '55595b')
            x = c + s*.33; spring(p, x, g*1.035, .36, .665); p.box('Dark', (x - .12, min(g*.94, g*1.13), .315), (x + .12, max(g*.94, g*1.13), .345), IRON); p.box('Dark', (min(c, x), min(g*.98, g*1.06), .322), (max(c, x), max(g*.98, g*1.06), .385), IRON)
            p.rod('Dark', [(c + s*.17, g*1.15, .33), (c + s*.17, g*1.15, .56)], .034, 12, '1d1e20'); p.rod('Steel', [(c + s*.17, g*1.15, .55), (c + s*.17, g*1.15, .77)], .017, 8, 'a5a6a6'); p.box('Dark', (c + s*.17 - .035, min(g*1.09, g*1.17), .76), (c + s*.17 + .035, max(g*1.09, g*1.17), .80), IRON)
            p.box('Dark', (c - s*.52 - .055, min(g*.70, g*.95), .34), (c - s*.52 + .055, max(g*.70, g*.95), .52), '34373a', .012); p.box('Dark', (c - s*.462 - .022, min(g*.725, g*.855), .33), (c - s*.462 + .022, max(g*.725, g*.855), .55), '241f1c')          # brake and its block
            p.rod('Steel', [(c - s*.35, g*1.13, .82), (c - s*.15, g*1.15, .845), (c + s*.02, g*1.15, .80), (c + s*.06, g*1.15, .66), (c + s*.03, g*1.14, .52)], .013, 7, 'b5b6b4')
        # air spring, damper, the shoe for the third rail
        with p.at(at=(0, g*.93, .70)): p.lathe('Dark', [(.19, 0), (.235, .02), (.25, .06), (.235, .10), (.21, .115), (.235, .13), (.245, .165), (.22, .20), (.15, .21), (0, .21)], 28, '1b1c1e')
        p.rod('Dark', [(-.30, g*1.17, .40), (-.30, g*1.17, .66)], .038, 12, '232527'); p.rod('Steel', [(-.30, g*1.17, .65), (-.30, g*1.17, .88)], .018, 8, 'a5a6a6')
        p.box('Dark', (-.60, min(g*1.10, g*1.17), .285), (.60, max(g*1.10, g*1.17), .375), 'b8841c', .01)
        for x in (-.52, .52): p.box('Dark', (x - .05, min(g*1.0, g*1.15), .30), (x + .05, max(g*1.0, g*1.15), .56), IRON, .008)
        p.box('Dark', (-.17, min(g*1.17, g*1.24), .25), (.17, max(g*1.17, g*1.24), .40), '5a5d5f', .012); p.box('Steel', (-.13, min(g*1.24, g*1.44), .185), (.13, max(g*1.24, g*1.44), .212), '7a736c', .006); p.box('Dark', (-.05, min(g*1.20, g*1.30), .21), (.05, max(g*1.20, g*1.30), .30), '3f4244')
        p.rod('Dark', [(.16, g*1.21, .37), (.26, g*1.19, .50), (.30, g*1.12, .62), (.26, g*1.0, .74)], .019, 8, '141416'); p.box('Dark', (.05, min(g*1.11, g*1.135), .60), (.30, max(g*1.11, g*1.135), .69), 'b9bcbc', .004); p.box('Dark', (-.14, min(g*1.11, g*1.132), .615), (-.02, max(g*1.11, g*1.132), .67), '9c2420', .004)
    for s in (1, -1):
        p.rod('Dark', [(s*.30, -.96, .60), (s*.30, .96, .60)], .085, 14, IRON)
        with p.at(x=-90, at=(s*.56, 0, .47)): p.lathe('Dark', [(0, -.02), (.20, -.02), (.225, .02), (.225, .52), (.19, .56), (0, .56)], 24, '35393c')
        p.box('Dark', (s*.56 - .13, .05, .65), (s*.56 + .13, .42, .72), '3c4043', .01); p.rod('Dark', [(s*.56, -.24, .47), (s*.56, -.04, .47)], .085, 14, '55595b')
        p.box('Dark', (s*1.56 - .05, -1.0, .69), (s*1.56 + .05, 1.0, .765), IRON)
    p.box('Dark', (-.24, -.40, .52), (.24, .40, .66), '3d4144', .02)
    with p.at(at=(0, 0, .62)): p.lathe('Dark', [(.11, 0), (.11, .26), (0, .26)], 18, '2c2e30')


def box(p, x0, x1, z0, tint, warn=0, lids=1, depth=1.22, inner=.35, z1=None):
    """A cabinet hung under the floor on the left (g = 1) or right side."""
    z1 = z1 or LOW + .01
    for g in (1, -1):
        y0, y1 = sorted((g*inner, g*depth)); p.box('Dark', (x0, y0, z0), (x1, y1, z1), tint, .015); w = (x1 - x0)/lids; f = flat((0, g*depth, 0), (-g, 0, 0), (0, 0, 1))
        for i in range(lids):
            a, b = x0 + i*w + .02, x0 + (i + 1)*w - .02; q = rect(*sorted((-g*a, -g*b))[:1], z0 + .03, sorted((-g*a, -g*b))[1], z1 - .03, .012, 2); s = Skin(q, f, 'Dark', tint, .010, back=0.)
            for k in range(warn if lids == 1 else (i % 2 == 0 or warn > 1)): c = -g*((a + b)/2 + (k - (max(warn, 1) - 1)/2 if lids == 1 else 0)*.3); s.put(rect(c - .045, (z0 + z1)/2 - .045, c + .045, (z0 + z1)/2 + .045), 'Signs', d=.011, uv=signs.AT['warn'])
            for u in (a + .035, b - .035): s.put(ring(-g*u, z1 - .07, .010, 8), 'Steel', '8a8c8c', .016); s.put(ring(-g*u, z0 + .07, .010, 8), 'Steel', '8a8c8c', .016)
            s.lay(p)


def cable(p, P, r=.018, tint='111113'):
    from skin import curve
    p.rod('Dark', curve(P, 6), r, 8, tint)


def floor_gear(p, head):
    """The boxes between the bogies, as on the side views; the same on both sides but for small things."""
    with p.at(z=180): cabinets(p)
    for e in ((-1,) if head else (-1, 1)): between(p, e)
    if head: front(p)


def cabinets(p):
    """Seen from the left: tank, white box, dark cupboards, two light boxes from the front to the back."""
    for x in (-4.30, 4.25): p.box('Dark', (x - .06, -1.2, .70), (x + .06, 1.2, LOW + .01), DARKER)
    box(p, -3.72, -2.42, .60, LIGHT, 1); box(p, -1.62, 1.30, .36, '3c4246', 2, 4); box(p, 1.62, 2.78, .33, 'aab1b3', 1); box(p, 3.05, 4.10, .58, '9fa6a9', 1); box(p, 3.55, 4.05, .30, '878d90', 0, 1, 1.05, .5, .56)
    p.box('Dark', (-4.0, -.33, .50), (4.0, .33, LOW + .01), '232527')
    for g in (1, -1):
        with p.at(y=90, at=(-4.35, g*1.02, .74)): p.lathe('Dark', [(0, 0), (.09, .02), (.145, .07), (.16, .14), (.16, .42), (.145, .49), (.09, .54), (0, .56)], 24, '5d6568')
        for x in (-4.20, -3.93): p.rod('Dark', [(x, g*1.02 + .168*cos(a), .74 + .168*sin(a)) for a in np.linspace(0, tau, 21)[:-1]], .008, 5, '2b2d2f', close=True)
        with p.at(y=90, at=(-3.6, g*.75, .44)): p.lathe('Dark', [(0, 0), (.12, .03), (.17, .10), (.17, 1.0), (.12, 1.07), (0, 1.10)], 24, '2d3033')
        cable(p, [(-1.63, g*1.15, .80), (-1.80, g*1.2, .66), (-1.98, g*1.15, .60), (-2.2, g*1.1, .72), (-2.40, g*1.1, .86)], .017, '9a9c9a'); cable(p, [(-1.63, g*1.10, .72), (-1.85, g*1.12, .52), (-2.15, g*1.08, .58), (-2.35, g*1.0, .88)], .015)
        cable(p, [(1.32, g*1.15, .82), (1.42, g*1.2, .60), (1.52, g*1.18, .55), (1.62, g*1.1, .70)], .017, 'a5a7a5'); cable(p, [(2.80, g*1.15, .84), (2.88, g*1.2, .52), (2.98, g*1.16, .54), (3.05, g*1.1, .80)], .016, 'a5a7a5')
        p.rod('Dark', [(-5.0, g*.88, .885), (5.0, g*.88, .885)], .022, 8, '4a4d4f'); p.rod('Dark', [(-5.0, g*.80, .885), (5.0, g*.80, .885)], .016, 8, '33363a')


def between(p, e):
    """Behind the bogie at the end e: boxes, cables and the bar to the next car."""
    for g in (1, -1):
        x0, x1 = sorted((e*8.70, e*9.45)); p.box('Dark', (x0, min(g*.88, g*1.24), .74), (x1, max(g*.88, g*1.24), LOW + .01), '8b979b', .012)
        for k in range(3): cable(p, [(e*8.75, g*(.85 - k*.12), .86), (e*9.1, g*(.85 - k*.12), .66 - k*.03), (e*9.5, g*(.84 - k*.12), .58 - k*.03), (e*CUT, g*(.83 - k*.12), .56 - k*.03)], .020)
    x0, x1 = sorted((e*8.2, e*9.8)); p.box('Dark', (x0, -.10, .60), (x1, .10, .78), '3a3e41', .01); x0, x1 = sorted((e*9.55, e*CUT)); p.box('Dark', (x0, -.20, .55), (x1, .20, .83), '55595b', .02); p.box('Dark', (min(e*8.3, e*9.5), -.75, .80), (max(e*8.3, e*9.5), .75, LOW + .01), '2b2d2f')


def front(p):
    """Under the cab: steps, sand boxes, the coupler."""
    for g in (1, -1):
        p.box('Dark', (8.62, min(g*1.0, g*1.24), .50), (9.05, max(g*1.0, g*1.24), LOW + .01), '6d7376', .01)
        for z in (.36, .60): p.box('Dark', (8.68, min(g*1.10, g*1.30), z), (9.0, max(g*1.10, g*1.30), z + .025), '303336')
        for x in (8.68, 8.985): p.box('Dark', (x, min(g*1.26, g*1.29), .352), (x + .015, max(g*1.26, g*1.29), .90), '303336')
        p.box('Dark', (9.35, min(g*.62, g*1.05), .52), (9.80, max(g*.62, g*1.05), .80), '8a9194', .012)
    coupler(p)


def coupler(p):
    """The automatic coupler of the metro: a square head with two round openings, air pipes, plug boxes below."""
    z = .76
    p.box('Dark', (8.35, -.09, z - .09), (10.30, .09, z + .09), '4b4f52', .015); p.box('Dark', (8.9, -.95, .80), (9.9, .95, .93), '27292b')
    p.box('Steel', (10.25, -.25, z - .145), (10.43, .25, z + .145), '6f7271', .03); f = flat((10.43, 0, 0), (0, 1, 0), (0, 0, 1)); s = Skin(rect(-.265, z - .15, .265, z + .15, .05), f, 'Steel', '9b9d9b', .04, back=0.)
    for y in (-.135, .135): s.put(ring(y, z, .110, 26), 'Steel', '7f8180', .050, soft=.012, low=.04); s.put(ring(y, z, .090, 26), 'Dark', '26282a', -.06); s.put(ring(y - .02, z, .038, 16), 'Steel', '6d6f70', .020)
    for y in (-.245, .245):
        for w in (-.125, .125): s.put(ring(y, z + w, .016, 8), 'Steel', '6a6c6c', .062)
    s.lay(p); p.box('Dark', (10.27, -.15, z - .24), (10.41, .15, z - .14), '3c4043', .012); p.box('Steel', (10.28, -.07, z + .145), (10.40, .07, z + .175), '8a8c8a', .008)
    for g in (1, -1):
        cable(p, [(10.30, g*.24, z - .10), (10.20, g*.42, z - .26), (10.0, g*.50, z - .33), (9.75, g*.55, z - .20), (9.6, g*.56, .86)], .024); p.rod('Steel', [(10.12, g*.30, z - .05), (10.12, g*.30, z - .30)], .012, 7, 'a0a19f')
        p.rod('Steel', [(9.62, g*.45, .90), (10.18, g*.13, z + .06)], .018, 8, '8a8c8a')
    p.rod('Steel', [(10.40, .10, z - .27), (10.41, .10, z - .34), (10.42, .06, z - .37), (10.42, .02, z - .34), (10.41, .02, z - .27)], .009, 6, '9a9c9a')
