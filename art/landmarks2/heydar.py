"""The Heydar Mosque: four minarets round a big dome, a gate with open arches, the low hall with its own dome, and the raised square.
x runs along the front from south to north, y goes in. The heights were measured in a 360 degree photo, see README.md."""
from base import *

S, T, C = ashlar('d2b787'), paint('d8c094'), carved('dcc498'); L = paint('c4aa7a'); D = paint('8d7c5e'); FL = paint('b9b2a2'); G = pane_('3a3f42'); BAR = paint('5a4634'); LAWN = paint('5d7038'); WHITE = paint('dedbd2'); SLAB = paint('cdc6b6'); WATER = pane_('7fb3b0'); IN = paint('b79f72')
P = 5.1; TOP = 19.0                                     # the floor of the mosque over the square; its flat roof

def rosette(x, z, r, y=0.):
    """Rings cut in the wall."""
    for q, d in ((r, .06), (r*.72, .1), (r*.42, .14)):
        m.face(L if q != r*.72 else T, *[(x + q*cos(tau*i/16), y - d, z + q*sin(tau*i/16)) for i in range(16)])
        strip(T, *[[(x - s*cos(tau*i/16), z + s*sin(tau*i/16)) for i in range(17)] for s in (q, q + .09)], y, d + .04)

def pinnacle(x, y, z, s=1.):
    """The little stone lantern on the corners of the parapets."""
    with frame(x, y): turned(T, [(z, .5*s), (z + .3*s, .5*s), (z + .35*s, .3*s), (z + .9*s, .3*s), (z + 1.*s, .5*s), (z + 1.2*s, .52*s), (z + 1.6*s, .3*s), (z + 1.8*s, .12*s), (z + 2.15*s, .16*s), (z + 2.4*s, .005)], 8, cap=False)

def parapet(a, b, z, h=.95, step=3.2):
    """A pierced balustrade between posts, seen from both sides."""
    with edge(a, b):
        w = dist(a, b); n = max(1, round(w/step))
        for i in range(n):
            x = -w/2 + w*(i + .5)/n; box(C, x, .17, z, w/n - .42, .16, h - .16); box(T, x, .17, z + h - .16, w/n - .36, .3, .16)
        for i in range(n + 1): x = -w/2 + w*i/n; x = max(-w/2 + .2, min(w/2 - .2, x)); box(T, x, .17, z, .4, .4, h + .12); box(T, x, .17, z + h + .12, .26, .26, .2)

def cornice(w, z, lead=0., crown=True):
    """The rich cornice under the roofs: a carved band, teeth, a slab and stone leaves; it ends at z + 1.5."""
    slab(C, 0, 0, z, w + 2*lead, .55, .12 + lead); slab(T, 0, 0, z + .55, w + .5, .14, .28)
    for x in row(w, max(2, round(w/.62))): slab(L, x, 0, z + .69, .32, .36, .3)
    slab(T, 0, 0, z + 1.05, w + .84, .22, .45); slab(T, 0, 0, z + 1.27, w + 1.04, .23, .55)
    if crown:
        with lifted(0): crest(T, w + .9, z + 1.5, y=-.45)

def strip_(x, w, z0, z1, d=.32, foot=True):
    """An upright strip with carving that comes out of the wall."""
    slab(T, x, 0, z0, w, z1 - z0, d); slab(C, x, -d, z0 + 1.2, w*.62, z1 - z0 - 1.9, .03)

def pedestal(x, w, d):
    """The stepped foot under every strip, down to the square."""
    for z, h, e in ((-3, 3.5, .5), (.5, .35, .36), (.85, 2.9, .2), (3.75, .3, .34), (4.05, .35, .5), (4.4, .7, .22)): slab(S if z < 0 else T, x, 0, z, w + 2*e, h, d + e)
    slab(L, x, -d - .2, 1.35, w*.7, 1.95, .05); slab(T, x, -d - .25, 1.75, w*.4, 1.15, .06)

def pier(x, y, faces='sewn'):
    """The square foot of a minaret, 5.5 m wide, up to the roof cornice, with two strips on each free side."""
    w = 5.4; box(S, x, y, -3, w, w, TOP - 1.5 + 3, 'u'); box(FL, x, y, TOP - .1, w, w, .1)
    for side, a in (('s', -pi/2), ('e', 0), ('n', pi/2), ('w', pi)):
        with frame(x, y, a):
            with frame(0, -w/2):
                low = -3 if side in faces else TOP - .01
                if side in faces:
                    for q in (-1.95, 1.95): strip_(q, 1.15, P, TOP - 1.5); pedestal(q, 1.15, .32)
                    slab(L, 0, 0, P + 1, 1.9, 5.2, .04); slab(C, 0, -.04, P + 1.3, 1.2, 4.6, .05); slab(L, 0, 0, P + 7.2, 1.9, 4.8, .04); slab(C, 0, -.04, P + 7.5, 1.2, 4.2, .05)
                cornice(w, TOP - 1.5, .0, False)

