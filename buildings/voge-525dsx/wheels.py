"""Wheels: tyres with cut tread, spoked rims, hubs, discs, chain wheel; and the chain."""
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import mesh
from mesh import q, circle, unit, spline, inside, fillet

AX = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])            # local z along the axle, to the left
FRONT = dict(R=.3265, y=-.725, x=0.)
REAR = dict(R=.3185, y=.725, x=0.)


def stroke(p, w):
    """A groove: a broad line with square ends."""
    p = np.asarray(p, float); d = unit(np.diff(p, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], -1); a, b = [], []
    for i in range(len(p)):
        if i == 0: m, k = n[0], 1
        elif i == len(p) - 1: m, k = n[-1], 1
        else: m = unit(n[i - 1] + n[i]); k = 1 / max(m @ n[i], .5)
        a.append(p[i] + m * k * w / 2); b.append(p[i] - m * k * w / 2)
    return np.array(a + b[::-1])


def tread(part, R, rc, amax, pitches, grooves, depth):
    """The running surface: one length of pattern cut out of the flat, laid round the wheel again and again."""
    P = 2 * np.pi * R / pitches; S = rc * amax
    def place(p, k, h):
        a = p[:, 1] / rc; t = p[:, 0] / R + k * 2 * np.pi / pitches; r = R - rc * (1 - np.cos(a)) + h * np.cos(a)
        return np.stack([r * np.cos(t), r * np.sin(t), rc * np.sin(a) + h * np.sin(a)], -1)
    if mesh.FAR:
        n = 40; t = np.linspace(-amax, amax, 7); part.turned('Tyre', [(R - rc * (1 - np.cos(a)), rc * np.sin(a)) for a in t], n * 5 // 2, 80); return
    rows = np.linspace(-S, S, 17); cols = np.linspace(0, P, 9); pts, edges = [], []
    for s in (0, P): k = len(pts); pts += [(s, v) for v in rows]; edges += [(k + i, k + i + 1) for i in range(len(rows) - 1)]
    for v in (-S, S): k = len(pts); pts += [(u, v) for u in cols]; edges += [(k + i, k + i + 1) for i in range(len(cols) - 1)]
    G = [g + [d * P, 0] for g in grooves for d in (-1, 0, 1)]
    for g in G:
        k = len(pts); g = mesh.resample(g, .012); pts += [tuple(x) for x in g]; edges += [(k + i, k + (i + 1) % len(g)) for i in range(len(g))]
    pts += [(u, v) for u in cols[1:-1] for v in rows[1:-1]]
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-6); v = np.array([(a.x, a.y) for a in v]); f = np.array(f, int)
    v[abs(v[:, 0]) < 2e-6, 0] = 0; v[abs(v[:, 0] - P) < 2e-6, 0] = P
    c = v[f].mean(1); f = f[(c[:, 0] > 0) & (c[:, 0] < P) & (abs(c[:, 1]) < S)]; c = v[f].mean(1)
    A = v[f]; ar = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0]); f = np.where((ar < 0)[:, None], f[:, ::-1], f); ok = abs(ar) > 1e-11; f, c = f[ok], c[ok]
    low = np.zeros(len(f), bool)
    for g in G: low |= inside(c, g)
    owner = {}
    for i, t in enumerate(f):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): owner[(a, b)] = i
    wall = [(a, b) for (a, b), i in owner.items() if not low[i] and (b, a) in owner and low[owner[(b, a)]]]
    # at the seam of two lengths the neighbour is on the other side
    n = len(v); H, L, W = f[~low], f[low], np.array(wall); VH, VL = [], []
    for k in range(pitches): VH.append(place(v, k, 0.)); VL.append(place(v, k, -depth))
    off = np.arange(pitches)[:, None, None] * n
    part.add('Tyre', np.vstack(VH), (H[None] + off).reshape(-1, 3), None, 28)
    part.add('Groove', np.vstack(VL), (L[None] + off).reshape(-1, 3), None, 28)
    V = np.vstack(VH + VL); m = n * pitches; w = np.concatenate([np.stack([W[:, 0], W[:, 0] + m, W[:, 1] + m, W[:, 1]], -1)]); part.add('Tyre', V, (w[None] + off).reshape(-1, 4), None, 20)


