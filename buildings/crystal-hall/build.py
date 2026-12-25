"""Makes the Crystal Hall: CrystalHall.glb, and beside it the plain hull cars bump into (CrystalHallHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/CrystalHall.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, skin, hall
import curtain as cw
words, opt = glb.options(sys.argv); name = 'CrystalHall'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Skin': ('fabric', 1., 1.), 'Metal': (None, .42, .55), 'Steel': (None, .5, .4), 'Siding': ('siding', 1., 1.), 'Roof': ('roof', 1., 1.), 'Glass': ('pane', 1., 1.), 'Frame': (None, .45, .6), 'Pave': ('pave', 1., 1.), 'Led': (None, .25, 0.)}
GLOW = {'Led': (.10, .30, 1.)}                  # the lamps on the bars of the skin, blue as in most photographs; the game may give them any colour
mason.rng = cw.rng = np.random.default_rng(2012); skin.build(); hall.build()
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, dust and rain on everything that is not glass or a lamp
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k in GLOW: f = np.ones(len(a))
    elif k == 'Glass': f = .75 + .25*a
    elif k in ('Skin', 'Metal'): f = (.93 + .07*a)*(1 - .13*glb.noise3(P, 5., 5) - .04*glb.noise3(P, 1.1, 6))      # the corners of cloth and bars lie under the next bar: their shade would run over the whole sheet. The game shades the folds itself
    else: f = (.45 + .55*a**.8)*(1 - {'Skin': .13, 'Pave': .15, 'Siding': .08}.get(k, .06)*glb.noise3(P, 5., 5) - .04*glb.noise3(P, 1.1, 6))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow=GLOW); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hall.hull(); glb.write_hull(out, name)
