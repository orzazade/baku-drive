"""The gate house: a long stone front with ten eight-sided columns before a deep porch, the name in letters, the wheel with the star of eight points, a round roof of metal tiles; arched windows to the bowl."""
import numpy as np
import shape as sh, ring, mason, carve, finestone as fs, letters
import curtain as cw
from curtain import unit
from ring import tubes
from wall import LIME, look, trim, box, bars, balcony, voussoirs, reveal, console, IRON, SILVER, ZINC, FLOOR, plaque, leaves, star
import bowl
X, Y0, Y1 = sh.HALL; OPEN, LOWER, UPPER = 17.4, .5, 10.3; DEEP = 6.4; WALL = 1.05                 # the porch: half its width, floor, ceiling, depth; thickness of the front
STEP = 3.24; WARM = np.array([.64, .57, .445]); GOLDEN = np.array([.60, .60, .46])
ROWS = np.r_[-3., -2., -1., -.3, np.linspace(.12, 10.3, 26), np.linspace(10.3, 12.3, 6)[1:], 12.86]


def eight(r, u, v, a=np.pi/8): t = a + np.arange(8)*np.pi/4; return np.stack([u + r/np.cos(np.pi/8)*np.cos(t), v + r/np.cos(np.pi/8)*np.sin(t)], 1)


def column(x, y):
    """Eight-sided, of blocks of changing colour, a little slimmer at the top; a leaf capital under a stepped slab."""
    z = np.linspace(LOWER, 8.92, 22); S = [np.column_stack([eight(.63 - .085*((q - LOWER)/8.4)**1.6, x, y), np.full(8, q)]) for q in z]; n = len(z) - 1; T = np.repeat(look(n*4, None, None, mason.rng)[0].reshape(n, 4, 3), 2, 1); T = np.roll(T, 1, 1); ring.loft(np.array(S), 'HeroStone', T, caps=False)
    ring.loft(np.array([np.column_stack([eight(r, x, y), np.full(8, q)]) for r, q in ((.72, LOWER - .01), (.72, LOWER + .10), (.66, LOWER + .18), (.64, LOWER + .2))]), 'HeroStone', LIME)
    P = [(.52, 8.86), (.60, 8.87), (.625, 8.91), (.60, 8.95), (.56, 8.97), (.555, 9.10), (.56, 9.30), (.60, 9.52), (.70, 9.72), (.76, 9.80)]; ring.loft(np.array([np.column_stack([eight(r, x, y), np.full(8, q)]) for r, q in P]), 'HeroStone', WARM*1.04, caps=False)
    for k in range(8):                                        # a tongue-shaped leaf on each side, a small one at each corner
        a = k*np.pi/4; m, t = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        for (g, w, lift, zz) in ((0, .17, .045, 9.70), ):
            f = np.linspace(0, 1, 7); r = np.interp(8.99 + (zz - 8.99)*f, [p[1] for p in P[4:]], [p[0] for p in P[4:]]) + .012; h = w*np.sqrt(np.clip(1 - f**3, 0, 1)); L, M, R = [np.column_stack([np.outer(r + q, m)*1 + np.outer(s*h, t) + [x, y], 8.99 + (zz - 8.99)*f]) for q, s in ((-.04, -1), (np.r_[-.04, np.full(6, lift)], 0), (-.04, 1))]
            for A, B in ((L, M), (M, R)): bowl.strip(A, B, 'HeroStone', WARM*1.08, up=[*m, 0])
    for s, z0, z1 in ((.80, 9.78, 9.92), (.86, 9.92, 10.02), (.95, 10.02, 10.31)): box(x - s, x + s, [(-y - s, z0), (-y + s, z0), (-y + s, z1), (-y - s, z1)], WARM)


