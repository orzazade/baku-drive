"""Makes State Flag Square with the pole and the flag: FlagPole.glb, and beside it the plain hull cars bump into (FlagPoleHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/FlagPole.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none. The flag is a mesh and a node of its own, `Flag`.
Beside it the small flags for the poles of other buildings: FlagSmall.glb, FlagSmallTurkey.glb, FlagSmallWhite.glb (places.json)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, square, pole, sheet
import curtain as cw
words, opt = glb.options(sys.argv); name = 'FlagPole'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Wall': ('stone', 1., 1.), 'Pave': ('pave', 1., 1.), 'Marble': ('marble', 1., 1.), 'Paint': (None, .45, 0.), 'Steel': (None, .45, .3), 'Gold': (None, .28, .85), 'Glass': ('pane', 1., 1.), 'Flag': ('flag', 1., 1.), 'Light': (None, .3, 0.)}
GLOW = {'Light': (.9, .86, .75)}                # floodlights at the pole, along the marble and in the masts
mason.rng = cw.rng = np.random.default_rng(1918); square.build(); pole.build()
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, dust and rain on everything that is not glass or a lamp
    if k in GLOW: continue
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k == 'Glass': f = .75 + .25*a
    elif k == 'Gold': f = .6 + .4*a
    else: f = (.45 + .55*a**.8)*(1 - {'Wall': .22, 'Pave': .16, 'Marble': .05}.get(k, .06)*glb.noise3(P, 7., 5) - .05*glb.noise3(P, 1.3, 6))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); S['Flag'] = sheet.flag('great'); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow=GLOW, own={'Flag': 'Flag'}, both=('Flag',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); square.hull(); glb.write_hull(out, name)
for k, picture in (('', 'flag'), ('Turkey', 'turkey'), ('White', 'white')):
    f = os.path.join(os.path.dirname(os.path.abspath(out)), f'FlagSmall{k}.glb'); print(f, f"{glb.write(f, 'FlagSmall' + k, {'FlagSmall' + k: sheet.flag('small')}, {'FlagSmall' + k: (picture, 1., 1.)}, os.path.join(here, 'textures'), both=('FlagSmall' + k,), flat=('turkey', 'white'))/1e6:.2f} MB")
