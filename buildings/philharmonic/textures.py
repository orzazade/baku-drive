"""Makes textures/plaster_* and textures/granite_*: painted plaster and polished red granite, drawn from code. The glass comes from ../government-house/textures.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc, band, orm, normal
N = 1024; out = os.path.join(here, 'textures')

# painted plaster: marks of the float, small lumps, a few hair cracks where two slow waves meet
lump, fine, slow, brush = band(N, 20, 90, 1), band(N, 120, 400, 2), band(N, 1, 7, 3), band(N, 4, 60, 4, 1., 5.)
crack = np.exp(-(np.abs(band(N, 2, 14, 5) + .15*lump)/.016)**2)*(band(N, 1, 5, 6) > .9)
c = .95 + .012*slow + .008*lump + .008*fine + .008*brush - .22*crack
pictures.save(out, 'plaster_color', enc(np.clip(c[..., None]*np.array([1., .995, .985]), 0, 1)), 90)
pictures.save(out, 'plaster_normal', normal(.35*lump + .25*fine + .35*brush - 2.5*crack, .10), 88)
pictures.save(out, 'plaster_orm', orm(np.clip(1 - .4*crack, 0, 1), np.clip(.78 + .03*lump + .03*slow, 0, 1)), 85)

# granite: grains of three kinds, polished
r = band(N, 60, 200, 11); q = band(N, 60, 220, 12); g = .82 + .20*np.clip(r, -1, 1.5) + .05*band(N, 1, 6, 13); k = np.clip(g, .2, 1.4)[..., None]*np.array([1., .95, .95]); k = np.where((q > 1.35)[..., None], k*np.array([.30, .32, .35]), k); k = np.where((q < -1.5)[..., None], np.array([1.05, .95, .9]), k)
pictures.save(out, 'granite_color', enc(np.clip(k*.8, 0, 1)), 90); pictures.save(out, 'granite_orm', orm(np.ones((N, N)), np.clip(.20 + .05*band(N, 2, 20, 14), .08, .5)), 85)
