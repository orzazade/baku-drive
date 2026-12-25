"""The Palace of Happiness, built for Murtuza Mukhtarov in 1911-1912: a gothic house on a corner. The gate stands in the cut corner; two round
turrets hold the edges; along both streets gables and open galleries take turns, as in the old floor plan. x runs along the gate, y goes in."""
from base import *

S, T, C = ashlar('dac697'), paint('e0cfa2'), carved('e2d0a4'); L = paint('c3af80'); D = paint('9c8c68'); FR = paint('5a2f23'); G, G2 = pane_('4a5a66'), pane_('748894'); SL, SL2 = paint('94a9b4'), paint('7f95a2'); ZN = paint('b9c3c6'); IN = paint('a99a78')
Z1, Z2 = 7.1, 17.2                                     # the floor of the great rooms; the cornice

def window(x0, x1, z0, z1, n, y=0., cross=(.72,), k=G):
    """A tall window behind stone bars, in a wall opening that is drawn already."""
    quad(k, x0, x1, z0, z1, y); w = (x1 - x0)/n
    for i in range(n):
        a, b = x0 + w*i + .07, x0 + w*(i + 1) - .07
        for p, q in ((a, a + .1), (b - .1, b)): quad(FR, p, q, z0, z1, y - .05)
        for z in (z0 + .06, z1 - .06, *[z0 + (z1 - z0)*c for c in cross]): quad(FR, a, b, z - .06, z + .06, y - .055)
        for c in (.18, .36, .54): quad(FR, a, b, z0 + (z1 - z0)*c - .025, z0 + (z1 - z0)*c + .025, y - .045)
    for i in range(1, n): slab(T, x0 + w*i, y, z0, .17, z1 - z0, .22)

def spire(x, y, z, s=1.):
    """A stone point with leaves."""
    with frame(x, y): turned(T, [(z, .16*s), (z + .5*s, .13*s), (z + .55*s, .3*s), (z + .75*s, .12*s), (z + 1.*s, .26*s), (z + 1.2*s, .1*s), (z + 1.45*s, .2*s), (z + 1.65*s, .08*s), (z + 2.3*s, .01)], 6, cap=False)
def post(x, z0, z1, w=.45, d=.4, y=0.):
    slab(T, x, y, z0, w, z1 - z0, d); slab(T, x, y, z1, w + .2, .22, d + .1); slab(L, x, y, z1 - .5, w + .1, .14, d + .06)
def arcbar(p, q, sag, k=T, r=.07, n=6):
    """A thin bow of stone between two points (x, z) of a front, hanging by `sag`."""
    f = [(p[0] + (q[0] - p[0])*t, -.18, p[1] + (q[1] - p[1])*t - sag*4*t*(1 - t)) for t in steps_(0, 1, n)]
    for a, b in zip(f, f[1:]): beam(k, a, b, r)
def shields(x0, x1, z, h, n):
    """The panel over the big windows: small shields side by side."""
    slab(L, (x0 + x1)/2, 0, z, x1 - x0, h, .07); w = (x1 - x0)/n
    for i in range(n): x = x0 + w*(i + .5); slab(C, x, -.07, z + .12, w*.86, h - .24, .05); slab(T, x, -.12, z + h*.22, w*.5, h*.56, .08)