def sans(text, u0, u1, z, high, d):
    """The name in plain metal letters, each a flat body that stands out from the wall, set by their true widths."""
    t = high*.104; G = {}
    def round_(p):                                             # corners cut twice: a bow instead of a broken line
        p = np.asarray(p, float)
        for _ in range(2 if len(p) > 3 else 0): p = np.concatenate([p[:1], np.stack([p[:-1]*.75 + p[1:]*.25, p[:-1]*.25 + p[1:]*.75], 1).reshape(-1, 2), p[-1:]])
        return p
    for c in set(text) - {' '}: S = [round_(line) for line, _ in letters.GLYPH[c][1]]; x = np.concatenate(S)[:, 0]; G[c] = S, x.min(), x.max(), (x.min() + x.max())/2
    n = len(text.replace(' ', '')); wide = sum(G[c][2] - G[c][1] for c in text if c != ' '); gap, word = .105, .30; free = (u1 - u0) - n*2*t; k = free/(wide + gap*(len(text) - 1) + word*text.count(' ')); u = u0
    for c in text:
        if c == ' ': u += (word + gap)*k; continue
        S, lo, hi, m = G[c]; f = lambda p: np.column_stack([u + t + (p[:, 0] - lo)*k, z + t + p[:, 1]*(high - 2*t)])
        dots = [np.array([[m, 1.14], [m, 1.30]])] if letters.DOTS.get(c) and c == 'İ' else [np.array([[x, 1.14], [x, 1.30]]) for x in letters.DOTS.get(c, [])]
        for i, line in enumerate(S + dots): carve.edge(f(line), [(-t, -.005), (-t, .085 + .0015*i), (t, .085 + .0015*i), (t, -.005)], d, 'HeroSteel', GOLDEN, shut=False, ends=True)
        u += (hi - lo + gap)*k + 2*t


def scrolls(u0, u1, z0, z1, d, tone):
    """Arabesque for one tall panel: spirals to both sides of a stem, a star with eight points above."""
    c, h, w = (u0 + u1)/2, z1 - z0, (u1 - u0)/2; L = []; r = w*.46
    def curl(x, z, r, a0, turn, hand): t = np.linspace(0, 1, 17); a = a0 + hand*turn*2*np.pi*t; q = r*(1 - .80*t); return np.stack([x + q*np.cos(a), z + q*np.sin(a)], 1)
    n = max(3, int(round((h - 1.7)/(2.15*r)))); g = (h - 1.7)/n
    for i in range(n):
        for s in (-1, 1):
            zc = z0 + g*(i + .5); L += [curl(c + s*w*.52, zc, r, np.pi/2 - s*np.pi/2 - s*.5, 1.35, s*(1 if i % 2 else -1)), curl(c + s*w*.86, zc + g*.48, r*.33, 0, 1., -s), np.array([[c, zc - g*.5], [c + s*w*.10, zc - g*.2], [c + s*w*.05, zc + g*.1], [c + s*w*.22, zc + g*.42]])]
            for q in range(3): a = q*2.1 + i; b = np.array([c + s*w*.52, zc]); m = np.array([np.cos(a), np.sin(a)]); L.append(np.array([b + m*r*.35, b + m*r*.62 + [m[1]*.05, -m[0]*.05], b + m*r*.80]))
    zs = z1 - .95 - .25
    for q in (.42, .24): t = np.linspace(0, 2*np.pi, 17); rr = np.where(np.arange(17) % 2 == 0, q, q*.70)*w/.42*.42/.42*.9; L.append(np.stack([c + rr*np.cos(t), zs + rr*np.sin(t)], 1))
    for s in (-1, 1):
        for zz in (zs + w*.75, zs - w*.75): L += [curl(c + s*w*.62, zz, r*.62, np.pi/2, 1.3, s), np.array([[c, zz], [c + s*w*.2, zz + .1], [c + s*w*.42, zz + .02]])]
    for k, q in enumerate(L): q = np.column_stack([np.clip(q[:, 0], u0 + .05, u1 - .05), np.clip(q[:, 1], z0 + .05, z1 - .05)]); carve.edge(carve.join(q), [(-.034, .0), (-.014, .030), (.014, .030), (.034, .0)], d + .0017*(k % 7), 'HeroStone', tone, shut=False)          # where two cross, one lies on top


