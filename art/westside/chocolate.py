"""The Chocolate Tower, a block of flats in graphite and brown: long sides full of balconies between flat piers, and on both ends a tall
picture of cream and brown ribbons that fold through diamonds. No name on it. The front is an end;
that it looks south is a guess (one photo)."""
from base import *
graphite, light, brown, slate_ = ('6b6c69', PAINT), ('8b8c88', PAINT), ('5b4d4b', PAINT), '474b4e'
taupe, taupe2, sand2, pale = '7c6865', '877370', 'c9b9a4', 'd6cbbd'
glass_, glass2, dim, roof_ = glaze('6d92a6'), glaze('456274'), glaze('2c3a42'), '6d6f70'
G, H = 4.6, 3.12
def z_(i): return G + i*H

def ribbon(x0, x1, z0, z1):
    """The picture, six stripes wide: each ribbon falls, folds one stripe to the right through a diamond, and falls on. The folds lie on
    slanted rows (measured in the photo: a diamond is 0.143 of the height, the rows are 0.465 apart). All pieces share their edges."""
    u, h = (x1 - x0)/6, .0715; rows = [.125 - .465, .125, .59, 1.055, 1.52]
    def shape(k, s, pts):                                 # pts: (0 or 1 for left or right edge of stripe s, share of the height from above)
        for lim, sign in ((0., 1), (1., -1)):
            new = []
            for (a, f), (c, g) in zip(pts, pts[1:] + pts[:1]):
                if sign*(f - lim) >= 0: new.append((a, f))
                if (sign*(f - lim) > 0) != (sign*(g - lim) > 0) and f != g and f != lim and g != lim: t = (lim - f)/(g - f); new.append((a + (c - a)*t, lim))
            pts = new
        if len(pts) > 2: m.face(k, *[(x0 + (s + a)*u, 0, z1 - f*(z1 - z0)) for a, f in pts])
    for s in range(6):
        for r, base in enumerate(rows[:-1]):
            tone = lambda c: (c + r) % 2                  # 1 cream, 0 brown
            f1, f0 = base - (s + 1)*h, base - s*h; g = rows[r + 1] - (s + 1)*h
            shape((taupe2, pale)[tone(s + 1)], s, [(0, f1), (1, f1 + h), (1, f1 - h)])
            shape((taupe2, pale)[tone(s)], s, [(0, f0 - h), (0, f0 + h), (1, f0)])
            shape((taupe, sand2)[tone(s)], s, [(0, f0 + h), (0, g), (1, g - h), (1, f0)])

def balcony(x, z, w, out=1.35, k=light):
    """A balcony: slab, grey front plate, a glass strip over it, an open door behind."""
    box(k, x, -out/2, z - .12, w, out, .22, 'b'); box(k, x, -out + .05, z + .1, w, .1, .62, 'u'); quad(glass2, x - w/2 + .04, x + w/2 - .04, z + .74, z + 1.08, -out + .06)

def side(L, floors, plan):
    """A long side; plan = [(kind, width), ...] from left to right: p pier, b balconies, w windows, g glass corner."""
    s = L/sum(w for _, w in plan); x = -L/2
    for j, (kind, w) in enumerate(plan):
        w *= s; c = x + w/2; f = floors(c); t = z_(f) + .6
        if kind in 'pq': box(brown if kind == 'q' else graphite, c, -.35, 0, w, 1.5, t + (2.2 if j % 2 else 1.2), 'ub'); quad(graphite, x, x + w, 0, t)
        else:
            quad(dim, x, x + w, 0, G); quad(light, x, x + w, G - .5, G, -.03)
            for i in range(f):
                z = z_(i)
                if kind == 'b':
                    hole(graphite, x, x + w, z, z + H, x + .35, x + w - .35, z + .12, z + 2.6, .9, slate_); glazed(x + .35, x + w - .35, z + .12, z + 2.6, .9, 2, (.72,), glass2 if (i + j) % 3 else glass_, 'c9cccb', .06); balcony(c, z, w - .3)
                elif kind == 'w': cell(graphite, x, x + w, z, z + H, c - w*.36, c + w*.36, z + .5, z + 2.7, .2, 'c9cccb', glass2 if (i*3 + j) % 4 else glass_, 2, (.7,), e=.06); slab(light, c, 0, z - .1, w, .3, .1)
                else: glazed(x, x + w, z, z + H - .22, -.02, 1, (.6,), (glass_, glass2, glass2)[(i*2 + j) % 3], '8d979b', .05); slab('9fb4bb', c, -.02, z + H - .24, w, .24, .05)
            quad(graphite, x, x + w, z_(f), t)
        x += w

