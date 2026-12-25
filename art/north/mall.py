"""Ganjlik Mall: a long front of sandstone and pale glass under a white wing on tall posts that rises to both corners, a deep corner door at each end."""
from kit import *

sand_, band_, line = 'cbab8f', 'd4b99f', 'a4876d'
grey, rib, white, wood_ = steel('7d8388'), 'a9afb4', 'eceeee', '9a5328'
panes = ['c8e4ea', 'd3e9ec', 'b8dbe4', 'e2eeed', 'c0e0e8', 'ecefea']
X, Y, H, T = 95.9, 62.7, 20., 10.6                 # half length, half depth, stone, the floor of the terrace
posts = list(np.linspace(-94.6, 94.6, 22))

def zc(x):
    """The wing over the front: low in the middle, highest at the western corner."""
    return 22. + (5.6*((x - 4)/92)**1.25 if x > 4 else 3.2*((4 - x)/100)**1.3)

def tone(i, j): return steel(panes[(i*7 + j*11 + i*j) % 6])

def curtain(x0, x1, z0, z1, cols, rows, y=0., low=None):
    """Pale glass plates with thin dark joints. `low`: height of the shop windows at the foot."""
    quad('6f7d82', x0, x1, z0, z1, y); w = (x1 - x0)/cols; z = z0
    if low:
        for i in range(0, cols, 2):
            quad(glass, x0 + i*w + .06, x0 + min(cols, i + 2)*w - .06, z0 + .12, z0 + low - .1, y - .03)
        z = z0 + low
    h = (z1 - z)/rows
    for j in range(rows + 1): box('8b989c', (x0 + x1)/2, y - .075, z + j*h - .03, x1 - x0, .07, .06, 'b')
    for i in range(cols):
        box('8b989c', x0 + i*w, y - .09, z, .06, .1, z1 - z, 'b')
        for j in range(rows): quad(tone(i, j), x0 + i*w + .035, x0 + (i + 1)*w - .035, z + j*h + .035, z + (j + 1)*h - .035, y - .04)

def slots(x0, x1, z0, z1, y=0., pitch=2.9):
    """The narrow slits that glow at night, in a loose pattern."""
    n = int((x1 - x0)/pitch)
    for i in range(n):
        x = x0 + (i + .5)*(x1 - x0)/n
        for j, z in enumerate(np.arange(z0, z1 - 1.6, 3.1)):
            zz = z + (0, 1.7, .8)[i % 3]
            if zz + 1.5 < z1: quad('6b5442', x - .16, x + .16, zz, zz + 1.45, y - .012); quad('f3dcb4', x + .07, x + .16, zz, zz + 1.45, y - .02)

def bands(x0, x1, z0, z1, y=0., step=1.55):
    quad(band_, x0, x1, z0, z1, y)
    for z in np.arange(z0 + step, z1 - .3, step): quad(line, x0, x1, z, z + .06, y - .012)

def plain(x0, x1, z0, z1, y=0.):
    quad(sand_, x0, x1, z0, z1, y)
    for z in np.arange(z0 + 1.25, z1 - .3, 1.25): quad('bd9d7c', x0, x1, z, z + .035, y - .01)

def cope(w, z=H, d=.35): box('c9c3b8', 0, d/2 - .06, z, w, d + .12, .22)

def ribbed(x0, x1, z0, z1, out=1.6, pitch=.75):
    """The grey box of upright metal ribs that hangs out over the wall."""
    box(grey, (x0 + x1)/2, -out/2, z0, x1 - x0, out, z1 - z0)
    for x in np.arange(x0 + pitch/2, x1, pitch): box(rib, x, -out - .06, z0 + .1, .12, .12, z1 - z0 - .2, 'b')

