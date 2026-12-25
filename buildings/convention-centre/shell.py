"""The metal skin: roof, nose walls, the long shell round the back, the dark band under it, seams, solar panels. Three-cornered plates with open joints over a dark sheet."""
import numpy as np
import curtain as cw, cladding as cl
from curtain import lay, unit
from mason import quads
import shape as S

GREEN, PINK, GREY, TEAL, VIOLET, SOOT, ROOF = [np.array(c) for c in ((.200, .270, .242), (.262, .200, .200), (.215, .220, .235), (.135, .235, .300), (.190, .175, .330), (.062, .068, .074), (.42, .44, .44))]
dice = np.random.default_rng(2015); AXIS = np.array([-6., 10., 4.])


def paint(P):
    """The skin changes its colour with the side one looks at: green at the glass, rose along the sides, violet to teal at the back."""
    P = np.asarray(P, float); x, y = P[:, 0], P[:, 1]; k = lambda a, b, t: np.clip((t - a)/(b - a), 0, 1)[:, None]; f = lambda a, b, w: a*(1 - w) + b*w
    side = f(np.broadcast_to(GREEN, P.shape), PINK*.98, k(-66, -40, y)); side = f(side, GREY, k(-15, 25, y)); back = f(np.broadcast_to(TEAL, P.shape), VIOLET, k(-25, 40, x)); return f(side, back, k(60, 88, y))


