"""Parts for stone houses in the old taste, used by several new ones: wooden windows with frames, small gables and hoods, flat pillars, round roof windows, curved tin roofs, stone balconies. All laid on a faced.Side (u along, o outwards, z up); the colour of the stone is stately.STONE.
An opening is (middle, width, foot, top, round) as in stately."""
import numpy as np
from math import pi, cos, sin, tau
import bodies as b, stately as t
from faced import Side, lin

EDGE = [(0, 0), (.10, .02), (.10, .22), (.22, .30), (.22, .52), (.62, .60), (.62, .80), (.76, .90), (.76, 1.0), (0, 1.10)]          # a main cornice, 1.1 m high
BELT = [(0, 0), (.08, .03), (.08, .14), (.20, .20), (.20, .34), (.26, .38), (.26, .46), (0, .50)]


def wall(s, a, c, z0, z1, holes=(), tone=None, joints=.62, o=.020, gap=.012, back=.96, thick=.45):
    """A wall with openings and thin cut stones on it (joints: height of a course, 0: smooth)."""
    q = t.STONE if tone is None else tone; H = [h for h in holes if a < h[0] < c and h[2] < z1 and h[3] > z0]; t.wall(s, a, c, z0, z1, H, tone=q*back, o0=-thick)
    if joints: t.courses(s, a, c, max(z0, .02) + .004, z1 - .004, h=joints, o=o, gap=gap, holes=[(m, w + .012, f - .003, e, r) for m, w, f, e, r in H], tone=q)


def sash(s, q, split=(2, 2), tone=(.66, .66, .64), bar=.055, o=-.24, sill=True, stone=None):
    """A window with bars and a stone sill."""
    t.window(s, q, split=split, o=o, tone=np.asarray(tone), bar=bar); m, w, f, e, r = q
    if sill: s.box(m - w/2 - .16, m + w/2 + .16, -.05, .14, f - .14, f - .005, 'HeroStone', t.STONE*1.04 if stone is None else stone)


def frame(s, q, wide=.16, out=.055, head=None, gable=0., tone=None, o=.018):
    """A flat stone frame; head: 'hood' a ledge on two small brackets, 'gable' a small triangle roof."""
    m, w, f, e, r = q; k = t.STONE*1.04 if tone is None else tone; a, c = m - w/2, m + w/2
    if r: t.surround(s, q, wide, out, tone=k, key=head == 'key')
    else: s.box([a - wide, c - .003], [a + .003, c + wide], .0, out, f, e, 'HeroStone', k); s.box(a - wide, c + wide, .0, out + .005, e - .003, e + wide, 'HeroStone', k)
    if head in ('hood', 'gable'):
        z = e + (wide + .10); s.box([a - .02 - wide, c + wide - .12], [a - wide + .12, c + wide + .02], .0, .20, z - .30, z, 'HeroStone', k*.98); s.box(a - wide - .10, c + wide + .10, .0, .26, z, z + .10, 'HeroStone', k)
        if head == 'gable':
            g = gable or w*.32; s.plate([(a - wide - .02, z + .10), (c + wide + .02, z + .10), (m, z + .08 + g)], .0, .13, 'HeroStone', k*.97); d = .11
            for x, n in ((a - wide - .12, 1), (c + wide + .12, -1)): P = [(x, z + .098), (x + n*.30, z + .098), (m, z + .10 + g - d*.2), (m, z + .10 + g + d)]; s.plate(P if n > 0 else P[::-1], .0, .27 + .003*n, 'HeroStone', k*1.01)
        else: s.box(a - wide - .16, c + wide + .16, .0, .32, z + .10, z + .17, 'HeroStone', k*1.02)


def pillar(s, m, z0, z1, w=.7, o=.16, tone=None, foot=.45, head=.75, lines=True):
    """A flat pillar with a foot, upright lines and a head."""
    q = t.STONE*1.04 if tone is None else tone; s.box(m - w/2 - .07, m + w/2 + .07, .0, o + .06, z0, z0 + foot, 'HeroStone', q); a, c = z0 + foot, z1 - head
    if lines: s.box(m - w/2 + .012, m + w/2 - .012, .0, o - .045, a, c, 'HeroStone', q*.93); x = np.array([-.5, -.12, .28])*w + m; s.box(x, x + .22*w, .0, o, a, c, 'HeroStone', q)
    else: s.box(m - w/2, m + w/2, .0, o, a, c, 'HeroStone', q)
    s.box(m - w/2 - .03, m + w/2 + .03, .0, o + .04, c, c + .09, 'HeroStone', q); s.box(m - w/2 + .02, m + w/2 - .02, .0, o + .02, c + .09, z1 - .16, 'HeroStone', q*.95); v = np.array([-.34, 0., .34])*w + m; s.box(v - .11*w, v + .11*w, .0, o + .09, c + .18, z1 - .16, 'HeroStone', q*1.03); s.box(m - w/2 - .09, m + w/2 + .09, .0, o + .12, z1 - .16, z1, 'HeroStone', q)


