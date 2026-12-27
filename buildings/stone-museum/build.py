"""Makes StoneMuseum.glb and the plain hull cars bump into (StoneMuseumHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/StoneMuseum.glb
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card)."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, hall, machine, garden, shape as Z
words, opt = glb.options(sys.argv); out = opt['out']; NAME = os.path.splitext(os.path.basename(out))[0]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
hall.build(); machine.build(); garden.build(); S = mason.store; mason.gather(); ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=3.)
LOOK = {'Rubble': ('rubble', 1., 0.), 'Ashlar': ('ashlar', 1., 0.), 'Trim': ('trim', 1., 0.), 'Pane': ('pane', 1., 0.), 'Mesh': ('mesh', 1., 1.), 'Frame': (None, .45, .3), 'Roof': (None, .50, .1), 'Iron': (None, .52, .35), 'Pipe': (None, .62, 0.), 'HeroLeaf': (None, .66, 0.)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1); big, small = glb.noise3(P, 6., 1), glb.noise3(P, .9, 2); z = P[:, 2]
    if k in ('Rubble', 'Ashlar', 'Trim'):
        left = 1 - .15*(big - .4) - .09*(small - .4) - .18*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big); left *= 1 - .42*np.clip(.72 - a, 0, 1)/.72*(.6 + .8*small); left *= 1 - .20*np.exp(-np.clip(z - .1, 0, 9)/.5)*(.5 + small)
        run = np.clip(glb.noise3(P*(1, 1, .10), .6, 5)*1.8 - .75, 0, 1); left *= 1 - .14*run*(abs(N[:, 2]) < .5); C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k == 'Pane': C = C*(.72 + .28*a)[:, None]
    elif k == 'HeroLeaf': C = C*(.50 + .50*a[:, None])
    elif k == 'Mesh': C = C*(.80 + .20*a)[:, None]
    else: C = C*((.62 + .38*a)*(1 - .10*(big - .4) - .08*(small - .4)))[:, None]
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 10); size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('pane',), bare=('HeroLeaf',)); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
# --- the hull
mason.hull.clear(); box, prism = mason.hull_box, mason.hull_prism; rk = lambda d: Z.rake(d) + .02
for c, y0, d0, d1 in ((Z.CL, Z.FL, Z.CL - Z.X0, Z.VALLEY - Z.CL), (Z.CR, Z.FR, Z.CR - Z.VALLEY, Z.X1 - Z.CR)):
    box(c - d0 - (.3 if c < 0 else .6), c + d1 + (.3 if c > 0 else 0), y0 - .3, Z.BACK + .3, Z.FOOT, 2.75); box(c - d0, c + d1, y0, Z.BACK, 2.7, Z.roof(12.) + .1)
    for s, d in ((-1, d0), (1, d1)): prism([(c, y0), (c + s*d, y0), (c + s*d, Z.BACK), (c, Z.BACK)], 17.5, [rk(0), rk(d), rk(d), rk(0)])
    prism([(c - 3.7, y0), (c, y0), (c, Z.BACK), (c - 3.7, Z.BACK)], 20., [23.1, 24.9, 24.9, 23.1]); prism([(c, y0), (c + 3.7, y0), (c + 3.7, Z.BACK), (c, Z.BACK)], 20., [24.9, 23.1, 23.1, 24.9])
box(-2.5, Z.IN, -10.55, Z.FL, 5.6, 19.7); box(-14.95, Z.IN, -11.3, Z.FL, Z.FOOT, 4.9); box(*Z.BLOCK[:4], Z.FOOT, 6.4); box(-17.15, -9.35, -33.3, -15.85, 5.8, 6.45); box(-15., -11., -34.8, -21.4, 6.4, 9.2); box(-17.5, -16., -30.8, -27.2, 1.95, 5.8)
garden.hull()
glb.write_hull(out, NAME)
