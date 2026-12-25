"""Hyatt Regency Baku and the long houses joined to it: the hotel in the south (ten floors, ochre with cream bands, a raised centre),
the wing of flats by the pool (eight floors, cream), a link with open stairs, the last block in the north. No names on them."""
from kit import *

ochre, band_, trim, cream_, warm = 'dfba69', 'ecd3a6', 'b48c38', 'ecd9b0', 'ecd09a'
wing_, wing2, iron, white, tile_ = 'eed5a0', 'ebc87c', '2b2a2c', 'e9ebea', 'b9552f'
F, G = 3.3, 4.8                                          # a floor, the ground floor

def framed(x, z, w, h, y=0., bars=1, k=glass, deep=.16):
    """Ochre stone frame round an opening, white window set back in it."""
    e = min(.2, z)
    for s in (-1, 1): box(trim, x + s*(w/2 + .11), y - .05, z - e, .22, .1, h + .2 + e, 'b')
    box(trim, x, y - .05, z + h, w, .1, .2, 'b')
    if z > .3: box(trim, x, y - .08, z - .2, w, .16, .2, 'b')
    glazed(x - w/2, x + w/2, z, z + h, y + deep, bars, None, k, white, .07)

def balcony(x, z, w=2.2, out=.85):
    """A small stone plate and an iron rail that swells to the front."""
    box(trim, x, -out/2, z - .16, w, out, .2, 'b'); a = w/2 - .04; q = [(-a, 0), (-a, -out*.75), (-a*.7, -out*1.02), (a*.7, -out*1.02), (a, -out*.75), (a, 0)]
    for (u, v), (s, t) in zip(q, q[1:]):
        both(iron, (x + u, v, z + .98), (x + s, t, z + .98), (x + s, t, z + 1.05), (x + u, v, z + 1.05)); n = 4 if abs(u - s) > 1 else 2
        for i in range(n):
            f, g = (i + .42)/n, (i + .58)/n; c, d = (x + u + (s - u)*f, v + (t - v)*f), (x + u + (s - u)*g, v + (t - v)*g); both(iron, (*c, z + .04), (*d, z + .04), (*d, z + .98), (*c, z + .98))

def opening(k, x0, x1, z, kind, style):
    """One field of a wall: 'w' a window, 'b' a door with a balcony, '.' plain."""
    x = (x0 + x1)/2; t = (('b9c4c6', PANE), sky, glass, ('8ea3aa', PANE), glass)[(int(x*7) + int(z*3)) % 5]; w, h, low = (2.3, 1.45, .95) if style else (1.35, 1.75, .8)
    if kind == '.': quad(k, x0, x1, z, z + F); return
    if kind == 'w':
        hole(k, x0, x1, z, z + F, x - w/2, x + w/2, z + low, z + low + h, .16, trim); framed(x, z + low, w, h, 0, 1 if style else 0, t)
    else:
        v = 1.7; hole(k, x0, x1, z, z + F, x - v/2, x + v/2, z + .1, z + 2.45, .2, trim); framed(x, z + .1, v, 2.35, 0, 1, t, .2); balcony(x, z + .08, 2.4 if style else 2.1)
    if style:                                              # the cream band runs on beside the opening
        for a, b in (((x0, x - .85 - .24), (x + .85 + .24, x1)) if kind == 'b' else ((x0, x1),)): quad(band_, a, b, z, z + .55, -.015)
        quad(band_, x0, x1, z + 2.85, z + F, -.015)

def cornice(w, z, h=2., d=.85, both_=0):
    for a, b, o in ((0, .16, .12), (.16, .34, .22), (.5, .5, .3), (1., .35, .5), (1.35, .3, .7), (1.65, .35, 1.)):
        box(cream_, 0, -d*o/2 + .1, z + a*h/2, w + (2*d*o if both_ else 0), d*o + .2, b*h/2, 'b' if a < 1 else '')

