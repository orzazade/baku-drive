"""The skin of 600 white air cushions, the steel and the concrete columns behind it, and the roof."""
import numpy as np
import shape as sh, ring
from ring import pol, turn, tubes, boxes, pillows
import curtain as cw

WHITE, STEEL, CONCRETE, DARK, METAL = np.array([.80, .80, .78]), np.array([.70, .67, .60]), np.array([.46, .43, .38]), np.array([.030, .032, .036]), np.array([.68, .70, .73])


def cushions():
    r = cw.rng; u = np.array([0, .018, .045, .085, .14, .22, .34, .5, .66, .78, .86, .915, .955, .982, 1.]); v = np.array([0, .12, .32, .5, .68, .88, 1.]); U, V = np.meshgrid(u, v); G, O, T = [], [], []
    for row in range(sh.ROWS):
        z0 = sh.row_foot(row)
        for i in range(sh.ROUND):
            a, m = sh.slit(row) + sh.STEP*i, np.degrees(1/sh.skin(z0 + sh.HIGH/2)); dz = r.normal(0, .008)
            left, right = a + (sh.SLIT/2 + sh.SLANT*(V - .5))*m, a + sh.STEP + (-sh.SLIT/2 + sh.SLANT*(V - .5))*m; z = z0 + dz + V*sh.HIGH; q = left + (right - left)*U
            G.append(pol(q, sh.skin(z) + r.normal(0, .012), z)); O.append(pol(q, 1., -.137)/np.hypot(1, .137))
            dirt = 1 - .05*np.exp(-V/.10) - .035*np.exp(-(1 - V)/.06); T.append((WHITE*r.normal(1, .012)*np.array([1, 1, r.normal(1, .006)]))*dirt[..., None])
    G, O, T = map(np.array, (G, O, T)); m = len(G); full = (1 - np.abs(2*U - 1)**7)**.8*(1 - np.abs(2*V - 1)**2.2); k = r.normal(1, .05, (m, 1, 1)); pillows(G, O, .46*k*full, .34*k*full, .13, 'HeroSkin', T, side=WHITE*.92)


def steel():
    P = sh.POSTS; ends = lambda a, r, z: pol(a, r, z); back = 1.15
    # two pipes behind each row, and the thin white frame under them
    
    for row in range(sh.ROWS):
        for f in (.18, .82): z = sh.row_foot(row) + sh.HIGH*f; ring.hoop(sh.skin(z) - .72, z, .17, 'HeroSteel', STEEL)
    # a truss for each post: a leaning pipe behind the skin, struts to the column, zigzag
    levels = np.array([sh.row_foot(i) + sh.HIGH + .42 for i in range(9, -1, -2)][:5] + [sh.Z_TOP - .3]); zs = np.concatenate([[sh.Z_FOOT + .2], levels]); col = 137.3
    tubes(pol(P, 143.3, sh.DECK), pol(P, sh.skin(sh.Z_FOOT) - back, sh.Z_FOOT + .4), .30, 'HeroSteel', STEEL*1.08, 8)
    for z0, z1 in zip(zs[:-1], zs[1:]):
        tubes(pol(P, sh.skin(z0) - back, z0), pol(P, sh.skin(z1) - back, z1), .24, 'HeroSteel', STEEL, 6); tubes(pol(P, sh.skin(z1) - back, z1), pol(P, col, z1), .17, 'HeroSteel', STEEL, 6)
        tubes(pol(P, sh.skin(z0) - back, z0), pol(P, col, z1), .14, 'HeroSteel', STEEL, 6)
        mid = P + sh.STEP/2; tubes(pol(P, sh.skin(z0) - back - .3, z0), pol(mid, sh.skin(z1) - back - .3, z1), .12, 'HeroSteel', STEEL, 6); tubes(pol(mid, sh.skin(z1) - back - .3, z1), pol(P + sh.STEP, sh.skin(z0) - back - .3, z0), .12, 'HeroSteel', STEEL, 6)
    tubes(pol(P, sh.skin(sh.Z_FOOT) - back, sh.Z_FOOT + .4), pol(P, col, sh.Z_FOOT + .4), .17, 'HeroSteel', STEEL, 6)
    boxes(P, sh.R_WALL - .1, col, 1.3, sh.DECK - .2, 48.2, 'HeroConcrete', CONCRETE)
    turn([(134.9, 47.2), (136.6, 47.2), (136.6, 48.8), (134.9, 48.8)], 'HeroConcrete', CONCRETE*.95, step=6)


