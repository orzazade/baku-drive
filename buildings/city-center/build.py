"""Makes CityCenter.glb and beside it CityCenterHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CityCenter.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import shape as s, house
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'CityCenter.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(1941)
LOOK = {'Stone': ('plaster', 1., 1.), 'Paint': (None, .42, 0.), 'Pave': (None, .85, 0.), 'Glass': ('pane', 1., 1.), 'Dark': (None, .6, 0.)}
house.front(); house.loggia(); house.porch(); house.street(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.0)
for k, q in S.items():
    if k in ('Glass', 'Dark'): continue
    V = q['V'].astype(float); dirt = 1 - .08*glb.noise3(V, 5., 5) - .07*glb.noise3(V*[1, 1, .12], .7, 6); q['C'] = np.clip(q['C']*(.50 + .50*np.clip(ao[k], 0, 1)**.85*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 12); size = glb.write(out, 'CityCenter', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',))
H = mason.hull_prism; H([s.A, s.B, (28.42, -26.5), s.on(s.NEAR)], 5.6, s.EAVES); H([s.A, (-.95, -40.), (-.95, -26.6), s.on(s.NEAR)], -3., 5.6); H([(10.05, -40.), s.B, (28.42, -26.5), (10.05, -26.6)], -3., 5.6); mason.hull_box(-11., 19.6, -42.3, -30., s.EAVES, s.MIDEAVES + 1.); mason.hull_box(-9.8, 18.4, -41.7, -40., 5.6, s.EAVES); mason.hull_box(-9.8, -.95, -41.6, -40., -3., 5.6); mason.hull_box(10.05, 18.4, -41.6, -40., -3., 5.6); mason.hull_box(-.95, 10.05, -43.6, -41.6, 4.8, 7.2)
for a, b in ((-.95, .25), (2.45, 3.45), (5.65, 6.65), (8.85, 10.05)): mason.hull_box(a, b, -43.5, -26.8, -3., 5.6)
mason.hull_box(.25, 8.85, -40.4, -26.8, -3., 1.15); H([s.on(0.), s.on(s.FAR), s.on(s.FAR, -13.4), s.on(0., -13.4)], -3., s.EAVES); H([s.on(s.FAR), s.on(s.NEAR), s.on(s.NEAR, -13.2), s.on(s.FAR, -13.2)], -3., s.LOWTOP); H([(28.42, -26.5), s.C, s.D, (14.7, -26.5)], -3., s.LOWTOP)
glb.write_hull(out, 'CityCenter'); V = np.concatenate([q['V'] for q in S.values()]); print('outer lines', V.min(0).round(2), V.max(0).round(2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
