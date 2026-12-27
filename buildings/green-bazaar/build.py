"""Writes GreenBazaar.glb, and GreenBazaarHit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/GreenBazaar.glb [part ...]          parts: front sides roof core liner; quick: no shade in the corners"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, market
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; t0 = time.time(); NAME = 'GreenBazaar'; bodies.SIZE.update(HeroStone=2.4, HeroStep=2.4)
for k in parts or market.PARTS: market.PARTS[k]()
S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), quick)
LOOK = {'HeroStone': ('../president-office/textures/granite', 1., 0.), 'HeroStep': ('../landmark/textures/slab', 1., 0.), 'HeroPaint': (None, .42, 0.), 'HeroGlass': (None, .06, .55), 'HeroPane': ('textures/pane', 1., 1.), 'HeroGlow': (None, .4, 0.), 'HeroLeaf': (None, .85, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]
    if k in ('HeroStone', 'HeroStep', 'HeroPaint'): C = C*(.82 + .18*a)*(1 - .16*np.exp(-np.maximum(P[:, 2:], 0)/.5))*(1 - .14*(glb.noise3(P, 5., 3)[:, None] - .2)*(N[:, 2:] > .4))
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 6); out = opt.get('out', os.path.join(here, NAME + '.glb')); bare = ('HeroPaint', 'HeroGlass', 'HeroGlow', 'HeroLeaf')
print(out, f"{glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=('textures/pane',), glow={'HeroGlow': (.10, .30, .02)}, bare=bare)/1e6:.1f} MB in", round(time.time() - t0), 's'); market.hull(); glb.write_hull(out, NAME)
