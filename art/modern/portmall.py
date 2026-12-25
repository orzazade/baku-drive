"""The mall on the avenue with a round front under one wide curved roof on Y-shaped columns, and behind it three rows of sand-coloured
homes that climb in steps to three towers. No shop names, no letters.
Heights and steps of the right row are read from one street photo (fitted to about two pixels); the back follows the architects' drawing, and the tower heights a published list."""
from base import *
import random
from seasons import offset, sweep
from absheron import smooth
sand, sand2, iron, cream, fin, gl = ('c0ae92', STONE), 'b9a78b', '3d434b', 'b8ad9d', '6a6058', ('56707a', '6b8890', '435a64', '7f9aa0', '384a54')
dark, G, FL, BODY = '262c32', 16.3, 3.33, 1.7
rnd = random.Random(11)
z_ = lambda i: G + FL*i
def panes(u, v, a, b, y, step=1.5, k=gl):
    n = max(1, round((v - u)/step)); quad(dark, u, v, a, b, y); w = (v - u)/n
    for i in range(n): quad(pane_(rnd.choice(k)), u + w*i + .05, u + w*(i + 1) - .05, a + .05, b - .05, y - .03)

def tray(u, v, z, out=BODY, solid=False, k=sand2):
    """A balcony: a plate with a stone front, or a plate with a glass rail."""
    if solid: box(k, (u + v)/2, -out/2, z - .5, v - u, out, 1.5, 't'); quad('8d8069', v, u, z, z + 1., -out + .16); flat('8d8069', u, v, -out, 0, z + .02); return
    box(k, (u + v)/2, -out/2, z - .5, v - u, out, .5); r = pane_('9db5b3'); quad(r, u, v, z, z + 1.05, -out + .04); quad(r, v, u, z, z + 1.05, -out + .09)

def bays(l, lo, hi, first=False):
    """One long side of a block in its own frame, from floor lo to floor hi, cut in: narrow windows, stone balconies, glass balconies round a dark post."""
    x = -l/2
    if first: x += 4.6
    parts = []
    while x < l/2 - .1:
        rest = l/2 - x
        for kind, w in (('w', 3.), ('s', 8.6), ('g', 9.8)):
            w = min(w, l/2 - x)
            if l/2 - x - w < 2.: w = l/2 - x
            if w > .1: parts.append((kind if w > 2 else 'p', x, x + w)); x += w
    for kind, u, v in parts:
        a, b = z_(lo), z_(hi)
        if kind == 'p': quad(sand, u, v, a, b); continue
        if kind == 'w':
            quad(sand, u, u + .9, a, b); quad(sand, u + 2., v, a, b)
            for i in range(lo, hi): hole(sand, u + .9, u + 2., z_(i), z_(i + 1), u + .92, u + 1.98, z_(i) + 1., z_(i) + 2.6, .25, '8d8069'); quad(pane_(rnd.choice(gl)), u + .92, u + 1.98, z_(i) + 1., z_(i) + 2.6, .25)
            continue
        m.face(sand, (u, 0, a), (u, 1.2, a), (u, 1.2, b), (u, 0, b)); m.face(sand, (v, 1.2, a), (v, 0, a), (v, 0, b), (v, 1.2, b)); flat('8d8069', u, v, 0, 1.2, a + .01)
        for i in range(lo, hi):
            z = z_(i); panes(u, v, z, z + FL - .5, 1.2, 1.9 if kind == 'g' else 2.5); quad(sand2, u, v, z + FL - .5, z + FL, 1.2)
            if i: tray(u + .1, v - .1, z, 1.7 if kind == 's' else 1.5, kind == 's'); flat('8d8069', u, v, 0, 1.2, z + .015); m.face('9a8c74', (u, 1.2, z - .5), (v, 1.2, z - .5), (v, 0, z - .5), (u, 0, z - .5)); quad(sand2, u, v, z - .5, z + .015, -.01)
        if kind == 'g' and v - u > 6: box(iron, (u + v)/2, -.95, a, .55, 1.9, b - a + .1, 'u')
        quad(sand, u, v, b - .35, b, 0)

