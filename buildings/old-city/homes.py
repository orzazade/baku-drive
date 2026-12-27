"""Whole houses of the lanes from a short list: a box of stone or plaster on its plot with windows, doors, gates, glazed bays, wooden galleries, iron rails, pipes and all that hangs on such walls.
The front runs along x, its middle is the origin, z 0 is the street before the door, y goes to the back. `house(...)` lays one; ../lane-houses/family.py lists them, the named small buildings use it too.
Sides: 0 front, 1 right (seen from the lane), 2 back, 3 left. u runs along a side from its left end to its right end, seen from outside."""
from house import *
import house as H_, lane as L
PAINT = {k: np.array(lin(v)) for k, v in dict(brown='4b2c1c', dark='36221a', red='6e1f1c', wine='561c1c', blue='2f6880', green='2c5a3e', grey='6e706c', teak='7a4a26', pale='a89c86', white='c8c4b8', sea='58786e', ochre='8a6330').items()}
COATS = {k: np.array(lin(v)) for k, v in dict(white='c9c2b2', cream='c4b08c', pink='b8a48c', grey='9d968a', honey='b89a6a', sage='a8ab96', rose='b0a094', dirty='a39880').items()}
GAS = lin('a8903c'); ZINC = np.array(lin('8d8f8c')); RUST = np.array(lin('6a4632'))
wood_of = lambda c: PAINT[c] if isinstance(c, str) else np.asarray(c)

# --- openings: each gives an Opening for the wall; `u, z` is the foot ------------------------------------------------------------------------------------
def leaves_of(u, z0, z1, w, d, wd, n=2, style='panel', knob=True):
    """The leaves of a door between z0 and z1, face at depth d."""
    e = w/n
    for i in range(n):
        x0, x1 = u - w/2 + e*i + .006, u - w/2 + e*(i + 1) - .006; m.box(x0, x1, d - .03, d + .02, z0 + .015, z1, mat='HeroWood', tone=wd, bevel=.004); H = z1 - z0
        if style == 'panel':
            for a, b in ((.05, .26), (.30, .62), (.66, .96)):
                m.box(x0 + .08, x1 - .08, d + .015, d + .036, z0 + H*a, z0 + H*b, mat='HeroWood', tone=wd*1.12, bevel=.012); m.box(x0 + .14, x1 - .14, d + .03, d + .050, z0 + H*a + .06, z0 + H*b - .06, mat='HeroWood', tone=wd*.95, bevel=.012)
        if style == 'board':
            k = max(3, round((x1 - x0)/.14)); s = (x1 - x0)/k
            for j in range(k): m.box(x0 + s*j + .004, x0 + s*(j + 1) - .004, d + .015, d + .034, z0 + .02, z1 - .01, mat='HeroWood', tone=wd*(.94 + .05*((j*7 + i) % 4)), bevel=.004)
            for z in (z0 + H*.16, z0 + H*.52, z0 + H*.86):
                m.box(x0 + .02, x1 - .02, d + .03, d + .044, z - .035, z + .035, mat='HeroIron', tone=BLACK, bevel=.002); us = np.linspace(x0 + .08, x1 - .08, 6); m.boxes([(q, d + .05, z) for q in us], (.03, .02, .03), 'HeroIron', BLACK, .004)
        if style == 'metal': m.box(x0 + .05, x1 - .05, d + .015, d + .027, z0 + .10, z1 - .08, mat='HeroWood', tone=wd*1.06, bevel=.006)
        if style == 'studs':
            for z in np.arange(z0 + .16, z1 - .08, .19): m.boxes([(q, d + .03, z) for q in np.linspace(x0 + .10, x1 - .10, 4)], (.045, .03, .045), 'HeroIron', lin('4a3a28'), .008)
        if knob: q = u + (-.07 if i == 0 and n == 2 else .07 if n == 2 else w*.36); m.tube([(q + .04*sin(t), d + .062, z0 + 1.10 + .04*cos(t)) for t in np.linspace(0, tau, 11)], .008, 5, 'HeroIron', lin('6b5a30')); m.box(q - .03, q + .03, d + .015, d + .055, z0 + .93, z0 + 1.03, mat='HeroIron', tone=lin('6b5a30'), bevel=.004)
def lattice(u, z0, z1, w, d, tone=BLACK, step=.17, mat='HeroIron', t=.012):
    """A crossed grille (diamonds) in a straight field."""
    for s in (-1, 1):
        for c in np.arange(-(z1 - z0), w, step):
            a, b = max(c, 0), min(c + z1 - z0, w)
            if b - a < .03: continue
            y = lambda q: z0 + (q - c); x = lambda q: (u - w/2 + q) if s > 0 else (u + w/2 - q); m.tube([(x(a), d, y(a)), ((x(a) + x(b))/2, d, (y(a) + y(b))/2), (x(b), d, y(b))], t, 4, mat, tone)
