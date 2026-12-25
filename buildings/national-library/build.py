"""Makes NationalLibrary.glb and beside it NationalLibraryHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/NationalLibrary.glb [gpu=OPTIX] [quick] [names of parts: middle left right rear tops]
gpu, quick, keep=1 (hidden faces stay) and clay=.6 (coarser statues) are for trials."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, house, figures
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'NationalLibrary.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
figures.FINE = float(opt.get('clay', 1)); house.STATUES.update(figures.ALL if figures.FINE else {})
house.build([w for w in words if w != 'quick'] or None); mason.gather(); S = mason.store; print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles', flush=True)
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), 'quick' in words)
G = '../../government-house/textures/'
LOOK = {'HeroStone': (G + 'stone', 1., 1.), 'HeroStep': (G + 'step', 1., 1.), 'HeroRoof': (G + 'roof', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .45, 0.), 'HeroPaint': (None, .55, 0.), 'HeroGold': (None, .36, .8)}
for k, s in S.items():
    V, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1); free = ~s['J']
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(V, 6., 1), glb.noise3(V, .8, 2); run = np.clip(glb.noise3(V*(1, 1, .07), .42, 5)*1.9 - .65, 0, 1); up = np.abs(N[:, 2]) < .5
        left = (1 - .13*(big - .35) - .10*(small - .4))*(1 - .22*np.exp(-np.maximum(V[:, 2], 0)/.7)*(.5 + small)*up)*(1 - .16*run*up)          # weather, splash at the foot, runs of rain
        left *= 1 - .30*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone'); left *= 1 - .45*np.clip((.80 - a)/.80, 0, 1)*(.55 + .9*small)          # dust on what looks up, soot in the corners
        C = mason.soiled(C, np.clip(left, .2, 1.1))
    elif k != 'HeroPane': C = C*(.66 + .34*a[:, None])
    s['C'] = np.clip(np.where(free[:, None], C, s['C']), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 14))); size = glb.write(out, 'NationalLibrary', S, LOOK, os.path.join(here, 'textures'), flat=('pane',))
house.hull(); glb.write_hull(out, 'NationalLibrary'); V = np.concatenate([s['V'] for s in S.values()]); print('outer lines', [round(float(x), 2) for x in (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max())], 'top', round(float(V[:, 2].max()), 2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
