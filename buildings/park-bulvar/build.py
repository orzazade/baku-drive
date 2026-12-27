"""Makes ParkBulvar.glb and beside it ParkBulvarHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ParkBulvar.glb [gpu=OPTIX] [quick] [names of parts]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import mall, garden
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'ParkBulvar.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(2010)
LOOK = {'White': ('stone', 1., 1.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .42, .5), 'Metal': (None, .5, .0), 'Roof': (None, .40, .15), 'Lamp': (None, .4, 0.), 'Dark': (None, .7, 0.), 'Rock': (None, .85, 0.), 'Leaf': (None, .85, 0.)}
names = [w for w in words if w != 'quick']; mall.build(names); (not names or 'garden' in names) and garden.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=3.)
for k, s in S.items():
    if k in ('Glass', 'Dark', 'Lamp'): continue
    V = s['V'].astype(float); dirt = 1 - .07*glb.noise3(V, 6., 5) - .06*glb.noise3(V*[1, 1, .15], .7, 6); low = .45; s['C'] = np.clip(s['C']*(low + (1 - low)*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 22); size = glb.write(out, 'ParkBulvar', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow={'Lamp': (1., .80, .52)} if 'Lamp' in S else None); mall.hull(); garden.hull(); print('hull', glb.write_hull(out, 'ParkBulvar')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