def gable(w, tip, shoulder, deep, rose_, r, lights, lw):
    """The pointed top of a front: wall, slate roof behind, stone edge with leaves, a round window over small arched ones."""
    zs = Z2 + shoulder; h = tip - zs; p = [(-w/2, Z2), (w/2, Z2), (w/2, zs), (0, tip), (-w/2, zs)]
    m.face(S, *[(x, 0, z) for x, z in p]); m.face(S, *[(x, .5, z) for x, z in p[::-1]])
    for s in (-1, 1):
        fit(T, [(s*w/2, 0, zs), (0, 0, tip), (0, .5, tip), (s*w/2, .5, zs)], (s*.5, 0, 1)); fit(T, [(s*w/2, 0, Z2), (s*w/2, .5, Z2), (s*w/2, .5, zs), (s*w/2, 0, zs)], (s, 0, 0))
        fit(SL, [(s*(w/2 - .1), .5, zs - .3), (0, .5, tip - .5), (0, deep, tip - .5), (s*(w/2 - .1), deep, zs - .3)], (s*.7, 0, 1)); fit(S, [(s*(w/2 - .1), .5, Z2), (s*(w/2 - .1), .5, zs - .3), (s*(w/2 - .1), deep, zs - .3), (s*(w/2 - .1), deep, Z2)], (s, 0, 0))
        bar(T, (s*w/2, .18, zs + .1), (0, .18, tip + .1), .62, .2)
        n = max(3, round(hypot(w/2, h)/1.25))
        for i in range(1, n): t = i/n; ball(T, s*w/2*(1 - t), .05, zs + h*t + .12, .15, 5)
        fit(C, [(s*w*.44, -.03, zs + .05), (s*w*.27, -.03, zs + .05), (s*w*.27, -.03, zs + h*.46 - .25)], (0, -1, 0))
    m.face(S, *[(x, deep, z) for x, z in ((w/2 - .1, Z2), (-w/2 + .1, Z2), (-w/2 + .1, zs - .3), (0, tip - .5), (w/2 - .1, zs - .3))])
    fit(C, [(-w*.13, -.04, tip - h*.3), (w*.13, -.04, tip - h*.3), (0, -.04, tip - .12)], (0, -1, 0)); spire(0, .15, tip, 1.)
    for q, k, y in ((r + .32, L, -.03), (r, G2, -.06)): m.face(k, *[(q*cos(tau*i/20), y, rose_ + q*sin(tau*i/20)) for i in range(20)])
    strip(T, *[[(-q*cos(tau*i/20), rose_ + q*sin(tau*i/20)) for i in range(21)] for q in (r, r + .2)], 0, .2)
    for i in range(6): a, b = tau*(i/6 + .25), tau*(i/6 + .25 + 1/3); beam(T, (r*cos(a), -.1, rose_ + r*sin(a)), (r*cos(b), -.1, rose_ + r*sin(b)), .025, 3)
    n = lights; big = bow(-lw - .3, lw + .3, Z2 + .45, rose_ - Z2 + r*.6, 14, .1); strip(T, big, wider(big, .2), 0, .14)
    for i in range(n):
        u = 2*lw/n; x = -lw + u*(i + .5); q = Z2 + .3 + (.35 if n == 3 and i == 1 else 0) + .55; a = bow(x - u*.38, x + u*.38, q, u*.38, 8, 0); filled(G2, a, Z2 + .3, -.05); archivolt(T, a, Z2 + .3, u*.1, 0, .12)

def cornice(w, z=Z2 - .75):
    slab(L, 0, 0, z, w, .2, .12); slab(T, 0, 0, z + .2, w, .35, .22); slab(T, 0, 0, z + .55, w + .3, .2, .36)

def cellar(x0, x1, n):
    for i in range(n): x = x0 + (x1 - x0)*(i + .5)/n; quad(pane_('2c2f33'), x - .24, x + .24, .25, 1.0, -.27); slab(T, x, -.25, 1.0, .62, .1, .05)

def gable_bay(w):
    """One closed part of a wing: an arched window below, a great window of three lights, the shields, the gable."""
    a = bow(-1.1, 1.1, 4.1, 1.1, 14, .05); archwall(S, -w/2, w/2, -3, Z1, a, 1.75, .45, T, G); archivolt(T, a, 1.75, .22, 0, .16); archbars(FR, a, 1.75, .4, 3, 4)
    hood = [(-1.45, 3.9)] + wider(a, .35)[1:6] + [(-.35, 6.0), (0, 6.9), (.35, 6.0)] + wider(a, .35)[9:-1] + [(1.45, 3.9)]
    strip(T, hood, [(x*1.1, z + .18) for x, z in hood], 0, .26); spire(0, -.2, 6.6, .75)
    for s in (-1, 1): ball(T, s*.75, -.2, 5.75, .14, 5); ball(T, s*1.1, -.2, 5.3, .14, 5); slab(L, s*1.45, 0, 3.55, .3, .35, .3)
    q = w*.29; hole(S, -w/2, w/2, Z1, 13.75, -q, q, 8.9, 13.6, .4, T, None); quad(S, -w/2, w/2, 13.75, Z2); window(-q, q, 8.9, 13.6, 3, .4)
    slab(C, 0, 0, 7.75, 2*q + .2, 1.0, .12); slab(T, 0, 0, 8.72, 2*q + .5, .18, .25); shields(-q, q, 13.95, 1.9, 3)
    slab(S, 0, 0, -3, w, 4.35, .25); slab(T, 0, 0, 1.35, w, .14, .32); cellar(-1.2, 1.2, 3)
    slab(T, 0, 0, Z1 - .25, w, .25, .22); cornice(w)
    gable(w - .3, 24.4, 1.5, 7., 19.9, .72, 3, 1.15)
    for s in (-1, 1): x = s*(w/2 - .22); post(x, 2.6, 21.9, .4, .36); arcbar((x, 21.6), (s*w*.2, 22.3), .7); post(x, Z1 - .8, Z1 + .4, .55, .5)

