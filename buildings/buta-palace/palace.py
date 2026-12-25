"""The house: the tall front building of sandstone and blue glass, the hall behind it, the block of glass over the stage, the basin before the door.
In the file x is right of the front, y to the back, z up; y = 0 is the middle of the whole outline on the map, the front stands at y = -48."""
import numpy as np
import bodies as bd, curtain as cw

dice = np.random.default_rng(1)
W, FRONT, BACK, HALL, REAR = 40., -48., -28., 32., 48.          # half the width of the front building, its front and back, half the width of the hall, its back
LOW, MID, PIL, PIL2, SIDE, GATE = 10.4, 12.3, 10.94, 12.82, 12.9, 15.95          # tops: roof edge at the ends and in the middle, narrow frames there and there, side portals, great portal
EAVES, STAGE = 9.35, 22.6
STONE, PALE, ROSE = (.60, .485, .345), (.66, .575, .445), (.50, .375, .285)
DARK, FRAME, WHITE, GREY, BLUE = (.030, .027, .030), (.05, .05, .055), (.62, .63, .62), (.33, .32, .30), (.36, .45, .58)
store, glass = {}, []


def put(mat, tone, x0, x1, y0, y1, z0, z1, even=.02):
    t = np.asarray(tone)*(1 + dice.normal(0, even)); store.setdefault(mat, []).append((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, *t))


