"""Makes the pictures in textures/: concrete, paving, seats, field, and what one sees behind the glass doors. From numbers, no photograph.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=86: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)

# 1. Cast concrete: boards of 2 by 1 m with fine joints, small round marks of the ties, clouds, pores. One picture covers 4 m.
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n*4.; jx, jy = np.minimum(X % 2, 2 - X % 2), np.minimum(Y % 1, 1 - Y % 1); joint = np.maximum(1 - cut(jx, .004, .011), 1 - cut(jy, .004, .011)); ties = 1 - cut(np.hypot((X + .5) % 1 - .5, (Y + .5) % 1 - .5 - 0*X), .018, .026); r = np.random.default_rng(4); board = r.normal(1, .035, (4, 2))[(Y//1).astype(int) % 4, (X//2).astype(int) % 2]
cloud, run, pore = band(n, 2, 9, 1), band(n, 8, 40, 2, 1., .12), band(n, 200, 430, 3); pits = cut(band(n, 60, 200, 7), 2.6, 3.4); g = board*(1 + .025*cloud + .04*run + .025*pore)*(1 - .45*joint)*(1 - .35*ties)*(1 - .3*pits); g = g/g.mean()*.82
save('concrete_color', enc(np.clip(g[..., None]*np.array([1., .985, .955]), 0, 1))); save('concrete_normal', normal(-3.2*joint - 2*ties - 1.2*pits + .10*pore, .10), 82); save('concrete_orm', half(orm(1 - .4*joint, np.clip(.78 + .04*cloud, .5, .95))), 80)

# 2. Terrace and ramps: grey brown asphalt with wear. The rows of light tiles near the wall take the same grain. One picture covers 3 m.
n = 1024; grain, worn = band(n, 180, 420, 11), band(n, 2, 10, 12); g = 1 + .13*grain + .06*worn + .04*band(n, 20, 70, 13); g = g/g.mean()*.30; save('pave_color', enc(np.clip(g[..., None]*np.array([1., .965, .915]), 0, 1))); save('pave_normal', normal(.5*grain, .10), 80); save('pave_orm', half(orm(np.ones((n, n)), np.clip(.84 + .04*worn, .6, .95))), 80)

# 3. Seats: 16 rows of 22 seats beside an aisle of steps. One picture covers a block of the stand (6 degrees) by 13 m. Nearly grey: the colour lies in the model.
n = 1024; Y, X = np.mgrid[0:n, 0:n]/n; row = Y*16; f = row % 1; k = np.floor(row).astype(int); aisle = X < .10; sx = (X - .10)/.90*22; i = np.floor(sx).astype(int); u = sx - i; r = np.random.default_rng(6); shade = r.normal(1, .05, (16, 23))*np.where(r.random((16, 23)) < .10, .72, 1.)
back = (np.abs(u - .5) < .42)*(f > .42)*(f < .93); seat = (np.abs(u - .5) < .40)*(f > .12)*(f <= .42); tread = .34 + .05*band(n, 30, 90, 8); c = np.where(back[..., None], np.stack([1., 1, 1])*shade[k, np.clip(i, 0, 22)][..., None], np.where(seat[..., None], .66*shade[k, np.clip(i, 0, 22)][..., None]*np.ones(3), .16*np.ones(3))); st = (row*2) % 1; step = np.where(st < .12, .16, .62*np.where(st > .88, 1.25, 1.)); c = np.where(aisle[..., None], step[..., None]*np.array([.92, .80, .76]), c)
c = c*(1 + .02*band(n, 100, 300, 9))[..., None]; save('seats_color', enc(np.clip(c*.94, 0, 1)), 88); h = np.where(aisle, .5*(st > .5), 1.*back + .5*seat*(f*2)); save('seats_normal', normal(np.asarray(h, float)*.9, .55), 82); save('seats_orm', half(orm(np.where(aisle, .85, np.where(back, 1., np.where(seat, .8, .35))), np.where(aisle, .8, .42))), 80)

# 4. Field: grass with mown stripes and white lines (105 by 68 m), the red track with eight lanes, grey ground round it. One picture covers 150 by 200 m, the long side along y.
w, h = 1536, 2048; Y, X = np.mgrid[0:h, 0:w]; x, y = (X + .5)/w*150 - 75, (Y + .5)/h*200 - 100; r1 = np.random.default_rng(3); big = np.kron(r1.normal(size=(64, 48)), np.ones((32, 32)))
c = np.ones((h, w, 3))*np.array([.33, .325, .31]); d = np.hypot(x, np.clip(np.abs(y) - 42.2, 0, None)); lane = (d - 36.5)/1.22; track = (lane > 0) & (lane < 8); c[track] = [.36, .115, .095]; line = (np.abs(lane - np.round(lane)) < .055) & (lane > -.06) & (lane < 8.06); c[line] = [.62, .52, .50]; bend = (d < 36.5) & (np.abs(y) > 55.5); c[bend] = [.36, .125, .105]
grass = (np.abs(x) < 37.5) & (np.abs(y) < 55.5); stripe = np.where(np.floor((y + 52.5)/5.25) % 2 == 0, 1.13, .88); g = np.array([.085, .19, .040])*(stripe*(1 + .10*r1.normal(size=(h, w))))[..., None]; c = np.where(grass[..., None], g, c); q = .09; ax, ay = np.abs(x), np.abs(y); L = np.zeros((h, w), bool); near = lambda v, t: np.abs(v - t) < q
L |= near(ax, 34) & (ay < 52.5 + q) | near(ay, 52.5) & (ax < 34 + q) | (np.abs(y) < q) & (ax < 34) | near(np.hypot(x, y), 9.15) | (np.hypot(x, y) < .2) | near(ax, 20.16) & (ay > 36) & (ay < 52.5) | near(ay, 36) & (ax < 20.16) | near(ax, 9.16) & (ay > 47) & (ay < 52.5) | near(ay, 47) & (ax < 9.16) | near(np.hypot(x, ay - 41.5), 9.15) & (ay < 36); c[L & grass] = [.66, .70, .62]
save('field_color', enc(np.clip(c, 0, 1)), 90); save('field_orm', half(orm(np.ones((h, w)), np.where(grass, .92, .8))), 80)

# 5. Behind the doors: the ring hall, a light ceiling with rows of lamps, columns, stairs, people as dark shapes. Lower half the ground floor, upper half the floor above. 28 m wide.
w, h = 2048, 512; r = np.random.default_rng(9); P = np.zeros((h, w, 3)); xs = np.arange(w)/w*28
for s in (0, 1):
    y0 = s*h//2; z = np.arange(h//2)/(h//2)*4.1; A = np.zeros((h//2, w, 3)); lit = .8 + .35*np.sin(xs*2*np.pi/28*2 + s)*.5; A[:] = np.array([.105, .10, .092])*lit[None, :, None]; fl = z < .55; A[fl] = np.array([.16, .15, .135])*(lit*1.0)[None, :, None]; ce = z > 3.2; A[ce] = np.array([.075, .072, .068])*lit[None, :, None]
    for x0 in np.arange(1.2, 28, 2.33): m = np.abs(xs - x0) < .55; A[np.ix_((z > 3.42) & (z < 3.52), m)] = [.95, .90, .78]
    for x0 in np.arange(2.5, 28, 4.67): m = np.abs(xs - x0) < .36; A[np.ix_(z > .5, m)] = np.array([.20, .19, .175])*r.uniform(.8, 1.15)
    for x0 in r.uniform(0, 28, 12): m = np.abs(xs - x0) < r.uniform(.5, 1.5); A[np.ix_((z > .5) & (z < r.uniform(1.0, 2.6)), m)] = np.array([.05, .05, .055])*r.uniform(.6, 2.2)
    for x0 in r.uniform(0, 28, 9): m = np.abs(xs - x0) < .19; A[np.ix_((z > .45) & (z < 2.15), m)] = [.018, .02, .025]
    P[y0:y0 + h//2] = A
P = P*(1 + .06*r.normal(size=(h, w, 1))); k = np.ones((3, 3))/9; P = sum(np.roll(P, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1))/9; save('hall_color', enc(np.clip(P + np.array([.012, .02, .026]), 0, 1)), 88); save('hall_orm', orm(np.ones((h//4, w//4)), np.full((h//4, w//4), .07), .45), 80)
