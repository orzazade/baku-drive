"""The street gate before the square: piers with vases, seven double leaves of black iron with silver ornament, a low wall that goes on to both sides."""
import numpy as np
import shape as sh, ring, mason, carve, finestone as fs
from ring import tubes
from wall import LIME, look, trim, box, bars, IRON, SILVER, leaves, star
Y = -159.; PIERS = -24.3, 7.2; REACH = -40.6, 23.5; T = 3.55


def turned(x, y, prof, tone, n=20): a = np.arange(n)*2*np.pi/n; ring.loft(np.array([np.column_stack([x + r*np.cos(a), y + r*np.sin(a), np.full(n, z)]) for r, z in prof]), 'HeroStone', tone, caps=True)


def vase(x, y, z, s=1.):
    """A tall stone vase with a belt of leaves, on a square foot."""
    P = [(.42, 0), (.42, .10), (.30, .16), (.20, .30), (.18, .40), (.26, .46), (.26, .52), (.20, .56), (.34, .72), (.52, .95), (.62, 1.25), (.64, 1.45), (.58, 1.55), (.60, 1.60), (.50, 1.66), (.34, 1.82), (.27, 2.02), (.30, 2.10), (.46, 2.22), (.50, 2.28), (.44, 2.30), (.20, 2.31)]; turned(x, y, [(r*s, z + h*s) for r, h in P], LIME*1.06, 24)
    for i in range(12):
        a = i*np.pi/6; L = np.array([[np.cos(a + w)*(r + .03)*s + x, np.sin(a + w)*(r + .03)*s + y, z + h*s] for w, r, h in ((0, .36, .72), (0, .54, .95), (0, .64, 1.22))]); tubes(L[:-1], L[1:], [.055*s, .045*s], 'HeroStone', LIME*1.1, 5, r2=[.045*s, .015*s]); b = [x + np.cos(a)*.665*s, y + np.sin(a)*.665*s, z + 1.40*s]; tubes([[*b[:2], b[2] - .05*s]], [[*b[:2], b[2] + .06*s]], .06*s, 'HeroStone', LIME*1.1, 6)