def roof():
    (ro, zo), (ri, zi) = sh.ROOF; r = cw.rng; H = lambda x: zo + (zi - zo)*((ro - x)/(ro - ri))                         # height of the roof at a radius
    n = 420; st = 360/n; base = sh.SEAMS[0] % st; a = base + st*(np.arange(n) + .5); near = np.min([np.abs((a - s + 180) % 360 - 180) for s in sh.SEAMS], 0) > st*.75; a = a[near]; m = len(a)
    # bright half-round ribs, each its own strip, side by side over a pale sheet
    x = np.linspace(ro, ri, 6); q = np.linspace(0, np.pi, 7); w, up = -np.cos(q), np.sin(q); S = pol(a[:, None, None] + w[None, None]*st*.44, x[None, :, None], H(x)[None, :, None] + .08 + .50*up[None, None]*(x[None, :, None]/ro)); i, j = np.meshgrid(np.arange(5), np.arange(6), indexing='ij'); i, j = i.ravel(), j.ravel()
    F = np.concatenate([np.stack([i*7 + j, i*7 + j + 1, i*7 + j + 8], 1), np.stack([i*7 + j, i*7 + j + 8, i*7 + j + 7], 1)]); t = np.radians(a)[:, None, None]; N = np.stack(np.broadcast_arrays(-np.sin(t)*w*.98, np.cos(t)*w*.98, up[None, None] + .02), -1); N = np.broadcast_to(N, S.shape)
    tone = np.repeat(METAL*r.normal(1, .035, (m, 1))*np.array([1, 1, 1.]), 42, 0); cw.lay('HeroRoof', S.reshape(-1, 3), N.reshape(-1, 3), (F[None] + np.arange(m)[:, None, None]*42).reshape(-1, 3), np.zeros((m*42, 2)), tone)
    for k, s in ((0, -1), (5, 1)):                                                                                      # their round ends
        G = np.stack([np.zeros(5, int), np.arange(1, 6), np.arange(2, 7)], 1); E = S[:, k]; cw.lay('HeroRoof', E.reshape(-1, 3), np.repeat(pol(a, -s, 0.), 7, 0), (G[None] + np.arange(m)[:, None, None]*7).reshape(-1, 3), np.zeros((m*7, 2)), METAL*.5)
    turn([(ro + .25, zo - .45), (ro + .25, zo + .13), (ri - .1, zi + .13), (ri - .1, zi - .45)], 'HeroRoof', np.array([METAL*.5, METAL*.35, METAL*.5, [.72, .73, .72]]), step=2)
    # gutter all round between the ribs and the skin, the white lip, the inner gutter and the dark front of the rim
    turn([(sh.R_TOP - .25, 50.9), (sh.R_TOP - .25, 51.30), (ro + .25, 51.62), (ro + .25, 50.9)], 'HeroRoof', METAL*.52, step=2)
    ring.hoop(sh.R_TOP + .02, sh.Z_TOP + .22, .16, 'HeroSteel', STEEL*1.2, step=2); boxes(np.arange(0, 360, 3.), ro + .4, sh.R_TOP - .4, .10, 51.2, 51.75, 'HeroRoof', METAL*.35)
    z, c = sh.RIM; turn([(c, z - 3.1), (c + .25, z - 3.1), (c + .25, z - .7), (ri - .1, z - .7), (ri - .1, z - .25), (c + .45, z - .25), (c + .45, z + .25), (c, z + .25)], 'HeroDark', np.array([DARK*2, DARK*2, DARK*2, DARK*2, DARK*1.6, DARK*5, [.55, .56, .57], DARK*3.2]), step=2)
    g = np.arange(0, 360, 2.) + 1; boxes(g, 99.6, 101.6, 1.1, z - .3, z + .28, 'HeroDark', np.where((np.arange(180) % 4 == 1)[:, None], [.30, .31, .32], DARK*2))
    for s in sh.SEAMS:                                                                                                   # the dark joints: a trough between two rails
        for off, wide, dz, t in ((0, 1.7, .30, DARK), (-.95, .22, .62, DARK*4), (.95, .22, .62, DARK*4)):
            q = [np.degrees((off + e*wide/2)/x_) for x_ in (ro, ri) for e in (-1, 1)]; L = np.array([[pol(s + np.degrees((off + e*wide/2)/x_), x_, H(x_) + h) for e, h in ((-1, -.3), (1, -.3), (1, dz), (-1, dz))] for x_ in (ro + .3, 120., ri - .2)]); ring.loft(L, 'HeroDark', t)
    # sun blades inside the opening
    for a0, a1 in sh.LOUVRE:
        for i in range(8):
            q, h = 97.5 - 1.22*i, z - .35 - .16*i; turn([(q - .50, h + .22), (q - .47, h + .30), (q + .50, h - .22), (q + .47, h - .30)], 'HeroDark', np.array([.23, .235, .245]), a0 + .4, a1 - .4, 3)
        b = np.linspace(a0 + .4, a1 - .4, 15)
        for x in b: L = np.array([[pol(x + o, r_, z_) for r_, z_ in ((98.4, z - 1.05), (98.4, z - .75), (88.3, z - 1.95), (88.3, z - 2.25))] for o in (-.08, .08)]); ring.loft(L, 'HeroSteel', STEEL)
        turn([(88.0, z - 1.95), (88.35, z - 1.95), (88.35, z - 1.55), (88.0, z - 1.55)], 'HeroSteel', STEEL, a0 + .3, a1 - .3, 3)


