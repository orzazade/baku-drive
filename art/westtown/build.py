"""Rebuild the models of West Town, or pass a list of names after --.
blender -b -t 4 --factory-startup --python-exit-code 1 -P build.py -- WestTownTower"""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent/'places'))
import stone as workshop
from stone import *
workshop.root = here                       # its `save` writes beside this file

cream, belt, red, base = 'f0e4c8', 'f7efda', 'cb8471', 'dfcfac'
inner, rail, frame_, white, roof_ = 'c27a67', '24262a', '2b2d31', 'eceae4', '6e6b68'
F = 3.15

def quad(k, x0, x1, z0, z1, y):
    m.face(k, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))

def hole(k, x0, x1, z0, z1, a, b, c, d, deep, side=None, y=0., back=None):
    """A piece of wall x0..x1, z0..z1 with an opening a..b, c..d that goes `deep` in. Closed all round."""
    side = side or k
    for p in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, d, z1)):
        if p[1] - p[0] > .004 and p[3] - p[2] > .004: quad(k, *p, y)
    i = y + deep
    m.face(side, (a, y, c), (a, i, c), (a, i, d), (a, y, d))
    m.face(side, (b, i, c), (b, y, c), (b, y, d), (b, i, d))
    m.face(side, (a, y, c), (b, y, c), (b, i, c), (a, i, c))
    m.face(side, (a, i, d), (b, i, d), (b, y, d), (a, y, d))
    if back: quad(back, a, b, c, d, i)

def glazed(x0, x1, z0, z1, y, bars=1, split=None, k=glass):
    """Glass in a dark frame, with `bars` uprights and a cross bar at `split` of the height."""
    quad(frame_, x0, x1, z0, z1, y)
    w, e = (x1 - x0)/(bars + 1), .055
    rows_ = [(z0, z1)] if split is None else [(z0, z0 + (z1 - z0)*split), (z0 + (z1 - z0)*split, z1)]
    for i in range(bars + 1):
        for p, q in rows_:
            quad(k, x0 + i*w + e, x0 + (i + 1)*w - e, p + e, q - e, y - .02)

def window(k, x0, x1, z, w=1.65, low=.95, h=1.5, tone=None, bars=1):
    x = (x0 + x1)/2
    hole(k, x0, x1, z, z + F, x - w/2, x + w/2, z + low, z + low + h, .14)
    glazed(x - w/2, x + w/2, z + low, z + low + h, .14, bars, .72, tone or glass)

def railing(x0, x1, z, y0, y1, step=.24, h=1.02, sides='lr'):
    """Thin upright bars between two rails, in front (y0) and round to the wall (y1)."""
    for a, b in ((.06, .1), (h - .05, h)):
        box(rail, (x0 + x1)/2, y0 + .02, z + a, x1 - x0, .045, b - a if b - a > .03 else .04, 'b')
    n = max(2, round((x1 - x0)/step))
    for i in range(n + 1):
        x = x0 + (x1 - x0)*i/n; w = .05 if i in (0, n) else .024
        quad(rail, x - w/2, x + w/2, z + .1, z + h - .05, y0)
    if y1 - y0 > .15:
        for s, x in (('l', x0), ('r', x1)):
            if s not in sides: continue
            box(rail, x, (y0 + y1)/2, z + h - .05, .045, y1 - y0, .05, 'fb')
            c = max(1, round((y1 - y0)/.3))
            for i in range(1, c + 1):
                v = y0 + (y1 - y0)*(i - .5)/c
                f = [(x, v + .014, z), (x, v - .014, z), (x, v - .014, z + h - .05), (x, v + .014, z + h - .05)]
                m.face(rail, *(f if s == 'l' else f[::-1]))

def cooler(x, y, z):
    box('dcdad4', x, y - .15, z, .78, .3, .54, 'b')
    quad('3a3c3f', x - .3, x + .12, z + .07, z + .47, y - .31)

def french(k, x0, x1, z, cold=False, w=1.5, out=.62):
    """A glass door with a shallow balcony before it."""
    x = (x0 + x1)/2
    hole(k, x0, x1, z, z + F, x - w/2, x + w/2, z + .12, z + 2.5, .16)
    glazed(x - w/2, x + w/2, z + .12, z + 2.5, .16, 1, .76)
    b = min(x1 - x0, w + .78)/2
    box(belt, x, -out/2, z - .16, 2*b, out, .24, 'b')
    railing(x - b + .06, x + b - .06, z + .08, -out + .05, 0)
    if cold: cooler(min(x1, x + b + .28) - .1, 0, z + 1.55)

