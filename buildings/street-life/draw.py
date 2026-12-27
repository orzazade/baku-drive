"""A canvas in numpy: flat shapes and words with soft edges, for signs, posters and goods. Colours as sRGB 0..1, x to the right, y up, in pixels."""
import bpy
import numpy as np
from pictures import band

hexa = lambda h: np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)])
_words = {}


def word(text, bold=False):
    """Triangles of a line of text in Blender's own typeface, height of a capital = 1, from x = 0. Same on every machine."""
    k = (text, bold)
    if k not in _words:
        c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.resolution_u = 4; c.offset = .012 if bold else 0.; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); V = np.array([v.co[:2] for v in me.vertices]).reshape(-1, 2); F = np.array([t.vertices[:] for t in me.loop_triangles], int).reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        _words[k] = (V, F)
    V, F = _words[k]; return V, F


def cap():
    V, _ = word('H'); return V[:, 1].max()


class Canvas:
    def __init__(s, w, h, colour='ffffff', rough=.5, metal=0.):
        s.w, s.h = w, h; s.c = np.tile(hexa(colour), (h, w, 1)); s.z = np.zeros((h, w)); s.r = np.full((h, w), rough); s.m = np.full((h, w), metal)

    def put(s, mask, x0, y0, colour=None, rough=None, height=None, metal=None):
        h, w = mask.shape; a, b, c, d = max(x0, 0), max(y0, 0), min(x0 + w, s.w), min(y0 + h, s.h)
        if c <= a or d <= b: return
        q = mask[b - y0:d - y0, a - x0:c - x0]; t = (slice(b, d), slice(a, c))
        if colour is not None: k = hexa(colour) if isinstance(colour, str) else np.asarray(colour)[b - y0:d - y0, a - x0:c - x0] if np.ndim(colour) == 3 else np.asarray(colour); s.c[t] = s.c[t]*(1 - q[..., None]) + k*q[..., None]
        for f, v in ((s.r, rough), (s.z, height), (s.m, metal)):
            if v is not None: f[t] = f[t]*(1 - q) + v*q

    def field(s, x0, y0, x1, y1):
        """Pixel middles in a window, 3 x 3 looks each."""
        a, b, c, d = int(np.floor(x0)) - 1, int(np.floor(y0)) - 1, int(np.ceil(x1)) + 1, int(np.ceil(y1)) + 1; o = (np.arange(3) + .5)/3
        return a, b, (np.arange(a, c)[:, None] + o).ravel(), (np.arange(b, d)[:, None] + o).ravel()

    def soft(s, m): h, w = m.shape; return m.reshape(h//3, 3, w//3, 3).mean((1, 3))

    def rect(s, x0, y0, x1, y1, colour=None, r=0., **k):
        a, b, X, Y = s.field(x0, y0, x1, y1); X, Y = np.meshgrid(X, Y); dx, dy = np.maximum(np.maximum(x0 + r - X, X - x1 + r), 0), np.maximum(np.maximum(y0 + r - Y, Y - y1 + r), 0)
        s.put(s.soft(((dx*dx + dy*dy <= r*r) if r else (dx + dy <= 0)).astype(float)), a, b, colour, **k)

    def ball(s, x, y, rx, colour=None, ry=None, **k):
        ry = ry or rx; a, b, X, Y = s.field(x - rx, y - ry, x + rx, y + ry); X, Y = np.meshgrid((X - x)/rx, (Y - y)/ry); s.put(s.soft((X*X + Y*Y <= 1).astype(float)), a, b, colour, **k)

    def poly(s, P, colour=None, **k):
        """Any outline, even one that folds."""
        P = np.asarray(P, float); a, b, X, Y = s.field(*P.min(0), *P.max(0)); inn = np.zeros((len(Y), len(X)), bool)
        for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
            if y0 == y1: continue
            on = (Y >= min(y0, y1)) & (Y < max(y0, y1)); inn[on] ^= X[None] > (x0 + (Y[on] - y0)*(x1 - x0)/(y1 - y0))[:, None]
        s.put(s.soft(inn.astype(float)), a, b, colour, **k)

    def line(s, P, w, colour=None, **k):
        for p, q in zip(P[:-1], P[1:]):
            p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]])/max(np.hypot(*d), 1e-9)*w/2; s.poly([p - n, q - n, q + n, p + n], colour, **k)
        for p in P: s.ball(p[0], p[1], w/2, colour, **k)

    def text(s, t, x, y, high, colour='ffffff', bold=False, align=0., wide=None, **k):
        """A line of text whose capitals are `high` tall, foot at y; align 0 left, .5 middle, 1 right. wide: squeezed to fit."""
        V, F = word(t, bold); V = V*high/cap(); L = V[:, 0].max()
        if wide and L > wide: V = V*[wide/L, 1]; L = wide
        V = V + [x - L*align, y]; a, b, X, Y = s.field(*V.min(0), *V.max(0)); inn = np.zeros((len(Y), len(X)), bool)
        for f in F:
            p = V[f]; i0, i1 = np.searchsorted(X, [p[:, 0].min(), p[:, 0].max()]); j0, j1 = np.searchsorted(Y, [p[:, 1].min(), p[:, 1].max()]); gx, gy = X[i0:i1][None], Y[j0:j1][:, None]
            e = [(q[0] - o[0])*(gy - o[1]) - (q[1] - o[1])*(gx - o[0]) for o, q in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))]; inn[j0:j1, i0:i1] |= ((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0))
        s.put(s.soft(inn.astype(float)), a, b, colour, **k); return L

    def paste(s, c, x, y):
        t = (slice(y, y + c.h), slice(x, x + c.w)); s.c[t], s.z[t], s.r[t], s.m[t] = c.c, c.z, c.r, c.m

    def dust(s, seed, much=.12, colour='b9ab93'):
        """Sun-bleached dust in soft clouds."""
        n = max(s.w, s.h); a = np.clip(.5 + .35*band(n, 1, 9, seed) + .15*band(n, 20, 120, seed + 1), 0, 1)[:s.h, :s.w, None]*much; s.c = s.c*(1 - a) + hexa(colour)*a; s.r = np.clip(s.r + a[..., 0]*1.2, 0, 1)
