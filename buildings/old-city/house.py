"""Whole houses of the Old City on their outline: walls on every side, roof, coping, pilasters, rusticated corners, bays, skylights. Used by ../tower-square and later by the lanes."""
from lane import *
import lane as L

unit = lambda v: np.array(v, float)/np.linalg.norm(v)
def walls(P, z0, top, holes=None, seed=1, blind=(), low=.28, high=.36, length=(.4, .85), open_=(), **k):
    """Stone walls on an outline P (against the clock). holes: {side: [openings]}; blind: sides nobody comes near, laid plain; open_: sides that lie against another house, left out."""
    zs = fs.heights(z0, top, low, high, seed)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if i in open_: continue
        if i in blind and not (holes or {}).get(i): plain_wall(a, b, z0, top)
        else: ashlar(a, b, z0, top, (holes or {}).get(i, ()), seed=seed + i, zs=zs, length=length, **k)
        with side(a, b) as W:          # posts behind the corners, so that no look slips through the joint there
            for u, far in ((0., P[i - 1]), (W, P[(i + 2) % len(P)])):
                c, o = (np.array(a), np.array(b)) if u == 0. else (np.array(b), np.array(a)); e, f = unit(o - c), unit(np.array(far) - c); q = np.arctan2(abs(e[0]*f[1] - e[1]*f[0]), e@f); g = min(max(.045, .15/np.tan(q) + .05/np.sin(q)), W*.3); m.box(*((g, g + .25) if u == 0. else (W - g - .25, W - g)), -.15, -.045, z0 + .06, top - .03, tone=SAND*.6, bevel=0)

def town(P, base, floors, fronts, seed=1, top=None, foot=1.6, coat=None, belts=True, crown=.32, blind=(), open_=(), wood=1, plinth=.5):
    """A town house on outline P. floors: heights of the storeys. fronts: {side: [axis, ...]}, an axis is (u, [what stands on each storey]); what: None, ('win', w, h, rise, sill), ('pair', ...), ('shop', w, h, rise), ('door', w, h, rise),
    ('bay', w, h), ('balcony', w, h, rise). Returns the top of the wall."""
    z = [base]
    for f in floors: z.append(z[-1] + f)
    t = top or z[-1] + .75; H, after = {}, []
    for i, axes in fronts.items():
        H[i] = []
        for u, what in axes:
            for k, w in enumerate(what):
                if not w: continue
                kind, a = w[0], w[1:]; r = a[2] if len(a) > 2 else 0.; sill = a[3] if len(a) > 3 else .95
                if kind == 'win': H[i].append(win(u, z[k] + sill, a[0], a[1], r, wood=wood)); after.append((i, 's', u, z[k] + sill, a[0], a[1], r))
                if kind == 'pair':
                    for s in (-1, 1): H[i].append(win(u + s*(a[0]/2 + .14), z[k] + sill, a[0], a[1], r, wood=wood)); after.append((i, 's', u + s*(a[0]/2 + .14), z[k] + sill, a[0], a[1], r, .10))
                if kind == 'shop': H[i].append(shopwin(u, z[k] + .35, a[0], a[1], r, wood=2)); after.append((i, 's', u, z[k] + .35, a[0], a[1], r))
                if kind == 'door': H[i].append(door(u, z[k] + .12, a[0], a[1], r, wood=1)); after.append((i, 's', u, z[k] + .12, a[0], a[1], r))
                if kind == 'balcony': H[i].append(win(u, z[k] + .15, a[0], a[1], r, wood=wood, sill=False)); after += [(i, 's', u, z[k] + .15, a[0], a[1], r), (i, 'b', u, z[k] + .12, a[0])]
                if kind == 'bay': after.append((i, 'y', u, z[k] + .1, a[0], a[1]))
    walls(P, base - foot, t, H, seed=seed, blind=blind, open_=open_, **({} if coat is None else dict(coat=coat)))
    for i in fronts:
        with side(P[i], P[(i + 1) % len(P)]) as W:
            for a in after:
                if a[0] != i: continue
                if a[1] == 's': surround(*a[2:7], wide=a[7] if len(a) > 7 else .14, out=.04)
                if a[1] == 'b': balcony(a[2], a[3], a[4] + 1.0, .9)
                if a[1] == 'y': bay(a[2], a[3], a[4], a[5], .85, wood=wood)
    P2 = [p_ for i in sorted(fronts) for p_ in (P[i],)]; runs = []
    for i in sorted(fronts):
        if runs and runs[-1][-1] == i: runs[-1].append(i + 1)
        else: runs.append([i, i + 1])
    for r in runs:
        Q = [P[j % len(P)] for j in r]
        if belts:
            for k in range(1, len(floors)): belt(Q, z[k] - .16, out=.08, high=.2)
        cornice(Q, t - .52, out=crown, high=.42)
    roof(P, t, out=.08, high=.16); return t

def roof(P, top, down=.45, out=.10, high=.20, deep=.36, tone=None):
    """A flat roof behind a coping."""
    coping(P, top, out=out, high=high, deep=deep, closed=True, inner=top - down - .1); lid(P, top - down + .06, SAND*.85 if tone is None else tone)

