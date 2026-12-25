"""Makes the Aquatics Centre: AquaticsCentre.glb, and beside it the plain hull cars bump into (AquaticsCentreHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/AquaticsCentre.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, skin, base
import curtain as cw
words, opt = glb.options(sys.argv); name = 'AquaticsCentre'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'HeroRoof': ('metal', 1., 1.), 'HeroPlate': ('plate', 1., 1.), 'HeroFrame': (None, .42, .35), 'HeroGlass': ('hall', 1., 1.), 'HeroSky': ('sky', 1., 1.), 'HeroWhite': ('plaster', 1., 1.), 'HeroClay': ('clay', 1., 1.), 'HeroPave': ('pave', 1., 1.), 'HeroRail': (None, .08, .3), 'HeroLamp': (None, .5, 0.)}
mason.rng = cw.rng = np.random.default_rng(2015); skin.build(); base.build(); mason.gather(); S = mason.store; print('laid', round(time.time() - t0, 1), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=6.)
for k, s in S.items():                          # shade in the corners; dust and rain
    if k == 'HeroLamp': continue
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float); f = .78 + .22*a if k in ('HeroGlass', 'HeroSky', 'HeroRail') else .42 + .58*a**.8; dust = {'HeroWhite': .10, 'HeroPave': .12, 'HeroRoof': .05, 'HeroClay': .07}.get(k, .03); f = f*(1 - dust*glb.noise3(P*[1, 1, .4], 5., 5) - .04*glb.noise3(P, 1.3, 6))
    if k == 'HeroWhite': f = f*(1 - .16*np.clip(1 - np.abs(P[:, 2] - .15)/.9, 0, 1)*glb.noise3(P*[1, 1, .3], .8, 9))      # splashed foot of the walls
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('hall', 'sky'), glow={'HeroLamp': (.9, .75, .5)}); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); base.hull(); glb.write_hull(out, name)
