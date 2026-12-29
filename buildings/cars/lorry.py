"""FarmLorry: the four ton lorry of every farm, its cab drawn as a cage with the parts of period.py, its frame and wooden platform built of beams and boards.

Class of lorry, published figures: 6.395 m long, 2.38 wide, 2.22 high over the cab, wheelbase 3.70, track 1.63 in front, tyres 8.25-20, two on each side behind.
Its marks: broad rounded wings with a flat stamped face between them, upright slots as a grille, round lamps with the turn lamps above them, a bonnet that
lies between the wings and rises to a bent windscreen, a narrow round cab, mirrors on two rods, boards with iron posts, twin wheels.
"""
import numpy as np
from cage import Cage, Opening, flares
from saloon import Net
from period import Period
from shapes import basis_from
from skin import rounded, smooth
from wheels import wheel

AXLES = (-1.8500, 1.8500)
TYRE = (.4780, .2300, .2700)
FRONT = Opening([(-.565, .600), (-.450, 1.075), (.350, 1.075), (.520, .540)], .165)
TAPER = np.linspace(.050, 0, 11)
BOX = lambda v, a, b, c, d: [(v, a, c), (v, b, c), (v, b, d), (v, a, d)]
RING = lambda v, x, z, r, n=20: [(v, float(x + r * np.cos(t)), float(z + r * np.sin(t))) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
BED = (.135, 3.600)


def roof(x, y):
    x, y = np.abs(np.asarray(x, float)), np.asarray(y, float)
    a = np.clip(x / .71, 0, 1.05) ** 2.7
    b = np.maximum(np.clip((-.62 - y) / .62, 0, 1.05) ** 2.0, np.clip((y + .40) / .47, 0, 1.05) ** 2.4)
    return 2.112 + .108 * (1 - a - b + a * b)


def net():
    n = Net(low=[-2.42, -2.20, -1.92, -1.66, -1.47, -1.345, -1.235, -1.00, -.66, -.32, -.09],
            high=[-1.255, -1.215, -1.15, -1.06, -.95, -.83, -.70, -.55, -.38, -.20, -.075],
            top=[-1.020, -.985, -.93, -.86, -.77, -.67, -.56, -.45, -.33, -.215, -.125],
            ends=[(-2.42, 0), (-.32, 0), (-.09, .008)],
            nx=(0, .36, .68, .880, .975), nbow=(0, .001, .004, .022, .085), tx=(.805, .69, .38, 0), tbow=(.080, .014, .002, 0),
            fx=(0, .27, .47, .600, .680), bx=(.665, .54, .30, 0))
    r, N, T = n.row, n.nose, n.tail
    at = lambda *p: smooth(p)
    wing = lambda w, c: at((-2.42, w - .006), (-2.20, w), (-1.60, w), (-1.47, w - .012), (-1.345, (w + c) / 2 + .015), (-1.235, c - .038), (-1.00, c - .022), (-.66, c - .004), (-.32, c), (-.09, c))
    zz = lambda a, b, c: [(-2.42, a), (-1.66, a), (-1.47, a * .85 + b * .15), (-1.345, (a + b) / 2), (-1.235, b), (-1.0, b), (-.09, c)]
    r(N(-2.585, .735), wing(.978, .838), [(-2.42, .700), (-2.20, .640), (-1.92, .590), (-1.66, .560), (-1.47, .555), (-1.345, .620), (-1.235, .790), (-1.0, .800), (-.09, .800)], T(.040, .800))
    r(N(-2.598, .743), wing(.992, .852), [(-2.42, .710), (-2.20, .650), (-1.92, .600), (-1.66, .570), (-1.47, .566), (-1.345, .632), (-1.235, .800), (-1.0, .810), (-.09, .810)], T(.049, .810))
    r(N(-2.610, .810), wing(1.000, .862), zz(.780, .860, .860), T(.055, .860))
    r(N(-2.619, .930), wing(1.004, .868), zz(.920, .960, .960), T(.058, .960))
    r(N(-2.624, 1.060), wing(1.005, .871), zz(1.060, 1.080, 1.080), T(.059, 1.080))
    r(N(-2.625, 1.180), wing(1.000, .870), zz(1.175, 1.200, 1.200), T(.059, 1.200))
    r(N(-2.622, 1.275, (0, 0, 0, 0, -.004)), wing(.982, .867), zz(1.262, 1.300, 1.300), T(.058, 1.300))
    r(N(-2.612, 1.338, (0, 0, 0, -.003, -.012), x=(0, .355, .665, .850, .935)), wing(.945, .861), zz(1.320, 1.385, 1.385), T(.057, 1.385, x=(.800, .686, .38, 0)))
    r(N(-2.590, 1.374, (0, 0, -.001, -.006, -.016), x=(0, .345, .635, .790, .865)), wing(.880, .855), zz(1.355, 1.440, 1.440), T(.056, 1.440, x=(.797, .684, .38, 0)))
    r(N(-2.555, 1.392, (0, 0, -.001, -.006, -.014), x=(0, .325, .585, .715, .780)), wing(.800, .848), zz(1.374, 1.480, 1.480), T(.056, 1.480, x=(.793, .680, .38, 0)))
    r(N(-2.522, 1.403, (0, 0, -.002, -.006, -.010), x=(0, .305, .535, .640, .692)), at((-2.42, .708), (-1.66, .745), (-1.345, .775), (-1.0, .815), (-.09, .840)), [(-2.42, 1.386), (-1.66, 1.392), (-1.345, 1.440), (-1.1, 1.512), (-.09, 1.512)], T(.055, 1.512, x=(.788, .677, .38, 0)))
    r(N(-2.512, 1.440, (.008, .006, -.004, -.016, -.024), x=(0, .295, .510, .600, .640), bow=(0, .004, .016, .034, .070)), at((-2.42, .658), (-1.66, .725), (-1.345, .765), (-1.0, .808), (-.09, .835)), [(-2.40, 1.416), (-1.66, 1.432), (-1.345, 1.470), (-1.1, 1.532), (-.09, 1.532)], T(.055, 1.532, x=(.784, .674, .38, 0)),
      ys=[-2.390, -2.18, -1.91, -1.655, -1.465, -1.342, -1.232, -1.00, -.66, -.32, -.09])
    r(N(-2.450, 1.492, (0, -.003, -.014, -.030, -.044), x=(0, .285, .490, .580, .622), bow=(0, .006, .024, .050, .090)), at((-2.32, .640), (-1.66, .715), (-1.30, .760), (-1.0, .802), (-.09, .830)), [(-2.30, 1.450), (-1.66, 1.470), (-1.30, 1.502), (-1.0, 1.548), (-.09, 1.548)], T(.054, 1.548, x=(.780, .672, .38, 0)),
      ys=[-2.320, -2.12, -1.86, -1.62, -1.43, -1.30, -1.19, -.97, -.65, -.31, -.088])
    r(N(-2.100, 1.518, (0, -.003, -.012, -.026, -.036), x=(0, .285, .490, .590, .635), bow=(0, .006, .022, .044, .078)), at((-1.98, .650), (-1.5, .715), (-1.1, .785), (-.09, .825)), [(-1.98, 1.484), (-1.5, 1.508), (-1.1, 1.556), (-.09, 1.562)], T(.054, 1.562, x=(.777, .670, .378, 0)),
      ys=[-1.980, -1.86, -1.68, -1.49, -1.34, -1.22, -1.10, -.88, -.59, -.29, -.084])
    r(N(-1.720, 1.544, (0, -.002, -.008, -.018, -.026), x=(0, .285, .495, .615, .675), bow=(0, .008, .026, .056, .098)), at((-1.58, .690), (-1.2, .740), (-.9, .785), (-.09, .820)), [(-1.58, 1.518), (-1.2, 1.556), (-.09, 1.576)], T(.053, 1.576, x=(.774, .668, .376, 0)),
      ys=[-1.580, -1.51, -1.40, -1.27, -1.14, -1.02, -.90, -.72, -.49, -.25, -.080])
    n.glass(.10, 1.606, .8150, n.screen(-1.456, 1.612, 1.0616, 1.18), n.back(.051, 1.606, 1.172, .85), TAPER)
    n.glass(.50, 1.830, .7720, n.screen(-1.350, 1.838, 1.0140, 1.16), n.back(.040, 1.830, 1.118, .85), TAPER)
    n.glass(.88, 2.040, .7120, n.screen(-1.236, 2.050, .9425, 1.14), n.back(.012, 2.040, 1.040, .90), TAPER)
    n.glass(1.0, 2.096, .6880, n.screen(-1.210, 2.104, .9120, 1.12), n.back(-.008, 2.098, 1.008, .90), TAPER)
    n.lid(roof, .688, -1.216, -.002, -.55, draw=TAPER, wide=(.918, 1.012), bow=(1.10, .92))
    return np.array(n.rows)


def surface():
    n = net()
    c = Cage(n, roof, len(n) - 3, [flares([(AXLES[0], TYRE[0], FRONT)], .50, .0160, lip=.036, soft=.060, step=.80, z0=.50)])
    c.middle = -.90
    return c


SLOTS = [.041 + .082 * i for i in range(5)]
D = dict(
    round=[(.735, 1.040, .0950)], beam=dict(ring=.014, proud=.022, tile='chrome'),
    bonnet=([('f', 0, 1.408), ('f', .30, 1.407), ('f', .535, 1.398), ('t', .612, -2.440), ('t', .650, -2.300), ('t', .690, -1.95), ('t', .722, -1.65), ('t', .735, -1.530), ('t', .700, -1.502), ('t', .55, -1.522), ('t', .30, -1.552), ('t', 0, -1.562)],
            [0, 0, 0, 0, 0, 0, 0, .035, .02, 0, 0, 0], [(1, 6)]), bonnet_at=(-2.40, -1.64),
    seams=[([('f', .935, .772), ('f', .938, 1.000), ('f', .934, 1.240), ('f', .905, 1.318), ('f', .840, 1.350), ('f', .700, 1.374), ('f', .600, 1.390)], 0, [(0, 6)]),
           ([('s', -1.352, .640), ('s', -1.350, 1.000), ('s', -1.348, 1.200), ('s', -1.346, 1.320), ('t', .860, -1.344), ('t', .800, -1.342)], 0, ())],
    front_door=([('s', -1.292, .860), ('s', -1.292, 1.540), ('s', -1.226, 1.650), ('s', -1.030, 2.020), ('s', -.985, 2.062), ('s', -.900, 2.072), ('s', -.480, 2.072), ('s', -.425, 1.560), ('s', -.420, .860)], [.045, .030, 0, .050, 0, 0, .045, 0, .080], ()),
    frames=[([('s', -1.192, 1.616), ('s', -.500, 1.620), ('s', -.528, 2.030), ('s', -.952, 2.030), ('s', -.994, 1.994)], [.026, .060, .050, .025, .020], ())],
    frame_tiles=('rubber',), frame_half=.0075,
    panes=[([('s', -1.170, 1.629), ('s', -.513, 1.633), ('s', -.540, 2.017), ('s', -.946, 2.017), ('s', -.983, 1.986)], [.016, .048, .038, .018, .014], ())],
    glass_tile='oldglass', bars=[[('s', -.900, 1.622), ('s', -.915, 2.026)]],
    screen=([('f', 0, 1.628), ('f', .42, 1.626), ('f', .662, 1.622), ('f', .650, 1.730), ('f', .592, 2.022), ('f', .36, 2.052), ('f', 0, 2.060)], [0, 0, .085, 0, .080, 0, 0]),
    rear_screen=([('r', 0, 1.660), ('r', .420, 1.660), ('r', .410, 1.960), ('r', 0, 1.962)], [0, .075, .075, 0]), clear=(1.82, 1.82),
    winkers=[(RING('f', .752, 1.252, .046), 0, 'amber', 'steel')], tails=[], repeaters=[(-2.270, 1.170, .0230)],
    grip='lever', handles=[(-.520, 1.440)], locks=[],
    blade_front=dict(z=.690, high=.088, deep=.055, rubber=0, tile='steel', path=[(0, -2.735), (.40, -2.735), (.70, -2.728), (.88, -2.700), (.955, -2.655)], stays=(.43,)),
    plate=('10-WG-553', (-2.768, .690, 0.), (3.606, .784, 0.)),
    wipers=dict(x=(.13, .60), v=.080, long=.40), mirror=(1.090, -1.330, 1.880), mirror_foot=(-1.260, 1.500), mirror_box=(.082, .030, .135), shelf=(1.50, -.40, -.05, .55))


class FarmLorry(Period):
    D = D

    def draw_tail(self): self.gate = None

    def draw_face(self):
        """Ten upright slots, stamped into the face."""
        super().draw_face()
        for x in SLOTS: self.piece(BOX('f', x - .0225, x + .0225, .905, 1.285), .016, 'edge', tile='gap', sink=.045)

    def wheels(self):
        """Behind stand two on each side."""
        k = self.k; R, w, rim = k['tyre']; b = self.bag; n0 = len(b.items)
        wheel(b, self.ya, k['track'], R, w, rim, 'truck', .5, 0)
        wheel(b, self.yb, 1.085, R, w, rim, 'truck', .25, 1); wheel(b, self.yb, .835, R, w, rim, 'steel_black', .25, 1)
        n1 = len(b.items); b.mirror(n0)
        for i in range(n1, len(b.items)):
            P, N, t, F, p, tile = b.items[i]
            if tile == 'tyre': b.items[i] = (P, N, np.stack([1 - t[:, 0], t[:, 1]], -1), F, p, tile)

    def rod(self, a, b, r=.0085, tile='steel'): self.bag.tube(tile, [np.asarray(a, float), (np.asarray(a, float) + b) / 2, np.asarray(b, float)], r, 10)

    def trims(self):
        super().trims(); b = self.bag; n0 = len(b.items)
        # The stamped frames of the face: one round the slots, one round each pair of lamps.
        ridge = [(-.0110, -.003), (.0110, -.003), (.0070, .0050), (-.0070, .0050)]
        q = self.draw_line([('f', 0, .858), ('f', .478, .858), ('f', .478, 1.333), ('f', 0, 1.333)], [0, .060, .060, 0], False); self.rim_bar(q, self.paint, ridge, step=.03, closed=False)
        q = self.draw_line(BOX('f', .600, .868, .850, 1.326), .060); self.rim_bar(q, self.paint, ridge, step=.03, closed=True, both=False)
        # Hinges of the doors, tow hooks, the rods of the mirrors, the steps.
        for z in (1.010, 1.480):
            s = self.flank([(-1.288, z)]); P, N = self.low.at(*s.T)[0], self.low.normal(*s.T)[0]
            b.box(self.paint, P + N * .008, (.060, .052, .020), .005, M=basis_from(N, (0, 1, 0))); self.rod(P + N * .020 - [0, 0, .034], P + N * .020 + [0, 0, .034], .0080)
        for x in (.415,):
            b.box('steel', (x, -2.660, .795), (.085, .150, .022), .005); b.tube('steel', [(x, -2.690, .800), (x, -2.705, .850), (x, -2.670, .886), (x, -2.625, .866), (x, -2.622, .836)], .0125, 10)
        foot = self.low.at(*self.flank([(-1.250, 1.450)]).T)[0]
        self.rod(foot, (1.055, -1.335, 1.800)); self.rod((.745, -1.430, 1.500), (1.055, -1.335, 1.840))
        self.platform(b)
        b.mirror(n0)
        self.middle(b)

    def platform(self, b):
        """Everything on the right side of the frame; the left side is its mirror picture."""
        y0, y1 = BED; axle = self.yb; mid = (y0 + y1) / 2; paint = self.paint
        b.box('steel', (.430, .480, .790), (.080, 6.160, .200), .010)                                       # frame rail
        b.box('steel', (.790, -.780, .640), (.300, .980, .030), .008); b.box('steel', (.905, -.780, .600), (.030, .980, .100), .008)      # step under the door
        for y in (-1.10, -.50): b.box('steel', (.600, y, .680), (.300, .050, .060), .006)
        for y in np.linspace(-1.20, -.36, 8): b.box('trim', (.790, y, .657), (.260, .022, .006), .002)
        self.leaves(-1.85, .560, .62, .43, sag=.10, wide=.065, n=5); b.items[-5:] = []                        # the mirrored half comes with the rest
        self.leaves(axle, .640, .76, .47, sag=.10, wide=.075, n=7); b.items[-7:] = []
        for y in (axle - .74, axle + .74): b.box('steel', (.470, y, .720), (.090, .090, .110), .012)
        b.box('rubber', (.960, axle + .600, .560), (.480, .014, .660), .004); b.box('rubber', (.960, axle - .640, .700), (.480, .014, .420), .004)
        b.box('steel', (1.155, mid, 1.030), (.060, y1 - y0, .100), .008)                                      # edge of the platform
        for y in np.linspace(y0 + .10, y1 - .10, 8): b.box('steel', (.620, y, .985), (1.100, .070, .085), .007)
        old = lambda k, a=0, s=1: lambda P, N, q: np.stack([a + s * q[:, 0], (k % 4 + .02 + .96 * q[:, 1]) / 4], -1)      # one of the four boards of the tile, from a on
        for i in range(7):                                                                                    # boards: side, and half of front and back; the front stands higher
            z = 1.158 + i * .137; h = .1362
            b.box('planks', (.572, y0 + .016, z), (1.140, .032, h), .004, uv=old(i + 2, .10, .33))
            if i > 4: continue
            b.box('planks', (1.166, mid, z), (.032, y1 - y0 - .012, h), .004, uv=old(i))
            b.box('planks', (.572, y1 - .016, z), (1.140, .032, h), .004, uv=old(i + 1, .55, .33))
        for y in np.linspace(y0 + .16, y1 - .16, 5):
            b.box('steel', (1.187, y, 1.440), (.012, .062, .700), .003); b.box('steel', (1.192, y, 1.085), (.030, .110, .060), .008)
            self.rod((1.200, y - .048, 1.112), (1.200, y + .048, 1.112), .0120)
            for z in (1.158, 1.295, 1.432, 1.569, 1.706): b.put((1.193, y, z), basis_from((1, 0, 0))); b.turned('steel', [(.0085, 0), (.0070, .0050), (0, .0065)], 10); b.put()
        for x in (.300, .980):
            for y, s in ((y1, 1), (y0, -1)):
                h = .700 if s > 0 else .970
                b.box('steel', (x, y + s * .005, 1.090 + h / 2), (.062, .012, h), .003)
            b.box('steel', (x, y1 + .010, 1.085), (.110, .030, .060), .008); self.rod((x - .048, y1 + .020, 1.112), (x + .048, y1 + .020, 1.112), .0120)
        for y, s in ((y1 - .010, 1), (y0 + .010, -1)): b.box('steel', (1.178, y, 1.430), (.040, .040, .740), .006)
        b.box('trim', (1.196, y1 - .110, 1.640), (.022, .090, .030), .006)                                     # the catch of the flap
        b.box('steel', (.760, 3.420, .800), (.560, .060, .110), .010)
        for x, tile in ((.700, 'redribs'), (.880, 'amber')): self.bowl(np.array([x, 3.462, .800]), .056, (0, 1, 0), lens=tile)

    def middle(self, b):
        """What there is once: axles, shaft, tank, spare wheel, exhaust, floor of the platform."""
        y0, y1 = BED; axle = self.yb; mid = (y0 + y1) / 2
        b.box('steel', (0, -1.85, .440), (1.360, .075, .090), .016); b.box('steel', (0, -2.05, .520), (1.300, .035, .035), .010)
        b.tube('steel', [(-.80, axle, .478), (0, axle, .478), (.80, axle, .478)], .072, 16)
        t = np.linspace(0, np.pi, 11); b.put((.0, axle, .478), basis_from((0, -1, 0))); b.turned('steel', [(.200 * np.sin(a) + 1e-4, -.180 * np.cos(a)) for a in t], 24); b.put()
        b.tube('steel', [(0, axle - .16, .500), (0, .30, .640), (0, -.90, .740)], .036, 12)
        b.box('under', (0, -1.60, .780), (.560, 1.300, .300), .040)
        b.box('under', (0, -1.362, .860), (1.780, .012, .460), .003)                                          # the wall between engine and cab, seen under the nose
        b.box('steel', (0, 3.500, .784), (.660, .030, .150), .008)
        b.box('wood', (0, mid, 1.083), (2.290, y1 - y0 - .06, .034), .004)
        b.box('steel', (.800, .620, .790), (.420, .820, .340), .060)                                          # fuel tank and its straps
        for y in (.360, .880): b.box('trim', (.800, y, .790), (.434, .034, .354), .062)
        b.put((.800, .960, .955)); b.turned('steel', [(.034, 0), (.034, .022), (.028, .028), (0, .028)], 18); b.put()
        b.box('trim', (-.780, .440, .780), (.380, .420, .300), .012)                                          # battery box
        b.tube('steel', [(-.300, -1.10, .640), (-.310, .200, .600), (-.560, 1.000, .600), (-.560, 1.160, .600)], .030, 12)
        b.tube('steel', [(-.310, -.10, .600), (-.310, .30, .600), (-.310, .62, .600)], .085, 18)


def numbers():
    return dict(size=(6.395, 2.38, 2.220), axles=AXLES, tyre=TYRE, arch=.500, arches=1, wings=(1.000, .275), arch_low=(FRONT, 0), step=.055, track=.9300, rims='truck', paint='faded', surface=surface, roofline=roof, cabin_rows=(-8, -4),
                floor=.815, sump=(.90, .20, .30), glass=dict(z=(1.634, 2.017), cabin=dict(rows=(-.58,), dash=-1.16, back=-.06, wheel=(.36, -.92))), house=dict(belt=.790, base=-.02))


MODELS = {'FarmLorry': (FarmLorry, numbers)}
