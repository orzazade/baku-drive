"""The fixed part of the carousel: ten bays of painted marble with glass between them, the cornice with its panels, shells and roses, the roof."""
import numpy as np
from math import pi, tau, radians, sin, cos, asin, degrees, sqrt
import shape as Z
from flatwork import bays, grid, vine, disc, lathe, block, bow, around, smooth, unit, SIZE, R0
import carve, mason
rng = np.random.default_rng(5)
SIZE.update(Marble=2.4, Paving=4.)
WHITE, GREEN = (.96, .945, .90), (.36, .66, .33)                     # marble: a tint over the picture
CREAM, GOLD, OLD = (.79, .69, .47), (.50, .31, .055), (.082, .050, .021)   # painted band, gold lines, brown bronze of the scrolls
PINK, DEEP, LEAF, GREY, BLUE = (.44, .130, .085), (.20, .038, .030), (.09, .25, .12), (.33, .35, .28), (.08, .20, .42)
IRON, LAMP, ORANGE, GREENP = (.014, .015, .017), (.30, .235, .185), (.46, .115, .045), (.13, .30, .15)
mix = lambda a, b, t: tuple(x + (y - x)*t for x, y in zip(a, b))
D = lambda r: r - R0
AZ, AR = Z.ARCH; SPAN = sqrt(AR**2 - (Z.ABACUS[1] - AZ)**2)      # half the opening at its foot


def scroll(path, w, h, d, n=16, edge=OLD, top=GOLD, both=True, **k):
    """A bronze scroll with worn gold on its back; both: mirrored too."""
    p = np.asarray(path, float)
    for s in ((1, -1) if both else (1,)): vine(p*[s, 1], w, h, d, 'Paint', edge, mix(edge, top, .38), n, **k)


def flower(u, z, d, r, tone=PINK, eye=(.62, .62, .45), petals=5, turn=0., deep=.5):
    a = np.linspace(0, tau, petals*4, endpoint=False) + turn; q = r*(.80 + .20*np.abs(np.cos(petals*(a - turn)/2))); L = np.stack([q*np.sin(a), q*np.cos(a)], 1)
    disc((u, z), L, d, 'Paint', [eye, mix(tone, DEEP, .55), tone, mix(tone, (.7, .4, .33), .3)], [0, .22, .6, 1.], [deep*r*.75, deep*r*.35, deep*r*.60, deep*r], back=-.01)


def rose(P, r, d, tone=PINK):
    """Many round roses at P (u, z): a bud in a ring of petals."""
    for u, z in P:
        a = np.linspace(0, tau, 8, endpoint=False) + rng.uniform(0, 1); L = r*rng.uniform(.9, 1.08)*np.stack([np.cos(a), np.sin(a)*1.08], 1); disc((u, z), L, d, 'Paint', [mix(tone, (.7, .4, .33), .3), mix(tone, DEEP, .8), tone, mix(tone, DEEP, .35)], [.0, .40, .62, 1.], [r*1.15, r*.95, r*.98, r*.25], back=-.01)


def bulbs(P, d, r=.017):
    """Pearls of glass at (u, z)."""
    P = np.asarray(P, float); carve.balls(np.column_stack([P[:, 0], np.full(len(P), d + r*.5), P[:, 1]]), r, 6, 'Bulb', (.74, .73, .68))


