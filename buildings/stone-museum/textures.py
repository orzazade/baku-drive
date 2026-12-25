"""Makes textures/: everything is computed, no outside source.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
r = np.random.default_rng(1901)


def courses(n, rows, lo, hi, joint, wander, worn, seed, uneven=.18):
    """Stones in courses that tile. rows: courses to a picture; lo, hi: length of a stone in courses; joint: half its width, wander: how far its edge strays, worn: width of the round edge (all in courses).
    Returns the number of the stone at each point, how far inside its edge the point lies, and how far from the nearest course line."""
    v, u = (np.mgrid[:n, :n] + .5)/n*rows; u = u + wander*band(n, rows*1.5, rows*7, seed); v = v + wander*band(n, rows*1.5, rows*7, seed + 1); q = np.random.default_rng(seed)
    h = q.uniform(1 - uneven, 1 + uneven, rows); z = np.r_[0, np.cumsum(h)]/h.sum()*rows; vv = v % rows; k = np.clip(np.searchsorted(z, vv, 'right') - 1, 0, rows - 1); dv = np.minimum(vv - z[k], z[k + 1] - vv); who = np.zeros((n, n), int); du = np.zeros((n, n)); base = 0
    for i in range(rows):
        w = []
        while sum(w) < rows - .5*(lo + hi): w.append(q.uniform(lo, hi)*(1 if q.random() > .18 else .62))
        w = np.array(w); c = np.r_[0, np.cumsum(w)]/w.sum()*rows; s = q.uniform(0, rows); on = k == i; uu = (u[on] + s) % rows; j = np.clip(np.searchsorted(c, uu, 'right') - 1, 0, len(w) - 1); du[on] = np.minimum(uu - c[j], c[j + 1] - uu); who[on] = base + j; base += len(w)
    d = np.minimum(du, dv); a = np.where((du < worn) & (dv < worn), worn - np.hypot(np.clip(worn - du, 0, 9), np.clip(worn - dv, 0, 9)), d); return who, a - joint, base
soft = lambda x, w: np.clip(x/w, 0, 1)**2*(3 - 2*np.clip(x/w, 0, 1))


# The walls: hammer-dressed limestone in low courses, wide pale mortar pressed over the edges. 24 courses, 4.6 m
n = 2048; who, a, k = courses(n, 24, 1.5, 3.9, .062, .035, .30, 5); on = soft(a, .07)
kinds = np.array([(.70, .575, .385), (.74, .61, .42), (.65, .53, .355), (.58, .485, .345), (.62, .545, .43), (.66, .47, .235), (.50, .37, .20)]); pick = kinds[r.choice(7, k, p=[.27, .25, .18, .12, .11, .05, .02])]*r.normal(.93, .075, (k, 1))
grain, lump, cloud, bed = band(n, 260, 700, 1), band(n, 40, 160, 2), band(n, 2, 7, 3), band(n, 60, 320, 4, ax=.22); pit = np.clip(band(n, 150, 420, 6) - 1.7, 0, 2); face = pick[who]*(1 + .040*grain + .050*lump + .045*bed - .20*pit + .03*cloud)[..., None]
mortar = np.array([.88, .80, .64])*(1 + .03*grain + .04*lump + .03*cloud)[..., None]; dark = 1 - .20*np.exp(-(a/.035)**2)
save('rubble_color', enc(np.clip((face*on[..., None] + mortar*(1 - on[..., None]))*dark[..., None], .03, 1)), 84)
high = soft(a, .15)*1.5 + .22*lump*on + .13*bed*on + .025*grain - .30*pit*on + r.normal(0, .22, k)[who]*on; save('rubble_normal', normal(high, 1.7), 70); save('rubble_orm', orm(np.clip(1 - .28*np.exp(-(np.clip(a, -.05, 9)/.05)**2) - .10*pit, 0, 1), np.clip(.93 - .03*lump*on, 0, 1)), 78)
# Dressed blocks of the corners and the foot: large, smooth, hair joints. 8 courses, 3.2 m
n = 1024; who, a, k = courses(n, 8, 1.1, 2.3, .012, .004, .03, 31, 0.); on = soft(a, .018); fine, cloud, pore = band(n, 90, 480, 11), band(n, 2, 12, 12), np.clip(band(n, 160, 420, 13) - 2.1, 0, 2); tint = np.array([(.80, .695, .515), (.77, .70, .57), (.82, .675, .455), (.71, .65, .53)])[r.choice(4, k, p=[.45, .3, .15, .1])]*r.normal(1, .045, (k, 1))
save('ashlar_color', enc(np.clip(tint[who]*(1 + .015*fine + .035*cloud - .16*pore)[..., None]*(1 - .30*(1 - on))[..., None], .03, 1))); save('ashlar_normal', normal(.9*on + .06*fine - .5*pore + r.normal(0, .15, k)[who]*on, .9), 84); save('ashlar_orm', orm(1 - .3*(1 - on), np.full((n, n), .87)), 78)
# The same stone without joints, for mouldings and single blocks. 3 m
fine, cloud, pore = band(n, 90, 480, 14), band(n, 2, 14, 15), np.clip(band(n, 160, 420, 16) - 2.0, 0, 2); save('trim_color', enc(np.clip((.84 + .014*fine + .032*cloud - .14*pore)[..., None]*np.array([.955, .835, .635]), .05, 1))); save('trim_normal', normal(.09*fine + .08*cloud - .5*pore, .7), 84); save('trim_orm', orm(1 - .15*np.clip(pore, 0, 1), np.full((n, n), .86)), 78)
# Stretched sheet metal round the stair and the ducts: slats in a net of long diamonds. 1.0 m, 8 by 20 openings
n = 1024; y, x = (np.mgrid[:n, :n] + .5)/n; p, q = x*9 + y*20, -x*9 + y*20; e = np.minimum(np.abs((p + .5) % 1 - .5), np.abs((q + .5) % 1 - .5)); web = soft(e*-1 + .34, .10); seam = np.exp(-(np.minimum(y, 1 - y)/.006)**2)
save('mesh_color', enc(np.clip(.30 + .60*web - .35*seam, .05, 1))); save('mesh_normal', normal(web*6*(1 + .3*np.sin(2*np.pi*q)), .8), 85); save('mesh_orm', orm(.45 + .55*web, np.full((n, n), .50), 0.), 80)
# What is seen in the glass by day, 4 by 4 rooms. Rows from below: arches with a pale floor across them; dark halls; halls with something pale inside; the glass of the raised roofs, sky behind and braces
N = 1536; c = N//4; A = np.zeros((N, N, 3)); v, u = (np.mgrid[:c, :c] + .5)/c
for i in range(16):
    s = band(c, 1, 4, 50 + i); P = np.array([.020, .025, .031])*(1.25 - .55*v + .12*s)[..., None]
    if i < 4:
        lo = (.50, .36, .36, .50)[i]; P = np.where((np.abs(v - lo) < .028)[..., None], np.array([.17, .185, .19]), P); P = np.where(((v < lo - .05) & (u > .72) & (u < .80))[..., None], P*2.2, P)
    elif i < 12:
        for j in range(2 + i//8): a0, w0, h0 = r.uniform(.05, .8), r.uniform(.06, .22), r.uniform(.2, .8); P = np.where(((u > a0) & (u < a0 + w0) & (v < h0))[..., None], P*r.uniform(1.4, 2.4 if i < 8 else 4.), P)
        P = P + np.array([.030, .036, .042])*np.exp(-((u - r.uniform(.2, .8))/.22)**2)[..., None]*(i > 7)
    else:
        P = np.array([.125, .185, .215])*(.75 + .5*v + .05*s)[..., None]; sg = 1 if i % 2 else -1; line = np.abs((u - .5)*sg - (v - .45)*.9); P = np.where((line < .022)[..., None], np.array([.035, .038, .042]), P); P = np.where((np.abs(v - .30) < .012)[..., None], P*.45, P)
    A[(i//4)*c:(i//4 + 1)*c, (i % 4)*c:(i % 4 + 1)*c] = P
save('pane_color', enc(np.clip(A, .004, 1)), 90); save('pane_orm', orm(np.ones((64, 64)), np.full((64, 64), .06)), 80)
