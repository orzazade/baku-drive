"""`Flat`: a closed box, pale grey boards, a ribbon of tinted windows, a flat solid roof, straight stairs in the same dress.

Measured on photos of the bridge on Heydar Aliyev avenue (from 27 and 52 m): lower boards, glass and upper boards are each a third of the height, 1.3 m; panes .8 wide; the front of the pillar stands flush with the beam."""
from parts import *

HALF, LOW, SILL, HEAD, TOP = 1.8, -.55, .80, 2.06, 3.36
FLOORY = HALF - .14; CEIL = HEAD + .16
BOARD = 'f3f1ea'; BAR = '4a4f53'; UNDER = LOW + .005
Y3 = np.linspace(-HALF + .03, HALF - .03, 3)


def bands(z0, z1, cuts): z = [z0, *[z0 + (z1 - z0)*c for c in cuts], z1]; return list(zip(z, z[1:]))


def pane(p, line, a, b, open_a, open_b):
    """One tinted pane: dark above, where it mirrors the sky; below one sees light from the far windows between their bars."""
    i = line.seg(a); q = lambda w, d: np.array(line.at(i, w, d)); n = np.array([*line.n[i], 0]); t = np.array([*line.t[i], 0]); r = p.r.normal(size=2)*(.004 if not (open_a or open_b) else 0); zm = SILL + (HEAD - SILL)*.5; m = n + t*r[0] + np.array([0, 0, r[1]]); k = float(p.r.uniform(.8, 1.1)) if not (open_a or open_b) else 1.
    top, low = np.array([.60, .63, .66])*k, np.array([.70, .82, .81])*k; w = [a, b]
    if not (open_a or open_b) and p.r.random() < .55: c = a + (b - a)*p.r.uniform(.2, .8); w = [a, c, min(c + .05, b), b]
    for j in range(len(w) - 1):      # in three where a bar of the far side stands behind
        C, D = q(w[j], -.05), q(w[j + 1], -.05); p.quad('Pane', [(*C, SILL), (*D, SILL), (*D, zm), (*C, zm)], m, None, low if j != 1 else top); p.quad('Pane', [(*C, zm), (*D, zm), (*D, HEAD), (*C, HEAD)], m, None, top)
    A, B = q(a, -.062), q(b, -.062); p.quad('Pane', [(*A, SILL), (*B, SILL), (*B, HEAD), (*A, HEAD)], -n, None, np.array([.5, .6, .62]))


def wall(p, line, bars, caps=(False, False), low=LOW, joints=()):
    p.sweep('Steel', line, [(-.10, low + .03), (-.03, low + .03), (-.03, SILL - .01), (-.10, SILL - .01)], DARK, caps); p.sweep('White', line, [(-.17, -.32), (-.08, -.32), (-.08, SILL), (-.17, SILL)], 'e9e8e2', caps)
    p.sweep('Steel', line, [(-.10, HEAD + .01), (-.03, HEAD + .01), (-.03, TOP - .03), (-.10, TOP - .03)], DARK, caps); p.sweep('White', line, [(-.17, HEAD), (-.08, HEAD), (-.08, HEAD + .22), (-.17, HEAD + .22)], 'e9e8e2', caps)
    J = sorted(set([*joints, *[float(s) for s in line.S]]))
    for z0, z1 in bands(low, SILL - .012, (.34, .67)) + bands(HEAD + .012, TOP - .02, (.36, .72)):
        c = lin(BOARD)*float(p.r.uniform(.97, 1.))
        for a, b in zip(J, J[1:]):
            if b - a > .02: p.slab('White', line, line.seg(a), a, b, z0 + .006, z1 - .006, d=(-.05, 0), tint=c*float(p.r.uniform(.97, 1.)), bulge=.0025, gap=.003, uv='board')
    for s, c in (([(-.12, SILL - .02), (-.012, SILL - .02), (-.012, SILL + .03), (-.12, SILL + .03)], BAR), ([(-.12, HEAD - .03), (-.012, HEAD - .03), (-.012, HEAD + .02), (-.12, HEAD + .02)], BAR), ([(-.12, TOP - .035), (.01, TOP - .035), (.01, TOP + .02), (-.12, TOP + .02)], 'dfe0de'), ([(-.26 + .022*cos(a), .96 + .022*sin(a)) for a in np.linspace(0, tau, 7)[:-1]], 'a9adb0')): p.sweep('Steel', line, s, c, caps)
    ends = [0., float(line.S[-1])]; X = sorted({*[round(float(b), 6) for b in bars], *[float(s) for s in line.S]})
    for a, b in zip(X, X[1:]): pane(p, line, a, b, a == ends[0] and not caps[0], b == ends[1] and not caps[1])
    for b in [*bars, *[float(s) for s in line.S[1:-1]]]: p.post('Steel', line, b, SILL + .02, HEAD - .02, (-.075, -.022), .035, BAR)
    for b in bars[::3]:
        i = line.seg(b); q = [line.at(i, b, d) for d in (-.11, -.26)]; p.rod('Steel', [(*q[0], .86), (*q[1], .955)], .009, 4, 'a9adb0', caps=(False, False)); p.box('Steel', (q[0][0] - .02, q[0][1] - .02, .82), (q[0][0] + .02, q[0][1] + .02, .90), BAR)


