"""Roadster: small, open, two seats. A long bonnet, the people just before the rear wheels, round hips over the wheels, slim lamps, round red lamps on a short tail,
two steel hoops behind the seats and the folded roof under a cover. No roof: what the net draws behind the windscreen is taken away along the edge of the doors."""
import numpy as np
import fastsaloon
from cage import Cage, flares, fold, swage
from saloon import pockets
from skin import unit, resample
from stretch import Stretch
from coupe import Coupe, disc

AXLES = (-1.1861, 1.1208)
TYRE = (.3018, .2043, .2199)
ARCH = .332
S = Stretch([(0, 0), (.30, .275), (.64, .565), (.82, .745), (.91, .836), (.99, .905)],
            [(-2.392, -1.950), (-1.4748, -1.1844), (-1.06, -.520), (-.26, .130), (.385, .600), (1.0, .920), (1.3808, 1.1237), (1.81, 1.480), (2.396, 1.946)],
            [(.15, .115), (.30, .255), (.47, .405), (.57, .490), (.66, .570), (.728, .632), (.80, .695), (.85, .730), (.906, .766), (.954, .792), (.99, .810), (1.018, .825), (1.10, .889), (1.25, 1.047), (1.345, 1.142), (1.425, 1.222)])


def frame_roof(x, y):
    """In the sizes of the fast saloon: the top of the windscreen frame and what would be a roof behind it."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 1.425 - .044 * np.maximum(0, -(y - .10) / .44) ** 2.2 - .060 * np.maximum(0, (y - .05) / .60) ** 2 - .125 * x * x - .100 * x ** 4


roof = S.roof(frame_roof)
L = S.lines
ease = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
HANDLES = [(.600, .700)]


def net():
    P = S.net(fastsaloon.net(frame_roof, [-.160, -.130, -.080, -.02, .05, .13, .22, .31, .39, .44, .47],
                             [(1.300, 1.078), (1.050, 1.150, .955), (.720, 1.290, .905), (.600, 1.330, .875)], .560, .5))
    y, z = P[..., 1].copy(), P[..., 2].copy()
    P[..., 2] -= .085 * ease((-1.05 - y) / .85) * np.clip((z - .36) / .34, 0, 1)
    P[..., 2] -= .050 * ease((y - 1.10) / .80) * np.clip((z - .45) / .35, 0, 1)
    return P


def surface():
    n = net()
    return Cage(n, roof, len(n) - 3, [
        flares([(y, TYRE[0]) for y in AXLES], ARCH, .060, lip=.014, soft=.240, step=.16), pockets(HANDLES, .080, .030, .016, .50),
        swage([(-.62, .300), (0, .325), (.60, .375)], .018, .140, (-.60, -.20, .10, .56), edge=.013, out=.04, more=(-.035, -.065, -.095, .17, .20, .23, .26, .30))])


OUT = ('lamp', 'eyes', 'day', 'tail', 'tail_spot', 'tail_rooms', 'grille_posts', 'slits', 'gills', 'rear_door', 'roof_tile', 'lip_tail', 'bonnet_lip', 'ditch', 'roof_at', 'front_door', 'frame', 'panes', 'posts', 'sail',
       'rear_screen', 'rear_in', 'belts', 'belt_ends', 'pipes', 'vanes')
R1, R2 = (.590, .622, .062), (.702, .626, .035)                                   # tail lamps: place, height, radius
D = S.drawing({k: v for k, v in fastsaloon.D.items() if k not in OUT},
    lamp=([('f', .455, .528), ('f', .490, .498), ('f', .60, .496), ('f', .700, .512), ('s', -1.700, .538), ('s', -1.610, .580), ('s', -1.540, .628), ('s', -1.620, .626), ('s', -1.700, .612), ('f', .70, .588), ('f', .60, .568), ('f', .51, .546)],
          [.008, .010, 0, 0, 0, 0, .006, 0, 0, 0, 0, .008], [(1, 6), (6, 11)]),
    eyes=dict(bowls=[], balls=[(.572, .5310, .0215), (.662, .5470, .0215)]),
    day=[('f', .512, .5100), ('f', .60, .5085), ('f', .700, .5245), ('s', -1.700, .5500), ('s', -1.625, .5870), ('s', -1.580, .6160)],
    grille=([('f', 0, .206), ('f', .330, .209), ('f', .424, .240), ('f', .352, .374), ('f', 0, .388)], [0, .030, .034, .030, 0], ()), grille_bars=((.250, .295, .340), .0045), slat_tile='trim', frame_tile='piano',
    mouth=([('f', 0, .152), ('f', .32, .154), ('f', .38, .159), ('f', .35, .172), ('f', 0, .174)], [0, .004, .004, .004, 0], ()), mouth_bars=((.163,), .0020),
    fog=([('f', .540, .222), ('f', .680, .234), ('f', .738, .272), ('f', .742, .336), ('f', .700, .346), ('f', .585, .276)], [.016, .024, .020, .014, .020, .024], ()), fog_deep=.060, fog_floor='gap',
    slits=(), gills=(([('s', -.735, .640), ('s', -.625, .645), ('s', -.640, .672), ('s', -.745, .666)], [.008] * 4),),
    bonnet=([('f', 0, .556), ('f', .27, .558), ('f', .405, .574), ('t', .476, -1.690), ('t', .540, -1.440), ('t', .585, -1.160), ('t', .607, -.880), ('t', .622, -.600), ('t', .588, -.520), ('t', .41, -.578), ('t', 0, -.640)],
            [0, 0, .05, 0, 0, 0, 0, .03, .03, 0, 0], [(3, 7), (8, 10)]), bonnet_at=(-1.2, -.8),
    lip=([('f', 0, .138), ('f', .45, .141), ('f', .62, .152), ('s', -1.640, .166)], .172),
    wing=([('s', -1.632, .570), ('s', -1.605, .520), ('s', -1.560, .478)], .450),
    # The edge of the opening: over the windscreen frame, down behind the pillar, along the door, round behind the seats.
    opening=([('f', 0, 1.2010), ('f', .28, 1.1930), ('f', .41, 1.1760), ('s', .150, 1.131), ('s', .030, 1.045), ('s', -.095, .945), ('s', -.262, .8225), ('s', -.100, .8215), ('s', .15, .8250), ('s', .45, .8335), ('s', .72, .8450), ('s', .90, .8570),
              ('t', .7100, 1.000), ('t', .7000, 1.060), ('t', .6750, 1.115), ('t', .6250, 1.150), ('t', .50, 1.166), ('t', .30, 1.174), ('t', 0, 1.178)], [0, 0, 0, .045, 0, 0, .035] + [0] * 12, [(0, 2), (3, 5), (7, 18)]),
    door=([('s', -.225, .8215), ('s', -.36, .8155), ('s', -.462, .806), ('s', -.482, .740), ('s', -.478, .55), ('s', -.462, .270), ('s', -.36, .262), ('s', .34, .268), ('s', .50, .310), ('s', .62, .430), ('s', .70, .580), ('s', .745, .720), ('s', .752, .800), ('s', .742, .880)],
          [0, 0, .030, 0, 0, .060, 0, 0, 0, 0, 0, 0, 0, 0], [(2, 4), (6, 13)]),
    clear=(.970, .960), prints=(.8343, -.560, .960),
    lid=([('t', 0, 1.222), ('t', .30, 1.218), ('t', .530, 1.206), ('t', .596, 1.280), ('t', .610, 1.440), ('t', .596, 1.680), ('r', .560, .738), ('r', .505, .706), ('r', 0, .694)], [0, 0, .04, .02, .20, 0, .03, .03, 0]), lid_at=(1.3, 1.5),
    tail=disc(*R1), tail_rounds=(R1, R2),
    hip=([('r', .700, .593), ('s', 1.700, .575), ('s', 1.600, .550), ('s', 1.500, .520)], .490),
    bay=([('r', 0, .352), ('r', .286, .354), ('r', .312, .382), ('r', .292, .482), ('r', 0, .486)], [0, .02, .02, .02, 0]),
    valance=([('r', 0, .182), ('r', .50, .185), ('r', .660, .204), ('r', .590, .276), ('r', .43, .298), ('r', 0, .304)], [0, 0, .03, .03, .03, 0]),
    reflex=([('r', .590, .336), ('r', .690, .350), ('r', .692, .368), ('r', .594, .355)], .005),
    fins=((.090, .200, .100, .11), (.200, .200, .100, .11)), pipes=((.330, .236, .040),),
    flap=[('s', 1.325, .716), ('s', 1.332, .788), ('s', 1.415, .790), ('s', 1.418, .722)],
    splitter=[('f', 0, .124), ('f', .42, .126), ('f', .62, .138), ('s', -1.660, .150), ('s', -1.530, .162)],
    sill_line=[('s', -.70, .180), ('s', 0, .177), ('s', .62, .184)], skirt=[('s', -.835, .142), ('s', -.40, .140), ('s', .30, .143), ('s', .785, .150)],
    plate=('10-WR-184', .352, .418), bar=(.505, .27), bar_tile='piano', handles=HANDLES, mirror=(.900, -.090, .880), belts=())


class Roadster(Coupe):
    D = D

    def draw_doors(self):
        p, r, runs = self.D['door']; self.cut('gap', self.draw_line(p, r, False, runs), False)
        p = self.D['sill_line']; a = self.arch - .001; reach = lambda z: np.sqrt(a * a - (z - self.k['tyre'][0]) ** 2)
        ends = ('s', self.ya + reach(p[0][2]), p[0][2]), ('s', self.yb - reach(p[-1][2]), p[-1][2])
        self.cut('fine', self.draw_line([ends[0], *p, ends[1]], 0, False, [(0, len(p) + 1)]), False)
        self.region(self.spot_at(('s', 0, p[1][2] - .020)), tile='piano')

    def draw_screens(self):
        """Only the windscreen; behind its frame the car is open."""
        L, D, seed = self.draw_line, self.D, self.spot_at
        p, r = D['screen']; self.screen = L(p, r, False); self.cut('seal', self.screen)
        ends = np.array([self.near(l, p) for l, p in zip((self.bonnet, self.screen), D['scuttle'])]); self.cut('gap', ends + (ends - ends[::-1]) * .06)
        self.cut('print', L(*D['screen_in'], False))
        self.region(seed(('f', .3, D['clear'][0])), tile='windscreen', sink=.004, rim='glassrim')
        self.region(seed(('f', .3, D['prints'][0])), tile='piano', sink=.004, rim='glassrim')
        self.region(seed(('t', .3, D['prints'][1])), tile='trim', sink=.010)
        p, r, runs = D['opening']
        self.edge = L(p, r, False, runs); self.cut('edge', self.edge, False); self.region(seed(('t', .2, .60)), tile='gap', drop=True)

    def fin(self): pass

    def sheet(self, tile, rows, middle):
        """A sheet through rows of points that looks away from the row `middle` on every place."""
        b = self.bag; n = len(b.items); rows = np.asarray(rows)
        b.grid(tile, rows); P, N, _, F, *_ = b.items[n]; a = P[F]; w = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); c = a.mean(1)
        near = middle[np.argmin(np.linalg.norm(c[:, None] - middle[None], axis=2), 1)]
        if (w * (c - near)).sum() < 0: del b.items[n:]; b.grid(tile, rows, flip=True)

    def glass_back(self):
        """On an open car one sees the windscreen from behind too: the same glass and its black border once more, turned round."""
        b = self.bag; P = self.low.at(*self.screen.T); lo, hi = P.min(0) - .02, P.max(0) + .02
        for Q, N, t, F, p, k in b.items[:]:
            c = Q[F].mean(1); m = (np.abs(c[:, 0]) < hi[0]) & (c[:, 1:] > lo[1:]).all(1) & (c[:, 1:] < hi[1:]).all(1) & (N[F].mean(1)[:, 1] < -.3) if k in ('windscreen', 'piano', 'glassrim') else np.zeros(len(F), bool)
            if m.any(): b.items.append((Q - N * .0045, -N, t, F[m][:, ::-1], p, k))

    def liner(self):
        """What one sees because there is no roof: padding round the frame of the windscreen, the rolled edge of doors and rear panel, the cover over the folded roof, two hoops."""
        b = self.bag; self.glass_back(); n0 = len(b.items)
        q = resample(self.edge, .006); P = self.low.at(*q.T); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        q = q[np.unique(np.searchsorted(d, np.linspace(0, d[-1], int(d[-1] / .035)))).clip(0, len(d) - 1)]
        P, N = self.low.at(*q.T), self.low.normal(*q.T); P[0, 0] = P[-1, 0] = 0; k = int(np.argmin(P[:, 1])); up = np.array([0, 0, 1.]); T = unit(np.gradient(P, axis=0))
        # The frame: a pad on its back side, from the edge towards the glass, everywhere just under the metal. Its foot runs down inside the door.
        far = np.linalg.norm(P[:k + 1] - P[k], axis=1) > .060; A, M, U, p = P[:k + 1][far], N[:k + 1][far], T[:k + 1][far], q[:k + 1][far]; W = unit(np.cross(U, M))
        def along(x, deep):
            r = p.copy()
            for _ in range(5):
                e, f, _n = self.low.frame(*r.T); w = W * x / 5; E, F, G = (e * e).sum(1), (e * f).sum(1), (f * f).sum(1); u, v = (w * e).sum(1), (w * f).sum(1); D = E * G - F * F
                r = np.clip(r + np.stack([(G * u - F * v) / D, (E * v - F * u) / D], -1), [0, 0], [self.low.S, 1])
            return self.low.at(*r.T) - self.low.normal(*r.T) * deep
        rows = [along(.007, -.0008), A - W * .001 + M * .0022, A - W * .0055 - M * .003, A - W * .0075 - M * .013, A - W * .002 - M * .024, along(.024, .028), along(.060, .024), along(.068, .007)]
        rows = [np.vstack([r, r[-1:] + U[-1:] * .055 - [.030, 0, 0]]) for r in rows]
        self.sheet('trim', rows, (rows[1] + rows[4] + rows[6]) / 3)
        # Doors and rear panel: a rolled edge that drops down to the door cards and behind the seats.
        A, U = P[k:], T[k:]; W = unit(np.cross(U, up)); W *= np.sign((W * ([0, .35, .8] - A)).sum(1))[:, None]
        rows = [A + W * x + up * z for x, z in ((-.0070, .0006), (-.0010, .0036), (.0100, .0075), (.0380, .0065), (.0560, -.0020), (.0640, -.0220))]
        rows.append(A + W * .066 - up * (.300 - .130 * ease((A[:, 1] - .45) / .30))[:, None])                 # over the rear wheels it stays above their arch
        self.sheet('bolster', rows, A + W * .030 - up * .100)
        b.mirror(n0)
        # The folded roof lies under a cover of cloth between the hoops and the lid.
        x = np.linspace(-1, 1, 25); half, y0, y1 = .600, .790, 1.115
        prof = [(0, -.10), (.004, -.012), (.022, .008), (.09, .020), (.20, .024), (.285, .014), (.322, -.004), (.325, -.06)]
        rows = []
        for t, h in prof:
            e = np.clip((1 - np.abs(x)) / .10, 0, 1) ** .5; rows.append(np.stack([x * half, np.full(25, y0 + t) - .020 * np.abs(x) ** 4 * (t > .1), .842 + (h + .05) * e - .05], -1))
        mid = np.stack([x * half, np.full(25, (y0 + y1) / 2), np.full(25, .78)], -1); self.sheet('clad', rows, mid)
        for s in (-1, 1):
            t = np.linspace(0, np.pi, 21); w = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .55; h = np.sin(t) ** .55
            path = np.stack([s * .325 + .135 * w, .735 + 0 * t - .030 * h, .800 + .245 * h], -1); path = np.vstack([path[:1] - [0, 0, .12], path, path[-1:] - [0, 0, .12]])
            b.tube('satin', path, .0190, 14, (0, 1, 0)); b.box('bolster', (s * .325, .742, .82), (.30, .045, .17), .018)
        b.box('bolster', (0, .742, .78), (1.20, .060, .13), .022)
        # Mirror on the frame.
        b.tube('trim', [(0, .150, 1.164), (0, .190, 1.112)], .009); b.box('trim', (0, .200, 1.100), (.225, .030, .064), .014); b.box('mirror', (0, .216, 1.100), (.200, .004, .048))


def numbers():
    return dict(size=(3.89, 1.735, 1.200), axles=AXLES, tyre=TYRE, arch=ARCH, step=.056, track=.8712, track_rear=.8693, rear_width=.22328, rims='blade10', fold=.0006, surface=surface, roofline=roof, cabin_rows=(-8, -4),
                floor=.13, glass=dict(z=(.812, 1.080), cabin=dict(rows=(.46,), dash=-.16, back=.74, wheel=(.33, .06))), house=dict(belt=.70, base=.70))


MODELS = {'Roadster': (Roadster, numbers)}