def pier():
    w = Z.PIER_W/2; a, b = D(Z.PIER_IN), D(Z.PIER); block(-w, w, a, b, Z.FOOT, Z.ABACUS[0] + .01, 'Marble', WHITE, .8); c = (0, b + .02); f = b - .015
    block(-.285, .285, f, b + .32, Z.FOOT, .24, 'Marble', WHITE, .8)
    lathe(c, [(.21, .23), (.225, .25), (.232, .29), (.225, .33), (.205, .355), (.185, .36), (.18, .385), (.195, .40), (.195, .42), (.172, .44), (.160, .50), (.158, 1.20), (.168, 1.215), (.182, 1.235), (.182, 1.26), (.168, 1.28), (.166, 1.43), (.180, 1.445), (.180, 1.465), (.150, 1.47)], 20, 'Marble', GREEN)
    m = 20                                                          # flutes
    lathe(c, [(.142, 1.46), (.136, 2.00), (.130, 2.50)], 80, 'Marble', WHITE, wide=lambda q: 1 - .10*(1 - np.abs(np.cos(q*m/2)))**.7)
    lathe(c, [(.142, 2.49), (.158, 2.505), (.158, 2.53), (.140, 2.545), (.140, 2.56), (.150, 2.60), (.172, 2.635), (.172, 2.66), (.150, 2.67), (.150, 2.70)], 24, 'Marble', GREEN, wide=lambda q: 1 + .03*np.cos(12*q))
    block(-.20, .20, f, b + .188, 2.68, 2.765, 'Marble', GREEN, .5); block(-.225, .225, f - .002, b + .225, 2.765, 2.812, 'Marble', GREEN, .5)
    for s in (-1, 1):
        lathe((s*.175, 2.695), [(.082, f + .003), (.082, b + .195), (.070, b + .206), (.060, b + .200)], 18, 'Marble', GREEN, axis='d'); p = carve.curl((s*.175, 2.695), .068, 90, 1.3, 18, -s, .12); vine(p, .011, .016, b + .199, 'Marble', GREEN, None, 18)
        flower(s*.175, 2.695, b + .206, .018, GREEN, GREEN, 5)
    # slab with slanting sides
    z0, z1 = Z.ABACUS; out = lambda t: (.325 + .05*t, b + .275 + .05*t)
    for (za, ta), (zb, tb) in (((z0, 0), (z0 + .05, 0)), ((z0 + .05, 0), (z1 - .03, 1)), ((z1 - .03, 1), (z1, 1))):
        (ua, da), (ub, db) = out(ta), out(tb); i = D(Z.PIER_IN) - .01; q = lambda u, d, z: np.stack([np.stack([np.linspace(-u, u, 5), np.full(5, d), np.full(5, z)], 1), ])
        grid(np.concatenate([q(ua, da, za), q(ub, db, zb)]), 'Marble', WHITE)
        for s in (-1, 1): e = lambda u, d, z: np.stack([np.full(4, s*u), np.linspace(i, d, 4), np.full(4, z)], 1); grid(np.stack([e(ua, da, za), e(ub, db, zb)]), 'Marble', WHITE, way=(s, 0, 0))
        grid(np.stack([np.stack([np.linspace(-u, u, 5), np.full(5, i), np.full(5, z)], 1) for u, z in ((ua, za), (ub, zb))]), 'Marble', WHITE, way=(0, -1, 0))
    for z, t, s in ((z0, 0, -1), (z1, 1, 1)): u, d = out(t); i = D(Z.PIER_IN) - .01; grid(np.stack([np.stack([np.linspace(-u, u, 5), np.full(5, y), np.full(5, z)], 1) for y in np.linspace(i, d, 4)]), 'Marble', WHITE, way=(0, 0, s))


def crossings():
    """The bronze work over a pier: a raised tongue of marble, two pairs of scrolls, a jewel between them."""
    w = D(Z.WALL[0]); rows = np.array([(2.965, .27), (3.10, .28), (3.24, .31), (3.36, .40), (3.46, .54), (3.58, .665), (3.74, .725), (3.95, .735), (4.14, .725), (4.28, .665), (4.38, .55), (4.50, .445), (4.62, .385), (4.78, .335), (4.90, .31), (5.02, .30)]); t = smooth(rows, 34); k = np.linspace(-1, 1, 17); out = .035
    G = np.stack([np.stack([k*b, np.full(17, w + out), np.full(17, z)], 1) for z, b in t]); grid(G, 'Marble', WHITE, N=np.broadcast_to([0, 1., 0], G.shape))
    for s in (-1, 1): p = np.stack([s*t[:, 1], t[:, 0]], 1); e = np.gradient(p, axis=0); n = unit(np.stack([e[:, 1]*s, 0*e[:, 0], -e[:, 0]*s], 1)); q = lambda d, o: np.stack([p[:, 0] + n[:, 0]*o, np.full(len(p), d), p[:, 1] + n[:, 2]*o], 1); M = np.stack([n + [0, .8, 0], n]); grid(np.stack([q(w + out, 0), q(w - .02, .012)]), 'Marble', WHITE, N=unit(M))
    d = w + out; sc = lambda *a, **k: scroll(*a, **k)
    sc([(.055, 3.12), (.075, 3.45), (.105, 3.72), (.20, 3.90), (.35, 4.00), (.50, 3.96), (.585, 3.85), (.55, 3.745), (.465, 3.76), (.475, 3.83)], .047, .052, d, 26); sc([(.50, 3.73), (.36, 3.67), (.22, 3.53), (.15, 3.38), (.135, 3.28), (.185, 3.265), (.195, 3.31)], .037, .042, d - .002, 18)
    sc([(.085, 4.88), (.075, 4.62), (.10, 4.45), (.20, 4.22), (.39, 4.095), (.56, 4.15), (.655, 4.29), (.625, 4.40), (.525, 4.385), (.53, 4.32)], .047, .052, d, 28); sc([(.215, 4.78), (.165, 4.80), (.135, 4.74), (.155, 4.64), (.23, 4.52), (.35, 4.44), (.46, 4.41)], .036, .042, d - .002, 18)
    for s in (-1, 1): scroll(np.array([(0 + .165*sin(q) + .02, 4.075 + .125*cos(q)) for q in np.linspace(-2.6, 2.9, 14)])*[s, 1], .032, .048, d + .006, 20, both=False)
    a = np.linspace(0, tau, 14, endpoint=False); disc((0, 4.05), np.stack([.095*np.sin(a), .115*np.cos(a)], 1), d, 'Paint', [mix(OLD, GOLD, .5), OLD, OLD, OLD], [0, .5, .85, 1.], [.085, .072, .045, .01])
    for z, s, h in ((4.23, 1, .10), (3.88, -1, .11)): disc((0, z), np.stack([.055*np.sin(a)*(1 - .25*np.cos(a)*s), h*.6*np.cos(a)], 1), d, 'Paint', [mix(OLD, GOLD, .6), OLD, OLD], [0, .6, 1.], [.060, .045, .008])
    for u, z, r, h in ((0, 3.13, .062, .070), (.075, 3.085, .042, .05), (-.075, 3.085, .042, .05), (0, 3.22, .04, .055)): b = np.linspace(0, tau, 10, endpoint=False); disc((u, z), r*np.stack([np.sin(b), 1.1*np.cos(b)], 1), d, 'Paint', [mix(OLD, GOLD, .6), OLD, OLD], [0, .6, 1.], [h, h*.8, .005])


