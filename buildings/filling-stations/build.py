"""Builds one of the ten filling stations: the name of the file says which. FillingStation3.glb, and FillingStation3Hit.glb (what cars bump into) beside it.
nice blender -b --factory-startup --python-exit-code 1 -P build.py -- out=<dir>/FillingStation3.glb          all=<dir> builds all ten; quick: no shade in the corners, for trials"""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, bodies, station
from places import P
words, opt = glb.options(sys.argv); t0 = time.time(); bodies.SIZE['HeroConcrete'] = 2.4
LOOK = {'HeroPaint': (None, .42, 0.), 'HeroSteel': (None, .16, 1.), 'HeroConcrete': ('../../landmark/textures/slab', 1., 1.), 'HeroPane': ('pane', 1., 1.), 'HeroLamp': (None, .4, 0.), 'HeroGlow': (None, .5, 0.)}; LOOK.update(Glass=LOOK['HeroPane'], Lamp=LOOK['HeroLamp'])
GLOW = {'HeroLamp': (1., .95, .85), 'HeroGlow': (1., .30, .10), 'Lamp': (1., .95, .85)}
for out in [os.path.join(opt['all'], k + '.glb') for k in P] if 'all' in opt else [opt.get('out', os.path.join(here, 'FillingStation1.glb'))]:
    name = os.path.basename(out)[:-4]; mason.store.clear(); station.lay(name); S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), 'quick' in words)
    for k, s in S.items():
        V, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)[:, None]
        if k == 'HeroPaint': C = C*(.80 + .20*a)*(1 - .16*np.exp(-np.maximum(V[:, 2:], 0)/.35))*(1 - .10*(glb.noise3(V, 3., 4)[:, None] - .3)*(N[:, 2:] > .5))          # a little shade in corners, dirt at the foot and on what looks up
        if k == 'HeroConcrete': C = C*(.70 + .30*a)*(.94 + .12*glb.noise3(V, 1.3, 5)[:, None])
        s['C'] = np.clip(C, 0, 1)
    if P[name].get('night'):          # the names the game lights at night: one hall behind the glass; lamps and shining numbers together
        S['Glass'] = S.pop('HeroPane'); a, c = S.pop('HeroLamp'), S.pop('HeroGlow'); n = len(a['V']); S['Lamp'] = {k: n + len(c['V']) if k == 'n' else np.concatenate([a[k], c[k] + n if k == 'F' else c[k]]) for k in a}
    mason.weld(); glb.count(S, 4); size = glb.write(out, name, S, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow=GLOW, bare=('HeroPaint', 'HeroSteel', 'HeroLamp', 'HeroGlow', 'Lamp')); print(name, f'{size/1e6:.2f} MB', round(time.time() - t0), 's', flush=True); station.hull(name); glb.write_hull(out, name)
