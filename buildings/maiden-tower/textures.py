"""Makes textures/: shell limestone as it weathers in Baku, the same stone freshly dressed with the chisel, pavement and rock, door planks.
blender -b --factory-startup -P textures.py -- <folder with trav/ and rock/>      sources: SOURCES.md"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, grey, band, high, normal, orm
src = sys.argv[sys.argv.index('--') + 1]
load = lambda p: pictures.load(os.path.join(src, p))
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
unit = lambda a: a/a.std()
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)
n = 2048

MEAN = .62                                     # how light the pictures are on average; build.py puts the shade of each stone on top
def color(name, g, warm, q=88): g = g/g.mean()*MEAN; save(name + '_color', enc(np.stack([g + warm, g, g - warm*1.5], 2)), q)
def maps(name, h, k, rough, holes): save(name + '_normal', normal(h, k), 84); save(name + '_orm', half(orm(1 - .75*holes, rough)), 80)

bed = unit(high(grey(load('trav/Travertine009_2K-JPG_Color.jpg')), 3)); rock = unit(high(grey(load('rock/disp.jpg')), 3)); rough_rock = unit(high(grey(load('rock/diff.jpg')), 3))

# 1. Worn: grains of shell stand out, holes and slots along the beds, black lichen in the hollows. One picture covers 1.7 m, so a point is 0.8 mm.
grain, crumb, lump = band(n, 260, 620, 1), band(n, 70, 190, 2), band(n, 14, 50, 3); beds = band(n, 5, 90, 4, 2.4, .22)
hole = cut(band(n, 38, 100, 5, 1.25, .8), 1.35, 1.9)*cut(band(n, 3, 8, 6), -.7, .4); pin = cut(band(n, 150, 300, 7), 1.9, 2.7); slot = cut(band(n, 10, 90, 8, 2.6, .22), 1.5, 2.3)*cut(band(n, 2, 6, 9), 0., 1.)
h = .55*grain + 1.15*crumb + 1.6*lump + .9*beds + .35*bed - 13*hole - 5*pin - 10*slot; lichen = cut(band(n, 4, 26, 13) + .45*crumb + .35*grain, .9, 1.7); pits = np.clip(hole + .8*slot + .5*pin, 0, 1)
g = .80 + .060*grain + .095*crumb + .070*lump + .060*beds + .018*bed + .050*band(n, 2, 6, 10) - .56*pits - .30*lichen
color('worn', g, .007*band(n, 2, 9, 12) + .004*crumb - .006*lichen); maps('worn', h, .17, np.clip(.90 + .03*crumb + .06*pits, 0, 1), pits)

# 2. Dressed: strokes of a toothed chisel in slanting rows that change direction, few holes.
v, u = np.mgrid[:n, :n]/n; turn = band(n, 2, 5, 20) > 0; s = np.zeros((n, n))
for k, side in ((1, turn), (-1, ~turn)):
    wob = .012*band(n, 2, 7, 21 + k); ph = (u*34*k + v*62 + wob*40); s += side*(np.abs((ph % 1) - .5)*2)**1.6
s = unit(high(s - s.mean(), 6))*np.clip(.55 + .45*band(n, 3, 10, 24), 0, 1.3); hole2 = cut(band(n, 45, 120, 25, 1.3, .8), 2.2, 2.8)*cut(band(n, 3, 8, 26), -.2, .6); pin2 = cut(band(n, 170, 330, 27), 2.9, 3.6)
h = .40*band(n, 260, 620, 28) + .5*band(n, 60, 200, 29) + .8*band(n, 8, 40, 30) + 1.8*s + .5*beds - 9*hole2 - 4*pin2; pits = np.clip(hole2 + .5*pin2, 0, 1)
g = .82 + .026*band(n, 260, 620, 28) + .024*band(n, 60, 200, 29) + .045*s + .016*bed + .020*beds + .030*band(n, 2, 6, 31) - .40*pits
color('dressed', g, .006*band(n, 2, 9, 32)); maps('dressed', h, .16, np.clip(.86 + .02*s + .06*pits, 0, 1), pits)

# 3. Rock and pavement: from the worn rock of the other buildings, with grit.
h = 1.8*rock + .5*band(n, 200, 500, 40) + .8*band(n, 30, 120, 41); g = .80 + .05*rough_rock + .03*band(n, 100, 400, 42) + .04*band(n, 2, 8, 43) - .10*cut(-rock, 1.2, 2.6)
def small(name, g, h, rough, warm, k):
    g, h = half(g), half(h); g = g/g.mean()*MEAN; w = half(warm); save(name + '_color', enc(np.stack([g + w, g, g - w*1.5], 2)), 88); save(name + '_normal', normal(h, k), 86); save(name + '_orm', half(orm(np.clip(1 + .12*np.minimum(h, 0), 0, 1), half(rough))), 80)
small('rock', g, h, np.clip(.88 - .03*rock, 0, 1), .006*band(n, 2, 9, 44), .07)

# 4. Door: old varnished planks, the grain stands upright.
m = 512; v, u = np.mgrid[:m, :m]/m; fine, wide = band(m, 40, 200, 50, 1., 14.), band(m, 4, 24, 51, 1., 9.); seam = np.minimum(u*4 % 1, 1 - u*4 % 1) < .012; t = np.array([.62, .75, .55, .68])[(u*4).astype(int) % 4]
g = np.clip(t + .06*fine + .07*wide, .1, 1)*(1 - .8*seam)*(1 - .25*np.exp(-v/.05)); save('plank_color', enc(np.stack([g, g*.95, g*.88], 2)), 88); save('plank_normal', normal(.5*fine + .5*wide - 6*seam, .06), 86); save('plank_orm', orm(1 - .6*seam, np.clip(.50 + .06*fine + .06*wide, 0, 1)), 80)
