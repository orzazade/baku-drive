"""Lays the stones and writes LutheranChurch.glb, and LutheranChurchHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: tower gallery belfry spire portal sides hall apse
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, church, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
PARTS = church.PARTS
t0 = time.time()
def lay(k): PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
for k in parts or PARTS: lay(k)
S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G = os.path.join(os.path.dirname(here), 'government-house', 'textures')      # stone, roof and window pictures are those of Government House
LOOK = {'HeroStone': ('stone', 1., 1.), 'HeroStep': ('step', 1., 1.), 'HeroRoof': (None, .82, 0.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .55, 0.), 'HeroPaint': (None, .50, 0.), 'HeroGold': (None, .55, .30), 'HeroZinc': (None, .62, .15)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .12*(big - .35) - .09*(small - .4)
        left *= 1 - .20*np.exp(-np.maximum(P[:, 2], 0)/.8)*(.5 + small) - .06*np.exp(-np.maximum(P[:, 2], 0)/3.5)        # splash and hands at the foot
        left *= 1 - .30*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                        # dust and soot on what looks up
        grime = np.clip((.82 - a)/.82, 0, 1); left *= 1 - .45*grime*(.55 + .9*small)                                       # soot stays in the carving
        C = mason.soiled(C, np.clip(left, .2, 1.12))
    elif k == 'HeroRoof': big, small = glb.noise3(P, 4., 1), glb.noise3(P, .7, 2); C = C*(.50 + .50*a[:, None])*(1 - .22*(big - .3) - .16*(small - .4))[:, None]
    elif k != 'HeroPane': C = C*(.62 + .38*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'LutheranChurch.glb'))
print(out, glb.write(out, 'LutheranChurch', S, LOOK, G, flat=('pane',), bare=('HeroRoof', 'HeroWood', 'HeroPaint', 'HeroGold', 'HeroZinc'))//1000000, 'MB', 'in', round(time.time() - t0), 's')
church.hull(); glb.write_hull(out, 'LutheranChurch')
