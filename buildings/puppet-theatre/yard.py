"""What stands before the theatre: the iron fence with rings along the kerb of the avenue, clipped hedges and round bushes, low lamps (photograph of 9 May 2013).
Called in the axes of the house: u to the right, d = -y towards the avenue, z up."""
import numpy as np
from math import tau
import mason as m, clipped as g
from mason import box, tube
from painted import turned

IRON, KERB = np.array([.030, .022, .020]), np.array([.36, .35, .33]); FENCE, X0, X1, H = -33.1, -27., 30., .92          # the line of the fence, its ends, height of the rail


def bar(a, b, r, n=4): tube([a, b], r, n, 'HeroPaint', IRON)


def fence():
    """Posts with a knob every 4.4 m, between them three fields: a square in a ring in a ring, rods to the corners."""
    d = -FENCE; box(X0 - .1, X1 + .1, d - .14, d + .14, -3., .05, mat='HeroStep', tone=KERB, bevel=.01); n = round((X1 - X0)/4.4); P = np.linspace(X0, X1, n + 1)
    for u in P:
        box(u - .04, u + .04, d - .04, d + .04, .03, 1.02, mat='HeroPaint', tone=IRON, bevel=.004)
        with m.at(u, FENCE): turned(0, 0, [(.045, 1.0), (.052, 1.03), (.022, 1.045), (.040, 1.075), (.044, 1.10), (.030, 1.125), (.004, 1.16)], 8, False, 'HeroPaint', IRON)
    for a, b in zip(P[:-1], P[1:]):
        for z, r in ((H, .022), (H - .085, .011), (.13, .013)): bar((a, d, z), (b, d, z), r)
        w = (b - a - .16)/3
        for k in range(3):
            x0, x1 = a + .08 + k*w, a + .08 + (k + 1)*w; c, h = (x0 + x1)/2, (.13 + H - .085)/2
            for x in (x0 + .035, x1 - .035): bar((x, d, .13), (x, d, H - .085), .010)
            for r in (.245, .155): t = np.linspace(0, tau, 25); tube([(c + r*np.cos(q), d, h + r*np.sin(q)) for q in t], .011, 4, 'HeroPaint', IRON)
            box(c - .055, c + .055, d - .022, d + .022, h - .055, h + .055, mat='HeroPaint', tone=IRON, bevel=.006)
            for s in (-1, 1):
                for q in (-1, 1): e = np.array([s*(w/2 - .035), q*(h - .13)]); f = e/np.hypot(*e); bar((c + f[0]*.05, d, h + f[1]*.05), (c + e[0], d, h + e[1]), .009)
            bar((c, d, h + .245), (c, d, H - .085), .008); bar((c, d, .13), (c, d, h - .245), .008)


def green():
    r = np.random.default_rng(1913)
    for x in np.arange(X0 + 2.6, X1 - 1., 3.55): x = x + r.uniform(-.25, .25); w = r.uniform(.55, .85); g.hedge([(x - w/2, FENCE + .62, .0), (x + w/2, FENCE + .62, .0)], .62, r.uniform(.98, 1.12), each=230, size=.07)
    for x in (-12.4, -8.6, 11.1, 15.4): g.ball(x, -21.3 if x < 14 else -18.6, .0, .40, .82, each=240, size=.06)
    for y in (-14.2, -11.6, 2.2): g.ball(15.6, y, .0, .36, .74, each=240, size=.06)


def lamps():
    """Black posts as high as a hip with a light ring under the cap."""
    for x, y in ((-10.3, -21.2), (-5.2, -21.2), (9.6, -21.4), (13.4, -21.4), (15.7, -16.2), (15.7, 3.6)):
        with m.at(x, y): turned(0, 0, [(.075, -.4), (.075, .74)], 12, False, 'HeroPaint', IRON); turned(0, 0, [(.066, .74), (.066, .86)], 12, False, 'HeroPaint', (.62, .60, .54)); turned(0, 0, [(.078, .86), (.078, .95), (.004, .97)], 12, False, 'HeroPaint', IRON)


def build(): fence(); green(); lamps()
