"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
import darkpanes
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# Panes: 8 x 4 cells. 0 to 11: dark rooms, some with a blind part of the way; 12 to 19: light blinds, down or nearly; 20, 21: rooms with a lamp on; the top row: 24, 25 the closed strips
# between two floors; 22, 23, 26, 27 lit shops; 28 to 31 large pictures for shop windows, invented (round 2). A pane sends back MIRROR of the sky and shows a little of the room D behind the tinted glass.
# Base colour c and metal m are solved from c*m + .04*(1 - m) = MIRROR and c*(1 - m) = D.
W, H = 192, 384; MIRROR = np.array([.40, .455, .475]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H; near = lambda d, w: np.clip(d/w, 0, 1)
def picture(u, v, k):
    """Four large pictures, nothing real: evening over the sea, a pomegranate, a carpet star, folds of cloth."""
    mix = lambda a, b, t: np.asarray(a)*(1 - t[..., None]) + np.asarray(b)*t[..., None]; far = lambda x, y, sx, sy: np.hypot((u - x)/sx, (v - y)/sy)
    if k == 0: D = mix((.75, .30, .10), (.10, .12, .34), np.clip((v - .35)*1.7, 0, 1)); D = np.where((v < .35)[..., None], mix((.02, .05, .11), (.45, .22, .10), np.exp(-((u - .62)/.07)**2)*(.6 + .4*np.sin(v*260))), D); return np.where((far(.62, .47, .08, .13) < 1)[..., None], (.95, .66, .28), D)
    if k == 1: D = mix((.62, .58, .50), (.40, .36, .30), v); D = np.where((far(.5, .46, .21, .30) < 1)[..., None], mix((.50, .02, .03), (.16, .01, .02), np.clip(far(.45, .54, .32, .5), 0, 1)), D); q = (np.abs(u - .5) < .06*(1 + 3*(v - .74))) & (v > .74) & (v < .84); D = np.where(q[..., None], (.38, .03, .03), D); return np.where((far(.44, .56, .04, .05) < 1)[..., None], (.85, .45, .40), D)
    if k == 2: a, b = np.abs(u - .5)*2, np.abs(v - .5)*2; s = np.floor((a + b)*7) % 4; D = np.array([(.36, .03, .03), (.70, .60, .42), (.03, .06, .16), (.55, .28, .06)])[s.astype(int)]; return np.where((np.maximum(a, b) > .88)[..., None], (.08, .02, .02), D)
    f = .5 + .5*np.sin(u*21 + 2.2*np.sin(v*5.) + 1.2*np.sin(v*11 + u*4)); D = mix((.04, .07, .20), (.55, .60, .78), f**2); return np.where((far(.68, .40, .10, .16) < 1)[..., None], (.86, .70, .36), D)


for k in range(32):
    r = np.random.default_rng(700 + k); blind = np.array([.105, .104, .094]); D0 = np.array([.010, .014, .016]); rough = np.full((H, W), .04 + .015*r.random()); M = MIRROR*(1 + r.normal(0, .010)); ceiling = np.exp(-((v - .97)/.05)**2); desk = np.exp(-((v - .20)/.09)**2)*(r.random() < .6)
    if k >= 24: M = MIRROR*r.uniform(.86, .93); D = np.array([.036, .042, .044])*r.uniform(.85, 1.2)*(.8 + .2*near(np.minimum(v, 1 - v) - .06, .05))[..., None]; rough = rough + .02
    elif k < 20:
        end = r.choice([1.1, 1.1, .75, .88]) if k < 12 else r.choice([-.1, -.1, .12, .3]); drop = v > end; fold = 1 + .07*np.sin(v*r.uniform(90, 140))*(k % 3 == 0) + .06*np.sign(np.sin(u*r.uniform(40, 60)))*(k % 3 == 1)
        D = np.where(drop[..., None], blind*(fold*(1 + r.normal(0, .10)))[..., None], D0*(1.4 + 1.2*desk + 2.2*ceiling)[..., None])
    else: D = np.array([.105, .078, .046])*(.25 + .75*np.exp(-((v - .78)/.35)**2) + 1.6*np.exp(-((v - .88)/.014)**2)*(np.abs(u - .5) < .32) - .5*desk)[..., None]; D = np.clip(D, .004, 1)
    if k == 21: D = np.array([.46, .325, .165])*(.75 + .45*np.exp(-((v - .9)/.3)**2) + .05*np.sin(u*19))[..., None]; M = np.array([.07, .072, .075])          # a high lit hall
    if k in (22, 23, 26, 27, 28, 29, 30, 31):
        darkpanes.W, darkpanes.H = W, H; D = picture(u, v, k - 28) if k >= 28 else darkpanes.shop(u, v, r); D = D if k >= 28 else 2.6*(.35*D + .65*D.mean(2, keepdims=True)*np.array([1.18, 1., .72])); M = np.array([.045, .047, .050]); rough = rough*0 + .10
    m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(19)
# Paving: sawn granite slabs 80 x 40 cm in running bond
row = np.floor(v*6).astype(int); x = (u*3 + .5*(row % 2)) % 3; c = np.floor(x).astype(int); fx, fy = x % 1, v*6 % 1; one = r.normal(size=(6, 3))[row, c]; joint = (np.minimum(fx, 1 - fx)*.8 < .005) | (np.minimum(fy, 1 - fy)*.4 < .005); grain, cloud = band(n, 150, 420, 34), band(n, 3, 12, 35)
save('pave_color', enc((.86 + .045*one + .04*grain + .03*cloud)*(1 - .45*joint)), 90); save('pave_normal', normal(.05*grain - 1.2*joint, .5), 88); save('pave_orm', orm(1 - .4*joint, np.clip(.70 + .05*grain + .05*cloud, 0, 1)), 85)
# Dark polished granite of plinth and kerb
speck, vein = band(n, 90, 380, 41), band(n, 4, 22, 42); save('stone_color', enc(np.clip(.84 + .11*speck + .04*vein, .1, 1)), 88); save('stone_normal', normal(.04*speck, .4), 85); save('stone_orm', orm(np.ones((n, n)), np.clip(.36 + .05*speck + .04*vein, 0, 1)), 82)

# Plates: painted metal or fine concrete, almost even, with faint clouds and runs of rain
grain, cloud, run = band(n, 120, 420, 51), band(n, 2, 9, 52), np.roll(np.repeat(band(n, 6, 60, 53)[:1], n, 0), 3, 1); save('plate_color', enc(np.clip(.92 + .014*grain + .012*cloud + .010*run, .1, 1)), 88); save('plate_normal', normal(.012*grain + .03*band(n, 1, 3, 54), .5), 85); save('plate_orm', orm(np.ones((n, n)), np.clip(.52 + .03*grain + .025*cloud, 0, 1)), 82)
# Light travertine in low courses, 8 to a tile of 2.4 m, each course a little lighter or darker, with fine lying veins
row = np.floor(v*8).astype(int); fy = v*8 % 1; x = u*2 + .5*(row % 2); c = np.floor(x).astype(int) % 2; fx = x % 1; one = np.random.default_rng(61).normal(size=(8, 2))[row, c]; joint = (np.minimum(fx, 1 - fx)*1.2 < .004) | (np.minimum(fy, 1 - fy)*.3 < .006); vein = band(n, 6, 90, 62, .12, 1.); grain = band(n, 150, 420, 63)
save('clad_color', enc(np.clip((.88 + .030*one + .035*vein + .018*grain + .02*band(n, 2, 8, 64))*(1 - .42*joint), .05, 1)), 88); save('clad_normal', normal(-1.4*joint + .06*vein, .5), 86); save('clad_orm', orm(1 - .4*joint, np.clip(.72 + .04*vein, 0, 1)), 82)
