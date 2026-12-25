"""Makes ButaPalace.glb: the concert and banquet hall Buta Palace, Baku; beside it the plain hull cars bump into (ButaPalaceHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ButaPalace.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; out = opt.get('out', os.path.join(here, 'ButaPalace.glb')); name = os.path.splitext(os.path.basename(out))[0]; t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
mason.rng = cw.rng = np.random.default_rng(12); bodies.SIZE.update(HeroAshlar=3.6, HeroStone=2.2, HeroPave=3.2)
import palace
PARTS = dict(sides=palace.sides, hall=palace.hall, stage=palace.stage, basin=palace.basin)
for k in [w for w in words if w != 'quick'] or PARTS: PARTS[k](); palace.flush(); print(k, round(time.time() - t0, 1), 's', flush=True)
mason.gather(); G = mason.store
print('laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=3.); print('shade', round(time.time() - t0, 1), 's')
STONE, PAVE, PANE = '../../crescent-tower/textures/stone', '../../crescent-tower/textures/pave', '../../mall-28/textures/pane'
LOOK = {'HeroAshlar': ('ashlar', 1., 0.), 'HeroStone': (STONE, 1., 0.), 'HeroPave': (PAVE, 1., 0.), 'HeroGlass': (PANE, 1., 1.), 'HeroSteel': (None, .42, .1), 'HeroConcrete': (None, .85, 0.), 'HeroWater': (None, .07, 0.), 'HeroMirror': (None, .05, .92)}
DIRT = {'HeroAshlar': .20, 'HeroStone': .16, 'HeroPave': .2, 'HeroGlass': .06, 'HeroConcrete': .2}
for k, s in G.items():                          # shade in the corners, dust, rain that ran down
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); f = .72 + .28*a if k in ('HeroGlass', 'HeroWater', 'HeroMirror') else .5 + .5*a**.8
    f = f*(1 - DIRT.get(k, .06)*glb.noise3(V*[1, 1, .18], 2., 5) - .05*glb.noise3(V, 9., 6))
    if k in ('HeroAshlar', 'HeroStone'): f = f*(1 - .18*np.exp(-np.clip(V[:, 2] - .02, 0, 99)/.5))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=(PANE,), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); palace.hull(); glb.write_hull(out, name)
