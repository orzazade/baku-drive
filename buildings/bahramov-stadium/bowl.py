"""Track and field, the seats in their 28 blocks with steps and rails, the low wall round the track, the glass boxes at the upper edge, the lounge under the gate house."""
import numpy as np
import shape as sh, ring, mason
import curtain as cw
from ring import tubes, loft
from curtain import unit
LIME, WORN, SEAT, BLUE = np.array([.620, .551, .424]), np.array([.50, .445, .36]), np.array([.60, .575, .53]), np.array([.235, .26, .32])
STEELY, TIN, NIGHT, CREAM = np.array([.42, .41, .39]), np.array([.36, .38, .40]), np.array([.035, .045, .060]), np.array([.62, .58, .50])
BL = sh.END/sh.BLOCKS; AISLE = .95                          # half the width of the steps between two blocks


def quad(mat, Q, tone, size=2.2, up=None):
    """Loose four-cornered faces (n, 4, 3); up: the way they look, roughly."""
    Q = np.asarray(Q, float).reshape(-1, 4, 3); g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); up = np.broadcast_to(np.asarray((0, 0, 1.) if up is None else up, float), g.shape); g = np.where((g*up).sum(1)[:, None] < 0, -g, g); a = unit(Q[:, 1] - Q[:, 0]); b = np.cross(g, a); r = Q - Q[:, :1]
    tone = np.broadcast_to(np.asarray(tone, float), (len(Q), 3)); cw.lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), mason.quads(len(Q)), (np.stack([(r*a[:, None]).sum(2), (r*b[:, None]).sum(2)], 2) + mason.rng.random((len(Q), 1, 2))*3).reshape(-1, 2)/size, np.repeat(tone, 4, 0))


def strip(A, B, mat, tone, up=None, size=2.2): quad(mat, np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), tone, size, up)
def boxes(P, x, wide, deep, z0, z1, mat, tone):
    """Boxes at the points P (n, 2) whose front looks along x (n, 2); z0, z1: one or one for each."""
    P, x = np.asarray(P, float), unit(np.asarray(x, float)); n = len(P); t = np.stack([-x[:, 1], x[:, 0]], 1); z0, z1, wide, deep = [np.broadcast_to(np.asarray(q, float), (n,)) for q in (z0, z1, wide, deep)]
    for i in range(1): c = np.stack([np.column_stack([P + t*(s*wide/2)[:, None] + x*(d*deep/2)[:, None], z]) for z in (z0, z1) for d, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
    tone = np.broadcast_to(np.asarray(tone, float), (n, 3))
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)): q = c[:, f]; quad(mat, q, tone, up=q.mean(1) - c.mean(1))


def spot(l, r):
    """The front edge of row r (0 = the lowest) at l: steps go from the low wall round the track to the upper end."""
    l, r = np.broadcast_arrays(np.asarray(l, float), np.asarray(r, float)); a, b = sh.on(sh.FOOT, l)[0], sh.on(sh.TOP, l)[0]; f = r/sh.rows(l); return a + (b - a)*np.clip(f, 0, 1.)[..., None]


def height(r): return sh.FIELD + 1.15 + .42*np.asarray(r, float)


def lounge(l): return np.abs(l) < 34.6                       # here the glass of the lounge stands in the place of the upper rows
LAST = 25                                                       # rows under the lounge


