"""The house between the halls: a plastered body with piers under a wide metal eave, a raised part on its roof, a block in bronze sheets behind it, a glass porch.
Seen in photographs: the land end, the bronze block, the west side down to its fourth bay, the first 5 m of the east side. The sea front and the rest of the east side go on in the same way (README.md)."""
import numpy as np
import mason as m, bodies as b, plaster, lites
from lites import rect, rim, flat, window, ledge
import shape as S
from shape import HX, HY
from hall import edges, soft

WALL, LIGHT, IRON, ZINC, METAL, BRONZE, WOOD, STONE = [np.array(c) for c in ((.375, .372, .362), (.60, .60, .585), (.030, .033, .038), (.070, .075, .084), (.42, .425, .43), (.215, .172, .118), (.300, .190, .100), (.300, .292, .280))]
dice = np.random.default_rng(61); OLD = 1.2
b.SIZE.update(Cast=3., Bronze=3., Board=2.4, Roof=3., Granite=2.)


def cell(*k): return int(dice.choice(k))


def pier(c, w=.95, out=.28):
    t = WALL*dice.uniform(.97, 1.03); z = S.EAVE - .22 - (.008 if abs(m.here[-1][2][0]) > .5 else 0); b.box(c - w/2, c + w/2, -out, .02, S.FOOT, z, 'Cast', t); b.box(c - w/2 - .07, c + w/2 + .07, -out - .07, .02, z, z + .16, 'Cast', t)


def opening(u0, u1, z0, z1, k, deep=.42, sill=True, bars=(1, 1), grid=False):
    rim(rect(u0, u1, z0, z1), 0., deep, 'Cast', WALL*.97); window(u0, u1, z0, z1, bars[0], bars[1], deep - .02, k, mat='Frame', wide=.055, edge=.06, tone=IRON*(1.4 if not grid else 1.))
    if sill: b.box(u0 - .03, u1 + .03, -.05, deep - .1, z0 - .05, z0 + .012, 'Frame', ZINC)


def board(u0, u1, z0, z1, fold):
    """A panel of dark boards that swings out along one side: seen from the side a long dark wedge stays open behind it."""
    a, c, e = .26, .52, .74; t = WOOD*[.55, .60, .72]*dice.uniform(.85, 1.1); L = u1 - u0; zm = .52*(z0 + z1); s = 1 if fold > 0 else -1; x = lambda f: u0 + L*(f if s > 0 else 1 - f)
    P = lambda f, z, y: (x(f), -y, z); hi = [P(0, z1, a), P(1, z1, a + .06), P(1, zm, e), P(0, zm, c)]; lo = [P(0, zm, c), P(1, zm, e), P(1, z0, a + .06), P(0, z0, a)]
    for q in (hi, lo):
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); n = n/np.linalg.norm(n); n = n if n[1] < 0 else -n; f = np.array(q); b.hexa([np.concatenate([f - n*.05, f])], 'Board', t)
    b.box(u0 + .03, u1 - .03, -a + .06, .02, z0 + .03, z1 - .03, 'Frame', IRON*.7)


def bays(u0, u1, n): return np.linspace(u0, u1, n + 1)


