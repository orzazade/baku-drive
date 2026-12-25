"""What the house stands on: the shops on the avenue, the garden on the roof of the garages, the ramp beside the end wall."""
import numpy as np
import bodies as bd, curtain as cw
from tower import *
import tower

EAST, SOUTH, DECK, RAMP = 79.3, -4.3, 8.57, 59.
HEDGE, LAWN, WOOD = (.050, .075, .020), (.085, .105, .035), (.10, .05, .03)
XY = lambda L: np.array([(VC - v, u - UC) for u, v in L])


def shops():
    """Two storeys of glass behind pillars, a pale ledge above."""
    f = Front(0., 'W'); D = -1.5; x = np.arange(1.2, LONG - 1., 1.52); f.box('HeroPlaster', LIGHT, -.05, LONG + .05, -1., .45, Z0 - .62, Z0 - .02, 0)
    f.box('HeroTile', SHADE, .05, LONG - .05, D - .5, D + .12, -3, .32); f.box('HeroTile', SHADE, .06, LONG - .06, D - .4, D + .30, Z0 - 1.1, Z0 - .60)
    doors = {5, 6, 19, 20, 33, 34, 42}; signs = ((3, 8, (.06, .20, .09)), (9, 16, (.12, .12, .13)), (17, 23, (.07, .22, .10)), (30, 37, (.05, .09, .20)), (40, 44, (.30, .28, .25)))
    for i, (a, b) in enumerate(zip(x[:-1], x[1:])):
        z = .32 if i not in doors else .06; f.window(a, b, z, 3.0, D + .16, cols=(), kind='room' if i % 5 else 'bare', tone=.95, frame=.05); f.window(a, b, 4.3, Z0 - 1.1, D + .16, cols=(), kind='bare' if i % 3 == 0 else 'room', tone=1., frame=.05)
        if i in doors: f.box('HeroSteel', (.5, .5, .5), b - .26, b - .22, D + .22, D + .27, .7, 1.8)
    f.box('HeroTile', SHADE, .07, LONG - .07, D - .4, D + .14, 2.98, 4.32)
    for i, j, tone in signs: f.box('HeroRail', tone, x[i] + .1, x[j] - .1, D + .1, D + .34, 3.12, 4.18, 0)
    for a, w, tone in ((0., 1.235, GREY), (9.4, .9, GREY), (16.2, 1.1, BROWN), (24.4, 1.1, GREY), (32.3, 1.1, GREY), (40.2, .9, BROWN), (45.7, 1.1, GREY), (57.2, 1.1, BROWN), (65.8, 1.1, GREY), (LONG - 1.25, 1.25, GREY)): f.box('HeroTile', tone, a, a + w, D - .4, -.06, -3, Z0 - .6, .02)
    put('HeroConcrete', (.30, .29, .27), -1.2, .5, .2, LONG - .2, -3, .16); put('HeroConcrete', (.30, .29, .27), .5, 1.55, .2, LONG - .2, -3, .165)          # one step up to the shops
    put('HeroTile', GREY, 1.9, DEPTH, .10, LONG - .10, -3, Z0 - .2, 0)
    n = Front(LONG, 'N')
    for a in np.arange(26., 74., 8.): n.box('HeroSteel', (.16, .17, .18), a, a + 4.4, -.4, .03, -.3, 3.4, .1); [n.box('HeroSteel', (.12, .13, .14), a + .05, a + 4.35, .0, .05, z, z + .04) for z in np.arange(.3, 3.3, .45)]
    e = Front(EAST, 'E')
    for a in np.arange(4., 66., 9.): e.box('HeroSteel', (.16, .17, .18), a, a + 4.4, -.4, .03, -.3, 3.4, .1); [e.box('HeroSteel', (.12, .13, .14), a + .05, a + 4.35, .0, .05, z, z + .04) for z in np.arange(.3, 3.3, .45)]
    for a in np.arange(9.2, 66., 9.): e.box('HeroConcrete', (.25, .25, .24), a + .4, a + 2.9, -.1, .035, 5., 6.2)


