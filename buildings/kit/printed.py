"""Posters, shop signs and lit pictures, drawn by code: flat shapes and real letters (the fonts that come with Blender, Əə Çç Ğğ İı Öö Şş Üü included).
Only for textures.py of a building: the finished picture lies in its folder, so the build needs no font. Runs in Blender without a window.

    p = Page(512, 1024); p.fade(0, 0, 512, 1024, (.9, .3, .1), (.5, .05, .1)); p.disc(256, 600, 150, (1, .9, .7)); p.text('YAY 28', 256, 200, 90, (1, 1, 1)); a = p.done()

Points are pixels from the lower left corner, colours are those of a screen (0 to 1). `glowing` gives one material of a finished .glb its own light in the colours of its picture."""
import json, os, struct
import numpy as np


class Page:
    """Every shape touches only its own corner of the page, so hundreds of them take a second."""
    def __init__(self, w, h, paper=(1., 1., 1.), fine=2): self.k = fine; self.w, self.h = w, h; self.a = np.ones((h*fine, w*fine, 3), np.float32)*np.asarray(paper, np.float32)

    def part(self, x0, y0, x1, y1):
        """The piece of the page round a shape, and where its points lie."""
        k, (H, W) = self.k, self.a.shape[:2]; i0, i1, j0, j1 = [int(np.clip(v, 0, m)) for v, m in ((np.floor(y0*k), H), (np.ceil(y1*k), H), (np.floor(x0*k), W), (np.ceil(x1*k), W))]
        y, x = np.mgrid[i0:i1, j0:j1]; return self.a[i0:i1, j0:j1], (x + .5)/k, (y + .5)/k

    @staticmethod
    def paint(a, where, c, much=1.): a[where] = a[where]*(1 - much) + np.asarray(c, float)*much

    def rect(self, x0, y0, x1, y1, c, much=1.): a, x, y = self.part(x0, y0, x1, y1); self.paint(a, (x >= x0) & (x < x1) & (y >= y0) & (y < y1), c, much)
    def disc(self, x, y, r, c, ry=None, turn=0., much=1.): m = max(r, ry or r); a, u, v = self.part(x - m, y - m, x + m, y + m); u, v = u - x, v - y; s, t = np.sin(turn), np.cos(turn); self.paint(a, ((u*t + v*s)/r)**2 + ((-u*s + v*t)/(ry or r))**2 < 1, c, much)
    def ring(self, x, y, r, wide, c): m = r + wide; a, u, v = self.part(x - m, y - m, x + m, y + m); self.paint(a, abs(np.hypot(u - x, v - y) - r) < wide/2, c)

    def fade(self, x0, y0, x1, y1, low, high):
        """A field that goes from one colour at its foot to another at its head."""
        a, x, y = self.part(x0, y0, x1, y1); t = np.clip((y - y0)/(y1 - y0), 0, 1)[..., None]; a[:] = np.asarray(low, float)*(1 - t) + np.asarray(high, float)*t

    def poly(self, points, c, much=1.):
        """Any closed outline."""
        p = np.asarray(points, float); a, x, y = self.part(*p.min(0), *p.max(0)); hit = np.zeros(x.shape, bool)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            if y0 != y1: hit ^= ((y < y0) != (y < y1)) & (x < x0 + (y - y0)*(x1 - x0)/(y1 - y0))
        self.paint(a, hit, c, much)

    def line(self, points, wide, c):
        p = np.asarray(points, float)
        for u, v in zip(p[:-1], p[1:]): d = v - u; a, x, y = self.part(*(np.minimum(u, v) - wide), *(np.maximum(u, v) + wide)); t = np.clip(((x - u[0])*d[0] + (y - u[1])*d[1])/max(d@d, 1e-9), 0, 1); self.paint(a, np.hypot(x - u[0] - t*d[0], y - u[1] - t*d[1]) < wide/2, c)

    def text(self, words, x, y, size, c, side='middle', widest=None, fat=0., font='Inter.woff2'):
        """One line of letters on the line y; side: x is its 'left', 'middle' or 'right'. widest: made smaller until it fits. fat: pixels added round every stroke."""
        import blf, bpy, imbuf
        f = blf.load(os.path.join(bpy.utils.system_resource('DATAFILES', path='fonts'), font)); k = self.k; blf.size(f, size*k); w = blf.dimensions(f, words)[0]
        if widest and w > widest*k: size *= widest*k/w; blf.size(f, size*k); w = blf.dimensions(f, words)[0]
        W = self.a.shape[1]; i0 = max(0, int((y - size*.4)*k)); H = min(int(size*1.7*k) + 4, self.a.shape[0] - i0); b = imbuf.new((W, H)); at = x*k - {'left': 0, 'middle': w/2, 'right': w}[side]
        with blf.bind_imbuf(f, b):
            blf.color(f, 1, 1, 1, 1)
            for i in range(12 if fat else 1): blf.position(f, at + fat*k*np.cos(i*np.pi/6)*bool(fat), y*k - i0 + fat*k*np.sin(i*np.pi/6)*bool(fat), 0); blf.draw_buffer(f, words)
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), 'line.png'); imbuf.write(b, filepath=path); im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color'; q = np.empty(W*H*4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); os.remove(path); os.rmdir(os.path.dirname(path))
        m = q.reshape(H, W, 4)[..., :1]*q.reshape(H, W, 4)[..., 3:]; self.a[i0:i0 + H] = self.a[i0:i0 + H]*(1 - m) + np.asarray(c, float)*m; return size

    def done(self): k = self.k; return np.clip(self.a.reshape(self.h, k, self.w, k, 3).mean((1, 3)), 0, 1)


def glowing(path, material, strength):
    """The picture of one material shines by itself (emissive, 0 to 1): screens and shop windows. Written into the finished file."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for m in doc['materials']:
        if m['name'] == material: m['emissiveTexture'] = dict(index=m['pbrMetallicRoughness']['baseColorTexture']['index']); m['emissiveFactor'] = [float(strength)]*3
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 20 + len(j) + len(rest)) + struct.pack('<II', len(j), 0x4E4F534A) + j + rest)
