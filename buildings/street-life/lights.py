"""Group 1: traffic lights. The lamps look to -Y, towards the cars that wait. Zero is the pavement."""
import numpy as np
from math import cos, sin, pi, tau, radians
from shapes import Piece, turn, rounded, circle, lin
DARK, POST, CASE = '2b2e30', '34383a', '17191a'


def visor(p, R, deep, n=6):
    """A hood round the upper part of a lamp: thin, closed, slightly lower in front."""
    a = np.linspace(radians(-28), radians(208), n + 1); I, O = R*1.02, R*1.02 + .006
    P = lambda r, y, q: np.array([r*cos(q), y, r*sin(q)]); d = lambda q: -deep*(.62 + .38*max(sin(q), -.2))
    for i in range(n):
        q, w = a[i], a[i + 1]
        for r, s in ((O, 1), (I, -1)):
            Q = [P(r, .004, q), P(r, .004, w), P(r, d(w), w), P(r, d(q), q)]; N = [np.array([cos(t), 0, sin(t)])*s for t in (q, w, w, q)]; p.oriented('StreetMetal', Q, N, [(0, 0), (.05, 0), (.05, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], CASE)
        p.oriented('StreetMetal', [P(I, d(q), q), P(O, d(q), q), P(O, d(w), w), P(I, d(w), w)], [(0, -1, 0)]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], CASE)
        p.oriented('StreetMetal', [P(I, .004, q), P(O, .004, q), P(O, .004, w), P(I, .004, w)], [(0, 1, 0)]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], CASE)
    for q, s in ((a[0], 1), (a[-1], -1)):
        t = np.array([sin(q), 0, -cos(q)])*s; p.oriented('StreetMetal', [P(I, .004, q), P(O, .004, q), P(O, d(q), q), P(I, d(q), q)], [t]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], CASE)


def lamp(p, mat, x, z, y, R, n=14):
    """One lens, a shallow dome that stands a little out of the case, with its hood."""
    with p.at(x=90, at=(x, y, z)):      # local z looks to -Y
        a = np.arange(n)/n*tau; c, s = np.cos(a), np.sin(a); r = R*.94; V = [(r*u, r*v, .002) for u, v in zip(c, s)] + [(0, 0, .014)]; N = [(.3*u, .3*v, 1) for u, v in zip(c, s)] + [(0, 0, 1)]; uv = [(.5 + .5*u, .5 + .5*v) for u, v in zip(c, s)] + [(.5, .5)]
        p.oriented(mat, V, N, uv, [(i, (i + 1) % n, n) for i in range(n)], 'ffffff'); p.oriented(mat, [(r*u, r*v, .002) for u, v in zip(c, s)], [(0, 0, -1)]*n, uv[:-1], [(0, i, i + 1) for i in range(1, n - 1)], 'ffffff')
    with p.at(at=(x, y, z)): visor(p, R, R*1.25 if R > .08 else R*.9)


def head(p, x, z, lamps, R=.15, y=-.14, w=None, n=14):
    """Lamps one above the other from z upwards (the lowest first), in a black case. Returns the top."""
    s = R*2.22; w = w or R*2.35; h = s*len(lamps); d = R*1.15
    c = R*.10; O = [(x - w/2 + c, y), (x + w/2 - c, y), (x + w/2, y + c), (x + w/2, y + d*.45), (x + w*.36, y + d*.82), (x + w*.14, y + d), (x - w*.14, y + d), (x - w*.36, y + d*.82), (x - w/2, y + d*.45), (x - w/2, y + c)]; p.prism('StreetMetal', O, z, z + h, 'z', CASE)
    for i in range(1, len(lamps)): p.box('StreetMetal', (x - w/2 - .003, y - .003, z + s*i - .004), (x + w/2 + .003, y + d*.42, z + s*i + .004), '0d0e0f')
    for i, m in enumerate(lamps): lamp(p, m, x, z + s*(i + .5), y, R, n)
    return z + h


