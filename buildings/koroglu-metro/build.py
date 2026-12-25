"""Makes Koroglu metro station at the end of Heydar Aliyev avenue, with its forecourt and bus stop: KorogluMetro.glb, and beside it the plain hull cars bump into (KorogluMetroHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/KorogluMetro.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, hall, bodies
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'KorogluMetro'; out = opt.get('out', os.path.join(here, name + '.glb')); t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
mason.rng = cw.rng = np.random.default_rng(1972); bodies.SIZE.update(HeroStone=3., HeroConcrete=3., HeroBlocks=.8, HeroGranite=1.6, HeroGreen=3.)
for k in [w for w in words if w != 'quick'] or hall.PARTS: hall.PARTS[k](); print(k, round(time.time() - t0, 1), 's', flush=True)
mason.gather(); G = mason.store
for old, new in (('Glass', 'HeroPane'), ('Frame', 'HeroSteel')):          # the kit's own names for the windows of the walls
    if old in G:
        s, t = G.pop(old), G.get(new)
        if t is None: G[new] = s; continue
        s['F'] = s['F'] + len(t['V']); G[new] = {c: np.concatenate([t[c], s[c]]) if np.ndim(t[c]) else t[c] for c in t}
print('laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=3.); print('shade', round(time.time() - t0, 1), 's')
PAVE, STONE, PANE = '../../crescent-tower/textures/pave', '../../crescent-tower/textures/stone', '../../mall-28/textures/pane'
LOOK = {'HeroGlass': ('view', 1., 0.), 'HeroPane': (PANE, 1., 1.), 'HeroStone': (PAVE, 1., 0.), 'HeroBlocks': (PAVE, 1., 0.), 'HeroGranite': (STONE, 1., 0.), 'HeroConcrete': (None, .8, 0.), 'HeroSteel': (None, .5, .2), 'HeroGreen': (None, .9, 0.)}
DIRT = {'HeroGlass': .08, 'HeroPane': .08, 'HeroStone': .16, 'HeroBlocks': .22, 'HeroGranite': .18, 'HeroConcrete': .14, 'HeroSteel': .10, 'HeroGreen': .25}
for k, s in G.items():                          # shade in the corners, dust, rain that ran down
    a = np.clip(ao[k], 0, 1); V, N = s['V'].astype(float), s['N']; low = np.exp(-np.clip(V[:, 2] - .02, 0, 99)/.5)
    f = .72 + .28*a if k in ('HeroGlass', 'HeroPane') else .60 + .40*a**.8
    f = f*(1 - DIRT[k]*glb.noise3(V*[1, 1, .25], 1.9, 5) - .05*glb.noise3(V, 9., 6))
    if k in ('HeroStone', 'HeroConcrete', 'HeroBlocks', 'HeroGranite'): f = f*(1 - .14*low)
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=(PANE, 'view'), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hall.hull(); glb.write_hull(out, name)
