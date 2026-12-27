"""The outside of both cars: side walls, roof, the nose with its mask, lamps and cab windows, the ends with their bellows."""
import numpy as np
from math import cos, sin, pi, tau, hypot
import shapes
import signs
from skin import Skin, rect, ring, offset, strip, curve, flat, drawn
from sizes import *

IN = .10          # from the outer skin to the wall inside


def digits(text, x, z, h, turn=1.):
    """Plain figures as bands: outlines in the plane of the wall."""
    w, t = h*.52, h*.13
    def loop(cy, rx, ry, n=20): a = np.linspace(0, tau, n + 1); return np.stack([rx*np.cos(a), cy + ry*np.sin(a)], 1)
    q = {'0': [loop(h/2, w/2 - t/2, h/2 - t/2)], '8': [loop(h*.27, w/2 - t/2, h*.27 - t/2), loop(h*.755, w/2 - t*.7, h*.245 - t/2)], '1': [[(-w*.28, h*.76), (w*.06, h - t*.3), (w*.06, 0)]], '4': [[(w*.16, 0), (w*.16, h - t*.2), (-w*.46, h*.28), (w*.48, h*.28)]], '2': [[(-w*.40, h*.74), (-w*.30, h*.90), (0, h - t/2), (w*.32, h*.88), (w*.36, h*.68), (w*.18, h*.42), (-w*.40, t/2), (w*.46, t/2)]]}; out = []
    for i, c in enumerate(text):
        for line in q[c]: out.append(np.asarray(strip(line, t)) + [x + turn*(i - (len(text) - 1)/2)*h*.66, z])
    return out


def wheelchair(x, z, h, turn=1.):
    """The sign for a wheelchair, as bands in a frame."""
    k = h/2; f = [strip(np.array([(-k, -k), (k, -k), (k, k), (-k, k), (-k, -k)])*.96, h*.03)]; a = np.linspace(2.2, 5.9, 14)
    f += [strip(np.stack([-.06*h + .23*h*np.cos(a), -.13*h + .23*h*np.sin(a)], 1), .055*h), strip(np.array([(-.10, .20), (-.07, -.08), (.12, -.08), (.22, -.29), (.31, -.26)])*h, .06*h), strip(np.array([(-.08, .09), (.10, .09)])*h, .05*h), ring(-.11*h, .31*h, .055*h, 10)]
    return [np.asarray(q)*[turn, 1] + [x, z] for q in f]


def window(s, x, w=WIN[0], lo=WIN[1], hi=WIN[2], bar=True, r=.075):
    """A window in a rubber frame: the pane lies a little back, a bar parts the flap above."""
    s.put(rect(x - w, lo, x + w, hi, r), 'Dark', RUBBER, .005); s.put(rect(x - w + .032, lo + .032, x + w - .032, hi - .032, r - .02), 'Glass', 'ffffff', -.006, tube=-IN)
    if bar: z = hi - .30; s.put(rect(x - w + .032, z - .022, x + w - .032, z + .022), 'Dark', RUBBER, .002); 
    return s


