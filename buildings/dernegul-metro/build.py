"""Makes one of the four entrances of the metro station Dernegul: DernegulMetro1, 3 and 4 are halls of blue glass (hall.py), DernegulMetro2 is a stone house (house.py). The name of the file says which;
beside it the plain hull cars bump into (<Name>Hit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/DernegulMetro1.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, hall, house, bodies
import curtain as cw, cladding
words, opt = glb.options(sys.argv); quick = 'quick' in words; out = opt.get('out', os.path.join(here, 'DernegulMetro1.glb')); name = os.path.splitext(os.path.basename(out))[0]; kind = int(name[-1]); assert name == f'DernegulMetro{kind}' and kind in (1, 2, 3, 4), name; t0 = time.time(); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
for q in (hall, house): q.dice = np.random.default_rng(1970 + kind)
mason.rng = cw.rng = np.random.default_rng(kind); cladding.reseed(kind); bodies.SIZE.update(HeroStone=2.2, HeroConcrete=3., HeroBlocks=2.4, HeroGranite=1.4)
PARTS, hull = (house if kind == 2 else hall).parts(kind)
for k in [w for w in words if w != 'quick'] or PARTS: PARTS[k](); print(k, round(time.time() - t0, 1), 's', flush=True)
mason.gather(); G = mason.store
print('laid', round(time.time() - t0, 1), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=2.5); print('shade', round(time.time() - t0, 1), 's')
STONE, PANE = '../../crescent-tower/textures/stone', '../../mall-28/textures/pane'
LOOK = {'HeroGlass': ('view', 1., 0.), 'HeroPane': (PANE, 1., 1.), 'HeroVault': (None, .12, 0.), 'HeroStone': (STONE, 1., 0.), 'HeroGranite': (STONE, .55, 0.), 'HeroBlocks': ('blocks', 1., 0.), 'HeroConcrete': (None, .85, 0.), 'HeroSteel': (None, .45, .1)}
DIRT = {'HeroGlass': .06, 'HeroPane': .08, 'HeroVault': .18, 'HeroStone': .15, 'HeroBlocks': .20, 'HeroGranite': .14, 'HeroConcrete': .16, 'HeroSteel': .07}
for k, s in G.items():                          # shade in the corners, dust, rain that ran down
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); low = np.exp(-np.clip(V[:, 2] - .02, 0, 99)/.4)
    f = .72 + .28*a if k in ('HeroGlass', 'HeroPane', 'HeroVault') else .55 + .45*a**.8
    if k == 'HeroSteel' and kind != 2: f = np.where((np.abs(V[:, 0]) < hall.X1 - .1) & (np.abs(V[:, 1]) < 9.) & (V[:, 2] > hall.SILL), .82 + .18*a, f)          # light falls through the thin white roof
    f = f*(1 - DIRT[k]*glb.noise3(V*[1, 1, .22], 1.6, 5) - .05*glb.noise3(V, 7., 6))
    if k == 'HeroStone' and kind == 2: f = f*(1 - .22*np.exp(-np.clip(house.STRING - V[:, 2], 0, 99)/.8)*(V[:, 2] < house.STRING)*glb.noise3(V*[1, 1, .1], .5, 9))          # rain below the ledge
    if k in ('HeroStone', 'HeroConcrete', 'HeroGranite'): f = f*(1 - .14*low)
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=(PANE, 'view'), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hull(); glb.write_hull(out, name)
