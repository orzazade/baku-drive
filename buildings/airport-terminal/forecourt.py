"""The forecourt: where roads, islands, gardens and hedges lie, and the parts of it that stand up. ground.py writes the flat rest for the map.
Roads, gardens and kerbs after OpenStreetMap (ODbL), islands, crossings and planting after the photograph from the air (2018) and those from the pavement (2025). x to the right, y to the back."""
import numpy as np

# middles of the three roads before the front, from west to east
ROADS = [[(-107, -181), (-113, -170), (-115, -166), (-115, -157), (-115, -149), (-114, -140), (-109, -131), (-104, -124), (-98, -118), (-93, -115), (-88, -111), (-82, -109), (-74, -107), (-62, -106), (-33, -106), (10, -105), (46, -104), (85, -103), (95, -104), (102, -105), (108, -108), (116, -112), (122, -118), (128, -124), (132, -133), (134, -140), (136, -146), (136, -163), (132, -177), (126, -189)],
         [(-107, -181), (-110, -168), (-110, -161), (-109, -154), (-107, -147), (-104, -141), (-100, -136), (-96, -131), (-91, -127), (-85, -124), (-79, -122), (-71, -120), (-62, -120), (-33, -118), (11, -117), (53, -116), (86, -115), (97, -117), (105, -119), (112, -123), (119, -130), (125, -139), (129, -149), (131, -157), (130, -168), (128, -177), (121, -189)],
         [(-105, -179), (-104, -170), (-101, -158), (-98, -150), (-93, -144), (-88, -140), (-81, -136), (-74, -134), (-64, -132), (-48, -132), (-32, -132), (11, -130), (54, -129), (88, -128), (95, -129), (102, -131), (108, -135), (117, -142), (121, -148), (123, -155), (125, -161), (125, -167), (123, -178), (117, -188)]]
CROSS = (-33., 10.3, 53.); WAY = 8.           # the three zebra crossings: middle and width
NEAR, FAR = -101.0, -135.2                    # where they begin and end
END = -162.8                                  # the map takes ground up to 80 m before the house
GARDENS = {'west': [(-101.1, -85.2), (-106.3, -104.3), (-112.4, -134.4), (-107.9, -124.7), (-101.4, -117.1), (-92.1, -110.3), (-83.3, -106.), (-68.9, -103.1), (-66.7, -101.9), (-65., -100.2), (-65.9, -84.3), (-75., -84.5), (-74.9, -91.2), (-91., -91.8), (-91.1, -85.)],
           'east': [(131.8, -124.8), (127.8, -100.6), (126.2, -96.4), (120.3, -81.6), (119.2, -79.6), (113.4, -79.9), (113.5, -87.1), (94.9, -87.2), (95., -80.2), (87.9, -80.2), (86.7, -80.5), (86.2, -80.9), (84.1, -96.9), (84., -97.9), (84.5, -98.8), (85.2, -99.1), (93.5, -99.5), (100., -100.9), (109.3, -104.1), (116.8, -108.5), (123., -113.7), (127.5, -119.3)]}
STRIPS = {'west': [(-102.9, -80.7), (-106.4, -89.4), (-110.2, -98.8), (-112.8, -108.), (-114.8, -118.6), (-116.9, -137.), (-117.8, -152.6), (-117.1, END), (-120.6, END), (-125.2, -107.3), (-133.3, -88.8), (-135.7, -82.8), (-130.5, -83.2), (-117.8, -83.4)],
          'east': [(120.6, -73.5), (127.8, -89.4), (132.4, -105.8), (135.8, -123.2), (138.4, -143.5), (138.7, -160.1), (138.3, END), (143.4, END), (143.9, -146.3), (145.2, -104.), (149.9, -90.6), (155., -74.9), (150.2, -76.7), (141.5, -76.3), (126.4, -74.3)]}
TALL = {'west': [(-107.5, -83.8), (-114.5, -97.), (-118.6, -112.), (-120.3, -135.), (-119.6, END + 1)], 'east': [(127., -78.), (135., -92.), (138.8, -108.), (140.8, -135.), (141., END + 1)]}          # the high clipped hedge between the forecourt and the aprons
SIGNS = [(-88., -97.), (98., -94.)]
unit = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def even(P, step):
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(2, int(s[-1]/step))); return np.stack([np.interp(t, s, P[:, k]) for k in (0, 1)], 1)
def soft(P, n=7):
    """A line with its corners rounded."""
    Q = even(P, 1.); w = np.hanning(2*n + 3)[1:-1]; w /= w.sum(); A = np.vstack([2*Q[0] - Q[n:0:-1], Q, 2*Q[-1] - Q[-2:-n - 2:-1]]); return np.stack([np.convolve(A[:, k], w, 'valid') for k in (0, 1)], 1)