LU, LZ = lambda x: -2.05 + (x - 612)*.00198, lambda y: 4.68 - (y - 1180)*.0020              # from the large picture of the photograph to metres on the wall
PU, PZ = lambda x: (x - 950)*.00192, lambda y: 5.49 - (y - 700)*.00194                       # the same on the cornice, from the middle of a panel
leaves = lambda P: np.array([(LU(x), LZ(y)) for x, y in P])
panel = lambda P: np.array([(PU(x), PZ(y)) for x, y in P])


def arch():
    """One bay from the abacus up: wall with its arch, white lip with pearls, twisted rope, green leaf fields, lantern on its shell."""
    f, i = D(Z.WALL[0]), D(Z.WALL[1]); z0, z1 = Z.ABACUS[1] - .01, 5.12; a = np.linspace(-asin(SPAN/AR), asin(SPAN/AR), 41); u = np.r_[-Z.HALF, -Z.HALF*.5 - SPAN*.5, AR*np.sin(a), Z.HALF*.5 + SPAN*.5, Z.HALF]; low = np.r_[z0, z0, AZ + AR*np.cos(a), z0, z0]; low[2] = low[-3] = z0; t = np.linspace(0, 1, 7)[:, None]
    for d, s in ((f, 1), (i, -1)): G = np.stack([np.broadcast_to(u, (7, len(u))), np.full((7, len(u)), d), low + (z1 - low)*t], -1); grid(G, 'Marble', WHITE, N=np.broadcast_to([0, float(s), 0], G.shape))
    k = np.linspace(i, f, 3)[:, None]; L = np.stack([AR*np.sin(a), low[2:-2]], 1); G = np.stack([np.broadcast_to(L[:, 0], (3, 41)), np.broadcast_to(k, (3, 41)), np.broadcast_to(L[:, 1], (3, 41))], -1); grid(G, 'Marble', WHITE, N=np.broadcast_to(np.stack([-np.sin(a), 0*a, -np.cos(a)], 1), G.shape)); G = np.stack([np.broadcast_to(u, (2, len(u))), np.stack([np.full(len(u), i), np.full(len(u), f)]), np.full((2, len(u)), z1)], -1); grid(G, 'Marble', WHITE, way=(0, 0, 1))
    for s in (-1, 1): v = np.linspace(SPAN, Z.HALF, 3)*s; G = np.stack([np.broadcast_to(v, (2, 3)), np.stack([np.full(3, i), np.full(3, f)]), np.full((2, 3), z0)], -1); grid(G, 'Marble', WHITE, way=(0, 0, -1))
    e = degrees(asin(SPAN/AR)); c = (0, AZ); bow([(AR - .005, f - .004), (AR - .005, f + .028), (AR + .015, f + .040), (AR + .085, f + .040), (AR + .10, f + .026), (AR + .10, f - .02)], -e + .1, e - .1, 'Marble', WHITE, c, 44); q = np.radians(np.linspace(-e + 1.2, e - 1.2, 33)); bulbs(np.stack([(AR + .022)*np.sin(q), AZ + (AR + .022)*np.cos(q)], 1), f + .043, .030)
    bow([(AR - .058, i + .20), (AR + .02, i + .20), (AR + .02, i + .30), (AR - .058, i + .30)], -e - .4, e + .4, 'Paint', GREENP, c, 40); q = np.radians(np.linspace(-e + 2, e - 2, 31)); bulbs(np.stack([(AR - .060)*np.sin(q), AZ + (AR - .060)*np.cos(q)], 1), i + .25, .018)
    for s in (-1, 1):
        a0, a1 = 5.8*s, 40.5*s; lo, hi = min(a0, a1), max(a0, a1); bow([(3.005, f - .02), (3.005, f + .032), (3.030, f + .050), (3.045, f + .035), (3.045, f - .02)], lo, hi, 'Paint', OLD, c, 16); bow([(3.165, f - .02), (3.165, f + .040), (3.185, f + .062), (3.215, f + .040), (3.215, f - .02)], lo, hi, 'Paint', mix(OLD, GREENP, .25), c, 16); bow([(3.04, f - .02), (3.04, f + .012), (3.17, f + .012), (3.17, f - .02)], lo + .05, hi - .05, 'Paint', (.05, .035, .02), c, 16)
        q = np.radians(np.linspace(lo + .3, hi - .3, 40)); carve.rope(np.stack([3.106*np.sin(q), 0*q + f + .022, AZ + 3.106*np.cos(q)], 1), .054, pitch=.36, strands=3, step=.036, per=3, mat='Paint', tone=(.10, .062, .040), caps=True)
        g = np.radians(np.linspace(9, 5.2, 4))*s; scroll([*np.stack([3.19*np.sin(g), AZ + 3.19*np.cos(g)], 1), (s*.285, 4.63), (s*.35, 4.655), (s*.375, 4.60), (s*.335, 4.585)], .030, .055, f, 14, both=False)
        # green field in its three curling frames; drawn for the left half, the right one mirrored
        m = np.array([-s, 1.]); P = leaves([(690, 1105), (760, 1070), (900, 1062), (965, 1108), (1060, 1132), (1160, 1098), (1205, 1120), (1212, 1150), (1110, 1150), (1015, 1190), (965, 1250), (890, 1305), (785, 1322), (728, 1290), (738, 1225), (690, 1195), (665, 1150)])*m; o = P.mean(0); disc(o, P - o, f, 'Marble', GREEN, [0, .5, 1.], [.012, .012, .010], back=-.01)
        for path, w in (([(955, 1052), (990, 1104), (1070, 1124), (1150, 1095), (1195, 1075), (1212, 1125), (1262, 1172), (1325, 1178), (1348, 1140), (1322, 1130)], .034), ([(720, 1085), (660, 1088), (622, 1135), (625, 1195), (668, 1212), (690, 1188)], .044), ([(722, 1215), (680, 1230), (672, 1290), (720, 1335), (810, 1350), (915, 1318), (965, 1262), (1005, 1200), (1080, 1158), (1170, 1152), (1232, 1185), (1240, 1230), (1212, 1222)], .044)): scroll(leaves(path)*m, w, .050, f, 24, both=False)
    # shell, flower and lantern over the crown
    scroll([(.02, 4.40), (.16, 4.375), (.265, 4.46), (.285, 4.59), (.21, 4.69), (.11, 4.665), (.12, 4.60)], .036, .05, f, 18, LEAF, (.36, .42, .16)); flower(0, 4.565, f, .135, PINK, BLUE, 7); lathe((0, 4.565), [(.045, f), (.066, f + .07), (.058, f + .105), (.03, f + .125)], 10, 'Paint', (.24, .25, .52), axis='d')
    d = f + .335; arm = [(0, f - .01, 4.50), (0, f + .06, 4.52), (0, f + .13, 4.62), (0, f + .20, 4.70), (0, f + .285, 4.70), (0, d, 4.62), (0, d, 4.47)]; p = np.stack([smooth(np.array(arm)[:, 1:], 14)[:, k] for k in (0, 1)], 1); mason.tube(np.column_stack([0*p[:, 0], p]), .014, 6, 'Paint', LAMP)
    lathe((0, d), [(.018, 4.475), (.03, 4.465), (.05, 4.445), (.095, 4.41), (.118, 4.375), (.128, 4.355), (.142, 4.345), (.142, 4.330), (.112, 4.322)][::-1], 12, 'Paint', LAMP); lathe((0, d), [(.055, 4.095), (.085, 4.14), (.108, 4.24), (.112, 4.325)], 6, 'Bulb', (.34, .31, .25)); lathe((0, d), [(.008, 3.965), (.02, 3.985), (.012, 4.01), (.026, 4.035), (.055, 4.075), (.066, 4.095), (.052, 4.108)], 10, 'Paint', LAMP)
    for q in range(6): w = q*tau/6; mason.tube([(sin(w)*r, d + cos(w)*r, z) for r, z in ((.060, 4.095), (.090, 4.14), (.114, 4.24), (.118, 4.33))], .0065, 4, 'Paint', LAMP)


