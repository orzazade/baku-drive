"""Group 2: pavement edge and planting."""
import numpy as np
from math import cos, sin, pi, tau, radians
from shapes import Piece, turn, rounded, circle, lin
from trade import bloom
GRANITE, DARKSTONE, LIME, IRON, SOIL = 'a9a6a1', '77746f', 'd2bd97', '26282a', '6b5440'


def soil(p, x0, y0, x1, y1, z, n=3, colour=SOIL, bump=.02):
    """Closed at its rim by the stone round it: the edge goes down into the ground."""
    X, Y = np.linspace(x0, x1, n + 1), np.linspace(y0, y1, n + 1); Q = np.array([[(x, y, z + bump*(p.r.random() - .5)*(0 < i < n and 0 < j < n)) for j, x in enumerate(X)] for i, y in enumerate(Y)]); p.grid('StreetStone', Q, colour)
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; m = [np.array([*a, z])*(1 - t) + np.array([*b, z])*t for t in np.linspace(0, 1, n + 1)]
        for q, r in zip(m[:-1], m[1:]): p.poly('StreetStone', [(*q[:2], -.06), (*r[:2], -.06), r, q], None, colour)


def rim(p, w, d, wide, z, tint, bevel=.012, z0=-.06, mat='StreetStone'):
    """Four stones round a field, cut square at the corners."""
    p.box(mat, (-w/2, -d/2, z0), (w/2, -d/2 + wide, z), tint, bevel=bevel, skip='z'); p.box(mat, (-w/2, d/2 - wide, z0), (w/2, d/2, z), tint, bevel=bevel, skip='z')
    for s in (-1, 1): x = s*(w/2 - wide/2); p.box(mat, (x - wide/2, -d/2 + wide + .004, z0), (x + wide/2, d/2 - wide - .004, z), tint, bevel=bevel, skip='z')


def tree_grate():
    p = Piece('TreeGrate', 'Cast iron grate round a street tree, 1.2 x 1.2 m, level with the paving, hole 44 cm', hit=None)
    soil(p, -.57, -.57, .57, .57, -.030, 2, '4f4236'); w = .6; z = .012
    for a, b in (((-w, -w), (w, -w + .05)), ((-w, w - .05), (w, w)), ((-w, -w + .05), (-w + .05, w - .05)), ((w - .05, -w + .05), (w, w - .05))): p.box('StreetMetal', (*a, -.06), (*b, z), '3a3531', skip='z')
    p.box('StreetMetal', (-.56, -.022, -.03), (-.24, .022, z - .001), '3a3531', skip='z'); p.box('StreetMetal', (.24, -.022, -.03), (.56, .022, z - .001), '3a3531', skip='z')
    for i in range(17):
        y = -.55 + (i + .5)*1.1/17; h = .235; x = (h*h - y*y)**.5 if abs(y) < h else 0
        if abs(y) < .03: continue
        for lo, hi in (((-.55, -x), (x, .55)) if x else ((-.55, .55),)): p.box('StreetMetal', (lo, y - .017, -.03), (hi, y + .017, z - .002), '423b35', skip='z')
    a = [radians(36*i) for i in range(10)]; I, O = .222, .262
    for q, r in zip(a, a[1:] + a[:1]):
        c = lambda R, t, h: (R*cos(t), R*sin(t), h); p.poly('StreetMetal', [c(I, q, z + .003), c(O, q, z + .003), c(O, r, z + .003), c(I, r, z + .003)], None, '3a3531'); p.poly('StreetMetal', [c(O, q, -.06), c(O, r, -.06), c(O, r, z + .003), c(O, q, z + .003)], None, '3a3531'); p.poly('StreetMetal', [c(I, r, -.06), c(I, q, -.06), c(I, q, z + .003), c(I, r, z + .003)], None, '3a3531')
    return p


def tree_edge():
    p = Piece('TreeEdge', 'Low stone rim round a street tree, 1.3 x 1.3 m, 8 cm high, soil inside', hit=None); rim(p, 1.3, 1.3, .11, .08, GRANITE); soil(p, -.56, -.56, .56, .56, .035, 5, bump=.035)
    for i in range(14): a, b = p.r.random(2)*.9 - .45; s = p.r.uniform(.015, .03); p.box('StreetStone', (a - s, b - s*.8, .02), (a + s, b + s*.8, .035 + s*.9), ('8a7a63', '9b9080', '6d5c48')[i % 3], skip='z')
    return p