def tyre(part, w, rc, amax, width, flange, pitches, grooves, depth=.0055):
    R = w['R']; tread(part, R, rc, amax, pitches, grooves, depth); x0, r0 = rc * np.sin(amax), R - rc * (1 - np.cos(amax)); wall = [(r0, x0), (r0 - .010, x0 + .0015), (r0 - (r0 - flange) * .45, width / 2), (r0 - (r0 - flange) * .8, width / 2 - .006), (flange + .002, width / 2 - .016), (flange - .008, width / 2 - .021)]
    p = spline(wall, 4); n = q(120, 40); t = np.linspace(0, 2 * np.pi, n + 1)
    for s in (1, -1):
        P = np.stack([np.stack([r * np.cos(t), r * np.sin(t), np.full(n + 1, s * z)], -1) for r, z in p]); u = np.stack(np.meshgrid(1 - np.linspace(0, 1, len(p)), t / 2 / np.pi * (1 if s < 0 else -1), indexing='ij'), -1)[..., ::-1]
        part.net('TyreSide', P, uv=u, crease=60, flip=s > 0)
    # the hidden inside, so that no gap can be looked through
    z = width / 2 - .021; part.turned('Deep', [(flange - .008, z), (flange - .010, 0), (flange - .008, -z)], n, 80)


def rim(part, F, half, bead=.014, drop=.0285, spokes=36, hub=(.043, .040)):
    n = q(120, 40); D = F - drop; h = half
    prof = [(F, -h + .0005), (F - .001, -h), (F - .010, -h), (F - .0125, -h + .0012), (F - .0135, -h + .004), (F - .017, -h + .0055), (F - .0205, -h + .010), (D + .0015, -h * .50), (D, -h * .32), (D, h * .32), (D + .0015, h * .50), (F - .0205, h - .010), (F - .017, h - .0055), (F - .0135, h - .004),
            (F - .0125, h - .0012), (F - .010, h), (F - .001, h), (F, h - .0005), (F - .0005, h - .0045), (F - bead, h - .006), (F - bead, -h + .006), (F - .0005, -h + .0045)]
    part.turned('GoldRim', prof[::-1], n, 30, closed=True)
    if mesh.FAR:
        for i in range(12):
            a = 2 * np.pi * i / 12; s = 1 if i % 2 else -1; b = a + .6 * (1 if i % 4 < 2 else -1); part.tube('Zinc', [(hub[0] * np.cos(b), hub[0] * np.sin(b), s * hub[1]), (D * np.cos(a), D * np.sin(a), s * .006)], .0028, 4)
        return
    for i in range(spokes):
        a = 2 * np.pi * (i + .5) / spokes; s = 1 if i % 2 else -1; b = a + .78 * (1 if i % 4 < 2 else -1); z1 = hub[1] + (.0035 if i % 4 < 2 else -.0035)
        A = np.array([hub[0] * np.cos(b), hub[0] * np.sin(b), s * z1]); B = np.array([(D + .001) * np.cos(a), (D + .001) * np.sin(a), s * h * .20]); d = unit(B - A)
        part.tube('Zinc', [A, B], .0017, 7); part.ball('Zinc', A - [0, 0, s * .001], .0034, 8)
        part.tube('Zinc', [B - d * .019, B - d * .017, B - d * .006, B], [.0022, .0031, .0033, .0033], 6, crease=25)