def strip(L, half):
    """The outline of a band along a line, half its width on each side."""
    n = unit(np.gradient(L, axis=0)); n = np.stack([-n[:, 1], n[:, 0]], 1)*np.broadcast_to(half, (len(L),))[:, None]; return np.vstack([L - n, (L + n)[::-1]])


def islands():
    """Name and outline of every kerbed island. Wide and paved on the curves, narrow before the front, open where people cross."""
    out = []; R = [soft(p) for p in ROADS]; gap = lambda x: min(abs(x - c) for c in CROSS) < WAY/2 + 1.6
    for k, (a, b) in enumerate(zip(R[:-1], R[1:])):
        mid = np.array([(p + b[np.argmin(np.linalg.norm(b - p, axis=1))])/2 for p in a]); apart = np.array([np.linalg.norm(b - p, axis=1).min() for p in a]); front = mid[:, 1] > (-127, -139)[k]; keep = (mid[:, 1] > END + 1.) & (apart > 5.6) & ~np.array([f and -40 < x < 60 and gap(x) for (x, _), f in zip(mid, front)]); i = 0
        away = np.clip(np.maximum(-46 - mid[:, 0], mid[:, 0] - 64)/16, 0, 1); half = np.minimum(.85 + 1.75*away*away*(3 - 2*away), np.maximum(apart/2 - 2.2, .5))
        while i < len(mid):
            if not keep[i]: i += 1; continue
            j = i
            while j < len(mid) and keep[j]: j += 1
            if j - i > 6: L = even(mid[i:j], 1.6); h = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, j - i), half[i:j]); e = np.minimum(np.arange(len(L)), np.arange(len(L))[::-1])*1.6; h = h*np.sqrt(np.clip(1 - (1 - np.minimum(e/h, 1))**2, .09, 1)); out.append((f'island {k + 1}', strip(L, h)))
            i = j
    return out


def crossings():
    """The white stripes, each one an outline of its own, left out where an island is."""
    return [[(c - WAY/2, y), (c + WAY/2, y), (c + WAY/2, y + .55), (c - WAY/2, y + .55)] for c in CROSS for y in np.arange(FAR, NEAR - .9 - abs(c - 53)*.012, 1.1)]


def planters():
    """Runs of planter boxes: one at the kerb beside the first crossing, one across the paving east of the bus tunnel (both seen in 2025)."""
    return [((17., kerb(17.) + 1.15), (30.8, kerb(30.8) + 1.15)), ((39.4, -87.2), (39.1, -96.9))]
kerb = lambda x: np.interp(x, (-61.6, 79.2), (-101.4, -99.2))


def inside(p, q):
    q = np.asarray(q, float); a, b = q, np.roll(q, -1, 0); m = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); return bool((m & (p[0] < (b[:, 0] - a[:, 0])*(p[1] - a[:, 1])/np.where(m, b[:, 1] - a[:, 1], 1.) + a[:, 0])).sum() % 2)
def off(p, q):
    q = np.asarray(q, float); a = q; d = np.roll(q, -1, 0) - q; s = np.clip(((p - a)*d).sum(1)/np.maximum((d*d).sum(1), 1e-9), 0, 1); return float(np.linalg.norm(p - a - s[:, None]*d, axis=1).min())


