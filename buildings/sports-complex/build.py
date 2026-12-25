"""Makes the Heydar Aliyev Sports and Concert Complex: HeydarSportsComplex.glb, and beside it the plain hull cars bump into (HeydarSportsComplexHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/HeydarSportsComplex.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, arena, bodies
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'HeydarSportsComplex'; out = opt.get('out', os.path.join(here, name + '.glb')); t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
mason.rng = cw.rng = np.random.default_rng(1989); bodies.SIZE.update(HeroStone=3., HeroConcrete=3., HeroPlaster=4., HeroRoof=4.)
for k in [w for w in words if w != 'quick'] or arena.PARTS: arena.PARTS[k](); print(k, round(time.time() - t0, 1), 's', flush=True)
mason.gather(); G = mason.store
for old, new in (('Glass', 'HeroGlass'), ('Frame', 'HeroSteel')):          # the kit's own names for the windows of the house
    if old in G:
        s, t = G.pop(old), G.get(new)
        if t is None: G[new] = s; continue
        s['F'] = s['F'] + len(t['V']); G[new] = {c: np.concatenate([t[c], s[c]]) if np.ndim(t[c]) else t[c] for c in t}
print('laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=5.); print('shade', round(time.time() - t0, 1), 's')
PAVE = '../../crescent-tower/textures/pave'
LOOK = {'HeroMesh': ('mesh', 1., 0.), 'HeroBeam': (None, .5, .0), 'HeroWhite': (None, .42, .0), 'HeroSteel': (None, .5, .2), 'HeroConcrete': (None, .85, 0.), 'HeroPlaster': (None, .88, 0.), 'HeroDark': (None, .6, 0.), 'HeroRoof': (None, .9, 0.), 'HeroStone': (PAVE, 1., 1.), 'HeroGlass': ('../../mall-28/textures/pane', 1., 1.)}
DIRT = {'HeroMesh': .05, 'HeroBeam': .10, 'HeroWhite': .09, 'HeroSteel': .12, 'HeroConcrete': .16, 'HeroPlaster': .13, 'HeroDark': .1, 'HeroRoof': .28, 'HeroStone': .18, 'HeroGlass': .08}
for k, s in G.items():                          # shade in the corners, dust, rain that ran down
    a = np.clip(ao[k], 0, 1); V, N = s['V'].astype(float), s['N']; low = np.exp(-np.clip(V[:, 2] - .4, 0, 99)/.7)
    if k == 'HeroWhite': a = np.where((np.hypot(V[:, 0], V[:, 1]) > 66.8) & (np.abs(N[:, 2]) < .5), np.maximum(a, .96), a)          # the small sign must not darken the whole plate behind it
    f = .86 + .14*a if k == 'HeroMesh' else .72 + .28*a if k in ('HeroGlass', 'HeroBeam') else .38 + .62*a**.8
    f = f*(1 - DIRT[k]*glb.noise3(V*[1, 1, .2], 1.9, 5) - .05*glb.noise3(V, 9., 6))
    if k in ('HeroWhite', 'HeroConcrete', 'HeroPlaster'): f = f*(1 - .16*low)
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=('mesh', '../../mall-28/textures/pane'), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); arena.hull(); glb.write_hull(out, name)