def gallery(w, n):
    """The open part of a wing: plain windows below, pointed double arches before a deep gallery, a low storey under the roof."""
    u = w/n; dp = 2.2
    for i in range(n):
        x = -w/2 + u*(i + .5); hole(S, x - u/2, x + u/2, -3, Z1, x - u*.27, x + u*.27, 1.85, 5.4, .4, T, None); window(x - u*.27, x + u*.27, 1.85, 5.4, 2, .4, (.7,)); slab(T, x, 0, 1.68, u*.54 + .4, .17, .2); cellar(x - .6, x + .6, 2)
        for s in (-1, 1):                                                                              # the double arch with its thin post
            a = bow(x + s*u/4 - u*.25 + (.28 if s < 0 else .1), x + s*u/4 + u*.25 - (.28 if s > 0 else .1), 13.0, 1.9, 10, .9)
            archwall(T, x if s > 0 else x - u/2, x + u/2 if s > 0 else x, Z1, 15.6, a, Z1 + .02, .32, T, floor=False); archivolt(T, a, 12.6, .1, 0, .08, False)
            with frame(x, .32, pi): archwall(IN, *((-u/2, 0) if s > 0 else (0, u/2)), Z1, 15.6, [(x - p, z) for p, z in a[::-1]], Z1 + .02, .0001, IN, floor=False)
        for q, r in ((14.95, .27), (14.45, .16)): strip(T, *[[(x - e*cos(tau*k/10), q + e*sin(tau*k/10)) for k in range(11)] for e in (r, r + .08)], 0, .07)
        with frame(x, 0): turned(L, [(Z1 + 1.2, .16), (12.5, .13), (12.55, .24), (12.9, .26)], 8, cap=False)
        box(C, x, .1, Z1, u - .5, .16, 1.15); box(T, x, .1, Z1 + 1.15, u - .4, .3, .14)
        quad(IN, x - u/2, x + u/2, Z1, 15.6, dp); window(x - u*.28, x + u*.28, Z1 + .3, 12.4, 2, dp - .06, (.68,), G2)
    flat(L, -w/2, w/2, 0, dp, Z1); m.face(IN, (-w/2, dp, 15.6), (w/2, dp, 15.6), (w/2, 0, 15.6), (-w/2, 0, 15.6))
    for x, o in ((-w/2, 1), (w/2, -1)): fit(IN, [(x, 0, Z1), (x, dp, Z1), (x, dp, 15.6), (x, 0, 15.6)], (o, 0, 0))
    quad(S, -w/2, w/2, 15.6, Z2); slab(S, 0, 0, -3, w, 4.35, .25); slab(T, 0, 0, 1.35, w, .14, .32); slab(T, 0, 0, Z1 - .25, w, .25, .22); cornice(w)
    for i in range(1, n): x = -w/2 + u*i; post(x, 5.8, Z2 + .3, .42, .34); spire(x, -.15, Z2 + .45, .9); slab(L, x, 0, 5.5, .5, .3, .3)
    v = w/3
    for i in range(3):                                                                                 # under the roof
        x = -w/2 + v*(i + .5); q = min(.95, v*.4); hole(S, x - v/2, x + v/2, Z2, 20.6, x - q, x + q, 18.1, 20.1, .2, T, None, .9); window(x - q, x + q, 18.1, 20.1, 3, 1.1, (.6,))
    flat(T, -w/2, w/2, 0, .9, Z2); slab(ZN, 0, .9, 20.6, w, .22, .45)