def split(q, flip):
    return ([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if flip else ([q[0], q[1], q[3]], [q[1], q[2], q[3]])


def clad(Q, tone, out, mat='Panel', gap=.03, bevel=.008, thick=.06, tilt=.0011, core=(.012, .013, .014)):
    """Plates on flat outlines; `out` tells for each which way it looks. Behind each a dark field closes the open joints: the sides of the plates run into it."""
    keep, T = [], []
    for q, t, o in zip(Q, tone, out):
        q = np.asarray(q, float)
        if len(q) < 3: continue
        n = sum(np.cross(q[j] - q[0], q[j + 1] - q[0]) for j in range(1, len(q) - 1))
        if np.linalg.norm(n) < .03: continue
        keep.append(q if n@o > 0 else q[::-1]); T.append(t)
    T = np.array(T); T = np.clip(T*(1 + dice.normal(0, .035, (len(T), 1))), 0, 1)
    for i in range(0, len(keep), 4000): cl.plates(keep[i:i + 4000], T[i:i + 4000], mat, gap=gap, bevel=bevel, thick=thick, tilt=tilt, tile=2.4)
    for q in keep if core is not None else ():
        n = unit(sum(np.cross(q[j] - q[0], q[j + 1] - q[0]) for j in range(1, len(q) - 1))); lay('Dark', q - n*thick*.8, np.tile(n, (len(q), 1)), [[0, j, j + 1] for j in range(1, len(q) - 1)], np.zeros((len(q), 2)), core)


def wall(low, top, rows, bulge=0., cut=None, tone=None):
    """A wall between two lines with the same number of points, `rows` fields high. cut: a function that shortens a field."""
    k = np.linspace(0, 1, rows + 1); belly = 4*k*(1 - k); d = top - low; n = unit(np.cross(np.gradient(low + top, axis=0), d)); o = (low + top)/2 - AXIS; n = np.where((n*o).sum(1)[:, None] < 0, -n, n)
    G = low[None] + d[None]*k[:, None, None] + n[None]*(belly[:, None]*np.broadcast_to(bulge, len(low))[None])[..., None]; Q, O = [], []
    for j in range(rows):
        for i in range(len(low) - 1):
            q = [G[j, i], G[j, i + 1], G[j + 1, i + 1], G[j + 1, i]]
            for t in split(q, True):
                t = cut(t) if cut else t
                if len(t) > 2: Q.append(t); O.append(n[i])
    m = np.array([np.mean(q, 0) for q in Q]); clad(Q, (tone or paint)(m), O); return G


def even(line, step):
    """Points on a line in even steps."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line[:, :3], axis=0), axis=1))]); t = np.linspace(0, s[-1], int(round(s[-1]/step)) + 1); return np.stack([np.interp(t, s, line[:, i]) for i in range(line.shape[1])], 1)


def nose():
    """The two leaning walls beside the glass, cut by its slanting edge."""
    for s in (1, -1):
        w = S.NOSE[s]; y = np.array(w['y']); Y = np.linspace(y[0], y[-1], 11); f = lambda k: np.stack([np.interp(Y, y, [p[0] for p in w[k]]), Y, np.interp(Y, y, [p[1] for p in w[k]])], 1); a, b = (S.BR, S.TR) if s > 0 else (S.BL, S.TL)
        side = lambda p: (p[1] - a[1])*(b[2] - a[2]) - (p[2] - a[2])*(b[1] - a[1])          # above zero behind the slanting edge
        def cut(q):
            out = []
            for i in range(len(q)):
                p, r, u, v = q[i - 1], q[i], side(q[i - 1]), side(q[i])
                if (u >= 0) != (v >= 0): out.append(p + (r - p)*u/(u - v))
                if v >= 0: out.append(r)
            return out
        wall(f('low'), f('top'), 12, 0., cut)
    g = lambda A, B: np.linspace(A, B, 2); wall(g((-41.5, -56.5, 6.), (-42.2, -54.7, 6.)), g((-44.85, -56.5, 17.25), (-45.52, -54.7, 17.25)), 8)          # the left one runs on behind the wing
    q = np.array([(-44.6, -56.9, 17.), (-45.6, -54.2, 17.), (-46.9, -54.2, 23.1), (-45.9, -56.9, 23.1)]); m = unit(np.cross(q[1] - q[0], q[3] - q[0])); lay('Dark', q, np.tile(m if m[0] < 0 else -m, (4, 1)), quads(1), np.zeros((4, 2)), (.013,)*3)          # behind the corner where nose, wing and roof meet


def ring():
    """From the right side of the nose round the back to the left side."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((S.EDGE + S.SHOULDER)/2, axis=0), axis=1))]); t = np.linspace(0, s[-1], int(round(s[-1]/3.3)) + 1); f = lambda P: np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1); low, top = f(S.EDGE), f(S.SHOULDER)
    e = np.minimum(t, s[-1] - t); wall(low, top, 8, .45*np.clip(e/16., 0, 1)); belt(low)          # the wall swells out a little, but not where it meets the nose


def belt(low):
    """The dark band that leans in below the shell, down to the paving at the back, with three slanted doorways in it."""
    y = low[:, 1]; on = np.nonzero(y > 47.5)[0]; p = low[on]; t = unit(np.gradient(p[:, :2], axis=0)); n = np.stack([t[:, 1], -t[:, 0]], 1); inset = np.interp(np.arange(len(p)), [0, 3, len(p) - 4, len(p) - 1], [1.8, 3.9, 3.9, 1.8]); foot = np.column_stack([p[:, :2] - n*inset[:, None], np.full(len(p), S.DECK - .25)]); tone = lambda m: np.tile(SOOT, (len(m), 1))
    wall(foot, p - [0, 0, .06], 4, 0., None, tone)
    a, b = p[:-1]*[1, 1, 0], p[1:]*[1, 1, 0]          # a lip of metal along the kink
    cw._bar('Frame', *[np.stack([q[:, None][:, 0] + np.c_[m*o, np.full(len(m), z)] for o, z in ((-.10, 12.99), (.05, 12.99), (.05, 13.13), (-.10, 13.13))], 1) for q, m in ((a, n[:-1]), (b, n[1:]))], (.09, .095, .10))
    for i, k in ((0, 0), (-1, -1)): m = n[i]; q = [np.append(p[i, :2] + m*o, z) for o, z in ((-.10, 12.99), (.05, 12.99), (.05, 13.13), (-.10, 13.13))]; lay('Frame', np.array(q), np.tile([*(t[i]*(-1 if i == 0 else 1)), 0.], (4, 1)), quads(1), np.zeros((4, 2)), (.09, .095, .10))
    q = np.stack([np.column_stack([p[:, :2] - n*o, p[:, 2] + z]) for o, z in ((.32, -.35), (.30, .6))]); q = np.stack([q[0, :-1], q[0, 1:], q[1, 1:], q[1, :-1]], 1); lay('Dark', q.reshape(-1, 3), np.repeat(np.column_stack([n[:-1], 0*n[:-1, 0]]), 4, 0), quads(len(q)), np.zeros((len(q)*4, 2)), (.013,)*3)          # behind the slit between band and shell
    f = lambda x: np.array([x, np.interp(x, foot[np.argsort(foot[:, 0]), 0][::1], foot[np.argsort(foot[:, 0]), 1])]); g = lambda x: np.array([x, np.interp(x, p[np.argsort(p[:, 0]), 0], p[np.argsort(p[:, 0]), 1])])
    for c in (20.5, 6.5, -8.8): door(c, f, g)


def door(c, f, g):
    """A slanted opening in the band: a frame that stands out of it, glass doors behind."""
    wide, high = 3.3, 3.5; y0 = f(c)[1]; lean = (g(c)[1] - y0)/5.8; P = lambda x, z, d: np.array([x, y0 + d + lean*(z - S.DECK)*.0 + .0, z]); front = y0 + lean*high + .45
    A = [(c - wide - .3, S.DECK - .3), (c + wide - .3, S.DECK - .3), (c + wide + .9, S.DECK + high), (c - wide - .9, S.DECK + high)]; B = [(c - wide - .0, S.DECK - .3), (c + wide - .6, S.DECK - .3), (c + wide + .5, S.DECK + high - .4), (c - wide - .5, S.DECK + high - .4)]
    for i in (1, 2, 3): j = (i + 1) % 4; cl.body([A[i], A[j], B[j], B[i]], lambda a, b, t: (a, t, b), y0 - .6, front, (.075, .08, .085), 'Frame')
    q = np.array([(x, front - .55, z) for x, z in B]); lay('Glass', q, np.tile([0, 1., 0], (4, 1)), quads(1), cell(26, 4), (.9,)*3)
    for x in np.linspace(-.8, .8, 5): a, b = (c - .3 + x*wide*.98, front - .52, S.DECK - .3), (c + x*(wide + .4), front - .52, S.DECK + high - .4); cl.beam(a, b, .09, .1, (.12, .125, .13), 'Frame', up=(0, 1, 0))
    cl.beam((c - wide - .3, front - .5, S.DECK + 2.35), (c + wide + .2, front - .5, S.DECK + 2.35), .1, .12, (.12, .125, .13), 'Frame')


def cell(k, n): c, r = k % 8, k//8; q = np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)])[:n]; return (q + [c, r])/[8, 4]


def clipline(q, line, near=9.):
    """What of a small outline lies inside the edge of the roof."""
    c = q.mean(0)[:2]; a, b = line[:, :2], np.roll(line[:, :2], -1, 0); m = (a + b)/2; i = np.nonzero(np.hypot(*(m - c).T) < 3.2)[0]
    for k in i[::3] if len(i) else []:
        e = b[k] - a[k]; l = np.hypot(*e)
        if l < 1e-6: continue
        e = e/l; s = e[0]*(q[:, 1] - a[k][1]) - e[1]*(q[:, 0] - a[k][0]) - .10; out = []
        for j in range(len(q)):
            p, r, u, v = q[j - 1], q[j], s[j - 1], s[j]
            if (u >= 0) != (v >= 0): out.append(p + (r - p)*u/(u - v))
            if v >= 0: out.append(r)
        if len(out) < 3: return None
        q = np.array(out)
    return q


def inside(p, line):
    a, b = line[:, :2], np.roll(line[:, :2], -1, 0); m = (a[:, 1] > p[1]) != (b[:, 1] > p[1]); a, b = a[m], b[m]
    return bool((p[0] < (b[:, 0] - a[:, 0])*(p[1] - a[:, 1])/(b[:, 1] - a[:, 1]) + a[:, 0]).sum() % 2)


def circle(q, keep_in, gap=.30):
    """Cuts an outline at the round seam, seen as straight within one field."""
    cx, cy, R = S.ROUND; c = q.mean(0)[:2] - [cx, cy]; r = np.hypot(*c); n = c/max(r, 1e-9); s = (q[:, :2] - [cx, cy])@n - R; s = -s - gap if keep_in else s - gap; out = []
    if (s >= 0).all(): return q
    for j in range(len(q)):
        p, k, u, v = q[j - 1], q[j], s[j - 1], s[j]
        if (u >= 0) != (v >= 0): out.append(p + (k - p)*u/(u - v))
        if v >= 0: out.append(k)
    return np.array(out) if len(out) > 2 else None


def top():
    """The roof: narrow fields across, long ones front to back; the disc in the middle lies a hand lower behind a dark seam."""
    Q, T, O = [], [], []; line = S.LINE; X, Y = np.arange(-68, 68.1, 1.7), np.arange(-101, 97, 3.4); cx, cy, R = S.ROUND
    corner = lambda x, y: np.array([x, y, 0.])
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            x0, x1, y0, y1 = X[i], X[i + 1], Y[j], Y[j + 1]; r = np.hypot((x0 + x1)/2 - cx, (y0 + y1)/2 - cy); base = [corner(x0, y0), corner(x1, y0), corner(x1, y1), corner(x0, y1)]
            if r < R - 2.2:          # inside the disc: square plates, some of them open grilles
                q = np.array(base); q[:, 2] = S.roof(q[:, 0], q[:, 1]) - .70
                for a, b in ((0, .5), (.5, 1)): w = np.array([q[0] + (q[3] - q[0])*a, q[1] + (q[2] - q[1])*a, q[1] + (q[2] - q[1])*b, q[0] + (q[3] - q[0])*b]); Q.append(w); T.append(ROOF*(.78 if ((i + 2*j + int(a*2)) % 5 == 0) and abs(r - 24) < 12 else 1.02)); O.append((0, 0, 1.))
                continue
            for t in split(base, (i + j) % 2 == 0):
                for part in ((True, False) if abs(r - R) < 3.5 else (r < R,)):
                    q = circle(np.array(t), part)
                    if q is None: continue
                    if not part: q = clipline(q, line)
                    if q is None or not inside(q.mean(0), line): continue
                    q = q.copy(); q[:, 2] = S.roof(q[:, 0], q[:, 1]) - (.70 if part else 0.); Q.append(q); T.append(ROOF*(1.02 if part else 1.)); O.append((0, 0, 1.))
    clad(Q, T, O)
    rim(line); seams(); solar()


def rim(line):
    """The edge of the roof: a flat metal lip with a gutter behind it."""
    p = even(np.vstack([line, line[:1]]), 1.6); t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t[0] = t[-1] = p[1] - p[-2]; t = unit(t*[1, 1, 0]); n = np.stack([t[:, 1], -t[:, 0], 0*t[:, 0]], 1); up = np.array([0, 0, 1.]); R = np.stack([p + n*a + up*b for a, b in ((-.42, -.05), (.05, -.12), (.05, .09), (-.42, .10))], 1); q = p - n*.42; R[:, 3, 2] = np.maximum(S.roof(q[:, 0], q[:, 1]) + .07, p[:, 2] + .10); cw._bar('Frame', R[:-1], R[1:], (.20, .215, .22))


def strip(A, wide=.26, high=.05, low=-.2, tone=(.03, .032, .035)):
    """A dark line laid on the roof through points (x, y)."""
    p = even(np.column_stack([A, 0*A[:, 0]]), 1.7); z = S.roof(p[:, 0], p[:, 1]); p[:, 2] = z; t = unit(np.gradient(p, axis=0)); n = unit(np.cross(t, [0, 0, 1.])); u = np.cross(n, t); R = np.stack([p + n*a*wide + u*b for a, b in ((-.5, low), (.5, low), (.5, high), (-.5, high))], 1); cw._bar('Dark', R[:-1], R[1:], tone)
    for i, s in ((0, -1), (-1, 1)): lay('Dark', R[i], np.tile(t[i]*s, (4, 1)), quads(1), np.zeros((4, 2)), tone)


def seams():
    a = np.radians(np.linspace(0, 360, 121)); cx, cy, R = S.ROUND
    strip(np.stack([cx + (R + .02)*np.cos(a), cy + (R + .02)*np.sin(a)], 1), .64, .07, -1.); strip(np.array([(-35., -84.), (-24.4, -86.3), (-9.1, -89.2), (7.3, -91.6), (22.6, -90.8)])); strip(np.array([(-43.6, -61.7), (-32.5, -62.4), (-21.6, -63.2), (-9.4, -66.2), (1.3, -71.5), (14.3, -77.4), (27., -77.6)]))
    for s in (-1, 1): strip(np.array([(cx + s*24.6, cy - 33.), (cx + s*24., cy - 12.), (cx + s*22.5, cy + 8.), (cx + s*18., cy + 37.)]), .5, -.60, -.9)


def solar():
    """Two fields of dark panels on the slope over the nose, in leaning columns, as the photograph from the tower shows them."""
    def field(columns):
        for i_, (x, y0, y1, lean) in enumerate(columns):
            d = [abs(c[0] - x) for c in columns if c[0] != x and c[1] < y1 and c[2] > y0]; half = float(np.clip(min(d, default=2.)/2 - .05, .55, .95))          # as wide as the next column allows
            n = max(1, int(round((y1 - y0)/3.3)))
            for k in range(n):
                a, b = y0 + (y1 - y0)*k/n + .05, y0 + (y1 - y0)*(k + 1)/n - .05; q = np.array([(x + k_ + lean*(y - y0), y, 0.) for k_, y in ((-half, a), (half, a), (half, b), (-half, b))]); q[:, 2] = S.roof(q[:, 0], q[:, 1]) + .16 + .014*(i_ % 2)          # neighbours that lean apart overlap a little, never in one plane
                c = q.mean(0); m = np.cross(q[1] - q[0], q[3] - q[0]); m /= np.linalg.norm(m); low = q - m*.09; lay('Solar', q, np.tile(m, (4, 1)), quads(1), [(0, 0), (2, 0), (2, 3), (0, 3)], (1.,)*3); lay('Frame', low, np.tile(-m, (4, 1)), quads(1), np.zeros((4, 2)), (.1,)*3)
                for i in range(4): h = (i + 1) % 4; w = np.stack([low[i], low[h], q[h], q[i]]); o = unit(np.cross(w[1] - w[0], w[3] - w[0])); lay('Frame', w, np.tile(o if o@(w.mean(0) - c) > 0 else -o, (4, 1)), quads(1), np.zeros((4, 2)), (.25, .26, .27))
    from solar_columns import LEFT, RIGHT
    field(LEFT); field(RIGHT)


def build(): nose(); ring(); top()