def corner():
    """The cut western corner: two inner walls, the round balcony on its pillar, the slanted glass hall with its wooden gate."""
    x0, y1, z = 82.5, -49.3, T - .4
    with edge((x0, -Y), (x0, y1)): bands(-6.7, 6.7, 0, H)
    with edge((x0, y1), (X, y1)):
        hole(band_, -6.7, 6.7, T - 1, H, -5.2, 5.4, T + 1.2, T + 4.6, .5); glazed(-5.2, 5.4, T + 1.2, T + 4.6, .5, 5)
        bands(-6.7, 6.7, 0, T - 1)
        for u in np.arange(T + 5.6, H - .3, 1.55): quad(line, -6.7, 6.7, u, u + .06, -.012)
    p = [(x0, -62.), (92.2, -62.)] + [(92.2 + 2.9*sin(pi/2*i/6), -59.1 - 2.9*cos(pi/2*i/6)) for i in range(1, 7)] + [(95.1, y1), (x0, y1)]
    prism('b9ab99', p, z, T + .5, '8f8a83', 'e8cfa6')
    q = [(x + (.35 if x < 90 else -.3), y + (.3 if y < -55 else 0)) for x, y in p[:-2]]
    for a, b in zip(q, q[1:]):
        both(('b7d2d3', PANE), (*a, T + .5), (*b, T + .5), (*b, T + 1.6), (*a, T + 1.6)); beam('aeb4b6', (*a, T + 1.63), (*b, T + 1.63), .045)
    lathe('d9cfc0', 91.3, -58.3, [(0, .75), (.3, .75), (.32, .58), (z, .58)], 16, False)
    with edge((x0, -59.3), (92.5, y1)):                              # the hall, 14 m wide
        w = 7.07; quad('3d4043', -w, w, 0, z)
        for s in (-1, 1):
            for i in range(2):
                for j in range(4):
                    a = s*(3.7 + i*1.67); b = s*(3.7 + (i + 1)*1.67); quad(('b98d5e' if i == 0 else '8d8f8a', PANE), min(a, b) + .05, max(a, b) - .05, j*z/4 + .05, (j + 1)*z/4 - .05, -.04)
            box(wood_, s*3.4, -.6, 0, .75, 1.2, z - .7, 'b')
        box(wood_, 0, -.6, z - 1.5, 6.1, 1.2, .8, 'b')
        for i in range(4):
            for j in range(2): quad('f0cf95' if j else 'e2b979', -3 + 1.5*i + .05, -1.5 + 1.5*i - .05, (3.1, 6.1)[j], (6., z - 1.6)[j], -.05)
        lathe('d8dcdc', 0, -.4, [(0, 2.), (2.75, 2.), (2.8, 2.15), (3.1, 2.15)], 20)
        for t in np.linspace(-pi, 0, 9)[:-1]:
            t += pi/16; c = [(2.03*cos(t + d), -.4 + 2.03*sin(t + d)) for d in (-.16, .16)]; m.face(glass, (*c[0], .12), (*c[1], .12), (*c[1], 2.65), (*c[0], 2.65))

def west_front():
    """From the bookend beside the corner to the end of the box with the letters."""
    with frame(0, -Y):
        bands(73.5, 82.5, 0, H)
        with frame(0, 1.8): curtain(44, 73.5, 0, 19.4, 20, 4, 0, 4.2)
        for x, o in ((44, 1), (73.5, -1)): m.face(sand_ if x > 50 else steel('c8e4ea'), *[(x, 0, 0 if x > 50 else T), (x, 1.8, 0 if x > 50 else T), (x, 1.8, H), (x, 0, H)][::o])
        m.face(sand_, (44, 0, 0), (44, 1.8, 0), (44, 1.8, T), (44, 0, T))
        for x in (50, 58.5, 67): box('e4e2dc', x, 1., 3.4, 6.4, 1.7, .14)           # little roofs over the shop doors
        plain(21, 44, 0, T); curtain(21, 44, T, H + .8, 13, 4)
        letters('f6f7f7', 'GƏNCLİK', 33.6, -.05, T + 1.3, 2.5, .3, 12.5)
        m.face(sand_, (21, 0, T), (21, 0, H + .8), (21, 7, H + .8), (21, 7, T))