def turret(x, y, a):
    """A corner turret: it grows out of the wall on a carved foot and ends in a slate onion."""
    with frame(x, y, a):
        with frame(0, .1):
            R = 1.65
            pass
            with frame(0, 0, pi/8): turned(S, [(-3, 1.4), (5.2, 1.4)], 8, cap=False); turned(T, [(1.35, 1.52), (1.5, 1.52)], 8, cap=False)
            turned(lambda i: (L, T, C, T, S)[i], [(4.7, 1.1), (6.3, R - .1), (6.45, R + .1), (6.95, R + .1), (7.2, R + .22), (7.45, R)], 8, cap=False)
            with frame(0, -1.3*cos(pi/8) ):
                pass
            for i in range(8):
                with frame(0, 0, tau*i/8 + pi/8*0):
                    d = R*cos(pi/8); w = 2*R*sin(pi/8)
                    with frame(0, 0, pi/8): pass
                    with frame(0, 0, tau/16):
                        with frame(0, -d):
                            quad(S, -w/2, w/2, 7.45, 19.0); q = w/2 - .16
                            if i in (6, 7, 0, 1) or True:
                                slab(C, 0, 0, 7.75, 2*q, 1.15, .06); window(-q, q, 9.15, 13.4, 1, -.03, (.72,), G2); slab(T, 0, 0, 13.5, w, .28, .14); window(-q, q, 13.95, 15.9, 1, -.03, (), G2)
                                slab(C, 0, 0, 16.2, 2*q, 1.9, .06); slab(L, 0, 0, 17.0, w, .12, .09)
                            slab(T, 0, 0, 18.45, w + .1, .3, .2); slab(C, 0, -.02, 18.75, w, .95, .08); slab(T, 0, 0, 19.7, w + .1, .14, .16)
                    with frame(0, 0, tau/16*0): 
                        with frame(0, -R): spire(0, -.02, 19.3, .75); rod(T, (0, 0, 7.45), (0, 0, 19.3), .1, 6)
            turned(SL, [(18.95, 1.55), (19.6, 1.85), (20.3, 1.75), (20.95, 1.32), (21.45, .8), (21.8, .44)], 16, cap=False)
            turned(ZN, [(21.7, .4), (22.6, .34), (22.65, .6), (22.9, .62), (23.2, .4), (23.6, .14), (25.6, .05), (25.62, .13), (25.8, .02)], 8, cap=False)
        a_ = bow(-.34, .34, 3.7, .4, 8, .1)
        with frame(0, 0.35 - 1.3*cos(pi/8) + .0):
            pass
        with frame(0, .1):
            with frame(0, -1.4*cos(pi/8)): filled(G, a_, 1.9, -.03); archivolt(T, a_, 1.9, .12, 0, .1); archbars(FR, a_, 1.9, -.05, 2, 4)

