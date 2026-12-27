"""Makes the Azerbaijan Carpet Museum: CarpetMuseum.glb, and beside it the plain hull cars bump into (CarpetMuseumHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CarpetMuseum.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, roll, base, park
import curtain as cw
words, opt = glb.options(sys.argv); name = 'CarpetMuseum'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Carpet': ('carpet', 1., 1.), 'Gold': ('plate', .95, .90), 'Rib': (None, .30, .90), 'Plate': ('plate', 1.0, .25), 'Glass': ('pane', 1., 1.), 'Frame': (None, .42, .35), 'Dark': (None, .85, 0.), 'Stone': ('stone', 1., 1.), 'Lawn': ('lawn', 1., 1.), 'Poster': ('poster', 1., 1.)}
mason.rng = cw.rng = np.random.default_rng(2014); roll.build(); base.build(); park.build(); mason.gather(); S = mason.store
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, and dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    f = .72 + .28*a if k == 'Glass' else .70 + .30*a if k == 'Poster' else (.62 + .38*a)*(1 - .16*glb.noise3(P, 6., 5)) if k == 'Lawn' else (.40 + .60*a**.8)*(1 - {'Stone': .14, 'Plate': .08, 'Carpet': .05, 'Gold': .06}.get(k, .05)*glb.noise3(P, 4., 5) - .04*glb.noise3(P, .9, 6)); s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane', 'plate', 'poster')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); base.hull(); park.hull(base.push, base.prism, base.solid); glb.write_hull(out, name)