def leaves(p, spots, tint=('ffffff', 'e6f0c0', 'c8dca0'), size=.05):
    """Single leaves that break the outline: two triangles each, drawn from both sides."""
    for P, N in spots:
        N = np.asarray(N, float) + p.r.normal(0, .5, 3); N = N/np.linalg.norm(N); a = np.cross(N, p.r.normal(0, 1, 3)); a = a/np.linalg.norm(a); b = np.cross(N, a); s = size*p.r.uniform(.7, 1.3); P = np.asarray(P, float) + N*.012; o = p.r.random(2)
        p.add('StreetLeaf', [P - a*s*.5, P - b*s*.28 + N*.006, P + a*s*.5 + N*.014, P + b*s*.28 + N*.006], [N]*4, [o, o + [.03, -.02], o + [.06, 0], o + [.03, .02]], [(0, 1, 2), (0, 2, 3)], tint[int(p.r.integers(len(tint)))])


def hedge(p, L, y0, y1, z0, z1, cols=8, rough=.015, run=True, tint='ffffff'):
    """Clipped hedge along x. In a running length the first row of points is the last one again."""
    m = (y0 + y1)/2; pr = np.array([(y0 + .02, z0), (y0, z0 + (z1 - z0)*.4), (y0 + .006, z1 - .07), (y0 + .06, z1), (m, z1 + .008), (y1 - .06, z1), (y1 - .006, z1 - .07), (y1, z0 + (z1 - z0)*.4), (y1 - .02, z0)]); X = np.linspace(-L/2, L/2, cols + 1); Q = np.zeros((cols + 1, len(pr), 3))
    for i, x in enumerate(X):
        j = p.r.normal(0, rough, (len(pr), 2)); j[[0, -1], 1] = 0; Q[i] = np.column_stack([np.full(len(pr), x + (p.r.normal(0, .012) if 0 < i < cols else 0)), pr + j])
    if run: Q[-1, :, 1:] = Q[0, :, 1:]
    n = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]/.5; UV = np.stack(np.meshgrid(np.linspace(0, round(L/.5), cols + 1), n, indexing='ij'), 2); R, C = Q.shape[:2]; i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + C, q + C + 1], 1), np.stack([q, q + C + 1, q + 1], 1)]); V = Q.reshape(-1, 3)
    # The ends share their light: look at the neighbours too
    V3 = np.concatenate([V, V - [L, 0, 0], V + [L, 0, 0]]) if run else V; F3 = np.concatenate([F, F + len(V), F + 2*len(V)]) if run else F; from_ = __import__('shapes').weldnormals(V3, F3, np.cross(V3[F3[:, 1]] - V3[F3[:, 0]], V3[F3[:, 2]] - V3[F3[:, 0]])); shade = .82 + .18*(np.tile(pr[:, 1], R) - z0)/(z1 - z0); g = np.where(np.arange(R) % R == R - 1, 0, np.arange(R)); tone = p.r.uniform(.88, 1.1, R)[g].repeat(C)
    p.add('StreetLeaf', V, from_[:len(V)], UV.reshape(-1, 2), F, lin(tint)[None]*np.minimum(shade*tone, 1.2)[:, None])
    return Q


