"""`Dome`: white and cream sheets on beam and pillars, a glass corridor under a barrel of milky sheets, a rotunda with a dome over the middle pillar, stairs under the same barrel.

Measured on photos (footbridge on Heydar Aliyev avenue, from 21 and 43 m, one camera fitted to both): width 3.6, beam 1.5, glass 1.63, window bay 2.0, clear height 5.5, half opening of the rotunda 2.2."""
from parts import *

HALF, TOP, LOW, EAVE, MID = 1.8, .80, -.70, 2.44, 1.62          # half width; top of the beam, its underside, eaves, middle rail
RISE, WIDE = .72, 1.84                                          # of the barrel roof, and half its width
ROUND = 2.85                                                    # radius of the rotunda
SPLIT = -.42                                                    # joint between the low and the high sheet of the beam
W, P = ('White', 'ffffff'), ('Panel', 'ffffff')
FRAME = 'f6f8f8'
FLOORY = HALF - .14

n_ = 20; R_ = (WIDE**2 + RISE**2)/(2*RISE); A_ = np.linspace(-asin(WIDE/R_), asin(WIDE/R_), n_ + 1); LY = R_*np.sin(A_); LZ = EAVE + RISE - R_ + R_*np.cos(A_); LN = np.stack([np.sin(A_), np.cos(A_)], 1); THICK = .016
LY[0], LY[-1] = -WIDE, WIDE


def wall(p, line, joints, posts, look, caps=(False, False), low=LOW, split=SPLIT, sheets=True, rail=True):
    """Beam side, window frames and handrail along one line. joints: ways where sheets meet; look: (paint, tint) of each sheet."""
    p.sweep('Steel', line, [(-.10, low + .03), (-.028, low + .03), (-.028, TOP - .01), (-.10, TOP - .01)], DARK, caps); p.sweep('White', line, [(-.17, -.32), (-.08, -.32), (-.08, TOP), (-.17, TOP)], 'e9e8e2', caps)
    J = sorted(set([round(float(a), 5) for a in [*joints, *line.S]]))
    for i, (a, b) in enumerate(zip(J, J[1:])):
        k = line.seg(a); m, c = look[i % len(look)]; c = lin(c)*float(p.r.uniform(.95, 1.0))
        if not sheets: continue
        if split: p.slab(m, line, k, a, b, low, split - GAP, tint=c*.97); p.slab(m, line, k, a, b, split + GAP, TOP - .012, tint=c)
        else: p.slab(m, line, k, a, b, low, TOP - .012, tint=c)
    for sec, tint in (([(-.13, TOP - .005), (.008, TOP - .005), (.008, TOP + .05), (-.13, TOP + .062)], FRAME), ([(-.095, MID - .03), (-.018, MID - .03), (-.018, MID + .03), (-.095, MID + .03)], FRAME), ([(-.13, EAVE - .085), (-.002, EAVE - .085), (-.002, EAVE - .004), (-.13, EAVE - .004)], FRAME)): p.sweep('Steel', line, sec, tint, caps)
    if rail: p.sweep('Steel', line, [(-.26 + .022*cos(a), .96 + .022*sin(a)) for a in np.linspace(0, tau, 7)[:-1]], 'a9adb0', caps)
    for a in posts:
        p.post('Steel', line, a, TOP + .04, EAVE - .02, (-.105, -.008), .07, FRAME)
        i = line.seg(a); q = [line.at(i, a, d) for d in (-.11, -.26)]; p.rod('Steel', [(*q[0], .83), (*q[1], .955)], .009, 4, 'a9adb0', caps=(False, False))


def sheet_tint(p, k=None):
    """Milky sheets, each weathered a little differently; browner towards the eaves where the dust stays."""
    b = lin('f8f4ea')*(float(p.r.uniform(.90, 1.05)) if k is None else k); f = np.clip((np.abs(LY)/WIDE - .55)/.45, 0, 1)[:, None]; return b*(1 - f) + b*lin('efe9da')*f


