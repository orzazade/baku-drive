"""Makes 28 Mall: MallTwentyEight.glb, and beside it the plain hull cars bump into (MallTwentyEightHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/MallTwentyEight.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, printed, shape, walls, towers, roof, hull
import curtain as cw
words, opt = glb.options(sys.argv); name = 'MallTwentyEight'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Stone': ('stone', 1., 1.), 'Slate': ('slate', 1., 1.), 'Plate': ('plate', 1., 1.), 'Metal': ('metal', 1., 1.), 'White': (None, .62, 0.), 'Glass': ('pane', 1., 1.), 'Dark': (None, .38, .1), 'Frame': (None, .42, .5), 'Roof': ('roof', 1., 1.), 'Lit': ('lit', 1., 1.)}
mason.rng = cw.rng = np.random.default_rng(28)
for part in (walls, towers, roof): part.build()
mason.gather(); G = mason.store; ao = glb.shade(G, opt.get('gpu'), 'quick' in words, reach=8.)
DIRT = {'Stone': .16, 'White': .22, 'Slate': .14, 'Metal': .20, 'Roof': .24, 'Plate': .10}
for k, s in G.items():                          # shade in the corners, dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); f = (.80 + .20*a) if k == 'Glass' else (.85 + .15*a) if k == 'Lit' else (.46 + .54*a**.8)*(1 - DIRT.get(k, .05)*glb.noise3(V*[1, 1, .28], 3.2, 5) - .05*glb.noise3(V, .9, 6))
    if k == 'Stone': f = f*(1 - .16*np.clip(1 - V[:, 2]/1.6, 0, 1)*(.6 + .4*glb.noise3(V, 1.1, 8)))          # splashed at the foot
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, 16); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=('pane', 'lit')); printed.glowing(out, 'Lit', .40); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hull.build(); glb.write_hull(out, name)
