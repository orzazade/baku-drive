"""Lays the stones and writes DramaTheatre.glb, and DramaTheatreHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, theatre
words, opt = glb.options(sys.argv); quick = 'quick' in words; some = [a for a in words if a != 'quick']
mason.TILE = 2.2; mason.TONES = np.array([theatre.SAND*q for q in (1., 1.05, .95, 1.08, .90)]); mason.TRIM = theatre.TRIMS; mason.MORTAR = theatre.SAND*.50
t0 = time.time(); theatre.build(some or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=1.6, samples=24); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('../railway-station/textures/stone', 1., 1.), 'HeroStep': ('../government-house/textures/step', 1., 1.), 'HeroPane': ('../government-house/textures/pane', 1., 1.), 'HeroWood': (None, .45, 0.), 'HeroGlass': (None, .06, 0.), 'HeroMetal': (None, .45, .0), 'HeroRoof': (None, .46, .35)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2); C = C*1.24          # the pictures are .80 light on average
        left = 1 - .12*(big - .45) - .07*(small - .45); left *= 1 - .40*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)
        streak = np.clip((glb.noise3(P*[1, 1, .12], .5, 4) - .57)/.25, 0, 1)*np.clip(1 - np.abs(N[:, 2]), 0, 1); left *= 1 - .09*streak
        left *= 1 - .18*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone'); left *= 1 - .16*np.exp(-np.clip(P[:, 2] - .1, 0, 9)/.45)*(.4 + small)
        C = mason.soiled(C, np.clip(left, .2, 1.))*np.clip(left, 1., 1.12)[:, None]
    elif k == 'HeroPane': C = C*.62
    else: C = C*(.65 + .35*a[:, None])
    if k == 'HeroRoof': C = C*(1 + .20*(glb.noise3(P*[.4, .4, 1], .9, 6) - .5) + .10*(glb.noise3(P, 7., 7) - .5))[:, None]
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 14))); out = opt.get('out', os.path.join(here, 'DramaTheatre.glb'))
print(out, round(glb.write(out, 'DramaTheatre', S, LOOK, here, ('../government-house/textures/pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
if not some: theatre.hull(); glb.write_hull(out, 'DramaTheatre')
