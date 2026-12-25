"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a, q)
r = np.random.default_rng(1960); ramp = lambda x, a, b: np.clip((x - a)/(b - a), 0, 1)
# --- the glass roof: one triangle, left as seen from above (blue grey, the steel shows through at the edges), right as seen from below (the sky comes through)
H, W = 512, 512; y, x = (np.mgrid[:H, :W] + .5)/512; cloud = band(512, 1.5, 8, 3); A, B, C = np.array([.03, .03]), np.array([.97, .03]), np.array([.5, .97])
def far(p, q): d = (q - p)/np.linalg.norm(q - p); return (x - p[0])*-d[1] + (y - p[1])*d[0]
edge = np.minimum(np.minimum(far(A, B), far(B, C)), far(C, A)); seal = 1 - ramp(edge, .010, .018); under = ramp(edge, .018, .024)*(1 - ramp(edge, .046, .056))
out = np.array([.43, .47, .455])*(1 + .05*cloud[..., None]); out = out*(1 - .16*under[..., None]) ; out = out*(1 - seal[..., None]) + np.array([.28, .30, .295])*seal[..., None]
low = np.array([.43, .62, .74])*(1 + .05*cloud[..., None])*(.94 + .10*y[..., None]); low = low*(1 - seal[..., None]) + np.array([.08, .09, .095])*seal[..., None]
save('shell_color', enc(np.concatenate([out, low], 1))); s = np.stack([np.ones_like(x), .10 + .30*seal, .22*(1 - seal)], 2); t = np.stack([np.ones_like(x), .20 + .30*seal, np.zeros_like(x)], 2); save('shell_orm', np.concatenate([s, t], 1))
# --- two rooms behind panes, each 24 m wide and 10.5 m high, without a seam
H, W = 896, 2048; Q, U = np.mgrid[:H, :W]; U = (U + .5)/W*24; Q = (Q + .5)/H*10.5; wrap = lambda d: (d + 12) % 24 - 12
def lay(D, where, c): return np.where(where[..., None], np.asarray(c, float), D)
def room(name, D, mirror, more=(1, 1, 1)):
    D = D*more; M = np.array(mirror); s = 1 - D.mean(2)/(M.mean() + D.mean(2)); save(name + '_color', enc(np.clip(M + D - .04*(1 - s[..., None]), 0, 1)), 88); save(name + '_orm', np.stack([np.ones_like(U), np.full_like(U, .055), s], 2), 88)
bend = Q + .10*(U - 12)*np.sin(U*np.pi/12)*.3; g = 1.45; net = np.minimum.reduce([abs((v + .5) % 1 - .5) for v in (bend/(g*.866), U/1.5 + bend/(g*1.732), U/1.5 - bend/(g*1.732))])      # the net of the roof, bent like a vault
# below: light hall, a high wall of yellow stone, the hill with its trees through the far opening, the pale net above
D = np.array([.040, .062, .058])*(1 + .35*np.sin(U*np.pi/12 + 1))[..., None]*(1 + .10*np.sin(U*7.) + .10*np.sin(U*3.1 + Q*2.7))[..., None]
leaf = band(1024, 8, 70, 4)[:H, :1024]; leaf = np.concatenate([leaf, leaf], 1); D = np.where((abs(wrap(U - 5)) < 3.6)[..., None], np.array([.042, .066, .046])*(1 + .16*np.clip(leaf, -2, 2))[..., None], D)
for a, w, h, c in ((13.5, 3.1, 5.4, 1.), (19.6, 2.2, 4.3, .55), (0.4, 1.0, 5.0, .7)): D = np.where(((abs(wrap(U - a)) < w) & (Q < h))[..., None], c*np.array([.215, .195, .140])*((.80 + .10*np.sin(U*1.3))*(1 - .22*((Q*2.2) % 1 < .06)))[..., None], D)
for a, w, h in ((12.2, .55, 2.6), (15.2, .55, 2.6), (19.6, .75, 2.5)): D = lay(D, (abs(wrap(U - a)) < w) & (Q < h), (.030, .036, .034))
sky = ramp(Q, 5.2 + .7*np.sin(U*np.pi/12 + 1), 5.6 + .7*np.sin(U*np.pi/12 + 1))[..., None]; D = D*(1 - sky) + sky*np.where((net < .055)[..., None], np.array([.185, .205, .195]), np.array([.060, .105, .130])*(1 + .3*np.sin(U*np.pi/6 + 2))[..., None])
D = np.where((Q < .30)[..., None], np.array([.17, .17, .155])*(.6 + 1.2*Q)[..., None], D); up = (U - 3.0)*.34 + .1; D = lay(D, (abs(Q - up) < .10) & (U > 3.2) & (U < 9.5), (.20, .20, .19)); D = lay(D, (Q < up - .1) & (U > 3.2) & (U < 9.5) & (Q > .3), (.060, .062, .056))
for k in range(12): D = lay(D, (abs(wrap(U - 2*k - .35)) < .035) & (Q > .3), (.030, .042, .042))
for z in (3.3, 5.0): D = lay(D, abs(Q - z) < .03, (.030, .042, .042))
room('hall', D, (.046, .060, .062), (1.55, 1.50, 1.30))
# above: a dim room, tables and chairs, columns, a bar with lamps, the far panes with the bay behind them
D = np.array([.014, .031, .029])*(1 + .4*np.sin(U*np.pi/6) + .15*np.sin(U*2.6 + 1))[..., None]; far = ((U + .3) % 1.7 < 1.62) & (Q > .9) & (Q < 4.2) & (abs(wrap(U - 7)) < 5); D = np.where(far[..., None], np.array([.030, .062, .066])*(1 + .5*ramp(Q, 1.6, 1.8))[..., None], D)
D = np.where((Q < .45)[..., None], np.array([.050, .066, .058])*(.4 + 1.3*Q)[..., None], D)
for k in range(22):
    a, h = r.uniform(0, 24), r.uniform(.72, 1.0); D = lay(D, (abs(wrap(U - a)) < .38) & (abs(Q - h) < .035), np.array([.105, .135, .120])*r.uniform(.5, 1.2)); D = lay(D, (abs(wrap(U - a - r.uniform(-.2, .2))) < .035) & (Q < h) & (Q > .2), (.060, .080, .072))
for k in range(9): a = r.uniform(0, 24); D = lay(D, (abs(wrap(U - a)) < r.uniform(.10, .22)) & (Q < 4.4), np.array([.040, .064, .060])*r.uniform(.6, 1.4))
D = np.where((Q > 4.2)[..., None], np.array([.020, .030, .029]), D)
for k in range(9): a, z = r.uniform(0, 24), r.uniform(2.5, 3.6); D = D + np.array([.24, .20, .14])*np.exp(-((wrap(U - a)/.09)**2 + ((Q - z)/.09)**2))[..., None]
room('cafe', D, (.040, .064, .066), (1.2, 1.9, 1.75))
