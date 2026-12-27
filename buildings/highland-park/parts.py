"""Building blocks: railings, lamps, benches, steps, floors. All go into one Piece (street-life/shapes.py): x, y, z as in shape.py."""
import numpy as np
from math import sin, cos, pi, tau, hypot, degrees, atan2, radians
import shapes
from shapes import turn, lin, ears

shapes.TILE.update(Floor=3.6, Stone=2., Clad=4.8, Slate=1., Bronze=.6, Glass=1.)
IVORY, WALL, STEEL, WOOD, WHITE = 'e2d6bf', 'd2c2a8', '34363a', '6e4a2c', 'e6decd'
RAIL = 1.05                                                         # height of the railings
nudge = lambda p, k=.03: tuple(np.clip(lin(IVORY)*(1 + p.r.normal(0, k)), 0, 1))          # no two stones quite alike


def clip(T, axis, at, keep):
    """A convex polygon cut at x or y = at; keep: -1 the low side, 1 the high side."""
    out = []
    for i in range(len(T)):
        a, b = T[i], T[(i + 1) % len(T)]; da, db = (a[axis] - at)*keep, (b[axis] - at)*keep
        if da >= 0: out.append(a)
        if da*db < 0: t = da/(da - db); q = a + t*(b - a); q[axis] = at; out.append(q)
    return out


def floor(p, mat, poly, z, cell=4., y0=0., low=None, high=None, tint=IVORY, turned=0., size=(3.6, 3.6)):
    """A paved floor: the outline cut into cells, so that every few metres has a shade of its own. turned: way of the pattern, degrees. size: metres of one picture."""
    P = np.asarray(poly, float); a = P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]; P = P if a.sum() > 0 else P[::-1]; c, s = cos(radians(turned)), sin(radians(turned)); base = lin(tint); V, F, k = [], [], 0
    for t in ears(P):
        T = [P[i].copy() for i in t]
        for yy, side in ((low, 1), (high, -1)):
            if yy is not None and T: T = clip(T, 1, yy, side)
        if len(T) < 3: continue
        Q = np.array(T); xs = np.arange(np.floor(Q[:, 0].min()/cell), np.floor(Q[:, 0].max()/cell) + 1)*cell
        for x in xs:
            U = clip(clip(T, 0, x, 1), 0, x + cell, -1) if len(T) > 2 else []
            if len(U) < 3: continue
            Y = np.array(U)[:, 1]
            for j in range(int(np.floor((Y.min() - y0)/cell)), int(np.floor((Y.max() - y0)/cell)) + 1):
                W = clip(U, 1, y0 + j*cell, 1); W = clip(W, 1, y0 + (j + 1)*cell, -1) if len(W) > 2 else []
                if len(W) < 3: continue
                W = np.array(W); g = sum(np.cross(W[i] - W[0], W[i + 1] - W[0]) for i in range(1, len(W) - 1))
                if abs(g) < 1e-5: continue
                V.append(np.column_stack([W, np.full(len(W), z)])); F += [(k, k + i, k + i + 1) for i in range(1, len(W) - 1)]; k += len(W)
    if not V: return
    for i in range(len(P)):                                         # its edge, down to the body that carries it
        a, b = P[i], P[(i + 1) % len(P)]
        if (low is None or min(a[1], b[1]) >= low - 1e-6) and (high is None or max(a[1], b[1]) <= high + 1e-6): p.poly(mat, [(*a, z - .0125), (*b, z - .0125), (*b, z), (*a, z)], None, tint)
    V = np.concatenate(V); tone = 1 + .05*np.sin(V[:, 0]*.31 + 1.3)*np.sin(V[:, 1]*.23) + .035*np.sin(V[:, 0]*.9 - V[:, 1]*.7); uv = np.stack([(V[:, 0]*c + V[:, 1]*s)/size[0], (-V[:, 0]*s + V[:, 1]*c)/size[1]], 1); p.add(mat, V, np.tile([0, 0, 1.], (len(V), 1)), uv, F, np.clip(base*tone[:, None], 0, 1))