def glazing():
    """Frames and panes of one bay. The two middle leaves are slid open, as in the photograph."""
    g = D(Z.GLASS); f0, f1 = g - .04, g + .04; e = SPAN + .06; F = lambda *a, **k: block(*a, 'Frame', IRON, **k); t0, t1 = Z.TRANSOM; F(-e, e, f0, f1, t0, t1, step=.3); F(-e, e, f0 - .012, f1 + .012, -.10, .055, step=.3); q = degrees(asin(SPAN/AR)); bow([(AR - .115, f0 + .004), (AR + .012, f0 + .004), (AR + .012, f1 + .010), (AR - .115, f1 + .010)], -q - .6, q + .6, 'Frame', IRON, (0, AZ), 40)
    F(-.035, .035, f0 + .008, f1 - .008, t1 - .01, AZ + AR - .10)
    for s in (-1, 1):
        a, b = sorted((s*(SPAN + .02), s*(SPAN - .075))); F(a, b, f0 + .003, f1 + .003, .05, t0 + .01); a, b = sorted((s*Z.DOOR, s*(Z.DOOR + .075))); F(a, b, f0 - .006, f1 - .006, .05, t0 + .01); a, b = sorted((s*(Z.DOOR + .02), s*(SPAN + .01))); F(a, b, f0 + .012, f1 - .012, .05, .15, step=.3); F(a, b, f0 + .012, f1 - .012, 2.70, t0 + .01, step=.3)
        F(*sorted((s*(Z.DOOR + .012), s*(SPAN - .03))), f0 - .055, f0 - .025, .06, 2.78, step=.3)          # the leaf that was slid aside, behind the fixed one
        u = np.linspace(Z.DOOR + .05, SPAN - .03, 5)*s; slot = rng.integers(0, 4)*.25
        for d, w in ((g + .008, 1), (g - .008, -1)): G = np.stack([np.broadcast_to(u, (4, 5)), np.full((4, 5), d), np.linspace(.13, 2.72, 4)[:, None] + 0*u], -1); grid(G, 'Pane', (1., 1., 1.) if w > 0 else (.5, .5, .5), N=np.broadcast_to([0, float(w), 0], G.shape), uv=np.stack([.125 + s*0 + (np.abs(G[..., 0]) - 1.8)*.18 + (.25 if s > 0 else .5), .01 + G[..., 2]*.172], -1))
        u = np.linspace(.02, SPAN + .0, 13)*s; top = AZ + np.sqrt(np.maximum((AR - .05)**2 - u**2, 0)); top = np.maximum(top, t1 - .02)
        for d, w in ((g + .008, 1), (g - .008, -1)): k = np.linspace(0, 1, 4)[:, None]; G = np.stack([np.broadcast_to(u, (4, 13)), np.full((4, 13), d), (t1 - .03) + (top - t1 + .03)*k], -1); grid(G, 'Pane', (1., 1., 1.) if w > 0 else (.5, .5, .5), N=np.broadcast_to([0, float(w), 0], G.shape), uv=np.stack([.5 + G[..., 0]/5.0, .505 + (G[..., 2] - t1 + .03)/1.36*.485], -1))


