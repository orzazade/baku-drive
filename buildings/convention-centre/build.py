"""Makes ConventionCentre.glb and beside it ConventionCentreHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ConventionCentre.glb [gpu=OPTIX] [quick] [names of parts]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw, cladding as cl
import shell, wings, front, ground, hull
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'ConventionCentre.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(2015); cl.reseed(2015)
LOOK = {'Panel': ('panel', 1., 1.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .42, .5), 'Stone': ('stone', 1., 1.), 'Pave': ('pave', 1., 1.), 'Lawn': ('lawn', 1., 1.), 'Solar': ('cells', 1., 1.), 'Lamp': (None, .4, 0.), 'Dark': (None, .7, 0.)}
PARTS = dict(shell=shell, wings=wings, front=front, ground=ground); names = [w for w in words if w != 'quick']
for k, m in PARTS.items():
    if not names or k in names: m.build()
mason.gather()
if 'Dark' in mason.store:          # the dark sheets behind the joints get a back, so that no look past a corner ends in nothing
    s = mason.store['Dark']; n = len(s['V']); s['F'] = np.concatenate([s['F'], s['F'][:, ::-1] + n]); s['V'] = np.concatenate([s['V'], s['V'] - s['N']*.004]); s['N'] = np.concatenate([s['N'], -s['N']]); s.update({k: np.concatenate([s[k], s[k]]) for k in ('UV', 'C', 'J', 'W')})
S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=4.)
for k, s in S.items():
    if k in ('Glass', 'Dark', 'Lamp', 'Solar'): continue
    V = s['V'].astype(float); dirt = 1 - .06*glb.noise3(V, 7., 5) - .07*glb.noise3(V*[1, 1, .12], .8, 6)*(k in ('Stone', 'Panel')); low = .42; s['C'] = np.clip(s['C']*(low + (1 - low)*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
mason.weld(); glb.count(S, 22); size = glb.write(out, 'ConventionCentre', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane', 'cells'), glow={'Lamp': (1., .86, .62)} if 'Lamp' in S else None)
hull.build(); print('hull', glb.write_hull(out, 'ConventionCentre')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
