"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)


def near2(px, py, W, H, wx, wy):
    """Distance to the nearest and second nearest of the points on a wrapped sheet of wx by wy metres, and which one is nearest. Points are sorted into boxes 0.25 m wide."""
    g = .25; nx, ny = round(wx/g), round(wy/g); box = [[] for _ in range(nx*ny)]
    for i, (x, y) in enumerate(zip(px, py)): box[int(y/g) % ny*nx + int(x/g) % nx].append(i)
    m = max(len(b) for b in box); T = np.full((nx*ny, m), -1)
    for i, b in enumerate(box): T[i, :len(b)] = b
    y, x = np.mgrid[:H, :W]; x = (x + .5)*wx/W; y = (y + .5)*wy/H; bx, by = (x/g).astype(int), (y/g).astype(int); d1 = np.full((H, W), 9.); d2 = d1.copy(); who = np.zeros((H, W), int)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            t = T[((by + oy) % ny)*nx + (bx + ox) % nx]
            for k in range(m):
                j = t[..., k]; dx = np.abs(x - px[j]); dx = np.minimum(dx, wx - dx); dy = np.abs(y - py[j])*1.35; dy = np.minimum(dy, wy*1.35 - dy); d = np.where(j < 0, 9., np.hypot(dx, dy)); c = d < d1; d2 = np.where(c, d1, np.minimum(d2, d)); who = np.where(c, j, who); d1 = np.where(c, d, d1)
    return d1, d2, who


# Stone baskets, 8 x 4 m to a picture: broken grey and brown stones 10 to 20 cm, in wire cages 1 m high and 2 m long, wire in a net of 10 cm
W, H = 2048, 1024; r = np.random.default_rng(152); n = 2300; px, py = r.random(n)*8, r.random(n)*4; d1, d2, who = near2(px, py, W, H, 8., 4.); gap = d2 - d1; y, x = np.mgrid[:H, :W]; x = (x + .5)*8/W; y = (y + .5)*4/H
kind = r.random(n); base = np.where((kind < .45)[:, None], [.235, .205, .170], np.where((kind < .8)[:, None], [.185, .180, .172], [.300, .265, .220])); base = base*r.lognormal(0, .20, (n, 1)); round_ = np.clip(gap/.055, 0, 1); big = band(2048, 3, 24, 5)[:H, :W]; fine = band(2048, 60, 400, 6)[:H, :W]
tilt = (r.normal(size=n)[who]*(x - px[who]) + r.normal(size=n)[who]*(y - py[who])); tilt = np.where(np.abs(x - px[who]) > 1, 0, tilt)
col = base[who]*(1 + .10*big + .10*fine)[..., None]*(.16 + .84*round_**.7)[..., None]
c1 = np.abs((y + .5) % 1 - .5); c2 = np.abs((x + 1) % 2 - 1); cage = np.maximum(np.clip(1.6 - c1/.012, 0, 1), np.clip(1.6 - c2/.012, 0, 1)); net = np.maximum(np.clip(1.3 - np.abs((x + .05) % .1 - .05)/.0035, 0, 1), np.clip(1.3 - np.abs((y + .05) % .1 - .05)/.0035, 0, 1)); wire = np.maximum(cage, .55*net)
col = col*(1 - .55*np.clip(1 - c1/.06, 0, 1))[..., None]; col = col*(1 - .55*wire)[..., None] + .55*wire[..., None]*np.array([.24, .24, .235]); m = col.reshape(-1, 3).mean(0); col *= np.array([.232, .210, .182])/m
save('stone_color', enc(np.clip(col, 0, 1)), 86); save('stone_normal', normal(np.sqrt(round_)*1.6 + 5*tilt + .10*fine + .35*wire, 1.6), 84); save('stone_orm', orm(.35 + .65*round_, np.clip(.88 - .25*wire + .04*fine, 0, 1)), 78)

# Paving, 4.8 m to a picture: pale grey slabs 60 x 30 cm in bond
n = 1024; v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(7); row = np.floor(v*16).astype(int); a = (u*8 + (row % 2)*.5) % 8; c = np.floor(a).astype(int); fa, fb = a % 1, v*16 % 1; joint = np.clip(1.4 - np.minimum(np.minimum(fa, 1 - fa)*.6, np.minimum(fb, 1 - fb)*.3)/.0045, 0, 1); shade = r.normal(size=(16, 8))[row, c]; cloud, grain = band(n, 2, 14, 8), band(n, 80, 380, 9)
col = np.array([.425, .410, .388])*(1 + .055*shade + .05*cloud + .05*grain)[..., None]*(1 - .45*joint)[..., None]
save('pave_color', enc(np.clip(col, 0, 1)), 88); save('pave_normal', normal(-.6*joint + .05*grain + .03*shade, 1.), 86); save('pave_orm', orm(1 - .3*joint, np.clip(.74 + .05*cloud + .05*shade, 0, 1)), 82)

# White marble, 9.6 m to a picture: slabs 1.2 x 0.8 m with thin joints, soft grey veins
v, u = np.mgrid[:n, :n]/n; r = np.random.default_rng(8); row, c = np.floor(v*12).astype(int), np.floor(u*8).astype(int); fa, fb = u*8 % 1, v*12 % 1; joint = np.clip(1.4 - np.minimum(np.minimum(fa, 1 - fa)*1.2, np.minimum(fb, 1 - fb)*.8)/.008, 0, 1); shade = r.normal(size=(12, 8))[row, c]; slide = r.integers(0, n, (12, 8, 2))[row, c]
ii, jj = ((v*n).astype(int) + slide[..., 0]) % n, ((u*n).astype(int) + slide[..., 1]) % n; w1, w2 = band(n, 2, 10, 12)[ii, jj], band(n, 6, 60, 13)[ii, jj]; vein = np.exp(-(np.abs(w1 + .35*w2)/.07)**1.2); col = np.array([.76, .765, .76])*(1 + .02*shade + .02*w2 - .16*vein)[..., None]*(1 - .45*joint)[..., None]
save('marble_color', enc(np.clip(col, 0, 1)), 88); save('marble_normal', normal(-.5*joint, 1.), 84); save('marble_orm', orm(1 - .2*joint, np.clip(.34 + .05*w1 + .2*joint, 0, 1)), 82)

