"""Makes the school by the Dernegul metro: LandauSchool.glb, and beside it the plain hull cars bump into (LandauSchoolHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/LandauSchool.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, school
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'LandauSchool'; out = opt.get('out', os.path.join(here, name + '.glb')); t0 = time.time()
mason.rng = np.random.default_rng(990)
for k in [w for w in words if w != 'quick'] or school.PARTS: school.lay(k); print(k, round(time.time() - t0), 's', flush=True)
mason.gather(); G = mason.store; print('laid', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=4.); print('shade', round(time.time() - t0), 's')
ROOF = '../../absheron-hotel/textures/roof'
LOOK = {'HeroPlaster': ('plaster', 1., 1.), 'HeroTile': ('tile', 1., 1.), 'HeroGlass': ('pane', 1., 1.), 'HeroRoof': (ROOF, 1., 1.), 'HeroFrame': (None, .45, .25), 'HeroSteel': (None, .46, .45), 'HeroPaint': (None, .55, .0)}
DIRT = {'HeroPlaster': .10, 'HeroTile': .11, 'HeroRoof': .30, 'HeroFrame': .20, 'HeroSteel': .16, 'HeroPaint': .06}
for k, s in G.items():                          # shade in the corners, dust, damp at the foot
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float)
    if k == 'HeroGlass': f = .70 + .30*a
    else:
        f = (.42 + .58*a**.8)*(1 - DIRT[k]*glb.noise3(V*[1, 1, .22], 2.4, 5) - .05*glb.noise3(V, 11., 6))
        if k in ('HeroPlaster', 'HeroTile'): f = f*(1 - .20*np.exp(-np.clip(V[:, 2], 0, 99)/.40)*(.4 + .6*glb.noise3(V, .8, 8)))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 12))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); school.hull(); glb.write_hull(out, name)
