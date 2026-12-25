"""The Institute of Manuscripts, once a girls' school (1901): two storeys of stone in light and dark courses, a middle part with a carved
portal, a balcony, three pairs of horseshoe windows, rows of stone drops and little battlements."""
from old import *
band_, plain, pale, dim, carve, frame_, wood_, roof_ = ('e0c591', STRIPE), ('d8bf8e', STONE), ('e6cf9d', STONE), ('c2a26a', STONE), ('d0b279', STONE), 'e8e8e6', '2f1d16', '8d8a84'
day, dusk, iron = ('93a3ac', PANE), ('55636c', PANE), '2f2d2c'

def carved(x, z, w, h):
    """A sunk panel with leaves."""
    slab(carve, x, 0, z, w, h, .06); n = max(2, round(w/.32))
    for i in range(n): c = x + w*((i + .5)/n - .5); r = w/n*.42; m.face(pale, *[(c + a*r, -.085, z + h/2 + b*h*.38) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]); m.face(dim, *[(c + a*r*.45, -.095, z + h/2 + b*h*.17) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))])
def upper_window(x, w=1.35, k=pale):
    s = (x, 7.6, w, 2.75, 'tudor'); hood(k, .2, .34, .12, *s, foot=9.55)
    box(k, x, -.09, 7.45, w + .3, .18, .15, 'b'); carved(x, 6.7, w + .1, .66)
    return [(0, 0), (0, .32)], sash(*s, frame_, day, 1, (.62,), .07), s, {}
def lower_window(x, w=1.35, bars=1):
    s = (x, 3.0, w, 2.2, 'flat'); box(pale, x, -.08, 2.86, w + .24, .16, .14, 'b'); slab(carve, x, 0, 2.2, w + .06, .6, .05); consoles(pale, x - w/2, x + w/2, 2.28, .08, .46, .1, .2)
    for t in (-1, 1): box(pale, x + t*(w/2 - .06), .1, 4.72, .24, .3, .2, 'b'); box(pale, x + t*(w/2 - .02), .1, 4.5, .14, .26, .22, 'b')
    slab(dim, x, 0, 5.2, w + .34, .1, .07)
    return [(0, 0), (0, .32)], sash(*s, frame_, dusk, bars, (.62,), .07), s, {}

def storeys(a, xs, k, w=1.35, cellar=True):
    c = [([(0, 0), (0, .25)], sash(x, .45, .8, .95, 'round', frame_, dusk, 1, (), .05, n=8), (x, .45, .8, .95, 'round'), dict(n=8)) for x in xs] if cellar else []
    bay(plain, -a, a, 0, 2.1, c); bay(k, -a, a, 2.1, 6.4, [lower_window(x, w) for x in xs]); bay(k, -a, a, 6.4, 11.4, [upper_window(x, w) for x in xs]); quad(plain, -a, a, 11.4, 12.5)
    zs = [-a] + [t for x in xs for t in (x - w/2 - .34, x + w/2 + .34)] + [a]
    for p, q in zip(zs[::2], zs[1::2]):
        if q - p > .1: slab(pale, (p + q)/2, 0, 9.5, q - p, .13, .12)
    slab(pale, 0, 0, 11.42, 2*a, .12, .12); drops(pale, -a + .05, a - .05, 11.55, .3, .42, .2); slab(pale, 0, 0, 11.95, 2*a, .1, .22)

