"""Builds one piece of the relief wall: the name of the file says which. ReliefWall3.glb, and ReliefWall3Hit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/ReliefWall3.glb          all=<dir> builds all nine; quick: no shade in the corners, for trials"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, wall
from places import P
words, opt = glb.options(sys.argv); t0 = time.time(); bodies.SIZE.update(HeroStone=2.4, HeroStep=1.)
LOOK = {'HeroPaint': (None, .6, .3), 'HeroStone': ('cast', 1., 0.), 'HeroStep': ('mosaic', 1., 0.)}
for out in [os.path.join(opt['all'], k + '.glb') for k in P] if 'all' in opt else [opt.get('out', os.path.join(here, 'ReliefWall1.glb'))]:
    name = os.path.basename(out)[:-4]; mason.store.clear(); wall.lay(P[name]); S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=1.0)
    for k, s in S.items():
        V, C, a = s['V'].astype(float), s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]; C = C*(.45 + .55*a)*(1 - .25*np.exp(-np.maximum(V[:, 2:], 0)/.35))*(.93 + .14*glb.noise3(V*[1, 1, .4], 1.1, 4)[:, None]); s['C'] = np.clip(C, 0, 1)
    wall.shear(); mason.weld(); glb.count(S, 4); size = glb.write(out, name, S, LOOK, os.path.join(here, 'textures'), bare=('HeroPaint',)); print(name, f'{size/1e6:.2f} MB', round(time.time() - t0), 's', flush=True); wall.hull(P[name]); glb.write_hull(out, name)
