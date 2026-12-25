"""Makes the Parachute Tower: ParachuteTower.glb, and beside it the plain hull cars bump into (ParachuteTowerHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ParachuteTower.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, tower
import curtain as cw
words, opt = glb.options(sys.argv); name = 'ParachuteTower'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Steel': (None, .52, .25), 'Plate': ('plate', 1., 1.), 'Stone': ('stone', 1., 1.), 'Dark': (None, .72, 0.), 'Line': (None, .4, 0.), 'Frame': (None, .4, 0.), 'Clock': (None, .45, 0.), 'Red': (None, .3, 0.), 'Green': (None, .3, 0.), 'Blue': (None, .3, 0.)}
# lights of their own, too weak to show by day; the game sets their strength at night
GLOW = {'Line': (.010, .011, .013), 'Frame': (.012, .012, .012), 'Clock': (.014, .002, .0015), 'Red': (.014, .0015, .0015), 'Green': (.0015, .013, .004), 'Blue': (.0015, .004, .015)}
mason.rng = cw.rng = np.random.default_rng(1936); tower.build(); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=1.6)
for k, s in S.items():                          # shade in the corners, dust, rain, rust
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); N = s['N']; C = s['C'].astype(float); near = glb.noise3(P, .8, 6); big = glb.noise3(P, 5., 5)
    if k in LOOK and k in GLOW: f = np.ones(len(a))
    else: f = (.50 + .50*a**.8)*(1 - {'Stone': .16, 'Plate': .20, 'Steel': .16}.get(k, .05)*big - .08*near)
    if k == 'Stone': f = f*(1 - .22*np.exp(-np.maximum(P[:, 2], 0)/.5)*(.4 + near))*(1 - .20*np.clip(glb.noise3(P*[1, 1, .18], .5, 8) - .55, 0, 1)*2*np.clip((P[:, 2] - 3.)/1.6, 0, 1))
    if k == 'Steel':                            # the paint is thin: brown where the rust comes through, more on top and round the joints
        w = np.clip(glb.noise3(P, .9, 9)*glb.noise3(P, 3.2, 10)*2.4 - .85, 0, 1)[:, None]*.55; C = C*(1 - w) + np.array([.21, .125, .07])*w
    s['C'] = np.clip(C*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), glow=GLOW); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear()
for poly, z0, z1 in tower.hull(): mason.hull_prism(poly, z0, z1)
glb.write_hull(out, name)