def leafdoor(u, z, w, h, rise=0., paint='brown', style='panel', fan=.24, n=2, deep=.24, steps=1, light='pane'):
    """A door: leaves, a light above them (pane, lattice or none), a sill of stone. The street lies at z 0, the sill at z."""
    wd = wood_of(paint); poly = segment(u, w, z, z + h, rise); top = z + min(h*(1 - fan), h - rise - .13) if fan else z + h - (0. if rise < .01 else rise + .13)
    def f(o):
        reveal(o, deep + .12, foot=True); m.flat([tuple(q) for q in m.grow(poly, .09)], -deep - .10, 'HeroDark', DARK); a = u - w/2; b = u + w/2
        for x0, x1 in ((a + .001, a + .06), (b - .06, b - .001)): m.box(x0, x1, -deep - .05, -deep + .045, z + .012, top, mat='HeroWood', tone=wd*.9, bevel=.005)
        leaves_of(u, z, top, w - .12, -deep, wd, n, style)
        if fan or rise > .01:
            m.box(a + .001, b - .001, -deep - .05, -deep + .06, top - .001, top + .07, mat='HeroWood', tone=wd*.95, bevel=.006); q = segment(u, w, top + .07, z + h, rise)
            if light == 'none': m.flat([tuple(v) for v in q], -deep, 'HeroWood', wd*.9)
            else:
                m.window(q, -deep + .01, (.5,) if rise < w*.4 else (.3, .7), (), frame=.05, wood=wd, kind=[0, 1, 5])
                if light == 'lattice': lattice(u, top + .09, z + h - max(.03, rise*.62), w - .10 - rise*.5, -deep + .05)
                if light == 'rays' and rise > w*.4:
                    for t in np.linspace(.25, pi - .25, 7): m.tube([(u + .07*cos(t), -deep + .04, top + .09 + .07*sin(t)), (u + w*.25*cos(t), -deep + .04, top + .09 + w*.25*sin(t)), (u + (w/2 - .05)*cos(t), -deep + .04, top + .09 + (w/2 - .08)*sin(t))], .012, 4, 'HeroWood', wd)
        m.box(a - .10, b + .10, -deep, .10, z - .16, z + .010, tone=PALE*.86, bevel=.012)
    return Opening(u, z, w, h, f, poly)
def bars_on(u, z, w, h, rise=0., belly=0., step=.14, tone=BLACK, d=.03):
    """A grille before a window; belly: how far its lower half swells into the lane."""
    n = max(3, round((w + .1)/step)); a = u - w/2 - .03; top = z + h - rise*.5 + .02
    out = lambda t: d + belly*sin(min(t*2.1, 1.)*pi)*(1 if t < .48 else .0)
    for i in range(n + 1):
        x = a + (w + .06)*i/n
        if belly: m.tube([(x, d, z - .04), (x, d + belly*.75, z + h*.08), (x, d + belly, z + h*.2), (x, d + belly*.7, z + h*.36), (x, d, z + h*.5), (x, d, top)], .0085, 4, 'HeroIron', tone)
        else: m.boxes([(x, d, (z - .04 + top)/2)], (.015, .015, top - z + .04), 'HeroIron', tone, 0)
    for zz in ((z + .0, z + h*.52, z + h*.76, top - .03) if belly else (z + .0, z + h*.34, z + h*.67, top - .03)): m.box(a - .02, a + w + .08, d - .012, d + .008, zz - .009, zz + .009, mat='HeroIron', tone=tone, bevel=0)
    for x in (a, a + w + .06):
        for zz in (z + .02, top - .05): m.box(x - .012, x + .012, -.06, d, zz - .012, zz + .012, mat='HeroIron', tone=tone, bevel=0)
def screen(u, z, w, h, rise=0., deep=.13, cell=.17):
    """A window closed with a lattice of stone (Kichik Gala 18): round-cornered holes in a slab."""
    poly = segment(u, w, z, z + h, rise)
    def f(o):
        reveal(o, deep + .12); m.flat([tuple(q) for q in m.grow(poly, .06)], -deep - .10, 'HeroDark', DARK); a, b = u - w/2, u + w/2; n = max(2, round(w/cell)); k = max(3, round(h/cell)); e, g = w/n, h/k
        for i in range(n + 1): x = a + e*i; m.box(max(a, x - .028), min(b, x + .028), -deep - .05, -deep + .02, z, z + h - (rise*.9 if i in (0, n) else rise*.3 if i in (1, n - 1) else .01), tone=PALE*.93, bevel=0)
        for j in range(k + 1): y = z + g*j; m.box(a, b, -deep - .045, -deep + .016, max(z, y - .028), min(z + h - .02, y + .028), tone=PALE*.93, bevel=0) if y < z + h - rise*.9 else None
        for i in range(n):
            for j in range(k):
                x, y = a + e*(i + .5), z + g*(j + .5)
                if y > z + h - rise*.9: continue
                for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)): X, Y = x + sx*(e/2 - .026), y + sy*(g/2 - .026); q = [(X, Y), (X - sx*.045, Y), (X, Y - sy*.045)]; m.solid(q if m.area(q) > 0 else q[::-1], -deep - .04, -deep + .012, tone=PALE*.93)
    return Opening(u, z, w, h, f, poly)
def blind(u, z, w, h, rise=0., deep=.12):
    """An opening that was walled up."""
    poly = segment(u, w, z, z + h, rise)
    def f(o): reveal(o, deep + .02); m.flat([tuple(q) for q in m.grow(poly, .03)], -deep, 'HeroStone', SAND*.8)
    return Opening(u, z, w, h, f, poly)

# --- what stands out from the wall -----------------------------------------------------------------------------------------------------------------
def steps(u, w, z, n, deep=.30, tone=None):
    """Stone steps before a door whose sill lies at z over the street; they go down into slopes."""
    for i in range(n): m.box(u - w/2 - .02*i, u + w/2 + .02*i, -.02, deep*(i + 1), z - (i + 1)*z/n - (.0 if i < n - 1 else 1.2), z - i*z/n - .004, tone=(PALE*.8 if tone is None else tone)*(1 - .03*i), bevel=.014)