def sweep(p, mat, prof, path, tint=IVORY, caps=(True, True)):
    """A closed outline (outwards, up), against the clock when one looks back along the way, drawn along a line of corners (x, y, z) with mitres. Outwards is to the right of the way."""
    P = np.asarray(path, float); O = np.asarray(prof, float); d = np.diff(P[:, :2], axis=0); L = np.linalg.norm(d, axis=1); d = d/L[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); M = []
    for i in range(len(P)):
        if i in (0, len(P) - 1): m = n[0] if i == 0 else n[-1]
        else: m = n[i - 1] + n[i]; m = m/(m@n[i])
        M.append(m)
    R = np.array([[[*(q[:2] + m*a), q[2] + b] for a, b in O] for q, m in zip(P, M)]); e = np.roll(O, -1, 0) - O; l = np.linalg.norm(e, axis=1); run = np.r_[0, np.cumsum(l)]; far = np.r_[0, np.cumsum(L)]; T = shapes.TILE[mat] if mat in shapes.TILE else 1.; o = p.r.random(2)
    for i in range(len(L)):
        for j in range(len(O)):
            k = (j + 1) % len(O); f, u = e[j]/l[j]; N = np.array([n[i][0]*u, n[i][1]*u, -f]); Q = [R[i, j], R[i + 1, j], R[i + 1, k], R[i, k]]; g = np.cross(Q[1] - Q[0], Q[2] - Q[0]); g = g/np.linalg.norm(g); g = g if g@N > 0 else -g
            p.oriented(mat, Q, [g]*4, [((far[i])/T + o[0], run[j]/T + o[1]), (far[i + 1]/T + o[0], run[j]/T + o[1]), (far[i + 1]/T + o[0], run[j + 1]/T + o[1]), (far[i]/T + o[0], run[j + 1]/T + o[1])], [(0, 1, 2), (0, 2, 3)], tint)
    for k, (i, w) in enumerate(((0, -d[0]), (len(P) - 1, d[-1]))):
        if caps[k]: p.oriented(mat, R[i], [[*w, 0]]*len(O), O/T + o, ears(O if shapes_area(O) > 0 else O[::-1]) if shapes_area(O) > 0 else [tuple(len(O) - 1 - q for q in t) for t in ears(O[::-1])], tint)


def shapes_area(O): O = np.asarray(O); return .5*(O[:, 0]*np.roll(O[:, 1], -1) - np.roll(O[:, 0], -1)*O[:, 1]).sum()


BALUSTER = [(.082, .120), (.082, .200), (.066, .214), (.058, .236), (.074, .256), (.060, .272), (.082, .330), (.093, .385), (.090, .435), (.070, .510), (.049, .585), (.040, .655), (.043, .705), (.062, .722), (.062, .740), (.046, .752), (.060, .792), (.076, .806), (.076, .872)]
IN = -.32                                                           # middle of the railing, from the edge of the terrace


def pier(p, x, y, z, way, wide=.50, top=RAIL + .02):
    """A pier in the railing with sunk panels and a cap."""
    h = wide/2; c = nudge(p)
    with p.at(turn(z=degrees(way), at=(x, y, z))):
        p.box('Stone', (-h - .03, -h - .03, -.02), (h + .03, h + .03, .173), c, bevel=.014); p.box('Stone', (-h + .018, -h + .018, .15), (h - .018, h - .018, top - .15), c)
        for a in range(4):                                          # raised frame round a sunk field
            e, g = (h, h) if a % 2 else (h - .003, h + .0025)       # frames of two sides meet at a corner: never in one plane
            with p.at(turn(z=90*a)):
                for lo, hi in (((-e, -g, .160), (-h + .085, -h + .03, top - .16)), ((h - .085, -g, .160), (e, -h + .03, top - .16)), ((-h + .085, -g, .160), (h - .085, -h + .03, .27)), ((-h + .085, -g, top - .27), (h - .085, -h + .03, top - .16))): p.box('Stone', lo, hi, c, skip='Y')
        p.box('Stone', (-h - .02, -h - .02, top - .165), (h + .02, h + .02, top - .115), c, bevel=.012); p.box('Stone', (-h - .055, -h - .055, top - .12), (h + .055, h + .055, top), c, bevel=.018)