def crown(x0, x1, y0, y1, z, h=6.4, d=2.6):
    """Two glass floors set back, under a dark plate that reaches out over the terrace."""
    for a, b in (((x0 + d, y0 + d), (x1 - d, y0 + d)), ((x1 - d, y0 + d), (x1 - d, y1)), ((x0 + d, y1), (x0 + d, y0 + d))):
        with edge(a, b): l = dist(a, b); panes(-l/2, l/2, z, z + h/2, 0, 1.6); panes(-l/2, l/2, z + h/2, z + h, 0, 1.6)
    c = (x0 + x1)/2; box(iron, c, (y0 + y1)/2 + .6, z + h, x1 - x0 - 2*d + 2.4, y1 - y0 - 1.2, .5)
    for s in (x0 + .5, x1 - .5):
        box(iron, s, (y0 + y1)/2 + .6, z + h - .1, .5, y1 - y0 - 1.2, .6)
        for i in range(5): y = y0 + 1.6 + (y1 - y0 - 2)*i/4; box(iron, (s + (x0 + d - 1 if s < c else x1 - d + 1))/2, y, z + h + .02, d - 1., .28, .35)
        for y in (y0 + .9, y1 - .5): box(iron, s, y, z, .45, .45, h, 'ut')
    for a, b in (((x0 + .2, y0 + .3), (x1 - .2, y0 + .3)),): both(pane_('9db5b3'), (*a, z), (*b, z), (*b, z + 1.05), (*a, z + 1.05))

def front(x0, x1, y, n):
    """The end that looks to the sea: balconies round both corners, a stone panel with a stepped edge, a dark frame."""
    w = x1 - x0; l = w - 2*BODY
    with frame((x0 + x1)/2, y + BODY):
        for i in range(n):
            z = z_(i); panes(-l/2, l/2, z, z + FL - .5, 0, 1.7); quad(sand2, -l/2, l/2, z + FL - .5, z + FL)
        for i in range(1, n + 1):
            band = i == n - 2; top = i == n; k = iron if band else sand2; h = .9 if band or top else .55
            box(k, 0, -BODY/2 + 2.3, z_(i) - h + (.9 if top else 0), w, BODY + 4.6, h)
            if not top:
                r = pane_('9db5b3'); a, b = z_(i), z_(i) + 1.05
                both(r, (-w/2 + .06, -BODY + .06, a), (w/2 - .06, -BODY + .06, a), (w/2 - .06, -BODY + .06, b), (-w/2 + .06, -BODY + .06, b)); both(r, (w/2 - .06, -BODY, a), (w/2 - .06, 4.6, a), (w/2 - .06, 4.6, b), (w/2 - .06, -BODY, b)); both(r, (-w/2 + .06, 4.6, a), (-w/2 + .06, -BODY, a), (-w/2 + .06, -BODY, b), (-w/2 + .06, 4.6, b))
        for s in (-1, 1):
            box(iron, s*(w/2 - .3), 4.6, G, .7, .8, z_(n - 2) - G - .8, 'ut')
            with frame(s*l/2, 2.3, s*pi/2):
                for i in range(n): panes(-2.3, 2.3, z_(i), z_(i) + FL - .5, 0, 1.6); quad(sand2, -2.3, 2.3, z_(i) + FL - .5, z_(i) + FL)
        if n > 4:                                                           # the stone panel
            u0, u1, t = -w*.13, w*.1, z_(n - 3) + 1.2; box(sand, (u0 + u1)/2, -BODY/2 - .1, G, u1 - u0, BODY + .3, t - G, 'u')
            for i in range(0, n - 3):
                box(sand, u0 - 1.3, -BODY/2 - .06, z_(i) + 1.1, 2.6, BODY + .2, FL*.52)
                with frame(0, -BODY - .25): box(iron, u0 + 2.6, -.02, z_(i) + 1.2, 1.5, .08, 1.7, 'b'); quad(pane_('33424b'), u0 + 1.95, u0 + 3.25, z_(i) + 1.3, z_(i) + 2.8, -.09)

