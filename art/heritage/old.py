"""What the old houses share, on top of art/north/kit.py and art/places/stone.py: arches with real depth, walls round holes, mouldings
that run round a plan with proper corners, sash windows, balusters, tiled roofs, a foot that goes 3 m into the ground."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import sites                                          # ours first: kit.py asks for `sites` too
sys.path.append(str(here.parent/'north'))
import kit
from kit import *
kit.here = workshop.root = here = Path(__file__).resolve().parent    # `import *` brought theirs: models and pictures of this folder stay here
FOOT = -3.
def clean_face(k, *p):
    """Corners that fall together are one corner; what is left without an area is no face."""
    p = [tuple(a) for i, a in enumerate(p) if dist(a, p[i - 1]) > .0015]
    if len(p) > 2 and sum(((Vector(p[i]) - Vector(p[0])).cross(Vector(p[i + 1]) - Vector(p[0])) for i in range(1, len(p) - 1)), Vector((0, 0, 0))).length > 2e-5: type(m).face(m, k, *p)
m.face = clean_face

def contour(x, z, w, h, kind='flat', d=0., n=8, q=2., rise=None):
    """An opening seen from the front, against the clock from its lower left corner; `d` wider all round but for the sill.
    flat, round (half circle), point (two arcs, radius q times the half width), seg (a flat arc of `rise`)."""
    a = w/2; lo = [(x - a - d, z), (x + a + d, z)]
    if kind == 'flat': return lo + [(x + a + d, z + h + d), (x - a - d, z + h + d)]
    if kind == 'round':
        s = z + h - a; return lo + [(x + (a + d)*cos(pi*i/n), s + (a + d)*sin(pi*i/n)) for i in range(n + 1)]
    if kind == 'tudor':                               # broken shoulders and a straight low point, as over many Baku windows
        r = rise or w*.42; s = z + h - r; return lo + [(x + a + d, s), (x + .66*a + .85*d, s + .66*r + .7*d), (x, s + r + 1.12*d), (x - .66*a - .85*d, s + .66*r + .7*d), (x - a - d, s)]
    if kind == 'seg': rise = rise or w*.14; R = (a*a + rise*rise)/(2*rise); c = z + h - R; e = asin(min(1, a/R)); r = R + d; return lo + [(x + r*sin(e - 2*e*i/n)*(a + d)/(r*sin(e)), c + r*cos(e - 2*e*i/n)) for i in range(n + 1)]
    R = a*q; s = z + h - sqrt(R*R - (R - a)**2); k = n//2; e = acos((R - a)/(R + d))
    right = [(x + a - R + (R + d)*cos(e*i/k), s + (R + d)*sin(e*i/k)) for i in range(k + 1)]
    return lo + right + [(2*x - u, v) for u, v in right[-2::-1]]

def plate(k, ring, y=0.): m.face(k, *[(u, y, v) for u, v in ring])
def rim(k, outer, inner, y):
    """The flat ring between two contours at depth y."""
    for i in range(len(outer)):
        p, q, a, b = outer[i - 1], outer[i], inner[i], inner[i - 1]
        if abs(p[1] - b[1]) + abs(q[1] - a[1]) > .002 or abs(p[0] - q[0]) < .001: m.face(k, *[(u, y, v) for u, v in (p, q, a, b)])
def jamb(k, ring, y0, y1, out=False):
    """Walls of an opening from depth y0 back to y1; `out`: the outer side of something that stands forward."""
    for p, q in zip(ring, ring[1:] + ring[:1]):
        if dist(p, q) < .002: continue
        f = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]; m.face(k, *(f[::-1] if out else f))
def sunk(k, orders, fill, *shape, **more):
    """An opening that steps back: orders = [(wider by, depth), ...], the last one holds `fill` (None: open, a function: called with the depth)."""
    r = [contour(*shape, d=d, **more) for d, _ in orders]
    for i in range(1, len(orders)):
        jamb(k, r[i - 1], orders[i - 1][1], orders[i][1])
        if abs(orders[i][0] - orders[i - 1][0]) > .002: rim(k, r[i - 1], r[i], orders[i][1])
    if callable(fill): fill(orders[-1][1])
    elif fill: plate(fill, r[-1], orders[-1][1])
def hood(k, d0, d1, out, *shape, y=0., foot=None, **more):
    """A moulding round an opening that stands `out` forward, open at the sill."""
    a, b = contour(*shape, d=d0, **more)[1:], contour(*shape, d=d1, **more)[1:]; a.append(contour(*shape, d=d0, **more)[0]); b.append(contour(*shape, d=d1, **more)[0])
    if foot is not None: a[0] = (a[0][0], foot); b[0] = (b[0][0], foot); a[-1] = (a[-1][0], foot); b[-1] = (b[-1][0], foot)
    for p, q, r, s in zip(b, b[1:], a[1:], a):
        m.face(k, *[(u, y - out, v) for u, v in (p, q, r, s)])
        m.face(k, (q[0], y - out, q[1]), (p[0], y - out, p[1]), (p[0], y, p[1]), (q[0], y, q[1])); m.face(k, (s[0], y - out, s[1]), (r[0], y - out, r[1]), (r[0], y, r[1]), (s[0], y, s[1]))
    for p, s, f in ((b[0], a[0], 1), (b[-1], a[-1], 0)):
        g = [(s[0], y - out, s[1]), (p[0], y - out, p[1]), (p[0], y, p[1]), (s[0], y, s[1])]; m.face(k, *(g[::-1] if f else g))

def wall(k, ring, holes=(), y=0.):
    """A flat wall seen from the front with openings left out."""
    rings = [[Vector((u, v, 0)) for u, v in r] for r in (ring, *holes)]; v = sum(rings, [])
    if len(ring) == 4 and not holes: plate(k, ring, y); return
    area = lambda r: abs(winding([(p.x, p.y) for p in r]))/2; want, got = area(rings[0]) - sum(area(r) for r in rings[1:]), 0.
    for t in tessellate_polygon(rings):
        a, b, c = (v[i] for i in t); s = (b - a).cross(c - a).z; got += abs(s)/2
        if abs(s) < 1e-6: continue
        if s < 0: b, c = c, b
        m.face(k, *[(p.x, y, p.y) for p in (a, b, c)])
    assert abs(got - want) < .02 + .001*want, ('a hole is walled up', k, got, want, ring[0], len(holes))
def bay(k, x0, x1, z0, z1, ops=(), y=0.):
    """One storey of a wall. ops: (orders, fill, shape, more) for `sunk`."""
    holes = sorted((contour(*s, d=o[0][0], **e) for o, f, s, e in ops), key=lambda h: min(u for u, v in h)); x, group = x0, []
    for i, h in enumerate(holes):                     # one piece of wall for each window: many holes at once can go wrong
        group.append(h); r = max(u for g in group for u, v in g); l = min(u for u, v in holes[i + 1]) if i + 1 < len(holes) else None
        if l is not None and l < r + .004: continue
        t = x1 if l is None else (r + l)/2; wall(k, [(x, z0), (t, z0), (t, z1), (x, z1)], group, y); x, group = t, []
    if not holes: wall(k, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], (), y)
    for o, f, s, e in ops: sunk(k, [(d, y + t) for d, t in o], f, *s, **e)

def sash(x, z, w, h, kind='flat', trim='43241c', pane=glass, bars=1, cross=(.66,), e=.07, **more):
    """A window or glass door in its opening; use as `fill`."""
    def fill(y):
        p, q = contour(x, z, w, h, kind, **more), contour(x, z, w, h, kind, d=-e, **more); plate(pane, p, y)
        rim(trim, p, q, y - .03); quad(trim, x - w/2, x + w/2, z, z + e, y - .03)
        def top(u):                                   # how high the opening is at u
            for a, b in zip(p[1:], p[2:]):
                if min(a[0], b[0]) - 1e-6 <= u <= max(a[0], b[0]) + 1e-6 and abs(a[0] - b[0]) > 1e-6: return a[1] + (b[1] - a[1])*(u - a[0])/(b[0] - a[0])
            return z + h
        for i in range(bars):
            u = x - w/2 + w*(i + 1)/(bars + 1); quad(trim, u - e*.55, u + e*.55, z + e, top(u) - e*.5, y - .035)
        for c in cross:
            v = z + h*c; r = [u for (u, a), (_, b) in zip(p[1:], p[2:]) if min(a, b) <= v <= max(a, b)] or [x + w/2]
            u = max(abs(t - x) for t in r); quad(trim, x - u, x + u, v - e*.5, v + e*.5, y - .04)
    return fill

def course(k, plan, profile, closed=True):
    """A moulding round a plan (against the clock, outside on the right): profile = [(height, how far out), ...] from below to above."""
    n = len(plan); out = []
    for i, p in enumerate(plan):
        def nor(a, b): d = dist(a, b); return Vector(((b[1] - a[1])/d, (a[0] - b[0])/d))
        a = nor(plan[i - 1], p) if closed or i else None; b = nor(p, plan[(i + 1) % n]) if closed or i < n - 1 else None
        a = a or b; b = b or a; out.append((a + b)/max(.25, 1 + a.dot(b)))
    at = lambda i, j: (plan[i][0] + out[i].x*profile[j][1], plan[i][1] + out[i].y*profile[j][1], profile[j][0])
    for i in range(n if closed else n - 1):
        l = (i + 1) % n
        for j in range(len(profile) - 1): m.face(k, at(i, j), at(l, j), at(l, j + 1), at(i, j + 1))
    if not closed:
        for i in (0, n - 1):
            f = [at(i, j) for j in range(len(profile))] + [(*plan[i], profile[-1][0]), (*plan[i], profile[0][0])]
            f = [p for j, p in enumerate(f) if dist(p, f[j - 1]) > .002]
            if len(f) > 2: m.face(k, *(f if i else f[::-1]))
def cyma(z, h, out):
    """Outline of a cornice of height h that leans `out` forward."""
    return [(z, 0), (z, .16*out), (z + .2*h, .2*out), (z + .2*h, .42*out), (z + .42*h, .5*out), (z + .45*h, .86*out), (z + .74*h, .88*out), (z + .76*h, out), (z + h, out), (z + h + .06, 0)]
def ledge(z, h, out): return [(z, 0), (z, .5*out), (z + .4*h, .6*out), (z + .4*h, out), (z + .85*h, out), (z + h + .02, 0)]
def foot(k, plan): prism(k, plan, FOOT, 0., None, k)

def pyramid(k, x, y, z, w, d, h, n=4):
    if n == 4: p = [(x - w/2, y - d/2), (x + w/2, y - d/2), (x + w/2, y + d/2), (x - w/2, y + d/2)]
    else: p = [(x + w/2*cos(tau*(i + .5)/n), y + d/2*sin(tau*(i + .5)/n)) for i in range(n)]
    for a, b in zip(p, p[1:] + p[:1]): m.face(k, (*a, z), (*b, z), (x, y, z + h))
def baluster_rail(k, x0, x1, y, z, h=1., deep=.34, step=.3, posts=()):
    """Stone balusters between a sill and a hand rail."""
    w = x1 - x0; x = (x0 + x1)/2; box(k, x, y, z, w, deep, .16*h); box(k, x, y, z + .84*h, w, deep, .16*h)
    for p in posts: box(k, p, y, z, deep*1.25, deep*1.25, 1.04*h, 'u')
    n = max(1, round(w/step))
    for i in range(n):
        u = x0 + w*(i + .5)/n
        if any(abs(u - p) < deep*.8 for p in posts): continue
        lathe(k, u, y, [(z + .16*h, .07), (z + .3*h, .105), (z + .45*h, .1), (z + .68*h, .05), (z + .84*h, .08)], 6, False)

def tiles(k, a, b, c, d, rows, step=.05):
    """A tiled slope: eaves a -> b, ridge d -> c (above a, above b). Every row lies a little over the one below."""
    a, b, c, d = map(Vector, (a, b, c, d)); n = (b - a).cross(d - a).normalized()*step
    for i in range(rows):
        s, t = i/rows, (i + 1)/rows; p, q = a.lerp(d, s), b.lerp(c, s); r, u = b.lerp(c, t), a.lerp(d, t)
        m.face(k, *[tuple(v) for v in (p + n, q + n, r, u)]); m.face(k, *[tuple(v) for v in (p, q, q + n, p + n)])

# ---- What the classical houses share ----
def win(x, z, w, h, kind='flat', pane=glass, trim='43241c', deep=.26, bars=1, cross=(.68,), **more):
    """A plain window for `bay`: a sash set back in the wall."""
    return [(0, 0), (0, deep)], sash(x, z, w, h, kind, trim, pane, bars, cross, **more), (x, z, w, h, kind), more
def panel(x, z, w, h, k, deep=.07): return [(0, 0), (0, deep)], k, (x, z, w, h, 'flat'), {}
def surround(k, x, z, w, h, e=.2, out=.09, cap='flat', y=0., sill=True, kind='flat', **more):
    """Stone frame, sill, and above it nothing, a shelf ('flat') or a small gable ('gable')."""
    hood(k, 0, e, out, x, z, w, h, kind, y=y, **more)
    if sill: box(k, x, y - .1, z - .17, w + 2*e + .16, .2, .17, 'b')
    t = z + h + e
    if cap: box(k, x, y - .07, t, w + 2*e, .14, .18, 'b'); box(k, x, y - .15, t + .18, w + 2*e + .3, .3, .13, 'b')
    if cap == 'gable':
        a = w/2 + e + .18; m.face(k, (x - a, y - .16, t + .31), (x + a, y - .16, t + .31), (x, y - .16, t + .8))
        for s in (-1, 1): q = [(x + s*(a + .06), y - .34, t + .27), (x + s*(a + .06), y, t + .27), (x, y, t + .92), (x, y - .34, t + .92)]; m.face(k, *(q if s > 0 else q[::-1])); q = [(x + s*(a + .06), y - .34, t + .27), (x, y - .34, t + .92), (x, y - .34, t + .78), (x + s*(a - .2), y - .34, t + .27)]; m.face(k, *(q if s > 0 else q[::-1]))
def rusty(k, x0, x1, z0, z1, out, n, gap=.07, y=0.):
    """Blocks one above the other with open joints."""
    u = (z1 - z0)/n
    for i in range(n): box(k, (x0 + x1)/2, y - out/2, z0 + u*i + gap/2, x1 - x0, out, u - gap, 'b')
def consoles(k, x0, x1, z, w, h, d, step, y=0.):
    n = max(1, round((x1 - x0)/step))
    for i in range(n): box(k, x0 + (x1 - x0)*(i + .5)/n, y - d/2, z, w, d, h, 'bt')
def order(x, y, z, h, r, k, n=10, leaves=True):
    """A column with base and, with `leaves`, a tall leafy capital."""
    c = .16*h if leaves else .06*h; t = z + h - c
    lathe(k, x, y, [(z, 1.4*r), (z + .22*r, 1.45*r), (z + .4*r, 1.12*r), (z + .62*r, 1.25*r), (z + .8*r, r), (z + .4*h, .98*r), (t - .06*h, .84*r), (t, .84*r)] + ([(t + .02*h, 1.*r), (t + .5*c, 1.05*r), (t + .55*c, 1.25*r), (t + .8*c, 1.2*r), (t + .92*c, 1.5*r)] if leaves else [(t + .5*c, 1.25*r)]), n, False)
    box(k, x, y, z + h - .1*r - .06, 3.*r, 3.*r, .06 + .1*r)
    if not leaves:
        for s in (-1, 1): rod(k, (x + s*1.35*r, y - 1.4*r, t + .3*c), (x + s*1.35*r, y + 1.4*r, t + .3*c), .42*r, 6); [m.face(k, *[(x + s*1.35*r + .42*r*cos(tau*i/6 + .1)*e, y - e*1.4*r, t + .3*c + .42*r*sin(tau*i/6 + .1)) for i in range(6)]) for e in (1, -1)]
def edges(plan):
    """Every side of a plan with its frame set: number, length."""
    for i, a in enumerate(plan):
        b = plan[(i + 1) % len(plan)]
        with edge(a, b): yield i, dist(a, b)
def cresting(k, x0, x1, y, z, h=.85, step=.5):
    beam(k, (x0, y, z + .1), (x1, y, z + .1), .025, 3); beam(k, (x0, y, z + h*.6), (x1, y, z + h*.6), .025, 3); n = max(1, round((x1 - x0)/step))
    for i in range(n): u = x0 + (x1 - x0)*(i + .5)/n; beam(k, (u, y, z), (u, y, z + (h if i % 2 else h*.8)), .03, 3); beam(k, (u - .14, y, z + h*.68), (u + .14, y, z + h*.68), .03, 3)

mats = []                                             # build.py puts the four materials of kit.py here
STRIPE = 4
def stripes(dark=(.95, .855, .70), light=(1., .99, .97)):
    """A fifth material for a house of stone in two colours, one course light, one course dark. Such a house may use only three others."""
    if len(mats) > STRIPE: return
    n = 1024; src = [q for q in mats[STONE].node_tree.nodes if q.type == 'TEX_IMAGE'][0].image
    px = np.empty(n*n*4, np.float32); src.pixels.foreach_get(px); px = px.reshape(n, n, 4).copy(); row = (np.arange(n)*12//n) % 2
    px[:, :, :3] *= np.where(row[:, None, None] == 0, np.array(light), np.array(dark))
    image = bpy.data.images.new('OldStripes', n, n, alpha=False); image.pixels.foreach_set(px.astype(np.float32).ravel()); image.filepath_raw = str(here/'target/OldStripes.jpg'); image.file_format = 'JPEG'; image.save(); image.pack()
    mat = mats[STONE].copy(); mat.name = 'OldStripes'; [q for q in mat.node_tree.nodes if q.type == 'TEX_IMAGE'][0].image = image; mats.append(mat)
def railing(k, path, z, h=1., step=.16, r=.018):
    """A thin iron rail along a path of points."""
    for (a, b), (c, d) in zip(path, path[1:]):
        for t in (.06, .72, 1.): beam(k, (a, b, z + h*t), (c, d, z + h*t), r*1.6, 4)
        n = max(1, round(hypot(c - a, d - b)/step))
        for i in range(n + 1): u = i/n; beam(k, (a + (c - a)*u, b + (d - b)*u, z), (a + (c - a)*u, b + (d - b)*u, z + h), r, 3)
def drops(k, x0, x1, z, step, h, out, y=0.):
    """A corbel table: little stone drops side by side under a ledge."""
    n = max(1, round((x1 - x0)/step)); u = (x1 - x0)/n
    for i in range(n):
        x = x0 + u*(i + .5); w = u*.3; o = out*(1. if i % 2 else .8); t = z + h
        a, b, c, d = (x - w, y - o, t), (x + w, y - o, t), (x + w, y, t), (x - w, y, t); e, f = (x - w*.4, y, z + (0 if i % 2 else h*.25)), (x + w*.4, y, z + (0 if i % 2 else h*.25))
        m.face(k, e, f, b, a); m.face(k, f, c, b); m.face(k, d, e, a)
def merlons(k, x0, x1, z, w, h, step, y=0., deep=.22):
    n = max(1, round((x1 - x0)/step)); u = (x1 - x0)/n
    for i in range(n): box(k, x0 + u*(i + .5), y + deep/2, z, w, deep, h, 'u')
