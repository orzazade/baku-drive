"""Makes Port Baku: PortBakuTower1.glb, PortBakuTower2.glb, PortBakuMall.glb, and beside each the plain hull cars bump into (<Name>Hit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/PortBakuMall.glb [gpu=OPTIX] [quick]
The file name says which of the three is made. gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, shape
import curtain as cw
words, opt = glb.options(sys.argv); out = opt.get('out', ''); name = os.path.basename(out)[:-4]
if name not in shape.PLACE: sys.exit('out= must end in ' + ', '.join(k + '.glb' for k in shape.PLACE))
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time(); mason.rng = cw.rng = np.random.default_rng(1507 + list(shape.PLACE).index(name))
if name == 'PortBakuMall': import mall; mall.build(); parts = mall.hull()
else: import towers; {'1': towers.tower1, '2': towers.tower2}[name[-1]](); parts = {'1': towers.hull1, '2': towers.hull2}[name[-1]]()
LOOK = {'Glass': ('pane', 1., 1.), 'Frame': (None, .46, .35), 'Plate': ('plate', 1., 1.), 'Clad': ('clad', 1., 1.), 'Dark': (None, .85, 0.), 'Pave': ('pave', 1., 1.), 'Stone': ('stone', 1., 1.), 'Roof': (None, .88, 0.), 'Glow': (None, .5, 0.), 'Neon': (None, .5, 0.)}
mason.gather(); S = mason.store; ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=5.)
for k, s in S.items():                          # shade in the corners, and dust and rain on everything that is not glass
    a = np.clip(ao[k], 0, 1); P = s['V'].astype(float)
    if k == 'Glass': f = .74 + .26*a
    elif k in ('Glow', 'Neon'): f = np.ones(len(a))
    else: f = (.42 + .58*a**.8)*(1 - {'Pave': .15, 'Plate': .06, 'Clad': .10, 'Stone': .10, 'Roof': .16}.get(k, .05)*glb.noise3(P, 5., 5) - .05*glb.noise3(P, 1.1, 6))
    s['C'] = np.clip(s['C']*f[:, None], 0, 1)
mason.weld(); glb.count(S, 14); size = glb.write(out, name, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), glow={'Glow': (.50, .44, .35), 'Neon': (.52, .27, .46)}); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's', flush=True)
for poly, z0, z1 in parts: mason.hull_prism(shape.local(name, poly), z0, z1)
glb.write_hull(out, name)