def barrel(p, stations, tints, place=lambda y, z, x: (x, y, z), ends=(None, None), caps=(False, False)):
    """The barrel along x: stations are x of the seams; ends: x per point of the arc where it stops on something slanted. place turns it into another direction."""
    for w, (S, g) in enumerate(((0., 1), (THICK, -1))):
        for i in range(len(stations) - 1):
            row = lambda k, e: np.array([place(LY[j] - LN[j, 0]*S, LZ[j] - LN[j, 1]*S, (ends[e][j] if ends[e] is not None and (k == 0 if e == 0 else k == len(stations) - 1) else stations[k])) for j in range(n_ + 1)])
            A, B = row(i, 0), row(i + 1, 1); T = tints[i]*(1. if g > 0 else 1.06)
            NN = np.array([np.array(place(LN[j, 0], LN[j, 1], 0.)) - np.array(place(0., 0., 0.)) for j in range(n_ + 1)])*g; X = lambda k, j: (A if k == 0 else B)[j]
            for j in range(n_):
                if np.linalg.norm(A[j] - B[j]) < 1e-6 and np.linalg.norm(A[j + 1] - B[j + 1]) < 1e-6: continue
                u = stations[i], stations[i + 1]; v = j/n_*4., (j + 1)/n_*4.; p.oriented('Roof', [A[j], B[j], B[j + 1], A[j + 1]], [NN[j], NN[j], NN[j + 1], NN[j + 1]], [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])], [(0, 1, 2), (0, 2, 3)], np.array([T[j], T[j], T[j + 1], T[j + 1]]))
            if w == 0:      # the edge along the eaves
                for j, s in ((0, -1), (n_, 1)):
                    lo = [np.array(place(LY[j] - LN[j, 0]*THICK, LZ[j] - LN[j, 1]*THICK, x)) for x in ((ends[0][j] if ends[0] is not None and i == 0 else stations[i]), (ends[1][j] if ends[1] is not None and i == len(stations) - 2 else stations[i + 1]))]
                    if np.linalg.norm(A[j] - B[j]) > 1e-6: p.quad('Roof', [A[j], B[j], lo[1], lo[0]], np.array(place(LN[j, 1]*s, -abs(LN[j, 0]), 0.)) - np.array(place(0., 0., 0.)), None, 'd8cfba')
    for c, x, g in ((0, stations[0], -1), (1, stations[-1], 1)):
        if caps[c]:
            for j in range(n_): p.quad('Roof', [place(LY[a] - LN[a, 0]*S, LZ[a] - LN[a, 1]*S, x) for a, S in ((j, 0), (j + 1, 0), (j + 1, THICK), (j, THICK))], np.array(place(0, 0, g)) - np.array(place(0, 0, 0)), None, 'd8cfba')


def hoop(p, x, place=lambda y, z, x: (x, y, z), part=(0, n_), under=True, over=True, slant=None):
    """An arch under the sheets and the strip that holds their seam down. part: from which to which point of the arc; slant: x per point."""
    J = np.arange(part[0], part[1] + 1); J = J if len(J) > 1 else np.r_[J, J]; o = np.array(place(0., 0., 0.)); C = np.array([place(LY[j], LZ[j], x if slant is None else slant[j]) for j in J]); N = np.array([place(LN[j, 0], LN[j, 1], 0.) for j in J]) - o
    t = np.gradient(C, axis=0); C[0] -= t[0]/np.linalg.norm(t[0])*.007; C[-1] += t[-1]/np.linalg.norm(t[-1])*.007; U = np.cross(t, N); U = U/np.linalg.norm(U, axis=1)[:, None]
    if under: p.bar('Steel', C, U, N, .045, -.075, -THICK + .004, FRAME)
    if over: p.bar('Steel', C, U, N, .06, -.004, .022, 'cdc9bd')


YS = np.linspace(-HALF + .03, HALF - .03, 5); UNDER = LOW + .005


def plates(p, O_floor, O_low):
    p.plate('Floor', O_floor, 0.); p.plate('Steel', O_low, LOW + .036, False, DARK)


def straight(p, x0, x1, joints, posts, hoops, look, y=HALF, caps=(False, False), floor=True, low=LOW, tints=None, roof=True):
    """A straight length of corridor from x0 to x1."""
    for s in (-1, 1): wall(p, Line([(x0, s*y), (x1, s*y)], s), [a - x0 for a in joints], [a - x0 for a in posts], look if s < 0 else look[::-1], caps, low)
    f = y - .14; g = y - .06
    if floor: p.plate('Floor', [(x0, -f), (x1, -f), (x1, f), (x0, f)], 0.)
    p.plate('Steel', [(x0, -g), (x1, -g), (x1, g), (x0, g)], LOW + .036, False, DARK)
    if low == LOW:
        for i, j, O in cells([x0, *[a for a in joints if x0 < a < x1], x1], YS): p.tile('Panel', O, UNDER, LOW + .04, lin('f4f3ec')*float(p.r.uniform(.93, 1.)))
    if roof:
        S = [x0, *hoops, x1]; k = lambda i: 1. if i in (0, len(S) - 2) else None; barrel(p, S, [sheet_tint(p, k(i)) for i in range(len(S) - 1)], caps=caps)
        for h in hoops: hoop(p, h)