def hotel(x0, x1, y0, y1):
    """Twelve axes on both long sides, the two top floors run through and a tall window stands in their middle."""
    W, D, N = x1 - x0, y1 - y0, 8; top = G + N*F; cx, cy = (x0 + x1)/2, (y0 + y1)/2; kinds = 'wwbwwbbwwbww'; u = W/12
    for side in (0, 1):
        with frame(cx, y0 if side == 0 else y1, 0 if side == 0 else pi):
            for f in range(N):
                z = G + F*f
                for i, k in enumerate(kinds):
                    if f >= N - 2 and i in (5, 6): continue
                    opening(ochre, -W/2 + u*i, -W/2 + u*(i + 1), z, k, 1)
            z = G + F*(N - 2)                                  # the tall window
            hole(ochre, -u, u, z, top, -3.2, 3.2, z + .5, top - .5, .3, trim); glazed(-3.2, 3.2, z + .5, top - .5, .3, 5, [.25, .5, .75], ('c4d6da', PANE), white, .035)
            for s in (-1, 1): box(trim, s*3.35, -.06, z + .3, .3, .12, 2*F - .8, 'b')
            box(trim, 0, -.06, top - .5, 7, .12, .3, 'b')
            lathe_half(cream_, 0, z + .05, 3.6, 1.5, .4); 
            for i in range(17): a = pi*(i + .5)/17; p = (-3.3*cos(a), -1.4*sin(a)); beam('8f8a80', (*p, z + .45), (*p, z + 1.35), .03, 3)
            for i in range(12): a, b = pi*i/12, pi*(i + 1)/12; beam(iron, (-3.3*cos(a), -1.4*sin(a), z + 1.35), (-3.3*cos(b), -1.4*sin(b), z + 1.35), .04, 4)
            for s in (-1, 1):                                  # a ledge on brackets below the two top floors
                c = s*(u*3.1 + .2); box(trim, c, -.22, z - .24, u*4, .44, .2, 'b')
                for i in range(5): box(trim, c + u*(i - 2)*.98, -.17, z - .95, .34, .36, .72, 'b')
            cornice(W, top, 2.1, .9, 1)
            # The raised piece in the middle with a round gable; its name board stays empty.
            t = top + 3.; box(ochre, 0, 1.6, t - 1.2, 9.4, 3.2, 4.5, 'u'); slab(trim, 0, 0, t - .5, 8., 3.2, .08); quad('caa657', -3.7, 3.7, t - .25, t + 2.45, -.1)
            for a, o in ((3.3, .3), (3.65, .55), (3.95, .8)): box(cream_, 0, 1.6 - o/2, t + a, 9.4 + 2*o, 3.2 + o, .36)
            g = [(4.4*cos(pi*i/12), 1.35*sin(pi*i/12)) for i in range(13)]
            m.face(ochre, *[(x, -.1, t + 4.3 + h) for x, h in g]); m.face(cream_, *[(x*1.12, 1.5, t + 4.3 + h*1.12) for x, h in g[::-1]])
            for (a, b), (c, d) in zip(g, g[1:]):
                m.face(cream_, (a, -.45, t + 4.3 + b), (c, -.45, t + 4.3 + d), (c, -.1, t + 4.3 + d), (a, -.1, t + 4.3 + b))
                e = 1.12; m.face(cream_, (a*e, -.45, t + 4.3 + b*e), (a*e, 1.5, t + 4.3 + b*e), (c*e, 1.5, t + 4.3 + d*e), (c*e, -.45, t + 4.3 + d*e)); m.face(cream_, (a, -.45, t + 4.3 + b), (a*e, -.45, t + 4.3 + b*e), (c*e, -.45, t + 4.3 + d*e), (c, -.45, t + 4.3 + d))
    for x, a in ((x1, pi/2), (x0, -pi/2)):                      # the ends: plain with bands, a shaft in the middle that rises over the roof
        with frame(x, cy, a):
            lo = 0 if x == x1 else 0; quad(warm, -D/2, D/2, lo, top)
            for f in range(N + 1): quad(band_, -D/2, D/2, G + F*f - .45, min(top, G + F*f + .55), -.012)
            cornice(D - .4, top, 2.1, .9, 0)
            if x == x1:
                box(warm, 0, -.6, 0, 5.4, 1.2, top + 2.6, 'b'); box(cream_, 0, -.45, top + 2.6, 6.6, 2.4, .5); box(cream_, 0, -.5, top + 3.1, 7.2, 2.9, .3)
                for f in range(N + 1): quad(band_, -2.7, 2.7, G + F*f - .45, G + F*f + .55, -1.212)
    flat('9a958b', x0, x1, y0, y1, top + 1.2)
    for x, y, w, d, h in ((x0 + 9, cy, 8, 6, 2.6), (x1 - 12, cy + 1, 10, 7, 2.2)): box('d9cba8', x, y, top + 1.2, w, d, h, 'u')
    with frame(cx, y0): west_door(W)
    with frame(cx, y1, pi): terrace(W)

