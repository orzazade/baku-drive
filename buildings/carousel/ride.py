"""The part that turns: floor, drum, upper floor, poles, horses, a car, a carriage, the ceiling. It stands in the file as a mesh of its own whose zero is the axis."""
import numpy as np
from math import pi, tau, radians, sin, cos
import shape as Z, figure as fg, mason, carve
from flatwork import bays, grid, vine, lathe, block, around, disc, unit, rng, R0, SIZE
from house import mix
P, PANEL, BRASS = 'TurnPaint', 'TurnPanel', 'TurnBrass'
WHITE, CREAM, GOLD, DARK, GREEN, RED, BROWN = (.68, .66, .60), (.62, .55, .38), (.42, .27, .055), (.030, .024, .018), (.045, .17, .11), (.30, .05, .035), (.17, .075, .028)


def horse(most=2600):
    """A galloping horse, looking to +x, its middle at zero: about 1.35 m long. Returns skins with tones: body, mane and tail, saddle, hoofs."""
    e, l, b = fg.egg, fg.limb, fg.bend; c = fg.Clay((-.85, -.26, -.80), (.90, .26, .75), .0155); A = lambda s, k=.04: c.add(s, k)
    A(e((-.28, 0, .02), (.27, .165, .195))); A(e((.02, 0, .0), (.33, .155, .175)), .08); A(e((.30, 0, .04), (.21, .15, .205)), .07)
    for s in b([(.31, 0, .08), (.43, 0, .24), (.51, 0, .38), (.555, 0, .47)], (.155, .128, .102, .086)): A(s, .05)
    A(e((.595, 0, .455), (.080, .056, .088)), .03)
    for s in b([(.575, 0, .505), (.67, 0, .435), (.775, 0, .335)], (.066, .054, .040)): A(s, .03)
    A(e((.785, 0, .318), (.042, .040, .040)), .02); [A(l((.545, .032*s, .565), (.560, .044*s, .645), .021, .006), .012) for s in (-1, 1)]; [c.cut(e((.805, .030*s, .325), (.012, .010, .010)), .004) for s in (-1, 1)]
    for s, front, hind in ((1, [(.34, 0, -.05), (.56, 0, -.17), (.60, 0, -.36), (.50, 0, -.46)], [(-.36, 0, -.03), (-.42, 0, -.24), (-.60, 0, -.36), (-.66, 0, -.56)]), (-1, [(.32, 0, -.06), (.44, 0, -.27), (.36, 0, -.44), (.24, 0, -.47)], [(-.33, 0, -.04), (-.30, 0, -.27), (-.46, 0, -.42), (-.44, 0, -.62)])):
        for leg, r in ((front, (.090, .054, .034, .030)), (hind, (.120, .068, .036, .031))):
            for q in b([(x, .085*s, z) for x, _, z in leg], r): A(q, .025)
    body = c.skin(most); m = fg.Clay((-.95, -.20, -.45), (.75, .20, .75), .0165)
    for i in range(12): t = i/11; x, z = .20 + .325*t, .235 + .335*t - .05*t*(1 - t); [m.add(q, .012) for q in b([(x + .025, .0, z + .012), (x - .01, .080*(-1)**i, z - .03), (x + .015, .118*(-1)**i, z - .10), (x - .035, .125*(-1)**i, z - .17)], (.036, .034, .028, .010))]
    for i in range(5): y = (i - 2)*.022; [m.add(q, .015) for q in b([(-.50, y*.5, .10), (-.57, y, .15), (-.655, y*1.2, .12), (-.71, y*1.5, .0), (-.735 + .01*i, y*1.7, -.13), (-.765 + .02*i, y*1.6, -.24), (-.82 + .02*i, y*1.3, -.31)], (.030, .038, .044, .046, .042, .032, .010))]
    [m.add(q, .012) for q in b([(.545, 0, .59), (.61, 0, .555), (.645, 0, .49)], (.028, .026, .010))]; mane = m.skin(int(most*.45)); s = fg.Clay((-.40, -.24, -.20), (.45, .24, .40), .0175); s.add(e((-.04, 0, .065), (.235, .168, .135)), .01); s.add(e((-.21, 0, .20), (.055, .12, .07)), .03); s.add(e((.13, 0, .195), (.05, .07, .06)), .03); saddle = s.skin(int(most*.3))
    h = fg.Clay((-.80, -.16, -.75), (.70, .16, -.35), .0155); [h.add(l((x, y, z), (x + dx, y, z + dz), .036, .046), .005) for x, y, z, dx, dz in ((.50, .085, -.46, -.045, -.035), (.24, -.085, -.47, -.055, -.012), (-.66, .085, -.56, -.02, -.055), (-.44, -.085, -.62, .008, -.06))]; hoof = h.skin(int(most*.12))
    return body, mane, saddle, hoof