def side(half, n, plan):
    """One long wall: piers, and in each bay a wide and a narrow opening above, a panel of boards, tall slots or a door below."""
    P = np.linspace(-half + .475, half - .475, n + 1); H, draw = [], []
    for i in range(n):
        a, e = P[i] + .475, P[i + 1] - .475; w = e - a; kind = plan[i]
        for q, (f0, f1) in enumerate(((.16, .47), (.63, .86)) if kind[1] > 0 else ((.14, .37), (.53, .84))):
            z = (8.35, 9.0) if kind[0] == 's' else (6.72, 9.35)
            if kind[0] in 'st': r = (a + w*f0, a + w*f1, *z); H.append(rect(*r)); draw.append((opening, r, cell(8, 9, 10, 11), dict(deep=.45, bars=(1, 1) if kind[0] == 's' else (1, 2))))
        if kind[2] == 'slots':
            for f0, f1 in ((.10, .34), (.42, .60), (.70, .92)): r = (a + w*f0, a + w*f1, .55, 3.45); H.append(rect(*r)); draw.append((opening, r, cell(8, 9, 12, 13), dict(deep=.5, bars=(1, 2))))
        elif kind[2] == 'glass': r = (a + .25, e - .25, .30, 3.55); H.append(rect(*r)); draw.append((opening, r, cell(12, 13, 14, 15), dict(deep=.4, bars=(4, 1), sill=False)))
        elif kind[2] == 'door': r = (a + w*.30, a + w*.62, .45, 2.75); H.append(rect(*r)); draw.append(('door', r))
        if kind[3]: draw.append((board, (a + .05, e - .05, 3.72, 6.42), kind[1], {}))
    t = WALL; plaster.sheet(rect(-half, half, S.FOOT + .1, S.EAVE + .02), H, 0., t, .5, 'Cast', drips=[(h[0][0] - .1, h[1][0] + .1, h[0][1], .20, .8) for h in H] + [(-half, half, 3.7, .10, 1.)], salt=int(dice.integers(99)))
    [pier(p) for p in P]; b.box(-half + .5, half - .5, -.06, .0, S.FOOT, .35, 'Cast', t*.86)
    for f, r, *k in draw:
        if f == 'door': door(*r)
        elif f is board: board(*r, k[0])
        else: opening(*r, k[0], **k[1])
    o = P[0] + .62; q = [(o + .06*np.cos(a), -.10 + .06*np.sin(a)) for a in np.linspace(0, 2*np.pi, 9)[:-1]]; b.prism(q, S.FOOT, S.EAVE, 'Frame', ZINC)


def door(u0, u1, z0, z1, deep=.32):
    rim(rect(u0, u1, z0, z1), 0., deep, 'Cast', WALL*.95); b.box(u0, u1, deep - .08, deep + .03, z0, z1, 'Frame', IRON*1.6); c = (u0 + u1)/2; b.box(c - .01, c + .01, deep - .085, deep, z0, z1, 'Frame', IRON*.4); b.box([c - .14, c + .08], [c - .08, c + .14], deep - .15, deep - .07, z0 + 1., z0 + 1.35, 'Alu', (.45, .45, .45))


def seams(poly, mat, tone, pitch=.5):
    """A roof plane (x, y, z) of sheet metal with raised seams that run down it."""
    V = np.array(poly, float); n = np.cross(V[1] - V[0], V[2] - V[0]); n = n/np.linalg.norm(n); n = n if n[2] > 0 else -n; s = np.cross([0, 0, 1.], n); s = s/np.linalg.norm(s); u = V@s; F = [[0, i, i + 1] for i in range(1, len(V) - 1)]
    b.lay(mat, V, np.tile(n, (len(V), 1)), F, np.stack([V@s, V[:, 2]], 1)/3, np.tile(tone*dice.uniform(.96, 1.04), (len(V), 1))); C = []
    for q in np.arange(u.min() + .2, u.max(), pitch):
        cut = [V[i] + (V[j] - V[i])*(q - u[i])/(u[j] - u[i]) for i in range(len(V)) for j in [(i + 1) % len(V)] if (u[i] - q)*(u[j] - q) < 0]
        if len(cut) == 2 and np.linalg.norm(cut[0] - cut[1]) > .25: a, e = cut; w = s*.013; C.append([a - w - n*.01, e - w - n*.01, e + w - n*.01, a + w - n*.01, a - w + n*.045, e - w + n*.045, e + w + n*.045, a + w + n*.045])
    if C: b.hexa(np.array(C), mat, tone*.95)


