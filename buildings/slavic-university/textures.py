"""Draws the picture of the big mosaic, textures/mosaic_color.jpg and _orm.jpg: our own simple drawing in the colours and the order of the real one, in small stones.
blender -b --factory-startup -P textures.py            the finished pictures lie in the folder, the build does not need this"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures, printed
W, H, M = 1536, 592, 1536/18.8                                  # the wall is 18.8 m wide and 7.25 m high; every number below is metres
p = printed.Page(W, H, (.36, .13, .16)); sin, cos, pi = np.sin, np.cos, np.pi
RED, DARK, BLUE, DEEP, GREEN, SEA, SAND, EARTH, WHITE, GOLD, BLACK, ORANGE, PLUM = (.66, .13, .10), (.36, .09, .12), (.16, .30, .60), (.10, .16, .38), (.18, .45, .36), (.42, .62, .60), (.80, .69, .52), (.47, .34, .21), (.86, .84, .78), (.90, .66, .20), (.10, .10, .12), (.88, .40, .12), (.32, .16, .34)
k = lambda q: np.asarray(q, float)*M
poly = lambda q, c, much=1.: p.poly(k(q), c, much)
line = lambda q, w, c: p.line(k(q), w*M, c)
disc = lambda x, y, r, c, ry=None, turn=0., much=1.: p.disc(x*M, y*M, r*M, c, None if ry is None else ry*M, turn, much)


def curve(*q, n=24):
    """A soft line through its points."""
    q = np.asarray(q, float); q = np.r_[[2*q[0] - q[1]], q, [2*q[-1] - q[-2]]]; o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - a - 3*c + d)*t**3))
    return np.r_[np.concatenate(o), [q[-2]]]


def ribbon(q, w0, w1, c, mid=None):
    """A band along a soft line, w0 wide at its start, w1 at its end."""
    L = curve(*q); d = np.gradient(L, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1)/np.maximum(np.hypot(*d.T), 1e-9)[:, None]; t = np.linspace(0, 1, len(L))[:, None]
    w = (w0*(1 - t) + w1*t if mid is None else np.where(t < .5, w0 + (mid - w0)*2*t, mid + (w1 - mid)*(2*t - 1)))/2; poly(np.r_[L + n*w, (L - n*w)[::-1]], c)


def head(x, y, r, side=1, beard=False, hair=EARTH, cap=None):
    """A round picture of a poet: a pale and a dark half behind, hair, a plain face."""
    disc(x, y, r*1.08, WHITE, r*1.2); disc(x - side*r*.10, y, r, (.30, .27, .20), r*1.12); disc(x + side*r*.32, y, r*.72, SAND, r*1.0); f = (.74, .55, .37)
    poly([(x - r*.55, y - r*.95), (x - r*.2, y - r*.45), (x + r*.25, y - r*.45), (x + r*.6, y - r*.9)], (.55, .42, .28)); disc(x, y + r*.18, r*.50, hair, r*.66); disc(x + side*r*.04, y + r*.05, r*.38, f, r*.54)
    if beard: poly([(x - r*.36, y - r*.05), (x - r*.22, y - r*.58), (x + side*r*.05, y - r*.80), (x + r*.28, y - r*.55), (x + r*.40, y - r*.05), (x + side*r*.05, y - r*.22)], hair)
    if cap: poly([(x - r*.52, y + r*.38), (x - r*.42, y + r*.86), (x + r*.42, y + r*.90), (x + r*.54, y + r*.40)], cap); line([(x - r*.52, y + r*.40), (x + r*.54, y + r*.42)], r*.10, WHITE)
    for s in (-1, 1): disc(x + side*r*.05 + s*r*.16, y + r*.10, r*.065, (.16, .10, .08), r*.04); line([(x + side*r*.05 + s*r*.07, y + r*.21), (x + side*r*.05 + s*r*.26, y + r*.20)], r*.05, (.25, .16, .10))
    line([(x + side*r*.07, y + r*.14), (x + side*r*.13, y - r*.12), (x + side*r*.03, y - r*.13)], r*.045, (.48, .30, .18)); line([(x - r*.08 + side*r*.05, y - r*.27), (x + r*.12 + side*r*.05, y - r*.27)], r*.05, (.55, .22, .16))


def moon(x, y, r, side=1): disc(x, y, r, GOLD); disc(x - side*r*.16, y, r*.86, BLACK); disc(x - side*r*.25, y - r*.1, r*.35, DARK)


def rays(x, y, a0, a1, n, r0, r1, colours, wide):
    for i, a in enumerate(np.radians(np.linspace(a0, a1, n))): line([(x + cos(a)*r0, y + sin(a)*r0), (x + cos(a)*r1, y + sin(a)*r1)], wide, colours[i % len(colours)])


def side_panel(x0, x1, s):
    """What both outer pictures share: red outside, blue rays towards the middle, the long green arc."""
    X = (lambda x: x0 + x) if s > 0 else (lambda x: x1 - x); w = x1 - x0; P = lambda *q: [(X(a), b) for a, b in q]
    poly(P((0, 0), (w, 0), (w, 7.25), (0, 7.25)), DEEP); poly(P((0, 0), (3.0, 0), (2.2, 7.25), (0, 7.25)), DARK); poly(P((0, 5.2), (2.4, 5.6), (2.6, 7.25), (0, 7.25)), RED); poly(P((0, 0), (1.4, 0), (.9, 1.5), (0, 2.)), (.78, .27, .10))
    for i in range(17): a = i/16; line(P((3.6 + .5*sin(a*pi), .25 + 6.9*a), (w + .3, -.6 + 7.3*a)), .17, (BLUE, SEA, (.24, .42, .70), GREEN)[i % 4])
    ribbon(P((1.9, 7.0), (.95, 6.0), (.42, 4.2), (.55, 2.2), (1.4, .85), (3.2, .35)), .10, .10, GREEN, .52); ribbon(P((2.05, 6.9), (1.2, 5.9), (.72, 4.2), (.85, 2.3), (1.6, 1.1), (3.1, .6)), .05, .05, SEA, .20)
    return X, P


# ---- the middle: a wise man writes, a golden feather flies from his hand
Q = lambda *q: q
poly(Q((6.9, 0), (11.6, 0), (11.6, 7.25), (6.9, 7.25)), PLUM); rays(9.35, 5.55, -20, 200, 34, .9, 4.6, (RED, BLUE, PLUM, (.50, .20, .40), DEEP), .16); disc(9.35, 5.62, 1.12, ORANGE); disc(9.35, 5.62, .93, (.70, .24, .12))
poly(Q((7.0, .9), (7.35, 2.7), (8.45, 3.75), (10.1, 3.75), (11.2, 2.9), (11.45, .9), (10.4, .4), (7.7, .4)), (.38, .14, .12)); poly(Q((8.55, 3.7), (9.0, 1.5), (9.9, 1.5), (9.95, 3.7)), DEEP); [line(Q((8.6 + .3*i, 3.6 - .1*i), (8.35 + .32*i, 1.5)), .06, (.56, .24, .16)) for i in range(5)]
ribbon(Q((10.75, 3.6), (11.1, 2.4), (10.9, 1.3)), .6, .8, BLUE, .9); ribbon(Q((7.35, 2.2), (7.5, 1.4), (8.3, 1.15)), .6, .5, BLUE, .7); poly(Q((10.35, 3.35), (10.3, 4.2), (10.55, 5.0), (10.85, 5.15), (11.05, 4.3), (10.95, 3.4)), (.62, .38, .22)); disc(10.4, 4.65, .26, SEA, .2)
poly(Q((8.6, 5.2), (8.72, 4.15), (9.35, 3.45), (9.98, 4.15), (10.05, 5.2)), (.62, .38, .22)); poly(Q((8.68, 4.75), (8.78, 3.8), (9.35, 3.05), (9.95, 3.8), (10.02, 4.75), (9.65, 4.5), (9.35, 4.58), (9.05, 4.5)), (.17, .16, .18)); line(Q((9.18, 4.36), (9.55, 4.36)), .07, (.52, .22, .16))
for s in (-1, 1): disc(9.35 + s*.27, 5.0, .10, WHITE, .06); disc(9.35 + s*.27, 5.0, .05, BLACK); line(Q((9.35 + s*.12, 5.14), (9.35 + s*.46, 5.17)), .06, BLACK)
line(Q((9.35, 5.05), (9.42, 4.68), (9.28, 4.66)), .05, (.42, .24, .14)); ribbon(Q((8.45, 5.2), (8.9, 5.95), (9.8, 6.05), (10.2, 5.25)), .45, .45, SEA, .62); ribbon(Q((8.5, 5.55), (9.3, 5.45), (10.15, 5.7)), .3, .3, (.62, .78, .80), .4); ribbon(Q((8.55, 5.4), (8.3, 4.4), (8.55, 3.5)), .35, .2, (.62, .78, .80), .4); poly(Q((9.0, 6.1), (9.35, 6.6), (9.75, 6.1)), RED)
ribbon(Q((8.9, 6.55), (7.95, 5.4), (7.75, 3.9), (8.35, 2.5), (9.3, 1.3)), .06, .1, (.93, .82, .55), .34)
for i, (x, y) in enumerate(curve((7.85, 4.0), (8.0, 3.2), (8.45, 2.4), (9.2, 1.5), n=5)): poly(Q((x, y), (x + .75, y + .5 - .02*i), (x + .3, y - .1)), (GOLD, ORANGE, (.95, .84, .50))[i % 3]); poly(Q((x, y), (x - .35, y - .55), (x + .12, y - .2)), (ORANGE, (.95, .84, .50), GOLD)[i % 3])
poly(Q((7.1, .45), (8.6, 1.15), (10.3, .95), (9.6, .15), (8.0, .12)), WHITE); poly(Q((7.9, .95), (8.3, 1.5), (9.0, 1.35), (9.3, .9), (8.7, .75)), (.60, .37, .21)); [line(Q((7.7 + .3*i, .4 + .07*i), (8.9 + .3*i, .35 + .1*i)), .035, (.45, .42, .42)) for i in range(3)]; disc(10.75, .42, .2, GOLD, .26); poly(Q((10.6, .6), (10.9, .6), (10.85, .85), (10.65, .85)), SAND)
[disc(x, y, r, c) for x, y, r, c in ((11.0, 6.65, .2, GREEN), (10.8, 5.75, .14, WHITE), (7.35, 6.7, .16, SEA), (7.25, 4.4, .13, GOLD))]

# ---- left: a palace, a dome, three poets, a bird and a scroll
X, P = side_panel(0., 6.55, 1)
poly(P((1.25, 1.2), (2.2, 5.9), (3.4, 6.6), (3.3, 3.2), (2.9, .5)), (.22, .14, .22)); ribbon(P((3.4, 7.2), (3.2, 5.6), (3.7, 4.2), (3.3, 2.2), (2.4, .3)), .9, .3, RED, 1.0); ribbon(P((2.4, 5.2), (2.0, 3.8), (2.3, 2.0), (2.1, .4)), .2, .3, ORANGE, .55)
poly(P((2.15, 3.9), (2.25, 5.9), (3.0, 5.9), (2.95, 3.9)), SAND); [line(P((x, 4.1), (x + .02, 5.8)), .07, BLUE) for x in (2.38, 2.56, 2.74)]
disc(2.62, 6.25, .46, WHITE, .42); poly(P((2.35, 6.55), (2.62, 7.05), (2.9, 6.55)), WHITE); [line(P((2.62 + dx, 5.95), (2.62 + dx*.5, 6.75)), .04, EARTH) for dx in (-.3, -.1, .1, .3)]
moon(.95, 6.35, .48, -1); disc(1.9, 6.95, .16, SEA); disc(.45, 5.35, .22, (.55, .50, .50))
poly(P((.35, 1.35), (2.0, 1.05), (2.0, .15), (.55, .1)), SAND); [poly(P((x, .22), (x, .62), (x + .1, .75), (x + .2, .62), (x + .2, .22)), (.40, .24, .16)) for x in (.70, 1.05, 1.40, 1.72)]; line(P((.35, 1.35), (2.05, 1.05)), .09, EARTH)
head(1.45, 3.75, .98, 1, True, (.46, .34, .22), (.62, .22, .14)); head(4.62, 5.42, 1.05, 1, True, (.33, .24, .16)); head(4.75, 1.45, 1.0, 1, False, (.56, .36, .18))
ribbon(P((1.35, 1.0), (2.2, 2.25), (3.5, 2.85), (4.7, 3.35)), .35, .9, WHITE, .7); ribbon(P((1.45, 1.15), (2.3, 2.15), (3.5, 2.65), (4.6, 3.05)), .1, .2, (.62, .58, .50), .2); p.ring(1.42*M, 1.12*M, .24*M, .09*M, WHITE); disc(1.42, 1.12, .09, EARTH)
poly(P((2.9, 3.55), (3.5, 4.05), (4.0, 3.9), (5.0, 4.75), (5.35, 4.35), (5.7, 4.5), (5.2, 3.5), (4.1, 3.0), (3.6, 3.3)), WHITE); [line(P((3.95 + .22*i, 3.35 + .06*i), (4.65 + .24*i, 4.35 - .02*i)), .06, (.42, .42, .44)) for i in range(4)]; disc(3.45, 3.78, .06, BLACK)
[disc(x, y, r, c) for x, y, r, c in ((6.1, 6.7, .16, SEA), (5.9, .6, .15, GOLD), (6.25, 1.7, .12, RED), (3.4, .35, .14, GOLD))]

# ---- right: towers, a flame, two poets
X, P = side_panel(11.95, 18.8, -1)
ribbon(Q((15.2, 7.1), (15.6, 5.6), (14.4, 4.4), (13.4, 3.1), (13.7, 1.2)), .5, .5, RED, 1.5); poly(Q((14.6, 2.2), (15.3, 4.6), (16.2, 6.9), (17.2, 5.2), (17.3, 2.6), (16.2, 1.0)), DARK); poly(Q((14.8, 5.9), (15.5, 7.0), (16.0, 6.2), (15.3, 5.2)), RED)
poly(Q((14.6, 1.0), (14.5, 3.2), (15.6, 4.3), (16.9, 3.3), (17.0, 1.2), (15.8, .5)), (.30, .46, .62))
for x, w, h in ((15.55, .38, 4.6), (15.98, .42, 5.9), (16.45, .36, 5.1), (16.85, .3, 4.1)): poly(Q((x, 1.6), (x, h), (x + w, h - .12), (x + w, 1.6)), (.66, .63, .58)); [line(Q((x + w*t, 1.7), (x + w*t, h - .2)), .04, (.36, .34, .34)) for t in (.33, .66)]
poly(Q((12.7, 2.6), (12.55, 4.1), (12.95, 3.6), (13.1, 4.3), (13.4, 3.6), (13.8, 4.05), (13.9, 2.9), (13.4, 2.3)), WHITE); [line(Q((12.95 + .3*i, 2.6), (12.85 + .33*i, 3.6)), .05, (.55, .52, .50)) for i in range(3)]
head(13.55, 5.55, 1.02, -1, False, (.26, .19, .14)); head(13.15, 1.35, 1.0, -1, True, (.50, .44, .36)); head(16.0, 1.45, .95, -1, False, (.30, .20, .14)); moon(17.95, 6.15, .46, 1)
[disc(x, y, r, c) for x, y, r, c in ((17.25, 6.65, .2, SEA), (18.35, 5.3, .17, (.45, .58, .72)), (17.1, 7.0, .13, (.5, .5, .56)), (12.4, 6.75, .15, SEA), (14.6, 6.8, .17, GOLD), (18.4, 4.5, .12, SEA))]

# ---- the two pale strips with rings and stars, and the edge
for x0 in (6.55, 11.5):
    poly(Q((x0, 0), (x0 + .45, 0), (x0 + .45, 7.25), (x0, 7.25)), (.74, .67, .57))
    for i in range(16): y = .23 + i*.453; p.ring((x0 + .225)*M, y*M, .15*M, .07*M, (.36, .22, .22)); poly([(x0 + .225 + .09*(1 + .5*(j % 2))*cos(j*pi/4)*.7, y + .09*(1 + .5*(j % 2))*sin(j*pi/4)*.7) for j in range(8)], (.62, .50, .42))
a = p.done() if hasattr(p, 'done') else p.a

# ---- small stones, a little crooked, each of one colour
a = np.asarray(a, float)[..., :3]; r = np.random.default_rng(6); s = 5.; y, x = np.mgrid[0:H, 0:W].astype(float); wx, wy = 5*pictures.band(512, 1, 4, 1)[:, :], 5*pictures.band(512, 1, 4, 2)
i, j = (np.arange(H) % 512)[:, None], (np.arange(W) % 512)[None]; u, v = x + wx[i, j], y + wy[i, j]; row = np.floor(v/s); u = u + (row % 2)*s/2; col = np.floor(u/s); c = ((row - row.min())*977 + (col - col.min())).astype(int)
_, c = np.unique(c, return_inverse=True); c = c.reshape(H, W); n = np.bincount(c.ravel()); mean = np.stack([np.bincount(c.ravel(), a[..., q].ravel())/n for q in range(3)], 1); mean = np.clip(mean*(1 + .13*r.normal(size=(len(n), 1))) + .022*r.normal(size=(len(n), 3)), 0, 1)
fu, fv = (u/s) % 1, (v/s) % 1; joint = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) < .09; b = mean[c]; b = np.where(joint[..., None], b*.62 + .03, b)
b = np.where(True, b*.90 + .035, b); out = os.path.join(here, 'textures')
pictures.save(out, 'mosaic_color', b, 88); pictures.save(out, 'mosaic_orm', pictures.orm(np.where(joint, .8, 1.), np.where(joint, .8, .42 + .1*r.random(len(n))[c])), 70)
print('mosaic', b.shape, [round(os.path.getsize(os.path.join(out, f))/1e3) for f in os.listdir(out)], 'KB')
