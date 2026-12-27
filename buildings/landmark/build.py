"""Makes Landmark.glb (all three houses and the round hall between them) and beside it LandmarkHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/Landmark.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
import shape as s, tower, stone, low
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'Landmark.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(2008)
LOOK = {'White': (None, .45, 0.), 'Stone': ('slab', 1., 1.), 'Pave': (None, .85, 0.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .40, .5), 'Dark': (None, .6, 0.), 'HeroLeaf': (None, .8, 0.)}
tower.low(); tower.tall(); stone.build(); low.hall(); low.one(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.6)
for k, q in S.items():
    if k in ('Glass', 'Dark'): continue
    V = q['V'].astype(float); dirt = 1 - .07*glb.noise3(V, 5., 5) - .05*glb.noise3(V*[1, 1, .12], .7, 6); q['C'] = np.clip(q['C']*(.55 + .45*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 12); size = glb.write(out, 'Landmark', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',))
mason.hull_box(s.X0 + 2.5, s.X1 - 2.5, s.Y0 + 2.5, s.Y1, -3., s.LOW); mason.hull_box(s.X0 - .3, s.X1 + .3, s.Y0 - .3, s.Y1, s.LOW, s.TOP); mason.hull_box(s.X0 - .3, s.X1 + .3, s.Y0 + s.STEP - .3, s.Y1 + .3, s.TOP, s.PEAK)
mason.hull_box(s.U0, s.U1 + .5, s.V0 - .4, s.V1 + .5, -3., s.EAVES); x0, x1, y0, y1, h = s.WING; mason.hull_box(s.U1, x1, y0, y1 + .4, -3., h); x0, x1, y0, y1, h = s.ONE; mason.hull_box(x0, x1, y0, y1, -3., h)
cx, cy, r, h, _ = s.HALL; mason.hull_prism([(cx + r*np.cos(a), cy + r*np.sin(a)) for a in np.linspace(0, 2*np.pi, 24, endpoint=False)], -3., h); glb.write_hull(out, 'Landmark')
V = np.concatenate([q['V'] for q in S.values()]); print('outer lines', V.min(0).round(2), V.max(0).round(2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
