"""Two glass towers of Port Baku. Both are wedges: two broad sides that run to a narrow nose at the avenue and lean in as they rise.
The first (120 m) ends almost level, has upright fins and a round back; the second (165 m) climbs to a point over its nose and stands on a lobby with a white canopy."""
from base import *

def smooth(p, n):
    """A bent line with its corners rounded, cut into n equal pieces."""
    for _ in range(3): p = [p[0]] + [tuple(a[i]*(1 - t) + b[i]*t for i in (0, 1)) for a, b in zip(p, p[1:]) for t in (.25, .75)] + [p[-1]]
    d = [0.]
    for a, b in zip(p, p[1:]): d.append(d[-1] + dist(a, b))
    out = []
    for i in range(n + 1):
        s = d[-1]*i/n; j = min(len(p) - 2, max(k for k in range(len(d)) if d[k] <= s + 1e-9)); t = (s - d[j])/max(1e-9, d[j + 1] - d[j]); out.append(tuple(p[j][k]*(1 - t) + p[j + 1][k]*t for k in (0, 1)))
    return out

class Wedge:
    def __init__(w, H, back, lean, keep, skirt, yn, yb, behind=0.): w.behind = behind; w.H, w.back, w.lean, w.keep, w.skirt, w.yn, w.yb = H, back, lean, keep, skirt, yn, yb
    def curl(w, z): t = max(0, (z - w.skirt)/(w.H - w.skirt)); return max(0, (t - .16)/.84)**1.75 + .02*max(0, 1 - t/.16)
    def s(w, y): return min(1, max(0, (w.yb - y)/(w.yb - w.yn)))
    def top(w, y): return w.back + (w.H - w.back)*w.s(y)**.92
    def at(w, p, z, out=0.):
        c = w.curl(z); return (p[0]*(1 - (1 - w.keep)*c), p[1] + c*(w.lean*w.s(p[1]) - w.behind*(1 - w.s(p[1]))), z)
    def wall(w, pts, floor, tint, line, out=(0, 0)):
        """Panes between the points, floor by floor, cut off where the top edge runs."""
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            ta, tb = w.top(a[1]), w.top(b[1]); r = 0
            while w.skirt + r*floor < max(ta, tb) - .05:
                z0, z1 = w.skirt + r*floor, w.skirt + (r + 1)*floor; q = [w.at(a, min(z0, ta)), w.at(b, min(z0, tb)), w.at(b, min(z1, tb)), w.at(a, min(z1, ta))]
                if z0 >= ta - .05: q = q[1:]
                elif z0 >= tb - .05: q = [q[0], q[2], q[3]]
                m.face(pane_(tint(i, r)), *q); r += 1
                if z0 < min(ta, tb) - .2 and r > 1:
                    d = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized()*.06; u = lambda p, z: tuple(Vector(w.at(p, z)) + d); m.face(line, u(a, z0), u(b, z0), u(b, z0 + .16), u(a, z0 + .16)); m.face(line, u(a, z0 + .16), u(b, z0 + .16), w.at(b, z0 + .16), w.at(a, z0 + .16))
    def rib(w, p, d, wide, out, k, n=14, z0=None, over=0.):
        """An upright member that follows the bend of the wall at point p; d is the way outward."""
        d = Vector((*d, 0)).normalized(); t = Vector((-d.y, d.x, 0))*wide/2; lo = w.skirt if z0 is None else z0; hi = w.top(p[1]) + over; zs = [lo + (hi - lo)*i/n for i in range(n + 1)]
        c = lambda z, i, j: tuple(Vector(w.at(p, z)) + t*i + d*(out*j) - d*.05)
        for a, b in zip(zs, zs[1:]):
            m.face(k, c(a, -1, 1), c(a, 1, 1), c(b, 1, 1), c(b, -1, 1)); m.face(k, c(a, -1, 0), c(a, -1, 1), c(b, -1, 1), c(b, -1, 0)); m.face(k, c(a, 1, 1), c(a, 1, 0), c(b, 1, 0), c(b, 1, 1))
        m.face(k, c(hi, -1, 1), c(hi, 1, 1), c(hi, 1, 0), c(hi, -1, 0))
    def coping(w, pts, k, h=.9):
        """The top edge: a pale strip outside, a lid 1.2 m wide."""
        mid = Vector((0, w.yb - 10, 0))
        for a, b in zip(pts, pts[1:]):
            p, q = Vector(w.at(a, w.top(a[1]))), Vector(w.at(b, w.top(b[1]))); d = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized()*.12; u = Vector((0, 0, h))
            m.face(k, tuple(p + d - u*.4), tuple(q + d - u*.4), tuple(q + d + u), tuple(p + d + u)); m.face(k, tuple(p + d + u), tuple(q + d + u), tuple(q - d*5 + u), tuple(p - d*5 + u)); m.face(k, tuple(q - d*5 - u), tuple(p - d*5 - u), tuple(p - d*5 + u), tuple(q - d*5 + u))