def cornice(sides='frbl'):
    """The crown on all four sides: small brackets, a row of niches, an egg moulding, the slab."""
    F = {'f': (0, Y0, 0, X), 'r': (X, (Y0 + Y1)/2, 1, (Y1 - Y0)/2), 'b': (0, Y1, 2, X), 'l': (-X, (Y0 + Y1)/2, 3, (Y1 - Y0)/2)}
    for k in sides:
        x, y, turn, h = F[k]
        with mason.at(x, y, turn):
            for prof, m in (([(-.05, 12.28), (.05, 12.28), (.07, 12.34), (.0, 12.36), (-.05, 12.36)], .07), ([(-.05, 12.74), (.17, 12.74), (.21, 12.79), (.21, 12.84), (-.05, 12.84)], .21), ([(-.05, 13.24), (.20, 13.24), (.27, 13.30), (.32, 13.38), (.32, 13.43), (.42, 13.46), (.45, 13.52), (.45, 13.66), (.36, 13.70), (-.3, 13.80)], .45)):
                P = np.array(prof); S = []
                for e in np.linspace(-1, 1, 25): S.append([[e*(h + d) if abs(e) == 1 else e*h, d, z] for d, z in P])
                S = np.array(S); o, u, dd = mason.here[-1]; W = o + S@np.array([u, dd, [0, 0, 1.]]); ring.loft(W, 'HeroStone', np.repeat(trim(24)[:, None], len(P), 1), caps=False)
            n = int(round(2*h/.42)); p = 2*h/n; c = -h + (np.arange(n) + .5)*p
            for q in c:
                t = trim()[0]; box(q - p*.33, q + p*.33, [(-.01, 12.38), (.05, 12.38), (.10, 12.50), (.15, 12.62), (.15, 12.75), (-.01, 12.75)], t)
            # the niches stand in a band of their own
            for a in range(0, n, 10):
                b = min(n, a + 10); H = [carve.gothic(q, p*.60, 12.88, 13.07, .10, 4) for q in c[a:b]]; u0, u1 = -h + a*p, -h + b*p; u0 -= .19*(a == 0); u1 += .19*(b == n); carve.plate([[u0, 12.84], [u1, 12.84], [u1, 13.25], [u0, 13.25]], H, .08, .19, bevel=.0, tone=trim()[0], rim=False); carve.plate([[u0, 12.84], [u1, 12.84], [u1, 13.25], [u0, 13.25]], [], .02, .08, bevel=0, tone=LIME*.62, rim=False, side=False)
            e = 2*int(round(h/.13)); q = -h + (np.arange(e) + .5)*2*h/e; carve.balls(np.column_stack([q, 0*q + .275, 0*q + 13.335]), .048, n=5, tone=LIME*1.08)


