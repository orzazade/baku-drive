"""Makes textures/: everything is computed, no outside source.
nice blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=92: pictures.save(os.path.join(here, 'textures'), name, a, q)

# --- the clay-red panels: a wood grain that runs level, 2.2 m to a side. The colour itself comes from the corners of the mesh. ---
n = 1024; long = band(n, 24, 200, 11, 9., .55); fine = band(n, 60, 480, 12, 9., .8); broad = band(n, 1, 6, 13, 1.5, 1.)
g = .040*long + .034*fine + .012*broad; col = np.stack([.86*(1 + .8*g), .86*(1 + 1.1*g), .86*(1 + 1.25*g)], 2)
save('panel_color', enc(np.clip(col, 0, 1)), 90); save('panel_normal', normal(.25*fine + .15*long, .10), 88); save('panel_orm', orm(np.ones((n, n)), np.clip(.40 + .03*fine + .03*broad, .25, .6)), 88)

# --- panes: 8 x 4 cells, 1.25 m a side. A pane sends back a part of the sky and shows a little of the room behind the green glass. ---
W = H = 256; v, u = np.mgrid[:H, :W]; u = (u + .5)/W; v = (v + .5)/H          # v upwards, as the pictures are kept
soft = lambda x, w: np.clip(.5 + x/w, 0, 1); bar = lambda d, half, w=.012: soft(half - np.abs(d), w)
TEAL, DARK, PALE = np.array([.092, .300, .275]), np.array([.013, .046, .040]), np.array([.055, .150, .150])
col = np.zeros((4*H, 8*W, 3)); mr = np.zeros((4*H, 8*W, 3))
def pillar(x, half=.13): d = np.clip((u - x)/half, -1, 1); return bar(u - x, half), .62 + .38*np.sqrt(1 - d*d) - .20*d
def rod(x0, y0, x1, y1, half=.009): dx, dy = x1 - x0, y1 - y0; l = np.hypot(dx, dy); return bar(((u - x0)*dy - (v - y0)*dx)/l, half)
for k in range(32):
    r = np.random.default_rng(300 + k); D = np.ones((H, W, 1))*DARK*r.uniform(.8, 1.5); D = D*(.75 + .6*v[..., None]); a = np.zeros((H, W)); s = np.ones((H, W)); T = TEAL
    row, i = divmod(k, 8)
    def put(mask, tone, shade=1.):
        global D
        D = D*(1 - mask[..., None]) + mask[..., None]*np.asarray(tone)*np.broadcast_to(shade, (H, W))[..., None]
    if row == 0:                                                                  # dark rooms, some with a lit ceiling far back
        if i % 2: put(bar(v - r.uniform(.70, .85), .035, .03)*.5, PALE)
        if i > 4: put(bar(v - .10, .10, .05)*.35, PALE*.8)
        if i in (3, 6): put(rod(r.uniform(.1, .3), 0, r.uniform(.6, .9), 1)*.6, TEAL)
    elif row == 1:                                                                # a round pillar behind the glass, thin stays beside it
        if i < 5: x = (.25, .5, .75, .5, .32)[i]; q, sh = pillar(x); put(q, TEAL, sh)
        if i in (1, 3, 4, 5, 6): put(rod(.12, 0, .42, 1)*.8, TEAL*1.2); put(rod(.92, 0, .62, 1)*.8, TEAL*1.2)
        if i == 7: put(bar(v - .5, .10, .03)*.6, PALE)
    elif row == 2:                                                                # the edge of a floor behind the glass
        put(bar(v - .10, .115, .02), TEAL*1.25, .8 + .4*u)
        if i % 3 == 1: q, sh = pillar(.5); put(q, TEAL, sh)
        if i % 3 == 2: put(rod(.1, 0, .5, 1)*.8, TEAL*1.2)
    else:                                                                         # the glass hall: pipes of the frame, lattice beams
        if i in (0, 4): q, sh = pillar(.5, .065); put(q, TEAL*.9, sh)
        if i in (1, 4, 5): put(bar(v - .82, .05), TEAL*.75, .7 + .5*v)
        if i in (2, 5): put(np.maximum(bar(v - .85, .03), bar(v - .30, .03)), TEAL*.8); [put(rod(x0, .30, x0 + .25, .85, .012), TEAL*.7) for x0 in (-.12, .38, .88)]; [put(rod(x0 + .25, .85, x0 + .5, .30, .012), TEAL*.7) for x0 in (-.12, .38)]
        if i == 6: put(np.clip(band(256, 3, 26, 40) - .4, 0, 1)*np.clip(1.1 - 1.4*v, 0, 1), np.array([.020, .055, .018]))           # plants in the hall
        if i == 7: put(bar(v - .12, .14, .06)*.55, PALE)
    M = np.array([.062, .118, .118])*(1 + r.normal(0, .02)); lum = lambda x: x@np.array([.3, .59, .11]); d, mm = lum(D), lum(M)
    q = ((mm + d) - np.sqrt(np.maximum((mm + d)**2 - .16*d, 0)))/.08; q = np.clip(q, .02, 1); c = np.clip(M - .04*q[..., None] + D, 0, 1)
    y0, x0 = (3 - row)*H, i*W; col[y0:y0 + H, x0:x0 + W] = c; mr[y0:y0 + H, x0:x0 + W] = np.stack([np.ones((H, W)), np.full((H, W), .05), 1 - q], 2)
save('pane_color', enc(np.clip(col, 0, 1)), 92); save('pane_orm', mr, 92)