def brackets(s, a, c, z, step=.9, high=.30, out=.5, w=.22, tone=None):
    """A row of small stone brackets under a cornice; z: their upper side."""
    q = t.STONE if tone is None else tone; n = max(1, round((c - a)/step)); u = a + (np.arange(n) + .5)*(c - a)/n; s.box(u - w/2, u + w/2, .0, out, z - high*.5, z, 'HeroStone', q); s.box(u - w/2 + .02, u + w/2 - .02, .0, out*.6, z - high, z - high*.5, 'HeroStone', q*.97)


def dormer(s, m, z, w=.95, high=1.75, deep=1.6, o=-.10, stone=None, tin=(.30, .32, .35), glass_tone=(.05, .05, .05), ears=True):
    """A round topped window in a stone frame that stands in a sloping roof; z: its foot, o: its face."""
    k = t.STONE*1.03 if stone is None else stone; q = (m, w, z + .35, z + high, w/2); g = .24; P = [(m - w/2 - g, z)] + t.arch(m, w, z + high, w/2, grow=g) + [(m + w/2 + g, z)]; I = t.arch(m, w, z + high, w/2); s.plate(P, o - deep, o - .34, 'HeroRoof', np.asarray(tin))
    s.plate(t.arch(m, w, z + high, w/2, grow=g) + I[::-1], o - .34, o, 'HeroStone', k); s.box([m - w/2 - g, m + w/2], [m - w/2, m + w/2 + g], o - .34, o - .002, z + .35, z + high - w/2, 'HeroStone', k); s.box(m - w/2 - g - (.12 if ears else 0), m + w/2 + g + (.12 if ears else 0), o - .34, o + .04, z, z + .35, 'HeroStone', k)
    if ears: s.box([m - w/2 - g - .12, m + w/2 + g], [m - w/2 - g, m + w/2 + g + .12], o - .30, o - .02, z + .35, z + .75, 'HeroStone', k*.98)
    t.window(s.part(0, s.L, o), q, split=(2, 1), o=-.20, tone=np.asarray(glass_tone), bar=.05)


def curved(outline, prof, tone, top=None, mat='HeroRoof', seams=0.):
    """A roof over a closed outline that leans in along prof [(inset, height)] from below to above; the last ring is closed with a flat top."""
    P = np.array(outline, float); a = .5*np.sum(P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]); P = P if a > 0 else P[::-1]; n = len(P); d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1); V = np.array([(m[i - 1] + m[i])/(1 + m[i - 1]@m[i]) for i in range(n)]); R = [np.column_stack([P + V*k, np.full(n, z)]) for k, z in prof]; T = np.asarray(tone, float)
    for A, B in zip(R, R[1:]):
        Q = np.stack([A, np.roll(A, -1, 0), np.roll(B, -1, 0), B], 1); g = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]; b.quads(Q, g, mat, T)
        if seams:
            for i in range(n):
                L = float(np.linalg.norm(Q[i, 1] - Q[i, 0])); k = int(L/seams)
                if k > 1: v = (np.arange(1, k)/k)[:, None]; b.bars(Q[i, 0] + (Q[i, 1] - Q[i, 0])*v, Q[i, 3] + (Q[i, 2] - Q[i, 3])*v, .035, .05, mat, T*.86)
    b.prism(R[-1][:, :2], prof[-1][1] - .05, prof[-1][1], mat, T, top=(mat, T if top is None else np.asarray(top, float))); return R


def balcony(s, a, c, z, out=1.0, high=.95, tone=None, rail='stone', iron=(.03, .03, .032), brackets_=True):
    """A stone slab on brackets with a stone balustrade or an iron rail."""
    k = t.STONE*1.03 if tone is None else tone; s.box(a, c, .0, out, z - .16, z, 'HeroStone', k); s.box(a + .06, c - .06, .0, out - .07, z - .27, z - .158, 'HeroStone', k*.96)
    if brackets_: n = max(2, round((c - a)/1.6)); u = np.linspace(a + .28, c - .28, n); s.box(u - .11, u + .11, .0, out*.75, z - .48, z - .268, 'HeroStone', k*.97); s.box(u - .10, u + .10, .0, out*.42, z - .78, z - .478, 'HeroStone', k*.95)
    if rail == 'stone':
        s.box([a + .02, c - .24], [a + .24, c - .02], out - .27, out - .05, z, z + high, 'HeroStone', k); t.balusters(s, a + .24, c - .24, z, z + high, out - .24, out - .08, tone=k, step=.26); s.box([a + .05, c - .17], [a + .17, c - .05], .0, out - .27, z, z + high - .01, 'HeroStone', k*.98)
    else:
        i = np.asarray(iron); x = np.linspace(a + .05, c - .05, max(3, round((c - a)/.14))); s.box(x - .009, x + .009, out - .07, out - .052, z, z + high, 'HeroPaint', i, skip=(0, 1)); s.box(a + .03, c - .03, out - .08, out - .04, [z + .08, z + high - .03], [z + .11, z + high + .02], 'HeroPaint', i); y = np.arange(.12, out - .12, .15)
        for u in (a + .05, c - .05): s.box(u - .009, u + .009, y - .009, y + .009, z, z + high, 'HeroPaint', i, skip=(0, 1)); s.box(u - .018, u + .018, .0, out - .08, [z + .08, z + high - .03], [z + .108, z + high + .018], 'HeroPaint', i)
