"""One tower of flats: 16 floors with loggias, balconies at both ends between two brown fins, two high floors under a wide roof. The three towers of this street are of one design; raffle-tower/ uses this file too.
Axes of a tower: x across it, y along it, the end at low y looks to the street. Heights are above the pavement at the corner of the shops."""
import numpy as np
import curtain as cw, lattice
from curtain import unit
from frame import Frame, poly_slab, round_post
# Colours are for daylight, linear (README, colour)
WHITE, LIGHT, SLATE, WOOD, ALU = (.52, .485, .44), (.42, .375, .32), (.215, .210, .218), (.43, .240, .135), (.44, .44, .43)
LINE, BLACK, LOUVRE, SOFFIT, STEEL, LAMP = (.040, .042, .046), (.012, .013, .014), (.060, .058, .056), (.45, .40, .30), (.36, .355, .34), (.7, .68, .6)
HW, Y0, Y1 = 11.25, -21.3, 19.0                                  # half the width of the body, its two ends
TOP, STEP, BIG, ROOF, BASE = 57.23, 3.16, 60.78, 67.42, 9.83      # the highest common slab, the storey, the slab of the high floors, the roof, the garden on the shops
T = [BIG] + [TOP - STEP*k for k in range(16)]                    # T[k]: top of the white band k; T[16] is the garden
FIN0, FIN1 = .50, 1.42
WIN = 1.80                                                       # head of the windows above the floor
# Openings along a long side, (kind, from, to) in y. W wide window, w window, X louvres, V door with louvres, L open loggia, S slot. `dark`: where the wall is dark, without the brown band.
ONE = dict(row=[('W', 14.46, 17.10), ('w', 11.05, 12.77), ('X', 4.77, 9.71), ('w', 1.78, 3.54), ('L', -2.78, -.81), ('L', -5.71, -3.48), ('S', -6.91, -6.12), ('w', -10.70, -8.92), ('w', -14.47, -12.71), ('W', -18.90, -16.22)], dark=(-6.95, .10),
           high=[('W', 14.46, 17.10), ('w', 11.05, 12.77), ('X', 4.77, 9.71), ('w', 1.78, 3.54), ('W', -2.78, -.10), ('L', -5.71, -3.48), ('S', -6.91, -6.12), ('w', -10.70, -8.92)], top=[('w', 11.05, 12.77), ('X', 4.77, 9.71), ('w', 1.78, 3.54), ('W', -2.78, -.10), ('w', -5.71, -3.98), ('w', -10.70, -8.92)])
TWO = dict(row=[('W', 14.50, 17.04), ('w', 11.00, 12.67), ('V', 6.96, 8.70), ('L', 1.29, 6.17), ('S', -.20, .58), ('L', -3.08, -.80), ('w', -6.46, -4.83), ('w', -11.0, -9.30), ('w', -14.7, -13.17), ('W', -19.04, -16.60)], dark=(-4.75, 6.92),
           high=[('W', 14.50, 17.04), ('w', 11.00, 12.67), ('V', 6.96, 8.70), ('L', 1.29, 6.17), ('S', -.20, .58), ('L', -3.08, -.80), ('w', -6.46, -4.83), ('w', -11.0, -9.30)], top=[('w', 11.00, 12.67), ('V', 6.96, 8.70), ('L', 1.29, 6.17), ('w', -2.68, -.80), ('w', -6.46, -4.83), ('w', -11.0, -9.30)])

# The neighbour in raffle-tower/: no dark stretch, and the two high floors have rows of windows like the others (`mid`: how far the upper one lies above the lower one).
THREE = dict(row=[('W', 15.60, 18.40), ('w', 12.05, 13.80), ('V', 7.90, 9.60), ('L', 2.10, 7.00), ('L', -2.45, -.50), ('w', -6.10, -4.32), ('w', -10.65, -8.88), ('S', -12.90, -12.00), ('L', -15.14, -13.32), ('W', -19.18, -16.46)], dark=(18.98, 18.98), mid=3.50,
             high=[('w', 12.05, 13.80), ('V', 7.90, 9.60), ('L', 2.10, 7.00), ('w', -2.30, -.50), ('w', -6.10, -4.32), ('w', -10.65, -8.88), ('w', -15.10, -13.30), ('W', -20.10, -18.07)])