def skins(p, A, B, floor=True):
    """Floor, ceiling, roof and the dark plate over the underside between two wall lines."""
    o = lambda d: A.inset(d) + B.inset(d)[::-1]
    if floor: p.plate('Floor', o(-.14), 0.)
    p.plate('Steel', o(-.06), LOW + .036, False, DARK); p.plate('White', o(-.12), CEIL, False, 'f2f2ee'); p.plate('White', o(-.06), TOP - .05, True, 'c9c8c2')


def under(p, xs, ys=Y3, z=UNDER):
    for i, j, O in cells(xs, ys, .004): p.tile('White', O, z, LOW + .04, lin('d8d6ce')*float(p.r.uniform(.95, 1.)), .002)


def straight(p, x0, x1, bars, caps=(False, False), floor=True, low=LOW, tiles=True):
    L = [Line([(x0, s*HALF), (x1, s*HALF)], s) for s in (-1, 1)]
    for l in L: wall(p, l, [b - x0 for b in bars], caps, low)
    skins(p, *L, floor)
    if tiles: under(p, [x0, x1] if x1 - x0 < 5 else [x0, 0, x1])


BARS = [.4, 1.2, 2., 2.8, 3.6]


def deck(): p = Piece('FlatDeck', 'Four metres of closed corridor: five panes a side', limit=12000, seed=21); straight(p, 0, 4, BARS); p.hit = [dict(middle=[2, 0, 1.4], size=[4, 3.6, 3.95])]; return p


def middle():
    p = Piece('FlatMiddle', 'Over the middle pillar, with a cross beam under it', limit=20000, seed=22); L = [Line([(-4, s*HALF), (0, s*HALF), (4, s*HALF)], s) for s in (-1, 1)]
    for l in L: wall(p, l, [b for b in np.arange(.4, 8, .8) if abs(b - 4) > .01])
    skins(p, *L); under(p, [-4, 0, 4]); p.box('White', (-.62, -HALF + .012, LOW - .08), (.62, HALF - .012, LOW + .02), BOARD, bevel=.015); p.hit = [dict(middle=[0, 0, 1.4], size=[8, 3.6, 3.95])]; return p


def pillar(): p = Piece('FlatPillar', 'Pillar with sharp corners, its front flush with the beam', limit=6000, seed=23); p.hit = [boxy(p, 0, 0, .48, HALF - .02, LOW + .012, tint=BOARD)]; return p


def head_on(): p = Piece('FlatHeadOn', 'End of the bridge, the stairs go straight on', limit=15000, seed=24); straight(p, 0, 4, BARS); p.hit = [boxy(p, 2, 0, .7, 1.45, LOW + .012, tint=BOARD), dict(middle=[2, 0, 1.4], size=[4, 3.6, 3.95])]; return p