# Glass: 8 x 4 cells. A pane sends back MIRROR of the sky and shows a little of the dark D behind. c*m + .04*(1 - m) = MIRROR, c*(1 - m) = D
W, H = 128, 128; col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = (np.mgrid[:H, :W] + .5)/H; MIRROR = np.array([.12, .25, .36])
for k in range(32):
    r = np.random.default_rng(900 + k); D = np.array([.018, .045, .065])*r.uniform(.8, 1.5)*(1 + .5*np.exp(-((v - r.random())/.08)**2))[..., None]*np.ones((H, W, 1)); M = MIRROR*r.uniform(.9, 1.08); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); c = M + D - .04*(1 - m[..., None]); j, i = k//8, k % 8; col[j*H:j*H + H, i*W:i*W + W] = c; mr[j*H:j*H + H, i*W:i*W + W] = np.stack([np.ones_like(u), np.full_like(u, .06 + .04*r.random()), m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# The flag, 2 : 1, as the law gives it: blue, red, green; crescent (outer circle 1/3 of the band width..., see README) and star with eight points, white
W, H = 2048, 1024; v, u = np.mgrid[:H, :W]; X, Y = (u + .5)/H, (v + .5)/H; soft = lambda d: np.clip(.5 - d*H/1.6, 0, 1); BLUE, RED, GREEN, WHITE = [np.array(c) for c in ((.000, .330, .690), (.700, .012, .025), (.080, .420, .050), (.86, .86, .85))]
col = np.where((Y > 2/3)[..., None], BLUE, np.where((Y > 1/3)[..., None], RED, GREEN)); a = np.hypot(X - .980, Y - .5) - .150; b = np.hypot(X - 1.012, Y - .5) - .125; moon = np.minimum(soft(a), 1 - soft(b))
dx, dy = X - 1.0667, Y - .5; t = np.arctan2(dy, dx); q = np.abs((t + np.pi/8) % (np.pi/4) - np.pi/8); rad = np.hypot(dx, dy); R0, R1 = 1/12, 1/24; A, B = np.array([R0, 0]), R1*np.array([np.cos(np.pi/8), np.sin(np.pi/8)]); nn = np.array([(B - A)[1], -(B - A)[0]]); nn = nn/np.hypot(*nn); nn = nn if nn@A > 0 else -nn; star = soft((rad*np.cos(q) - A[0])*nn[0] + rad*np.sin(q)*nn[1])
k = np.maximum(moon, star)[..., None]; col = col*(1 - k) + WHITE*k; r = band(2048, 2, 12, 21)[:H, :W]; f = band(2048, 60, 500, 22)[:H, :W]; seam = np.clip(1.3 - np.abs((X*40 + .75) % 1.5 - .75)/.03, 0, 1); col = col*(1 + .03*r + .03*f - .10*seam)[..., None]
save('flag_color', enc(np.clip(col, 0, 1)), 90); pictures.save(os.path.join(here, 'textures'), 'flag_normal', normal(band(1024, 3, 40, 23)[:512]*.5 + .1*band(1024, 90, 400, 24)[:512], .8), 84); save('flag_orm', orm(np.ones((256, 512)), np.full((256, 512), .78)), 80)
# The flag of Turkey, 3 : 2, by the numbers of its law of 1983 (parts of the height: moon .5 and .4 across, .0625 apart, star .25 across, 1/3 from the edge of the inner circle), and plain white cloth
W, H = 1024, 512; v, u = np.mgrid[:H, :W]; X, Y = (u + .5)/W*1.5, (v + .5)/H; c = .5; moon = np.minimum(soft(np.hypot(X - c, Y - .5) - .25), 1 - soft(np.hypot(X - c - .0625, Y - .5) - .20)); o = c + .0625 - .20 + 1/3 + .125
t = np.arctan2(Y - .5, o - X); q = np.abs((t + np.pi/5) % (2*np.pi/5) - np.pi/5); rad = np.hypot(X - o, Y - .5); R0 = .125; R1 = R0*.381966; A, B = np.array([R0, 0]), R1*np.array([np.cos(np.pi/5), np.sin(np.pi/5)]); nn = np.array([(B - A)[1], -(B - A)[0]]); nn = nn/np.hypot(*nn); nn = nn if nn@A > 0 else -nn; star = soft((rad*np.cos(q) - A[0])*nn[0] + rad*np.sin(q)*nn[1])
k = np.maximum(moon, star)[..., None]; col = np.array([.770, .006, .018])*(1 - k) + WHITE*k; f = 1 + .03*band(1024, 2, 12, 31)[:H, :W, None]
save('turkey_color', enc(np.clip(col*f, 0, 1)), 88); save('white_color', enc(np.clip(np.array([.62, .62, .60])*f[:256, :512], 0, 1)), 85); [save(k + '_orm', orm(np.ones((64, 128)), np.full((64, 128), .78)), 80) for k in ('turkey', 'white')]
