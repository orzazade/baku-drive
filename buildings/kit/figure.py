"""Sculpting for statues: soft bodies, cloth with folds, heads and hands as distance fields on a grid, cut into a closed skin.
Local axes as in mason.py: x to the right seen from the front, y towards the viewer, z up. Nothing here uses mason's dice, only `lay` puts stone.

    b = Clay((-.6, -.4, 0), (.6, .4, 1.6), .011)          a block of clay: two corners, grid step
    b.add(limb((0, 0, 1), (.2, .1, .8), .06, .05), .03)    joined softly over 3 cm;  b.cut(...) takes away
    V, F, N = b.skin(30000)                                corners, triangles, normals; at most so many triangles
"""
import numpy as np
from math import sin, cos, pi, tau

ZIG = np.random.default_rng(77).random((64, 4))


class Clay:
    def __init__(s, lo, hi, step):
        s.lo = np.array(lo, float); n = np.ceil((np.array(hi, float) - s.lo)/step).astype(int) + 1; s.step = step; s.n = n
        s.ax = [(s.lo[i] + np.arange(n[i])*step).astype(np.float32) for i in range(3)]; s.f = np.full(n, .5, np.float32)

    def _part(s, shape, k):
        fn, lo, hi = shape; a = [int(np.clip(np.floor((lo[i] - k - 3*s.step - s.lo[i])/s.step), 0, s.n[i])) for i in range(3)]; b = [int(np.clip(np.ceil((hi[i] + k + 3*s.step - s.lo[i])/s.step) + 1, 0, s.n[i])) for i in range(3)]
        q = tuple(slice(x, y) for x, y in zip(a, b)); X, Y, Z = np.meshgrid(*[s.ax[i][q[i]] for i in range(3)], indexing='ij'); return q, fn(X, Y, Z).astype(np.float32) if X.size else X

    def add(s, shape, k=.02):
        q, d = s._part(shape, k); g = s.f[q]; h = np.maximum(k - np.abs(g - d), 0)/max(k, 1e-6); s.f[q] = np.minimum(g, d) - h*h*k*.25; return s

    def cut(s, shape, k=.01):
        q, d = s._part(shape, k); g = s.f[q]; d = -d; h = np.maximum(k - np.abs(g - d), 0)/max(k, 1e-6); s.f[q] = np.maximum(g, d) + h*h*k*.25; return s

    def skin(s, most=None):
        V, F = nets(s.f); V = V*s.step + s.lo
        if most and len(F) > most: V, F = thin(V, F, most)
        return V, F, normals(V, F)


def nets(f):
    """The surface f = 0 as a closed skin, one corner in each cell it runs through (naive surface nets)."""
    f = np.pad(f, 1, constant_values=.5); s = f < 0; n = f.shape; c = np.zeros([k - 1 for k in n], np.int8)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): c += s[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k]
    on = (c > 0) & (c < 8); idx = np.full(c.shape, -1, np.int64); I = np.argwhere(on); idx[on] = np.arange(len(I)); S = np.zeros((len(I), 3)); W = np.zeros(len(I))
    for ax in range(3):
        o = [x for x in range(3) if x != ax]
        for a in (0, 1):
            for b in (0, 1):
                p = I.copy(); p[:, o[0]] += a; p[:, o[1]] += b; q = p.copy(); q[:, ax] += 1; x, y = f[tuple(p.T)], f[tuple(q.T)]; m = (x < 0) != (y < 0); t = x[m]/(x[m] - y[m]); r = p[m].astype(float); r[:, ax] += t; S[m] += r; W[m] += 1
    V = S/W[:, None] - 1; Q = []
    for ax in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][ax]; a = [slice(None)]*3; b = [slice(None)]*3; a[ax] = slice(0, -1); b[ax] = slice(1, None); lo, hi = s[tuple(a)], s[tuple(b)]
        for flip, m in ((False, lo & ~hi), (True, ~lo & hi)):
            e = np.argwhere(m)
            if not len(e): continue
            def cell(du, dv): k = e.copy(); k[:, u] -= du; k[:, v] -= dv; return idx[tuple(k.T)]
            q = np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1); Q.append(q[:, ::-1] if flip else q)
    Q = np.concatenate(Q); return V, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])


