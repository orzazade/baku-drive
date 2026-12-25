"""Makes the fountain before the lower station of the funicular: BahramGur.glb, and beside it the plain hull cars bump into (BahramGurHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BahramGur.glb
For trials: quick (no shade in the corners), fine=.6 (coarser clay), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, cladding, group, basin
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'BahramGur'; out = opt.get('out', os.path.join(here, name + '.glb')); group.FINE = float(opt.get('fine', 1)); t0 = time.time()
mason.rng = np.random.default_rng(1959); cladding.reseed(1959); basin.basin(); group.group(); mason.gather(); G = mason.store; print('laid', sum(len(s['F']) for s in G.values()), 'triangles', round(time.time() - t0), 's', flush=True)
ao = glb.shade(G, opt.get('gpu'), quick, reach=1.2); print('shade', round(time.time() - t0), 's')
LOOK = {'HeroBronze': ('bronze', 1., 1.), 'HeroScale': ('scale', 1., 1.), 'HeroStone': ('../../absheron-hotel/textures/stone', 1., 1.), 'HeroWater': ('water', 1., 1.), 'HeroPaint': (None, .45, .3)}
for k, s in G.items():                          # shade in the corners; rain washes the top pale, hollows stay dark
    a = np.clip(ao[k], 0, 1); V, N = s['V'].astype(float), s['N']
    if k in ('HeroBronze', 'HeroScale'): f = (.30 + .70*a**.9)*(1 + .24*np.clip(N[:, 2], -1, 1) - .22*glb.noise3(V*[1, 1, .35], .55, 5)); f = f*(1 - .35*np.exp(-np.clip(V[:, 2] - .06, 0, 9)/.10))
    elif k == 'HeroWater': f = .55 + .45*a
    else: f = (.45 + .55*a**.8)*(1 - .16*glb.noise3(V, 1.7, 5))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 8))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), bare=['HeroPaint']); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); basin.hull(); glb.write_hull(out, name)
