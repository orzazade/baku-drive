"""The house over the metro station Sahil, Bulbul avenue and Hajibeyli street: a high base of shops with fluted pilasters and arches, nine floors of flats of beige limestone with bays and round iron balconies, a dark roof floor. In the base two porches of cream marble: the way in (x = 0) and the way out.
x along the avenue to the north, y to the back (west), z up from the pavement; zero is the middle of the way in, in the plane of the wall. Sizes come from photos, see README.md. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from fonttext import write
from faced import Side, lin

P = [(-19.6, 0.), (37.7, 0.), (41.5, 4.45), (41.5, 47.4), (25.6, 47.4), (25.6, 14.8), (-19.6, 14.8)]          # relation 3793136 of OpenStreetMap, its part beside the avenue and up to the corner of the yard
FOOT, CAP, FIRST, EAVE, TOP = -3.2, 8.6, 9.35, 41.3, 44.7
LOW, TALL = (EAVE - FIRST)/9, (EAVE - FIRST)/7; ZL, ZT = FIRST + LOW*np.arange(9), FIRST + TALL*np.arange(7)          # floors south of x = 10.7 and on Hajibeyli street; floors north of it
OUTWAY = 30.3                                    # middle of the way out, counted from the corner along Hajibeyli street
t.STONE = lin('c9b898')*.86; t.FRAME = lin('5b2f27')*.75; S = t.STONE; TRIM, PLASTER, MARBLE = lin('d4c5a7')*.88, lin('cdc1a5')*.80, lin('d3c0a4')*.80
IRON, DARK, STEEL, WHITE, ROOF = (.035, .033, .033), (.05, .035, .03), (.55, .56, .57), np.array([.66, .66, .64]), (.045, .048, .055)
GRANITE, FLOOR = lin('8d7458')*.75, lin('b3a28a')*.75
BAND = [(0, 0), (.08, .02), (.08, .12), (.20, .20), (.20, .28), (0, .34)]
CROWN = [(0, 0), (.12, .02), (.12, .20), (.42, .34), (.42, .46), (.60, .52), (.60, .70), (0, .78)]
sides = lambda: h.sides(P)
X = lambda x: x + 19.6                          # along the front
ends = lambda i, L: (0., L) if i in (0, 1, 2, 4, 5) else (.45, L - .45)          # where the wall of side i starts and stops, so that two walls meet at every corner and neither runs into the other


# ---- small parts
def iron(path, z, high=1.02, step=.13):
    """A rail of iron with a belly along the front of a balcony."""
    Q = np.array(path, float); d = np.linalg.norm(np.diff(Q, axis=0), axis=1); run = np.r_[0, np.cumsum(d)]; n = max(3, round(run[-1]/step)); w = np.linspace(.075, run[-1] - .075, n); p = np.stack([np.interp(w, run, Q[:, i]) for i in (0, 1)], 1); i = np.clip(np.searchsorted(run, w) - 1, 0, len(d) - 1); e = (Q[i + 1] - Q[i])/d[i][:, None]; o = np.stack([e[:, 1], -e[:, 0]], 1); c = Q.mean(0); o *= np.sign(((p - c)*o).sum(1))[:, None]
    L = [np.column_stack([p + o*k, np.full(n, z + v)]) for k, v in ((-.05, 0.), (.05, .22), (.03, .45), (-.05, high - .04))]
    for i, (A, B) in enumerate(zip(L[:-1], L[1:])): b.bars(A, B, .018 - .0018*(i % 2), .018 - .0018*(i % 2), 'HeroMetal', IRON)          # not quite the same width: no two faces in one plane where they meet
    for v, k in ((.05, .03), (high - .05, .055)): b.along([(*q, 0.) for q in Q[::-1]], [(-.05 - k/2, z + v), (-.05 + k/2, z + v), (-.05 + k/2, z + v + k), (-.05 - k/2, z + v + k)], 'HeroMetal', IRON)


def balcony(s, m, w, deep, Z, round_=False):
    """Stone plates with a moulded edge and iron rails."""
    R = min(deep, w/2)*.98 if round_ else .45; k = lambda g: [tuple(s.at(m + x, o)) for x, o in ((-w/2 - g, 0.), (-w/2 - g, deep + g), (w/2 + g, deep + g), (w/2 + g, 0.))]
    def line(g, R, n=8): A, B, C, D = k(g); return [A] + h.corner(A, B, C, R, n) + h.corner(B, C, D, R, n) + [D]
    p0, p1 = line(0., R), line(-.10, R - .10)
    for z in Z: b.prism(p0, z - .16, z, 'HeroStone', TRIM, top=('HeroStone', TRIM*.7), below=True); b.prism(p1, z - .32, z - .155, 'HeroStone', TRIM*.94, below=True); iron(line(-.03, R - .03), z)


def pilaster(s, u, w=.80):
    """A flat fluted pillar with a carved head over both shop floors."""
    s.box(u - w/2 - .10, u + w/2 + .10, 0., .30, FOOT, .85, 'HeroStone', S*.86); s.box(u - w/2 - .05, u + w/2 + .05, 0., .25, .85, 1.0, 'HeroStone', TRIM); s.box(u - w/2, u + w/2, 0., .13, 1.0, CAP - .70, 'HeroStone', TRIM); n = 6; x = u - w/2 + w*(np.arange(n) + .5)/n; s.box(x - w/n*.30, x + w/n*.30, .12, .19, 1.25, CAP - .85, 'HeroStone', TRIM)
    s.box(u - w/2 - .03, u + w/2 + .03, 0., .22, CAP - .72, CAP - .62, 'HeroStone', TRIM)
    for r, (q, z) in enumerate(((.10, CAP - .50), (.15, CAP - .34))):          # leaves, then the two curls
        n = 5 - r; y = u - w/2 + w*(np.arange(n) + .5)/n; s.box(y - w/n*.38, y + w/n*.38, .05 - .007*r, .16 + q, z - .12, z + .06, 'HeroStone', TRIM*(1.03 - .06*r))
    [s.disc(u + k*w*.44, CAP - .20, .13, .04, .33, 'HeroStone', TRIM, 14) for k in (1, -1)]; s.box(u - w/2 - .12, u + w/2 + .12, 0., .36, CAP - .10, CAP + .004, 'HeroStone', TRIM)


def shop(s, m, w, f, u, r, name=None, tone=(.1, .1, .1), ink=(.8, .8, .78), n=3, band=(3.05, 3.85), door=True):
    """The glass of a shop over two floors in its opening, with a band for the name."""
    a, c = m - w/2, m + w/2; k = .035; x = np.linspace(a, c, n + 1)
    for i in range(n):          # lit rooms with goods on both floors, a dark one now and then upstairs
        g = [int(v) for v in t.dice.integers(24, 32, 2)]; g[1] = g[1] if t.dice.random() < .4 and name != '' else int(t.dice.integers(0, 2)); [s.pane(x[i] - .01, x[i + 1] + .01, z0, z1, -.34, v, tone=.24) for z0, z1, v in ((f, 3.45, g[0]), (3.45, u + .02, g[1])) if z1 > z0 + .3 and z0 >= f - .01]
        if f > 3.45: s.pane(x[i] - .01, x[i + 1] + .01, f, u + .02, -.34, g[1], tone=.24)
    top = lambda q: u if not r else u - r + max(0., r*r - (q - m)**2)**.5
    for q in x: s.box(max(q - k, a), min(q + k, c), -.36, -.27, f, top(min(max(q, a + .06), c - .06)), 'HeroMetal', STEEL)
    s.box(a, c, -.36, -.276, [f, 5.75 if not r else u - r - .012], [f + .08, (5.75 if not r else u - r) + .06], 'HeroMetal', STEEL)
    if f < 3 and not name: s.box(a, c, -.36, -.25, 3.33, 3.57, 'HeroMetal', STEEL)
    if r: p, q = t.arch(m, w, u, r, 16, .03), t.arch(m, w, u, r, 16, -.07); s.plate(p + q[::-1], -.36, -.272, 'HeroMetal', STEEL)
    if name: s.box(a + .02, c - .02, -.34, -.12, *band, 'HeroPaint', tone); write(name, (*s.at(m, -.12), band[0] + .20), (*s.d, 0.), .42, ink, 'Lamp', .03, most=w*.82)
    if door: v = x[1] - x[0]; q = x[n//2]; s.box([q + .03, q + v - .10], [q + .10, q + v - .03], -.35, -.24, f + .02, 2.45, 'HeroMetal', (.3, .3, .31)); s.box(q + .03, q + v - .03, -.35, -.24, 2.45, 2.54, 'HeroMetal', (.3, .3, .31)); s.box(q + .16, q + .20, -.24, -.17, .9, 1.5, 'HeroMetal', STEEL)


def pane_row(s, H, split=(3, 1), hoods=0):
    """Windows with stone frames, a sill and, for hoods, a ledge or a small gable over them."""
    for i, k in enumerate(H):
        t.window(s, k, split=split, o=-.20, bar=.055); t.surround(s, k, .15, .06, tone=TRIM, key=False); t.sill(s, k, .20, tone=TRIM)
        if hoods: s.box(k[0] - k[1]/2 - .05, k[0] + k[1]/2 + .05, 0., .045, k[2] - .72, k[2] - .28, 'HeroStone', TRIM); s.box(k[0] - k[1]/2 + .06, k[0] + k[1]/2 - .06, .04, .07, k[2] - .62, k[2] - .38, 'HeroStone', S); t.hood(s, k, .18, .26, .20, gable=0. if i % hoods == 0 else .42, tone=TRIM)


def bay(s, m, w, out, Z, g, full=False):
    """A bay with slanting cheeks before the wall, one window all round on every floor."""
    c = out*.85; A, B, C, D = (tuple(s.at(m + x, o)) for x, o in ((-w/2, 0.), (-w/2 + c, out), (w/2 - c, out), (w/2, 0.))); z0, z1 = Z[0], Z[-1] + g; f, u = (.35, g - .45) if full else (.95, g - .55)
    for i, q in enumerate((Side(A, B), Side(B, C), Side(C, D))):
        L = q.L; v = L - (.5 if i == 1 else .42); H = [(L/2, v, z + f, z + u, None) for z in Z]; t.wall(q, 0. if i == 1 else .02, L if i == 1 else L - .02, z0, z1, H, o0=-.28, tone=S*1.02); [t.window(q, k, split=((4 if full else 3) if i == 1 else 1, 2 if full else 1), o=-.10, bar=.055) for k in H]
        if i == 1 and not full: [q.box(L/2 - v*.36, L/2 + v*.36, 0., .035, z + .22, z + .68, 'HeroStone', TRIM) for z in Z]
    line = [A, B, C, D]; b.prism([A, B, C, D], z1 - .06, z1 + .02, 'HeroStone', TRIM)
    for z in Z[1:]: t.ledge(line, z - .20, BAND, .8, .8, tone=TRIM)
    t.ledge(line, z1 - .15, CROWN, .55, .7, tone=TRIM); b.prism(line, CAP + .22, FIRST, 'HeroStone', TRIM, below=True); t.ledge(line, CAP + .40, CROWN, .80, .46, tone=TRIM)          # the ledge over the shops steps out with the bay
    for q in (Side(A, B), Side(B, C), Side(C, D)): n = max(2, round(q.L/.42)); x = (np.arange(n) + .5)*q.L/n; q.box(x - .09, x + .09, 0., .26, CAP + .233, CAP + .412, 'HeroStone', TRIM)


# ---- the two porches of the metro
WIDE, HIGH, DEEP, ROOM = 4.4, 3.72, 6.5, 4.05
def porch(s, m, way):
    """The deep porch of cream marble with four shut doors of glass and the name over them, as on the photo of 2019. way: 0 in, 1 out (the picture behind the glass)."""
    w = WIDE/2 + .12; q = s.part(m - w, m + w, -DEEP); d = 3.9; z = 3.15; k = w - d/2; L = q.L
    for x0, x1 in ((m - w - .25, m - w), (m + w, m + w + .25)):          # long walls: slabs with thin joints, a foot of granite
        n = 5; O = np.linspace(-DEEP - .2, -.45, n + 1); H = np.linspace(.55, ROOM + .05, 5)
        for i in range(n):
            for j in range(4): s.box(x0, x1, O[i] + .002, O[i + 1] - .002, H[j] + .002, H[j + 1] - .002, 'Marble', MARBLE*(1 + t.dice.normal(0, .025)))
        s.box(x0 + .02, x1 - .02, -DEEP - .2, -.4505, .3, ROOM, 'HeroPaint', MARBLE*.55); a = (x0, x1 + .025) if x1 <= m else (x0 - .025, x1); s.box(*a, -DEEP + .001, -.4505, -.2, .55, 'HeroStep', GRANITE)
    t.wall(q, 0., L, -.2, ROOM + .1, [(L/2, d, .012, z, None)], o0=-.3, mat='Marble', tone=MARBLE); q.box([0., L/2 + d/2 + .10], [L/2 - d/2 - .10, L], 0., .025, .02, .55, 'HeroStep', GRANITE); q.box([k - .10, L - k], [k, L - k + .10], 0., .04, .02, z, 'HeroMetal', DARK); q.box(k - .10, L - k + .10, 0., .042, z, z + .10, 'HeroMetal', DARK)
    a, c = (0., .5) if way == 0 else (.5, 1.); q.sheet(k, L - k, .02, z, -.16, 'Hall', (1., 1., 1.), [(a, 0.), (c, 0.), (c, 1.), (a, 1.)])
    x = np.linspace(k, L - k, 5); q.box(np.maximum(x - .045, k), np.minimum(x + .045, L - k), -.165, -.06, .02, z, 'HeroMetal', DARK); q.box(k, L - k, -.165, -.066, [.02, 2.32, z - .07], [.14, 2.42, z], 'HeroMetal', DARK)
    for i in range(4): y = x[i] + (.16 if i % 2 else x[1] - x[0] - .16); q.box(y - .018, y + .018, -.05, -.015, .85, 1.55, 'HeroMetal', STEEL); q.box(y - .012, y + .012, -.07, -.04, [.90, 1.46], [.94, 1.50], 'HeroMetal', STEEL)
    write('BAKI METROPOLİTENİ', (*q.at(L/2, 0.), 3.74), (*q.d, 0.), .17, (.78, .79, .80), 'HeroMetal', .03, most=2.5); write('“SAHİL” STANSİYASI', (*q.at(L/2, 0.), 3.38), (*q.d, 0.), .26, (.78, .79, .80), 'HeroMetal', .03, most=3.6)
    s.box(m - w - .25, m + w + .25, -DEEP - .2, -.44, ROOM, ROOM + .2, 'HeroPaint', WHITE); s.box(m - w - .2, m + w + .2, -DEEP - .29, -.44, -.4, .02, 'HeroStep', FLOOR); s.box(m - WIDE/2, m + WIDE/2, -.44, 0., FOOT, .02, 'HeroStep', FLOOR*.9)
    for o in (-1.5, -3.2, -4.9): s.box([m - 1.3, m + .5], [m - .5, m + 1.3], o - .08, o + .08, ROOM - .03, ROOM + .01, 'Lamp', (.95, .93, .86))
    for e, title, tone in ((-1, 'DƏNİZ FESTİVALI', lin('0f6f84')), (1, 'NAR BAYRAMI', lin('a81f3f'))):          # posters of our own
        g = Side(s.at(m + e*w, -4.65 if e > 0 else -1.35), s.at(m + e*w, -1.35 if e > 0 else -4.65)); g.box(0, g.L, -.01, .07, 1.42, 3.28, 'HeroMetal', STEEL); g.box(.07, g.L - .07, .05, .075, 1.49, 3.21, 'HeroPaint', tone); write(title, (*g.at(g.L/2, .07), 2.72), (*g.d, 0.), .30, (.85, .84, .8), 'HeroPaint', .012, most=2.7)
        if e < 0:          # sun and waves
            g.disc(2.35, 2.22, .24, .06, .08, 'HeroPaint', lin('e7b84a')*.9, 28); w_ = np.linspace(.10, g.L - .10, 34)
            for i, c in enumerate(('3f97a5', '8cc3c4', 'e4ece6')): y = 2.02 - .19*i; g.plate([(.10, 1.53 - .006*i)] + [(g.L - .10, 1.53 - .006*i)] + [(v, y + .055*sin(5.2*v + 1.9*i)) for v in w_[::-1]], .06 + .006*i, .08 + .006*i, 'HeroPaint', lin(c)*.8)
        else:          # three pomegranates
            for i, (v, y, q_) in enumerate(((.85, 2.02, .30), (1.72, 1.94, .36), (2.55, 2.04, .28))): g.disc(v, y, q_, .06, .085, 'HeroPaint', lin(('d9643a', 'e58a2f', 'd9643a')[i])*.9, 30); g.plate([(v - q_*.25, y + q_*.9), (v + q_*.25, y + q_*.9), (v + q_*.42, y + q_*1.42), (v + q_*.14, y + q_*1.2), (v, y + q_*1.48), (v - q_*.14, y + q_*1.2), (v - q_*.42, y + q_*1.42)], .06, .0825, 'HeroPaint', lin('e7b84a')*.9); g.disc(v - q_*.35, y + q_*.3, q_*.16, .085, .092, 'HeroPaint', lin('f3d9b0')*.9, 16)
    # over the opening: the name, high glass; the round sign beside it
    s.box(m - WIDE/2 - .02, m + WIDE/2 + .02, -.40, -.10, HIGH, 4.62, 'HeroPaint', WHITE*.95); write('SAHİL', (*s.at(m, -.10), HIGH + .17), (*s.d, 0.), .56, (.62, .03, .04), 'Lamp', .05, most=3.4); shop(s, m, WIDE, 4.62, 7.4, None, '', n=4, door=False)
    y = m + 3.2; g = Side(s.at(y, .22), s.at(y, 1.10)); s.box(y - .02, y + .02, .13, .30, [3.42, 3.86], [3.46, 3.90], 'HeroMetal', DARK); g.disc(.44, 3.66, .40, -.07, .07, 'HeroMetal', STEEL, 36)
    for v, d_ in ((g, 1), (Side(s.at(y, 1.10), s.at(y, .22)), -1)): v.disc(.44, 3.66, .36, .06, .078, 'Lamp', (.85, .85, .83), 36); write('M', (*v.at(.44, .078), 3.46), (*v.d, 0.), .40, (.70, .02, .03), 'Lamp', .012, most=.5)


# ---- the base
def base():
    E = {0: [(-16.1, 3.8, .35, 7.5, 1.9, 'OPTİKA XƏZƏR', (.02, .05, .12)), (-11.2, 1.8, .35, 7.4, None, None, None), (-6.25, 4.3, .35, 7.4, None, 'GÜL SAATI', (.30, .16, .05)), (0., WIDE, .0, 7.4, None, 'metro', 0), (6.75, 4.5, .35, 7.4, 2.25, 'ƏTİR EVİ', (.015, .015, .018)), (13.5, 4.8, .35, 7.4, None, 'TELEFON DÜNYASI', (.05, .06, .25)), (19.7, 4.6, .35, 7.4, None, 'KİTAB VƏ KAĞIZ', (.04, .12, .09)), (25.9, 3.7, .12, 3.05, None, 'door', 0), (32.4, 4.8, .35, 7.4, None, 'ÇAY EVİ', (.32, .20, .02)), (36.75, .95, .35, 7.4, .475, None, None)],
         1: [(2.95, 3.0, .12, 3.6, 1.5, 'corner', 0), (2.95, 3.0, 4.55, 7.3, None, None, None)],
         2: [(2.6, 2.6, .35, 7.4, None, None, None), (6.9, 2.2, .35, 7.4, 1.1, None, None), (11.2, 2.6, .35, 7.4, 1.3, 'DƏRZİ', (.12, .05, .16)), (16.4, 4.6, .35, 7.5, 2.3, 'ÇÖRƏK VƏ ŞİRNİ', (.30, .10, .03)), (21.4, 2.2, .35, 7.4, 1.1, None, None), (25.2, 2.4, .12, 3.05, None, 'door', 0), (OUTWAY, WIDE, .0, 7.4, None, 'metro', 1), (35.6, 3.1, .35, 7.4, 1.55, 'GÜLLƏR', (.05, .16, .07)), (39.9, 3.0, .35, 7.4, 1.5, None, None)]}
    for i, s in enumerate(sides()):
        L = s.L; a, c = ends(i, L)
        if i not in E: t.wall(s, a, c, FOOT, FIRST, [(u, 1.7, 5.2, 7.0, None) for u in np.arange(3., L - 2., 4.2)] if i in (4, 5) else [], tone=PLASTER, mat='HeroPaint'); [pane_row(s, [(u, 1.7, 5.2, 7.0, None)]) for u in np.arange(3., L - 2., 4.2)] if i in (4, 5) else None; continue
        K = [(X(e[0]) if i == 0 else e[0], *e[1:]) for e in E[i]]; t.wall(s, a, c, FOOT, FIRST, [(m, w, f, u, r) for m, w, f, u, r, *_ in K])
        for m, w, f, u, r, name, tone in K:
            if name == 'metro': porch(s, m, tone)
            elif name in ('door', 'corner'):
                s.box(m - w/2 - .02, m + w/2 + .02, -.42, -.34, f, u + .02, 'Glass', (.045, .053, .055)); x = np.linspace(m - w/2, m + w/2, 4 if name == 'door' else 3); s.box(np.maximum(x - .05, m - w/2), np.minimum(x + .05, m + w/2), -.36, -.26, f, 2.36 if r else u, 'HeroMetal', DARK)
                if r: t_ = np.linspace(pi, 0, 17); s.plate([(m + (w/2 + .02)*cos(v), u - r + (r + .02)*sin(v)) for v in t_] + [(m + (w/2 - .08)*cos(v), u - r + (r - .08)*sin(v)) for v in t_[::-1]], -.36, -.262, 'HeroMetal', DARK); s.box(m - .04, m + .04, -.36, -.258, 2.44, u - .03, 'HeroMetal', DARK)
                s.box(m - w/2, m + w/2, -.36, -.265, [f, 2.35], [f + .1, 2.45], 'HeroMetal', DARK); s.box(m - w/2, m + w/2, -.44, .32, FOOT, f + .012, 'HeroStep', GRANITE)
                if name == 'door': t.moulding(s, m - w/2 - .75, m + w/2 + .75, u + .18, CROWN, 1.15, .75, tone=TRIM); s.box([m - w/2 - .5, m + w/2 + .2], [m - w/2 - .2, m + w/2 + .5], 0., .38, u - .55, u + .2, 'HeroStone', TRIM); i == 0 and s.box(m - w/2 - .62, m - w/2 - .30, .0, .02, 1.5, 2.0, 'HeroMetal', (.20, .16, .08))
            else: shop(s, m, w, f, u, r, name, tone if tone else (.1, .1, .1), n=max(1, round(w/1.15)), door=w > 2.4 and f < 1.)
            if name not in ('metro',): t.surround(s, (m, w, f, u, r), .16, .05, tone=TRIM, key=False, foot=True)
            if f == .35: s.box(m - w/2, m + w/2, -.42, .10, .2, .349, 'HeroStep', GRANITE*.9)
        for u in ([X(x) for x in (-18.95, -13.0, -9.45, -3.2, 3.2, 10.3, 16.7, 22.9, 28.9, 35.35)] if i == 0 else (4.75, 9.0, 13.2, 19.7, 23.3, OUTWAY - 3.2, OUTWAY + 3.2, 37.7, 42.4) if i == 2 else (.65, L - .65)): pilaster(s, u)
        n = round(L/.42); x = (np.arange(n) + .5)*L/n; s.box(x - .09, x + .09, 0., .34, CAP + .24, CAP + .42, 'HeroStone', TRIM)
    line = [(P[6][0] - .03, 0.), *P[:3], (P[3][0], P[3][1] + .03)]; t.ledge(line, CAP, [(0, 0), (.16, 0), (.16, .24), (0, .24)], tone=TRIM); t.ledge(line, CAP + .40, CROWN, 1.05, .46, tone=TRIM); [s.box(.0, s.L, 0., .06, FOOT, .02, 'HeroStep', GRANITE*.8) for s in (sides()[0], sides()[2])]


# ---- the floors
def flats(s, a, c, cols, Z, g, groove=False, mat='HeroStone', tone=None):
    """Floors of height g over Z from a to c. cols: (kind, middle, more): w a window, d a window with a balcony, r the same with a round one, o a bay on three floors with an arch and balconies over it, B a bay on all floors, n nothing."""
    H, D, A, hold = [], [], [], []; N = len(Z)
    for k, m, *q in cols:
        if k == 'w': H += [(m, q[0], z + .95, z + g - .72, None) for z in Z]
        if k in 'dr': D += [(m, q[1], z + .06, z + g - .72, None) for z in Z]
        if k == 'o': A.append((m, 3.3, Z[3], Z[5] - .55, 1.65)); H += [(m, 2.5, z + .85, z + g - .72, None) for z in Z[5:6]]; D += [(m, 2.5, z + .06, z + g - .72, None) for z in Z[6:]]
    t.wall(s, a, c, Z[0], Z[-1] + g, H + D + A, mat=mat, tone=S if tone is None else tone); pane_row(s, H, (2, 1) if g < 4 else (2, 2), 2 if g > 4 else 0)
    for k in D: t.window(s, k, split=(3 if k[1] > 2 else 2, 1), o=-.20, bar=.055); t.surround(s, k, .15, .06, tone=TRIM, key=False)
    for k, m, *q in cols:
        if k == 'd': balcony(s, m, q[0], 1.05, Z)
        if k == 'r': balcony(s, m, q[0], 1.25, Z, True)
        if k == 'B': bay(s, m, q[0], q[1], Z, g, True)
        if k == 'o':
            bay(s, m, 5.0, .95, Z[:3], g); balcony(s, m, 3.5, 1.35, Z[6:], True); f, u = Z[3], Z[5] - .55; h.recess(s, m, 3.3, f, u, 1.15, S*.94, t.FRAME, [(.95, 1.2, .1, 2.5), (2.35, 1.2, .1, 2.5), (.95, 1.2, g + .1, g + 2.5), (2.35, 1.2, g + .1, g + 2.5)], mat='HeroStone')
            t.surround(s, (m, 3.3, f, u, 1.65), .30, .10, tone=TRIM, key=False); s.box(m - 1.65, m + 1.65, -1.15, .10, Z[4] - .2, Z[4], 'HeroStone', TRIM); iron([tuple(s.at(m + x, o)) for x, o in ((-1.6, .02), (-1.6, .06), (1.6, .06), (1.6, .02))], Z[4]); [s.box(m + e*2.45 - .28, m + e*2.45 + .28, 0., .20, f + .15, Z[5] - .22, 'HeroStone', TRIM) for e in (1, -1)]; t.moulding(s, m - 2.85, m + 2.85, Z[5] - .22, CROWN, .75, .6, tone=TRIM)
        if t.dice.random() < .5 and k == 'w' and g < 4 and m + 1.6 < c: [h.cooler(s, m + 1.02, z + .3) for z in Z if t.dice.random() < .18]
    if groove:
        full = [(m, w + .34, f - .16, u + .18, r) for m, w, f, u, r in H + D] + [(m, w + .64, f, u + .32, r) for m, w, f, u, r in A] + [(m, 5.05, Z[0], Z[3] + .25, None) for k, m, *q in cols if k == 'o'] + [(m, q[0] + .05, Z[0] - 1, Z[-1] + g + 1, None) for k, m, *q in cols if k == 'B'] + [(m + e*2.45, .60, Z[3], Z[5] + .3, None) for k, m, *q in cols if k == 'o' for e in (1, -1)]
        for z in Z: t.courses(s, a, c, z + .02, z + g - .02, .37, .035, .03, full, S if tone is None else tone)


FRONT = [('o', -16.1), ('d', -11.35, 4.1, 1.5), ('w', -8.55, 1.15), ('r', -5.25, 4.0, 1.6), ('w', -1.75, 1.15), ('d', 1.55, 4.1, 1.5), ('o', 6.75)]
NORTH = [('B', 13.7, 5.6, 1.05), ('w', 18.3, 1.25), ('w', 20.9, 1.25), ('n', 25.9), ('w', 31.0, 1.25), ('w', 33.6, 1.25), ('w', 36.75, 1.1)]
STREET = [('r', 2.9, 3.6, 1.6), ('w', 6.5, 1.2), ('d', 10.2, 3.6, 1.5), ('w', 13.9, 1.2), ('o', 18.2), ('w', 22.6, 1.2), ('n', 25.2), ('w', 27.8, 1.2), ('r', 31.6, 4.0, 1.6), ('w', 35.2, 1.2), ('d', 38.7, 3.6, 1.5), ('w', 41.7, 1.0)]
SPLIT = 10.7


def stair(s, m, r, z0, z1, out=.95, posts=None):
    """The round glass front of a staircase between two ribbed posts."""
    R = (r*r + out*out)/(2*out); a = np.arcsin(r/R); A = np.linspace(-a, a, 9); p = [tuple(s.at(m + R*sin(v), out - R + R*cos(v))) for v in A]
    for i in range(8): q = Side(p[i], p[i + 1]); q.box(0, q.L, -.06, 0., z0, z1, 'Glass', (.050, .058, .062)); q.box(-.03, .03, -.05, .045, z0 + .004, z1, 'HeroPaint', t.FRAME)
    Z = np.arange(z0, z1 - .3, 1.52); [b.along([(*e, 0.) for e in p[::-1]], [(-.03, z), (.04, z), (.04, z + .06), (-.03, z + .06)], 'HeroPaint', t.FRAME) for z in Z]; b.prism(p, z0 - .30, z0, 'HeroStone', TRIM, below=True); b.prism(p, z1, z1 + .3, 'HeroStone', TRIM, below=True)
    for e in (1, -1):
        u = m + e*(r + .28); y0 = z0 - .3 if posts is None else posts; s.box(u - .19, u + .19, 0., .175, y0, z1, 'HeroStone', TRIM); z = np.arange(y0 + .1, z1 - .3, .36); s.box(u - .16, u + .16, .15, .27, z, z + .29, 'HeroStone', TRIM)


def floors():
    F = sides(); s = F[0]; e = X(SPLIT)
    flats(s, 0., e, [(k, X(m), *q) for k, m, *q in FRONT], ZL, LOW, True); flats(s, e, s.L, [(k, X(m), *q) for k, m, *q in NORTH], ZT, TALL)
    for m in (22.7, 29.1, 35.35): t.courses(s, X(m) - .45, X(m) + .45, FIRST + .03, EAVE - .05, .40, .06, .035, (), TRIM)
    [[s.box(X(p), X(q), 0., .07, z - .12, z + .06, 'HeroStone', TRIM) for p, q in ((16.7, 22.2), (29.6, 34.9), (35.85, 37.69))] for z in ZT[1:]]
    stair(s, X(25.9), 2.0, 4.6, EAVE - .15)
    s = F[1]; flats(s, *ends(1, s.L), [('r', s.L/2, 4.5, 2.9)], ZT, TALL); balcony(s, s.L/2, 4.3, 1.2, [4.45], True)
    s = F[2]; flats(s, 0., s.L, STREET, ZL, LOW, True); stair(s, 25.2, 1.35, 4.6, EAVE - .15, .95, FIRST)
    s = F[3]; flats(s, .45, s.L - .45, [('w', 4.4, 1.4), ('w', 11.4, 1.4)], ZL, LOW, mat='HeroPaint', tone=PLASTER)
    for i in (4, 5): s = F[i]; L = s.L; n = int(L//5.2); w = L/n; flats(s, *ends(i, L), [('dw'[j % 2], (j + .5)*w, *((3.4, 1.5) if j % 2 == 0 else (1.5,))) for j in range(n)], ZL, LOW, mat='HeroPaint', tone=PLASTER)
    s = F[6]; L = s.L; t.wall(s, .45, L - .45, FIRST, ZL[3], tone=PLASTER, mat='HeroPaint'); flats(s, .45, L - .45, [('w', 2.35, 1.9), ('d', 7.1, 6.2, 2.4), ('w', 12.2, 2.3)], ZL[3:], LOW)
    for u in (.75, 4.0, 10.2, L - .75): t.courses(s, u - .3, u + .3, ZL[3] + .2, EAVE - .05, .40, .045, .035, (), TRIM)
    for z in ZL[3:]: s.box(.0, L, 0., .055, z - .10, z + .04, 'HeroStone', TRIM)
    ring = [(P[4][0], 30.), P[5], P[6], *P[:4], P[4], (P[4][0], 30.)]; t.ledge(ring, EAVE - .30, CROWN, .95, .9, tone=TRIM)
    for i in (0, 1, 2, 6): s = F[i]; n = round(s.L/.45); x = (np.arange(n) + .5)*s.L/n; s.box(x - .08, x + .08, 0., .32, EAVE - .20, EAVE - .02, 'HeroStone', TRIM)


def top():
    """The roof floor: arched windows in walls of stone, small round gables of dark metal over them, a steep dark roof behind."""
    z0 = EAVE + .30; C = {0: [(X(m), w) for m, w in ((-16.1, 2.4), (-11.35, 1.4), (-5.25, 1.8), (1.55, 1.4), (6.75, 2.4), (13.7, 3.0), (19.6, 1.8), (25.9, 2.0), (32.3, 1.8))], 1: [(2.95, 2.6)], 2: [(2.9, 1.8), (10.2, 1.5), (18.2, 2.4), (25.2, 1.6), (31.6, 1.8), (38.7, 1.5)], 6: [(2.35, 1.5), (7.1, 2.4), (12.2, 1.7)]}
    for i, s in enumerate(sides()):
        L = s.L; a, c = ends(i, L); K = [(m, w, z0 + .35, z0 + 2.75, w/2 if w < 2. else .8) for m, w in C.get(i, [(u, 1.4) for u in np.arange(3., L - 2., 5.)])]
        t.wall(s, a, c, EAVE, TOP, K, mat='HeroStone' if i in C else 'HeroPaint', tone=S if i in C else PLASTER); rim = [(m, w) for m, w, *_ in K]
        for k in K:
            t.window(s, k, split=(2 if k[1] < 2 else 3, 1), o=-.20, bar=.055); t.surround(s, k, .20, .09, tone=TRIM, key=True)
            if i in C: m, w = k[:2]; g = w/2 + .62; p, q = t.arch(m, 2*g, TOP + .62, .95, 14), t.arch(m, 2*g - .5, TOP + .44, .85, 14); s.plate([(m - g, TOP - .4)] + p + [(m + g, TOP - .4)], -.40, .13, 'HeroStone', TRIM); s.plate(p + t.arch(m, 2*g, TOP + .62, .95, 14, .16)[::-1], -1.6, .34, 'HeroRoof', ROOF)
        if i in (0, 2): [balcony(s, m, w + 1.2, 1.15, [z0 + .02], True) for m, w in C[i] if w in (2.4, 1.8) and not (i == 0 and m > X(10))]
    t.ledge([(P[4][0], 30.), P[5], P[6], *P[:4], P[4], (P[4][0], 30.)], TOP - .10, [(0, 0), (.10, 0), (.28, .14), (.28, .26), (0, .30)], tone=ROOF, mat='HeroRoof'); t.steep(P, TOP + .15, TOP + 2.7, 2.7, tone=ROOF, top=(.12, .12, .12))
    for x, y in ((-9., 7.4), (14., 7.4), (33.5, 24.), (33.5, 40.)): b.box(x - 1.3, x + 1.3, y - 1.1, y + 1.1, TOP + 2.6, TOP + 4.4, 'HeroPaint', PLASTER*.9); b.box(x - 1.5, x + 1.5, y - 1.3, y + 1.3, TOP + 4.38, TOP + 4.55, 'HeroRoof', ROOF)


def lay(): t.dice = np.random.default_rng(77); base(); floors(); top()


def hull():
    """What people and cars bump into: the house without the two porches, which stay open up to their doors."""
    mason.hull.clear(); w = WIDE/2 + .12; F = sides(); y = 4.45 + OUTWAY; D = DEEP
    for x0, x1 in ((-19.6, -w), (w, 37.7)): mason.hull_box(x0, x1, 0., D, FOOT, FIRST)
    mason.hull_box(-19.6, 25.6, D, 14.8, FOOT, FIRST); mason.hull_box(-w, w, 0., D, ROOM, FIRST); mason.hull_box(-w, w, 0., D, FOOT, .02)
    mason.hull_prism([(37.69, 0.), (41.5, 4.45), (37.69, 4.45)], FOOT, FIRST); mason.hull_box(25.6, 37.7, D, 14.8, FOOT, FIRST)
    for a, c in ((4.45, y - w), (y + w, 47.4)): mason.hull_box(41.5 - D, 41.5, a, c, FOOT, FIRST)
    mason.hull_box(25.6, 41.5 - D, 14.8, 47.4, FOOT, FIRST); mason.hull_box(41.5 - D, 41.5, y - w, y + w, ROOM, FIRST); mason.hull_box(41.5 - D, 41.5, y - w, y + w, FOOT, .02); mason.hull_prism(P, FIRST, TOP + .5)