def heights(top, step, big, roof, base, win):
    """Another tower of the same design with other storeys."""
    global TOP, STEP, BIG, ROOF, BASE, WIN
    TOP, STEP, BIG, ROOF, BASE, WIN = top, step, big, roof, base, win; T[:] = [big] + [top - step*k for k in range(16)]


def grey(c, r, s=.02): return np.array(c)*(1 + r.normal(0, s))


def glass(f, a0, a1, b, z0, z1, n, out=.045, line=.055, tone=(.92, .96, 1.), kind='room', bars=(), even=.10, edge=True):
    """A window of n panes in one plane, with its dark frame."""
    F, A = f.face(b), np.linspace(a0, a1, n + 1); lattice.panes(F, A, [z0], [z1], tone=tone, tilt=.0024, bow=.003, even=even, kind=kind)
    M = A.copy(); M[0] += line*.5; M[-1] -= line*.5; lattice.uprights(F, M, [z0], [z1], line, out, .05, tone=LINE); lattice.ledges(F, A, np.array([z0 + line*.6, z1 - line*.6, *bars]), line*1.1, out + .01, .05, tone=LINE)


def casement(f, a0, a1, b, z0, z1):
    """A wing that stands open: its pale frame a little in front."""
    d = .05; f.box([a0, a1 - d, a0 + d, a0 + d], [a0 + d, a1, a1 - d, a1 - d], b + .05, b + .10, [z0, z0, z0, z1 - d], [z1, z1, z0 + d, z1], 'Frame', (.55, .55, .54))


def rail(f, a0, a1, b, z, high=.95, ends=(), n=5, tone=STEEL):
    """Steel tubes on posts, along a at the depth b; `ends`: depths to which it turns back at its two ends."""
    q = np.linspace(.16, high, n); f.bar([(a0, b, z + h) for h in q], [(a1, b, z + h) for h in q], .016, 'Rail', tone); f.box(a0 - .03, a1 + .03, b - .028, b + .028, z + high - .001, z + high + .045, 'Rail', tone)
    m = max(2, round((a1 - a0)/1.9) + 1); p = np.linspace(a0, a1, m); f.box(p - .022, p + .022, b - .022, b + .022, z - .06, z + high + .002, 'Rail', np.array(tone)*.95)
    for a, e in ends:
        f.box(a - .016, a + .016, e, b - .01, z + q[:-1] - .016, z + q[:-1] + .016, 'Rail', tone); f.box(a - .028, a + .028, e, b - .01, z + high - .003, z + high + .043, 'Rail', tone); f.box(a - .02, a + .02, (e + b)/2 - .02, (e + b)/2 + .02, z - .06, z + high, 'Rail', np.array(tone)*.95)


def louvres(f, a0, a1, z0, z1, parts):
    f.box(a0 - .02, a1 + .02, -.40, -.30, z0 - .02, z1 + .02, 'Dark', BLACK); z = np.arange(z0 + .05, z1 - .02, .105); f.hexa([[(a0, -.24, q), (a1, -.24, q), (a1, -.14, q - .05), (a0, -.14, q - .05)] for q in z], [[(a0, -.24, q + .016), (a1, -.24, q + .016), (a1, -.14, q - .034), (a0, -.14, q - .034)] for q in z], 'Frame', LOUVRE, .05)
    A = np.linspace(a0, a1, parts + 1); f.box(np.maximum(A - .035, a0), np.minimum(A + .035, a1), -.31, -.115, z0 - .02, z1 + .02, 'Frame', np.array(LOUVRE)*1.35)