def front():
    with mason.at(0, Y0, 0):
        for i, (a, b) in enumerate(((-X, -OPEN), (OPEN, X))): fs.wall(a, b, -3., UPPER, zs=ROWS, length=(.42, .85), look=look, seed=5 + i, deep=-.3)
        fs.wall(-X, X, UPPER, 12.86, zs=ROWS[ROWS >= 10.2], length=(.45, .9), look=look, seed=8)
        for s in (-1, 1): carve.plate([[s*OPEN, -.2], [s*OPEN, UPPER], [s*OPEN + 1e-3*s, UPPER], [s*OPEN + 1e-3*s, -.2]][::s], [], -.1, -.05, bevel=0, tone=LIME) if False else None
        # string with a leaf moulding, a pipe with cables below it
        for prof in ([(-.02, 10.52), (.05, 10.52), (.05, 10.57), (.11, 10.60), (.13, 10.66), (.13, 10.72), (-.02, 10.76)],): carve.edge([[-X, 0], [X, 0]], [(z, d) for d, z in prof][::-1], 0., tone=trim()[0], shut=False) if False else [box(-X + i*X/20, -X + (i + 1)*X/20, prof, trim()[0]) for i in range(40)]
        n = 300; q = np.linspace(-X + .08, X - .08, n); carve.balls(np.column_stack([q, 0*q + .115, 0*q + 10.605]), .045, n=5, tone=LIME*1.08); bars([[-OPEN, .06, 10.40]], [[OPEN, .06, 10.40]], .018, np.array([.10, .09, .08]))
        sans('TOFİQ BƏHRAMOV ADINA RESPUBLİKA STADİONU', -OPEN, OPEN, 11.17, .95, 0.)
        for s in (-1, 1): box(s*21.6 - .32, s*21.6 + .32, [(.0, 1.6), (.035, 1.6), (.035, 2.7), (.0, 2.7)], np.array([.035, .045, .16]), 'HeroSteel')
    # inside of the front wall, the porch
    q = lambda P, tone, up, mat='HeroStone', size=2.2: bowl.quad(mat, [P], tone, size, up); a, b, c = Y0, Y0 + WALL, Y0 + DEEP; W = 22.6
    for s in (-1, 1):
        with mason.at(s*OPEN, Y0 + WALL/2, 3 if s > 0 else 1): fs.wall(-WALL/2, WALL/2, -.4, UPPER, zs=ROWS, length=(.4, .6), look=look, seed=11 + s, core=(0, 0))
        q([[s*OPEN, b, LOWER], [s*W, b, LOWER], [s*W, b, UPPER], [s*OPEN, b, UPPER]], LIME*.85, [0, 1., 0]); q([[s*W, b, LOWER], [s*W, c, LOWER], [s*W, c, UPPER], [s*W, b, UPPER]], LIME*.85, [-s, 0, 0.])
    q([[-W, b, UPPER], [W, b, UPPER], [W, c, UPPER], [-W, c, UPPER]], WARM*.88, [0, 0, -1.]); q([[-OPEN, a, UPPER], [OPEN, a, UPPER], [OPEN, b, UPPER], [-OPEN, b, UPPER]], WARM, [0, 0, -1.])
    for i in range(24):                                      # a great flower in each field of the ceiling
        for j in range(3):
            x, y = -21.4 + i*1.86, b + 1.0 + j*1.72
            for r0, r1, h0, h1, k in ((.60, .66, .0, .05, 16), (.34, .56, .02, .10, 8), (.0, .26, .08, .16, 8)):
                t = np.linspace(0, 2*np.pi, k*2 + 1); f = 1 - .16*(np.arange(k*2 + 1) % 2) if k == 8 else np.ones(k*2 + 1); A = np.column_stack([x + r0*np.cos(t), y + r0*np.sin(t), 0*t + UPPER - h1]); B = np.column_stack([x + r1*f*np.cos(t), y + r1*f*np.sin(t), 0*t + UPPER - h0 - .002]); bowl.strip(A, B, 'HeroStone', WARM*.95, up=(0, 0, -1.)); r0 > 0 and bowl.strip(np.column_stack([x + (r0 - .03)*np.cos(t), y + (r0 - .03)*np.sin(t), 0*t + UPPER - .002]), A, 'HeroStone', WARM*.86, up=(0, 0, -1.))
    with mason.at(0, c, 0):                                  # the back wall of the porch
        fs.wall(-W, W, LOWER, UPPER, zs=ROWS[ROWS > .6], length=(.45, .9), look=look, seed=21); [box(-W + i*W/12, -W + (i + 1)*W/12, [(-.02, 9.25), (.05, 9.25), (.05, 9.40), (.14, 9.48), (.14, 9.60), (.26, 9.74), (.26, 9.90), (.40, 10.05), (.40, 10.29), (-.02, 10.29)], trim()[0]) for i in range(24)]
        for i in range(-4, 5):
            x = i*STEP; w = 1.0; z0 = 3.35 if i == 0 else 1.45; carve.edge([[x - w, z0], [x + w, z0], [x + w, 8.6], [x - w, 8.6]], [(-.0, .0), (.0, .05), (.08, .07), (.13, .03), (.13, -.02)], 0., tone=LIME*1.04); carve.plate([[x - w, z0], [x + w, z0], [x + w, 8.6], [x - w, 8.6]], [], 0, .015, bevel=0, tone=LIME*.80, rim=False, side=False); scrolls(x - w, x + w, z0, 8.6, .013, LIME*1.12)
            if i: box(x - w - .1, x + w + .1, [(-.02, 1.12), (.14, 1.12), (.20, 1.22), (.20, 1.32), (-.02, 1.34)], trim()[0])
        door(0, .5, 1.42, 2.62)
        for x in (-2.5*STEP, -.5*STEP, .5*STEP, 2.5*STEP): lamp(x, 4.0)
        for s in (-1, 1):                                    # stairs to the left and to the right, behind a slanting wall
            x0, x1 = s*13.6, s*21.4; m = 20; v = np.linspace(0, 1, m + 1)
            for k in range(m): xa, xb = x0 + (x1 - x0)*v[k], x0 + (x1 - x0)*v[k + 1]; z = LOWER + 3.6*v[k + 1]; box(min(xa, xb), max(xa, xb), [(.0, LOWER), (2.1, LOWER), (2.1, z), (.0, z)], FLOOR, 'HeroPave')
            xa, xb = sorted((x0 - s*.4, x1)); za, zb = (1.5, 5.2) if s > 0 else (5.2, 1.5); P = np.array([[xa, LOWER], [xb, LOWER], [xb, zb], [xa, za]]); carve.plate(P, [], 2.1, 2.42, bevel=.01, tone=LIME, back=True); carve.edge(np.array([[xb, zb], [xa, za]]), [(-.02, 2.04), (.10, 2.04), (.14, 2.10), (.14, 2.42), (.10, 2.48), (-.02, 2.48)][::-1], 0., tone=LIME*1.05, shut=False, ends=True); box(x1 - .02 if s > 0 else x1 - 1.3, x1 + 1.3 if s > 0 else x1 + .02, [(0., LOWER), (2.4, LOWER), (2.4, 4.1), (0., 4.1)], LIME)
    # floor and four low steps
    n = 4
    for k in range(n): h = LOWER*(k + 1)/n; e = .36*(n - 1 - k); box(-OPEN - .0 - (0 if k else 0), OPEN, [(-WALL*0 - .2 if k < n - 1 else -DEEP, -3. if k == 0 else h - LOWER/n - .02), (.30 + e, -3. if k == 0 else h - LOWER/n - .02), (.30 + e, h), (-.2 if k < n - 1 else -DEEP, h)], FLOOR*(.95 + .03*k), 'HeroPave') if False else slab(-OPEN, OPEN, .30 + e, h - LOWER/n, h, k == n - 1)
    q([[-W, b - .02, LOWER], [-OPEN, b - .02, LOWER], [-OPEN, c, LOWER], [-W, c, LOWER]], FLOOR, (0, 0, 1.), 'HeroPave', 4.); q([[OPEN, b - .02, LOWER], [W, b - .02, LOWER], [W, c, LOWER], [OPEN, c, LOWER]], FLOOR, (0, 0, 1.), 'HeroPave', 4.)
    for i in range(10): column((i - 4.5)*STEP, Y0 + .60)


