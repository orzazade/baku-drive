"""Old stone house black with soot, 1900 to 1915, Khatai avenue and Neymat Guliyev street: a heavy ground floor of low arches with keystones, two high floors with windows in pairs, every pair under a small round gable, half round and straight iron balconies, corner blocks with a large round gable between short towers.
x along the avenue (to the north-east), y to the back, z up from the pavement. A long U, open to the north-east, with a narrow yard inside."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h, arcades as k
from faced import Side, lin

W, D = 47.35, 17.35; YARD, INNER = 3.67, -32.4                     # half sizes; half the yard, where it ends
FOOT, F2, F3, WALL, EAVE = -3.3, 4.75, 8.95, 12.95, 13.4
S = lin('9a8a6e')*.60; DARK, LIGHT = S*.62, S*1.18; IRON, RUST = np.array([.050, .046, .042]), np.array([.105, .042, .024]); SHUT, SHOP = np.array([.27, .27, .26]), (.034, .041, .044)
FRONT = 'KKKRRRRTRRRRGRRRRTRRRRKK'; LANE = 'KKRRRTKKK'             # a letter a bay: K corner block, R pair under a round gable, T one door with balconies, G the gate; the lane from the far end to the corner


def iron(s, m, z, w, deep, bent):
    """A balcony on a thin slab with a lattice of iron; bent: half round."""
    A = np.linspace(-1, 1, 9); C = lambda g: [(m + (w/2 - g)*a, .10 + (deep - .10 - g)*(1 - a*a)**.5) for a in A] if bent else [(m - w/2 + g, .02), (m - w/2 + g, deep - g), (m + w/2 - g, deep - g), (m + w/2 - g, .02)]
    for g, z0, z1, q in ((0., z - .10, z, LIGHT*.9), (.14, z - .24, z - .098, S*.8)): P = [tuple(s.at(m - w/2 + g, .002))] + [tuple(s.at(u, o)) for u, o in C(g)] + [tuple(s.at(m + w/2 - g, .002))]; P = [p for i, p in enumerate(P) if i == 0 or np.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > 2e-2]; b.prism(P, z0, z1, 'HeroStone', q, below=True)
    P = np.array([s.at(u, o) for u, o in C(.05)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = 2*round(L[-1]/.30); v = np.linspace(0, L[-1], n + 1); X, Y = np.interp(v, L, P[:, 0]), np.interp(v, L, P[:, 1]); lo, hi = np.column_stack([X, Y, np.full(n + 1, z + .10)]), np.column_stack([X, Y, np.full(n + 1, z + .92)])
    b.bars(lo[::2] - [0, 0, .1], hi[::2], .022, .022, 'HeroPaint', IRON); b.bars(lo[:-1], hi[1:], .016, .016, 'HeroPaint', IRON); b.bars(hi[:-1] - [0, 0, .01], lo[1:] + [0, 0, .01], .013, .013, 'HeroPaint', IRON)
    for zz, q in ((z + .10, .03), (z + .93, .05)): e = np.column_stack([P, np.full(len(P), zz)]); b.bars(e[:-1], e[1:], q, q, 'HeroPaint', IRON)
    if not bent: [s.box(u - .05, u + .05, .0, deep - .1, z - .42, z - .238, 'HeroPaint', IRON) for u in (m - w/2 + .4, m + w/2 - .4)]


def shop(s, m, w, i):
    """The opening of the ground floor under a low arch: roller shutter, shop glass or a red door; heavy stones round it."""
    q = (m, w, .15, 3.45, .55); a, c = m - w/2, m + w/2; j = i % 5
    if j in (0, 3): s.box(a, c, -.40, -.32, .15, 3.45, 'Glass', SHOP); x = np.array([a + .05, m, c - .05]); s.box(x - .04, x + .04, -.32, -.24, .15, 3.4, 'HeroPaint', SHUT*.8); s.box(a, c, -.32, -.245, [.15, 2.35], [.45, 2.45], 'HeroPaint', SHUT*.8)
    elif j in (1, 4): z = np.linspace(.15, 2.72, 13); s.box(a, c, -.40, np.where(np.arange(12) % 2, -.33, -.31), z[:-1], z[1:], 'HeroPaint', SHUT); s.box(a + .02, c - .02, -.40, -.06, 2.72, 3.05, 'HeroPaint', SHUT*1.25); s.box(a, c, -.40, -.34, 3.05, 3.45, 'HeroPaint', DARK*.5)
    else: s.box(a, c, -.40, -.33, .15, 3.45, 'HeroPaint', RUST*.9); x = np.linspace(a, c, 5); s.box(x[:-1] + .06, x[1:] - .06, -.335, -.30, .3, 2.5, 'HeroPaint', RUST*1.2)
    P, Q = t.arch(m, w, 3.45, .55, 8, .42), t.arch(m, w, 3.45, .55, 8); s.plate(P + Q[::-1], .0, .14, 'HeroStone', LIGHT*.95); s.box([a - .42, c], [a, c + .42], .0, .18, 2.45, 2.90, 'HeroStone', LIGHT); s.plate([(m - .17, 3.40), (m + .17, 3.40), (m + .26, 4.05), (m - .26, 4.05)], .0, .24, 'HeroStone', LIGHT)
    return q


def win(s, q, out, door=False):
    """A high window with ears, hood and sill."""
    m, w, f, e, _ = q; t.window(s, q, split=(2, 1), o=-.24, tone=k.WHITE*(.95 if t.dice.random() < .55 else .35)); s.box([m - w/2 - .16, m + w/2], [m - w/2, m + w/2 + .16], .0, .07, f, e, 'HeroStone', LIGHT*.92); s.box(m - w/2 - .16, m + w/2 + .16, .0, .10, e, e + .20, 'HeroStone', LIGHT*.95); s.box(m - w/2 - .24, m + w/2 + .24, .0, .19, e + .20, e + .30, 'HeroStone', LIGHT)
    if not door: s.box(m - w/2 - .20, m + w/2 + .20, -.05, .16, f - .14, f - .005, 'HeroStone', LIGHT*.95)


def front(s, plan, a, c, ends, seed):
    d = np.random.default_rng(seed); n = len(plan); p = s.L/n; H = []; jobs = []
    for i, x in enumerate(plan):
        m = (i + .5)*p; y = .92 if x != 'K' else 1.0
        if x == 'G': H.append((m, 3.0, FOOT, 3.75, .8)); jobs.append(lambda m=m: (s.box(m - 1.5, m + 1.5, -.41, -.34, FOOT, 3.75, 'HeroPaint', IRON*1.2), s.box(np.linspace(m - 1.35, m + 1.35, 9) - .02, np.linspace(m - 1.35, m + 1.35, 9) + .02, -.34, -.28, .1, 3.2, 'HeroPaint', IRON*2.5), s.plate(t.arch(m, 3.0, 3.75, .8, 8, .5) + t.arch(m, 3.0, 3.75, .8, 8)[::-1], .0, .18, 'HeroStone', LIGHT)))
        else: H.append((m, 2.3, .15, 3.45, .55)); jobs.append(lambda m=m, i=i: shop(s, m, 2.3, i + seed))
        z = d.random(3)
        if x in 'TG':
            for f in (F2, F3): H.append((m, 1.2, f + .12, f + 2.95, None)); jobs.append(lambda q=H[-1]: win(s, q, .1, True))
            jobs.append(lambda m=m: (iron(s, m, F3 + .10, 2.9, 1.05, True), iron(s, m, F2 + .10, 3.1, .95, False)))
        else:
            bal = [x == 'R' and z[0] < .42, x == 'R' and z[1] < .5]
            for f, u in ((F2, bal[0]), (F3, bal[1])):
                for v in (-y, y): H.append((m + v, 1.02, f + (.12 if u else .80), f + 2.95, None)); jobs.append(lambda q=H[-1], u=u: win(s, q, .1, u))
                if u: jobs.append(lambda m=m, f=f: iron(s, m, f + .10, 3.2, 1.0 if f > F2 else .9, f > F2))
                elif z[2] < .4 and f == F2: jobs.append(lambda m=m: h.cooler(s, m, F2 + 1.0))
    t.wall(s, a, c, FOOT, 4.3, [q for q in H if q[2] < 1.], tone=S*.95); G = []
    e = [a] + [v for q in sorted(H) if q[2] < 1. for v in (q[0] - q[1]/2 - .42, q[0] + q[1]/2 + .42)] + [c]
    for x0, x1 in zip(e[::2], e[1::2]):                            # heavy blocks between the arches
        x0, x1 = max(x0, ends[0]), min(x1, ends[1]); z = np.linspace(FOOT + 3.45, 4.22, 10)
        if x1 - x0 > .15: s.box(x0 + .003, x1 - .003, .0, .09, z[:-1] + .02, z[1:] - .02, 'HeroStone', S*(1 + d.normal(0, .06, 9))[:, None])
    t.wall(s, a, c, 4.3, WALL, [q for q in H if q[2] > 1.], tone=S); [j() for j in jobs]
    t.moulding(s, *ends, 4.24, prof=[(0, 0), (.14, .02), (.14, .16), (.32, .26), (.32, .40), (.08, .44), (.08, .62), (0, .64)], tone=LIGHT); t.moulding(s, *ends, F3 - .35, prof=[(0, 0), (.12, .03), (.12, .15), (0, .20)], tone=LIGHT*.95)
    t.moulding(s, *ends, WALL - .02, prof=[(0, 0), (.16, .04), (.16, .20), (.30, .28), (.30, .42), (0, .47)], tone=LIGHT)
    for i, x in enumerate(plan):                                   # round gables; strips between unlike bays
        m = (i + .5)*p
        if x == 'R':
            for g0, g1, o in ((.0, .15, .20), (.15, .28, .30)): P, Q = t.arch(m, 3.0, WALL - .22, .78, 10, g1), t.arch(m, 3.0, WALL - .22, .78, 10, g0); s.plate(P + Q[::-1], .0, o, 'HeroStone', LIGHT*(.92 if o < .25 else 1.05))
            s.box([m - 1.86, m + 1.42], [m - 1.42, m + 1.86], .0, .24, WALL - 1.28, WALL - 1.0, 'HeroStone', LIGHT)
        if i and plan[i - 1] != x or (i and x == 'R' and i % 2):
            v = i*p; g = .30 if x != 'R' or plan[i - 1] != 'R' else .16; s.box(v - g, v + g, .0, .13, 4.9, F3 - .36, 'HeroStone', LIGHT*.9); s.box(v - g, v + g, .0, .13, F3 - .14, WALL - 1.30, 'HeroStone', LIGHT*.9)
            if x == 'K' or plan[i - 1] == 'K': tower(s, v)
    for r in 'KKK', 'KK':                                          # the corner blocks: a large round gable between short towers
        for i in range(n):
            if plan[i:i + len(r)] == r and (i == 0 or plan[i - 1] != 'K') and (i + len(r) == n or plan[i + len(r)] != 'K'):
                u0, u1 = i*p, (i + len(r))*p; m, w = (u0 + u1)/2, (u1 - u0) - 1.5; P = t.arch(m, w, EAVE + 1.55, 1.55, 14); s.plate(P, -.45, .06, 'HeroStone', S); s.plate(t.arch(m, w, EAVE + 1.55, 1.55, 14, .22) + P[::-1], -.5, .24, 'HeroStone', LIGHT); s.disc(m, EAVE + .62, .42, .05, .14, 'HeroStone', LIGHT, 16); s.disc(m, EAVE + .62, .28, .13, .16, 'HeroStone', DARK, 16)
                for v in ((.62, s.L - .62) if s.L > 50 else (.62,)):
                    if u0 < v < u1: tower(s, v)


def tower(s, v):
    """A short tower over the wall."""
    s.box(v - .62, v + .62, -.75, .16, EAVE - .02, EAVE + 1.45, 'HeroStone', S*1.05); s.box(v - .74, v + .74, -.86, .28, EAVE + 1.45, EAVE + 1.62, 'HeroStone', LIGHT); s.box(v - .52, v + .52, -.66, .10, EAVE + 1.62, EAVE + 1.95, 'HeroStone', S); s.box(v - .30, v + .30, .155, .20, EAVE + .3, EAVE + 1.2, 'HeroStone', DARK)


def yard(p, q, trim, seed):
    s = Side(p, q); n = max(2, round(s.L/3.3)); H = [((i + .5)*s.L/n, 1.1, f, f + 2.1, None) for i in range(n) for f in (.95, F2 + .85, F3 + .85)]; t.wall(s, trim[0], s.L - trim[1], FOOT, WALL + .45, H, tone=S*1.05)
    for v in H: t.window(s, v, split=(2, 1), o=-.2, tone=k.WHITE*(.9 if t.dice.random() < .5 else .35)); s.box(v[0] - .7, v[0] + .7, -.05, .1, v[2] - .1, v[2] - .004, 'HeroStone', S)


def lay():
    t.dice = np.random.default_rng(71); t.STONE, t.FRAME = S, k.WHITE; h.plain_panes(((.050, .060, .066), (.036, .044, .050), (.074, .086, .094)))
    s, r = Side((-W, -D), (W, -D)), Side((-W, D), (-W, -D)); front(s, FRONT, .0, s.L, (-.03, s.L), 3); front(r, LANE, .46, r.L - .46, (.0, r.L - .004), 6)
    yard((W, D), (-W, D), (.0, .0), 1); yard((W, -D), (W, -YARD), (.46, .46), 2); yard((W, YARD), (W, D), (.46, .46), 3); yard((W, -YARD), (INNER, -YARD), (0., .0), 4); yard((INNER, -YARD), (INNER, YARD), (0., 0.), 5); yard((INNER, YARD), (W, YARD), (.0, .0), 6)
    g = .40; o = [(-W + g, -D + g), (W - g, -D + g), (W - g, -YARD - g), (INNER - g, -YARD - g), (INNER - g, YARD + g), (W - g, YARD + g), (W - g, D - g), (-W + g, D - g)]; b.prism(o, WALL, WALL + .30, 'HeroRoof', (.17, .165, .16), below=True)
    for x in np.arange(-38., 44., 11.8):
        for y in (-12.4, 12.4): b.box(x - .5, x + .5, y - .4, y + .4, WALL + .28, EAVE + 1.1, 'HeroStone', S*1.1); b.box(x - .58, x + .58, y - .48, y + .48, EAVE + 1.1, EAVE + 1.22, 'HeroStone', LIGHT)


def hull(): mason.hull.clear(); mason.hull_box(-W, W, -D, -YARD, FOOT, EAVE); mason.hull_box(-W, W, YARD, D, FOOT, EAVE); mason.hull_box(-W, INNER, -YARD, YARD, FOOT, EAVE)