def pole(u, d, z0, z1, r=.021, n=None):
    """Twisted brass: three flutes that wind up."""
    k = n or int((z1 - z0)/.055); a = np.linspace(0, tau, 7); z = np.linspace(z0, z1, k)[:, None]; w = a + z*tau/.33; q = r*(1 + .16*np.cos(3*a)); G = np.stack([u + q*np.sin(w), d + q*np.cos(w), z + 0*a], -1); N = np.stack([np.sin(w), np.cos(w), 0*w], -1); tone = np.where(np.cos(3*a) > 0, 1., .55)[None, :, None]*np.array((.62, .43, .13)); grid(G, BRASS, np.broadcast_to(tone, G.shape), N=N)


def mount(H, z, s=1., look=0, kind=0):
    """One horse on its pole; drawn on the flat wall, its head to the right (that way the floor turns)."""
    coat = ((.70, .68, .62), (.66, .60, .48), (.72, .70, .66), (.24, .14, .07))[kind % 4]; mane = (GOLD, (.30, .16, .05), (.52, .50, .45), (.06, .04, .03))[kind % 4]; cloth = (GREEN, RED, (.07, .11, .28), (.40, .20, .04))[(kind*3 + 1) % 4]
    for (V, F, N), t in zip(H, (coat, mane, cloth, (.05, .04, .03))):
        c, a = cos(look), sin(look); q = V*s; q = np.stack([q[:, 0]*c - q[:, 2]*a, q[:, 1], q[:, 0]*a + q[:, 2]*c + z], 1); m = np.stack([N[:, 0]*c - N[:, 2]*a, N[:, 1], N[:, 0]*a + N[:, 2]*c], 1); mason.put(P, q, m, F, q[:, [0, 2]], t)
    if s > .8:                                                      # eyes, bridle, breast strap
        c, a = cos(look), sin(look); q = lambda L: [(x*c - w*a, y, x*a + w*c + z) for x, y, w in L]; carve.balls(q([(.635, .052, .478), (.635, -.052, .478)]), .014, 6, P, (.012, .010, .010))
        for y in (-1, 1): mason.tube(q([(.545, y*.070, .545), (.625, y*.066, .425), (.735, y*.050, .355)]), .009, 5, P, cloth); mason.tube(q([(.735, y*.050, .355), (.52, y*.115, .30), (.16, y*.120, .235)]), .008, 5, P, cloth); mason.tube(q([(.14, y*.165, .10), (.36, y*.152, .06), (.50, y*.05, -.02), (.515, 0., -.03)]), .013, 5, P, cloth)
        mason.tube(q([(.735, .050, .355), (.765, .022, .385), (.765, -.022, .385), (.735, -.050, .355)]), .009, 5, P, cloth)