def side(p, sign, x0, x1, head):
    """One side wall. sign +1: left."""
    f = drawn(PROFILE, sign); A = lambda x: -sign*x; X = lambda a, b: tuple(sorted((A(a), A(b)))); a0, a1 = X(x0, x1); s = Skin(rect(a0, LOW, a1, GUTTER[1]), f, 'Paint', LILAC, back=-.05); s.lines(b=KINKS)
    line = lambda P: [(A(x), z) for x, z in P]
    if head:
        low = curve([(8.49, 1.97), (8.62, 1.945), (8.76, 1.86), (8.90, 1.73), (9.03, 1.645), (SEAM, 1.60)], 5); up = curve([(8.49, 2.07), (8.8, 2.075), (9.0, 2.07), (SEAM, 2.045)], 4); dn = curve([(8.49, 1.97), (8.8, 1.975), (9.0, 1.97), (SEAM, 1.945)], 4)
        s.put(line([(x0, LOW), (x1, LOW)] + low[::-1].tolist() + [(x0, 1.97)]), 'Paint', DEEP); s.put(line([(x0, 1.97)] + dn.tolist() + up[::-1].tolist() + [(x0, 2.07)]), 'Paint', PALE, .0004)
    else: s.put(rect(a0, LOW, a1, 1.97), 'Paint', DEEP); s.put(rect(a0, 1.97, a1, 2.07), 'Paint', PALE, .0004)
    s.put(rect(a0, GUTTER[0], a1, GUTTER[1]), 'Paint', PALE, .012)
    for x in WINDOWS: window(s, A(x))
    for x in DOORS:
        c = A(x); s.put(rect(c - LEAF, LEAF_LOW, c + LEAF, LEAF_TOP, .02, 2), 'Dark', BLACK, -.052); s.put(rect(c - CLEAR - .003, FLOOR - .002, c + CLEAR + .003, CLEAR_TOP + .002, (.0, .05, .05, 0), 4), None, tube=-IN - .012, tube_mat='Plastic', tube_tint='d9d7d2')
        s.put(rect(c - .75, 1.005, c + .75, 1.075), 'Dark', '121213', .045)
        for i in range(8): s.put(ring(c - .66 + i*.1886, 1.04, .014, 8), 'Steel', '9a9a98', .049)
    for x, i in zip([-HALF + .62, HALF - .62] if not head else [-HALF + .62], (0, 1)):
        for q in digits(NUMBER['HeadCar' if head else 'MiddleCar'], A(x), 2.40, .155): s.put(q, 'Paint', '5d3a7c', .0008)
    for x in (-1.45, 3.35): s.put(ring(A(x), 1.66, .045, 14), 'Dark', '26262a', .003); s.put(ring(A(x), 1.66, .028, 12), 'Steel', '98989a', .001)
    for x in (-8.7, -5.15, -.6, 3.1, 5.2): s.put(rect(A(x) - .05, 1.0, A(x) + .05, 1.018), 'Paint', 'd4d6e6', .0008); s.put(rect(A(x) + .07, 1.0, A(x) + .10, 1.03), 'Paint', 'd4d6e6', .0008)
    if head:
        for q in wheelchair(A(8.14), 2.56, .30): s.put(q, 'Paint', '43307c', .0008)
        x0_, x1_ = X(8.49, 9.11); ys = (1.17, 3.165)
        s.put(rect(x0_, *[ys[0], x1_, ys[1]], .03, 3), 'Dark', BLACK, -.022)                         # the gap round the cab's door
        g = .008; i0, i1 = x0_ + g, x1_ - g; D = -.012
        door = rect(i0, ys[0] + g, i1, ys[1] - g, .025, 3); s.put(door, 'Paint', LILAC, D)
        l2 = [(8.49 + g, 1.97)] + [q for q in low.tolist() if 8.49 + g < q[0] < 9.11 - g] + [(9.11 - g, float(np.interp(9.11 - g, low[:, 0], low[:, 1])))]
        lo_ = line([(8.49 + g, ys[0] + .035), (9.11 - g, ys[0] + .035)] + l2[::-1]); s.put(lo_, 'Paint', DEEP, D)
        band = line([(8.49 + g, 1.97), (8.8, 1.975), (9.0, 1.97), (9.11 - g, 1.957), (9.11 - g, 2.055), (9.0, 2.07), (8.8, 2.075), (8.49 + g, 2.07)]); s.put(band, 'Paint', PALE, D + .0004)
        s.put(rect(i0, ys[0] + g, i1, ys[0] + .035), 'Steel', 'c8c8c4', D + .004)
        a, b = X(8.565, 9.045); s.put(rect(a, 2.10, b, 3.10, .06), 'Dark', RUBBER, D + .003); s.put(rect(a + .02, 2.12, b - .02, 3.08, .045), 'Glass', 'ffffff', D - .004, tube=-.047)
        a, b = X(8.90, 9.07); s.put(rect(a, 1.76, b, 1.95, .015, 2), 'Dark', '2c2352', D - .02); a, b = X(8.92, 9.05); s.put(rect(a, 1.85, b, 1.873, .008, 2), 'Steel', 'c4c4c2', D + .01)
    s.lay(p)
    if head:                                   # hand rails beside the cab's door
        for x, z0, z1 in ((9.135, 1.47, 2.21), (8.53, 1.50, 2.19)):
            y = float(width(1.8)); q = [(x, sign*(y - .01), z0), (x, sign*(y + .055), z0 + .012), (x, sign*(y + .065), z0 + .05), (x, sign*(y + .065), z1 - .05), (x, sign*(y + .055), z1 - .012), (x, sign*(y - .01), z1)]; p.rod('Steel', q, .0145, 10, 'c9c9c6')


