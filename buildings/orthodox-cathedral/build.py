"""Lays the stones and writes MyrrhbearersCathedral.glb, and MyrrhbearersCathedralHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape, parts, hall, towers, hull
words, opt = glb.options(sys.argv); quick = 'quick' in words; t0 = time.time(); parts.start()
with mason.at(0, -shape.FRONT, 0): hall.build(); print('hall', round(time.time() - t0), 's', flush=True); towers.build()
S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G = os.path.join(os.path.dirname(here), 'government-house', 'textures')      # stone, granite and window pictures are those of Government House
LOOK = {'HeroStone': ('stone', 1., 1.), 'HeroStep': ('step', .55, 1.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .50, 0.), 'HeroPaint': (None, .50, 0.), 'HeroGold': (None, .30, 1.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .12*(big - .35) - .09*(small - .4)
        left *= 1 - .16*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.5 + small)                                                       # splash at the foot
        left *= 1 - .24*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                         # dust and soot on what looks up
        left *= 1 - .42*np.clip((.80 - a)/.80, 0, 1)*(.55 + .9*small)                                                      # soot stays in the carving
        run = np.clip(glb.noise3(P*(1, 1, .10), .50, 5)*1.8 - .60, 0, 1); left *= 1 - .24*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in ((1.3, .4), (3.3, .5), (4.4, .6), (9.9, .7), (14.2, .8), (16.6, .6), (18.9, .6), (11.7, .4), (13.4, .8), (18.0, .8)))*(abs(N[:, 2]) < .6)     # streaks below the ledges
        C = mason.soiled(C, np.clip(left, .2, 1.10))
    elif k == 'HeroPane': C = C*(.40, .36, .33)                                                                                  # by day the panes are nearly black in every photograph
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.62 + .38*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'MyrrhbearersCathedral.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
print(out, round(glb.write(out, 'MyrrhbearersCathedral', S, LOOK, G, flat=('pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hull.build(); glb.write_hull(out, 'MyrrhbearersCathedral')