def trusses():
    """The steel under the roof, one truss for each column, with ring pipes, floodlights and two large screens."""
    (ro, zo), (ri, zi) = sh.ROOF; H = lambda x: zo + (zi - zo)*((ro - x)/(ro - ri)); P = sh.POSTS; xs = np.array([136.3, 128., 119.5, 111., 102.6]); low = np.array([48.3, 48.9, 50.4, 52.8, 56.9]); one = np.ones(60)
    tubes(pol(P, xs[0], low[0]), pol(P, ro - .3, H(ro - .3) - .6), .18, 'HeroSteel', STEEL, 6)
    tubes(pol(P, ro, H(ro) - .65), pol(P, ri, H(ri) - .65), .20, 'HeroSteel', STEEL, 6)
    for i in range(4): tubes(pol(P, xs[i], low[i]), pol(P, xs[i + 1], low[i + 1]), .20, 'HeroSteel', STEEL, 6); x = (xs[i] + xs[i + 1])/2; tubes(pol(P, xs[i], low[i]), pol(P, x, H(x) - .65), .11, 'HeroSteel', STEEL, 6); tubes(pol(P, x, H(x) - .65), pol(P, xs[i + 1], low[i + 1]), .11, 'HeroSteel', STEEL, 6)
    for x, z in ((102.6, 56.9), (119.5, 50.4), (119.5, H(119.5) - .65)): tubes(pol(P, x, z), pol(P + sh.STEP, x, z), .15, 'HeroSteel', STEEL, 6)
    a = (P[:, None] + np.linspace(1.1, sh.STEP - 1.1, 5)).ravel(); boxes(a, 101.2, 101.9, .62, 57.1, 57.75, 'HeroLamp', np.array([.46, .47, .48])); turn([(102.0, 57.0), (102.25, 57.0), (102.25, 57.2), (102.0, 57.2)], 'HeroDark', DARK*3, step=3)
    for s in (90., 270.): boxes(s + sh.STEP/2*0, 118.6, 119.9, 19., 37.6, 47.6, 'HeroDark', DARK*1.6); boxes(s, 118.45, 118.62, 18.2, 38., 47.2, 'HeroDark', DARK*.6); boxes([s - 3, s + 3], 119., 119.4, .4, 47.5, 50.9, 'HeroSteel', STEEL)


def build(): cushions(); steel(); roof(); trusses()