def rail(p, path, step=.255, bay=3.85, ends=(True, True), lamps=()):
    """Balustrade along the edge of a terrace or down beside a side stair: plinth, balusters, cap, piers at the corners and every few metres."""
    P = np.asarray(path, float); d = np.diff(P[:, :2], axis=0); L = np.linalg.norm(d, axis=1); d = d/L[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); C = []
    for i in range(len(P)):
        if i in (0, len(P) - 1): m = n[0] if i == 0 else n[-1]
        else: m = n[i - 1] + n[i]; m = m/(m@n[i])
        C.append([*(P[i, :2] + m*IN), P[i, 2]])
    C = np.array(C); w = .17; sweep(p, 'Stone', [(-w - .02, 0), (w + .02, 0), (w + .02, .125), (w - .02, .165), (-w + .02, .165), (-w - .02, .125)], C, nudge(p)); t = RAIL
    sweep(p, 'Stone', [(-.105, t - .215), (.105, t - .215), (.13, t - .165), (.18, t - .145), (.18, t - .035), (.155, t), (-.155, t), (-.18, t - .035), (-.18, t - .145), (-.13, t - .165)], C, nudge(p)); spots = []
    for i in range(len(L)):
        a, b = C[i], C[i + 1]; l = hypot(*(b - a)[:2]); u = (b - a)/l; m = max(1, round(l/bay)); way = atan2(u[1], u[0])
        for k in range(m + 1):
            if (k == 0 and i > 0) or (k == 0 and not ends[0]) or (k == m and i == len(L) - 1 and not ends[1]): continue
            q = a + u*l*k/m
            if any(hypot(q[0] - s[0], q[1] - s[1]) < .75 for s in lamps): continue
            pier(p, *q, way)
        for k in range(m):
            s0, s1 = l*k/m + .34, l*(k + 1)/m - .34; c = max(1, round((s1 - s0)/step))
            for j in range(c):
                q = a + u*(s0 + (j + .5)*(s1 - s0)/c)
                if any(max(abs((q - s)[:2]@u[:2]), abs((q - s)[0]*u[1] - (q - s)[1]*u[0])) < .60 for s in np.array(lamps).reshape(-1, 3)): continue
                spots.append(q)
    for q in spots:
        with p.at(turn(at=tuple(q))): p.lathe('Stone', BALUSTER, 10, nudge(p, .025), sharp=50)


def globe(p, x, y, z, k=1.):
    with p.at(turn(at=(x, y, z), size=k)):
        p.lathe('Bronze', [(.0, -.17), (.045, -.16), (.055, -.10), (.10, -.06), (.125, -.045), (.125, -.015), (.09, 0), (.0, .002)], 10, 'c8bca6')
        p.lathe('Globe', [(.085, .0), (.128, .10), (.162, .22), (.172, .31), (.160, .385), (.128, .43), (.075, .455), (.060, .475), (.052, .52), (.022, .555), (.012, .60), (0, .61)], 14, 'fbf8f0', sharp=60)


def leaves(p, z0, z1, r0, r1, n, out=.05, tint='e8d8b0'):
    """A wreath of standing bronze leaves round a column, tips bent outwards."""
    for i in range(n):
        a = i*tau/n; c, s = cos(a), sin(a); w = pi*(r0 + r1)/n*.92; Q = []
        for t, k, o in ((0, .9, .004), (.25, 1.05, .020), (.55, 1.1, .030), (.80, .85, out*.8), (.95, .5, out*1.25), (1., .12, out)):
            r = r0 + (r1 - r0)*t + o; z = z0 + (z1 - z0)*t; Q.append([(c*(r + b) - s*w*k*e, s*(r + b) + c*w*k*e, z) for e, b in ((-.5, -.012), (-.25, .006), (0, .022), (.25, .006), (.5, -.012))])
        Q = np.array(Q); G = np.concatenate([Q, (Q - [c*.007, s*.007, 0])[:, ::-1], Q[:, :1]], 1); G = np.concatenate([np.tile(G[:1].mean(1, keepdims=True), (1, G.shape[1], 1)), G, np.tile(G[-1:].mean(1, keepdims=True), (1, G.shape[1], 1))]); p.grid('Bronze', G, tint)          # a closed leaf, 7 mm thick


