"""Makes the picture this house needs of its own: ashlar, sawn blocks of sandstone 45 cm high with thin joints, some paler, some rosier. Drawn from random numbers.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
from pictures import band, normal, orm, enc, save
out = os.path.join(here, 'textures'); n = 1024; y, x = np.mgrid[0:n, 0:n]/n                       # the picture shows 3.6 m
r = np.random.default_rng(8); R, K = 8, 4; row = (y*R).astype(int); cuts = np.sort((np.arange(K)/K + r.uniform(-.06, .06, (R, K)) + r.uniform(0, 1, (R, 1))) % 1, 1); d = x[..., None] - cuts[row]; col = (d >= 0).sum(-1) % K; e = np.minimum(np.abs((d + .5) % 1 - .5).min(-1)*3.6, np.minimum((y*R) % 1, 1 - (y*R) % 1)*.45)
joint = np.exp(-(e/.0045)**4); edge = np.exp(-(e/.016)**2); tone = r.normal(0, .042, (R, K))[row, col]; rosy = r.normal(0, .022, (R, K))[row, col]; fine, mid, wide, vein = band(n, 90, 420, 31), band(n, 14, 90, 32), band(n, 1, 8, 33), band(n, 3, 60, 34, 4., 1.)
c = .82*(1 + tone + .028*fine + .022*mid + .025*wide + .022*vein)*(1 - .42*joint)*(1 - .05*edge); c = np.stack([c*(1 + rosy), c*(1 - .15*rosy), c*(1 - 1.3*rosy)], 2); h = .5*fine + .5*mid + .3*vein + 3*tone - 7*joint - .7*edge
save(out, 'ashlar_color', enc(np.clip(c, 0, 1)), 88); save(out, 'ashlar_normal', normal(h, .035), 88); save(out, 'ashlar_orm', orm(np.clip(1 - .5*joint, 0, 1), np.clip(.80 + .04*mid + .1*joint, .5, 1)), 82)
