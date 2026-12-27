"""Ministry of Justice at the Huseyn Cavid park: honey-coloured stone of the 1950s, four floors, round topped windows above; the middle of the front stands forward with three tall pointed windows over three doors;
a dark carved edge under a red tin roof. x to the right of the front (east), y to the back (north), z up from the pavement. The parts come from kit/stately.py."""
import numpy as np
from math import pi, sin, cos
import mason, bodies as b, stately as t, fonttext
from faced import Side, lin

FOOT, BASE, EAVE = -3.2, .9, 16.5
OUT = [(-36.6, -31.4), (20.6, -31.4), (28.5, -13.5), (15.9, -7.1), (10.5, -17.1), (-22.5, -17.1), (-22.1, 7.2), (.8, 7.2), (31.2, -4.7), (36.0, 4.7), (9.3, 17.5), (7.8, 12.9), (1.1, 15.1), (-21.6, 15.1), (-22.1, 21.3), (-36.5, 21.3)]          # way 202512835
MID, HALF, PUSH = -8., 8.05, .55                          # middle part of the front: its middle, half its width, how far it stands forward
t.STONE = np.array([.400, .315, .185]); t.FRAME = np.array([.55, .55, .53])
EDGE, TIN, DOOR, RED, GOLD = np.array([.115, .098, .078]), np.array([.215, .042, .040]), np.array([.060, .022, .014]), np.array([.105, .024, .020]), np.array([.62, .36, .07])
BAND = [(0, 0), (.06, .02), (.06, .12), (.16, .20), (.16, .30), (.20, .33), (0, .37)]
W1, W3 = 1.35, 1.15


def pointed(m, w, top, r, n=9, grow=0.):
    """A pointed arch: two bows whose middles lie on the spring line. Returns its points from left to right."""
    h, k = w/2, (r*r - w*w/4)/w; R = h + k; a = np.linspace(0, np.arctan2(r, k), n); z = top - r; g = R + grow; f = np.linspace(0, np.arccos(min(1., k/g)), n); L = [(m + k - g*cos(q), z + g*sin(q)) for q in f]; return L + [(2*m - x, y) for x, y in L[-2::-1]]


def ledge(p, L, z, prof=BAND, deep=1., high=1., turn=(None, None), tone=None):
    w = max(q for q, _ in prof)*deep + .003; far = lambda k: 0. if k is None else w if k == 'x' else k; t.moulding(p, -far(turn[0]), L + far(turn[1]), z + (.004 if any(isinstance(k, float) for k in turn) else 0.), prof, deep, high, tone=tone)


def comb(p, L, turn=(None, None), up=0.):
    """The carved edge under the roof: three rows of little hanging niches, each further out, and the gutter board."""
    e = [0. if k is None else (.9 if k == 'x' else k) for k in turn]; z = EAVE - .95; dz = up + (.003 if any(isinstance(k, float) for k in turn) else 0.)
    for i, (o, h) in enumerate(((.20, .30), (.42, .28), (.66, .26))):
        a, c = -min(e[0], o) if turn[0] == 'x' else -e[0], L + (min(e[1], o) if turn[1] == 'x' else e[1]); n = max(2, round((c - a)/.42)); u = np.linspace(a, c, n + 1); m = (u[:-1] + u[1:])/2; w = (c - a)/n; g = z + dz
        p.box(a + .004, c - .004, -.02, o - .10, g, g + h + .001, 'HeroStone', EDGE*.8); q = .5*(i % 2)*w; x = m[:-1] + q if i % 2 else m; p.box(x - w*.30, x + w*.30, o - .11, o, g + .05, g + h - .001, 'HeroStone', EDGE*1.15); p.box(x - w*.15, x + w*.15, o - .11, o - .03, g - .08, g + .055, 'HeroStone', EDGE); z += h
    a, c = -e[0], L + e[1]; p.box(a + .004, c - .004, -.02, .90, z + dz, z + dz + .11, 'HeroStone', EDGE*1.2)


