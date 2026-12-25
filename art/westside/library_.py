"""Central Library of Science: a tall glass cube, a glass hall set back, and a long block of pale stone and glass on columns under a roof
like a shallow V. This side looks at the Academy (east); x runs north, y goes into the house. The side to the avenue is a guess."""
from base import *
stone_, joint, fin, frame_, steel_ = ('b9b1a7', PAINT), '85807a', ('b3a598', PAINT), '26333f', ('b4b9bd', STEEL)
sky_, dim, roof_, floor_ = glaze('6f98bf'), glaze('3b4f5e'), '7b7c7c', 'a9a49c'
D = .9                                                   # the terrace

def curtain(x0, x1, zs, n, y=0., k=sky_, top=None, e=.045):
    """A glass wall: n fields wide, rows between the heights zs; `top` (x -> height) cuts the last row off at a slope."""
    for i in range(n):
        a, b = x0 + (x1 - x0)*i/n, x0 + (x1 - x0)*(i + 1)/n
        for j, (p, q) in enumerate(zip(zs, zs[1:])):
            l, r = (top(a), top(b)) if top and j == len(zs) - 2 else (q, q)
            m.face(frame_, (a, y, p), (b, y, p), (b, y, r), (a, y, l)); m.face(k, (a + e, y - .04, p + e), (b - e, y - .04, p + e), (b - e, y - .04, r - e), (a + e, y - .04, l - e))
    for j in range(1, len(zs) - 1): slab(frame_, (x0 + x1)/2, y - .04, zs[j] - .05, x1 - x0, .1, .1)
def stonewall(a, z0, z1, xs=(), wz=(6.2, 7.6), ww=1.5, k=stone_, step=.8):
    """Smooth stone panels from -a to a with thin joints and small square windows."""
    zs = [z0]
    while zs[-1] + step*1.4 < z1: zs.append(zs[-1] + step)
    if xs:
        cuts = [-a] + [(p + q)/2 for p, q in zip(xs, xs[1:])] + [a]
        for x, p, q in zip(xs, cuts, cuts[1:]): cell(k, p, q, z0, z1, x - ww/2, x + ww/2, *wz, .22, 'd2d0ca', dim, 0, (.62,), e=.06)
    else: quad(k, -a, a, z0, z1)
    for z in zs[1:]:
        hit = xs and wz[0] - .06 < z < wz[1] + .06; ends = [-a] + [e for x in xs for e in (x - ww/2, x + ww/2)] + [a] if hit else [-a, a]
        for p, q in zip(ends[::2], ends[1::2]): quad(joint, p, q, z - .018, z + .018, -.012)
def rail(x0, x1, y, z):
    for h in (.35, .65, .98): beam(steel_, (x0, y, z + h), (x1, y, z + h), .03, 5)
    n = max(1, round((x1 - x0)/1.6))
    for i in range(n + 1): u = x0 + (x1 - x0)*i/n; beam(steel_, (u, y, z), (u, y, z + .98), .03, 4)
def rows(z0, z1, n): return [z0 + (z1 - z0)*i/n for i in range(n + 1)]

def cube(x0, x1, y0, y1):
    """The glass cube over a low stone foot."""
    w, d = x1 - x0, y1 - y0; lo, hi = 3.75, 29.4; zs = rows(lo, hi, 15); g = 13.
    with frame((x0 + x1)/2, y0):
        a = w/2; curtain(-a, a, zs, 10, k=sky_)
        with frame(0, 2.4): quad(dim, -a, a, D, lo, 0)
        m.face(fin, (-a, 2.4, lo), (a, 2.4, lo), (a, 0, lo), (-a, 0, lo)); m.face(floor_, (-a, 0, D), (a, 0, D), (a, 2.4, D), (-a, 2.4, D))
        quad(stone_, -a, a, 0, D); box(stone_, a - 5., 1.2, D, 10., 2.36, lo - D, 'btur')
        for x in (-a + .8, -a + 8., -a + 15.5): box(stone_, x, .6, D, 1.5, 1.15, lo - D, 'ut')
        for i in range(8): u = -a + 9. + i*1.9; quad(frame_, u - .04, u + .04, D, lo, 2.36)
    with frame(x1, y0 + g/2, pi/2): quad(stone_, -g/2, g/2, 0, lo); curtain(-g/2, g/2, zs, 6); 
    with frame(x1, (y0 + g + y1)/2, pi/2): r = (d - g)/2; stonewall(r, 0, hi, k=stone_)
    for x, y, w_, d_ in ((x0 - .55, y0 + 7.4, 1.1, 16.4), (x1 + .75, y0 + g + 4.2, 1.5, 8.4)):    # two stone sails that frame the glass
        with frame(x, y):
            box(fin, 0, 0, 0, w_, d_, 30.7, 'u')
    with frame(x0, (y0 + y1)/2, -pi/2): stonewall(d/2, 0, hi)
    with frame((x0 + x1)/2, y1, pi): quad(stone_, -w/2, w/2, 0, hi)
    p = rect(x0, x1, y0, y1); course(('9aa0a4', STEEL), p, [(hi - .1, 0), (hi - .1, .14), (hi + .45, .14), (hi + .45, -.3), (hi, -.3)]); lid(roof_, p, hi + .02)