def side(f, plan, r, base=True):
    """A long side of the tower; f: a = y, b outwards."""
    lo, hi = Y0 + .02, Y1 - .02; d0, d1 = plan['dark']; Z = [BASE] + [t for t in T[::-1][1:]]                        # floors from below
    for k in range(17):                                         # the white and the dark band over floor k
        t = T[16 - k] if k else None
        if k: big = k == 16; w = 1.04 if big else .78; f.box(lo - .08, hi + .08, -.25, .10 if big else .07, t - w, t, 'Tile', grey(WHITE, r, .012))
    for k in range(16):
        z0, z1 = Z[k], Z[k + 1]; w = 1.04 if k == 15 else .78; s0, s1 = z0 + .46, z0 + WIN; f.box(lo, hi, -.33, 0., s1, z1 - w + .02, 'Tile', grey(SLATE, r, .03))
        holes = sorted(plan['row'], key=lambda q: q[1]); full = [q for q in holes if q[0] in 'XLSV']
        # the brown band under the windows, broken off where the openings reach the floor
        cut = [(lo, d0), (d1, hi)]
        for _, a0, a1 in full: cut = [p for c in cut for p in ((c[0], min(c[1], a0)), (max(c[0], a1), c[1])) if p[1] - p[0] > .02]
        e = .004 if 'mid' in plan else 0.
        for a0, a1 in cut: f.box(a0 + e, a1 - e, -.33, .025, z0 - .02, s0, 'Wood', grey(WOOD, r, .05))
        zone(f, holes, lo, hi, s0 - .01, s1 + .01, r, (d0, d1), z0)
    # the two high floors
    if 'mid' in plan:
        m = BIG + plan['mid']; f.box(lo - .08, hi + .08, -.25, .07, m - .80, m, 'Tile', grey(WHITE, r, .012)); f.box(lo, hi, -.33, 0., m - 1.35, m - .78, 'Tile', SLATE); f.box(lo, hi, -.33, -.002, m + WIN + .1, ROOF - 1.3, 'Tile', LIGHT)
        for z0, z1 in ((BIG, m - 1.33), (m, m + WIN + .12)):
            zone(f, plan['high'], lo, hi, z0 - .02, z1, r, (d0, d1), z0, foot=z0 + .10, deep=.27); at = lo
            for _, a0, a1 in sorted(plan['high'], key=lambda q: q[1]) + [(0, hi, hi)]: f.box(at + .004, a0 - .004, -.33, .025, z0 - .02, z0 + .44, 'Wood', grey(WOOD, r, .05)); at = a1
        return
    m = BIG + 2.15; low, up = plan['high'], plan['top']; g0, g1 = -18.88, -12.86
    f.box(g1, hi + .30, -.25, .10, m, m + .50, 'Tile', WHITE); f.box(g1, hi, -.33, .025, m - .42, m + .01, 'Wood', WOOD); f.box(g1, 17.9, -.33, 0., m + .49, m + .98, 'Tile', SLATE); zone(f, low, g1, hi - 0., BIG - .02, m - .41, r, (d0, d1), BIG, wide=((17.10, hi),), foot=BIG + .1)
    zone(f, up, g1, 16.1, m + .97, ROOF - 1.3, r, (-5.71 - 1.2, .10), m + .98, foot=m + 1.0); f.box(17.9, hi, -1.15, 0., m + .49, ROOF - 1.3, 'Tile', SLATE); rail(f, 16.1, 17.9, -.12, m + .98, .7, n=4); f.box(16.0, 18.0, -1.9, -1.8, m + .5, ROOF - 1.3, 'Wood', np.array(WOOD)*.8)
    f.box(lo, g0, -.9, 0., BIG - .02, ROOF - 1.3, 'Tile', SLATE); z = ROOF - 1.3 - .72; n = np.linspace(g0, g1, 5); F = f.face(-.12); q = np.linspace(BIG, z, 4); lattice.panes(F, n, q[:-1], q[1:], tone=(.92, .97, 1.), tilt=.002, even=.06); lattice.uprights(F, n, [BIG], [z], .07, .07, .08, tone=LINE); lattice.ledges(F, n, q, .07, .085, .08, tone=LINE)
    f.box(g0, g1, -.35, -.12, z, ROOF - 1.28, 'Frame', LOUVRE); s = np.arange(z + .08, ROOF - 1.35, .11); f.box(g0, g1, -.13, -.06, s, s + .025, 'Frame', np.array(LOUVRE)*1.5)


def zone(f, holes, lo, hi, z0, z1, r, dark, floor, wide=(), foot=None, deep=.30):
    """The strip of wall between the bands: tiles, and the openings between them."""
    holes = sorted(holes, key=lambda q: q[1]); at = lo; s = z1 - z0
    for kind, a0, a1 in holes + [(None, hi, hi)]:
        if a0 - at > .01:                                       # a piece of wall, cut where the colour changes
            marks = [at] + [d for d in (*dark, *[w[0] for w in wide]) if at + .03 < d < a0 - .03] + [a0]
            for p, q in zip(marks[:-1], marks[1:]): c = (p + q)/2; dk = dark[0] < c < dark[1] or any(w[0] < c < w[1] for w in wide); low = floor - .02 if dark[0] < c < dark[1] else z0; f.box(p, q, -.33, -.004, low, z1, 'Tile', grey(SLATE if dk else LIGHT, r, .025))
        at = a1
        if kind is None: break
        bottom = floor if kind in 'XVLS' else (foot or z0 + .01); top = z1 - .01
        if kind in 'Ww':
            n = (3 if kind == 'W' else 2); glass(f, a0, a1, -deep, bottom, top, n, bars=())
            if r.random() < .16: w = (a1 - a0)/n; casement(f, a1 - w, a1, -deep, bottom + .06, top - .05)
        elif kind == 'X': louvres(f, a0, a1, bottom, top, 4)
        elif kind == 'S': louvres(f, a0, a1, bottom, top, 1)
        elif kind == 'V': glass(f, a0, a1, -deep, bottom, top, 2, tone=(.75, .78, .78), kind='strip')
        else: loggia(f, a0, a1, bottom, top, r)