def windows(p, M, floors=(0, 1, 2, 3), box=True):
    H = []
    for m in M:
        h = {0: (m, W1, 1.9, 3.95, None), 1: (m, W1, 5.75, 7.8, None), 2: (m, W1, 9.2, 11.25, None), 3: (m, W3, 12.72, 14.75, W3/2)}
        for i in floors:
            t.window(p, h[i], split=(2, 1) if i < 3 else (2, 1), bar=.07); t.surround(p, h[i], .17, .045, key=False); t.sill(p, h[i], .16) if i in (0, 1, 2) else None; H.append(h[i])
            if i < 3: a, z = h[i][0], h[i][3] - .55; p.box(a - W1/2, a + W1/2, -.265, -.186, z - .035, z + .035, 'HeroPaint', t.FRAME)
            if box and t.dice.random() < .16: u, z = m + (.95 if t.dice.random() < .5 else -.95) , h[i][2] + .1; p.box(u - .38, u + .38, .03, .36, z - .5, z + .06, 'HeroPaint', t.FRAME*.95); p.box(u - .30, u + .10, .355, .37, z - .44, z, 'HeroPaint', t.FRAME*.35)
    return H


def run(s, u0, u1, M, turn=(None, None), o=0., floors=(0, 1, 2, 3)):
    """A piece of plain wall with its windows and ledges."""
    p = s.part(u0, u1, o); L = u1 - u0; H = windows(p, [m - u0 for m in M], floors); t.wall(p, 0, L, FOOT, EAVE - .02, H)
    p.box(-0. if turn[0] is None else (-.10 if turn[0] == 'x' else -turn[0]), L + (0. if turn[1] is None else .10 if turn[1] == 'x' else turn[1]), 0., .10, FOOT, 1.15 + (.003 if any(isinstance(k, float) for k in turn) else 0.), 'HeroStone', t.STONE*.78)
    ledge(p, L, 4.75, deep=.8, turn=turn); ledge(p, L, 11.62, [(0, 0), (.05, .02), (.05, .10), (0, .12)], turn=turn); ledge(p, L, 12.2, turn=turn); comb(p, L, turn); return p


def spread(L, n, margin): e = np.linspace(margin, L - margin, n + 1); return list((e[:-1] + e[1:])/2)