class Front:
    """One side of a body. a runs along it (x, or y), d is the distance out of the wall."""
    def __init__(self, face, way): self.face, self.way = face, way; self.s = {'S': -1, 'W': -1, 'N': 1, 'E': 1}[way]; self.out = {'S': (0, -1., 0), 'N': (0, 1., 0), 'W': (-1., 0, 0), 'E': (1., 0, 0)}[way]
    def at(self, a, d, z): p = self.face + self.s*d; return np.array([a, p, z] if self.way in 'SN' else [p, a, z])
    def box(self, mat, tone, a0, a1, d0, d1, z0, z1, even=.02):
        p, q = self.face + self.s*d0, self.face + self.s*d1; put(mat, tone, *((a0, a1, p, q) if self.way in 'SN' else (p, q, a0, a1)), z0, z1, even)
    def flat(self, mat, tone, pts, d):
        P = np.array([self.at(a, d, z) for a, z in pts]); n = np.array(self.out); P = P if np.cross(P[1] - P[0], P[2] - P[0])@n > 0 else P[::-1]; k = len(P); N = np.tile(n, (k, 1)); cw.lay(mat, P, N, np.array([[0, i, i + 1] for i in range(1, k - 1)]), bd.place(P, N, mat), np.tile(np.asarray(tone, float), (k, 1)))
    def panes(self, a0, a1, z0, z1, d, wide=2.3, tone=BLUE, rows=1.9, dots=True, kind='mirror', gap=.018):
        """Large flush panes, held at their corners by small steel buttons; thin dark joints."""
        A = np.linspace(a0, a1, max(1, round((a1 - a0)/wide)) + 1); H = [z0] + [h for h in np.arange(0, 30, rows) if z0 + .5 < h < z1 - .5] + [z1]; self.box('HeroSteel', DARK, a0, a1, d - .12, d - .03, z0, z1, 0)
        for p, q in zip(A[:-1], A[1:]):
            for s, t in zip(H[:-1], H[1:]): glass.append((self, p + gap, q - gap, s + gap, t - gap, d, tone, kind))
        if dots:
            for p in A:
                for h in H[1:-1]:
                    for i in (-1, 1):
                        for j in (-1, 1):
                            if a0 < p + i*.14 < a1: self.box('HeroSteel', (.5, .5, .5), p + i*.14 - .035, p + i*.14 + .035, d - .03, d + .035, h + j*.14 - .035, h + j*.14 + .035)

    def portal(self, a0, a1, top, proud, deep, glazed, steps=4, tone=STONE):
        """A gate of stone that steps inwards. proud: how far it stands before the wall, deep: from its face to its back, glazed: from the wall to the glass (inwards)."""
        e, f = [0., .32] + [.32 + .23*(i + 1) for i in range(steps)], [proud - .27*i for i in range(steps + 1)]; back = proud - deep
        for i in range(steps + 1):
            t = np.asarray(tone)*dice.uniform(.96, 1.04); lo, hi = e[i], e[i + 1]; back = proud - deep + .008*i; over = .0 if i == 0 else .02
            self.box('HeroAshlar', t, a0 + lo - over, a0 + hi, back, f[i], -3, top - hi); self.box('HeroAshlar', t, a1 - hi, a1 - lo + over, back, f[i], -3, top - hi); self.box('HeroAshlar', t, a0 + lo - over, a1 - lo + over, back, f[i], top - hi, top - lo + over*.9)
        self.box('HeroSteel', DARK, a0 - .03, a1 + .03, proud - deep - .03, proud + .03, top, top + .07); k = e[-1]; self.panes(a0 + k, a1 - k, .85, top - k, -glazed, wide=(a1 - a0 - 2*k)/(4 if a1 - a0 > 12 else 2)); self.box('HeroAshlar', PALE, a0 + k, a1 - k, -glazed - .1, -glazed + .10, -3, .85)
        for z in (top - 1.15, 6.6): [self.box('HeroSteel', WHITE, a - .09, a + .09, f[-1] - .02, f[-1] + .22, z, z + .13) for a in (a0 + k - .18, a1 - k + .18)]
        return k

    def slim(self, a0, a1, top, proud=.5):
        """A narrow frame of stone round a strip of glass."""
        s, b = .27, -1.2; t = np.asarray(PALE)*dice.uniform(.96, 1.04)
        for p, q in ((a0, a0 + s), (a1 - s, a1)): self.box('HeroAshlar', t, p, q, b, proud, .0, top - s)
        self.box('HeroAshlar', t, a0, a1, b, proud, top - s, top); self.box('HeroAshlar', t, a0 - .012, a1 + .012, b - .012, proud + .02, -3, .856); self.box('HeroAshlar', t, a0 + s - .02, a0 + s + .05, b + .012, proud - .13, .84, top - s + .01); self.box('HeroAshlar', t, a1 - s - .05, a1 - s + .02, b + .012, proud - .13, .84, top - s + .01)
        self.box('HeroSteel', DARK, a0 - .02, a1 + .02, b - .02, proud + .02, top, top + .05); self.panes(a0 + s + .05, a1 - s - .05, .85, top - s, proud - .34, dots=False)

    def rough(self, a0, a1, z1):
        """A field of blocks that stand out unevenly, rosy and cream."""
        self.box('HeroStone', np.asarray(ROSE)*.7, a0, a1, -.6, -.02, -3, z1, 0); h = .315; row = 0
        for z in np.arange(.85, z1 - .1, h):
            x = a0 - (row % 2)*.35 - dice.uniform(0, .2); row += 1; top = min(z + h, z1)
            while x < a1 - .02:
                w = dice.choice([.45, .62, .62, .85]); p, q = max(x, a0), min(x + w, a1); q = a1 if a1 - q < .12 else q; x = q if q == a1 else x + w
                if q - p > .05: c = np.asarray(ROSE)*(1 - (m := dice.random()**1.4)) + np.asarray(PALE)*m; self.box('HeroStone', c, p + .006, q - .006, -.1, dice.choice([.015, .03, .045, .06]), z + .006, top - .006, .05)

    def eave(self, a0, a1, z, runs=0.):
        """The dark roof edge, rounded like a rolled mat, with a grey board under it."""
        self.box('HeroConcrete', GREY, a0 + .008, a1 - .008, -.9, .10, z - .92, z - .66); n = np.linspace(0, np.pi/2, 6); prof = [(-.9, -.68), (.30, -.68)] + [(.30 + .22*np.sin(t), -.62 + .62*(1 - np.cos(t))*1.) for t in n[1:]] + [(-.9, 0.)]
        p, q = self.at(a0, 0, z), self.at(a1, 0, z); left = self.way in 'NW'; L = [p, q] if left else [q, p]; bd.along(L, prof, 'HeroSteel', DARK)