def round_balcony(u, z, w, deep=.95, plants=True, seed=1):
    """A plastered slab with a bow front and a rail that swells, full of pots (Mirza Mansur)."""
    R = (w*w/4 + (deep*.75)**2)/(2*deep*.75); a = np.arcsin(min(.999, w/2/R)); Q = [(u - w/2, 0.)] + [(u + R*sin(t), deep - R + R*cos(t)) for t in np.linspace(-a, a, 13)] + [(u + w/2, 0.)]
    N = len(Q)
    for z0, z1, g in ((z - .10, z, 1.), (z - .20, z - .10, .93), (z - .34, z - .20, .78)):
        P = [(u + (x - u)*g, d*g) for x, d in Q]; rings = np.array([[(x, d, zz) for x, d in P] for zz in (z0, z1)])
        for i in range(N - 1):
            V = np.array([rings[0, i], rings[0, i + 1], rings[1, i + 1], rings[1, i]]); t = V[1] - V[0]; n_ = np.array([-t[1], t[0], 0.]); n_ = n_/np.linalg.norm(n_); n_ = n_ if n_@(V[0] - [u, 0, z0]) > 0 else -n_; f = np.array([(0, 1, 2), (0, 2, 3)]); g_ = np.cross(V[1] - V[0], V[2] - V[0])@n_; m.put('HeroCoat', V, np.tile(n_, (4, 1)), f if g_ > 0 else f[:, ::-1], V[:, [0, 2]], COATS['dirty'])
        for zz, s in ((z1, 1.), (z0, -1.)):
            V = np.array([(u, 0., zz)] + [(x, d, zz) for x, d in P]); f = np.array([(0, i + 1, i) for i in range(1, N)]); g_ = np.cross(V[f[4][1]] - V[f[4][0]], V[f[4][2]] - V[f[4][0]])[2]*s; m.put('HeroCoat', V, np.tile([0, 0, s], (N + 1, 1)), f if g_ > 0 else f[:, ::-1], V[:, :2], COATS['dirty']*(.95 if s > 0 else .8))
    rail = [(x*.985 + u*.015, max(d - .05, .02), z) for x, d in Q]; bars(rail, .92, True, step=.13)
    if plants: hanging([(x, d - .16) for x, d in Q[2:-2]], z, seed)
def green(P, N, size, rng, *a):
    """Leaves on points of this wall (u, d, z)."""
    o, eu, ed = m.here[-1]; A = np.array([eu, ed, [0, 0, 1.]]); leaves(o + P@A, N@A, size, rng, *a)
def hanging(Q, z, seed=1, n=70):
    """Pots in a row with plants that lean over a rail; Q: (u, d)."""
    rng = np.random.default_rng(seed)
    for i, (x, d) in enumerate(Q):
        if rng.random() < .25: continue
        m.turned(x, d, [(.06, z), (.085, z + .14), (.095, z + .15), (.095, z + .17), (.02, z + .165)], 10, flat_sides=False, mat='HeroPlain', tone=[CLAY, WHITE*.6, CLAY*.8][i % 3]); P = np.c_[rng.normal(x, .10, n), rng.normal(d, .09, n), z + .20 + np.abs(rng.normal(0, .15, n))]; N = rng.normal(0, 1, (n, 3)) + [0, .5, .6]; green(P, N/np.linalg.norm(N, axis=1)[:, None], .055, rng)
        if i % 2: q = P[rng.integers(0, n, 7)] + [0, .02, .05]; green(q, N[:7]/np.linalg.norm(N[:7], axis=1)[:, None], .05, rng, np.array([lin(['b03a34', 'c9738a', 'd0b040'][i % 3])]))
def stone_balcony(u, z, w, deep=1.0, high=.9, iron=False):
    """A slab of stone on two scrolled brackets with a pierced or an iron parapet."""
    m.box(u - w/2, u + w/2, -.02, deep, z - .16, z, tone=PALE*.95, bevel=.015); m.box(u - w/2 + .05, u + w/2 - .05, -.02, deep - .06, z - .27, z - .158, tone=SAND*.95, bevel=.015)
    for s in (-1, 1): x = u + s*(w/2 - .28); m.solid([(x - .11, z - .26), (x - .11, z - .80), (x + .11, z - .80), (x + .11, z - .26)], -.02, .20, tone=SAND*.95, bevel=.02); m.box(x - .11, x + .11, .19, deep*.52, z - .56, z - .262, tone=SAND*.95, bevel=.03); m.box(x - .10, x + .10, deep*.5, deep*.82, z - .42, z - .262, tone=SAND*.95, bevel=.03)
    if iron: bars([(u - w/2 + .05, .02, z), (u - w/2 + .05, deep - .06, z), (u + w/2 - .05, deep - .06, z), (u + w/2 - .05, .02, z)], high, True); return
    for up_, (a, b) in enumerate((((u - w/2 + .06, deep - .07), (u + w/2 - .06, deep - .07)), ((u - w/2 + .06, .0), (u - w/2 + .06, deep - .07)), ((u + w/2 - .06, .0), (u + w/2 - .06, deep - .07)))):
        a, b = np.array(a), np.array(b); l = np.hypot(*(b - a)); n = max(1, round(l/.34)); t = atan2(*(b - a)[::-1]); c = (a + b)/2; g = .008*(up_ > 0); m.boxes([(c[0], c[1], z + .05 - g), (c[0], c[1], z + high - .05 - g)], (l + .10 - 2*g, .12, .11), 'HeroStone', PALE*.95, .012, turn=t)
        for i in range(n + 1 - (up_ > 0)): q = a + (b - a)*i/n; m.boxes([(q[0], q[1], z + high/2)], (.10, .10, high - .18), 'HeroStone', PALE*.93, .01)
        for i in range(n):
            for s in (-1, 1): p0, p1 = a + (b - a)*i/n, a + (b - a)*(i + 1)/n; (p0, p1) = (p0, p1) if s > 0 else (p1, p0); m.tube([(*p0, z + .10), (*(p0 + p1)/2, z + high/2), (*p1, z + high - .10)], .026, 5, 'HeroStone', PALE*.93)
