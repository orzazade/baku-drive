"""Makes the two houses of the Museum of Art: ArtMuseum1.glb (the former palace of De Bur, with the glass hall between the houses), ArtMuseum2.glb (the school beside it),
and beside each the plain hull cars bump into (<Name>Hit.glb). The file name says which of the two is made.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ArtMuseum1.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card), keep=1 (hidden faces stay), clay=.7 (coarser carvings), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, baroque, glb, shape, palazzo
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; parts = [a for a in words if a != 'quick']; out = opt.get('out', ''); name = os.path.basename(out)[:-4]
if name not in shape.PLACE: sys.exit('out= must end in ' + ', '.join(k + '.glb' for k in shape.PLACE))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); baroque.FINE = float(opt.get('clay', .8)); t0 = time.time(); one = name == 'ArtMuseum1'
cw.rng = np.random.default_rng(1951 + (not one)); palazzo.dress(shape.STONE1 if one else shape.STONE2, shape.WOOD, shape.IRON, 911 if one else 913)
palazzo.PANES = [6, 14, 22, 30]*4 + [5, 21, 3, 11, 8]          # most rooms are dark behind their glass
if one: import palace as house
else: import school as house
house.build(parts or None); S = mason.store
mason.gather()
if one:
    for s in S.values(): s['V'][:, 0] += shape.SHIFT
print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
before = {k: s['J'].copy() for k, s in S.items()}
for k, a, n in baroque.laid: S[k]['J'][a:a + n] = True                        # the feet of the carvings stay whole: they dip in and out of the wall
if 'keep' not in opt: print('buried faces taken away:', mason.bury(), 'in', round(time.time() - t0), 's')
for k, j in before.items(): S[k]['J'] = j
ao = glb.shade(S, opt.get('gpu'), quick); print('shade', round(time.time() - t0), 's')

T = '../city-hall/textures/'          # the same stone, paving and window pictures as City Hall: nothing twice in the repo
LOOK = {'HeroStone': (T + 'stone', 1., 0.), 'HeroZinc': (None, .50, 0.), 'HeroStep': (T + 'step', 1., 0.), 'HeroPane': (T + 'pane', 1., 1.), 'HeroWood': (None, .5, 0.), 'HeroPaint': (None, .5, 0.), 'Glass': (None, .06, 1.), 'Frame': (None, .46, .35)}
s_ = shape; RAIN = ((s_.LEDGE, .8), (s_.CORN, .7), (s_.PARA, .4)) if one else ((s_.B1, .8), (s_.B2, .8), (s_.C3, .8), (s_.MC, .7))
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
    if k in ('HeroStone', 'HeroStep', 'HeroZinc'):
        big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); left = 1 - .08*(big - .35) - .06*(small - .4)
        left *= 1 - .20*np.exp(-np.maximum(P[:, 2], 0)/.6)*(.5 + small)                                                     # splash at the foot
        left *= 1 - .25*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)                                                              # dust on what looks up
        left *= 1 - .38*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)                                                          # soot in the corners
        if k == 'HeroStone': run = np.clip(glb.noise3(P*(1, 1, .12), .55, 5)*1.7 - .45, 0, 1); left *= 1 - .30*run*sum(np.exp(-np.clip(z - P[:, 2], 0, 9)/f)*(P[:, 2] < z) for z, f in RAIN)*(abs(N[:, 2]) < .6)          # rain off the ledges
        C = mason.soiled(C, np.clip(left*shape.GREY[name].get(k, 1.), .2, 1.05))
    elif k in ('HeroWood', 'HeroPaint', 'Frame'): C = C*(.72 + .28*a[:, None])
    elif k == 'Glass': C = C*(.7 + .3*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, int(opt.get('heavy', 12))); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, here, flat=(T + 'pane',)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
house.hull()
if one:
    for v, _ in mason.hull: v[:, 0] += shape.SHIFT
glb.write_hull(out, name)