def lamp(p, x, y, z, way=0.):
    """The candelabrum: marble pier, bronze foot with leaves, eight-sided marble shaft, bronze ring with four globes and a fifth on top. 7.3 m."""
    c = nudge(p); h = .52; T = 1.09
    with p.at(turn(z=degrees(way), at=(x, y, z))):
        p.box('Stone', (-h - .07, -h - .07, -.02), (h + .07, h + .07, .13), c, bevel=.02); p.box('Stone', (-h, -h, .11), (h, h, T - .14), c); p.box('Stone', (-h - .04, -h - .04, T - .15), (h + .04, h + .04, T - .09), c, bevel=.015); p.box('Stone', (-h - .10, -h - .10, T - .10), (h + .10, h + .10, T), c, bevel=.02)
        q = pi/8; B = lambda pr, n=8, t='a99a80': p.lathe('Bronze', pr, n, t, sharp=20, start=q)
        p.box('Bronze', (-.47, -.47, T - .01), (.47, .47, T + .045), 'a99a80', bevel=.012); B([(.455, T + .04), (.44, T + .09), (.36, T + .15), (.30, T + .20), (.275, T + .26), (.275, T + .31), (.31, T + .33), (.31, T + .37), (.27, T + .39), (.29, T + .46), (.325, T + .60), (.325, T + .72), (.285, T + .90), (.275, T + .97), (.20, T + .975)])
        leaves(p, T + .42, T + .90, .265, .295, 16, .045); leaves(p, T + .045, T + .19, .40, .31, 12, .02)
        p.lathe('Stone', [(.245, T + .96), (.215, T + 3.22)], 8, c, sharp=10, start=q, uv=(0, 0, .7, 1.13)); Z = T + 3.17
        B([(.19, Z - .02), (.27, Z), (.29, Z + .05), (.25, Z + .10), (.25, Z + .30), (.29, Z + .34), (.27, Z + .40), (.20, Z + .42)]); leaves(p, Z + .10, Z + .34, .24, .25, 12, .05)
        p.lathe('Stone', [(.195, Z + .40), (.18, Z + 1.36)], 8, c, sharp=10, start=q, uv=(0, 0, .6, .5))
        ring = [(.62*cos(a), .62*sin(a), Z + .60) for a in np.linspace(0, tau, 33)[:-1]]; p.rod('Bronze', ring, .042, 8, 'b8a888', close=True)
        for i in range(48): a = i*tau/48; r = .62; P = [(r*cos(a - .05), r*sin(a - .05), Z + .55), ((r + .055)*cos(a), (r + .055)*sin(a), Z + .60), (r*cos(a + .05), r*sin(a + .05), Z + .65)]; p.rod('Bronze', P, .018, 4, 'd8c69c')
        for i in range(4):                                          # arms: a scroll under the ring, a cup, a globe
            a = pi/4 + i*pi/2; ca, sa = cos(a), sin(a); W = lambda r, zz: (r*ca, r*sa, Z + zz); p.rod('Bronze', [W(.22, .12), W(.34, .13), W(.46, .22), W(.58, .36), W(.70, .47), W(.80, .52), W(.86, .46), W(.83, .40), W(.77, .42)], [.045, .055, .045, .042, .045, .042, .035, .028, .018], 7, 'b8a888'); p.rod('Bronze', [W(.24, .32), W(.38, .30), W(.44, .22)], [.03, .03, .012], 6, 'b8a888')
            p.rod('Bronze', [W(.64, .60), W(.76, .60)], .05, 8, 'b8a888'); p.rod('Bronze', [W(.76, .50), W(.76, .80)], [.055, .045], 8, 'b8a888'); globe(p, .76*ca, .76*sa, Z + .97)
        B([(.17, Z + 1.34), (.235, Z + 1.36), (.215, Z + 1.42), (.18, Z + 1.55), (.20, Z + 1.72), (.255, Z + 1.80), (.255, Z + 1.85), (.13, Z + 1.88), (.075, Z + 1.95), (.10, Z + 2.02), (.065, Z + 2.10), (.055, Z + 2.18), (.0, Z + 2.19)]); leaves(p, Z + 1.42, Z + 1.76, .175, .185, 8, .045); globe(p, 0, 0, Z + 2.34, 1.08)


def bench(p, x, y, z, way, back=True):
    """Dark steel wedges, a seat (and back) of narrow boards across. The front looks to -y before it is turned."""
    long = 2.45
    with p.at(turn(z=way, at=(x, y, z))):
        for e in (-long/2 + .10, 0, long/2 - .10):
            foot = [(-.15, 0), (.13, 0), (.24, .40), (.30, .43), (-.27, .43)] if not back else [(-.17, 0), (.15, 0), (.29, .40), (.375, .74), (.335, .75), (.25, .435), (-.27, .43)]; p.prism('Steel', [(a, b) for a, b in foot], e - .035, e + .035, 'x', STEEL)
        line = [(-.29, .425), (-.24, .455), (0, .450), (.22, .455)] if not back else [(-.29, .425), (-.24, .455), (.02, .435), (.20, .455), (.28, .52), (.36, .70), (.41, .83)]
        if not back: line += [(.29, .435)]
        for i in range(27):
            a = -long/2 + (i + .5)*long/27; w = long/27*.41; t = lin(WOOD)*p.r.uniform(.75, 1.3); up = [np.array(q) for q in line]; nrm = []
            for k in range(len(up)): q = up[min(k + 1, len(up) - 1)] - up[max(k - 1, 0)]; q = q/np.linalg.norm(q); nrm.append(np.array([-q[1], q[0]]))
            O = [tuple(q) for q in up] + [tuple(q + m*.028) for q, m in zip(up[::-1], nrm[::-1])]; p.prism('Paint', O, a - w, a + w, 'x', t)


