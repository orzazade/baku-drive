"""Pictures of stone, bronze and ripples (made at every build) and textures/streaks.png (made once: blender -b --factory-startup -P fountains/stones.py -- streaks)."""
import sys, os, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import numpy as np
from pictures import band, normal, orm
N = 1024
step = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))


def granite():
    """Polished off long ago: white, grey and black grains of 3 to 8 mm."""
    a, b, c, w = band(N, 55, 150, 1), band(N, 80, 210, 2), band(N, 95, 240, 3), band(N, 2, 9, 4); g = .80 + .035*a + .02*w; g = np.where(b > .95, g*.55, g); g = np.where(a < -1.05, g*.70, g); g = np.where(c > 1.35, .97, g); warm = .012*band(N, 40, 120, 5)
    col = np.stack([g + warm, g, g - warm], 2); return col, orm(np.ones((N, N)), np.clip(.50 + .05*a + .05*w, .2, .9)), normal(.4*a + .3*b, .12)


def limestone():
    """Aglay: fine grain, small holes and shells, faint layers."""
    a, l, h, w = band(N, 80, 300, 11), band(N, 3, 30, 12, ax=.25), band(N, 60, 160, 13), band(N, 2, 8, 14); hole = step(1.7, 2.6, h); g = .84 + .02*a + .022*l + .02*w - .28*hole
    col = np.stack([g + .006*w, g, g - .012*l - .008*w], 2); return col, orm(1 - .4*hole, np.clip(.86 + .04*a, 0, 1)), normal(.25*a + .3*l - 2.2*hole, .22)


def marble():
    """White, a few soft grey veins, matt from rain."""
    a, b, w, f = band(N, 1.5, 6, 21), band(N, 3, 14, 22), band(N, 2, 7, 23), band(N, 90, 300, 24); v = np.exp(-(a/.07)**2)*.5 + np.exp(-(b/.05)**2)*.25; v = v*step(-.4, 1.2, w); g = .90 - .16*v + .012*f + .014*w
    return np.stack([g, g*.998, g*.99], 2), orm(np.ones((N, N)), np.clip(.55 + .04*f + .05*w, 0, 1)), normal(.2*f - .3*v, .08)


def mosaic():
    """Broken tiles of 4 to 6 cm, beige, brown and nearly white, with dark open joints. One picture = 0.8 m, 16 x 16 tiles."""
    r = np.random.default_rng(61); k = 16; c = N//k; y, x = np.mgrid[0:N, 0:N]; best = np.full((N, N), 1e9); sec = best.copy(); idx = np.zeros((N, N), int); px, py = r.uniform(.30, .70, (2, k, k))
    for i in range(-1, 2):
        for j in range(-1, 2):
            gx, gy = (x//c + i) % k, (y//c + j) % k; dx, dy = x/c - (x//c + i + px[gy, gx]), y/c - (y//c + j + py[gy, gx]); d = np.maximum(np.abs(dx), np.abs(dy)) + .12*np.hypot(dx, dy); m = d < best; sec = np.where(m, best, np.minimum(sec, d)); best = np.where(m, d, best); idx = np.where(m, gy*k + gx, idx)
    gap = step(.04, .12, sec - best); pal = np.array([(.90, .88, .84), (.82, .78, .72), (.95, .94, .92), (.72, .66, .60), (.88, .84, .78)]); t = pal[r.integers(0, 5, k*k)]*(1 + .08*r.normal(size=(k*k, 1))); f = band(N, 60, 200, 62)
    col = t[idx]*(1 + .03*f)[..., None]*gap[..., None] + np.array([.20, .16, .13])*(1 - gap)[..., None]; return col, orm(.6 + .4*gap, np.where(gap > .5, .45, .9)), normal(gap*3 + .15*f, .30)


def bronze():
    """Brown to black, green where water runs. The metal is under dirt: only the high spots shine."""
    a, w, f = band(N, 4, 20, 31), band(N, 2, 7, 32), band(N, 60, 200, 33); green = .55*step(.3, 2.4, a*.5 + w*.8); g = .76 + .04*a + .03*f
    col = np.stack([g*(1 - .30*green), g*(1 - .03*green), g*(1 - .12*green)], 2); return col, orm(np.ones((N, N)), np.clip(.42 + .28*green + .05*f, 0, 1), np.clip(.9 - .6*green, 0, 1)), normal(.3*f + .4*a, .10)


def ripples():
    """Only a normal picture: small waves that go every way. One picture = 2 m."""
    h = band(N, 3, 11, 41) + .45*band(N, 9, 30, 42) + .18*band(N, 25, 70, 43); return normal(h, 1.15)


def streaks():
    """White = water. Threads along v (up in the picture), torn into pieces and drops. Repeats along u and v."""
    def long(lo, hi, seed, stretch): return band(N, lo, hi, seed, ax=1., ay=stretch)
    fine, mid, wide, tear = long(28, 90, 51, 9), long(12, 40, 52, 7), long(4, 14, 53, 3.5), long(10, 34, 54, 2.2); t = .47 + .15*fine + .15*mid + .09*wide - .10*np.maximum(-tear, 0)**1.3
    drops = long(50, 130, 55, 2.6); near = band(N, 6, 20, 56, ay=1.6); d = step(1.55, 2.3, drops + .35*near)*.95; g = np.maximum(np.clip(t, 0, 1), d); return np.clip((g - .06)/.88, 0, 1)


def png(path, g):
    a = np.round(g[::-1]*255).astype('u1'); raw = b''.join(b'\x00' + r.tobytes() for r in a); q = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + q(b'IHDR', struct.pack('>IIBBBBB', a.shape[1], a.shape[0], 8, 0, 0, 0, 0)) + q(b'IDAT', zlib.compress(raw, 9)) + q(b'IEND', b''))


def all_(): return {'Granite': granite(), 'Limestone': limestone(), 'Marble': marble(), 'Bronze': bronze(), 'Mosaic': mosaic(), 'Water': (None, None, ripples())}


if __name__ == '__main__' and 'streaks' in sys.argv:
    g = streaks(); png(os.path.join(HERE, 'textures', 'streaks.png'), g); print('streaks.png', g.mean().round(3), 'share above half', (g > .5).mean().round(3), 'seams', np.abs(g[0] - g[-1]).mean().round(3), np.abs(g[0] - g[1]).mean().round(3), os.path.getsize(os.path.join(HERE, 'textures', 'streaks.png'))//1024, 'KB')
