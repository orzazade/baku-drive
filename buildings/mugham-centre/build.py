"""Builds and writes MughamCentre.glb, and MughamCentreHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: big small tops hall pegs letters
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
import hall, shape
t0 = time.time(); hall.build(parts or None); mason.gather(); S = mason.store; print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=4.); print('shade', round(time.time() - t0), 's')
LOOK = {'HeroStone': ('panel', 1., 1.), 'HeroGlass': ('pane', 1., 1.), 'HeroRoof': (None, .52, .35), 'HeroPaint': (None, .42, 0.), 'HeroStep': (None, .45, .45), 'HeroDark': (None, .7, 0.)}
for k, s in S.items():
    P, N, a = s['V'].astype(float), s['N'], np.clip(ao[k], 0, 1); big, small = glb.noise3(P, 5., 1), glb.noise3(P, .8, 2)
    if k == 'HeroRoof': a = np.maximum(a, np.where(np.minimum(shape.big_dome(P[:, 0], P[:, 1])[0], shape.small_dome(P[:, 0], P[:, 1])[0]) < .985, .93, 0))   # the thin seams must not blacken the wide faces
    if k == 'HeroGlass': f = .72 + .28*a
    elif k == 'HeroDark': f = .35 + .65*a
    else:
        f = .45 + .55*a**.8; f *= 1 - {'HeroRoof': .10, 'HeroPaint': .05, 'HeroStep': .16}.get(k, .06)*big - .05*small
        if k == 'HeroStone': f *= 1 - .10*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.4 + small)                                  # splash above the lawn
        if k == 'HeroPaint': f *= 1 - .16*np.exp(-np.maximum(P[:, 2], 0)/.35)*(.3 + small)
        if k == 'HeroRoof': f *= 1 - .14*np.clip(glb.noise3(P, 1.6, 5) - .4, 0, 1)*2                                 # dust the rain left
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, 'MughamCentre.glb'))
print(out, round(glb.write(out, 'MughamCentre', S, LOOK, os.path.join(here, 'textures'), flat=('pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hall.hull(); glb.write_hull(out, 'MughamCentre')
