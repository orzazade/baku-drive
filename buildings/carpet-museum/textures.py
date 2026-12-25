"""Makes textures/: everything is computed, no outside source. The star of the carpet is our own drawing.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# --- one field of the carpet, 3.7 x 3.7 m ------------------------------------------------------------------------------------------------------------------
# Distances in field widths from the middle, x to the right, y up. Drawn four times too fine and then averaged, so that slanted lines are smooth.
n, k = 1536, 2; q = (np.arange(n*k) + .5)/(n*k) - .5; X, Y = np.meshgrid(q, q); ax, ay = abs(X), abs(Y)
SILVER, BRONZE = np.array([.575, .59, .605]), np.array([.37, .205, .074])


def star(r, waist=.585):
    """Below zero inside a star of eight rays: a square and a square on its tip, laid over each other. r: middle to the tip of an upright ray."""
    a = np.maximum(ax, ay) - r*.735; b = (ax + ay)/np.sqrt(2) - r/np.sqrt(2)*(waist/.585); return np.minimum(a, b)


line = lambda d, w: abs(d) < w*.72
def turned(x0, y0, a): c, s = np.cos(a), np.sin(a); return (X - x0)*c + (Y - y0)*s, -(X - x0)*s + (Y - y0)*c


ink = np.zeros_like(X, bool)          # True: bronze
outer = star(.405); ink |= (outer < 0)
ink &= ~((outer < -.009) & (outer > -.0335))          # pale border ...
ang = ((ax - ay)*31 + .26) % 1; ink |= (outer < -.0135) & (outer > -.029) & (ang < .52)          # ... with a row of slanted dashes
field = outer < -.0335; pale = np.zeros_like(ink)
# middle: an eight-cornered knot with four hooks round a small square
oct_ = np.maximum(np.maximum(ax, ay*.86), (ax + ay*.86)/1.38); pale |= line(oct_ - .068, .0085); m = np.maximum(ax, ay); pale |= line(m - .0165, .006) | ((ax + ay) < .009)
for a in range(4): u, v = turned(0, 0, np.pi/4 + a*np.pi/2); pale |= (u > .026) & (u < .050) & (abs(v) < .0045 + .30*(u - .026)) & ~((u > .036) & (abs(v) < .003)); u, v = turned(0, 0, a*np.pi/2); pale |= (u > .030) & (u < .055) & (abs(v) < .003)
# up and down: a slim lozenge on a stem between two rails, above it horns of a ram
for s in (1, -1):
    y = Y*s; pale |= (ax < .0125) & (y > .092) & (y < .172) & ~((ax < .0045) & ((y*62 % 1) < .45)); pale |= (y >= .172) & (y < .194) & (ax < (.194 - y)*.62)
    pale |= line(ax - .030, .0060) & (y > .086) & (y < .186); pale |= line(ax - .030 - (y - .186)*.9, .0085) & (y >= .186) & (y < .216); pale |= line(y - .216, .0062) & (ax > .057) & (ax < .082)
    for w, h in ((.018, .226), (.040, .246)): pale |= line(y - h - .55*ax, .0062) & (ax < w); pale |= line(ax - w, .0060) & (y < h + .55*w + .003) & (y > h + .55*w - .018)
    pale |= (ax + abs(y - .300)*.8) < .0125
# left and right: a comb of chevrons that ends in two triangles
    x = X*s
    for i in range(5): c = .128 + .0165*i; pale |= line(x - c + ay*.62, .0068) & (ay < .032 + .0095*i) & (x > .08)
    pale |= (x > .072) & (x < .128) & (ay < .0035)
    t = (x - .247); pale |= (np.maximum(abs(t), ay) < .030) & (np.maximum(abs(t), ay) > .0235); pale |= (np.maximum(abs(t), ay) < .019) & (ay > abs(t)*.96 + .0015)
    pale |= line(x - .300 + ay*1.0, .0068) & (ay < .030)
# in the four corners a small star of eight petals and a hook like an S
for sx in (1, -1):
    for sy in (1, -1):
        u, v = X*sx - .178, Y*sy - .178; r, p = np.hypot(u, v), np.arctan2(v, u); pale |= (r < .0145 + .0205*(abs(np.cos(4*p))**5)) & ~((np.maximum(abs(u), abs(v)) < .0105) & (np.maximum(abs(u), abs(v)) > .0055)) & (r > .0)
        u, v = X*sx - .098, Y*sy - .100; e = (abs(np.hypot(u + .010, v - .006) - .0105) < .0036) & (v > .0045); f = (abs(np.hypot(u - .0105, v + .004) - .0100) < .0036) & (v < -.0035); pale |= e | f | ((abs(u - .0002) < .0040) & (abs(v) < .009))
ink &= ~(pale & field)
edge = np.maximum(ax, ay); ink |= line(edge - .4615, .0098)          # the frame; two fields side by side make the double line
cut = np.minimum(np.minimum(abs(ax - 1/6), abs(ay - 1/6)), .5 - edge)*3.706          # the joints of the plates, in metres
fine = lambda a: a.reshape(n, k, n, k).mean((1, 3))
I, J = fine(ink.astype(float)), fine((cut < .0042).astype(float)); I = np.clip(I, 0, 1)
px, py = (np.floor((np.arange(n) + .5)/n*3 % 3)).astype(int), np.arange(n); one = np.random.default_rng(8).normal(size=(3, 3))[px[:, None], px[None]]
brush, cloud, drip = band(n, 120, 500, 3, 1., 6.), band(n, 2, 7, 4), band(n, 5, 60, 5, 1., .12)
c = SILVER*(1 - I[..., None]) + BRONZE*I[..., None]; c = c*(1 + .022*one + .012*brush + .020*cloud - .030*np.clip(drip, 0, 2))[..., None]*(1 - .72*J)[..., None]
save('carpet_color', enc(np.clip(c, 0, 1)), 91)
h = .55*I - 2.2*J + .010*brush; save('carpet_normal', normal(h, 1.), 90)
save('carpet_orm', np.stack([1 - .5*J, np.clip(.36 + .10*I + .02*one + .015*brush + .03*np.clip(drip, 0, 2), 0, 1), np.clip(.80 - .14*I - .5*J, 0, 1)], 2), 88)

# --- panes: 8 x 4 cells, 24 rooms and, in the top row, 8 closed strips -----------------------------------------------------------------------------------------
# A pane sends back MIRROR of the sky and shows a little of the room D behind the tinted glass. c*m + .04*(1 - m) = MIRROR, c*(1 - m) = D.
W, H = 128, 256; MIRROR = np.array([.40, .46, .48]); col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H
for i in range(32):
    r = np.random.default_rng(700 + i); D0 = np.array([.010, .016, .017])*r.uniform(.8, 1.3); M = MIRROR*r.uniform(.94, 1.0); D = np.repeat(np.repeat((D0*1.)[None, None], H, 0), W, 1)
    if i < 20: D = D*(1 + 1.6*np.exp(-((v - r.uniform(.70, .9))/.035)**2) + .8*np.exp(-((u - r.uniform(.2, .8))/.06)**2)*(v < .6))[..., None]          # a lit ceiling edge, a post or a show case
    rough = np.full((H, W), .035 + .015*r.random()); m = 1 - D.mean(2)/(M.mean() + D.mean(2)); a, b = i//8, i % 8; col[a*H:a*H + H, b*W:b*W + W] = M + D - .04*(1 - m[..., None]); mr[a*H:a*H + H, b*W:b*W + W] = np.stack([np.ones_like(u), rough, m], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 90); save('pane_orm', mr, 90)

# --- plain plates, for gold, grey and pale parts: 2.4 m, only dust and brush marks ----------------------------------------------------------------------------
n = 1024; a, b, d = band(n, 2, 9, 41), band(n, 60, 400, 42, 1., 5.), band(n, 4, 40, 43, 1., .15)
save('plate_color', enc(np.clip(.90 + .022*a + .010*b - .030*np.clip(d, 0, 2), 0, 1)), 90); save('plate_orm', np.stack([np.ones((n, n)), np.clip(.40 + .03*a + .02*b + .04*np.clip(d, 0, 2), 0, 1), np.full((n, n), 1.)], 2), 85)
# --- stone for steps and base walls --------------------------------------------------------------------------------------------------------------------------
a, b, c = band(n, 2, 8, 51), band(n, 20, 90, 52), band(n, 120, 480, 53); save('stone_color', enc(np.clip(.86 + .035*a + .03*b + .04*c, 0, 1)), 88); save('stone_normal', normal(.10*b + .10*c, .6), 86); save('stone_orm', orm(np.ones((n, n)), np.clip(.78 + .04*b, 0, 1)), 82)