def roof(p, x0, x1):
    P = ROOF + [(-y, z) for y, z in ROOF[-2::-1]]; f = drawn(P, 1., True); L = f.B[-1]; s = Skin(rect(-x1, 0, -x0, L), f, 'Paint', TOP); s.lines(b=f.B[1:-1])
    for x in np.arange(-7.6, 8.2, 3.2): s.put(rect(-x - .012, .12, -x + .012, L - .12), 'Paint', '4a3ca0', .006)
    s.lay(p)
    for sign in (1, -1):                       # the ledge where wall and roof meet
        p.prism('Paint', [(sign*1.296, 3.306), (sign*1.312, 3.309), (sign*1.312, 3.318), (sign*1.288, 3.336)][::sign], x0, x1, 'x', PALE)


def cooler(p, x0, x1):
    """An air conditioner in the roof: a low light-grey hood with rows of slots."""
    y, z0, z1 = .69, 3.60, 3.752; O = [(-y, z0), (y, z0), (y, z1 - .07), (y - .09, z1), (-y + .09, z1), (-y, z1 - .07)]
    p.prism('Paint', O, x0, x1, 'x', 'b9bec2', caps=(False, False)); 
    for x, d in ((x0, -1), (x1, 1)):
        o = flat((x, 0, 0), (0, d, 0), (0, 0, 1)); Skin([(d*a, b) for a, b in O][::d], o, 'Paint', 'aeb3b8').lay(p)
    n = int((x1 - x0)/.052)
    for sign in (1, -1):
        for i in range(n):
            x = x0 + .06 + i*.052
            if (i//9) % 4 == 3: continue
            for k in range(3):
                y_ = y - .012 - k*.026; z_ = z1 - .061 + k*.0205; p.box('Dark', (x, min(sign*y_, sign*(y_ - .013)), z_ - .008), (x + .034, max(sign*y_, sign*(y_ - .013)), z_ + .0075), '1b1d1f', skip='z')
    m = (x0 + x1)/2
    for c in (m - .95, m + .95):               # two fans under a grille
        with p.at(at=(c, 0, z1)):
            p.lathe('Dark', [(.40, 0), (.40, .018), (.36, .022), (.35, .004), (0, .004)], 28, '3a3e42')
            for r in (.10, .18, .26, .33): p.lathe('Steel', [(r - .005, .010), (r + .005, .010), (r + .005, .019), (r - .005, .019), (r - .005, .010)], 24, 'a5a8aa')
            for i in range(6): a = i/6*tau; p.rod('Steel', [(.02*cos(a), .02*sin(a), .014), (.36*cos(a), .36*sin(a), .014)], .006, 4, 'a5a8aa')


# ---- the nose
PLAN = np.array([(0, 1.), (.30, .997), (.55, .985), (.74, .955), (.872, .922), (.944, .866), (.974, .775), (.986, .60), (.994, .36), (.9985, .18), (1., 0)])
FRONT = [(.58, 1.13), (.72, 1.23), (.9, 1.32), (1.2, 1.375), (1.45, 1.38), (1.75, 1.36), (2.1, 1.31), (2.5, 1.235), (2.9, 1.14), (3.15, 1.06), (3.3, .995), (3.42, .92), (3.52, .82), (3.59, .70), (3.64, .56), (3.67, .41), (3.68, .27)]


def smooth(X, Y, x):
    """A curve through points without swinging over (after Fritsch and Carlson)."""
    X, Y, x = np.asarray(X, float), np.asarray(Y, float), np.asarray(x, float); h = np.diff(X); d = np.diff(Y)/h; m = np.zeros(len(X)); w1, w2 = 2*h[1:] + h[:-1], h[1:] + 2*h[:-1]; ok = d[:-1]*d[1:] > 0; m[1:-1][ok] = (w1 + w2)[ok]/(w1[ok]/d[:-1][ok] + w2[ok]/d[1:][ok]); m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(h) - 1); t = (x - X[i])/h[i]; return (1 + 2*t)*(1 - t)**2*Y[i] + t*(1 - t)**2*h[i]*m[i] + t*t*(3 - 2*t)*Y[i + 1] + t*t*(t - 1)*h[i]*m[i + 1]


