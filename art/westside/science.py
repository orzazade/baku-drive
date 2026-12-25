"""Main house of the Academy of Sciences: a block of warm limestone with four corner towers, pointed windows in the top storeys, stone
spikes on every edge, a tall arcade to the park in the east, and four lower wings. x runs north along the front, y goes into the house."""
from base import *
from random import Random
wall_, trim_, rib_, dark_ = ('e0c79c', STONE), 'e8d5b0', 'e3cda3', '4b3b30'
granite, roof_, stair, day, dusk = '7c4b3f', '8b8780', '9c948a', pane_('7f96ab'), pane_('4f6271')
S, H, T = 16.9, 3.5, 38.                                 # top of the arcade, height of a storey, cornice of the block (measured on one photo)
CX, HALF, TW, TD = 2., 24.5, 11.8, 12.                   # middle of the block, half its width, size of a tower
OUT, BODY = 35.3, 31.                                    # the middle of the front, and the towers' faces
rnd = Random(4)

def edge_(out): return cyma(T - .75, 1., out)[:-1] + [(T + .27, -.35), (T, -.35)]    # the cornice, with an inner side to the roof

def spike(x, y, z, h=3.4, w=.85):
    box(trim_, x, y, z, w, w, 1.15, 'u'); box(trim_, x, y, z + 1.15, w*1.18, w*1.18, .16); pyramid(trim_, x, y, z + 1.31, w*.62, w*.62, h - 1.31)
def urn(x, y, z, w=.62):
    box(trim_, x, y, z, w, w, .85, 'u'); box(trim_, x, y, z + .85, w*1.2, w*1.2, .12)
    lathe(trim_, x, y, [(z + .97, .12), (z + 1.12, .34), (z + 1.36, .36), (z + 1.6, .16), (z + 1.82, .02)], 6, False)
def crown(x0, y0, x1, y1, z, n, first, last, rail=False, step=0):
    """Spikes and urns along an edge; n pieces between, ends drawn if asked."""
    for i in range(0 if first else 1, n + 1 if last else n):
        x, y = x0 + (x1 - x0)*i/n, y0 + (y1 - y0)*i/n
        (spike if i in (0, n) or (step and i % step == 0) else urn)(x, y, z)
    if rail:
        L = dist((x0, y0), (x1, y1)); q = round(L/.42)
        for h in (.14, 1.02): bar(trim_, (x0, y0, z + h), (x1, y1, z + h), .16, .13)
        for i in range(q): x, y = x0 + (x1 - x0)*(i + .5)/q, y0 + (y1 - y0)*(i + .5)/q; box('b9b2a2', x, y, z + .2, .07, .07, .76, 'ut')

def storey(xs, a, z, w=1.3, h=2., deep=.3, glass_=dusk, ac=.0, k=wall_, cross=(.7,), sill=.9, top=None):
    """One storey of a wall from -a to a, z to z + H, a window at each of xs."""
    top = top or z + H; cuts = [-a] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]
    if not xs: quad(k, -a, a, z, top); return
    for x, p, q in zip(xs, cuts, cuts[1:]):
        cell(k, p, q, z, top, x - w/2, x + w/2, z + sill, z + sill + h, deep, dark_, glass_, 1, cross)
        if rnd.random() < ac: cooler(x + .1, z + sill - .62)
def pointed(xs, a, z0, z1, z, w, h, glass_, bars=1, cross=(.45,)):
    bay(wall_, -a, a, z0, z1, [([(.12, 0), (0, .1), (0, .32)], sash(x, z, w, h, 'point', dark_, glass_, bars, cross, .07, n=6, q=1.6), (x, z, w, h, 'point'), dict(n=6, q=1.6)) for x in xs])
def attic(xs, a, z0=35.3, z1=T - .7): 
    cuts = [-a] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]
    for x, p, q in zip(xs, cuts, cuts[1:]): hole(wall_, p, q, z0, z1, x - .42, x + .42, 35.75, 36.6, .3, None, dusk)
def ribs(xs, z0, z1, wide=.5, thin=.34):
    for i, (p, q) in enumerate(zip(xs, xs[1:])): slab(rib_, (p + q)/2, 0, z0, wide if i % 2 else thin, z1 - z0, .22)

