"""Hatchbacks on the drawing of the crossover: the tail with its gate, wing over the rear screen and wiper, and HotHatch.

HotHatch: the short fast five-door. Class of car, published figures: 4.29 m long, 1.79 wide without mirrors, 1.46 high, wheelbase 2.63, tyres 205 to 235.
Its marks: a slim black band between flat lamps, a wide low mouth with black blades at the corners, skirts, a long wing on the roof, one big pipe on each side."""
import numpy as np
import cross
from skin import smooth
from cage import Cage, flares, fold, swage
from saloon import pockets
from fast import Fast
from stretch import Stretch


class Hatch(Fast):
    """D takes instead of the boot lid: gate, wing_roof=(start, tip, half width), cheek (line beside the screen), wiper=(height at the screen)."""

    def draw_tail(self):
        P, L, D = self.piece, self.draw_line, self.D
        p, r, runs = D['gate']
        self.gate = self.cut('gap', L(p, r, False, runs), False)
        self.plate_bay = P(*D['bay'], 'edge', tile=self.paint, uv=self.skin_uv(), sink=.012, closed=False)
        p, z = D['hip']
        self.cut('gap', L([*p, self.at_arch(z, True)], 0, False, [(0, len(p))]))
        if 'valance' in D: P(*D['valance'], 'edge', tile='clad', sink=.013, closed=False)
        self.reflex = P(*D['reflex'], 'fine', tile='redribs', sink=.002)
        if 'lid' in D['tail_rooms']: self.region(self.spot_at(D['tail_spot']), tile='gap', drop=True)
        self.k['only'] = {1: [('fine', L(D['flap'], .025), True)]}

    def furniture(self):
        super().furniture()
        if 'wing_roof' in self.D: self.spoiler(*self.D['wing_roof'])
        if 'cheek' in self.D: self.cheeks(self.D['cheek'])
        if 'wiper' in self.D: self.rear_wiper(self.D['wiper'])


# --- HotHatch -------------------------------------------------------------------------------------------------------------
AXLES = (-1.2450, 1.3152)
TYRE = (.3091, .2047, .2213)
ARCH = .342
S = Stretch(.967, [(-2.242, -2.108), (-1.375, -1.240), (-.985, -.880), (-.235, -.180), (.25, .275), (.808, .862), (1.30, 1.322), (1.67, 1.640), (1.86, 1.790), (2.247, 2.104)],
            [(.20, .135), (.30, .235), (.46, .385), (.56, .475), (.70, .575), (.80, .655), (.93, .790), (.966, .838), (1.0, .880), (1.062, .950), (1.082, .975), (1.126, 1.012), (1.33, 1.190), (1.45, 1.300), (1.56, 1.404), (1.612, 1.455)])
roof = S.roof(cross.roof)


def net():
    P = S.net(cross.net())
    e = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    # A nose that leans back above the bumper and is rounder in plan; the foot of the tail drawn in under the bumper.
    y, z = P[..., 1].copy(), P[..., 2]
    P[..., 1] += .030 * e((-1.62 - y) / .40) * e((z - .50) / .28) + .020 * e((-1.62 - y) / .40) * e((.30 - z) / .16)
    return P


HANDLES = [(.077, .806), (.958, .846)]


def surface():
    n = net()
    return Cage(n, roof, len(n) - 3, [
        flares([(y, TYRE[0]) for y in AXLES], ARCH, .030, lip=.018, soft=.17, step=.20), pockets(HANDLES, .080, .036, .020, .50),
        # A knife edge from lamp to lamp, a scoop low in the doors, two folds over the bonnet, one across the tailgate.
        fold([(-1.66, .782), (-.91, .836), (.05, .872), (1.0, .904), (1.74, .946), (2.0, .962)], .014, .034, .140, (-1.58, -1.12, 1.80, 1.94), r=.004, more=(-.17, -.20, -.23, -.26)),
        swage([(-.8, .345), (0, .372), (.9, .420)], .020, .135, (-.68, -.44, .66, .86), edge=.010, more=(-.035, -.065, -.095, .165, .195, .225, .26, .30, .34)),
        fold([(-2.1, .400), (-1.5, .490), (-.95, .610)], .013, .050, .180, (-2.02, -1.86, -1.08, -.92), 'top', r=.007),
        fold([(0, .772), (.40, .772), (.80, .772)], .011, .045, .110, (-.2, -.1, .58, .72), 'tail', r=.006, more=(.07, .10, -.13)),
        fold([(.40, .600), (.60, .575), (.86, .600)], .012, .050, .100, (.46, .58, .78, .86), 'nose', r=.005, more=(-.13,)),
    ])