def pilaster(u, z0, z1, w=.62, n=4, out=.07, tone=None):
    """A flat pier with upright flutes, a foot and a head."""
    t = SAND*.97 if tone is None else tone; m.box(u - w/2, u + w/2, -.02, out*.45, z0, z1, tone=t*.9, bevel=0); s = w/n
    for i in range(n): m.box(u - w/2 + s*i + s*.14, u - w/2 + s*(i + 1) - s*.14, 0, out, z0 + .2, z1 - .2, tone=t, bevel=.012)
    m.box(u - w/2 - .03, u + w/2 + .03, -.02, out + .03, z0 - .001, z0 + .19, tone=t, bevel=.01); m.box(u - w/2 - .03, u + w/2 + .03, -.02, out + .03, z1 - .19, z1 + .001, tone=t, bevel=.01)

def rustic(L_, z0, z1, w=.95, course=.33, ends=(1, 1), out=.05):
    """Heavy blocks with open joints at the ends of a wall."""
    n = max(1, round((z1 - z0)/course)); h = (z1 - z0)/n
    for i in range(n):
        q = w if i % 2 else w*.74
        if ends[0]: m.box(-out + .006, q, -.02, out, z0 + i*h + .014, z0 + (i + 1)*h - .014, tone=SAND*(.95 + .03*(i % 3)), bevel=.018)
        if ends[1]: m.box(L_ - q, L_ + out, -.02, out - .003, z0 + i*h + .017, z0 + (i + 1)*h - .017, tone=SAND*(.95 + .03*((i + 1) % 3)), bevel=.018)

def skylight(x, y, z, w, l, turn, h=.9):
    """A small glass roof over a stairwell."""
    a = np.array([cos(turn), sin(turn)]); b = np.array([-a[1], a[0]]); c = np.array([x, y], float); Q = [tuple(c - a*l/2 - b*w/2), tuple(c + a*l/2 - b*w/2), tuple(c + a*l/2 + b*w/2), tuple(c - a*l/2 + b*w/2)]
    for i in range(4):
        with side(Q[i], Q[(i + 1) % 4]) as W: m.box(-.04, W + .04, -.08, .04, z - .1, z + .35, mat='HeroPlain', tone=WHITE*.8, bevel=.01)
    E = [c - a*(l/2 - w*.3), c + a*(l/2 - w*.3)]; V = [(q[0], -q[1], z + .35) for q in Q] + [(q[0], -q[1], z + .35 + h) for q in E]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)):
        q = np.array([V[i] for i in f]); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; m.put('HeroPane', q, np.tile(n, (len(q), 1)), [(0, i, i + 1) for i in range(1, len(q) - 1)] if np.cross(q[1] - q[0], q[2] - q[0])@n > 0 else [(0, i + 1, i) for i in range(1, len(q) - 1)], np.array([(.01, .01), (.03, .01), (.03, .03), (.01, .03)])[:len(q)], (.55, .6, .65))
        for i in range(len(q)): m.tube([tuple(q[i]), tuple(q[(i + 1) % len(q)])], .025, 5, 'HeroPlain', WHITE*.7)

def tank(x, y, z): m.turned(x, -y, [(.002, z), (.55, z), (.55, z + 1.1), (.42, z + 1.22), (.12, z + 1.26), (.002, z + 1.27)], 16, flat_sides=False, mat='HeroPlain', tone=lin('5f7f95'))
def dish(x, y, z, turn): m.tube([(x, -y, z), (x, -y, z + .8)], .02, 5, 'HeroIron', STEEL); a = np.array([cos(turn), -sin(turn), .5]); a /= np.linalg.norm(a); c = np.array([x, -y, z + .85]); m.tube([tuple(c), tuple(c + a*.03)], .38, 14, 'HeroPlain', WHITE*.85)

