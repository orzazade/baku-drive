"""Makes LittleVenice.glb and beside it the plain hull cars bump into (LittleVeniceHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/LittleVenice.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), clay=1 (finer carvings), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, baroque, glb, shape
NAME = 'LittleVenice'; words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; out = opt.get('out', os.path.join(here, NAME + '.glb'))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); baroque.FINE = float(opt.get('clay', 1.25)); t0 = time.time()
import place as house
house.build(parts or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
before = {k: s['J'].copy() for k, s in S.items()}
for k, a, n in baroque.laid: S[k]['J'][a:a + n] = True                        # the feet of the carvings stay whole: they dip in and out of the wall
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-1.6), 'in', round(time.time() - t0), 's')
for k, j in before.items(): S[k]['J'] = j
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

T = '../city-hall/textures/'          # the same paving and window pictures as City Hall: nothing twice in the repo
LOOK = {'HeroStone': ('textures/stone', 1., 0.), 'HeroStep': (T + 'step', 1., 0.), 'HeroPane': (T + 'pane', 1., 1.), 'HeroWood': (None, .60, 0.), 'HeroPaint': (None, .42, 0.), 'HeroPool': (None, .35, 0.), 'HeroGrass': (None, .95, 0.), 'HeroLeaf': (None, .85, 0.)}
def lift(s, a):
    """A stone whose corner is tucked behind a frame or a ledge would turn dark right across: such a corner takes most of the light of the brightest corner of its face."""
    a = np.clip(a, 0, 1); f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; return np.maximum(a, .84*top)
ao['HeroStone'] = lift(S['HeroStone'], ao['HeroStone'])
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1); big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2)
    if k in ('HeroStone', 'HeroStep'):
        left = 1 - .10*(big - .35) - .10*(small - .4); left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                 # dust on what looks up
        left *= 1 - .42*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k == 'HeroStone': z = P[:, 2]; wet = np.clip((shape.WATER + .10 - z)/.10, 0, 1)*(z > shape.FLOOR - .15); left *= 1 - .45*wet*(.6 + .6*small); run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .34*run*np.exp(-np.clip(shape.DECK - .1 - z, 0, 9)/.6)*(z < shape.DECK - .1)*(abs(N[:, 2]) < .6)          # the wet line, rain off the edge
        C = mason.soiled(C, np.clip(left*.94, .2, 1.05))
    elif k == 'HeroGrass': C = C*(1 + .9*(small - .45) + .6*(big - .4))[:, None]*np.stack([1 + .5*(big - .45), np.ones(len(P)), 1 + 0*big], 1)
    elif k == 'HeroPool': C = C*(1 + .35*(small - .45) + .5*(big - .45))[:, None]
    elif k in ('HeroWood', 'HeroPaint', 'HeroLeaf'): C = C*(.70 + .30*a[:, None])*(1 - .10*np.clip(small, 0, 1)*(N[:, 2] > .5))[:, None]
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=(T + 'pane',)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
house.hull(); glb.write_hull(out, NAME)
