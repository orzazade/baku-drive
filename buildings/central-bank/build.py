"""Makes CentralBank.glb and beside it CentralBankHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CentralBank.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import bank
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'CentralBank.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(2012)
LOOK = {'White': (None, .5, 0.), 'Stone': ('stone', 1., 1.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .40, .35), 'Black': (None, .07, .85), 'Letter': (None, .30, .9), 'Dark': (None, .5, 0.)}
bank.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.5)
for k, s in S.items():
    if k in ('Glass', 'Dark'): continue
    dirt = 1 - .09*glb.noise3(s['V'].astype(float), 5., 5) - .05*glb.noise3(s['V'].astype(float)*[1, 1, .15], .7, 6); low = .75 if k == 'Black' else .42; s['C'] = np.clip(s['C']*(low + (1 - low)*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, 'CentralBank', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); bank.hull(); glb.write_hull(out, 'CentralBank'); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