class Nose:
    """The bent skin of the nose. a runs round it (0 in the middle, + to the left), b up it: height, and from the gutter on the way over the roof."""
    def __init__(s):
        q = PLAN*[1.38, SIDE]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s.A = float(L[-1]); s.t = 1 - L/L[-1]; full = np.array(PROFILE + ROOF[1:]); s.full = full; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(ROOF), axis=0), axis=1))]; s.B = np.r_[full[:len(PROFILE), 1], PROFILE[-1][1] + run[1:]]; s.top = float(s.B[-1])
        T = np.linspace(0, 1, 400); s.T = T; s.fx = smooth(s.t[::-1], PLAN[::-1, 0], T); s.fy = smooth(s.t[::-1], PLAN[::-1, 1], T); s.FZ = np.array(FRONT)

    def row(s, b): z = smooth(s.B, s.full[:, 1], b); return np.maximum(smooth(s.B, s.full[:, 0], b), 0), z, smooth(s.FZ[:, 0], s.FZ[:, 1], np.clip(z, .58, 3.68))
    def raw(s, a, b): t = np.clip(np.abs(a)/s.A, 0, 1); w, z, D = s.row(b); return np.stack([SEAM + D*np.interp(t, s.T, s.fx), np.sign(a)*w*np.interp(t, s.T, s.fy), z], 1)
    def __call__(s, a, b, d):
        a, b = np.asarray(a, float), np.asarray(b, float); P = s.raw(a, b); d = np.asarray(d, float)
        if np.any(d): e = 2e-3; u = s.raw(a + e, b) - s.raw(a - e, b); v = s.raw(a, np.minimum(b + e, s.top)) - s.raw(a, np.maximum(b - e, .58)); n = np.cross(u, v); P = P + n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]*d[:, None]
        return P
    def high(s, z): return float(np.interp(z, s.full[:, 1], s.B))
    def at_y(s, y, z): b = s.high(z); w = float(s.row(np.array([b]))[0][0]); r = min(abs(y)/max(w, 1e-6), 1.); return (np.sign(y)*float(np.interp(r, s.fy[:: 1] if s.fy[0] < s.fy[-1] else s.fy[::-1], s.T if s.fy[0] < s.fy[-1] else s.T[::-1]))*s.A, b)
    def at_x(s, x, z, sign): b = s.high(z); D = float(s.row(np.array([b]))[2][0]); r = np.clip((x - SEAM)/D, 0, 1); return (sign*float(np.interp(r, s.fx[::-1], s.T[::-1]))*s.A, b)


def fine(P, k=.05):
    """More corners on long edges, so that they follow a bend."""
    out = []
    for a, b in zip(P, np.roll(np.asarray(P, float), -1, 0)): a = np.asarray(a, float); m = max(1, int(np.ceil(np.linalg.norm(b - a)/k))); out += [a + (b - a)*i/m for i in range(m)]
    return np.array(out)


LAMP_IN = ([1.42, 1.5, 1.8, 2.0, 2.3, 2.55, 3.0, 3.42], [1.0, 1.03, 1.085, 1.10, 1.10, 1.085, 1.03, .955])
LAMP_OUT = ([1.42, 1.5, 1.8, 2.0, 2.3, 2.55, 3.0, 3.42], [1.007, 1.06, 1.165, 1.195, 1.20, 1.18, 1.108, 1.022])
lamp = lambda z, k: float(smooth(*(LAMP_IN, LAMP_OUT)[k], z))


down = lambda z: z - float(np.interp(z, [1.4, 3.35], [.10, .05]))        # heights on the front were first read off a photo from below