def planting():
    """(kind, x, y) of what grows in the two gardens: cypresses at the signs, wild shrubs close together, some small trees, pines behind."""
    r = np.random.default_rng(12); T = []; (wx, wy), (ex, ey) = SIGNS
    T += [('cypress', wx + x, wy + y) for x, y in ((-2.6, -4.6), (-1.1, -5.4), (.5, -5.), (2.1, -5.6), (3.5, -4.7), (5.2, -5.3), (-4.4, -5.2), (-10.5, -13.), (-13., -16.5))] + [('cypress', ex + x, ey + y) for x, y in ((4.4, 3.4), (7.2, 3.2), (8.6, 4.), (17.5, -6.), (19.6, -7.))]
    for g in ('west', 'east'):
        q = np.array(GARDENS[g]); lo, hi = q.min(0), q.max(0); got = [np.array(t[1:]) for t in T]; n = 0; sx, sy = SIGNS[g == 'east']
        for _ in range(4000):
            p = r.uniform(lo, hi)
            if not inside(p, q) or off(p, q) < 1.9 or any(np.linalg.norm(p - o) < 2.7 for o in got) or (abs(p[0] - sx) < 4.2 and -9 < p[1] - sy < 1.6): continue          # the sign stays free towards the road
            got.append(p); n += 1; back = p[1] > sy + 2.; T.append((r.choice(['bush', 'oleander', 'olive', 'tree', 'pine'], p=[.50, .30, .10, .05, .05]) if back else r.choice(['bush', 'oleander'], p=[.75, .25]), float(p[0]), float(p[1])))
            if n >= 62: break
    return T