HOOPS = [1/3, 1, 5/3, 7/3, 3, 11/3]


def deck():
    p = Piece('DomeDeck', 'Four metres of corridor: two window bays, barrel roof', limit=12000, seed=11); straight(p, 0, 4, [0, 1, 2, 3, 4], [1, 3], HOOPS, [W, W, P, P]); p.hit = [dict(middle=[2, 0, .9], size=[4, 3.6, 3.2])]; return p


def head_on():
    p = Piece('DomeHeadOn', 'End of the bridge, the stairs go straight on', limit=15000, seed=12); straight(p, 0, 4, [0, 1, 2, 3, 4], [1, 3], HOOPS, [P, W, W, P]); p.hit = [pillar(p, 2., 0, .78, .52, LOW + .01), dict(middle=[2, 0, .9], size=[4, 3.6, 3.2])]; return p


def head(name, s):
    """Left is built; right is its mirror picture."""
    p = Piece(name, 'End of the bridge, the stairs go down to the ' + ('left' if s > 0 else 'right'), limit=20000, seed=13); q = HALF
    with p.at(np.diag([1., s, 1., 1.])):
        out = Line([(0, -q), (2 + q, -q), (2 + q, 2)], -1); inn = Line([(0, q), (2 - q, q), (2 - q, 2)], 1)
        wall(p, out, [1, 2, 3, 3.8 + .8, 3.8 + 1.8, 3.8 + 2.8], [1, 2.4, 3.8, 5.2, 6.6], [P, P, W, W, P, P, W, W]); wall(p, inn, [], [.2], [P, W])
        for d, z, up, m, c in ((-.14, 0., True, 'Floor', 'ffffff'), (-.06, LOW + .036, False, 'Steel', DARK)): p.plate(m, out.inset(d) + inn.inset(d)[::-1], z, up, c)
        for i, j, O in cells([0, 1, 2, 3, 2 + q - .03], YS): p.tile('Panel', O, UNDER, LOW + .04, lin('f4f3ec')*float(p.r.uniform(.93, 1.)))
        for i, j, O in cells([2 - q + .03, 1, 2, 3, 2 + q - .03], [YS[-1], 2]): p.tile('Panel', O, UNDER, LOW + .04, 'efeee6')
        miter = 2 - LY; one = lambda y, z, x: (x, y, z); two = lambda l, z, y: (2 - l, y, z)       # two barrels that meet over the diagonal
        # the seams in front of the diagonal follow it, so the sheets are strips that end on it
        for place, seams, flip in ((one, [0, *HOOPS], False), (two, [2, *[2 - h for h in HOOPS]], True)):
            end = miter if not flip else LY; full = [h for h in seams if (h < 2 - WIDE if not flip else h > WIDE)]; S = np.array(seams + [4. if not flip else -2.])
            for i in range(len(S) - 1):
                a = np.minimum(S[i], end) if not flip else np.maximum(S[i], end); b = np.minimum(S[i + 1], end) if not flip else np.maximum(S[i + 1], end); strip(p, a, b, sheet_tint(p, 1. if i == 0 else None), place)
                if i:
                    ok = [j for j in range(n_ + 1) if (S[i] < miter[j] - .02 if not flip else S[i] > LY[j] + .02)]
                    if len(ok) > 1: hoop(p, S[i], place, (ok[0], ok[-1]))
        hoop(p, 0, one, slant=miter); p.box('Steel', (2 + WIDE - .022, -WIDE - .012, EAVE - .02), (2 + WIDE + .012, -WIDE + .022, EAVE + .03), 'cdc9bd')
        p.hit = [pillar(p, 1.25, 0, .78, .52, LOW + .01)]; p.hit[0]['middle'][1] *= s
    p.hit += [dict(middle=[2, .1*s, .9], size=[4, 3.8, 3.2])]; return p


