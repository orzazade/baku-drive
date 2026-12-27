"""Makes one of the three houses of the Athletes Village and beside it the plain hull cars bump into (<Name>Hit.glb). The name of the file says which:
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/VillageCourt.glb     also VillageCorner.glb and VillageTower.glb
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, houses
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; out = opt.get('out', os.path.join(here, 'VillageCourt.glb')); NAME = os.path.basename(out)[:-4]
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
houses.build(NAME); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles', flush=True)
if 'keep' not in opt: print('buried faces taken away:', mason.bury(-2.), 'in', round(time.time() - t0), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's', flush=True)

T = '../city-hall/textures/'          # stone of City Hall, plaster of the Oil University, windows of the hotel tower: nothing twice in the repo
GLASS = np.array([.50, .46, .50])          # by day these windows are darker and less green than the picture
PANE = '../hotel-tower/textures/pane'
LOOK = {'HeroPlaster': ('../oil-university/textures/plaster', 1., 0.), 'HeroStone': (T + 'stone', 1., 0.), 'HeroRoof': (None, .62, 0.), 'HeroPane': (PANE, 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.)}
def lift(s, a):
    """A stone whose corner is tucked behind a frame or a ledge would turn dark right across: such a corner takes most of the light of the brightest corner of its face."""
    a = np.clip(a, 0, 1); f = a[s['F']].max(1); top = np.zeros(len(a)); [np.maximum.at(top, s['F'][:, i], f) for i in range(3)]; return np.maximum(a, .86*top)
for k in ('HeroStone', 'HeroPlaster'):
    if k in S: ao[k] = lift(S[k], ao[k])
for k, low in (('HeroPlaster', .82),):          # a field whose corners all lie behind frames and pilasters would turn dark as a whole
    if k in S: ao[k] = np.where(abs(S[k]['N'][:, 2]) < .3, np.maximum(ao[k], low), ao[k])
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroPlaster', 'HeroRoof'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); old = {'HeroPlaster': .6, 'HeroStone': .85}.get(k, 1.); left = 1 - .10*(big - .35)*old - .06*(small - .4)*old
        left *= 1 - .22*old*np.exp(-np.maximum(P[:, 2], 0)/.7)*(.5 + small)                                                 # splash at the foot
        left *= 1 - .28*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k != 'HeroRoof')                                           # dust on what looks up
        left *= 1 - .42*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k != 'HeroRoof': run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .36*old*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in houses.RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        if k == 'HeroRoof': left *= 1 - .22*np.clip(glb.noise3(P*(1, .5, 1), 1.4, 7)*1.6 - .5, 0, 1)
        C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint'): C = C*(.72 + .28*a[:, None])
    elif k == 'HeroPane': C = C*GLASS
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, here, flat=(PANE,)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
V = np.concatenate([s['V'] for s in S.values()]); print('outer lines', [round(float(x), 2) for x in (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max())], 'top', round(float(V[:, 2].max()), 2))
houses.hull(NAME); glb.write_hull(out, NAME)