def car():
    """An open motor car of about 1910, 1.9 m long, its nose to the right."""
    B = lambda *a, t=DARK: block(*a, P, t, 1.); z = Z.FLOOR[1]
    for x in (-.62, .62):
        for d in (-.42, .42):
            s = 1 if d > 0 else -1; lathe((x, z + .27), sorted([(.235, d - .035), (.27, d - .03), (.27, d + .03), (.235, d + .035)], key=lambda p: p[1]), 18, P, DARK, axis='d'); lathe((x, z + .27), [(.04, d - .05), (.05, d + .05)], 8, P, GOLD, axis='d'); a = np.linspace(0, tau, 19)
            for y, w in ((d + .0365*s, s), (d - .0365*s, -s)): grid(np.stack([np.stack([x + r*np.sin(a), 0*a + y, z + .27 + r*np.cos(a)], -1) for r in (.205, .238)]), P, (.60, .56, .46), way=(0, w, 0))
            for i in range(5): q = i*pi/5; c, k = cos(q), sin(q); mason.tube([(x - .21*c, d + .036*s, z + .27 - .21*k), (x + .21*c, d + .036*s, z + .27 + .21*k)], .013, 4, P, (.50, .26, .05))
    B(-.85, .85, -.30, .30, z + .28, z + .36); B(-.80, .30, -.36, .36, z + .355, z + .62, t=BROWN); B(-.84, -.28, -.37, .37, z + .60, z + .92, t=BROWN); B(-.70, -.32, -.30, .30, z + .92, z + .945, t=RED); B(.28, .88, -.24, .24, z + .355, z + .72, t=(.035, .06, .045)); B(.875, .91, -.20, .20, z + .36, z + .70, t=GOLD); B(.10, .13, -.33, .33, z + .60, z + 1.10, t=GOLD); B(-.28, .10, -.32, .32, z + .60, z + .68, t=RED)
    mason.tube([(.12, 0, z + .60), (-.02, 0, z + .86)], .014, 5, P, DARK); [lathe((.93, z + .62), [(.03, s*.28 - .05), (.07, s*.28), (.05, s*.28 + .05)], 10, P, GOLD, axis='d') for s in (-1, 1)]; [B(-.88, .88, s*.335 - .11 if s < 0 else .335 - .04, s*.335 + .04 if s < 0 else .335 + .11, z + .555, z + .58) for s in (-1, 1)]


def carriage():
    """A boat-shaped carriage with a curled front and back."""
    z = Z.FLOOR[1]; t = np.linspace(-1, 1, 21); lo, hi = z + .10 + .16*t**4, z + .55 + .42*np.abs(t)**2.2
    for s in (-1, 1):
        o, i = [np.stack([np.stack([.95*t, 0*t + s*q, lo + (hi - lo)*k], -1) for k in (0, .5, 1)]) for q in (.44, .40)]; grid(o, P, (.60, .56, .42), way=(0, s, 0)); grid(i, P, RED, way=(0, -s, 0)); grid(np.stack([o[-1], i[-1]]), P, GOLD, way=(0, 0, 1)); grid(np.stack([o[0], i[0]]), P, GOLD, way=(0, 0, -1)); [grid(np.stack([o[:, k], i[:, k]]), P, GOLD, way=(w, 0, 0)) for k, w in ((0, -1), (-1, 1))]
        L = np.stack([.95*t, hi], 1); vine(L, .035, .035, .435, P, GOLD, None, 21, sink=.03, rear=True) if s > 0 else None
    t = np.linspace(-.93, .93, 21); G = np.stack([np.stack([.95*t, 0*t + y, z + .13 + .16*t**4], -1) for y in (-.42, 0, .42)]); grid(G, P, RED); grid(G - [0, 0, .02], P, BROWN, way=(0, 0, -1)); [block(a, b, -.41, .41, z + l, z + h, P, RED, 1.) for a, b, l, h in ((-.86, -.45, .125, .46), (.45, .86, .125, .46), (-.93, -.86, .20, .92), (.86, .93, .20, .92))]


