"""Makes the plain pictures in textures/: roof skin, paving, lawn. From numbers, no photograph. The pictures of the hall behind the glass come from hall.py.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)
n = 1024

# 1. Roof: white welded sheets, 1.5 m wide, with flat seams. One picture covers 6 m.
Y = np.arange(n)[:, None]/n*6*np.ones((1, n)); X = Y.T; d = np.minimum(Y % 1.5, 1.5 - Y % 1.5); row = np.floor(Y/1.5).astype(int); e = np.abs((X + row*1.7) % 6 - 3.); seam = np.exp(-(d/.020)**2) + .7*np.exp(-(e/.018)**2); r = np.random.default_rng(3); cloud = band(n, 2, 9, 4); run = band(n, 14, 70, 5, 1., .15)
g = 1 + .012*r.normal(size=4)[row] + .022*cloud + .014*run + .008*band(n, 150, 420, 6) - .14*np.minimum(seam, 1); g = g/g.mean()*.735; save('roof_color', enc(np.minimum(g, 1)[..., None]*np.array([1., .985, .95])), 88); save('roof_normal', normal(1.4*np.minimum(seam, 1) + .05*band(n, 60, 260, 7), .10), 84); save('roof_orm', half(orm(np.ones((n, n)), .50 + .04*cloud)), 80)

# 2. Paving before the front: dark granite triangles in four greys with a white round dot where six of them meet. One picture covers 4 sides of 1.7 m by 4 rows of 1.472 m.
n = 2048; a, h = 1.7, 1.7*.8660254; X, Y = np.meshgrid((np.arange(n) + .5)/n*4*a, (np.arange(n) + .5)/n*4*h); j = np.floor(Y/h).astype(int); fy = Y/h - j; sx = X/a - .5*(j % 2) - .5*fy; i = np.floor(sx).astype(int); fx = sx - i; up = fx + fy < 1; r = np.random.default_rng(8); tone = r.choice([.62, .80, 1.0, 1.24], (4, 4, 2), p=[.24, .26, .28, .22])*r.normal(1, .03, (4, 4, 2)); t = tone[j % 4, i % 4, up.astype(int)]
bary = np.stack([fx, fy, 1 - fx - fy], 2); near = np.where(up, np.abs(bary).min(2), np.abs(1 - np.stack([fx, fy, 2 - fx - fy], 2)).min(2))*h; line = 1 - cut(near, .003, .010); xs = X/a - .5*(j % 2); dots = np.full(X.shape, 9.)
for dj in (0, 1):
    q = X/a - .5*((j + dj) % 2); dots = np.minimum(dots, np.hypot((q - np.round(q))*a, (fy - dj)*h))
dot = 1 - cut(dots, .070, .076); fine = band(n, 300, 900, 9); cloud = band(n, 2, 10, 10); g = t*(1 + .07*fine + .05*cloud - .03*band(n, 20, 90, 11))*(1 - .55*line)*.088; c = g[..., None]*np.array([1., 1.02, 1.07]); c = c*(1 - dot[..., None]) + np.array([.62, .62, .60])*dot[..., None]; save('pave_color', enc(np.clip(c, 0, 1)), 88); save('pave_normal', normal(.25*fine - 6*line, .10), 82); save('pave_orm', half(orm(1 - .5*line, np.clip(.40 + .06*cloud + .05*fine, .2, .8))), 80)

# 3. Lawn and ground cover for the beds. One picture covers 3 m.
n = 1024; tuft, blade = band(n, 20, 90, 19), band(n, 160, 420, 21); g = np.clip(1 + .24*tuft + .34*blade + .12*band(n, 2, 8, 22), .2, 2); c = np.stack([g*(.60 + .10*band(n, 4, 20, 23)), g, g*.30], 2); save('lawn_color', enc(np.clip(c*.50, 0, 1)), 86); save('lawn_normal', normal(.8*blade + 1.2*tuft, .12), 82); save('lawn_orm', half(orm(np.clip(1 + .12*tuft, .5, 1), np.full((n, n), .92))), 80)
