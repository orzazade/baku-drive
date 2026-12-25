"""Makes HyattRegency.glb and beside it HyattRegencyHit.glb, the plain hull cars bump into.
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/HyattRegency.glb [gpu=OPTIX] [quick] [names of parts: a b c link annex join]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, house
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'HyattRegency.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
house.build([w for w in words if w != 'quick'] or None); mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words)
LOOK = {'HeroStone': ('../../nizami-museum/textures/plaster', 1., 0.), 'HeroPane': ('pane', 1., 1.), 'HeroWood': (None, .42, 0.), 'HeroPaint': (None, .5, 0.), 'HeroRoof': (None, .85, 0.), 'HeroGlow': (None, .5, 0.), 'HeroTile': (None, .8, 0.)}
for k, s in S.items():
    V, N, a = s['V'].astype(float), s['N'], np.clip(ao[k], 0, 1); f = s['F']; lit = np.zeros(len(a)); np.maximum.at(lit, f.ravel(), np.repeat(a[f].max(1), 3)); a = np.where(a < .06, np.where(lit < .06, .75, lit), a)
    if k in ('HeroStone', 'HeroRoof', 'HeroTile'):
        big, small = glb.noise3(V, 7., 1), glb.noise3(V, 1.1, 2); run = np.clip(glb.noise3(V*(1, 1, .08), .45, 5)*1.8 - .6, 0, 1); up = np.abs(N[:, 2]) < .5
        left = (1 - .05*(big - .35) - .04*(small - .4))*(1 - .30*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small))*(1 - .10*run*up)*(1 - .12*np.exp(-np.maximum(V[:, 2], 0)/.5)*(.5 + small)*up)
        s['C'] = mason.soiled(s['C'].astype(float), np.clip(left, .25, 1.05))
    elif k != 'HeroPane': s['C'] = s['C']*(.72 + .28*a[:, None])
    s['C'] = np.clip(s['C'], 0, 1)
mason.weld(); glb.count(S, 24); size = glb.write(out, 'HyattRegency', S, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow={'HeroGlow': (1., .80, .52)})
house.hull(); glb.write_hull(out, 'HyattRegency'); V = np.concatenate([s['V'] for s in S.values()]); print('outer lines', [round(float(x), 2) for x in (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max())], 'top', round(float(V[:, 2].max()), 2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
