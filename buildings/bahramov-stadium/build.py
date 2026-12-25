"""Makes the Tofiq Bahramov stadium: BahramovStadium.glb, and beside it the plain hull cars bump into (BahramovStadiumHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BahramovStadium.glb [part ...]     parts: roof bowl wall hall stand towers gate
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card)."""
import sys, os, time, importlib
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, axes
import curtain as cw
words, opt = glb.options(sys.argv); parts = [w for w in words if w != 'quick']; name = 'BahramovStadium'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'HeroStone': ('stone', 1., 0.), 'HeroPave': ('pave', 1., 0.), 'HeroSteel': (None, .42, 0.), 'HeroSkin': (None, .62, 0.), 'HeroSeats': (None, .45, 0.), 'HeroField': ('field', 1., 0.), 'HeroRoof': ('tile', 1., 1.), 'HeroGlass': ('pane', 1., 1.), 'HeroLamp': (None, .25, 0.), 'HeroDark': (None, .35, 0.)}
mason.rng = cw.rng = np.random.default_rng(1951)
for p in ('roof', 'bowl', 'wall', 'hall', 'stand', 'towers', 'gate'):
    if parts and p not in parts: continue
    f = os.path.join(here, p + '.py')
    if os.path.exists(f): importlib.import_module(p).build(); print(p, round(time.time() - t0, 1), 's', sum(sum(len(x) for x in s['F']) for s in mason.store.values()), 'triangles', flush=True)
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=4., samples=20); print('shade', round(time.time() - t0, 1), 's', flush=True)
import shape as sh
for k, s in S.items():                          # shade in the corners, dust and rain
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); N = s['N']; C = s['C'].astype(float); big, small = glb.noise3(P*[1, 1, .6], 7., 1), glb.noise3(P, .8, 2)
    if k in ('HeroStone', 'HeroPave'):
        left = 1 - .07*(big - .4) - .06*(small - .4); left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone'); left *= 1 - .45*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small); C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroGlass', 'HeroField', 'HeroLamp'): C = C*(.80 + .20*a[:, None])
    elif k == 'HeroSkin': C = C*((.80 + .20*a)*(1 - .05*big))[:, None]
    else: C = C*(.55 + .45*a[:, None])*(1 - .06*big[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('field', 'pane'), bare=('HeroSteel', 'HeroSeats', 'HeroSkin', 'HeroLamp', 'HeroDark')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
if os.path.exists(os.path.join(here, 'hull.py')): import hull; mason.hull.clear(); hull.build(); glb.write_hull(out, name)
