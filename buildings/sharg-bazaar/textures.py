"""Makes the two pictures of this building in textures/: the pale limestone slabs of the walls, and the little metal pyramids of the domes. From numbers, no photograph.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc, orm, band, normal
out = os.path.join(here, 'textures')


def slabs(n=2048, rows=16):
    """6.4 m of wall: courses of 40 cm, stones 35 to 95 cm long, each with a tone of its own; the joints are thin and hardly darker, as on the photographs of 2022."""
    r = np.random.default_rng(384); C = np.zeros((n, n, 3)); H = np.zeros((n, n)); R = np.zeros((n, n)); h = n//rows
    tones = np.array([[1.03, 1.02, 1.00], [.97, .945, .895], [.90, .865, .80], [1.08, 1.085, 1.08], [.94, .885, .79], [1.0, .97, .92]]); share = [.30, .24, .14, .12, .08, .12]
    clouds = band(n, 3, 26, 5, 1., 2.2); fine = band(n, 60, 420, 6); veins = band(n, 4, 40, 7, .35, 5.)
    for i in range(rows):
        cut = [0.]
        while cut[-1] < 6.4: cut.append(cut[-1] + r.uniform(.35, .95))
        cut = np.array(cut)*6.4/cut[-1]; x = np.round(cut/6.4*n).astype(int); s = r.integers(0, n)
        for a, b in zip(x[:-1], x[1:]):
            u = (np.arange(a, b) + s) % n; v = slice(i*h, (i + 1)*h); C[v, u] = tones[r.choice(6, p=share)]*r.normal(1, .022); H[v, u] = r.normal(0, .5); R[v, u] = r.normal(0, .02)
            e = np.minimum(np.arange(b - a), np.arange(b - a)[::-1]); C[v, u[e < 1]] *= .80; H[v, u[e < 2]] -= 1.6
        C[i*h, :] *= .80; H[i*h, :] -= 1.6; H[i*h + 1, :] -= 1.
    C *= (1 + .035*clouds + .022*fine + .025*veins)[..., None]; C *= .72
    pictures.save(out, 'slab_color', enc(np.clip(C, 0, 1)), 88); pictures.save(out, 'slab_normal', normal(H + .25*fine, .22), 86); pictures.save(out, 'slab_orm', orm(np.ones((512, 512)), np.clip(.80 + .05*clouds[::4, ::4], 0, 1)), 82)


def studs(n=1024, k=4):
    """4 x 4 pyramids on their corner, 55 cm from corner to corner, each a little out of true; a thin raised line runs between them."""
    r = np.random.default_rng(16); y, x = np.mgrid[0:n, 0:n]/n*k; a, b = x + y, x - y; ia, ib = np.floor(a), np.floor(b); fa, fb = a - ia - .5, b - ib - .5         # two families of slanting lines
    da, db = .5 - np.abs(fa), .5 - np.abs(fb); m = np.minimum(da, db); side = np.where(da < db, np.where(fa > 0, 0, 1), np.where(fb > 0, 2, 3)); edge = m < .045; cell = ((ia + ib).astype(int) % (2*k), (ia - ib).astype(int) % (2*k))
    g = r.normal(0, 1, (2*k, 2*k, 3)); t = 1 + .035*g[..., 0][cell]
    slope = .40; N = np.zeros((n, n, 3)); d = np.array([(1, 1), (-1, -1), (1, -1), (-1, 1)])/2**.5
    N[..., 0], N[..., 1], N[..., 2] = d[side][..., 0]*slope + .05*g[..., 1][cell], d[side][..., 1]*slope + .05*g[..., 2][cell], 1.
    N[edge] = [0, 0, 1.]; N /= np.linalg.norm(N, axis=2)[..., None]; dirt = band(n, 2, 14, 9)
    C = np.array([.66, .715, .775])*(t*np.array([1.05, .86, .97, .97])[side]*(1 + .03*dirt))[..., None]; C[edge] = [.60, .635, .675]; C[(m < .008)] *= .55
    pictures.save(out, 'stud_color', enc(np.clip(C, 0, 1)), 90); pictures.save(out, 'stud_normal', N*.5 + .5, 90); pictures.save(out, 'stud_orm', orm(np.where(m < .03, .8, 1.), np.clip(.36 + .05*dirt + .04*g[..., 0][cell], .2, .8), .82), 88)


if __name__ == '__main__': slabs(); studs()
