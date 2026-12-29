"""Bakı Slavyan Universiteti, Süleyman Rüstəm 6: a high block with a great mosaic over a dark red porch, a long wing with four rows of windows, a north wall of patched sandstone.
Metres. x to the right of the front (north), y to the back, z up. The front of the block is y = 0, the wing stands .65 behind it."""
import numpy as np
import bodies as b, stately as t, mason, fonttext
from faced import Side, lin

XW, XM, XE, D = -36.5, 17.7, 36.5, .65                          # the wing's end, where the block begins, its north wall, how far the wing stands back
LOW, TOP, DEEP = 19.05, 20.85, -6.                               # walls of the wing and of the block end; the foot in the ground
YB, YN, YS = 15.4, 43., 40.7                                     # backs of the long part, the north wing, the south wing
M0, M1 = 5.65, 12.9                                              # the mosaic
ROWS = [(4.64 + 3.72*i, 6.57 + 3.72*i) for i in range(4)]; GROUND = (1.15, 2.75)
W, GAP, STEP, LAST = 2.45, .5, 6.12, 17.0                        # a window, the pier in a pair, from pair to pair, right edge of the last pair
NY0, NW, NS = 5.4, 2.22, 3.56                                    # the north wall: first window, its width, the step
NROWS = [(.75, 2.9), (5.49, 10.54), (13.15, 17.6)]
TAN, WARM, GREY, PALE, BROWN, RUST = [lin(h)*.92 for h in ('bba98a', 'b9a27c', 'aea28f', 'c4b698', '86694a', '9a7a53')]
JOINT, PLASTER, RED, PANEL, WHITE, EDGE, ZINC = [lin(h) for h in ('a99b80', 'b3a184', '6a2831', 'd9d3bd', 'e6e6e2', '7f858a', 'b9bcbc')]
r = np.random.default_rng(11)


def slabs(s, u0, u1, z0, z1, holes, high, wide, tones, share, o=.006, wild=None, soft=.03):
    """Stones on a wall, one flat face each, every one with its own tone; holes: (u0, u1, z0, z1) left free. wild(u, z): how many are dark ones there."""
    q, c = [], []; z = z0; H = np.array(holes, float).reshape(-1, 4); tones = np.array(tones)
    while z < z1 - .05:
        h = min(high*(1 + .10*r.normal()), z1 - z); h = z1 - z if z1 - z - h < .12 else h; u = u0
        while u < u1 - .02:
            w = r.uniform(*wide); w = u1 - u if u1 - u - w < .2 else w; p = np.array(share, float)
            if wild is not None: k = wild(u + w/2, z + h/2); p = np.r_[p[:-2]*(1 - k), p[-2:]/p[-2:].sum()*k]
            tone = tones[r.choice(len(tones), p=p/p.sum())]*(1 + soft*r.normal()); rest = [(u, u + w, z, z + h)]
            for a0, a1, f, g in H[(H[:, 0] < u + w) & (H[:, 1] > u) & (H[:, 2] < z + h) & (H[:, 3] > z)] if len(H) else ():
                rest = [k for x0, x1, y0, y1 in rest for k in ((x0, min(x1, a0), y0, y1), (max(x0, a1), x1, y0, y1), (max(x0, a0), min(x1, a1), y0, min(y1, f)), (max(x0, a0), min(x1, a1), max(y0, g), y1)) if k[1] - k[0] > .02 and k[3] - k[2] > .02]
            for x0, x1, y0, y1 in rest:
                e = .006; a, d = s.at(x0 + e, o), s.at(x1 - e, o); q.append([(*a, y0 + e), (*d, y0 + e), (*d, y1 - e), (*a, y1 - e)]); c.append(tone)
            u += w
        z += h
    b.quads(np.array(q), np.tile([*s.n, 0.], (len(q), 1)), 'HeroStone', np.array(c))


def glass(s, m, w, f, g, o, lights, bars, k=None):
    """A white window: upright bars at every light, cross bars at the given parts of its height."""
    a, c, d = m - w/2, m + w/2, .07; s.pane(a - .01, c + .01, f - .01, g + .01, o - .03, int(r.integers(0, 24)) if k is None else k)
    s.box([a, c - d], [a + d, c], o - .03, o + .04, f, g, 'HeroPaint', WHITE, skip=(0, 1, 4)); s.box(a + d, c - d, o - .03, o + .034, [f, g - d], [f + d, g], 'HeroPaint', WHITE, skip=(3, 4, 5))
    x = a + w*np.arange(1, lights)/lights; s.box(x - .03, x + .03, o - .03, o + .03, f + d, g - d, 'HeroPaint', WHITE, skip=(0, 1, 4))
    for v in bars: z = f + (g - f)*v; s.box(a + d, c - d, o - .03, o + .024, z - .03, z + .03, 'HeroPaint', WHITE, skip=(3, 4, 5))


