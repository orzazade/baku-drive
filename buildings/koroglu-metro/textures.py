"""Makes the picture of the glass in textures/: what one sees through the walls and the sloping roof of the hall by day - rafters, trusses, posts, the dark gallery over the doors, the pale far
side. Drawn from the sizes in hall.py and random numbers, no photograph.
blender -b --factory-startup -P textures.py
Upper half: a glass wall, metres from the high corner to the right (0 to 48), height 0 to 24. Lower half: the sloping roof, metres along its foot (0 to 62.1), metres up the slope (0 to 39.4)."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures, hall
from pictures import enc, orm, band
N = 2048; H = N//2; r = np.random.default_rng(2011)
TEAL, DEEP, PALE, IRON = np.array([.046, .136, .104]), np.array([.016, .046, .040]), np.array([.128, .212, .148]), np.array([.012, .024, .023])


class Sheet:
    def __init__(s, wide, high): s.k = np.array([N/wide, H/high]); s.dark = np.zeros((H, N)); s.x, s.y = (np.arange(N) + .5)/s.k[0], (np.arange(H) + .5)/s.k[1]
    def line(s, p, q, w, a):
        """A bar from p to q, w metres wide, that takes away the share a of the light."""
        p, q = np.asarray(p, float), np.asarray(q, float); lo, hi = np.minimum(p, q) - w, np.maximum(p, q) + w; i0, i1 = np.searchsorted(s.x, (lo[0], hi[0])); j0, j1 = np.searchsorted(s.y, (lo[1], hi[1]))
        if i1 <= i0 or j1 <= j0: return
        X, Y = np.meshgrid(s.x[i0:i1], s.y[j0:j1]); d = q - p; L = max(d@d, 1e-9); t = np.clip(((X - p[0])*d[0] + (Y - p[1])*d[1])/L, 0, 1); D = np.hypot(X - p[0] - t*d[0], Y - p[1] - t*d[1]); soft = 1.2/s.k.min(); m = a*np.clip((w/2 - D)/soft + .5, 0, 1); s.dark[j0:j1, i0:i1] = np.maximum(s.dark[j0:j1, i0:i1], m)
    def truss(s, x0, x1, z0, z1, step, a):
        s.line((x0, z0), (x1, z0), .16, a); s.line((x0, z1), (x1, z1), .16, a); x = np.arange(x0, x1 - step/2, step)
        for k in x: s.line((k, z0), (k + step/2, z1), .09, a*.9); s.line((k + step/2, z1), (k + step, z0), .09, a*.9)


def wall():
    s = Sheet(48., 24.); T, A, B = (np.array(p) for p in hall.CORNERS); e = (B - T)/np.linalg.norm(B - T); top, foot = hall.TOP, hall.SILL; g = (B - A)/np.linalg.norm(B - A); base = np.linalg.norm(B - A); f = np.array([-g[1], g[0]]); f = f if f@(T - A) > 0 else -f; deep = (T - A)@f
    P = lambda a, u: (float((A + g*a + f*deep*u - T)@e), foot + (top - foot)*u)                         # a point of the roof: along the foot, share of the way up
    for a in np.arange(1.4, base, 2.82): m = (T - A)@g; u = min(a/m, (base - a)/(base - m)); s.line(P(a, 0), P(a, u), .20, .62)     # rafters
    for u in np.arange(.06, 1, .0625): m = (T - A)@g; s.line(P(m*u, u), P(base - (base - m)*u, u), .10, .50)                       # purlins
    for x, z in ((3.2, 17.5), (9.5, 14.6), (15.5, 12.), (21.5, 9.6), (27.5, 7.4), (33.5, 5.2)): s.line((x, 1.), (x, z), .52, .72); s.line((x + 2.1, 1.), (x + 2.1, z - 1.6), .34, .58)
    s.truss(0, 33, 5.35, 6.25, 1.5, .70); s.truss(0, 20, 10.5, 11.4, 1.5, .62); s.truss(0, 9, 15.2, 16.0, 1.5, .55); s.line((0, 4.6), (36, 4.6), .75, .55)
    X, Y = np.meshgrid(s.x, s.y); t = np.clip((Y - 4.)/12, 0, 1)[..., None]; C = TEAL*.80*(1 - t) + TEAL*1.38*t; low = np.clip((4.2 - Y)/.4, 0, 1)[..., None]; C = C*(1 - low) + (PALE*.62)*low; far = np.exp(-((Y - 2.2)/.7)**2)[..., None]; C = C*(1 - .25*far) + PALE*.35*far
    for k in range(26): x0 = r.uniform(0, 40); C[(X > x0) & (X < x0 + r.uniform(.4, 1.6)) & (Y > 1.3) & (Y < r.uniform(2.2, 3.4))] *= r.uniform(.45, .8)          # people, turnstiles, kiosks in the hall
    return C, s.dark


def roof():
    s = Sheet(62.1, 39.4); 
    for x in np.arange(3.1, 62, 5.64): s.line((x, 0), (x, 39), .55, .50)
    for x in np.arange(1.4, 62, 2.82): s.line((x, 0), (x, 39), .16, .42)
    for y in np.arange(1.2, 39, 2.45): s.line((0, y), (62.1, y), .12, .40)
    for y, h in ((6.2, 1.3), (14.5, 1.3), (22.6, 1.2), (30.5, 1.1)): s.truss(0, 62.1, y, y + h, 2.82, .60)
    X, Y = np.meshgrid(s.x, s.y); C = np.ones((H, N, 1))*TEAL*.95; m = np.exp(-((Y - 8.5)/2.6)**2)[..., None]; C = C*(1 - .55*m); l = np.exp(-((Y - 3.4)/1.5)**2)[..., None]; C = C*(1 - .4*l) + PALE*.34*l
    for k in range(34): x0, y0 = r.uniform(0, 58), r.uniform(1, 12); C[(X > x0) & (X < x0 + r.uniform(1., 5.)) & (Y > y0) & (Y < y0 + r.uniform(.6, 2.))] *= r.uniform(.6, .9)
    return C, s.dark


if __name__ == '__main__':
    out = []
    for C, d in (roof(), wall()): out.append(C*(1 - d[..., None]) + IRON*d[..., None]*.9)
    C = np.concatenate(out); n = band(N, 1, 7, 3)[..., None]; C = C*(1 + .05*n); pictures.save(os.path.join(here, 'textures'), 'view_color', enc(np.clip(C, 0, 1)), 88); pictures.save(os.path.join(here, 'textures'), 'view_orm', orm(np.ones((256, 256)), np.full((256, 256), .06), 0.), 80)
