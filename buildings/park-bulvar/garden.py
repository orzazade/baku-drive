"""The garden between the mall and the sea and the strip on the avenue side: what stands up in it is built here, ground.py writes the flat rest and the trees for the map.
Lawns, beds and paths after OpenStreetMap (ODbL); the two flower beds in the west, the cone trees, the low stone wall and the lamps after the photograph from the garden, found with its solved camera (view.py).
Axes as in shape.py: -y to the sea, +y to the avenue."""
import numpy as np
from math import tau, cos, sin

FLOWERS = [[(-92.9, -70.2), (-91.8, -88.), (-86.4, -88.), (-88., -70.6)], [(-84.1, -68.8), (-82.4, -85.), (-77.6, -85.), (-79.4, -69.)]]          # seen in the photograph
BORDER = [[(-60.1, -60.6), (-16.4, -60.6), (-16.4, -56.7), (-60.1, -56.7)], [(5.8, -62.2), (47.8, -62.3), (47.8, -57.5), (5.8, -57.4)], [(74.4, -61.8), (115.3, -63.1), (115.4, -58.5), (74.6, -57.2)]]          # long beds at the path: grass with flowers at its rim
SMALL = [[(-7.7, -61.9), (-2.8, -61.9), (-2.8, -57.1), (-7.7, -57.)], [(57.7, -62.6), (62.6, -62.7), (62.7, -58.5), (57.8, -58.3)]]          # roses
RAISED = (-66., 58., -38.7)                       # the raised lawn before the house: x from, to, y of its low wall
CONES = -43.2                                     # the row of clipped cone trees stands on the strip of lawn behind the path
LAMPS = [(x, -47.6) for x in (-88., -62., -36., -10., 16., 42., 68., 94.)] + [(x, -66.6) for x in (-68., -30., 26., 66.)] + [(x, 47.4) for x in (-46., -22., 24., 48., 66.)] + [(-91., -30.), (-93., 8.), (-89.2, -89.4), (116.6, -60.8)]
BENCHES = [(x, -46.6, 0) for x in (-54., -47., -24., 2., 9., 30., 55., 80.)] + [(x, -64.4, 2) for x in (-52., -24., 14., 40., 82.)]


