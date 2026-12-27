"""Builds and writes Philharmonic.glb, and PhilharmonicHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: ground drum dome attic towers back wings pavilion gallery garden yard
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts), who=<file.npz> (which function made each triangle)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, hall, land, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
t0 = time.time(); hall.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(floor=-11.), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G = '../../government-house/textures/'      # the window pictures are those of Government House
LOOK = {'HeroStone': ('plaster', 1., 1.), 'HeroStep': ('granite', 1., 1.), 'HeroPane': (G + 'pane', 1., 1.), 'HeroRoof': (None, .52, .25), 'HeroWood': (None, .44, 0.), 'HeroPaint': (None, .50, 0.), 'HeroGold': (None, .30, .85)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    f = s['F']; hid = a < .06; lit = np.zeros(len(a)); np.maximum.at(lit, f.ravel(), np.repeat(a[f].max(1), 3)); a = np.where(hid, np.where(lit < .06, .75, lit), a)      # a corner that sits inside another stone must not darken the face we see
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 5., 1), glb.noise3(P, .8, 2); left = 1 - .10*(big - .35) - .06*(small - .4)
        low = np.maximum(P[:, 2] - land.land(P[:, 0], P[:, 1]), 0)                                             # the street falls to the back
        left *= 1 - .15*np.exp(-low/.35)*(.4 + small)*(k == 'HeroStone')                                                   # splash at the foot
        left *= 1 - .24*np.clip(N[:, 2] - .5, 0, 1)*2*(.45 + .25*big + .45*small)*(k == 'HeroStone')                                        # dust and soot on what looks up
        grime = np.clip((.80 - a)/.80, 0, 1); left *= 1 - .42*grime*(.55 + .9*small)                                       # soot stays in corners and carving
        C = mason.soiled(C, np.clip(left, .2, 1.1))
    elif k == 'HeroPane': C = C*.62                                              # on the photographs the rooms are dark by day
    elif k == 'HeroWood': C = C*(.70 + .30*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
if 'who' in opt: np.savez(opt['who'], who=np.concatenate([S[k]['W'] for k in LOOK if k in S]), names=mason.makers)
out = opt.get('out', os.path.join(here, 'Philharmonic.glb'))
print(out, glb.write(out, 'Philharmonic', S, LOOK, os.path.join(here, 'textures'), flat=(G + 'pane', 'granite'))//1000000, 'MB', 'in', round(time.time() - t0), 's')
hall.hull(); glb.write_hull(out, 'Philharmonic')