def strip(p, a, b, tint, place):
    """One sheet of the barrel between two lines given per point of the arc."""
    o = np.array(place(0., 0., 0.))
    for S, g in ((0., 1), (THICK, -1)):
        A, B = [np.array([place(LY[j] - LN[j, 0]*S, LZ[j] - LN[j, 1]*S, x[j]) for j in range(n_ + 1)]) for x in (a, b)]; N = np.array([np.array(place(LN[j, 0], LN[j, 1], 0.)) - o for j in range(n_ + 1)])*g
        for j in range(n_):
            P_, M, T, UV = [], [], [], []
            for X, k, x in ((A, j, a), (B, j, b), (B, j + 1, b), (A, j + 1, a)):
                if P_ and min(np.linalg.norm(X[k] - w) for w in P_) < 1e-6: continue
                P_.append(X[k]); M.append(N[k]); T.append(tint[k]*(1 if g > 0 else 1.06)); UV.append((x[k], k/n_*4.))
            if len(P_) > 2: p.oriented('Roof', P_, M, UV, [(0, 1, 2), (0, 2, 3)][:len(P_) - 2], np.array(T))
    for j in (0, n_):
        if abs(a[j] - b[j]) > 1e-6: p.quad('Roof', [place(LY[j] - LN[j, 0]*S, LZ[j] - LN[j, 1]*S, x) for S, x in ((0, a[j]), (0, b[j]), (THICK, b[j]), (THICK, a[j]))], np.array(place(LN[j, 1]*np.sign(LY[j]), -abs(LN[j, 0]), 0.)) - o, None, 'd8cfba')


# ---- the rotunda
R0, H0 = 2.93, 1.5; RS = (R0**2 + H0**2)/(2*H0); RIBS = 16          # the dome: a cap of a ball
cap_z = lambda r: EAVE - .01 + H0 - RS + np.sqrt(np.maximum(RS**2 - np.asarray(r, float)**2, 0)); cap_r = lambda z: np.sqrt(np.maximum(RS**2 - (z - EAVE + .01 - H0 + RS)**2, 0))