def row_of_homes(x0, x1, y0, steps, tower):
    """steps: (where it ends, floors, glass crown or not)."""
    X0, X1 = x0 + BODY, x1 - BODY; a = y0; front(x0, x1, y0, steps[0][1]); before = 0
    for j, (b, n, top) in enumerate(steps + [tower]):
        last = j == len(steps); wall = n >= steps[-1][1] and not last and not top; y = a + (BODY if j == 0 else 0); lo = 0
        for s, x in ((1, X1), (-1, X0)):
            with frame(x, (y + b)/2, s*pi/2):
                l = b - y
                if wall or last:
                    if last: ledged(l, 1, n, 2); base_to = 1
                    else: base_to = n
                    quad(sand, -l/2, l/2, z_(0), z_(base_to)); k = int(l/3.2)
                    for q in row(l, k):
                        for i in range(1, base_to): quad(pane_('33424b'), q - .55, q + .55, z_(i) + 1, z_(i) + 2.5, -.03)
                elif s == 1: bays(l, 0, n, j == 0)
                else:
                    with turned(): bays(l, 0, n, j == 0)
        if j:                                                              # the wall above the lower block before it
            with frame((X0 + X1)/2, a):
                l = X1 - X0
                for i in range(before, n): panes(-l/2, l/2, z_(i), z_(i) + FL - .5, 0, 1.9) if not last else None; quad(sand2, -l/2, l/2, z_(i) + FL - .5, z_(i) + FL)
                if last: ledged(l, before, n, 2)
        lid('9a958a', [(X0, y), (X1, y), (X1, b), (X0, b)], z_(n))
        for u, v in (((X1, y), (X1, b)), ((X0, b), (X0, y))):
            with edge(u, v): box(sand2, 0, -.25, z_(n) - .1, dist(u, v), .5, 1.)
        if top: crown(x0 + .8, x1 - .8, a + (3.4 if j == 0 else -2.4), b, z_(n) + .02)
        before, a = n, b
    # the towers: a white back wall with small windows, balconies in the upper floors, and a folded plate for a roof
    b, n = tower[0], tower[1]; ya = steps[-1][0]
    with frame((X0 + X1)/2, b, pi):
        l = X1 - X0; h = n - 6; quad('cfc8ba', -l/2, l/2, z_(0), z_(h), 0)
        for i in range(1, h):
            for q in (-.34, -.2, .2, .34): quad(pane_('3d4c55'), l*q - .7, l*q + .7, z_(i) + 1, z_(i) + 2.3, -.03)
        ledged(l, h, n, 6); box('cfc8ba', 0, -.9, z_(h), 4.4, 1.8, FL*6 + 2.4, 'u')
    top = z_(n); q = [(X0 + 3, ya + 4), (X1 - 3, ya + 4), (X1 - 3, b - 3), (X0 + 3, b - 3)]
    for u, v in zip(q, q[1:] + q[:1]):
        with edge(u, v): panes(-dist(u, v)/2, dist(u, v)/2, top, top + 3.6, 0, 2.)
    mid, e0, e1, c = (x0 + x1)/2 - 2, ya + 1, b + 1.6, top + 3.4; L, R = x0 - .8, x1 + .8
    for (p, zp), (r, zr) in (((L, c + 3.8), (mid, c)), ((mid, c), (R, c + 5.))):
        t = .6; m.face('d6d3cb', (p, e0, zp + t), (r, e0, zr + t), (r, e1, zr + t), (p, e1, zp + t)); m.face('8c8a84', (p, e0, zp), (p, e1, zp), (r, e1, zr), (r, e0, zr))
        m.face(iron, (p, e0, zp), (r, e0, zr), (r, e0, zr + t), (p, e0, zp + t)); m.face(iron, (r, e1, zr), (p, e1, zp), (p, e1, zp + t), (r, e1, zr + t))
    m.face(iron, (L, e1, c + 3.8), (L, e0, c + 3.8), (L, e0, c + 4.4), (L, e1, c + 4.4)); m.face(iron, (R, e0, c + 5), (R, e1, c + 5), (R, e1, c + 5.6), (R, e0, c + 5.6))
    ya_, yb_ = e0 + 3.2, e1 - 4.8; m.face(dark, (X0 + 3, yb_, top + 3.6), (X0 + 3, ya_, top + 3.6), (X0 + 3, ya_, c + 3.4), (X0 + 3, yb_, c + 3.4)); m.face(dark, (X1 - 3, ya_, top + 3.6), (X1 - 3, yb_, top + 3.6), (X1 - 3, yb_, c + 4.4), (X1 - 3, ya_, c + 4.4))
    for y in (e0, e1):                                                     # the gable gaps under the plate
        f = lambda *p: m.face(dark, *(p if y == e0 else p[::-1])); yy = y + 3.2 if y == e0 else y - 4.8
        f((X0 + 3, yy, top + 3.6), (mid, yy, top + 3.6), (X0 + 3, yy, c + 3.4)); f((mid, yy, top + 3.6), (X1 - 3, yy, top + 3.6), (X1 - 3, yy, c + 4.4))