def middle(s):
    """The part that stands forward: steps, three doors, three tall pointed windows in moulded frames, the name in gold, pairs of pointed windows."""
    u0, u1 = MID - HALF - OUT[0][0], MID + HALF - OUT[0][0]; p = s.part(u0, u1, PUSH); L = u1 - u0; c = L/2; T = t.STONE; X = [c - 4., c, c + 4.]
    D = [(x, 1.6, BASE, 3.75, None) for x in X]; G = [(x, 1.75, 5.5, 10.1, 1.25) for x in X]; U = [(x + d, .95, 12.75, 14.75, .75) for x in X for d in (-.72, .72)]; U = sorted(U)
    # the wall: openings with pointed heads as plates
    at = 0.; cols = sorted({round(h[0], 3): None for h in D}); z1 = EAVE - .02
    for x in X:
        a, d = x - 1.3, x + 1.3; p.box(at, a, -1.0, 0., FOOT, z1, 'HeroStone', T) if a - at > .01 else None; p.box(a, d, -1., 0., FOOT, BASE, 'HeroStone', T)
        for (w, f, top), z in (((1.6, BASE, 3.75), 5.5), ((1.75, 5.5, 10.1), 12.75)):
            p.box([a, x + w/2], [x - w/2, d], -.6, 0., f, top, 'HeroStone', T); p.box(a, d, -.6, 0., top, z, 'HeroStone', T)
        q = pointed(x, 1.75, 10.1, 1.25); k = len(q)//2; p.plate([(x - .875, 10.1)] + q[:k + 1], -.6, 0., 'HeroStone', T); p.plate(q[k:] + [(x + .875, 10.1)], -.6, 0., 'HeroStone', T)
        p.box([a, x - .245, x + 1.195], [x - 1.195, x + .245, d], -.6, 0., 12.75, 14.75, 'HeroStone', T); p.box(a, d, -.6, 0., 14.75, z1, 'HeroStone', T)
        for m in (x - .72, x + .72): q = pointed(m, .95, 14.75, .75); k = len(q)//2; p.plate([(m - .475, 14.75)] + q[:k + 1], -.6, 0., 'HeroStone', T); p.plate(q[k:] + [(m + .475, 14.75)], -.6, 0., 'HeroStone', T)
        at = d
    p.box(at, L, -1., 0., FOOT, z1, 'HeroStone', T); e = Side(p.at(L, 0), p.at(L, -1.)); 
    for x in X:
        # door
        p.box(x - .8, x + .8, -.5, -.36, BASE, 3.76, 'HeroWood', DOOR*.8)
        for g in (-1, 1): m = x + g*.40; p.box(m - .37, m + .37, -.37, -.31, BASE + .03, 3.05, 'HeroWood', DOOR); p.box(m - .26, m + .26, -.32, -.285, [BASE + .2, BASE + 1.05], [BASE + .9, 2.9], 'HeroWood', DOOR*1.25)
        p.box(x - .8, x + .8, -.37, -.29, 3.05, 3.15, 'HeroWood', DOOR); p.pane(x - .76, x + .76, 3.17, 3.74, -.34, 3); t.surround(p, (x, 1.6, BASE, 3.75, None), .22, .07, key=False)
        # tall window: dark metal bars, a pattern of rings in its head, three mouldings round it
        o = -.34; p.pane(x - .9, x + .9, 5.48, 10.12, o - .02, int(t.dice.integers(0, 8))); K = np.array([.022, .020, .020]); p.box([x - .875, x - .33, x + .29, x + .815], [x - .815, x - .29, x + .33, x + .875], o - .04, o + .05, 5.5, 9.0, 'HeroPaint', K); p.box(x - .875, x + .875, o - .04, o + .046, [5.5, 6.05, 7.45, 8.83], [5.58, 6.11, 7.51, 8.89], 'HeroPaint', K)
        q = pointed(x, 1.75, 10.1, 1.25, grow=0.); r = pointed(x, 1.75, 10.1, 1.25, grow=-.07); p.plate(q + r[::-1], o - .04, o + .053, 'HeroPaint', K)
        for R in (.30, .58): y = 9.05; v = [(x + R*cos(a), y + R*sin(a)) for a in np.linspace(pi, 0, 13)]; p.plate(v + [(x + (R - .04)*cos(a), y + (R - .04)*sin(a)) for a in np.linspace(0, pi, 13)], o - .03, o + .04 + .003*(R > .4), 'HeroPaint', K)
        for w0, w1, d in ((.0, .12, .05), (.12, .24, .11), (.24, .34, .07)):
            q, r = pointed(x, 1.75, 10.1, 1.25, grow=w1), pointed(x, 1.75, 10.1, 1.25, grow=w0); p.plate(q + r[::-1], 0., d, 'HeroStone', T*1.02); h = .875; p.box([x - h - w1, x + h + w0], [x - h - w0, x + h + w1], 0., d - .002, 5.5, 8.85, 'HeroStone', T*1.02)
        p.box(x - 1.35, x + 1.35, 0., .22, 5.3, 5.49, 'HeroStone', T); p.box(x - 1.2, x + 1.2, 0., .13, 5.12, 5.3, 'HeroStone', T)
        for m in (x - .72, x + .72):
            p.pane(m - .5, m + .5, 12.73, 14.77, -.25, int(t.dice.integers(0, 24))); q = pointed(m, .95, 14.75, .75); r = pointed(m, .95, 14.75, .75, grow=-.07); F = t.FRAME; p.plate(q + r[::-1], -.27, -.17, 'HeroPaint', F); p.box([m - .475, m - .035, m + .405], [m - .405, m + .035, m + .475], -.27, [-.172, -.18, -.172], 12.75, [14.0, 14.7, 14.0], 'HeroPaint', F); p.box(m - .475, m + .475, -.27, -.176, [12.75, 13.96], [12.83, 14.03], 'HeroPaint', F)
            q, r = pointed(m, .95, 14.75, .75, grow=.12), pointed(m, .95, 14.75, .75); p.plate(q + r[::-1], 0., .05, 'HeroStone', T*1.02); p.box([m - .595, m + .475], [m - .475, m + .595], 0., .048, 12.75, 14.0, 'HeroStone', T*1.02)
    for x in (.55, L - .55): p.box(x - .3, x + .3, 0., .07, 5.1, 10.9, 'HeroStone', T)
    p.box(.25, L - .25, 0., .075, 10.9, 11.05, 'HeroStone', T); ledge(p, L, 11.95, deep=1.2, turn=('x', 'x')); ledge(p, L, 4.75, deep=.8, turn=('x', 'x')); comb(p, L, ('x', 'x'), .006)
    for a, d in ((-.12, X[0] - 1.05), (X[0] + 1.05, X[1] - 1.05), (X[1] + 1.05, X[2] - 1.05), (X[2] + 1.05, L + .12)): p.box(a, d, 0., .12, FOOT, 1.4, 'HeroStone', T*.8)
    for x in (X[0] - .6, X[2] + .6): w = p.at(x, .0); fonttext.write('ƏDLİYYƏ' if x < c else 'NAZİRLİYİ', (*w, 11.25), (*p.d, 0.), .50, GOLD, 'HeroSteel', .05, 4.4)
    p.disc(c, 11.48, .40, 0., .05, 'HeroStone', T*1.05); p.disc(c, 11.48, .30, .0, .075, 'HeroSteel', GOLD)          # a plain disc in place of the coat of arms
    t.stairs(p, X[0] - 1.6, X[2] + 1.6, 6, BASE/6, .34, 1.5, RED); p.box(X[0] - 1.59, X[2] + 1.59, .13, .6, FOOT, BASE - .003, 'HeroStep', RED)
    for i, q in enumerate((Side(p.at(0, -PUSH), p.at(0, 0)), Side(p.at(L, 0), p.at(L, -PUSH)))): ledge(q, q.L, 11.95, deep=1.2, turn=(None, None)); [t.moulding(q, 0, q.L, z, BAND, .8) for z in (4.75,)]; comb(q, q.L, (None, None), .009)


