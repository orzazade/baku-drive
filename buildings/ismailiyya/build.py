"""Lays the stones and writes Ismailiyya.glb, and IsmailiyyaHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: front sides roof
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts), who=<file.npz> (which function made each triangle)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, palace, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
t0 = time.time(); palace.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G = '../../government-house/textures/'      # stone, roof and window pictures are those of Government House; the tiles are this house's own
LOOK = {'HeroStone': (G + 'stone', 1., 1.), 'HeroStep': (G + 'step', 1., 1.), 'HeroRoof': (G + 'roof', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroTile': ('tile', 1., 1.), 'HeroWood': (None, .48, 0.), 'HeroPaint': (None, .52, 0.), 'HeroGold': (None, .36, .8), 'HeroBronze': (None, .45, .6), 'HeroLeaf': (None, .75, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .10*(big - .35) - .08*(small - .4)
        left *= 1 - .22*np.exp(-np.maximum(P[:, 2], 0)/.8)*(.5 + small) - .10*np.exp(-np.maximum(P[:, 2], 0)/3.5)        # splash and hands at the foot
        left *= 1 - .30*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                        # dust and soot on what looks up
        grime = np.clip((.82 - a)/.82, 0, 1); left *= 1 - .50*grime*(.55 + .9*small)                                       # soot stays in the carving
        up = np.clip((P[:, 2] - 7.)/3., 0, 1)[:, None]; C = C*(np.array([.90, .89, .86])*(1 - up) + np.array([1., .98, .92])*up)             # greyer from the street below, warm above
        C = mason.soiled(C, np.clip(left, .2, 1.12))
    elif k in ('HeroWood', 'HeroTile'): C = C*(.70 + .30*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
if 'who' in opt: np.savez(opt['who'], who=np.concatenate([S[k]['W'] for k in LOOK if k in S]), names=mason.makers)
out = opt.get('out', os.path.join(here, 'Ismailiyya.glb'))
print(out, glb.write(out, 'Ismailiyya', S, LOOK, os.path.join(here, 'textures'), flat=('pane', 'tile'))//1000000, 'MB', 'in', round(time.time() - t0), 's')
palace.hull(); glb.write_hull(out, 'Ismailiyya')
