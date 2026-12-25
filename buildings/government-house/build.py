"""Lays the stones and writes GovernmentHouse.glb, and GovernmentHouseHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts), who=<file.npz> (which function made each triangle)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, house, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
t0 = time.time(); house.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('stone', 1., 1.), 'HeroStep': ('step', 1., 1.), 'HeroRoof': ('roof', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .48, 0.), 'HeroPaint': (None, .52, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 7., 1), glb.noise3(P, 1.1, 2); left = 1 - .13*(big - .35) - .09*(small - .4)
        left *= 1 - .20*np.exp(-np.maximum(P[:, 2], 0)/.9)*(.5 + small) - .06*np.exp(-np.maximum(P[:, 2], 0)/4)          # splash and hands at the foot
        left *= 1 - .20*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                        # dust on what looks up
        grime = np.clip((.80 - a)/.80, 0, 1); left *= 1 - .42*grime*(.55 + .9*small)
        C = mason.soiled(C, np.clip(left, .2, 1.12))
    elif k == 'HeroWood': C = C*(.75 + .25*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
if 'who' in opt: np.savez(opt['who'], who=np.concatenate([S[k]['W'] for k in LOOK if k in S]), names=mason.makers)
out = opt.get('out', os.path.join(here, 'GovernmentHouse.glb'))
print(out, glb.write(out, 'GovernmentHouse', S, LOOK, os.path.join(here, 'textures'), flat=('pane',))//1000000, 'MB', 'in', round(time.time() - t0), 's')
house.hull(); glb.write_hull(out, 'GovernmentHouse')
