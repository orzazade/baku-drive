"""Writes CityHall.glb, and CityHallHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), clay=.7 (coarser carvings), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, hall, baroque, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
baroque.FINE = float(opt.get("clay", 1)); t0 = time.time(); hall.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
before = {k: s['J'].copy() for k, s in S.items()}
for k, a, n in baroque.laid: S[k]['J'][a:a + n] = True                        # the feet of the carvings stay whole: they dip in and out of the wall
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
for k, j in before.items(): S[k]['J'] = j
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('stone', 1., 0.), 'HeroBrick': ('brick', 1., 0.), 'HeroRoof': ('roof', 1., 0.), 'HeroZinc': (None, .46, 0.), 'HeroStep': ('step', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.), 'HeroLeaf': (None, .66, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroBrick', 'HeroStep', 'HeroRoof', 'HeroZinc'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .07*(big - .35) - .05*(small - .4)
        left *= 1 - .16*np.exp(-np.maximum(P[:, 2], 0)/.55)*(.5 + small)                                                  # splash and hands at the foot
        left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                                                              # dust on what looks up
        left *= 1 - .52*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k in ('HeroStone', 'HeroBrick'):                                                                                  # streaks where rain runs off the ledges
            run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .44*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in ((3.1, .9), (7.2, .8), (12.5, .7), (17.2, .6), (23.9, .5)))*(abs(N[:, 2]) < .6)
        left *= {'HeroStone': .84, 'HeroRoof': .66, 'HeroZinc': .74}.get(k, 1.)                                                # as grey as in the photograph, by numbers from the game's own picture
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.72 + .28*a[:, None])
    elif k == 'HeroLeaf': C = C*(.50 + .50*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'CityHall.glb'))
print(out, round(glb.write(out, 'CityHall', S, LOOK, os.path.join(here, 'textures'), flat=('pane',), bare=('HeroLeaf', 'HeroPaint'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hall.hull(); glb.write_hull(out, 'CityHall')
