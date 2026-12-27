"""Makes the small tiling pictures in textures/: sawn Absheron limestone and dark wood. No photo goes in, all of it is noise. The panes are dark, as by day (kit/darkpanes.py). With the word `panes` only those.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
from pictures import band, enc, normal, orm, save
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), 61)
if 'panes' in sys.argv: sys.exit()
out = os.path.join(here, 'textures'); n = 1024          # 2.2 m
# limestone: soft clouds, fine grain, small pits where shells fell out, faint slanting marks of the saw
cloud, mid, grain = band(n, 2, 7, 1), band(n, 12, 40, 2), band(n, 150, 420, 3); pits = np.clip((band(n, 60, 170, 4) - 1.75)/1.1, 0, 1)*np.clip(.6 + .5*band(n, 4, 12, 5), 0, 1.4); shell = np.clip((band(n, 40, 90, 6, .5, 1.6) - 2.0)/.8, 0, 1); saw = band(n, 60, 240, 7, .06, 1.)
a = .80*(1 + .030*cloud + .028*mid + .030*grain - .42*pits + .10*shell + .012*saw); warm = np.clip(.006*mid + .004*cloud, -.02, .02); c = np.stack([a*(1 + warm), a, a*(1 - 1.4*warm)], 2); save(out, 'stone_color', enc(np.clip(c, 0, 1)), 90)
h = .35*mid + .40*grain - 5.5*pits + .5*shell + .22*saw; save(out, 'stone_normal', normal(h, .10), 90); save(out, 'stone_orm', orm(np.clip(1 - .45*pits, 0, 1), np.clip(.86 + .03*mid - .05*shell, 0, 1)), 85)
# wood: long fibres
n = 512; f, g = band(n, 20, 120, 11, .04, 1.), band(n, 3, 14, 12, .08, 1.); a = np.clip(.62*(1 + .10*f + .10*g), 0, 1); save(out, 'wood_color', enc(np.stack([a, a*.985, a*.96], 2)), 88); save(out, 'wood_normal', normal(f*.5 + g*.4, .16), 88); save(out, 'wood_orm', orm(np.ones((n, n)), np.clip(.50 + .05*f + .04*g, 0, 1)), 85)