def minaret(x, y):
    with frame(x, y):
        for a in range(4):
            with frame(0, 0, a*pi/2 + pi/4):                                                          # the four turned corners of the upper foot
                with frame(0, -3.0): turned(T, [(TOP, .62), (TOP + 5.4, .62), (TOP + 5.7, .74), (TOP + 6., .62), (TOP + 6.7, .02)], 10, cap=False)
        box(S, 0, 0, TOP, 4.4, 4.4, 5.9, 'u')
        for a in range(4):
            with frame(0, 0, a*pi/2):
                with frame(0, -2.2): slab(L, 0, 0, TOP + 1, 2.1, 3.8, .05); slab(C, 0, -.05, TOP + 1.3, 1.5, 3.2, .04); slab(T, 0, 0, TOP + 5.2, 4.4, .7, .16)
        z = TOP + 5.9
        turned(lambda i: S if i < 2 else T, [(z, 2.3), (37.2, 2.2), (37.3, 2.36), (37.7, 2.36), (37.8, 2.18), (38.7, 2.18), (38.8, 2.34), (39.2, 2.34), (39.3, 2.16), (40.6, 2.16)], 24, cap=False)
        for a in range(4):
            with frame(0, 0, a*pi/2): box(L, 0, -2.2, 27.6, .95, .3, 1.8); box(G, 0, -2.34, 27.85, .6, .1, 1.3)
        def balcony(z, r, R):
            """Teeth that grow out under a round balcony with a pierced rail."""
            turned(lambda i: (T, L, T, L, T, C, T, FL)[i], [(z, r), (z + .5, r + (R - r)*.3), (z + .55, r + (R - r)*.4), (z + 1.05, r + (R - r)*.7), (z + 1.1, R - .1), (z + 1.4, R), (z + 2.3, R), (z + 2.5, R + .06), (z + 2.5, r - .2)], 24, cap=False)
        balcony(40.6, 2.16, 3.55)
        turned(T, [(43.1, 1.98), (43.7, 1.98), (43.75, 1.9), (52.6, 1.8), (52.65, 1.95), (53.2, 1.95)], 32, .07, False); balcony(53.2, 1.9, 2.95)
        for a in range(4):
            with frame(0, 0, a*pi/2): box(L, 0, -1.85, 47.4, .85, .24, 1.7); box(G, 0, -1.95, 47.7, .5, .1, 1.1)
        turned(T, [(55.7, 1.78), (56.2, 1.78), (56.25, 1.7), (60.6, 1.65), (60.65, 1.8), (61., 1.8)], 32, .07, False); balcony(61., 1.76, 2.65)
        turned(T, [(63.5, 1.66), (67.6, 1.62), (67.7, 1.8), (68.1, 1.8), (68.15, 1.6), (69., 1.25), (69.6, .7), (70., .3), (70.6, .16)], 24, cap=False)
        turned(paint('6f6a5c'), [(70.6, .09), (74.2, .05), (74.25, .02)], 6)
        for i in range(10):                                                                           # the crescent
            p, q = [(.42*cos(t), .42*sin(t)) for t in (radians(-60 + 300*(i + e)/10) for e in (0, 1))]
            beam(gold, (-p[1], 0, 74.75 - p[0]), (-q[1], 0, 74.75 - q[0]), .05)

