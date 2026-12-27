"""Writes FourSeasons.glb, and FourSeasonsHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: walls towers rings ground roofs domes wing
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, house, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
t0 = time.time(); house.build(parts or None); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles', flush=True)
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's', flush=True)

LOOK = {'HeroStone': ('../../city-hall/textures/stone', 1., 0.), 'HeroStep': ('../../city-hall/textures/step', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroRoof': (None, .62, 0.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.), 'HeroGlow': (None, .5, 0.), 'HeroLeaf': (None, .7, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    f = s['F']; lit = np.zeros(len(a)); np.maximum.at(lit, f.ravel(), np.repeat(a[f].max(1), 3)); a = np.where(a < .06, np.where(lit < .06, .75, lit), a)      # a corner inside another stone must not darken the face we see
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); up = abs(N[:, 2]) < .6; left = 1 - .06*(big - .35) - .05*(small - .4)
        if k == 'HeroStone':
            left *= 1 - .13*np.exp(-np.maximum(P[:, 2], 0)/.55)*(.5 + small)                                                    # splash at the foot
            left *= 1 - .24*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                                                             # dust on what looks up
            left *= 1 - .30*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
            run = np.clip(glb.noise3(P*(1, 1, .10), .5, 5)*1.8 - .55, 0, 1)                                                      # streaks below the ledges
            left *= 1 - .20*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f_)*(P[:, 2] < z) for z, f_ in ((11.0, .9), (18.7, .9), (31.0, .7), (33.9, .5), (41., 1.2)))*up
            left *= .84; C = C*np.array([.965, 1., 1.15])                                                                          # greyer: the game's own picture beside the photograph of 2019, red to blue 1.73 there, 1.36 on the photo
            C = mason.soiled(C, np.clip(left, .25, 1.05))
        elif k == 'HeroRoof':                                                                                                       # old copper: paler runs, darker near the foot
            run = glb.noise3(P*(1, 1, .16), .35, 9); C = C*(left*(1 + .10*(run - .5)))[:, None]*(1 + .06*(run - .5)[:, None]*np.array([1.6, .3, .2])); C = C*(.82 + .18*a[:, None])
        else: C = C*np.clip(left, .4, 1)[:, None]
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.72 + .28*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'FourSeasons.glb'))
print(out, round(glb.write(out, 'FourSeasons', S, LOOK, os.path.join(here, 'textures'), flat=('pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
V = np.concatenate([s['V'] for s in S.values()]); house.OUTER = [float(x) for x in (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max())]; print('outer lines', [round(x, 3) for x in house.OUTER], 'top', round(float(V[:, 2].max()), 2))
house.hull(); glb.write_hull(out, 'FourSeasons')
