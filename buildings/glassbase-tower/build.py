"""Writes GlassbaseTower.glb, and GlassbaseTowerHit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GlassbaseTower.glb [quick]          quick: no shade in the corners"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, house
words, opt = glb.options(sys.argv); quick = 'quick' in words; t0 = time.time(); NAME = 'GlassbaseTower'; bodies.SIZE.update(HeroStone=2.4, HeroStep=2.4, HeroWood=1.5)
house.lay()
S = mason.store; mason.gather(); S['Glazing'] = S.pop('HeroPane'); ao = glb.shade(S, opt.get('gpu'), quick)
LOOK = {'HeroStone': ('finance-ministry/textures/stone', 1., 0.), 'HeroPaint': (None, .45, 0.), 'HeroRoof': (None, .5, .2), 'HeroMetal': (None, .42, .5), 'Glazing': ('grand-hayat/textures/pane', 1., 1.), 'Glass': (None, .08, 0.)}
assert set(S) <= set(LOOK), f'no look for {set(S) - set(LOOK)}'
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]
    if k in ('HeroStone', 'HeroStep', 'HeroPaint', 'HeroRoof', 'HeroMetal'): C = C*(.70 + .30*a)*(1 - .18*np.exp(-np.maximum(P[:, 2:], 0)/.5))*(1 - .12*(glb.noise3(P, 5., 3)[:, None] - .2)*(N[:, 2:] > .4))*(.96 + .08*glb.noise3(P, 2.4, 5)[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 6); out = opt.get('out', os.path.join(here, NAME + '.glb')); bare = [k for k, v in LOOK.items() if v[0] is None]
print(out, f"{glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, os.path.dirname(here), flat=('grand-hayat/textures/pane',), bare=bare)/1e6:.1f} MB in", round(time.time() - t0), 's'); house.hull(); glb.write_hull(out, NAME)