def nose(p):
    n = Nose(); Y = lambda P, k=.05: np.array([n.at_y(y, down(z)) for y, z in fine(P, k)]); S = lambda P, sign, k=.05: np.array([n.at_x(x, z, sign) for x, z in fine(P, k)])[::1 if sign > 0 else -1]
    # lower edge: skirts at the sides, a wide opening for the coupler
    edge = [(.0, .905), (.55, .905), (.70, .90), (.79, .865), (.85, .79), (.895, .70), (.95, .635), (1.03, .615)]; e = [n.at_y(y, z) for y, z in curve(edge, 4)]; right = [(-a, b) for a, b in e[:0:-1]]; bottom = [(-n.A, .62)] + [(a, .62) for a in np.arange(-n.A + .06, right[0][0] - .03, .06)] + right + e + [(a, .62) for a in np.arange(e[-1][0] + .06, n.A - .03, .06)] + [(n.A, .62)]
    top = n.top - .004; s = Skin(np.array(bottom + [(n.A, top), (-n.A, top)]), n, 'Paint', DEEP, back=-.03)
    s.lines(a=np.arange(-n.A + .055, n.A - .02, .055), b=np.r_[np.arange(.68, 3.30, .06), np.linspace(3.32, top - .02, 26)])
    # side: the lilac field round the window, the pale line that comes down from the gutter, the two waves that run to the front
    def wave(side, front): q = curve([n.at_x(x, z, 1) for x, z in side] + [n.at_y(y, z) for y, z in front], 6); q[-1] = q[-1]*[0, 1]; return q
    w0 = wave([(SEAM, 2.045), (9.40, 2.00), (9.65, 1.89), (9.90, 1.71), (10.12, 1.50)], [(1.165, 1.325), (1.02, 1.205), (.86, 1.150), (.6, 1.133), (0, 1.13)]); w1 = wave([(SEAM, 1.945), (9.40, 1.90), (9.65, 1.78), (9.90, 1.58), (10.12, 1.36)], [(1.165, 1.19), (1.02, 1.075), (.86, 1.025), (.6, 1.010), (0, 1.007)]); w2 = wave([(SEAM, 1.60), (9.35, 1.53), (9.60, 1.41), (9.85, 1.24), (10.10, 1.075)], [(1.165, .985), (1.02, .935), (.86, .912), (.6, .907), (0, .907)])
    whole = lambda q: np.concatenate([q, (q[:-1]*[-1, 1])[::-1]]); s.put(np.concatenate([whole(w0), whole(w2)[::-1]])[::-1], 'Paint', LILAC); s.put(np.concatenate([whole(w0), whole(w1)[::-1]])[::-1], 'Paint', PALE)
    for g in (1, -1):
        back = [(SEAM, 3.235), (9.62, 3.235), (9.735, 3.20), (9.80, 3.12)]; fall = [(9.80, 3.12), (9.90, 2.85), (10.03, 2.35), (10.10, 2.10), (10.165, 1.88), (10.24, 1.66), (10.33, 1.42)]; inner = np.concatenate([curve(back, 5), curve(fall, 6)[1:]]); q = np.array([n.at_x(x, z, 1) for x, z in inner]); k = w0[w0[:, 0] > q[-1, 0]]; q = np.concatenate([q, k[::-1]]); q = q if g > 0 else (q*[-1, 1])[::-1]; s.put(q, 'Paint', LILAC)
        line = np.concatenate([[(SEAM, 3.275)], curve([(9.62, 3.275), (9.77, 3.235), (9.845, 3.13)], 5), curve([(9.845, 3.13), (9.945, 2.85), (10.075, 2.35), (10.145, 2.10), (10.21, 1.86), (10.28, 1.63), (10.36, 1.42), (10.42, 1.29)], 6)[1:]]); q = strip(np.array([n.at_x(x, z, 1) for x, z in line]), .078); q[:, 0] = np.minimum(q[:, 0], n.A); q = q if g > 0 else (q*[-1, 1])[::-1]; s.put(q, 'Paint', PALE)
    # the black mask; its edge is the outer edge of the lamps
    zs = np.linspace(1.44, 3.42, 34); e = [(lamp(z, 1) + .006, z) for z in zs]; low = curve([(.0, 1.325), (.55, 1.325), (.74, 1.335), (.86, 1.365), (.935, 1.405), e[0]], 5)[:-1]
    half = low.tolist() + e + [(1.027, 3.45), (1.022, 3.50), (.99, 3.58)]; m = [n.at_y(0, down(half[0][1]))]
    for a, b in zip(half[:-1], half[1:]): k = max(1, int(np.ceil(np.hypot(b[0] - a[0], b[1] - a[1])/.05))); m += [n.at_y(a[0] + (b[0] - a[0])*i/k, down(a[1] + (b[1] - a[1])*i/k)) for i in range(1, k + 1)]
    m = [q for q in m if n.raw(np.array([q[0]]), np.array([q[1]]))[0, 0] > 9.84]; m += [n.at_x(9.84, z, 1) for z in np.linspace(3.545, 3.602, 6) if n.high(z) > m[-1][1]]; M = np.array(m + [(-a, b) for a, b in m[::-1] if a > 1e-6]); s.put(M, 'Paint', BLACK, .003)
    for g in (1, -1):                          # white trim from the lamps up over the edge of the roof
        a = [(lamp(3.42, 0) - .002, 3.425), (.945, 3.47), (.92, 3.54), (.875, 3.60)]; b = [(lamp(3.42, 1) + .006, 3.425), (1.025, 3.47), (1.008, 3.54), (.97, 3.60)]; q = np.concatenate([curve(b, 4), curve(a, 4)[::-1]])*[g, 1]; s.put(Y(q, .03)[::g], 'Paint', 'd9dbe4', .006)
        def piece(z0, z1, slant, grow=0.):
            """One field of the lamp band between two slanting cuts."""
            L = np.linspace(0, 1, 7); i = [(lamp(z0 + (z1 - z0)*t, 0) + .008, z0 + (z1 - z0)*t) for t in L]; o = [(lamp(min(z0 + (z1 - z0)*t + slant, 3.41), 1) - .006, min(z0 + (z1 - z0)*t + slant, 3.41)) for t in L]; return np.array(i[::-1] + o)*[g, 1] if g > 0 else (np.array(i[::-1] + o)*[g, 1])[::-1]
        s.put(Y(piece(1.46, 1.905, .055), .05), 'Screen', 'ffffff', -.004, uv=(.02, .02, .12, .30))
        for k in range(3):
            z = 1.935 + k*.185; s.put(Y(piece(z, z + .165, .055), .05), 'Paint', 'd6d8da', -.004)
            for i in (0, 1):
                for j in (0, 1): y = lamp(z + .08, 0) + .030 + i*.046 + .002; c = n.at_y(g*y, down(z + .075 + j*.062 + i*.024)); s.put(ring(*c, .0175, 12), 'Screen', 'ffffff', .002, uv=(.14, .02, .24, .12))
        s.put(Y(piece(2.49, 3.35, .055), .05), 'Screen', 'ffffff', -.004, uv=(.02, .02, .12, .30))
    # joints between the way out (left for somebody in front), the windscreen, the two flaps under it
    J = lambda P, w=.011: s.put(Y(strip(P, w), .06), 'Dark', '000000', -.008)
    J([(-.20, 1.335), (-.20, 3.40)]); J([(-1.0, 1.44), (-1.03, 1.85), (-1.03, 2.4), (-.99, 2.95), (-.92, 3.36), (-.20, 3.37)]); J([(-1.03, 2.14), (-.20, 2.14)]); J([(-.20, 2.14), (1.02, 2.14)]); J([(-.20, 1.845), (1.02, 1.845)]); J([(1.0, 1.41), (1.03, 1.85), (1.03, 2.4), (.975, 3.0), (.91, 3.40)], .008)
    J([(-.955, 1.33), (-.955, 1.16), (-.80, 1.16), (-.80, 1.045), (-.36, 1.045), (-.36, 1.16), (-.20, 1.16), (-.20, 1.33)], .009)
    pane = lambda P: s.put(Y(P, .05), 'Glass', 'ffffff', .001, tube=-.05)
    pane(np.array([(-.80, 2.27), (-.31, 2.27), (-.31, 3.10), (-.84, 3.10), (-.90, 2.42), (-.80, 2.42)])); pane(np.array([(-.10, 2.27), (.72, 2.27), (.735, 2.45), (.86, 2.45), (.81, 3.095), (-.06, 3.095)]))
    s.put(Y(np.array([(-.06, 3.175), (.785, 3.175), (.765, 3.325), (-.05, 3.325)])), 'Screen', 'ffffff', .001, uv=(.02, .74, .62, .86))
    s.put(Y(np.array([(-.05, 1.47), (.26, 1.47), (.26, 1.74), (-.05, 1.74)])), 'Screen', 'ffffff', .001, uv=(.02, .32, .26, .54)); s.put(Y(np.array([(.42, 1.48), (.70, 1.48), (.70, 1.65), (.42, 1.65)])), 'Screen', 'ffffff', .001, uv=(.28, .32, .48, .44))
    for y in (-.12, .28, .62, .92):            # screws of the flaps
        for z in (1.40, 1.79): 
            if not (y > .9 and z < 1.5): s.put(ring(*n.at_y(y, down(z)), .009, 8), 'Steel', '6a6a6c', .004)
    for q in emblem(0., 1.158, .17): s.put(Y(q, .04), 'Paint', '101014', .001)
    for g in (1, -1):                          # the cab's side window
        w = [(9.535, 2.17), (9.535, 3.06), (9.51, 3.12), (9.72, 3.12), (9.77, 3.06), (9.845, 2.80), (9.95, 2.35), (9.99, 2.10), (9.975, 2.03), (9.92, 2.03)]; w = curve([(9.55, 3.10), (9.62, 3.125), (9.70, 3.115), (9.765, 3.05), (9.84, 2.80), (9.90, 2.55), (9.96, 2.27), (9.985, 2.11), (9.965, 2.045), (9.90, 2.045), (9.75, 2.10), (9.60, 2.165), (9.54, 2.21), (9.52, 2.30), (9.52, 2.65), (9.52, 3.02), (9.55, 3.10)], 4)[:-1]
        W = S(w, g, .05); W = W if area_(W) > 0 else W[::-1]; s.put(W, 'Dark', RUBBER, .004); s.put(offset(W, -.022), 'Glass', 'ffffff', -.005, tube=-.05)
    s.lay(p); liner(p, n, Y, S); return n