def loggia(k, x0, x1, z, back, w=2.1, deep=1.15, out=.45, doors=1, tone=None, pier=.0, solid=belt):
    """A balcony cut into the house and put out a little, its back in the second colour."""
    x = (x0 + x1)/2
    a, b = x - w/2, x + w/2
    hole(k, x0, x1, z, z + F, a, b, z + .06, z + F - .3, deep, back, back=back)
    for i in range(doors):
        c = a + w*(i + .5)/doors
        d = min(.8, w/doors/2 - .15)
        glazed(c - d, c + d, z + .08, z + 2.45, deep - .03, 1, .76, tone or glass)
    if out: box(solid, x, -out/2, z - .16, w + .1, out, .24, 'b')
    railing(a, b, z + .08, -out + .04, 0 if out else .03, .22)

def ledge(k, x, z, w, h=.2, d=.12):
    box(k, x, -d/2, z, w, d, h, 'b')

def lip(k, i, z, w, h, d):
    ledge(k, 0, z, w + (2*d if i % 2 == 0 else 0), h, d)

def stairs(x, w, n, rise, run, top, k='bdb3a2', y=0.):
    """Steps down from a landing `top` deep, each on its own ground so nothing overlaps."""
    box(k, x, y - top/2, 0, w, top, rise*n, 'b')
    for j in range(1, n): box(ash if j % 2 else k, x, y - top - run*(j - .5), 0, w, run, rise*(n - j), 'b')

def crown(p, z, k=belt, out=.45, h=1.1, omit=()):
    """The stepped cornice on the roof edge, with the inner side of the parapet."""
    for i, w in sides(p, omit):
        lip(k, i, z - .28, w, .2, .16)
        lip(k, i, z + .34, w, .22, out*.62)
        lip(k, i, z + .56, w, .3, out)
        quad(cream, -w/2, w/2, z, z + h - .24, 0)
    cap(p, z + .86, h - .86 + .02, k, omit)

def cap(p, z, h, k, omit=()):
    """Top and inner side of a parapet 0.3 m thick."""
    for i, w in sides(p, omit):
        m.face(k, (-w/2, 0, z), (w/2, 0, z), (w/2 - .3, .3, z), (-w/2 + .3, .3, z))
        m.face(cream, (w/2 - .3, .3, z - .8), (-w/2 + .3, .3, z - .8), (-w/2 + .3, .3, z), (w/2 - .3, .3, z))

def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def flat(k, x0, x1, y0, y1, z):
    m.face(k, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))

def vents(places, z):
    for x, y, w, d, h in places:
        box('b8b0a2', x, y, z, w, d, h); box(ash, x, y, z + h, w + .16, d + .16, .1)

def turret(x0, x1, y0, y1, z, h, k=red, front=None):
    """The higher part of the roof: red walls, cream cornice, dark flat roof with its machines."""
    p = rect(x0, x1, y0, y1)
    for i, w in sides(p):
        if i in (0, 2) and front:
            front(i, w, z)
            quad(k, -w/2, w/2, z + F, z + h, 0)
        else:
            quad(k, -w/2, w/2, z, z + h, 0)
            if i in (1, 3): glazed(1.2, 2.1, z + .1, z + 2.1, -.01, 0)
        lip(belt, i, z + F - .1, w, .16, .1)
        lip(belt, i, z + h - .55, w, .24, .25)
        lip(belt, i, z + h - .31, w, .31, .4)
    cap(p, z + h, .8, belt)
    flat('46464e', x0 + .3, x1 - .3, y0 + .3, y1 - .3, z + h - .78)
    vents([((x0 + x1)/2 - 1, y0 + 6, 1.6, 1.4, 1.3), ((x0 + x1)/2 + 1, y1 - 6, 2.2, 1.2, 1.0)], z + h - .78)

# ---------------------------------------------------------------------------------------- the houses in the yard
G, N = 4.6, 13                          # ground floor, floors above it
D = 20.6
BAYS = [('b', 13.6), ('r', 8.2), ('m', 7.5)]           # one block, from its free end to the joint
LOW = 4                                 # so many floors are red

def cells(kinds, x0, w):
    n = len(kinds)
    return [(q, x0 + w*i/n, x0 + w*(i + 1)/n) for i, q in enumerate(kinds)]