def east_front():
    with frame(0, -Y):
        # The terrace: a stone foot with show windows, a glass rail, olive trees, the glass wall far back.
        for i in range(6):
            x0 = -33 + 9*i; a, b = x0 + 1., x0 + 8.
            hole(sand_, x0, x0 + 9, 0, T, a, b, .9, 5.6, .35); glazed(a, b, .9, 5.6, .35, 2, None, ('8d6f6a', PANE) if i % 3 == 1 else ('6c7f8c', PANE) if i % 3 else glass)
            for z in (7., 8.25, 9.5): quad('bd9d7c', x0, x0 + 9, z, z + .035, -.01)
        slots(-33, 21, 5.8, T, 0, 4.4)
        flat('a39c92', -33, 21, 0, 7.2, T); both(('b7d2d3', PANE), (-33, .25, T), (21, .25, T), (21, .25, T + 1.1), (-33, .25, T + 1.1)); box('aeb4b6', -6, .25, T + 1.1, 54, .07, .06)
        with frame(0, 7.2): curtain(-33, 21, T, H - 1, 27, 2)
        box('d8d3ca', -6, 7., H - 1, 54, 1.2, 1.2)
        for x in np.linspace(-30, 18, 9):
            lathe('54504a', x, 1.6, [(T, .5), (T + .8, .62)], 8); beam('6a4a32', (x, 1.6, T + .8), (x + .1, 1.6, T + 1.9), .06)
            lathe('5d6b45', x + .1, 1.6, [(T + 1.7, .2), (T + 2., .75), (T + 2.7, .85), (T + 3.2, .3)], 7)
        # The stone block with slits, tall windows between stone piers at the foot, then the bookend of the eastern corner.
        m.face(sand_, (-33, 7, T), (-33, 7, H), (-33, 0, H), (-33, 0, T))
        n = 5; w = (74.5 - 44)/n
        for i in range(n):
            x0 = -74.5 + w*i; hole(sand_, x0, x0 + w, 0, 8.4, x0 + .55, x0 + w - .55, 1.1, 7.6, .5); glazed(x0 + .55, x0 + w - .55, 1.1, 7.6, .5, 3, .62, ('7ea2ad', PANE))
        plain(-44, -33, 0, H); plain(-74.5, -44, 8.4, H); slots(-74, -33.5, 8.8, H - .3)
        bands(-82.5, -74.5, 0, H)
        box('8c8175', -66, -.9, 0, 26, 1.8, .9, 'b')                                  # planted wall along the street
        box('4f6238', -66, -.9, .9, 25.4, 1.3, .55, 'b')
        for x, w in ((-6, 54), (-57.75, 49.5), (78, 9)):
            if x > 50 or x < -20:
                with frame(x, 0): cope(w)
    # Steps up to the eastern door: the ground is lower there.
    for i in range(7): box('b3a797', -90.5 - .25*i, -56 - .25*i, 0, 10.5 + .5*i - .02*i, 11 + .5*i - .02*i, 1.05 - .15*i, 'u')
    for x, y, a, b in ((-83.4, -58, 1.2, 9.), (-91.2, -48.3, 9., 1.2)): box('8c8175', x, y, 0, a, b, 1.7, 'u'); box('4f6238', x, y, 1.7, a - .3, b - .3, .5, 'u')

def sides():
    pts = [(82.5, -Y), (82.5, -49.3), (X, -49.3), (X, Y), (-10.5, Y), (-55.6, 33.8), (-95.3, 23.7), (-X, -49.3), (-82.5, -49.3), (-82.5, -Y)]
    lid('8b8b89', pts, H - .55)
    with edge((X, -49.3), (X, Y)):                                       # west: bookend, glass, the dark box over a glass foot
        L = 56; bands(-L, -L + 8.5, 0, H); curtain(-L + 8.5, -L + 47, 0, H - .6, 26, 4, .25, 4.2)
        plain(-L + 47, L, 0, H); ribbed(-L + 47, -L + 78, 6.5, H + 1.2, 1.8)
        for x in np.linspace(-L + 50, -L + 75, 5): quad(glass, x - 2.2, x + 2.2, .5, 4.4, -.04)
        for x in np.linspace(-L + 84, L - 5, 4): hole_window(x, 8.5, 3.6, 5.)
        with frame(0, 0): cope(2*L)
    with edge((X, Y), (-10.5, Y)):                                       # south: pale plates, a few windows, doors for lorries
        L = 53.2; quad('d9d5cb', -L, L, 0, H)
        for z in (5.2, 10.1, 15): quad('b5b0a5', -L, L, z, z + .06, -.012)
        for x in np.linspace(-L, L, 19)[1:-1]: quad('b5b0a5', x - .03, x + .03, 0, H, -.014)
        for x in np.linspace(-40, 40, 9): hole_window(x, 11, 4., 2.4)
        for x in np.linspace(-34, 34, 5): slab('7d8287', x, 0, 0, 4.4, 4.4, .08); slab('5a5e62', x, -.08, 4.4, 5.2, .5, .5)
        ribbed(-L, -L + 26, 6, H + 1.2, 1.4); cope(2*L)
    for a, b in (((-10.5, Y), (-55.6, 33.8)), ((-55.6, 33.8), (-95.3, 23.7))):
        with edge(a, b):
            L = dist(a, b)/2; quad('cdc8bd', -L, L, 0, H); cope(2*L)
            for z in (5.2, 10.1, 15): quad('b0aba0', -L, L, z, z + .06, -.012)
            for x in np.linspace(-L + 6, L - 6, 4): hole_window(x, 6.5, 2.2, 1.6); hole_window(x, 12, 2.2, 1.6)
            slab('7d8287', 0, 0, 0, 5.5, 4.6, .08)
    with edge((-95.3, 23.7), (-X, -49.3)):                               # east: the big ribbed box, slits, a strip of glass, the bookend
        L = dist((-95.3, 23.7), (-X, -49.3))/2; plain(-L, L - 8, 0, H); bands(L - 8, L, 0, H); ribbed(-L, -L + 34, 5.4, H + 1.6, 2.2)
        slots(-L + 35, L - 13, 3, H - .3); curtain(L - 12.5, L - 8, 1.2, 9.4, 3, 3, -.02); cope(2*L)
        quad('6a645c', -L + 6.6, L, 0, 1.1, -.05)
        slab('9a958c', -L + 3.6, 0, 0, 6., 4.5, .2); slab('1d1f22', -L + 3.6, -.2, 0, 5.2, 4., .03)   # the way down to the cars
    # The roof: the long glass vault of the hall, machines, stair heads.
    n = 12
    for s in (-1, 1):
        for i in range(n):
            x0, x1 = -44 + 88*i/n, -44 + 88*(i + 1)/n
            for j in range(3):
                y0, y1 = 6 + s*(11 - 11*j/3), 6 + s*(11 - 11*(j + 1)/3); z0, z1 = H + .5 + 1.2*j, H + .5 + 1.2*(j + 1)
                p = [(x0 + .1, y0, z0), (x1 - .1, y0, z0), (x1 - .1, y1, z1), (x0 + .1, y1, z1)]; m.face(('9fbac4', PANE), *(p if s < 0 else p[::-1]))
        p = [(s*44, -5, H + .5), (s*44, 17, H + .5), (s*44, 6, H + 4.1)]; m.face(white, *(p if s > 0 else p[::-1]))
        for i in range(n + 1): bar(white, (-44 + 88*i/n, 6 + s*11, H + .5), (-44 + 88*i/n, 6, H + 4.1), .22, .2)
    prism('c4c1ba', rect(-45, 45, -6, 18), H - .55, H + .5, None); ringed('c4c1ba', [(-44, -5), (44, -5), (44, 17), (-44, 17)], [(-45, -6), (45, -6), (45, 18), (-45, 18)], H + .5)
    for x, y, w, d, h in ((60, 40, 14, 6, 2.6), (72, 10, 8, 12, 3.4), (-60, 0, 9, 14, 3), (20, 42, 18, 5, 2.4), (-20, 30, 7, 6, 3), (62, -20, 6, 5, 3), (-66, -28, 8, 6, 2.6)):
        box('a9aaa7', x, y, H - .55, w, d, h, 'u'); box(rib, x, y, H - .55 + h, w - .8, d - .8, .3)