def disc(part, z, R, r, waves, bolts, rb, t=.0045, mat='DiscSteel', turn=0.):
    """Brake disc with a wavy rim, rows of holes and ears for the bolts."""
    n = q(waves * 10, waves * 2); a = np.arange(n) * 2 * np.pi / n; out = np.stack([(R - .0032 * (1 - np.abs(np.cos(a * waves / 2))) ** .8) * np.cos(a), (R - .0032 * (1 - np.abs(np.cos(a * waves / 2))) ** .8) * np.sin(a)], -1)
    m = q(bolts * 20, bolts * 4); b = np.arange(m) * 2 * np.pi / m; ear = np.clip((np.cos((b - turn) * bolts) - .82) / .12, 0, 1); ear = ear * ear * (3 - 2 * ear); rr = r - (r - rb + .009) * ear; inn = np.stack([rr * np.cos(b), rr * np.sin(b)], -1); holes = [inn]
    if not mesh.FAR:
        w = R - r
        for i in range(waves):
            c = 2 * np.pi * i / waves
            for k, (f, dt) in enumerate(((.24, 0), (.50, .13), (.76, .02))): g = c + dt + .06; holes.append(circle(.0033, 10, ((r + w * f) * np.cos(g), (r + w * f) * np.sin(g))))
    part.slab(mat, out, z - t / 2, z + t / 2, .0004, holes, 30)
    for i in range(bolts):
        g = turn + 2 * np.pi * i / bolts; p = [rb * np.cos(g), rb * np.sin(g)]
        yield p


def abs_ring(part, z, R, r, n, side):
    hs = [] if mesh.FAR else [mesh.fillet(np.array([(r2 * np.cos(2 * np.pi * (i + s) / n), r2 * np.sin(2 * np.pi * (i + s) / n)) for r2, s in ((r + .003, -.24), (R - .002, -.24), (R - .002, .24), (r + .003, .24))]), 0) for i in range(n)]
    part.slab('Zinc', circle(R, q(96, 24)), z - .0008, z + .0008, .0002, [circle(r, q(64, 20))] + hs, 30)


def front(part):
    w = FRONT; part.at((0, w['y'], w['R']), AX); P = 2 * np.pi * w['R'] / 30
    g = []
    for s in (1, -1):
        o = 0 if s > 0 else .5 * P
        g += [stroke([(o - .017, -s * .012), (o + .006, s * .006), (o + .028, s * .030), (o + .040, s * .0575)], .0058), stroke([(o + .044, s * .0350), (o + .061, s * .0400)], .0028)]
    tyre(part, w, .0605, 1.06, .112, .256, 30, g, .0062)
    rim(part, .2560, .0385)
    # hub
    part.turned('EngineBlack', [(.0, -.052), (.026, -.052), (.030, -.049), (.030, -.045), (.046, -.045), (.049, -.043), (.049, -.036), (.046, -.034), (.031, -.030), (.026, -.018), (.026, .018), (.031, .030), (.046, .034), (.049, .036), (.049, .043), (.046, .045), (.030, .045), (.030, .049), (.026, .052), (0, .052)], 40)
    for s in (1, -1):
        # five armed carrier and the disc on it
        star = []
        for i in range(5):
            a = np.pi / 2 + i * 2 * np.pi / 5 + .3
            for d, r in ((-.42, .043), (-.20, .062), (-.115, .096), (-.07, .104), (.07, .104), (.115, .096), (.20, .062), (.42, .043)): star.append((r * np.cos(a + d), r * np.sin(a + d)))
        holes = [] if mesh.FAR else [fillet(np.array([(r * np.cos(np.pi / 2 + .3 + i * 2 * np.pi / 5 + d), r * np.sin(np.pi / 2 + .3 + i * 2 * np.pi / 5 + d)) for d, r in ((-.17, .050), (.17, .050), (.05, .084), (-.05, .084))]), .003) for i in range(5)]
        a, b = sorted((s * .052, s * .063)); part.slab('EngineBlack', fillet(np.array(star), .004, 2), a, b, .0015, [circle(.020, 24)] + holes, 30)
        for p in disc(part, s * .0665, .149, .1135, 16, 5, .097, turn=np.pi / 2 + .3): part.bolt((*p, s * .069), (0, 0, s), .008, 'button'); part.slab('Zinc', circle(.0095, q(18, 8), p), *sorted((s * .0635, s * .0695)), .0005)
        part.turned('EngineBlack', [(.024, .052), (.024, .072), (.018, .075), (.0, .075)] if s > 0 else [(0, -.075), (.018, -.075), (.024, -.072), (.024, -.052)], 28)
    abs_ring(part, .0745, .064, .050, 50, 1); part.turned('EngineBlack', [(.055, .070), (.055, .0738), (.024, .0738), (.024, .070)], 32)
    # valve
    part.tube('Rubber', [(.2275 * np.cos(.18), .2275 * np.sin(.18), 0), (.200 * np.cos(.18), .200 * np.sin(.18), .004)], [.005, .0036], 8); part.at()


