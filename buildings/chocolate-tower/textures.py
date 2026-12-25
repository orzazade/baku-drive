"""Makes the pictures this house needs of its own: clad (large plates with a fine grain that runs level, dark joints) and plaster (fine render with faint cloudy patches). Everything is drawn from random numbers.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
from pictures import band, normal, orm, enc, save
out = os.path.join(here, 'textures'); n = 1024; y, x = np.mgrid[0:n, 0:n]/n                       # both show 3 m (plates .75 m high, 1.5 m long) and 4 m


def clad():
    r = np.random.default_rng(4); row = (y*4).astype(int); u = (x*2 + .5*(row % 2)) % 2; col = u.astype(int); e = np.minimum(np.minimum((y*4) % 1, 1 - (y*4) % 1)*.75, np.minimum(u % 1, 1 - u % 1)*1.5)          # metres to the next joint
    joint = np.exp(-(e/.0055)**4); edge = np.exp(-(e/.02)**2); plate = r.normal(0, .055, (4, 2))[row, col]; hue = r.normal(0, .025, (4, 2))[row, col]
    grain = band(n, 3, 200, 11, 9., 1.); veins = band(n, 2, 26, 12, 5., 1.); fine = band(n, 60, 380, 13)
    c = .80*(1 + plate + .085*grain + .06*veins + .02*fine)*(1 - .72*joint)*(1 - .06*edge); c = np.stack([c*(1 + hue), c, c*(1 - hue)], 2); h = .45*grain + .12*fine - 9*joint - .6*edge
    save(out, 'clad_color', enc(np.clip(c, 0, 1)), 88); save(out, 'clad_normal', normal(h, .035), 88); save(out, 'clad_orm', orm(np.clip(1 - .5*joint, 0, 1), np.clip(.52 + .05*grain + .06*plate + .3*joint, .3, 1)), 84)


def plaster():
    fine = band(n, 90, 420, 21); mid = band(n, 12, 70, 22); wide = band(n, 1, 7, 23); run = band(n, 1, 24, 24, 1.6, .25); c = .86*(1 + .030*fine + .014*mid + .022*wide + .018*run); c = np.stack([c*(1 + .006*wide), c, c*(1 - .010*wide)], 2)
    save(out, 'plaster_color', enc(np.clip(c, 0, 1)), 86); save(out, 'plaster_normal', normal(fine + .3*mid, .055), 86); save(out, 'plaster_orm', orm(np.ones_like(fine), np.clip(.88 + .03*mid, .6, 1)), 80)


clad(); plaster()
