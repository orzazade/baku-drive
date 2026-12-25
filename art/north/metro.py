"""An entrance of Dernegul metro station: a white wave of a roof that starts high over the stairs and runs down to the ground behind,
blue glass in steel frames below it, a foot of brown granite, a bright picture board over the opening. One model, it stands four times."""
from kit import *

cream_, granite, blue, frame_, truss = 'f1ece0', '5d463f', ('3f74b8', PANE), '2d62a6', 'dfe3e6'
W, L = 6.2, 19.6
F, B = -L/2, L/2                                         # front and back

def roof(t):
    """Underside of the roof over the length: flat over the door, down in a hollow, round again at the tail."""
    pts = [(0, 5.6), (.05, 5.55), (.17, 4.3), (.3, 3.5), (.44, 2.95), (.58, 2.7), (.72, 2.38), (.84, 1.95), (.93, 1.45), (1, .97)]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b:
            f = (t - a)/(b - a); return x + (y - x)*f
    return .96

def build(ring):
    n = 44; ts = [i/n for i in range(n + 1)]; w = W/2
    soft = [sum(roof(max(0, min(1, t + d))) for d in (-.03, -.015, 0, .015, .03))/5 for t in ts]
    ys = [F - .9 + (L + .9)*t for t in ts]; thick = [.62 - .12*t for t in ts]
    # The wave: top with standing seams, underside, both edges, the thick lip in front.
    e = w + .32
    for i in range(n):
        y0, y1, a, b, c, d = ys[i], ys[i + 1], soft[i], soft[i + 1], soft[i] + thick[i], soft[i + 1] + thick[i + 1]
        m.face(cream_, (-e, y0, c), (e, y0, c), (e, y1, d), (-e, y1, d)); m.face('d9d5cb', (e, y0, a), (-e, y0, a), (-e, y1, b), (e, y1, b))
        m.face(cream_, (e, y0, a), (e, y1, b), (e, y1, d), (e, y0, c)); m.face(cream_, (-e, y1, b), (-e, y0, a), (-e, y0, c), (-e, y1, d))
        for x in np.linspace(-e + .02, e - .02, 12): bar('dedad0', (x, y0, c + .02), (x, y1, d + .02), .035, .06)
    m.face(cream_, (-e, ys[0], soft[0]), (e, ys[0], soft[0]), (e, ys[0], soft[0] + thick[0]), (-e, ys[0], soft[0] + thick[0]))
    m.face(cream_, (e, ys[-1], soft[-1]), (-e, ys[-1], soft[-1]), (-e, ys[-1], soft[-1] + thick[-1]), (e, ys[-1], soft[-1] + thick[-1]))
    def under(y): return float(np.interp(y, ys, soft))
    # The granite foot, 1 m high, with a paler cap, open in front.
    for s in (-1, 1):
        for x, d in ((s*(w - .15), .3),): box(granite, x, .4, 0, d, L - .8, .98, 'u'); box('77594f', x, .4, .98, d + .08, L - .8, .05)
    box(granite, 0, B - .15, 0, W - .6, .3, .96, 'u')
    # Blue glass in fields that get lower with the roof. Every field has a thin steel lattice behind it.
    fields = np.linspace(F + .15, B - 1.4, 8)
    for s in (-1, 1):
        for y0, y1 in zip(fields, fields[1:]):
            z0, z1 = under(y0) - .02, under(y1) - .02
            if z1 < 1.15: break
            def side(k, x, a, b, c, d, z, u, v):
                p = [(x, a, z), (x, b, z), (x, b, v), (x, a, u)]; m.face(k, *(p if s > 0 else p[::-1]))
            side(frame_, s*w - s*.05, y0, y1, 0, 0, 1.05, z0, z1)
            g = .07; o = s*w - s*.02
            p = [(o, y0 + g, 1.09), (o, y1 - g, 1.09), (o, y1 - g, z1 - .06), (o, y0 + g, z0 - .06)]; m.face(blue, *(p if s > 0 else p[::-1]))
            o += s*.015; z = 1.75                                      # the white lattice that shines through, drawn on the glass
            while z < z0 - .25:
                e = y1 - g if z < z1 - .15 else y0 + g + (y1 - y0 - 2*g)*(z0 - .15 - z)/max(.01, z0 - z1)
                for d in (0, .3): p = [(o, y0 + g, z + d), (o, e - d*.4, z + d), (o, e - d*.4, z + d + .035), (o, y0 + g, z + d + .035)]; m.face('a9c4e2', *(p if s > 0 else p[::-1]))
                for i in range(6):
                    u, v = y0 + g + (e - y0 - g)*i/6, y0 + g + (e - y0 - g)*(i + 1)/6; q, r = (z + .02, z + .3) if i % 2 else (z + .3, z + .02)
                    p = [(o, u, q), (o, v, r), (o, v, r + .03), (o, u, q + .03)]; m.face('8fb0d6', *(p if s > 0 else p[::-1]))
                z += .95
            # inner side
            p = [(s*w - s*.12, y0, 1.05), (s*w - s*.12, y1, 1.05), (s*w - s*.12, y1, z1), (s*w - s*.12, y0, z0)]; m.face(('5a8cc9', PANE), *(p[::-1] if s > 0 else p))
            box(frame_, s*w - s*.05, y0, 1.05, .16, .16, z0 - 1.05, 'u')
        y = F + .15; box(truss, s*(w - .12), y, 0, .24, .26, under(y), 'u')
        # Two inner rows of steel posts with a lattice below the roof.
        for y in np.linspace(F + 1.5, B - 6.5, 6): beam(truss, (s*(w - .55), y, 0.02), (s*(w - .55), y, under(y)), .06, 6)
    for y in np.linspace(F + 1., B - 5.5, 9):
        z = under(y) - .06; bar(truss, (-w + .2, y, z), (w - .2, y, z), .07, .07); bar(truss, (-w + .2, y, z - .45), (w - .2, y, z - .45), .06, .06)
        for i in range(8):
            a, b = -w + .3 + (W - .6)*i/8, -w + .3 + (W - .6)*(i + 1)/8; beam(truss, (a, y, z - (.45 if i % 2 else 0)), (b, y, z - (0 if i % 2 else .45)), .022, 3)
    # Over the opening: the board, dark, with a rose picture as at the opening day, and a white frame.
    y = F + .12; box('e9e6df', 0, y + .1, 3.95, W - .5, .3, 1.58); quad('2a2228', -w + .45, w - .45, 4.1, 5.38, y - .06)
    for i in range(6):
        a, b = -w + .5 + (W - 1.)*i/6, -w + .5 + (W - 1.)*(i + 1)/6; quad(('b9578c', 'c96a9a', 'a94a80', '8d3d74', 'c05f92', 'b35088')[i], a, b, 4.15, 5.33, y - .075)
    for i in range(5):
        x = -w + .75 + i*1.0; quad('dfa0bf', x, x + .5, 4.15, 4.5 + .13*(i % 3), y - .085)
    # Inside: the stairs go down into the dark, a rail in the middle, lamps, the red letter board of the metro on a post beside it.
    flat('4a4644', -w + .3, w - .3, F, F + 2.6, .02)
    for i in range(16): flat(('3d3a38', '2f2d2c')[i % 2] if i < 10 else '191a1c', -w + .3, w - .3, F + 2.6 + .42*i, F + 2.6 + .42*(i + 1), .02)
    flat('0f1012', -w + .3, w - .3, F + 2.6 + .42*16, B - .8, .02)
    for x in (-w + .75, 0, w - .75):
        beam('b8bdc0', (x, F + 1.4, .95), (x, F + 3.2, .95), .03, 6); beam('b8bdc0', (x, F + 3.2, .95), (x, F + 5.4, .05), .03, 6)
        for y in (F + 1.4, F + 2.3, F + 3.2): beam('b8bdc0', (x, y, .02), (x, y, .95), .03, 6)
    quad('17181b', -w + .3, w - .3, .02, 2.6, B - 6.2)               # the dark end of the stairs
    for x in (-1.5, 1.5): box('fff6da', x, F + 2.2, 4.75, .18, 1.6, .06)
