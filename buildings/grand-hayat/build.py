"""Builds one of the ten towers of Grand Hayat: the name of the file says which. GrandHayat3.glb, and GrandHayat3Hit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GrandHayat3.glb          all=<dir> builds all ten; quick: no shade in the corners, for trials"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, tower
from places import P
words, opt = glb.options(sys.argv); t0 = time.time(); bodies.SIZE['HeroStone'] = 4.5; BARE = ('HeroPaint', 'HeroSteel', 'HeroGlass')
LOOK = {'HeroPaint': (None, .55, 0.), 'HeroStone': ('tiles', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroGlass': (None, .08, .4), 'HeroSteel': (None, .07, 1.)}
for out in [os.path.join(opt['all'], k + '.glb') for k in P] if 'all' in opt else [opt.get('out', os.path.join(here, 'GrandHayat1.glb'))]:
    name = os.path.basename(out)[:-4]; mason.store.clear(); tower.lay(P[name]); S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), 'quick' in words)
    for k, s in S.items():
        V, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]
        if k in ('HeroPaint', 'HeroStone'): C = C*(.72 + .28*a)*(1 - .16*np.exp(-np.maximum(V[:, 2:], 0)/.6))*(1 - .12*(glb.noise3(V, 6., 4)[:, None] - .3)*(N[:, 2:] > .5))
        s['C'] = np.clip(C, 0, 1)
    mason.weld(); glb.count(S, 4); size = glb.write(out, name, S, LOOK, os.path.join(here, 'textures'), flat=('pane',), bare=BARE); print(name, f'{size/1e6:.2f} MB', round(time.time() - t0), 's', flush=True); tower.hull(P[name]); glb.write_hull(out, name)