def loggia(f, a0, a1, z0, z1, r):
    deep = 1.75; w = a1 - a0; t = np.array(SLATE)*1.1
    if r.random() < .10 and w < 3.: glass(f, a0, a1, -.22, z0 + .02, z1, 3 if w > 2.1 else 2, bars=(z0 + .95,)); return                      # closed by the people who live there
    f.box(a0 - .08, a0 + .005, -deep, -.32, z0 - .05, z1 + .05, 'Tile', LIGHT); f.box(a1 - .005, a1 + .08, -deep, -.32, z0 - .05, z1 + .05, 'Tile', LIGHT); f.box(a0, a1, -deep, -.24, z0 - .10, z0 + .01, 'Tile', (.20, .19, .18)); f.box(a0, a1, -deep, -.32, z1 - .001, z1 + .08, 'Tile', SOFFIT); f.box(a0 - .05, a1 + .05, -deep - .3, -deep - .12, z0 - .05, z1 + .05, 'Dark', BLACK)
    n = 2 if w < 3 else 3; m = a0 + w*.62; glass(f, a0, m, -deep, z0 + .01, z1, n, tone=(.8, .84, .86)); f.box(m, a1, -deep - .1, -deep + .04, z0, z1, 'Tile', np.array(LIGHT)*.95)
    rail(f, a0 + .02, a1 - .02, -.10, z0, .98, n=6)
    if r.random() < .55: x = r.uniform(m + .02, max(m + .03, a1 - .85)); f.box(x, min(x + .8, a1 - .02), -deep + .04, -deep + .36, z0 + .12, z0 + .70, 'Metal', (.52, .52, .50)); round_fan(f, x + .3, -deep + .365, z0 + .41)
    if r.random() < .35: x = r.uniform(a0 + .15, a0 + w*.4); f.box(x, x + .45, -deep + .4, -deep + .85, z0, z0 + r.uniform(.4, .8), 'Frame', grey((.22, .15, .10), r, .3))


def round_fan(f, a, b, z):
    """The dark round grille of an air conditioner."""
    q = np.linspace(0, 2*np.pi, 13)[:-1] + .26; ring = np.stack([a + .22*np.cos(q), np.full(12, b), z + .22*np.sin(q)], 1); n = np.roll(ring, -1, 0); m = np.tile([a, b, z], (12, 1)); e = np.array([0, .012, 0]); f.hexa(np.stack([m, ring, (ring + n)/2, n], 1), np.stack([m, ring, (ring + n)/2, n], 1) + e, 'Dark', (.03, .03, .032))