def ribbed(u0, u1, z0, z1, tone, holes=(), pitch=.45, y=0.):
    """An upright wall of the same metal."""
    plaster.sheet(rect(u0, u1, z0, z1) if not callable(z1) else [(u0, z0), (u1, z0), (u1, z1(u1)), (0, z1(0)), (u0, z1(u0))], holes, -y, tone, .9, 'Roof'); U = np.arange(u0 + pitch/2, u1, pitch); top = z1 if callable(z1) else (lambda u: z1); cuts = [(h[0][0] - .03, h[1][0] + .03, h[0][1], h[2][1]) for h in holes]
    for u in U:
        lo = z0
        for a, e, c, d in sorted(cuts, key=lambda q: q[2]):
            if a < u < e: b.box(u - .012, u + .012, y - .035, y + .01, lo, c, 'Roof', tone); lo = d
        b.box(u - .012, u + .012, y - .035, y + .01, lo, top(u) - .02, 'Roof', tone)


def roof():
    e = .75; x, y = HX + e, HY + e; z = S.FASCIA; g = S.HIP; t = METAL; r = x*1.0
    b.box([-x, -x, -x, x - .3], [x, x, -x + .3, x], [-y, y - .3, -y + .3, -y + .3], [-y + .3, y, y - .3, y - .3], S.EAVE + .06, z, 'Roof', ZINC)          # the edge, folded sheet
    for s in (1, -1): [b.box(np.arange(-x + .2, x, .30) - .008, np.arange(-x + .2, x, .30) + .008, *sorted((s*y, s*(y + .012))), S.EAVE + .06, z, 'Roof', ZINC*.8), b.box(*sorted((s*x, s*(x + .012))), np.arange(-y + .2, y, .30) - .008, np.arange(-y + .2, y, .30) + .008, S.EAVE + .06, z, 'Roof', ZINC*.8)]
    b.box(-x + .3, x - .3, -y + .3, y - .3, S.EAVE, S.EAVE + .1, 'Cast', WALL*.5)                                                                           # soffit
    A, B, C, D, E, F = (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (0, -y + r, g), (0, y - r, g)
    for q in ([A, B, E], [B, C, F, E], [C, D, F], [D, A, E, F]): seams(q, 'Roof', t)
    for p, q in ((A, E), (B, E), (C, F), (D, F)): b.bars([np.array(p) + [0, 0, .02]], [np.array(q) + [0, 0, .02]], .22, .07, 'Roof', t*.8)
    w, y0, y1, ev, ri = S.MON; low = 11.2; d = ZINC*.95; Y = y0 + .75 + 3.35*np.arange(6)
    for turn, sx in ((1, w), (3, -w)):
        mid = (y0 + y1)/2; q = [(k - mid)*(1 if turn == 1 else -1) for k in Y]; H = [rect(min(k, k + (2.2 if turn == 1 else -2.2)), max(k, k + (2.2 if turn == 1 else -2.2)), 12.85, 13.78) for k in q]; L = (y1 - y0)/2
        with m.at(sx, mid, turn):
            ribbed(-L, L, low, ev, d, H); [(rim(h, 0., .14, 'Frame', IRON), window(h[0][0], h[1][0], h[0][1], h[2][1], 4, 1, .12, cell(8, 9, 10))) for h in H]
    top = lambda u: ri + .04 - (ri - ev + .04)*abs(u)/w
    for turn, yy in ((0, y0), (2, y1)):
        with m.at(0, yy, turn): h = rect(-.30, .95, 13.05, 14.25); ribbed(-w, w, low, top, d, [h]); rim(h, 0., .14, 'Frame', IRON); window(-.30, .95, 13.05, 14.25, 2, 1, .12, 9)
    for s in (1, -1): q = [(0, y0 - .14, ri + .10), (0, y1 + .14, ri + .10), (s*(w + .16), y1 + .14, ev - .02), (s*(w + .16), y0 - .14, ev - .02)]; seams(q, 'Roof', t); f = np.array(q); b.hexa([np.concatenate([f - [0, 0, .12], f - [0, 0, .001]])], 'Roof', ZINC)
    b.bars([(0, y0 - .16, ri + .12)], [(0, y1 + .16, ri + .12)], .24, .06, 'Roof', t*.8)


def ends():
    """The sea front: tall glass between the piers (nobody has photographed it), and the land end as far as it stands free of the bronze block."""
    with m.at(0, -HY, 0): side(HX, 4, [('t', 1, 'glass', 1), ('t', -1, 'glass', 0), ('t', 1, 'glass', 0), ('t', -1, 'glass', 1)])
    x1 = -S.BLOCK[1]                                       # on this side u runs to -x
    with m.at(0, HY, 2):
        h = rect(-8.35, -6.75, 6.98, 9.38); plaster.sheet(rect(-HX, x1 + .3, S.FOOT + .1, S.EAVE + .02), [h], 0., WALL, .5, 'Cast', drips=[(-8.4, -6.7, 6.98, .2, .8)], salt=3); rim(h, 0., .10, 'Cast', WALL); flat(rect(-8.35, -6.75, 6.98, 9.38), .10, 'Cast', LIGHT*.80)
        plaster.sheet(rect(x1 + .3, HX, S.BAND - .6, S.EAVE + .02), (), 0., WALL, .8, 'Cast'); pier(-HX + .475); pier(-5.45, .8); pier(HX - .475)


def east():
    """From the land: a door, a box of boards and a tall window, a slot, then the glass porch."""
    with m.at(HX, 0, 1):
        x0, x1, y0, y1, top = S.BOX; n = 6; P = np.linspace(-HY + .475, HY - .475, n + 1); H, draw = [], []
        for u0, u1, z0, z1, k in ((13.55, 14.78, 6.98, 9.42, 9), (12.05, 12.85, 5.72, 9.67, 10)): H.append(rect(u0, u1, z0, z1)); draw.append((u0, u1, z0, z1, k))
        for i in range(3):
            a, e = P[i] + .475, P[i + 1] - .475; w = e - a
            for f0, f1, z0, z1 in ((.16, .47, 6.72, 9.35), (.63, .86, 6.72, 9.35), (.16, .86, .55, 3.45)): H.append(rect(a + w*f0, a + w*f1, z0, z1)); draw.append((a + w*f0, a + w*f1, z0, z1, cell(8, 9, 10, 12, 13)))
        d = (13.70, 14.80, .90, 3.24); H.append(rect(*d)); plaster.sheet(rect(-HY, HY, S.FOOT + .1, S.EAVE + .02), H, 0., WALL, .5, 'Cast', drips=[(h[0][0] - .1, h[1][0] + .1, h[0][1], .20, .8) for h in H], salt=8); door(*d)
        for u0, u1, z0, z1, k in draw: opening(u0, u1, z0, z1, k, deep=.40, bars=(max(1, round((u1 - u0)/.9)), 2))
        b.box(13.25, 14.95, -.34, .02, 4.55, 6.86, 'Board', WOOD*1.25); [pier(p) for p in (*P[:4], P[-1])]; [board(P[i] + .53, P[i + 1] - .53, 3.72, 6.42, 1) for i in range(3)]; b.box(-HY + .5, HY - .5, -.06, .0, S.FOOT, .35, 'Cast', WALL*.86); b.box(13.4, 15.1, -.9, .0, S.FOOT, .88, 'Granite', STONE); b.box(13.1, 15.4, -1.3, -.9, S.FOOT, .74, 'Granite', STONE)
        # porch: thin steel posts, large panes, floor edges at two heights
        def glass(u0, u1, n):
            U = np.linspace(u0, u1, n + 1); Z = [.45, 2.75, 4.35, 7.0, 10.0]; lites.panes(U, Z, 0., 9, tilt=.005, tone=1.5); b.box(U - .035, U + .035, -.05, .06, S.FOOT, top, 'Frame', IRON*1.5); b.box(u0, u1, -.045, .05, np.array(Z)[1:-1] - .03, np.array(Z)[1:-1] + .03, 'Frame', IRON*1.5); b.box(u0, u1, -.02, .06, [S.FOOT, 9.98], [.47, top - .003], 'Frame', ZINC); b.box(u0, u1, -.03, .04, 4.35, 4.62, 'Frame', ZINC*1.5)
        o = x1 - HX
        with m.at((y0 + y1)/2, -o, 0): glass(-(y1 - y0)/2, (y1 - y0)/2, 6)
    with m.at((HX + x1)/2, S.BOX[3], 2): glass(-(x1 - HX)/2, (x1 - HX)/2, 2)
    with m.at((HX + x1)/2, S.BOX[2], 0): glass(-(x1 - HX)/2, (x1 - HX)/2, 2)
    b.box(HX - .02, x1 + .04, S.BOX[2] - .04, S.BOX[3] + .04, top - .12, top + .04, 'Roof', ZINC)


def block():
    """The bronze block with its white band, and what stands on its roof."""
    x0, x1, y0, y1 = S.BLOCK; cx, cy = (x0 + x1)/2, (y0 + y1)/2; a, d = (x1 - x0)/2, (y1 - y0)/2
    def wall_(half, low, up, gates=(), off=0.):
        t = BRONZE; H = [rect(u0, u1, z0, z1) for u0, u1, z0, z1 in low] + [rect(*g) for g in gates]; plaster.sheet(rect(-half, half, S.FOOT + .1, S.BRONZE), H, 0., t, .6, 'Bronze', drips=[(-half, half, S.BRONZE, .25, .5)], salt=int(dice.integers(99)))
        U = np.arange(-half + 1.2, half - .3, 1.25); [b.box(u - .006, u + .006, -.006, .004, S.FOOT, S.BRONZE, 'Bronze', t*.35) for u in U if not any(h[0][0] - .02 < u < h[1][0] + .02 for h in H)]
        for (u0, u1, z0, z1) in low: rim(rect(u0, u1, z0, z1), 0., .22, 'Bronze', t*.6); window(u0, u1, z0, z1, max(2, round((u1 - u0)/.75)), 1, .20, cell(9, 10, 11, 5))
        for g in gates: rim(rect(*g), 0., .08, 'Bronze', t*.6); b.box(g[0], g[1], .03, .12, g[2], g[3], 'Bronze', t*.75); c = (g[0] + g[1])/2; b.box(c - .008, c + .008, .024, .1, g[2], g[3], 'Frame', IRON)
        V = [rect(*q) for q in up]; plaster.sheet(rect(-half - .10, half + .10, S.BRONZE, S.BAND), V, .10, LIGHT, .5, 'Cast', drips=[(-half, half, S.BAND, .2, .6)] + [(q[0], q[1], q[2], .2, .4) for q in up], salt=int(dice.integers(99)))
        for q in up: rim(rect(*q), -.10, .16, 'Cast', LIGHT*.9); window(*q, max(1, round((q[1] - q[0])/1.9)), 1, .14, cell(8, 9), edge=.07)
        g = half + (.1 if half > 5 else -.005); b.quads([[(-g, -.1, S.BRONZE), (g, -.1, S.BRONZE), (g, .02, S.BRONZE), (-g, .02, S.BRONZE)]], [(0, 0, -1)], 'Cast', LIGHT*.8)
    with m.at(x1, cy, 1): wall_(d, [(-.55, 2.55, 5.53, 6.62)], [(-d + .62, d - .60, 8.07, 9.25)])
    n = lambda x: cx - (x + 29.5)                       # places measured from the east hall, +29.5 to this house
    q = [(n(-29.0), n(-32.4), 8.06, 9.2), (n(-33.1), n(-35.9), 8.09, 9.2), (n(-36.55), n(-40.25), 8.12, 9.2)]
    with m.at(cx, y1, 2): wall_(a, [(n(-29.45), n(-32.4), 5.1, 6.58), (n(-37.6), n(-39.5), 2.27, 3.47)], q, [(n(-33.4), n(-36.6), .75, 3.52)])
    with m.at(x0, cy, 3): wall_(d, [(-1.2, 1.6, 5.4, 6.6)], [(-d + .8, d - .8, 8.07, 9.25)])
    w = (-HX - x0)/2                                          # the strip that looks past the main body to the sea
    with m.at(x0 + w, y0, 0): b.box(-w + .005, w, 0., .1, S.FOOT, S.BRONZE, 'Bronze', BRONZE); b.box(-w - .095, w + .1, -.1, .1, S.BRONZE, S.BAND, 'Cast', LIGHT)
    b.box(x0 + .02, x1 - .02, y0 + .02, y1 - .02, 9.30, 9.42, 'Roof', METAL*.8)                       # flat roof behind the parapet
    for u0, u1, v0, v1 in ((x0 - .06, x1 + .06, y1 - .18, y1 + .06), (x1 - .18, x1 + .06, y0, y1 - .18), (x0 - .06, x0 + .18, y0, y1 - .18)): b.box(u0, u1, v0, v1, 9.35, S.BAND, 'Cast', LIGHT)
    b.box([x0 - .13, x1 - .20, x0 - .13], [x1 + .13, x1 + .13, x0 + .20], [y1 - .20, y0, y0], [y1 + .13, y1 - .20, y1 - .20], S.BAND - .01, S.BAND + .04, 'Roof', ZINC)
    # a low plastered lean-to in the corner of the car park
    s = [(x0 - .5, y0 - 1.5), (-HX - .32, y0 - 1.5), (-HX - .32, y0), (x0 - .5, y0)]; b.prism(s, S.FOOT, [2.55, 3.10, 3.10, 2.55], 'Cast', WALL*.95, top=('Roof', ZINC)); b.box(x0 + .75, x0 + 1.75, y0 - 1.53, y0 - 1.49, .2, 2.2, 'Frame', IRON*1.5)


def plant():
    """Air ducts, hoods and fans on the block's roof."""
    A, t = 'Alu', np.array([.55, .56, .57]); z = 9.42; x0, x1, y0, y1 = S.BLOCK; O = lambda x, y, r, k=14: [(x + r*np.cos(a), y + r*np.sin(a)) for a in np.linspace(0, 2*np.pi, k + 1)[:-1]]
    for x, y, r, h in ((3.5, 18.0, .62, 11.7), (2.1, 18.7, .40, 11.0), (1.0, 17.7, .42, 11.1), (3.2, 20.0, .45, 10.9), (1.6, 20.4, .50, 11.0), (-.6, 18.4, .60, 11.75)):
        b.prism(O(x, y, r*.62), z, h - .22, A, t*.8); p = [(r, h - .22), (r, h - .12), (r*.93, h + .02), (r*.72, h + .14), (r*.4, h + .22), (.01, h + .25)]
        for (r0, z0), (r1, z1) in zip(p[:-1], p[1:]): c, e = np.array(O(x, y, r0)), np.array(O(x, y, r1)); j = (np.arange(14) + 1) % 14; Q = np.stack([np.column_stack([c, np.full(14, z0)]), np.column_stack([c[j], np.full(14, z0)]), np.column_stack([e[j], np.full(14, z1)]), np.column_stack([e, np.full(14, z1)])], 1); k = b.unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); b.quads(Q, k, A, t*1.1)
        b.prism(O(x, y, r), h - .221, h - .22, A, t*.5, below=True)
    b.box(-8.2, 1.0, 22.2, 23.5, 9.75, 11.15, A, t); b.box(np.arange(-8.0, 1.0, 1.1), np.arange(-8.0, 1.0, 1.1) + .05, 22.16, 23.54, 9.71, 11.19, A, t*.85); b.box([-7.6, -4.6, -1.6, .5], [-7.5, -4.5, -1.5, .6], 22.3, 23.4, z, 9.8, A, t*.7)
    b.box(-.6, 2.2, 20.9, 22.4, 10.9, 11.95, A, t*1.1); b.box(2.2, 2.24, 21.05, 22.25, 11.0, 11.85, 'Frame', IRON); b.box(-1.5, 3.6, 20.6, 22.0, 9.55, 10.5, A, t*.9); b.box([-1.2, 3.2], [-1.1, 3.3], 20.8, 21.8, z, 9.6, A, t*.6)
    n = 16; c = [(-10.4 + 2.6*f, 22.8) for f in (0, 1)]; P = [np.array([[x, 22.8 + .48*np.cos(a), 10.55 + .48*np.sin(a)] for a in np.linspace(0, 2*np.pi, n + 1)[:-1]]) for x in (-10.6, -8.2)]; j = (np.arange(n) + 1) % n; Q = np.stack([P[0], P[0][j], P[1][j], P[1]], 1); N = Q.mean(1) - [-9.4, 22.8, 10.55]; b.quads(Q, b.unit(N), 'Frame', IRON*1.6)
    for x, s in ((-10.6, -1), (-8.2, 1)): lites.b.quads([[(x, 22.45, 10.2), (x, 23.15, 10.2), (x, 23.15, 10.9), (x, 22.45, 10.9)]], [(s, 0, 0)], 'Frame', IRON); b.quads(np.stack([np.repeat([[x, 22.8, 10.55]], n, 0), P[0 if s < 0 else 1], P[0 if s < 0 else 1][j], np.repeat([[x, 22.8, 10.55]], n, 0)], 1) + [s*.004, 0, 0], np.tile([s, 0, 0], (n, 1)), 'Frame', IRON*1.2)
    b.box([-10.3, -8.8], [-10.1, -8.6], 22.4, 23.2, z, 10.2, 'Frame', IRON)


