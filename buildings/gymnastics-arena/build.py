"""Makes the National Gymnastics Arena: GymnasticsArena.glb, and beside it the plain hull cars bump into (GymnasticsArenaHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/GymnasticsArena.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, skin, grounds
import curtain as cw
words, opt = glb.options(sys.argv); name = 'GymnasticsArena'; out = opt.get('out', here); out = out if out.endswith('.glb') else os.path.join(out, name + '.glb'); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
LOOK = {'HeroRibbonBlue': (None, .55, 0.), 'HeroRibbonRed': (None, .55, 0.), 'HeroRibbonGreen': (None, .55, 0.), 'HeroSteel': (None, .4, 0.), 'HeroFrame': (None, .45, .3), 'HeroGlass': ('hall', 1., 1.), 'HeroStone': ('stone', 1., 1.), 'HeroRoof': ('roof', 1., 1.), 'HeroPave': ('pave', 1., 1.)}
mason.rng = cw.rng = np.random.default_rng(2014); skin.build(); grounds.build(); mason.gather(); S = mason.store; print('laid', round(time.time() - t0, 1), 's', flush=True)
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=6.)
for k, s in S.items():                          # shade in the corners; dust and rain
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    f = .75 + .25*a if k == 'HeroGlass' else .62 + .38*a if k.startswith('HeroRibbon') else .40 + .60*a**.8; f = f*(1 - {'HeroStone': .08, 'HeroPave': .10, 'HeroRoof': .06}.get(k, .03)*glb.noise3(P*[1, 1, .5], 6., 5) - .04*glb.noise3(P, 1.3, 6)*(not k.startswith('HeroRibbon')))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 16); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('hall',)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
mason.hull.clear(); grounds.hull(); glb.write_hull(out, name)
