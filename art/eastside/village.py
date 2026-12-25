"""The village beside the stadium: cream houses on two storeys of yellow stone, with loggias, small balconies, a steep dark roof with round dormers and a little
dome over the middle. Three kinds: a long house with cut corners and round balconies, a house round a deep court, and a tower.
A side of a house is written as a row of bays: w window, l loggia, c window with a small balcony, | a strip of rough stone."""
from base import *
BASE, H, ROOF, PIL = 8.4, 3.3, 3.2, .9
WALL_, STONE_, TRIM, TILE, IRON, SHADE = paint('d9cdb8'), paint('c6b18c'), paint('e4dac6'), paint('4c423e'), paint('2f3032'), paint('9c907c')
PANES = ['4d5b66', '5b6a75', '44525c', '6a7780']
rng = np.random.default_rng(3)
def pane(): return glaze(PANES[int(rng.integers(4))])

def arc(a, b, s, n=6): return [((a + b)/2 - (b - a)/2*cos(pi*i/n), s + (b - a)/2*sin(pi*i/n)) for i in range(n + 1)]
def arched(k, x0, x1, z0, z1, a, b, c, d, deep=.3):
    """A piece of wall with an opening that is round at the top (the top is at d), and a window in it."""
    s = d - (b - a)/2; p = arc(a, b, s); quad(k, x0, a, z0, z1); quad(k, b, x1, z0, z1); quad(k, a, b, z0, c)
    for (u, q), (v, r) in zip(p, p[1:]):
        m.face(k, (u, 0, q), (v, 0, r), (v, 0, z1), (u, 0, z1)); m.face(SHADE, (u, deep, q), (v, deep, r), (v, 0, r), (u, 0, q))
    m.face(SHADE, (a, 0, c), (a, deep, c), (a, deep, s), (a, 0, s)); m.face(SHADE, (b, deep, c), (b, 0, c), (b, 0, s), (b, deep, s)); m.face(TRIM, (a, 0, c), (b, 0, c), (b, deep, c), (a, deep, c))
    g = pane(); m.face(g, (a, deep, c), (b, deep, c), *[(u, deep, q) for u, q in p[::-1]]); x = (a + b)/2
    quad(IRON, x - .05, x + .05, c, d - .05, deep - .02); quad(IRON, a, b, s - .05, s + .05, deep - .02)
def rail(x0, x1, z, y):
    bar(IRON, (x0, y, z + .95), (x1, y, z + .95), .08, .08); n = max(3, round((x1 - x0)/.32))
    for i in range(n): x = x0 + (x1 - x0)*(i + .5)/n; m.face(IRON, (x - .035, y, z), (x + .035, y, z), (x + .035, y, z + .93), (x - .035, y, z + .93))
def bay(kind, x0, x1, z, last):
    c = (x0 + x1)/2; w = x1 - x0
    if kind == 'l':
        a, b = x0 + .22, x1 - .22; hole(WALL_, x0, x1, z, z + H, a, b, z + .18, z + H - .35, 1.1, SHADE, paint('b8ab95')); glazed(c - .85, c + .85, z + .2, z + 2.55, 1.06, 1, None, pane(), '33302e'); rail(a, b, z + .18, .12); return
    a, b = c - .72, c + .72; low = z + (.25 if kind == 'c' else .5)
    if last: arched(WALL_, x0, x1, z, z + H, a, b, low, z + 2.85)
    else:
        hole(WALL_, x0, x1, z, z + H, a, b, low, z + 2.7, .28, SHADE); glazed(a, b, low, z + 2.7, .28, 1, .72, pane(), '33302e'); box(TRIM, c, -.09, z + 2.76, 1.85, .18, .2, 'b')
    if kind == 'c': box(TRIM, c, -.42, z + .02, min(w, 2.3), .84, .2, 'b'); rail(c - 1.1, c + 1.1, z + .2, -.78); [bar(IRON, (c + s*1.1, 0, z + 1.15), (c + s*1.1, -.78, z + 1.15), .06, .08) for s in (-1, 1)]
    else: box(TRIM, c, -.09, low - .18, 1.8, .18, .16, 'b')
def cornices(x0, x1, top, y=0.):
    for z, out, h in ((BASE - .3, .4, .55), (BASE + 3*H - .12, .14, .28), (top - .5, .6, .62)): box(TRIM, (x0 + x1)/2, y - out/2, z, x1 - x0 + 2*out - .02, out, h, 'b')
