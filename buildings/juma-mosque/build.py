"""Makes the Juma Mosque in the Old City: JumaMosque.glb, and beside it the plain hull cars bump into (JumaMosqueHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/JumaMosque.glb [part ...]     parts: body porch court minaret
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card)."""
import sys, os, time, importlib
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb
import curtain as cw
words, opt = glb.options(sys.argv); parts = [w for w in words if w != 'quick']; name = 'JumaMosque'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'HeroStone': ('stone', 1., 0.), 'HeroOld': ('old', 1., 0.), 'HeroBand': ('bands', 1., 0.), 'HeroPanel': ('panels', 1., 0.), 'HeroPave': ('pave', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroIron': (None, .45, 0.)}
for p in ('body', 'porch', 'court', 'minaret'):
    if parts and p not in parts: continue
    mason.rng = cw.rng = np.random.default_rng(1899); importlib.import_module(p).build(); mason.warp = None; print(p, round(time.time() - t0, 1), 's', sum(sum(len(x) for x in s['F']) for s in mason.store.values()), 'triangles', flush=True)
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.2, samples=28); print('shade', round(time.time() - t0, 1), 's', flush=True)
for k, s in S.items():                          # shade in the corners, soot under the ledges, rain below them, splashes at the foot
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); N = s['N']; C = s['C'].astype(float); big, small = glb.noise3(P*[1, 1, .6], 5., 1), glb.noise3(P, .6, 2)
    if k in ('HeroStone', 'HeroOld', 'HeroBand', 'HeroPanel', 'HeroPave'):
        left = 1 - .08*(big - .4) - .07*(small - .4); left *= 1 - .20*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)*(k in ('HeroStone', 'HeroOld')); left *= 1 - .50*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small)
        if k in ('HeroStone', 'HeroBand'):
            run = np.clip(glb.noise3(P*[1, 1, .08], .45, 5)*2.1 - .55, 0, 1); on = P[:, 1] > -19.; z = P[:, 2]; left *= 1 - on*run*(.90*np.exp(-np.clip(8.35 - z, 0, 9)/.50)*(z < 8.35) + .34*np.exp(-np.clip(6.9 - z, 0, 9)/.5)*(z < 6.9) + .75*(z >= 8.35)*(z < 8.8))
        C = mason.soiled(C, np.clip(left, .16, 1.05))
    else: C = C*(.60 + .40*a[:, None])
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
import hull; mason.hull.clear(); hull.build(); glb.write_hull(out, name)