def sides():
    S, L, R, N = Front(FRONT, 'S'), Front(-W, 'W'), Front(W, 'E'), Front(BACK, 'N')
    for s in (-1, 1):
        q = lambda a, b: (min(s*a, s*b), max(s*a, s*b))
        S.panes(*q(7.05, 12.41), .85, 11.4, -.12); S.panes(*q(17.67, 19.35), .85, 11.4, -.12); S.panes(*q(28.05, 31.55), .85, 9.5, -.12); S.panes(*q(37.34, W - .14), .85, 9.5, -.12, wide=2.6)
        for a, b, t in ((12.41, 13.37, PIL2), (16.71, 17.67, PIL2), (31.55, 32.51, PIL), (36.38, 37.34, PIL)): S.slim(*q(a, b), t)
        S.rough(*q(13.37, 16.71), 11.4); S.rough(*q(32.51, 36.38), 9.5); S.portal(*q(19.29, 28.11), SIDE, .56, 1.9, .8)
        for a, b in ((7.05, 12.42), (13.36, 16.72), (17.66, 19.35), (28.05, 31.56), (32.5, 36.39), (37.33, W + .02)): S.box('HeroAshlar', STONE, *q(a, b), -1., .42, -3, .85)
        for a, b, z in ((7.05, 12.42, MID), (13.36, 16.72, MID), (17.66, 19.35, MID), (28.05, 31.56, LOW), (32.5, 36.39, LOW)): S.eave(*q(a, b), z)
        c = s*23.7; S.box('HeroSteel', DARK, c - 1.35, c + 1.35, -.9, .05, .1, 3.1); [S.box('HeroSteel', (.10, .10, .11), c + k*.63 - .56, c + k*.63 + .56, .0, .075, .2, 2.95) for k in (-1, 1)]; [S.box('HeroSteel', (.5, .5, .5), c + k*.1 - .02, c + k*.1 + .02, .07, .14, .8, 2.) for k in (-1, 1)]
        S.box('HeroPave', PALE, c - 2.6, c + 2.6, 0, 2.2, -3, .1)
    k = S.portal(-7.07, 7.07, GATE, 1.1, 3.05, 1.55, tone=np.asarray(STONE)*1.02); S.box('HeroPave', PALE, -8.4, 8.4, -1.6, 3.2, -3, .1); emblem(S)
    for i, a in enumerate(np.arange(-6.72, 6.73, .28)):                                                # the carved band over the great gate
        for k, z in enumerate((GATE - .25, GATE - .09)): S.box('HeroAshlar', np.asarray(PALE)*(1. if (i + k) % 2 else .82), a - (.055 if (i + k) % 2 else .11), a + (.055 if (i + k) % 2 else .11), 1.05, 1.135 if (i + k) % 2 else 1.12, z - (.075 if (i + k) % 2 else .04), z + (.075 if (i + k) % 2 else .04))
    for c in (-3.1, 0, 3.1):
        S.box('HeroSteel', DARK, c - 1.2, c + 1.2, -1.7, -1.22, .1, 2.95)
        for j in (-1, 1): glass.append((S, c + j*.56 - .46, c + j*.56 + .46, .28, 2.78, -1.205, (.45, .5, .55), 'bare')); S.box('HeroSteel', (.55, .55, .55), c + j*.09 - .02, c + j*.09 + .02, -1.21, -1.12, .8, 2.)
    for f in (L, R):                                              # the two short sides
        y = lambda v: FRONT + v
        f.panes(y(.14), y(2.64), .85, 9.5, -.12, wide=2.6); f.panes(y(5.8), y(8.), .85, 9.5, -.12); f.slim(y(2.64), y(3.6), PIL); f.slim(y(4.84), y(5.8), PIL); f.rough(y(3.6), y(4.84), 9.5); f.portal(y(7.97), y(15.81), SIDE, 1.5, 1.8, .25, tone=np.asarray(STONE)*1.02)
        f.box('HeroAshlar', STONE, y(15.75), BACK, -1., 0, -3, 9.75); f.eave(y(15.77), BACK + .3, LOW)
        for a, b in ((-.02, 2.65), (3.59, 4.85), (5.79, 8.)): f.box('HeroAshlar', STONE, y(a), y(b), -1., .415, -3, .862)
        for a, b in ((3.59, 4.85), (5.79, 8.)): f.eave(y(a), y(b), LOW)
    for s in (-1, 1):                                             # the roof edge goes round the glass corner
        P = [(s*37.33, FRONT, LOW), (s*W, FRONT, LOW), (s*W, FRONT + 2.65, LOW)]; n = np.linspace(0, np.pi/2, 6); prof = [(-.6, -.68), (.30, -.68)] + [(.30 + .22*np.sin(t), -.62 + .62*(1 - np.cos(t))) for t in n[1:]] + [(-.6, 0.)]; bd.along(P[::-1] if s > 0 else P, prof, 'HeroSteel', DARK); put('HeroConcrete', GREY, *sorted((s*37.33, s*(W + .1))), FRONT - .1, FRONT + 2.65, LOW - .92, LOW - .66); put('HeroSteel', FRAME, *sorted((s*(W - .15), s*(W - .06))), FRONT + .06, FRONT + .15, .85, 9.5)
    N.box('HeroAshlar', STONE, -W + .95, W - .95, -.8, -.012, -3, LOW - .9); N.box('HeroSteel', DARK, -W, W, -.8, .25, LOW - .9, LOW - .02)
    put('HeroConcrete', GREY, -W + 1.2, W - 1.2, FRONT + 2.3, BACK - .4, -3, 9.4, 0); put('HeroConcrete', (.36, .35, .33), -W + .8, W - .8, FRONT + 2.3, BACK - .2, 9.4, LOW - .06, 0)
    for a, b, z in ((7., 19.32, MID), (28.05, W - .3, LOW)):
        for s in (-1, 1): put('HeroConcrete', (.36, .35, .33), *sorted((s*a, s*b)), FRONT + .4, FRONT + 2.4, 8.9 if z == LOW else 10.8, z - .07, 0)
    put('HeroConcrete', GREY, -19.3, 19.3, FRONT + 2.28, FRONT + 9., 9.39, MID - .06, 0); put('HeroSteel', DARK, -19.32, 19.32, FRONT + 8.7, FRONT + 9.03, LOW - .1, MID); [put('HeroAshlar', STONE, *sorted((s*19.31, s*18.9)), FRONT + 1.5, FRONT + 8.9, LOW - .1, MID - .01) for s in (-1, 1)]


