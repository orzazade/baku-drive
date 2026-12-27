"""Makes Univermaq.glb and beside it UnivermaqHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/Univermaq.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import shape as s, house
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'Univermaq.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(3262)
LOOK = {'Stone': ('slab', 1., 1.), 'Paint': (None, .42, 0.), 'Cloth': (None, .85, 0.), 'Sign': (None, .40, 0.), 'Granite': (None, .32, 0.), 'Pave': (None, .85, 0.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .40, .5), 'Dark': (None, .6, 0.)}
house.upper(); house.shops(); house.awnings(); house.door(); house.signs(); house.small(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.2)
for k, q in S.items():
    if k in ('Glass', 'Dark'): continue
    V = q['V'].astype(float); dirt = 1 - .08*glb.noise3(V, 5., 5) - .07*glb.noise3(V*[1, 1, .12], .7, 6); q['C'] = np.clip(q['C']*(.50 + .50*np.clip(ao[k], 0, 1)**.85*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 12); size = glb.write(out, 'Univermaq', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',))
x, yf, yb, _ = s.SHOP; mason.hull_box(-x, x, -yf, yb, -3., 5.3); mason.hull_box(-19.5, 19.5, -33.6, 32.3, 5.3, 5.95); mason.hull_box(-s.W - .5, s.W + .5, -s.D - .5, s.D + .5, 5.95, s.TOP); mason.hull_box(-s.PORTAL[0], s.PORTAL[0], s.PORTAL[2], -s.D, -3., s.PORTAL[4] + 1.); mason.hull_box(-8.2, 8.2, -35.7, -yf, -3., s.FLOOR); mason.hull_box(-8.25, 8.25, -36.7, -35.7, -3., .3)
glb.write_hull(out, 'Univermaq'); V = np.concatenate([q['V'] for q in S.values()]); print('outer lines', V.min(0).round(2), V.max(0).round(2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