def middle():
    p = Piece('DomeMiddle', 'Rotunda with a dome over the middle pillar', limit=60000, seed=14); q = HALF; x1 = sqrt(ROUND**2 - q*q); a1 = asin(x1/ROUND); arc = [(ROUND*sin(a), -ROUND*cos(a)) for a in np.linspace(-a1, a1, 6)]; arc[0], arc[-1] = (-x1, -q), (x1, -q)
    lines = [Line([(-4, -q), *arc, (4, -q)], -1), Line([(-4, q), *[(x, -y) for x, y in arc], (4, q)], 1)]
    for l, look in zip(lines, ([W, W, P, P, W, W, P, P, P], [P, P, W, P, P, W, W, W, W])): S = l.S; wall(p, l, [1, S[-1] - 1], [1, *S[1:-1], S[-1] - 1], look)
    for d, z, up, m, c in ((-.14, 0., True, 'Floor', 'ffffff'), (-.06, LOW + .036, False, 'Steel', DARK)): p.plate(m, lines[0].inset(d) + lines[1].inset(d)[::-1], z, up, c)
    inside = Line(arc, -1); disc = [np.array(a)*(1 - .032/ROUND) for a in arc]; disc = disc + [-a for a in disc]; ys = [-3, *YS, 3]
    for i, j, O in cells([-x1 + .0, -1, 0, 1, x1], [-2.85, *YS[0:1], *YS[1:], 2.85], within=disc): p.tile('Panel', O, UNDER, LOW + .04, lin('f4f3ec')*float(p.r.uniform(.93, 1.)))
    for xs in ([-4, -3, -x1], [x1, 3, 4]):
        for i, j, O in cells(xs, YS): p.tile('Panel', O, UNDER, LOW + .04, lin('f4f3ec')*float(p.r.uniform(.93, 1.)))
    # where the corridor roofs run into the dome
    rj = cap_r(LZ); rj[0] = rj[-1] = R0; xj = np.sqrt(np.maximum(rj**2 - LY**2, 0))
    for g in (1, -1):
        S = [4*g, *[g*(4 - h) for h in HOOPS[:2]], 0]; place = lambda y, z, x: (x, y, z); E = [np.full(n_ + 1, 1.*v) for v in S[:3]] + [xj*g]
        for i in range(3): strip(p, E[i], E[i + 1], sheet_tint(p, 1. if i == 0 else None), place)
        for h in S[1:3]: hoop(p, h)
        C = np.stack([xj*g, LY, LZ], 1); p.rod('Steel', C + [[0, 0, -.01]]*len(C), .045, 6, FRAME)
    # azimuths: the ends of the corridor roofs, and even steps between them
    az, rm = [], []; edge = np.arctan2(LY, xj); side = np.linspace(edge[-1], pi - edge[-1], 31)
    for base, mirror in ((0, 1), (pi, -1)):
        az += list(edge + base) + list(side[1:-1] + base); rm += list(rj) + [R0]*29
    az, rm = np.array(az), np.array(rm); T = np.linspace(0, 1, 13)[1:]; n = len(az); hue = np.array([p.r.uniform(.92, 1.03) for _ in range(RIBS)]); base = lin('f8f4ea')
    ribs = np.sort(np.array([-a1 + i*2*a1/5 + pi/2 + k*pi for i in range(6) for k in (0, 1)] + [s*radians(13) + k*pi for s in (-1, 1) for k in (0, 1)]) % tau)
    for S, g in ((0., 1), (.02, -1)):
        def at(r, a): z = float(cap_z(r)); m = np.array([r*cos(a), r*sin(a), z - (EAVE - .01 + H0 - RS)])/RS; return np.array([r*cos(a), r*sin(a), z]) - m*S, m
        for i in range(n):
            j = (i + 1) % n; b = (az[i] + ((az[j] - az[i]) % tau)/2) % tau; k = hue[int(np.searchsorted(ribs, b)) % RIBS]
            for u, v in zip(np.r_[0, T[:-1]], T):
                Q = [at(rm[i]*v, az[i]), at(rm[j]*v, az[j]), at(rm[j]*u, az[j]), at(rm[i]*u, az[i])]; uv = [(az[i]*2, v*3), (az[i]*2 + ((az[j] - az[i]) % tau)*2, v*3), (az[i]*2 + ((az[j] - az[i]) % tau)*2, u*3), (az[i]*2, u*3)]; dirt = lambda t: base*k*(1. if t < .6 else 1 - .16*(t - .6)/.4)*(1. if g > 0 else 1.06)
                if u == 0: Q, uv, c = Q[:3], uv[:3], [dirt(v), dirt(v), dirt(0)]
                else: c = [dirt(v), dirt(v), dirt(u), dirt(u)]
                p.oriented('Roof', [x for x, _ in Q], [m*g for _, m in Q], uv, [(0, 1, 2), (0, 2, 3)][:len(Q) - 2], np.array(c))
    for i in range(n):
        j = (i + 1) % n; e = [at2(rm[i], az[i]), at2(rm[j], az[j])]; p.quad('Roof', [e[0][0], e[1][0], e[1][1], e[0][1]], (cos(az[i])*.5, sin(az[i])*.5, -.8), None, 'd8cfba')
    for a in ribs:
        top = R0; c = abs((a + pi/2) % pi - pi/2)
        if c < edge[-1] - .01: y = np.interp(c, edge[n_//2:], LY[n_//2:]); top = float(cap_r(np.interp(y, LY[n_//2:], LZ[n_//2:])))
        r = np.linspace(.12, top - .01, 14); C = np.stack([r*cos(a), r*sin(a), cap_z(r)], 1); N = (C - [0, 0, EAVE - .01 + H0 - RS])/RS; U = np.tile([-sin(a), cos(a), 0], (14, 1)); p.bar('Steel', C, U, N, .05, -.09, -.012, FRAME); p.bar('Steel', C, U, N, .06, -.004, .022, 'cdc9bd')
    zt = float(cap_z(0)); p.lathe('Steel', [(0, zt - .11), (.16, zt - .11), (.16, zt + .012), (.13, zt + .03), (0, zt + .035)], 12, 'cdc9bd')
    for s in (-1, 1):       # ring that carries the dome over the windows
        l = Line([(R0*sin(a)*.985, s*-R0*cos(a)*.985) for a in np.linspace(-a1, a1, 21)], -s); p.sweep('Steel', l, [(-.12, EAVE - .03), (.0, EAVE - .03), (.0, EAVE + .02), (-.12, EAVE + .02)], FRAME, caps=(True, True), smooth=True)
    p.hit = [dict(middle=[0, 0, 1.1], size=[5.8, 5.8, 3.6]), dict(middle=[0, 0, .9], size=[8, 3.6, 3.2])]; return p


def at2(r, a):
    o = np.array([0, 0, EAVE - .01 + H0 - RS]); P_ = np.array([r*cos(a), r*sin(a), float(cap_z(r))]); return P_, P_ - (P_ - o)/RS*.02


def pillar_piece():
    p = Piece('DomePillar', 'Pillar under the rotunda, round ends, on a stone foot', limit=6000, seed=15); p.hit = [pillar(p, 0, 0, .78, .52, LOW + .01)]; return p


# ---- the stairs
def flight():
    p = Piece('DomeFlight', 'Ten steps down, 3 m on and 1.5 m down', limit=15000, seed=16)
    with p.at(SHEAR): straight(p, 0, 3, [0, 1, 2, 3], [.5, 1.5, 2.5], [.5, 1.5, 2.5], [P, P, W], floor=False)
    stairs(p, FLOORY); p.hit = [dict(middle=[x + .5, 0, -.5*(x + .5) + .9], size=[1, 3.6, 3.4]) for x in (0, 1, 2)]; return p


def rest():
    p = Piece('DomeRest', 'Landing between two flights, on its own wall', limit=8000, seed=17); straight(p, 0, 1.5, [0, .75, 1.5], [.75], [.75], [P, W]); h = pillar(p, .75, 0, 1.15, .28, LOW + .01, ground=-13.5); p.hit = [h, dict(middle=[.75, 0, .9], size=[1.5, 3.6, 3.2])]; return p


def foot():
    p = Piece('DomeFoot', 'Way in at the ground, open at the far end', limit=12000, seed=18); L = 2.3; straight(p, 0, L, [0, 1.15, L], [.8, 1.6], [.5, 1.5], [P, W, P], caps=(False, True), floor=False)
    return entrance(p, L)


def entrance(p, L):
    q = HALF; p.plate('Floor', [(0, -FLOORY), (L + .034, -FLOORY), (L + .034, FLOORY), (0, FLOORY)], 0.)
    for i in (1, 2): p.box('Floor', (L, -q + .14 - .02*i, -2.5), (L + .04 + .32*i, q - .14 + .02*i, -.16*i), 'e6e3da', bevel=.012, skip='xz')      # two steps for a pavement that lies lower
    for s in (-1, 1):      # stone wall that goes on into the ground
        y0, y1 = sorted((s*(q - .2), s*(q + .025))); p.box('Floor', (.002, y0, -2.5), (L + .04, y1, .16), 'd2cfc6', bevel=.012)
    p.quad('Floor', [(L + .034, -FLOORY, -.3), (L + .034, FLOORY, -.3), (L + .034, FLOORY, 0), (L + .034, -FLOORY, 0)], (1, 0, 0), None, 'dcd9d0'); p.quad('Floor', [(.004, -FLOORY, -2.5), (.004, FLOORY, -2.5), (.004, FLOORY, LOW + .08), (.004, -FLOORY, LOW + .08)], (-1, 0, 0), None, 'dcd9d0')      # under the last step; under the stairs
    for s in (-1, 1): y0, y1 = sorted((s*(q - .15), s*(q + .012))); p.box('White', (L - .11, y0, .1), (L + .03, y1, EAVE - .02), 'eef0f0', bevel=.008)
    p.box('White', (L - .09, -q - .005, EAVE - .1), (L + .035, q + .005, EAVE + .03), 'eef0f0', bevel=.008)
    gable = [(LY[j] - LN[j, 0]*.03, LZ[j] - LN[j, 1]*.03) for j in range(2, n_ - 1)]; O = [(-LY[-3], EAVE), (LY[-3], EAVE)] + gable[::-1]; p.prism('White', O, L - .06, L - .02, tint='eff1f2'); p.box('Steel', (L - .02, -.02, EAVE), (L - .01, .02, EAVE + RISE - .02), FRAME, skip='x')
    hoop(p, L - .03, over=False); p.hit = [dict(middle=[L/2, s*q, -.1], size=[L, .4, 4.8]) for s in (-1, 1)] + [dict(middle=[L/2, 0, 2.8], size=[L, 3.6, .8])]; return p


PIECES = [deck, middle, pillar_piece, lambda: head('DomeHeadLeft', 1), lambda: head('DomeHeadRight', -1), head_on, flight, rest, foot]
