"""Makes textures/: all of it is computed, no photograph goes in.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
from pictures import band, enc, normal, orm, save
out = os.path.join(here, 'textures')

# Slabs of pale dense limestone: faint beds, fine grain, a few closed veins. 2.2 m.
n = 1024; bed, cloud, grain = band(n, 2, 22, 1, .35, 1.), band(n, 2, 9, 2), band(n, 120, 420, 3); vein = np.clip(1 - np.abs(band(n, 2, 8, 4, 1., 1.6))/.035, 0, 1)*np.clip(band(n, 2, 6, 5), 0, 1); dot = np.clip((band(n, 70, 200, 6) - 2.6)/.7, 0, 1)
a = .86 + .011*bed + .012*cloud + .010*grain - .035*vein - .07*dot; w = .006*band(n, 2, 9, 7)
save(out, 'slab_color', enc(np.clip(np.stack([a*(1 + w), a, a*(1 - 1.5*w)], 2), 0, 1))); save(out, 'slab_normal', normal(.25*grain + .3*bed - 1.6*dot, .03), 84); save(out, 'slab_orm', orm(1 - .4*dot, np.clip(.62 + .03*cloud + .03*grain + .1*dot, 0, 1)), 76)

# Fired clay strips in running bond: sixteen rows to a picture, every strip its own shade.
n, rows, per = 1024, 16, 5; rng = np.random.default_rng(72); y, x = np.mgrid[0:n, 0:n].astype(float); r = (y/n*rows).astype(int); f = y/n*rows - r; s = x/n*per + (r % 2)*.5 + rng.uniform(-.12, .12, rows)[r]; k = np.floor(s).astype(int) % per; g = s - np.floor(s)
e = np.minimum(np.minimum(f, 1 - f)*n/rows, np.minimum(g, 1 - g)*n/per); gap = np.clip(1 - (e - 1.5)/3.0, 0, 1); tone = rng.normal(0, 1, (rows, per))[r, k]; fire, sand = band(n, 4, 26, 11, .6, 1.4), band(n, 120, 420, 12); high = rng.normal(0, 1, (rows, per))[r, k]
a = .84*(1 + .075*tone + .035*fire + .03*sand)*(1 - .62*gap)
save(out, 'clay_color', enc(np.clip(np.repeat(a[..., None], 3, 2), 0, 1))); save(out, 'clay_normal', normal(-3.2*gap + .5*high + .22*sand + .5*np.sin(np.pi*f), .14), 86); save(out, 'clay_orm', orm(1 - .55*gap, np.clip(.72 + .04*sand + .15*gap, 0, 1)), 78)

# The foyer behind the great glass wall, seen from the square: pale floor, wooden ceiling with strips of light, ribbed columns, a stair, plants.
# What a pane sends back is part sky and part room; colour and metal are solved so that both come out right (as in government-house).
W, H = 2048, 512; v, u = np.mgrid[0:H, 0:W].astype(float); v = (v + .5)/H; u = (u + .5)/W; rng = np.random.default_rng(5)          # v from the floor to the head of the glass, u over 54 m
room = np.stack([np.full((H, W), c) for c in (.030, .027, .023)], 2)*(1 + .35*np.exp(-((v - .1)/.2)**2))[..., None]
floor = np.clip((.16 - v)/.02, 0, 1); room += (floor*(.030 + .035*(v/.16)))[..., None]*np.array([1, .93, .80])
ceil_ = np.clip((v - .66)/.02, 0, 1); room = room*(1 - ceil_[..., None]*.4) + (ceil_*.018)[..., None]*np.array([1, .62, .38])
for i in range(13):          # strips of light run to the back, so they fan out from the middle
    x0 = .04 + .92*i/12; line = x0 + (v - .66)*(x0 - .5)*.55; room += (ceil_*np.exp(-((u - line)/.0040)**2)*(.035 + .02*rng.random()))[..., None]*np.array([1, .90, .72])
for i in range(46): c, h = rng.uniform(.02, .98), rng.uniform(.70, .97); room += (np.exp(-(((u - c)/.0052)**2 + ((v - h)/.0085)**2))*rng.uniform(.05, .14))[..., None]*np.array([1, .93, .80])
for i in range(9):           # columns clad in dark ribs
    c = .07 + .86*i/8 + rng.uniform(-.008, .008); on = np.abs(u - c) < .0095; shade = 1 - ((u - c)/.0095)**2; room[on] = (np.array([.055, .030, .018])*(.45 + .8*np.clip(shade, 0, 1))[..., None]*(.75 + .35*(np.sin(v*260) > 0))[..., None])[on]
for x0, d in ((.30, 1), (.70, -1)):          # two curved stairs with glass rails
    t = np.clip((v - .10)/.52, 0, 1); mid = x0 + d*(.075*t + .02*np.sin(t*np.pi)); on = (np.abs(u - mid) < .017) & (v > .10) & (v < .62); room[on] = (np.array([.055, .085, .075])*(.7 + .5*(np.sin(v*300) > .2))[..., None])[on]
for i in range(18): c = rng.uniform(.03, .97); room -= (np.exp(-(((u - c)/.006)**2 + ((v - .20)/.05)**2))*.02)[..., None]*np.array([1, .5, 1])        # plants
wall = np.clip(1 - np.abs(v - .41)/.25, 0, 1); room += (wall*(.012 + .012*band(1024, 2, 8, 21)[:H, :].repeat(2, 1)))[..., None]*np.array([1, .86, .66])
R = np.clip(room, .004, 1); S = np.array([.150, .172, .182])*(1 + .05*band(1024, 1, 5, 22)[:H, :].repeat(2, 1))[..., None]*(1 - .22*np.clip((.10 - np.abs((u*2 % 1) - .5))/.1, 0, 1)*0)[..., None]
C = R + S; save(out, 'hall_color', enc(np.clip(C, 0, 1)), 90); save(out, 'hall_orm', np.stack([np.ones((H, W)), np.full((H, W), .055), np.clip((S/C).mean(2), 0, 1)], 2), 88)

# The windows behind the slats at the back: dark, as by day.
import darkpanes; darkpanes.make(out, 91)