def slab(u0, u1, out, z0, z1, last):
    with mason.at(0, Y0, 0): box(u0, u1, [(-DEEP if last else out - .5, z0 if z0 > .01 else -3.), (out, z0 if z0 > .01 else -3.), (out, z1), (-DEEP if last else out - .5, z1)], FLOOR, 'HeroPave')


def door(x, z, w, h):
    """A dark carved door of wood in a stepped frame."""
    H = np.array([[x + w/2, z], [x + w/2, z + h], [x - w/2, z + h], [x - w/2, z]]); carve.edge(H, [(0, -.02), (0, .10), (.05, .14), (.16, .14), (.20, .06), (.20, -.02)], 0., tone=LIME*1.04, shut=False); D = np.array([.060, .034, .020]); carve.plate([[x - w/2, z], [x + w/2, z], [x + w/2, z + h], [x - w/2, z + h]], [], 0, .02, bevel=0, mat='HeroDark', tone=D, rim=False, side=False)
    for s in (-1, 1):
        for a, b in ((.10, .55), (.62, 1.55), (1.62, h - .10)): u = sorted((x + s*.05, x + s*(w/2 - .05))); carve.edge([[u[0], z + a], [u[1], z + a], [u[1], z + b], [u[0], z + b]], [(-.05, .022), (-.025, .05), (0., .05), (.0, .02)], 0., 'HeroDark', D*1.5); c = np.array([(u[0] + u[1])/2, z + (a + b)/2]); r = min(u[1] - u[0], b - a)*.34; carve.edge(np.stack([c + r*np.array([np.cos(t), np.sin(t)])*(1 if i % 2 else .6) for i, t in enumerate(np.linspace(0, 2*np.pi, 17)[:-1])]), [(-.03, .02), (0, .045), (.0, .02)], 0., 'HeroDark', D*1.6)


def lamp(x, z):
    """An iron wall lamp."""
    bars([[x, 0., z], [x, .12, z - .1], [x, .30, z + .02]], [[x, .12, z - .1], [x, .30, z + .02], [x, .30, z + .22]], .022, IRON); P = [(.05, .22), (.10, .26), (.15, .62), (.17, .64), (.10, .76), (.03, .82), (.01, .95)]; y = Y0 + DEEP
    ring.loft(np.array([np.column_stack([x + r*np.cos(np.arange(6)*np.pi/3), y - .30 + r*np.sin(np.arange(6)*np.pi/3), np.full(6, z + h)]) for r, h in P]), 'HeroSteel', IRON*1.5)


