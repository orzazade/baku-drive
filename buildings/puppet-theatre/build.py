"""Builds and writes PuppetTheatre.glb, and PuppetTheatreHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: walls plinth slabs parapet roofs steps
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts), fine=1.6 (coarser carving)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, baroque, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; baroque.FINE = float(opt.get('fine', 1))
import hall
t0 = time.time(); hall.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(floor=-3.), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('../philharmonic/textures/plaster', 1., 1.), 'HeroStep': ('../city-hall/textures/stone', 1., 1.), 'HeroPane': ('../government-house/textures/pane', 1., 1.), 'HeroRoof': (None, .50, .35), 'HeroWood': (None, .40, 0.), 'HeroPaint': (None, .45, .2)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    f = s['F']; hid = a < .06; lit = np.zeros(len(a)); np.maximum.at(lit, f.ravel(), np.repeat(a[f].max(1), 3)); a = np.where(hid, np.where(lit < .06, .75, lit), a)      # a corner that sits inside another stone must not darken the face we see
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 4., 1), glb.noise3(P, .7, 2); left = 1 - .07*(big - .35) - .05*(small - .4)
        left *= 1 - .22*np.exp(-np.maximum(P[:, 2], 0)/.35)*(.4 + small)*(k == 'HeroStep')                                                   # splash at the foot
        left *= 1 - .28*np.clip(N[:, 2] - .5, 0, 1)*2*(.45 + .25*big + .45*small)*(k == 'HeroStone')                                        # dust and soot on what looks up
        left *= 1 - .20*np.clip(glb.noise3(P*[1, 1, .45], .9, 5) - .45, 0, 1)*2*(k == 'HeroStep')                                       # damp and wear in the slabs
        grime = np.clip((.80 - a)/.80, 0, 1); left *= 1 - .40*grime*(.55 + .9*small)                                       # soot stays in corners and carving
        C = mason.soiled(C, np.clip(left, .2, 1.1))
    elif k == 'HeroWood': C = C*(.70 + .30*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'PuppetTheatre.glb'))
print(out, round(glb.write(out, 'PuppetTheatre', S, LOOK, here, flat=('../government-house/textures/pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hall.hull(); glb.write_hull(out, 'PuppetTheatre')