def garages():
    """The closed body under the garden and the second wing, and the ramp."""
    put('HeroTile', GREY, DEPTH - .3, EAST, .02, LONG, -3, Z0 - .02, 0); put('HeroTile', GREY, RAMP, EAST, SOUTH, .02, -3, Z0 - .02, 0)
    bd.prism(XY([(DEPTH + .02, -.04), (EAST - .35, -.04), (EAST - .35, LONG - .02), (DEPTH + .02, LONG - .02)]), Z0 - .3, DECK, 'HeroPave', (.66, .63, .55)); bd.prism(XY([(RAMP, SOUTH + .3), (EAST - .35, SOUTH + .3), (EAST - .35, -.04), (RAMP, -.04)]), Z0 - .3, DECK, 'HeroPave', (.66, .63, .55))
    bd.prism(XY([(0, SOUTH + .3), (RAMP + .02, SOUTH + .3), (RAMP + .02, -.06), (0, -.06)]), -3., [.02, DECK - .01, DECK - .01, .02], 'HeroPave', (.45, .45, .43))
    s = lambda u: .02 + (DECK - .03)*np.clip(u/RAMP, 0, 1); u = np.linspace(0, RAMP, 13); y = lambda v: VC - v
    for p, q in zip(u[:-1], u[1:]):                                       # the wall along the ramp climbs with it
        c = [(p, SOUTH, -3), (q, SOUTH, -3), (q, SOUTH + .3, -3), (p, SOUTH + .3, -3), (p, SOUTH, s(p) + 1.), (q, SOUTH, s(q) + 1.), (q, SOUTH + .3, s(q) + 1.), (p, SOUTH + .3, s(p) + 1.)]; bd.hexa([[(y(v), a - UC, z) for a, v, z in c]], 'HeroPlaster', np.asarray(CREAM)*.9)
    for u0, u1, v0, v1 in ((RAMP, EAST, SOUTH, SOUTH + .3), (EAST - .35, EAST, SOUTH + .3, LONG)): put('HeroTile', SHADE, u0, u1, v0, v1, Z0 - .02, DECK + .95)
    put('HeroTile', SHADE, DEPTH + .1, RAMP, -.06, .28, Z0 - .02, DECK + .55)


def hedge(p, q, wide=.75, high=.7, z=DECK, tone=HEDGE):
    """A clipped hedge from p to q (u, v): a body with a soft, uneven skin."""
    a, b = XY([p, q]); L = np.linalg.norm(b - a); t = (b - a)/L; s = np.array([-t[1], t[0]]); r = tower.dice; n = max(3, round(L/.42)); w = wide/2
    prof = np.array([(-w, -.05), (-w, high*.45), (-w*.93, high*.85), (-w*.6, high), (0, high*1.03), (w*.6, high), (w*.93, high*.85), (w, high*.45), (w, -.05)]); m = len(prof); k = r.normal(0, .032, (n + 1, m, 3)); x = np.linspace(-.05, L + .05, n + 1)[:, None] + k[..., 0]; o = prof[None, :, 0] + k[..., 1]; h = prof[None, :, 1] + k[..., 2]*(prof[:, 1] > 0)
    G = np.dstack([a[0] + t[0]*x + s[0]*o, a[1] + t[1]*x + s[1]*o, z + h]); c = np.array([a + (b - a)*i/n for i in range(n + 1)]); V = G.reshape(-1, 3); N = V - np.repeat(np.column_stack([c, np.full(n + 1, z + high*.35)]), m, 0); N = N/np.linalg.norm(N, axis=1)[:, None]
    i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing='ij'); f = (i*m + j).ravel(); F = np.concatenate([np.stack([f, f + 1, f + m + 1], 1), np.stack([f, f + m + 1, f + m], 1)]); e = np.array([[0, k + 1, k] for k in range(1, m - 1)]); F = np.concatenate([F, e, n*m + e[:, ::-1]])
    P = V[F]; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); F = np.where(((g*N[F].sum(1)).sum(1) < 0)[:, None], F[:, ::-1], F); cw.lay('HeroGreen', V, N, F, np.zeros((len(V), 2)), np.asarray(tone)*r.uniform(.62, 1.4, (len(V), 1)))


def bush(u, v, z, r, tone=HEDGE, squash=.85):
    i, j = np.meshgrid(np.linspace(0, np.pi, 9), np.linspace(0, 2*np.pi, 14), indexing='ij'); d = tower.dice; k = r*(1 + d.normal(0, .07, i.shape)); k[:, -1] = k[:, 0]; k[0], k[-1] = r, r; x, y = XY([(u, v)])[0]
    G = np.stack([x + k*np.sin(i)*np.cos(j), y + k*np.sin(i)*np.sin(j), z + r*squash*.75 + k*squash*np.cos(i)], -1); N = G - [x, y, z + r*squash*.75]; N = N/np.linalg.norm(N, axis=-1, keepdims=True); n = G.shape[1]; a = (np.arange(8)[:, None]*n + np.arange(n - 1)).ravel(); F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])
    P = G.reshape(-1, 3); q = P[F]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = F[np.linalg.norm(c, axis=1) > 1e-7]; C = np.asarray(tone)*d.uniform(.7, 1.35, (len(P), 1)); cw.lay('HeroGreen', P, N.reshape(-1, 3), F, np.zeros((len(P), 2)), C)


