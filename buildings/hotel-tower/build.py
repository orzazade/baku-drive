"""Makes HotelTower.glb and beside it HotelTowerHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/HotelTower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import tower, foot
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'HotelTower.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(3)
LOOK = {'Stone': ('stone', 1., 0.), 'Metal': (None, .46, .35), 'Glass': ('pane', 1., 1.), 'Rail': (None, .10, 0.), 'Frame': (None, .45, .25), 'Steel': (None, .30, 1.), 'Dark': (None, .7, 0.), 'Pave': (None, .8, 0.)}
tower.build(); foot.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=3.)
for k, s in S.items():
    if k in ('Glass', 'Dark', 'Steel', 'Rail'): continue
    dirt = 1 - .10*glb.noise3(s['V'].astype(float), 5., 5) - .09*glb.noise3(s['V'].astype(float)*[1, 1, .12], .8, 6); low = .45; s['C'] = np.clip(s['C']*((low + (1 - low)*np.clip(ao[k], 0, 1)**.8)*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, 'HotelTower', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); tower.hull(); foot.hull(); glb.write_hull(out, 'HotelTower'); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