def gate(w):
    """The front in the cut corner: the round door under a pointed hood, the pierced rail, the window of four lights, the rose and the high gable."""
    a = bow(-3.3, 3.3, 3.95, 3.1, 22, 0.); archwall(S, -w/2, w/2, -3, Z1 + .4, a, 1.0, 1.0, T, None); q = 2.2
    for i in range(4): o = wider(a, .0 - .22*i) if i else a; archivolt(T if i % 2 else L, wider(a, -.24*(i + 1)), 1.0, .24, 1.0, .85 - .24*i)
    archivolt(T, a, 1.0, .34, 0, .2)
    f = wider(a, -.96); y = .93; filled(FR, f, 1.0, y); r = f[-1][0]
    for x0, x1, z0, z1 in ((-r + .12, -.95, 1.5, 3.3), (.95, r - .12, 1.5, 3.3)): quad(G, x0, x1, z0, z1, y - .04); bars(FR, x0, x1, z0, z1, y - .07, 3, 5, .05)
    for x0, x1, z1 in ((-1.75, -.95, 4.95), (-.82, .82, 5.75), (.95, 1.75, 4.95)): quad(G, x0, x1, 3.75, z1, y - .04); bars(FR, x0, x1, 3.75, z1, y - .07, 2 if x1 - x0 < 1 else 6, 4, .05)
    slab(T, 0, y, 3.35, 2*r, .32, .25)
    for x in row(2*r, 11): slab(T, x, y, 3.67, .16, .2, .2)
    for x in (-.88, .88): slab(T, x, y, 1.0, .16, 4.2, .16)
    for s in (-1, 1): quad(wood, s*.4 - .37, s*.4 + .37, 1.0, 3.1, y - .1); quad(paint('7d4a30'), s*.4 - .25, s*.4 + .25, 1.25, 2.85, y - .13)
    # the pointed hood with leaves
    h = [(-3.72, 4.0), (-3.6, 5.0), (-3.1, 6.05), (-2.25, 6.9), (-1.15, 7.45), (-.4, 8.15), (0, 9.3), (.4, 8.15), (1.15, 7.45), (2.25, 6.9), (3.1, 6.05), (3.6, 5.0), (3.72, 4.0)]
    strip(T, h, [(x*1.06, z + .24) for x, z in h], 0, .38)
    for x, z in h[1:6] + h[7:-1]: ball(T, x*1.1, -.3, z + .22, .17, 6)
    spire(0, -.3, 9.2, 1.1)
    quad(S, -w/2, w/2, Z1 + .4, 9.75)
    for s in (-1, 1):                                                                                   # rail of pierced stone on both sides of the point
        slab(C, s*1.95, 0, 8.15, 3.1, 1.4, .3)
        for x in (s*.95, s*1.95, s*2.95):
            for e in (-1, 1): arcbar((x, 9.4), (x + e*.45, 8.3), -.25, T, .06, 4)
        post(s*3.75, 6.9, 9.8, .55, .42); slab(L, s*3.62, 0, 3.6, .6, .4, .4); slab(T, s*3.62, 0, 1., .5, 2.6, .3); slab(gold, s*4.6, 0, 2.2, .9, 1.25, .05); slab(paint('b9a06a'), s*4.6, -.05, 2.3, .74, 1.05, .02)
        slab(metal, s*4.55, 0, 4.35, .1, .1, .7); box(pane_('c9d0cf'), s*4.55, -.65, 4.45, .32, .32, .6); box(metal, s*4.55, -.65, 5.05, .42, .42, .12)
    slab(T, 0, 0, 9.62, 7.9, .2, .42)
    hole(S, -w/2, w/2, 9.75, 14.4, -q, q, 9.8, 14.25, .4, T, None); quad(S, -w/2, w/2, 14.4, Z2); window(-q, q, 9.8, 14.25, 4, .4, (.68,))
    shields(-q, q, 14.7, 1.8, 4); cornice(w)
    slab(S, 0, 0, -3, w, 4., .0 + .02)
    for s in (-1, 1): 
        with frame(s*3.7, -.12): turned(T, [(9.7, .34), (10.3, .34), (10.5, .2), (16.2, .2), (16.4, .4), (16.9, .42)], 10, cap=False)
    gable(w - .5, 26.4, 1.7, 9.5, 20.35, 1.05, 4, 2.1)
    for s in (-1, 1):                                                                                  # the open stone frame before the gable
        x = s*3.75; post(x, Z2, 23.4, .4, .3); post(x, 23.4, 26.7, .32, .3); slab(T, s*2.7, 0, 23.3, 2.1, .2, .28); arcbar((x, 26.4), (0, 27.0), .55, T, .1, 8)
        for i in range(1, 4): xx = s*(3.75 - i*.8); rod(T, (xx, -.15, 23.4), (xx, -.15, 25.95 - .1*(2 - abs(i - 2))), .05, 5)
    slab(T, 0, 0, 22.6, .42, 5.2, .5); slab(L, 0, 0, 21.9, .5, .7, .35); box(T, 0, -.2, 27.8, .8, .7, .3); spire(0, -.2, 28.1, 1.1)
    for i in range(6): box(L, 0, -.5 - .36*i, -3, 7.6 + .5*i, 1.3, 3 + .98 - .165*i - (.02 if i else 0), 'u')
    box(L, 0, .4, -3, 5.4, 1.4, 3.99, 'u')
    for s in (-1, 1):
        with frame(s*2.3, -.75): turned(L, [(.95, .22), (1.3, .36), (1.35, .3)], 8); turned(paint('4d6b3a'), [(1.35, .28), (1.6, .34), (1.8, .02)], 7, cap=False)

