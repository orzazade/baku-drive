"""Ganjlik Mall, Baku. nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/GanjlikMall.glb [quick] [gpu] [walls porch wing roof]
Writes the model and beside it GanjlikMallHit.glb, the hull. Sources: README.md, SOURCES.md."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import mason, glb
import curtain as cw, cladding as cl
import walls, porch, wing, roof, hull
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'GanjlikMall.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); mason.rng = cw.rng = np.random.default_rng(1504); cl.reseed(1504)
LOOK = {'Stone': ('stone', 1., 1.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .42, .5), 'White': ('white', 1., 1.), 'Rib': ('rib', 1., 1.), 'Pave': ('pave', 1., 1.), 'Leaf': ('leaf', 1., 1.), 'Red': (None, .38, 0.), 'Lamp': (None, .4, 0.), 'Dark': (None, .7, 0.)}
PARTS = dict(walls=walls, porch=porch, wing=wing, roof=roof); names = [w for w in words if w != 'quick']
for k, m in PARTS.items():
    if not names or k in names: m.build()
mason.gather()
if 'Dark' in mason.store:          # the dark sheets behind the joints get a back, so that no look past a corner ends in nothing
    s = mason.store['Dark']; n = len(s['V']); s['F'] = np.concatenate([s['F'], s['F'][:, ::-1] + n]); s['V'] = np.concatenate([s['V'], s['V'] - s['N']*.004]); s['N'] = np.concatenate([s['N'], -s['N']]); s.update({k: np.concatenate([s[k], s[k]]) for k in ('UV', 'C', 'J', 'W')})
S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=4.)
for k, s in S.items():
    if k in ('Glass', 'Dark', 'Lamp'): continue
    V = s['V'].astype(float); streak = glb.noise3(V*[1, 1, .10], .9, 6); dirt = 1 - .06*glb.noise3(V, 7., 5) - (.10 if k == 'Stone' else .04)*streak; low = .42; s['C'] = np.clip(s['C']*(low + (1 - low)*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1.)
mason.weld(); glb.count(S, 22); size = glb.write(out, 'GanjlikMall', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow={'Lamp': (1., .55, .40)} if 'Lamp' in S else None)
hull.build(); print('hull', glb.write_hull(out, 'GanjlikMall')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
