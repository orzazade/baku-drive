"""Writes SlavicUniversity.glb, and SlavicUniversityHit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/SlavicUniversity.glb [quick]          quick: no shade in the corners"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, house
words, opt = glb.options(sys.argv); quick = 'quick' in words; t0 = time.time(); NAME = 'SlavicUniversity'; bodies.SIZE.update(HeroStone=2.4, HeroStep=2.4, HeroWood=1.5)
house.lay()
S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), quick)
LOOK = {'HeroRoof': (None, 0.5, 0.2), 'HeroStep': ('president-office/textures/granite', 1.0, 0.0), 'HeroStone': ('finance-ministry/textures/stone', 1.0, 0.0), 'HeroPaint': (None, 0.45, 0.0), 'HeroMetal': (None, 0.38, 0.6), 'Glazing': (None, 0.09, 0.35), 'Glass': (None, 0.08, 0.0), 'Lamp': (None, 0.4, 0.0), 'HeroPane': ('grand-hayat/textures/pane', 1.0, 1.0), 'HeroPoster': ('slavic-university/textures/mosaic', 1.0, 0.0)}
assert set(S) <= set(LOOK), f'no look for {set(S) - set(LOOK)}'
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]
    if k in ('HeroStone', 'HeroStep', 'HeroPaint', 'HeroRoof', 'HeroMetal'): C = C*(.70 + .30*a)*(1 - .18*np.exp(-np.maximum(P[:, 2:], 0)/.5))*(1 - .12*(glb.noise3(P, 5., 3)[:, None] - .2)*(N[:, 2:] > .4))*(.96 + .08*glb.noise3(P, 2.4, 5)[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 6); out = opt.get('out', os.path.join(here, NAME + '.glb')); bare = [k for k, v in LOOK.items() if v[0] is None]
print(out, f"{glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, os.path.dirname(here), flat=('grand-hayat/textures/pane', 'slavic-university/textures/mosaic'), bare=bare)/1e6:.1f} MB in", round(time.time() - t0), 's'); house.hull(); glb.write_hull(out, NAME)
