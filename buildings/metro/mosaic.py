"""The mosaics of Nizami station as pieces: a bent slab of small stones for each niche, its name in gilt letters under it, and the tall one at the end of the hall.
The pictures are ours (scenes.py). Here they are cut into stones of 14 mm that follow the lines of the drawing."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from math import cos, sin, pi, sqrt
import core
from core import Part, shapes, turn
from pictures import normal, orm
import scenes, nizami as nz
from nizami import hall, phi, FLAT, ARCH, HALF, SPRING, RISE

SIDE = 682                                      # pixels of one picture, three by three on a sheet of 2048
PX = SIDE/2.5
HALFW, FOOT, CROWN = 1.225, .47, 1.475             # half width of the picture, its lower edge, rise of its arch


def soften(a, s):
    n, m = a.shape; k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(m)[None]); return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-(k*s)**2*20)))


def stones(I, seed, size=4.3):
    """Cuts a picture into stones: each a tilted square with one colour, laid along the nearest line of the drawing."""
    h, w = I.shape[:2]; r = np.random.default_rng(seed); g = soften(I@np.array([.3, .59, .11]), 2.); gy, gx = np.gradient(g); a, b, c = soften(gx*gx - gy*gy, 9), soften(2*gx*gy, 9), 0; th = .5*np.arctan2(b, a)
    nx, ny = int(w/size) + 3, int(h/size) + 3; jx, jy = r.uniform(-.24, .24, (2, ny, nx)); sx = (np.arange(nx)[None] - 1 + .5 + jx + (np.arange(ny)[:, None] % 2)*.5)*size; sy = (np.arange(ny)[:, None] - 1 + .5 + jy)*size
    ix, iy = np.clip(sx, 0, w - 1).astype(int), np.clip(sy, 0, h - 1).astype(int); ct, st = np.cos(th[iy, ix]), np.sin(th[iy, ix]); Y, X = np.mgrid[:h, :w].astype(float); cx, cy = (X/size).astype(int) + 1, (Y/size).astype(int) + 1; best = np.full((h, w), 1e9); second = best.copy(); who = np.zeros((h, w), int)
    for dy in (-1, 0, 1):
        for dx in (-2, -1, 0, 1):
            u, v = np.clip(cx + dx, 0, nx - 1), np.clip(cy + dy, 0, ny - 1); px, py = X - sx[v, u], Y - sy[v, u]; p, q = ct[v, u], st[v, u]; d = np.maximum(np.abs(px*p + py*q), np.abs(-px*q + py*p))*.75 + .25*np.hypot(px, py); new = d < best; second = np.where(new, best, np.minimum(second, d)); who = np.where(new, v*nx + u, who); best = np.where(new, d, best)
    gap = np.clip((second - best)/.95, 0, 1); tone = r.normal(1, .085, (ny, nx)).ravel()[who]; hue = r.normal(0, .022, (ny*nx, 3))[who]; col = I[iy, ix].reshape(-1, 3)[who]; col = .93*(.72*col + .28*(col@np.array([.3, .59, .11]))[..., None]); C = np.clip(col*tone[..., None] + hue, 0, 1); grout = np.array([.44, .41, .37])
    C = C*gap[..., None] + grout*(1 - gap[..., None])*(.55 + .45*C.mean(2, keepdims=True)); tx, ty = r.normal(0, .075, (2, ny*nx)); N = np.stack([tx[who]*gap, ty[who]*gap, np.ones((h, w))], 2); N = N/np.linalg.norm(N, axis=2)[..., None]*.5 + .5
    return C, .78 - (.52 + r.normal(0, .06, ny*nx)[who])*gap, N


def sheet(which):
    n = 2048; C = np.full((n, n, 3), .5); R = np.full((n, n), .5); N = np.tile([.5, .5, 1.], (n, n, 1))
    for k in range(9):
        i = which*9 + k; name, f = scenes.SCENES[i]; s = scenes.Scene(2.5, 2.5, PX, 'd9cba4', 700 + i); f(s); c, q, m = stones(s.c.c[:SIDE, :SIDE], 800 + i); x, y = (k % 3)*683, (k//3)*683; C[y:y + SIDE, x:x + SIDE], R[y:y + SIDE, x:x + SIDE], N[y:y + SIDE, x:x + SIDE] = c, q, m
    return C, orm(np.ones((n, n)), np.clip(R, .1, 1), 0.), N


core.ART['mosaic_a'] = lambda: sheet(0); core.ART['mosaic_b'] = lambda: sheet(1)


def along(s): return np.where(s > SPRING, SPRING + (s - SPRING)*3.2, s)


def panel(i):
    name, _ = scenes.SCENES[i]; p = Part(f'NizamiPanel{i + 1:02d}', f'Mosaic "{name}" for a niche; x = 0 is the middle of the pillar, on the side of the hall at +y (turn by 180 for the other)', seed=40 + i, limit=4000); k = i % 9; mat = 'MosaicA' if i < 9 else 'MosaicB'
    X = np.unique(np.r_[-HALFW*nz.half(12), HALFW*nz.half(12)]); up = lambda x: phi(ARCH + CROWN*np.sqrt(np.clip(1 - (x/HALFW)**2, 0, 1))); u0, v0 = (k % 3)*683/2048, (k//3)*683/2048; m = SIDE/2048/2.5; front = .062
    uv = lambda A, B: np.stack([u0 + (1.25 + A)*m*.998, v0 + (along(B) - FOOT + .015)*m], 2); R = nz.rows(np.full(len(X), FOOT), np.maximum(up(X), FOOT + .01), 14); p.sheet(mat, lambda x, s: hall(x, s, front), np.broadcast_to(X, R.shape), R, (0, 0, 1.6), 'ffffff', uv)
    e = np.r_[[(-HALFW, FOOT)], np.stack([X, up(X)], 1), [(HALFW, FOOT)], [(-HALFW, FOOT)]]; xs, ss = e[:, 0], e[:, 1]
    for a, b in zip(e[:-1], e[1:]):
        if np.allclose(a, b): continue
        P = np.stack([hall(np.array([a[0], b[0]]), np.array([a[1], b[1]]), o) for o in (front, .092)]); mid = P.mean((0, 1)); c = hall(np.array(0.), np.array(1.5), front); nz.reveal(p, 'Marble', P, mid + (mid - c), 'd8c9b4')
    with p.at(turn(at=(0, nz.HALL + .0895, .27))): p.writing(name, (0, 0, 0), .085, 'Metal', 'e0a94a', .007, wide=2.0)
    p.more['picture'] = i + 1; return p


PIECES = {f'NizamiPanel{i + 1:02d}': (lambda i=i: panel(i)) for i in range(18)}


if __name__ == '__main__':        # a look at the drawings: blender -b --factory-startup -P metro/mosaic.py -- out.jpg [0-17,poet]
    import sys, pictures, os
    a = sys.argv[sys.argv.index('--') + 1:]; which = [int(q) for q in a[1].split(',')] if len(a) > 1 else range(18); T = []
    for i in which: s = scenes.Scene(2.5, 2.5, PX, 'd9cba4', 700 + i); scenes.SCENES[i][1](s); T.append(stones(s.c.c[:SIDE, :SIDE], 800 + i)[0])
    k = 3 if len(T) > 4 else len(T); T += [np.zeros_like(T[0])]*(-len(T) % k); im = np.concatenate([np.concatenate(T[j:j + k], 1) for j in range(0, len(T), k)][::-1], 0); pictures.save(os.path.dirname(a[0]), os.path.basename(a[0])[:-4], im, 88)