def roof():
    """Red tin roofs with standing seams over the wings; the ends that meet run into each other."""
    def hip(q, rise, ends=(1., 1.), z=EAVE + .02):
        """q: eave corners against the clock, the long sides 0-1 and 2-3; ends: 1 leans in, 0 upright."""
        q = np.array(q, float); a, c = (q[0] + q[3])/2, (q[1] + q[2])/2; d = (c - a)/np.linalg.norm(c - a); w = np.linalg.norm(q[3] - q[0])/2; w2 = np.linalg.norm(q[2] - q[1])/2; r0, r1 = a + d*w*ends[0], c - d*w2*ends[1]; Z = z + rise; P = [np.append(v, z) for v in q]; R0, R1 = np.append(r0, Z), np.append(r1, Z)
        for f in ((P[0], P[1], R1, R0), (P[2], P[3], R0, R1), (P[1], P[2], R1, R1), (P[3], P[0], R0, R0)):
            g = np.cross(np.array(f[1]) - f[0], np.array(f[2]) - f[0]); g /= np.linalg.norm(g); b.quads([f], [g], 'HeroRoof', TIN); x, y = f[1] - f[0], None; l = np.linalg.norm(x); x = x/l; n = int(l/.62)
            up = np.cross(g, x)
            for i in range(1, n):          # seams run up to the ridge or the hip
                s0 = f[0] + x*i*l/n; best = 1e9
                for u, v in ((f[1], f[2]), (f[2], f[3]), (f[3], f[0])):
                    e = v - u; m = np.array([[up@x, -(e@x)], [up@up, -(e@up)]]); 
                    if abs(np.linalg.det(m)) < 1e-9: continue
                    k = np.linalg.solve(m, [(u - s0)@x, (u - s0)@up]); best = min(best, k[0]) if k[0] > .05 and -.001 <= k[1] <= 1.001 else best
                if best < 1e8: b.bars([s0 + up*.02], [s0 + up*(best - .02)], .035, .07, 'HeroRoof', TIN*.86)
        b.prism(q, z - .12, z, 'HeroRoof', TIN*.7, below=True, sides=None); b.bars([R0 + [0, 0, .02]], [R1 + [0, 0, .02]], .26, .16, 'HeroRoof', TIN*.8)
    s = Side((MID - HALF - .95, OUT[0][1] - PUSH), (MID + HALF + .95, OUT[0][1] - PUSH)); s.plate([(0., EAVE + .13), (s.L, EAVE + .13), (s.L, EAVE + .21), (0., EAVE + .21)], -1.2, .97, 'HeroRoof', TIN)
    o = .95; Y = OUT[0][1]; hip([(OUT[0][0] - o, Y - o), (21.2, Y - o), (15.6, -16.13), (OUT[0][0] - o, -16.13)], 3.6); hip([(22.0, -31.3), (29.8, -13.2), (15.5, -5.9), (8.2, -20.)], 3.55, (.6, 1.), EAVE + .03); hip([(-21.32, -20.), (-21.12, 22.3), (-37.62, 22.3), (-37.62, -27.13)], 3.2, (.0, 1.), EAVE - .06); hip([(-30., 6.25), (3., 6.25), (3., 16.05), (-30., 16.05)], 2.7, (.0, .3), EAVE + .026); hip([(-1.5, 7.05), (31.6, -6.0), (37.36, 5.1), (7.0, 18.7)], 3.0, (.3, 1.), EAVE + .028)
    for x in (MID, MID - 17., MID + 17.):          # little gables with a double window
        s = Side((x - 1.5, Y + 1.0), (x + 1.5, Y + 1.0)); z = EAVE + .2; s.plate([(.1, z), (2.9, z), (1.5, z + 1.75)], -4.2, 0., 'HeroRoof', TIN*.9); s.plate([(0, z - .02), (.22, z - .02), (1.5, z + 1.62), (2.78, z - .02), (3., z - .02), (1.5, z + 1.95)], -4.3, .18, 'HeroRoof', TIN)
        s.box([1.0, 1.52], [1.48, 2.0], 0., .04, z + .15, z + .95, 'HeroPaint', t.FRAME); [s.pane(u + .06, u + .42, z + .21, z + .89, .045, 2) for u in (1.0, 1.52)]


