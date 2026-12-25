"""Makes Sharg Bazaar, the covered market on Khatai avenue: ShargBazaar.glb, and beside it the plain hull cars bump into (ShargBazaarHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/ShargBazaar.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bazaar, bodies
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'ShargBazaar'; out = opt.get('out', os.path.join(here, name + '.glb')); t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
mason.rng = cw.rng = np.random.default_rng(1983); bodies.SIZE.update(HeroStone=6.4, HeroPave=3., HeroConcrete=3., HeroRoof=4.)
for k in [w for w in words if w != 'quick'] or bazaar.PARTS: bazaar.PARTS[k](); print(k, round(time.time() - t0, 1), 's', flush=True)
mason.gather(); G = mason.store
for old, new in (('Glass', 'HeroGlass'), ('Frame', 'HeroSteel')):          # the kit's own names for the windows of the walls
    if old in G:
        s, t = G.pop(old), G.get(new)
        if t is None: G[new] = s; continue
        s['F'] = s['F'] + len(t['V']); G[new] = {c: np.concatenate([t[c], s[c]]) if np.ndim(t[c]) else t[c] for c in t}
print('laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=3.); print('shade', round(time.time() - t0, 1), 's')
PAVE, PANE = '../../crescent-tower/textures/pave', '../../mall-28/textures/pane'
LOOK = {'HeroStud': ('stud', 1., 1.), 'HeroStone': ('slab', 1., 0.), 'HeroPave': (PAVE, 1., 0.), 'HeroConcrete': (None, .86, 0.), 'HeroSteel': (None, .5, .2), 'HeroDark': (None, .7, 0.), 'HeroRoof': (None, .9, 0.), 'HeroGlass': (PANE, 1., 1.)}
DIRT = {'HeroStud': .10, 'HeroStone': .13, 'HeroPave': .20, 'HeroConcrete': .14, 'HeroSteel': .10, 'HeroDark': .1, 'HeroRoof': .28, 'HeroGlass': .08}
for k, s in G.items():                          # shade in the corners, dust, rain that ran down
    a = np.clip(ao[k], 0, 1); V, N = s['V'].astype(float), s['N']; low = np.exp(-np.clip(V[:, 2] - .02, 0, 99)/.5)
    f = .72 + .28*a if k in ('HeroGlass', 'HeroStud') else .60 + .40*a**.8
    f = f*(1 - DIRT[k]*glb.noise3(V*[1, 1, .25], 1.9, 5) - .05*glb.noise3(V, 9., 6))
    if k in ('HeroStone', 'HeroConcrete'): f = f*(1 - .14*low)
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=(PANE,), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); bazaar.hull(); glb.write_hull(out, name)