def stones(p, L, outline, tint, cuts, core, gap=.004, dark='4a4540'):
    """An outline (y, z) along x in stones with open joints at `cuts`; a dark core behind them. Ends of a running length stay open."""
    X = [-L/2] + [c for q in cuts for c in (q - gap, q + gap)] + [L/2]; O = np.asarray(outline, float); m = O.mean(0); st = p.r.bit_generator.state
    for i in range(0, len(X), 2):
        t = tint if isinstance(tint, str) else tint[(i//2) % len(tint)]; a, b = X[i], X[i + 1]; o = (.13*(i % (len(X) - 2 or 1)), .37*(i % (len(X) - 2 or 1)))
        for k in range(len(O) - 1): (y0, z0), (y1, z1) = O[k], O[k + 1]; p.poly('StreetStone', [(b, y0, z0), (a, y0, z0), (a, y1, z1), (b, y1, z1)], None, t, o)
        for x, s, on in ((a, -1, i > 0), (b, 1, i < len(X) - 2)):
            if on: p.oriented('StreetStone', [(x, *q) for q in O], [(s, 0, 0)]*len(O), O, __import__('shapes').ears(O), t)
    c = np.array(core)*[np.sign(O[0, 0]), 1]; c = c if O[0, 0] > 0 else c[::-1]
    for q in cuts:
        for k in range(len(c) - 1): (y0, z0), (y1, z1) = c[k], c[k + 1]; p.poly('StreetStone', [(q + gap*2, y0, z0), (q - gap*2, y0, z0), (q - gap*2, y1, z1), (q + gap*2, y1, z1)], None, dark)


BOX = [(.28, -.08), (.28, .30), (.30, .31), (.30, .355), (.29, .365), (.22, .365), (.22, -.08)]


def hedge_box():
    p = Piece('HedgeBox', 'Clipped hedge in a low stone box, runs along the pavement', 'run', 2., hit=((0, 0, .42), (2., .6, .84)), two_sided=('StreetLeaf',))
    for s in (1, -1):
        O = [(y*s, z) for y, z in BOX]; O = O if s == 1 else O[::-1]; stones(p, 2., O, 'c9c4ba', (-.5, .5), [(.274, -.08), (.274, .345), (.232, .345), (.232, -.08)])
    Q = hedge(p, 2., -.225, .225, .32, .84); r = p.r; S = []
    for _ in range(46): i, j = r.integers(1, 8), r.integers(1, 8); a = Q[i, j]*.5 + Q[min(i + 1, 8), j]*.5 if r.random() < .5 else Q[i, j]; S.append((a, (0, (a[1])*3, .4 if 2 <= j <= 6 else 0)))
    leaves(p, S); return p


def hedge_end():
    p = Piece('HedgeBoxEnd', 'End stone of the hedge box, 14 cm thick, stands with its middle at the end of the last length', hit=((0, 0, .21), (.14, .64, .42)))
    p.box('StreetStone', (-.07, -.31, -.08), (.07, .31, .385), 'c9c4ba', bevel=.012, skip='z'); p.box('StreetStone', (-.085, -.33, .37), (.085, .33, .425), 'd2cdc3', bevel=.01); return p


def bed(p, r, z, colours, n=9, m=3, high=.12, flat_=1., row='flowers', lay=.35):
    """A low cushion of flowers or leaves in a round planter; its rim goes down behind the stone."""
    a = np.arange(n + 1)/n*tau; Q = [np.stack([r*np.cos(a), r*np.sin(a)*flat_, np.full(n + 1, z - .085)], 1)]
    for i in range(1, m + 1): t = i/m; k = r*cos(t*pi/2)**.8 if i < m else 0; j = 1 + p.r.normal(0, .07, n + 1); j[-1] = j[0]; h = z + high*sin(t*pi/2)*(j if i < m else np.ones(n + 1)); Q.append(np.stack([k*np.cos(a)*j, k*np.sin(a)*j*flat_, h], 1))
    from textures import GOODS
    y = GOODS[row]; v0, v1 = (y[1] + 3)/1024, (y[3] - 3)/1024; Q = np.array(Q); flat3 = Q[..., :2]*(1/1.2)
    k = max(1, round(r*tau*.8/1.2)); UV = np.stack(np.broadcast_arrays(a[None]/tau*k + lay, (v0 + (v1 - v0)*np.linspace(0, 1, len(Q))[:, None])), 2); R, C = Q.shape[:2]; i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); q = (i*C + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + C + 1], 1), np.stack([q, q + C + 1, q + C], 1)]); V = Q.reshape(-1, 3); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-9; F, g = F[ok], g[ok]
    p.add('StreetGoods', V, __import__('shapes').weldnormals(V, F, g), UV.reshape(-1, 2), F, colours); return Q