PAIRS = [(i - 3)*5.45 + s*1.27 for i in range(7) for s in (-1, 1)]
def face(front):
    """The middle of the east (front) or west side, 39.6 m wide."""
    a = 19.8
    for i in range(3): storey(PAIRS, a, S + .3 + i*H, ac=.12 if front else .3)
    if front: pointed(PAIRS, a, S + .3 + 3*H, 35.3, 28.1, 1.55, 6.05, day, 1, (.2, .42, .62))
    else: storey(PAIRS, a, S + .3 + 3*H, ac=.45); pointed(PAIRS, a, S + .3 + 4*H, 35.3, 31.75, 1.4, 2.6, dusk, 1, (.5,))
    attic(PAIRS, a); ribs([-a - .4] + PAIRS + [a + .4], S + .3, 34.9)
    for s in (-1, 1): slab(rib_, s*(a - .3), 0, S + .3, .6, 34.9 - S - .3, .22)
    def inner(x):
        def fill(y):                                     # the wall behind the arcade: windows of four storeys, a door, piers of red granite
            for i in range(4):
                z = 1.2 + i*3.7; t = min(z + 3.7, 15.95)
                if i == 0: hole(wall_, x - 2.6, x + 2.6, z - .0, t, x - 1.3, x + 1.3, z, z + 3., .25, granite, None, y); glazed(x - 1.3, x + 1.3, z, z + 3., y + .25, 1, .75, dusk, '3a2a22', .1)
                else: hole(wall_, x - 2.6, x + 2.6, z, t, x - 1.15, x + 1.15, z + .7, z + 2.8, .2, None, None, y); glazed(x - 1.15, x + 1.15, z + .7, z + 2.8, y + .2, 1, .7, dusk, dark_, .08)
            if front:
                for s in (-1, 1): box(granite, x + s*1.72, y - .75, 1.2, .56, .9, 9.4, 'u'); box('c9a878', x + s*1.72, y - .75, 10.6, .8, 1.1, .5)
        return fill
    deep = 3.4 if front else 1.; xs = [(i - 2)*5.45 for i in range(5)]
    bay(wall_, -a, a, 1.2, S + .3, [([(.62, 0), (.62, .16), (0, .3), (0, deep)], inner(x), (x, 1.2, 4.1, 14.5, 'round'), dict(n=14)) for x in xs])
    for x in xs: hood(trim_, .62, .95, .14, x, 1.2, 4.1, 14.5, 'round', n=14, foot=13.65)
    for i in range(6): slab(trim_, (i - 2.5)*5.45, 0, 13.3, 1.5, .4, .2)
    quad(granite, -a, a, 0, 1.2)
    if front:
        n = 8
        for j in range(n): e = .36*(n - j); lo = FOOT if j == 0 else 1.2*j/n; box(stair, 0, -e/2, lo, 33.5, e, 1.2*(j + 1)/n - lo, 'bu')
        for l, t in enumerate(('AZƏRBAYCAN', 'MİLLİ ELMLƏR', 'AKADEMİYASI')): letters('4a3a30', t, -a + 3.2, -.06, 8.2 - l*.85, .62, .08)
        for l, t in enumerate(('THE NATIONAL', 'ACADEMY', 'OF SCIENCES', 'OF AZERBAIJAN')): letters('4a3a30', t, a - 3.2, -.06, 8.5 - l*.8, .56, .08)

def between():
    """North and south side between two towers, 14 windows on ten storeys."""
    a = HALF_D = BODY - TD; xs = [(i - 6.5)*2.68 for i in range(14)]
    for i in range(4): storey(xs, a, .6 + i*4.075, w=1.25, top=.6 + (i + 1)*4.075)
    quad(wall_, -a, a, 0, .6)
    for i in range(4): storey(xs, a, S + i*H, ac=.35, top=S + (i + 1)*H if i < 3 else S + .3 + 4*H, w=1.25)
    pointed(xs, a, S + .3 + 4*H, 35.3, 31.75, 1.3, 2.6, dusk, 1, (.5,)); attic(xs, a); ribs(xs, S + .6, 34.9, .36, .36)