def gallery(u, z, w, h, deep=1.15, paint='brown', roof=True, lattice_top=True, turned=True, brackets=True):
    """An open wooden balcony with posts, a balustrade, crossed laths under the eaves and a lean-to roof (Asaf Zeynalli 7)."""
    wd = wood_of(paint); a, b = u - w/2, u + w/2; n = max(2, round(w/1.25)); X = lambda x0, x1, d0, d1, z0, z1, t=1., bv=.008: m.box(x0, x1, d0, d1, z0, z1, mat='HeroWood', tone=wd*t, bevel=bv)
    X(a, b, -.02, deep, z - .14, z - .001, .9); X(a - .04, b + .04, -.02, deep + .04, z - .20, z - .135, .75)
    if brackets:
        for x in np.linspace(a + .15, b - .15, max(2, round(w/1.6))): X(x - .05, x + .05, -.02, .10, z - .95, z - .20, .8); m.tube([(x, .05, z - .88), (x, .35, z - .62), (x, deep - .12, z - .24)], .045, 5, 'HeroWood', wd*.8)
    posts = [(x, deep - .06) for x in np.linspace(a + .06, b - .06, n + 1)] + [(a + .06, .06), (b - .06, .06)]
    for x, d in posts: X(x - .05, x + .05, d - .05, d + .05, z, z + h, 1.)
    for (x0, d0), (x1, d1) in [(posts[i], posts[i + 1]) for i in range(n)] + [(posts[0], posts[n + 1]), (posts[n], posts[n + 2])]:
        q0, q1 = np.array((x0, d0)), np.array((x1, d1)); l = np.hypot(*(q1 - q0)); t = atan2(*(q1 - q0)[::-1]); c = (q0 + q1)/2; k = max(3, round(l/.13)); bx = lambda s, zz, g=1.: m.boxes([(c[0], c[1], zz)], (l - .09, *s), 'HeroWood', wd*g, .005, turn=t)
        bx((.07, .06), z + .93, 1.1); bx((.05, .05), z + .10); bx((.06, .08), z + h - .04)
        for i in range(k):
            q = q0 + (q1 - q0)*(i + .5)/k
            if turned: m.turned(q[0], q[1], [(.016, z + .12), (.030, z + .22), (.018, z + .34), (.026, z + .55), (.015, z + .72), (.028, z + .84), (.016, z + .90)], 6, flat_sides=False, mat='HeroWood', tone=wd*1.05)
            else: m.boxes([(q[0], q[1], z + .51)], (.03, .03, .80), 'HeroWood', wd*1.05, 0)
        if lattice_top:
            zt = z + h - .62; bx((.045, .045), zt)
            for s in (1, -1):
                for i in np.arange(-.54, l - .09, .13):
                    e0, e1 = max(i, 0), min(i + .54, l - .09)
                    if e1 - e0 < .05: continue
                    p0, p1 = (q0 + (q1 - q0)*(.045 + (e if s > 0 else l - .09 - e))/l for e in (e0, e1)); m.tube([(*p0, zt + .02 + (e0 - i)), (*(p0 + p1)/2, zt + .02 + ((e0 + e1)/2 - i)), (*p1, zt + .02 + (e1 - i))], .009, 4, 'HeroWood', wd*1.05)
        else:
            for s, q in ((1, q0), (-1, q1)): e = (q1 - q0)/l*s; m.tube([(*(q + e*.05), z + h - .55), (*(q + e*.16), z + h - .25), (*(q + e*.42), z + h - .07)], .025, 5, 'HeroWood', wd)
    X(a - .02, b + .02, -.02, deep + .02, z + h, z + h + .09, .85)
    if roof: leanto(a - .15, b + .15, deep + .22, z + h + .09, .42)
def leanto(a, b, d, z, high=.35, tone=None):
    """A sloping tin roof against the wall with closed ends and an underside."""
    t = (.16, .145, .13) if tone is None else tone; m.box(a, b, d - .06, d, z - .03, z + .035, mat='HeroIron', tone=t, bevel=.004); s = [(-.02, z), (d - .03, z), (d - .03, z + .03), (-.02, z + high)]
    n = max(2, round((b - a)/.5)); xs = np.linspace(a, b, n + 1)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        V = np.array([(x0, d, z + .034), (x1, d, z + .034), (x1, -.02, z + high), (x0, -.02, z + high)]); n_ = np.cross(V[1] - V[0], V[2] - V[0]); n_ = n_/np.linalg.norm(n_); f = np.array([(0, 1, 2), (0, 2, 3)]); up = n_[2] > 0; m.put('HeroIron', V, np.tile(n_ if up else -n_, (4, 1)), f if up else f[:, ::-1], V[:, :2], t)
        m.tube([(x1, d, z + .045), (x1, d/2, z + high/2 + .03), (x1, -.0, z + high + .012)], .014, 4, 'HeroIron', t)
    for x, s_ in ((a, -1.), (b, 1.)):
        V = np.array([(x, -.02, z), (x, d, z), (x, d, z + .034), (x, -.02, z + high)]); f = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(V[1] - V[0], V[2] - V[0])[0]*s_; m.put('HeroIron', V, np.tile([s_, 0, 0], (4, 1)), f if g > 0 else f[:, ::-1], V[:, 1:], t)
    V = np.array([(a, -.02, z), (b, -.02, z), (b, d, z), (a, d, z)]); f = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(V[1] - V[0], V[2] - V[0])[2]; m.put('HeroIron', V, np.tile([0, 0, -1.], (4, 1)), f if g < 0 else f[:, ::-1], V[:, :2], np.array(t)*.7)