def build():
    lites.dice = np.random.default_rng(161); plaster.dice = np.random.default_rng(261); ends(); east()
    with m.at(-HX, 0, 3): side(HY, 6, [('s', 1, 'door', 1), ('s', 1, 'slots', 1), ('t', 1, 'slots', 1), ('t', 1, 'slots', 1), ('t', 1, 'glass', 1), ('t', 1, 'glass', 0)])
    roof(); block(); plant()


def hull():
    x, y = HX + .30, HY + .30; m.hull_box(-x, x, -y, HY, S.FOOT, S.EAVE); e = HX + .76, HY + .76; m.hull_box(-e[0], e[0], -e[1], e[1], 10.45, 11.0); g = S.HIP
    r = e[0]; A, B, C, D = (-e[0], -e[1]), (e[0], -e[1]), (e[0], e[1]), (-e[0], e[1]); E, F = (0, -e[1] + r), (0, e[1] - r)
    m.hull_prism([A, B, E], 10.6, [11., 11., g]); m.hull_prism([C, D, F], 10.6, [11., 11., g]); m.hull_prism([B, C, F, E], 10.6, [11., 11., g, g]); m.hull_prism([D, A, E, F], 10.6, [11., 11., g, g])
    w, y0, y1, ev, ri = S.MON
    for s in (1, -1): m.hull_prism([(0, y0), (s*w, y0), (s*w, y1), (0, y1)], 11., [ri, ev, ev, ri])
    x0, x1, y0, y1 = S.BLOCK; m.hull_box(x0 - .1, x1 + .1, y0, y1 + .1, S.FOOT, S.BAND); m.hull_box(-8.2, 3.6, 20.6, 23.5, 9.3, 11.2); m.hull_box(HX, S.BOX[1], S.BOX[2], S.BOX[3], S.FOOT, S.BOX[4]); m.hull_box(x0 - .5, -HX, y0 - 1.5, y0, S.FOOT, 2.8)
