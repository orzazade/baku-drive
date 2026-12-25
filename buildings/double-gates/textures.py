"""Makes textures/: the shell limestone of the wall as rain and salt have eaten it, and the same stone sawn and laid again. All computed, no picture from outside.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3)); cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)
n, MEAN = 2048, .62                              # MEAN: how light the pictures are on average; build.py puts the shade of each stone on top
def out(name, g, warm, h, k, rough, holes):
    save = lambda a, end, q: pictures.save(os.path.join(here, 'textures'), name + end, a, q); g = g/g.mean()*MEAN
    save(enc(np.stack([g + warm, g, g - warm*1.4], 2)), '_color', 88); save(normal(h, k), '_normal', 84); save(half(orm(1 - .75*holes, np.clip(rough, 0, 1))), '_orm', 80)

# 1. Eaten stone. One picture covers 1.7 m, so a point is 0.8 mm. Shells and sand; hard beds stand out, soft ones are washed back; holes in swarms; a brown skin where the face is still whole.
grain, crumb, lump, wide = band(n, 240, 600, 101), band(n, 60, 170, 102), band(n, 12, 44, 103), band(n, 2, 7, 104); bed = band(n, 6, 70, 105, 2.8, .16); wave = np.sign(bed)*np.abs(bed)**1.3
swarm = cut(band(n, 3, 9, 106), -.5, .9); hole = cut(band(n, 30, 80, 107, 1.2, .8), 1.15, 1.75)*swarm; pin = cut(band(n, 110, 240, 108), 1.6, 2.4)*(.3 + .7*swarm); slot = cut(band(n, 8, 80, 109, 2.6, .20), 1.35, 2.1)*cut(band(n, 2, 6, 110), -.3, .8)
flake = cut(band(n, 5, 22, 111) + .35*crumb, .75, .95)          # where a thin skin has come off
h = .6*grain + 1.4*crumb + 2.0*lump + 2.2*wave - 15*hole - 6*pin - 12*slot - 3.0*flake; pits = np.clip(hole + .8*slot + .5*pin, 0, 1); skin = cut(band(n, 4, 18, 112) + .4*crumb - .4*flake, .5, 1.5)
out('worn', .80 + .055*grain + .085*crumb + .065*lump + .060*wave + .050*wide - .52*pits - .20*skin + .07*flake, .008*band(n, 2, 9, 113) + .005*wave + .010*flake - .006*skin, h, .17, .90 + .03*crumb + .06*pits, pits)

# 2. Sawn stone laid again: nearly flat, a few saw lines, small holes, soft clouds.
grain, crumb, wide = band(n, 240, 600, 121), band(n, 60, 190, 122), band(n, 2, 8, 123); bed = band(n, 6, 80, 124, 2.6, .18); saw = band(n, 40, 160, 125, 9., .12)*cut(band(n, 3, 8, 126), -.2, 1.)
hole = cut(band(n, 40, 110, 127, 1.3, .8), 1.95, 2.6)*cut(band(n, 3, 8, 128), -.4, .8); pin = cut(band(n, 140, 300, 129), 2.4, 3.2); h = .5*grain + .8*crumb + .9*bed + .7*saw + .8*band(n, 8, 40, 130) - 11*hole - 5*pin; pits = np.clip(hole + .5*pin, 0, 1)
out('dressed', .82 + .034*grain + .040*crumb + .038*bed + .016*saw + .045*wide + .035*band(n, 9, 34, 131) - .42*pits, .006*band(n, 2, 9, 132) + .003*bed, h, .16, .87 + .02*crumb + .06*pits, pits)
