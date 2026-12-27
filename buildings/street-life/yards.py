"""Group 4: yards and quarters."""
import numpy as np
from math import cos, sin, pi, tau, radians
from shapes import Piece, turn, circle, lin, weldnormals
from textures import spot, GOODS
from edges import leaves
from trade import ball, armudu, tray, mound
RUST, GALV, OLDWOOD, YELLOW, LIME = '9a7a62', 'b7babb', '8d7357', 'e2b21c', 'e0d2b2'


def corrugated(p, x0, x1, y0, y1, z0, z1, n, tints, amp=.011, sag=.015):
    """A wavy tin roof, waves run from y0 to y1; closed, 3 mm thick."""
    m = 2*n; X = np.linspace(x0, x1, m + 1); k = np.where(np.arange(m + 1) % 2 == 0, amp, -amp); j = p.r.normal(0, sag*.3, m + 1); P = lambda i, y, z, d: np.array([X[i], y, z + k[i] + j[i] - d]); t = .004; s = 0; st = p.r.random(2)
    for i in range(m):
        c = lin(tints[(i//6) % len(tints)])*(.92 + .16*p.r.random()); A, B, C, D = P(i, y0, z0, 0), P(i + 1, y0, z0, 0), P(i + 1, y1, z1, 0), P(i, y1, z1, 0); d = np.array([0, 0, t]); p.poly('StreetMetal', [A, B, C, D], None, c, st); p.poly('StreetMetal', [D - d, C - d, B - d, A - d], None, c*.7, st); p.poly('StreetMetal', [A - d, B - d, B, A], None, c); p.poly('StreetMetal', [C - d, D - d, D, C], None, c)
    for i, s in ((0, -1), (m, 1)): A, D = P(i, y0, z0, 0), P(i, y1, z1, 0); d = np.array([0, 0, t]); p.oriented('StreetMetal', [A - d, D - d, D, A], [(s, 0, 0)]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], tints[0])


def domino():
    p = Piece('DominoTable', 'Table of the men of the yard: two benches, backgammon and domino on the table, tin roof on steel posts', limit=2500, hit=((0, 0, 1.15), (2.6, 2.1, 2.3)))
    for x in (-1.15, 1.15):
        for y in (-.9, .9): p.box('StreetMetal', (x - .025, y - .025, -.05), (x + .025, y + .025, 2.12 if y < 0 else 2.32), '4d6b5c', skip='z')
    for y, z in ((-.9, 2.10), (.9, 2.30)): p.box('StreetMetal', (-1.28, y - .02, z), (1.28, y + .02, z + .045), '4d6b5c')
    for x in (-1.15, 0, 1.15): p.prism('StreetMetal', [(-1.12, 2.115), (1.12, 2.365), (1.12, 2.40), (-1.12, 2.15)], x - .018, x + .018, 'x', '4d6b5c')
    corrugated(p, -1.38, 1.38, -1.2, 1.2, 2.155, 2.42, 17, (GALV, 'a9a49c', RUST, GALV))
    for i in range(4): y = -.33 + i*.165; p.box('StreetWood', (-.8, y + .003, .735), (.8, y + .162, .765), ('8d6a48', '7d6044', '977350')[i % 3])
    for x in (-.62, .62): p.box('StreetWood', (x - .035, -.28, -.04), (x + .035, .28, .737), '6b5139', skip='z'); 
    p.box('StreetWood', (-.60, -.02, .22), (.60, .02, .30), '6b5139')
    for y in (-.66, .66):
        for q in (-.075, .075): p.box('StreetWood', (-.85, y + q - .072, .43), (.85, y + q + .072, .46), ('8d6a48', '7a5e42')[q > 0])
        for x in (-.65, .65): p.box('StreetMetal', (x - .02, y - .12, -.04), (x + .02, y + .12, .432), '4d6b5c', skip='z')
    with p.at(z=8, at=(-.30, .0, .765)):
        u = spot('board'); p.box('StreetGoods', (-.24, -.24, 0), (.24, .24, .035), '6b3a1e', faces={'Z': (u, None, 'ffffff')}, shift=(.02, .9))
    with p.at(z=-14, at=(.40, .02, .765)): u = spot('domino'); a, b = .0, .0; p.box('StreetGoods', (-.17, -.17, 0), (.17, .17, .012), '8a6a4a', faces={'Z': (u, None, 'ffffff')}, shift=(.2, .9))
    armudu(p, .08, -.24, .765, 6); armudu(p, .12, .25, .765, 6); armudu(p, .66, -.22, .765, 6); return p


def vine():
    p = Piece('GrapeVine', 'Grape vine on a steel frame over a yard, 4 x 3 m, with ripe bunches', limit=2500, hit=None); r = p.r; W, D, H = 2., 1.5, 2.35; c = '56707a'
    for x in (-W, W):
        for y in (-D, D): p.rod('StreetMetal', [(x, y, -.05), (x, y, H)], .024, 5, c, caps=(False, True))
    for y in (-D, D): p.rod('StreetMetal', [(-W - .1, y, H), (W + .1, y, H)], .02, 4, c)
    for x in (-W, -W/3, W/3, W): p.rod('StreetMetal', [(x, -D - .1, H + .03), (x, D + .1, H + .03)], .016, 4, c)
    # the trunk climbs one post and forks under the roof
    B = [[(-W + .10, D - .12, -.05), (-W + .16, D - .05, .5), (-W + .06, D - .10, 1.1), (-W + .12, D - .02, 1.7), (-W + .15, D - .15, 2.30), (-W + .6, D - .5, 2.42), (-.4, .3, 2.43), (.9, .1, 2.45), (1.8, -.4, 2.43)], [(-W + .17, D - .19, 2.26), (-1.5, .2, 2.42), (-1.2, -.7, 2.44), (-.3, -1.2, 2.42)], [(-.4, .3, 2.42), (.3, 1.0, 2.44), (1.4, 1.2, 2.43)]]
    for i, b in enumerate(B): p.rod('StreetMetal', b, np.linspace(.045 if i == 0 else .022, .012, len(b)), 5, '6a5340')
    S = []; k = [np.array(q) for b in B for q in b if q[2] > 2.2]
    while len(S) < 860:
        x, y = r.uniform(-W - .25, W + .25), r.uniform(-D - .25, D + .25); edge = abs(x) > W or abs(y) > D
        if min(np.hypot(x - q[0], y - q[1]) for q in k) > r.uniform(.45, 1.25): continue
        z = H + r.uniform(.03, .20) if not edge else H - r.uniform(-.12, .40)**1.0
        S.append(((x, y, z), (r.normal(0, .3), r.normal(0, .3), 1) if not edge else (np.sign(x)*(abs(x) > W), np.sign(y)*(abs(y) > D), .5)))
    leaves(p, S, ('f2ffd0', 'dcf0a8', 'fff2b0', 'c4dc90'), .19)
    for i in range(13):
        q = k[i % len(k)] + np.array([r.uniform(-.35, .35), r.uniform(-.35, .35), 0]); u = spot('grapes'); d = i % 3 == 0; uv = (u[0] + (.125 if d else 0) + .005, u[1], u[0] + (.125 if d else 0) + .115, u[3]); s = r.uniform(.9, 1.2)
        with p.at(at=(q[0], q[1], H - .06)): p.lathe('StreetGoods', [(0, -.20*s), (.028, -.16*s), (.052*s, -.06), (.045, .0), (0, .05)], 6, 'ffffff', sharp=80, uv=uv)
    return p


def oven():
    p = Piece('BreadOven', 'Bread oven of clay in a block of limestone, under a little tin roof, with a board of bread', limit=2500, hit=((0, 0, .95), (2.1, 1.3, 1.9)))
    # top of the block with the round mouth in it
    C = [(.62, 0), (.62, .55), (0, .55), (-.62, .55), (-.62, 0), (-.62, -.55), (0, -.55), (.62, -.55)]; R = .30; hole = [(R*cos(q), R*sin(q)) for q in np.arange(8)*tau/8]
    for i in range(8): j = (i + 1) % 8; p.poly('StreetAshlar', [(*hole[i], .74), (*C[i], .74), (*C[j], .74), (*hole[j], .74)], None, 'bfa27c')
    for i in range(8): j = (i + 1) % 8; p.poly('StreetAshlar', [(*C[i], -.10), (*C[j], -.10), (*C[j], .74), (*C[i], .74)], None, 'f4ead6', (.1, .1))
    ringp = lambda r, z: [(r*cos(q), r*sin(q), z) for q in np.arange(8)*tau/8]
    A, B, T0, T1, L = ringp(R, .74), ringp(.335, .80), ringp(.29, .835), ringp(.245, .80), ringp(.27, .25)
    for i in range(8):
        j = (i + 1) % 8
        for P, Q, c in ((A, B, 'b98a62'), (B, T0, 'c2946a'), (T0, T1, '9a6b48'), (T1, L, '2e211a')): p.poly('StreetAshlar', [P[i], P[j], Q[j], Q[i]], None, c)
        p.poly('StreetAshlar', [L[i], L[j], (0, 0, .25)], None, '4a2a1a')
    p.box('StreetAshlar', (.60, -.50, -.10), (1.02, .50, .66), 'efe2c8', skip='zx', shift=(.3, .4)); p.box('StreetAshlar', (.58, -.54, .655), (1.06, .54, .70), 'cdb995')
    with p.at(at=(.82, 0, .70)):
        u = spot('bread')
        for k, (y, z, t) in enumerate(((-.27, 0, 6), (-.25, .024, -8), (.06, 0, 12), (.08, .024, -5), (.09, .048, 20))):
            with p.at(z=t, at=(0, y, z)): c = circle(1, 10); p.prism('StreetGoods', [(x*.185, w*.125) for x, w in c], 0, .022, 'z', 'f6e8d0', caps_uv=lambda O: np.stack([(44 + 256 + O[:, 0]/.185*38)/1024, (896 + 40 + O[:, 1]/.125*25)/1024], 1))
    for x, y, h in ((-.95, -.62, 1.86), (1.08, -.62, 1.86), (-.95, .62, 2.12), (1.08, .62, 2.12)): p.box('StreetMetal', (x - .02, y - .02, -.05), (x + .02, y + .02, h), '6a5a4c', skip='z')
    for y, z in ((-.62, 1.84), (.62, 2.10)): p.box('StreetMetal', (-1.05, y - .018, z), (1.18, y + .018, z + .036), '6a5a4c')
    corrugated(p, -1.15, 1.27, -.88, .84, 1.845, 2.175, 15, (RUST, '8a6a54', GALV, 'a98a70')); p.rod('StreetMetal', [(-.52, -.46, .75), (-.86, -.50, 1.45)], .010, 4, '3a3633'); return p


def tank():
    p = Piece('WaterTank', 'Round steel water tank on a frame of angle steel, 1 m3', limit=400, hit=((0, 0, 1.4), (1.5, 1.1, 2.8))); z = 2.05
    with p.at(y=90, at=(-.72, 0, z)): p.lathe('StreetMetal', [(0, -.05), (.30, -.03), (.47, .02), (.485, .06), (.485, .72), (.485, 1.38), (.47, 1.42), (.30, 1.47), (0, 1.49)], 12, sharp=30, tints=['6d8290', '6d8290', '748996', '748996', '8a7462', '7a909c', '748996', '6d8290', '6d8290'])
    c = '7a5a48'
    for x in (-.5, .5):
        for y in (-.42, .42): p.box('StreetMetal', (x - .025, y - .025, -.06), (x + .025, y + .025, 1.70), c, skip='z')
        p.box('StreetMetal', (x - .02, -.50, 1.55), (x + .02, .50, 1.61), c)
        for s in (-1, 1): p.rod('StreetMetal', [(x, -.42*s, .35), (x, .42*s, 1.45)], .010, 3, c)
    for y in (-.42, .42): p.box('StreetMetal', (-.5, y - .018, 1.50), (.5, y + .018, 1.555), c); p.rod('StreetMetal', [(-.5, y, 1.45), (.5, y, .35)], .010, 3, c)
    with p.at(at=(.1, 0, z + .47)): p.lathe('StreetMetal', [(.14, -.03), (.16, .065), (0, .09)], 8, '5d6f7a')
    p.rod('StreetMetal', [(.55, -.1, z - .47), (.55, -.1, 1.45), (.55, -.30, 1.30), (.55, -.30, .55)], .016, 4, '8b8f90'); p.box('StreetMetal', (.52, -.36, .53), (.58, -.27, .58), 'b0302a'); return p


def stack():
    p = Piece('StoneStack', 'Stack of sawn limestone blocks, 39 x 19 x 19 cm, beside a wall or a building site', limit=400); r = p.r; n = 7
    for j in range(5):
        for i in range(n if j < 4 else 4):
            x = -(n - 1)/2*.196 + i*.196 + r.normal(0, .003) + (0 if j < 4 else .1); y = r.normal(0, .012); c = np.minimum(lin(('e2d4b4', 'd8c7a2', 'e8dcc0', 'd3c2a0')[int(r.integers(4))])*r.uniform(.88, 1.08), 1); z = j*.192; p.box('StreetStone', (x - .095, y - .195, z if j else -.05), (x + .095, y + .195, z + .190), c, skip='z' if j == 0 else '', shift=r.random(2))
    with p.at(z=24, at=(.46, -.36, 0)): p.box('StreetStone', (-.195, -.095, -.03), (.195, .095, .185), LIME, skip='z')
    return p


def heap_of_sand():
    p = Piece('SandHeap', 'Heap of building sand with a shovel in it, 1 m high', limit=400, hit=((0, 0, .3), (2.2, 2.0, .6))); r = p.r; n, m = 14, 6; a = np.arange(n + 1)/n*tau; Q = []
    for i in range(m + 1): t = i/m; k = (1 - t)*(1 + (r.normal(0, .07, n + 1) if i < m else 0)); k = np.broadcast_to(k, n + 1).copy(); k[-1] = k[0]; z = -.06 + 1.02*(t**.92) - .10*sin(t*pi); Q.append(np.stack([1.45*k*np.cos(a) + .1*t, 1.25*k*np.sin(a), np.full(n + 1, z)], 1))
    c = np.array([lin('d8c49c')*(.82 + .22*i/m)*np.ones((n + 1, 1)) for i in range(m + 1)]); p.grid('StreetStone', np.array(Q), uv=None, round_=True, tints=c)
    p.rod('StreetWood', [(.42, -.52, .30), (.64, -.86, 1.42)], .017, 5, 'b8986c'); 
    with p.at(at=(.40, -.49, .24), x=-18, z=30): p.box('StreetMetal', (-.11, -.006, -.18), (.11, .006, .12), '6f7274')
    return p


def sofa():
    p = Piece('OldSofa', 'Old sofa put out beside the door of a house, worn cloth', limit=400); c, d = '8a5a48', '7a4d40'
    p.box('StreetCloth', (-.92, -.36, .09), (.92, .34, .30), '5e3c32')
    for i in range(3): x = -.75 + i*.505; p.box('StreetCloth', (x + .004, -.40, .285), (x + .501, .20, .435 - .015*(i == 1)), (c, '936352', c)[i], bevel=.045); 
    for i in range(3): x = -.75 + i*.505
    with p.at(x=10, at=(0, .20, .30)):
        for i in range(3): x = -.75 + i*.505; p.box('StreetCloth', (x + .004, -.05, .06), (x + .501, .13, .56 - .02*(i == 2)), (d, c, d)[i], bevel=.05)
        p.box('StreetCloth', (-.80, .08, -.12), (.80, .15, .54), '5e3c32')
    for s in (-1, 1): p.box('StreetCloth', (min(s*.95, s*.75), -.40, .084), (max(s*.95, s*.75), .36, .62), d, bevel=.05)
    for x in (-.85, .85):
        for y in (-.30, .28): p.box('StreetWood', (x - .03, y - .03, -.02), (x + .03, y + .03, .10), '3f2c20', skip='z')
    with p.at(z=9, at=(.42, -.10, .432)): p.box('StreetCloth', (-.17, -.15, -.02), (.17, .15, .10), 'c9b79a', bevel=.05)
    return p


def dish():
    p = Piece('SatDish', 'Satellite dish on a bracket: the wall is y = 0, the middle of its foot is 40 cm above the origin; dish looks up to the south, turned by the map', limit=400, hit=None); p.about = dict(hangs=True)
    p.box('StreetMetal', (-.05, -.012, .30), (.05, .0, .50), 'a3a7a8'); p.rod('StreetMetal', [(0, -.005, .40), (0, -.26, .40), (0, -.30, .46), (0, -.30, .72)], .018, 5, 'a3a7a8')
    with p.at(x=68, z=14, at=(0, -.40, .70)):       # local z looks out of the dish
        p.lathe('StreetMetal', [(0, -.075), (.18, -.063), (.32, -.028), (.41, .012), (.415, .018), (.40, .016), (.31, -.018), (.17, -.052), (0, -.063)], 14, sharp=50, squash=1.08, tints=['c4c6c4']*4 + ['e6e6e2'] + ['dad9d2']*4)
        p.rod('StreetMetal', [(0, -.42, .015), (0, -.36, .18), (0, -.06, .44)], .009, 4, 'a3a7a8'); p.rod('StreetMetal', [(0, -.10, .40), (0, .0, .36)], .024, 6, 'e9e7dd')
    p.box('StreetMetal', (-.035, -.37, .62), (.035, -.27, .74), '8b8f90'); return p


def gas_meter():
    p = Piece('GasMeter', 'Yellow gas meter box on a wall (y = 0) with its yellow pipe from the ground and up the wall', limit=400, hit=None); y = YELLOW
    p.box('StreetMetal', (-.24, -.25, 1.05), (.24, .0, 1.55), y, bevel=.012); p.box('StreetMetal', (-.21, -.258, 1.08), (.21, -.245, 1.50), 'eabf34'); u = spot('gas'); p.box('StreetSigns', (-.10, -.263, 1.36), (.10, -.255, 1.46), 'ffffff', faces={'y': (u, None, None)}, shift=(.4, .1))
    for i in range(4): p.box('StreetMetal', (-.13, -.262, 1.13 + i*.03), (.05, -.256, 1.142 + i*.03), '5e4a10')
    p.box('StreetMetal', (.15, -.275, 1.22), (.17, -.255, 1.32), '3a3a38'); p.prism('StreetMetal', [(-.27, 1.548), (0.0, 1.548), (0.0, 1.60), (-.27, 1.565)], -.255, .255, 'x', y)
    p.rod('StreetMetal', [(-.14, -.09, -.05), (-.14, -.09, 1.07)], .020, 7, y, caps=(False, True)); p.rod('StreetMetal', [(.14, -.09, 1.54), (.14, -.09, 1.75), (.14, -.05, 1.80), (.14, -.05, 2.60)], .018, 7, y)
    for x, z in ((-.14, .35), (-.14, .85), (.14, 2.0), (.14, 2.5)): p.box('StreetMetal', (x - .026, -.115 if x < 0 else -.074, z), (x + .026, .0, z + .02), '8e8a80')
    with p.at(x=90, at=(-.14, -.112, .62)): p.lathe('StreetMetal', [(0, -.02), (.022, -.018), (.022, .02), (0, .022)], 6, '9c2a22')
    p.box('StreetMetal', (-.20, -.142, .612), (-.08, -.130, .628), 'b0302a'); return p


def cabinet():
    p = Piece('PowerCabinet', 'Electricity cabinet of grey steel on a concrete foot, two doors, warning sign', limit=400); c = '9aa39c'
    p.box('StreetStone', (-.48, -.24, -.06), (.48, .24, .16), '9f9b94', bevel=.012, skip='z'); p.box('StreetMetal', (-.45, -.20, .14), (.45, .20, 1.36), c); p.prism('StreetMetal', [(-.25, 1.35), (.24, 1.35), (.24, 1.40), (0, 1.43), (-.25, 1.39)], -.49, .49, 'x', '8b948d')
    for s in (-1, 1): x0, x1 = sorted((s*.012, s*.43)); p.box('StreetMetal', (x0, -.214, .20), (x1, -.19, 1.31), 'a6afa8', bevel=.006); [p.box('StreetMetal', (x0 + .10, -.220, z), (x1 - .10, -.210, z + .012), '4d544f') for z in (.28, .31, .34, 1.20, 1.23)]; [p.box('StreetMetal', (s*.43 - .012, -.226, z), (s*.43 + .012, -.195, z + .07), '7d867f') for z in (.32, 1.12)]
    p.box('StreetMetal', (-.045, -.235, .74), (-.022, -.205, .88), '3a3d3b'); u = spot('warn'); p.box('StreetSigns', (.13, -.219, .84), (.31, -.210, 1.02), 'ffffff', faces={'y': (u, None, None)}, shift=(.4, .1)); return p


def transformer():
    p = Piece('TransformerHouse', 'Transformer house of a quarter: limestone blocks, two pairs of steel doors, slots for air, flat roof', limit=2500, hit=((0, 0, 1.7), (4.6, 3.4, 3.4))); W, D, H = 2.2, 1.6, 3.05; A = 'StreetAshlar'
    p.box('StreetStone', (-W - .07, -D - .07, -.5), (W + .07, D + .07, .22), '8f8a82', skip='z', bevel=.02); r = p.r
    # walls: front with two door holes, sides with a slot each, all as fields between the holes
    def wall(L, holes, turn_, at):
        X = sorted({-L, L, *[h[0] for h in holes], *[h[1] for h in holes]}); Z = (.20, 1.0, 2.2, 2.35, 2.65, H); o = (.13*turn_/90, 0)
        with p.at(z=turn_, at=at):
            for x0, x1 in zip(X[:-1], X[1:]):
                for z0, z1 in zip(Z[:-1], Z[1:]):
                    if any(h[0] <= x0 and x1 <= h[1] and h[2] <= z0 and z1 <= h[3] for h in holes): continue
                    s = lambda z: .80 + .2*min(1, (z - .2)/.8) if z < 2.6 else 1 - .25*(z - 2.6)/.45; p.poly(A, [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], None, 'fbf4e6', o, [s(z0), s(z0), s(z1), s(z1)])
            for a, b, c, d in holes:
                t = .14; Y = [z for z in Z if c <= z <= d]
                for z0, z1 in zip(Y[:-1], Y[1:]): p.poly(A, [(a, 0, z0), (a, t, z0), (a, t, z1), (a, 0, z1)], None, 'c9b48c'); p.poly(A, [(b, 0, z0), (b, 0, z1), (b, t, z1), (b, t, z0)], None, 'c9b48c'); p.poly('StreetMetal', [(a, t, z0), (b, t, z0), (b, t, z1), (a, t, z1)], None, '2a2c2c')
                p.poly(A, [(a, t, d), (b, t, d), (b, 0, d), (a, 0, d)], None, 'a08c68')
                if c > .3: p.poly(A, [(a, 0, c), (b, 0, c), (b, t, c), (a, t, c)], None, 'c9b48c')
    doors = [(-1.75, -.25, .20, 2.35), (.25, 1.75, .20, 2.35)]; wall(W, doors, 0, (0, -D, 0)); wall(D, [(-.5, .5, 2.2, 2.65)], 90, (W, 0, 0)); wall(W, [(-1.4, -.4, 2.2, 2.65), (.4, 1.4, 2.2, 2.65)], 180, (0, D, 0)); wall(D, [(-.5, .5, 2.2, 2.65)], 270, (-W, 0, 0))
    for a, b, c, d in doors:
        m = (a + b)/2; p.box('StreetStone', (a - .16, -D - .035, d), (b + .16, -D + .05, d + .20), 'c4b89f', bevel=.01)
        for s in (-1, 1):
            x0, x1 = sorted((m + s*.006, m + s*(b - a)/2 - s*.012)); g = ('56695c', '5d7063')[s > 0]; p.box('StreetMetal', (x0, -D + .045, c + .03), (x1, -D + .09, d - .015), g); p.box('StreetMetal', (x0 + .02, -D + .030, c + .06), (x1 - .02, -D + .05, c + .11), g); p.box('StreetMetal', (x0 + .02, -D + .030, d - .10), (x1 - .02, -D + .05, d - .05), g)
            for i in range(5): z = d - .55 + i*.06; p.prism('StreetMetal', [(-D + .02, z), (-D + .05, z + .01), (-D + .05, z + .045)], x0 + .12, x1 - .12, 'x', '4c5d51')
            for i in range(4): z = c + .25 + i*.06; p.prism('StreetMetal', [(-D + .02, z), (-D + .05, z + .01), (-D + .05, z + .045)], x0 + .12, x1 - .12, 'x', '4c5d51')
        p.box('StreetMetal', (m - .10, -D + .01, 1.12), (m + .10, -D + .05, 1.16), '2f3331'); p.box('StreetMetal', (m - .03, -D + .0, 1.02), (m + .03, -D + .045, 1.11), 'a08a3c')
    for t, at, xs in ((90, (W, 0, 0), (0,)), (180, (0, D, 0), (-.9, .9)), (270, (-W, 0, 0), (0,))):
        with p.at(z=t, at=at):
            for x in xs:
                for i in range(6): z = 2.215 + i*.072; p.prism('StreetMetal', [(.01, z), (.13, z + .05), (.13, z + .062), (.01, z + .012)], x - .505, x + .505, 'x', '6f7a72')
    p.box('StreetStone', (-W - .22, -D - .30, H - .01), (W + .22, D + .22, H + .15), 'b0aba1', bevel=.015); p.box('StreetMetal', (-W - .10, -D - .16, H + .14), (W + .10, D + .10, H + .19), '4a4845', bevel=.02)
    for x, t in ((-1.375, '4e6256'), (1.375, '4e6256')): u = (.96, .8, 1, .84); p.box('StreetMetal', (x - .14, -D + .022, 1.52), (x + .14, -D + .05, 1.74), 'e8b818'); p.prism('StreetMetal', [(x - .10, 1.55), (x + .10, 1.55), (x, 1.715)], -D + .017, -D + .03, 'y', '1c1c1c'); p.prism('StreetMetal', [(x - .068, 1.566), (x + .068, 1.566), (x, 1.682)], -D + .013, -D + .03, 'y', 'e8b818'); p.prism('StreetMetal', [(x + .012, 1.66), (x - .024, 1.612), (x - .002, 1.614), (x - .012, 1.575), (x + .026, 1.624), (x + .004, 1.622)], -D + .009, -D + .03, 'y', '1c1c1c')
    p.rod('StreetMetal', [(W + .05, -1.2, -.05), (W + .05, -1.2, 2.9), (W - .1, -1.2, 2.95)], .022, 5, '7b7f80'); return p


PIECES = [domino, vine, oven, tank, stack, heap_of_sand, sofa, dish, gas_meter, cabinet, transformer]