def steps():
    """The bare concrete of the stands: a tread and a rise for each row, a slope under the seats' upper end where the wall falls."""
    L = np.linspace(-sh.END, sh.END, 14*2*8 + 1); n = sh.rows(L); n = np.where(lounge(L), LAST, n); P = lambda q, r, z: np.column_stack([spot(q, r), np.broadcast_to(z, len(q))])
    for r in range(31):
        on = n > r + .02; keep = np.nonzero(on[:-1] | on[1:])[0]
        if not len(keep): continue
        for run in np.split(keep, np.nonzero(np.diff(keep) > 1)[0] + 1):
            q = L[run[0]:run[-1] + 2].copy(); m = n[run[0]:run[-1] + 2]
            for e, i, j in ((0, 0, 1), (-1, -1, -2)):           # the end of a row lies where the slope of the upper edge meets it
                if m[i] < r: q[i] = q[j] + (q[i] - q[j])*(m[j] - r)/max(m[j] - m[i], 1e-6)
            z = height(r); top = np.minimum(r + 1, np.interp(q, L, n)); tone = LIME*np.array([.95, .95, .93])*(1 + mason.rng.normal(0, .03, (len(q) - 1, 1))); strip(P(q, r, z), P(q, top, z), 'HeroPave', tone, size=4.); strip(P(q, r, z - .42 if r else sh.FIELD), P(q, r, z), 'HeroPave', tone*.94, np.column_stack([spot((q[1:] + q[:-1])/2, r - 1) - spot((q[1:] + q[:-1])/2, r + 1) if r else spot((q[1:] + q[:-1])/2, 0) - spot((q[1:] + q[:-1])/2, 1), 0*q[1:]]), size=4.)
    # half steps in the aisles
    for k in aisles():
        m = int(min(sh.rows(np.array([k]))[0], LAST if lounge(k) else 99) - .3); r = np.arange(m) + .55; a, b = spot(np.full(m, k), r), spot(np.full(m, k), r + .45); d = b - a; boxes((a + b)/2, -d, 2*AISLE - .1, np.hypot(*d.T), height(r - .55) - .05, height(r - .55) + .21, 'HeroPave', LIME*1.04)


def aisles(): k = np.arange(-sh.BLOCKS, sh.BLOCKS + 1)*BL; k[0] += .95; k[-1] -= .95; return k


def shells(p, d, z, tone, wide=.44):
    """Plastic seats: a pan with a rounded front that runs up into a tilted back, eight triangles each. p: middle of the front edge of the pan (n, 2), d: the way they look (n, 2)."""
    n = len(p); t = np.stack([-d[:, 1], d[:, 0]], 1); w = wide/2; L = [(.90, .05, .20, .62), (1., .0, .42, .92), (1., .40, .38, .86), (.90, .53, .80, 1.)]; tone = np.asarray(tone)*(1 + mason.rng.normal(0, .035, (n, 1)))*np.where(mason.rng.random((n, 1)) < .02, .8, 1.); D = np.column_stack([d, 0*z]); U = np.array([0, 0, 1.])
    q = lambda s, a, h: np.column_stack([p + t*(s*w) - d*a, z + h]); V = np.stack([q(e*s, a, h) for s, a, h, _ in L for e in (-1, 1)], 1); N = np.stack([unit(D*a + U*b) for a, b in ((1., .1), (.6, .8), (.62, .78), (.97, .25)) for _ in (0, 1)], 1); C = np.stack([tone*k for *_, k in L for _ in (0, 1)], 1); F = np.array([f for i in range(0, 6, 2) for f in ([i, i + 1, i + 3], [i, i + 3, i + 2])]); g = np.cross(V[0, F[2, 1]] - V[0, F[2, 0]], V[0, F[2, 2]] - V[0, F[2, 0]]); F = F if g[2] > 0 else F[:, ::-1]
    cw.lay('HeroSeats', V.reshape(-1, 3), N.reshape(-1, 3), (F[None] + np.arange(n)[:, None, None]*8).reshape(-1, 3), np.zeros((n*8, 2)), C.reshape(-1, 3)); quad('HeroSeats', np.stack([q(-.9, .54, .80), q(.9, .54, .80), q(1, .43, .12), q(-1, .43, .12)], 1), tone*.8, up=-D)


