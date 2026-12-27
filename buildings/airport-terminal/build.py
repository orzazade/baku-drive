"""Lays the terminal and writes AirportTerminal.glb, and AirportTerminalHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shell, front, piers, forecourt
words, opt = glb.options(sys.argv); quick = 'quick' in words
t0 = time.time(); shell.build(); front.build(); piers.build(); forecourt.build(); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
ao = glb.shade(S, opt.get('gpu'), quick, reach=5., samples=24); print('shade', round(time.time() - t0), 's')

LOOK = {'HeroHallA': ('hall_a', 1., 1.), 'HeroHallB': ('hall_b', 1., 1.), 'HeroSide': ('side', 1., 1.), 'HeroGlass': (None, .07, .92), 'HeroRoof': ('roof', 1., 1.), 'HeroFrame': (None, .42, .25), 'HeroWhite': (None, .38, 0.), 'HeroPave': ('pave', 1., 1.), 'HeroLawn': ('lawn', 1., 1.), 'HeroLamp': (None, .5, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroRoof', 'HeroPave', 'HeroWhite'):
        big, small = glb.noise3(P, 11., 1), glb.noise3(P*[1, 1, .5], 1.6, 2); left = 1 - .05*(big - .5) - .05*(small - .5) - .28*np.clip((.75 - a)/.75, 0, 1)*(.6 + .8*small)*(k != 'HeroPave') - .30*np.clip((.8 - a)/.8, 0, 1)*(k == 'HeroPave'); C = mason.soiled(C, np.clip(left, .2, 1.1))
    # The game's own picture beside the photograph of September 2025, both in linear light: the panes were olive and four times too bright, the grass twice.
    C = C*{'HeroHallA': (.30, .38, .70), 'HeroHallB': (.30, .38, .70), 'HeroSide': (.45, .52, .80), 'HeroGlass': (.66, .70, .74), 'HeroLawn': (.45, .50, .60)}.get(k, (1., 1., 1.))
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, 'AirportTerminal.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
print(out, round(glb.write(out, 'AirportTerminal', S, LOOK, os.path.join(here, 'textures'), flat=('hall_a', 'hall_b', 'side'))/1e6, 1), 'MB', 'in', round(time.time() - t0), 's')
front.hull(); piers.hull(); forecourt.hull(); glb.write_hull(out, 'AirportTerminal')