def lantern(x, y, foot):
    """The eight-sided look-out over the stairs, all in blue-grey metal, up to the thin open spire."""
    with frame(x, y, pi/8):
        def tier(r, z0, z1, n, rail):
            w = 2*r*sin(pi/8); d = r*cos(pi/8)
            for i in range(8):
                with frame(0, 0, tau*i/8 + pi/8):
                    with frame(0, -d):
                        quad(ZN, -w/2, w/2, z0, z1)
                        for u in row(w*.84, n): a = bow(u - w*.36/n, u + w*.36/n, z1 - .75 - .1/n, .5, 6, .6); filled(G, a, z0 + .35, -.03); archivolt(ZN, a, z0 + .35, .07, 0, .08)
                        slab(ZN, 0, 0, z1 - .15, w + .3, .2, .35); slab(SL2, 0, 0, z1 + .05, w + .5, .16, .55)
                        if rail:
                            box(ZN, 0, -.4, z1 + 1.15, w + .3, .1, .1); box(ZN, 0, -.4, z1 + .25, w + .3, .1, .08)
                            for u in row(w, 3):
                                for e in (-1, 1): beam(ZN, (u - e*w/6, -.4, z1 + .3), (u + e*w/6, -.4, z1 + 1.15), .04, 3)
                with frame(0, 0, tau*i/8):
                    with frame(0, -r): rod(ZN, (0, -.05, z0), (0, -.05, z1), .13, 6)
                    if rail:
                        with frame(0, -r - .42): rod(ZN, (0, 0, z1 + .1), (0, 0, z1 + 1.9), .06, 5); ball(ZN, 0, 0, z1 + 1.85, .12, 5)
        tier(3.4, foot, foot + 3.7, 2, True); z = foot + 3.9
        turned(SL, [(z, 3.7), (z + .5, 2.5)], 8, cap=False); tier(2.4, z + .3, z + 2., 1, True); turned(SL, [(z + 2.2, 2.6), (z + 2.9, 1.7)], 8, cap=False); tier(1.55, z + 2.7, z + 4., 1, False)
        turned(SL, [(z + 4.2, 1.9), (z + 4.8, 1.2), (z + 5.3, .95)], 8)
        for i in range(8):
            with frame(0, 0, tau*i/8):
                with frame(0, -.85): rod(ZN, (0, 0, z + 5.2), (0, 0, z + 7.2), .08, 5); ball(ZN, 0, 0, z + 7.6, .1, 5)
        turned(ZN, [(z + 7., 1.0), (z + 7.3, 1.0), (z + 7.6, .6), (z + 8.8, .1)], 8, cap=False); rod(ZN, (0, 0, z + 8.6), (0, 0, z + 11.2), .045, 5)
        for s in (-1, 1): rod(ZN, (s*.6, 0, z + 7.2), (s*.6, 0, z + 10.4), .03, 4)

def rear(a, b, z=20.6):
    """A plain side to the yard."""
    with edge(a, b):
        w = dist(a, b); quad(S, -w/2, w/2, -3, z); slab(T, 0, 0, z - .3, w, .3, .2); n = max(1, round(w/3.4))
        if w < 4: return
        for x in row(w, n):
            for c, h in ((1.6, 2.6), (8.2, 3.4), (13.4, 2.4), (17.5, 1.7)): slab(T, x, 0, c - .15, 1.7, h + .3, .06); window(x - .7, x + .7, c, c + h, 2, -.08, (.7,))

def side(w):
    """The bit of wall beside a turret."""
    quad(S, -w/2, w/2, -3, 18.5); slab(S, 0, 0, -3, w, 4.35, .25); slab(T, 0, 0, Z1 - .25, w, .25, .22); cornice(w)

