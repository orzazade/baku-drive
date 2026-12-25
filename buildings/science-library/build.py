"""Makes the Central Library of Science and beside it the plain hull cars bump into (ScienceLibraryHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ScienceLibrary.glb [wing north middle box bar terrace]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, house
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; out = opt.get('out', os.path.join(here, 'ScienceLibrary.glb')); NAME = os.path.basename(out)[:-4]
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
house.build(parts or None); S = mason.store; mason.gather(); joints = S.pop('HeroJoint', None); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles', flush=True)
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-2.), 'in', round(time.time() - t0), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's', flush=True)

T = '../city-hall/textures/'          # paving of City Hall: nothing twice in the repo
LOOK = {'HeroStone': ('textures/panel', 1., 0.), 'HeroStep': (T + 'step', .55, 0.), 'HeroRoof': (None, .50, 0.), 'HeroPane': ('textures/pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.), 'HeroGold': (None, .36, .8), 'HeroGrass': (None, .95, 0.)}
def lift(s, a):
    """A stone whose corner is tucked behind a frame or a ledge would turn dark right across: such a corner takes most of the light of the brightest corner of its face."""
    a = np.clip(a, 0, 1); f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; return np.maximum(a, .86*top)
if 'HeroStone' in S: ao['HeroStone'] = house.fair(S['HeroStone']['V'], S['HeroStone']['N'], lift(S['HeroStone'], ao['HeroStone']))
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); old = getattr(house, 'AGE', 1.); left = 1 - .10*(big - .35)*old - .06*(small - .4)*old
        left *= 1 - .22*old*np.exp(-np.maximum(P[:, 2], 0)/.7)*(.5 + small)                                                 # splash at the foot
        left *= 1 - .28*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                           # dust on what looks up
        left *= 1 - .42*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k == 'HeroStone': run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .36*old*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in house.RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        if k == 'HeroRoof': left *= 1 - .22*np.clip(glb.noise3(P*(1, .5, 1), 1.4, 7)*1.6 - .5, 0, 1)
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint', 'HeroGold'): C = C*(.72 + .28*a[:, None])
    elif k == 'HeroGrass': C = C*(.6 + .8*glb.noise3(P, .5, 9))[:, None]
    s['C'] = np.clip(C, 0, 1)
if joints is not None:          # the dark joints: under them the corners of the stones would have lost their light
    s = S['HeroStone']; n = len(s['V']); s['F'] = np.concatenate([s['F'], joints['F'] + n])
    for c in ('V', 'N', 'UV', 'C', 'J', 'W'): s[c] = np.concatenate([s[c], joints[c]])
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=('textures/pane', 'textures/panel')); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
V = np.concatenate([s['V'] for s in S.values()]); print('outer lines', [round(float(x), 2) for x in (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max())], 'top', round(float(V[:, 2].max()), 2))
house.hull(); glb.write_hull(out, NAME)
