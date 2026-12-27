"""Lays the stones and writes MaidenTower.glb, and MaidenTowerHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, tower
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
t0 = time.time(); tower.build(parts or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.2, samples=32); print('shade', round(time.time() - t0), 's')

DAY = np.array([2.17, 2.215, 2.25])            # how light the stone is in truth: README.md, "Colour"

LOOK = {'HeroStone': ('worn', 1., 1.), 'HeroDressed': ('dressed', 1., 1.), 'HeroPave': ('rock', 1., 1.), 'HeroRock': ('worn', 1., 1.), 'HeroWood': ('plank', 1., 1.), 'HeroIron': (None, .5, .3), 'HeroGlass': (None, .08, 0.), 'HeroLeaf': (None, .75, 0.), 'HeroGlobe': (None, .25, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroDressed', 'HeroPave', 'HeroRock'):
        big, small = glb.noise3(P, 5., 1), glb.noise3(P*[1, 1, .45], .8, 2); fine = glb.noise3(P, .22, 3); z = P[:, 2]
        C = C*1.60*DAY                                           # the pictures are .62 light on average
        left = 1 - .26*(big - .45) - .22*(small - .45) - .20*(fine - .5)
        left *= 1 - .40*np.clip((.75 - a)/.75, 0, 1)*(.6 + .8*small)                                                                 # dirt where little light gets in
        soot = np.clip((.62*glb.noise3(P*[1, 1, .4], 1.9, 4) + .24*fine + .14*glb.noise3(P, .09, 6) - .50)/.16, 0, 1)*(.25 + .75*np.clip((z - 7)/6, 0, 1)); left *= 1 - .20*soot      # dark lichen, most of it up on the ribs
        foot = np.exp(-np.maximum(z + .5, 0)/1.6)*(k != 'HeroPave'); left *= 1 - .10*foot*small
        C = mason.soiled(C, np.clip(left, .15, 1.2)); warm = np.clip((glb.noise3(P, 2.6, 5) - .55)/.3, 0, 1)[:, None]; C = C*(1 + warm*np.array([.05, 0., -.11]))           # ochre patches
    elif k in ('HeroWood', 'HeroIron', 'HeroLeaf'): C = C*(.7 + .3*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, 'MaidenTower.glb'))
print(out, round(glb.write(out, 'MaidenTower', S, LOOK, os.path.join(here, 'textures'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
tower.hull(); glb.write_hull(out, 'MaidenTower')
