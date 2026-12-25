"""Makes textures/: everything is computed, no outside source. The little landscapes are our own, not those of the real panels.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
from math import pi, tau
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
r = np.random.default_rng(1893); soft = lambda x, w: np.clip(x/w, 0, 1)**2*(3 - 2*np.clip(x/w, 0, 1)); A3 = lambda *c: np.array(c, float)
def even(name, n, rough, metal=0.): save(name + '_orm', orm(np.ones((n, n)), rough if isinstance(rough, np.ndarray) else np.full((n, n), rough), metal), 80)


# Painted marble, 2.4 m: white with thin brown veins that run aslant and part
n = 1024; v, u = (np.mgrid[:n, :n] + .5)/n; w1, w2, w3 = band(n, 1, 5, 1), band(n, 4, 18, 2), band(n, 2, 9, 3); A = np.ones((n, n, 3))*A3(.80, .79, .74)*(1 + .035*w3 + .02*w1)[..., None]
for i, (a, b, warp, wide, strong) in enumerate(((3, 2, .09, .020, .85), (2, 2, .13, .016, .75), (5, 3, .08, .018, .62), (3, 5, .07, .014, .50), (-1, 4, .10, .014, .45))):
    f = a*u + b*v + warp*band(n, 1, 6, 10 + i) + .022*band(n, 6, 30, 20 + i); e = np.abs((f + .5) % 1 - .5)/np.hypot(a, b); on = np.clip(band(n, 1, 7, 30 + i)*.8 + .35, 0, 1)*strong; vein = np.exp(-(e/(wide*.18))**2)*on + .28*np.exp(-(e/(wide*1.2))**2)*on; A = A*(1 - vein[..., None]*(1 - A3(.34, .27, .17)))
save('marble_color', enc(np.clip(A, .02, 1))); even('marble', 256, .34)
# Slabs of the terrace, 4 m: long, narrow, beige to brown, 16 courses
rows = 16; q = r.uniform(0, 1, rows); lum = np.zeros((n, n, 3)); d = np.full((n, n), 9.); y = v*rows; k = y.astype(int); dy = np.minimum(y % 1, 1 - y % 1)/rows
for i in range(rows):
    c = np.r_[0, np.cumsum(r.uniform(.7, 1.5, 9))]; c = c/c[-1]; x = (u + q[i]) % 1; j = np.clip(np.searchsorted(c, x, 'right') - 1, 0, 8); t = A3(.455, .365, .270)*r.normal(1, .10, (9, 1))*r.normal(1, .03, (9, 3)); on = k == i; lum[on] = t[j[on]]; d[on] = np.minimum(x - c[j], c[j + 1] - x)[on]
d = np.minimum(d, dy); A = lum*(1 + .05*band(n, 60, 400, 40) + .06*band(n, 3, 20, 41))[..., None]*(1 - .55*np.exp(-(d/.0022)**2))[..., None]; save('paving_color', enc(np.clip(A, .02, 1)), 84); even('paving', 256, .82)


# --- sixteen small landscapes, 4 by 4, each 512 x 256
W, H = 512, 256; atlas = np.zeros((4*H, 4*W, 3)); vv, uu = (np.mgrid[:H, :W] + .5)/H          # u from 0 to 2
def wob(seed, lo=1, hi=8): return band(512, lo, hi, seed)[:H]
def line(seed, amp, lo=1, hi=8): return amp*band(512, lo, hi, seed)[7][None]
for i in range(16):
    s = 100 + 20*i; blue = i % 3 != 1; lo, hi = (A3(.60, .68, .66), A3(.10, .36, .62)) if blue else (A3(.62, .60, .46), A3(.36, .50, .50)); hz = .40 + .10*r.random(); P = lo + (hi - lo)*np.clip((vv - hz)/(1 - hz), 0, 1)[..., None]**.8
    P = P + (A3(.72, .72, .68) - P)*(soft(wob(s) - .4, 1.2)*.75*(vv > hz))[..., None]
    far = hz + .07 + line(s + 1, .035); P = np.where((vv < far)[..., None], A3(.20, .32, .36)*(1 + .1*wob(s + 2, 5, 40))[..., None], P); near = hz + line(s + 3, .022, 2, 14); ground = A3(.17, .22, .07) if i % 5 not in (2, 3) else A3(.16, .34, .38)
    P = np.where((vv < near)[..., None], ground*(1.25 - .7*(near - vv)/hz + .16*wob(s + 4, 6, 60) + .12*wob(s + 5, 2, 9))[..., None], P)
    box = lambda x0, x1, y0, y1, c, P: np.where(((uu > x0) & (uu < x1) & (vv > y0) & (vv < y1))[..., None], A3(*c)*(1 + .06*wob(s + 6, 5, 60))[..., None], P)
    cone = lambda x, w, y0, y1, c, P: np.where(((vv > y0) & (vv < y1) & (np.abs(uu - x) < w*(y1 - vv)/(y1 - y0)))[..., None], A3(*c), P)
    x = .75 + .5*r.random(); y = hz - .06; kind = i % 5
    if kind == 0:                                                   # a small castle on a hill
        P = box(x - .26, x + .24, y, y + .20, (.55, .48, .32), P); P = cone(x - .30, .10, y + .30, y + .44, (.24, .10, .07), box(x - .37, x - .23, y, y + .30, (.62, .55, .38), P)); P = cone(x + .24, .12, y + .36, y + .54, (.22, .10, .08), box(x + .15, x + .33, y, y + .36, (.52, .44, .30), P))
        for k in range(5): P = box(x - .16 + .07*k, x - .13 + .07*k, y + .08, y + .14, (.06, .06, .06), P)
    elif kind == 1:                                                 # a white house with pillars
        P = box(x - .50, x + .50, y - .03, y, (.40, .36, .27), P); P = box(x - .45, x + .45, y, y + .19, (.60, .52, .34), P); P = box(x - .47, x + .47, y + .19, y + .215, (.68, .61, .43), P); P = cone(x, .47, y + .215, y + .30, (.33, .13, .08), P)
        for k in range(11): P = box(x - .41 + .08*k, x - .375 + .08*k, y + .02, y + .16, (.16, .15, .12), P)
    elif kind == 2:                                                 # a boat with white sails
        P = np.where(((np.abs(uu - x) < .20 - .5*(hz - .02 - vv)) & (vv > hz - .10) & (vv < hz - .02))[..., None], A3(.12, .05, .03), P); P = cone(x + .05, .16, hz, hz + .36, (.74, .72, .62), P); P = cone(x - .11, .08, hz, hz + .25, (.66, .62, .50), P); P = box(x - .006, x + .006, hz - .03, hz + .40, (.10, .06, .04), P)
    elif kind == 3:                                                 # a stone bridge over a stream
        a = (uu - x + .6)/.24; arch = np.hypot((a % 1 - .5)*.24, np.maximum(vv - y, 0)) < .085; on = (np.abs(uu - x) < .60) & (vv > y - .02) & (vv < y + .135 + .02*np.cos((uu - x)*2.6)); P = np.where((vv < y + .02)[..., None] & (np.abs(uu - x) < .75)[..., None], A3(.20, .36, .38)*(1 + .12*wob(s + 7, 6, 60))[..., None], P); P = np.where((on & ~arch)[..., None], A3(.46, .40, .28)*(1 + .10*wob(s + 8, 8, 60))[..., None], P)
    else:                                                           # a village with red roofs
        for k in range(6): a = .35 + .24*k + .05*r.random(); h = .08 + .05*r.random(); q = y - .03 + .05*r.random(); P = box(a - .08, a + .02, q, q + h, (.60, .53, .38), box(a + .02, a + .08, q, q + h, (.34, .30, .24), P)); P = cone(a - .01, .11, q + h, q + h + .085, (.30, .10, .055), P); P = box(a - .055, a - .035, q + .35*h, q + .65*h, (.08, .07, .06), box(a - .02, a, q + .35*h, q + .65*h, (.08, .07, .06), P))
    for k in range(r.integers(4, 8)):                                # trees, dark in front of light
        a, h = r.uniform(0, 2), r.uniform(.16, .42); a = a if abs(a - x) > .35 else a + .6*np.sign(a - x); b = r.uniform(.02, .20); w = h*r.uniform(.30, .5); e = np.hypot((uu - a)/w, (vv - b - h*.62)/(h*.42)) + .22*wob(s + 9 + k % 3, 6, 40); g = A3(.06, .11, .035)*r.uniform(.7, 1.9)*A3(r.uniform(.8, 2.), 1, 1); P = np.where(((np.abs(uu - a) < .008) & (vv > b - .04) & (vv < b + h*.5))[..., None], A3(.07, .05, .03), P); P = np.where((e < .9)[..., None], g*(1.5 - .8*np.clip(e, 0, 1) + .35*(vv - b)/h)[..., None], P)
    P = P*(1 + .05*wob(s + 11, 20, 120))[..., None]; g = P.mean(2, keepdims=True); P = g + (P - g)*.86; atlas[(i//4)*H:(i//4 + 1)*H, (i % 4)*W:(i % 4 + 1)*W] = P
save('landscape_color', enc(np.clip(atlas, .01, .9)), 86); even('landscape', 256, .30)

# --- what the glass shows by day. Upper half: the fanlight of a whole bay (sky with clouds, tree tops, something pale of the carousel behind it); lower half: four side panes with trees
A = np.zeros((n, n, 3)); h = n//2; v, u = (np.mgrid[:h, :n] + .5)/h; c = band(n, 1, 7, 60)[:h]; c2 = band(n, 5, 40, 61)[:h]; P = A3(.090, .098, .096) + A3(.215, .220, .200)*(soft(c + .5 + .3*c2, 1.7)*(.25 + .55*v))[..., None]
top = np.full((1, n), .10); X = u[:1]
for k in range(26): a, w, t = r.uniform(0, 2), r.uniform(.05, .13), r.uniform(.12, .42); top = np.maximum(top, t*np.sqrt(np.clip(1 - ((X - a)/w)**2, 0, 1))**(1. if k % 3 else 2.2))
top = top + .018*c2 + .012*band(n, 40, 200, 69)[:h]; P = np.where((v < top)[..., None], A3(.012, .018, .013)*(1 + .25*c2)[..., None], P)
for a in np.arange(.12, 2, .33): P = P + A3(.05, .055, .045)*(np.exp(-((u - a)/.018)**2) + .5*np.exp(-((np.hypot((u - a - .15)/1.2, v - .80) - .06)/.012)**2))[..., None]*(v > top)[..., None]
A[h:] = P; P = A3(.026, .029, .026)*np.ones((h, n, 3)); g = band(n, 3, 24, 64)[:h] + .6*band(n, 12, 90, 65)[:h]; P = P + A3(.040, .052, .034)*(soft(g, 2.)*np.clip(1.2 - v, 0, 1)*(v > .25))[..., None]; sky = soft(v - .74 + .10*band(n, 4, 24, 66)[:h] + .03*band(n, 20, 120, 68)[:h], .16); P = P + (A3(.120, .135, .130) - P)*(sky*(.55 + .2*band(n, 2, 9, 67)[:h]).clip(.2, .9))[..., None]
for i, a in enumerate((.31, .77, 1.22, 1.66)): P = P + A3(.060, .045, .014)*(np.exp(-((u - a)/.006)**2)*(v > .13))[..., None]
P = P + A3(.040, .031, .022)*soft(.15 + .015*g - v, .10)[..., None]; A[:h] = P; save('pane_color', enc(np.clip(A, .004, 1)), 88); even('pane', 256, .07)


# --- the turning part. From below: panels of the drum (to .50), boards of the floor (.52 to .70), rim of the floor (.72 to .84), front of the upper floor (.86 to 1). All run on without a joint.
A = np.ones((n, n, 3))*A3(.62, .59, .50); v, u = (np.mgrid[:n, :n] + .5)/n; dirt = 1 + .03*band(n, 3, 30, 70)
def paint(on, c): global A; A = A + (A3(*c)*np.ones_like(A) - A)*np.clip(on, 0, 1)[..., None]
def stroke(pts, wide, c, fit=1.):
    p = np.asarray(pts, float); t = np.linspace(0, 1, 60); p = np.stack([np.interp(t, np.linspace(0, 1, len(p)), p[:, i]) for i in (0, 1)], 1); m = (v > p[:, 1].min() - .05) & (v < p[:, 1].max() + .05); U, V = u[m], v[m]; e = np.full(U.shape, 9.)
    for k, (a, b) in enumerate(p): w = wide*(.45 + .75*np.sin(pi*k/59)); e = np.minimum(e, np.hypot(((U - a + .5) % 1 - .5)*fit, V - b) - w)
    on = np.zeros((n, n)); on[m] = np.clip(.5 - e*n*.8, 0, 1); paint(on, c)
curl = lambda x, y, s, sx=1, sy=1, turns=1.2: [(x + sx*s*(1 - .75*t)*np.cos(tau*turns*t), y + sy*s*(1 - .75*t)*np.sin(tau*turns*t)) for t in np.linspace(0, 1, 40)]
DARK, GREEN, RUST = (.030, .024, .018), (.035, .16, .10), (.30, .095, .03)
for i in range(4):                                                  # four panels: a keel arch with a rust field in a dark border, curls beside and above
    c = .125 + .25*i; x = np.abs((u - c + .5) % 1 - .5); yy = np.clip((v - .09)/.27, 0, 1); half = .058*(1 - yy**3.2) + .012*np.sin(yy*pi*3)*(yy < 1); on = (v > .09) & (v < .37); paint(on & (x < half + .016), DARK); paint(on & (x < half) & (v < .36), RUST if i % 2 else (.20, .22, .12)); paint((np.abs(x - .125) < .010) & (v < .5), DARK); paint((np.abs(x - .125) < .005) & (np.sin(v*tau*28) > -.2), (.5, .46, .36))
    for sg in (-1, 1): [stroke([(c + sg*(p - c), q) for p, q in curl(c + a, b, s, 1, d)], .0052, k) for a, b, s, d, k in ((.082, .14, .024, 1, DARK), (.086, .27, .026, -1, DARK), (.060, .42, .030, 1, DARK), (.088, .445, .022, -1, GREEN), (.020, .43, .018, 1, GREEN))]
paint((v > .485) & (v < .51), DARK); boards = (u*24).astype(int); paint((v > .51) & (v < .71), (.085, .050, .032)); on = (v > .51) & (v < .71); A = np.where(on[..., None], A*(r.normal(1, .13, 24)[boards])[..., None]*(1 - .6*np.exp(-(np.minimum(u*24 % 1, 1 - u*24 % 1)/.05)**2))[..., None]*(1 + .08*band(n, 4, 90, 71, 6., .5))[..., None], A)
for i in range(8):                                                  # rim: running dog in dark
    c = (i + .5)/8
    for sg in (-1, 1): stroke([(c + sg*(p - c), q) for p, q in curl(c + .030, .775, .026, 1, 1)], .0070, DARK)
    stroke([(c - .062, .800), (c - .03, .812), (c, .795), (c + .03, .812), (c + .062, .800)], .006, DARK); stroke([(c, .74), (c, .80)], .006, (.25, .18, .06))
paint((v > .705) & (v < .722), DARK); paint((v > .845) & (v < .857), DARK)
for i in range(8):                                                  # upper floor: white fields in dark curling frames, a green cup between them
    c = (i + .5)/8; stroke([(c - .042, .905), (c - .046, .935), (c - .030, .962), (c, .950), (c + .030, .962), (c + .046, .935), (c + .042, .905), (c + .02, .893), (c, .903), (c - .02, .893), (c - .042, .905)], .0062, DARK)
    for sg in (-1, 1): stroke(curl(c + sg*.040, .898, .011, sg), .0035, DARK)
    stroke([(c + .0625, .89), (c + .0625, .955)], .010, GREEN); stroke([(c + .0625, .955), (c + .0625, .968)], .006, (.42, .30, .06))
save('panel_color', enc(np.clip(A*dirt[..., None], .008, 1)), 88); even('panel', 256, .42)
