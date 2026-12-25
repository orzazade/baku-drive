"""Makes the Flame Towers: FlameSouth, FlameNorth, FlameWest, FlamePodium (.glb), and beside each the plain hull cars bump into (<Name>Hit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder> [only=FlameSouth,FlamePodium] [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners of the podium from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, tower, podium
words, opt = glb.options(sys.argv); out = opt.get('out', here); out = os.path.dirname(out) if out.endswith('.glb') else out; os.makedirs(out, exist_ok=True)
LOOK = {'Tile': ('tile', 1., 1.), 'Stone': ('stone', 1., 1.), 'Pave': ('stone', 1., 1.), 'Roof': (None, .8, 0.), 'Red': (None, .38, 0.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .42, .75), 'Dark': (None, .85, 0.), 'Led': (None, .5, 0.)}
for name in opt.get('only', ','.join([*tower.TOWERS, 'FlamePodium'])).split(','):
    t0 = time.time(); mason.store.clear(); mason.weigh.clear(); mason.makers.clear(); mason.hull.clear(); S = mason.store
    if name == 'FlamePodium':
        podium.build(); mason.gather(); ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=6.)
        for k, s in S.items():
            if k not in ('Glass', 'Led'): dirt = 1 - .10*glb.noise3(s['V'].astype(float), 6., 5); s['C'] = np.clip(s['C']*(.45 + .55*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
    else: tower.build(name); mason.gather()
    mason.weld(); glb.count(S, 6); look = LOOK
    f = os.path.join(out, name + '.glb'); size = glb.write(f, name, {k: S[k] for k in sorted(S)}, look, os.path.join(here, 'textures'), flat=('pane',)); print(f, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
    podium.hull() if name == 'FlamePodium' else tower.hull(name); glb.write_hull(f, name)
