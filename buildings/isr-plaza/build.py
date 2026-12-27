"""Makes IsrPlaza.glb and beside it IsrPlazaHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/IsrPlaza.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import shape as s, house
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'IsrPlaza.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(1998)
LOOK = {'Stone': ('plate', 1., 1.), 'Granite': ('granite', 1., 1.), 'White': (None, .45, 0.), 'Red': (None, .42, 0.), 'Pave': (None, .85, 0.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .40, .3), 'Dark': (None, .6, 0.)}
house.foot(); house.shaft(); house.head(); house.top(); house.crown(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.6)
for k, q in S.items():
    if k in ('Glass', 'Dark'): continue
    V = q['V'].astype(float); dirt = 1 - .06*glb.noise3(V, 5., 5) - .06*glb.noise3(V*[1, 1, .12], .7, 6); q['C'] = np.clip(q['C']*(.55 + .45*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 12); size = glb.write(out, 'IsrPlaza', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane', 'granite'))
mason.hull_box(-s.X - .1, s.X + .1, -s.Y - .1, s.Y + .1, -3., s.EDGE); h, a, b, z = s.ATTIC; mason.hull_box(-h - 2.9, h + 2.9, a, b, s.EDGE, z - .4); h, a, b, z = s.BOX; mason.hull_box(-h, h, a, b, s.EDGE, z); c = s.CROWN; mason.hull_box(-c[1], c[1], c[2], c[3], z, c[4])
for x in (-4.9, -1.9, 1.9, 4.9): mason.hull_box(x - .25, x + .25, -15.45, -14.95, -3., 4.4)          # posts of the roof over the door
glb.write_hull(out, 'IsrPlaza')
V = np.concatenate([q['V'] for q in S.values()]); print('outer lines', V.min(0).round(2), V.max(0).round(2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
