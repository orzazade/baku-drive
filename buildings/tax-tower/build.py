"""Makes TaxTower.glb and beside it TaxTowerHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/TaxTower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import tower, hall
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'TaxTower.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(2021)
LOOK = {'Slat': (None, .42, 0.), 'Panel': ('panel', 1., 1.), 'Pave': (None, .8, 0.), 'Glass': ('pane', 1., 1.), 'Flag': ('flag', 1., 1.), 'Frame': (None, .42, .6), 'Steel': (None, .30, 1.), 'Dark': (None, .6, 0.), 'Leaf': (None, .8, 0.)}
tower.build(); hall.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=3.)
for k, s in S.items():
    if k in ('Glass', 'Flag', 'Dark', 'Steel'): continue
    dirt = 1 - .09*glb.noise3(s['V'].astype(float), 5., 5) - .05*glb.noise3(s['V'].astype(float)*[1, 1, .15], .7, 6); low = .58 if k == 'Slat' else .42; s['C'] = np.clip(s['C']*(low + (1 - low)*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, 'TaxTower', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane', 'flag')); tower.hull(); hall.hull(); glb.write_hull(out, 'TaxTower'); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
