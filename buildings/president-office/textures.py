"""Makes textures/: honed red-brown granite and sawn white marble, both computed, no outside source. Neutral: the colour lies on the corners. One picture covers 2.2 m.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q); n = 1024

# granite: crystals of 2 to 6 mm, dark mica and pale feldspar, clouds as wide as a slab
fine, grain, cloud = band(n, 180, 480, 1), band(n, 90, 260, 2), band(n, 1.5, 7, 3); mica, spar = np.clip(band(n, 120, 380, 4) - 1.5, 0, 1.2), np.clip(band(n, 120, 340, 5) - 1.6, 0, 1.2)
g = .80 + .035*fine + .035*grain + .016*cloud - .16*mica; save('granite_color', enc(np.clip(np.stack([g + .10*spar, g + .16*spar, g + .16*spar], 2), 0, 1)))
save('granite_normal', normal(.03*fine + .02*grain, .5), 86); save('granite_orm', orm(np.ones((n, n)), np.clip(.46 + .03*grain + .05*cloud, .3, .8)), 84)

# marble: nearly white, soft grey clouds drawn out one way, a few thin veins, rain has made it a little rough
a, b, c = band(n, 1.5, 6, 11, .6, 1.6), band(n, 5, 40, 12, .5, 1.8), band(n, 60, 300, 13); vein = np.exp(-(band(n, 1.2, 6, 14, .7, 1.5)/.035)**2)*np.clip(band(n, 1.5, 5, 15), 0, 1.5); pit = np.clip(band(n, 90, 300, 16) - 2.4, 0, 1)
g = .92 + .020*a + .014*b + .008*c - .06*vein - .20*pit; save('marble_color', enc(np.clip(np.stack([g, g*(1 - .003*a), g*(1 - .010*a - .012)], 2), 0, 1)))
save('marble_normal', normal(.05*c - .5*pit, .5), 86); save('marble_orm', orm(np.ones((n, n)), np.clip(.58 + .04*b + .03*a, .4, .85)), 84)

# panes: those of Government House, but six cells hold the glass of the red base: a pale, slightly rosy film that mirrors the sky before let-down blinds
OLD = os.path.join(os.path.dirname(here), 'government-house', 'textures'); col, mr = pictures.load(os.path.join(OLD, 'pane_color.jpg')), pictures.load(os.path.join(OLD, 'pane_orm.jpg'))
def fill(a, k, paint): h, w = a.shape[0]//4, a.shape[1]//8; j, i = k//8, k % 8; v, u = np.mgrid[:h, :w]; a[j*h:j*h + h, i*w:i*w + w] = paint((u + .5)/w, (v + .5)/h)
for k in (24, 25, 28, 29, 30, 31):
    r = np.random.default_rng(k); s, low = r.uniform(.92, 1.04), r.uniform(.0, .25)
    fill(col, k, lambda u, v: enc(np.array([.60, .505, .475])*s*(1 - .10*np.exp(-v/.05) - .06*(np.sin(v*2*np.pi*26) > .6) - .22*(v < low))[..., None])); fill(mr, k, lambda u, v: np.stack([np.ones_like(u), np.full_like(u, .09), np.full_like(u, .50)], 2))
save('pane_color', col); save('pane_orm', mr, 88)
