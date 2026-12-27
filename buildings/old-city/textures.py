"""Makes textures/: window panes (rooms, 8 lit shops) and eight carpets, all computed. blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures, darkpanes
from pictures import enc, band, normal, orm
out = os.path.join(here, 'textures'); lin = lambda h: np.array([(lambda c: c/12.92 if c <= .04045 else ((c + .055)/1.055)**2.4)(int(h[i:i + 2], 16)/255) for i in (0, 2, 4)])
darkpanes.make(out, seed=211, shops=range(24, 32), cloths=lambda k: (0, 2, 4, 2, 1, 0, 2, 4)[k % 8])

RED, BLUE, CREAM, GOLD, BLACK, GREEN, ROSE = [lin(c) for c in ('8e1f22', '1e2f52', 'd8c8a4', 'b98a3a', '1c1716', '3f5a45', 'b4574a')]
def carpet(k, w=256, h=512, n=64):
    """One carpet, drawn on knots: n across. Mirrored left and right, up and down, as a loom makes them."""
    r = np.random.default_rng(900 + k); W, H = n, 2*n; g = np.zeros((H, W, 3)); field, edge, light, spot = [(RED, BLUE, CREAM, GOLD), (BLUE, RED, CREAM, ROSE), (RED, BLACK, CREAM, GREEN), (CREAM, RED, BLUE, GOLD), (ROSE, BLUE, CREAM, BLACK), (RED, GREEN, GOLD, CREAM), (BLACK, RED, CREAM, GOLD), (RED, BLUE, GOLD, CREAM)][k]
    y, x = np.mgrid[:H, :W]; a, b = np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y); e = np.minimum(a, b); g[:] = field
    q = (e >= 2) & (e < 11); g[q] = edge; g[e < 2] = BLACK; g[(e == 2) | (e == 10) | (e == 13)] = light                                                # borders
    t = np.where(b < a, x, y) % 8; d = np.abs(t - 3.5) + np.abs(np.clip(e, 3, 9) - 6); g[q & (d < 3.2)] = light; g[q & (d < 1.8)] = spot
    inner = e > 13; cx, cy = W/2 - .5, H/2 - .5; u, v = np.abs(x - cx), np.abs(y - cy)
    for c in ((0,), (-34, 0, 34), (-26, 26), (0,), (-36, -12, 12, 36), (-30, 0, 30), (-24, 24), (0,))[k]:
        s = (26 if len((0,)) == len(np.atleast_1d(c)) and k in (0, 3, 7) else 13 if k in (4,) else 15); vv = np.abs(y - cy - c); m = u*1.0 + vv*(.62 if s == 26 else .9); st = np.floor(m/2)*2
        g[inner & (st < s)] = edge; g[inner & (st < s - 3)] = light; g[inner & (st < s - 5)] = spot if k % 2 else field*.8; g[inner & (st < s*.45)] = edge; g[inner & (st < s*.25)] = light
    lat = (np.abs(((x + y) % 12) - 6) + np.abs(((x - y) % 12) - 6)) < 3; free = inner & (np.abs(g - field).sum(2) < 1e-6); g[free & lat] = light*.8; g[free & (((x*7 + y*13) % 29) == 0)] = spot
    for _ in range(26):
        i, j = r.integers(15, H//2), r.integers(15, W//2)
        for ii in (i, H - 1 - i):
            for jj in (j, W - 1 - j): g[ii - 1:ii + 2, jj] = spot; g[ii, jj - 1:jj + 2] = spot
    g = g*(1 + .10*(r.random((H, 1, 1)) - .5) + .12*(r.random((H, W, 1)) - .5)); g = g.repeat(h//H, 0).repeat(w//W, 1); fr = int(h*.018); f = np.where((np.arange(w)//2 % 2)[None, :, None] > 0, CREAM*.9, CREAM*.35)
    g[:fr] = f; g[-fr:] = f; return g*(.92 + .08*np.sin(np.arange(h)*np.pi/2))[:, None, None]
A = np.concatenate([np.concatenate([carpet(k + 4*j) for k in range(4)], 1) for j in (1, 0)], 0); pictures.save(out, 'carpet_color', enc(A), 88)
w = np.indices(A.shape[:2]).sum(0) % 4; pictures.save(out, 'carpet_normal', normal(.5*np.sin(np.indices(A.shape[:2])[0]*np.pi/2) + .2*w, .12), 80); pictures.save(out, 'carpet_orm', orm(np.ones(A.shape[:2]), np.full(A.shape[:2], .95))[::2, ::2], 80)

def souvenirs():
    """The eight lit windows of the lanes: rugs on the back wall, shelves with copper jugs, plates, sheepskin hats and folded cloth, warm bulbs. Drawn by hand for a look from one metre."""
    import bpy
    I = bpy.data.images.load(os.path.join(out, 'pane_color.jpg')); w, h = I.size; x = np.empty(w*h*4, np.float32); I.pixels.foreach_get(x); x = x.reshape(h, w, 4); cw, ch = w//8, h//4; Y, X = np.mgrid[0:ch, 0:cw]; X = (X + .5)/cw; Y = (Y + .5)/ch
    for k in range(8):
        r = np.random.default_rng(300 + k); c = np.ones((ch, cw, 3))*lin('3a2a1c')*(.55 + .75*Y[..., None])
        def paint(m, t, shine=0.): c[m] = (np.asarray(t)*(1 + shine))[None] if np.ndim(shine) == 0 else np.asarray(t)*(1 + shine[m][:, None])
        for q in range(2 + k % 2):          # rugs behind
            a = .03 + q*(.96/(2 + k % 2)); b = a + .86/(2 + k % 2); lo = .42 + .05*r.random(); m = (X > a) & (X < b) & (Y > lo) & (Y < .97); rug = carpet((k*3 + q) % 8); u = np.clip((X[m] - a)/(b - a)*255, 0, 255).astype(int); v = np.clip((Y[m] - lo)/(.97 - lo)*511, 0, 511).astype(int); c[m] = rug[v, u][:, :3]*.62
        for n, z in enumerate((.10, .27, .44)[:2 + (k % 3 > 0)]):
            m = (Y > z - .012) & (Y < z + .004); paint(m, lin('5a3a20')); m = (Y > z + .004) & (Y < z + .13); c[m] *= .55; p = .04 + .03*r.random()
            while p < .93:
                kind = r.integers(0, 5); W = r.uniform(.07, .13); H = r.uniform(.07, .13); t = (X - p - W/2)/(W/2); v = (Y - z - .004)/H; ok = (v > 0) & (v < 1); sh = .5*np.clip(1 - (t + .35)**2*2, -.6, 1)
                if kind == 0: paint(ok & (np.abs(t) < np.where(v < .62, .55 + .45*np.sin(np.pi*np.clip(v/.62, 0, 1)), .32 + .25*(v - .62)/.38)), lin(['9a5a2c', 'a8792e', '7d5230'][n % 3]), sh)          # jug
                if kind == 1: paint((t*t + ((Y - z - H*.55)/(H*.55))**2*1.0) < 1, lin(['b07a34', '2f5a72', '8a3a2c'][int(r.integers(0, 3))]), sh); paint((t*t + ((Y - z - H*.55)/(H*.55))**2) < .35, lin('c9b27c'), sh)          # plate
                if kind == 2: g = r.random((ch, cw)); paint(ok & (np.abs(t) < .95 - .35*np.clip(v - .6, 0, 1)), lin(['3b2f27', 'b8ab94', '6b5544'][int(r.integers(0, 3))]), .5*g - .2)          # hat
                if kind == 3:
                    for f in range(4): paint(ok & (v > f/4) & (v < f/4 + .21) & (np.abs(t) < .92), lin(['7a2623', '2a3c58', 'b99a5e', '3f5a45', '8c4a3a'][int(r.integers(0, 5))]), .15*np.sin(X*160))          # folded cloth
                if kind == 4: paint(ok & (np.abs(t) < .25 + .5*(1 - v)**2), lin('a87c3c'), sh)          # lamp foot
                p += W + r.uniform(.01, .035)
        for q in range(3): bx, by = .18 + .32*q, .93 - .03*(q % 2); d = np.hypot((X - bx)*cw/ch*2.0, Y - by); c += np.exp(-(d/.13)**2)[..., None]*lin('ffc98a')*.35; c[d < .016] = (1., .90, .70)
        c = c*(1.05 + .35*Y[..., None])*[1.1, .98, .82]; y0 = h - ch; x[y0:, k*cw:(k + 1)*cw, :3] = np.clip(np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4) - .055), 0, 1)
    I.pixels.foreach_set(x.ravel()); bpy.context.scene.render.image_settings.quality = 90; I.save(quality=90)
souvenirs()
