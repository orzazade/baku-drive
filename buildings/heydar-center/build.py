"""Lays the skin, the glass and the terraces and writes HeydarCenter.glb, and HeydarCenterHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, skin, edges
try: import plaza
except ImportError: plaza = None
words, opt = glb.options(sys.argv); quick = 'quick' in words
t0 = time.time(); skin.skins(); skin.fold_edges(); done = edges.edges(); plaza and plaza.build(done); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=6., samples=32); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroSkin': ('skin', 1., 1.), 'HeroGlass': ('rooms', 1., 1.), 'HeroFrame': (None, .45, .6), 'HeroPave': ('pave', 1., 1.), 'HeroConcrete': ('concrete', 1., 1.), 'HeroGranite': (None, .22, 0.), 'HeroLawn': ('lawn', 1., 1.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroSkin', 'HeroPave', 'HeroConcrete'):
        side = np.arctan2(P[:, 1], P[:, 0])*60; steep = np.clip(1.1 - np.abs(N[:, 2]), 0, 1); streak = glb.noise3(np.stack([P[:, 0], P[:, 1], P[:, 2]*.08], 1), .45, 4); big, small = glb.noise3(P, 9., 1), glb.noise3(P*[1, 1, .4], 1.3, 2)
        left = 1 - .035*(big - .5) - .03*(small - .5) - .10*steep*np.clip((streak - .60)/.25, 0, 1)                                    # rain draws thin grey lines down the steep parts
        left *= 1 - .22*np.clip((.7 - a)/.7, 0, 1)*(.6 + .8*small) - .10*np.exp(-np.maximum(P[:, 2], 0)/.5)*small*(k == 'HeroSkin')     # dust where little light gets in, and just over the ground
        C = mason.soiled(C, np.clip(left, .2, 1.1))
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, 'HeydarCenter.glb'))
print(out, round(glb.write(out, 'HeydarCenter', S, LOOK, os.path.join(here, 'textures'), flat=('rooms',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if plaza: plaza.hull(done); glb.write_hull(out, 'HeydarCenter')
