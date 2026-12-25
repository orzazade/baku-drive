"""Makes the Mirvari cafe: MirvariCafe.glb, and beside it the plain hull cars bump into (MirvariCafeHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/MirvariCafe.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, shell
import curtain as cw
words, opt = glb.options(sys.argv); name = 'MirvariCafe'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Shell': ('shell', 1., 1.), 'Ceiling': ('ceiling', 1., 1.), 'Pebble': ('pebble', 1., 1.), 'Slate': ('slate', 1., 1.), 'Marble': ('marble', 1., 1.), 'Granite': ('granite', 1., 1.), 'Panel': (None, .28, 0.), 'Glass': ('../../bay-pier/textures/pane', 1., 1.), 'Dark': (None, .48, 0.), 'Light': (None, .3, 0.)}
GLOW = {'Light': (.016, .014, .010)}          # lamps: a weak light of their own; the game sets their strength at night
mason.rng = cw.rng = np.random.default_rng(1962); shell.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=4.)
for k, s in S.items():                          # shade in the corners, dust and rain
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); C = s['C'].astype(float); near = glb.noise3(P, .9, 6); big = glb.noise3(P, 5., 5)
    if k in ('Glass', 'Light'): f = .75 + .25*a
    else: f = (.50 + .50*a**.8)*(1 - {'Shell': .07, 'Ceiling': .07, 'Slate': .16, 'Pebble': .12}.get(k, .06)*big - .05*near)
    if k == 'Shell':                            # grey runs on the lower half, where the rain gathers
        run = np.clip(glb.noise3(P*[1, 1, .15], .35, 8) - .5, 0, 1)*2; f = f*(1 - .10*run*np.clip((4.2 - P[:, 2])/3., 0, 1))
    if k in ('Panel', 'Slate'): f = f*(1 - .16*np.clip(glb.noise3(P*[1, 1, .12], .4, 9) - .5, 0, 1)*2)
    s['C'] = np.clip(C*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('../../bay-pier/textures/pane', 'granite', 'marble'), glow=GLOW); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear()
for poly, z0, z1 in shell.hull(): mason.hull_prism(poly, z0, z1)
glb.write_hull(out, name)