def emblem(S):
    """The buta, a drop with a bent tip: a white line on the glass, a small full one of rosy stone in it."""
    P = np.array([(392, 272), (380, 274), (371, 288), (377, 312), (397, 348), (409, 398), (403, 448), (381, 484), (345, 498), (311, 481), (286, 441), (275, 386), (284, 331), (309, 286), (344, 259), (378, 249), (402, 256), (409, 274), (398, 289), (385, 288)], float); x, z = (P[:, 0] - 342)*.040, 11.75 - (P[:, 1] - 249)*.0285
    t = np.arange(len(P)); u = np.linspace(0, len(P) - 1, 90); from_ = lambda q: np.array([sum(q[min(max(int(i) + k - 1, 0), len(q) - 1)]*c for k, c in enumerate(cat(i - int(i)))) for i in u]); X, Z = from_(x), from_(z); d = 1.15; L = np.array([S.at(a, -d, h) for a, h in zip(X, Z)])
    T = np.gradient(L, axis=0); T = T/np.linalg.norm(T, axis=1)[:, None]; n = np.tile([0., -1, 0], (len(L), 1)); cw.strip(L, np.cross(T, n), n, ((-.13, .13), (-.05, .06)), mat='HeroConcrete', tone=(.74, .73, .68))
    for i in range(4, 80, 9): S.box('HeroSteel', (.4, .4, .4), X[i] - .03, X[i] + .03, -1.56, -d - .02, Z[i] - .03, Z[i] + .03)
    a = np.linspace(0, 2*np.pi, 28, endpoint=False); r = 1 - .42*np.exp(-((a - .55)/.36)**2); q = np.stack([.05 + .98*np.cos(a)*(1 - .12*np.sin(a))*r + .12*np.sin(a), 7.35 + 1.30*np.sin(a)*r], 1); bd.upright(q, (0, FRONT + d - .07), 0., 0., .16, 'HeroStone', (.55, .42, .34)); S.box('HeroSteel', (.4, .4, .4), -.1, .1, -1.56, -d - .05, 7.2, 7.4)