def area_(P): x, y = np.asarray(P).T; return .5*np.sum(x*np.roll(y, -1) - np.roll(x, -1)*y)


def emblem(y, z, w):
    """Two wings and a point: a mark of our own where the works put theirs."""
    return [np.array([(-.5, .10), (-.12, .02), (-.05, .16), (0, .06), (.05, .16), (.12, .02), (.5, .10), (.14, -.10), (.05, -.05), (0, -.16), (-.05, -.05), (-.14, -.10)])[::-1]*w + [y, z]]


def liner(p, n, Y, S):
    """What one sees of the nose from inside the cab, with the same openings."""
    s = Skin(np.array([(-n.A, .65), (n.A, .65), (n.A, 3.3), (-n.A, 3.3)]), n, 'Plastic', 'c9cacb', .05, flip=True); s.lines(a=np.arange(-n.A + .09, n.A - .02, .09), b=np.arange(.85, 3.3, .1)); s.put(np.array([(-n.A, .65), (n.A, .65), (n.A, 1.16), (-n.A, 1.16)]), 'Dark', '2a2a2c', .05)
    low = [(y, z) for y, z in curve([(-.90, .748), (-.86, .88), (-.80, .97), (-.70, 1.03), (.70, 1.03), (.80, .97), (.86, .88), (.90, .748)], 4)]; s.put(Y(low[::-1], .06), None)
    for P in ([(-.80, 2.27), (-.31, 2.27), (-.31, 3.10), (-.84, 3.10), (-.90, 2.42), (-.80, 2.42)], [(-.10, 2.27), (.72, 2.27), (.735, 2.45), (.86, 2.45), (.81, 3.095), (-.06, 3.095)]): P = np.array(P); P = P if area_(P) > 0 else P[::-1]; s.put(offset(Y(P, .05), .028), 'Dark', '131314', .05); s.put(Y(P, .05), None)
    for g in (1, -1):
        w = curve([(9.55, 3.10), (9.62, 3.125), (9.70, 3.115), (9.765, 3.05), (9.84, 2.80), (9.90, 2.55), (9.96, 2.27), (9.985, 2.11), (9.965, 2.045), (9.90, 2.045), (9.75, 2.10), (9.60, 2.165), (9.54, 2.21), (9.52, 2.30), (9.52, 2.65), (9.52, 3.02), (9.55, 3.10)], 4)[:-1]; W = S(w, g, .05); W = W if area_(W) > 0 else W[::-1]; s.put(offset(W, .010), 'Dark', '131314', .05); s.put(offset(W, -.022), None)
    c = n.at_x(9.99, 2.80, 1); s.put(rect(c[0] - .048, c[1] - .096, c[0] + .048, c[1] + .096, .006, 2), 'Dark', '101011', .066); s.put(rect(c[0] - .044, c[1] - .092, c[0] + .044, c[1] + .092), 'Signs', d=.0665, uv=signs.AT['meter'])
    s.lay(p)