def planter_round():
    p = Piece('PlanterRound', 'Round planter of red-brown stone in two bulging rings, 1.3 m across, with a clipped bush', two_sided=('StreetLeaf',)); T = 'a5705a'
    p.lathe('StreetStone', [(.56, -.05), (.56, .02), (.64, .08), (.655, .17), (.61, .25), (.60, .265), (.645, .33), (.645, .41), (.61, .455), (.52, .455), (.50, .40), (0, .42)], 12, T, sharp=44, tints=[T]*10 + [SOIL]*2)
    with p.at(at=(0, 0, .76)): p.blob('StreetLeaf', (.46, .46, .40), 10, 6, 'e8f0cc', rough=.05)
    S = []
    for _ in range(18): v = p.r.normal(0, 1, 3); v[2] = abs(v[2]); v = v/np.linalg.norm(v); S.append((v*[.44, .44, .38] + [0, 0, .76], v))
    leaves(p, S, size=.06); return p


def planter_bowl():
    p = Piece('PlanterBowl', 'Low stone bowl with flowers, 1.2 m across', two_sided=('StreetLeaf',)); p.lathe('StreetStone', [(.50, -.05), (.50, .05), (.47, .07), (.555, .36), (.60, .40), (.60, .47), (.585, .485), (.52, .485), (.51, .36), (0, .36)], 14, 'c6bca8', sharp=40)
    bed(p, .515, .43, 'ffffff', 10, 3, .17); S = []
    for _ in range(34): a, k = p.r.random()*tau, p.r.random()**.5*.5; S.append(((k*cos(a), k*sin(a), .47 + .13*(1 - (k/.5)**2)), (cos(a)*k, sin(a)*k, 1)))
    leaves(p, S, size=.10); return p


def planter_wood():
    p = Piece('PlanterWood', 'Planter of the boulevard: dark red boards that bulge between four white stone corners, dark foot, flowers, 1.3 x 1.3 m', two_sided=('StreetLeaf',)); W = 'e6e3da'
    Z = (.13, .27, .47, .68); R = (.625, .64, .605, .53); w = lambda z: float(np.interp(z, Z, R))
    p.box('StreetStone', (-.50, -.50, -.05), (.50, .50, .06), '3f4245', skip='z'); p.box('StreetStone', (-.66, -.66, .04), (.66, .66, .15), '4a4d50')
    for k in range(4):
        with p.at(z=90*k):
            for i in range(5):
                z0, z1 = .162 + i*.104, .162 + i*.104 + .084; a, b = w(z0), w(z1); q = min(a, b) - .05; p.prism('StreetWood', [(-b + .035, z1), (-b, z1), (-a, z0), (-a + .035, z0)], -q, q, 'x', ('e07a55', 'cf6a48', 'e88a66')[(i + k) % 3], caps=(False, False))
            S = [[(-r - .012, -r - .012), (-r + .17 - .025*j, -r - .012), (-r + .15 - .025*j, -r + .15 - .025*j), (-r - .012, -r + .17 - .025*j)] for j, r in enumerate(R)]
            for j in range(3):
                for m in range(4): n = (m + 1) % 4; p.poly('StreetStone', [(*S[j][m], Z[j]), (*S[j][n], Z[j]), (*S[j + 1][n], Z[j + 1]), (*S[j + 1][m], Z[j + 1])], None, W)
            p.poly('StreetStone', [(*q, Z[3]) for q in S[3]], None, W)
    p.box('StreetStone', (-.50, -.50, .12), (.50, .50, .61), '53402f', skip='z'); g = np.array([-.485, -.31, 0, .31, .485])
    H = np.array([[.58 if i in (0, 4) or j in (0, 4) else .72 + p.r.uniform(-.03, .05) for j in range(5)] for i in range(5)]); p.grid('StreetLeaf', np.array([[(x, y, H[i][j]) for j, x in enumerate(g)] for i, y in enumerate(g)]), 'd2e0ac', round_=True); S = []
    for i in range(4): x, y = p.r.uniform(-.34, .34, 2); S.append(((x, y, .735), (p.r.normal(0, .5), p.r.normal(0, .5), 1)))
    leaves(p, S, size=.13)
    for k, m in enumerate((0, 1, 2, 3, 5, 6, 7, 8)): i, j = m//3 + 1, m % 3 + 1; bloom(p, g[j] + p.r.uniform(-.05, .05), g[i] + p.r.uniform(-.05, .05), H[i][j] + .012, .055, ('ffffff', 'e0283a', 'ffffff', 'c04ab2', 'ee4a70')[k % 5], 'StreetStone')
    return p


