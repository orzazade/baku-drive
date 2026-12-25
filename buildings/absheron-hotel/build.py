"""Makes the Absheron Hotel: AbsheronHotel.glb, and beside it the plain hull cars bump into (AbsheronHotelHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/AbsheronHotel.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, tower, roof, foot, hull
import curtain as cw
words, opt = glb.options(sys.argv); name = 'AbsheronHotel'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Stone': ('stone', 1., 1.), 'White': ('panel', 1., 1.), 'Glass': ('pane', 1., 1.), 'Rail': (None, .10, .45), 'Dark': (None, .5, .05), 'Frame': (None, .42, .45), 'Roof': ('roof', 1., 1.)}
mason.rng = cw.rng = np.random.default_rng(2012)
for part in (tower, roof, foot): part.build()
mason.gather(); G = mason.store; ao = glb.shade(G, opt.get('gpu'), 'quick' in words, reach=8.)
DIRT = {'Stone': .10, 'White': .12, 'Roof': .24}
for k, s in G.items():                          # shade in the corners, dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); f = (.80 + .20*a) if k in ('Glass', 'Rail') else (.46 + .54*a**.8)*(1 - DIRT.get(k, .05)*glb.noise3(V*[1, 1, .28], 3.2, 5) - .05*glb.noise3(V, .9, 6))
    if k == 'Stone': f = f*(1 - .16*np.clip(1 - V[:, 2]/1.6, 0, 1)*(.6 + .4*glb.noise3(V, 1.1, 8)))          # splashed at the foot
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, 16); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hull.build(); glb.write_hull(out, name)
