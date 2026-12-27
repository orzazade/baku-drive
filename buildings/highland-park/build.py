"""Makes the viewing terrace of Highland Park with its stairs and the cafe: HighlandPark.glb, and beside it the plain hull for cars and walkers (HighlandParkHit.glb).
nice blender -b --factory-startup --python-exit-code 1 -P highland-park/build.py -- out=<folder>/HighlandPark.glb [gpu=OPTIX] [quick] [spoil=...]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here, os.path.join(up, 'kit'), os.path.join(up, 'street-life')]
import mason, glb, shapes, terrace, cafe, hull
words, opt = glb.options(sys.argv); name = 'HighlandPark'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'Floor': ('floor', 1., 1.), 'Slate': ('slate', 1., 1.), 'Clad': ('clad', 1., 1.), 'Stone': ('stone', 1., 1.), 'Bronze': ('bronze', 1., 1.), 'Glass': ('pane', 1., 1.), 'Globe': (None, .35, 0.), 'Steel': (None, .45, .3), 'Paint': (None, .55, 0.)}
p = shapes.Piece(name, 'viewing terrace', seed=1935); terrace.build(p); cafe.build(p); S = p.done(); print(round(time.time() - t0, 1), 's laid', flush=True)
for s in S.values(): n = np.linalg.norm(np.cross(s['V'][s['F'][:, 1]] - s['V'][s['F'][:, 0]], s['V'][s['F'][:, 2]] - s['V'][s['F'][:, 0]]), axis=1); s['F'] = s['F'][n > 1e-9]
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=1.6)
for k, s in S.items():                          # shade in the corners; rain and dust in soft clouds. Wide walls and floors keep out of it: one dark corner would darken metres
    a, P = np.clip(ao[k], 0, 1), s['V'].astype(float); run = glb.noise3(P*[1, 1, .15], .5, 3)
    if k in ('Floor', 'Slate', 'Glass', 'Globe'): f = np.ones(len(P))
    elif k == 'Clad': f = 1 - .10*glb.noise3(P, 7., 5)
    else: f = ((.66 + .34*a**.8) if k == 'Stone' else (.45 + .55*a**.8))*(1 - {'Stone': .07}.get(k, .04)*run)
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
print({k: len(s['F']) for k, s in S.items()}, sum(len(s['F']) for s in S.values()), 'triangles'); size = glb.write(out, name, {k: S[k] for k in LOOK if k in S}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow={'Globe': (.9, .82, .66)}); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hull.build(mason); glb.write_hull(out, name)
