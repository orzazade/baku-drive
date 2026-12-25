"""The lower station, Bahram Gur: a high arch that leans to the square, a glass hall under it, steps before it, stone walls where the hill begins.
0 is the floor at the doors; the front looks to -y, down to the square. Sizes from three solved photographs and the outline of OpenStreetMap (README.md)."""
import numpy as np
import mason as m, cladding as cl
import shell
from shell import dice, SILVER, STEEL
from parts import Side, glazed, stone, steps, box, railing, GRANITE, STONE, FRAME, DEEP
from rails import rail, SLOPE, WOOD, GAUGE
W, Y0, Y1, ROWS = 5.30, -12.70, 7.80, (0., 3.40, 5.08)                         # half the glass hall, its front and back wall, the bars across
FOOT, TOP = (7.49, -10.92, .12), (0., -17.04, 10.81)                           # feet and highest point of the front arch
BACK, HIGH = (6.70, 8.90, 5.90), (0., 10.2, 13.1)                              # the same of the back arch, which stands on the walls
SIDE = [(7.49, -10.92, .12), (6.75, -8.55, 1.30), (6.25, -7.75, 3.0), (6.10, -6.60, 4.55), (6.15, -4.4, 5.55), (6.30, -1.4, 6.10), (6.50, 3.2, 6.25), (6.70, 8.90, 5.90)]
RAIL, STEPS = 1.30, (11, .150, .34)                                            # top of the rails at the back wall; steps: how many, rise, run


