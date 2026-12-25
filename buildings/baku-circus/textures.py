"""Makes textures/: the rough concrete of the circus. Everything is computed, no outside source.

blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024
# 3 m to a picture: crushed stone in the plaster, thin runs of rain, few clouds, here and there a chip
grain, stone, cloud, patch, run = band(n, 160, 480, 1), band(n, 70, 190, 2), band(n, 1, 5, 3), band(n, 9, 60, 6), band(n, 8, 70, 4, ay=.03); chip = np.clip(band(n, 40, 120, 5) - 2.3, 0, 1)
a = np.clip((.84 + .075*grain + .07*np.clip(stone, -2, 2) + .035*cloud + .05*patch)*(1 - .4*chip), .05, 1); r = np.clip(run - .3, 0, 2)[..., None]*np.array([.055, .072, .098])
save('concrete_color', enc(np.clip(a[..., None] - r, .05, 1))); save('concrete_normal', normal(.30*grain + .45*stone - 1.4*chip, .7), 82); save('concrete_orm', orm(1 - .4*chip, np.clip(.90 + .03*grain, 0, 1)), 78)