def awning(u, z, w, deep=.9, paint='wine'):
    """A small cloth or tin roof over a door."""
    leanto(u - w/2, u + w/2, deep, z, .34, tuple(wood_of(paint)))
    for s in (-1, 1): x = u + s*(w/2 - .05); m.tube([(x, 0, z - .45), (x, deep*.5, z - .2), (x, deep - .08, z - .01)], .014, 5, 'HeroIron', BLACK)
def meter(u, z, w=.36, h=.5, tone=None): t = ZINC if tone is None else tone; m.box(u - w/2, u + w/2, -.01, .16, z, z + h, mat='HeroPlain', tone=t, bevel=.01); m.box(u - w/2 + .03, u + w/2 - .03, .155, .172, z + .03, z + h - .03, mat='HeroPlain', tone=t*1.08, bevel=.004); m.tube([(u, .05, z - 1.1), (u, .05, z - .5), (u, .05, z)], .016, 6, 'HeroPlain', t*.9)
def gas(u0, u1, z, down=(), tone=GAS):
    """The gas pipe that runs along every wall, with a drop to each kitchen."""
    m.tube([(u0, .075, z), ((u0 + u1)/2, .078, z - .01), (u1, .075, z)], .021, 7, 'HeroPlain', tone)
    for u in np.arange(u0 + .4, u1 - .1, 1.7): m.box(u - .012, u + .012, -.01, .07, z - .02, z + .008, mat='HeroIron', tone=BLACK, bevel=0)
    for u, zz in down: m.tube([(u, .075, z), (u, .075, (z + zz)/2), (u, .075, zz)], .015, 6, 'HeroPlain', tone); m.box(u - .03, u + .03, .04, .11, zz - .04, zz + .04, mat='HeroPlain', tone=lin('9a2a20'), bevel=.006)
def cable(u0, u1, z, sag=.05, d=.03): U = np.linspace(u0, u1, 9); m.tube([(u, d, z - sag*sin(pi*i/8)) for i, u in enumerate(U)], .009, 4, 'HeroIron', BLACK)
def washing(u0, u1, z, d=.55, seed=1):
    """A line with washing on two arms before a wall."""
    rng = np.random.default_rng(seed); C = [lin(c) for c in ('c9c6bd', 'b9c4cc', '8a3b3b', '3d5a7a', 'c8b98a', '6e7f6a', 'c9c6bd')]
    for u in (u0, u1): m.box(u - .015, u + .015, -.01, d + .05, z - .015, z + .015, mat='HeroIron', tone=STEEL, bevel=0)
    for dd in (d, d*.55): m.tube([(u0, dd, z), ((u0 + u1)/2, dd, z - .05), (u1, dd, z)], .004, 4, 'HeroIron', STEEL)
    u = u0 + .12
    while u < u1 - .3:
        w, h = rng.uniform(.28, .62), rng.uniform(.35, .85); w = min(w, u1 - .08 - u); dd = d if rng.random() < .6 else d*.55; n = 5; q = np.linspace(0, 1, n); V = np.array([[(u + w*t, dd + .025*sin(t*9 + u*5)*(1 - v), z - .03 - h*(1 - v)) for t in q] for v in (0, .5, 1)]).reshape(-1, 3); f = np.array([(r*n + i, r*n + i + 1, r*n + i + 1 + n, r*n + i + n) for r in range(2) for i in range(n - 1)]); t_ = C[int(rng.integers(0, 7))]
        for s in (1, -1): W = V + [0, .004*s, 0]; F = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); g = np.cross(W[F[0][1]] - W[F[0][0]], W[F[0][2]] - W[F[0][0]])[1]*s; m.put('HeroPlain', W, np.tile([0, s, 0.], (len(W), 1)), F if g > 0 else F[:, ::-1], W[:, [0, 2]], t_)
        u += w + rng.uniform(.04, .25)
def patch(u, z, w, h, seed=1, tone=None, mat='HeroStone', d=None):
    """A field where the plaster has gone or the wall was mended: an uneven outline, a hair before the wall."""
    d = (.032 if L.JOINT[0] > .01 else .014) if d is None else d; rng = np.random.default_rng(seed); n = 26; t = np.linspace(0, tau, n, endpoint=False); r = 1 + .13*np.sin(2*t + rng.uniform(0, 6)) + .10*np.sin(3*t + rng.uniform(0, 6)) + .06*np.sin(7*t + rng.uniform(0, 6)) + rng.normal(0, .025, n); c, e = np.cos(t), np.sin(t); q = [(u + w/2*np.sign(a)*abs(a)**.7*k, z + h/2*np.sign(b)*abs(b)**.7*k) for a, b, k in zip(c, e, r)]; c_ = SAND*.62 if tone is None else tone; m.put(mat, [(u, d, z)] + [(a, d, b) for a, b in q], [(0, 1, 0)]*(n + 1), [(0, i + 1, (i + 1) % n + 1) for i in range(n)], [(u/1.2, z/1.2)] + [(a/1.2, b/1.2) for a, b in q], c_)
def board(u, z, w, h, tone='brown', d=.10):
    """A shop board without a name."""
    m.box(u - w/2, u + w/2, -.01, d, z, z + h, mat='HeroWood', tone=wood_of(tone), bevel=.01); m.box(u - w/2 + .04, u + w/2 - .04, d - .005, d + .012, z + .04, z + h - .04, mat='HeroWood', tone=wood_of(tone)*1.25, bevel=.004)
def spout(u, z, long=.55, tone=None):
    """A gutter of stone or tin that throws the rain into the lane."""
    t = PALE*.8 if tone is None else tone; m.box(u - .09, u + .09, -.10, long, z - .05, z, tone=t, bevel=.008); [m.box(u + s*.075 - .02, u + s*.075 + .02, -.10, long, z - .002, z + .08, tone=t, bevel=.006) for s in (-1, 1)]
