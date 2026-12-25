"""Makes textures/: everything is computed, no outside source. Concrete, rust, white paint and glass are borrowed from ../bay-pier.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024; v, u = np.mgrid[:n, :n]/n
# Deck of the pier, 6 m to a picture: worn asphalt on concrete, patches, dark where the puddles dry last
fine, cloud, pool = band(n, 140, 500, 1), band(n, 3, 16, 2), np.clip(band(n, 2, 9, 3) - .55, 0, 1.2); crack = np.clip(1 - np.abs(band(n, 3, 26, 4))/.022, 0, 1)*(band(n, 2, 6, 5) > .5)
save('deck_color', enc(np.clip((.80 + .07*fine + .05*cloud)*(1 - .12*pool)*(1 - .45*crack), .05, 1))); save('deck_normal', normal(.45*fine + .15*cloud - 1.2*crack, .7), 84); save('deck_orm', orm(1 - .4*crack, np.clip(.88 + .04*fine - .22*pool, 0, 1)), 80)
# Weathered timber, 2.4 m: grain along the first way of the picture, six boards across, splits
board = np.floor(v*12).astype(int); r = np.random.default_rng(6); tone = r.normal(1, .10, 12)[board]; grain = band(n, 30, 420, 7, ax=.04); split = np.clip(1 - np.abs(band(n, 6, 70, 8, ax=.03))/.05, 0, 1)*(band(n, 2, 8, 9) > .4); seam = np.clip(1.3 - np.abs((v*12) % 1 - .5 + .5*(((v*12) % 1) < .5) - .5*(((v*12) % 1) >= .5))/.03, 0, 1)
save('timber_color', enc(np.clip(.80*tone + .10*grain, .05, 1)*(1 - .45*split)*(1 - .5*seam))); save('timber_normal', normal(.5*grain - 1.3*split - 1.5*seam, .8), 85); save('timber_orm', orm(1 - .4*split, np.full((n, n), .86)), 80)
