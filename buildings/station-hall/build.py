"""Lays the stones and writes StationHall.glb, and StationHallHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, hall
words, opt = glb.options(sys.argv); quick = 'quick' in words; some = [a for a in words if a != 'quick']
mason.TILE = 2.2; mason.TONES = np.array([hall.SAND*q for q in (1., 1.06, .95, 1.12, .88)]); mason.TRIM = hall.SAND*1.1; mason.MORTAR = hall.SAND*.45
t0 = time.time(); hall.build(some or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.6, samples=24); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('stone', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroPanel': (None, .50, .0), 'HeroMetal': (None, .45, .3), 'HeroRoof': (None, .85, .0), 'HeroLamp': (None, .4, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k == 'HeroStone':
        big, small, fine = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2), glb.noise3(P, .24, 3); C = C*1.24                    # the picture is .80 light on average; more than 1 in a corner would cut the red off and turn the stone green
        left = 1 - .20*(big - .45) - .10*(small - .45) - .07*(fine - .5); left *= 1 - .42*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)   # dirt where little light gets in
        streak = np.clip((glb.noise3(P*[1, 1, .14], .5, 4) - .56)/.25, 0, 1)*np.clip(1 - np.abs(N[:, 2]), 0, 1); left *= 1 - .11*streak
        left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big); left *= 1 - .22*np.exp(-np.clip(P[:, 2] - .1, 0, 9)/.45)*(.4 + small)      # dust on tops, splashes at the foot
        C = mason.soiled(C, np.clip(left, .2, 1.))*np.clip(left, 1., 1.15)[:, None]
    elif k == 'HeroPanel':                                                    # rain draws thin grey lines down the white metal, dust lies on what looks up
        streak = np.clip((glb.noise3(P*[1, 1, .10], .28, 4) - .55)/.25, 0, 1)*np.clip(1 - np.abs(N[:, 2]), 0, 1); left = (1 - .07*(glb.noise3(P, 7., 1) - .4))*(1 - .09*streak)*(1 - .16*np.clip(N[:, 2], 0, 1))*(.62 + .38*a); C = mason.soiled(C, np.clip(left, .2, 1.))
    else: C = C*(.7 + .3*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 14))); out = opt.get('out', os.path.join(here, 'StationHall.glb'))
print(out, round(glb.write(out, 'StationHall', S, LOOK, os.path.join(here, 'textures'), ('pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if not some: hall.hull(); glb.write_hull(out, 'StationHall')