def plate(p, x, z, size, y, mat='LightCount'):
    """The countdown: a black case and a flat plate on it with the whole picture (0 to 1)."""
    s = size/2; p.box('StreetMetal', (x - s - .02, y, z - s - .02), (x + s + .02, y + .10, z + s + .02), CASE, bevel=.012)
    p.box(mat, (x - s, y - .004, z - s), (x + s, y + .001, z + s), 'ffffff', faces={'y': ((0, 0, 1, 1), None, None)}, shift=(0, 0))
    p.box('StreetMetal', (x - s - .02, y - .075, z + s + .006), (x + s + .02, y + .02, z + s + .013), CASE)


def strip(p, x, y, z0, z1, w=.035, axis='z', both=False):
    """The lit strip: a flat lamp on the front of the post or the arm."""
    if axis == 'z': p.box('StreetMetal', (x - w/2 - .008, y, z0 - .01), (x + w/2 + .008, y + .03, z1 + .01), CASE); p.box('LightStrip', (x - w/2, y - .006, z0), (x + w/2, y + .001, z1), 'ffffff')
    else: p.box('StreetMetal', (z0 - .01, y, x - w/2 - .008), (z1 + .01, y + .03, x + w/2 + .008), CASE); p.box('LightStrip', (z0, y - .006, x - w/2), (z1, y + .001, x + w/2), 'ffffff')


RAY = ['LightGreen', 'LightAmber', 'LightRed']


def square(p, high, w=.14, z0=-.06, foot=True, cap=True):
    """The black square post of the city: cut corners, one groove down each side, a low cover round the bolts."""
    h, c, g, d = w/2, w*.13, w*.07, w*.06; side = [(-h + c, -h), (-g, -h), (0, -h + d), (g, -h), (h - c, -h)]; O = []
    for k in range(4): O += [(x*[1, 0, -1, 0][k] - y*[0, 1, 0, -1][k], x*[0, 1, 0, -1][k] + y*[1, 0, -1, 0][k]) for x, y in side]
    p.prism('StreetMetal', O, z0, high, 'z', POST, caps=(False, True))
    if foot: p.box('StreetMetal', (-w*.85, -w*.85, z0), (w*.85, w*.85, .05), '3b3a37', bevel=.012, skip='z')
    if cap: p.box('StreetMetal', (-h - .006, -h - .006, high - .004), (h + .006, h + .006, high + .022), DARK, bevel=.008)


def hung(p, z, lamps, R, n=14, side=None, y=-.05):
    """A case beside the post, on two short arms."""
    w = R*2.35; x = side if side is not None else -(.07 + .045 + w/2); H = R*2.22*len(lamps); head(p, x, z, lamps, R, y, n=n)
    for q in (z + H*.12, z + H*.88): p.box('StreetMetal', (x + w/2 - .01, -.02, q - .018), (-.06, .02, q + .018), POST)
    return z + H


def light_post():
    p = Piece('LightPost', 'Car light on its own post: 20 cm lamps beside the post, towards the road, small repeater right under them', limit=1200, hit=((0, 0, 1.7), (.28, .28, 3.4)))
    square(p, 3.34, .16); hung(p, 1.98, RAY, .05, 8, -.185); hung(p, 2.40, RAY, .105, side=-.248); return p


def light_post_count():
    p = Piece('LightPostCount', 'Newer car light on a post: countdown above the lamps, lit strip down the post, repeater', limit=1200, hit=((0, 0, 1.8), (.28, .28, 3.6)))
    square(p, 3.62, .16); hung(p, 1.98, RAY, .05, 8, -.185); z = hung(p, 2.40, RAY, .105, side=-.248); plate(p, -.268, z + .17, .26, -.05); p.box('StreetMetal', (-.13, -.02, z + .15), (-.06, .02, z + .19), POST); strip(p, 0, -.092, .75, 3.46, .04); return p


