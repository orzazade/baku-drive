"""Makes the Baku Olympic Stadium: OlympicStadium.glb, and beside it the plain hull cars bump into (OlympicStadiumHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/OlympicStadium.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, skin, bowl
import curtain as cw
words, opt = glb.options(sys.argv); name = 'OlympicStadium'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'HeroSkin': (None, .34, 0.), 'HeroSteel': (None, .42, 0.), 'HeroRoof': (None, .38, .2), 'HeroDark': (None, .55, 0.), 'HeroLamp': (None, .3, 0.), 'HeroGlass': ('hall', 1., 1.), 'HeroConcrete': ('concrete', 1., 1.), 'HeroPave': ('pave', 1., 1.), 'HeroSeats': ('seats', 1., 1.), 'HeroField': ('field', 1., 1.)}
mason.rng = cw.rng = np.random.default_rng(2015); skin.build(); bowl.build(); mason.gather(); S = mason.store; print('laid', round(time.time() - t0, 1), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=7.)
for k, s in S.items():                          # shade in the corners; dust and rain on concrete, cushions and roof
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    f = .75 + .25*a if k in ('HeroGlass', 'HeroField') else .60 + .40*a if k == 'HeroSkin' else .38 + .62*a**.8; f = f*(1 - {'HeroConcrete': .10, 'HeroPave': .10, 'HeroRoof': .07, 'HeroSkin': .03}.get(k, .03)*glb.noise3(P*[1, 1, .5], 6., 5) - .05*glb.noise3(P, 1.3, 6)*(k != 'HeroSkin'))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('hall', 'field')); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); bowl.hull(); glb.write_hull(out, name)