def head(name, s):
    p = Piece(name, 'End of the bridge, the stairs go down to the ' + ('left' if s > 0 else 'right'), limit=20000, seed=25); q = HALF
    with p.at(np.diag([1., s, 1., 1.])):
        A, B = Line([(0, -q), (2 + q, -q), (2 + q, 2)], -1), Line([(0, q), (2 - q, q), (2 - q, 2)], 1); wall(p, A, [.4, 1.2, 2., 2.8, 4.6, 5.4, 6.2, 7.0]); wall(p, B, []); skins(p, A, B)
        under(p, [0, 2, 2 + q - .03]); under(p, [2 - q + .03, 2, 2 + q - .03], [Y3[-1], 2]); h = boxy(p, 1.25, 0, .7, 1.45, LOW + .012, tint=BOARD)
    p.hit = [h, dict(middle=[2, .1*s, 1.4], size=[4, 3.8, 3.95])]; return p


def flight():
    p = Piece('FlatFlight', 'Ten steps down, 3 m on and 1.5 m down', limit=15000, seed=26)
    with p.at(SHEAR): straight(p, 0, 3, [.375, 1.125, 1.875, 2.625], floor=False)
    stairs(p, FLOORY); p.hit = [dict(middle=[x + .5, 0, -.5*(x + .5) + 1.4], size=[1, 3.6, 4.2]) for x in (0, 1, 2)]; return p


def rest(): p = Piece('FlatRest', 'Landing between two flights, on its own wall', limit=8000, seed=27); straight(p, 0, 1.5, [.375, 1.125]); p.hit = [boxy(p, .75, 0, .3, 1.45, LOW + .012, ground=-13.5, tint=BOARD), dict(middle=[.75, 0, 1.4], size=[1.5, 3.6, 3.95])]; return p


def foot():
    p = Piece('FlatFoot', 'Way in at the ground, open at the far end', limit=12000, seed=28); L, q = 2.3, HALF; straight(p, 0, L, [.375, 1.125, 1.875], caps=(False, True), floor=False); p.plate('Floor', [(0, -FLOORY), (L + .034, -FLOORY), (L + .034, FLOORY), (0, FLOORY)], 0.)
    for i in (1, 2): p.box('Floor', (L, -q + .14 - .02*i, -2.5), (L + .04 + .32*i, q - .14 + .02*i, -.16*i), 'e6e3da', bevel=.012, skip='xz')
    for s in (-1, 1):
        y0, y1 = sorted((s*(q - .2), s*(q + .025))); p.box('Floor', (.002, y0, -2.5), (L + .04, y1, .16), 'd2cfc6', bevel=.012); y0, y1 = sorted((s*(q - .26), s*(q + .016))); p.box('White', (L - .34, y0, .1), (L + .03, y1, HEAD + .1), BOARD, bevel=.008)
    p.quad('Floor', [(L + .034, -FLOORY, -.3), (L + .034, FLOORY, -.3), (L + .034, FLOORY, 0), (L + .034, -FLOORY, 0)], (1, 0, 0), None, 'dcd9d0'); p.quad('Floor', [(.004, -FLOORY, -2.5), (.004, FLOORY, -2.5), (.004, FLOORY, LOW + .08), (.004, -FLOORY, LOW + .08)], (-1, 0, 0), None, 'dcd9d0')
    for z0, z1 in bands(HEAD + .06, TOP - .04, (.36, .72)): p.box('White', (L - .3, -q + .008, z0 + .006), (L + .022, q - .008, z1 - .006), BOARD)
    p.box('Steel', (L - .2, -q + .02, HEAD + .09), (L + .008, q - .02, TOP - .06), DARK); p.box('Steel', (L - .3, -q - .012, TOP - .034), (L + .034, q + .012, TOP + .024), 'dfe0de')
    p.hit = [dict(middle=[L/2, s*q, -.1], size=[L, .4, 4.8]) for s in (-1, 1)] + [dict(middle=[L/2, 0, 2.7], size=[L, 3.6, 1.3])]; return p


PIECES = [deck, middle, pillar, lambda: head('FlatHeadLeft', 1), lambda: head('FlatHeadRight', -1), head_on, flight, rest, foot]
