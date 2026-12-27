"""Lays the stones and writes PresidentOffice.glb, and PresidentOfficeHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py [-- out=<file.glb>] [part ...]          parts: front back ends roofs yard
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, office, glb
from mason import at
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']
PARTS = {k: getattr(office, k) for k in ('front', 'back', 'ends', 'roofs', 'yard')}
t0 = time.time(); LIFT = office.LIFT
with at(**office.ROOT):
    for k in parts or PARTS: PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(office.LAID + office.DEEP + .2), 'in', round(time.time() - t0), 's')
for s in S.values(): s['V'][:, 2] += LIFT - office.LAID
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

G, OLD = os.path.join(here, 'textures'), '../../government-house/textures/'      # the roof picture is that of Government House
LOOK = {'HeroStone': ('marble', 1., 1.), 'HeroStep': ('granite', 1., 1.), 'HeroRoof': (OLD + 'roof', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .50, 0.), 'HeroPaint': (None, .50, 0.), 'HeroLeaf': (None, .85, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); soft = .45 if k == 'HeroStep' else 1.; left = 1 - soft*(.14*(big - .35) + .10*(small - .4))      # honed granite shows less of the weather
        over = P[:, 2] - LIFT - office.A; over = np.where((over > -.05) & (P[:, 1] > office.YA), over, 9.); left *= 1 - .12*np.exp(-np.maximum(over, 0)/.5)*(.5 + small)        # splash at the foot of the walls
        left *= 1 - .30*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                        # dust and soot on what looks up
        grime = np.clip((.82 - a)/.82, 0, 1); left *= 1 - (.24 if k == 'HeroStone' else .36)*grime*(.55 + .9*small)                                       # soot stays in the carving
        C = mason.soiled(C, np.clip(left, .2, 1.12))
        if k == 'HeroStep': edge = (np.abs(P[:, 1] - office.FRONT + office.OUT) < .02 + office.RAISE) & (P[:, 2] > LIFT + office.B0); C = np.where(edge[:, None], s['C'], C)      # slabs behind the relief of the band: no shade that would run over a whole slab
    elif k == 'HeroPane': C = np.where((P[:, 2] < LIFT + 1.)[:, None], np.clip(C*1.5, .82, 1.)*(1., .97, .95), np.where((P[:, 2] < LIFT + 36.)[:, None], C*(.95, .62, .48), C*.8))        # light blinds in the base, darker panes in the white part
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.62 + .38*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12)))
out = opt.get('out', os.path.join(here, 'PresidentOffice.glb'))
print(out, glb.write(out, 'PresidentOffice', S, LOOK, G, flat=('pane',))//1000000, 'MB', 'in', round(time.time() - t0), 's')
office.hull(); glb.write_hull(out, 'PresidentOffice')
