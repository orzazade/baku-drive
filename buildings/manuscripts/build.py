"""Makes Manuscripts.glb and beside it the plain hull cars bump into (ManuscriptsHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/Manuscripts.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), clay=1 (finer carvings), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, baroque, glb, shape, palazzo
NAME = 'Manuscripts'; words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; out = opt.get('out', os.path.join(here, NAME + '.glb'))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); baroque.FINE = float(opt.get('clay', 1.25)); t0 = time.time(); palazzo.dress(shape.LIGHT*.6 + shape.OCHRE*.4, shape.WOOD, shape.IRON, 1901)
palazzo.PANES = [6, 14, 22, 30]*4 + [5, 21, 3, 11, 8]          # most rooms are dark behind their glass
import house
house.build(parts or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
before = {k: s['J'].copy() for k, s in S.items()}
for k, a, n in baroque.laid: S[k]['J'][a:a + n] = True                        # the feet of the carvings stay whole: they dip in and out of the wall
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-2.), 'in', round(time.time() - t0), 's')
for k, j in before.items(): S[k]['J'] = j
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

T = '../city-hall/textures/'          # the same stone, paving and window pictures as City Hall next door: nothing twice in the repo
LOOK = {'HeroStone': (T + 'stone', 1., 0.), 'HeroZinc': (None, .50, 0.), 'HeroStep': (T + 'step', 1., 0.), 'HeroPane': (T + 'pane', 1., 1.), 'HeroWood': (None, .45, 0.), 'HeroPaint': (None, .5, 0.), 'HeroLeaf': (None, .62, 0.)}
RAIN = ((shape.SIDE['nl'], .8), (shape.MID['nl'], .7), (shape.MID['cb0'], .6), (shape.SIDE['led'] - .2, .5))
def lift(s, a):
    """A stone whose corner is tucked behind a frame or a ledge would turn dark right across: such a corner takes most of the light of the brightest corner of its face."""
    a = np.clip(a, 0, 1); f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; return np.maximum(a, .86*top)
ao['HeroStone'] = lift(S['HeroStone'], ao['HeroStone'])
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroZinc'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .05*(big - .35) - .035*(small - .4)
        left *= 1 - .22*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.5 + small)                                                     # splash at the foot
        left *= 1 - .28*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                                                              # dust on what looks up
        left *= 1 - .32*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k == 'HeroStone': run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .20*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        C = mason.soiled(C, np.clip(left*{'HeroStone': .92, 'HeroZinc': .88}.get(k, 1.), .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.72 + .28*a[:, None])
    elif k == 'HeroLeaf': C = C*(.45 + .55*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=(T + 'pane',), bare=('HeroLeaf',)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
house.hull(); glb.write_hull(out, NAME)