def quoins(P, i, z0, z1, w=.55, course=.34, out=.057, tone=None):
    """Smooth stones up the corner between side i - 1 and side i."""
    n = max(1, round((z1 - z0)/course)); h = (z1 - z0)/n; t = PALE if tone is None else tone
    for s, (a, b) in ((0, (P[i], P[(i + 1) % len(P)])), (1, (P[i - 1], P[i]))):
        with side(a, b) as W:
            for k in range(n): q = w if (k + s) % 2 else w*.62; x = (-out + .015, q) if s == 0 else (W - q, W + out - .015); m.box(*x, -.02, out - .007*s, z0 + k*h + .006 + .005*s, z0 + (k + 1)*h - .006 - .005*s, tone=t*(.95 + .03*((k*3 + s) % 3)), bevel=.008)
def rustic_bands(P, i, z0, z1, holes, course=.42):
    """Deep level joints over a whole front: the stone between them stands forward."""
    with side(P[i], P[(i + 1) % len(P)]) as W:
        for z in np.arange(z0 + course, z1 - .1, course):
            cut = sorted((o.u - o.w/2 - .20, o.u + o.w/2 + .20) for o in holes if o.z0 - .15 < z < o.z0 + o.h + .30); x = .02
            for a, b in cut + [(W - .02, W)]:
                if a - x > .1: m.box(x, a, -.01, .012, z - .02, z + .02, mat='HeroDark', tone=tuple(np.array(SAND)*.22), bevel=0)
                x = max(x, b)

# --- the roof, seen from the towers ---------------------------------------------------------------------------------------------------------------------
def on_roof(W, D, z, what, seed=1):
    """what: hut, tank, dish, line, rail, vine, chimneys, table. z: the floor of the roof."""
    rng = np.random.default_rng(seed); s = lambda t: rng.uniform(-1, 1)*t; hut = None
    if 'hut' in what:
        x, y, w, d, h = s(W*.18), D*.66, min(2.6, W*.42), min(2.4, D*.32), 2.2; hut = (x, y); Q = [(x - w/2, y - d/2), (x + w/2, y - d/2), (x + w/2, y + d/2), (x - w/2, y + d/2)]
        for i in range(4):
            with side(Q[i], Q[(i + 1) % 4]) as L_: m.flat([(0, z - .05), (L_, z - .05), (L_, z + h), (0, z + h)], 0., 'HeroCoat', COATS['dirty'])
        with side(Q[0], Q[1]) as L_: m.box(L_*.3, L_*.3 + .85, -.02, .03, z, z + 1.95, mat='HeroWood', tone=PAINT['grey'], bevel=.01)
        m.boxes([(x, -y, z + h + .05)], (w + .3, d + .3, .10), 'HeroIron', (.17, .15, .14), .01)
    if 'tank' in what: x, y = s(W*.3), D*.80; m.turned(x, -y, [(.50, z + .45), (.52, z + .5), (.52, z + 1.35), (.46, z + 1.45), (.12, z + 1.5), (.002, z + 1.5)], 14, flat_sides=False, mat='HeroPlain', tone=[lin('4a6a86'), ZINC*.8, lin('3a3f42')][seed % 3]); m.boxes([(x + a*.35, -y + b*.35, z + .22) for a in (-1, 1) for b in (-1, 1)], (.06, .06, .5), 'HeroIron', BLACK, 0); m.boxes([(x, -y, z + .435)], (.95, .95, .05), 'HeroIron', BLACK, 0)
    if 'dish' in what:
        x, y = W*.5 - .5, -D*.30; m.tube([(x, y, z), (x, y, z + .5), (x, y, z + .95)], .025, 6, 'HeroIron', STEEL); c, t = np.array([x, y + .08, z + 1.05]), np.linspace(0, tau, 13)[:-1]; ax = unit([.35, .8, .45]); e1 = unit(np.cross(ax, [0, 0, 1])); e2 = np.cross(e1, ax)
        for sg in (1, -1): V = np.array([c - ax*.08] + [c + (e1*cos(q) + e2*sin(q))*.42 + ax*.05 for q in t]) - ax*.006*(1 - sg); f = np.array([(0, i + 1, (i + 1) % 12 + 1) for i in range(12)]); g = np.cross(V[1] - V[0], V[2] - V[0])@ax*sg; m.put('HeroPlain', V, np.tile(ax*sg, (13, 1)), f if g > 0 else f[:, ::-1], V[:, :2], WHITE*.8)
        m.tube([c + e2*-.40, c + ax*.25 - e2*.2, c + ax*.42], .01, 4, 'HeroIron', STEEL)
    if 'chimneys' in what:
        for k in range(2): x, y = (-1)**k*W*.32, D*(.45 + .3*k); m.boxes([(x, -y, z + .55)], (.45, .45, 1.2), 'HeroStone', SAND*.8, .01); m.boxes([(x, -y, z + 1.2)], (.58, .58, .10), 'HeroStone', PALE*.8, .01)
    if 'line' in what:
        y = D*.42
        for x in (-W*.36, W*.36): m.tube([(x, -y, z), (x, -y, z + 1.), (x, -y, z + 2.)], .02, 6, 'HeroIron', STEEL)
        with side((-W*.36, y), (W*.36, y)) as L_: washing(.05, L_ - .05, z + 1.95, .06, seed)
    if 'table' in what:
        x, y = -W*.22, -D*.3; m.turned(x, y, [(.22, z), (.03, z + .04), (.03, z + .70), (.40, z + .71), (.40, z + .74), (.002, z + .745)], 12, flat_sides=False, mat='HeroWood', tone=PAINT['teak'])
        for q in (0, 2.1, 4.2): m.boxes([(x + .7*cos(q), y + .7*sin(q), z + .23)], (.38, .38, .46), 'HeroWood', PAINT['dark'], .01)