def hole_window(x, z, w, h):
    quad('53585c', x - w/2 - .08, x + w/2 + .08, z - .08, z + h + .08, -.02)
    n = max(1, round(w/1.3))
    for i in range(n): quad(glass, x - w/2 + w*i/n + .04, x - w/2 + w*(i + 1)/n - .04, z, z + h, -.045)

def wing():
    """White: a broad leaning edge round a grid of slats, on round posts; the back row stands on the roof."""
    yb, yi = -47.6, -62.5
    st = [((-95.6, yb), (-99.2, yb))] + [((-95.6, yi), (-99.2, -66.2))]
    st += [((x, yi), (x, -66.2)) for x in np.linspace(-90, 90, 31)] + [((95.6, yi), (99.2, -66.2)), ((95.6, yb), (99.2, yb))]
    rings = []
    for (a, b), (c, d) in st:
        z = zc(max(-96, min(96, a))); rings.append([(a, b, z - 1.25), (c, d, z + .35), (c, d, z + .6), (a, b, z - .55)])
    for p, q in zip(rings, rings[1:]):
        for i in range(4): j = (i + 1) % 4; m.face(white, q[i], q[j], p[j], p[i])
    m.face(white, *rings[0]); m.face(white, *rings[-1][::-1])
    for i, x in enumerate(posts):
        z = zc(x) - .85; bar(white, (x, yi, z), (x, yb, z), .42, .75)
        if x > 81 or x < -81: ground = 0
        elif 44 < x < 73.5: ground = 0
        elif -33 < x < 21: ground = T
        else: ground = H if not 21 <= x <= 44 else H + .8
        if x < -81 : ground = 0
        y = yi + .3 + (1.2 if -33 < x < 21 else 0)
        if ground < T - 1 and 73.5 <= x <= 81: ground = H
        top = z - .3
        if top - ground > 6: prof = [(ground, .52), (top - 3.6, .52), (top - 3., .36), (top, .3)]
        else: prof = [(ground, .36), (top - .8, .36), (top, .28)]
        lathe(white, x, y, prof, 14, False)
        for v in np.arange(ground + 3.4, top - 3.7, 3.4): lathe('c9cccc', x, y, [(v, .525), (v + .05, .525)], 14, False)
        lathe(white, x, yb + .2, [(H - .55, .34), (z - .3, .28)], 10, False)
    for a, b in zip(posts, posts[1:]):
        for j, y in enumerate(np.linspace(yi, yb, 7)[1:]):
            w = .3 if j < 5 else .42; bar(white, (a, y, zc(a) - .75), (b, y, zc(b) - .75), w, .42 if j < 5 else .7)

def build(ring):
    corner()
    with mirrored(), lifted(0): corner()
    west_front(); east_front(); sides(); wing()
