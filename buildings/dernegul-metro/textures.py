"""Makes the pictures in textures/, drawn from the sizes in hall.py and random numbers, no photograph:
view    the blue glass of the halls by day. Upper half: seen from outside (steel, ceiling, the dark far side). Lower half: seen from inside (sky, trees and walls outside, all in blue).
blocks  the paving round the halls: grey and cream concrete blocks of 20 by 10 cm in slanting waves.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures, hall
from pictures import enc, orm, band, normal
N, H = 2048, 512; r = np.random.default_rng(2011); OUT = os.path.join(here, 'textures')
BLUE, NIGHT, STEEL = np.array([.068, .235, .640]), np.array([.004, .012, .052]), np.array([.005, .020, .085])
X, Z = np.meshgrid((np.arange(N) + .5)/N*hall.LONG, (np.arange(H) + .5)/H*hall.HIGH)          # metres from the front, height


def line(D, p, q, w, a):
    p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; t = np.clip(((X - p[0])*d[0] + (Z - p[1])*d[1])/max(d@d, 1e-9), 0, 1); np.maximum(D, a*np.clip((w/2 - np.hypot(X - p[0] - t*d[0], Z - p[1] - t*d[1]))/.012 + .5, 0, 1), out=D)


def outside():
    low = hall.low(X[0]); t = np.clip((Z - .5)/2.6, 0, 1)[..., None]; C = NIGHT*(1 - t) + BLUE*t
    far = hall.low(np.clip(X*1.18 + 3.2, 0, hall.LONG)) - .55; under = np.clip((far - Z)/.05, 0, 1)[..., None]      # the far wall, seen under the sloping ceiling
    C = C*(1 - under*.72) + NIGHT*under*.72; D = np.zeros((H, N))
    for i, z in enumerate(np.arange(1.05, 5.3, .205)):          # the lattice girders under the ceiling, one behind the other
        x1 = hall.LONG*np.clip((5.6 - z)/4.8, .05, 1); line(D, (0, z + .02), (x1, z - .03), .035, .62)
        if i % 2 == 0:
            for x in np.arange(-.3 + .2*(i % 3), x1, .62): line(D, (x, z), (x + .31, z + .2), .025, .5); line(D, (x + .31, z + .2), (x + .62, z), .025, .5)
        if i % 4 == 1:
            for x in np.arange(r.uniform(.3, 2), x1 - 1, 4.4): line(D, (x, z + .1), (x + 1.2, z + .09), .055, .95)          # tubes of light, switched off
    for k, s in enumerate(hall.POSTS): line(D, (s - .13, 0), (s - .13, 6), .075, .85); line(D, (s + .13, 0), (s + .13, 6), .075, .85); D = np.maximum(D, .45*(np.abs(X - s) < .13)); [line(D, (s - .13, z), (s + .13, z), .04, .85) for z in np.arange(.9, 5.4, .29)]
    for s in hall.POSTS*.86 + 1.5: D = np.maximum(D, .35*(np.abs(X - s) < .11)*(Z < far))
    D = np.maximum(D, .75*np.clip((1.02 - Z)/.03, 0, 1)); D = D[..., None]; return C*(1 - D) + STEEL*.55*D


def inside():
    t = np.clip((Z - 1.9)/3., 0, 1)[..., None]; C = np.array([.150, .420, .720])*(1 - t) + np.array([.190, .470, .800])*t; n = band(N, 2, 60, 5)[:H]; hedge = 1.9 + .55*band(N, 1, 14, 7)[3]; tree = np.clip((hedge - Z)/.08 + .8*n, 0, 1)[..., None]
    C = C*(1 - tree) + np.array([.012, .085, .130])*tree*(1 + .25*n[..., None]); wall = np.clip((1.45 - Z)/.02, 0, 1)[..., None]; return C*(1 - wall) + np.array([.050, .130, .260])*wall*(1 + .06*n[..., None])


def blocks():
    n = 1024; k = 12; a, b = 2*k, k                              # 2.4 m: 24 rows of 10 cm, 12 blocks of 20 cm
    y, x = np.meshgrid((np.arange(n) + .5)/n*a, (np.arange(n) + .5)/n*b, indexing='ij'); row = np.floor(y).astype(int); u = x + .5*(row % 2); col = np.floor(u).astype(int) % b; fx, fy = u % 1, y % 1
    e = np.minimum(np.minimum(fx, 1 - fx)*20, np.minimum(fy, 1 - fy)*10); joint = np.clip((e - .22)/.30, 0, 1); own = r.random((a, b)); wave = ((col*1. + row*.5 + 3*(row//12)) % 6) < 2.6; dark = np.where(own[row, col] < .10, ~wave, wave)
    tone = np.where(dark, .30, .47)*(1 + .16*(r.random((a, b))[row, col] - .5)); g = band(n, 40, 330, 9); C = np.stack([tone, tone*.99, tone*np.where(dark, 1.02, .90)], 2)*(1 + .05*g[..., None])*(1 + .05*band(n, 1, 5, 3)[..., None]); C = C*(.30 + .70*joint[..., None])
    pictures.save(OUT, 'blocks_color', enc(np.clip(C, 0, 1)), 88); pictures.save(OUT, 'blocks_normal', normal(joint*1.3 + .06*g, 1.1), 86); pictures.save(OUT, 'blocks_orm', orm(.45 + .55*joint, np.clip(.82 + .03*g, 0, 1), 0.), 82)


if __name__ == '__main__':
    pictures.save(OUT, 'view_color', enc(np.clip(np.concatenate([inside(), outside()])*(1 + .04*band(N, 1, 6, 3)[:2*H, :, None]), 0, 1)), 88); pictures.save(OUT, 'view_orm', orm(np.ones((64, 64)), np.full((64, 64), .07), 0.), 80); blocks()