def cat(t): return (-.5*t + t*t - .5*t**3, 1 - 2.5*t*t + 1.5*t**3, .5*t + 2*t*t - 1.5*t**3, -.5*t*t + .5*t**3)


def window(f, a, z0, z1, wide=1.32, point=0.):
    """A white window in a low stone frame; point: how much higher its middle is."""
    w = wide/2; P = [(a - w, z0), (a + w, z0), (a + w, z1)] + ([(a, z1 + point)] if point else []) + [(a - w, z1)]; glass.append((f, P, None, None, None, .03, (.62, .74, .9), 'room')); b = lambda *q: f.box('HeroConcrete', WHITE, *q, .02)
    for x in (a - w, a, a + w): b(x - .035, x + .035, .0, .085, z0, z1 + (point if x == a else 0))
    for z in (z0, (z0 + z1)/2, z1): b(a - w, a + w, .0, .08, z - .035, z + .035)
    if point:
        for s in (-1, 1): bd.bars([f.at(a + s*w, .054 + .005*s, z1)], [f.at(a, .054 + .005*s, z1 + point)], .07, .08, 'HeroConcrete', WHITE)


def hall():
    """The low long part with its pointed windows; what stands on its roof."""
    V = [31.35, 37.25, 43.4, 47.6, 50.4, 55.85, 61.6, 65.8, 68.6, 74.2, 79.8, 85.4, 91.]; no = {31.35, 50.4, 68.6}
    put('HeroConcrete', GREY, -HALL + .5, HALL - .5, BACK - .3, REAR - .5, -3, EAVES - .05, 0)
    for way, face in (('W', -HALL), ('E', HALL), ('N', REAR)):
        f = Front(face, way); a0, a1 = (BACK, REAR) if way != 'N' else (-HALL, HALL); f.box('HeroAshlar', STONE, a0 + (0 if way != 'N' else .012), a1 - .012, -.6, 0, -3, EAVES - .6, 0); f.box('HeroSteel', (.06, .055, .05), a0 - (.0 if way != 'N' else .28), a1 + .28, -.6, .28 if way != 'N' else .275, EAVES - .62, EAVES); f.box('HeroAshlar', np.asarray(PALE)*.9, a0, a1 + .06, -.3, .07, -3, .45 if way != 'N' else .465)
        C = [FRONT + v for v in V] if way != 'N' else [-26, -20.5, -15, -9.5, 9.5, 15, 20.5, 26]
        for v, y in zip(V, C):
            for s in (-1, 1): f.box('HeroAshlar', PALE, y + s*.86 - .06, y + s*.86 + .06, -.05, .075, .4, 7.05)          # two thin ribs run from the ground up to the point
            for s in (-1, 1): bd.bars([f.at(y + s*.88, .02 + .005*s, 7.02)], [f.at(y, .02 + .005*s, 8.12)], .12, .11, 'HeroAshlar', PALE)
            window(f, y, 5.1, 6.9, point=.82); f.box('HeroConcrete', PALE, y - .17, y + .17, -.05, .10, 8.30, 8.64); f.box('HeroSteel', (.3, .3, .3), y - .09, y + .09, -.05, .22, 8.64, 8.74)
            if v not in no: window(f, y, 1.1, 2.9)
            else: f.box('HeroSteel', (.16, .15, .14), y - .6, y + .6, -.05, .05, .02, 2.5)
        if way == 'N':
            for c in (-3.4, 3.4): f.box('HeroSteel', (.20, .20, .21), c - 2.2, c + 2.2, -.05, .045, -.5, 4.2); [f.box('HeroSteel', (.15, .15, .16), c - 2.15, c + 2.15, .0, .082, z, z + .05) for z in np.arange(.4, 4.1, .5)]
            f.box('HeroConcrete', GREY, -6.4, 6.4, -.05, 1.15, 4.5, 4.75)
    put('HeroConcrete', (.40, .39, .37), -HALL + .5, HALL - .5, BACK - .1, REAR - .5, EAVES - .06, EAVES - .02, 0); put('HeroConcrete', (.46, .46, .44), -25, 25, BACK + 3., 8.15, EAVES - .1, 11., 0); put('HeroConcrete', (.42, .41, .39), -24.7, 24.7, BACK + 3.3, 7.9, 10.9, 11.06, 0)
    for x, y, s in ((-27.5, 4.6, 1.2), (-28.6, 10., .9), (-24., 26., 1.3), (24., 26., 1.3), (27.5, -4., 1.1), (28., 14., 1.), (-10., 34., 1.5), (10., 34., 1.5), (0., 40., 1.2)):
        put('HeroConcrete', (.48, .48, .46), x - s, x + s, y - s*.8, y + s*.8, EAVES - .1, EAVES + 1.25); put('HeroSteel', DARK, x - s*.5, x + s*.5, y - s*.45, y + s*.45, EAVES + 1.2, EAVES + 1.8)
    for x, y in ((-18., -14.), (-9., -14.), (9., -14.), (18., -14.), (-14., -3.), (14., -3.)): put('HeroConcrete', (.5, .5, .48), x - 1.3, x + 1.3, y - .9, y + .9, 11., 12.1); put('HeroSteel', DARK, x - .9, x + .9, y - .6, y + .6, 12.1, 12.18)