def ledged(l, lo, hi, posts):
    """Tower floors with a white-edged balcony all along."""
    for i in range(lo, hi):
        z = z_(i); panes(-l/2, l/2, z, z + FL - .5, 0, 2.6); quad(sand2, -l/2, l/2, z + FL - .5, z + FL)
        tray(-l/2 - .2, l/2 + .2, z + .02, 1.6)

@contextmanager
def turned():
    """Left and right swapped inside a frame, so both long sides start from the sea end."""
    n = len(m.faces); fr = m.frame; yield
    x, y, c, s = fr
    for f in m.faces[n:]:
        p = [m.verts[i] for i in f][::-1]
        for i, (a, b, z) in zip(f, p): u, v = -((a - x)*c + (b - y)*s), (b - y)*c - (a - x)*s; m.verts[i] = (x + c*u - s*v, y + s*u + c*v, z)

def cut(path, s0, s1):
    """The part of a line between two lengths along it."""
    out, s = [], 0
    for a, b in zip(path, path[1:]):
        l = dist(a, b); at_ = lambda t: (a[0] + (b[0] - a[0])*t/l, a[1] + (b[1] - a[1])*t/l)
        if s <= s0 < s + l: out.append(at_(s0 - s))
        if s0 < s < s1: out.append(a)
        if s < s1 <= s + l: out.append(at_(s1 - s)); return out
        s += l
    return out + [path[-1]]

def strip(path, z0, z1, step, k=gl, e=.05, back=dark, y=0.):
    for a, b in zip(path, path[1:]):
        l = dist(a, b); n = max(1, round(l/step))
        with edge(a, b):
            quad(back, -l/2, l/2, z0, z1, y)
            for i in range(n): quad(pane_(rnd.choice(k)), -l/2 + l*i/n + e, -l/2 + l*(i + 1)/n - e, z0 + .05, z1 - .05, y - .03)

