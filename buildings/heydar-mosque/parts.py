"""What the parts of Heydar Mosque share: carved piers, arches, cornices, balustrades, windows, minarets, domes. Heights are metres over the square, x runs from the axis of the mosque."""
import numpy as np
from math import sin, cos, pi, tau, atan2, hypot, radians
import mason as m, mosque as q, girih, carve, finestone

STONE = np.array([.615, .468, .252])                                  # the plain stone; every shade below comes from it (README.md, "Colours")
m.TRIM[:] = STONE; m.TONES[:] = STONE*np.array([1., .93, .96, 1.07, .87])[:, None]           # the shared mouldings and slabs take the colour of this house
r_ = np.random.default_rng(20141226)
P = lambda k=1., even=.03: STONE*k*(1 + r_.normal(0, even))
CUT = np.array([1.27, 1.22, 1.12])                                  # the pictures of the carving are dark in their hollows; this brings them back to the stone
DARK, WOOD, GOLD, IRON = np.array([.012, .011, .010]), np.array([.050, .024, .016]), np.array([.62, .40, .12]), np.array([.045, .045, .048])
BAND = {'stem': 3, 'oval': 2, 'scroll': 1, 'rose': 0}               # rows of the picture `bands`, counted from its foot
flat = lambda p, d, col=None, mat='HeroStone': m.flat([tuple(x) for x in p], d, mat, P() if col is None else col)


def look(n, u, z, rng):
    """New stones differ little; now and then a greyer or a yellower one."""
    k = rng.random(n); c = STONE*np.where(k < .10, .90, 1.)[:, None]*(1 + rng.normal(0, .045, n))[:, None]; c[k < .10] *= (.97, 1., 1.10); c[k > .88] *= (1.03, .985, .90); return c, rng.normal(0, .0015, n)


def ashlar(u0, u1, z0, z1, d=0., holes=(), seed=1, **k): finestone.wall(u0, u1, z0, z1, d, holes, look=look, seed=seed, low=.44, high=.50, length=(.65, 1.35), bevel=.005, sink=.005, **k)


def grooved(u0, u1, z0, z1, d=0., holes=(), seed=1, step=.46, **k):
    """Long courses with wide sunk joints between them, as on all plain walls above the terrace."""
    n = max(1, round((z1 - z0)/step)); finestone.wall(u0, u1, z0, z1, d, holes, look=look, seed=seed, zs=np.linspace(z0, z1, n + 1), length=(2.2, 3.6), bevel=.022, sink=.030, **k)


def segments(path):
    """Frames along a line of points (u, d): (length, frame) for each piece, u along it, d outwards (to the right of the walk)."""
    for a, b in zip(path[:-1], path[1:]):
        t = np.subtract(b, a); l = hypot(*t); yield l, m.at(a[0], -a[1], atan2(-t[1]/l, t[0]/l)/(pi/2))


CORNICE = [(-.45, 0), (0, 0), (.05, .02), (.05, .16), (.13, .22), (.13, .40)]
CROWN = [(.13, .76), (.46, .76), (.46, .84), (.52, .90), (.52, 1.02), (.60, 1.08), (.60, 1.18), (.0, 1.24), (-.40, 1.24)]


def cornice(path, z, closed=False, teeth=.42, s=1.):
    """A moulding, a row of hanging blocks, a crown."""
    f = lambda L: [(o*s, z + h*s) for o, h in L]; m.moulding(path, f(CORNICE + CROWN), closed, stone=2., even=.03)
    for l, fr in segments(list(path) + ([path[0]] if closed else [])):
        with fr:
            n = max(1, round(l/teeth/s)); u = (np.arange(n) + .5)*l/n; q.cuboids(np.stack([u, np.full(n, .28*s), np.full(n, z + .60*s)], 1), (.20*s, .30*s, .32*s), col=STONE*.97, sides='uUdz'); q.cuboids(np.stack([u, np.full(n, .22*s), np.full(n, z + .36*s)], 1), (.13*s, .18*s, .16*s), col=STONE*.95, sides='uUdz')


def panel(u0, u1, z0, z1, d, size=1., name='eight', edge=.09, strap=.032, deep=.035, col=None, frame=True, knob=0., middle=None):
    """A field of stars in a plain frame whose face is at d."""
    col = P() if col is None else col; o = [(u0 + edge, z0 + edge), (u1 - edge, z0 + edge), (u1 - edge, z1 - edge), (u0 + edge, z1 - edge)]
    if frame: carve.plate([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], [o], d - .11, d, bevel=0., tone=col, rim=.05 < d < .09, hole_prof=[(0, .035), (.022, .035), (.022, .012), (.034, 0)])
    girih.carve(girih.cells(o, size, name, middle), d - .035, strap, deep, tone=col, knob=knob)


