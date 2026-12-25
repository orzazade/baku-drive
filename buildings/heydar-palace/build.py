"""Lays the plates and writes HeydarPalace.glb, and HeydarPalaceHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, palace
words, opt = glb.options(sys.argv); quick = 'quick' in words; some = [a for a in words if a != 'quick']
t0 = time.time(); palace.build(some or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.8, samples=24); print('shade', round(time.time() - t0), 's')

other = '../../government-house/textures/'
LOOK = {'HeroStone': ('slab', 1., 1.), 'HeroClay': ('clay', 1., 1.), 'HeroStep': (other + 'step', 1., 1.), 'HeroHall': ('hall', 1., 1.), 'HeroPane': (other + 'pane', 1., 1.), 'HeroMetal': (None, .42, 0.), 'HeroRoof': (None, .46, .35), 'HeroCanopy': (None, .12, 0.), 'HeroGlass': (None, .05, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroClay', 'HeroStep'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2); C = C*(1.17 if k != 'HeroStep' else 1.25)          # the pictures are .86 and .80 light on average
        left = 1 - .10*(big - .45) - .07*(small - .45); left *= 1 - .34*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)
        streak = np.clip((glb.noise3(P*[1, 1, .10], .45, 4) - .58)/.25, 0, 1)*np.clip(1 - np.abs(N[:, 2]), 0, 1); left *= 1 - .10*streak*(k == 'HeroStone')
        left *= 1 - .14*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big); left *= 1 - .16*np.exp(-np.clip(P[:, 2] - .1, 0, 9)/.45)*(.4 + small)
        C = mason.soiled(C, np.clip(left, .2, 1.))*np.clip(left, 1., 1.1)[:, None]
    elif k not in ('HeroHall', 'HeroPane'): C = C*(.65 + .35*a[:, None])
    if k == 'HeroRoof': C = C*(1 + .22*(glb.noise3(P*[1, .25, 1], .9, 6) - .5) + .10*(glb.noise3(P, 7., 7) - .5))[:, None]
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 14))); out = opt.get('out', os.path.join(here, 'HeydarPalace.glb'))
print(out, round(glb.write(out, 'HeydarPalace', S, LOOK, os.path.join(here, 'textures'), (other + 'pane', 'hall'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if not some: palace.hull(); glb.write_hull(out, 'HeydarPalace')