def planter_square():
    p = Piece('PlanterSquare', 'Square granite planter with a clipped ball of box, 80 cm', two_sided=('StreetLeaf',)); w = .4
    p.box('StreetStone', (-w + .03, -w + .03, -.05), (w - .03, w - .03, .06), DARKSTONE, skip='z'); p.box('StreetStone', (-w, -w, .05), (w, w, .60), GRANITE, bevel=.018, skip='Z')
    b = w - .018
    for k in range(4):
        with p.at(z=90*k): p.poly('StreetStone', [(-b, -b, .60), (b, -b, .60), (b - .055, -b + .055, .60), (-b + .055, -b + .055, .60)], None, GRANITE); p.poly('StreetStone', [(-b + .055, -b + .055, .60), (b - .055, -b + .055, .60), (b - .055, -b + .055, .54), (-b + .055, -b + .055, .54)], None, DARKSTONE)
    c = b - .055; p.poly('StreetStone', [(-c, -c, .54), (c, -c, .54), (c, c, .54), (-c, c, .54)], None, SOIL)
    with p.at(at=(0, 0, .86)): p.blob('StreetLeaf', (.36, .36, .335), 11, 7, 'f0f4d8', rough=.035)
    S = []
    for _ in range(40): v = p.r.normal(0, 1, 3); v = v/np.linalg.norm(v); S.append((v*[.343, .343, .318] + [0, 0, .86], v))
    leaves(p, S); return p


def bollard_ball():
    p = Piece('BollardBall', 'Granite ball on a flat foot, 45 cm, keeps cars off the pavement'); p.lathe('StreetStone', [(.17, -.05), (.17, .025), (.155, .04), (.12, .045)] + [(.225*cos(radians(a)), .245 + .225*sin(radians(a))) for a in (-62, -42, -20, 2, 24, 46, 68)] + [(0, .47)], 14, 'd8d3ca', sharp=50); return p


def bollard_post():
    p = Piece('BollardPost', 'Cast iron post with rings and a ball, 95 cm'); p.lathe('StreetMetal', [(.095, -.05), (.095, .10), (.075, .13), (.075, .17), (.052, .20), (.044, .70), (.062, .72), (.062, .755), (.040, .775), (.040, .80), (.056, .845), (.050, .895), (.026, .93), (0, .945)], 12, IRON, sharp=42); return p


def rail_post_shape(p, x=0.):
    p.box('StreetMetal', (x - .025, -.025, -.06), (x + .025, .025, .82), IRON, bevel=.004, skip='z')


def kerb_rail():
    p = Piece('KerbRail', 'Low iron rail between pavement and road, runs from post to post', 'run', 2., hit=((0, 0, .42), (2., .06, .84))); L = 1.; p.about = dict(hangs=True)
    for z, h in ((.70, .035), (.60, .016), (.14, .022)):
        for q in ('y', 'Y', 'Z', 'z'): p.box('StreetMetal', (-L, -.014, z), (L, .014, z + h), IRON, skip='xX' + 'yYZz'.replace(q, ''), shift=(0, .3))
    for i in range(16):
        x = -L + (i + .5)*2*L/16
        if i % 8 in (3, 4): continue
        p.box('StreetMetal', (x - .007, -.007, .155), (x + .007, .007, .605), IRON, skip='zZ')
    for s in (-.5, .5):
        a = np.arange(12)/12*tau; p.rod('StreetMetal', [(s + .135*cos(t), 0, .378 + .135*sin(t)) for t in a], .010, 4, IRON, close=True)
        for u in (-1, 1): p.box('StreetMetal', (s - .007, -.007, .378 + (.137 if u > 0 else -.222)), (s + .007, .007, .378 + (.229 if u > 0 else -.137)), IRON)
    return p


def kerb_rail_post():
    p = Piece('KerbRailPost', 'Post of the low iron rail, with a ball, one at each joint', hit=((0, 0, .45), (.07, .07, .9))); p.box('StreetMetal', (-.025, -.025, -.06), (.025, .025, .80), IRON, bevel=.004, skip='z'); p.box('StreetMetal', (-.05, -.05, -.06), (.05, .05, .03), IRON, bevel=.008, skip='z')
    p.lathe('StreetMetal', [(.020, .79), (.018, .81), (.034, .835), (.034, .858), (.018, .882), (0, .888)], 10, IRON); return p