def rail(P, high=1., post=2.2, tone=STEELY, middle=True, rounded=.0):
    """A handrail of steel pipe along the points P."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(s[-1]/post)); g = np.linspace(0, s[-1], n + 1); Q = np.column_stack([np.interp(g, s, P[:, i]) for i in range(3)]); up = np.array([0, 0, 1.]); tubes(Q, Q + up*high, .025, 'HeroSteel', tone, 6)
    for h, r in ((high, .028), *(((high*.5, .018),) if middle else ())): tubes(P[:-1] + up*h, P[1:] + up*h, r, 'HeroSteel', tone, 6 if r > .02 else 4, r > .02)


def seats():
    P, D, Z, C = [], [], [], []; k = aisles()
    for r in range(30):
        for a, b in zip(k[:-1], k[1:]):
            lo, hi = a + AISLE + .15, b - AISLE - .15; q = np.linspace(lo, hi, 25); inside = np.hypot(*np.diff(spot(q, r + .5), axis=0).T); s = np.r_[0, np.cumsum(inside)]; ends = np.hypot(*(spot(np.array([a, b]), r + .5) - spot(np.array([lo, hi]), r + .5)).T); e0, e1 = max(0, AISLE + .1 - ends[0]), max(0, AISLE + .1 - ends[1]); m = int((s[-1] - e0 - e1)/.50)
            if m < 1: continue
            l = np.interp(e0 + (np.arange(m) + .5)*(s[-1] - e0 - e1)/m, s, q); l = l[(sh.rows(l) > r + 1.05) & ~(lounge(l) & (r >= LAST - 1)) & ~((np.abs(np.abs(spot(l, r)[:, 0]) - 9.9) < 2.1) & (r >= LAST - 4) & (np.abs(l) < 18))]
            if not len(l): continue
            f, g = spot(l, r), spot(l, r + 1); d = unit(f - g); deep = np.hypot(*(g - f).T); P.append(f - d*(deep - .56)[:, None]); D.append(d); Z.append(np.full(len(l), height(r))); C.append(np.where((np.abs(l)[:, None] < BL) & (r > 9), BLUE, SEAT))
    P, D, Z, C = map(np.concatenate, (P, D, Z, C)); shells(P, D, Z, C); print(len(P), 'seats in the bowl')


def rails():
    for a in aisles():                                       # one rail along each flight of steps, in pieces
        m = min(sh.rows(np.array([a]))[0], LAST if lounge(a) else 99); r = np.arange(1, m - 1, 4.)
        for x in r: q = np.array([x, min(x + 3.4, m - .4)]); p, n = sh.WALL.at(np.full(2, a)); t = np.stack([-n[:, 1], n[:, 0]], 1)*(AISLE - .1); rail(np.column_stack([spot(np.full(2, a), q) + t, height(q)]), .95, 1.8)
    l = np.linspace(-sh.END + .5, sh.END - .5, 28*6 + 1); p = spot(l, .18); rail(np.column_stack([p, 0*l + height(0)]), 1.05, 2.1); p = spot(l, .18)
    # the parapet at the upper end
    q = np.linspace(sh.GALLERY - 2., sh.END, 90)
    for e in (-1, 1):
        S = []
        for x in q*e: a, n = sh.on(sh.TOP, x); h = float(sh.top(x)); S.append([[*(a + n*d), h + z] for d, z in ((-.05, -1.2), (-.05, .55), (-.12, .58), (-.12, .72), (.52, .72), (.52, .58), (.45, .55), (.45, -1.2))])
        loft(np.array(S), 'HeroStone', LIME*1.05)


def track():
    """The sunk floor: one flat picture, mirrored about the axis; sand pits, the water jump and the flag stand lie on it."""
    l = np.linspace(-sh.FOOT.end, sh.FOOT.end, 141); p = sh.FOOT.at(l)[0]; p = np.concatenate([[[-54., 97.4], [-54, 79.], [-64.6, 78.6]], p, [[64.6, 78.6], [54, 79.], [54., 97.4]]]); from_ = np.concatenate([p, [[47.7, 97.4], [47.7, 78.], [-47.7, 78.], [-47.7, 97.4]]]); half = []
    a = sh.FOOT.P[:, 0].max(); X = a*np.sin(np.linspace(0, np.pi/2, 48)); X[-1] = a - .002; lo = np.array([max(-60, (lambda q: q[np.argmin(np.abs(q[:, 0] - x)), 1])(sh.FOOT.P[sh.FOOT.P[:, 1] < 20.])) for x in X]); up = np.interp(X, np.r_[0, 64.9, np.sort(sh.FOOT.P[(sh.FOOT.P[:, 1] > 20) & (sh.FOOT.P[:, 0] > 65) & (sh.FOOT.L < sh.FOOT.end + 1)][:, 0])], np.r_[79.4, 79.4, sh.FOOT.P[(sh.FOOT.P[:, 1] > 20) & (sh.FOOT.P[:, 0] > 65) & (sh.FOOT.L < sh.FOOT.end + 1)][::-1, 1]]); lo = np.maximum(lo - .45, -60.); up = np.where(X > 64.9, up + .45, up); X[-1] += .3
    for e in (-1, 1):
        for i in range(47):
            m = 6; ya, yb = np.linspace(lo[i], up[i], m), np.linspace(lo[i + 1], up[i + 1], m); V = np.concatenate([np.column_stack([0*ya + e*X[i], ya, 0*ya + sh.FIELD]), np.column_stack([0*yb + e*X[i + 1], yb, 0*yb + sh.FIELD])]); j = np.arange(m - 1); F = np.concatenate([np.stack([j, j + 1, j + m + 1], 1), np.stack([j, j + m + 1, j + m], 1)]); cw.lay('HeroField', V, np.tile([0, 0, 1.], (2*m, 1)), F, np.column_stack([np.abs(V[:, 0])/95., np.clip((V[:, 1] - sh.MID + 70)/140, .003, .997)]), np.ones(3)*.97)
    f = sh.FIELD; SAND = np.array([.62, .50, .33])
    for x0, y in ((-34., -30.6), (-34., -34.2), (22., -30.2), (22., -33.8)): ring.loft(np.array([[[x, y - 1.4, z], [x, y + 1.4, z], [x, y + 1.4, z + .035], [x, y - 1.4, z + .035]][:4] for x, z in ((x0, f - .02), (x0 + 9., f - .02))]), 'HeroPave', SAND)
    for x, y in ((-60., 8.), (60., 40.)): ring.turn_at = None; tubes([[x, y, f - .02]], [[x, y, f + .03]], 1.25, 'HeroPave', np.array([.60, .57, .50]), 20)
    boxes(np.array([[-46., -33.]]), np.array([[0, -1.]]), 6., 2.6, f - .02, f + .35, 'HeroPave', CREAM); tubes(np.array([[-46. + d, -33., f + .3] for d in (-2., 0, 2)]), np.array([[-46. + d, -33., f + 7.5] for d in (-2., 0, 2)]), .05, 'HeroSteel', [.75, .75, .74], 8)
    for e in (-1, 1): goal(e)


def goal(e):
    """A goal with posts, stays and a net of thin cords."""
    x, y0, y1, f = e*52.5, sh.MID - 3.72, sh.MID + 3.72, sh.FIELD; W = np.array([.80, .80, .79]); b = x + e*2.; tubes([[x, y0, f], [x, y1, f], [x, y0, f + 2.44]], [[x, y0, f + 2.5], [x, y1, f + 2.5], [x, y1, f + 2.44]], .06, 'HeroSteel', W, 8); tubes([[b, y0, f], [b, y1, f], [b, y0, f + 2.3]], [[b, y0, f + 2.3], [b, y1, f + 2.3], [b, y1, f + 2.3]], .03, 'HeroSteel', W, 5); P, Q = [], []
    for y in np.linspace(y0, y1, 25): P += [[x, y, f + 2.44], [b, y, f + 2.3]]; Q += [[b, y, f + 2.3], [b + e*.02, y, f + .02]]
    for z in np.linspace(.15, 2.2, 8): P += [[b, y0, f + z], [x, y0, f + z*1.06], [x, y1, f + z*1.06]]; Q += [[b, y1, f + z], [b, y0, f + z], [b, y1, f + z]]
    tubes(P, Q, .007, 'HeroSteel', W*.95, 3)


def glass(P, x, wide, z0, z1, panes, tone=.9, row=1):
    """Panes side by side in one flat front; behind them the painted rooms. P: middle (2,), x: the way it looks."""
    x = unit(np.asarray(x, float)); t = np.array([-x[1], x[0]]); u = np.linspace(-.5, .5, panes + 1)*wide; r = mason.rng; Q, UV, C = [], [], []; s0 = r.integers(0, 8)
    for a, b, i in zip(u[:-1], u[1:], range(panes)):
        g = r.normal(0, .004, 2); q = [np.r_[P + t*s + x*(g[0]*(j - .5)*2 + g[1]*(k - .5)*2), z0 + (z1 - z0)*k] for s, j, k in ((a, 0, 0), (b, 1, 0), (b, 1, 1), (a, 0, 1))]; Q += q; f = ((s0 + (a + wide/2)/3.) % 8)/8; w = (b - a)/3./8; UV += [(f, row/2 + .01), (f + w, row/2 + .01), (f + w, row/2 + .49), (f, row/2 + .49)]; C += [np.ones(3)*tone*r.uniform(.85, 1.1)]*4
    UV = np.array(UV); over = np.floor(UV[::4, 0]).repeat(4); UV[:, 0] -= over; cw.lay('HeroGlass', np.array(Q), np.tile(np.r_[x, 0], (len(Q), 1)), mason.quads(panes), UV, np.clip(C, 0, 1)); return t, u


def cabins():
    """Glass boxes at the upper edge: one in the middle of each block, a dark foot, a band of glass, a pale lid. Big screens stand in two of the blocks."""
    k = (np.arange(-sh.BLOCKS, sh.BLOCKS) + .5)*BL; c = k[(np.abs(k) > 40) & (np.abs(k) < 172)]
    for l in c:
        p, n = sh.on(sh.TOP, l); x = -n; z = float(sh.top(l)); q = p + x*1.2; wide = 9.2
        boxes([q - x*.6], [x], wide + .1, 3.43, z - 1.3, z + 1.1, 'HeroDark', NIGHT*1.3); boxes([q - x*.6], [x], wide, 3.2, z + 1.1, z + 2.75, 'HeroDark', NIGHT); boxes([q - x*.5], [x], wide + .7, 4., z + 2.75, z + 3.35, 'HeroPave', CREAM); boxes([q - x*.55], [x], wide + .3, 3.6, z + 1.0, z + 1.14, 'HeroPave', CREAM); glass(q + x*1.03, x, wide - .3, z + 1.18, z + 2.70, 9, .9, 0)
    for l in (-k[k > 190][0], k[k > 190][0], -k[k > 110][0]*0 - 252.):
        p, n = sh.on(sh.TOP, l); x = -n; z = float(sh.top(l)); q = p + n*1.0; boxes([q], [x], 9.2, 1.3, z + .9, z + 6.3, 'HeroSteel', TIN); boxes([q + x*.68], [x], 8.9, .08, z + 1.1, z + 6.1, 'HeroDark', [.012, .012, .014]); a = q + n*.6; t = np.array([-x[1], x[0]]); tubes([[*(a + t*s), z + 4.6] for s in (-2.6, 2.6)], [[*(a + t*s + n*1.7), float(sh.crown(l)) - .3] for s in (-2.6, 2.6)], .09, 'HeroSteel', TIN*.8, 6)


def vip():
    """The lounge before the gate house: two long rows of glass that bend with the stand, and a tall box in the middle."""
    z = float(height(LAST)) - .42
    for e in (-1, 1):
        S = e*np.linspace(7.9, 34.6, 10)
        for a, b in zip(S[:-1], S[1:]):
            m = (a + b)/2; pa, pb = spot(np.array([a, b]), LAST + .1); x = -sh.WALL.at(m)[1]; q = (pa + pb)/2; w = np.hypot(*(pb - pa)) + .04; x = unit(np.array([-(pb - pa)[1], (pb - pa)[0]])); x = x if x[1] > 0 else -x; o = .015*(round(abs(m)/2.97) % 2); boxes([q - x*(2.622 + o)], [x], w, 5.2, z - .5, z + 1.15 + o*.5, 'HeroDark', NIGHT*1.3); boxes([q - x*(2.672 + o)], [x], w, 5.1, z + 1.15, z + 3.75 + o, 'HeroDark', NIGHT*.6); boxes([q - x*(2.422 + o)], [x], w + .06, 5.8, z + 3.75 - o, z + 4.45 + o, 'HeroPave', CREAM); glass(q + x*-.088, x, w - .06, z + 1.2, z + 3.70, 3, 1., 1)
        rail(np.column_stack([spot(S, LAST - .35), 0*S + z]), .9, 2.4)
        p = np.array([e*9.9, -68.6]); boxes([p], [[0, 1.]], 3.4, 2.4, z - 3.2, z + .1 - .9, 'HeroStone', LIME)
    y = spot(0., LAST)[1]; q = np.array([0, y + .9]); x = np.array([0, 1.]); boxes([q - x*3], [x], 14.6, 6., z - 1.4, z + .6, 'HeroDark', NIGHT*1.2); boxes([q - x*3.4], [x], 14.2, 5.4, z + .6, z + 6.6, 'HeroDark', NIGHT*.6); boxes([q - x*3], [x], 15., 6.6, z + 6.6, z + 7.4, 'HeroPave', CREAM)
    for u, w in ((-7.1, .7), (7.1, .7), (-3.9, .45), (3.9, .45)): boxes([q + [u, -.35]], [x], w, .7, z + .6, z + 6.6, 'HeroPave', CREAM)
    for h, t in ((.585, .515), (3.4, .55), (4.9, .22)): boxes([q + [0, -.34]], [x], 14.93, .66, z + h, z + h + t, 'HeroPave', CREAM)
    for u, w, m in ((-5.45, 2.6, 2), (0, 7.3, 5), (5.45, 2.6, 2)): glass(q + [u, -.60], x, w, z + 1.1, z + 3.4, m, .9, 1); glass(q + [u, -.60], x, w, z + 3.95, z + 4.9, m, .7, 0); glass(q + [u, -.60], x, w, z + 5.12, z + 6.6, m, .7, 0)


def ends():
    """Where the bowl stops beside the towers: a slanting wall of stone from the upper edge down to the track, and the way in beside it."""
    for e in (-1, 1):
        a, b = sh.on(sh.FOOT, e*sh.END)[0], sh.on(sh.TOP, e*sh.END)[0]; n = float(sh.rows(sh.END)); d = unit(b - a); s = np.array([d[1], -d[0]]); s = s if s[0]*e < 0 else -s; f = np.linspace(-.02, 1.05, 5); S = []
        for g in f: p = a + (b - a)*g; z = float(height(0)) + (float(sh.top(sh.END)) - float(height(0)))*np.clip(g, 0, 1) + .75; S.append([[*(p + s*o), h] for o, h in ((-.05, -13.3), (-.05, z), (-.12, z + .03), (-.12, z + .2), (.62, z + .2), (.62, z + .03), (.55, z), (.55, -13.3))])
        loft(np.array(S), 'HeroStone', LIME*1.05)
        c, w = b - d*.3, sh.WALL.at(np.array([e*(sh.END - .1)]))[0][0]; boxes([w], [unit(w - c)], .74, .96, -13.3, float(sh.crown(sh.END)) + .55, 'HeroStone', LIME*1.04); boxes([w], [unit(w - c)], .94, 1.16, float(sh.crown(sh.END)) + .55, float(sh.crown(sh.END)) + .75, 'HeroStone', LIME*1.08); g = unit(w - c); t = np.array([-g[1], g[0]]); z = float(sh.top(sh.END)) + .72      # and on to the outer wall
        for o in (-.17, .17): quad('HeroStone', [[[*(c + t*o), -13.3], [*(w + t*o), -13.3], [*(w + t*o), z], [*(c + t*o), z]]], LIME*.98, up=[*(t*np.sign(o)), 0])
        quad('HeroStone', [[[*(c + t*o), z] for o in (-.17, .17)] + [[*(w + t*o), z] for o in (.17, -.17)]], LIME*1.05)
        # the floor of the passage climbs from the track to the yard behind
        quad('HeroPave', np.array([[[e*47.7, 79.4, sh.FIELD], [e*56., 79.4, sh.FIELD], [e*56., 97.6, sh.SOUTH], [e*47.7, 97.6, sh.SOUTH]], [[e*56., 79.4, sh.FIELD], [e*66., 79.4, sh.FIELD], [e*66., 90., sh.FIELD], [e*56., 90., sh.FIELD]]]), LIME*.75, 4.)


def build(): track(); steps(); seats(); rails(); cabins(); vip(); ends()