def stage():
    """The high block: glass between slender upright ribs, thin level lines on its short sides."""
    x, y0, y1 = 18., 8., 23.5; put('HeroSteel', DARK, -x + .3, x - .3, y0 + .3, y1 - .3, EAVES - .2, STAGE - .1, 0); put('HeroConcrete', (.36, .35, .33), -x + .2, x - .2, y0 + .2, y1 - .2, STAGE - .12, STAGE + .02, 0)
    for way, face, a0, a1, n in (('S', y0, -x, x, 19), ('N', y1, -x, x, 19), ('W', -x, y0, y1, 8), ('E', x, y0, y1, 8)):
        f = Front(face, way); A = np.linspace(a0, a1, n + 1); H = np.linspace(EAVES, STAGE - .28, 13)
        for p, q in zip(A[:-1], A[1:]):
            for s, t in zip(H[:-1], H[1:]): glass.append((f, p, q, s, t, -.12, (.31, .38, .42), 'mirror'))
        for a in A[1:-1]: f.box('HeroConcrete', PALE, a - .115, a + .115, -.2, .22, EAVES - .1, STAGE - .27)
        for z in H[1:-1]: f.box('HeroConcrete', PALE if n == 8 else (.10, .11, .12), a0 + .1, a1 - .1, -.2, -.05 if n == 8 else -.10, z - .035, z + .035)
        f.box('HeroSteel', (.09, .08, .075), a0 - (.26 if n == 19 else -.3), a1 + (.26 if n == 19 else -.3), -.35, .26 if n == 19 else .255, STAGE - .28, STAGE + .06)
    for s in (-1, 1):
        for y in (y0, y1): put('HeroConcrete', PALE, s*x - .2, s*x + .2, y - .2, y + .2, EAVES - .1, STAGE - .275)


def basin():
    """The raised basin on the axis of the door, a bridge across it, a railing of greenish glass."""
    x, y0, y1 = 18.5, -77., -61.; rim = lambda *q: put('HeroPave', PALE, *q, -3, .50)
    rim(-x, x, y0, y0 + .5); rim(-x, x, y1 - .5, y1); rim(-x, -x + .5, y0 + .5, y1 - .5); rim(x - .5, x, y0 + .5, y1 - .5); put('HeroWater', (.020, .085, .105), -x + .4, x - .4, y0 + .4, y1 - .4, -3, .36, 0); put('HeroPave', PALE, -2.2, 2.2, y0 - .9, y1 + .9, -3, .53)
    for s in (-1, 1): put('HeroPave', PALE, -2.2, 2.2, *sorted((s*8.9 - 69, s*9.9 - 69)), -3, .27)
    def rail(p, q):
        p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); n = max(1, round(L/1.5)); u = (q - p)/L
        for i in range(n): a, b = p + u*(L*i/n + .04), p + u*(L*(i + 1)/n - .04); w = np.array([abs(u[1]), abs(u[0])])*.012; put('HeroWater', (.10, .26, .25), a[0] - w[0], b[0] + w[0], a[1] - w[1], b[1] + w[1], .58, 1.38, .06)
        for i in range(n + 1): c = p + u*L*i/n; put('HeroSteel', (.55, .56, .56), c[0] - .025, c[0] + .025, c[1] - .025, c[1] + .025, .45, 1.45)
        w = np.array([abs(u[1]), abs(u[0])])*.03; put('HeroSteel', (.6, .6, .6), p[0] - w[0], q[0] + w[0], p[1] - w[1], q[1] + w[1], 1.45, 1.5)
    for s in (-1, 1):
        for y in (y0 + .25, y1 - .25): rail(*sorted([(s*2.25, y), (s*(x - .25), y)]))
        rail((s*(x - .25), y0 + .25), (s*(x - .25), y1 - .25)); rail((s*2.05, y0 + .25), (s*2.05, y1 - .25))