def thin(V, F, most):
    """Fewer triangles where the skin is flat (Blender's collapse)."""
    import bpy
    me = bpy.data.meshes.new('clay'); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new('clay', me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = most/len(F)
    g = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = g.to_mesh(); e.calc_loop_triangles(); v = np.empty(len(e.vertices)*3); e.vertices.foreach_get('co', v); f = np.empty(len(e.loop_triangles)*3, np.int32); e.loop_triangles.foreach_get('vertices', f)
    g.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return v.reshape(-1, 3), f.reshape(-1, 3).astype(np.int64)


def normals(V, F):
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], g)
    return N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]


# --- shapes: (distance function, low corner, high corner) ------------------------------------------------------------------------------------------
def turn(yaw=0., pitch=0., roll=0.):
    """yaw about z (to the viewer's right), pitch: the front tips up, roll: leans to the viewer's right."""
    a, b, c = yaw, pitch, roll; Z = np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1.]]); X = np.array([[1, 0, 0], [0, cos(b), -sin(b)], [0, sin(b), cos(b)]]); Y = np.array([[cos(c), 0, sin(c)], [0, 1, 0], [-sin(c), 0, cos(c)]]); return Z@X@Y


def egg(c, r, R=None):
    """An ellipsoid."""
    c, r = np.asarray(c, float), np.asarray(r, float)*np.ones(3); m = r.max()
    def fn(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        if R is not None: x, y, z = [R[0, i]*x + R[1, i]*y + R[2, i]*z for i in range(3)]
        a = np.sqrt((x/r[0])**2 + (y/r[1])**2 + (z/r[2])**2); b = np.sqrt((x/r[0]**2)**2 + (y/r[1]**2)**2 + (z/r[2]**2)**2); return a*(a - 1)/np.maximum(b, 1e-6)
    return fn, c - m, c + m


def limb(a, b, ra, rb=None, creases=0., n=5., flat=1., seed=0):
    """A round bar from a to b, thicker at one end. creases: how deep the cloth folds across it, n: how many. flat: under 1 it is thinner from front to back."""
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; v = b - a; vv = max(v@v, 1e-9); m = max(ra, rb) + creases; z = ZIG[seed % 64]
    def fn(X, Y, Z):
        x, y, q = X - a[0], (Y - a[1]), Z - a[2]; t = np.clip((x*v[0] + y*v[1] + q*v[2])/vv, 0, 1); dx, dy, dz = x - t*v[0], (y - t*v[1])/flat, q - t*v[2]; r = ra + (rb - ra)*t
        if creases: w = np.arctan2(dy, dx + dz); e = 1 if z[3] > .5 else -1; s = t*n*pi*.55 + z[0]*9 + e*w + 1.5*np.sin(w + z[1]*tau) + .9*np.sin(t*5 + z[2]*9); r = r + creases*1.25*(np.abs(np.sin(s))**.8 - .62)*(.50 + .50*np.cos(w + z[2]*tau + t*2.4))
        return (np.sqrt(dx*dx + dy*dy + dz*dz) - r)*min(1., flat + .15)
    return fn, np.minimum(a, b) - m, np.maximum(a, b) + m


def bend(pts, r, **k):
    """A bar through several points; r: one radius or one for each point."""
    r = np.broadcast_to(np.asarray(r, float), (len(pts),)); return [limb(p, q, a, b, **k) for p, q, a, b in zip(pts[:-1], pts[1:], r[:-1], r[1:])]


def block(c, half, R=None, soft=.01):
    """A box with round edges."""
    c, h = np.asarray(c, float), np.asarray(half, float) - soft; m = float(np.linalg.norm(half))
    def fn(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        if R is not None: x, y, z = [R[0, i]*x + R[1, i]*y + R[2, i]*z for i in range(3)]
        q = [np.abs(x) - h[0], np.abs(y) - h[1], np.abs(z) - h[2]]; return np.sqrt(sum(np.maximum(k, 0)**2 for k in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - soft
    return fn, c - m, c + m


def cloth(rows, folds=(), rim=.0, hem=0., shell=None, gap=None, seed=0):
    """A garment about an upright line. rows: (z, middle x, middle y, half width, half depth), from the hem upwards. folds: (how many round, depth at the
    hem, depth at the top, sway): pleats with round backs and sharp valleys. shell: hollow, so thick. gap(z) -> (from, to): angles, in degrees, left open;
    0 looks to the viewer's right, 90 to the viewer. rim: a thicker edge along hem and gap. hem: how much the hem goes up and down."""
    R = np.array(sorted(rows), float); z0, z1 = R[0, 0], R[-1, 0]; g = np.roll(ZIG, -(seed*5 + 1), 0)
    lo, hi = np.array([(R[:, 1] - R[:, 3]).min(), (R[:, 2] - R[:, 4]).min(), z0 - hem]), np.array([(R[:, 1] + R[:, 3]).max(), (R[:, 2] + R[:, 4]).max(), z1]); wide = sum(max(f[1], f[2]) for f in folds) + rim
    def fn(X, Y, Z):
        z = Z[0, 0]; cx, cy, rx, ry = [np.interp(z, R[:, 0], R[:, i]).astype(np.float32) for i in (1, 2, 3, 4)]; x, y = X - cx, Y - cy; w = np.arctan2(y/ry, x/rx); r = np.sqrt((x/rx)**2 + (y/ry)**2); t = np.clip((z - z0)/(z1 - z0), 0, 1); out = 0.
        for i, (n, low, top, sway) in enumerate(folds):
            a, b, c, e = g[(i*3 + seed) % 20]; s = n*w/2 + a*tau + sway*np.sin(t*(2 + 2*b)*pi + c*tau) + .8*np.sin(w*2 + e*tau)*(n > 6); out = out + (low + (top - low)*t**.8)*(np.abs(np.cos(s))**.7 - .62)*(.62 + .38*np.sin(w*3 + b*tau))*1.7
        if rim: out = out + rim*np.exp(-((z - z0 - .012)/.012)**2)
        d = (r - 1)*np.sqrt((x*x + y*y)/np.maximum((x/rx)**2 + (y/ry)**2, 1e-9)) - out; low_ = z0 + (hem*np.sin(w*3 + a*tau) if hem else 0); d = np.maximum(np.maximum(d*.86, low_ - Z), Z - z1)
        if shell: d = np.maximum(d, -(d + shell))
        if gap:
            p0, p1 = gap(z); p0, p1 = np.radians(p0), np.radians(p1); m, h = (p0 + p1)/2, (p1 - p0)/2; e = np.abs((w - m + pi) % tau - pi) - h; d = np.maximum(d, -e*np.sqrt(x*x + y*y))
        return d
    return fn, lo - wide, hi + [wide, wide, 0]


def head(c, s, clay, look=(0., 0., 0.), hair=None, beard=None, moustache=0., brow=1., eyes=True, soft=False, ears=True, thin_=0.):
    """A head on `clay`: c the chin's height on the neck line, s from chin to crown. look: turn(yaw, pitch, roll). hair(at, clay): puts on hair or a hat."""
    R = turn(*look); c = np.asarray(c, float); at_ = lambda *p: c + s*(R@np.array(p, float)); E = lambda p, r, k=.05, cut=False: (clay.cut if cut else clay.add)(egg(at_(*p), np.array(r)*s, R), k*s); L = lambda p, q, a, b=None, k=.03, cut=False: (clay.cut if cut else clay.add)(limb(at_(*p), at_(*q), a*s, (a if b is None else b)*s), k*s)
    w = .92 if soft else 1.
    clay.add(limb(at_(0, -.07, .22), at_(0, -.13, -.42), .185*s*w, .215*s*w), .06*s); E((0, -.06, .64), (.335, .415, .37)); E((0, .06, .44), (.275*w, .31, .40), .08); E((0, .16, .13), (.165*w, .17, .13), .10)
    for e in (-1, 1): E((e*.175, .105, .195), (.085*w, .16, .115), .09); E((e*.168, .235, .365), (.090, .09, .080), .08)      # jaw, cheek
    L((-.17, .305, .575), (.17, .305, .575), .055*brow, k=.07); E((0, .26, .68), (.23, .13, .15), .10)
    for e in (-1, 1): E((e*.128, .405, .490), (.082, .075, .050), .05, True)
    if eyes:
        for e in (-1, 1): E((e*.125, .300, .492), (.062, .062, .046), .012); L((e*.055, .350, .520), (e*.185, .312, .518), .014, .012, .015)
    for e in (-1, 1): L((e*.055, .372, .562), (e*.205, .315, .580), .024*brow, .014, .03)
    L((0, .355, .545), (0, .455, .375), .030, .047, .04); E((0, .455, .355), (.052, .050, .042), .03)
    for e in (-1, 1): E((e*.047, .415, .345), (.034, .040, .030), .025)
    q = .034 if soft else 0.; g = .8 if soft else 1.; L((-.075*g, .372 - q, .232), (.075*g, .372 - q, .232), .030, .030, .06); L((-.088*g, .402 - q, .222), (.088*g, .402 - q, .222), .011, k=.015, cut=True); L((-.050, .366 - q, .186), (.050, .366 - q, .186), .030, k=.05); E((0, .30, .06), (.085, .085, .065), .07)
    if ears:
        for e in (-1, 1): E((e*.325, -.03, .455), (.032, .085, .115), .02); E((e*.350, -.01, .46), (.018, .045, .070), .012, True)
    if moustache:
        for e in (-1, 1): [clay.add(q, .02*s) for q in bend([at_(0, .425, .292), at_(e*.085, .415, .272), at_(e*.175, .335, .225)], [.040*moustache*s, .042*moustache*s, .014*s])]
    if beard: beard(at_, clay, s, R)
    if hair: hair(at_, clay, s, R)


def full_beard(long=.30, wide=.20):
    """Curled strands from the cheeks down."""
    def fn(at_, clay, s, R):
        clay.add(egg(at_(0, .20, .02), np.array([wide, .15, .22])*s, R), .06*s); clay.add(egg(at_(0, .22, .02 - long*.6), np.array([wide*.72, .115, long*.62])*s, R), .06*s)
        for i in range(13):
            u = (i - 6)/6; a = at_(u*.27, .30 - .26*u*u, .235 + .10*u*u); b = at_(u*.21 + .015*(-1)**i, .375 - .22*u*u, .06); c = at_(u*.13 - .015*(-1)**i, .345 - .14*u*u, .02 - long*(.75 + .3*(1 - u*u))); [clay.add(q, .012*s) for q in bend([a, b, c], [.030*s, .040*s, .016*s])]
    return fn


def hand(clay, wrist, to, palm, s, curl=.5, spread=.12, thumb=1, k=.012):
    """A hand from the wrist in direction `to`; palm: the way the palm looks; s: its length. curl: 0 flat, 1 a fist. thumb: 1 or -1, on which side."""
    w, t, p = np.asarray(wrist, float), np.asarray(to, float), np.asarray(palm, float); t = t/np.linalg.norm(t); p = p - (p@t)*t; p /= np.linalg.norm(p); q = np.cross(t, p)*thumb; clay.add(block(w + t*s*.26, (s*.215, s*.09, s*.27), np.stack([q, p, t], 1), s*.085), k)
    for i in range(4):
        x = (i - 1.5)*s*.108; l = s*(.46, .52, .49, .39)[3 - i]; a = w + t*s*.46 + q*x; d = t + q*(i - 1.5)*spread; pts, r = [a], [s*.060]
        for j, part in enumerate((.42, .32, .26)): w_ = curl*(.75 + .75*j); d_ = d*cos(w_) + p*sin(w_); d_ /= np.linalg.norm(d_); pts.append(pts[-1] + d_*l*part); r.append(s*(.056, .050, .042)[j])
        for z in bend(pts, r): clay.add(z, .006)
    a = w + t*s*.14 + q*s*.15; b = a + (t*.55 + q*.55 + p*.25)*s*.30; c = b + (t*.85 - q*.12 + p*(.2 + .5*curl))*s*.26
    for z in bend([a, b, c], [s*.075, s*.062, s*.048]): clay.add(z, .008)


def lay(parts, u, d, z, scale=1., tone=(1., 1., 1.), mat='HeroStone', turned=0.):
    """Puts skins (corners, triangles, normals) into the store of mason.py, standing at (u, d, z)."""
    import mason
    ca, sa = cos(turned), sin(turned)
    for V, F, N in parts:
        q = np.stack([V[:, 0]*ca + V[:, 1]*sa, V[:, 1]*ca - V[:, 0]*sa, V[:, 2]], 1)*scale + [u, d, z]; n = np.stack([N[:, 0]*ca + N[:, 1]*sa, N[:, 1]*ca - N[:, 0]*sa, N[:, 2]], 1); mason.put(mat, q, n, F, np.stack([q[:, 0] + q[:, 1]*.7, q[:, 2]], 1)/mason.TILE, tone)