def mirror(p, n):
    """The camera in a drop-shaped pod before each cab door."""
    for g in (1, -1):
        y = float(width(2.80)); 
        with p.at(at=(9.30, g*(y + .10), 2.80)): p.blob('Paint', (.125, .075, .082), 20, 12, '6a48b2')
        p.rod('Paint', [(9.30, g*(y - .02), 2.80), (9.30, g*(y + .06), 2.80)], .035, 12, '6a48b2'); p.rod('Dark', [(9.19, g*(y + .10), 2.80), (9.178, g*(y + .10), 2.80)], .034, 14, '101012')


def wiper(p, n):
    P = lambda y, z, d=.03: tuple(n(*(np.array([q]) for q in n.at_y(y, down(z))), np.array([d]))[0])
    p.rod('Dark', [P(.42, 2.09, -.01), P(.42, 2.09, .05)], .022, 12, '101011'); p.rod('Dark', [P(.42, 2.09, .045), P(.58, 2.42, .05), P(.70, 2.70, .035)], .010, 6, '121213'); p.rod('Dark', [P(.46, 2.09, .045), P(.60, 2.36, .05), P(.735, 2.62, .035)], .007, 6, '121213')
    p.rod('Dark', [P(.535, 2.30, .016), P(.63, 2.55, .018), P(.70, 2.80, .018), P(.755, 3.06, .016)], .011, 6, '0b0b0c')


