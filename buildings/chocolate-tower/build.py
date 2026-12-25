"""Makes ChocolateTower.glb: tall house of flats with striped end walls, shops and a garden on its garages, Baku; beside it the plain hull cars bump into (ChocolateTowerHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ChocolateTower.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; out = opt.get('out', os.path.join(here, 'ChocolateTower.glb')); name = os.path.splitext(os.path.basename(out))[0]; t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
mason.rng = cw.rng = np.random.default_rng(77); bodies.SIZE.update(HeroTile=3., HeroPlaster=4., HeroPave=3.2)
import tower, foot
PARTS = dict(avenue=tower.avenue, south=tower.south, north=tower.north, garden_side=tower.garden, second=tower.second, far=tower.far, crown=tower.crown, letters=tower.letters, core=tower.core, shops=foot.shops, garages=foot.garages, garden=foot.garden)
for k in [w for w in words if w != 'quick'] or PARTS: PARTS[k](); tower.flush(); print(k, round(time.time() - t0, 1), 's', flush=True)
mason.gather(); G = mason.store
print('laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=3.); print('shade', round(time.time() - t0, 1), 's')
PAVE, PANE = '../../crescent-tower/textures/pave', '../../mall-28/textures/pane'
LOOK = {'HeroTile': ('clad', 1., 0.), 'HeroPlaster': ('plaster', 1., 0.), 'HeroGlass': (PANE, 1., 1.), 'HeroRail': (None, .14, 0.), 'HeroSteel': (None, .45, .1), 'HeroConcrete': (None, .88, 0.), 'HeroPave': (PAVE, 1., 0.), 'HeroGreen': (None, .95, 0.), 'HeroSail': (None, .7, 0.)}
DIRT = {'HeroTile': .22, 'HeroPlaster': .13, 'HeroGlass': .08, 'HeroRail': .12, 'HeroConcrete': .2, 'HeroPave': .2, 'HeroGreen': .3}
for k, s in G.items():                          # shade in the corners, dust, rain that ran down
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); f = .72 + .28*a if k in ('HeroGlass', 'HeroRail') else .5 + .5*a**.8
    f = f*(1 - DIRT.get(k, .06)*glb.noise3(V*[1, 1, .16], 2.2, 5) - .05*glb.noise3(V, 9., 6))
    if k in ('HeroTile', 'HeroPlaster', 'HeroConcrete'): f = f*(1 - .16*np.exp(-np.clip(V[:, 2] - .02, 0, 99)/.6))
    if k == 'HeroTile': warm = glb.noise3(V*[1, 1, .7], 1.4, 21)[:, None]; s['C'] = s['C']*(1 + (warm - .5)*[.10, .0, -.08])          # the copper colour is never quite the same
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=(PANE,), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); foot.hull() if hasattr(foot, 'hull') else None; glb.write_hull(out, name)