def build(outline):
    X, Y = 14.6, 25.3; foot(slate_, outline); lay = [(-13.2, -Y), (16.2, -Y), (13.6, Y), (-16.2, Y)]
    F, B = 18, 16                                         # storeys of the front part and of the part behind
    plan = [('g', 3.2), ('b', 5.4), ('q', 1.6), ('w', 2.2), ('p', 1.7), ('b', 5.2), ('w', 2.), ('q', 1.8), ('b', 5.), ('w', 2.2), ('p', 1.6), ('b', 5.), ('w', 2.4), ('b', 4.6), ('g', 3.)]
    def height(front_left):
        def f(c): u = c if front_left else -c; return F if u > 11. else F - 1 if u > -3 else B if u > -16 else B - 1
        return f
    for i, w in edges(lay):
        if i % 2:                                        # east (front is at its left) and west (front is at its right)
            side(w, height(i == 3), plan if i == 1 else plan[::-1])
            continue
        f = F if i == 0 else B - 1; a = w/2; t = z_(f)
        # The end: a strip of glass at the corner, and the picture on all the rest.
        quad(dim, -a, a, 0, G); quad(light, -a, a, G - .5, G, -.03); g = -a + 3.4
        for k in range(f): glazed(-a, g, z_(k), z_(k) + H - .22, -.02, 2, (.6,), (glass_, glass2, glass2)[k*2 % 3], '8d979b', .05); slab('9fb4bb', (g - a)/2, -.02, z_(k) + H - .24, 3.4, .24, .05)
        ribbon(g, a, G, t); quad(graphite, -a, a, t, t + .6)
    # Roofs in steps, and the two set back storeys with their terraces at the front.
    def x_at(y, s): e = (y + Y)/(2*Y); return (16.2 + (13.6 - 16.2)*e) if s > 0 else (-13.2 + (-16.2 + 13.2)*e)
    cuts = [(-Y, -11., F), (-11., 3., F - 1), (3., 16., B), (16., Y, B - 1)]
    for n, (y0, y1, f) in enumerate(cuts):
        p = [(x_at(y0, -1), y0), (x_at(y0, 1), y0), (x_at(y1, 1), y1), (x_at(y1, -1), y1)]; lid(roof_, p, z_(f) + .25)
        if n < 3:
            with frame((x_at(y1, 1) + x_at(y1, -1))/2, y1, pi): h = (x_at(y1, 1) - x_at(y1, -1))/2; quad(graphite, -h, h, z_(cuts[n + 1][2]), z_(f) + .6)
    t = z_(F) + .25
    for n, (y0, y1, x0, x1) in enumerate(((-Y + 1.9, -8., -12.2, 14.4), (-Y + 1.9, -9., -12.2, 14.4))):
        z = t + n*3.4; p = rect(x0, x1, y0, y1); prism(graphite, p, z, z + 3.4, roof_)
        with frame((x0 + x1)/2, y0): [glazed(u, u + 4.6, z + .15, z + 2.75, -.03, 2, (.75,), glass2, 'c9cccb', .07) for u in (-8.6, -1.2, 6.2)]
        with frame(x0, (y0 + y1)/2, -pi/2): [glazed(u, u + 1.5, z + .7, z + 2.9, -.03, 0, (.75,), glass2, 'c9cccb', .07) for u in (-5, -.6, 3.6)]
        with frame(x1, (y0 + y1)/2, pi/2): [glazed(u, u + 1.5, z + .7, z + 2.9, -.03, 0, (.75,), glass2, 'c9cccb', .07) for u in (-5, -.6, 3.6)]
        prism(light, rect(x0 + 6.*n, x1 + 1.6, y0 - 2.2, y0 + 1.), z + 3.25, z + 3.5, light, light)
        for q in ((x0 + (6. if n else 0), y0 - 2.1, x1 + 1.5, y0 - 2.1),): bar(slate_, (q[0], q[1], z + (.9 if n == 0 else 1.0)), (q[2], q[3], z + (.9 if n == 0 else 1.)), .07, .07); quad(glass_, q[0], q[2], z + .12, z + .86, q[1])
    for x, y, w, d, h in ((-3, 8, 7, 5, 3.), (3, 20, 6, 5, 3.)): box(graphite, x, y, z_(B if y < 16 else B - 1) + .25, w, d, h, 'u')