def rear(part):
    w = REAR; part.at((0, w['y'], w['R']), AX); P = 2 * np.pi * w['R'] / 28; g = []
    for s, o in ((1, 0.), (-1, P / 2)):
        g += [stroke([(o + .019, -s * .019), (o - .006, s * .010), (o - .022, s * .038), (o - .034, s * .060), (o - .039, s * .086)], .0074)]
        g += [stroke([(o - .027, s * .0500), (o + .012, s * .0560)], .0056)]
    tyre(part, w, .0865, 1.00, .152, .230, 28, g, .0070)
    rim(part, .2300, .0600, drop=.027, hub=(.058, .040))
    part.turned('EngineBlack', [(0, -.066), (.030, -.066), (.034, -.062), (.036, -.052), (.060, -.046), (.064, -.043), (.064, -.036), (.060, -.033), (.040, -.028), (.034, -.012), (.034, .010), (.044, .028), (.062, .033), (.066, .036), (.066, .043), (.070, .046), (.074, .056), (.074, .066), (.066, .072), (.030, .074), (0, .074)], 48)
    # right: disc on a black carrier, toothed ring inside it
    car = []; n = 5
    for i in range(n):
        a = i * 2 * np.pi / n + .4
        for d, r in ((-.60, .058), (-.22, .066), (-.13, .082), (.13, .082), (.22, .066)): car.append((r * np.cos(a + d), r * np.sin(a + d)))
    part.slab('EngineBlack', fillet(np.array(car), .005, 2), -.078, -.066, .0015, [circle(.024, 24)], 30)
    for p in disc(part, -.0795, .120, .0855, 15, 5, .074, .005, turn=.4): part.bolt((*p, -.0825), (0, 0, -1), .008, 'button')
    abs_ring(part, -.0845, .061, .048, 44, -1); part.turned('EngineBlack', [(.052, -.0838), (.052, -.060), (.030, -.060), (.030, -.0838)], 32)
    # left: chain wheel, 43 teeth, on its cushion carrier
    N = 43; pr = .015875 / 2 / np.sin(np.pi / N); t = []
    for i in range(N):
        a = 2 * np.pi * i / N; h = np.pi / N
        for d, r in ((-.55, pr - .0044), (0, pr - .0052), (.55, pr - .0044), (.86, pr + .0042), (1.14, pr + .0042)): t.append((r * np.cos(a + d * h), r * np.sin(a + d * h)))
    slots = []
    for i in range(5):
        a = i * 2 * np.pi / 5 + .15; slots.append(fillet(np.array([(r * np.cos(a + d), r * np.sin(a + d)) for d, r in ((-.42, .078), (.42, .078), (.44, .092), (-.44, .092))]), .004))
    if mesh.FAR: t = circle(pr, 30)
    part.slab('EngineGrey', np.array(t), .0825, .0895, .0012, [circle(.052, q(48, 16))] + ([] if mesh.FAR else slots), 30)
    part.turned('EngineBlack', [(.074, .060), (.074, .0805), (.066, .084), (.055, .084), (.050, .080), (.030, .080), (.028, .092), (0, .092)], 48)
    for i in range(5): a = i * 2 * np.pi / 5 + .15 + np.pi / 5; part.bolt((.085 * np.cos(a), .085 * np.sin(a), .0895), (0, 0, 1), .010, 'flange')
    part.tube('Rubber', [(.203 * np.cos(.5), .203 * np.sin(.5), 0), (.176 * np.cos(.5), .176 * np.sin(.5), -.004)], [.005, .0036], 8); part.at()