def wheel():
    """The round stone over the middle: a star of eight points with a flame, held by leaf scrolls."""
    c = 15.42; R = 1.42; t = np.linspace(0, 2*np.pi, 65)[:-1]; f = lambda r, y: np.column_stack([r*np.cos(t), np.full(64, y), c + r*np.sin(t)]); y = Y0 - .42; S = WARM*1.05
    ring.loft(np.array([f(1.12, y + .30), f(1.12, y + .02), f(1.16, y - .02), f(1.22, y - .02), f(1.27, y + .02), f(1.32, y + .10), f(1.40, y + .30), f(R, y + .45), f(R, y + 1.45), f(1.30, y + 1.50), f(.01, y + 1.51)]), 'HeroStone', S, caps=False); bowl.quad('HeroStone', np.stack([np.stack([f(1.12, y + .10)[i], f(1.12, y + .10)[(i + 1) % 40], [0, y + .10, c], [0, y + .10, c]]) for i in range(0)]), S) if False else None
    with mason.at(0, y + .10, 0):
        carve.plate(np.stack([1.13*np.cos(t), c + 1.13*np.sin(t)], 1), [], -.05, 0., bevel=0, tone=S*.86, rim=False, side=False)
        for r0, h in ((.98, .03), (.84, .03), (.66, .025)): carve.edge(np.stack([r0*np.cos(t), c + r0*np.sin(t)], 1), [(-.05, 0), (-.03, h), (.03, h), (.05, 0)], 0., tone=S)
        for k in range(8):                                   # the points of the star, with a ridge
            a = np.pi/2 + k*np.pi/4; u = lambda r, b: np.array([r*np.cos(b), 0, c + r*np.sin(b)]); tip, l, r_, m = u(1.08, a) + [0, .04, 0], u(.46, a - np.pi/8) + [0, .04, 0], u(.46, a + np.pi/8) + [0, .04, 0], np.array([0, .13, c]); o, U, D = mason.here[-1]; M = np.array([U, D, [0, 0, 1.]]); w = lambda p: o + p@M
            for g in (l, r_): bowl.quad('HeroStone', [[w(m), w(tip), w(g), w((m + g)/2)]], S*1.05, up=[0, -1., 0]); g0 = g*[1, 0, 1]; bowl.quad('HeroStone', [[w(tip), w(g), w(g0), w(tip*[1, 0, 1])]], S*.95, up=[*(np.array([g[0] + tip[0], 0])*.5), g[2] + tip[2] - 2*c])
        for s, q in ((-1, .10), (0, .0), (1, .10)): carve.edge([[s*.10, c - .28], [s*.17, c - .05], [s*.06, c + .14], [s*.05, c + .34 - q]], [(-.045, -.09), (-.045, .0), (-.02, .06), (.02, .06), (.045, .0), (.045, -.09)], .09, tone=S*1.05, shut=False, ends=True)
    with mason.at(0, y + .55, 0):                            # base and side scrolls
        for s in (-1, 1):
            P = np.array([[.35, 13.72], [3.35, 13.72], [3.42, 13.95], [3.22, 14.12], [3.02, 13.98], [2.75, 14.02], [2.30, 14.36], [1.85, 14.52], [1.38, 14.40], [1.15, 14.25], [.6, 14.0]])*[s, 1]; carve.plate(P, [], -.55, .05, bevel=.02, tone=S, back=True)
            for x, z, r, h, n in ((1.72, 14.12, .33, -s, 1.4), (3.18, 13.93, .16, -s, 1.2), (.95, 13.95, .20, s, 1.2)): t_ = np.linspace(0, 1, 17); a = np.pi/2 + h*n*2*np.pi*t_; carve.edge(np.stack([s*x + r*(1 - .8*t_)*np.cos(a), z + r*(1 - .8*t_)*np.sin(a)], 1), [(-.05, -.2), (-.05, .0), (-.02, .06), (.02, .06), (.05, .0), (.05, -.2), (-.05, -.2)], .05, tone=S*1.05, shut=False, ends=True)
            for i in range(5): p = np.array([s*(1.95 + i*.22), 13.80]); q = p + [s*.18, .50 - i*.07]; carve.edge([p, (p + q)/2 + [s*.05, -.02], q], [(-.06, -.30), (-.06, .0), (0., .05), (.06, .0), (.06, -.30), (-.06, -.30)], .05, tone=S, shut=False, ends=True)
        carve.plate([[-1.1, 13.70], [1.1, 13.70], [.95, 14.1], [.5, 14.3], [-.5, 14.3], [-.95, 14.1]], [], -.9, .25, bevel=.02, tone=S, back=True)


