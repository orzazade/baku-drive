"""Makes the old pier in the bay with the white house on its end: BayPier.glb, and beside it the plain hull cars and boats bump into (BayPierHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BayPier.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, pier
import curtain as cw
words, opt = glb.options(sys.argv); name = 'BayPier'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Glass': ('pane', 1., 1.), 'Frame': (None, .45, .3), 'White': ('white', 1., 1.), 'Concrete': ('concrete', 1., 1.), 'Rust': ('rust', 1., 1.), 'Sand': ('sand', 1., 1.), 'Steel': (None, .5, .3), 'Dark': (None, .85, 0.)}
mason.rng = cw.rng = np.random.default_rng(1936); pier.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, dirt and rain; what the sea wets is darker
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k == 'Glass': f = .72 + .28*a
    else:
        f = (.45 + .55*a**.8)*(1 - {'Concrete': .22, 'Rust': .18, 'White': .09, 'Sand': .16}.get(k, .05)*glb.noise3(P, 6., 5) - .06*glb.noise3(P, 1.2, 6))
        if k == 'Concrete': f = f*np.clip(.42 + .5*(P[:, 2] - .2), .42, 1.)
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear()
for poly, z0, z1 in pier.hull(): mason.hull_prism(poly, z0, z1)
glb.write_hull(out, name)