def end(f, r, low_door=True):
    """An end of the tower; f: a = x, b outwards from the wall. Balconies on both sides of two brown fins."""
    Z = [BASE] + T[::-1][1:]; out, OUT = 1.62, 2.40
    for s in (-1, 1):
        a = lambda x0, x1: tuple(sorted((s*x0, s*x1)))
        f.box(*a(FIN0, FIN1), -.4, 1.72, BASE - .3, ROOF - 1.3, 'Wood', grey(WOOD, r)); f.box(*a(FIN0 + .30, FIN0 + .36), 1.71, 1.735, np.array(Z[1:16]) + .55, np.array(Z[1:16]) + .61, 'Dark', BLACK)
        for k in range(17):
            z0 = Z[k]
            if k:                                               # the slab
                big = k == 16; b1, x1, h0, h1 = (OUT, HW + .085, 1.046, -.006) if big else (out, HW + .055, .786, .33); t = grey(WHITE, r, .012); f.box(*a(FIN1 - .005, x1), -.05, b1, z0 - h0, z0 - h1, 'Tile', t); f.box(*a(FIN1 + .25, x1 - .28), .05, b1 - .28, z0 - h0 - .012, z0 - h0 + .02, 'Tile', SOFFIT)
                for x in (4.0, 8.4): f.box(s*x - .07, s*x + .07, b1*.5 - .07, b1*.5 + .07, z0 - h0 - .035, z0 - h0 - .01, 'Frame', LAMP)
                if big: q = np.linspace(FIN1 + .12, HW - .02, 8); [f.box(*a(u + .012, v - .012), OUT - .12, OUT - .10, z0 - .02, z0 + .80, 'Glazing', (.10, .155, .15)) for u, v in zip(q[:-1], q[1:])]; f.box(s*(HW + .0) - .01, s*(HW + .0) + .01, .1, OUT - .13, z0 - .02, z0 + .80, 'Glazing', (.10, .155, .15)); f.box(*a(FIN1 + .1, HW + .02), OUT - .135, OUT - .085, z0 + .80, z0 + .84, 'Rail', STEEL)
                else: e = s*(HW - .02); q = sorted((s*(FIN1 + .06), e)); rail(f, *q, out - .10, z0 - h1, 1.02, ends=((e, .02),), n=6)
            if k == 16: break
            z1 = Z[k + 1]; w = 1.04 if k == 15 else .78; y0 = z0 - (.33 if k else 0.); top = z0 + 2.02
            f.box(*a(FIN1 - .02, HW - .01), -.33, 0., top, z1 - w + .02, 'Tile', grey(SLATE, r, .03)); at = FIN1 - .02
            for x0, x1 in ((2.10, 5.35), (6.90, 10.45), (HW - .01, HW)):
                f.box(*a(at, x0), -.33, -.004, y0 - .05, top + .01, 'Tile', grey(LIGHT, r, .025)); at = x1
                if x0 < HW - .1: glass(f, *a(x0, x1), -.22, y0 + .02, top, 4, line=.06, even=.12); f.box(*a(x0, x1), -.30, .02, y0 - .04, y0 + .03, 'Frame', LINE); casement(f, *a(x0 + .02, x0 + .85), -.22, y0 + .06, top - .06) if r.random() < .12 else None
            if k and r.random() < .30: x = r.uniform(2.3, 9.6); f.box(*a(x, x + .8), .25, .95, y0, y0 + r.uniform(.35, .75), 'Frame', grey((.20, .16, .12), r, .3))
            if k and r.random() < .22: x = r.choice([5.55, 5.75]); f.box(*a(x, x + .82), .02, .34, y0 + 1.55, y0 + 2.1, 'Metal', (.50, .50, .48))
        # the terrace of the high floors
        f.box(*a(HW - 1.2, HW - .01), -.89, 0., BIG - .02, ROOF - 1.31, 'Tile', SLATE); b = -1.9; x0, x1 = FIN1 - .1, HW - .3; M = np.linspace(*a(x0, x1), 7); F = f.face(b); f.box(*a(x0, x1), b - .16, b - .10, BIG - .02, ROOF - 1.3, 'Dark', BLACK); q = np.array([BIG, BIG + 2.62, ROOF - 1.3]); lattice.panes(F, M, q[:-1], q[1:], tone=(.8, .84, .84), tilt=.002, even=.1); lattice.uprights(F, M, [q[0]], [q[-1]], .09, .06, .08, tone=LINE); lattice.ledges(F, M, [q[0] + .05, q[1], q[2] - .05], .10, .072, .08, tone=LINE)
        f.box(*a(HW - .34, HW - .29), -2., -.8, BIG - .02, ROOF - 1.3, 'Tile', LIGHT); f.box(*a(FIN1 - .3, FIN1 - .02), -2.2, -.3, BIG - .02, ROOF - 1.3, 'Wood', WOOD)
    z = np.arange(BASE, ROOF - .9, .60); f.box(-FIN0 - .02, FIN0 + .02, .2, 1.28, BASE - .3, ROOF - .45, 'Metal', np.array(ALU)*.45); f.box(-FIN0 - .01, FIN0 + .01, 1.1, 1.34, z + .012, np.minimum(z + .588, ROOF - .46), 'Metal', ALU, .025)


