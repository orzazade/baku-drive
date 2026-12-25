"""Makes textures/ from nothing but numbers: plaster, brick, granite, trodden steps, roof sheets, window panes and four posters of our own.
nice blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
from math import tau, pi, cos, sin
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
three = lambda g, warm=0: np.stack([g + warm, g, g - warm*1.3], 2)


def walls():
    n = 1024; fine, mid, soft = band(n, 120, 420, 1), band(n, 14, 60, 2), band(n, 2, 8, 3); crack = np.exp(-(np.abs(band(n, 3, 14, 5))/.012)**2)*np.clip(band(n, 2, 6, 6) - .4, 0, 1); flake, spot = np.clip((band(n, 5, 45, 7) - 1.30)/.10, 0, 1), np.clip((band(n, 3, 22, 9) - .7)/.6, 0, 1)
    g = .74 + .018*fine + .040*mid + .055*soft - .35*crack + .17*flake - .15*spot*(1 - flake); save('plaster_color', enc(three(g, .008*band(n, 3, 12, 8)))); save('plaster_normal', normal(.30*fine + .5*mid + 1.6*flake - 5*crack, .05), 84); save('plaster_orm', orm(1 - .4*crack, np.clip(.88 + .02*mid - .04*flake, 0, 1)), 78)
    fine, mid, pit = band(n, 150, 450, 11), band(n, 20, 80, 12, 1, 1.6), np.clip((band(n, 60, 200, 13) - 1.9)/.5, 0, 1)
    save('brick_color', enc(three(.86 + .028*fine + .034*mid - .25*pit + .025*band(n, 3, 10, 14), .010*band(n, 4, 20, 15)))); save('brick_normal', normal(.25*fine + .3*mid - 3*pit, .04), 84); save('brick_orm', orm(1 - .4*pit, np.clip(.86 + .03*mid, 0, 1)), 76)
    dot, big = band(n, 180, 480, 21), band(n, 60, 160, 22); g = .74 + .13*np.clip(dot, -1.6, 2.2) + .07*big + .04*band(n, 2, 7, 23); save('granite_color', enc(np.stack([g*.96, g*1.02, g], 2)), 90); save('granite_normal', normal(.25*dot, .03), 80); save('granite_orm', orm(np.ones((n, n)), np.clip(.50 + .07*big + .06*band(n, 2, 9, 24), 0, 1)), 78)
    mid, soft, chip = band(n, 25, 90, 31, .7, 1), band(n, 2, 9, 32), np.clip((band(n, 30, 110, 33) - 1.8)/.4, 0, 1); g = .82 + .03*band(n, 150, 420, 34) + .045*mid + .05*soft - .20*chip; save('step_color', enc(three(g, .008*soft))); save('step_normal', normal(.6*mid - 3*chip, .06), 84); save('step_orm', orm(1 - .4*chip, np.clip(.76 - .05*soft + .04*mid, 0, 1)), 76)
    n = 1024; v, u = np.mgrid[:n, :n]/n; seam = np.minimum(u*4 % 1, 1 - u*4 % 1)/4; rib = np.exp(-(seam/.006)**2); g = .70 + .05*band(n, 2, 9, 41, 1, .3) + .03*band(n, 60, 200, 42) - .12*rib; rust = np.clip(band(n, 3, 24, 43, 1.4, .3) - 1.3, 0, 1)
    save('roof_color', enc(np.stack([g + .05*rust, g - .10*rust, g - .18*rust], 2))); save('roof_normal', normal(9*rib + .2*band(n, 3, 9, 44), .05), 86); save('roof_orm', orm(1 - .3*rib, np.clip(.62 + .2*rust, 0, 1)), 80)


def panes():
    """8 x 4 rooms seen from below by day. What a pane sends back is part sky, part room; base colour and metal are solved so that both come out right."""
    W, H = 256, 512; col, mr = np.zeros((4*H, 8*W, 3)), np.zeros((4*H, 8*W, 3)); v, u = np.mgrid[:H, :W]; u, v = (u + .5)/W, (v + .5)/H
    for k in range(32):
        r = np.random.default_rng(400 + k); kind = k % 8                      # 0-2 dark foyer, 3 lit ceiling, 4-5 white drapes at the sides, 6 sheer, 7 boards
        D = np.stack([np.full((H, W), c) for c in (.024, .021, .017)], 2)*(1 + 1.6*np.exp(-((v - 1)/.30)**2)[..., None]); hang = np.zeros_like(u); fold = .72 + .2*np.sin(tau*(u*r.uniform(8, 13) + .3*np.sin(u*9 + k)))
        if kind in (1, 3): D += (np.clip((v - r.uniform(.62, .78))/.05, 0, 1)*.10)[..., None]*np.array([1, .95, .82])
        if r.random() < .5: x = r.random(); D += (np.exp(-((u - x)/.10)**2 - ((v - .80)/.05)**2)*.5)[..., None]*np.array([1, .86, .6])     # a chandelier
        if kind in (4, 5): a, b = r.uniform(.10, .26, 2); hang = ((u < a*(1 + .3*(1 - v))) | (u > 1 - b*(1 + .3*(1 - v)))).astype(float)
        elif kind == 6: hang = np.full_like(u, .75)
        elif kind == 7: hang = (v < r.uniform(.2, .5)).astype(float); fold = np.full_like(u, .5)
        D = D*(1 - hang[..., None]) + np.array([.42, .41, .37])*r.uniform(.7, 1.1)*(fold*hang)[..., None]; F0 = .30 + .05*r.random(); L = D.mean(2); q = np.clip(((F0 + L) - np.sqrt((F0 + L)**2 - .16*L))/.08, .02, 1)
        dust = np.clip(.5*np.exp(-v/.06) + .25*np.exp(-np.minimum(u, 1 - u)/.03), 0, 1); j, i = k//8, k % 8; s = (slice(j*H, j*H + H), slice(i*W, i*W + W)); col[s] = np.clip(D/q[..., None], 0, 1)*np.array([.84, 1., 1.06]); mr[s] = np.stack([np.ones_like(u), .05 + .12*dust + .02*r.random(), 1 - q], 2)
    save('pane_color', enc(col), 90); save('pane_orm', mr, 90)


# --- four posters: a swan, a moon over the desert, a violin, a mask before the curtain. Drawn here, no real poster ------------------------------------------
def posters():
    W, H = 512, 1024; out = np.zeros((H, 4*W, 3)); y, x = np.mgrid[:H, :W]; x = (x - W/2)/W; y = (y + .5)/W                   # x -.5 to .5, y 0 to 2, upwards
    A = lambda d, w=.003: np.clip(.5 - d/w, 0, 1)[..., None]; ell = lambda a, b, p, q, t=0.: (np.hypot(((x - a)*cos(t) + (y - b)*sin(t))/p, ((y - b)*cos(t) - (x - a)*sin(t))/q) - 1)*min(p, q)
    def line(P, w0, w1=None):
        best = np.full(x.shape, 9.); w1 = w0 if w1 is None else w1; n = len(P) - 1
        for i, ((a, b), (c, d)) in enumerate(zip(P[:-1], P[1:])): t = np.clip(((x - a)*(c - a) + (y - b)*(d - b))/max((c - a)**2 + (d - b)**2, 1e-9), 0, 1); best = np.minimum(best, np.hypot(x - a - t*(c - a), y - b - t*(d - b)) - (w0 + (w1 - w0)*(i + t)/n))
        return best
    mix = lambda C, c, a: C*(1 - a) + np.array(c)*a; arc = lambda a, b, p, q, t0, t1, n=24: [(a + p*cos(t), b + q*sin(t)) for t in np.linspace(t0, t1, n)]
    GL = dict(O=[arc(.5, .5, .42, .5, 0, tau)], P=[[(.1, 0), (.1, 1), (.6, 1), (.85, .77), (.6, .5), (.1, .5)]], E=[[(.85, 0), (.1, 0), (.1, 1), (.85, 1)], [(.1, .5), (.7, .5)]], R=[[(.1, 0), (.1, 1), (.6, 1), (.85, .77), (.6, .5), (.1, .5)], [(.45, .5), (.9, 0)]], A=[[(.02, 0), (.5, 1), (.98, 0)], [(.2, .36), (.8, .36)]], B=[[(.1, 0), (.1, 1), (.55, 1), (.78, .77), (.55, .53), (.1, .53)], [(.55, .53), (.86, .27), (.58, 0), (.1, 0)]], L=[[(.1, 1), (.1, 0), (.82, 0)]], T=[[(.5, 0), (.5, 1)], [(.02, 1), (.98, 1)]])
    def word(C, s, xc, yb, h, c, w=.10):
        a = xc - len(s)*h*.42
        for i, g in enumerate(s):
            for P in GL[g]: C = mix(C, c, A(line([(a + (i*.86 + .72*p)*h, yb + q*h) for p, q in P], w*h/2)))
        return C
    def small(C, y0, c, seed, n=5):          # lines too small to read
        r = np.random.default_rng(seed)
        for k in range(n): w = r.uniform(.12, .34); C = mix(C, c, A(np.maximum(abs(x) - w, abs(y - y0 + k*.045) - .008))*(.55 + .45*(np.sin(x*r.uniform(300, 500)) > -.4))[..., None])
        return C
    C = np.ones((H, W, 3))*[.02, .05, .13] + (np.exp(-((y - 1.25)/.5)**2)*.10)[..., None]*np.array([.6, 1, 1.6]); C = mix(C, [.80, .86, .92], A(ell(-.24, 1.60, .15, .15)))             # the swan
    C = mix(C, [.93, .94, .95], A(ell(-.04, .78, .30, .115, .12))); C = mix(C, [.93, .94, .95], A(line(arc(.17, 1.05, .16, .30, -1.9, 1.7), .050, .026))); C = mix(C, [.93, .94, .95], A(ell(.115, 1.355, .050, .034, -.3))); C = mix(C, [.75, .25, .05], A(line([(.075, 1.345), (.01, 1.315)], .014, .003)))
    for k in range(5): C = mix(C, [.80 - .03*k, .84 - .03*k, .90 - .02*k], A(line(arc(-.12 - .02*k, .80, .20 + .015*k, .14 + .05*k, 1.0, 2.9), .012, .003)))
    C = mix(C, C*.4 + np.array([.05, .10, .2]), (np.clip((.66 - y)*40, 0, 1)*(.5 + .5*np.sin(y*260 + 3*np.sin(x*14))))[..., None]); C = word(C, 'BALET', 0, .30, .17, [.90, .88, .80]); out[:, :W] = small(C, .22, [.6, .65, .7], 1, 4)
    C = np.ones((H, W, 3))*[.62, .20, .03] + ((y/2)[..., None])*np.array([.22, .20, .05]); C = mix(C, [.95, .72, .30], A(ell(0, 1.30, .27, .27)))                                          # moon and desert
    for k, (c, h0) in enumerate((([.42, .10, .03], .92), ([.25, .05, .03], .74), ([.10, .02, .03], .56))): C = mix(C, c, A(y - h0 - .07*np.sin(x*(5 + 2*k) + k*2) - .03*np.sin(x*13 + k)))
    for a, s in ((-.085, 1), (.085, -1)): C = mix(C, [.05, .015, .03], A(line([(a, .84), (a*1.05, 1.06), (a*.80, 1.20)], .062, .024))); C = mix(C, [.05, .015, .03], A(ell(a*.72, 1.262, .034, .042))); C = mix(C, [.05, .015, .03], A(line([(a*.9, 1.14), (a*.2, 1.08)], .014, .009)))
    C = word(C, 'OPERA', 0, .28, .17, [.98, .86, .60]); out[:, W:2*W] = small(C, .20, [.95, .75, .5], 2, 4)
    C = np.ones((H, W, 3))*[.80, .75, .64]; C = mix(C, [.62, .06, .04], A(abs(x + .24) - .11))                                                                                            # a violin
    for b, p, q in ((.80, .185, .20), (1.10, .150, .17)): C = mix(C, [.24, .07, .02], A(ell(.03, b, p, q)))
    C = mix(C, [.24, .07, .02], A(np.maximum(abs(x - .03) - .11, abs(y - .95) - .14))); wood = np.minimum(np.minimum(ell(.03, .80, .185, .20), ell(.03, 1.10, .150, .17)), np.maximum(abs(x - .03) - .11, abs(y - .95) - .14)); waist = np.minimum(ell(.205, .955, .075, .085), ell(-.145, .955, .075, .085)); paper = np.where((abs(x + .24) < .11)[..., None], [.62, .06, .04], [.80, .75, .64]); C = C*(1 - A(np.maximum(waist, wood - .003))) + paper*A(np.maximum(waist, wood - .003))
    C = mix(C, [.03, .02, .02], A(np.maximum(abs(x - .03) - .022 - .008*(1.2 - y), abs(y - 1.24) - .34))); C = mix(C, [.03, .02, .02], A(ell(.03, 1.60, .035, .045)))
    for s in (-1, 1): C = mix(C, [.03, .02, .02], A(line([(.03 + s*.075, .86), (.03 + s*.060, .93), (.03 + s*.080, 1.0)], .007)))
    for s in (-1.5, -.5, .5, 1.5): C = mix(C, [.75, .7, .6], A(line([(.03 + s*.012, .74), (.03 + s*.009, 1.55)], .0016)))
    C = mix(C, [.10, .06, .04], A(line([(-.36, .62), (.42, 1.46)], .006))); C = word(C, 'OPERA', 0, .30, .17, [.08, .05, .05]); out[:, 2*W:3*W] = small(C, .22, [.3, .2, .2], 3, 4)
    f = .5 + .5*np.sin(x*62 + 1.6*np.sin(x*17)); C = (.10 + .26*f)[..., None]*np.array([1., .06, .05]); C = mix(C, [.03, .01, .01], A(1.62 - y - .10*np.abs(np.sin(x*9)))*.8); C = mix(C, [.90, .82, .62], A(np.maximum(ell(0, 1.10, .23, .32), -(y - .70))))             # the mask
    for s in (-1, 1): C = mix(C, [.05, .02, .02], A(np.maximum(ell(s*.095, 1.16, .062, .036, s*.35), -9.))); C = mix(C, [.72, .60, .38], A(line(arc(s*.095, 1.14, .08, .085, .5, 2.6), .008)))
    C = mix(C, [.72, .60, .38], A(line([(.0, 1.15), (.025, 1.02), (-.012, 1.005)], .008))); C = mix(C, [.42, .05, .04], A(np.maximum(ell(0, .93, .09, .05), y - .945))); C = word(C, 'TEATR', 0, .30, .17, [.96, .86, .62]); out[:, 3*W:] = small(C, .22, [.9, .8, .6], 4, 4)
    e = np.minimum(np.minimum(.5 - abs(x), y), 2 - y) < .012; out[np.tile(e, (1, 4))] *= .6; save('poster_color', enc(np.clip(out*.92 + .01, 0, 1)), 92); n = 256; save('poster_orm', orm(np.ones((n, n)), np.full((n, n), .42)), 80)


what = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['walls', 'panes', 'posters']
for w in what: globals()[w]()