def bin_(p, x, y, z, way=0.):
    """Litter bin: dark frame, brown slats, a hoop over it."""
    with p.at(turn(z=way, at=(x, y, z))):
        p.box('Steel', (-.19, -.19, 0), (.19, .19, .06), STEEL); p.box('Steel', (-.165, -.165, .05), (.165, .165, .70), '1d1e20')
        for a in range(4):
            with p.at(turn(z=90*a)):
                for i in range(5): u = -.17 + i*.075; p.box('Paint', (u, -.195, .06), (u + .055, -.17, .69), tuple(lin('4a3323')*p.r.uniform(.8, 1.2)))
        for s in (-1, 1): p.box('Steel', (s*.20 - .012, -.03, .02), (s*.20 + .012, .03, .92), STEEL)
        p.box('Steel', (-.215, -.027, .90), (.215, .027, .925), STEEL)


def steps(p, y0, z0, n, half, go=.37, rise=.15, deep=3.5, lights=True, toe=.028):
    """A flight that falls towards -y from (y0, z0): treads of single slabs over a body."""
    y1, z1 = y0 - n*go, z0 - n*rise
    P = [(y0, z0 - .05)] + [q for i in range(n) for q in ((y0 - i*go, z0 - (i + 1)*rise - .05) if i else (y0, z0 - rise - .05), (y0 - (i + 1)*go, z0 - (i + 1)*rise - .05))]; P = P[1:]; ring = [(y0, z0 - deep)] + P + [(y1, z1 - deep)]
    p.prism('Stone', ring, -half - .2, half + .2, 'x', tuple(lin(IVORY)*.93))
    for i in range(n):                                              # tread i lies rise*(i + 1) under the top; its front edge hangs over a little. The riser above it is a plate of its own
        z = z0 - (i + 1)*rise; a, b = y0 - (i + 1)*go - toe, y0 - i*go; x = -half; first = True
        if i == n - 1: a = y1
        while x < half - 1e-6:
            w = p.r.uniform(.95, 1.55); e = half if half - (x + w) < .6 else x + w; c = nudge(p, .035); p.box('Stone', (x + .0012, a, z - .05), (e - .0012, b, z), c, skip='Y'); x = e
        p.box('Stone', (-half - .2, y0 - i*go, z - .06), (half + .2, y0 - i*go + .02, z + rise - .049), nudge(p, .02), skip='Y')
        if lights:
            for s in (-1, 1):
                with p.at(turn(y=-90*s, at=(s*half, y0 - (i + .5)*go, z + .17))): p.lathe('Steel', [(.030, -.01), (.030, .006), (0, .008)], 8, '8d8f90')


def parapet(p, x0, x1, line, high=.62, deep=3.5, tint=WALL, caps=True):
    """A plain wall beside stairs with a cap; line: [(y, z)] of the floor or the edges of the steps, from high to low."""
    up = [(y, z + high) for y, z in line]; dn = [(y, z - deep) for y, z in line]; p.prism('Clad', up + dn[::-1], x0, x1, 'x', tint); t = .075
    p.prism('Stone', [(y, z + t) for y, z in up] + [(y, z) for y, z in up[::-1]], x0 - .035, x1 + .035, 'x', nudge(p, .02))


def low_wall(p, path, high=.62, thick=.42, deep=3.4, tint=WALL):
    """A plain wall with a cap round a landing, along corners (x, y, z); the wall stands inside the line, the outside is on the right."""
    sweep(p, 'Clad', [(-thick, -deep), (0, -deep), (0, high), (-thick, high)], path, tint); sweep(p, 'Stone', [(-thick - .035, high - .001), (.035, high - .001), (.035, high + .06), (.02, high + .075), (-thick - .02, high + .075), (-thick - .035, high + .06)], path, nudge(p, .02))