def flush():
    """Lays all boxes and panes that were collected."""
    for mat, L in store.items(): q = np.array(L); bd.box(*q[:, :6].T, mat, np.clip(q[:, 6:], 0, 1))
    store.clear(); V, N, F, UV, C, b, r = [], [], [], [], [], 0, dice
    M = [[], [], [], [], 0]
    for f, a0, a1, z0, z1, d, tone, kind in glass:
        L = a0 if a1 is None else [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]; n = np.array(f.out); P = np.array([f.at(a, d, z) for a, z in L]); u = np.cross([0, 0, 1.], n); t = r.normal(0, .0035, 2); m = n + t[0]*u + [0, 0, t[1]]; m = m/np.linalg.norm(m)
        if a1 is not None: P = P - ((P - P.mean(0))@m/(n@m))[:, None]*n
        if np.cross(P[1] - P[0], P[2] - P[0])@n < 0: P = P[::-1]
        if kind == 'mirror': M[0].append(P); M[1].append(np.tile(m, (4, 1))); M[2].append(np.array([[0, 1, 2], [0, 2, 3]]) + M[4]); M[4] += 4; M[3].append(np.tile(np.clip(np.asarray(tone)*(1 + r.normal(0, .05)), 0, 1), (4, 1))); continue
        k = len(P); cell = cw.ROOMS - cw.RARE + r.integers(0, 2) if kind == 'bare' else r.integers(0, cw.ROOMS - cw.RARE); x = P@u; x = (x - x.min())/np.ptp(x); z = (P[:, 2] - P[:, 2].min())/np.ptp(P[:, 2]); s = .02 + .96*np.stack([x, z], 1)
        V.append(P); N.append(np.tile(m, (k, 1))); F.append(np.array([[0, i, i + 1] for i in range(1, k - 1)]) + b); b += k; UV.append(np.stack([(cell % 8 + s[:, 0])/8, (cell//8 + s[:, 1])/4], 1)); C.append(np.tile(np.clip(np.asarray(tone)*(1 + r.normal(0, .06)), 0, 1), (k, 1)))
    if V: cw.lay('HeroGlass', np.concatenate(V), np.concatenate(N), np.concatenate(F), np.concatenate(UV), np.concatenate(C))
    if M[0]: cw.lay('HeroMirror', np.concatenate(M[0]), np.concatenate(M[1]), np.concatenate(M[2]), np.zeros((M[4], 2)), np.concatenate(M[3]))
    glass.clear()


def hull():
    """Plain bodies for the bumps."""
    from mason import hull_box as b
    b(-W, W, FRONT, BACK, -3, LOW); b(-19.3, 19.3, FRONT, FRONT + 9., LOW - .1, MID); b(-HALL, HALL, BACK - .1, REAR, -3, EAVES); b(-25, 25, BACK + 3., 8.15, EAVES - .1, 11.); b(-18, 18, 8., 23.5, EAVES - .1, STAGE); b(-7.07, 7.07, FRONT - 1.1, FRONT + 1.9, -3, GATE)
    for s in (-1, 1): b(*sorted((s*19.29, s*28.11)), FRONT - .56, FRONT + 1.3, -3, SIDE); b(*sorted((s*(W - .3), s*(W + 1.5))), FRONT + 7.97, FRONT + 15.81, -3, SIDE)
    for s in (-1, 1): b(*sorted((s*2.05, s*18.5)), -77., -61., -3, 1.4)
    b(-2.2, 2.2, -77.9, -60.1, -3, .53)
