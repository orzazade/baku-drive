"""Lays the stones and writes CatholicChurch.glb, and CatholicChurchHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, church, hull
words, opt = glb.options(sys.argv); quick = 'quick' in words; t0 = time.time(); church.start()
with mason.at(shape.MID, 0, 0): church.build()
S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G = os.path.join(os.path.dirname(here), 'government-house', 'textures')      # stone and concrete pictures are those of Government House
LOOK = {'HeroStone': ('stone', .8, 1.), 'HeroStep': ('step', .55, 1.), 'HeroGlass': (None, .10, 0.), 'HeroPaint': (None, .50, 0.), 'HeroGold': (None, .30, 1.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .10*(big - .35) - .07*(small - .4)
        left *= 1 - .15*np.exp(-np.maximum(P[:, 2], 0)/.5)*(.5 + small)                                                       # splash at the foot
        left *= 1 - .20*np.clip(N[:, 2] - .85, 0, .15)/.15*(.4 + big)                                                        # dust on what lies flat
        left *= 1 - .36*np.clip((.80 - a)/.80, 0, 1)*(.55 + .9*small)
        run = np.clip(glb.noise3(P*(1, 1, .08), .45, 5)*1.8 - .62, 0, 1); left *= 1 - .20*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 40)/f)*(P[:, 2] < z) for z, f in ((33.2, 3.), (6.94, 1.), (5.97, .8), (6.69, .4)))*(abs(N[:, 2]) < .5)     # rain lines below the upper edges
        C = mason.soiled(C, np.clip(left, .2, 1.08))
    elif k == 'HeroPaint': C = C*(.62 + .38*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'CatholicChurch.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
print(out, round(glb.write(out, 'CatholicChurch', S, LOOK, G, flat=('pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hull.build(); glb.write_hull(out, 'CatholicChurch')
