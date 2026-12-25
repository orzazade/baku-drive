"""Painting glazed tiles in numpy: vines, leaves, flowers, stars, bands and letters, with the relief of the glaze. Used by a building's textures.py.

    c = Tile(1.6, .5, 640, '232a7c', wrap=True)      metres wide and high, dots per metre, ground colour; wrap: the pattern repeats sideways
    c.scrolls(...); c.line(...); c.flower(...)       later strokes lie on top; y goes up
    c.rgb (0..1, sRGB), c.h (height of the glaze)"""
import numpy as np
from math import sin, cos, pi, tau, hypot


def hexa(h): return np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)])


class Tile:
    def __init__(s, w, h, dots, ground='232a7c', wrap=False, seed=1):
        s.w, s.high, s.k = w, h, dots; s.nx, s.ny = round(w*dots), round(h*dots); s.wrap = wrap; s.r = np.random.default_rng(seed)
        s.x = (np.arange(s.nx) + .5)/dots; s.y = h - (np.arange(s.ny) + .5)/dots; s.rgb = np.ones((s.ny, s.nx, 3))*hexa(ground); s.h = np.zeros((s.ny, s.nx))

    def _lay(s, x0, x1, y0, y1, dist, col, high=.6, rim=None):
        """Colour where dist(x, y) < 0, with a soft edge one dot wide."""
        for off in ((0,) if not s.wrap else (-s.w, 0, s.w)):
            i0, i1 = np.searchsorted(s.x, [x0 + off - 2/s.k, x1 + off + 2/s.k]); j0, j1 = np.searchsorted(-s.y, [-(y1 + 2/s.k), -(y0 - 2/s.k)])
            if i0 >= i1 or j0 >= j1: continue
            X, Y = np.meshgrid(s.x[i0:i1] - off, s.y[j0:j1]); d = dist(X, Y); a = np.clip(.5 - d*s.k, 0, 1)[..., None]; c = hexa(col) if isinstance(col, str) else col
            q = s.rgb[j0:j1, i0:i1]; q[:] = q*(1 - a) + c*a; g = s.h[j0:j1, i0:i1]; top = high*np.clip(-d*s.k/2.5, 0, 1); g[:] = np.where(a[..., 0] > .5, top, g)

    def line(s, p, width, col, high=.7):
        """width: one number, or one for each point."""
        p = np.asarray(p, float); w = np.broadcast_to(np.asarray(width, float), (len(p),))/2; m = w.max()
        for a, b, r0, r1 in zip(p[:-1], p[1:], w[:-1], w[1:]):
            v = b - a; vv = max(v@v, 1e-12)
            def d(X, Y): t = np.clip(((X - a[0])*v[0] + (Y - a[1])*v[1])/vv, 0, 1); return np.hypot(X - a[0] - t*v[0], Y - a[1] - t*v[1]) - (r0 + (r1 - r0)*t)
            s._lay(min(a[0], b[0]) - m, max(a[0], b[0]) + m, min(a[1], b[1]) - m, max(a[1], b[1]) + m, d, col, high)

    def shape(s, p, col, high=.5, rim=None, rim_w=.006):
        """A filled outline."""
        p = np.asarray(p, float); q = np.roll(p, -1, 0)
        def d(X, Y):
            best = np.full(X.shape, 9.); ins = np.zeros(X.shape, bool)
            for a, b in zip(p, q):
                v = b - a; t = np.clip(((X - a[0])*v[0] + (Y - a[1])*v[1])/max(v@v, 1e-12), 0, 1); best = np.minimum(best, np.hypot(X - a[0] - t*v[0], Y - a[1] - t*v[1])); hit = (a[1] > Y) != (b[1] > Y)
                if a[1] != b[1]: ins ^= hit & (X < (b[0] - a[0])*(Y - a[1])/(b[1] - a[1]) + a[0])
            return np.where(ins, -best, best)
        s._lay(p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), d, col, high)
        if rim: s.line(np.vstack([p, p[:1]]), rim_w, rim)

    def disc(s, c, r, col, high=.5): s._lay(c[0] - r, c[0] + r, c[1] - r, c[1] + r, lambda X, Y: np.hypot(X - c[0], Y - c[1]) - r, col, high)
    def ring(s, c, r, w, col, high=.7): s._lay(c[0] - r - w, c[0] + r + w, c[1] - r - w, c[1] + r + w, lambda X, Y: np.abs(np.hypot(X - c[0], Y - c[1]) - r) - w/2, col, high)

    def flower(s, c, r, petals=6, col='e2e0d4', eye='b4532f', turn=0., pointed=False):
        def d(X, Y):
            x, y = X - c[0], Y - c[1]; q = np.hypot(x, y); w = np.arctan2(y, x) - turn; b = np.abs(np.cos(w*petals/2)); return q - r*((.42 + .58*b**(1.6 if pointed else .55)))
        s._lay(c[0] - r, c[0] + r, c[1] - r, c[1] + r, d, col, .9); s.disc(c, r*.30, eye, .5)

    def star(s, c, r, n, col, turn=pi/2, inner=.42, high=.8, split=None):
        p = [(c[0] + r*(1 if i % 2 == 0 else inner)*cos(turn + i*pi/n), c[1] + r*(1 if i % 2 == 0 else inner)*sin(turn + i*pi/n)) for i in range(2*n)]; s.shape(p, col, high)
        if split:
            for i in range(0, 2*n, 2): s.shape([c, p[i], p[i + 1]], split, high)

    def leaf(s, a, b, wide, col, vein=None, curl=0.):
        """A pointed leaf from a to b."""
        a, b = np.asarray(a, float), np.asarray(b, float); v = b - a; n = np.array([-v[1], v[0]]); t = np.linspace(0, 1, 9)[:, None]; m = a + v*t + n*curl*(t*(1 - t))*4; w = wide*np.sin(pi*t**.8)**.9; u = n/max(np.linalg.norm(n), 1e-9)
        s.shape(np.vstack([m + u*w/2, (m - u*w/2)[::-1]]), col, .7)
        if vein: s.line(m[1:-1], wide*.14, vein, .9)

    def spiral(s, c, r, a0, turns, hand, width, col, end=.18):
        t = np.linspace(0, 1, 26); w = a0 + hand*tau*turns*t; q = r*(1 - (1 - end)*t**.85); p = np.stack([c[0] + q*np.cos(w), c[1] + q*np.sin(w)], 1); s.line(p, np.linspace(width, width*.6, 26), col); return p

    def scrolls(s, inside, r=(.09, .15), width=.010, col='5fb9bd', leafs=('5fb9bd', '3d8f5c'), flowers=('e2e0d4', 'c98a45'), eyes=('b4532f', '2a2f80'), gap=.93, tries=6000, seed=0, second=None, buds=True):
        """Fills an area with rolled up vines, a flower in each eye, leaves in the gaps. inside(x, y) -> bool."""
        g = np.random.default_rng(seed); C = []
        for size in np.linspace(r[1], r[0], 5):
            for _ in range(tries//5):
                c = g.random(2)*[s.w, s.high]
                if not inside(*c) or not all(inside(c[0] + size*.8*cos(w), c[1] + size*.8*sin(w)) for w in np.linspace(0, tau, 7)): continue
                if all(min(hypot(c[0] - o[0] + e, c[1] - o[1]) for e in ((0,) if not s.wrap else (-s.w, 0, s.w))) > (size + o[2])*gap for o in C): C.append((*c, size))
        for i, (x, y, q) in enumerate(C):
            hand = 1 if i % 2 else -1; c2 = second if second and i % 3 == 0 else col; a = g.random()*tau
            near = sorted(range(len(C)), key=lambda j: hypot(C[j][0] - x, C[j][1] - y))[1:2 + (i % 2)]
            for m_, j in enumerate(near):                        # a stem swings out of the vine and round the neighbour
                u, v, p = C[j]; d = np.array([u - x, v - y]); l = max(hypot(*d), 1e-6)
                if l > (q + p)*1.5: continue
                e = np.arctan2(d[1], d[0]); w = e + hand*(1.25 + .3*m_); A = np.array([x + q*.93*cos(w), y + q*.93*sin(w)]); T = -hand*np.array([-sin(w), cos(w)]); f = e + pi + hand*(.9 - .5*m_); B = np.array([u + p*.96*cos(f), v + p*.96*sin(f)]); k_ = np.linspace(0, 1, 12)[:, None]; M = A + T*l*.42; s.line((1 - k_)**2*A + 2*k_*(1 - k_)*M + k_**2*B, width*.9, c2); a = w if m_ == 0 else a
            s.spiral((x, y), q*.96, a, 1.15, hand, width, c2, .34)
            for k in range(3):
                w = a + hand*(1.1 + k*1.75); p = np.array([x + q*.88*cos(w), y + q*.88*sin(w)]); o = w + hand*(.9 if k % 2 else 2.1); l = q*.52; s.leaf(p, p + l*np.array([cos(o), sin(o)]), q*.22, leafs[(i + k) % len(leafs)], None, .25*hand)
            f = (i*7 + 3) % len(flowers); s.flower((x, y), q*.40, 6 if i % 2 else 5, flowers[f], eyes[f % len(eyes)], a)
            if buds:
                for k in range(2): w = a + 2.4 + 2.7*k; s.flower((x + q*.62*cos(w), y + q*.62*sin(w)), q*.17, 5, flowers[(f + 1) % len(flowers)], eyes[(f + 1) % len(eyes)], w)
        return C

    def border(s, w, col, sides='lrtb'):
        for k, (a, b, c, d) in dict(l=(0, w, 0, s.high), r=(s.w - w, s.w, 0, s.high), b=(0, s.w, 0, w), t=(0, s.w, s.high - w, s.high)).items():
            if k in sides: s._lay(a - 1, b, c - (k != 't'), d + (k != 'b'), lambda X, Y: np.maximum(np.maximum(a - X, X - b), np.maximum(c - Y, Y - d)), col, .6)

    def write(s, text, x0, y0, high, col, width=None, gap=.30):
        """Plain capitals drawn with one stroke width, for name plates; x0 is the middle."""
        n = sum((GLYPH[c][0] if c in GLYPH else 2.4) + 6*gap*.75 for c in text) - 6*gap*.75; high = min(high, 6*.74*s.w/n); w = width or high*.15; u = high/6; x = x0 - n*u/2
        for c in text:
            if c in GLYPH:
                for st in GLYPH[c][1]: s.line([(x + a*u, y0 + b*u) for a, b in st], w, col, 1.)
            x += ((GLYPH[c][0] if c in GLYPH else 2.4) + 6*gap*.75)*u

    def mirrored(s):
        """The right half is the left half turned over."""
        k = s.nx//2; s.rgb[:, s.nx - k:] = s.rgb[:, :k][:, ::-1]; s.h[:, s.nx - k:] = s.h[:, :k][:, ::-1]; return s

    def crackle(s, size=.14, seed=5, dark=.10):
        """The tiles are cut along the drawing and set by hand: every piece a little lighter or darker, a fine joint between them."""
        g = np.random.default_rng(seed); X, Y = np.meshgrid(s.x, s.y); n = max(2, round(s.w/size)); m = max(1, round(s.high/size)); u, v = X/s.w*n, Y/s.high*m; i, j = np.floor(u).astype(int) % n, np.floor(v).astype(int) % m; t = 1 + (g.random((m, n)) - .5)*dark*2
        s.rgb = s.rgb*t[j, i][..., None]; e = np.minimum(np.minimum(u % 1, 1 - u % 1)*s.w/n, np.minimum(v % 1, 1 - v % 1)*s.high/m); f = np.clip(1 - e*s.k/1.1, 0, 1); s.rgb *= (1 - .30*f)[..., None]; s.h -= .4*f; return s


def _arc(cx, cy, rx, ry, a, b, n=8): return [(cx + rx*cos(a + (b - a)*i/n), cy + ry*sin(a + (b - a)*i/n)) for i in range(n + 1)]
_C = _arc(2, 3, 2, 3, pi*.27, pi*1.73, 12); _E = _arc(2, 3, 2, 3, pi*.80, -pi*.80, 12) + [(.2, 3.4), (4, 3.4)]
GLYPH = {'A': (4, [[(0, 0), (2, 6), (4, 0)], [(.7, 2), (3.3, 2)]]), 'B': (3.6, [[(0, 0), (0, 6), (2, 6), (3.2, 5.4), (3.2, 3.8), (2, 3.2), (0, 3.2)], [(2, 3.2), (3.6, 2.5), (3.6, .8), (2.2, 0), (0, 0)]]), 'C': (3.8, [_C]), 'D': (3.8, [[(0, 0), (0, 6), (2, 6), (3.8, 4.4), (3.8, 1.6), (2, 0), (0, 0)]]),
         'E': (3.2, [[(3.2, 0), (0, 0), (0, 6), (3.2, 6)], [(0, 3.1), (2.7, 3.1)]]), 'Ə': (4, [_E]), 'F': (3.2, [[(0, 0), (0, 6), (3.2, 6)], [(0, 3.1), (2.6, 3.1)]]), 'İ': (.4, [[(.2, 0), (.2, 5)], [(.2, 6.6), (.2, 6.7)]]), 'I': (.4, [[(.2, 0), (.2, 6)]]), 'L': (3, [[(0, 6), (0, 0), (3, 0)]]),
         'M': (4.6, [[(0, 0), (0, 6), (2.3, 1.6), (4.6, 6), (4.6, 0)]]), 'N': (3.8, [[(0, 0), (0, 6), (3.8, 0), (3.8, 6)]]), 'O': (4, [_arc(2, 3, 2, 3, 0, tau, 16)]), 'Q': (4, [_arc(2, 3, 2, 3, 0, tau, 16), [(2.4, 1.5), (4.1, -.4)]]), 'R': (3.6, [[(0, 0), (0, 6), (2.2, 6), (3.5, 5.2), (3.5, 3.6), (2.2, 2.9), (0, 2.9)], [(1.8, 2.9), (3.6, 0)]]),
         'S': (3.4, [_arc(1.7, 4.4, 1.6, 1.6, pi*.2, pi*1.45, 8) + _arc(1.7, 1.5, 1.7, 1.5, pi*.45, -pi*.85, 8)]), 'T': (3.8, [[(0, 6), (3.8, 6)], [(1.9, 6), (1.9, 0)]]), 'U': (3.8, [[(0, 6), (0, 1.8)] + _arc(1.9, 1.8, 1.9, 1.8, pi, tau, 8) + [(3.8, 6)]]), 'Ü': (3.8, [[(0, 6), (0, 1.8)] + _arc(1.9, 1.8, 1.9, 1.8, pi, tau, 8) + [(3.8, 6)], [(1.1, 7.2), (1.1, 7.3)], [(2.7, 7.2), (2.7, 7.3)]]),
         'V': (4, [[(0, 6), (2, 0), (4, 6)]]), 'Z': (3.6, [[(0, 6), (3.6, 6), (0, 0), (3.6, 0)]]), 'K': (3.6, [[(0, 0), (0, 6)], [(3.4, 6), (0, 2.6)], [(1.2, 3.8), (3.6, 0)]]), 'P': (3.4, [[(0, 0), (0, 6), (2.2, 6), (3.4, 5.1), (3.4, 3.6), (2.2, 2.8), (0, 2.8)]]), 'Y': (4, [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]]), 'H': (3.8, [[(0, 0), (0, 6)], [(3.8, 0), (3.8, 6)], [(0, 3), (3.8, 3)]])}
