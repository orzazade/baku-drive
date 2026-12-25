"""Makes the Baku Tower: BakuTower.glb, and beside it the plain hull cars bump into (BakuTowerHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BakuTower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, tower, crown, foot
import curtain as cw
words, opt = glb.options(sys.argv); name = 'BakuTower'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Glass': ('pane', 1., 1.), 'Frame': (None, .42, .75), 'Dark': (None, .85, 0.), 'Metal': (None, .38, .85), 'Tile': ('tile', 1., 1.), 'White': (None, .40, 0.), 'Steel': (None, .16, 1.), 'Stone': (None, .8, 0.), 'Pave': ('pave', 1., 1.), 'Roof': (None, .85, 0.)}
mason.rng = cw.rng = np.random.default_rng(276); tower.build(); crown.build(); foot.build(); mason.gather(); S = mason.store
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, and dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k == 'Glass': f = .72 + .28*a
    else: f = (.42 + .58*a**.8)*(1 - {'White': .07, 'Pave': .16, 'Metal': .06}.get(k, .05)*glb.noise3(P, 5., 5) - .05*glb.noise3(P, 1.1, 6))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); tower.hull(); foot.hull(); glb.write_hull(out, name)