def light_arm():
    p = Piece('LightArm', 'Car lights on an arm over the road: arm 5.6 m towards -X with two lights and a countdown, one light on the post, lit strips', limit=1200, hit=((0, 0, 3.0), (.42, .42, 6.0)))
    square(p, 6.15, .20); y = 5.72
    p.prism('StreetMetal', [(-.055, y - .075), (.055, y - .075), (.055, y + .075), (-.055, y + .075)], -5.6, -.06, 'x', POST, caps=(True, False)); p.box('StreetMetal', (-.42, -.012, y - .30), (-.09, .012, y - .07), POST)
    for x in (-5.05, -2.45):
        p.box('StreetMetal', (x - .035, .03, 5.10), (x + .035, .075, 6.10), POST); head(p, x, 5.08, RAY, .15, -.145)
    plate(p, -4.62, 5.98, .30, -.12); strip(p, y, -.082, -4.2, -2.75, axis='x'); strip(p, 0, -.112, 3.75, 5.55, .045)
    x = -(.10 + .045 + .118); head(p, x, 2.42, RAY, .10, -.05, n=10)
    for q in (2.50, 3.0): p.box('StreetMetal', (x + .10, -.02, q - .018), (-.09, .02, q + .018), POST)
    return p


def light_repeater():
    p = Piece('LightRepeater', 'Small repeater for the driver at the stop line, to hang on any post: middle of the lamps 1.55 m up, its back on y = 0', limit=1200, hit=None)
    p.box('StreetMetal', (-.02, -.05, 1.43), (.02, .0, 1.47), POST); p.box('StreetMetal', (-.02, -.05, 1.63), (.02, .0, 1.67), POST); head(p, 0, 1.38, RAY, .05, -.107, n=12); p.about = dict(hangs=True); return p


def light_walk():
    p = Piece('LightWalk', 'Pedestrian light on a post: standing and walking man, countdown between them, call button', limit=1200, hit=((0, 0, 1.45), (.18, .18, 2.9)))
    square(p, 2.92, .10); z = 2.10
    for q in (z + .08, z + .62): p.box('StreetMetal', (-.02, -.13, q - .02), (.02, -.04, q + .02), POST, skip='yY')
    s = .235; y = -.25; p.box('StreetMetal', (-.125, y, z), (.125, y + .13, z + 3*s), CASE, bevel=.014)
    man(p, 'LightGo', 0, z + s*.5, y, .095, True); man(p, 'LightStop', 0, z + s*2.5, y, .095, False)
    p.box('LightCount', (-.095, y - .004, z + s*1.5 - .095), (.095, y + .001, z + s*1.5 + .095), 'ffffff', faces={'y': ((0, 0, 1, 1), None, None)}, shift=(0, 0))
    for i in range(3): p.box('StreetMetal', (-.115, y - .085, z + s*(i + 1) - .016), (.115, y + .02, z + s*(i + 1) - .010), CASE)
    p.box('StreetMetal', (-.05, -.105, 1.02), (.05, -.045, 1.20), 'e0a818', bevel=.01); 
    with p.at(x=90, at=(0, -.105, 1.09)): p.lathe('StreetMetal', [(.022, -.002), (.022, .008), (0, .012)], 8, 'c9ccce')
    return p


def man(p, mat, x, z, y, h, walks):
    """A flat figure on a black field, cut from the lamp itself (one closed plate)."""
    k = h/1.0
    F = [(-.13, -.95), (.13, -.95), (.13, -.25), (.30, -.20), (.30, .45), (.18, .52), (-.18, .52), (-.30, .45), (-.30, -.20), (-.13, -.25)] if not walks else [(-.52, -.95), (-.30, -.95), (.02, -.38), (.30, -.95), (.52, -.95), (.22, -.10), (.20, .16), (.46, -.02), (.52, .12), (.18, .52), (-.16, .52), (-.50, .20), (-.42, .06), (-.14, .22), (-.16, -.14)]
    p.prism(mat, [(x + a*k, z + b*k) for a, b in F], y - .006, y + .001, 'y', 'ffffff', caps_uv=lambda O: np.full((len(O), 2), .5)); p.prism(mat, [(x + a*k, z + (b + .76)*k) for a, b in circle(.19, 8)], y - .006, y + .001, 'y', 'ffffff', caps_uv=lambda O: np.full((len(O), 2), .5))


PIECES = [light_post, light_post_count, light_arm, light_repeater, light_walk]