def tower(w, left, right, back, floor, tint, line, nosek, recess, roof='8d959b'):
    """left runs from the back to the nose, right from the nose to the back, back from right to left (all seen from above, against the clock)."""
    w.wall(left, floor, tint, line); w.wall(right, floor, tint, line); w.wall(back, floor, tint, line)
    a, b = left[-1], right[0]; n = 4; pts = [(a[0] + (b[0] - a[0])*i/n, a[1] + recess + .001*i) for i in range(n + 1)]
    w.wall(pts, floor, nosek, line)
    for p, s in ((a, 1), (b, -1)):                                        # cheeks of the recessed nose
        zs = [w.skirt + (w.top(p[1]) - w.skirt)*i/14 for i in range(15)]
        for z0, z1 in zip(zs, zs[1:]):
            f = lambda z, o: w.at((p[0], p[1] + o), z); q = [f(z0, 0), f(z0, recess), f(z1, recess), f(z1, 0)]; m.face(line, *(q if s > 0 else q[::-1]))
    n = min(len(left), len(right)) - 1; R = right[::-1]; L = left
    lt = [w.at(p, w.top(p[1]) - .3) for p in L]; rt = [w.at(p, w.top(p[1]) - .3) for p in R]
    for i in range(n): m.face(roof, lt[i], lt[i + 1], rt[i + 1], rt[i])
    bt = [w.at(p, w.top(p[1]) - .3) for p in back]
    if len(back) > 2 and max(abs(p[1] - back[0][1]) for p in back) > 3: m.face(roof, *bt)
    for p in (left, right, back): w.coping(p, steel('b9c4cc'))
    return lt, rt