def shop_steps():
    p = Piece('ShopSteps', 'Landing of sawn limestone before a shop, three steps between two solid blocks; its back is the wall at y = +0.8'); W, y0, y1, H = 4., -.8, .8, .48; a, b = -.65, 1.05; L = 'c9b48c'; h = H/4
    for x0, x1 in ((-W/2, a), (b, W/2)):
        p.box('StreetStone', (x0 + .02, y0 + .02, -.10), (x1 - .02, y1, H - .045), L, skip='z'); xs = np.linspace(x0, x1, 3)
        for u, v in zip(xs[:-1], xs[1:]): p.box('StreetStone', (u + .0015, y0, H - .047), (v - .0015, y1 - .36, H), ('dccaa6', 'd6c39e', 'e0cfad')[int(p.r.integers(3))], bevel=.008)
    p.box('StreetStone', (a - .03, y0 + .93, -.10), (b + .03, y1, H - .045), L, skip='z')
    for u, v in zip(np.linspace(-W/2, W/2, 5)[:-1], np.linspace(-W/2, W/2, 5)[1:]): p.box('StreetStone', (u + .0015, y1 - .357, H - .047), (v - .0015, y1 - .001, H), ('dccaa6', 'd6c39e', 'e0cfad')[int(p.r.integers(3))])
    p.box('StreetStone', (a, y0 + .90, H - .047), (b, y1 - .36, H), 'd9c7a2', bevel=.008)
    for i in range(3): y = y0 + .06 + .29*i; p.box('StreetStone', (a - .01, y + .015, -.10), (b + .01, y + .303, (i + 1)*h - .034), L, skip='z'); p.box('StreetStone', (a + .002, y, (i + 1)*h - .036), (b - .002, y + .325, (i + 1)*h), ('dccaa6', 'd8c6a0', 'dac8a4')[i], bevel=.007)
    return p


def shop_ramp():
    p = Piece('ShopRamp', 'Granite landing with two steps in front and a ramp to the right with a steel hand rail; its back is the wall at y = +0.7'); G = '8f8c88'; x0, xm, x1, y0, y1, H = -2.2, -.6, 2.2, -.7, .7, .32
    p.box('StreetStone', (x0, y0 + .34, -.10), (xm, y1, H), G, bevel=.006, skip='z'); p.box('StreetStone', (x0, y0, -.10), (xm, y0 + .345, H/2), G, bevel=.006, skip='z')
    p.prism('StreetStone', [(xm + .001, -.10), (x1, -.10), (x1, .012), (xm + .001, H - .002)], y0 + .36, y1 - .003, 'y', '9b9893')
    for a, b, z in ((x0 + .06, xm - .06, H), (x0 + .06, xm - .06, H/2)): 
        for q in (0, 1): y = (y0 + .34 if z == H else y0) + .035 + q*.035; p.box('StreetStone', (a, y, z - .01), (b, y + .018, z + .0025), '4c4a48', skip='z')
    for s in range(9): t = (s + .5)/9; x = xm + (x1 - xm)*t; z = H*(1 - t); p.box('StreetStone', (x - .012, y0 + .40, z - .02), (x + .012, y1 - .06, z + .008), '6d6a66', skip='z')
    y = y0 + .40; T = lambda t, u: (xm + (x1 - xm)*t, y, H*(1 - t) + u)
    for u in (.88, .55): p.rod('StreetSteel', [T(-.0, u), T(.96, u)], .019 if u > .6 else .012, 6, 'e8e8ea')
    for t in (0, .48, .96): a = T(t, 0); p.rod('StreetSteel', [(a[0], y, a[2] - .05), (a[0], y, a[2] + .88)], .019, 6, 'e8e8ea')
    p.rod('StreetSteel', [(x1 - .11, y, .012 + .88 + .0), (x1 + .02, y, .80), (x1 + .02, y, .62), (x1 - .1, y, .57)], .019, 6, 'e8e8ea'); return p


PIECES = [tree_grate, tree_edge, hedge_box, hedge_end, planter_round, planter_bowl, planter_wood, planter_square, bollard_ball, bollard_post, kerb_rail, kerb_rail_post, shop_steps, shop_ramp]
