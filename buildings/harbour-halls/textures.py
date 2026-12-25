"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024
# Roughcast, 2.4 m to a picture: thrown grains of 4 to 12 mm, dark between them, a few washed patches
grain = band(n, 170, 460, 1); lump = band(n, 60, 150, 2); cloud = band(n, 2, 9, 3); pit = np.clip(-grain - .7, 0, 2)
save('rough_color', enc(np.clip(.80 + .085*grain + .02*lump + .02*cloud - .14*pit, .05, 1))); save('rough_normal', normal(.60*grain + .06*lump, .8), 86); save('rough_orm', orm(np.clip(1 - .22*pit, 0, 1), np.full((n, n), .95)), 80)
# Pale cast mouldings and smooth plaster, 3 m: almost even, cloudy, hair cracks, small pores
fine, cloud, pore, crack = band(n, 90, 480, 4), band(n, 2, 14, 5), band(n, 200, 500, 6) > 3.1, np.clip(1 - np.abs(band(n, 3, 20, 7))/.012, 0, 1)*(band(n, 2, 5, 8) > .9)
save('cast_color', enc(np.clip((.86 + .012*fine + .028*cloud)*(1 - .25*pore)*(1 - .22*crack), .05, 1))); save('cast_normal', normal(.10*fine + .10*cloud - .5*pore - .4*crack, .7), 85); save('cast_orm', orm(1 - .2*crack, np.clip(.84 + .02*fine, 0, 1)), 80)
# Glass: 4 by 4 rooms. Rows from below: blinds drawn, blinds half down, dark rooms, rooms with lamps. As seen from outside by day
N = 1536; c = N//4; A = np.zeros((N, N, 3)); r = np.random.default_rng(11); v, u = (np.mgrid[:c, :c] + .5)/c
for k in range(16):
    soft = band(c, 1, 5, 40 + k); dark = np.array([.016, .019, .022])*(1 + .5*np.clip(soft, -1, 2)[..., None]*.4); P = dark*(1.3 - .6*v[..., None])
    if k < 8:
        low = 0. if k < 4 else r.uniform(.12, .5); fold = 1 + .035*np.sin(u*2*np.pi*r.uniform(1.5, 4)) + .03*soft; edge = np.clip((np.minimum(u, 1 - u) - .012)/.012, 0, 1)*np.clip((v - low)/.008, 0, 1); blind = np.array([.160, .206, .220])*r.uniform(.85, 1.12); P = P*(1 - edge[..., None]) + (blind*(.80 + .28*v[..., None])*fold[..., None])*edge[..., None]
        P = np.where(((v > low) & (v < low + .012))[..., None], P*.45, P)
    elif k < 12:
        for q in range(3): x, w = r.uniform(.05, .8), r.uniform(.05, .18); P = np.where(((u > x) & (u < x + w) & (v < r.uniform(.5, 1)))[..., None], np.array([.045, .046, .044])*r.uniform(.6, 1.2), P)
        P = np.where((np.abs(v - .92) < .03)[..., None], P*1.7, P)
    else:
        P = np.where((v < r.uniform(.22, .34))[..., None], np.array([.030, .024, .019]), P*1.25)
        for q in range(6): x, y = r.uniform(.1, .9), r.uniform(.55, .85); P = P + np.array([.30, .20, .10])*np.exp(-(((u - x)**2 + (v - y)**2)/.0009))[..., None] + np.array([.020, .013, .007])*np.exp(-(((u - x)**2 + (v - y)**2)/.02))[..., None]
    A[(k//4)*c:(k//4 + 1)*c, (k % 4)*c:(k % 4 + 1)*c] = P
save('pane_color', enc(np.clip(A, .004, 1)), 90); save('pane_orm', orm(np.ones((64, 64)), np.full((64, 64), .07)), 80)
# Bronze sheets, 3 m: upright brushed streaks, hand-dulled clouds
streak = band(n, 20, 300, 21, ax=.03); cloud = band(n, 2, 7, 22, ax=.4); fine = band(n, 200, 500, 23, ax=.1)
save('bronze_color', enc(np.clip((.80 + .035*streak + .028*cloud + .02*fine)[..., None]*np.array([1., .995, .985]), .05, 1))); save('bronze_normal', normal(.10*streak + .08*cloud, .5), 84); save('bronze_orm', orm(np.ones((n, n)), np.clip(.40 + .05*streak + .05*cloud, .2, .8), .75), 80)
# Boards, 2.4 m: twenty upright boards with dark joints
x = (np.arange(n) + .5)/n*20; q = np.floor(x).astype(int); tone = r.normal(1, .10, 20)[q]; joint = np.clip(1.4 - np.minimum(x % 1, 1 - x % 1)/.05, 0, 1); g = band(n, 30, 420, 24, ax=.04)
save('board_color', enc(np.clip((.78*tone[None] + .07*g)*(1 - .75*joint[None]), .04, 1))); save('board_normal', normal(.3*g - 2.2*np.broadcast_to(joint, (n, n)), .8), 85); save('board_orm', orm(np.broadcast_to(1 - .6*joint, (n, n)), np.full((n, n), .72)), 80)
