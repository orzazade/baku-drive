"""Writes MayMetro.glb, XetaiMetro.glb, NizamiMetro.glb and MayPorch.glb, and beside each <name>Hit.glb (what cars and people bump into).
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/MayMetro.glb [only=<name>] [quick]          the others go beside it. quick: no shade in the corners"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, halls
words, opt = glb.options(sys.argv); quick = 'quick' in words; t0 = time.time(); bodies.SIZE.update(HeroStone=2.4, HeroStep=2.4, Marble=2.4); folder = os.path.dirname(os.path.abspath(opt.get('out', os.path.join(here, 'x'))))
LOOK = {'HeroStep': ('president-office/textures/granite', 1., 0.), 'HeroStone': ('finance-ministry/textures/stone', 1., 0.), 'Marble': ('president-office/textures/marble', 1., 0.), 'Hall': ('sahil-gate/textures/hall', 1., 0.), 'HeroPaint': (None, .5, 0.), 'HeroRoof': (None, .5, .2), 'HeroMetal': (None, .4, .6), 'Glass': (None, .08, 0.), 'Lamp': (None, .4, 0.)}
for name, make in halls.MODELS.items():
    if opt.get('only', name) != name: continue
    mason.store.clear(); mason.hull.clear(); mason.makers.clear(); mason.weigh.clear()
    make(); S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), quick); assert set(S) <= set(LOOK), f'no look for {set(S) - set(LOOK)}'
    for k, s in S.items():
        P, C, a = s['V'].astype(float), s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]
        if k not in ('Glass', 'Lamp', 'Hall'): C = C*(.70 + .30*a)*(1 - .14*np.exp(-np.maximum(P[:, 2:], 0)/.5))*(.96 + .08*glb.noise3(P, 2.4, 5)[:, None])
        s['C'] = np.clip(C, 0, 1)
    mason.weld(); glb.count(S, 6); out = os.path.join(folder, name + '.glb'); bare = [k for k, v in LOOK.items() if v[0] is None]
    print(out, f"{glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.dirname(here), flat=('sahil-gate/textures/hall',), bare=bare)/1e6:.1f} MB in", round(time.time() - t0), 's'); halls.hull(name); glb.write_hull(out, name)