def dome(n, r, foot, win, eaves, height, ribs=.4, bulge=0.):
    """A round wall with n arched windows, a ring of small posts and a ribbed dome, round zero."""
    w = 2*r*tan(pi/n); half = cos(pi/n); lo, hi = win
    for i in range(n):
        with frame(0, 0, tau*i/n):
            with frame(0, -r):
                a = min(.29*w, 1.); arch = bow(-a, a, hi - a*1.15, a*1.15, 8); archwall(S, -w/2, w/2, foot, eaves - 1.1, arch, lo, .55, T, G); archivolt(T, arch, lo, .2, 0, .14)
                archbars(BAR, arch, lo, .5, 3, 6, .06)
        with frame(0, 0, tau*(i + .5)/n):
            with frame(0, -r/half): turned(T, [(foot, .34), (hi - .2, .3), (hi + .1, .46), (eaves - 1.1, .46)], 8, cap=False)
    R = r/half; turned(lambda i: (C, T, T, FL)[i], [(eaves - 1.1, R + .25), (eaves - .5, R + .25), (eaves - .4, R + .6), (eaves, R + .6), (eaves, r*.9)], n, cap=False)
    base = r*.955; k = lambda t: base*(cos(t)**.88 if t < pi/2 - .02 else 0) + bulge*sin(2*t)
    prof = [(eaves + 1.5 + height*(sin(t)*.93 + .07*(t/(pi/2))**3), max(.25, k(t))) for t in steps_(0, pi/2 - .03, 14)]
    turned(T, [(eaves, base + .1), (eaves + 1.2, base + .1), (eaves + 1.35, base + .3), (eaves + 1.5, base + .3), prof[0]], n*2, cap=False)
    turned(C if n > 20 else T, prof, n*2)
    for i in range(n):
        with frame(0, 0, tau*i/n):
            for (z, q), (z2, q2) in zip(prof, prof[1:]):
                h, h2 = min(ribs, q*pi/n*.8)/2, min(ribs, q2*pi/n*.8)/2; o, o2 = q + ribs*.55, q2 + ribs*.55
                m.face(T, (-h, -o, z), (h, -o, z), (h2, -o2, z2), (-h2, -o2, z2)); m.face(T, (h, -o, z), (h, -q*.98, z), (h2, -q2*.98, z2), (h2, -o2, z2)); m.face(T, (-h, -q*.98, z), (-h, -o, z), (-h2, -o2, z2), (-h2, -q2*.98, z2))
            with frame(0, -base - .62): turned(T, [(eaves - .02, .3), (eaves + 1.7, .28), (eaves + 1.8, .38), (eaves + 2.2, .3), (eaves + 2.6, .02)], 6, cap=False)
    z = prof[-1][0]; turned(T, [(z - .3, .9), (z + .4, .8), (z + .5, .35), (z + .9, .35), (z + 1.3, .75), (z + 1.8, .6), (z + 2.3, .1), (z + 3.2, .02)], 10, cap=False)

def cupola(x, y, r, z):
    with frame(x, y):
        turned(T, [(z, r), (z + 1.5*r, r), (z + 1.55*r, r*1.12), (z + 1.75*r, r*1.12)], 8, cap=False)
        turned(T, [(z + 1.75*r, r*1.12)] + [(z + 1.75*r + 1.35*r*sin(t), r*max(.04, cos(t))) for t in steps_(0, pi/2 - .02, 6)], 16, cap=False)
        turned(T, [(z + 3.05*r, .2), (z + 3.3*r, .28), (z + 3.6*r, .1), (z + 4*r, .01)], 6, cap=False)

def open_bay(w, top, arch, z=P, deep=1.4, panel=True, plate=None):
    """One bay of an open arcade, seen from both sides: front at y = 0, `deep` thick."""
    archwall(T, -w/2, w/2, z, top, arch, z, deep, C, floor=False); archivolt(C, arch, z + 5, .5, 0, .12, False)
    with frame(0, deep, pi): archwall(IN, -w/2, w/2, z, top, [(-x, h) for x, h in arch[::-1]], z, .0001, IN, floor=False)
    a, b, s = arch[0][0], arch[-1][0], arch[0][1]
    for x, t in ((a, 1), (b, -1)):                                                                    # the hanging stones where the arch begins
        for e, h in ((.55, .45), (.38, .4), (.2, .35)): box(L, x + t*e/2, deep/2, s - .3 - (.55 - e)*3, e, deep + .2, h, '' )
    apex = max(h for x, h in arch); q = top - .45
    if panel and q - apex > .9:
        for t in (-1, 1):
            u, v = (a + b)/2 + t*((b - a)/2 + .1), (a + b)/2 + t*.6; fit(L, [(x, -.05, h) for x, h in ((u, q), (u, s + (apex - s)*.75), (v, apex + .75), (v, q))], (0, -1, 0))
        rosette((a + b)/2, apex + .95, .5, -.02)

def tallwindows(x, z0, z1, w=1.1, gap=.75, y=0., n=2):
    """Narrow arched windows side by side in a moulded frame."""
    for x_ in [x + (i - (n - 1)/2)*(w + gap) for i in range(n)]:
        arch = bow(x_ - w/2, x_ + w/2, z1 - w*.6, w*.6, 8); filled(G, arch, z0, y - .03); archivolt(T, arch, z0, .22, y, .2); archbars(BAR, arch, z0, y - .06, 3, 9, .06)