def yard_front(bays, back):
    """One long side in its own frame, x from left to right."""
    total = sum(w for _, w in bays); x = -total/2
    rng = np.random.default_rng(7 + back)
    for kind, w in bays:
        for f in range(N):
            z = G + F*f
            k = red if kind == 'r' or f < LOW else cream
            if kind == 'r':
                for q, a, b in cells('ww' if not back else 'll', x, w):
                    if q == 'w': window(k, a, b, z, 1.5)
                    else: loggia(k, a, b, z, inner, 2.3, 1.0, .35)
                ledge(belt, x + w/2, z + F - .1, w, .16, .07)
            else:
                part = {'b': 'fffl' if not back else 'lfff', 'm': 'fl' if not back else 'ff', 'n': 'lf' if not back else 'ff', 'B': 'lfff' if not back else 'fffl'}[kind]
                for q, a, b in cells(part, x, w):
                    if q == 'f': french(k, a, b, z, rng.random() < .3)
                    else: loggia(k, a, b, z, k, 1.75, .8, .5)
                if f in (LOW - 1, LOW + 2, LOW + 5): ledge(belt, x + w/2, z + F - .1, w, .18, .08)
        x += w

def yard_foot(bays, back):
    """The ground floor: pale stone, shop glass, two doors on wide steps under each red bay, a flat slab over it all."""
    total = sum(w for _, w in bays); x = -total/2
    H = G - .3
    for kind, w in bays:
        n = max(1, round(w/3.5))
        for i in range(n):
            a, b = x + w*i/n, x + w*(i + 1)/n
            c = (a + b)/2
            if kind == 'r' and not back:
                hole((base, 0), a, b, 0, H, c - 1.05, c + 1.05, .62, 3.25, .5, base)
                glazed(c - 1.05, c + 1.05, .62, 3.25, .5, 1, .78)
                if i == 0:
                    stairs(b, 7.2, 4, .155, .32, 2.0)
            else:
                g = 1.2 if w/n > 3 else .95
                low = .35 if (i + (kind == 'r')) % 2 else .9
                hole((base, 0), a, b, 0, H, c - g, c + g, low, 3.35, .22, base)
                glazed(c - g, c + g, low, 3.35, .22, 1, .74)
        x += w
    lip(base, 0, 0, total, .5, .1); lip(belt, 0, H - .02, total, .2, .75); lip(belt, 0, H + .18, total, .16, .15)

def yard_end(w, blank=False):
    """The narrow side: two rows of balconies near the middle, the rest is bare wall."""
    parts = [('x', w*.40), ('f', 2.35), ('l', 2.35), ('x', w*.6 - 4.7)] if not blank else [('x', w)]
    for f in range(N):
        z = G + F*f; x = -w/2; k = red if f < LOW else cream
        for q, s in parts:
            if q == 'x': quad(k, x, x + s, z, z + F, 0)
            elif q == 'f': french(k, x, x + s, z)
            else: loggia(k, x, x + s, z, k, 1.6, .7, .5)
            x += s
        if f in (LOW - 1, LOW + 2, LOW + 5): ledge(belt, 0, z + F - .1, w, .18, .08)
    H = G - .3
    for i in range(4):
        a, b = -w/2 + w*i/4, -w/2 + w*(i + 1)/4; c = (a + b)/2
        if blank: quad((base, 0), a, b, 0, H, 0)
        else:
            hole((base, 0), a, b, 0, H, c - 1.2, c + 1.2, .9, 3.35, .22, base); glazed(c - 1.2, c + 1.2, .9, 3.35, .22, 1, .74)
    lip(base, 1, 0, w, .5, .1); lip(belt, 1, H - .02, w, .2, .75); lip(belt, 1, H + .18, w, .16, .15)

def yard(bays, blank=()):
    L = sum(w for _, w in bays); p = rect(-L/2, L/2, -D/2, D/2); z = G + N*F
    for i, w in sides(p):
        if i in (0, 2):
            b = bays if i == 0 else bays[::-1]
            yard_front(b, i == 2); yard_foot(b, i == 2)
        else: yard_end(w, i in blank)
        quad(base, -w/2, w/2, G - .3, G, 0)
    flat('b9b2a4', -L/2 + .3, L/2 - .3, -D/2 + .3, D/2 - .3, z + .25)
    crown(p, z)
    x = -L/2
    for kind, w in bays:
        if kind == 'r':
            def top(i, s, h):
                for q, a, b in cells('ww', -s/2, s): window(red, a, b, h, 1.5, .5, 2.1)
            turret(x, x + w, -D/2 - .06, D/2 + .06, z, 6.5, red, top)
        else: vents([(x + w*.35, -3, .9, .9, 1.1), (x + w*.7, 4, 1.4, .8, 1.2)], z + .25)
        x += w