def middle():
    a, f, back = 7.75, -27.25, -16.; plan = [(-a, f), (a, f), (a, back), (-a, back)]; T = 14.7
    prism(plain, [(-a, f), (a, f), (a, -22.), (-a, -22.)], FOOT, 0., None, plain); lid(roof_, plan, T)
    for q in ([(-a, back), (-a, f), (-1.75, f)], [(1.75, f), (a, f), (a, back)]): course(pale, q, ledge(2.05, .2, .1), False)
    course(pale, plan[-1:] + plan[:3], ledge(6.3, .1, .06), False)
    for i, w in edges(plan):
        h = w/2
        if i == 0: front(h)
        elif i == 2: quad(plain, -h, h, 12.4, T)
        else:                                                            # one window on each short side, close to the street
            x = -h + 2.6 if i == 1 else h - 2.6; bay(plain, -h, h, 0, 2.1); bay(band_, -h, h, 2.1, 6.4, [lower_window(x, 1.05)]); bay(band_, -h, h, 6.4, 11.4, [upper_window(x, 1.05)]); quad(plain, -h, h, 11.4, T)
            slab(pale, 0, 0, 11.42, w, .12, .12); drops(pale, -h, h, 11.55, .3, .42, .2)
        slab(pale, 0, 0, 12.42, w, .1, .14); drops(pale, -h + .02, h - .02, 12.55, .36, .72, .34); slab(pale, 0, 0, 13.27, w + .3, .14, .36)
        slab(carve, 0, 0, 13.75, w, .55, .1); n = round(w/.42)
        for j in range(n): c = w*((j + .5)/n - .5); m.face(dim, *[(c + p*.15, -.12, 14.02 + q*.2) for p, q in ((-1, -.6), (0, -1), (1, -.6), (0, 1))])
        merlons(pale, -h - .22, h + .22, 14.88, .34, .42, .56, -.3); box(pale, -h - .08, -.08, 14.88, .42, .42, .8, 'u')
    course(pale, plan, [(14.3, .1), (14.4, .24), (14.55, .28), (14.6, .42), (14.75, .44), (14.88, .42), (14.88, -.05)])

def front(h):
    xs = (-4.55, -3.05, 3.05, 4.55); door_ = (0, .1, 1.8, 4.05, 'tudor')
    c = [([(0, 0), (0, .25)], sash(x, .5, .72, 1.05, 'round', frame_, dusk, 1, (), .05, n=8), (x, .5, .72, 1.05, 'round'), dict(n=8)) for x in xs]
    bay(plain, -h, -1.6, 0, 2.1, c[:2]); bay(plain, 1.6, h, 0, 2.1, c[2:]); bay(band_, -h, -1.6, 2.1, 6.4, [lower_window(x, 1.02) for x in xs[:2]]); bay(band_, 1.6, h, 2.1, 6.4, [lower_window(x, 1.02) for x in xs[2:]])
    bay(plain, -1.6, 1.6, 0, 6.4, [([(.16, 0), (.14, .16), (0, .2), (0, .5)], leaf, door_, {})])
    hood(carve, .22, .75, .08, 0, 1.55, 1.9, 3.25, 'flat'); hood(pale, .75, .92, .16, 0, 1.5, 1.9, 3.3, 'flat')
    for s in (-1, 1):
        for i in range(6): z = 1.8 + .52*i; m.face(pale, *[(s*1.42 + p*.2, -.1, z + q*.24) for p, q in ((-1, 0), (0, -1), (1, 0), (0, 1))]); m.face(dim, *[(s*1.42 + p*.09, -.11, z + q*.11) for p, q in ((-1, 0), (0, -1), (1, 0), (0, 1))])
        lathe_drop(s*.95, 4.75)
    for i in range(7): x = (i - 3)*.4; m.face(pale, *[(x + p*.17, -.1, 5.27 + q*.2) for p, q in ((-1, 0), (0, -1), (1, 0), (0, 1))])
    slab(pale, 0, 0, 5.72, 2.6, .5, .08)
    for x in (-3.8, 3.8): order(x, -.02, 2.95, 1.75, .13, pale, 8)
    # three pairs of horseshoe windows
    ps = [(p, p + s*.72) for p in (-3.8, 0, 3.8) for s in (-1, 1)]; ops = []
    for p, x in ps:
        s = (x, 7.6, 1.02, 2.85, 'round'); ops.append(([(.1, 0), (.08, .1), (0, .12), (0, .4)], sash(*s, frame_, day, 1, (.6,), .06, n=10), s, dict(n=10)))
        hood(pale, .2, .34, .13, *s, n=10, foot=9.75); box(pale, x, -.12, 7.45, 1.2, .24, .15, 'b')
        if p: carved(x, 6.72, 1.02, .66)
    bay(band_, -h, h, 6.4, 11.4, ops); quad(plain, -h, h, 11.4, 14.7)
    for x in (-3.8, 0, 3.8): order(x, .02, 7.6, 2.3, .13, pale, 8)
    for x0, x1 in ((-h, -5.7), (-2., -1.75), (1.75, 2.), (5.7, h)): slab(pale, (x0 + x1)/2, 0, 9.7, x1 - x0, .13, .12)
    slab(pale, 0, 0, 11.02, 2*h - 2.4, .14, .14); slab(pale, 0, 0, 11.42, 2*h - 2.2, .12, .12); drops(pale, -h + 1.15, h - 1.15, 11.55, .3, .42, .2)
    # the balcony
    box(pale, 0, -.72, 6.62, 6.3, 1.44, .22, 'b'); box(pale, 0, -.6, 6.45, 6., 1.2, .17, 'b'); railing(iron, [(-3.1, 0), (-3.1, -1.36), (3.1, -1.36), (3.1, 0)], 6.84, .95, .2)
    for s in (-1, 1):
        for x in (2.0, 2.55): box(carve, s*x, -.5, 6.05, .3, 1., .4, 'b'); box(carve, s*x, -.32, 5.6, .28, .64, .45, 'b'); box(carve, s*x, -.16, 5.2, .26, .32, .4, 'b')
    box(dim, 0, -.35, FOOT, 2.6, .7, .1 - FOOT, 'bu')

