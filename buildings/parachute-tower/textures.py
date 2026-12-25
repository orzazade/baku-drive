"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
n = 1024
# Shell limestone, 2.4 m to a picture: fine grain, small shells and holes, faint layers
fine, cloud, bed, pit = band(n, 120, 480, 1), band(n, 2, 14, 2), band(n, 6, 40, 3, ax=.12), np.clip(band(n, 70, 200, 4) - 1.5, 0, 1); a = np.clip(.5 + .3*cloud, 0, 1)[..., None]
col = (np.array([.90, .87, .80])*(1 - a) + np.array([.93, .92, .90])*a)*np.clip(1 + .055*fine + .045*bed - .38*pit, .2, 1.2)[..., None]; save('stone_color', enc(np.clip(col, 0, 1))); save('stone_normal', normal(.32*fine + .25*bed - 1.7*pit, .8), 85); save('stone_orm', orm(1 - .5*pit, np.clip(.88 + .04*fine, 0, 1)), 80)
# Old painted steel plate, 3 m: dull paint, runs, rust that breaks through in spots
fine, cloud, run, spot = band(n, 90, 420, 11), band(n, 2, 12, 12), band(n, 8, 110, 13, ay=.05), np.clip(band(n, 14, 90, 14) - 1.25, 0, 1); rust = np.clip(1.1*spot + .5*np.clip(run - 1.3, 0, 1), 0, 1)[..., None]
col = np.array([.90, .90, .90])*(1 - rust) + np.array([.80, .50, .30])*rust; save('plate_color', enc(np.clip(col*np.clip(1 + .03*fine + .05*cloud - .05*run, .2, 1.1)[..., None], 0, 1))); save('plate_normal', normal(.05*fine + .3*spot, .6), 82); save('plate_orm', orm(np.ones((n, n)), np.clip(.58 + .06*cloud + .3*rust[..., 0], 0, 1), .0), 80)