def slab_():
    k = 56.6/58.6
    yard([(q, w*k) for q, w in [('b', 13.6), ('r', 8.2), ('m', 7.5), ('n', 7.5), ('r', 8.2), ('B', 13.6)]])

# ---------------------------------------------------------------------------------------- the towers along the road, and the two like them
HALF = [('c', 3.9), ('w', 3.0), ('l', 3.9), ('w', 2.8), ('d', 3.6)]
BACK = [('c', 4.3), ('w', 3.3), ('w', 3.3), ('t', 2.3), ('D', 8.0), ('t', 2.3), ('w', 3.3), ('w', 3.3), ('c', 4.3)]
END = [('p', 2.6), ('w', 3.4), ('f', 3.2), ('p', 2.2), ('f', 3.2), ('w', 3.4), ('p', 2.6)]

def tower(floors, G=5.0, terrace=True, mid=cream):
    L = 34.4; p = rect(-L/2, L/2, -D/2, D/2); z1 = G + floors*F
    front = HALF + HALF[::-1]
    def row_(bays, f, z, w, i):
        x = -w/2; high = f >= 4
        for q, s in bays:
            a, b = x, x + s; x = b
            back = inner if high else cream
            if q == 'w':
                tall = 1 <= f <= 3 or f >= floors - 2
                window(cream, a, b, z, 1.75 if s > 2.7 else 1.6, .35 if tall else .95, 2.45 if tall else 1.5)
            elif q == 'c': loggia(cream if not high else red, a, b, z, back, s - .5, 1.2, .55)
            elif q == 'l': loggia(cream, a, b, z, back, s - .55, 1.2, .5)
            elif q == 'd': loggia(mid if high else cream, a, b, z, back, s - .3, 1.2, .5)
            elif q == 'D': loggia(red if high else cream, a, b, z, back, s - .7, 1.3, .5, 3)
            elif q == 't': loggia(cream, a, b, z, back, s - .7, .5, .25)
            elif q == 'f': french(cream, a, b, z)
            else: quad(red if high else cream, a, b, z, z + F, 0)
        if f in (0, 3, floors - 3): lip(belt, i, z + F - .14, w, .2, .09)
    for i, w in sides(p):
        bays = front if i == 0 else BACK if i == 2 else END
        for f in range(floors): row_(bays, f, G + F*f, w, i)
        # shops: big glass between piers of stone
        n = {0: 6, 2: 9}.get(i, 4); H = G - .35
        for j in range(n):
            a, b = -w/2 + w*j/n, -w/2 + w*(j + 1)/n; c = (a + b)/2; g = w/n/2 - .45
            if i == 2 and j == 4:                    # the way in, from the yard
                hole((base, 0), a, b, 0, H, c - 1.6, c + 1.6, .32, 3.2, .5, base); glazed(c - 1.6, c - .3, .32, 3.2, .5, 0, .78); glazed(c + .3, c + 1.6, .32, 3.2, .5, 0, .78)
                quad((base, 0), c - .3, c + .3, .32, 3.2, .5)
                stairs(c, 6, 2, .16, .32, 1.6)
            elif i == 2:
                hole((base, 0), a, b, 0, H, c - .8, c + .8, 2.3, 3.7, .2, base); glazed(c - .8, c + .8, 2.3, 3.7, .2, 1, .72)
            else:
                low = 1.0 if i == 0 else .5
                hole((base, 0), a, b, 0, H, c - g, c + g, low, 4.1, .3, base); glazed(c - g, c + g, low, 4.1, .3, 3 if g > 2 else 2, .74)
        lip(belt, i, H - .1, w, .22, .3); lip(belt, i, H + .12, w, .23, .18)
        quad(base, -w/2, w/2, H, G, 0)
        # piers between the balconies end in little steps above the roof edge
        if i in (0, 2):
            x = -w/2
            for q, s in bays:
                if q == 'w': box(belt, x + s/2, -.1, z1 + .861, s + .5, .8, .42)
                x += s
    if terrace:
        box((base, 0), 0, -D/2 - 1.5, 0, L, 3, .9, 'b')
        with frame(0, -D/2): railing(-L/2 + .1, L/2 - .1, .9, -2.9, 0, .3)
        for s in (-1, 1):
            for j in range(5): box('bdb3a2', s*(L/2 - 3), -D/2 - 3 - .15 - .3*j, 0, 3, .3, .9 - .15*(j + 1), 'b')
    flat('b9b2a4', -L/2 + .3, L/2 - .3, -D/2 + .3, D/2 - .3, z1 + .25)
    crown(p, z1)
    def top(i, s, h):
        for q, a, b in cells('dd', -s/2, s): loggia(red, a, b, h, inner, s/2 - .35, 1.2, .5)
    turret(-4, 4, -D/2 - .06, D/2 + .06, z1, 5.4, red, top)
    vents([(-11, -3, 1, 1, 1.2), (-8, 4, 1.5, .8, 1.3), (9, -2, 1.4, .9, 1.3), (12, 5, 1, 1, 1.1)], z1 + .25)