def cooler(s, u, z):
    s.box(u - .4, u + .4, .10, .42, z, z + .58, 'HeroPaint', lin('d8d6cd')); s.disc(u - .08, z + .29, .21, .42, .428, 'HeroPaint', (.10, .10, .10), 14); s.box([u - .3, u + .24], [u - .24, u + .3], .012, .36, z - .05, z, 'HeroMetal', EDGE)


def pairs(s, first, n, rows, u1, top, fine=True, tones=(TAN, WARM, PALE, GREY), share=(.42, .33, .17, .08), start=0., inner=None):
    """A wall with pairs of windows. Each pair lies in one recess with a thin pier in it. first: left edge of the first pair."""
    P = 2*W + GAP; M = [first + i*STEP + P/2 for i in range(n)]; t.wall(s, start, u1, DEEP, top, [(m, P, f, g, 0) for m in M for f, g in rows], -.45, 0., 'HeroStone', JOINT if fine else PLASTER)
    for m in M:
        for f, g in rows:
            s.box(m - GAP/2, m + GAP/2, -.45, -.12, f, g, 'HeroStone', PLASTER, skip=(0, 1, 4)); s.box(m - P/2 - .05, m + P/2 + .05, .012, .07, f - .06, f, 'HeroPaint', ZINC)
            for k in (-1, 1): glass(s, m + k*(GAP + W)/2, W, f, g, -.32, 4, (.72,))
    if fine: slabs(s, start, u1, 0., top, [(m - P/2, m + P/2, f, g) for m in M for f, g in rows], .62, (.75, 1.15), tones, share)
    return M


def wing():
    s = Side((XW, D), (XM, D)); first = LAST - XW - (2*W + GAP) - 7*STEP; M = pairs(s, first, 8, [GROUND] + ROWS, s.L, LOW)
    for m, row, k in ((7, 1, .9), (7, 2, -1.0), (6, 1, 1.1), (6, 3, -1.0), (5, 2, 1.2), (4, 3, 1.), (4, 1, -.8), (3, 2, .7), (2, 3, 1.1), (2, 1, -1.2), (1, 2, .9), (0, 3, -.9)): cooler(s, M[m] + k, ROWS[row][0] - .72)
    e = Side((XW, YS), (XW, D)); pairs(e, 2.3, 6, [GROUND] + ROWS, e.L - .45, LOW, start=.45)                                             # the south end, not seen on a photo
    b.box(XW - .55, XM, D - .55, YB + .3, LOW, LOW + .1, 'HeroPaint', WHITE*.9); b.box(XW - .55, XM + .03, D - .56, YB + .31, LOW + .1, LOW + .34, 'HeroRoof', EDGE*.8)
    b.box(XW - .551, -17.9, YB + .31, YS + .3, LOW, LOW + .34, 'HeroRoof', EDGE*.8)
    s.box(s.L - 2.6, s.L, .012, .38, 2.87, 3.25, 'HeroPaint', RED); s.box([12 - XW, -9 - XW], [12.12 - XW, -8.88 - XW], .012, .13, 0., LOW, 'HeroMetal', ZINC)      # the red strip runs on a little way; rain pipes


