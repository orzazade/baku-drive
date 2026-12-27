"""Lays the stones and writes HappinessPalace.glb, and HappinessPalaceHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: corner right left top
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, palace, front, tower, glb
from mason import at
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
PARTS = dict(corner=front.corner, right=palace.right_wing, left=palace.left_wing, top=tower.top)
t0 = time.time()
with at(**palace.ROOT):
    for k in parts or PARTS: PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G = os.path.join(os.path.dirname(here), 'government-house', 'textures')      # stone, roof and window pictures are those of Government House
LOOK = {'HeroStone': ('stone', 1., 1.), 'HeroStep': ('step', 1., 1.), 'HeroRoof': ('roof', 1., 1.), 'HeroPane': ('../../happiness-palace/textures/pane', 1., 1.), 'HeroLeaf': (None, .75, 0.), 'HeroWood': (None, .50, 0.), 'HeroPaint': (None, .50, 0.), 'HeroGold': (None, .38, .75)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .09*(big - .35) - .07*(small - .4)
        left *= 1 - .20*np.exp(-np.maximum(P[:, 2], 0)/.8)*(.5 + small) - .06*np.exp(-np.maximum(P[:, 2], 0)/3.5)        # splash and hands at the foot
        left *= 1 - .30*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                        # dust and soot on what looks up
        grime = np.clip((.82 - a)/.82, 0, 1); left *= 1 - .40*grime*(.55 + .9*small)                                       # soot stays in the carving
        C = C*palace.UP if k == 'HeroStone' else C; C = mason.soiled(C, np.clip(left, .2, 1.12))
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.62 + .38*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'HappinessPalace.glb'))
print(out, glb.write(out, 'HappinessPalace', S, LOOK, G, flat=('../../happiness-palace/textures/pane',))//1000000, 'MB', 'in', round(time.time() - t0), 's')
palace.hull(); glb.write_hull(out, 'HappinessPalace')
