"""Makes the Central Bank tower: CBATower.glb, and beside it the plain hull cars bump into (CBATowerHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CBATower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, tower, grounds
import curtain as cw
words, opt = glb.options(sys.argv); name = 'CBATower'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Glass': ('pane', 1., 1.), 'Frame': (None, .38, .6), 'Dark': (None, .85, 0.), 'Panel': (None, .55, 0.), 'Stone': (None, .75, 0.), 'Pave': ('pave', 1., 1.), 'Grass': ('grass', 1., 1.), 'Roof': (None, .8, 0.), 'Paint': (None, .55, 0.)}
mason.rng = cw.rng = np.random.default_rng(164); cw.set_frame(shape.SPIN, shape.FRAME_AT); tower.build(); grounds.build(); cw.set_frame(); mason.gather(); S = mason.store
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, and dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); f = .74 + .26*a if k == 'Glass' else (.45 + .55*a**.8)*(1 - {'Pave': .12, 'Stone': .14, 'Panel': .05, 'Grass': .25}.get(k, .04)*glb.noise3(P, 5., 5) - .05*glb.noise3(P, 1.1, 6)); s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); tower.hull(); grounds.hull(); glb.write_hull(out, name)