def tower(f, west, east, r, box_side=-1):
    """f: the axes of the tower. west, east: plans of the sides at low and high x."""
    sides = [(f.sub((-HW, 0.), (0, 1), (-1, 0)), west), (f.sub((HW, 0.), (0, 1), (1, 0)), east)]
    for s, plan in sides:
        side(s, plan, r); own = sorted([(a0, a1) for k, a0, a1 in plan['row'] + plan['high'] + plan.get('top', []) if k == 'L']); lo, hi = min(a for a, _ in own) - .3, max(a for _, a in own) + .3
        s.box([Y0 + .32, hi], [lo, Y1 - .32], -HW + 1., -.42, BASE - .3, BIG + .3, 'Dark', BLACK); s.box(lo - .1, hi + .1, -HW + 1., -2.1, BASE - .3, ROOF - 1.35, 'Dark', BLACK); e = .01 if 'mid' in plan else 0.; s.box([-19.0, hi + e], [lo - e, 15.8], -HW + 1., -.62, BIG, ROOF - 1.35, 'Dark', BLACK)
    f.box(-HW + 2.3, HW - 2.3, Y0 + 2.4, Y1 - 2.4, BASE - .3, ROOF - 1.36, 'Dark', BLACK)
    ends = [f.sub((0., Y0), (1, 0), (0, -1)), f.sub((0., Y1), (1, 0), (0, 1))]
    for e in ends: end(e, r); e.box(-HW + .35, HW - .35, -.60, -.42, BASE - .3, BIG - .1, 'Dark', BLACK)
    # floor of the terraces, the roof with its slot at both ends, its brown underside, the rail on it
    f.box(-HW + .01, HW - .01, [Y0 - .1, Y1 - 2.6], [Y0 + 2.6, Y1 + .1], BIG - .3, BIG - .015, 'Tile', LIGHT); o, y0, y1, zr = HW + .72, Y0 - 2.30, Y1 + 2.75, ROOF - 1.27
    line = [(-o, y0), (-.55, y0), (-.55, y0 + 1.05), (.55, y0 + 1.05), (.55, y0), (o, y0), (o, y1), (.55, y1), (.55, y1 - 1.05), (-.55, y1 - 1.05), (-.55, y1), (-o, y1)]
    poly_slab(f, line, zr, ROOF, 'Tile', WHITE)
    for s in (-1, 1):
        for a, b in ((y0 + .35, Y0 + 2.4), (Y1 - 2.4, y1 - .35)): f.box(*sorted((s*(FIN1 + .02), s*(o - .35))), a, b, zr - .05, zr + .02, 'Wood', np.array(WOOD)*1.05); [f.box(s*x - .09, s*x + .09, (a + b)/2 - .09, (a + b)/2 + .09, zr - .075, zr - .04, 'Frame', LAMP) for x in (4., 8.)]
        f.box(*sorted((s*(HW + .06), s*(o - .20))), y0 + .36, y1 - .36, zr - .03, zr + .02, 'Wood', np.array(WOOD)*1.05)
    f.box(-o + .3, o - .3, y0 + 1.5, y1 - 1.5, ROOF - .02, ROOF + .03, 'Tile', (.30, .295, .285))
    t = [f.sub((0., y0 + .30), (1, 0), (0, -1)), f.sub((0., y1 - .30), (1, 0), (0, 1))]
    for e in t: [rail(e, *sorted((s*.85, s*(o - .30))), 0., ROOF, .85, n=4) for s in (-1, 1)]
    for s in (-1, 1): rail(f.sub((s*(o - .30), 0.), (0, 1), (s, 0)), y0 + .36, y1 - .36, 0., ROOF, .85, n=4)
    # the box of the lifts, chimneys, a mast
    more = ROOF - 67.42; x0, x1 = sorted((box_side*10.45, box_side*-2.2)); f.box(x0, x1, -3.2, 10.7, ROOF - .02, 71.66 + more, 'Tile', SLATE); f.box(x0 - .06, x1 + .06, -3.26, 10.76, 71.62 + more, 71.84 + more, 'Frame', LINE); s = -box_side
    f.box([s*5. - .5, s*5. - .5, s*8. - .4], [s*5. + .5, s*5. + .5, s*8. + .4], [-14., 13., 4.], [-12.6, 14.4, 5.2], ROOF, [ROOF + 1.3, ROOF + 1.3, ROOF + 1.1], 'Metal', (.40, .40, .39)); f.box(x0 + .6, x1 - .6, -2., 9., 71.8 + more, 71.9 + more, 'Tile', (.3, .3, .29))
