"""Makes the Crescent Mall with the glass tower on it: CrescentMall.glb, and beside it the plain hull cars bump into (CrescentMallHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CrescentMall.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, walls, city, roof, foot
import curtain as cw
words, opt = glb.options(sys.argv); name = 'CrescentMall'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Glass': ('pane', 1., 1.), 'Frame': (None, .46, .35), 'Plate': ('plate', 1., 1.), 'Perf': ('perf', 1., 1.), 'Rib': ('rib', 1., 1.), 'Dark': (None, .85, 0.), 'Pave': ('pave', 1., 1.), 'Stone': ('stone', 1., 1.), 'Roof': (None, .88, 0.)}
mason.rng = cw.rng = np.random.default_rng(388); walls.build(); city.build(); roof.build(); foot.build(); mason.gather(); S = mason.store
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, and dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k == 'Glass': f = .74 + .26*a
    else: f = (.42 + .58*a**.8)*(1 - {'Pave': .15, 'Plate': .07, 'Perf': .06, 'Stone': .10, 'Roof': .16}.get(k, .05)*glb.noise3(P, 5., 5) - .05*glb.noise3(P, 1.1, 6))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
foot.hull(); glb.write_hull(out, name)