def bed(L, open_=(), high=.62):
    """A raised bed: a low wall of pale blocks, lawn, a hedge along the edges that are not in open_."""
    bd.prism(XY(L), DECK - .1, DECK + high, 'HeroPave', (.62, .59, .49)); c = np.mean(L, 0); q = np.asarray(L, float); n = len(q); a = .5*np.sum(q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]); I = []
    for i in range(n):                                                    # the outline drawn in by the width of the wall
        p, e0, e1 = q[i], q[i] - q[i - 1], q[(i + 1) % n] - q[i]; m0, m1 = [np.array([-e[1], e[0]])/np.linalg.norm(e)*np.sign(a) for e in (e0, e1)]; b = m0 + m1; b = b/np.linalg.norm(b); I.append((b/max(b@m0, .35)))
    I = np.array(I); bd.prism(XY(q + .22*I), DECK, DECK + high + .06, 'HeroGreen', LAWN, sides=None)
    for i in range(n):
        if i not in open_: hedge(q[i] + .62*I[i], q[(i + 1) % n] + .62*I[(i + 1) % n], z=DECK + high)


def sail(C, low=.35):
    """A white cloth between four masts: edges drawn in, two corners high and two low."""
    C = np.array([(*XY([c[:2]])[0], DECK + c[2]) for c in C]); s, t = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 11), indexing='ij'); bend = lambda x, y: x + .13*4*y*(1 - y)*(1 - 2*x); a, b = bend(s, t), bend(t, s); G = (1 - a)[..., None]*(1 - b)[..., None]*C[0] + a[..., None]*(1 - b)[..., None]*C[1] + a[..., None]*b[..., None]*C[2] + (1 - a)[..., None]*b[..., None]*C[3]
    bd.surface(G, 'HeroSail', (.66, .65, .60)); bd.surface(G - [0, 0, .04], 'HeroSail', (.55, .55, .52), (0, 0, -1.))
    for e in (G[0], G[-1], G[:, 0], G[:, -1]): bd.bars(e[:-1] - [0, 0, .02], e[1:] - [0, 0, .02], .06, .06, 'HeroSail', (.62, .61, .57))
    for c in C: o = c - C.mean(0); o[2] = 0; o = o/np.linalg.norm(o)*.45; bd.bars([(*(c + o)[:2], DECK - .05)], [c + [0, 0, .12] + o*.05], .13, .13, 'HeroSteel', (.62, .62, .62))