def side(s):
    """The two short sides: four round windows with six lobes, a small carved portal, a balcony."""
    H = (Y1 - Y0)/2
    with mason.at(s*X, (Y0 + Y1)/2, 1 if s > 0 else 3):
        C = [q*4.75 for q in (-1.62, -.54, .54, 1.62)]; W = [carve.arc((c, 8.55), .78, 0, 345, 23) for c in C]; O = [[1.62*-4.75*0 + p*s + a, z] for p in (4.2,) for a, z in ((-1.2, -.1), (1.2, -.1), (1.2, 2.75), (-1.2, 2.75))]; fs.wall(-H, H, -3., 12.92, holes=W + [np.array(O)], zs=np.r_[ROWS[:-1], 12.92], length=(.45, .9), look=look, seed=40 + s, deep=-.3)
        for i in range(20): box(-H + i*H/10, -H + (i + 1)*H/10, [(-.02, 10.52), (.05, 10.52), (.05, 10.57), (.11, 10.60), (.13, 10.66), (.13, 10.72), (-.02, 10.76)], trim()[0])
        for c in C:
            F = carve.foils((c, 8.55), .74, 6, 0, .42, 5); r = carve.arc((c, 8.55), .80, 0, 345, 23); carve.plate(r, [F], -.30, .03, bevel=.03, tone=trim()[0]); G = carve.foils((c, 8.55), .98, 6, 0, .42, 5); carve.edge(G, [(-.20, .0), (-.20, .08), (-.08, .12), (.0, .06), (.0, -.02)], 0., tone=trim()[0]); carve.plate(r, [], -.36, -.304, bevel=0, mat='HeroDark', tone=np.array([.020, .024, .032]), rim=False, side=False)
            for a in range(6): t = a*np.pi/3; bars([[c, -.2 + .004*a, 8.55]], [[c + .70*np.cos(t), -.2 + .004*a, 8.55 + .70*np.sin(t)]], .02, IRON*1.6)
            bars([[c + .3*np.cos(t), -.2, 8.55 + .3*np.sin(t)] for t in np.arange(8)*np.pi/4], [[c + .3*np.cos(t + np.pi/4), -.2, 8.55 + .3*np.sin(t + np.pi/4)] for t in np.arange(8)*np.pi/4], .014, IRON*1.6)
        x = 4.2*s; P = np.array([[x + 1.2, -.1], [x + 1.2, 2.75], [x - 1.2, 2.75], [x - 1.2, -.1]]); carve.edge(P, [(0, -.45), (0, .08), (.06, .13), (.18, .13), (.18, .20), (.36, .20), (.42, .10), (.42, -.02)], 0., tone=LIME*1.05, shut=False); carve.plate([[x - 1.2, -.1], [x + 1.2, -.1], [x + 1.2, 2.75], [x - 1.2, 2.75]], [], -.5, -.44, bevel=0, mat='HeroDark', tone=np.array([.05, .032, .022]), rim=False, side=False)
        for u in (-1.18, .02): carve.edge([[x + u + .06, .1], [x + u + 1.10, .1], [x + u + 1.10, 2.6], [x + u + .06, 2.6]], [(-.10, 0), (-.06, .04), (-.0, .04), (.0, .0)], -.44, 'HeroDark', np.array([.075, .048, .033]))
        box(x - 1.75, x + 1.75, [(-.02, 3.16), (.20, 3.16), (.30, 3.27), (.30, 3.38), (-.02, 3.42)], trim()[0]); crest = np.array([[-1.5, 3.4], [1.5, 3.4], [1.42, 3.62], [1.1, 3.75], [.85, 4.02], [.45, 4.1], [.2, 4.45], [-.2, 4.45], [-.45, 4.1], [-.85, 4.02], [-1.1, 3.75], [-1.42, 3.62]]) + [x, 0]; carve.plate(crest, [], -.02, .12, bevel=.02, tone=trim()[0])
        for g in (-1, 1): t_ = np.linspace(0, 1, 15); [carve.edge(np.stack([x + g*a + r*(1 - .8*t_)*np.cos(np.pi/2 + g*8*t_), z + r*(1 - .8*t_)*np.sin(np.pi/2 + g*8*t_)], 1), [(-.035, -.16), (-.035, 0), (0, .05), (.035, 0), (.035, -.16), (-.035, -.16)], .12, tone=LIME*1.1, shut=False, ends=True) for a, z, r in ((.62, 3.72, .24), (1.12, 3.56, .13), (.17, 4.12, .13))]
        for u in (x - 3.2*s, x - 6.4*s): V = [carve.foils((u + a*.36, .95 + b*.36), .15, 4, 0, .5, 3) for a in (-1, 0, 1) for b in (-1, 0, 1)]; carve.plate([[u - .62, .33], [u + .62, .33], [u + .62, 1.57], [u - .62, 1.57]], V, -.03, .05, bevel=.0, tone=trim()[0]); carve.plate([[u - .6, .35], [u + .6, .35], [u + .6, 1.55], [u - .6, 1.55]], [], 0, .012, bevel=0, tone=LIME*.12, rim=False, side=False)
        box(x - 1.7, x + 1.7, [(-.45, -3.), (1.1, -3.), (1.1, .03), (-.45, .03)], FLOOR, 'HeroPave')