def front():
    s = Side(OUT[0], OUT[1]); a, c = MID - HALF - OUT[0][0], MID + HALF - OUT[0][0]; g = lambda x0, x1, first: [x0 + first + 2.78*i for i in range(6)]
    run(s, 0, a, [a - x for x in g(0, 0, 2.4)][::-1], ('x', None)); run(s, c, s.L, g(c, 0, 2.4), (None, 'x')); middle(s)
    p = s.part(a, c, -.46); p.box(.0, c - a, -.35, 0., FOOT, EAVE - .02, 'HeroStone', t.STONE*.8)


def others():
    n = len(OUT); hollow = {}
    for i in range(1, n):
        s = Side(OUT[i], OUT[(i + 1) % n]); L = s.L; p, q = Side(OUT[i - 1], OUT[i]), Side(OUT[(i + 1) % n], OUT[(i + 2) % n]); out0 = p.d[0]*s.d[1] - p.d[1]*s.d[0] > 0; out1 = s.d[0]*q.d[1] - s.d[1]*q.d[0] > 0; slim = lambda h: .46
        long = i % 2 == 0; a = 0. if long or not out0 else .46; c = L if long or not out1 else L - .46; k = max(1, round((L - 2.)/2.9)) if L > 3.2 else 0; M = spread(L, k, 1.) if k else []
        run(s, a, c, M, ('x' if out0 and long else .46 if out0 else None, 'x' if out1 and long else .46 if out1 else None))


def lay(): t.dice = np.random.default_rng(37); front(); others(); roof()


def hull():
    mason.hull.clear(); h = mason.hull_prism; O = OUT
    for q in ([O[0], O[1], O[4], (O[0][0], O[4][1])], [O[1], O[2], O[3], O[4]], [(O[0][0], O[4][1]), O[5], O[14], O[15]], [O[6], O[7], O[12], O[13]], [O[7], O[8], O[9], O[10], O[12]]): h(q, FOOT, EAVE + 1.2)
    h([(MID - HALF, O[0][1] - PUSH), (MID + HALF, O[0][1] - PUSH), (MID + HALF, O[0][1] + .1), (MID - HALF, O[0][1] + .1)], FOOT, EAVE); y = O[0][1] - PUSH; h([(MID - 7., y - 3.1), (MID + 7., y - 3.1), (MID + 7., y), (MID - 7., y)], FOOT, [.15, .15, BASE, BASE])