def build():
    import mason as m, clipped, finestone as fs, ring
    from mason import lin, box, boxes, turned
    clipped.MAT = 'Leaf'; r = np.random.default_rng(31); KERB = lin('8f9493'); up = lambda a, b, c, d, z0, z1, mat, tone, bevel=.006: box(min(a, b), max(a, b), -max(c, d), -min(c, d), z0, z1, mat=mat, tone=tone, bevel=bevel)
    PINK, PURPLE, VIOLET, WHITE, RED = [np.array(c) for c in ((.62, .24, .32), (.36, .012, .20), (.075, .018, .20), (.66, .66, .60), (.50, .02, .06))]; SOIL = (.175, .130, .085)
    def edge(q, top=.14):
        """Grey kerb stones round a bed, a metre long each."""
        q = np.array(q, float)
        if m.area([tuple(p) for p in q]) < 0: q = q[::-1]
        m.moulding([(x, -y) for x, y in q], [(.0, -1.2), (.0, top - .012), (-.012, top), (-.10, top), (-.11, top - .012), (-.11, -.2)], True, mat='Rock', stone=1., even=.05, tint=KERB/m.TRIM)
    def soil(q, z): import painted; painted.deck([tuple(p) for p in q], z, SOIL, 'Rock', step=1.2)
    def tufts(q, apart, tones, most=9999, rim=None):
        """Low cushions of flowers close together, in drifts of one colour."""
        q = np.array(q, float); lo, hi = q.min(0), q.max(0); got = np.zeros((0, 2)); a, d = q, np.roll(q, -1, 0) - q; seeds = r.uniform(lo, hi, (max(4, int(np.prod(hi - lo)/2.2)), 2)); col = r.integers(len(tones), size=len(seeds))
        for _ in range(int(np.prod(hi - lo)/apart**2*9)):
            p = r.uniform(lo, hi); w = p - a; s = np.sign(d[:, 0]*w[:, 1] - d[:, 1]*w[:, 0]); off = (np.abs(d[:, 0]*w[:, 1] - d[:, 1]*w[:, 0])/np.hypot(*d.T)).min()
            if len(set(s)) > 1 or off < .30 or (rim and off > rim) or (len(got) and (np.hypot(*(got - p).T) < apart*r.uniform(.85, 1.2)).any()): continue
            got = np.vstack([got, p]); t = tones[col[np.argmin(np.hypot(*(seeds - p).T))]] if r.random() < .8 else tones[r.integers(len(tones))]; k = r.uniform(.12, .20); clipped.ball(*p, .06, k, k*1.05, t*r.uniform(.8, 1.15), 330, .060, .16, 7, 4, .1)
            if len(got) >= most: break
    for q in FLOWERS: edge(q); soil(q, .07); tufts(q, .37, [PINK, PURPLE, VIOLET, WHITE, PURPLE, PINK])
    for q in BORDER: edge(q); tufts(q, .46, [WHITE, RED, VIOLET], rim=.85)
    for q in SMALL: edge(q); soil(q, .07); tufts(q, .42, [RED, PINK])
    # small pines clipped into clouds, between the flowers
    for x, y in ((-90.2, -75.8), (-89.4, -76.4), (-89.6, -80.6), (-88.6, -84.4), (-81.6, -76.8), (-80.6, -81.)):
        for dx, dy, z, k in ((0., 0., .74, .30), (-.42, .1, .40, .27), (.40, -.14, .42, .28)): clipped.ball(x + dx, y + dy, z - k*.6, k, k*1.5, (.085, .115, .030), 260, .075, .06, 12, 7, .0)
        turned(x, -y, [(.05, -.1), (.035, .5), (.02, .8)], 7, False, mat='Rock', tone=(.12, .085, .06))
    # the raised lawn: rough yellow stone, small, in uneven rows, a flat cap
    x0, x1, y = RAISED; look = lambda n, u, z, g: (np.array((.40, .33, .22))*(1 + g.normal(0, .13, n))[:, None]*np.stack([np.ones(n), 1 + g.normal(0, .03, n), 1 + g.normal(0, .07, n)], 1), g.uniform(-.004, .020, n))
    with m.at(0, y): fs.wall(x0, x1, -1.2, .50, 0., length=(.16, .46), low=.11, high=.19, look=look, seed=9, mat='Rock', bevel=.014, sink=.014)
    for k, x in ((3, x0), (1, x1)):
        with m.at(x, y + 1.35, k): fs.wall(-1.35, 1.35, -1.2, .50, 0., length=(.16, .46), low=.11, high=.19, look=look, seed=10 + k, mat='Rock', bevel=.014, sink=.014)
    X = np.linspace(x0 - .04, x1 + .04, 118); [up(a + .003, b - .003, y - .05, y + .28, .49, .56, 'Rock', np.array((.44, .38, .27))*r.uniform(.92, 1.07)) for a, b in zip(X[:-1], X[1:])]
    import painted; painted.deck([(x0 + .01, y + .24), (x1 - .01, y + .24), (x1 - .01, y + 2.7), (x0 + .01, y + 2.7)], .47, (.060, .090, .022), 'Leaf', step=1.5); [clipped.ball(x, y + 1.2 + r.normal(0, .2), .47, .42, .55, (.13, .15, .022) if i % 3 == 0 else (.07, .11, .03), 150, .085, .05, 14, 8, .1) for i, x in enumerate(np.arange(x0 + 2., x1 - 1, 4.1))]
    # lamps of the old kind: a black post with three round globes
    for x, y in LAMPS:
        k = dict(mat='Frame', tone=(.022, .023, .025)); turned(x, -y, [(.20, -1.), (.20, .10), (.16, .16), (.17, .55), (.10, .70), (.12, .78), (.075, .95), (.060, 3.2), (.085, 3.25), (.055, 3.32), (.045, 6.4), (.09, 6.45), (.05, 6.55), (.03, 7.05), (.0, 7.1)], 12, False, **k)
        for i in range(3):
            a = i*tau/3 + .4; P = [(x + d*cos(a), -y + d*sin(a), z) for d, z in ((.03, 6.35), (.25, 6.55), (.46, 6.56), (.58, 6.40))]; m.tube(P, .022, 6, **k); turned(x + .58*cos(a), -y + .58*sin(a), [(.05, 6.44), (.09, 6.38), (.0, 6.36)][::-1], 10, False, **k); g = np.linspace(-1.5, 1.45, 9); turned(x + .58*cos(a), -y + .58*sin(a), [(.21*cos(v), 6.20 + .21*sin(v)) for v in g] , 14, False, mat='Lamp', tone=(.78, .77, .72))
    # benches of dark red wood
    for x, y, k in BENCHES:
        with m.at(x, y, k):
            T = np.array((.17, .060, .030)); boxes([(0., -.04 + .10*i, .44) for i in range(5)], (1.7, .085, .04), mat='Rock', tone=np.array([T*r.uniform(.8, 1.2) for _ in range(5)]), bevel=.006); boxes([(0., -.13 - .035*i, .56 + .12*i) for i in range(4)], (1.7, .035, .095), mat='Rock', tone=np.array([T*r.uniform(.8, 1.2) for _ in range(4)]), bevel=.006)
            for u in (-.7, .7): box(u - .03, u + .03, -.12, .40, -.6, .42, mat='Frame', tone=(.03, .03, .032), bevel=0.); box(u - .028, u + .028, -.27, -.215, .30, .98, mat='Frame', tone=(.03, .03, .032), bevel=0.)


def hull():
    import mason as m
    x0, x1, y = RAISED; m.hull_prism([(x0, y), (x1, y), (x1, y + 5.), (x0, y + 5.)], -1.2, .5)
    for x, y in LAMPS: m.hull_prism([(x - .26, y - .26), (x + .26, y - .26), (x + .26, y + .26), (x - .26, y + .26)], -1., 6.)
