"""Writes TazaPirMosque.glb, and TazaPirMosqueHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]     parts: front towers side right back porch dome stairs fountain court
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, building, hull, glb
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; t0 = time.time()


def lay(): building.build(parts or None)


def run(): lay()


run(); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
building.q.keep_cores()
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick, samples=16); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroStone': ('stone', 1., 0.), 'HeroCarve': ('bands', 1., 0.), 'HeroField': ('field', 1., 0.), 'HeroStep': ('step', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.), 'HeroGold': (None, .28, 1.), 'HeroPave': ('pave', 1., 0.), 'HeroRoof': (None, .9, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroCarve', 'HeroField', 'HeroStep', 'HeroRoof', 'HeroPave'):
        big, small = glb.noise3(P, 7., 1), glb.noise3(P, .8, 2); left = 1 - .06*(big - .35) - .05*(small - .4)
        left *= 1 - .14*np.exp(-np.maximum(P[:, 2], 0)/.45)*(.4 + small)*(k != 'HeroPave')                                      # splash at the foot
        left *= 1 - .20*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k not in ('HeroStep', 'HeroPave'))                                             # dust on what looks up
        left *= 1 - .42*np.clip(.70 - a, 0, 1)/.70*(.6 + .8*small)                                                           # soot in the corners
        run_ = np.clip(glb.noise3(P*(1, 1, .10), .50, 5)*1.8 - .55, 0, 1); run_ *= np.where((np.hypot(P[:, 0] - 2.55, P[:, 1] - 1.8) < 9.4) & (P[:, 2] > 15.), .15, 1.);          # the dome is washed evenly
        left *= 1 - .26*run_*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in ((1.7, .5), (3., .5), (4.2, .5), (5.6, .6), (8.3, .8), (12., 1.2), (14.6, 1.), (16., .6), (25.1, 1.4), (13.4, .8)))*(abs(N[:, 2]) < .6)
        C = mason.soiled(C, np.clip(left, .2, 1.05))
        if k in ('HeroCarve', 'HeroField'): C = C*building.p.CUT
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.72 + .28*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'TazaPirMosque.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
print(out, round(glb.write(out, 'TazaPirMosque', S, LOOK, os.path.join(here, 'textures'), flat=('pane',))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
hull.build(); glb.write_hull(out, 'TazaPirMosque')