def leaned(k, x0, x1, y, ya, za, zb, z=0.):
    """A stair wall that rises from ya to y: a slope with sides, x0..x1 wide."""
    for x, f in ((x0, 1), (x1, -1)): p = [(x, y, z - 3), (x, ya, z - 3), (x, ya, za), (x, y, zb)]; fit(k, p, (-f, 0, 0))
    m.face(k, (x0, ya, z - 3), (x1, ya, z - 3), (x1, ya, za), (x0, ya, za)); m.face(T, (x0, ya, za), (x1, ya, za), (x1, y, zb), (x0, y, zb))

def flight(w, y0, y1, n, h=P, foot=0.):
    """Steps that rise from y0 to y1 (into the house), w wide round x = 0, and `foot` wider on each side at the bottom."""
    d = (y1 - y0)/n; q = lambda i: w/2 + foot*(1 - i/n)
    for i in range(n):
        y, z = y0 + i*d, h*(i + 1)/n; a, b = q(i), q(i + 1); quad(L, -a, a, z - h/n if i else -3, z, y); m.face(T, (-a, y, z), (a, y, z), (b, y + d, z), (-b, y + d, z))

def build(ring):
    W0, W1, F, B, H1 = -35.9, -1.9, -12.5, 20.1, 35.8; mid = -18.85; gx0, gx1 = mid - 5.6, mid + 5.6; LF, GF = -16., -21.6; lx0, lx1 = mid - 13.3, mid + 13.3
    # The podium: every wall down into the ground, the floor on top.
    pod = [(W0 + 1, B - 1), (W0 + 1, F + 1), (lx0, F + 1), (lx0, LF), (gx0, LF), (gx0, GF), (gx1, GF), (gx1, LF), (lx1, LF), (lx1, -11.9), (40.4, -11.9), (40.4, 7.6), (35.2, 7.6), (23.4, B - .5), (W1, B - .5)]
    prism(S, pod, -9., P, roof=FL)
    for i, (a, b) in enumerate(zip(pod, pod[1:] + pod[:1])):
        w = dist(a, b)
        if w < 1.5: continue
        with lifted(.012*(i % 3)), edge(a, b): slab(T, 0, 0, -3, w + .5, 3.35, .25); slab(T, 0, 0, .35, w + .3, .2, .15); slab(T, 0, 0, P - .55, w + .36, .55, .18)
    for a, b in ((3, 4), (8, 9), (9, 10), (10, 11), (11, 12)): parapet(pod[a], pod[b], P)
    with edge(pod[2], pod[3]): rosette(.2, 2.6, .95)
    with frame(lx0 + 3.2, LF): rosette(0, 2.6, .9)
    with frame(lx1 - 3.2, LF): rosette(0, 2.6, .9)
    with frame(0, -11.9):                                                                             # doors to the rooms under the hall, two by two, between strips
        for x in (3.9, 16.9, 29.9):
            for e in (-1.05, 1.05): arch = bow(x + e - .62, x + e + .62, 1.9, .75, 8); filled(pane_('4b3a30'), arch, .05, -.27); archivolt(T, arch, .05, .2, -.25, .1); archbars(BAR, arch, .05, -.3, 2, 5)
        for x in (10.4, 23.4, 36.6): slab(T, x, 0, .55, 1.9, 3.9, .3); slab(L, x, -.3, 1.4, 1.2, 2.4, .04); slab(T, x, -.34, 1.8, .6, 1.6, .05)
    # The house itself.
    for x, y, f in ((W0 + 2.7, F + 2.7, 'se'), (W0 + 2.7, B - 2.7, 'sw'), (W1 - 2.7, F + 2.7, 'e'), (W1 - 2.7, B - 2.7, 'wn')): pier(x, y, f); minaret(x, y)
    w = B - F - 10.8
    with frame(W0 + 1, (F + B)/2, -pi/2):                                                             # south wall with the prayer niche
        quad(S, -w/2 - .1, w/2 + .1, P, TOP - 1.5); cornice(w, TOP - 1.5)
        for x in (-5.4, 5.4): strip_(x, 1.3, P, TOP - 1.5, .5); pedestal(x, 1.3, .4); pinnacle(x, .2, TOP, 1.2)
        for x in (-8.3, 8.3): slab(L, x, 0, P + 1, 2., 5.2, .05); slab(C, x, -.05, P + 1.3, 1.3, 4.6, .05); slab(L, x, 0, P + 7.2, 2., 4.6, .05); slab(C, x, -.05, P + 7.5, 1.3, 4, .05)
        with frame(0, .35):
            turned(lambda i: (T, L, T, T, S, C, T, T)[min(i, 7)], [(-3, 3.3), (4.1, 3.3), (4.4, 3.45), (4.8, 3.45), (5.2, 2.75), (10.6, 2.75), (11.3, 2.85), (11.4, 3.05), (11.7, 3.05)] + [(11.7 + 3.*sin(t), 2.95*max(.05, cos(t))) for t in steps_(0, pi/2, 7)], 24, .012, False)
            turned(T, [(14.5, .3), (15., .4), (15.6, .02)], 8, cap=False)
    with frame(mid, B - 1, pi):                                                                       # the back, a guess after the south side
        quad(S, -11.6, 11.6, P, TOP - 1.5); cornice(23.2, TOP - 1.5)
        for x in (-7.7, 0, 7.7): tallwindows(x, P + 2, TOP - 4)
        for x in (-3.9, 3.9): strip_(x, 1.3, P, TOP - 1.5, .5); pedestal(x, 1.3, .4)
    with frame(W1 - 1, (F + B)/2, pi/2):
        quad(S, -w/2 - .1, w/2 + .1, 16, TOP - 1.5); cornice(w, TOP - 1.5)
    lid(FL, rect(W0 + 1, W1 - 1, F + 5, B - 1), TOP - .02)
    # The open hall before the door: back wall, ceiling, then the arches.
    by = -9.6
    with frame(mid, by):
        quad(S, -13.4, 13.4, P, 17.2)
        door_ = bow(-1.7, 1.7, 10.4, 2.4, 12); filled(G, door_, P, -.05); archivolt(T, door_, P, .5, 0, .3); archivolt(C, wider(door_, .5), P, .6, 0, .16); archbars(BAR, door_, P, -.08, 6, 14, .07)
        quad(wood, -1.1, 1.1, P, P + 3.4, -.1)
        for s in (-1, 1): box(gold, s*.42, -.16, P + 1., .3, .07, 1.5); slab(L, s*3.9, 0, P + 1.5, 1.4, 6.5, .05); tallwindows(s*9.4, P + 1.4, P + 8.4)
        slab(C, 0, 0, 14.2, 9.5, 1.6, .08)
    for x, y0, y1 in ((lx0, LF, by), (lx1, LF, by)): pass
    lid(IN, [(lx0 + .1, by), (lx0 + .1, LF + .1), (gx0, LF + .1), (gx0, GF + .1), (gx1, GF + .1), (gx1, LF + .1), (lx1 - .1, LF + .1), (lx1 - .1, by)], 17.2, True)
    bay = gx0 - lx0; cy = TOP
    for s in (-1, 1):
        with frame(mid + s*(5.6 + bay/2), LF):
            arch = bow(-2.55, 2.55, 11.5, 3.7, 14, .3); open_bay(bay, 17.5, arch)
            for x in (-bay/2 + .62, bay/2 - .55): strip_(x, 1., P, 17.5, .22)
            with frame(0, 0): cornice(bay, 17.5)
        X = mid + s*13.3                                                                              # the outer end, a narrow arch beside the pier
        with frame(X, (LF + F)/2 + .3, -pi/2 if s < 0 else pi/2):
            u = (F - LF)/2 + .3; o = 0.; arch = bow(-u + 1.35, u - .25, 11.3, 2.2, 10, .3) if s < 0 else [(-x, z) for x, z in bow(-u + 1.35, u - .25, 11.3, 2.2, 10, .3)][::-1]
            if s < 0: arch = [(-x, z) for x, z in arch][::-1]
            open_bay(2*u, 17.5, arch, deep=.9, panel=False); cornice(2*u, 17.5)
            with frame(0, 0): slab(C, 0, 0, 14.4, 1.8, 2.2, .06)
    lid(FL, rect(lx0, lx1, LF, F + 5.2), TOP)
    # The gate: a tall frame with the name, open on three sides.
    with frame(mid, GF):
        arch = bow(-4., 4., 11.4, 5.9, 20, .3); archwall(T, -5.6, 5.6, P, 24.2, arch, P, 1.8, C, floor=False); archivolt(T, arch, P + 6, .3, 0, .3, False); archivolt(C, wider(arch, .3), P + 6, .7, 0, .14, False)
        with frame(0, 1.8, pi): archwall(S, -5.6, 5.6, P, 24.2, arch, P, .0001, IN, floor=False)
        for x in (-4.95, 4.95): slab(T, x, 0, P, 1.3, .9, .5); slab(C, x, 0, P + .9, 1.05, 22.2 - P, .26); box(T, x, .9, P, 1.5, 2.1, .7)
        for s in (-1, 1):
            for z in (10.3, 9.7): box(L, s*3.7, .9, z + .5, .7 if z > 10 else .4, 2., .55)
        slab(C, 0, 0, 22.3, 9., .8, .2); slab(L, 0, 0, 17.9, 7.7, 4.1, .06); slab(C, 0, -.06, 18.2, 7.1, 3.5, .05); slab(T, 0, -.1, 19.6, 4.2, 1.15, .12); slab(L, 0, -.22, 19.7, 3.9, .95, .03)
        letters(D, 'HEYDƏR', 0, -.25, 20.2, .46, .05); letters(D, 'MƏSCİDİ', 0, -.25, 19.78, .36, .05)
        cornice(11.2, 24.2 - .4); lid(FL, rect(-5.6, 5.6, 0, 1.8), 25.2)
        for x in (-5.35, 5.35): pinnacle(x, .5, 25.2, 1.1)
        for a, q in ((-pi/2, -5.6), (pi/2, 5.6)):
            with frame(q, .9, a): quad(T, -.9, .9, P, 24.2); slab(C, 0, 0, P + 1, 1.1, 18, .06); cornice(1.8, 23.8, crown=False)
        with frame(0, 1.8, pi): cornice(11.2, 23.8)
        for s in (-1, 1):                                                                             # its sides
            with frame(s*5.6, (1.8 + LF - GF)/2, s*pi/2):
                u = (LF - GF - 1.8)/2 + .02; arch = bow(-u + .3, u - .3, 11.3, 2.4, 12, .3); open_bay(2*u, 17.5, arch, deep=1., panel=False); slab(L, 0, 0, 14.6, 2.6, 2.3, .06); slab(C, 0, -.06, 14.8, 2.2, 1.9, .05); cornice(2*u, 17.5)
    lid(FL, rect(gx0, gx1, GF + 1.7, LF + .1), TOP)
    with frame(mid, 3.8): dome(24, 12.3, TOP - .1, (TOP + 2.6, 27.), 29.4, 13.7, .55)
    for x in (-9.5, 9.5):
        for y in (-9.6, 10.5): cupola(mid + x, 3.8 + y, 2.25, TOP - .02)
    # The low hall with its open arcade.
    HF, HT = -6.7, 17.; hw = H1 - W1
    hall = [(W1 - .2, B - .5), (W1 - .2, HF + 4.4), (H1 - .4, HF + 4.4), (H1 - .4, 8.), (23.6, B - .5)]
    prism(S, hall, P, HT - 1.5)
    lid(FL, [(W1 - .2, B - .5), (W1 - .2, HF), (H1, HF), (H1, 8.), (23.6, B - .5)], HT)
    lid(IN, rect(W1, H1 - .1, HF + .1, HF + 4.5), 15.3, True)
    for a, b in ((2, 3), (3, 4), (4, 0)):
        p, q = hall[a], hall[b]; w = dist(p, q); n = max(1, round(w/6.5))
        with edge(p, q):
            cornice(w, HT - 1.5)
            for x in row(w, n): tallwindows(x, P + 1.6, HT - 4.2, 1.15, n=1 if w/n < 6 else 2)
            for i in range(n + 1): strip_(max(-w/2 + .6, min(w/2 - .6, -w/2 + w*i/n)), 1., P, HT - 1.5, .3)
    with frame(0, HF):
        x = W1; wide = (10.2, 14.4, 10.2); f = hw/sum(wide)
        for i, w in enumerate(wide):
            w *= f; c = x + w/2; a = (2.9, 4.6, 2.9)[i]
            with frame(c, 0): open_bay(w, HT - 1.5, bow(-a, a, 10., (3.4, 4.1, 3.4)[i], 14, .3), deep=1.2)
            with frame(c, 4.4): tallwindows(0, P + 1.2, P + 7.2, 1.1, n=2 if i == 1 else 1)
            x += w
        with frame(W1 + hw/2, 0): cornice(hw, HT - 1.5)
        x = W1
        for w in (0, *wide): x += w*f; q = max(W1 + .9, min(H1 - .9, x)); strip_(q, 1.7, P, HT - 1.5, .42); slab(T, q, 0, HT - 1.5, 2.1, 1.5, .75); pinnacle(q - .45, -.25, HT, .9); pinnacle(q + .45, -.25, HT, .9)
    with frame(H1, HF + 2.2, pi/2):
        open_bay(4.4, HT - 1.5, bow(-1.45, 1.45, 10., 3., 12, .3), deep=.9, panel=False); cornice(4.4, HT - 1.5)
    with frame(21.9, 8.4): dome(16, 7.2, HT - .1, (HT + 1., HT + 2.9), HT + 4.2, 7.4, .32)
    with frame(5., 1.5): cupola(0, 0, 1.6, HT - .02)
    with frame(31., 1.5): cupola(0, 0, 1.6, HT - .02)
    # The stairs: one wide flight to the gate, and one with moving stairs on each side of it.
    with frame(mid, 0):
        flight(12.4, GF - 10.2, GF, 26, P, 3.8)
        for s in (-1, 1):
            a_ = -s*atan2(3.8, 10.2); g = hypot(3.8, 10.2)
            with frame(s*6.5, GF, -a_): leaned(S, -.35, .35, 0, -g, .9, P + .9)
            q = s*10.3; box(T, q, GF - 10.6, -3, 1.2, 1.2, 4.4); box(T, q, GF - 10.6, 1.4, .95, .95, .3); pinnacle(q, GF - 10.6, 1.7, .55)
            for X, y, h, d in ((s*9.9, GF - 2.4, 3.7, 4.4), (s*13.4, GF - 2., 2.2, 3.4)):
                box(S, X, y, -3, 3.4, d, h + 3); box(T, X, y, h, 3.7, d + .3, .3)
                with frame(X, y - d/2): arch = bow(-.75, .75, h*.5, h*.3, 10); filled(C, arch, .5, -.04); archivolt(T, arch, .5, .18, 0, .12)
                with frame(X + s*1.7, y, s*pi/2): arch = bow(-.9, .9, h*.5, h*.3, 10); filled(C, arch, .5, -.04); archivolt(T, arch, .5, .18, 0, .12)
            with frame(s*5.6, (LF + GF)/2 - .2, s*pi/2):
                flight(4.6, -9.4, 0, 26)
                for q in (-2.45, 2.45): leaned(S, q - .25, q + .25, 0, -9.4, .75, P + .75)
                for q in (-.75, .55):
                    leaned(paint('3a3d41'), q - .52, q + .52, 0, -9.7, .35, P + .35)
                    for e in (-.55, .55): leaned(paint('8d9296'), q + e - .05, q + e + .05, 0, -9.9, 1.2, P + 1.2)
    square(mid)

