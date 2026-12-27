"""Builds the house and writes PressHouse.glb, and PressHouseHit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/PressHouse.glb [part ...]          parts: tall belts ground boxes
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, blockhouse as bh, house
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; t0 = time.time(); NAME = 'PressHouse'; bodies.SIZE.update(HeroStone=2.4, HeroStep=2.4, HeroRoof=2.4)
bh.dress(house.ORANGE, spread=((1., .4), (.985, .2), (1.015, .2), (.975, .1), (1.02, .1)), hue=.006, seed=1950, mortar=.66)
for k in parts or house.PARTS: house.PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
S = mason.store; mason.gather()
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-3.), 'in', round(time.time() - t0), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's', flush=True)
LOOK = {'HeroStone': ('../oil-university/textures/plaster', 1., 0.), 'HeroStep': ('../landmark/textures/slab', .6, 0.), 'HeroRoof': (None, .6, 0.), 'HeroPane': ('../railways-office/textures/pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .45, 0.), 'HeroGlass': (None, .08, .4)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep'):
        f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; a = np.maximum(a, .86*top)
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .10*(big - .35) - .05*(small - .4); left *= 1 - .18*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.5 + small); left *= 1 - .20*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big); left *= 1 - .30*np.clip(.74 - a, 0, 1)/.74*(.6 + .8*small)
        run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .55, 0, 1); left *= 1 - .13*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in house.RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroPaint', 'HeroRoof'): C = C*(.74 + .26*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, NAME + '.glb'))
print(out, f"{glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=('../railways-office/textures/pane',), bare=('HeroPaint', 'HeroRoof', 'HeroGlass'))/1e6:.1f} MB in", round(time.time() - t0), 's'); house.hull(); glb.write_hull(out, NAME)
