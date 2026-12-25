"""The tower: two big glass fronts between strips of stone, and two round ends with a balcony on every floor."""
import numpy as np
import shape as S
import curtain as cw
from curtain import unit
from flat import UP, Side, quad, poly, wall, rim, block, box, grid

STONE, EDGE, UNDER, RAIL, STEEL, SIDE = (.63, .515, .415), (.70, .645, .575), (.39, .36, .325), (.095, .160, .154), (.10, .11, .115), (.075, .076, .078)


def tone(c, s=.03): return np.array(c)*(1 + cw.rng.normal(0, s))


def normals(P):
    t = unit(np.gradient(P, axis=0)); n = np.stack([t[:, 1], -t[:, 0]], 1); return n*np.sign((n*(P - [P[:, 0].mean(), 0])).sum(1).mean())


def ribbon(A, za, B, zb, mat, t, face, size=3.):
    """A sheet between two lines (n, 2) at two heights."""
    p, q = [np.column_stack([X, np.broadcast_to(z, len(X))]) for X, z in ((A, za), (B, zb))]; u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])/size; w = np.linalg.norm(p - q, axis=1)/size; grid(mat, np.stack([p, q]), np.stack([np.stack([u, u*0], 1), np.stack([u, w], 1)]), t, np.broadcast_to(face, (2, len(A), 3)))


def balcony(s, z, axes, inner, n=90, rail=True, thick=.46):
    """One slab: its pale edge, the floor, the sloping under side, a rail of greenish panes, both blunt ends at the stone."""
    P = S.end(s, axes, n); N = normals(P); G = S.end(s, inner, n); f = np.column_stack([N, N[:, 0]*0]); ribbon(P, z - thick, P, z, 'White', tone(EDGE, .01), f); ribbon(P, z, G, z, 'White', np.array(EDGE)*.7, UP); I = P - N*.55; ribbon(P, z - thick, I, z - thick - .02, 'White', np.array(EDGE)*.75, -UP); ribbon(I, z - thick - .02, G, z - .24, 'White', UNDER, -UP)
    for i in (0, -1): k = [np.array([*P[i], z - thick]), np.array([*P[i], z]), np.array([*G[i], z]), np.array([*G[i], z - .24]), np.array([*I[i], z - thick - .02])]; cw.plate(k if np.cross(k[1] - k[0], k[2] - k[0])[1]*-s > 0 else k[::-1], (0, -s, 0), 'White', EDGE)
    if not rail: return
    R = S.end(s, (axes[0] - .10, axes[1] - .10), 55); M = normals(R); r = cw.rng
    for a, b, m in zip(R[:-1], R[1:], (M[:-1] + M[1:])/2):
        t = b - a; a, b = a + t*.012, b - t*.012; m = np.array([*m, 0.]); q = np.array([[*a, z + .06], [*b, z + .06], [*b, z + 1.12], [*a, z + 1.12]]); c = np.array(RAIL)*r.uniform(.82, 1.2); q = q + m*r.normal(0, .003, (4, 1)); quad(q, m, 'Rail', c); quad([q[0], q[1], q[1] - m*.016, q[0] - m*.016], -UP, 'Rail', c); quad(q - m*.016, -m, 'Rail', c*.8); [quad([q[i], q[i] - m*.016, q[j] - m*.016, q[j]], g, 'Rail', c) for i, j, g in ((0, 3, (*-t, 0)), (1, 2, (*t, 0)))]; quad([q[3], q[2], q[2] - m*.016, q[3] - m*.016], UP, 'Rail', c*1.8)
    ends = np.column_stack([R, np.full(55, z)])
    for i in range(0, 55, 2): cw.strip([ends[i] - UP*.03, ends[i] + UP*.30], [[*unit(R[min(i + 1, 54)] - R[max(i - 1, 0)]), 0]]*2, [[*M[i], 0]]*2, ((-.03, .03), (-.05, .04)), tone=(.30, .31, .31))


