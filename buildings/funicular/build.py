"""Makes the pieces of the funicular of Baku, each with the plain hull cars bump into (<Name>Hit.glb). The name of the file tells which one is made:
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/FunicularLower.glb       (or FunicularUpper, FunicularLine, FunicularCar, FunicularTrack, FunicularWalk)
For trials: quick (no shade in the corners), gpu=OPTIX (shade from the graphics card), heavy=30 (the heaviest parts)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, cladding, lower, upper, rails, car, line
box = mason.hull_box
def car_hull(): box(-1.22, 1.22, -car.L - .35, car.L + .35, .06, 3.1)
def track_hull(): box(-1.39, 1.39, -3., 3., -1.5, 0.)
def walk_hull(): box(-.55, .62, -3., 3., -1.5, .1); box(.0, .62, -3., 3., .1, 1.05)
MODELS = {'FunicularLower': (lower.lower, lower.hull, 5.), 'FunicularUpper': (upper.upper, upper.hull, 5.), 'FunicularCar': (car.car, car_hull, 1.2), 'FunicularTrack': (rails.track, track_hull, .7), 'FunicularWalk': (rails.walk, walk_hull, .7), 'FunicularLine': (line.line, line.hull, 1.2)}      # what lays it, its hull, how far the shade reaches
words, opt = glb.options(sys.argv); quick = 'quick' in words; out = opt.get('out', os.path.join(here, 'FunicularLower.glb')); name = os.path.splitext(os.path.basename(out))[0]
if name not in MODELS: sys.exit(f'{name}: the file must be named after one of {", ".join(MODELS)}')
lay, hull, reach = MODELS[name]; t0 = time.time(); mason.rng = np.random.default_rng(2012); cladding.reseed(2012); lay(); mason.gather(); G = mason.store; print(name, 'laid', sum(len(s['F']) for s in G.values()), 'triangles', round(time.time() - t0), 's', flush=True)
ao = glb.shade(G, opt.get('gpu'), quick, reach=reach); print('shade', round(time.time() - t0), 's')
LOOK = {'HeroShell': ('shell', 1., 1.), 'HeroGlass': ('hall' if name == 'FunicularLower' else 'cafe', 1., 1.), 'HeroStone': ('../../absheron-hotel/textures/stone', 1., 1.), 'HeroSteel': (None, .38, .25), 'HeroFrame': (None, .42, .30), 'HeroPaint': (None, .42, .0), 'HeroGlow': (None, .35, .0)}
DIRT = {'HeroStone': .20, 'HeroSteel': .10, 'HeroFrame': .12, 'HeroPaint': .16, 'HeroGlow': .0}
for k, s in G.items():                          # shade in the corners, dust, damp at the foot
    a = np.clip(ao[k], 0, 1); V = s['V'].astype(float)
    if k in ('HeroShell', 'HeroGlass'): f = (.86 if k == 'HeroShell' else .70) + (.14 if k == 'HeroShell' else .30)*a; f = f*(1 - .10*glb.noise3(V, 3.1, 5))
    else: f = (.40 + .60*a**.8)*(1 - DIRT[k]*glb.noise3(V*[1, 1, .3], 1.1 if name not in ('FunicularLower', 'FunicularUpper') else 2.2, 5) - .05*glb.noise3(V, 9., 6))
    if k == 'HeroStone' and name in ('FunicularLower', 'FunicularUpper'): f = f*(1 - .16*np.exp(-np.clip(V[:, 2] + (1.65 if name == 'FunicularLower' else 0), 0, 99)/.45)*(.4 + .6*glb.noise3(V, .8, 8)))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(G, int(opt.get('heavy', 8))); size = glb.write(out, name, {k: G[k] for k in sorted(G)}, LOOK, os.path.join(here, 'textures'), flat=('shell', 'hall', 'cafe'), glow={'HeroGlow': (.9, .8, .6)}, bare=[k for k, v in LOOK.items() if v[0] is None]); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); hull(); glb.write_hull(out, name)