def lathe_drop(x, z):
    m.face(pale, *[(x + .2*cos(t) + .06*sin(t)*0, -.12, z + .3*sin(t) + (.12 if sin(t) > .9 else 0)) for t in [tau*i/10 for i in range(10)]]); m.face(dim, *[(x + .1*cos(t), -.13, z - .03 + .16*sin(t)) for t in [tau*i/8 for i in range(8)]])

def leaf(y):
    sash(0, .1, 1.8, 4.05, 'tudor', wood_, dusk, 1, (.68,), .1)(y); quad(wood_, -.85, .85, .1, 1.05, y - .05)
    for s in (-1, 1):
        for z in (1.5, 2.1): quad(wood_, s*.44 - .4, s*.44 + .4, z, z + .08, y - .045)
        quad(wood_, s*.44 - .05 + .0, s*.44 + .05, 1.05, 2.75, y - .042)

def build(outline):
    stripes(); L, R, f, b, e = -27.85, 27.85, -23.1, 27.2, .22
    plan = [(L, f), (R, f), (R, -17.4), (R - e, -17.4), (R - e, b), (16., b), (16., 18.5), (3.85, 18.5), (3.85, 11.6), (12., 11.6), (12., 2.35), (15.4, 2.35), (15.4, -7.75), (5.1, -7.75), (5.1, -2.15), (-5.4, -2.15), (-5.4, -4.9), (-10.45, -4.9), (-10.45, -11.15),
            (-16.45, -11.15), (-16.45, 6.5), (-13.3, 6.5), (-13.3, 16.05), (L + e, 16.05), (L + e, -17.4), (L, -17.4)]
    foot(plain, plan); lid(roof_, plan, 13.05)
    for i, w in edges(plan):
        a = w/2
        if i == 0:
            for s in (-1, 1):
                with frame(s*17.8, 0):
                    storeys(10.05, [(j - 2.5)*3.05 - s*.75 for j in range(6)], band_); x = s*9.; slab(band_, x, 0, 2.15, 2.1, 9.2, .14); slab(plain, x, 0, 0, 2.1, 2.1, .16)
        elif i in (2, 25) or w < 1: storeys(a, [0] if w > 5 else [], band_, 1.05, False)
        elif i in (3, 24) and w > 9:                                    # the long sides: windows in threes
            n = round(w/6.4); storeys(a, [w*((j + .5)/n - .5) + t for j in range(n) for t in (-1.55, 0, 1.55)], plain, .95)
        elif i == 23: storeys(a, [(j - 1)*3.6 for j in range(3)], plain)
        else: n = int(w/3.1); storeys(a, [w*((j + .5)/n - .5) for j in range(n)], plain, 1.1, False)
    course(pale, plan, ledge(2.05, .2, .1)); course(pale, plan, ledge(6.3, .1, .06)); course(carve, plan, [(12.3, .05), (12.4, .12), (12.8, .4), (12.82, .4)]); course('5e5d5b', plan, [(12.82, .4), (12.84, .56), (12.95, .56), (13.12, -.1)])
    middle()
    for x, y in ((-6.6, -14.5), (6.6, -14.5), (-20, 2), (20, 4), (22, -15)): box(plain, x, y, 13., .8, .8, 2.2, 'u'); box(pale, x, y, 15.2, 1., 1., .2)
