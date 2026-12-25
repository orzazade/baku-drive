"""Writes NizamiMuseum.glb, and NizamiMuseumHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), clay=.7 (coarser statues), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, museum, statues, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
statues.FINE = float(opt.get('clay', 1)); t0 = time.time(); museum.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('plaster', 1., 0.), 'HeroStep': ('step', 1., 0.), 'HeroRoof': ('roof', 1., 0.), 'HeroTile': ('tile', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroShop': ('shop', 1., 0.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .48, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .07*(big - .35) - .05*(small - .4)
        left *= 1 - .16*np.exp(-np.maximum(P[:, 2], 0)/.55)*(.5 + small)                                                  # splash and hands at the foot
        left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                                                              # dust on what looks up
        left *= 1 - .20*np.clip(.62 - a, 0, 1)/.62*(.6 + .8*small)                                                          # soot in the corners
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroWood', 'HeroTile'): C = C*(.72 + .28*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'NizamiMuseum.glb'))
print(out, round(glb.write(out, 'NizamiMuseum', S, LOOK, os.path.join(here, 'textures'), flat=('pane', 'shop'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
museum.hull(); glb.write_hull(out, 'NizamiMuseum')