def lathe_half(k, x, z, a, b, h):
    """The round stone plate below a bowed window."""
    p = [(x - a*cos(pi*i/12), -b*sin(pi*i/12)) for i in range(13)]
    for (u, v), (s, t) in zip(p, p[1:]): m.face(k, (u, v, z), (s, t, z), (s, t, z + h), (u, v, z + h))
    m.face(k, *[(u, v, z + h) for u, v in p]); m.face(k, *[(u, v, z) for u, v in p[::-1]])

def west_door(W):
    """The ground floor to the street: tall windows between piers, a wide porch for cars in the middle."""
    n = 12; u = W/n
    for i in range(n):
        x = -W/2 + u*(i + .5); hole(ochre, x - u/2, x + u/2, 0, G, x - 1.35, x + 1.35, .5 if i not in (5, 6) else .06, 3.9, .3, trim); glazed(x - 1.35, x + 1.35, .5 if i not in (5, 6) else .06, 3.9, .3, 1, .7, ('b28a4e', PANE) if 3 < i < 8 else glass, '5a4630')
    slab('b9ab8f', 0, 0, 0, W, .5, .14); box(cream_, 0, -.14, G - .5, W, .28, .5, 'b')
    box(cream_, 0, -4.4, 4.15, 21, 8.8, .5); box(trim, 0, -4.4, 4.65, 21.6, 9.4, .22); quad('ffeec2', -10, 10, 4.2, 4.55, -8.83)
    for x in (-9.4, -3.3, 3.3, 9.4): box(warm, x, -8.1, 0, .85, .85, 4.15, 'u'); box('b9ab8f', x, -8.1, 0, 1.1, 1.1, .6, 'u')
    for x in np.linspace(-8, 8, 5): m.face('fff3cf', (x - .4, -4.0, 4.14), (x + .4, -4.0, 4.14), (x + .4, -4.8, 4.14), (x - .4, -4.8, 4.14))

def terrace(W):
    """The ground floor to the garden: glass doors behind a terrace under a row of cream awnings."""
    n = 12; u = W/n
    for i in range(n):
        x = -W/2 + u*(i + .5); hole(ochre, x - u/2, x + u/2, 0, G, x - 1.5, x + 1.5, .7, 3.7, .25, trim); glazed(x - 1.5, x + 1.5, .7, 3.7, .25, 2, .72, glass, 'c9a24c')
    box('cfc0a0', 0, -2.9, 0, W - 1, 5.8, .62, 'bu'); a = W/2 - 2.4
    for i in range(12):
        x0, x1 = -a + 2*a*i/12, -a + 2*a*(i + 1)/12; both('e6cf9c', (x0 + .06, -5.2, 3.15), (x1 - .06, -5.2, 3.15), (x1 - .06, -.1, 4.25), (x0 + .06, -.1, 4.25), under='d8c79e'); quad('d9c594', x0 + .06, x1 - .06, 2.9, 3.17, -5.22)
    for i in range(13): x = -a + 2*a*i/12; bar(iron, (x, -5.15, 3.1), (x, -.1, 4.2), .09, .12); box(iron, x, -5.15, .62, .12, .12, 2.5, 'u')
    for z in (.72, 1.62): box(iron, 0, -5.55, z, W - 1.4, .05, .05)
    for x in np.arange(-W/2 + 1, W/2 - .8, .42): quad(iron, x - .018, x + .018, .72, 1.62, -5.57)