# ---- the ends
def barrel(n=14):
    """The way through to the next car: wide in the middle, narrower at floor and ceiling. Half its outline (y, z) from the floor up."""
    return np.array([(.50, FLOOR), (.53, 1.31), (.60, 1.55), (.675, 1.85), (.722, 2.15), (.735, 2.50), (.722, 2.80), (.69, 3.01), (.655, 3.10), (.60, 3.135)])


def end(p, g):
    """The end wall at x = g*HALF and half of the bellows."""
    B = barrel(); hole = np.concatenate([B, (B*[-1, 1])[::-1]]); full = np.array(PROFILE[1:] + ROOF[1:]); O = np.concatenate([full, (full[:-1]*[-1, 1])[::-1]]); f = flat((g*(HALF - .002), 0, 0), (0, g, 0), (0, 0, 1)); s = Skin(O[::1] if g > 0 else O*[1, 1], f, 'Dark', '43474a'); s.put(hole + [0, 0], None); s.lay(p)
    ring_ = shapes.rounded(2.34, 2.50, .22, 5, 0, 2.24); inner = np.concatenate([B, (B*[-1, 1])[::-1]]); m = 7; X = np.linspace(HALF, CUT, m*2 + 1); R = np.array(ring_)
    def tubes(O, deep, mat, tint, light, out):
        O = np.asarray(O, float); Q = []
        for i, x in enumerate(X): k = offset(O, deep if out is False and i % 2 else 0. if i % 2 or out is False else -deep); Q.append(np.column_stack([np.full(len(O) + 1, g*x), np.concatenate([k, k[:1]])]))
        for i in range(len(X) - 1):
            a, b = Q[i], Q[i + 1]
            for j in range(len(O)):
                P = [a[j], a[j + 1], b[j + 1], b[j]]; c = np.cross(P[1] - P[0], P[2] - P[0]); mid = np.mean(P, 0) - [np.mean(P, 0)[0], 0, 2.2]; c = c*np.sign(c@mid)*(1 if out else -1); c = c/np.linalg.norm(c); run = np.linalg.norm(P[1] - P[0]); p.oriented(mat, P, [c]*4, [(0, 0), (run, 0), (run, .05), (0, .05)], [(0, 1, 2), (0, 2, 3)], tint)
        if light:
            for i in range(1, len(X) - 1, 2): p.rod(light, np.column_stack([np.full(len(O), g*X[i]), offset(O, .004)]), .0085, 5, '8d9194', close=True)
    tubes(ring_, .085, 'Dark', '1c1d1f', 'Steel', True); tubes(np.concatenate([[(.50, FLOOR - .05)], B[1:], (B[1:]*[-1, 1])[::-1], [(-.50, FLOOR - .05)]]), .035, 'Plastic', '8c9195', None, False)


def shell(p, head):
    x0, x1 = -HALF, SEAM if head else HALF
    for g in (1, -1): side(p, g, x0, x1, head)
    roof(p, x0, x1); f = flat((0, 0, LOW + .02), (-1, 0, 0), (0, 1, 0)); Skin(rect(-x1, -1.30, -x0, 1.30), f, 'Dark', '2e3032', flip=True).lay(p)
    cooler(p, -9.25, -4.95); end(p, -1)
    if head: cooler(p, 3.4, 7.7); n = nose(p); mirror(p, n); wiper(p, n)
    else: cooler(p, 4.95, 9.25); end(p, 1)