# --- what stands up ----------------------------------------------------------------------------------------------------------------------------
def build():
    import mason, clipped, front
    from shell import flat, bars
    from curtain import lay
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    UP = np.array([0, 0, 1.]); KERB, PAVER, DARK = np.array([.44, .435, .42]), np.array([2.9, 2.85, 2.7]), np.array([.040, .043, .048]); clipped.MAT = 'HeroLawn'; rng = np.random.default_rng(8)
    def ring(q, top, wide=.16, foot=-3., tone=KERB):
        """A kerb round an outline: outer wall, flat top, inner wall."""
        q = np.asarray(q, float); a = front_sign(q); q = q if a > 0 else q[::-1]; t = unit(np.roll(q, -1, 0) - q); o = np.stack([t[:, 1], -t[:, 0]], 1); m = o + np.roll(o, 1, 0); m = m/np.maximum((m*o).sum(1), .5)[:, None]; i = q - m*wide; z = lambda p, h: np.column_stack([p, np.full(len(p), h)]); n = lambda p: np.roll(p, -1, 0); O = np.column_stack([o, np.zeros(len(o))]); C = (tone*(1 + rng.normal(0, .05, (len(q), 1))))
        flat('HeroWhite', np.stack([z(q, foot), z(n(q), foot), z(n(q), top), z(q, top)], 1), O, C); flat('HeroWhite', np.stack([z(q, top), z(n(q), top), z(n(i), top), z(i, top)], 1), UP, C*1.05); flat('HeroWhite', np.stack([z(n(i), foot), z(i, foot), z(i, top), z(n(i), top)], 1), -O, C*.8); return i
    def front_sign(q): r = np.roll(q, -1, 0); return (q[:, 0]*r[:, 1] - r[:, 0]*q[:, 1]).sum()
    def lid(q, z, mat, C, g=1.6):
        """A flat field inside an outline, with corners every g metres."""
        q = np.asarray(q, float); lo, hi = q.min(0), q.max(0); G = [p for p in np.stack(np.meshgrid(np.arange(lo[0] + .3, hi[0], g), np.arange(lo[1] + .3, hi[1], g)), -1).reshape(-1, 2) if inside(p, q) and off(p, q) > .4]; v, _, F, *_ = delaunay_2d_cdt([Vector(p) for p in [*q.tolist(), *map(list, G)]], [], [list(range(len(q)))], 1, 1e-5); v = np.array([p[:] for p in v]); lay(mat, np.column_stack([v, np.full(len(v), z)]), np.tile(UP, (len(v), 1)), np.array([f[:] for f in F]), np.full((len(v), 2), .03), np.clip(C*(1 + rng.normal(0, .05, (len(v), 1))), 0, 9))
    for _, q in islands(): i = ring(q, .13); lid(i, .115, 'HeroPave', PAVER)
    for g, q in GARDENS.items(): ring(q, .12)
    # hedges: clipped knee-high along the roads, higher than a man towards the aprons
    leaf = lambda v: np.array(v)*np.array([5.05, 3.03, 8.1])          # HeroLawn has a green picture: this takes it out again
    for g, L in TALL.items(): clipped.hedge([(*p, 0.) for p in soft(L)], 1.7, 2.3, leaf(clipped.HEDGE)*.75, 20, .27, .6, 2., 5)
    for L in (GARDENS['west'][3:9], GARDENS['east'][15:22]):
        L = soft(L, 3); n = unit(np.gradient(L, axis=0)); n = np.stack([-n[:, 1], n[:, 0]], 1); n = n if n[len(n)//2, 1] > 0 else -n; clipped.hedge([(*p, .02) for p in L + n*.95], .8, .62, leaf(clipped.HEDGE), 120, .095, .4, .6, 9)
    # planter boxes with a hedge in them, each a little out of line
    for k, (a, b) in enumerate(planters()):
        a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); t = (b - a)/l; v = np.array([-t[1], t[0]]); n = round(l/2.3); w = l/n
        for i in range(n):
            c = a + t*(i + .5)*w + v*rng.normal(0, .03); h, d = (w - .16)/2, .36; z0, z1 = front.TOP - .02, .74; box = lambda h, d: np.array([c - t*h - v*d, c + t*h - v*d, c + t*h + v*d, c - t*h + v*d]); f = lambda p, z: np.column_stack([p, np.full(4, z)]); B, I = box(h, d), box(h - .05, d - .05); B2, I2 = np.roll(B, -1, 0), np.roll(I, -1, 0); O = np.array([(*-v, 0), (*t, 0), (*v, 0), (*-t, 0)]); C = DARK*(1 + rng.normal(0, .08))
            flat('HeroFrame', np.stack([f(B, z0), f(B2, z0), f(B2, z1), f(B, z1)], 1), O, C); flat('HeroFrame', np.stack([f(B, z1), f(B2, z1), f(I2, z1), f(I, z1)], 1), UP, C*1.3); flat('HeroFrame', np.stack([f(I2, z1 - .1), f(I, z1 - .1), f(I, z1), f(I2, z1)], 1), -O, C*.7); flat('HeroLawn', f(I, z1 - .1)[None], UP, np.array([.30, .22, .16]))
            e = t*(h - .06); clipped.hedge([(*(c - e), z1 - .08), (*(c + v*rng.normal(0, .02)), z1 - .08), (*(c + e), z1 - .08)], .62, rng.uniform(.62, .74), leaf(clipped.HEDGE)*rng.uniform(.85, 1.15), 230, .068, .25, .0, i + 40*k + 90)
    # yellow signs on dark posts at the crossings, tall lamps on the islands
    for i, c in enumerate(CROSS):
        for s, y in ((-1, kerb(c) + .55), (1, -111.4), (-1, -124.)):
            p = np.array([c + s*(WAY/2 + 2.4), y + (c - 10)*.018, .1]); bars('HeroFrame', p[None] - UP*.6, p[None] + UP*2.5, np.array([0, -1., 0]), .09, .045, .045, DARK*1.5); bars('HeroLamp', p[None] + UP*2.5, p[None] + UP*3.15, np.array([0, -1., 0]), .62, .05, .05, np.array([.80, .52, .05]))
    for x, y in ((-70., -113.2), (-12., -111.6), (31., -110.6), (88., -109.3), (-92., -133.6), (108., -127.2)):
        a = np.linspace(0, 2*np.pi, 11); z = np.array([-1., 0., 9.5]); r = np.array([.13, .12, .07]); P = np.stack([np.stack([x + r_*np.cos(a), y + r_*np.sin(a), np.full(11, h)], 1) for r_, h in zip(r, z)]); N = np.broadcast_to(np.stack([np.cos(a), np.sin(a), 0*a], 1), P.shape); from shell import grid; grid('HeroFrame', P, N, np.array([.11, .115, .12])); A = np.array([[x - 1.1, y, 9.5]]); bars('HeroFrame', A, A + [2.2, 0, 0], UP, .16, .08, .08, np.array([.11, .115, .12])); [bars('HeroLamp', np.array([[x + k - .22, y, 9.36]]), np.array([[x + k + .22, y, 9.36]]), UP, .24, .05, .04, np.array([.82, .82, .78])) for k in (-.85, .85)]


def hull():
    import mason
    for a, b in planters(): a, b = np.array(a), np.array(b); n = unit(b - a); n = np.array([-n[1], n[0]])*.36; mason.hull_prism([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], -1., .95)
    for L in TALL.values():
        for a, b in zip(L[:-1], L[1:]): a, b = np.array(a), np.array(b); n = unit(b - a); n = np.array([-n[1], n[0]])*.6; mason.hull_prism([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], -1., 1.9)