def garden():
    """Beds, paths, three white sails, a play yard, the small football field in its cage."""
    bed([(40.5, 41.5), (50.4, 34.8), (53.8, 34.8), (53.8, 21.), (47.5, 21.), (47.5, 17.5), (50.5, 14.5), (58.5, 19.5), (58.5, 47.5), (40.5, 47.5)]); bed([(31.8, 8.5), (34.9, 6.3), (48.5, 7.), (48.5, 13.), (45.1, 15.7), (44.7, 21.), (38.3, 21.5), (38.3, 34.4), (31.5, 37.7)]); bed([(31., 39.6), (37., 41.7), (37.6, 47.5), (31., 47.5)])
    bed([(41.8, 24.), (48., 24.), (48., 30.8), (41.8, 30.8)], open_=(0, 1, 2, 3), high=.38); put('HeroPlaster', (.60, .57, .48), 44., 45.8, 26.5, 28.3, DECK, DECK + .95); bush(44.9, 27.4, DECK + .9, .8)
    L = [(60., 9.4), (71.2, 9.4), (72.4, 10.6), (72.4, 18.5), (60., 18.5)]; bd.prism(XY(L), DECK - .05, DECK + .05, 'HeroConcrete', (.13, .15, .15))          # play yard
    for p, q in zip(L, L[1:]): hedge(p, q, high=.95)
    for u, v in ((69.3, 16.), (66., 12.)):
        put('HeroConcrete', WOOD, u + .02, u + 1.58, v + .02, v + 1.58, DECK + 1.25, DECK + 1.35)
        for a in (0, 1.5):
            for b in (0, 1.5): put('HeroConcrete', WOOD, u + a, u + a + .1, v + b, v + b + .1, DECK, DECK + 2.7)
        put('HeroConcrete', WOOD, u - .15, u + 1.75, v - .15, v + 1.75, DECK + 2.7, DECK + 2.82); put('HeroConcrete', WOOD, u + .3, u + 1.3, v + .3, v + 1.3, DECK + 2.82, DECK + 3.1)
    sail([(38.2, 40.6, 3.4), (45.2, 42.8, 2.5), (44.8, 47., 3.5), (38., 47., 2.5)]); sail([(50.8, 12.4, 2.6), (56.5, 9.6, 3.9), (65., 13.8, 2.6), (56., 16.4, 4.4)]); sail([(38.6, 10.3, 3.5), (46., 10.5, 2.5), (46., 14.9, 3.5), (38.7, 14.6, 2.5)])
    a, b, c, d = 62., 77.6, 24.4, 44.; put('HeroConcrete', (.055, .11, .035), a, b, c, d, DECK - .05, DECK + .04, 0); T = (.035, .11, .07)
    for u in np.linspace(a, b, 8):
        for v in (c, d): put('HeroSteel', T, u - .04, u + .04, v - .04, v + .04, DECK, DECK + 5.)
    for v in np.linspace(c, d, 9)[1:-1]:
        for u in (a, b): put('HeroSteel', T, u - .04, u + .04, v - .04, v + .04, DECK, DECK + 5.)
    for h in (1.2, 2.5, 3.8, 5.):
        for v in (c, d): put('HeroSteel', T, a, b, v - .025, v + .025, DECK + h - .025, DECK + h + .025)
        for u in (a, b): put('HeroSteel', T, u - .025, u + .025, c, d, DECK + h - .025, DECK + h + .025)
    s, t = np.meshgrid(np.linspace(0, 1, 12), np.linspace(0, 1, 25), indexing='ij'); x = XY(np.stack([a + 7. + (b - a - 6.6)*s, c - .4 + (d - c + .8)*t], -1).reshape(-1, 2)).reshape(12, 25, 2); G = np.dstack([x, DECK + 5.1 + 1.5*np.sin(np.pi*s) + .35*np.abs(np.sin(3*np.pi*t))*np.sin(np.pi*s)])
    bd.surface(G, 'HeroSail', (.60, .57, .52)); bd.surface(G - [0, 0, .06], 'HeroSail', (.35, .34, .32), (0, 0, -1.))
    for e in (G[0], G[-1], G[:, 0], G[:, -1]): bd.bars(e[:-1] - [0, 0, .03], e[1:] - [0, 0, .03], .09, .09, 'HeroSail', (.5, .48, .45))
    hedge((DEPTH + .8, .75), (RAMP - .4, .75), high=1.5); hedge((78.3, .4), (78.3, 23.4), high=1.25); hedge((60., SOUTH + .85), (77.8, SOUTH + .85), high=1.3); hedge((34.2, 53.1), (42.6, 53.1), wide=.5); hedge((49.6, 53.1), (62.6, 53.1), wide=.5); hedge((DEPTH + .6, 3.), (DEPTH + .6, 16.), wide=.6); hedge((DEPTH + .6, 24.5), (DEPTH + .6, 38.), wide=.6)
    for u, v, r in ((42.5, 45.2, .8), (47.5, 40.5, 1.), (51., 45., 1.1), (55.5, 43.5, .8), (56., 37., 1.), (55.8, 30., .8), (56.2, 25.2, 1.1), (54., 19.5, .9), (34., 34., 1.), (36., 29.5, 1.2), (34., 24., .9), (36.4, 20., .8), (42., 18., 1.1), (47., 9., 1.), (35., 12., 1.2), (33.8, 43.8, 1.3), (35.2, 45.6, .9), (33.4, 17., 1.)): bush(u, v, DECK + .6, r, np.asarray(HEDGE)*tower.dice.uniform(.8, 1.4))
    for u, v in ((39.4, 33.), (39.4, 23.), (52.6, 28.)): put('HeroPlaster', LIGHT, u, u + .5, v, v + 1.6, DECK, DECK + .45)


def hull():
    """Plain bodies for the bumps: the wings, the garages under the garden, the ramp a car can drive up, its wall, the beds."""
    import mason as m
    b = lambda u0, u1, v0, v1, z0, z1: m.hull_box(VC - v1, VC - v0, u0 - UC, u1 - UC, z0, z1)
    b(1.4, DEPTH, 0, LONG, -3, Z0); b(0, DEPTH, 0, LONG, Z0 - .6, TERRACE + 1.); b(2., DEPTH, 2.4, 67.2, TERRACE, TOP); b(DEPTH, BACK, WING, LONG, Z0 - .3, HIGH + 1.); b(DEPTH, 32.4, 52., WING, Z0 - .3, HIGH + 1.); b(63.7, BACK, END, WING, Z0 - .3, HIGH + 1.)
    b(DEPTH - .3, EAST, 0, LONG, -3, DECK); b(RAMP, EAST, SOUTH, 0, -3, DECK); b(EAST - .5, EAST, SOUTH, LONG, DECK - .1, DECK + 1.); b(RAMP, EAST, SOUTH, SOUTH + .5, DECK - .1, DECK + 1.); b(DEPTH, RAMP - .4, 0, 1.1, DECK - .1, DECK + 1.5)
    n = 12
    for i in range(n): u0, u1 = RAMP*i/n, RAMP*(i + 1)/n; b(u0, u1, SOUTH, SOUTH + .5, -3, DECK*(i + 1)/n + .9)
    m.hull_ramp(VC, VC - SOUTH - .5, -UC, RAMP - UC, -3, .02, DECK, 'y')