D = S.drawing({k: v for k, v in cross.D.items() if k not in ('clad', 'skid', 'skid_rear', 'sonar', 'tow', 'fog_strip', 'rails', 'eyes', 'day', 'tail_rooms', 'fog_eye')},
    lamp=([('f', .492, .736), ('f', .506, .694), ('f', .62, .680), ('f', .715, .684), ('s', -1.780, .698), ('s', -1.665, .732), ('s', -1.530, .796), ('s', -1.66, .8020), ('s', -1.78, .7925), ('f', .70, .7800), ('f', .60, .7660), ('f', .515, .7520)],
          [.008, .010, 0, 0, 0, 0, .006, 0, 0, 0, 0, .006], [(1, 6), (6, 11)]),
    eyes=dict(bowls=[], balls=[(.588, .7220, .026), (.682, .7310, .026)]),
    day=[('f', .522, .7060), ('f', .62, .6935), ('f', .715, .6975), ('s', -1.780, .7115), ('s', -1.672, .7435), ('s', -1.580, .7840)],
    tail=([('r', .325, .846), ('r', .47, .822), ('r', .628, .806), ('r', .70, .804), ('s', 1.870, .812), ('s', 1.765, .842), ('s', 1.625, .924), ('s', 1.76, .9400), ('s', 1.870, .9450), ('r', .70, .9460), ('r', .634, .9430), ('r', .47, .9280), ('r', .342, .892)],
          [.010, 0, 0, 0, 0, 0, .007, 0, 0, 0, 0, 0, .012], [(0, 6), (6, 12)]),
    tail_spot=('r', .47, .874),
    tail_rooms=dict(side=([[('r', .668, .826), ('r', .712, .826), ('s', 1.860, .833), ('s', 1.780, .857), ('s', 1.700, .897)], [('r', .668, .924), ('r', .712, .925), ('s', 1.850, .924), ('s', 1.770, .918)]],
                          [([('r', .667, .852), ('r', .71, .852), ('s', 1.855, .859), ('s', 1.795, .880), ('s', 1.855, .899), ('r', .71, .902), ('r', .667, .901)], 'amberbowl', 'amberdark')]),
                    lid=([[('r', .372, .864), ('r', .48, .844), ('r', .606, .829)], [('r', .385, .890), ('r', .48, .908), ('r', .606, .920)]],
                         [([('r', .606, .854), ('r', .53, .861), ('r', .455, .872), ('r', .50, .886), ('r', .606, .899)], 'clearroom', 'clearsmoke')])),
    grille=([('f', 0, .690), ('f', .28, .691), ('f', .440, .700), ('f', .462, .728), ('f', .440, .748), ('f', 0, .757)], [0, 0, .012, .014, .012, 0], ()),
    grille_bars=((.708, .728), .0055), slat_tile='piano', frame_tile='piano',
    mouth=([('f', 0, .212), ('f', .46, .214), ('f', .585, .252), ('f', .645, .420), ('f', .600, .452), ('f', 0, .470)], [0, .03, .022, .022, .022, 0], ()),
    mouth_bars=((.250, .290, .330, .370, .410, .446), .0050),
    fog=([('f', .705, .250), ('f', .770, .268), ('f', .792, .520), ('f', .752, .536)], [.014, .018, .014, .014], ()), fog_deep=.050, fog_floor='gap',
    lip=([('f', 0, .186), ('f', .46, .189), ('f', .68, .204), ('s', -1.78, .216)], .222),
    splitter=[('f', 0, .150), ('f', .42, .152), ('f', .66, .164), ('s', -1.78, .180), ('s', -1.64, .194)],
    sill_line=[('s', -.80, .222), ('s', 0, .220), ('s', .88, .228)], skirt=[('s', -.880, .176), ('s', -.50, .176), ('s', .20, .180), ('s', .945, .190)],
    valance=([('r', 0, .262), ('r', .56, .266), ('r', .700, .292), ('r', .655, .392), ('r', .50, .418), ('r', 0, .422)], [0, 0, .03, .03, .03, 0]),
    fins=((0, .320, .110, .09), (.150, .320, .110, .09), (.300, .320, .110, .09)), pipes=((.520, .318, .050),),
    reflex=([('r', .590, .470), ('r', .715, .476), ('r', .718, .498), ('r', .600, .493)], .006),
    wing_roof=(1.560, 1.880, .565), cheek=[('r', .611, 1.075), ('r', .603, 1.140), ('r', .584, 1.196), ('r', .566, 1.246), ('r', .549, 1.284)], wiper=1.112,
    # The window ends inside the rear door; behind it stands a broad pillar in body colour.
    frame=([('s', -.628, .975), ('s', -.539, 1.038), ('s', -.351, 1.162), ('s', -.1205, 1.3046), ('s', .0445, 1.3579), ('s', .326, 1.3722), ('s', .72, 1.3675), ('s', .93, 1.3560), ('s', 1.045, 1.330), ('s', 1.098, 1.280), ('s', 1.136, 1.185), ('s', 1.163, 1.075), ('s', 1.150, 1.0335), ('s', 1.03, 1.0225), ('s', .6655, 1.012), ('s', .1288, .9989)],
           [.012, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .012, .014, 0, 0, 0], [(0, 11), (12, 15)]),
    panes=[([('s', -.4401, 1.0004), ('s', -.3373, 1.1481), ('s', -.1114, 1.2871), ('s', .0537, 1.3372), ('s', .2381, 1.3513), ('s', .2411, 1.0149)], [.012, 0, 0, 0, .008, .008], [(0, 4)]),
           ([('s', .3724, 1.0178), ('s', .3703, 1.3523), ('s', .72, 1.3475), ('s', .925, 1.3362), ('s', .880, 1.0335)], [.008, .008, 0, .008, .010], [(1, 3)]),
           ([('s', .952, 1.3330), ('s', 1.028, 1.312), ('s', 1.076, 1.266), ('s', 1.111, 1.178), ('s', 1.136, 1.076), ('s', 1.124, 1.0505), ('s', 1.02, 1.0425), ('s', .906, 1.0350)], [.008, 0, 0, 0, .010, .010, 0, .008], [(0, 4)])],
    belts=([('s', -.604, .9690), ('s', -.146, .9840), ('s', .270, .9950)], [('s', .2855, .9955), ('s', .6655, 1.0050), ('s', 1.03, 1.0155), ('s', 1.172, 1.0285)]), belt_ends=((.05, 0), (0, 0)),
    posts=((.263, 1.162), (.326, 1.162)),
    belt_tile='piano', plate=('10-QF-200', .560, .668), bar=(.752, .310), bar_tile='piano', handles=HANDLES, mirror_tile='piano', fin=(1.20, .042), pipe_tile='chrome',
    wipers=dict(x=(.12, .58), v=.060, long=.54), mirror=(.925, -.570, 1.040))


class HotHatch(Hatch):
    D = D


def hot():
    return dict(size=(4.20, 1.79, 1.455), axles=AXLES, tyre=TYRE, arch=ARCH, step=.055, track=.8852, track_rear=.8837, rear_width=.2047, rims='cross5', surface=surface, roofline=roof, cabin_rows=(-8, -4),
                floor=.19, glass=dict(z=(.990, 1.35), cabin=dict(rows=(-.06, .84), dash=-.66, back=1.42, wheel=(.35, -.38))), house=dict(belt=.80, base=1.62))


MODELS = {'HotHatch': (HotHatch, hot)}