CLOUD = [(950, 478), (1000, 482), (1035, 525), (1062, 540), (1110, 522), (1160, 486), (1230, 470), (1288, 508), (1302, 560), (1335, 572), (1390, 590), (1428, 650), (1435, 710), (1410, 785), (1352, 822), (1330, 868), (1262, 898), (1170, 884), (1090, 862), (1040, 868), (1000, 850), (950, 846)]


def field(k, crest=True):
    """One painted panel of the cornice with all that hangs on it."""
    b = D(Z.BAND[0]) + .004; half = panel(CLOUD); L = np.vstack([half, (half*[-1, 1])[-2:0:-1]]); o = np.array([0, 5.49]); E = smooth(np.vstack([L, L[:1]]), 97)[:-1] - o; col, row = k % 4, (k//4) % 4; uv = lambda P: np.stack([(col + .5 + P[..., 0]/2.02)/4, (row + .5 + P[..., 1]/1.02)/4], -1)
    disc(o, E*.985, b, 'Landscape', (1., 1., 1.), [0, .35, .7, 1.], [.010, .010, .010, .010], uv=uv); G = np.vstack([E, E[:1]]) + o; vine(G*[1, 1], .026, .042, b, 'Paint', OLD, mix(OLD, GOLD, .16), 97, shut=True, soft=False); vine((np.vstack([E, E[:1]])*.955 + o), .013, .026, b + .008, 'Paint', GOLD, None, 97, shut=True, soft=False)
    q = np.linspace(0, len(E), 25)[:-1].astype(int); bulbs(E[q[1:]]*.86 + o, b + .012, .029)
    for s in (-1, 1):
        for x, y in ((1090, 482), (1338, 532)): u, z = PU(x)*s, PZ(y); rose([(u, z)], .040, b + .02); scroll([(u - .06*s, z - .05), (u + .01*s, z - .07), (u + .05*s, z - .02)], .018, .028, b, 8, LEAF, LEAF, both=False)
        flower(PU(1397)*s, PZ(893), b + .008, .072, PINK, PINK, 7); N0, N1 = np.array([PU(1400)*s, PZ(905)]), np.array([PU(1015)*s, PZ(980)]); t = np.linspace(0, 1, 22); P = N0 + (N1 - N0)*t[:, None]; P[:, 1] -= .165*np.sin(pi*t**.9); y = b + .035
        vine(P, .020, .03, y - .01, 'Paint', LEAF, None, 22, sink=.03, rear=True); rose(P[[2, 5, 8, 11, 14, 17, 20]] - [0, .016], np.array(.047), y); w = P[[0, 3, 4, 6, 7, 9, 10, 12, 13, 15, 16, 18, 19]]; carve.balls(np.column_stack([w[:, 0] + rng.normal(0, .008, len(w)), np.full(len(w), y + .015), w[:, 1] + .030*(-1)**np.arange(len(w))]), .021, 6, 'Paint', LEAF)
    # shell in a gold ring, the large flower at the top edge
    z = PZ(935); a = np.linspace(0, tau, 24, endpoint=False); R = np.stack([.128*np.sin(a), np.where(np.cos(a) > 0, .150, .215)*np.cos(a)], 1); disc((0, z), R, b, 'Paint', [mix(BLUE, (.7, .75, .75), .1), mix(BLUE, (.7, .75, .75), .5), GOLD, GOLD, OLD], [0, .72, .78, .92, 1.], [.050, .055, .085, .085, .02])
    for i in range(-3, 4): w = i*.36; vine([(0, z - .07), (.055*sin(w), z - .07 + .10*cos(w)), (.098*sin(w), z - .055 + .155*cos(w))], .011, .020, b + .048, 'Paint', BLUE, (.62, .68, .68), 6, ends=.5)
    disc((0, z - .185), [(0, .055), (.05, .03), (.035, -.03), (0, -.075), (-.035, -.03), (-.05, .03)], b, 'Paint', [BLUE, GOLD, GOLD], [0, .6, 1.], [.05, .06, .02], back=-.017); flower(0, PZ(440), b + .055, .140, mix(PINK, DEEP, .45), mix(PINK, DEEP, .8), 6)
    scroll([(.02, PZ(845)), (.07, PZ(818)), (.115, PZ(838)), (.10, PZ(870)), (.075, PZ(862))], .016, .04, b + .004, 10)
    if crest:
        w = D(Z.BAND[0]) - .10; block(-1.02, 1.02, w - .045, w + .02, 5.90, Z.WAVE - .012, 'Paint', CREAM, .17, faces='uUdDZ')
        for s in (-1, 1): scroll([(.07, 6.36), (.20, 6.36), (.42, 6.315), (.60, 6.255), (.685, 6.24), (.70, 6.29), (.66, 6.30)], .040, .065, w + .012, 18, both=False, rear=True, edge=mix(OLD, GOLD, .35)) if s > 0 else scroll(np.array([(.07, 6.36), (.20, 6.36), (.42, 6.315), (.60, 6.255), (.685, 6.24), (.70, 6.29), (.66, 6.30)])*[-1, 1], .040, .062, w + .013, 18, both=False, rear=True, edge=mix(OLD, GOLD, .35))
        P = np.array([(0, .15), (.10, .13), (.20, .075), (.36, .055), (.44, -.02), (.36, -.09), (.20, -.115), (0, -.13)]); P = np.vstack([P, (P*[-1, 1])[-2:0:-1]]); disc((0, 6.365), P, w - .030, 'Paint', [OLD, OLD, mix(OLD, GOLD, .5), OLD], [0, .5, .9, 1.], [.075, .070, .060, .055], back=-.022, rear=(.42, .37, .25))
        for x, h in ((.13, .045), (.24, .035)): scroll([(x - .08, 6.30), (x, 6.315 + h), (x + .10, 6.34), (x + .14, 6.375), (x + .09, 6.395)], .022, .05, w + .030, 10, LEAF, (.22, .42, .22), rear=True)
        scroll([(.05, 6.21), (.14, 6.17), (.24, 6.20), (.22, 6.24), (.17, 6.225)], .018, .05, w + .02, 10); scroll([(.26, 6.19), (.34, 6.16), (.43, 6.185), (.41, 6.215)], .016, .045, w + .02, 9)
        a = np.linspace(0, tau, 14, endpoint=False); disc((0, 6.345), np.stack([.055*np.sin(a), .078*np.cos(a)], 1), w + .04, 'Paint', [(.05, .10, .30), (.03, .06, .18), GOLD, OLD], [0, .7, .8, 1.], [.045, .035, .035, .0], back=-.03)
        for i in range(-3, 4): vine([(.05*sin(i*.42), 6.40 + .02*cos(i*.42)), (.115*sin(i*.42), 6.385 + .105*cos(i*.42))], .013, .032, w + .034, 'Paint', DEEP, GOLD, 5, ends=.6, rear=True)


def pilaster():
    """The strip between two panels with its gold lines, the grey shell on it, buds below."""
    b = D(Z.BAND[0]); f = b + .045; block(-.172, .172, b - .02, f, 5.12, 5.97, 'Paint', CREAM, .3); block(-.183, .183, b - .02, b + .10, 4.99, 5.11, 'Paint', CREAM, .3)
    grid([[(-w, d, z), (-w*.33, d, z), (w*.33, d, z), (w, d, z)] for w, d, z in ((.183, b + .10, 5.108), (.176, b + .062, 5.150), (.172, f - .001, 5.20))], 'Paint', CREAM)
    for s in (-1, 1): grid([[(s*w, b - .02, z), (s*w, d, z)] for w, d, z in ((.183, b + .10, 5.108), (.176, b + .062, 5.150), (.1721, f - .001, 5.20))], 'Paint', CREAM, way=(s, 0, 0))
    for s in (-1, 1): vine([(s*.100, 5.21), (s*.100, 5.50), (s*.100, 5.78)], .012, .012, f, 'Paint', GOLD, None, 6, ends=.9); vine([(s*.075, 5.135), (s*.036, 5.20), (s*.034, 5.50), (s*.036, 5.79), (s*.065, 5.86), (s*.115, 5.86), (s*.13, 5.80), (s*.095, 5.765), (s*.07, 5.80)], .012, .012, f + .0005, 'Paint', GOLD, None, 20, ends=.8)
    vine([(0, 5.80), (0, 5.95)], .012, .03, f, 'Paint', mix(CREAM, LEAF, .4), None, 4); z0, w = Z.SHELL; a = np.linspace(-pi, pi, 49)[:-1]; q = np.abs(np.cos(a*4.5)); r = (.80 + .20*q)*(1 + .10*np.cos(a)**8*(np.cos(a) > 0)); r = r*np.where(np.abs(a) > pi*.86, .62, 1.); L = np.stack([w*1.04*r*np.sin(a), (.335*np.where(np.cos(a) > 0, 1., 1.02))*r*np.cos(a)], 1); rib = .030*np.cos(a*9); d = f + .035
    disc((0, z0), L, d, 'Paint', [mix(GREY, LEAF, .3), mix(GREY, BLUE, .25), mix(GREY, (.12, .14, .12), .35), GREY, mix(GREY, CREAM, .55)], [0, .35, .62, .86, 1.], [.02, .02 + rib*.5, .035 + rib, .065 + rib, .085 + rib*.6], back=(.040, -.045), rear=(.42, .40, .31)); block(-.10, .10, b - .06, d - .02, 5.90, 6.30, 'Paint', GREY, .4)
    for u, z, r in ((0, .060, .088), (-.082, -.080, .080), (.082, -.080, .080)): flower(u, z0 + z, d + .055, r, PINK, (.55, .60, .50), 5, .3*u)
    for t in (0, -.98, .98): flower(w*1.04*sin(t), z0 + .335*cos(t), d + .070, .052, PINK, (.42, .30, .05), 5, t)
    q = np.array([-2.2, -1.75, -1.32, -.66, -.28, .28, .66, 1.32, 1.75, 2.2]); bulbs(np.stack([w*.74*np.sin(q), z0 + .245*np.cos(q)], 1), d + .062, .031)
    e = D(Z.WALL[0]); [flower(u, z, e + .02, .05, LEAF, GREENP, 5) for u, z in ((-.10, 4.93), (0, 4.905), (.10, 4.93))]; rose([(0, 4.86)], .035, e + .026, mix(PINK, DEEP, .3)); carve.balls([(-.05, e + .03, 4.945), (.05, e + .03, 4.945), (-.10, e + .04, 4.90), (.10, e + .04, 4.90)], .032, 6, 'Paint', LEAF)


def crown():
    """What runs round without a break: cornice, roof, cupola."""
    r, z0, z1 = Z.BAND; t = Z.TOP; top = [(8.83, z0 + .035), (r - .02, z0 - .02), (r + .035, z0 - .02), (r + .045, z0), (r + .03, z0 + .02), (r + .045, z0 + .045), (r + .012, z0 + .075), (r, z0 + .08), (r, z1 - .03), (r + .015, z1 - .015), (r + .02, z1 + .01), (r + .055, z1 + .025), (r + .06, z1 + .045), (r + .10, z1 + .055), (r + .115, z1 + .075), (r + .115, t - .01), (r + .09, t), (8.82, t), (8.82, 5.50)]
    around(top, 'Paint', [CREAM, CREAM, GOLD, CREAM, GOLD, CREAM, GOLD, CREAM, CREAM, GOLD, CREAM, GOLD, CREAM, GOLD, CREAM, CREAM, CREAM, CREAM], 2.)
    r0, z0, r1, z1 = Z.ROOF; n = 120; a = np.linspace(0, tau, n + 1); up = 0*a; k = np.linspace(0, 1, 7)[:, None]; r = (r0 + .03 + (r1 - r0)*k); s = (z1 - z0)/(r0 - r1); q = np.stack([r*np.sin(a), r*np.cos(a), z0 + (z1 - z0)*k + up*np.minimum(1, r/3.)], -1); N = unit(np.stack([s*np.sin(a), s*np.cos(a), 0*a + 1], -1)); grid(q, 'Paint', (.55, .49, .35), N=np.broadcast_to(N, q.shape)); L = np.hypot(r0 - r1, z1 - z0)
    def seam():                                                     # standing seams of the sheet metal
        for u0, u1, h0, h1, w in ((-.02, -.008, 0, .032, (-1, 0, .4)), (-.008, .008, .032, .032, (0, 0, 1)), (.008, .02, .032, 0, (1, 0, .4))): grid(np.stack([[(u*(.35 + .65*(1 - t)), r0 + .02 + (r1 - r0)*t, z0 + (z1 - z0)*t + h - (.006 if h == 0 else 0)) for t in np.linspace(0, .97, 7)] for u, h in ((u0, h0), (u1, h1))]), 'Paint', (.52, .46, .32), way=w)
    bays(np.arange(120)*3., seam, bend=False, r=0.)
    around([(8.86, 5.115), (8.4, 5.115), (r0 - .4, z0 - .10), (r1 - .1, z1 - .14), (0., z1 - .14)][::-1], 'Paint', (.20, .18, .14), 6.)
    w, e, t, tip = Z.CUPOLA; lathe((0, 0), [(.56, z1 - .10), (.56, z1 + .08), (.50, z1 + .12), (.10, z1 + .16)], 12, 'Paint', mix(CREAM, OLD, .3)); lathe((0, 0), [(.075, z1 + .1), (.075, e + .1)], 8, 'Paint', LAMP)
    for i in range(6): q = (i + .5)*tau/6; lathe((.42*sin(q), .42*cos(q)), [(.03, z1 + .1), (.03, e + .06)], 6, 'Paint', CREAM)
    # dome of six curved fields with cream ribs, scalloped edge
    h = np.linspace(0, 1, 8); R = w*np.array([1., .975, .93, .855, .74, .57, .34, .10]); H = e + (t - e)*np.array([.02, .16, .32, .50, .68, .84, .95, 1.]); C = np.arange(7)*tau/6 + tau/12 + radians(6)
    for i in range(6):
        p, q = [np.stack([R*sin(x), R*cos(x), H], 1) for x in C[i:i + 2]]; m = (C[i] + C[i + 1])/2; k = np.linspace(0, 1, 5)[None, :, None]; G = p[:, None]*(1 - k) + q[:, None]*k; grid(G, 'Paint', np.array(mix((.095, .090, .050), OLD, .3)), way=(sin(m), cos(m), .3)); mason.tube(p*[1.01, 1.01, 1], .021, 6, 'Paint', CREAM); G2 = G*[.96, .96, 1] - [0, 0, .02]; grid(G2, 'Paint', (.26, .15, .06), way=(-sin(m), -cos(m), -.3)); grid(np.stack([G[0], G2[0]]), 'Paint', (.26, .15, .06), way=(0, 0, -1))
        x = np.linspace(0, 1, 37); L = p[0]*(1 - x[:, None]) + q[0]*x[:, None]; lo = H[0] - .035 - .045*np.abs(np.sin(x*pi*9)); o = np.array([sin(m), cos(m), 0])
        for s in (1, -1): grid(np.stack([L*[1, 1, 0] + o*(.012*s + .01) + np.array([0, 0, 1.])*(H[0] + .045), L*[1, 1, 0] + o*(.012*s + .01) + lo[:, None]*[0, 0, 1.]]), 'Paint', CREAM, way=o*s)
        grid(np.stack([L*[1, 1, 0] + o*(.012*s + .01) + lo[:, None]*[0, 0, 1.] for s in (1, -1)]), 'Paint', CREAM, way=(0, 0, -1)); grid(np.stack([L*[1, 1, 0] + o*(.012*s + .01) + np.array([0, 0, 1.])*(H[0] + .045) for s in (1, -1)]), 'Paint', CREAM, way=(0, 0, 1))
        lathe(p[0, :2]*1.012, [(.012, H[0] - .10), (.030, H[0] - .075), (.026, H[0] + .05)], 8, 'Paint', CREAM)
    b = t + .10; lathe((0, 0), [(.05, t - .03), (.10, t + .0), (.055, t + .02), (.10, b - .04), (.115, b), (.10, b + .05), (.05, b + .085), (.075, b + .10), (.075, b + .125), (.04, b + .14), (.055, b + .17), (.03, b + .20), (.012, tip - .02), (.008, tip)], 14, 'Paint', [CREAM]*7 + [GOLD]*6)


def build():
    K = np.arange(Z.N)*360/Z.N; bays(K + 180/Z.N, pier, bend=False); bays(K + 180/Z.N, crossings); bays(K, arch)
    for a in K: bays([a], glazing)
    for i in range(20): bays([(i - 9.5)*18], lambda: field(i*3 % 16 if i != 9 else 1, crest=i != 9))       # the panel left of the middle has lost its crest
    bays(np.arange(20)*18., pilaster); crown()