def square(mid):
    """The raised square: white slabs at z = 0, a strip of grass and a bank down to the old ground, two pools, the marble book, and at the back the wall of the road with its arcade."""
    edge_ = [(-96, 26), (-94, -20), (-73, -50), (-55, -76), (43, -78), (42, -11.5), (40.2, -11.5), (40.2, 8.2), (24, 21), (-13, 34.5), (-44, 45), (-92, 53)]
    lid(SLAB, edge_, 0.); n = len(edge_)
    c = (-25, -15); out = [(x + (x - c[0])/dist((x, y), c)*r, y + (y - c[1])/dist((x, y), c)*r) for (x, y) in edge_ for r in (3.5,)]; far = [(x + (x - c[0])/dist((x, y), c)*17., y + (y - c[1])/dist((x, y), c)*17.) for x, y in edge_]
    for i in range(4):                                                                               # south-west, south and east: grass and the bank
        a, b, p, q, u, v = edge_[i], edge_[i + 1], out[i], out[i + 1], far[i], far[i + 1]
        fit(LAWN, [(*a, .0), (*b, .0), (*q, .0), (*p, .0)], (0, 0, 1)); fit(LAWN, [(*p, .0), (*q, .0), (*v, -9.), (*u, -9.)], (0, 0, 1))
        w = dist(a, b)
        with edge(a, b):
            box(T, 0, .1, .0, w, .25, .14)
    for a, b in ((edge_[4], edge_[5]),): 
        with edge(a, b): quad(S, -dist(a, b)/2, dist(a, b)/2, -9, 0); parapet((-dist(a, b)/2, .1), (dist(a, b)/2, .1), 0.)
    for a, b in ((edge_[0], edge_[11]),):
        with edge(b, a): quad(S, -dist(a, b)/2, dist(a, b)/2, -9, 0); parapet((-dist(a, b)/2, .1), (dist(a, b)/2, .1), 0.)
    for a, b in (((edge_[4][0], edge_[4][1]), far[4]), ((edge_[0]), far[0])):                          # the two ends of the bank
        o = out[4] if a == edge_[4] else out[0]; away = (1, 0, 0) if a == edge_[4] else (0, 1, 0); fit(S, [(*a, 0.), (*o, 0.), (*far[4 if a == edge_[4] else 0], -9.), (*a, -9.)], away)
    for x0, x1, y0, y1 in ((-72, -55, -10, 21), (-25, 6, -62.5, -46.5)):                              # the pools
        lid(LAWN, rect(x0 - 2, x1 + 2, y0 - 2, y1 + 2), .04)
        for a, b in zip(rect(x0, x1, y0, y1), rect(x0, x1, y0, y1)[1:] + rect(x0, x1, y0, y1)[:1]):
            u = abs(b[0] - a[0]) > 1
            with edge(a, b): box(T, 0, .3, .04, dist(a, b) - 1.2*u, .6, .5)
        flat(WATER, x0 + .6, x1 - .6, y0 + .6, y1 - .6, .34)
        for i in range(8):
            for j in range(4):
                x, y = (x0 + (x1 - x0)*(i + .5)/8, y0 + (y1 - y0)*(j + .5)/4) if x1 - x0 > y1 - y0 else (x0 + (x1 - x0)*(j + .5)/4, y0 + (y1 - y0)*(i + .5)/8); box(D, x, y, .34, .14, .14, .2, 'u')
    first = len(m.verts)
    with frame(-66.5, -13.2, -.5):                                                                     # the open book of marble
        box(WHITE, 0, 0, .02, 5.4, 4., .28); box(WHITE, 0, 0, .3, 4.6, 3.2, .25); box(WHITE, 0, .2, .55, 2.6, 1.4, 1.)
        for s in (-1, 1):
            p = [(0, .1, 1.35), (s*2.3, .1, 1.75), (s*2.3, 1.1, 3.6), (0, 1.1, 3.2)]; q = [(x, y + .35, z - .2) for x, y, z in p]
            fit(WHITE, p, (0, -1, .5)); fit(WHITE, q, (0, 1, -.5))
            for i in range(4): a, b = i, (i + 1) % 4; fit(WHITE, [p[a], p[b], q[b], q[a]], tuple(Vector(p[a]) + Vector(p[b]) - Vector((s*2.3, 1.2, 4.95))))
            for i in range(6): t = .16 + i*.13; fit(paint('8f9299'), [(s*u, .1 + t*1. - .02 + (.0), 1.35 + u*.174 + t*1.85 + e) for u, e in ((.25, 0), (2., 0), (2., .06), (.25, .06))], (0, -1, .5))
    for i in range(first, len(m.verts)): x, y, z = m.verts[i]; m.verts[i] = (-66.5 + (x + 66.5)*.72, -13.2 + (y + 13.2)*.72, z*.72)
    back = [(-13, 34.5), (-44, 45), (-92, 53)]                                                         # wall of the road above, with the arcade before it
    for i, (a, b) in enumerate(zip(back, back[1:])):
        w = dist(a, b)
        with edge(b, a):
            with frame(0, 0):
                quad(S, -w/2, w/2, 0, 6.4); quad(S, -w/2, w/2, -9, 0, .01)
                with frame(0, .5, pi): quad(S, -w/2, w/2, -9, 6.4)
                box(T, 0, .25, 6.4, w + .3, .9, .3)
                for x in row(w, round(w/5)): slab(T, x - w/round(w/5)/2 + .3, 0, 0, .5, 6.4, .22); slab(L, x, 0, 5., w/round(w/5) - 1.4, .9, .05)
            with frame(0, -3.6):
                k = round(w/3.1); u = w/k
                for x in row(w, k):
                    arch = bow(x - .85, x + .85, 1.95, .85, 8, .1); archwall(S, x - u/2, x + u/2, 0, 4.1, arch, .02, .3, T, pane_('43362c')); archivolt(T, arch, .02, .2, 0, .1); archbars(BAR, arch, .02, .25, 3, 5)
                    slab(T, x - u/2 + .2, 0, 0, .34, 4.1, .14)
                slab(T, 0, 0, 3.75, w + .1, .35, .24); flat(FL, -w/2, w/2, 0, 3.6, 4.1)
            parapet((-w/2, -3.6), (w/2, -3.6), 4.1, .85)
            for x, a_ in ((-w/2, -pi/2), (w/2, pi/2)):
                with frame(x, -1.8, a_): quad(S, -1.8, 1.8, 0, 4.1)
    for a, z in ((back[0], 1), (back[-1], -1)):
        with frame(*a, atan2(back[0][1] - back[1][1], back[0][0] - back[1][0]) if z > 0 else atan2(back[1][1] - back[2][1], back[1][0] - back[2][0])):
            with frame(0, .25, z*pi/2): quad(S, -.25, .25, -9, 6.4)
