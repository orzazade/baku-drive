"""ForwardVan: the van with the driver over the front wheels, drawn as a cage with the parts of period.py.

Class of car, published figures: 4.36 m long, 1.94 wide, 2.09 high, wheelbase 2.30, track 1.44.
Its marks: a round nose without a bonnet, round lamps wide apart over round turn lamps, a trapezoid mouth low between them, a step all round the body under
the windows, a rain gutter that runs forward as a peak over the windscreen, a pressed blind panel behind the front door, two doors at the back.
"""
import numpy as np
from cage import Cage, Opening, flares
from saloon import Net
from period import Period
from shapes import basis_from

AXLES = (-1.1500, 1.1500)
TYRE = (.3740, .2150, .2085)
FRONT = Opening([(-.525, .440), (-.425, .776), (.130, .776), (.405, .440)], .125)
REAR = Opening([(-.530, .440), (-.440, .772), (.115, .772), (.390, .470)], .125)
BOX = lambda v, a, b, c, d: [(v, a, c), (v, b, c), (v, b, d), (v, a, d)]
RING = lambda v, x, z, r, n=20: [(v, float(x + r * np.cos(t)), float(z + r * np.sin(t))) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def roof(x, y):
    x, y = np.abs(np.asarray(x, float)), np.asarray(y, float)
    a = np.clip(x / .885, 0, 1.05) ** 3.0; b = np.clip((np.abs(y - .05) - 1.26) / .665, 0, 1.05) ** 2.3
    return 1.974 + .112 * (1 - a - b + a * b)


def net():
    n = Net(low=[-1.80, -1.62, -1.36, -1.02, -.60, -.10, .42, .92, 1.34, 1.66, 1.82],
            high=[-1.750, -1.62, -1.38, -1.04, -.60, -.10, .42, .92, 1.33, 1.65, 1.80],
            top=[-1.540, -1.44, -1.26, -.97, -.58, -.10, .40, .88, 1.28, 1.59, 1.735],
            ends=[(-1.80, .008), (-1.55, .001), (-1.3, 0), (0, 0), (1.4, 0), (1.66, .003), (1.82, .012)],
            nx=(0, .38, .70, .885, .957), nbow=(0, .007, .034, .092, .172), tx=(.955, .835, .45, 0), tbow=(.105, .022, .003, 0),
            fx=(0, .27, .47, .600, .680), bx=(.665, .54, .30, 0))
    r, N, T = n.row, n.nose, n.tail
    foot = lambda d: [(-1.80, .494 + d), (-1.36, .472 + d), (-.90, .472 + d), (-.10, .500 + d), (.42, .515 + d), (.92, .520 + d), (1.34, .537 + d), (1.66, .580 + d), (1.82, .605 + d)]
    r(N(-2.020, .506, x=(0, .37, .68, .855, .905), bow=(0, .007, .034, .090, .160)), .905, foot(0), T(1.962, .628, x=(.905, .80, .44, 0)))
    r(N(-2.032, .514, x=(0, .375, .69, .870, .930)), .928, foot(.008), T(1.974, .636, x=(.930, .82, .445, 0)))
    r(N(-2.052, .585), .941, [(-1.80, .580), (0, .575), (1.34, .600), (1.82, .672)], T(1.988, .690))
    r(N(-2.070, .690), .953, [(-1.80, .690), (0, .690), (1.34, .700), (1.82, .748)], T(1.999, .760))
    r(N(-2.086, .810), .963, [(-1.80, .810), (0, .815), (1.82, .845)], T(2.007, .850))
    r(N(-2.097, .950), .969, [(-1.80, .950), (0, .955), (1.82, .965)], T(2.011, .970))
    r(N(-2.100, 1.080), .970, [(-1.80, 1.085), (1.82, 1.090)], T(2.012, 1.090))
    r(N(-2.093, 1.200), .966, [(-1.80, 1.205), (1.82, 1.210)], T(2.009, 1.210))
    r(N(-2.071, 1.300), .959, [(-1.80, 1.308), (1.82, 1.312)], T(2.004, 1.312))
    r(N(-2.046, 1.358, bow=(0, .008, .036, .092, .168), x=(0, .37, .68, .868, .945)), .9505, [(-1.80, 1.370), (1.82, 1.374)], T(2.000, 1.374))
    r(N(-2.024, 1.390, bow=(0, .009, .037, .090, .160), x=(0, .36, .66, .845, .928)), .9410, [(-1.80, 1.397), (1.82, 1.400)], T(1.996, 1.400, x=(.945, .825, .447, 0)))
    r(N(-2.006, 1.410, bow=(0, .010, .038, .088, .150), x=(0, .352, .635, .815, .905)), .9250, [(-1.78, 1.410), (1.82, 1.412)], T(1.989, 1.412, x=(.920, .805, .44, 0)))
    r(N(-1.994, 1.430, bow=(0, .010, .038, .085, .140), x=(0, .348, .615, .790, .884)), .9165, [(-1.76, 1.428), (1.80, 1.430)], T(1.984, 1.430, x=(.905, .775, .425, 0)))
    n.glass(.10, 1.470, .9100, n.screen(-1.978, 1.474, 1.274, 1.10), n.back(1.980, 1.476, 1.318, 1.0))
    n.glass(.50, 1.680, .8880, n.screen(-1.880, 1.686, 1.258, 1.10), n.back(1.962, 1.682, 1.298, .95))
    n.glass(.88, 1.880, .8610, n.screen(-1.786, 1.888, 1.235, 1.08), n.back(1.940, 1.882, 1.270, .92))
    n.glass(1.0, 1.932, .8530, n.screen(-1.768, 1.940, 1.229, 1.08), n.back(1.934, 1.936, 1.262, .92))
    for x, z, y, e in ((.877, 1.950, -1.868, 1.968), (.881, 1.976, -1.874, 1.972)):                      # the gutter, in front a peak over the glass
        front = [(a, y + b, z) for a, b in ((0, 0), (.36, .010), (.63, .044), (.795, .118), (.862, .215))]
        back = [(a, e - b, z) for a, b in ((.858, .150), (.74, .048), (.40, .008), (0, 0))]
        side = np.stack([x + np.array([-.006, -.001, 0, 0, 0, 0, 0, 0, 0, -.001, -.006]), n.top + np.linspace(-.02, .02, 11), np.full(11, z)], -1)
        n.rows.append(np.vstack([front, side, back]))
    n.lid(roof, .881, -1.874, 1.972, .05, wide=(1.27, 1.29), bow=(1.75, 1.45))
    return np.array(n.rows)


def surface():
    n = net()
    return Cage(n, roof, len(n) - 3, [flares([(y, TYRE[0], a) for y, a in zip(AXLES, (FRONT, REAR))], .50, .0110, lip=.026, soft=.050, step=.80, z0=.40)])


PANEL = lambda a, b, c, d: ([('s', a, c), ('s', b, c), ('s', b, d), ('s', a, d)], .055, ())
D = dict(
    round=[(.632, 1.045, .0880)], beam=dict(ring=.028, proud=.012, tile='trim', ahead=(.10, -1, .02)),
    grille=([('f', 0, .690), ('f', .425, .690), ('f', .418, .725), ('f', .345, .985), ('f', 0, .985)], [0, .015, .02, .045, 0], ()), grille_bars=((), .004), grille_rim='trim',
    bonnet=([('f', 0, 1.030), ('f', .250, 1.030), ('f', .250, 1.152), ('f', 0, 1.152)], [0, .020, .020, 0], ()),
    seams=[([('s', 1.395, .552), ('s', 1.395, 1.400), ('s', 1.390, 1.944)], 0, ())] + [([('t', 0, y), ('t', .845, y)], 0, ()) for y in (-.98, -.43, .455, 1.375)],
    front_door=([('s', -1.690, .535), ('s', -1.945, .545), ('s', -1.945, 1.395), ('s', -1.812, 1.452), ('s', -1.640, 1.800), ('s', -1.560, 1.930), ('s', -1.500, 1.943), ('s', -1.010, 1.943), ('s', -1.010, .850), ('s', -1.060, .818), ('s', -1.530, .818), ('s', -1.590, .775)],
                [.02, .03, .05, .03, 0, .03, 0, .03, .03, .03, .05, .03], ()),
    doors=[([('s', -.430, .530), ('s', .465, .548), ('s', .465, 1.940), ('s', -.430, 1.940)], [.03, .03, .035, .035], ())],
    frames=[([('s', -1.688, 1.478), ('s', -1.118, 1.482), ('s', -1.118, 1.892), ('s', -1.500, 1.892), ('s', -1.560, 1.800)], [.025, .040, .040, .030, 0], ()),
            ([('s', -.372, 1.484), ('s', .352, 1.484), ('s', .352, 1.894), ('s', -.372, 1.894)], .055, ()), ([('s', .510, 1.484), ('s', 1.332, 1.484), ('s', 1.332, 1.894), ('s', .510, 1.894)], .055, ())],
    frame_tiles=('rubber',) * 3, frame_half=.0085,
    panes=[([('s', -1.664, 1.492), ('s', -1.132, 1.496), ('s', -1.132, 1.878), ('s', -1.494, 1.878), ('s', -1.546, 1.796)], [.014, .028, .028, .020, 0], ()),
           ([('s', -.358, 1.498), ('s', .338, 1.498), ('s', .338, 1.880), ('s', -.358, 1.880)], .043, ()), ([('s', .524, 1.498), ('s', 1.318, 1.498), ('s', 1.318, 1.880), ('s', .524, 1.880)], .043, ())],
    glass_tile='oldglass', bars=[],
    vents=[BOX('s', -.780, -.690, z, z + .013) for z in (1.205, 1.240, 1.275, 1.310, 1.345)],
    screen=([('f', 0, 1.466), ('f', .50, 1.467), ('f', .815, 1.474), ('f', .800, 1.600), ('f', .752, 1.868), ('f', .45, 1.890), ('f', 0, 1.893)], [0, 0, .080, 0, .080, 0, 0]),
    rear_screen=(BOX('r', .165, .640, 1.500, 1.850), .055), rear_shut=True, clear=(1.65, 1.68),
    lid=([('r', 0, .672), ('r', .770, .676), ('r', .775, 1.395), ('r', .722, 1.905), ('r', 0, 1.908)], [0, .035, 0, .045, 0], ()),
    winkers=[(RING('f', .640, .812, .046), 0, 'amber', 'trim')],
    tails=[(BOX('r', .842, .912, .905, 1.135), .014, (), 'redribs', [[('r', .83, 1.050), ('r', .93, 1.050)], [('r', .83, .962), ('r', .93, .962)]], [(('r', .88, 1.10), 'amber'), (('r', .88, .93), 'clearrib')], 'trim')],
    repeaters=[(-.985, 1.905, .0220)], grip='lever', handles=[(-1.120, 1.310), (.330, 1.330)], locks=[],
    blade_front=dict(z=.632, high=.054, deep=.050, rubber=0, tile='trim', path=[(0, -2.190), (.42, -2.184), (.72, -2.150), (.90, -2.075), (.980, -1.965)], stays=(.36,)),
    blade_rear=dict(z=.590, high=.052, deep=.050, rubber=0, tile='trim', path=[(0, 2.150), (.50, 2.148), (.80, 2.128), (.935, 2.070), (.985, 1.985)], stays=(.36,)),
    edges=[([('s', -1.46, 1.958), ('s', 1.70, 1.958)], 0, .0080, .0070, 'faded')],
    plate=('10-QT-452', (-2.222, .632, 0.), (None, .840, 0., .400)), pipe=(.50, .535, .021, 2.05), flaps=[(-.700, .20, (.20, .47)), (1.650, .20, (.22, .57))],
    wipers=dict(x=(.13, .66), v=.075, long=.44), mirror=(1.110, -1.800, 1.600), mirror_foot=(-1.800, 1.390), mirror_box=(.078, .030, .112), shelf=(1.40, .60, 1.70, .60),
    beams=[(-1.15, .374, .040, -.22, .130), (1.15, .374, .040, -.10, .135)], leaves=[(-1.15, .335, .56, .42), (1.15, .335, .60, .44)])


class ForwardVan(Period):
    D = D

    def draw_bonnet(self):
        """There is none: a flat cover on the nose, and the seams."""
        p, r, runs = self.D['bonnet']
        self.bonnet = self.cut('fine', self.draw_line(p, r, False), False)
        for p, r, runs in self.D['seams']: self.cut('gap', self.draw_line(p, r, False, runs), False)

    def draw_doors(self):
        """And the blind panels, pressed in, and the well of the filler cap."""
        super().draw_doors()
        for (p, r, runs), at in ((PANEL(-.955, -.490, 1.500, 1.892), (-.72, 1.70)), (PANEL(1.462, 1.795, 1.500, 1.885), (1.62, 1.70))):
            self.piece(p, r, 'edge'); self.region(self.spot_at(('s', *at)), tile=self.paint, uv=self.skin_uv(), sink=.0065)
        self.piece([('s', -.690, .815), ('s', -.600, .815), ('s', -.600, .930), ('s', -.622, .964), ('s', -.645, .972), ('s', -.668, .964), ('s', -.690, .930)], .012, 'edge', tile='gap', sink=.035)

    def mouths(self):
        """The low mouth with its mesh."""
        self.pit(self.grille, .030, 'mesh', uv=lambda P, N, q: np.stack([P[:, 0] / 1.24 + .5, np.clip((P[:, 2] - .62) / .66, 0, 1)], -1))
        self.rim_bar(self.grille, 'trim', [(.0120, -.006), (.0110, .0040), (.0060, .0075), (-.0040, .0060), (-.0070, -.012)], step=.03, closed=False)

    def trims(self):
        """And the bars of the sliding windows, the hinges, the line where the hind doors meet."""
        super().trims(); b = self.bag; n0 = len(b.items)
        for y in (-1.430, .020, .960): self.bright(self.line([('s', y, 1.486), ('s', y, 1.892)]), .0085, .0075, 'rubber')
        for y, z, w in ((-1.940, 1.285, .044), (-1.940, .745, .044), (-.430, 1.790, .034), (-.430, .800, .040)):
            q = self.flank([(y, z)]); P, N = self.low.at(*q.T)[0], self.low.normal(*q.T)[0]; M = basis_from(N, (0, 1, 0))
            b.box('trim', P + N * .010, (w * 2, .046, .024), .006, M=M); b.tube('trim', [P + N * .022 + [0, 0, d] for d in (-.030, 0, .030)], .0095, 10)
        for z in (.860, 1.300, 1.780):
            q = self.low.seen([(.772 if z < 1.4 else .738, z)], 'r'); P, N = self.low.at(*q.T)[0], self.low.normal(*q.T)[0]
            b.box(self.paint, P + N * .008, (.110, .040, .018), .005, M=basis_from(N, (1, 0, 0)))
        b.mirror(n0)
        z = np.linspace(.690, 1.900, 160); q = self.low.seen(np.stack([np.full(160, 1e-4), z], -1), 'r'); P, N = self.low.at(*q.T), self.low.normal(*q.T); P[:, 0] = 0; N[:, 0] = 0
        b.sweep('gap', P, [(-.0045, -.0040), (.0045, -.0040), (.0045, .0010), (-.0045, .0010)], N, caps=False)
        b.sweep(self.paint, P + [.020, 0, 0], [(-.0130, -.002), (.0130, -.002), (.0115, .0042), (-.0115, .0042)], N)
        q = self.low.seen([(.085, 1.170)], 'r'); P = self.low.at(*q.T)[0]; b.box('trim', P * [-1, 1, 1] + [0, .012, 0], (.045, .024, .060), .006); b.box('chrome', P * [-1, 1, 1] + [-.045, .034, 0], (.120, .012, .020), .005)


def numbers():
    return dict(size=(4.36, 1.94, 2.086), axles=AXLES, tyre=TYRE, arch=.500, arch_low=(FRONT, REAR), step=.055, track=.8285, rims='steel', paint='faded', surface=surface, roofline=roof, cabin_rows=(-10, -6), lining=(.527, .800),
                floor=.44, sump=(.58, .22, .30), glass=dict(z=(1.498, 1.880), cabin=dict(rows=(-1.02, -.02, .88), dash=-1.70, back=1.60, wheel=(.42, -1.44))), house=dict(belt=.880, base=1.90))


MODELS = {'ForwardVan': (ForwardVan, numbers)}
