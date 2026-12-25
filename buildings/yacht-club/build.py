"""Builds YachtClub.glb (metres, z up in Blender) and YachtClubHit.glb beside it. One command, the same file every time:
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/YachtClub.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import mason, glb, shape, club
import curtain as cw
words, opt = glb.options(sys.argv); name = 'YachtClub'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
OLD = '../../bay-pier/textures/'
LOOK = {'Glass': (OLD + 'pane', 1., 1.), 'Frame': (None, .42, .5), 'Clad': (None, .36, .35), 'White': (OLD + 'white', 1., 1.), 'Concrete': (OLD + 'concrete', 1., 1.), 'Rust': (OLD + 'rust', 1., 1.), 'Deck': ('deck', 1., 1.), 'Timber': ('timber', 1., 1.), 'Dark': (None, .75, 0.), 'Light': (None, .25, 0.)}
GLOW = {'Light': (.016, .015, .013)}          # lamps: a weak light of their own; the game sets their strength at night
mason.rng = cw.rng = np.random.default_rng(2014); club.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, dirt and rain; what the sea wets is darker, and green at the water line
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); C = s['C'].astype(float)
    if k in ('Glass', 'Light'): f = .72 + .28*a
    else: f = (.45 + .55*a**.8)*(1 - {'Concrete': .20, 'Rust': .20, 'White': .08, 'Deck': .16, 'Timber': .18}.get(k, .05)*glb.noise3(P, 6., 5) - .06*glb.noise3(P, 1.2, 6))
    if k in ('Rust', 'Timber', 'Concrete'): w = np.clip((shape.WATER + .9 - P[:, 2])/.8, 0, 1); f = f*(1 - .45*w); C = C*(1 + w[:, None]*[-.12, .06, -.10])
    s['C'] = np.clip(C*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=(OLD + 'pane',), glow=GLOW); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear()
for poly, z0, z1 in club.hull(): mason.hull_prism(poly, z0, z1)
glb.write_hull(out, name)
