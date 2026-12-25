"""Makes the Baku State Circus (BakuCircus.glb) and beside it the plain hull cars bump into (BakuCircusHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BakuCircus.glb [walls|roof]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; out = opt.get('out', ''); name = os.path.basename(out)[:-4]
if name != 'BakuCircus': sys.exit('out= must end in BakuCircus.glb')
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time(); cw.rng = np.random.default_rng(1967)
import circus
circus.build(parts or None); S = mason.store; mason.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

T = '../city-hall/textures/'          # paving and window pictures of City Hall, nothing twice in the repo
LOOK = {'HeroStone': ('textures/concrete', 1., 0.), 'HeroZinc': (None, .52, .35), 'HeroStep': (T + 'step', 1., 0.), 'HeroPane': (T + 'pane', 1., 1.), 'HeroWood': (None, .5, 0.), 'HeroPaint': (None, .5, 0.), 'Glass': (None, .06, 1.), 'Frame': (None, .46, .35)}
RAIN = ((shape.TOP, .9, 1.), (shape.SLOTS[0], 1.1, .55), (shape.HEAD + .5, .4, .5), (shape.BAND3, .5, .7), (shape.BAND2, .5, .7))
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroZinc'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .06*(big - .35) - .03*(small - .4)
        left *= 1 - .20*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.5 + small)                                                     # splash at the foot
        left *= 1 - .25*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                                                              # dust on what looks up
        left *= 1 - .38*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k == 'HeroStone':          # rain off the edges: narrow brown runs, longest under the roof
            ang = np.arctan2(P[:, 0], -P[:, 1])*30; q = np.stack([ang, 0*ang, P[:, 2]*.10], 1); run = np.clip(glb.noise3(q, .45, 5)*2.0 - .5, 0, 1) + .7*np.clip(glb.noise3(q, 1.6, 6)*1.7 - .5, 0, 1)
            run = run*sum(w*np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z + .02) for z, f, w in RAIN)*(abs(N[:, 2]) < .6); run = np.clip(run, 0, 1.2)[:, None]; C = C*(1 - run*np.array([.46, .58, .72]))
        C = mason.soiled(C, np.clip(left*shape.GREY.get(k, 1.), .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint', 'Frame'): C = C*(.72 + .28*a[:, None])
    elif k == 'Glass': C = C*(.7 + .3*a[:, None])
    elif k == 'HeroPane': dark = (np.floor(s['UV'][:, 0]*8 % 8) == 6)[:, None]; C = C*np.where(dark, (.18, .20, .22), .85)          # the photograph: glass before dark rooms 1/20 as bright as the wall
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, here, flat=(T + 'pane',)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
circus.hull()
glb.write_hull(out, name)
