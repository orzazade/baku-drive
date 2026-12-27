"""Lays the stones and writes RailwaysOffice.glb, and RailwaysOfficeHit.glb (what cars bump into) beside it.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/RailwaysOffice.glb [part ...]          parts: wings arches fan steps cores
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, office, blockhouse as bh
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; t0 = time.time(); NAME = 'RailwaysOffice'
bh.dress(office.STONE, spread=((1., .34), (.965, .24), (1.035, .22), (.93, .12), (1.07, .08)), hue=.016, seed=1955, mortar=.72)
for k in parts or office.PARTS: office.PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
S = mason.store; mason.gather()
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-3.), 'in', round(time.time() - t0), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's', flush=True); T = '../city-hall/textures/'
LOOK = {'HeroStone': (T + 'stone', 1., 0.), 'HeroStep': (T + 'step', .7, 0.), 'HeroRoof': (None, .7, 0.), 'HeroPane': ('textures/pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .45, 0.), 'HeroLamp': (None, .3, 0.)}
def lift(s, a):
    """A stone with one corner behind a frame or ledge would turn dark right across: such a corner takes most of the light of the brightest corner of its face."""
    a = np.clip(a, 0, 1); f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; return np.maximum(a, .88*top)
if 'HeroStone' in S: ao['HeroStone'] = lift(S['HeroStone'], ao['HeroStone'])
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .10*(big - .35) - .05*(small - .4); left *= 1 - .16*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.5 + small); left *= 1 - .26*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone'); left *= 1 - .36*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)
        if k == 'HeroStone': run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .55, 0, 1); left *= 1 - .22*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in office.RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.72 + .28*a[:, None])
    s['C'] = np.clip(np.where(s['J'][:, None], s['C'], C), 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); out = opt.get('out', os.path.join(here, NAME + '.glb'))
print(out, f"{glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=('textures/pane',), glow={'HeroLamp': (.9, .82, .66)})/1e6:.1f} MB in", round(time.time() - t0), 's'); office.hull(); glb.write_hull(out, NAME)