def build(ring):
    A, G_, F, E, D_, C_, B = ring; w = dist(B, A)
    with edge(B, A): gate(w)
    L1 = dist(A, G_); parts = [('t', 2.1), ('g', 5.5), ('o', 12.6), ('g', 5.3), ('o', 12.2), ('g', 5.8)]; f = L1/sum(q for _, q in parts)
    with edge(A, G_):
        x = -L1/2
        for k, q in parts:
            q *= f
            with frame(x + q/2, 0): side(q) if k == 't' else gable_bay(q) if k == 'g' else gallery(q, 3)
            x += q
    L2 = dist(C_, B); 
    with edge(C_, B):
        x = -L2/2; parts = [('p', .9), ('o', 7.2), ('g', 5.4), ('t', 2.1)]; f = L2/sum(q for _, q in parts)
        for k, q in parts:
            q *= f
            with frame(x + q/2, 0):
                if k == 'p': quad(S, -q/2, q/2, -3, Z2); cornice(q); slab(S, 0, 0, -3, q, 4.35, .25); post(0, 1.5, 21.3, .5, .3)
                elif k == 't': side(q)
                elif k == 'g': gable_bay(q)
                else: gallery(q, 2)
            x += q
    for p, q in ((G_, F), (F, E), (E, D_), (D_, C_)): rear(p, q)
    u = Vector((A[0] - B[0], A[1] - B[1])).normalized(); lw, ln = atan2(G_[1] - A[1], G_[0] - A[0]), atan2(B[1] - C_[1], B[0] - C_[0])
    p, q = f_(A, G_), f_(B, C_); turret(A[0] + 1.05*p[0], A[1] + 1.05*p[1], lw*.55); turret(B[0] + 1.05*q[0], B[1] + 1.05*q[1], ln*.55)
    # roofs: flat behind the low storey, steep slates over the corner up to the look-out
    cx, cy = (A[0] + B[0])/2, A[1] + 8.8; foot = 25.6
    pw = (A[0] + 8.2*f_(A, G_)[0], A[1] + 8.2*f_(A, G_)[1]); pn = (B[0] + 8.2*f_(B, C_)[0], B[1] + 8.2*f_(B, C_)[1]); base = [B, A, pw, (cx + 4.8, cy + 7.5), (cx - 4.8, cy + 7.5), pn]
    flat_ = [pw, G_, F, E, D_, C_, pn, (cx - 4.5, cy + 3.), (cx + 4.5, cy + 3.)]; lid(ZN, flat_, 20.58); lid(L, flat_, 20.5, True)
    for a, b in ((flat_[6], flat_[7]), (flat_[7], flat_[8]), (flat_[8], flat_[0])):
        with edge(a, b): quad(ZN, -dist(a, b)/2, dist(a, b)/2, Z2, 20.58)
    def reach(p, t):
        d = (cos(t), sin(t)); best = 99
        for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
            ex, ey = x1 - x0, y1 - y0; det = d[0]*-ey + ex*d[1]
            if abs(det) < 1e-9: continue
            bx, by = x0 - cx, y0 - cy; s = (bx*-ey + ex*by)/det; r = (d[0]*by - d[1]*bx)/det
            if s > 0 and -1e-6 <= r <= 1 + 1e-6: best = min(best, s)
        return best
    n = 48; octo = [(cx + 3.45*cos(tau*i/8), cy + 3.45*sin(tau*i/8)) for i in range(8)]; rim = [(cos(tau*i/n), sin(tau*i/n), reach(base, tau*i/n) - .5, reach(octo, tau*i/n)) for i in range(n)]
    for i in range(n):
        p, q = rim[i], rim[(i + 1) % n]
        for t in range(3):
            def at(e, t): r = e[2] + (e[3] - e[2])*t/3; return (cx + e[0]*r, cy + e[1]*r, 18.3 + (foot + .1 - 18.3)*(t/3)**.9)
            fit(SL if t % 2 else SL2, [at(p, t), at(q, t), at(q, t + 1), at(p, t + 1)], (p[0], p[1], .8))
    lantern(cx, cy, foot)
    for i, (x, y, z) in enumerate(m.verts):                                                              # the photos ask for a house a sixth higher than first drawn
        if z > 1: m.verts[i] = (x, y, 1 + (z - 1)*1.16)

def f_(a, b): d = dist(a, b); return ((b[0] - a[0])/d, (b[1] - a[1])/d)
