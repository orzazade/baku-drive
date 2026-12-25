"""Makes the picture of the mesh in textures/: what one sees in each diamond of the crown when the cloth is drawn tight before steel and concrete. From numbers, no photograph.
blender -b --factory-startup -P textures.py
4 x 4 fields; field 3*row + variant is one diamond: s and t run from its upper knot along its two upper bars. Row 0 stands free against the sky, rows 1 to 4 hang before the hall."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures, arena
from pictures import enc, orm
n = 512; e = (np.arange(n) + .5)/n; e = np.clip((e - .012)/.976, 0, 1); S, T = np.meshgrid(e, e, indexing='ij'); A = np.zeros((4*n, 4*n, 3)); r = np.random.default_rng(72)
soft = lambda x, w: np.exp(-(x/w)**2)
def blur(a, k): return sum(np.roll(a, i, 0) for i in range(-k, k + 1))/(2*k + 1)
def line(m, seed, fine):          # smooth random numbers along a line, m long
    q = np.random.default_rng(seed).normal(size=fine + 3); x = np.linspace(0, fine, m); i = x.astype(int); f = x - i; f = f*f*(3 - 2*f); return q[i]*(1 - f) + q[i + 1]*f
for row in range(5):
    z = arena.Z[row]*(1 - S)*(1 - T) + arena.Z[row + 1]*(S*(1 - T) + (1 - S)*T) + arena.Z[row + 2]*S*T; d = (S - T)*3.0; h = (S + T)*4.9      # metres across and down from the upper knot
    for v in range(3):
        q = r.random(4); behind = np.clip((z - 21.5)/1.0, 0, 1); c = arena.MESH*(1 - behind[..., None]) + arena.TOOTH*behind[..., None]
        k = np.ones_like(z)*(1 + .035*behind*np.clip((z - 25)/4, 0, 1))
        for z0, z1, f in ((20.4, 21.6, .07), (17.0, 18.6, -.075), (9.0, 10.0, .05), (5.2, 8.8, -.08), (3.1, 5.1, .06), (-1., 2.9, -.11)): k += f*np.clip((z - z0)/.25, 0, 1)*np.clip((z1 - z)/.25, 0, 1)          # the bands of the hall shine through a little
        for g, s0, w in ([(np.abs(x - .5)*8.6*.86, 1., .055) for x in (S, T)] + [(np.abs(S + T - y)*4.9, 1., .055) for y in (.5, 1., 1.5)]): k *= 1 - (.06 + .22*behind)*soft(g, w)          # the light bars close behind it
        if row in (1, 2): k *= 1 - (.05 + .14*behind)*soft(np.abs(d*(-1 if v == 2 else 1) - .9*(h - 1.2 - q[0])), .13)*(h > 1.)                                                        # a strut to the hall
        k *= 1 + .11*soft(d, .030) - .05*soft(d - .055, .05)                                                                                                                              # the seam down the middle
        width = np.maximum(np.minimum(S + T, 2 - S - T), .06); u = (S - T)/width; m = np.clip(((u + 1)/2*(n - 1)).astype(int), 0, n - 1); fold = .6*line(n, 100 + v + 7*row, 15) + .4*line(n, 200 + v + 7*row, 44); k *= 1 + .020*fold[m]*np.clip(width*1.6, 0, 1)          # tight folds from knot to knot
        k *= 1 - .13*soft(np.minimum(np.minimum(S, T), np.minimum(1 - S, 1 - T))*8.6, .16)                                                                                               # dust and shade beside the bars
        k *= 1 - .07*np.clip(1 - z/3.2, 0, 1)                                                                                                                                              # spray from the road
        cell = 3*row + v; i, j = cell % 4, cell//4; A[i*n:(i + 1)*n, j*n:(j + 1)*n] = c*k[..., None]*(1 + .02*r.normal(size=(n, n, 1)))
A = np.swapaxes(A, 0, 1); pictures.save(os.path.join(here, 'textures'), 'mesh_color', enc(np.clip(A, 0, 1)), 90); pictures.save(os.path.join(here, 'textures'), 'mesh_orm', orm(np.ones((256, 256)), np.full((256, 256), .62)), 80)