def tower(sx, sy):
    x, y = CX + sx*(HALF - TW/2), sy*(BODY - TD/2)
    for i, (w, d, turn) in enumerate(((TW, TD, 0), (TD, TW, pi/2), (TW, TD, pi), (TD, TW, -pi/2))):
        with frame(x + d/2*sin(turn), y - d/2*cos(turn), turn):
            a = w/2; xs = [(j - 1.5)*2.4 for j in range(4)]; out = {0: sy < 0, 1: sx > 0, 2: sy > 0, 3: sx < 0}[i]
            if i % 2 and out:                            # the long sides carry windows all the way up
                quad(wall_, -a, a, 0, .6)
                for q in range(4): storey(xs, a, .6 + q*4.075, w=1.15, top=.6 + (q + 1)*4.075)
                for q in range(6): storey(xs, a, S + q*H, w=1.15, ac=.12, top=S + (q + 1)*H)
                quad(wall_, -a, a, S + 6*H, 41.2)
            else: quad(wall_, -a, a, 0 if out else T - 1.6, 41.2)
            pointed(xs, a, 41.2, 47.3, 42.4, 1.3, 3.2, dusk, 1, (.5,)); slab(trim_, 0, 0, 41.0, w, .28, .14)
    p = [(x + i*TW/2, y + j*TD/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    course(trim_, p, cyma(47.3, .85, .4)); lid(roof_, p, 48.1)
    q = [(x + i*(TW/2 - .15), y + j*(TD/2 - .15)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in zip(q, q[1:] + q[:1]): crown(*a, *b, 48.12, 4, True, False, True)

def wing(x0, x1, y0, y1, free):
    """A lower wing; `free` = its far end, -1 or 1 along x."""
    p = rect(x0, x1, y0, y1); top = S + 2*H + .5
    for i, w in edges(p):
        if (i == 1 and free < 0) or (i == 3 and free > 0): continue
        a = w/2; n = 3 if i % 2 else int((w - 1.5)/3.); u = 3.6 if i % 2 else (w - 2.4)/n; xs = [(j - (n - 1)/2)*u for j in range(n)]
        quad(granite if i % 2 == 0 else wall_, -a, a, 0, .9)
        for q in range(4): storey(xs, a, .9 + q*4., w=1.2, ac=.08, top=.9 + (q + 1)*4.)
        for q in range(2): storey(xs, a, S + q*H, w=1.2, ac=.25, top=S + (q + 1)*H)
        if i % 2 == 0: ribs([xs[0] - u] + xs + [xs[-1] + u], S + .4, S + 2*H, .34, .34)
    course(trim_, p, ledge(S - .15, .5, .24)); course(trim_, p, [(S + 2*H, 0), (S + 2*H, .12), (S + 2*H + .3, .3), (S + 2*H + .5, .34), (top + .3, .34), (top + .32, -.5), (top - .2, -.5)]); lid(roof_, p, top - .15)
    prism(granite, p, FOOT, 0., None, granite); e = .1; far = x1 - e if free > 0 else x0 + e; near = x0 + 1. if free > 0 else x1 - 1.
    crown(near, y0 + e, far, y0 + e, top + .3, 6, False, True); crown(near, y1 - e, far, y1 - e, top + .3, 6, False, True); crown(far, y0 + e, far, y1 - e, top + .3, 4, False, False)

def build(outline):
    a = 19.8; r = 1.1                                    # the sides between the towers stand a little back
    body = [(CX - HALF, -BODY), (CX - a, -BODY), (CX - a, -OUT), (CX + a, -OUT), (CX + a, -BODY), (CX + HALF, -BODY), (CX + HALF, -BODY + TD), (CX + HALF - r, -BODY + TD), (CX + HALF - r, BODY - TD), (CX + HALF, BODY - TD),
            (CX + HALF, BODY), (CX + a, BODY), (CX + a, OUT), (CX - a, OUT), (CX - a, BODY), (CX - HALF, BODY), (CX - HALF, BODY - TD), (CX - HALF + r, BODY - TD), (CX - HALF + r, -BODY + TD), (CX - HALF, -BODY + TD)]
    prism(granite, body, FOOT, 0., None, granite)
    with frame(CX, -OUT): face(True)
    with frame(CX, OUT, pi): face(False)
    for s in (-1, 1):
        with frame(CX + s*(HALF - r), 0, s*pi/2): between()
        for t in (-1, 1): tower(s, t)
        for t in (-1, 1):                                # cheeks of the two middles, and of the sides between the towers
            with frame(CX + s*a, t*(BODY + OUT)/2, s*pi/2): w = (OUT - BODY)/2; quad(wall_, -w, w, 0, T)
            with frame(CX + s*(HALF - r/2), t*(BODY - TD), (0 if t > 0 else pi)): quad(wall_, -r/2, r/2, 0, T)
        for y0, y1, x in ((-OUT + .6, -20.3, 45.6 if s > 0 else -44.), (20.3, OUT - .6, 45.3 if s > 0 else -45.6)): wing(*((CX + a - .02, x) if s > 0 else (x, CX - a + .02)), y0, y1, s)
    for i in (1, 0):
        k = -1 if i else 1; mid = [(CX - a, k*BODY), (CX - a, k*OUT), (CX + a, k*OUT), (CX + a, k*BODY)]; mid = mid if k < 0 else mid[::-1]
        course(trim_, mid, ledge(S - .15, .55, .3), False); course(trim_, mid, ledge(34.85, .5, .3), False); course(trim_, mid, edge_(.62), False)
        crown(CX - a, k*(OUT + .1), CX + a, k*(OUT + .1), T + .27, 14, True, True, step=2)
    for s in (-1, 1):
        x = CX + s*(HALF - r); q = [(x, -BODY + TD), (x, BODY - TD)][::s]
        course(trim_, q, ledge(S - .15, .5, .24), False); course(trim_, q, ledge(34.85, .45, .24), False); course(trim_, q, edge_(.5), False); crown(x, -BODY + TD + .6, x, BODY - TD - .6, T + .27, 14, True, True, step=2)
    lid(roof_, body, T + .02)