# --- chain ----------------------------------------------------------------------------------------------------------
CHAIN = dict(x=.0860, front=(.0975, .4325), teeth=(15, 43), pitch=.015875)


def chain_line(step):
    """The loop round both wheels, in the side plane, points at equal distances; returns points and number of links."""
    p = CHAIN['pitch']; A, B = np.array(CHAIN['front']), np.array([REAR['y'], REAR['R']]); a, b = (p / 2 / np.sin(np.pi / n) for n in CHAIN['teeth']); D = np.linalg.norm(B - A); base = np.arctan2(B[1] - A[1], B[0] - A[0]); th = np.arcsin((b - a) / D)
    up, dn = base + np.pi / 2 + th, base - np.pi / 2 - th
    # from the top of the rear wheel backwards round to its foot, along the lower run (hanging a little), round the small wheel, and home on top
    P = [B + b * np.array([np.cos(t), np.sin(t)]) for t in np.linspace(up, dn, 90)] ; e, f = P[-1], A + a * np.array([np.cos(dn), np.sin(dn)])
    P += [e + (f - e) * t + np.array([0, -.010 * 4 * t * (1 - t)]) for t in np.linspace(0, 1, 40)[1:-1]]
    P += [A + a * np.array([np.cos(t), np.sin(t)]) for t in np.linspace(dn, up - 2 * np.pi, 50)]; g = P[-1]
    P += [g + (P[0] - g) * t for t in np.linspace(0, 1, 40)[1:-1]]; P = np.array(P); L = np.linalg.norm(P - np.roll(P, 1, 0), axis=1).sum(); n = int(round(L / p / 2) * 2)
    return mesh.even(P, int(round(n * step))), n


def chain(part, run):
    x = CHAIN['x']; P, n = chain_line(1)
    # the same loop as one band with a picture of links; u counts pairs of links, so the picture runs by moving u
    Q, _ = chain_line(q(3, 1)); k = len(Q); d = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0)); N = np.stack([-d[:, 1], d[:, 0]], -1); u = np.arange(k + 1) / k * n / 2; Q, N = np.vstack([Q, Q[:1]]), np.vstack([N, N[:1]]); h = .0062; w = .0105
    ring = [(-w, h), (-w, -h), (w, -h), (w, h)]
    for i, (vv) in zip(range(4), ((.93, .07), (.35, .65), (.07, .93), (.35, .65))):
        (xa, ha), (xb, hb) = ring[i], ring[(i + 1) % 4]; a = np.c_[np.full(k + 1, x + xa), Q + N * ha]; b = np.c_[np.full(k + 1, x + xb), Q + N * hb]
        run.net('ChainRun', np.stack([a, b]), uv=np.stack([np.stack([u, np.full(k + 1, v)], -1) for v in vv]), crease=20)
    if mesh.FAR: return n
    # links: two inner plates with their roller, two outer plates with their pins
    def plate(half, waist):
        r = .0060; t = np.linspace(-np.pi / 2, np.pi / 2, 7); a = np.stack([half + r * np.cos(t), r * np.sin(t)], -1); m = np.array([(0, waist)]); return np.vstack([a, m, -a, -m])
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; c = (a + b) / 2; d = unit(b - a); M = np.array([[0, 0, 1.], [d[0], -d[1], 0], [d[1], d[0], 0]]); part.at((x, *c), M); L = np.linalg.norm(b - a) / 2
        z = .0046 if i % 2 else .0066
        for s in (1, -1): lo, hi = sorted((s * z, s * (z + .0017))); part.slab('ChainSteel', plate(L, .0043), lo, hi, .0003, (), 40)
        part.at((x, *a), M); r, w = (.0024, .0090); part.turned('ChainSteel', [(0, -w), (r, -w), (r, w), (0, w)], 8); part.turned('ChainSteel', [(.0050, -.0044), (.0050, .0044)], 10)
    part.at(); return n