# ---------------------------------------------------------------------------------------- the school
plaster, clad, tin = 'd8d0c6', 'a4978a', '7d2f3b'

def panels(w, z, h, out=.35, i=0):
    lip(clad, i, z, w, h, out)
    for i in range(1, int(w/3)): quad('7f746a', -w/2 + 3*i, -w/2 + 3*i + .03, z, z + h, -out - .005)
    quad('7f746a', -w/2, w/2, z + h*.5, z + h*.5 + .03, -out - .005)

def school_side(w, main):
    fl, z0 = 3.55, 1.2; top = z0 + 3*fl; n = round(w/3.3); s = w/n
    for i in range(n):
        a = -w/2 + i*s; b = a + s; c = (a + b)/2
        stair = i in (0, n - 1)
        quad((base, 0), a, b, 0, z0, 0)
        for f in range(3):
            z = z0 + f*fl
            g = 1.05 if stair else .72
            hole(plaster, a, b, z, z + fl, c - g, c + g, z + .85, z + 2.75, .16); glazed(c - g, c + g, z + .85, z + 2.75, .16, 1, .24 if not stair else None)
        if i % 5 == 3 and i < n - 2:
            for f in range(3):                      # a dark frame round two windows
                z = z0 + f*fl; t = '5b5650' if f < 2 else clad
                for q in (.42, 2.92): box(t, b, -.22, z + q, 2*s - .5, .44, .24, 'b')
                box(t, b + (s - .37)*(1 if f % 2 == 0 else -1), -.22, z + .66, .24, .44, 2.26, 'btu')
        if i % 3 == 1: rod('8f8a84', (a, -.09, 0), (a, -.09, top), .06, 5)
    ledge(base, 0, z0 - .12, w + .1, .14, .08)
    if main:
        for x in (-w/2 + s/2, w/2 - s/2):           # side doors
            box((base, 0), x, -.6, 0, 3.6, 1.2, 3.3, 'b'); box(plaster, x, -1, 3.3, 4.4, 2, .26, 'b')
            quad(frame_, x - 1.1, x + 1.1, .5, 2.9, -1.21)
            for e in (-.55, .55): quad('1f8a62', x + e - .48, x + e + .48, .6, 2.8, -1.23)
            stairs(x, 3.2, 3, .165, .3, .9, y=-1.2)
        # the entrance: a stone gate, a white field for the name over it, steps from the side
        box((base, 0), 0, -1.1, 0, 8.4, 2.2, 8.4, 'b'); box('8e8276', 0, -.7, 8.4, 7.4, 1.4, 5.4, 'b')
        quad('3a3633', -2.3, 2.3, 1.2, 6.6, -2.22); glazed(-2.1, 2.1, 1.25, 3.9, -2.25, 3, .8); glazed(-2.1, 2.1, 4.1, 6.5, -2.25, 3)
        glazed(-1.7, 1.7, 8.8, 10.6, -1.42, 3)
        box('fbfbfa', 0, -1.0, 10.9, 7.6, 2.0, 3.6, 'b')
        box(frame_, 0, -3.2, 4.0, 4.4, 2.2, .16)
        for e in (-1.9, 1.9): rod(frame_, (e, -2.2, 6.4), (e, -4.2, 4.15), .035, 5)
        stairs(0, 9.0, 8, .15, .3, 2.2, y=-2.2)
        for e in (-4.4, 4.4):
            rod(rail, (e, -2.3, 2.2), (e, -4.5, 2.2), .03, 5); rod(rail, (e, -4.5, 2.2), (e, -6.6, 1.05), .03, 5)
            for y, q in ((-3.2, 2.2), (-4.5, 2.2), (-5.5, 1.6), (-6.6, 1.05)): rod(rail, (e, y, 0), (e, y, q), .025, 4)
        name_board()