def block():
    f, n = Side((XM, 0), (XE, 0)), Side((XE, 0), (XE, YN)); L = f.L
    f.box(0, L, -.45, 0., 2.87, TOP, 'HeroStone', JOINT); b.box(XM, XM + .45, .45, YB, DEEP, TOP - .002, 'HeroStone', PLASTER)                # front above the porch; the side towards the wing
    slabs(Side((XM, D), (XM, 0)), 0., D, 3.3, TOP, [], 1.3, (.32, .33), (TAN, WARM, PALE), (.5, .3, .2))
    slabs(f, 0., L, M1 + .02, TOP, [], 1.32, (.46, .54), (TAN, WARM, PALE, GREY), (.50, .27, .18, .05))
    f.box(0., L - .22, 0., .05, M0, M1, 'HeroStone', JOINT*.7, skip=(4,)); f.sheet(.0, L - .22, M0, M1, .054, 'HeroPoster', (.70, .68, .67), [(0, 0), (1, 0), (1, 1), (0, 1)]); slabs(f, L - .22, L, 5.7, M1 + .02, [], 1.32, (.21, .23), (TAN, WARM), (.6, .4))
    # the red band with the pale plates and the name
    f.box(-.02, L + .02, .0, .42, [2.87, 4.86], [3.25, M0], 'HeroPaint', RED); f.box([-.02, L - .25], [.24, L + .02], .0, .42, 3.25, 4.86, 'HeroPaint', RED); f.box(.24, L - .25, .0, .385, 3.25, 4.86, 'HeroPaint', RED*.5, skip=(3, 5))
    x = np.linspace(.24, L - .25, 17); f.box(np.tile(x[:-1] + .012, 2), np.tile(x[1:] - .012, 2), .385, .41, np.repeat([3.262, 4.067], 16), np.repeat([4.043, 4.848], 16), 'HeroPaint', PANEL, skip=(4,))
    x = np.linspace(0, L, 17)[1:-1]; f.box(np.tile(x - .008, 2), np.tile(x + .008, 2), .42, .423, np.repeat([2.88, 4.87], 15), np.repeat([3.24, M0 - .01], 15), 'HeroPaint', RED*.35)
    c = f.at(L/2, .41); write = lambda w, z, h, most: fonttext.write(w, (*c, z), (1., 0, 0), h, (.03, .03, .035), 'HeroPaint', .03, most)
    write('AZƏRBAYCAN RESPUBLİKASI TƏHSİL NAZİRLİYİ', 3.775, .215, 7.0); write('BAKI SLAVYAN UNİVERSİTETİ', 3.34, .33, 7.0)
    f.disc(L/2, 4.50, .29, .41, .44, 'HeroPaint', lin('2b62a0'), 24); f.disc(L/2, 4.50, .21, .44, .446, 'HeroPaint', WHITE, 24); f.disc(L/2, 4.50, .15, .446, .452, 'HeroPaint', lin('3f86c0'), 24)      # a plain round sign, no real one
    # the porch: red piers, pale walls 2 m behind, plaques, the doors
    q = [(-.012, .8), (5.4, 6.2), (10.4, 11.2), (L - .8, L)]; f.box([a for a, _ in q], [c for _, c in q], [-1.95]*3 + [-.45], -.012, DEEP, 2.87, 'HeroPaint', RED, skip=(0, 1)); n.box(.012, 1.07, -.43, .012, DEEP, 2.87, 'HeroPaint', RED); n.box(.013, 1.07, .012, .014, [1.44], [1.455], 'HeroPaint', RED*.35)
    b.box(XM + .45, XE - .45, -.0, 2.4, 2.75, 2.868, 'HeroPaint', PANEL*.8); b.box(XM, XE - .45, -.35, 2.4, DEEP, .12, 'HeroStep', lin('8f8a82')); k = Side((XM + .45, 1.95), (XE - .45, 1.95)); d0, d1 = 12.4, 16.4
    t.wall(k, 0, k.L, .12, 2.75, [((d0 + d1)/2, d1 - d0, .12, 2.6, 0)], -.3, 0., 'HeroStone', JOINT*.6)
    for a, c in ((0, d0), (d1, k.L)): u = np.linspace(a, c, int(round((c - a)/1.05)) + 1); m = len(u) - 1; k.box(np.tile(u[:-1] + .01, 3), np.tile(u[1:] - .01, 3), 0., .022, np.repeat([.14, 1.03, 1.92], m), np.repeat([1.01, 1.90, 2.74], m), 'HeroPaint', PANEL*.86, skip=(4,))
    for u, z in ((6.55, 2.08), (6.5, 1.55), (7.55, 1.7), (7.6, 1.2), (8.6, 1.95), (8.65, 1.45), (11.4, 1.75), (11.45, 1.2)): k.box(u, u + .62, .022, .04, z, z + .3, 'HeroMetal', lin('8a6f3c'))
    for i in range(4): glass(k, d0 + .5 + i, 1., .13, 2.6, -.18, 1, (.80,), k=3); k.box(d0 + .5 + i + (.3 if i % 2 == 0 else -.34), d0 + .5 + i + (.34 if i % 2 == 0 else -.3), -.14, -.08, .95, 1.4, 'HeroMetal', ZINC)
    # the north wall: a ground row with bars, two rows of high windows, stones of many browns
    M = [NY0 + NS*i + NW/2 for i in range(10)]; t.wall(n, .45, YN, DEEP, TOP, [(m, NW, f0, g0, 0) for m in M for f0, g0 in NROWS], -.45, 0., 'HeroStone', JOINT)
    for m in M:
        for i, (f0, g0) in enumerate(NROWS):
            glass(n, m, NW, f0, g0, -.30, 3, (.62,) if i == 0 else (.335, .67)); n.box(m - NW/2 - .04, m + NW/2 + .04, .012, .07, f0 - .06, f0, 'HeroPaint', ZINC)
        for v in (-.85, -.51, -.17, .17, .51, .85): n.bars([(m + v + .10*(-1)**j, z) for j, z in enumerate(np.linspace(*NROWS[0], 7))], .018, .018, -.10, 'HeroMetal', ZINC*.9)
    holes = [(m - NW/2, m + NW/2, f0, g0) for m in M for f0, g0 in NROWS]; dark = lambda u, z: .06 + .50*(z > 17.9)*(z < 19.9) + (.42*(z > 11.9)*(z <= 17.9) + .16*(z > 7.)*(z <= 11.9))*(.35 + .65*(u < 5.4 or (u - NY0) % NS > NW))
    slabs(n, .012, YN, 2.88, TOP, holes, .42, (.42, .95), (TAN, WARM, PALE, GREY, RUST, BROWN), (.36, .26, .16, .14, .04, .04), wild=dark, soft=.055); slabs(n, 1.08, YN, 0., 2.88, holes, .42, (.45, .9), (TAN, WARM, PALE, GREY), (.4, .4, .1, .1))
    y = [NY0 + NS*i + NW + (NS - NW)*.33 for i in (0, 3, 8)] + [YN - .35]; n.box(np.array(y) - .06, np.array(y) + .06, .03, .15, .1, TOP, 'HeroPaint', WHITE*.85); cooler(n, NY0 + NS + .2, 3.0)
    # backs
    w = Side((XE, YN), (14.5, YN)); pairs(w, 2.0, 3, [GROUND] + ROWS, w.L, TOP - .003, fine=False, start=.45); c = Side((14.5, YN), (14.5, YB)); pairs(c, 3., 4, [GROUND] + ROWS, c.L, TOP - .004, fine=False, start=.45)
    b.box(XM, XE + .22, -.22, YB + .02, TOP, TOP + .14, 'HeroPaint', ZINC*.9); b.box(14.28, XE + .22, YB + .02, YN + .22, TOP, TOP + .14, 'HeroPaint', ZINC*.9)
    b.box(XM - .02, XE + .26, -.26, YB + .021, TOP + .14, TOP + .42, 'HeroRoof', EDGE*.55); b.box(14.24, XE + .261, YB + .021, YN + .26, TOP + .14, TOP + .421, 'HeroRoof', EDGE*.55)
    b.box(XM - .001, XM + .02, D, YB, LOW - .1, TOP, 'HeroStone', PLASTER); b.box(14.95, XM + .44, YB + .004, YB + .4, LOW - .6, TOP - .006, 'HeroStone', PLASTER)      # the step up from the low roof


