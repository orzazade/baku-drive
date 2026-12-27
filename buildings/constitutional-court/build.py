"""Makes ConstitutionalCourt.glb and beside it ConstitutionalCourtHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ConstitutionalCourt.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import shape as s, house
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'ConstitutionalCourt.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(1914)
LOOK = {'Stone': ('slab', 1., 1.), 'Paint': (None, .45, 0.), 'Pave': (None, .85, 0.), 'Glass': ('pane', 1., 1.), 'Dark': (None, .6, 0.)}
house.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=1.8)
for k, q in S.items():
    if k in ('Glass', 'Dark'): continue
    V = q['V'].astype(float); dirt = 1 - .08*glb.noise3(V, 5., 5) - .07*glb.noise3(V*[1, 1, .12], .7, 6); q['C'] = np.clip(q['C']*(.50 + .50*np.clip(ao[k], 0, 1)**.85*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 12); size = glb.write(out, 'ConstitutionalCourt', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',))
H = mason.hull_prism; P = s.P; H([P[0], P[1], P[2], P[7], P[8]], -3., s.EAVES); H([P[2], P[3], P[4], P[5], P[6], P[7]], -3., s.EAVES)
x0, x1, y0, y1, z = s.HOUSE; mason.hull_box(x0, x1, y0, y1, s.EAVES, z); mason.hull_box(-16. + s.PORCH[0], -16. + s.PORCH[1], -17. - s.PORCH[2] - .15, -16.9, -3., 6.3)
glb.write_hull(out, 'ConstitutionalCourt'); V = np.concatenate([q['V'] for q in S.values()]); print('outer lines', V.min(0).round(2), V.max(0).round(2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
