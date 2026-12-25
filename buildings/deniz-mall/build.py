"""Makes Deniz Mall: DenizMall.glb, and beside it the plain hull cars bump into (DenizMallHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/DenizMall.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, shells, fronts, podium, tower, hull
import curtain as cw
words, opt = glb.options(sys.argv); name = 'DenizMall'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Shell': ('shell', 1., 1.), 'White': ('panel', 1., 1.), 'Dark': (None, .6, .2), 'Zinc': ('zinc', 1., 1.), 'Glass': ('pane', 1., 1.), 'Bud': (None, .09, .85), 'Frame': (None, .42, .5), 'Mesh': ('mesh', 1., 1.), 'Deck': ('deck', 1., 1.)}
mason.rng = cw.rng = np.random.default_rng(2020)
for part in (shells, fronts, podium, tower): part.build()
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=9.)
DIRT = {'White': .06, 'Zinc': .16, 'Deck': .20, 'Mesh': .10}
for k, s in S.items():                          # shade in the corners, dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); f = (.80 + .20*a) if k in ('Glass', 'Bud') else (.50 + .50*a**.8)*(1 - DIRT.get(k, .05)*glb.noise3(P*[1, 1, .45], 4.5, 5) - .05*glb.noise3(P, 1.2, 6))
    if k == 'Shell': r = np.hypot(P[:, 0], P[:, 1]); f = (.72 + .28*a**.8)*(1 - .10*glb.noise3(P, 6., 5))*(1 - .04*glb.noise3(P, 1.7, 6))*(1 - .05*np.clip((30 - r)/14, 0, 1))
    if k in ('White', 'Bud', 'Frame'): h = np.hypot(P[:, 0], P[:, 1]) < 17; f = np.where(h & (P[:, 2] > 36), .35 + .65*f, f)          # inside the bud the open sheets let light in
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hull.build(); glb.write_hull(out, name)