def PortBakuTower1(ring):
    w = Wedge(121., 116.5, 11., .74, 0., -27.4, 22., 7.); r = ring
    left = smooth([r[0], r[7]], 30); right = smooth([r[6], r[5]], 30); back = smooth([r[5], r[4], r[3], r[2], r[1], r[0]], 30)
    tint = lambda i, f: ('7f93a3', '879bab', '768b9d', '8fa3b2', '7b8fa1')[(i//5*2 + f//3 + (i*f) % 7//5) % 5] if f > 2 else ('4b5a66', '56656f')[(i//2 + f) % 2]
    tower(w, left, right, back, 4.03, tint, steel('8b9aa8'), lambda i, f: ('2c3a47', '334250', '26333f')[(i + f*2) % 3], 1.6)
    for side in (left, right, back):
        d = [(b[1] - a[1], a[0] - b[0]) for a, b in zip(side, side[1:])]
        for i in range(1, len(side) - 1): w.rib(side[i], d[i], .14, .42, steel('b4c2cd'), 7, 10.)
    for p, d in ((left[-1], (-1, -.55)), (right[0], (1, -.55)), (left[0], (-1, .4)), (right[-1], (1, .4))): w.rib(p, d, .5, .5, steel('8b98a4'), 14, 0., .8)
    prism('5b6066', ring, FOOT, .02, None, '5b6066')
    for z0, z1, g in ((9.2, 10.3, 1.0),):                                 # a white ledge where the mall's roof meets the glass
        q = [(x*1.02, y*1.02) for x, y in ring]; prism('dedbd2', q, z0, z1, 'dedbd2', 'c9c5bb')

def PortBakuTower2(ring):
    r = ring; w = Wedge(165., 122., 23., .62, 15., -29., 28.3, 4.)
    left = smooth([r[7], r[6], r[5], r[4]], 28); right = smooth([r[3], r[2], r[1], r[0]], 28); back = smooth([r[0], r[7]], 24)
    tint = lambda i, f: ('4f7392', '587d9c', '486a88', '6487a5', '537896')[(i//4*3 + f//4*2 + ((i*5 + f*3) % 11 == 0)) % 5]
    tower(w, left, right, back, 4.15, tint, steel('86a0b4'), lambda i, f: ('6f8ea6', '7a98af', '64839c')[(i + f) % 3], 1.)
    for side in (left, right, back):
        d = [(b[1] - a[1], a[0] - b[0]) for a, b in zip(side, side[1:])]
        for i in range(1, len(side) - 1): w.rib(side[i], d[i], .09, .13, steel('7d97ab'), 9)
    for p, d in ((left[-1], (-.75, -.9)), (right[0], (.75, -.9)), (left[0], (-1, .3)), (right[-1], (1, .3))): w.rib(p, d, .45, .55, steel('c9d5de'), 16, None, 1.2)
    # The lobby: glass set back under the skirt, white columns that lean, a pale soffit.
    whole = left + right[0:] + back[1:-1]; inner = [(x*.93, y*.93 + .3) for x, y in whole]; sk = [w.at(p, w.skirt)[:2] for p in whole]
    for i in range(len(whole)):
        j = (i + 1) % len(whole); a, b, c, d = sk[i], sk[j], inner[j], inner[i]
        m.face('e4e1d8', (*b, 15.), (*a, 15.), (*d, 15.), (*c, 15.)); m.face(steel('c9d5de'), *[(p[0]*1.004, p[1]*1.004, z) for p, z in ((a, 14.6), (b, 14.6), (b, 15.5), (a, 15.5))])
        if dist(c, d) > .05:
            m.face('8d8872', (*d, 0), (*c, 0), (*c, 15), (*d, 15)); e = Vector((c[1] - d[1], d[0] - c[0], 0)).normalized()*.05
            for z in range(4):
                g = ('c9a765', 'b99a5e', '9f936f', '7d8a86')[(i*3 + z) % 4]; u = lambda p, q, s: tuple(Vector((p[0] + (q[0] - p[0])*s, p[1] + (q[1] - p[1])*s, 0)) + e)
                p0, p1 = u(d, c, .05), u(d, c, .95); m.face(pane_(g), (p0[0], p0[1], z*3.7 + .15), (p1[0], p1[1], z*3.7 + .15), (p1[0], p1[1], z*3.7 + 3.6), (p0[0], p0[1], z*3.7 + 3.6))
    for i in range(0, len(whole), 5):
        a, c = Vector((*whole[i], 0)), Vector((*sk[i], 14.7)); rod('f1efe8', tuple(a*.985), tuple(c*Vector((.985, .985, 1)) if False else Vector((c.x*.985, c.y*.985, 14.7))), .32, 8)
    prism('b9b5aa', ring, FOOT, .05, 'b9b5aa', 'b9b5aa')
    pavilion()

def pavilion():
    """The entrance beside the tower: a white band that runs along the front, folds down at the far end, and a grey back that slopes to the ground."""
    f0, f1 = Vector((-1., -30.6, 0)), Vector((-45., -22.5, 0)); d = (f1 - f0).normalized(); inw = Vector((-d.y, d.x, 0)); inw = inw if inw.y > 0 else -inw; deep = 44.
    P = lambda s, t, z: tuple(f0 + (f1 - f0)*s + inw*t + Vector((0, 0, z))); lean = .09
    k, g = 'eeebe3', steel('8a939a')
    # the band above: front, lid, underside
    m.face(k, P(1, 0, 12.9), P(0, 0, 13.6), P(0, 0, 14.7), P(1, 0, 14.3)); m.face(g, P(1, 0, 14.3), P(0, 0, 14.7), P(0, deep*.55, 14.7), P(1, deep, 12.))
    m.face('d9d4c6', P(0, 0, 13.6), P(1, 0, 12.9), P(1, 6, 12.9), P(0, 6, 13.6))
    # the folded end
    m.face(k, P(1 - lean - .035, 0, FOOT), P(1 - lean - .035, 0, 0), P(.965, 0, 12.93), P(1, 0, 14.3), P(1.0, 0, 12.9), P(1 - lean, 0, 0), P(1 - lean, 0, FOOT)) if False else None
    for a, b, c, e in (((1 - lean, 0), (1 - lean - .03, 0), (.97, 12.95), (1, 12.9)),): m.face(k, P(a[0], 0, a[1]), P(b[0], 0, b[1]), P(c[0], 0, c[1]), P(e[0], 0, e[1]))
    q = [P(1 - lean, 0, FOOT), P(1 - lean, 0, 0), P(1, 0, 14.3), P(1.17, 7, 0), P(1.17, 7, FOOT)]                       # the grey wing that comes down to the ground
    m.face(g, *q); m.face(g, P(1.17, deep, 0), P(1.17, 7, 0), P(1, 0, 14.3), P(1, deep, 12.)); m.face(g, P(1.17, deep, FOOT), P(1.17, 7, FOOT), P(1.17, 7, 0), P(1.17, deep, 0))
    m.face(g, P(1 - lean, deep, FOOT), P(1.17, deep, FOOT), P(1.17, deep, 0), P(1, deep, 12.), P(1 - lean, deep, 0)); m.face('b9b5aa', P(1.17, 7, FOOT), P(1.17, deep, FOOT), P(1 - lean, deep, FOOT), P(1 - lean, 0, FOOT))
    m.face('d9d4c6', P(1 - lean - .03, 0, 0), P(1 - lean - .03, 3, 0), P(.97, 3, 12.95), P(.97, 0, 12.95))
    m.face(g, P(0, deep*.55, FOOT), P(1 - lean, deep, FOOT), P(1 - lean, deep, 0), P(1, deep, 12.), P(0, deep*.55, 14.7))
    # the glass, three metres back, warm inside
    n = 18; top = lambda s: 13.55 - .7*s; end = lambda z: 1 - lean - .03 + (.97 - 1 + lean + .03)*z/12.95
    for i in range(n):
        for j in range(3):
            z0, z1 = 13.4*j/3, 13.4*(j + 1)/3; q = [(end(z)*s, min(z, top(end(z)*s))) for s, z in ((i/n, z0), ((i + 1)/n, z0), ((i + 1)/n, z1), (i/n, z1))]
            c = ('d8b670', 'cfae6e', 'e0c283', 'b89a5c', 'a99a78')[(i*2 + j) % 5]; m.face('7c7462', *[P(s, 3, z) for s, z in q[::-1]]); mid = [sum(v[t] for v in q)/4 for t in (0, 1)]
            m.face(pane_(c), *[P(mid[0] + (s - mid[0])*.94, 2.94, mid[1] + (z - mid[1])*.97) for s, z in q[::-1]])
    for z in (FOOT,): m.face('b9b5aa', P(1 - lean, 0, z), P(1 - lean, deep, z), P(0, deep*.55, z), P(0, 0, z))
    m.face('b9b5aa', P(1 - lean, 0, FOOT), P(0, 0, FOOT), P(0, 0, .04), P(1 - lean, 0, .04)); m.face('b9b5aa', P(1 - lean, 0, .04), P(0, 0, .04), P(0, 3, .04), P(1 - lean, 3, .04))