KIND = 'wwbwwbbwwb'
def flats(w, floors, start=0, low=True, long=True):
    """A long front of the flats, floor by floor; the lower half in a stronger yellow, as patches on the photos."""
    n = max(2, round(w/3.65)); u = w/n
    for f in range(floors):
        for i in range(n):
            k = KIND[(i + start) % 10]; c = wing2 if f < 2 or (f + i//5) % 5 == 1 else wing_
            opening(c, -w/2 + u*i, -w/2 + u*(i + 1), G + F*f, k, 0)
    if low:
        for i in range(n):
            x = -w/2 + u*(i + .5); d = i % 5 == 2; hole(wing2, x - u/2, x + u/2, 0, G, x - .9, x + .9, .06 if d else 1.1, 3.4, .22, trim); framed(x, .06 if d else 1.1, 1.8, 3.34 if d else 2.3, 0, 1, glass, .22)
        box(cream_, 0, -.1, G - .35, w, .2, .3, 'b')
    slab('b9ab8f', 0, 0, 0, w, .6, .1); cornice(w, G + F*floors, 1.7, .8, 1) if long else cornice(w - .4, G + F*floors, 1.7, .8, 0)

def house(x0, x1, y0, y1, floors, start, ends, pool=False):
    cx, cy, w, d = (x0 + x1)/2, (y0 + y1)/2, x1 - x0, y1 - y0
    with frame(cx, y0): flats(w, floors, start)
    with frame(cx, y1, pi): flats(w, floors, start + 3, not pool)
    for x, a in ((x1, pi/2), (x0, -pi/2)):
        with frame(x, cy, a), lifted(.012):
            if (x == x1) in ends: flats(d, floors, 0, True, False)
            else: quad(wing_, -d/2, d/2, 0, G + F*floors); cornice(d - .4, G + F*floors, 1.7, .8, 0)
    flat('9a958b', x0, x1, y0, y1, G + F*floors + .9)
    for i in range(int(w//18)): box('d9cba8', x0 + 10 + 18*i, cy, G + F*floors + .9, 5, 4, 2.4, 'u')

def poolside(x0, x1, y0, y1):
    """One floor along the pool, small high windows, green doors, a roof of red tiles that leans on the wing."""
    w = x1 - x0; h = 4.3
    with frame((x0 + x1)/2, y1, pi):
        n = round(w/3.5); u = w/n
        for i in range(n):
            x = -w/2 + u*(i + .5); hole('efcf82', x - u/2, x + u/2, 2.6, h, x - .75, x + .75, 2.95, 3.75, .15, trim); framed(x, 2.95, 1.5, .8, 0, 0)
            if i % 4 == 1: slab('1f4b43', x, 0, .05, 1.7, 2.35, .06); slab(trim, x, -.0, 2.4, 2, .14, .1)
            if i % 4 == 3: slab('c8ab74', x, 0, .1, 1.5, 2.2, .05)
        quad('efcf82', -w/2, w/2, 0, 2.6); box(trim, 0, -.12, 2.56, w, .24, .1, 'b')
        d = y1 - y0
        m.face(tile_, (-w/2 - .2, -.55, h - .05), (w/2 + .2, -.55, h - .05), (w/2 + .2, d, h + 1.35), (-w/2 - .2, d, h + 1.35)); m.face('8d3f24', (w/2 + .2, -.55, h - .12), (-w/2 - .2, -.55, h - .12), (-w/2 - .2, .1, h - .12), (w/2 + .2, .1, h - .12)); quad('8d3f24', -w/2 - .2, w/2 + .2, h - .12, h - .05, -.55)
        for x in np.arange(-w/2, w/2, .42): bar('c9653a', (x, -.6, h + .0), (x, d, h + 1.39), .2, .12)
        for s in (-1, 1): p = [(s*w/2, 0, 0), (s*w/2, d, 0), (s*w/2, d, h + 1.3), (s*w/2, 0, h)]; m.face('efcf82', *(p if s > 0 else p[::-1]))

def link(x0, x1, y0, y1, floors):
    """Between the two long houses: open landings with iron rails, one over the other."""
    H = G + F*floors; box(wing_, (x0 + x1)/2, (y0 + y1)/2, 0, x1 - x0, y1 - y0, H, 'u'); w = x1 - x0
    for y, a in ((y0, 0), (y1, pi)):
        with frame((x0 + x1)/2, y, a):
            for f in range(floors):
                z = G + F*f; slab('2a2d31', 0, 0, z + .1, 2.2, 2.4, .04)
                for x in (-3.6, 3.6): slab(glass, x, 0, z + .8, 1.3, 1.7, .05); box(trim, x, -.06, z + .6, 1.7, .12, .16, 'b')
                box('d8c6a0', 0, -.95, z - .14, w - 1.4, 1.9, .2, 'b')
                for v in (.5, 1.): box(iron, 0, -1.85, z + v, w - 1.4, .05, .05)
                for x in np.linspace(-w/2 + .8, w/2 - .8, 9): box(iron, x, -1.85, z + .06, .05, .05, .95, 'b')
            for x in (-w/2 + .75, w/2 - .75): box('d8c6a0', x, -1.7, 0, .25, .25, H - F + .1, 'b')
            slab(wing2, 0, 0, 0, 3.4, 3.4, .1); slab('2a2d31', 0, -.1, 0, 2.4, 2.9, .04)

def build(ring):
    hotel(33., 85., -12.2, 12.2)
    house(-37.2, 33., -11.4, 8.8, 7, 0, (), True)
    poolside(-37., 32.8, 8.8, 13.)
    link(-50., -37.2, -5.9, 7., 7)
    house(-85., -50., -12.2, 12., 7, 4, (False,))
