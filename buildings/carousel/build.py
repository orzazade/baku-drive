"""Makes Carousel.glb and the plain hull cars bump into (CarouselHit.glb).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/Carousel.glb
For trials: quick (no shade in the corners), gpu=OPTIX (shade on the graphics card).
The file holds two meshes: the house (named like the file) and <Name>Turn, the part that turns about the upright line through its zero, against the clock seen from above."""
import sys, os, time
import numpy as np
from math import radians, sin, cos, tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import mason, glb, house, ride, yard, shape as Z
words, opt = glb.options(sys.argv); out = opt['out']; NAME = os.path.splitext(os.path.basename(out))[0]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); t0 = time.time()
house.build(); yard.build(); ride.build(); S = mason.store; mason.gather()
for s in S.values(): s['V'] = s['V'] + [0, 0, Z.TERRACE]
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=2.4)
LOOK = {'Marble': ('marble', 1., 0.), 'Paint': (None, .42, 0.), 'Landscape': ('landscape', 1., 0.), 'Bulb': (None, .16, 0.), 'Pane': ('pane', 1., 0.), 'Frame': (None, .40, .3), 'Paving': ('paving', 1., 0.), 'TurnPaint': (None, .38, 0.), 'TurnPanel': ('panel', 1., 0.), 'TurnBrass': (None, .30, .75)}
for k, s in S.items():
    P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1); big, small = glb.noise3(P, 3., 1), glb.noise3(P, .35, 2); z = P[:, 2]
    if k in ('Marble', 'Paint', 'Landscape'):
        left = 1 - .10*(big - .4) - .07*(small - .4) - .10*np.clip(N[:, 2] - .4, 0, 1)*(.4 + big); left *= 1 - .50*np.clip(.80 - a, 0, 1)/.80*(.75 + .5*small); left *= 1 - .16*np.clip(glb.noise3(P*(1, 1, .12), .30, 5)*1.8 - .8, 0, 1)*(abs(N[:, 2]) < .5); C = mason.soiled(C, np.clip(left, .2, 1.05))
    elif k == 'Paving': C = C*(1 - .16*(big - .4) - .10*(small - .4))[:, None]*(.45 + .55*a)[:, None]
    elif k == 'Pane': C = C*(.70 + .30*a)[:, None]
    elif k.startswith('Turn'): C = C*((.42 + .58*np.clip(a*1.35, 0, 1))*(1 - .06*(small - .4)))[:, None]
    else: C = C*((.60 + .40*a)*(1 - .08*(small - .4)))[:, None]
    s['C'] = np.clip(C, 0, 1)
mason.weld(); glb.count(S, 14); turn = {k: NAME + 'Turn' for k in LOOK if k.startswith('Turn')}; size = glb.write(out, NAME, {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('marble', 'landscape', 'pane', 'paving', 'panel'), own=turn); print(out, f'{size/1e6:.1f} MB in', round(time.time() - t0), 's')
# --- the hull. Heights from zero
mason.hull.clear(); prism = mason.hull_prism; T = Z.TERRACE; F = Z.FOOT + T; at = lambda a, r, u=0.: (r*sin(radians(a)) + u*cos(radians(a)), -r*cos(radians(a)) + u*sin(radians(a)))
round_ = lambda n, r, z0, z1, s=.5: prism([at((i + s)*360/n, r) for i in range(n)], z0, z1)
round_(40, Z.EDGE + .04, F, T); round_(30, 9.18, T - .1, 6.40); [round_(20, r, z - .35, z + 1.0) for r, z in ((7.2, 6.55), (5.0, 7.45), (2.8, 8.4), (.72, 9.2))]; round_(8, .70, 9.6, 11.5)
for k in range(yard.PANELS):
    if (k - yard.GAP) % yard.PANELS == 0: continue
    a, b = yard.FIRST + k*yard.STEP, yard.FIRST + (k + 1)*yard.STEP; r = Z.FENCE; prism([at(a, r - .26), at(a, r + .26), at(b, r + .26), at(b, r - .26)][::-1], T - .1, T + 1.15)
w = yard.WAY; prism([at(w, Z.EDGE - .1, -1.05), at(w, Z.EDGE + 2.35, -1.05), at(w, Z.EDGE + 2.35, 1.05), at(w, Z.EDGE - .1, 1.05)][::-1], F, [T, -.02, -.02, T][::-1])
for s in (-1, 1): prism([at(w, Z.FENCE - .1, .96*s - .25), at(w, Z.FENCE + 3.08, .96*s - .25), at(w, Z.FENCE + 3.08, .96*s + .25), at(w, Z.FENCE - .1, .96*s + .25)][::-1], F, [T + 1.1, .8, .8, T + 1.1][::-1])
cx, cy = at(yard.KA, yard.KR); prism([(cx + (Z.KIOSK[2] + .12)*cos(q), cy + (Z.KIOSK[2] + .12)*sin(q)) for q in [radians(yard.KA + 90 - 110 + 60*i) for i in range(6)]], T - .1, T + 2.75)
prism([at(w, 11.2, -1.31), at(w, 16.3, -1.31), at(w, 16.3, 1.31), at(w, 11.2, 1.31)][::-1], T + 2.15, T + 2.72)
glb.write_hull(out, NAME)
