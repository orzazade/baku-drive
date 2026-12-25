"""Makes the Museum Centre on the boulevard: MuseumCentre.glb, and beside it the plain hull cars bump into (MuseumCentreHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/MuseumCentre.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, museum, blockhouse
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'MuseumCentre'; out = opt.get('out', os.path.join(here, name + '.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
blockhouse.dress(museum.STONE, ((1., .38), (.955, .24), (1.04, .20), (.91, .10), (1.07, .08)), .020, 1961, .60)
for k in [w for w in words if w != 'quick'] or museum.PARTS: museum.lay(k); print(k, round(time.time() - t0), 's', flush=True)
S = mason.store; mason.gather(); print('laid', sum(len(s['F']) for s in S.values()), 'triangles', flush=True)
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-2.), 'in', round(time.time() - t0), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), quick, reach=3.); print('shade', round(time.time() - t0), 's', flush=True)
T = '../city-hall/textures/'          # stone and paving of City Hall, windows of the university: nothing twice in the repo
LOOK = {'HeroStone': (T + 'stone', 1., 0.), 'HeroStep': (T + 'step', .55, 0.), 'HeroRoof': (None, .90, 0.), 'HeroPane': ('../state-university/textures/pane', 1., 1.), 'HeroDome': (None, .32, .0), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.), 'HeroMetal': (None, .45, .6), 'HeroLamp': (None, .25, 0.)}


def lift(s, a):
    """A stone whose corner is tucked behind a frame or a ledge would turn dark right across: such a corner takes most of the light of the brightest corner of its face."""
    a = np.clip(a, 0, 1); f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; return np.maximum(a, .84*top)


if 'HeroStone' in S: ao['HeroStone'] = lift(S['HeroStone'], ao['HeroStone'])
for k, s in S.items():
    p, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroRoof'):
        big, small = glb.noise3(p, 6., 1), glb.noise3(p, .9, 2); left = 1 - .08*(big - .35) - .06*(small - .4)
        left *= 1 - .20*np.exp(-np.maximum(p[:, 2], 0)/.6)*(.5 + small)                                                        # splash at the foot
        left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k == 'HeroStone')                                            # dust on what looks up
        left *= 1 - .36*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                           # soot in the corners
        if k == 'HeroStone': run = np.clip(glb.noise3(p*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .26*run*sum(np.exp(-np.clip(z - p[:, 2], 0, 9)/f)*(p[:, 2] < z) for z, f in museum.RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        if k == 'HeroRoof': left *= 1 - .30*np.clip(glb.noise3(p, 1.9, 7)*1.6 - .5, 0, 1) - .12*np.clip(glb.noise3(p, .35, 8)*2 - 1, 0, 1)
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k == 'HeroDome': C = C*(.84 + .16*glb.noise3(p*(1, 1, .5), .8, 4))[:, None]
    elif k != 'HeroPane' and k != 'HeroLamp': C = C*(.72 + .28*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, here, flat=('../state-university/textures/pane',), glow={'HeroLamp': (.9, .75, .5)}, bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); museum.hull(); glb.write_hull(out, name)