def mall(nose):
    """The round front."""
    wall = offset(nose, -7., False); L = sum(dist(a, b) for a, b in zip(wall, wall[1:]))
    marks = {0: 0., 84: where(wall, -3.5), 98: where(wall, 10.5), 108: where(wall, 20.), 116: where(wall, 28.), 120.6: where(wall, 32.1), 134: where(wall, 45.2)}
    def g(s):
        """Places read from the photo, as a length along the wall."""
        k = sorted(marks); i = max(j for j in range(len(k) - 1) if k[j] <= s) if s < k[-1] else len(k) - 2; t = (s - k[i])/(k[i + 1] - k[i]); return marks[k[i]]*(1 - t) + marks[k[i + 1]]*t
    prof = [(-7., 13.4), (-3.4, 13.7), (-1.2, 14.4), (-.15, 15.4), (0, 15.9), (-.25, 16.5), (-1.4, 16.62)]; sweep(cream, nose, prof, False); back = [(-7., 16.3)]
    R = [(offset(nose, o, False), z) for o, z in prof + back]; m.face(cream, *[(*p[0], z) for p, z in R[::-1]]); m.face(cream, *[(*p[-1], z) for p, z in R])
    r, s = offset(nose, -1.6, False), offset(nose, -1.65, False); lid_ = pane_('a9c0bd')
    for i in range(len(r) - 1): m.face(lid_, (*r[i], 16.3), (*r[i + 1], 16.3), (*r[i + 1], 17.7), (*r[i], 17.7)); m.face(lid_, (*s[i + 1], 16.3), (*s[i], 16.3), (*s[i], 17.7), (*s[i + 1], 17.7))
    warm = ('b08a4e', 'c79c58', '8a6b3f', '6f5a3c')
    # left: pale panels and glass by turns; then the dark drum; the way in; the glass drum
    s = 0; kinds = ['g', 'p', 'g', 'w', 'p', 'g', 'p', 'w']
    for i, kd in enumerate(kinds):
        p = cut(wall, g(84*i/8), g(84*(i + 1)/8)); strip(p, .3, 4.6, 2.2, warm if kd != 'g' else gl)
        if kd == 'g': strip(p, 4.6, 13.5, 1.9)
        elif kd == 'p': skin('b9b4a9', p, 4.6, 13.5)
        else: skin('3a332b', p, 4.6, 13.5); slats('c8a36a', p, 4.8, 10.2, .9)
        for q in (p[0],): prism(sand2, [(q[0] - .35, q[1] - .35), (q[0] + .35, q[1] - .35), (q[0] + .35, q[1] + .35), (q[0] - .35, q[1] + .35)], FOOT, 13.6)
    p = cut(wall, g(84), g(120.6)); skin('17191d', p, 9.6, 13.5); skin('1f2125', cut(wall, g(84), g(98)), .3, 9.6); q = cut(wall, g(98), g(120.6)); strip(q, .3, 4.4, 2., warm); skin('1f2125', q, 4.4, 9.6)
    slats('0d0e10', q, 4.5, 9.5, .8); slats('b9bcbd', cut(wall, g(108), g(116)), 4.5, 9.5, .7, .32)
    p = cut(wall, g(120.6), g(134)); inn = offset([p[0], p[-1]], -6.5, False)
    for a, b, k in ((p[0], inn[0], '2a2c30'), (inn[1], p[-1], 'a39c8f')):
        with edge(a, b): l = dist(a, b); quad(k, -l/2, l/2, .3, 13.5)
    strip([inn[0], inn[1]], .3, 4.2, 2.2, warm); strip([inn[0], inn[1]], 4.2, 13.5, 1.9, ('7d7460', '5d5a50', '8f8468', '4b4c48')); lid(cream, [*p, inn[1], inn[0]], 13.45, True); lid('8a857b', [*p, inn[1], inn[0]], .32)
    p = cut(wall, g(134), L); strip(p, .3, 4.4, 1.7, ('a8895a', '6d7f80', '56707a')); strip(p, 4.4, 9.4, 1.7, ('b4cfcb', '9dbdb9', '8fb0ad')); strip(p, 9.4, 13.5, 1.7, ('94b3af', '80a2a0', 'a3c2be')); sweep('4c5a60', p, [(0, 4.2), (.1, 4.2), (.1, 4.6), (0, 4.6)], False)
    for a, b in zip(p, p[1:]):                                             # thin pink lights that run up and across the glass
        l = dist(a, b)
        with edge(a, b):
            for i in range(int(l*1.6)): x = rnd.uniform(-l/2 + .1, l/2 - .1); z = rnd.uniform(3.4, 10.5); h = rnd.uniform(1., 3.6); quad('d79bb8', x - .08, x + .08, z, min(13.3, z + h), -.1)
            for i in range(int(l*.7)): x = rnd.uniform(-l/2 + .1, l/2 - 1.9); z = rnd.uniform(5, 13.); quad('d79bb8', x, min(x + 1.8, l/2), z, z + .16, -.1)
    line = offset(nose, -3., False); LL = sum(dist(a, b) for a, b in zip(line, line[1:]))
    for s in (32.9, 45.7):                                                 # the Y-shaped columns
        i = where(line, s); q = cut(line, i, i + 1); a, b = q[0], q[-1]; d = (b[0] - a[0], b[1] - a[1]); l = hypot(*d); d = (d[0]/l, d[1]/l)
        rod(cream, (*a, FOOT), (*a, 8.8), .62, 14)
        for t in (-1, 1): rod(cream, (a[0], a[1], 8.2), (a[0] + d[0]*3.3*t, a[1] + d[1]*3.3*t, 14.2), .46, 12)
    for s in (12, 28, 44, 60, 76):
        a = cut(line, LL*s/166.4, LL)[0]; rod(cream, (*a, FOOT), (*a, 14.1), .4, 10)
    return wall

