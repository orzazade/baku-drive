"""Makes the Baku bus terminal: BusTerminal.glb, and beside it the plain hull cars bump into (BusTerminalHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/BusTerminal.glb [part ...]
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, terminal
import curtain as cw
words, opt = glb.options(sys.argv); quick = 'quick' in words; name = 'BusTerminal'; out = opt.get('out', os.path.join(here, name + '.glb')); t0 = time.time()
mason.rng = cw.rng = np.random.default_rng(41)
def lay(k): terminal.PARTS[k](); print(k, round(time.time() - t0), 's', flush=True)
for k in [w for w in words if w != 'quick'] or terminal.PARTS: lay(k)
mason.gather(); G = mason.store; print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in G.values()), 'triangles')
ao = glb.shade(G, opt.get('gpu'), quick, reach=6.); print('shade', round(time.time() - t0), 's')
LOOK = {'HeroWhite': (None, .46, .10), 'HeroBlue': (None, .36, .35), 'HeroSteel': (None, .42, .45), 'HeroDark': (None, .70, .0), 'HeroPaint': (None, .50, .0), 'HeroGlass': ('pane', 1., 1.), 'HeroSky': (None, .16, .40), 'HeroVault': (None, .28, .30), 'HeroFloor': ('../../crescent-tower/textures/pave', 1., 1.)}
DIRT = {'HeroWhite': .20, 'HeroBlue': .16, 'HeroSteel': .16, 'HeroDark': .10, 'HeroPaint': .16, 'HeroVault': .30, 'HeroFloor': .30, 'HeroSky': .10}
for k, s in G.items():                          # shade in the corners, dust, and rain that ran down the panels
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float); N = s['N']
    if k == 'HeroVault': a = np.where(N[:, 2] > 0, .93, a)          # its corners lie under the bars; the glass between them is in the open
    if k == 'HeroGlass': f = .72 + .28*a
    else:
        f = (.40 + .60*a**.8)*(1 - DIRT[k]*glb.noise3(V*[1, 1, .22], 2.6, 5) - .10*glb.noise3(V, 11., 6))*(1 - .10*np.clip(N[:, 2] - .5, 0, 1)*2)
        if k in ('HeroWhite', 'HeroFloor'): f = f*(1 - .18*np.exp(-np.clip(V[:, 2], 0, 99)/.9))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 14))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(os.path.dirname(here), 'mall-28', 'textures'), flat=('pane',), bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); terminal.hull(); glb.write_hull(out, name)
