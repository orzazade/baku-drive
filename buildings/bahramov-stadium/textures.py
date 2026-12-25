"""Makes the pictures in textures/: limestone, concrete, the track with its field, roof tiles, and what one sees behind the glass. From numbers, no photograph.
nice blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q); half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3)); cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)

# 1. Limestone, sawn: grain, faint beds, small holes; no joints, those are cut in the model. One picture covers 2.2 m.
n = 1024; pore = np.clip(band(n, 60, 240, 6) - 1.75, 0, 1.2); beds = band(n, 5, 40, 2, .22, 1.); g = .885 + .022*band(n, 180, 480, 3) + .028*band(n, 20, 90, 4) + .026*band(n, 2, 8, 5) + .022*beds - .17*pore; w = .012*band(n, 2, 8, 9)
save('stone_color', enc(np.clip(np.stack([g*(1 + w), g*.997, g*(.985 - w)], 2), 0, 1))); save('stone_normal', normal(.5*band(n, 180, 480, 3) + .5*band(n, 20, 90, 4) + .3*beds - 2.4*pore, .05), 84); save('stone_orm', half(orm(1 - .3*pore, np.clip(.84 + .03*band(n, 20, 90, 3), 0, 1))), 80)

# 2. Concrete and asphalt, without joints. One picture covers 4 m.
g = 1 + .035*band(n, 2, 9, 11) + .05*band(n, 150, 400, 12) + .03*band(n, 20, 80, 13); save('pave_color', enc(np.clip((g/g.mean()*.82)[..., None]*np.array([1., .985, .955]), 0, 1))); save('pave_normal', normal(band(n, 150, 400, 12), .07), 80); save('pave_orm', half(orm(np.ones((n, n)), np.clip(.84 + .04*band(n, 3, 20, 14), .6, .97))), 80)

# 3. Track and field, the right half (the left is its mirror): 0 to 95 m across, 70 m on either side of the middle. Rows run from the front (north) to the back.
w, h = 2048, 2048; Y, X = np.mgrid[0:h, 0:w]; x, y = (X + .5)/w*95., (Y + .5)/h*140 - 70; r = np.random.default_rng(3); soft = band(n, 3, 30, 21).repeat(2, 0).repeat(2, 1); fine = r.normal(size=(h, w))
RED, GREEN, GRASS = np.array([.36, .115, .085]), np.array([.17, .36, .20]), np.array([.075, .165, .030]); c = np.ones((h, w, 3))*RED*np.array([.92, .95, 1.]); d = np.hypot(np.clip(x - 42.195, 0, None), y); lane = (d - 36.5)/1.22
c[(lane > 0) & (lane < 8)] = RED; c[(lane >= 8) & (lane < 9.9)] = GREEN; bend = (d < 36.5) & (x > 53.2); c[bend] = np.array([.10, .24, .13]); near = lambda v, t, q=.055: np.abs(v - t) < q; L = (np.abs(lane - np.round(lane)) < .05) & (lane > -.06) & (lane < 8.06); c[L] = [.62, .55, .52]
grass = (x < 53.) & (np.abs(y) < 34.9); s = np.where(np.floor((x + 2.75)/5.5) % 2 == 0, 1.16, .86); c = np.where(grass[..., None], GRASS*s[..., None], c); ay = np.abs(y); q = .075
L = near(ay, 34, q) & (x < 52.5 + q) | near(x, 52.5, q) & (ay < 34) | near(x, 0, q) & (ay < 34) | near(np.hypot(x, y), 9.15, q) | (np.hypot(x, y) < .2) | near(ay, 20.16, q) & (x > 36) & (x < 52.5) | near(x, 36, q) & (ay < 20.16) | near(ay, 9.16, q) & (x > 47) & (x < 52.5) | near(x, 47, q) & (ay < 9.16) | near(np.hypot(x - 41.5, y), 9.15, q) & (x < 36) | (np.hypot(x - 41.5, y) < .2); c[L & grass] = [.62, .66, .56]
c = c*(1 + .05*soft + .05*fine*(1 + grass))[..., None]; save('field_color', enc(np.clip(c, 0, 1)), 80); save('field_orm', half(half(orm(np.ones((h, w)), np.where(grass, .93, .82)))), 80)

# 4. Metal roof tiles: round-ended rows. One picture covers 1.6 m, four rows of eight.
n = 512; Y, X = np.mgrid[0:n, 0:n]/n; row = Y*4; f = row % 1; k = np.floor(row).astype(int); u = (X*8 + .5*(k % 2)) % 1 - .5; low = .30*(1 - np.sqrt(np.clip(1 - (2*u)**2, 0, 1))); up = cut(f - low, 0, .06); H = .5*np.sqrt(np.clip(1 - (2.02*u)**2, 0, 1)) + .9*(1 - f) - .9*(1 - up)*.4; g = (.80 + .10*np.cos(u*np.pi))*(.55 + .45*up)*(1 + .03*band(n, 3, 30, 31))
save('tile_color', enc(np.clip(g[..., None]*np.array([.98, 1., 1.02]), 0, 1))); save('tile_normal', normal(H, 3.2), 86); save('tile_orm', orm(.6 + .4*up, np.full((n, n), .42), .35), 80)

# 5. Behind the glass: 8 rooms in a row, two rows. Above: lounges with lit lamps, chairs, people as shapes; below: rooms with blinds, some dark.
w, h = 1024, 512; P = np.zeros((h, w, 3)); r = np.random.default_rng(9)
for j in range(2):
    for i in range(8):
        v, u = np.mgrid[0:256, 0:128]; v, u = v/256, u/128; lit = r.uniform(.35, 1.) if j else r.uniform(.12, .5); A = np.array([.11, .10, .085])*lit*(.7 + .5*v)[..., None]*np.ones((256, 128, 3)); A[v < .22] = np.array([.05, .042, .035])*lit; A[v > .86] = np.array([.16, .15, .13])*lit
        if j:
            for a in (.22, .5, .78): A[(np.abs(u - a) < .07) & (v > .885) & (v < .91)] = np.array([.95, .85, .62])*lit
            for a in r.uniform(.05, .95, 4): A[(np.abs(u - a) < .055) & (v > .16) & (v < .42)] = np.array([.03, .03, .035])*r.uniform(.5, 2.)
            for a in r.uniform(.05, .95, 2): A[(np.abs(u - a) < .04) & (v > .1) & (v < .56)] = np.array([.015, .017, .02])
        else:
            e = r.uniform(.15, .95); s = v > e; A[s] = (np.array([.40, .38, .33])*(.75 + .25*np.sin(v*np.pi*2*26)))[s] if np.ndim(A[s]) == 1 else (np.array([.40, .38, .33])[None, None]*(.75 + .25*np.sin(v*np.pi*2*26))[..., None])[s]
        P[j*256:j*256 + 256, i*128:i*128 + 128] = A
k = sum(np.roll(P, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1))/9; save('pane_color', enc(np.clip(k + np.array([.012, .018, .024]), 0, 1))); save('pane_orm', orm(np.ones((64, 64)), np.full((64, 64), .07), .4), 80)