def bay(u, z, w, h, deep=.9, wood=1, n=3, roofed=True, gay=True):
    """The glazed wooden balcony (shushaband) of the old houses: a panelled breast, small panes with a coloured row on top, a lean-to roof, carved brackets under it."""
    wd = WOODS[wood] if np.ndim(wood) == 0 else np.asarray(wood); a, b = u - w/2, u + w/2
    m.box(a, b, -.02, deep, z - .16, z, mat='HeroWood', tone=wd*.8, bevel=.01); m.box(a - .04, b + .04, -.02, deep + .04, z + h - .16, z + h, mat='HeroWood', tone=wd*.85, bevel=.012)
    for s in (a + .12, b - .12) + ((u,) if w > 2.6 else ()): m.solid([(s - .05, z - .16), (s - .05, z - .75), (s + .05, z - .75), (s + .05, z - .16)], .0, .12, mat='HeroWood', tone=wd*.8); m.tube([(s, .05, z - .72), (s, .28, z - .55), (s, .50, z - .30), (s, deep - .10, z - .18)], .055, 6, 'HeroWood', wd*.85)
    keep = [((a, deep), (b, deep), n), ((b, deep), (b, .0), 1), ((a, .0), (a, deep), 1)]; h1 = .92
    def face(p0, p1, k):
        p0, p1 = np.array(p0, float), np.array(p1, float); L_ = np.hypot(*(p1 - p0)); d = (p1 - p0)/L_; nrm = np.array([-d[1], d[0]]); cen = np.array([u, deep/2]); nrm = nrm if nrm@((p0 + p1)/2 - cen) > 0 else -nrm; ang = atan2(d[1], d[0]); at_ = lambda t, o, zz: (*(p0 + d*t + nrm*o), zz)
        def bx(t0, t1, o0, o1, z0, z1, tone, mat='HeroWood', bev=.006): c = p0 + d*(t0 + t1)/2 + nrm*(o0 + o1)/2; m.boxes([(c[0], c[1], (z0 + z1)/2)], (t1 - t0, o1 - o0, z1 - z0), mat, tone, bev, turn=ang)
        bx(0, L_, -.07, -.02, z, z + h1, wd*.95); bx(0, L_, -.08, .02, z + h1, z + h1 + .07, wd*1.1)
        for i in range(k):
            t0, t1 = L_*i/k + .10, L_*(i + 1)/k - .10; bx(t0, t1, -.03, .0, z + .12, z + h1 - .12, wd*1.15); bx(t0 + .06, t1 - .06, -.01, .012, z + .20, z + h1 - .20, wd*.9)
        q0 = z + h1 + .07; q1 = z + h - .16; mid = q1 - .42
        for i in range(k + 1): t = L_*i/k; bx(max(0, t - .045), min(L_, t + .045), -.08, .012, q0, q1, wd)
        for zz in (mid, q0 + (mid - q0)*.5): bx(0, L_, -.065, -.0, zz - .022, zz + .022, wd)
        for i in range(k*2): t = L_*(i + .5)/(k*2); (bx(t - .014, t + .014, -.06, -.008, q0, q1, wd, bev=0) if i % 1 == 0 else None)
        pts = [at_(0, -.045, q0), at_(L_, -.045, q0), at_(L_, -.045, q1), at_(0, -.045, q1)]; r = np.random.default_rng(int(abs(u*10 + z*100 + L_*7))); 
        for i in range(k):
            t0, t1 = L_*i/k, L_*(i + 1)/k; V = np.array([at_(t0, -.045, q0), at_(t1, -.045, q0), at_(t1, -.045, mid), at_(t0, -.045, mid)]); N = np.tile([nrm[0], nrm[1], 0.], (4, 1)); f = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(V[1] - V[0], V[2] - V[0])@N[0]; c = int(r.integers(0, 12)); x, y = (c % 8)/8, (c//8)/4; uv = np.array([(x + .004, y + .004), (x + .121, y + .004), (x + .121, y + .246), (x + .004, y + .246)]); m.put('HeroPane', V, N, f if g > 0 else f[:, ::-1], uv, (1., 1., 1.))
            for j in range(2):
                T0, T1 = t0 + (t1 - t0)*j/2, t0 + (t1 - t0)*(j + 1)/2; V = np.array([at_(T0, -.045, mid), at_(T1, -.045, mid), at_(T1, -.045, q1), at_(T0, -.045, q1)]); m.put('HeroPane', V, N, f if g > 0 else f[:, ::-1], np.array([(x + .06*j + .004, y + .17), (x + .06*j + .061, y + .17), (x + .06*j + .061, y + .246), (x + .06*j + .004, y + .246)]), (1., 1., 1.)) if not gay else m.put('HeroPlain', V, N, f if g > 0 else f[:, ::-1], V[:, :2], [lin('7a2a22'), lin('2f5a3c'), lin('2a4668'), lin('a5802c')][int(r.integers(0, 4))])
    for p0, p1, k in keep: face(p0, p1, k)
    m.flat([(a, z + .0), (b, z + .0), (b, z + h - .1), (a, z + h - .1)], .03, 'HeroDark', tuple(np.array(DARK)*2))
    if roofed: V = np.array([(a - .10, deep + .12, z + h), (b + .10, deep + .12, z + h), (b + .10, -.02, z + h + .34), (a - .10, -.02, z + h + .34)]); n_ = np.cross(V[1] - V[0], V[2] - V[0]); n_ = n_/np.linalg.norm(n_); up = n_[2] > 0; m.put('HeroIron', V, np.tile(n_ if up else -n_, (4, 1)), np.array([(0, 1, 2), (0, 2, 3)]) if up else np.array([(2, 1, 0), (3, 2, 0)]), V[:, :2], lin('5b5f5c')); [m.put('HeroIron', np.array(T_), np.tile([sx, 0., 0.], (3, 1)), np.array([(0, 1, 2)]) if (np.cross(np.array(T_[1]) - T_[0], np.array(T_[2]) - T_[0])[0] > 0) == (sx > 0) else np.array([(2, 1, 0)]), np.array(T_)[:, :2], lin('5b5f5c')) for sx, T_ in ((-1., [V[0], V[3], (a - .10, -.02, z + h)]), (1., [V[1], V[2], (b + .10, -.02, z + h)]))]
