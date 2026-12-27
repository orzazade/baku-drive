"""The monument of the eternal flame at the end of the Alley of Martyrs: a star of two squares, four arches, eight pierced strips, a gilded dome.
Numbers read from photos: height 20.7 m, 10.6 m across the cornice, the walls 60 cm thick. The front (an arch) looks to -y."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, hypot
from laid import Piece, turn, skin, lin
import cut

STONE = 'dfbe8a'; R, T, Q = 5.25, .60, sqrt(.5); A = R*Q                              # tip of the star, thickness of the wall, half a square
TOP, SPRING, APEX, WIDE = 14.55, 9.65, 11.95, 1.20                                  # soffit, arches: where they bend, their tip, half their width


def star(r, chamfer=0.):
    """Sixteen corners, tips at 0, 45, 90 ... degrees."""
    k = r*Q/cos(pi/8); return [((r, k)[i % 2]*cos(i*pi/8 - pi/2), (r, k)[i % 2]*sin(i*pi/8 - pi/2)) for i in range(16)]


def frame(o, a, n):
    """(along, depth, z) -> metres: o a corner on the ground, a the way along the face, n the way into the wall."""
    return lambda s, d, z: (o[0] + a[0]*s + n[0]*d, o[1] + a[1]*s + n[1]*d, z)


def rot(p, w): return (p[0]*cos(w) - p[1]*sin(w), p[0]*sin(w) + p[1]*cos(w))


def tool(put, P, d0, d1):
    """An outline in (along, z) pushed through from depth d0 to d1, turned right side out."""
    n = len(P); V = [put(s, d, z) for d in (d0, d1) for s, z in P]; F = [tuple(range(n)), tuple(range(2*n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]; v = np.array(V); c = v.mean(0)
    vol = sum(np.dot(v[f[0]] - c, np.cross(v[f[i]] - c, v[f[i + 1]] - c)) for f in F for i in range(1, len(f) - 1)); return V, [f[::-1] for f in F] if vol < 0 else F


def arch(more=0., low=-4.):
    """Half an arch on one face, in (from the tip, z). more: how much narrower (for the plinth)."""
    h = APEX - SPRING; r = (h*h + WIDE*WIDE)/(2*WIDE); P = [(-.4, low), (WIDE/Q - more, low)]
    for i in range(11): z = h*i/10; P.append(((sqrt(r*r - z*z) - (r - WIDE))/Q - more*(1 - i/10), SPRING + z))
    return P[:-1] + [(.0, APEX), (-.4, APEX)]


def openings(more=0., low=-4.):
    """Cutters for the four arches: both faces of each of the four tips."""
    out = []
    for k in range(4):
        w = k*pi/2
        for e in (-1, 1): put = frame(rot((0, -R), w), rot((e*Q, Q), w), rot((-e*Q, Q), w)); out.append(tool(put, arch(more, low), -.3, T + .14))
    return out


def tower(p):
    lo, hi = .43, 12.72; tools = []
    for k in range(4):
        w = k*pi/2; put = frame(rot((0, -R), w), rot((1, 0), w), rot((0, 1), w))                       # the cut tip over each arch, with its hollow neck
        neck = [(-.5, 11.2), (.40, 11.2), (.40, 12.75)] + [(.40 - .40*(1 - cos(i/8*pi/2)) - .01*(i == 8), 12.75 + .85*sin(i/8*pi/2)) for i in range(1, 9)] + [(-.5, 13.6)]
        tools.append(tool(lambda s, d, z, q=put: q(d, s, z), neck, -.9, .9)); y = [(-.27, 12.0), (.27, 12.0), (.27, 12.75)] + [(.27*cos(i/6*pi/2)**.8, 12.75 + .42*sin(i/6*pi/2)) for i in range(1, 6)] + [(0, 13.20)]; y += [(-a, b) for a, b in y[-2:2:-1]] + [(-.27, 12.75)]; tools.append(tool(put, y, -.4, .47))
        w += pi/4; put = frame(rot((0, -R), w), rot((1, 0), w), rot((0, 1), w)); tools.append(tool(lambda s, d, z, q=put: q(d, s, z), [(-.6, -2.), (.285, -2.), (.285, 9.05), (-.02, 9.9), (-.6, 9.9)], -.7, .7))       # the blunt corner of each pillar
        for e in (-1, 1):
            v = rot((e*A*(sqrt(2) - 1), -A), k*pi/2); put = frame(v, rot((e, 0), k*pi/2), rot((0, 1), k*pi/2))             # from the hollow corner along the flat face
            for d, u, z in ((.12, 1.00, 13.04), (.24, .87, 12.88)):
                P = [(-.30 + .004, -.30), (d + .004, d), (u, d), (u, -.30)]; n = 4; V = [put(s, q, h) for h in (-1. - d, z) for s, q in P]; F = [(0, 1, 2, 3), (7, 6, 5, 4)] + [((i + 1) % 4, i, 4 + i, 4 + (i + 1) % 4) for i in range(4)]; vv = np.array(V); c = vv.mean(0); vol = sum(np.dot(vv[f[0]] - c, np.cross(vv[f[1]] - c, vv[f[2]] - c)) + np.dot(vv[f[0]] - c, np.cross(vv[f[2]] - c, vv[f[3]] - c)) for f in F); tools.append((V, F if vol > 0 else [f[::-1] for f in F]))
            tools.append(tool(put, [(.27, lo), (.73, lo), (.73, hi), (.27, hi)], .1, T + .2))
    tools += openings(); V, F = cut.cut(cut.pipe(star(R), star(R - T/Q), .06, TOP + .1), tools, [i*.9 for i in range(1, 17)] + [.5, 10.35, 11.25, 12.1, 13.3]); skin(p, 'Limestone', V, F, STONE)
    # plinth: it follows the steps beside the strips and carries a row of small leaves along its upper edge
    o = .13; steps = []
    for k in range(4):
        for e in (-1, 1):
            put = frame(rot((e*A*(sqrt(2) - 1), -A), k*pi/2), rot((e, 0), k*pi/2), rot((0, 1), k*pi/2))
            for d, u, g in ((-.012, 1.00, .009), (.11, .87, .004)): steps.append(tool(lambda s_, d_, z, q=put: q(s_, z, d_), [(-.6 + o/Q, -.6 - g), (d + o/Q + g, d), (u, d), (u, -.6 - g)], -5. - g, 1. + g))
    V, F = cut.cut(cut.pipe(star(R + o/Q), star(R - T/Q - o/Q), -3., .40), steps + openings(o)[:8], [.0, .2]); skin(p, 'Limestone', V, F, 'd8b685')
    for k in range(4):
        for e in (-1, 1):
            w = k*pi/2; c = np.array([e*A*(sqrt(2) - 1), -A]); v = np.array([e*(A + o)*(sqrt(2) - 1), -A - o]); m = np.array([e*Q, Q]); jamb = np.array([0, -R - o/Q]) + m*(WIDE/Q + .02)
            for a, b, n in ((jamb, v + m*.30, (e*Q, -Q)), (c + [e*1.0, -o], [e*(A - .16), -A - o], (0, -1)), (c + [e*.87, .012], c + [e*1.0, .012], (0, -1)), (c + [e*(.11 + o/Q), .11], c + [e*.87, .11], (0, -1))):
                a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); u = (b - a)/L; n_ = max(1, round(L/.12))
                for j in range(n_): leaf(p, np.array(rot(a + u*L*(j + .5)/n_, w)), np.array(rot(u, w)), np.array(rot(n, w)), L/n_*.98)
    lattices(p, lo, hi); necks(p); crown(p); floor(p)


def leaf(p, c, u, n, w):
    """One leaf of the carved edge: a small wedge leaning against the wall."""
    P = [c - u*w/2, c + u*w/2, c + u*w/2 - n*.12, c - u*w/2 - n*.12]; V = np.array([(*q, .385) for q in P] + [(*(c + n*.012), .37), (*(c - n*.11), .475)]); F = [(0, 4, 5), (4, 1, 5), (1, 2, 5), (3, 0, 5), (2, 3, 5), (0, 3, 2), (0, 2, 1), (0, 1, 4)]
    c0 = V.mean(0); F = [f if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), V[list(f)].mean(0) - c0) > 0 else f[::-1] for f in F]; skin(p, 'Limestone', V, F, 'd8b688')


def lattices(p, lo, hi):
    """Eight strips of pierced stone: sixteen eight-pointed stars each, in fields of three and one."""
    wide, cell, gap = .456, .612, 0.; fields = (3, 1)*4; gap = (hi - lo - .08 - 16*cell)/8; cells = []; ribs = []; z = lo + .06; cells.append((lo - .02, z, []))
    ngon = lambda x, y, r, n, a=0.: [(x + r*cos(a + i/n*tau), y + r*sin(a + i/n*tau)) for i in range(n)]
    for m in fields:
        for j in range(m):
            c = z + (j + .5)*cell; holes = []; cells.append((c - cell/2, c + cell/2, holes)); holes.append([(( .074, .050)[i % 2]*cos(i*pi/8), c + (.074, .050)[i % 2]*sin(i*pi/8)) for i in range(16)])
            for i in range(8):
                a = i*pi/4 + pi/8; e, f = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); holes.append([tuple(np.array([0, c]) + e*r + f*w) for r, w in ((.088, 0), (.130, -.043), (.168, -.034), (.186, 0), (.168, .034), (.130, .043))])
            for x in (-1, 1):
                for y in (-1, 1): holes.append([(x*q, c + y*h) for q, h in ((.226, .115), (.226, .205), (.196, .188), (.196, .135))][::x*y]); holes.append([(x*q, c + y*h) for q, h in ((.088, .205), (.170, .205), (.185, .235), (.085, .272), (.050, .240))][::x*y])
                holes.append([(x*q, c + h) for q, h in ((.226, -.080), (.226, .080), (.204, .035), (.204, -.035))][::x])
            holes.append([(-.03, c + .235), (0, c + .212), (.03, c + .235), (0, c + .282)]); holes.append([(-.03, c - .235), (0, c - .282), (.03, c - .235), (0, c - .212)])
        z += m*cell + gap; ribs.append(z - gap/2); cells.append((z - gap, z if len(ribs) < 8 else hi + .02, []))
    V, F = cut.pierced(cells, wide + .006, .10)
    for k in range(4):
        for e in (-1, 1):
            with p.at(turn(z=k*90)@turn(at=(e*(A*(sqrt(2) - 1) + .50), -A + .29, 0))):
                skin(p, 'Limestone', V, F, STONE); [p.box('Limestone', (x - .012, .0, lo - .02), (x + .012, .10, hi + .02), STONE) for x in (-.2402, .2402)]
                for z in ribs[:-1]:
                    for x in (-1, 1): p.rod('Limestone', [(x*.27, .0, z + .055), (0, 0, z - .012)], .014, 4, STONE); p.rod('Limestone', [(x*.27, .0, z - .055), (0, 0, z + .012)], .014, 4, STONE)


def necks(p):
    """The fluted plate on the cut tip over each arch."""
    for k in range(4):
        with p.at(z=k*90):
            y = -R + .40
            for i in range(7): x = (i - 3)*.088; p.rod('Limestone', [(x, y + .012, 12.02), (x, y + .012, 12.78), (x*.97, y - .045, 13.0 - .02*abs(i - 3)), (x*.93, y - .15, 13.2 - .05*abs(i - 3))], .032, 6, 'd8b688')
            p.box('Limestone', (-.42, y - .05, 11.90), (.42, y + .2, 11.985), 'd8b688', bevel=.02)


def crown(p):
    """Cornice with a row of hanging leaves, low drum, dome with gilded ribs and its lid."""
    octa = lambda r: [(r*cos(i*pi/4 - pi/2), r*sin(i*pi/4 - pi/2)) for i in range(8)]; hole = octa(3.55)
    for r, z0, z1, c in ((5.24, TOP, 14.93, STONE), (5.06, 14.90, 15.62, 'c8a676'), (5.43, 15.60, 15.80, STONE), (4.62, 15.76, 16.58, STONE)): V, F = cut.cut(cut.pipe(octa(r), hole, z0, z1), [], [], [((0, 0, 0), (cos(q), sin(q), 0)) for q in (pi/8, 3*pi/8, 5*pi/8, 7*pi/8)]); skin(p, 'Limestone', V, F, c)
    side = 2*5.06*sin(pi/8); m = 13; w = side/m; face = 5.06*cos(pi/8)
    for k in range(8):
        with p.at(z=k*45 + 22.5):
            for j in range(m):
                x = (j - (m - 1)/2)*w; T_ = [(-w/2 + .002, 15.62), (-w/2 + .002, 15.565), (-w/2 + .025, 15.50), (-w/2 + .048, 15.40)]; T_ = T_ + [(-a, b) for a, b in T_[::-1]]
                with p.at(at=(x, -face, 0)):
                    p.prism('Limestone', T_, -.15, .02, 'y', STONE); G = []
                    for h, d, z in ((.0, .0, 14.985), (.030, .045, 15.03), (.055, .085, 15.12), (.070, .13, 15.21), (w/2 - .048, .20, 15.33), (w/2 - .044, .215, 15.36), (w/2 - .044, .215, 15.60), (0, 0, 15.60)): G.append([(-h, .03 if h else 0, z), (-h, -d*.45, z), (-h*.45, -d*.9, z), (0, -d - .012*(d > 0), z), (h*.45, -d*.9, z), (h, -d*.45, z), (h, .03 if h else 0, z), (-h, .03 if h else 0, z)])
                    G = np.array(G)
                    for i in range(len(G) - 1):
                        for q in range(7):
                            f = [G[i, q], G[i, q + 1], G[i + 1, q + 1], G[i + 1, q]]; f = [f[t] for t in range(4) if np.linalg.norm(f[t] - f[t - 1]) > 1e-6]
                            if len(f) > 2: p.poly('Limestone', f, tint=STONE)
                with p.at(at=(x + w/2, -face, 0)): p.prism('Limestone', [(-w*.40, 15.16), (-w*.36, 15.05), (-w*.2, 14.975), (w*.2, 14.975), (w*.36, 15.05), (w*.40, 15.16)], -.05, .01, 'y', 'd4b282')
            p.box('Limestone', (-side/2 + .02, -face - .035, 14.925), (side/2 - .02, -face + .02, 14.965), STONE); p.box('Limestone', (-side/2*1.045, -face - .27, 15.66), (side/2*1.045, -face, 15.72), STONE)
    out = [(3.70, 16.50), (3.72, 16.75), (3.69, 17.30), (3.58, 17.75), (3.41, 18.15), (3.16, 18.55), (2.82, 18.92), (2.38, 19.27), (1.89, 19.57), (1.37, 19.83), (.9, 20.02), (0., 20.20)]; inn = [(0., 19.70), (1.1, 19.45), (2.0, 19.0), (2.7, 18.35), (3.10, 17.6), (3.26, 16.9), (3.28, 16.42)]
    p.lathe('Limestone', inn, 64, '4a3a2c', sharp=50); p.lathe('Limestone', [(3.28, 16.42), (3.70, 16.42)], 64, STONE); p.lathe('Limestone', [(3.70, 16.42)] + out, 64, 'd6b586', sharp=50)
    zz = np.array([z for _, z in out]); rr = np.array([r for r, _ in out]); ball = lambda a, z, o=.03: ((np.interp(z, zz, rr) + o)*cos(a), (np.interp(z, zz, rr) + o)*sin(a), z + o*.4)
    bend = ((0., 16.55), (.012, 17.1), (.045, 17.7), (.10, 18.2), (.18, 18.62), (.27, 18.88), (.3927, 19.06)); hz = np.linspace(16.55, 19.06, 22); ha = np.interp(hz, [b for _, b in bend], [a for a, _ in bend])
    for k in range(8):
        c = k*pi/4 - pi/2
        for e in (-1, 1):
            p.rod('Gilt', [ball(c + e*a, z) for a, z in zip(ha, hz)], .048, 6, 'ffd070'); q = ha > .14; s = [(c + e*(pi/4 - .3927*2 + a2), z) for a2, z in ()]
            i = np.linspace(.17, 0., 8); p.rod('Gilt', [ball(c + e*a, 18.60 + .46*(1 - (a/.17)**1.6)) for a in i], .036, 6, 'ffd070')
    S = [((1.18, .98)[i % 2]*cos(i*pi/8 - pi/2), (1.18, .98)[i % 2]*sin(i*pi/8 - pi/2)) for i in range(16)]; V, F = cut.prism(S, 19.90, 20.02); skin(p, 'Gilt', V, [(f[0], f[i], f[i + 1]) for f in F[2:] for i in (1, 2)] + [(0, (i + 1) % 16, i) for i in range(1, 15)], 'ffcf72')
    V = [(x*1.0, y*1.0, 20.02) for x, y in S] + [(0, 0, 20.72)]; skin(p, 'Limestone', V, [(i, (i + 1) % 16, 16) for i in range(16)], 'e6c890')
    for a in range(8): w = a*pi/4 - pi/2; p.rod('Limestone', [(.02*cos(w), .02*sin(w), 19.62), (3.2*cos(w + .5), 3.2*sin(w + .5), 17.0)], .03, 4, '2b231c')
    for k in range(8):
        with p.at(z=k*45): p.box('Iron', (-.16, -4.10, 16.62), (.16, -3.96, 16.78), '15171a', bevel=.02); p.box('Iron', (-.03, -4.05, 16.55), (.03, -4.0, 16.65), '15171a')


def floor(p):
    """Polished dark floor, one step up, and the bronze star with its burner."""
    P = []
    for k in range(4): P += [rot(q, k*pi/2) for q in ((-1.16, -3.42), (-1.16, -4.02), (1.16, -4.02), (1.16, -3.42), (3.35, -3.35))]
    V, F = cut.cut(cut.prism(P, -.5, .12), [], [], [((i*.8 + .02, 0, 0), (1, 0, 0)) for i in range(-5, 6)] + [((0, i*.8 + .02, 0), (0, 1, 0)) for i in range(-5, 6)]); skin(p, 'Polished', V, F, '3a3c40')
    for i in range(-4, 5):
        for a in (0, 90):
            with p.at(z=a): L = 4.0 if abs(i*.8) < 1.1 else 3.05; p.box('Granite', (i*.8 - .003, -L, .10), (i*.8 + .003, L, .1206), '1b1c1e')
    H, r1, r2, z0 = .52, 1.92, .74, .125; C = np.array([0, 0, z0 + H]); S = [np.array([(r1, r2)[i % 2]*cos(i*pi/8 - pi/2 + pi/8), (r1, r2)[i % 2]*sin(i*pi/8 - pi/2 + pi/8), 0]) for i in range(16)]; n = 7
    for i in range(16):
        a, b = S[i] + [0, 0, z0 + .035], S[(i + 1) % 16] + [0, 0, z0 + .035]; G = [[C*(1 - t) + (a*(1 - u) + b*u)*t for u in np.linspace(0, 1, n)] for t in np.linspace(.03, 1, n + 3)]; r = np.random.default_rng(i); tone = lin('9a7a48')*(.85 + .3*np.linspace(0, 1, n + 3)[:, None, None])*np.array([1, .97, .9]); tone = np.broadcast_to(tone, (n + 3, n, 3))*(1 + .12*(r.random((n + 3, n, 1)) - .5))*np.linspace(.55, 1.05, n + 3)[:, None, None]
        p.grid('Bronze', G, tints=tone); p.poly('Bronze', [S[i] + [0, 0, z0 - .03], S[(i + 1) % 16] + [0, 0, z0 - .03], b, a], tint='6d5632')
        p.poly('Bronze', [C*(1 - .03) + b*.03, C*(1 - .03) + a*.03, C + [0, 0, .01]][::-1], tint='4a3a24')
    p.poly('Bronze', [s + [0, 0, z0 - .03] for s in S[1::2]][::-1], tint='4a3a24')
    for i in range(0, 16, 2): p.poly('Bronze', [S[i] + [0, 0, z0 - .03], S[i - 1] + [0, 0, z0 - .03], S[(i + 1) % 16] + [0, 0, z0 - .03]], tint='4a3a24')
    p.lathe('Bronze', [(0, z0 + H - .06), (.15, z0 + H - .06), (.17, z0 + H + .02), (.12, z0 + H + .10), (.10, z0 + H + .11), (.10, z0 + H + .21), (.125, z0 + H + .23), (.06, z0 + H + .29), (.045, z0 + H + .37), (0, z0 + H + .44)], 16, '3d3226', sharp=25)


def fire(p):
    """Flame blown by the sea wind: twisted tongues, closed, hot and yellow at the burner, orange at the ends."""
    r = np.random.default_rng(12)
    for i in range(26):
        a = r.uniform(0, tau); lean = np.array([.62, .22])*r.uniform(.5, 1.5); L = r.uniform(.6, 1.5)*(1.1 if i < 6 else .8); w = r.uniform(.05, .11); b = np.array([.10*cos(a), .10*sin(a), .125 + .56 + r.uniform(.02, .16)]); n, m = 13, 9; G, C = [], []; q = r.uniform(0, tau, 4)
        for j in range(n):
            t = j/(n - 1); c = b + [lean[0]*L*t**1.3 + .10*sin(t*7 + q[0])*t, lean[1]*L*t**1.3 + .10*sin(t*6 + q[1])*t, L*t*(.72 - .25*t)]; s = w*(.35 + 1.5*sin(pi*min(1, t*1.05)**.75))*(1 - t)**.45 if 0 < t < 1 else 0.; tw = q[2] + 2.6*t
            G.append([c + s*np.array([cos(u)*cos(tw) - .42*sin(u)*sin(tw), cos(u)*sin(tw) + .42*sin(u)*cos(tw), .35*s*sin(3*u + q[3] + t*9)/max(w, .01)]) for u in np.arange(m + 1)/m*tau]); k = min(1, t*1.25); C.append([np.array([1, .62, .16])*(1 - k) + np.array([1, .20, .015])*k]*(m + 1))
        G = np.array(G); G[:, -1] = G[:, 0]; p.grid('Flame', G, round_=True, tints=C)


def EternalFlame(): p = Piece('EternalFlame', 'Monument of the eternal flame: star-shaped stone tower with four arches, pierced strips and a gilded dome, 20.7 m; burner without its fire', limit=350000, seed=3); tower(p); return p


def EternalFlameFire(): p = Piece('EternalFlameFire', 'The fire of the burner, material Flame; stands on the same spot as EternalFlame', hit=None, limit=6000, seed=4); p.about = {'hangs': True}; fire(p); return p


PIECES = [EternalFlame, EternalFlameFire]
