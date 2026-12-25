"""Makes the TV Tower: TvTower.glb, and beside it the plain hull cars bump into (TvTowerHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/TvTower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, mosque, shape, tower, foot
import curtain as cw
words, opt = glb.options(sys.argv); name = 'TvTower'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Concrete': ('concrete', 1., 1.), 'Plate': ('plate', 1., 1.), 'Glass': ('pane', 1., 1.), 'Paint': (None, .45, 0.), 'Steel': (None, .45, .7), 'Dark': (None, .8, 0.), 'Pave': ('pave', 1., 1.), 'Roof': (None, .9, 0.), 'Lamp': (None, .4, 0.), 'Light': (None, .3, 0.)}
GLOW = {'Lamp': (1., .06, .03), 'Light': (.25, .55, 1.)}          # the red lamps of the mast; the floodlights at the foot
mason.rng = cw.rng = np.random.default_rng(310)
with mason.at(*shape.AXIS): tower.build(); foot.build()
mason.gather(); S = mason.store; fr = S.pop('Frame', None)
if fr:                                          # the kit's window bars go to the paint: ten materials are the limit
    p = S['Paint']; n = len(p['V']); fr['F'] = fr['F'] + n; S['Paint'] = {k: np.concatenate([p[k], fr[k]]) if isinstance(p[k], np.ndarray) else p[k] for k in p}
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=4.)
for k, s in S.items():                          # shade in the corners, dust and rain on everything that is not glass or a lamp
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k in GLOW: f = np.ones(len(a))
    elif k == 'Glass': f = .75 + .25*a
    else: f = (.45 + .55*a**.8)*(1 - {'Paint': .07, 'Plate': .09, 'Pave': .15, 'Concrete': .03}.get(k, .06)*glb.noise3(P, 5., 5) - .04*glb.noise3(P, 1.1, 6))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow=GLOW); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear()
with mason.at(*shape.AXIS): foot.hull()
if mason.hull: glb.write_hull(out, name)