def name_board():
    """The name as the board has it, cut from the built-in letters."""
    for text, x, z, size in (('LANDAU', .9, 12.85, 1.15), ('School', .9, 11.65, 1.1)):
        curve = bpy.data.curves.new('t', 'FONT'); curve.body = text; curve.size = size; curve.align_x = 'CENTER'; curve.resolution_u = 2
        o = bpy.data.objects.new('t', curve); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        for q in me.polygons:
            v = [(x + me.vertices[i].co.x, -2.02, z + me.vertices[i].co.y) for i in q.vertices]
            m.face('2b2350', *(v if q.normal.z > 0 else v[::-1]))
        bpy.data.objects.remove(o)
    m.face('2b2350', (-3.2, -2.02, 13.7), (-3.2, -2.02, 12.3), (-2.55, -2.02, 11.6), (-1.9, -2.02, 12.3), (-1.9, -2.02, 13.7))
    for i in range(3): quad('fbfbfa', -2.95 + .1*i, -2.2, 12.5 + .35*i, 12.65 + .35*i, -2.03)

def gable(k, x0, x1, y0, y1, z, rise, hip=0.):
    y = (y0 + y1)/2
    a, b = (x0 + hip, y, z + rise), (x1 - hip, y, z + rise)
    m.face(k, (x0, y0, z), (x1, y0, z), b, a); m.face(k, (x1, y1, z), (x0, y1, z), a, b)
    m.face(k, (x1, y0, z), (x1, y1, z), b); m.face(k, (x0, y1, z), (x0, y0, z), a)

def school():
    # World to model: x = 74.25 - u, y = v - 67.45
    def r(u0, u1, v0, v1): return rect(74.25 - u1, 74.25 - u0, v0 - 67.45, v1 - 67.45)
    p = r(36.7, 103.5, 44.2, 63.0)
    for i, w in sides(p):
        if i in (0, 2): school_side(w, i == 0)
        else:
            quad((base, 0), -w/2, w/2, 0, 1.2, 0)
            for f in range(3):
                for j in range(3):
                    a, b = -w/2 + w*j/3, -w/2 + w*(j + 1)/3; c = (a + b)/2; z = 1.2 + 3.55*f
                    if j == 1: hole(plaster, a, b, z, z + 3.55, c - .9, c + .9, z + .9, z + 2.7, .16); glazed(c - .9, c + .9, z + .9, z + 2.7, .16)
                    else: quad(plaster, a, b, z, z + 3.55, 0)
        panels(w, 11.85, 2.3, .35, i); quad(plaster, -w/2, w/2, 11.85, 14.15, 0)
    (x0, y0), _, (x1, y1), _ = p
    cap(p, 14.15, .8, clad); gable(tin, x0 + .3, x1 - .3, y0 + .3, y1 - .3, 13.4, 1.9, 9)
    for i in range(7): box(tin, x0 + 8 + 8.4*i, y0 + 6, 14, .8, 1, 1.3)
    p = r(48.2, 81.7, 74.8, 88.6)
    for i, w in sides(p):
        n = round(w/3.3)
        for j in range(n):
            a, b = -w/2 + w*j/n, -w/2 + w*(j + 1)/n; c = (a + b)/2
            for f in range(2):
                z = .6 + 4.1*f; hole(plaster, a, b, z, z + 4.1, c - .85, c + .85, z + .9, z + 3.0, .16); glazed(c - .85, c + .85, z + .9, z + 3.0, .16, 1, .3)
        quad((base, 0), -w/2, w/2, 0, .6, 0); quad(plaster, -w/2, w/2, 8.8, 10, 0); panels(w, 8.8, 1.2, .2, i)
    (x0, y0), _, (x1, y1), _ = p
    cap(p, 10, .5, clad); gable(tin, x0 + .3, x1 - .3, y0 + .3, y1 - .3, 9.6, 1.5)
    p = r(81.7, 111.8, 71.2, 90.7)
    for i, w in sides(p):
        n = round(w/3.3)
        for j in range(n):
            a, b = -w/2 + w*j/n, -w/2 + w*(j + 1)/n; c = (a + b)/2
            for f in range(3):
                z = .8 + 3.4*f
                if i == 3: quad(plaster, a, b, z, z + 3.4, 0)          # the gable to the playing field has no windows
                else: hole(plaster, a, b, z, z + 3.4, c - .72, c + .72, z + .8, z + 2.65, .16); glazed(c - .72, c + .72, z + .8, z + 2.65, .16, 1, .24)
        quad((base, 0), -w/2, w/2, 0, .8, 0); quad(plaster, -w/2, w/2, 11, 12.3, 0); panels(w, 10.9, 1.4, .25, i)
    (x0, y0), _, (x1, y1), _ = p
    cap(p, 12.3, .5, clad); gable(tin, x0 + .3, x1 - .3, y0 + .3, y1 - .3, 11.9, 2)
    # the passage between the wings, and the glass roof beside it
    p = r(64.3, 70.7, 63.0, 74.8)
    for i, w in sides(p, (0, 2)):
        n = 3
        for f in range(2):
            for j in range(n):
                a, b = -w/2 + w*j/n, -w/2 + w*(j + 1)/n; c = (a + b)/2; z = .4 + 3.9*f
                hole(plaster, a, b, z, z + 3.9, c - 1.2, c + 1.2, z + .8, z + 3, .14); glazed(c - 1.2, c + 1.2, z + .8, z + 3, .14)
        quad((base, 0), -w/2, w/2, 0, .4, 0); quad(clad, -w/2, w/2, 8.2, 9, 0)
    (x0, y0), _, (x1, y1), _ = p
    flat(tin, x0, x1, y0, y1, 9)
    (x0, y0), _, (x1, y1), _ = r(46, 64.3, 63.0, 74.8)
    flat(sky, x0, x1, y0, y1, 4.6); quad_ = [(x1, y0), (x1, y1)]
    with edge(*quad_):
        w = y1 - y0
        quad(plaster, -w/2, w/2, 0, 1, 0); glazed(-w/2, w/2, 1, 4.6, 0, 5, .7)

