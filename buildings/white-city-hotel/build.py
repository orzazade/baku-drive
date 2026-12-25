"""Makes the hotel on the boulevard of Baku White City: WhiteCityHotel.glb, and beside it the plain hull cars bump into (WhiteCityHotelHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/WhiteCityHotel.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, hotel
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'WhiteCityHotel'; out = opt.get('out', os.path.join(here, name + '.glb')); t0 = time.time()
mason.rng = cw.rng = np.random.default_rng(4)
def lay(k): hotel.PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
for k in [w for w in words if w != 'quick'] or hotel.PARTS: lay(k)
mason.gather(); G = mason.store; print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=5.); print('shade', round(time.time() - t0), 's')
LOOK = {'HeroStone': (None, .55, .0), 'HeroCarve': ('carve', 1., 1.), 'HeroDark': (None, .42, .30), 'HeroGlass': ('../../absheron-hotel/textures/pane', 1., 1.), 'HeroMint': (None, .16, .0), 'HeroSteel': (None, .42, .35), 'HeroPaint': (None, .75, .0), 'HeroRoof': (None, .92, .0)}
DIRT = {'HeroStone': .13, 'HeroCarve': .13, 'HeroDark': .12, 'HeroMint': .08, 'HeroSteel': .14, 'HeroPaint': .16, 'HeroRoof': .30}
for k, s in G.items():                          # shade in the corners, dust, and rain that ran down the walls
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); N = s['N']
    if k == 'HeroGlass': f = .75 + .25*a
    else:
        f = (.42 + .58*a**.8)*(1 - DIRT[k]*glb.noise3(V*[1, 1, .18], 2.2, 5) - .07*glb.noise3(V, 12., 6))
        if k in ('HeroStone', 'HeroCarve'): f = f*(1 - .16*np.exp(-np.clip(V[:, 2], 0, 99)/.7))*(1 - .10*np.exp(-np.abs(V[:, 2] - 16.2)/.35))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=('../../absheron-hotel/textures/pane',), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hotel.hull(); glb.write_hull(out, name)