def pier(x, s):
    """A square pier with a crown of small niches, a leaf scroll towards the low wall, a ball."""
    w = .95; H = 5.0
    for k in range(4):
        with mason.at(x + (w if k == 1 else -w if k == 3 else 0), Y + (w if k == 2 else -w if k == 0 else 0), k):
            fs.wall(-w, w, -3., H, look=look, length=(.45, .95), low=.36, high=.42, seed=170 + k + int(x), deep=-.4)
            def band(prof): P = np.array(prof); S = np.array([[[e*(w + d) if abs(e) == 1 else 0., d, z] for d, z in P] for e in (-1, 0, 1)]); o, u, d = mason.here[-1]; ring.loft(o + S@np.array([u, d, [0, 0, 1.]]), 'HeroStone', trim()[0], caps=False)
            band([(-.02, -.5), (.10, -.5), (.10, .42), (.04, .52), (-.02, .55)]); band([(-.02, H - 1.0), (.05, H - 1.0), (.08, H - .94), (-.02, H - .90)]); band([(-.02, H - .12), (.22, H - .12), (.30, H - .02), (.36, H + .06), (.36, H + .22), (-.2, H + .30)])
            for r, (n, z0, z1, d0) in enumerate(((7, H - .72, H - .46, .06), (6, H - .46, H - .18, .14))):
                for i in range(n): c = -w - d0*.5 + (i + .5)*(2*w + d0)/n; g = (w*2 + d0)/n*.42; box(c - g, c + g, [(-.02, z0 + .10), (d0*.4, z0), (d0 + .08, z1 - .06), (d0 + .08, z1), (-.02, z1)], trim()[0]*(1 - .08*(i % 2)))
            if k == 0: carve.edge([[-.42, 1.2], [.42, 1.2], [.42, 3.3], [-.42, 3.3]], [(-.05, 0), (-.03, .04), (.03, .04), (.05, 0)], 0., tone=LIME*1.05)
    ring.loft(np.array([[[x + a*r, Y + b*r, z] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((w + .1, H + .25), (w - .1, H + .40), (.55, H + .5), (.55, H + .85), (.62, H + .9), (.62, H + 1.))]), 'HeroStone', LIME*1.04); vase(x, Y, H + .98, .98)
    # the wing: a wall that swings down from the pier, with a ball on its end
    t = np.linspace(0, 1, 13); a = np.column_stack([s*(w - .06*(t < 1e-9) + 2.6*t), T + .25 + (H - .9 - T)*(1 - np.sin(t*np.pi/2))]); P = np.concatenate([[[s*(w - .06), -3.], [s*(w + 2.6), -3.]], a[::-1]]) + [x, 0]
    with mason.at(0, Y, 0):
        carve.plate(P, [], -.40, .40, bevel=.02, tone=LIME, back=True); carve.edge(a[::-s] + [x, 0], [(-.03, -.385), (-.0, -.46), (.10, -.50), (.14, -.4), (.14, .4), (.10, .50), (.0, .46), (-.03, .385)][::-1], 0., tone=trim()[0], shut=False, ends=True)
        for q, r, h in (((1.45, T + .55), .42, 1), ((2.6, T - .1), .26, -1)): u = np.linspace(0, 1, 21); an = np.pi/2 + h*s*2.7*np.pi*u; carve.edge(np.stack([x + s*q[0] + r*(1 - .82*u)*np.cos(an), q[1] + r*(1 - .82*u)*np.sin(an)], 1), [(-.06, -.10), (-.06, 0), (-.02, .08), (.02, .08), (.06, 0), (.06, -.10), (-.06, -.10)], .40, tone=LIME*1.08, shut=False, ends=True)
    xb = x + s*(w + 3.0); turned(xb, Y, [(.50, T + .1), (.50, T + .30), (.30, T + .36), (.24, T + .46)], LIME*1.04, 16); a = np.linspace(-1.2, np.pi/2 - .02, 9); turned(xb, Y, [(.42*np.cos(q), T + .84 + .42*np.sin(q)) for q in a], LIME*1.06, 20)


def low(x0, x1):
    m, h = (x0 + x1)/2, (x1 - x0)/2
    for k in (0, 2):
        with mason.at(m, Y + (-.32 if k == 0 else .32), k):
            fs.wall(-h, h, -3., T, look=look, length=(.5, 1.05), low=.36, high=.42, seed=180 + k + int(abs(x0)), deep=-.4); n = max(2, int(2*h/1.3))
            for i in range(n): a, b = -h + 2*h*i/n + .006*(i == 0), -h + 2*h*(i + 1)/n - .006*(i == n - 1); box(a, b, [(-.02, -.4), (.10, -.4), (.10, .45), (.03, .55), (-.02, .55)], trim()[0]); box(a, b, [(-.33, T), (.08, T), (.14, T + .07), (.14, T + .18), (-.33, T + .26)], trim()[0])
            for i in range(max(1, int(2*h/3.4))): c = -h + (i + .5)*2*h/max(1, int(2*h/3.4)); q = [[c - 1.25, .95], [c + 1.25, .95], [c + 1.25, T - .4], [c - 1.25, T - .4]]; carve.edge(q, [(-.10, 0), (-.06, .05), (.04, .05), (.08, .0)], 0., tone=trim()[0])
    for x in (x0, x1):
        with mason.at(x, Y, 3 if x == x0 else 1): box(-.32, .32, [(-.03, -3.), (.0, -3.), (.0, T), (-.03, T)], LIME)


def irons():
    """Fourteen leaves between round posts with points; a silver fan on each pair."""
    a, b = PIERS[0] + 1.0, PIERS[1] - 1.0; n = 7; p = (b - a)/n; x = a + np.arange(n + 1)*p; up = np.array([0, 0, 1.])
    for q in x[1:-1]: tubes([[q, Y, -3.]], [[q, Y, 3.25]], .075, 'HeroSteel', IRON, 10); turned_iron(q, 3.25)
    with mason.at(0, Y, 0):
        for i in range(n):
            c = (x[i] + x[i + 1])/2; leaves(c, .10, 2.85, p - .22, ornament=False, step=.135, lace=False); k = np.arange(x[i] + .25, x[i + 1] - .2, .27); bars(np.column_stack([k, 0*k, 0*k + 2.85]), np.column_stack([k, 0*k, 0*k + 3.05]), .016, SILVER, 5); star(c, 1.25, .05, .42); star(c, 2.42, .05, .20)
            for s in (-1, 1): t = np.linspace(0, 1, 13); bars(np.column_stack([c + s*(.45 + .55*t[:-1]), 0*t[1:] + .05, 1.05 + .32*np.sin(np.pi*t[:-1])]), np.column_stack([c + s*(.45 + .55*t[1:]), 0*t[1:] + .05, 1.05 + .32*np.sin(np.pi*t[1:])]), .022, SILVER, 5)


def turned_iron(x, z): tubes([[x, Y, z], [x, Y, z + .08], [x, Y, z + .22]], [[x, Y, z + .08], [x, Y, z + .22], [x, Y, z + .55]], [.10, .06, .07], 'HeroSteel', SILVER, 8, r2=[.10, .09, .008])


def build(): pier(PIERS[0], -1); pier(PIERS[1], 1); low(REACH[0], PIERS[0] - 3.5); low(PIERS[1] + 3.5, REACH[1]); irons()
