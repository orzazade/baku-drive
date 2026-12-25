"""Makes the three pieces of the yacht harbour of Bayil, each with the plain hull cars bump into (<Name>Hit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/HarbourHallWest.glb
The name of the file says which one: HarbourHallWest, HarbourHallEast or HarbourHouse. For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape
words, opt = glb.options(sys.argv); out = opt['out']; NAME = os.path.splitext(os.path.basename(out))[0]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
if NAME not in ('HarbourHallWest', 'HarbourHallEast', 'HarbourHouse'): sys.exit(f'no piece is called {NAME}')
if NAME == 'HarbourHouse': import house; house.build()
else: import hall; hall.build(NAME.endswith('East'))
S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=3.)
LOOK = {'Rough': ('rough', 1., 0.), 'Cast': ('cast', 1., 0.), 'Pane': ('pane', 1., 0.), 'Frame': (None, .45, .3), 'Alu': (None, .40, .2), 'Roof': (None, .45, .2), 'Granite': (None, .62, 0.), 'Bronze': ('bronze', 1., 1.), 'Board': ('board', 1., 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1); big, small = glb.noise3(P, 5., 1), glb.noise3(P, .8, 2); z = P[:, 2]
    if k in ('Rough', 'Cast'):
        left = 1 - .13*(big - .4) - .09*(small - .4) - .20*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big); left *= 1 - .40*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)
        left *= 1 - .22*np.exp(-np.clip(z - .1, 0, 9)/.45)*(.5 + small)                       # splashes at the foot
        run = np.clip(glb.noise3(P*(1, 1, .10), .5, 5)*1.8 - .7, 0, 1); left *= 1 - .13*run*(abs(N[:, 2]) < .5); C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k == 'Pane': C = C*(.72 + .28*a)[:, None]
    else: C = C*((.62 + .38*a)*(1 - .10*(big - .4) - .08*(small - .4)))[:, None]
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 10); size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
mason.hull.clear(); house.hull() if NAME == 'HarbourHouse' else hall.hull(NAME.endswith('East')); glb.write_hull(out, NAME)