# ---------------------------------------------------------------------------------------- small houses at the entrance
def prism(p, h, k, top='c9c5bb', skip=(), edge_=.35, z=0.):
    for i, w in sides(p, skip): quad(k, -w/2, w/2, z, z + h, 0)
    for i, w in sides(p): lip(white, i, z + h - .1, w, edge_, .15)
    cap(p, z + h + edge_ - .1, .5, white)
    xs, ys = [q[0] for q in p], [q[1] for q in p]
    if len(p) == 4: flat(top, min(xs) + .3, max(xs) - .3, min(ys) + .3, max(ys) - .3, z + h + .02)

def band_glass(p, side, x0, x1, z0, z1, bars=4):
    for i, w in sides(p):
        if i == side: glazed(-w/2 + x0, min(w/2 - .2, -w/2 + x1), z0, z1, -.02, bars, .75)

def kindergarten():
    # x = u - 169.1, y = -(v - 6.95), so the front (-Y) looks to the road
    def r(u0, u1, v0, v1): return rect(u0 - 169.1, u1 - 169.1, 6.95 - v1, 6.95 - v0)
    p = r(165.2, 181.0, .4, 14.8); prism(p, 7.4, 'e3e1dc', 'f0f0ee')
    band_glass(p, 0, 1, 6, 4.3, 6.4, 3); band_glass(p, 0, 7, 15, 4.3, 6.4, 4); band_glass(p, 0, 7, 15, .6, 3.2, 4)
    band_glass(p, 1, 1, 13, 4.2, 6.5, 6); band_glass(p, 1, 1, 13, .3, 3.3, 6); band_glass(p, 3, 6, 13, 4.2, 6.4, 3)
    box('6f6d6b', -3.4 - .35 - 1.1 + 2, -8.05 - .5, 0, 5.2, 1.0, 7.0, 'b')
    p = r(181.0, 189.2, .4, 5.6); prism(p, 7.0, white, white, (3,)); band_glass(p, 0, 1, 7.4, 3.9, 6.3, 3)
    p = r(181.0, 186.6, 5.6, 14.8); prism(p, 3.4, 'cfccc6', '8d8a85', (3, 2)); band_glass(p, 1, 1, 8, .5, 2.9, 4); band_glass(p, 0, .6, 5, .5, 2.9, 2)
    p = r(151.0, 165.2, 1.0, 6.4); prism(p, 3.8, 'd8d3c8', 'c9c5bb', (1,)); band_glass(p, 0, 1, 13, .5, 3.1, 6)