def base_(x0, x1):
    n = max(1, round((x1 - x0)/4.4)); w = (x1 - x0)/n
    for i in range(n):
        a = x0 + i*w; c = a + w/2; r = min(1.35, w/2 - .5)
        hole(STONE_, a, a + w, FOOT, 4.35, c - r, c + r, .35, 3.7, .35, SHADE); glazed(c - r, c + r, .35, 3.7, .35, 2, .7, pane(), '4a352a'); box(TRIM, c, -.1, 3.8, 2*r + .5, .2, .3, 'b')
        arched(STONE_, a, a + w, 4.35, BASE, c - r*.85, c + r*.85, 4.7, 7.65)
def side(row_, x0, x1, floors, y=0.):
    """One face of a house from x0 to x1 in the frame of its edge."""
    n = sum(q in 'wlc' for q in row_); w = (x1 - x0 - PIL*row_.count('|'))/n; x = x0; top = BASE + floors*H
    with frame(0, y):
        for q in row_:
            if q == '|':
                quad(WALL_, x, x + PIL, BASE, top); quad(STONE_, x, x + PIL, FOOT, BASE); box(TRIM, x + PIL/2, -.07, FOOT, PIL - .1, .14, top - FOOT - .3, 'tb')
                for j in range(int((top - 1)/1.65)): box(paint('d3c4aa'), x + PIL/2, -.11, .4 + j*1.65, PIL, .22, .8, 'b')
                x += PIL; continue
            for f in range(floors): bay(q, x, x + w, BASE + f*H, f == floors - 1)
            x += w
        parts = row_.strip('|').split('|'); x = x0 + PIL*row_.startswith('|')
        for p in parts: base_(x, x + w*len(p)); x += w*len(p) + PIL
        cornices(x0, x1, top)
        for p in range(max(1, round((x1 - x0)/4.6))):         # round dormers in the roof
            k = max(1, round((x1 - x0)/4.6)); c = x0 + (x1 - x0)*(p + .5)/k; z = top + .25
            with frame(c, .35): arched(TRIM, -1.05, 1.05, z, z + 2.35, -.6, .6, z + .3, z + 1.95, .15); [m.face(TRIM, *q) for q in (((-1.05, 1.7, z), (-1.05, 0, z), (-1.05, 0, z + 2.35), (-1.05, 1.7, z + 2.35)), ((1.05, 0, z), (1.05, 1.7, z), (1.05, 1.7, z + 2.35), (1.05, 0, z + 2.35)))]; m.face(TILE, (-1.05, 0, z + 2.35), (1.05, 0, z + 2.35), (1.05, 1.7, z + 2.35), (-1.05, 1.7, z + 2.35))
def cut(a, b, floors):
    """A cut corner: one wide loggia on every floor behind a round balcony."""
    with edge(a, b):
        L = dist(a, b); r = L/2 - 1.1; top = BASE + floors*H; base_(-L/2, L/2); cornices(-L/2, L/2, top)
        bow = lambda t: (r*t, -1.25*(1 - t*t) - .1)
        for f in range(floors):
            z = BASE + f*H; hole(WALL_, -L/2, L/2, z, z + H, -r, r, z + .2, z + H - .35, 1.3, SHADE, paint('b8ab95'))
            for s in (-.62, 0, .62): glazed(s*r - 1., s*r + 1., z + .22, z + 2.6, 1.26, 1, None, pane(), '33302e')
            for s in (-.33, .33): box(TRIM, s*r, .25, z + .2, .42, .42, H - .55, 'tu')
            p = [bow(t) for t in (-1, -.7, -.35, 0, .35, .7, 1)]; prism(TRIM, p + [(r, .05), (-r, .05)], z, z + .24, TRIM, SHADE)
            for q, u in zip(p, p[1:]):
                bar(TRIM, (*q, z + 1.12), (*u, z + 1.12), .2, .16)
                for i in range(3): t = (i + .5)/3; box(TRIM, q[0] + (u[0] - q[0])*t, q[1] + (u[1] - q[1])*t, z + .24, .2, .16, .8, 'tu')
def inset(p, d):
    out = []; n = len(p)
    for i in range(n):
        a, b, c = (Vector(p[j % n]) for j in (i - 1, i, i + 1)); u, v = (b - a).normalized(), (c - b).normalized(); nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        out.append(tuple(b + (nu + nv)*(d/(1 + nu.dot(nv)))))
    return out
