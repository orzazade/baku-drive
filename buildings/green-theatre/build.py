"""Builds and writes GreenTheatre.glb, and GreenTheatreHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: rows land stage tower bridge gallery
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick'] or ['rows', 'land', 'stage', 'tower', 'bridge', 'gallery']
import hall, shape
t0 = time.time(); hall.build(parts); S = mason.store
mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('../central-bank/textures/stone', 1., 1.), 'HeroStep': ('../cba-tower/textures/pave', 1., 1.), 'HeroLawn': ('../cba-tower/textures/grass', 1., 1.), 'HeroWood': ('textures/plank', 1., 1.),
        'HeroPaint': (None, .52, 0.), 'HeroGlass': (None, .16, 0.), 'HeroDark': (None, .7, 0.)}
for k, s in S.items():
    P, N, a = s['V'].astype(float), s['N'], np.clip(ao[k], 0, 1); big, small = glb.noise3(P, 5., 1), glb.noise3(P, .8, 2)
    F = s['F']; hid = a < .10; lit = np.zeros(len(a)); np.maximum.at(lit, F.ravel(), np.repeat(a[F].max(1), 3)); a = np.where(hid, np.where(lit < .10, .75, lit), a)      # a corner that sits inside another body must not darken the face we see
    f = .42 + .58*a**.8
    if k in ('HeroStone', 'HeroStep'):
        f *= 1 - .10*big - .06*small; f *= 1 - .20*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + .5*small)*(k == 'HeroStone')          # soot on what looks up
        f *= 1 - .25*np.clip((.80 - a)/.80, 0, 1)*(.5 + small)                                                            # and in the corners
    elif k == 'HeroLawn': f *= 1 - .22*big - .10*small
    elif k == 'HeroWood': f *= 1 - .10*big
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, 'GreenTheatre.glb'))
print(out, round(glb.write(out, 'GreenTheatre', S, LOOK, here)/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hall.hull(); glb.write_hull(out, 'GreenTheatre')
