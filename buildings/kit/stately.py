"""Parts of a stone front in plain closed bodies, laid on a faced.Side (u along, o outwards, z up): walls with openings, windows, hoods, gables, balusters, columns, cornices, grooved courses, steep roofs.
An opening is (middle, width, foot, top, round) ; round: None or the height of its arch (half the width for a half circle). dice, STONE and FRAME are set by the building."""
import numpy as np
from math import sin, cos, pi, tau
import bodies as b
from curtain import lay as put

dice = np.random.default_rng(1)
STONE, FRAME, DARK = np.array([.50, .45, .345]), np.array([.62, .62, .60]), np.array([.012, .013, .014])


def arch(u, w, top, r, n=12, grow=0.):
    """Points of the arch of an opening from its left spring to its right one."""
    a = np.linspace(pi, 0, n + 1); return [(u + (w/2 + grow)*cos(t), top - r + (r + grow)*sin(t)) for t in a]


def wall(s, u0, u1, z0, z1, holes=(), o0=-.45, o1=0., mat='HeroStone', tone=None):
    """A thick wall with openings. Openings that stand over each other must have the same middle; the widest decides the strip."""
    tone = STONE if tone is None else tone; rows = {}
    for h in holes: rows.setdefault(round(h[0], 3), []).append(h)
    at = u0
    for m in sorted(rows):
        H = sorted(rows[m], key=lambda h: h[2]); w = max(h[1] for h in H); a, c = m - w/2, m + w/2
        if a - at > .001: s.box(at, a, o0, o1, z0, z1, mat, tone)
        z = z0
        for _, v, f, t, r in H:
            if f - z > .001: s.box(a, c, o0, o1, z, f, mat, tone)
            if w - v > .002: s.box([a, m + v/2], [m - v/2, c], o0, o1, f, t, mat, tone)
            if r:
                p = arch(m, v, t, r); s.plate([(m - v/2, t)] + p[:len(p)//2 + 1], o0, o1, mat, tone); s.plate(p[len(p)//2:] + [(m + v/2, t)], o0, o1, mat, tone)
            z = t
        if z1 - z > .001: s.box(a, c, o0, o1, z, z1, mat, tone)
        at = c
    if u1 - at > .001: s.box(at, u1, o0, o1, z0, z1, mat, tone)


def window(s, h, k=None, o=-.22, split=(2, 3), tone=None, bar=.06, mat='HeroPaint'):
    """Glass with a frame in an opening. split: panes across and up; the upper light is as high as one of them."""
    m, w, f, t, r = h; tone = FRAME if tone is None else tone; k = int(dice.integers(0, 24)) if k is None else k; a, c = m - w/2, m + w/2; s.pane(a - .02, c + .02, f - .02, t + .02, o - .02, k); g = .003
    s.box([a - .03, c - bar - .02], [a + bar + .02, c + .03], o - .05, o + .05, f - .02, t, mat, tone); s.box(a, c, o - .05, o + .05 - g, f - .02, f + bar + .03, mat, tone)
    if r:
        p, q = arch(m, w, t, r, grow=.03), arch(m, w, t, r, grow=-bar - .02); s.plate(p + q[::-1], o - .05, o + .05 + g, mat, tone)
    else: s.box(a, c, o - .05, o + .05 - g, t - bar - .02, t + .02, mat, tone)
    n, v = split; top = t - (r or 0)
    for i in range(1, n): x = a + w*i/n; s.box(x - bar/2, x + bar/2, o - .045, o + .04, f, t - (.02 if r else 0), mat, tone)
    for i in range(1, v + (1 if r else 0)): z = f + (top - f)*i/v; s.box(a, c, o - .045, o + .036, z - bar/2, z + bar/2, mat, tone)


def surround(s, h, wide=.2, out=.06, tone=None, key=True, foot=True):
    """A flat stone frame round an opening, with a keystone."""
    m, w, f, t, r = h; tone = STONE*1.03 if tone is None else tone; a, c = m - w/2, m + w/2
    if r: p, q = arch(m, w, t, r, grow=wide), arch(m, w, t, r); s.plate(p + q[::-1], 0., out, 'HeroStone', tone); top = t - r
    else: s.box(a - wide, c + wide, 0., out, t, t + wide, 'HeroStone', tone); top = t
    s.box([a - wide, c], [a, c + wide], 0., out - .002, f if foot else f - .1, top, 'HeroStone', tone)
    if key: s.plate([(m - .10, t - .03), (m + .10, t - .03), (m + .15, t + wide + .07), (m - .15, t + wide + .07)], 0., out + .05, 'HeroStone', tone)


def sill(s, h, past=.22, tone=None): m, w, f, *_ = h; s.box(m - w/2 - past, m + w/2 + past, -.23, .13, f - .13, f - .004, 'HeroStone', STONE*.97 if tone is None else tone)


def hood(s, h, up=.28, past=.34, out=.30, gable=0., tone=None):
    """A little roof over an opening: a flat ledge, or a gable of the given height."""
    m, w, _, t, _ = h; tone = STONE*.98 if tone is None else tone; a, c, z = m - w/2 - past, m + w/2 + past, t + up; s.box(a + .12, c - .12, -.02, out*.45, z - .10, z, 'HeroStone', tone); s.box(a + .05, c - .05, -.02, out*.75, z, z + .06, 'HeroStone', tone); s.box(a, c, -.02, out, z + .06, z + .15, 'HeroStone', tone)
    if gable:
        z += .15; s.plate([(a + .1, z - .01), (c - .1, z - .01), (m, z + gable - .1)], -.02, out*.4, 'HeroStone', tone); k = .13
        for q in ((a, 1), (c, -1)): s.plate([(q[0], z), (q[0] + q[1]*.28, z), (m, z + gable - k), (m, z + gable)], -.02, out + .004*q[1], 'HeroStone', tone)


def turn(at, prof, mat, tone, n=16, half=False):
    """A round body about an upright line at (x, y): prof [(radius, height)] from below to above."""
    P = np.array(prof, float); a = np.arange(n + 1)*tau/n; c = np.stack([np.cos(a), np.sin(a)], 1); d = np.diff(P, axis=0); m = np.stack([d[:, 1], -d[:, 0]], 1); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]; V, N, F, U, k = [], [], [], [], 0; s = b.SIZE.get(mat, 2.)
    for i in range(len(d)):
        for j in (0, 1): r, z = P[i + j]; V.append(np.column_stack([at[0] + r*c[:, 0], at[1] + r*c[:, 1], np.full(n + 1, z)])); N.append(np.column_stack([c*m[i, 0], np.full(n + 1, m[i, 1])])); U.append(np.column_stack([a*max(P[:, 0])/s, np.full(n + 1, z/s)]))
        q = np.arange(n); F.append(np.concatenate([np.stack([k + q, k + q + 1, k + n + 2 + q], 1), np.stack([k + q, k + n + 2 + q, k + n + 1 + q], 1)])); k += 2*(n + 1)
    V = np.concatenate(V); F = np.concatenate(F); t = V[F]; F = F[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]; put(mat, V, np.concatenate(N), F, np.concatenate(U), np.broadcast_to(np.asarray(tone, float), V.shape))


def balusters(s, u0, u1, z0, z1, o0, o1, tone=None, step=.24, posts=True):
    """A row of small vases between a foot rail and a hand rail."""
    tone = STONE if tone is None else tone; s.box(u0, u1, o0, o1, z0, z0 + .10, 'HeroStone', tone); s.box(u0, u1, o0 - .02, o1 + .02, z1 - .12, z1, 'HeroStone', tone); n = max(1, int((u1 - u0 - .1)/step)); h = z1 - z0 - .22; r = min(.075, (o1 - o0)*.42)
    for u in u0 + (np.arange(n) + .5)*(u1 - u0)/n: turn(s.at(u, (o0 + o1)/2), [(r*.8, z0 + .09), (r*.8, z0 + .10 + h*.10), (r*.45, z0 + .10 + h*.2), (r, z0 + .10 + h*.42), (r*.5, z0 + .10 + h*.78), (r*.85, z0 + .10 + h*.93), (r*.85, z1 - .11)], 'HeroStone', tone, 8)


def column(s, u, o, z0, z1, r, tone=None, n=20, plinth=True, fancy=False):
    """A round column with foot and head."""
    tone = STONE*1.02 if tone is None else tone; c = s.at(u, o); q = r*1.38; h = z1 - z0
    if plinth: s.box(u - q, u + q, o - q, o + q, z0, z0 + r*.5, 'HeroStone', tone)
    f = z0 + r*.5; prof = [(r*1.3, f - .01), (r*1.34, f + r*.12), (r*1.3, f + r*.26), (r*1.12, f + r*.34), (r*1.18, f + r*.46), (r*1.03, f + r*.6), (r, f + r*.8), (r*.98, z0 + h*.4), (r*.86, z1 - r*1.35), (r*.95, z1 - r*1.27), (r*.86, z1 - r*1.17), (r*.86, z1 - r*.85)]
    prof += [(r*1.12, z1 - r*.66), (r*1.18, z1 - r*.36)] if not fancy else [(r*1.05, z1 - r*.80), (r*.95, z1 - r*.62), (r*1.22, z1 - r*.36)]
    turn(c, prof, 'HeroStone', tone, n); s.box(u - q*.97, u + q*.97, o - q*.97, o + q*.97, z1 - r*.37, z1, 'HeroStone', tone)


CORNICE = [(0, 0), (.08, 0), (.08, .16), (.20, .24), (.20, .34), (.55, .40), (.55, .62), (.66, .74), (.66, .82), (0, .90)]


def moulding(s, u0, u1, z, prof=None, deep=1., high=1., mat='HeroStone', tone=None, o=0.):
    """A straight ledge with an outline, closed at both ends."""
    prof = CORNICE if prof is None else prof; tone = STONE*.97 if tone is None else tone; P = [(-.03, prof[0][1]*high)] + [(p*deep, q*high) for p, q in prof if p > 0 or q > 0] + [(-.03, prof[-1][1]*high)]; a, c = s.at(u0 + .003, o), s.at(u1 - .003, o); b.along([(*c, z), (*a, z)], P, mat, tone)


def ledge(points, z, prof=None, deep=1., high=1., mat='HeroStone', tone=None, close=False):
    """The same ledge round corners: points (x, y) with the outside to the right of the way."""
    prof = CORNICE if prof is None else prof; tone = STONE*.97 if tone is None else tone; P = [(-.05, prof[0][1]*high)] + [(p*deep, q*high) for p, q in prof if p > 0 or q > 0] + [(-.05, prof[-1][1]*high)]; b.along([(*p, z) for p in points[::-1]], P, mat, tone)


def courses(s, u0, u1, z0, z1, h=.45, o=.05, gap=.035, holes=(), tone=None, back=True):
    """Grooved stone: courses with a dark line between them, cut out round the openings (arched ones above their spring only as boxes)."""
    tone = STONE if tone is None else tone; n = max(1, round((z1 - z0)/h)); Z = np.linspace(z0, z1, n + 1)
    for i in range(n):
        a, c = Z[i] + gap/2, Z[i + 1] - gap/2; cut = []
        for m, w, f, t, r in holes:
            if f < c - .01 and t > a + .01:
                v = w/2
                if r and a > t - r: v = w/2*max(0., 1 - ((a - t + r)/r)**2)**.5
                cut.append((m - v, m + v))
        e = [u0] + [x for q in sorted(cut) for x in q] + [u1]; U0, U1 = np.array(e[::2]), np.array(e[1::2]); ok = U1 - U0 > .03
        if ok.any(): s.box(U0[ok], U1[ok], 0., o, a, c, 'HeroStone', tone*(1 + dice.normal(0, .02, ok.sum()))[:, None])


def steep(outline, z0, z1, inset, mat='HeroRoof', tone=(.16, .19, .22), top=None, flat=True, under=0.):
    """A steep roof over a closed outline (corners against the clock), leaning in by `inset` and flat on top."""
    P = np.array(outline, float); n = len(P); d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1); I = []
    for i in range(n): a, c = m[i - 1], m[i]; I.append(P[i] + (a + c)*inset/(1 + a@c))
    I = np.array(I); Q = np.stack([np.stack([np.append(P[i], z0), np.append(P[(i + 1) % n], z0), np.append(I[(i + 1) % n], z1), np.append(I[i], z1)]) for i in range(n)]); g = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); g /= np.linalg.norm(g, axis=1)[:, None]; b.quads(Q, g, mat, np.asarray(tone))
    if under: b.prism(P, z0 - under, z0, mat, tone, below=True)
    if flat: b.prism(I, z1 - .04, z1, mat, tone, top=(mat, tone if top is None else top))
    return I


def stairs(s, u0, u1, n, rise, tread, o, tone=None, sides=True):
    """Steps that run round three sides, the lowest furthest out; the top one ends at o."""
    for i in range(n): k = n - 1 - i; e = k*tread if sides else 0; s.box(u0 - e, u1 + e, o - 1., o + k*tread, -3.4 if i == 0 else i*rise - .02, (i + 1)*rise, 'HeroStep', (STONE*.8 if tone is None else tone)*(1 - .01*(i % 2)))
