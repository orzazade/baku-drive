"""Makes textures/: the skin panel, rooms behind the glass, white paving, board-marked concrete, black granite, lawn. All from numbers, no photograph.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)
def color(name, g, tint=(1, 1, 1), mean=.90, q=88): g = np.minimum(g/g.mean()*mean, 1); save(name + '_color', enc(g[..., None]*np.array(tint)), q)

# 1. Skin: glass-fibre concrete and polyester panels, nearly smooth. One picture covers 3 m.
n = 1024; fine, cloud, run = band(n, 180, 420, 1), band(n, 3, 14, 2), band(n, 20, 90, 3, 1., .06)
color('skin', 1 + .010*fine + .016*cloud + .016*run - .05*cut(band(n, 60, 200, 4), 2.6, 3.4), mean=.94); save('skin_normal', normal(.05*fine + .10*band(n, 8, 40, 5), .10), 84); save('skin_orm', half(orm(np.ones((n, n)), .42 + .03*cloud + .02*fine)), 80)

# 2. The coated glass of the fronts and what one sees behind it, 64 m wide and four storeys of 7.6 m: floors, columns, white inner walls, a few warm lamps.
#    The coat throws the sky back: it is written as half a metal (blue channel of rooms_orm), so the engine mirrors the surroundings in it.
w, h = 2048, 1024; r = np.random.default_rng(5); x, z = np.meshgrid(np.arange(w)/w*64, np.arange(h)/h*30.4); a = np.zeros((h, w, 3)); storey = np.floor(z/7.6).astype(int); up = z - storey*7.6; noise = band(2048, 2, 9, 20)[:h, :]
a[:] = np.clip(.255 + .02*noise + .03*cut(up, 2., 7.), .1, .4)[..., None]*np.array([.90, .99, 1.08])
for s in range(4):
    m = storey == s
    for k in range(9): c, b, t = r.uniform(0, 64), r.uniform(2, 7), r.uniform(3., 6.4); d = np.abs((x - c + 32) % 64 - 32); g = m & (d < b/2) & (up < t); a[g] = a[g]*r.uniform(.72, 1.22)        # inner walls and openings
    for c in np.arange(4.1 + s*.7, 64, 8.4): g = m & (abs(x - c) < .32); a[g] = a[g]*1.22                                        # columns
    g = m & (up < .8); a[g] = a[g]*.74                                                                                         # edge of the floor
    for c in np.arange(r.uniform(0, 2.4), 64, 2.4):
        if r.random() < .16: g = m & (((x - c)/.30)**2 + ((up - 6.9)/.09)**2 < 1); a[g] = (.95, .72, .42)                       # lamps under the ceiling
save('rooms_color', enc(np.clip(a, 0, 1)), 88); save('rooms_orm', half(orm(np.ones((h, w)), np.full((h, w), .06), .70)), 80)

# 3. White paving: concrete slabs of 1.5 by 3 m with thin joints, a little grey from feet and rain. One picture covers 6 m.
n = 1024; X, Y = np.meshgrid(np.arange(n)/n*6, np.arange(n)/n*6); slab = np.zeros((n, n)); r = np.random.default_rng(8); shift = 1.5*(np.floor(Y/1.5).astype(int) % 2); q = (np.floor(((X + shift) % 6)/3) + 2*np.floor(Y/1.5)).astype(int); slab = r.normal(0, .03, 8)[q]
fx, fy = np.minimum((X + shift) % 3, 3 - (X + shift) % 3), np.minimum(Y % 1.5, 1.5 - Y % 1.5); joint = np.minimum(fx, fy); line = 1 - cut(joint, .004, .013); near = np.exp(-joint/.07)
g = 1 + slab + .030*band(n, 3, 12, 9) + .022*band(n, 150, 400, 10) - .05*near - .06*cut(band(n, 12, 60, 11), 1.2, 2.6) - .55*line
color('pave', g, mean=.86); save('pave_normal', normal(.12*band(n, 120, 380, 12) - 6*line, .10), 84); save('pave_orm', half(orm(1 - .5*line, .55 + .05*band(n, 3, 12, 9))), 80)

# 4. Concrete of the terrace walls, cast against boards. One picture covers 3 m.
board = np.random.default_rng(12).normal(0, .03, 20)[(np.arange(n)*20//n)][:, None]; edge = np.exp(-(np.minimum(np.arange(n)*20/n % 1, 1 - np.arange(n)*20/n % 1)/.03))[:, None]; pores = cut(band(n, 90, 260, 13), 2.2, 3.)
color('concrete', 1 + board + .04*band(n, 2, 10, 14) + .03*band(n, 60, 300, 15, .3, 1.) - .05*edge - .35*pores + .03*band(n, 20, 80, 16, 1., .1), mean=.80); save('concrete_normal', normal(.35*band(n, 100, 300, 17) - 1.2*edge - 4*pores, .10), 84); save('concrete_orm', half(orm(1 - .4*pores, .75 + .04*band(n, 3, 12, 18))), 80)

# 5. Lawn, for the beds and roofs that belong to the terraces. One picture covers 3 m.
tuft, blade = band(n, 20, 90, 19), band(n, 160, 420, 21); g = np.clip(1 + .22*tuft + .34*blade + .12*band(n, 2, 8, 22), .2, 2); c = np.stack([g*(.62 + .10*band(n, 4, 20, 23)), g, g*.32], 2); save('lawn_color', enc(np.clip(c*.55, 0, 1)), 86); save('lawn_normal', normal(.8*blade + 1.2*tuft, .12), 82); save('lawn_orm', half(orm(np.clip(1 + .12*tuft, .5, 1), np.full((n, n), .92))), 80)