def where(path, x):
    """How far along the line it passes this x."""
    s = 0
    for a, b in zip(path, path[1:]):
        if a[0] <= x < b[0]: return s + dist(a, b)*(x - a[0])/(b[0] - a[0])
        s += dist(a, b)

def skin(k, path, z0, z1, y=0.):
    for a, b in zip(path, path[1:]): m.face(k, (*a, z0), (*b, z0), (*b, z1), (*a, z1))

def slats(k, path, z0, z1, step, w=.16):
    L = sum(dist(a, b) for a, b in zip(path, path[1:])); n = int(L/step)
    for i in range(n):
        q = cut(path, L*(i + .3)/n, L*(i + .7)/n); a, b = q[0], q[-1]
        with edge(a, b): box(k, 0, -.12, z0, w, .24, z1 - z0, 'b')

def shops(l, seed, door=False):
    """The three straight sides of the mall: shop windows between stone posts, brown fins above."""
    r = random.Random(seed); n = round(l/8.2); w = l/n; quad('57504a', -l/2, l/2, 9.9, G + .5, .25); quad('57504a', -l/2, l/2, 9.6, 9.9, 0); m.face('57504a', (-l/2, 0, 9.9), (l/2, 0, 9.9), (l/2, .25, 9.9), (-l/2, .25, 9.9)); quad('7d7469', -l/2, l/2, .0, .3, 0)
    for i in range(n):
        x = -l/2 + w*(i + .5); box(sand2, x - w/2 + .45, -.1, FOOT, .9, .5, 9.6 - FOOT, 'u')
        a, b = x - w/2 + .9, x + w/2; k = r.choice(('g', 'g', 'w', 'b')); panes(a, b, .3, 4.4, .25, 2.4, ('b08a4e', '6f5a3c', '4b5a62', '8a6b3f')); quad('3b3f44', a, b, 4.4, 5.1, .15)
        if k == 'g': panes(a, b, 5.1, 9.6, .25, 2.4)
        else: quad('b7bcc0' if k == 'w' else '1f2226', a, b, 5.1, 9.6, .2)
    x = -l/2 + .4
    while x < l/2 - .5: box(fin, x, .0, 9.9, r.choice((.3, .45, .8)), .5, G + .5 - 9.9, 'b'); x += r.choice((1.1, 1.5, 2.1, 2.6))
    m.face(fin, (-l/2, -.25, G + .5), (l/2, -.25, G + .5), (l/2, .4, G + .5), (-l/2, .4, G + .5)); both(pane_('a9c0bd'), (-l/2, .3, G + .5), (l/2, .3, G + .5), (l/2, .3, G + 1.5), (-l/2, .3, G + 1.5))
    if door:
        box(cream, 0, -1.2, FOOT, 20, 2.4, 12.5 - FOOT, 'u'); quad(dark, -7, 7, .3, 10.5, -2.43); n = 7
        for i in range(n): quad(pane_('c79c58' if i % 2 else 'b08a4e'), -7 + 2*i + .06, -5 + 2*i - .06, .4, 10.4, -2.46)
        box(iron, 0, -4., 10.6, 16, 3.4, .4)