def court():
    """The sides to the yard, not seen on a photo: plain plaster, the same rows of windows."""
    s = Side((14.5, YB), (-18.4, YB)); pairs(s, 1.6, 5, [GROUND] + ROWS, s.L, LOW, fine=False); s = Side((-18.4, YB), (-18.4, YS)); pairs(s, 1.4, 4, [GROUND] + ROWS, s.L, LOW, fine=False); s = Side((-18.4, YS), (XW, YS)); pairs(s, 1.6, 2, [GROUND] + ROWS, s.L, LOW, fine=False, start=.45)


def lay():
    global r
    r = np.random.default_rng(11); wing(); block(); court()


def outline(): return [[(XW, D), (XM, D), (XM, 0), (XE, 0), (XE, YN), (14.5, YN), (14.5, YB), (-18.4, YB), (-18.4, YS), (XW, YS)]]


def hull():
    mason.hull.clear(); p = mason.hull_prism
    p([(XW, D), (XM, D), (XM, YB), (XW, YB)], DEEP, LOW + .34); p([(XW, YB), (-18.4, YB), (-18.4, YS), (XW, YS)], DEEP, LOW + .34)
    p([(XM, 1.95), (XE, 1.95), (XE, YB), (XM, YB)], DEEP, TOP + .42); p([(14.5, YB), (XE, YB), (XE, YN), (14.5, YN)], DEEP, TOP + .42); p([(XM, 0), (XE, 0), (XE, 1.95), (XM, 1.95)], 2.87, TOP + .42)
    for a, c in ((XM, XM + .8), (XM + 5.4, XM + 6.2), (XM + 10.4, XM + 11.2), (XE - .8, XE)): p([(a, 0), (c, 0), (c, 1.95), (a, 1.95)], DEEP, 2.87)