def smooth(P, n):
    """A soft line through points, n pieces of the same length."""
    P = np.asarray(P, float); Q = np.concatenate([[2*P[0] - P[1]], P, [2*P[-1] - P[-2]]]); out = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, 24, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - 3*c + d - a)*t**3))
    out = np.array(out + [P[-1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]); return np.stack([np.interp(np.linspace(0, s[-1], n + 1), s, out[:, k]) for k in range(3)], 1)


def net(lift=.024, a=15, b=20):
    # the lines of the net run across, from side to side
    neg = np.array([-1, 1, 1.]); F = lambda n: shell.arch(np.array(FOOT)*neg, FOOT, TOP, n, .90, 1.93); B = lambda n: shell.arch(np.array(BACK)*neg, BACK, HIGH, n, .95, 1.7); S = lambda n: smooth(SIDE, n)
    P, T, E, fixed = shell.field(S(b)*neg, S(b), F(a), B(a), lift); return P, T, E, fixed, [F(90), B(70), S(80)*neg, S(80)]


def inside(x, y0, y1, z, top, mouth=1):
    """The way the car takes into the house: side walls, floor, rails, a dark end. z: top of the rails at y1; they climb to +y. mouth: 1 if it is open to +y, -1 if to -y."""
    f = lambda y: z + (y - y1)*SLOPE; w = 1.72
    for s in (-1, 1): q = [(x + s*w, y0, f(y0) - .5), (x + s*w, y1, f(y1) - .5), (x + s*w, y1, top), (x + s*w, y0, top)]; cl.put('HeroStone', q, [(-s, 0, 0)]*4, m.quads(1), np.array([(p[1], p[2]) for p in q])/2.2, GRANITE*.42)
    e = y0 if mouth > 0 else y1; q = [(x + w*s, e, h) for s, h in ((mouth, f(e) - .5), (-mouth, f(e) - .5), (-mouth, top), (mouth, top))]; cl.put('HeroGlass', q, [(0, mouth, 0)]*4, m.quads(1), [(.10 + p[0]/24., (p[2] - f(e) + .5)/10.5) for p in q], np.full(3, .6))      # at its end the hall, painted
    cl.put('HeroStone', [(x - w, y0, f(y0) - .30), (x + w, y0, f(y0) - .30), (x + w, y1, f(y1) - .30), (x - w, y1, f(y1) - .30)], [(0, 0, 1)]*4, m.quads(1), np.zeros((4, 2)), GRANITE*.40); cl.put('HeroStone', [(x - w, y0, top), (x + w, y0, top), (x + w, y1, top), (x - w, y1, top)], [(0, 0, -1)]*4, m.quads(1), np.zeros((4, 2)), GRANITE*.10)
    for s in (-1, 1): rail(x + s*GAUGE/2, y0, y1, f)
    for y in np.arange(min(y0, y1) + .3, max(y0, y1), .6): c = f(y); cl.beam((x - .8, y, c - .24), (x + .8, y, c - .24), .24, .16, WOOD, 'HeroPaint')
    return f


def lower():
    P, T, E, fixed, rims = net(); H = shell.Height(P, T); shell.roof(P, T, E, fixed, .165, rims)
    for s in (-1, 1):
        for (x, y, z), low in ((FOOT, DEEP), (BACK, 5.0)): cl.box(s*x - .42, s*x + .42, y - .55, y + .55, low, z + .06, GRANITE*1.35, 'HeroStone', .015); cl.box(s*x - .26, s*x + .26, y - .30, y + .30, z + .05, z + .12, STEEL*.6, 'HeroSteel', .01); m.tube([(s*(x + .1), -y + .50, z + .06), (s*(x + .1), -y + .62, z + .26)], .10, 10, 'HeroFrame', FRAME*.6)
    # the glass hall
    front, left, right = Side((-W, Y0), (W, Y0)), Side((-W, Y1), (-W, Y0)), Side((W, Y0), (W, Y1)); glazed(front, 6, ROWS, H, 1., doors=(1, 4))
    for s in (left, right): glazed(s, 12, ROWS, lambda x, y: min(H(x*.985, y), H(x*1.005, y)), .92)
    back = Side((W, Y1), (-W, Y1)); glazed(back, [0, 1.35, 3.58, 7.02, 9.25, 10.6], (1.5, 4.75, 8.10), H, .95, doors=(1, 3), skip=((2, 2, 4.75),), base=1.5); inside(0., -6., Y1 - .02, RAIL, 4.72)
    for a, b in ((.03, 3.56), (7.04, 10.57)): stone(back, a, b, DEEP, 1.48, .06, .5, cap=0)
    # floor, landing and steps
    x0, x1, yl = -9.2, 9.2, -16.2; box(x0, x1, yl, -11.2, DEEP, -.045, GRANITE*.75); Q = cl.grid(cl.lines(x0, x1, 1.2), cl.lines(yl, -11.2, .8), lambda a, b: (a, b, 0.)); cl.plates(Q, np.clip(GRANITE*1.1*dice.normal(1, .05, (len(Q), 1)), 0, 1), 'HeroStone', gap=.006, bevel=.003, thick=.045)
    s = Side((-6.2, yl), (7.4, yl)); steps(s, 0., s.L, .02, 0., STEPS[0] + 0, STEPS[1], STEPS[2], GRANITE*1.05, -1.65 + DEEP)
    for a, b, k in (((-6.42, yl + .9), (-7.0, yl - 4.0), 1), ((7.62, yl + .9), (8.2, yl - 4.0), -1)): w = Side(a, b); stone(w, 0., w.L, -1.65 + DEEP, .62, .2, .4, True, GRANITE*1.5, 1.3, .60, slope=-1.05, cap=.07)
    for q in (-8.4, 8.6): m.tube([(q, -yl + -1.2, 0.), (q, -yl - 1.2, .75)], .085, 14, 'HeroSteel', SILVER*.7)
    # the walls of yellow stone: beside the back wall, along both sides, and along the track behind
    for a, b in (((-13.2, Y1), (-5.36, Y1)), ((5.36, Y1), (13.2, Y1))): stone(Side(a, b), 0., 7.84, DEEP, 5.72, .0, .55)
    for s_ in (-1, 1):
        a, b = (s_*9.7, -13.5), (s_*9.7, Y1); w = Side(a, b) if s_ < 0 else Side(b, a); lo, hi = 2.3, 5.72; stone(w, 0., w.L - .02, DEEP, lo if s_ < 0 else hi, 0., .5, True, slope=hi if s_ < 0 else lo)
        a, b = (s_*4.75, Y1 + .56), (s_*4.75, 15.); w = Side(a, b) if s_ < 0 else Side(b, a); stone(w, 0., w.L, -1., 5.72 if s_ < 0 else 6.9, 0., .5, slope=6.9 if s_ < 0 else 5.72)
        n = 18; run = (15. - Y1 - .02)/n
        for i in range(n): y = Y1 + .02 + run*i; s = run*i; zt = 1.48 + .066*s + .0002965*s*s; box(min(s_*1.66, s_*4.73), max(s_*1.66, s_*4.73), y, y + run - .003, -1.2, zt, GRANITE*dice.uniform(.88, 1.08)*np.array([1.05, 1., .9]))


def hull():
    b = m.hull_box; b(-W - .1, W + .1, Y0 - .1, Y1, DEEP, 8.); b(-9.2, 9.2, -16.2, Y0, DEEP, 0.); m.hull_ramp(-6.2, 7.4, -16.2 - 3.42, -16.2, -1.65 + DEEP, -1.6, 0., 'y'); b(-13.2, -4.75, Y1, Y1 + .56, DEEP, 5.8); b(4.75, 13.2, Y1, Y1 + .56, DEEP, 5.8)
    for s in (-1, 1): b(min(s*9.7, s*10.2), max(s*9.7, s*10.2), -13.5, Y1, DEEP, 4.); b(min(s*4.75, s*5.25), max(s*4.75, s*5.25), Y1, 15., -1., 6.3); b(s*7.49 - .45, s*7.49 + .45, -11.5, -10.3, DEEP, 2.2)
    b(-7.3, -6.3, -20.2, -15.3, -1.65 + DEEP, -.2); b(7.5, 8.5, -20.2, -15.3, -1.65 + DEEP, -.2)
    F = [tuple(p) for p in net()[4][0][::15]]                                    # the front arch over the steps, too high for cars: thin boxes from point to point
    for p, q in zip(F[:-1], F[1:]): x0, x1 = sorted((p[0], q[0])); y0, y1 = sorted((p[1], q[1])); b(x0 - .26, x1 + .26, y0 - .26, y1 + .26, min(p[2], q[2]) - .26, max(p[2], q[2]) + .26)
    B = [tuple(p) for p in net()[4][1][::14]]
    for p, q in zip(B[:-1], B[1:]): x0, x1 = sorted((p[0], q[0])); y0, y1 = sorted((p[1], q[1])); b(x0 - .26, x1 + .26, y0 - .26, y1 + .26, min(p[2], q[2]) - .26, max(p[2], q[2]) + .26)