def glazing(s, z0, z1, axes, P=None, doors=6, t=1.):
    """The glass behind the balconies: tall panes between dark posts, here and there a door."""
    n = 60; P = S.end(s, axes, n + 1) if P is None else P; n = len(P) - 1; N = normals(P); r = cw.rng; A = np.column_stack([P, P[:, 0]*0]); door = set((r.choice(n//2 - 1, doors, replace=False)*2 + 1).tolist())
    line = lambda z: np.array([*A[0][:2], z])
    for i in range(n):
        a, b = A[i], A[i + 1]; w = cw.flat_wall((a + UP*z0, b + UP*z0, b + UP*z1, a + UP*z1), np.array([*(N[i] + N[i + 1])/2, 0])); L = float(np.linalg.norm(b - a)); cw.panes(w, L, z0, z1, kind='room', tilt=.003, tone=(t*r.uniform(.8, 1.1),)*3)
    B = A.copy(); B[0] += unit(A[1] - A[0])*.10; B[-1] += unit(A[-2] - A[-1])*.10
    for i in range(n + 1): cw.strip([B[i] + UP*z0, B[i] + UP*z1], [[-N[i][1], N[i][0], 0]]*2, [[*N[i], 0]]*2, ((-.03, .03), (-.05, .06)), tone=STEEL, caps=False)
    for i in door: a, b = A[i], A[i + 1]; m = np.array([*(N[i] + N[i + 1])/2, 0]); cw.strip([a + UP*(z0 + 2.35), b + UP*(z0 + 2.35)], [UP]*2, [m]*2, ((-.05, .05), (-.02, .08)), tone=np.array(STEEL)*.7, caps=False); [cw.strip([p + UP*z0, p + UP*(z0 + 2.35)], [unit(b - a)]*2, [m]*2, ((-.06, .06), (-.02, .09)), tone=np.array(STEEL)*.7, caps=False) for p in (a, b)]
    for z in (z0 + .06, z1 - .05): F = B + UP*z; cw.strip(F, np.tile(UP, (n + 1, 1)), np.column_stack([N, N[:, 0]*0]), ((-.06, .05), (-.05, .07)), tone=STEEL)


def round_end(s):
    Z = [S.FLOOR0 + S.FLOOR*k for k in range(S.FLOORS)] + [S.TOP]
    for k, z in enumerate(Z):
        axes = S.WIDE if k == S.FLOORS - 1 else S.SLAB; balcony(s, z, axes, (S.ROUND[0] - .2, S.ROUND[1] - .2))
        if k + 1 < len(Z): glazing(s, z - .03, Z[k + 1] - .22, S.ROUND)
    glazing(s, S.TOP - .03, S.SOFFIT + .10, None, S.eye(s, S.LOFT, S.STONE_Y, 44), 4)
    G = S.end(s, S.ROUND, 61); N = normals(G); glazing(s, S.DECK_A - .03, S.FLOOR0 - .22, S.ROUND, doors=1)
    p = Side((G[0][0], s*S.STONE_Y), (S.STONE_W, s*S.STONE_Y)) if s < 0 else Side((S.STONE_W, s*S.STONE_Y), (G[0][0], s*S.STONE_Y)); q = Side((S.STONE_E, s*S.STONE_Y), (G[-1][0], s*S.STONE_Y)) if s < 0 else Side((G[-1][0], s*S.STONE_Y), (S.STONE_E, s*S.STONE_Y))
    for w, h in ((p, S.SOFFIT + .13), (q, S.TOP)): poly(w, [(0, 14.), (w.L, 14.), (w.L, h), (0, h)], 0., 'Stone', STONE)
    for x, a in ((G[0][0], -1), (G[-1][0], 1)): b, h = (S.STONE_W, S.SOFFIT + .13) if a < 0 else (S.STONE_E, S.TOP); y = s*(S.STONE_Y - .004); quad([(x, y, 14.), (b, y, 14.), (b, y, h), (x, y, h)], (0, -s, 0), 'Stone', np.array(STONE)*.9, uv=np.array([(0, 0), (.4, 0), (.4, 15), (0, 15)]))


def terrace(s, x, xs, top):
    """The open terrace behind the top storey, with the upper ends of the glass front and of the stone round it."""
    z = S.TOP - .03; g, y = S.GLASS_Y, S.STONE_Y; cw.top([(-6., -y - .2), (xs - .1, -y - .2), (xs - .1, y + .2), (-6., y + .2)], z, 'Roof', (.36, .335, .30), size=4.8)
    for m in (-1, 1): P = S.end(m, (S.ROUND[0] - .1, S.ROUND[1] - .1), 60); cw.top(P if m < 0 else P[::-1], z - .01, 'Roof', (.36, .335, .30), size=4.8); G = S.end(m, (S.ROUND[0] - .2, S.ROUND[1] - .2), 90); N = normals(G); ribbon(G, S.TOP - .08, G, S.TOP, 'White', EDGE, -np.column_stack([N, N[:, 0]*0]))
    quad([(xs - .1, -g, z), (x - .1, -g, z), (x - .1, g, z), (xs - .1, g, z)], UP, 'Roof', (.36, .335, .30)); b = Side((x, -g), (x, g)); block(b, 0, b.L, z - .5, top, -.40, -.004, 'Frame', SIDE, skip='bflr', back=True)
    for m in (-1, 1):
        c = Side((xs, min(m*g, m*y)), (xs, max(m*g, m*y))); block(c, 0, c.L, z - .5, top, -.40, -.004, 'Stone', STONE, skip='bf', back=True); quad([(xs, m*g, z - .5), (x - .4, m*g, z - .5), (x - .4, m*g, top), (xs, m*g, top)], (0, -m, 0), 'Frame', SIDE)
    for p, q in (((x - .2, -g + .2), (x - .2, g - .2)), ((xs - .2, -y + .1), (xs - .2, -g - .1)), ((xs - .2, g + .1), (xs - .2, y - .1))):
        c = Side(p, q); n = max(2, round(c.L/1.5)); [cw.strip([c(0, top + h), c(c.L, top + h)], [UP]*2, [c.n]*2, ((-.025, .025), (-.025, .025)), tone=(.32, .33, .33)) for h in (.45, .85)]; [cw.strip([c(a, top - .03), c(a, top + .85)], [c.u]*2, [c.n]*2, ((-.025, .025), (-.02, .02)), tone=(.32, .33, .33), caps=False) for a in np.linspace(.03, c.L - .03, n)]
    # the wall of the top storey towards the terrace: glass doors between pale piers
    P = S.eye(-1, S.LOFT, S.STONE_Y, 44); xp = float(P[-1][0]); c = Side((xp, -y), (xp, y)); H = [(2.1 + 4.2*i, 4.9 + 4.2*i, S.TOP, S.TOP + 2.9) for i in range(9)]; wall(c, 0, c.L, z, S.SOFFIT + .1, 0., H, 'White', (.50, .48, .45))
    for h in H: rim(c, h, 0., -.25, 'White', (.40, .385, .36)); glass_plain(c, h)


def glass_plain(c, h):
    w = cw.flat_wall((c(h[0], h[2], -.2), c(h[1], h[2], -.2), c(h[1], h[3], -.2), c(h[0], h[3], -.2)), c.n); W = (h[1] - h[0])/2; cw.panes(w, W, h[2], h[3], kind='room', tilt=.0025, tone=(.95,)*3); [block(c, a - .04, a + .04, h[2], h[3], -.24, -.13, 'Frame', STEEL, skip='tb') for a in (h[0] + .04, h[0] + W, h[1] - .04)]; [block(c, h[0], h[1], q - .04, q + .04, -.24, -.12, 'Frame', STEEL, skip='lr') for q in (h[2] + .04, h[3] - .04)]


def front(west):
    """A big glass front: panes 1.31 m wide, two rows to a floor, standing out from the stone; darker storeys at the top."""
    x, xs = (S.WEST, S.STONE_W) if west else (S.EAST, S.STONE_E); y0, y1 = -S.GLASS_Y, S.GLASS_Y; s = Side((x, y1), (x, y0)) if west else Side((x, y0), (x, y1)); r = cw.rng; n = 23; W = s.L/n; f = np.arange(18)
    top = S.GLASS1 if west else S.EAST_TOP; Z = [S.GLASS0] if west else [14.4, 15.9]; z = S.FLOOR0 + (S.FLOOR if west else 0.)
    while z < top - 1.: Z += [z + .0, z + .92]; z += S.FLOOR
    Z = [q for q in Z if q < top - .5] + [top]; w = cw.flat_wall((s(0, Z[0]), s(s.L, Z[0]), s(s.L, top), s(0, top)), s.n); mood = r.random((n, len(Z)))
    for j, (a, b) in enumerate(zip(Z[:-1], Z[1:])):
        low = b - a < 1.2; dark = a > S.TOP - 4.
        for i in range(n):
            q = [(i*W, a), ((i + 1)*W, a), ((i + 1)*W, b), (i*W, b)]; k = r.integers(0, 8); c = (k, 3) if low or dark else (r.integers(0, 8), r.integers(0, 3)); d = r.normal(0, .0022, 4); uv = (np.array([(c[0] + .02, c[1] + .02), (c[0] + .98, c[1] + .02), (c[0] + .98, c[1] + .98), (c[0] + .02, c[1] + .98)]))/[8, 4]; p = np.array([s(*v, e) for v, e in zip(q, d)]); quad(p, s.n, 'Glass', (r.uniform(.78, 1.0)*(.7 if dark else 1.),)*3, uv=uv)
    for i in range(n + 1): block(s, i*W - .028, i*W + .028, Z[0], top, -.03, .045, 'Frame', (.13, .14, .15), skip='tb')
    for z in Z: block(s, -.029, s.L + .029, z - .03, z + .03, -.03, .055, 'Frame', (.13, .14, .15), back=z == top)
    poly(s, [(0, 14.), (s.L, 14.), (s.L, Z[0]), (0, Z[0])], -.05, 'Frame', SIDE)
    # the sides of the glass box, dark plates in the height of the floors
    for y, m in ((y0, -1), (y1, 1)):
        c = Side((x, y), (xs, y)) if (m < 0) == west else Side((xs, y), (x, y)); L = c.L; poly(c, [(0, 14.), (L, 14.), (L, top), (0, top)], -.01, 'Dark', (.02, .02, .02))
        for a, b in zip(Z[:-1], Z[1:]): poly(c, [(.01, a + .01), (L - .01, a + .01), (L - .01, b - .01), (.01, b - .01)], 0., 'Frame', tone(SIDE, .05))
    if west: quad([s(0, top, 0), s(s.L, top, 0), s(s.L, top, -2.5), s(0, top, -2.5)], UP, 'Frame', SIDE); e = S.SOFFIT + .13; quad([s(0, top - .1, -.05), s(s.L, top - .1, -.05), s(s.L, e, -.05), s(0, e, -.05)], s.n, 'White', EDGE); [quad([(x + .05, y, top), (xs, y, top), (xs, y, e), (x + .05, y, e)], (0, m, 0), 'White', EDGE) for y, m in ((y0, -1), (y1, 1))]
    # stone on both sides
    for a, b in ((-S.STONE_Y, y0 + .03), (y1 - .03, S.STONE_Y)): c = Side((xs, b), (xs, a)) if west else Side((xs, a), (xs, b)); poly(c, [(0, 14.), (c.L, 14.), (c.L, S.SOFFIT + .13 if west else top), (0, S.SOFFIT + .13 if west else top)], 0., 'Stone', STONE)
    if not west: return terrace(s, x, xs, top)
    # the pale fins that hide the machines on the roof of the foot
    g = Side((x - 1.4, y1 + 1.2), (x - 1.4, y0 - 1.2)) if west else Side((x + 1.0, y0 - 1.2), (x + 1.0, y1 + 1.2)); block(g, 0, g.L, S.CANOPY_Z - .3, 22.6, -.9, -.12, 'Dark', (.06, .055, .05), skip='b'); 
    for a in np.arange(.12, g.L, .30): block(g, a - .055, a + .055, S.CANOPY_Z - .3, 22.72, -.12, .06, 'Stone', np.array(STONE)*1.02, skip='b')
    block(g, 0, g.L, 22.60, 22.80, -.95, .10, 'Stone', STONE, skip='')


def build(): round_end(-1); round_end(1); front(True); front(False)
