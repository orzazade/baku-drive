"""Makes the Muhammad Mosque in the Old City: MuhammadMosque.glb, and beside it the plain hull cars bump into (MuhammadMosqueHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/MuhammadMosque.glb [part ...]     parts: hall minaret stairs
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card)."""
import sys, os, time, importlib
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape as sh
import curtain as cw
words, opt = glb.options(sys.argv); parts = [w for w in words if w != 'quick']; name = 'MuhammadMosque'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'HeroStone': ('stone', 1., 0.), 'HeroBand': ('bands', 1., 0.), 'HeroPave': ('pave', 1., 0.), 'HeroPlaster': (None, .92, 0.), 'HeroWood': (None, .55, 0.), 'HeroIron': (None, .50, 0.), 'HeroDark': (None, .95, 0.)}
for p in ('hall', 'minaret', 'stairs'):
    if parts and p not in parts: continue
    mason.rng = cw.rng = np.random.default_rng(1079); importlib.import_module(p).build(); mason.warp = None; print(p, round(time.time() - t0, 1), 's', sum(sum(len(x) for x in s['F']) for s in mason.store.values()), 'triangles', flush=True)
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.2, samples=28); print('shade', round(time.time() - t0, 1), 's', flush=True)
for k, s in S.items():                          # shade in the corners, soot under the ledges, rain below them, splashes at the foot
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); N = s['N']; C = s['C'].astype(float); big, small = glb.noise3(P*[1, 1, .6], 5., 1), glb.noise3(P, .6, 2)
    if k in ('HeroStone', 'HeroBand', 'HeroPave', 'HeroPlaster'):
        left = 1 - .09*(big - .4) - .08*(small - .4); left *= 1 - .22*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big); left *= 1 - .52*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)
        z = P[:, 2]; g = np.where(sh.low(P[:, 0], P[:, 1]), sh.YARD, sh.street(P[:, 0], P[:, 1])); left *= 1 - .22*np.exp(-np.clip(z - g, 0, 9)/.55)*(.5 + small)          # splashes at the foot
        if k in ('HeroStone', 'HeroBand'):
            run = np.clip(glb.noise3(P*[1, 1, .08], .45, 5)*2.1 - .75, 0, 1); left *= 1 - run*(.55*np.exp(-np.clip(sh.BAND - z, 0, 9)/.9)*(z < sh.BAND) + .30*(z >= sh.BAND)*(z < 8.7) + .30*np.exp(-np.clip(15.5 - z, 0, 9)/1.2)*(z > 9)*(z < 15.5) + .22*(z >= 15.5))
        C = mason.soiled(C, np.clip(left, .16, 1.05))
    else: C = C*(.60 + .40*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
import hull; mason.hull.clear(); hull.build(); glb.write_hull(out, name)