def build():
    f0, f1 = Z.FLOOR; R = Z.TURN; dk, d0, d1 = Z.DECK; c0, c1 = Z.CANOPY; reps = lambda per, r: max(1, round(tau*r/per))
    def strip(v0, v1, z0, z1, r, per): m = reps(per, r); return lambda i, q, a, z: np.stack([np.broadcast_to(a/tau*m, (2, len(a))), np.broadcast_to(v0 + (z - z0)/(z1 - z0)*(v1 - v0), (2, len(a)))], -1)
    boards = lambda i, q, a, z: np.stack([np.broadcast_to(a/tau*12, (2, len(a))), np.broadcast_to(.525 + (q % 1.0001)*.16, (2, len(a)))], -1)
    around([(0., f0 - .06), (R - .25, f0 - .06), (R - .25, f0), (R, f0)], P, DARK, 5.); around([(R, f0), (R, f1)], PANEL, (1, 1, 1.), 2.5, strip(.725, .843, f0, f1, R, 1.6)); around([(R, f1), (R - .04, f1 + .012), (R - .05, f1)], P, (.30, .29, .27), 2.5); around([(r, f1) for r in (R - .04, 6., 5., 4., 3.2)], PANEL, (1, 1, 1.), 5., boards)
    r = 3.30; around([(r, f1 - .01), (r, d0 + .01)], PANEL, (1, 1, 1.), 3., strip(.03, .485, f1, d0, r, tau*r/6)); a = d0; around([(r - .1, a), (dk, a)], P, CREAM, 2.5); around([(dk, a), (dk, d1)], PANEL, (1, 1, 1.), 2.5, strip(.860, .998, d0, d1, dk, 3.4)); around([(dk, d1), (dk - .05, d1 + .012), (2., d1 + .012)], P, (.20, .13, .08), 5.)
    r = 2.2; around([(r, d1), (r, c0 + .01)], PANEL, (.8, .8, .8), 5., strip(.03, .485, d1, c0, r, tau*r/4)); around([(r - .1, c0), (R - .008, c0)], P, (.50, .47, .38), 2.5); around([(R, c0 - .0), (R, c1)], PANEL, (1, 1, 1.), 2.5, strip(.860, .998, c0, c1, R, 3.8)); around([(R - .021, c0 + .01), (R - .021, c0 - .03), (R + .02, c0 - .03), (R + .02, c0 + .02), (R, c0 + .02)], P, GOLD, 2.5); around([(R, c1), (R + .03, c1), (R + .03, c1 + .03), (0., c1 + .22)], P, (.40, .36, .26), 5.)
    H, L = horse(), horse(900); K = lambda n, s=0.: (np.arange(n) + s)*360/n
    def column():                                                   # brass pole on a green winding foot, at the rim
        z = f1; lathe((0, 0), [(.075, z - .01), (.075, z + .05), (.05, z + .08), (.062, z + .30), (.055, z + .62), (.040, z + .74), (.048, z + .76), (.048, z + .80), (.03, z + .82)], 12, P, [WHITE, WHITE, WHITE, GREEN, GREEN, GREEN, DARK, DARK], wide=None); pole(0, 0, z + .80, c0 + .02, .026)
        for i in range(2): w = np.linspace(0, tau*1.3, 14) + i*pi; mason.tube(np.stack([.060*np.sin(w), .060*np.cos(w), z + .10 + np.linspace(0, .60, 14)], 1), .012, 4, P, WHITE)
    bays(K(12), column, bend=False, r=6.70)
    def post(): block(-.045, .045, -.045, .045, d1 - .01, c0 + .02, P, WHITE, 1.); carve.balls([(0, .048, z) for z in np.arange(d1 + .2, c0 - .1, .16)], .022, 6, P, (.62, .60, .52))
    bays(K(12, .5), post, bend=False, r=dk - .132); bays(K(72), lambda: mason.tube([(0, 0, d1), (0, 0, d1 + .75)], .010, 4, BRASS, (.5, .34, .10)), bend=False, r=dk - .10); around([(dk - .125, d1 + .73), (dk - .075, d1 + .73), (dk - .075, d1 + .77), (dk - .125, d1 + .77), (dk - .125, d1 + .73)], BRASS, (.55, .38, .11), 5.)
    n = 14
    for i in range(n):
        a = (i + .28)*360/n
        if i == 1: bays([a], car, bend=False, r=5.85); continue
        if i == 8: bays([a], carriage, bend=False, r=5.85); continue
        for j, r in enumerate((6.28, 5.42)):
            z = f1 + .98 + .20*sin(i*2.3 + j*2.0); s = i*2 + j; bays([a + (4.5 if j else 0)], lambda: (mount(H, z, 1., .10*sin(s*1.7), 0 if s == 0 else s), pole(0, 0, f1 - .005, c0 + .02, .019)), bend=False, r=r)
    for i in range(12): z = d1 + .68 + .12*sin(i*2.1); bays([(i + .2)*30], lambda: (mount(L, z, .72, 0., i + 2), pole(0, 0, d1, c0 + .02, .014, 30)), bend=False, r=3.75)