def garden(x0, x1, y0, y1, seed):
    """The green yard between two rows, up on the roof of the mall."""
    r = random.Random(seed); c = (x0 + x1)/2; flat('a59c8a', x0, x1, y0, y1, G + .06); n = int((y1 - y0)/15)
    for i in range(n):
        y = y0 + (y1 - y0)*(i + .5)/n; x = c + (3.4 if i % 2 else -3.4); q = [(x + 5.6*cos(t*pi/6), y + 6.2*sin(t*pi/6)) for t in range(12)]; prism('4f5f37', q, G + .06, G + .5, '5c7040')
        for t in range(3): a = r.uniform(0, 6.28); X_, Y_ = x + 3*cos(a + 2.1*t), y + 3.4*sin(a + 2.1*t); lathe('3c5230', X_, Y_, [(G + .4, .25), (G + 1.9, .3), (G + 2.6, 2.), (G + 4., 2.3), (G + 5.6, 1.4), (G + 6.4, .3)], 7)

def build(ring):
    r = ring if winding(ring) > 0 else ring[::-1]; i = min(range(len(r)), key=lambda j: dist(r[j], (-71.8, -22.1))); o = r[i:] + r[:i]; nose = smooth([(-71.9, -12), (-71.4, -23), *o[1:12], (59.4, -73.4), (68.6, -69.4), (72.2, -63.), (71.9, -52)], 2)
    E, B, W = o[13][0] - .3, 124.5, -71.9; wall = mall(nose); a, z = wall[0], wall[-1]
    prism('7d7469', wall + [(E, z[1] + .1), (E, B), (W, B), (W, a[1] + .1)], FOOT, .3, None, '77746d'); lid('8f8a80', offset(nose, -1.2, False) + [(E, B), (W, B)], G)
    for p, q, s in ((((E, nose[-1][1] + .6)), (E, B), 1), ((E, B), (W, B), 2), ((W, B), (W, nose[0][1] + .4), 3)):
        with edge(p, q): shops(dist(p, q), s, s == 2)
    m.face(fin, (*z, .3), (E, nose[-1][1] + .6, .3), (E, nose[-1][1] + .6, 13.4), (*z, 13.4)); m.face(fin, (W, nose[0][1] + .4, .3), (*a, .3), (*a, 13.4), (W, nose[0][1] + .4, 13.4))
    row_of_homes(37., 71.4, -46.1, [(-36, 10, 0), (-16, 10, 1), (4, 12, 1), (24, 14, 1), (42, 16, 1), (50, 18, 0), (70, 23, 0)], (102, 33, 0))
    row_of_homes(-18.4, 13.2, -33.8, [(-21, 7, 0), (1, 7, 1), (22, 9, 1), (43, 11, 1), (62, 13, 1), (80, 20, 0)], (112, 28, 0))
    row_of_homes(-71.8, -45.5, -22.1, [(-10, 4, 0), (12, 5, 1), (33, 7, 1), (54, 9, 1), (62, 11, 0), (76, 18, 0)], (107, 28, 0))
    for x, y in ((16, -62), (22, -58), (27, -61), (33, -59), (46, -56), (52, -58), (57, -55), (62, -57), (-8, -52), (-14, -50)): lathe('3f4a30', x, y, [(G, .3), (G + .8, 1.4), (G + 2.2, 2.5), (G + 3.8, 1.9), (G + 4.8, .4)], 7)
    garden(13.6, 36.6, -30, 82, 1); garden(-45, -18.8, -20, 82, 2)
    for x0, x1, k in ((-12, 12, '8a7a60'), (18, 40, '7d8f96'), (44, 68, '7d8f96'), (-40, -18, '6f5a78')):        # terraces on the roof at the back
        y = 114 if x0 == -12 else 106; box('a59c8a', (x0 + x1)/2, (y + 121)/2, G, x1 - x0, 121 - y, .5); flat(k, x0 + .8, x1 - .8, y + .8, 120.2, G + .52)