def strip(u0, u1, z0, z1, d, row='stem', upright=False, col=None):
    """A flat band of leaves from the picture. Its height is one row, its length whole or half repeats."""
    col = P(1.12) if col is None else col; w, l = (u1 - u0, z1 - z0) if upright else (z1 - z0, u1 - u0); n = max(1, round(l/w/2))*2/8; v = BAND[row]/4; e = .004; a, b = v + e, v + .25 - e
    uv = [(0, b), (0, a), (n, a), (n, b)] if upright else [(0, a), (n, a), (n, b), (0, b)]; m.put('HeroCarve', [(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], [(0, 1, 0)]*4, [[0, 1, 2], [0, 2, 3]], uv, col)


def bead(p, d, r=.045, shut=True, col=None, ends=True):
    """A round moulding along a line in the wall."""
    carve.edge(p, [(-r, 0), (-r*.9, r*.6), (-r*.4, r), (r*.4, r), (r*.9, r*.6), (r, 0)], d, tone=P() if col is None else col, shut=shut, soft=.5, ends=ends)


def box(u0, u1, z0, z1): return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


# --- piers -----------------------------------------------------------------------------------------------------------------------------------
def capital(w, d, z, high, out, n=4, col=None):
    """Three stepped slabs over a fold of stone teeth."""
    col = P() if col is None else col; h = high*.5; q.loft([q.pleats(w, d, n, .02), q.pleats(w + out*1.2, d + out*1.2, n, .16*min(w, d)/1.3, .5)], [z, z + h], soft=.995, top=False, foot=True, col=col); q.stacked(w + out*1.2, d + out*1.2, [(0, z + h), (.05, z + h), (.05, z + h + high*.16), (.11, z + h + high*.20), (.11, z + h + high*.36), (.18, z + h + high*.40), (.18, z + high)], col=col, foot=True)


def leg(x, y, w, d, z0, zs, ztop, faces=(0, 1, 2, 3), base=.55, size=.86, plinth=.18, names='eight', band=.9):
    """A pier: foot, bundle of shafts, stepped head, and above it a block with a field of stars on each open face. zs: where the block starts."""
    with m.at(x, y):
        q.stacked(w + plinth*2, d + plinth*2, [(0, z0 - .3), (0, z0 + base*.62), (-.06, z0 + base*.70), (-.10, z0 + base)], col=P(1.02)); q.shaft(q.bundle(w*.98, d*.98, .19*min(w, d)), [(1.06, z0 + base), (1.06, z0 + base + .10), (1., z0 + base + .18), (1., zs - band - .12), (1.05, zs - band - .06), (1.05, zs - band)], col=P(1.02), soft=.75, top=False)
        capital(w*.96, d*.96, zs - band, band, .12, 4)
    block(x, y, w, d, zs, ztop, faces, size, names)


def block(x, y, w, d, z0, z1, faces, size=.95, name='eight', edge=.13):
    for f in range(4):
        a, b = (w, d) if f % 2 == 0 else (d, w); s, c = sin(f*pi/2), cos(f*pi/2)
        with m.at(x + s*b/2, y - c*b/2, f):
            if f in faces: panel(-a/2, a/2, z0, z1, 0., size, name, edge)
            else: flat(box(-a/2, a/2, z0, z1), 0.)


# --- arches ------------------------------------------------------------------------------------------------------------------------------------
def arch(u0, u1, zs, zc, ztop, thick, field='plain', lobes=.34, ring=.55, boss=True, high=None, foot=.42, back=True, narrow=.30, lift=0.):
    """A wall over an opening u0..u1 with a pointed, scalloped arch. zs: where the arch springs, zc: its tip, ztop: top of the wall. The front lies at d = 0.
    Below the arch, two small stepped brackets carry it."""
    uc, w = (u0 + u1)/2, u1 - u0 - 2*narrow; h = w/2; rise = min(zc - zs, high or h*1.22); sp = zc - rise; A = q.pointed(uc, w, None, sp, rise); S = q.scalloped(A, lobes, .085); col = P(1.02)
    hole = np.concatenate([[(uc - h, zs), (uc + h, zs)], S]); outer = [(u0, zs), (uc - h, zs), *[tuple(x) for x in S[::-1]], (uc + h, zs), (u1, zs), (u1, ztop), (u0, ztop)]
    V, F = carve.fill([np.array(outer)])
    for d, s, k in ((0., 1, 1.), (-thick, -1, .95)):
        if s < 0 and not back: continue
        m.put('HeroStone', np.stack([V[:, 0], np.full(len(V), d), V[:, 1]], 1), np.tile([0, s, 0.], (len(V), 1)), F, V/m.TILE, col*k)
    line = np.concatenate([[(uc + h, zs)], S, [(uc - h, zs)]]); q.soffit(line, -thick, 0., 'HeroField', P(1.1), uv=(1/3., 0., thick/3.), soft=.9); m.under([(u0, uc - h), (uc + h, u1)], -thick, 0., zs, tone=col*.8)
    for s in (-1, 1):                                                                # brackets
        with m.at(uc + s*(h + narrow/2 + .02), thick/2):
            for k in range(3): o = narrow*(1 - k*.24); q.stacked(o, thick*(.94 - .10*k), [(0, zs - .16*(k + 1)), (0, zs - .16*k - .03), (.02, zs - .16*k)], col=P(.98), top=False, foot=True)
    R0, R1 = q.offset(A, .15), q.offset(A, .13 + ring); l = np.hypot(*np.diff(A, axis=0).T).sum(); n = max(2, round(l/ring/2))*2/8/l; v = BAND['stem' if field == 'plain' else 'scroll']/4
    q.band(R0, R1, .035, 'HeroCarve', P(1.15), (n, v + .004, v + .246)); [bead(x, .0, .05, False) for x in (R0, R1)]
    top = zc + .13 + ring; r0 = uc - w/2 - .13 - ring
    if field == 'none': return A, sp
    # the frame round it, a band of leaves, and the fields beside the tip
    z1 = ztop - .06; a, b, e = u0 + .06, u1 - .06, .34; R9 = q.offset(A, .13 + ring + .06); R9 = R9[R9[:, 0] >= uc]; sb = max(sp, float(np.interp(b - e - uc, np.sort(R9[:, 0] - uc), R9[np.argsort(R9[:, 0]), 1]))) if b - e - uc < R9[:, 0].max() - uc else sp; strip(a, b, z1 - e, z1, .012, 'stem'); [strip(x, x + e, sb, z1 - e, .012, 'stem', True) for x in (a, b - e)]
    bead([(a + e, sb), (a + e, z1 - e), (b - e, z1 - e), (b - e, sb)], .0, .038, False)
    curve = q.offset(A, .13 + ring + .20); zt = z1 - e - .16; lo = sp + rise*.42; half = curve[:len(curve)//2 + 1]; half = half[half[:, 1] > lo]; gap = .46 if boss else .0
    if field == 'plain':
        for s in (-1, 1):
            g = np.array([(uc + (x - uc)*s, z) for x, z in half if x - uc > gap]); edge_ = uc + s*((b - a)/2 - e - .16)
            if len(g) < 3 or zt - g[-1][1] < .12: continue
            p = np.concatenate([g, [(uc + s*gap, zt), (edge_, zt), (edge_, g[0][1])]]); bead(p, 0., .045); c = p.mean(0); bead(c + (p - c)*.80, 0., .028)
    else:
        g = np.array([tuple(x) for x in q.offset(A, .13 + ring + .16) if x[1] > lo]); g = g[(g[:, 0] > a + e + .14) & (g[:, 0] < b - e - .14)]; p = np.concatenate([[(b - e - .14, g[0][1])], g, [(a + e + .14, g[-1][1])], [(a + e + .14, zt), (b - e - .14, zt)]]); girih.carve(girih.cells(p, 1.15, 'twelve'), .055, .035, .045, tone=P(1.03)); carve.edge(p, [(0, 0), (0, .07), (.07, .07), (.07, 0)], 0., tone=P(1.02))
    if boss:                                                                         # the eight-sided nut over the tip
        z = min(zc + .13 + ring*.62, zt - .05); o = [(uc + .50*cos(pi/8 + k*pi/4), z + .50*sin(pi/8 + k*pi/4)) for k in range(8)]; i = m.disc(uc, z, .20, 16); carve.plate(o, [i], .0, .16, bevel=.03, tone=P(1.03)); bead([(uc + (x - uc)*.70, z + (y - z)*.70) for x, y in o], .16, .03); m.put('HeroStone', [(x, .07, y) for x, y in i], [(0, 1, 0)]*16, [[0, t, t + 1] for t in range(1, 15)], np.array(i)/m.TILE, P(.95))
    return A, sp


# --- openings --------------------------------------------------------------------------------------------------------------------------------------
def wider(line, o=.012):
    """The hole in the wall: a little larger than the lining, but closed under the sill."""
    p = m.grow(line, o); p[:2, 1] = line[0][1] + .002; return [tuple(x) for x in p]


def tall(u, w, z0, z1, d=0., deep=.34, trim=.30, grid=(.36, .42), arch_='round', col=None, blind=False):
    """The opening of a tall window with a round or a pointed head: reveal, frame in the wall, dark wood, small panes. Returns the line that has to be left open in the wall."""
    h = w/2; line = m.arch(u, h, z0, z1 - h, 12) if arch_ == 'round' else [tuple(x) for x in q.pointed(u, w, z0, z1 - h*1.15, h*1.15, 10)]; L = np.array(line[1:] + line[:1])
    q.soffit(L, d - deep, d, col=P(.96)); m.under([(u - h, u + h)], d - deep, d + .06, z0, True, tone=P(.9)); A = np.array(line[1:] + [line[0]]); m.under([(u - h - trim, u - h), (u + h, u + h + trim)], d - .04, d + .07, z0, tone=P(.8)); m.under([(u - h, u + h)], d - .02, d + .06, z0 - .001, tone=P(.8)); q.soffit(q.offset(A, trim - .01)[::-1], d - .045, d, col=P(.9))
    for a, b, k in ((0., .10, .05), (.13, .20, .035), (.23, trim, .07)): q.band(q.offset(A, a), q.offset(A, b), d + k, col=P(1.02)); q.soffit(q.offset(A, a), d, d + k, col=P(.97)); q.soffit(q.offset(A, b)[::-1], d, d + k, col=P(.99))
    g = d - deep + .10; inner = m.shrink(line, .10); m.around(inner, [(0, -.09), (0, 0), (.105, 0)], g, 'HeroWood', skip_foot=False, tone=WOOD); m.put('HeroPane', [(x, g - .07, y) for x, y in inner], [(0, 1, 0)]*len(inner), [[0, t, t + 1] for t in range(1, len(inner) - 1)], glass(inner), (.85,)*3)
    p = np.array(inner); lo, hi = p.min(0), p.max(0)
    def across(ax, v):
        c = []
        for a, b in zip(p, np.roll(p, -1, 0)):
            if (a[ax] - v)*(b[ax] - v) <= 0 and a[ax] != b[ax]: c.append(a[1 - ax] + (v - a[ax])/(b[ax] - a[ax])*(b[1 - ax] - a[1 - ax]))
        return min(c), max(c)
    n = max(1, round((hi[0] - lo[0])/grid[0])); k = max(1, round((hi[1] - lo[1])/grid[1])); C, S = [], []
    for i in range(1, n): x = lo[0] + (hi[0] - lo[0])*i/n; a, b = across(0, x); C.append((x, g - .045, (a + b)/2)); S.append((.030, .05, b - a))
    for i in range(1, k): z = lo[1] + (hi[1] - lo[1])*i/k; a, b = across(1, z); C.append(((a + b)/2, g - .05, z)); S.append((b - a, .05, .026 if i % 4 else .075))
    if C: q.cuboids(C, np.array(S), 'HeroWood', WOOD*.8, sides='uUdzZ')
    return wider(line)


def glass(p):
    k = int(r_.integers(32)); p = np.array(p); lo, hi = p.min(0), p.max(0); s = np.clip((p - lo)/(hi - lo), .02, .98); return np.stack([(k % 8 + s[:, 0])/8, (k//8 + s[:, 1])/4], 1)


def lattice(u, w, z0, z1, d, size=.62, name='eight', arch_=True, trim=.42):
    """A slit closed by a pierced screen of stars, with stepped mouldings round it."""
    h = w/2; line = m.arch(u, h, z0, z1 - h, 12) if arch_ else box(u - h, u + h, z0, z1); A = np.array(line[1:] + [line[0]]); q.soffit(A, d - .30, d, col=P(.9)); m.under([(u - h, u + h)], d - .30, d, z0, True, tone=P(.9)); flat(line, d - .30, DARK)
    girih.fret(line, size, name, d - .16, d - .05, .05, tone=P(1.0), both=False); 
    q.soffit(q.offset(A, trim - .01)[::-1], d - .045, d, col=P(.9))
    for a, b, k in ((.0, .07, .05), (.14, .19, .07), (.24, .29, .09), (.34, trim, .06)): p = [tuple(x) for x in carve.inset(line, a)]; carve.edge(p, [(0, 0), (0, k), (b - a, k), (b - a, 0)], d, tone=P(1.02))
    return wider(line)


# --- edges of the terrace ---------------------------------------------------------------------------------------------------------------------------
def post(z, w=.62, high=1.12, col=None):
    q.stacked(w, w, [(.05, z - .05), (.05, z + .12), (0, z + .16), (0, z + high - .10), (.05, z + high - .06), (.05, z + high), (-w*.18, z + high + .05), (-w*.30, z + high + .20), (-w*.47, z + high + .30)], col=P(1.03) if col is None else col, cut=.10, foot=True)


def rail(path, z, step=3.1, ends=(True, True), high=.86, name='eight plain', size=.98):
    """A pierced balustrade between posts, on the edge of the terrace. path: points (u, d); it stands on that line."""
    for i, (l, fr) in enumerate(segments(path)):
        with fr:
            n = max(1, round(l/step)); w = l/n
            for k in range(n + 1):
                if (k < n or i == len(path) - 2) and (ends[0] or k or i) and (ends[1] or k < n):
                    with m.at(k*w, 0): post(z)
            for k in range(n):
                a, b = k*w + .28, (k + 1)*w - .28; girih.fret(box(a, b, z + .14, z + high - .10), size, name, -.09, .09, .075, tone=P(1.02), middle=((a + b)/2, z + .14 + (high - .24)/2)); m.box(a, b, -.15, .15, z - .02, z + .14, tone=P(1.02)[None]); m.box(a, b, -.16, .16, z + high - .10, z + high + .06, tone=P(1.05)[None])
                j = max(1, round((b - a)/.17)); teeth(a, b, z + high - .098, .13, j, .155)


def teeth(a, b, z, high, n, d=.16, col=None):
    """A row of small hanging pyramids under a ledge."""
    w = (b - a)/n; V, N = [], []; c = P(1.) if col is None else col
    for k in range(n):
        x = a + k*w; l, r, back, tip = (x, d, z), (x + w, d, z), (x + w/2, d - .12, z), (x + w/2, d - .05, z - high)
        V += [l, r, tip, l, back, tip, back, r, tip]; N += [(0, 1, -.3)]*3 + [(-1, -.5, -.3)]*3 + [(1, -.5, -.3)]*3
    m.put('HeroStone', V, N, np.arange(9*n).reshape(-1, 3), np.array(V)[:, [0, 2]]/m.TILE, c)


# --- minarets ------------------------------------------------------------------------------------------------------------------------------------------
def niches(r, z0, z1, n, out=.05, wide=.62, start=0., col=None):
    """A ring of blind pointed niches: a many-sided skin with an opening in each face, the ground a little behind."""
    col = P(1.03) if col is None else col; w = 2*r*sin(pi/n); a = r*cos(pi/n)
    def one():
        with m.at(0, -a): u = w*wide; h = z1 - z0; carve.plate(box(-w/2, w/2, z0, z1), [[tuple(x) for x in q.pointed(0, u, z0 + h*.12, z1 - h*.12 - u*.62, u*.62, 4)]], -out, 0., bevel=0., tone=col, rim=False)
    q.copies(one, [(0, 0, (start + k*tau/n)/(pi/2)) for k in range(n)]); g = -pi/2 + pi/n; q.turn([(r - out - .002, z0), (r - out - .002, z1)], n=n, start=g, col=col*.80, top=False); [q.turn(x, n=n, start=g, col=col, top=False) for x in ([(r - out - .06, z0 - .006), (r, z0 - .005)], [(r, z1 + .005), (r - out - .06, z1 + .006)])]


def balcony(z, r, out, rail_, col=None):
    """The walk of the muezzin: a flaring foot, a ring of stepped brackets with bows between them, a slab, a parapet with niches. z: top of the parapet; r: shaft; out: edge."""
    f = z - rail_; q.turn([(r + .02, f - 2.5), (r + .10, f - 2.42), (r + .10, f - 1.72), (r + .24, f - 1.60), (r + .24, f - 1.48), (r + .32, f - 1.30), (out*.80, f - .42), (out*.86, f - .34), (out*.86, f - .18), (out, f - .10), (out, f + .05), (out - .3, f + .056)], n=48, col=P(1.0), top=False); n = 8
    def bracket():
        with m.at(0, -r): [q.stacked(.42 - .04*k, .40, [(0, f - 1.52 + .30*k), (0, f - 1.26 + .30*k), (.04, f - 1.22 + .30*k)], 0, .22 + (out - r - .55)*(k + .5)/4, col=P(.99), foot=True) for k in range(4)]
    q.copies(bracket, [(0, 0, k*4/n) for k in range(n)]); w = np.linspace(0, tau/n, 11); V, N = [], []
    for k in range(n):                                                  # the bow that hangs between two brackets
        a = k*tau/n + w - pi/2; s = np.sin((w/(tau/n))*pi); ra = r + .55 + .16*s; up, lo = np.stack([ra*np.cos(a), ra*np.sin(a), np.full(11, f - .55)], 1), np.stack([(ra - .16)*np.cos(a), (ra - .16)*np.sin(a), f - 1.30 + .32*s], 1); e = np.stack([np.cos(a), np.sin(a), 0*a], 1); lo2, up2 = np.stack([(r + .1)*np.cos(a), (r + .1)*np.sin(a), lo[:, 2] + .03], 1), np.stack([(r + .1)*np.cos(a), (r + .1)*np.sin(a), up[:, 2] + .03], 1); u_ = np.tile(np.stack([a*r, 0*a], 1), (2, 1)); [m.put('HeroStone', np.concatenate([A_, B_]), np.tile(e*x_ + [0, 0, y_], (2, 1)), m.grid_faces(11, 2), u_, P(.96)) for A_, B_, x_, y_ in ((lo2, lo, .1, -1.), (lo, up, 1., -.4), (up, up2, .1, 1.))]
    niches(out, f + .05, z - .16, 30, .06); q.turn([(out - .15, z - .168), (out, z - .164), (out + .07, z - .12), (out + .07, z), (out - .16, z), (out - .16, f)], n=48, col=P(1.04), top=False); q.turn([(r - .1, f), (out - .1, f + .001)][::-1], n=32, col=P(.7), top=False)
    for k in range(6): a = k*tau/6 + .3; m.boxes([((out + .10)*cos(a), (out + .10)*sin(a), z + .08)], (.16, .16, .22), 'HeroPaint', IRON[None], 0.)


def screen(z, r, w=.95, h=1.5, turn=0.):
    """A small window with a carved grating in the shaft."""
    with m.at(0, 0, turn):
        with m.at(0, -(r + .05)): carve.plate(box(-w/2, w/2, z, z + h), [box(-w/2 + .14, w/2 - .14, z + .14, z + h - .14)], -.30, .03, bevel=.02, tone=P(1.02)); girih.fret(box(-w/2 + .14, w/2 - .14, z + .14, z + h - .14), .60, 'eight', -.12, -.02, .05, tone=P(1.), both=False); flat(box(-w/2 + .14, w/2 - .14, z + .14, z + h - .14), -.14, DARK); q.stacked(w + .20, .22, [(0, z - .10), (0, z)], 0, -.02, col=P(1.02), foot=True); q.stacked(w + .14, .2, [(0, z + h), (0, z + h + .10)], 0, -.02, col=P(1.02), foot=True)


def shafts(r0, r1, z0, z1, n=20, deep=.07, seed=1, end=.5):
    """A shaft of narrow round reeds under a row of small arches, plain at the top."""
    q.shaft(q.fluted(1., n, deep/r0, 6), [(r0, z0 - .1), (r0 + (r1 - r0)*.85, z1 - 1.45)], col=P(1.01), soft=.72, top=False); q.turn([(r1 - .2, z1 - 1.45), (r1 + .02, z1 - 1.45), (r1 + .02, z1 - end)], n=40, col=P(1.02), top=False, start=0.)


def minaret(front=True):
    """From the roof to the crescent, about its own axis. Heights are in the README."""
    Z1, Z2, Z3 = 41.8, 55.2, 63.6; R = [2.16, 2.04, 1.94, 1.86, 1.78]
    finestone.spun(0, 0, [(R[0] - (R[0] - R[1])*k/22, 22.7 + (Z1 - 10.6 + 1.2 - 22.7)*k/22) for k in range(23)], 0, look=look, seed=5, size=(.8, 1.2), bevel=.004, sink=.004); q.turn([(R[0] - .2, 22.398), (R[0] + .16, 22.4), (R[0] + .16, 22.75), (R[0] + .02, 22.95)], n=40, col=P(1.02), top=False); q.copies(lambda: tooth(R[0]), [(0, 0, k*4/18) for k in range(18)])
    z = Z1 - 9.4; r = R[1]
    for k in range(3): h = z + k*1.85; q.turn([(r, h - .05), (r + .09, h), (r + .09, h + .10), (r + .02, h + .16), (r + .09, h + .22), (r + .09, h + .32), (r + .01, h + .40), (r + .01, h + 1.85)], n=40, col=P(1. + .01*k), top=False)
    q.turn([(r - .05, z + 4.99), (r + .15, z + 5.0), (r + .15, z + 5.14), (r + .12, z + 5.19), (r - .05, z + 5.191)], n=40, col=P(1.), top=False); niches(r + .10, z + 5.18, Z1 - 3.6, 20, .05)
    balcony(Z1, r, 3.42, 1.30); shafts(R[2], R[2], Z1 - 1.3, Z2 - 3.6, end=.75); niches(R[2] + .10, Z2 - 4.45, Z2 - 3.6, 18, .05); balcony(Z2, R[2], 3.08, 1.22); shafts(R[3], R[3], Z2 - 1.2, Z3 - 3.5, end=.72); niches(R[3] + .10, Z3 - 4.3, Z3 - 3.5, 18, .05); balcony(Z3, R[3], 2.80, 1.15); shafts(R[4], R[4], Z3 - 1.1, Z3 + 5.2, deep=.10); top = Z3 + 4.7
    q.turn([(R[4] - .25, top - .02), (R[4] + .02, top - .02), (R[4] + .16, top + .1), (R[4] + .16, top + .30), (R[4] + .04, top + .36)], n=40, col=P(1.02), top=False); q.ribbed(0, 0, [(R[4] + .02, top + .3), (R[4] - .10, top + .95), (R[4]*.70, top + 1.75), (R[4]*.30, top + 2.22), (.10, top + 2.40)], 12, 10, 4, .16, .08, col=P(1.)); q.crescent(0, 0, top + 2.3, 75.3 - top - 2.3, .09)
    for zz, rr in ((26.6, R[0] - .02), (Z1 + 4.2, R[2]), (Z2 + 2.4, R[3])):
        for t in range(4): screen(zz, rr, .95 if zz < 30 else .80, 1.6 if zz < 30 else 1.25, t)


def tooth(r):
    with m.at(0, -r): q.cuboids([(0, .10, 22.86)], (.34, .22, .42), col=P(1.), sides='uUdzZ')


# --- domes ---------------------------------------------------------------------------------------------------------------------------------------------
def leaves(n, wide):
    """Dresses the field between two ribs with the carved picture: the picture covers 3 m, each field is shifted."""
    def f(i, U, W, R): s = r_.random(); return 'HeroField', np.stack([(U*tau*R[:, None]/n)/3. + s, W/3.], 2), P(1.12)
    return f


def smalldome(z0, z1, r, plain=True):
    """One of the four little domes on the corners of the roof: a drum with flat pointed niches, two rings, a smooth cap."""
    q.turn([(r, z0), (r, z1)], n=48, col=P(1.02), top=False)
    def one():
        with m.at(0, -r*cos(pi/12)): u = r*.44; a = q.pointed(0, u, z0 + .3, z1 - .75, u*.5, 5); bead([tuple(x) for x in a], .02, .05)
    q.copies(one, [(0, 0, k*4/12) for k in range(12)]); q.turn([(r, z1 - .3), (r + .14, z1 - .2), (r + .14, z1), (r + .05, z1 + .06), (r + .02, z1 + .55), (r + .12, z1 + .62), (r + .12, z1 + .80), (r*.98, z1 + .86)], n=48, col=P(1.03), top=False)
    q.turn(q.meridian([(r*.98, z1 + .8), (r*.93, z1 + 1.5), (r*.72, z1 + 2.35), (r*.40, z1 + 2.95), (.05, z1 + 3.2)], 14), n=48, col=P(1.05), top=False, soft=.7); q.bulb(0, 0, z1 + 3.05, .62, col=P(1.))