def gate():
    # x = u - 151.3, y = -(v - 20.7)
    def r(u0, u1, v0, v1): return rect(u0 - 151.3, u1 - 151.3, 20.7 - v1, 20.7 - v0)
    p = r(144.3, 158.3, 15.7, 25.7); prism(p, 4.2, '8c8a86', 'c9c5bb')
    band_glass(p, 0, .8, 7.2, .3, 3.5, 4); band_glass(p, 1, .6, 9.2, .3, 3.5, 5); band_glass(p, 3, 1, 5, .9, 3.2, 2)
    p = r(144.3, 150.2, -1.3, 15.7); prism(p, 3.8, 'd8d3c8', 'c9c5bb', (0,)); band_glass(p, 1, 2, 14, .5, 3.1, 6)
    # the white arch over the road: a leg on the far side, the beam lies on the gate house
    (x0, y0), _, (x1, y1), _ = r(152.0, 159.4, 22.7, 41.0)
    box('f2f0ea', (x0 + x1)/2, y0 + .8, 0, x1 - x0, 1.6, 5.0, 't')
    box('f2f0ea', (x0 + x1)/2, (y0 + y1)/2, 5.0, x1 - x0, y1 - y0, 1.7)
    for x, s in ((x1, 1), (x0, -1)):
        with frame(x, (y0 + y1)/2, s*pi/2):
            quad('d6d3ca', -8.6, 8.6, 5.25, 5.32, -.012); quad('d6d3ca', -8.6, 8.6, 6.4, 6.47, -.012)
            for i in range(9): quad('fff6da', -8 + 2*i - .25, -8 + 2*i + .25, 5.0, 5.06, -.015)

def sports_hall():
    """The white tent over the playing field: a long vault, ribs between clear strips."""
    L, W, H, n = 39.0, 20.0, 8.4, 14
    def at(i, x):
        a = pi*i/n; return (x, -W/2*cos(a)*(1 if abs(cos(a)) < .98 else 1), 1.2 + (H - 1.2)*sin(a)**.8 if 0 < i < n else 0)
    x = -L/2
    for s, k in [(1.0, 'aebfa4'), (8, 'f5f4ee'), (1.4, 'aebfa4'), (8.6, 'f5f4ee'), (1.4, 'aebfa4'), (8.6, 'f5f4ee'), (1.4, 'aebfa4'), (8.6, 'f5f4ee')]:
        for i in range(n): m.face(k, at(i, x), at(i, x + s), at(i + 1, x + s), at(i + 1, x))
        x += s
    m.face('e4e6df', *[at(i, x) for i in range(n, -1, -1)]); m.face('e4e6df', *[at(i, -L/2) for i in range(n + 1)])
    for x, s in ((-L/2, -1), (L/2, 1)):
        with frame(x, 0, s*pi/2): glazed(-1.4, 1.4, .05, 2.6, -.02, 1)

def calm(mat):
    """Rough paint without the long waves of the old plaster: on walls 57 m wide those show as a pattern."""
    n = 1024; rng = np.random.default_rng(3)
    a = np.zeros((n, n))
    for cells_, amount in ((512, 5.), (256, 4.), (64, 2.), (16, 1.2)):
        q = rng.normal(size=(cells_, cells_)); a += np.repeat(np.repeat(q, n//cells_, 0), n//cells_, 1)*amount
    a = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1))/9
    px = np.ones((n, n, 4), np.float32); px[:, :, :3] = np.clip((242 + a)/255, 0, 1)[:, :, None]**2.2
    fresh = bpy.data.images.new('WestTownPaint', n, n, alpha=False); fresh.pixels.foreach_set(px.ravel())
    fresh.filepath_raw = str(here/'target/Paint.jpg'); fresh.file_format = 'JPEG'; fresh.save(); fresh.pack()
    [q for q in mat.node_tree.nodes if q.type == 'TEX_IMAGE'][0].image = fresh

MODELS = {'WestTownSlab': slab_, 'WestTownBlockA': lambda: yard(BAYS, (1,)), 'WestTownBlockB': lambda: yard([('n', 7.5), ('r', 8.2), ('B', 13.6)], (3,)),
          'WestTownTower': lambda: tower(15), 'WestTownSingle': lambda: tower(13, 4.8, False, red), 'LandauSchool': school,
          'WestTownKindergarten': kindergarten, 'WestTownGate': gate, 'WestTownSportsHall': sports_hall}

if __name__ == '__main__':
    sys.path.insert(1, str(here)); sys.modules['build'] = sys.modules['__main__']
    import small
    MODELS.update(small.MODELS)
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(MODELS)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = finishes(); calm(mats[1])
    for name in want:
        reset(); MODELS[name](); m.save(name, mats)