def roof(p, z, h=ROOF):
    q = inset(p, 1.45); ringed(TILE, q, p, z + h, z); lid(paint('77726b'), q, z + h)
    for a, b in zip(q, q[1:] + q[:1]): bar(TRIM, (*a, z + h), (*b, z + h), .3, .3)
def dome(x, y, z, r=2.):
    for i in range(8):
        with frame(x, y, tau*i/8):
            w = r*tan(pi/8); y_ = r
            with frame(0, -y_): arched(TRIM, -w, w, z, z + 3.4, -w*.62, w*.62, z + .7, z + 2.9, .12)
    lathe(TRIM, x, y, [(z + 3.4, r*1.1), (z + 3.4, r*1.28), (z + 3.75, r*1.28), (z + 3.75, r*1.05)], 16)
    lathe(paint('5a463d'), x, y, [(z + 3.75 + r*1.1*sin(t), r*1.05*cos(t)) for t in (0, .3, .6, .9, 1.15, 1.35)], 16); beam(TRIM, (x, y, z + 3.7 + r), (x, y, z + 5.4 + r), .12, 6)
def middle(row_, x0, x1, y, deep, floors, crown):
    """The higher part in the middle of a face: it stands a little forward and has a floor more."""
    top = BASE + floors*H; side(row_, x0, x1, floors, y)
    p = [(x0, y), (x1, y), (x1, deep), (x0, deep)]
    for a, b in zip(p[1:], p[2:] + p[:1]): m.face(WALL_, (*a, FOOT), (*b, FOOT), (*b, top), (*a, top))
    roof(p, top); c = (x0 + x1)/2
    if crown:
        with frame(c, y + .1):
            for i in (-1, 0, 1): arched(WALL_, i*2.4 - 1.2, i*2.4 + 1.2, top, top + ROOF + .6, i*2.4 - .65, i*2.4 + .65, top + .5, top + 2.8)
            for s in (-1, 1): fit(WALL_, [(s*3.6, 0, top), (s*3.6, 2.6, top), (s*3.6, 2.6, top + ROOF + .6), (s*3.6, 0, top + ROOF + .6)], (s, 0, 0))
            box(TRIM, 0, 1.3, top + ROOF + .6, 7.8, 3., .4)
        dome(c, y + 3.2, top + ROOF)
def house(p, rows, floors):
    """`rows`: the bays of every edge; None for a cut corner; (left, middle, right, half width, crown, depth) for a face with a higher middle."""
    for a, b, row_ in zip(p, p[1:] + p[:1], rows):
        if row_ is None: cut(a, b, floors); continue
        with edge(a, b):
            L = dist(a, b)/2
            if isinstance(row_, str): side(row_, -L, L, floors); continue
            left, mid_, right, w, crown, deep = row_; side(left, -L, -w, floors); side(right, w, L, floors); middle(mid_, -w, w, -.6, deep, floors + 1, crown)
    roof(p, BASE + floors*H)
def corner(own):
    a = '|ww|ll|cwc|ll|w|'
    house(own, ['|ww|cc|ww|', None, '|w|ll|w|', '|w|ll|w|', '|ll|ww|ll|wcw|ll|ww|ll|', '|w|ll|w|', '|ww|l|ww|', None, '|ww|cc|ww|', None, (a, '|cw|wcw|wc|', a[::-1], 12.2, True, 12.), None], 10)
def court(own):
    s = '|w|ll|ww|c|ww|ll|ww|c|ww|ll|w|'; i = '|w|ll|ww|ll|ww|ll|'
    house(own, [s, '|ww|ll|ww|', i, ('|l|ll|', '|www|', '|ll|l|', 4.8, False, 9.), i[::-1], '|ww|ll|ww|', s, ('|ll|www|cww|', '|cw|wcw|wc|', '|wwc|www|ll|', 12., True, 12.)], 10)
def tower(own):
    f = ('|lc|w|', '|w|cwwc|w|', '|w|cl|', 10., False, 9.); s = '|lc|www|cl|'
    house(own, [f, s, f, s], 15); z = BASE + 15*H + ROOF
    for x, y in ((-15.5, -8.6), (15.5, 8.6)): dome(x, y, z, 1.7)