def block(x0, x1, y0, y1):
    """Glass over stone over columns, and the V of the roof."""
    w = x1 - x0; lo, mid = 3.75, 10.2; v = x0 + .42*w
    def top(x): return 19.4 + (17.6 - 19.4)*(x - x0)/(v - x0) if x < v else 17.6 + (18.3 - 17.6)*(x - v)/(x1 - v)
    a = w/2; cx = (x0 + x1)/2; zs = [mid, 13.1, 14.1, 17.2]; back = 4.4
    with frame(cx, y0):
        stonewall(a, lo, mid, [(i - 4)*3.52 for i in range(9)]); curtain(-a, a, zs, 21, k=sky_, top=lambda x: top(x + cx))
        quad(stone_, -a, a, 0, D); flat(floor_, -a, a, 0, back, D); m.face(fin, (-a, back, lo), (a, back, lo), (a, 0, lo), (-a, 0, lo))
        with frame(0, back): curtain(-a, a, [D, 3., lo], 16, k=dim)
        for i in range(6): x = -a + .7 + (w - 1.4)*i/5; box(stone_, x, .55, D, 1.05, 1.05, lo - D, 'ut')
        rail(-a + 6.5, a, .1, D)
    d = y1 - y0
    for x, t in ((x1, pi/2), (x0, -pi/2)):
        with frame(x, (y0 + y1)/2, t):
            r = d/2; s = 1 if t > 0 else -1; o = -r + back if s > 0 else -r; q = r if s > 0 else r - back
            stonewall(r, lo, mid, [(i - 5)*3.6 for i in range(11)]); curtain(-r, r, zs, 26, k=sky_, top=lambda u: top(x)); quad(stone_, -r, r, 0, D); curtain(o, q, [D, 3., lo], 20, k=dim)
    o = 1.5; n = [(x0 - o, top(x0) + .02), (v, 17.62), (x1 + o, top(x1) + .1)]; t = .95; f, b = y0 - 1.9, y1
    for (p, z), (q, y) in zip(n, n[1:]):
        m.face(roof_, (p, f, z + t), (q, f, y + t), (q, b, y + t), (p, b, z + t)); m.face('d2d4d4', (p, b, z), (q, b, y), (q, f, y), (p, f, z)); m.face(('a7abac', STEEL), (p, f, z), (q, f, y), (q, f, y + t), (p, f, z + t)); m.face(('a7abac', STEEL), (q, b, y), (p, b, z), (p, b, z + t), (q, b, y + t))
    (p, z), (q, y) = n[0], n[2]; m.face(('a7abac', STEEL), (p, b, z), (p, f, z), (p, f, z + t), (p, b, z + t)); m.face(('a7abac', STEEL), (q, f, y), (q, b, y), (q, b, y + t), (q, f, y + t))
    with frame(cx, y1, pi): m.face(stone_, (-a, 0, 0), (a, 0, 0), (a, 0, top(x0)), (cx - v, 0, top(v)), (-a, 0, top(x1)))

def build(outline):
    foot(stone_, outline); hi = 23.4; yl = -18.8; xs = sorted(p[0] for p in outline if p[1] < -30)
    s0, s1, n0, n1 = xs; wing = 9.8; up = 11.3
    cube(s0, s1, -32.8, up); block(n0, n1, -32.6, up)
    with frame((s1 + n0)/2, yl):                         # the hall between them
        a = (n0 - s1)/2; curtain(-a, a, [D] + rows(D, 22.4, 11)[1:], 8, k=sky_); quad(stone_, -a, a, 0, D); quad(stone_, -a, a, 22.4, hi)
        box(floor_, 0, -7., 0, 2*a, 14., D, 'u'); rail(-a, a - 4., -14.1, D)
        for i in range(5): box(floor_, a - 2., -14.2 - .17 - .34*i, 0, 4., .34, D*(5 - i)/6, 'bu')
    bar = [p for p in outline if p[1] > yl - .5]         # the long house behind, to the avenue: a guess
    for i, w in edges(outline):
        a, b = outline[i], outline[(i + 1) % len(outline)]
        if (a[1] + b[1])/2 < 9.6: continue
        n = int((w - 1.)/3.6); u = [(j - (n - 1)/2)*3.6 for j in range(n)] if n else []
        if w > 60:
            quad(stone_, -w/2, w/2, 0, D); curtain(-w/2, w/2, [D, 3.4, 4.4], 44, k=dim); stonewall(w/2, 4.4, 8.6, u, (5.7, 7.5), 1.7); curtain(-w/2, w/2, rows(8.6, 19.2, 6), 48); stonewall(w/2, 19.2, hi, u, (20.3, 22.1), 1.7)
        else:
            quad(stone_, -w/2, w/2, 0, .6)
            for f in range(5): stonewall(w/2, .6 + f*4.56, .6 + (f + 1)*4.56, u, (1.9 + f*4.56, 3.7 + f*4.56), 1.7)
    # what still shows of the long house over the lower wings, and the roofs
    x0, x1 = outline[3][0], outline[14][0]
    with frame((x0 + x1)/2, up): quad(stone_, -(x1 - x0)/2, (x1 - x0)/2, 0, hi)
    lid(roof_, outline[:4] + [(x1, up)] + outline[14:], hi); lid(roof_, [(s1, yl), (n0, yl), (n0, up), (s1, up)], hi)
    for x, t in ((s1, -pi/2), (n0, pi/2)):
        with frame(x, (yl + up)/2, t): quad(stone_, -(up - yl)/2, (up - yl)/2, 0, hi)
    box(fin, 0, 21, hi, 22, 9, 2.6, 'u')