# --- a whole house -------------------------------------------------------------------------------------------------------------------------------------
def house(W, D, floors, sides, seed=1, base=.15, foot=2.6, stone='smooth', coat=None, mix=None, parapet=.55, crown=.28, belts=(1,), socle=.55, length=(.42, .95), low=.29, high=.37, corners=False, bands=False, roof=('hut',), rail=None, roof_tone=None, trim=True):
    """floors: heights. sides: {side: [(kind, u or share of the length, storey, options), ...]}. coat: name of a plaster or None for cut stone; mix: {side or storey 'low'}: what differs. Returns the height of the coping."""
    P = [(-W/2, 0.), (W/2, 0.), (W/2, float(D)), (-W/2, float(D))]; Z = [base]; foot_tone = np.array((.36, .33, .29))*.62 if coat else SAND*.74
    for f in floors: Z.append(Z[-1] + f)
    top = Z[-1] + parapet; HO = {i: [] for i in range(4)}; late = {i: [] for i in range(4)}; LEN = (W, D, W, D)
    for i, E in sides.items():
        for e in E:
            kind, u, k = e[:3]; o = dict(e[3]) if len(e) > 3 else {}; u = u*LEN[i] if 0 < u < 1 else (LEN[i] + u if u < 0 else u); z = Z[k] if isinstance(k, int) else k; c = o.get('paint', 'brown'); fr = o.get('frame', trim)
            w, h, r = o.get('w', .95), o.get('h', 1.65), o.get('rise', 0.)
            if kind in ('win', 'low'):
                s = o.get('sill', .85); HO[i].append(win(u, z + s, w, h, r, wood=wood_of(c), cols=o.get('cols', (.5,)), bars=o.get('bars', (.70,)))); late[i].append(('frame', u, z + s, w, h, r, fr, o))
            if kind == 'pair':
                s = o.get('sill', .85)
                for q in (-1, 1): HO[i].append(win(u + q*(w/2 + .19), z + s, w, h, r, wood=wood_of(c))); late[i].append(('frame', u + q*(w/2 + .19), z + s, w, h, r, .11 if fr else fr, o))
            if kind == 'screen': s = o.get('sill', .85); HO[i].append(screen(u, z + s, w, h, r)); late[i].append(('frame', u, z + s, w, h, r, fr, o))
            if kind == 'blind': s = o.get('sill', .85); HO[i].append(blind(u, z + s, w, h, r)); late[i].append(('frame', u, z + s, w, h, r, fr, o))
            if kind in ('door', 'gate'):
                g = kind == 'gate'; w, h = o.get('w', 2.3 if g else 1.05), o.get('h', 2.75 if g else 2.45); up_ = o.get('up', .05 if g else base); n = o.get('steps', 0 if up_ < .12 else max(1, round(up_/.17)))
                HO[i].append(leafdoor(u, up_, w, h, r, c, o.get('style', 'board' if g else 'panel'), o.get('fan', .0 if g else .22), o.get('n', 2), steps=n, light=o.get('light', 'pane'))); late[i].append(('frame', u, up_, w, h, r, fr, {**o, 'foot': True})); late[i].append(('steps', u, w + .35, up_, n)) if n else None
                if 'awning' in o: late[i].append(('awning', u, up_ + h + .28, w + .7, o['awning']))
            if kind == 'shop':
                w, h = o.get('w', 1.5), o.get('h', 2.35); s = o.get('sill', .30); HO[i].append(shopwin(u, z + s, w, h, r, wood=wood_of(c))); late[i].append(('frame', u, z + s, w, h, r, fr, o))
            if kind in ('balcony', 'round', 'stone', 'gallery'):
                h = o.get('h', 2.3); HO[i].append(win(u, z + .12, w, h, r, wood=wood_of(c), sill=False)); late[i].append(('frame', u, z + .12, w, h, r, fr, {**o, 'foot': True})); late[i].append((kind, u, z + .08, o))
            if kind == 'bay': late[i].append(('bay', u, z + o.get('lift', .1), o))
            if kind == 'extra': late[i].append(('extra', u, z, o))
    kinds = {i: (mix or {}).get(i, 'coat' if coat else stone) for i in range(4)}
    for i in range(4):
        q = kinds[i]; L.JOINT[:] = (.012, .015) if q == 'rough' else (.004, .006); walls(P, -foot, top, HO, seed=seed + 7*i, open_=[j for j in range(4) if j != i], length=length, low=low, high=high, **(dict(coat=COATS[coat]) if q == 'coat' else dict(kind=q)))
    see = sorted(sides)
    for i in range(4):
        with side(P[i], P[(i + 1) % 4]) as Lq:
            if socle and i in see:           # a foot of larger stones that stands forward, open at the doors
                x = -.038 if (i - 1) % 4 in see else .006; end = Lq + (.038 if (i + 1) % 4 in see else -.006); gaps = sorted((h_.u - h_.w/2 - .14, h_.u + h_.w/2 + .14) for h_ in HO[i] if h_.z0 < socle + base - .02)
                for a, b in gaps + [(end, end + 1)]:
                    if a - x > .06:
                        n = max(1, round((a - x)/.85)); e = np.linspace(x, a, n + 1); e[1:-1] += np.random.default_rng(seed + int(a*9)).uniform(-.22, .22, n - 1)
                        for e0, e1 in zip(e[:-1], e[1:]): m.box(e0 + .003, e1 - .003, -.03, .05, -foot, socle + base - .006*(i % 2), tone=foot_tone*(.94 + .05*((n + int(e0*7)) % 3)), bevel=.012)
                    x = max(x, b)
            for a in late[i]:
                if a[0] == 'frame':
                    _, u, z, w, h, r, fr, o = a
                    if fr: surround(u, z, w, h, r, wide=.13 if fr is True else fr, out=.045, hood=o.get('hood'), tone=PALE*.98)
                    if o.get('grille'): bars_on(u, z, w, h, r, belly={'belly': .20}.get(o['grille'], 0.)) if o['grille'] != 'cross' else (lattice(u, z + .02, z + h - r*.6, w, .02, step=.21), m.box(u - w/2 - .02, u + w/2 + .02, .01, .03, z - .01, z + .02, mat='HeroIron', tone=BLACK, bevel=0))
                    if o.get('pots'): hanging([(q, .07) for q in np.arange(u - w/2 + .1, u + w/2, .24)], z + .012, int(u*10) + 3, 40)
                if a[0] == 'steps': steps(*a[1:])
                if a[0] == 'awning': awning(a[1], a[2], a[3], .85, a[4])
                if a[0] == 'balcony': o = a[3]; balcony(a[1], a[2], o.get('wide', o.get('w', .95) + 1.0), o.get('deep', .9)); hanging([(a[1] + q, .72) for q in np.linspace(-.6, .6, 5)], a[2], int(a[1]*9) + 5) if o.get('pots') else None
                if a[0] == 'round': round_balcony(a[1], a[2], a[3].get('wide', 2.3), a[3].get('deep', .95), a[3].get('pots', True), int(a[1]*10) + 1)
                if a[0] == 'stone': stone_balcony(a[1], a[2], a[3].get('wide', 2.2), a[3].get('deep', 1.), iron=a[3].get('iron', False))
                if a[0] == 'gallery': o = a[3]; gallery(a[1], a[2], o.get('wide', 3.2), o.get('high', 2.55), o.get('deep', 1.15), o.get('wood', 'brown'), o.get('roof', True), o.get('lattice', True), o.get('turned', True), o.get('brackets', True))
                if a[0] == 'bay': o = a[3]; bay(a[1], a[2], o.get('wide', 2.6), o.get('high', 2.75), o.get('deep', .95), wood=wood_of(o.get('paint', 'brown')), n=o.get('n', max(2, round(o.get('wide', 2.6)/.85))), roofed=o.get('roof', True), gay=o.get('gay', False))
                if a[0] == 'extra':
                    _, u, z, o = a; f, *q = o['do']; dc = q[3] if f == 'carpet' and len(q) > 3 else .05; {'ac': lambda: aircon(u, z), 'lamp': lambda: lamp_wall(u, z), 'meter': lambda: meter(u, z, *q), 'pipe': lambda: pipe(u, z, *q), 'gas': lambda: gas(u, q[0], z, *q[1:]), 'cable': lambda: cable(u, q[0], z), 'wash': lambda: washing(u, q[0], z, *q[1:]), 'patch': lambda: patch(u, z, *q), 'board': lambda: board(u, z, *q), 'spout': lambda: spout(u, z), 'vine': lambda: vine(u, u + q[0], z, z + q[1], .05, *q[2:]), 'carpet': lambda: carpet([(u - q[0]/2, dc + .01, z), (u + q[0]/2, dc + .01, z), (u + q[0]/2, dc, z + q[1]), (u - q[0]/2, dc, z + q[1])], q[2])}[f]()
    if coat and not corners:          # the rounded plaster of the edges
        for i in range(4):
            with side(P[i], P[(i + 1) % 4]) as Lq: m.box(-.008, .05, -.04, .008, -foot, top - .16, mat='HeroCoat', tone=COATS[coat], bevel=.004)
    if corners:
        for i in (0, 1) + ((2, 3) if len(see) > 3 else ()): quoins(P, i, socle + base + .02, top - .5)
    if bands: rustic_bands(P, 0, socle + base, Z[1] - .1, HO[0])
    runs = []
    for i in see:
        if runs and runs[-1][-1] == i: runs[-1].append(i + 1)
        else: runs.append([i, i + 1])
    if len(see) == 4: runs = [[0, 1, 2, 3, 4]]
    for r in runs:
        Q = [np.array(P[j % 4], float) for j in r]; shut = len(see) == 4; Q = Q[:-1] if shut else Q
        if not shut: Q[0], Q[-1] = Q[0] + unit(Q[1] - Q[0])*.016, Q[-1] + unit(Q[-2] - Q[-1])*.016          # its ends must not lie in the face of the side wall
        for k in belts: belt(Q, Z[k] - .18, out=.08, high=.2, closed=shut)
        if crown: cornice(Q, top - .48, out=crown, high=.40, closed=shut, teeth=crown > .25)
    H_.roof(P, top, out=.07, high=.15, tone=roof_tone); on_roof(W, D, top - .40, roof, seed)
    if rail:
        q = [(P[j % 4][0]*(1 - .12/W*2) , P[j % 4][1] + (.12 if P[j % 4][1] < 1 else -.12), top) for j in ([*see, see[-1] + 1] if len(see) < 4 else [0, 1, 2, 3, 4])]; bars(q, .75, False, step=.16) if rail == 'iron' else None
    return top
def shell(W, D, top, low=(), foot=2.6):
    """The plain hull: the box of the house. low: (x0, x1, y0, y1, z0, z1) of what stands out below 2.4 m."""
    m.hull_prism([(-W/2, 0.), (W/2, 0.), (W/2, float(D)), (-W/2, float(D))], -foot, top)
    for b in low: m.hull_box(*b)