def back():
    """Towards the bowl: a row of arched windows above the lounge, a curved gable in the middle."""
    with mason.at(0, Y1, 2):
        C = [(-1)**i*(1.55 + 2.75*(i//2)) for i in range(16)]; H = [np.concatenate([[[c - .72, 7.6], [c + .72, 7.6]], carve.arc((c, 9.3), .72, 0, 180, 12)]) for c in C]; fs.wall(-X, X, -3., 12.86, holes=H, zs=np.r_[-3., 1., np.linspace(1.4, 12.3, 23), 12.86], length=(.7, 1.3), look=look, seed=61)
        for i in range(24): box(-X + i*X/12, -X + (i + 1)*X/12, [(-.02, 10.52), (.05, 10.52), (.05, 10.57), (.11, 10.60), (.13, 10.66), (.13, 10.72), (-.02, 10.76)], trim()[0])
        for c, h in zip(C, H): carve.edge(h, [(0, -.35), (0, .05), (.05, .09), (.18, .09), (.22, .03), (.22, -.02)], 0., tone=trim()[0]); u = np.stack([(c + np.array([-.72, .72, .72, -.72])), np.array([7.6, 7.6, 10.02, 10.02])], 1); carve.tiles([h], -.33, lambda P: np.column_stack([(P[:, 0] - c + 40)/3./8 % .9, .51 + .48*(P[:, 1] - 7.6)/2.42]), 'HeroGlass', (.8, .8, .8)); bars([[c, -.30, 7.6], [c - .72, -.30, 8.6], [c - .72, -.30, 9.3]], [[c, -.30, 10.02], [c + .72, -.30, 8.6], [c + .72, -.30, 9.3]], .03, np.array([.45, .43, .40]))
        G = [(-4.6, 13.7), (4.6, 13.7), (4.5, 14.3), (3.7, 14.6), (3.3, 15.4), (2.4, 15.75), (1.5, 15.9), (1.2, 16.5), (.6, 16.95), (0, 17.05), (-.6, 16.95), (-1.2, 16.5), (-1.5, 15.9), (-2.4, 15.75), (-3.3, 15.4), (-3.7, 14.6), (-4.5, 14.3)]; carve.plate(G, [], -.55, .1, bevel=.02, tone=LIME, back=True); carve.edge(np.array(G[1:] + G[:1]), [(-.18, .1), (-.16, .20), (.05, .24), (.08, .18), (.08, -.60), (-.18, -.6)], 0., tone=trim()[0], shut=False)
        ring.loft(np.array([[[o + r*np.cos(t), 0, 0] for t in np.arange(3)] for o, r in ()]), 'HeroStone', LIME) if False else None; t = np.linspace(0, 2*np.pi, 25)[:-1]; carve.edge(np.stack([.85*np.cos(t), 15.1 + .85*np.sin(t)], 1), [(-.12, 0), (-.08, .08), (.08, .08), (.12, 0)], .1, tone=trim()[0])


def roof():
    """Metal tiles that rise round from behind the cornice, hipped at both ends."""
    P = [(-.02, 13.72), (.12, 14.15), (.45, 14.60), (1.05, 15.02), (1.95, 15.38), (3.2, 15.68), (5.0, 15.92), (7.4, 16.08), (12.08, 16.16)]; H = (Y1 - Y0)/2 - .25; W = X - .25; m = (Y0 + Y1)/2; P[-1] = (H, 16.16); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))]
    for i in range(len(P) - 1):
        (a, za), (b, zb) = P[i], P[i + 1]
        for k in range(4):
            c, d = np.cos(k*np.pi/2), np.sin(k*np.pi/2); L, D = (W, H) if k % 2 == 0 else (H, W); q = lambda u, v, z: [u*np.round(c) + v*np.round(d), m + u*np.round(d) - v*np.round(c), z]; Q = np.array([q(-(L - a), D - a, za), q(L - a, D - a, za), q(L - b, D - b, zb), q(-(L - b), D - b, zb)]); g = np.cross(Q[1] - Q[0], Q[3] - Q[0]); g = g/np.linalg.norm(g); g = g*np.sign(g[2]); uv = np.array([[-(L - a), s[i]], [L - a, s[i]], [L - b, s[i + 1]], [-(L - b), s[i + 1]]])/1.6
            n0, n1 = [unit(np.array([*((np.array(q(0, 1., 0)) - [0, m, 0])[:2]*(P[min(j + 1, len(P) - 1)][1] - P[max(j - 1, 0)][1])), P[min(j + 1, len(P) - 1)][0] - P[max(j - 1, 0)][0]])) for j in (i, i + 1)]; F = np.array([[0, 1, 2], [0, 2, 3]]); F = F if np.cross(Q[1] - Q[0], Q[2] - Q[0])@g > 0 else F[:, ::-1]; cw.lay('HeroRoof', Q, np.array([n0, n0, n1, n1]), F, uv, np.tile(ZINC*1.05, (4, 1)))


def build(): front(); [side(s) for s in (-1, 1)]; back(); cornice(); wheel(); roof()
