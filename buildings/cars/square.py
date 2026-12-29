"""SovietSaloon, SovietSaloonOld, SovietEstate: three later sisters of FirstSaloon on the same shell, drawn with the parts of period.py.

SovietSaloonOld is the dear one of 1976: twin round lamps in one silver panel, a bright grille of small squares, bright strips along the side.
SovietSaloon is the one of the eighties: lamps with corners, a grille in a thick bright frame that stands before the bonnet, black bumpers
with a bright upper edge, black window frames, no quarter-lights in front. SovietEstate has its nose with a
plain black grille, a long house with a third window, an upright tailgate between tall lamps and a rack on the roof.
Class of car, published figures: 4.12 to 4.15 m long, 1.61 and 1.62 wide, 1.44 high, wheelbase 2.42, tyres 175/70 R13.
"""
from functools import partial
import numpy as np
from cage import fold
from period import Period, longer
import first
from first import DOOR, FRAMES, PANES, ARCH, roof

BOX = lambda v, a, b, c, d: [(v, a, c), (v, b, c), (v, b, d), (v, a, d)]
SHELL = dict(lid_at=(1.6, 1.9), front_door=DOOR, rear_door=first.D['rear_door'], posts=first.D['posts'], sail=first.D['sail'], screen=first.D['screen'], rear_screen=first.D['rear_screen'],
             glass_tile='oldglass', handles=first.D['handles'], locks=first.D['locks'], bonnet=first.D['bonnet'], bonnet_at=first.D['bonnet_at'], flaps=[(1.480, .17, (.13, .40))], wipers=dict(x=(.10, .56), v=.075, long=.42),
             lid=([('r', 0, .7600), ('r', .655, .7600), ('r', .668, .810), ('t', .668, 1.990), ('t', .667, 1.80), ('t', .664, 1.62), ('t', .650, 1.490), ('t', .45, 1.470), ('t', 0, 1.462)], [0, .020, 0, 0, 0, 0, .040, 0, 0], [(2, 6)]),
             flap=first.D['flap'], shelf=(1.02, -.60, 1.05, .52))
GUTTER = first.D['mouldings'][2]
VENT = [BOX('s', y, y + .013, .985, 1.090) for y in ()]

OLD = {**SHELL, **dict(
    masks=[([('f', 0, .580), ('f', .735, .580), ('f', .752, .662), ('f', .742, .745), ('f', 0, .752)], [0, .012, .03, .014, 0], (), 'lampsilver', .006, ('f', .37, .66))],
    round=[(.633, .663, .0690), (.464, .663, .0690)], beam=dict(ring=.0065, proud=.006),
    grille=([('f', 0, .592), ('f', .352, .592), ('f', .352, .740), ('f', 0, .741)], [0, .006, .006, 0], ()),
    grille_bars=((.612, .632, .652, .672, .692, .712), .0024), uprights=(np.arange(.031, .345, .031), .594, .738, .0022, .010),
    grille_frame=[(.0050, -.010), (.0050, .001), (.0030, .0045), (-.0030, .0045), (-.0050, .001), (-.0050, -.014)],
    edges=[([('f', .002, .5795), ('f', .735, .5795), ('f', .752, .662), ('f', .742, .7460), ('f', .002, .7530)], [0, .012, .03, .014, 0], .0055, .007, 'chrome'), ([('f', .0045, .590), ('f', .0045, .742)], 0, .0045, .007, 'chrome')],
    slots=[BOX('f', a, b, .498, .519) for a, b in ((.045, .165), (.205, .325))],
    frames=FRAMES, panes=PANES, frame_half=.0060, bars=first.D['bars'], bright_screens=True,
    vents=[BOX('s', 1.150 + i * .0165, 1.158 + i * .0165, .975, 1.030) for i in range(6)],
    winkers=[(BOX('f', .560, .640, .488, .538), .008, 'clearrib'), (BOX('f', .652, .742, .488, .538), .008, 'amber'), (BOX('s', -1.665, -1.585, .724, .758), .006, 'amber')],
    tails=[(BOX('r', .425, .768, .598, .738), .014, (), 'redribs', [[('r', .655, .57), ('r', .655, .77)], [('r', .535, .57), ('r', .535, .77)], [('r', .425, .668), ('r', .535, .668)]], [(('r', .71, .67), 'amber'), (('r', .48, .63), 'clearrib')])],
    lock=.800, blade_front=dict(z=.448, high=.046, rubber=0, path=first.D['blade_front']['path'], horns=(.355,), horn=(.030, .064, .034), horn_tile='trim', ends=.15),
    blade_rear=dict(z=.462, high=.046, rubber=0, path=first.D['blade_rear']['path'], horns=(.355,), horn=(.030, .064, .034), horn_tile='trim', ends=.15),
    mouldings=[([('s', -1.575, .741), ('s', -.80, .748), ('s', 0, .752), ('s', 1.1, .756), ('s', 1.86, .748)], .0065, .006), ([('s', -.93, .590), ('s', 0, .596), ('s', .855, .600)], .0065, .006),
               ([('s', -.93, .278), ('s', 0, .283), ('s', .74, .292)], .0095, .008), GUTTER, ([('r', .002, .7520), ('r', .40, .7520), ('r', .690, .7520)], .0055, .006)],
    plate=('10-WK-046', (-1.915, .352, 0.), (None, .668, 0.)), pipe=(-.40, .262, .019, 1.95), mirror=(.838, -.585, 1.010), mirror_foot=(-.640, .905), mirror_size=(.070, .044))}

ONE = ([('s', -.672, .957), ('s', .137, .957), ('s', .137, 1.318), ('s', -.2, 1.316), ('s', -.374, 1.311), ('s', -.420, 1.292), ('s', -.549, 1.137)], [.010, .008, .010, 0, 0, .020, 0], ())
NEW = {**SHELL, **dict(
    square=[dict(x=.449, z=.667, w=.146, h=.067, r=.012, tile='trim', ring=.010, proud=.004)],
    winkers=[([('f', .612, .600), ('f', .748, .600), ('f', .7565, .667), ('f', .746, .734), ('f', .612, .734)], [.006, .010, .03, .010, .006], 'amber', 'trim'), (BOX('s', -1.650, -1.580, .690, .722), .006, 'amber', 'trim')],
    grille=([('f', 0, .576), ('f', .268, .576), ('f', .268, .752), ('f', 0, .753)], [0, .010, .010, 0], ()), bar_tile='satin',
    grille_bars=((.594, .611, .628, .645, .662, .679, .696, .713, .730), .0040), grille_frame=[(.0100, -.014), (.0125, .000), (.0125, .030), (.0085, .0350), (-.0045, .0350), (-.0070, .030), (-.0070, -.014)],
    slots=[BOX('f', a, b, .498, .519) for a, b in ((.045, .165), (.205, .325))],
    frames=FRAMES, frame_tiles=('trim', 'trim'), frame_half=.0060, panes=[ONE, PANES[2], PANES[3]], bars=[first.D['bars'][1]],
    vents=[BOX('s', 1.070 + i * .0165, 1.079 + i * .0165, .985 + .0 * i, 1.090 - i * .0055) for i in range(9)],
    tails=[(BOX('r', .405, .752, .590, .728), .010, (), 'redribs', [[('r', .39, .652), ('r', .77, .652)], [('r', .572, .57), ('r', .572, .652)]], [(('r', .67, .62), 'amber'), (('r', .48, .62), 'clearrib')], 'trim')],
    lock=.800, pads=[[('t', a, -1.055), ('t', a + .30, -1.050), ('t', a + .30, -1.012), ('t', a, -1.016)] for a in (.075,)],
    blade_front=dict(z=.448, high=.054, deep=.050, rubber=.012, strip='chrome', strip_at=.043, strip_up=1.1, tile='trim', ends=.24, path=[(0, -1.915), (.42, -1.912), (.66, -1.900), (.775, -1.868), (.822, -1.80), (.830, -1.70), (.828, -1.60)]),
    blade_rear=dict(z=.462, high=.054, deep=.050, rubber=.012, strip='chrome', strip_at=.043, strip_up=1.1, tile='trim', ends=.24, path=[(0, 2.128), (.44, 2.125), (.66, 2.112), (.775, 2.078), (.822, 2.00), (.830, 1.90), (.828, 1.80)]),
    mouldings=[([('s', -.93, .278), ('s', 0, .283), ('s', .74, .292)], .0095, .008, 'trim'), (*GUTTER, 'trim')],
    plate=('10-WS-107', (-1.930, .400, 0.), (None, .662, 0.)), pipe=(-.40, .262, .019, 1.95), mirror=(.843, -.655, 1.012), mirror_foot=(-.700, .962), mirror_box=(.088, .040, .056))}


def long_house(n):
    """The estate: the last columns go on to the tail, the tailgate stands nearly upright, the rails of the roof run level."""
    for i, (y, z, last) in enumerate(((2.040, .800, 1.84), (2.032, .834, 1.84), (2.022, .865, 1.84), (2.012, .892, 1.82), (2.000, .918, 1.81), (1.986, .944, 1.80)), 8):
        r = n.rows[i]
        r[16:] = n.tail(y, z, (-.004, -.002, 0, 0), x=(.742 - .010 * (i - 8), .61, .33, 0))
        a, b = r[12, 1], r[15, 1]; r[13:16, 1] = [1.13, 1.50, last]
        if i > 10: r[5:16, 0] = r[9, 0] - np.array([.016, .006, 0, 0, 0, 0, 0, 0, 0, .004, .016]) * (13.5 - i) / 3; r[13:16, 2] = r[12, 2] + np.array([.001, .002, .002])
    del n.rows[14:]
    n.high = np.array([-.815, -.775, -.715, -.62, -.32, .05, .42, .80, 1.12, 1.52, 1.82]); n.top = np.array([-.505, -.475, -.425, -.34, -.13, .12, .38, .65, .95, 1.30, 1.575])
    n.glass(.10, .966, .7180, n.screen(-.945, .966, .975, .95), n.back(1.970, .974, 1., .70))
    n.glass(.50, 1.145, .6720, n.screen(-.778, 1.165, .925, .80), n.back(1.872, 1.165, .955, .60))
    n.glass(.88, 1.312, .6130, n.screen(-.622, 1.338, .855, .65), n.back(1.752, 1.345, .882, .55))
    n.glass(1.0, 1.357, .5890, n.screen(-.572, 1.388, .825, .55), n.back(1.712, 1.396, .850, .50))
    n.lid(long_roof, .572, -.555, 1.690, .45, wide=(.78, .80), bow=(.40, .40))


def long_roof(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 1.4395 - .040 * np.maximum(0, -(y - .15) / .73) ** 2.2 - .036 * np.maximum(0, (y - .95) / .75) ** 2.2 - .045 * x * x - .160 * x ** 4


THIRD = ([('s', 1.100, .950), ('s', 1.762, .954), ('s', 1.660, 1.150), ('s', 1.558, 1.327), ('s', 1.100, 1.331)], [.012, .030, 0, .045, .014], ())
ESTATE = {**NEW, **dict(
    rear_door=([('s', .181, 1.352), ('s', .60, 1.3515), ('s', .96, 1.350), ('s', 1.020, 1.347), ('s', 1.042, 1.334), ('s', 1.050, 1.300), ('s', 1.053, 1.18), ('s', 1.054, 1.00), ('s', 1.054, .855), ('s', 1.046, .745), ('s', .985, .652), ('s', .900, .582), ('s', .838, .500), ('s', .803, .425), ('s', .772, .362)], ('s', .181, .347)),
    frames=[FRAMES[0], (BOX('s', .212, 1.018, .945, 1.331), [.012, .014, .030, .014], ()), THIRD], frame_tiles=('trim',) * 3, posts=((.1435, 1.2), (1.1065, 1.2)),
    panes=[ONE, PANES[2], (BOX('s', .760, 1.004, .958, 1.318), [.006, .010, .020, .006], ()), ([('s', 1.113, .963), ('s', 1.740, .967), ('s', 1.645, 1.148), ('s', 1.550, 1.314), ('s', 1.113, 1.318)], [.010, .024, 0, .036, .010], ())],
    grille=([('f', 0, .598), ('f', .288, .598), ('f', .288, .737), ('f', 0, .738)], [0, .008, .008, 0], ()), bar_tile='trim', grille_rim='trim', grille_bars=((.6135, .629, .6445, .660, .6755, .691, .7065, .722), .0040),
    grille_frame=[(.0080, -.014), (.0080, .002), (.0050, .0060), (-.0035, .0060), (-.0070, .002), (-.0070, -.014)],
    lid=([('r', 0, .4920), ('r', .560, .4920), ('r', .566, .70), ('r', .578, .850), ('r', .640, .905), ('r', .656, .985), ('r', .634, 1.15), ('r', .578, 1.352), ('r', .40, 1.396), ('r', 0, 1.404)], [0, .030, 0, .030, .030, 0, 0, .050, 0, 0], ()),
    rear_screen=([('r', 0, .9960), ('r', .44, .9910), ('r', .612, .9790), ('r', .590, 1.090), ('r', .540, 1.262), ('r', .516, 1.332), ('r', .38, 1.350), ('r', 0, 1.358)], [0, 0, .045, 0, 0, .050, 0, 0]),
    vents=(), lock=.545, pads=NEW['pads'] + [BOX('r', .003, .165, .790, .826)], shelf=(1.02, -.60, 1.72, .52),
    tails=[(BOX('r', .594, .752, .560, .850), .012, (), 'redribs', [[('r', .676, .54), ('r', .676, .762)], [('r', .676, .762), ('r', .78, .762)], [('r', .676, .652), ('r', .78, .652)]], [(('r', .715, .71), 'amber'), (('r', .715, .60), 'clearrib')], 'trim')],
    blade_rear={**NEW['blade_rear'], 'path': [(0, 2.118), (.44, 2.115), (.66, 2.104), (.775, 2.072), (.822, 2.00), (.830, 1.90), (.828, 1.80)]},
    mouldings=[NEW['mouldings'][0], ([('s', -.783, .957), ('s', -.700, 1.060), ('s', -.612, 1.170), ('s', -.505, 1.302), ('s', -.44, 1.352), ('s', -.30, 1.366), ('s', 0, 1.371), ('s', .80, 1.372), ('s', 1.40, 1.370), ('s', 1.600, 1.362)], .0065, .012, 'trim')],
    plate=('10-EW-204', (-1.930, .400, 0.), (None, .690, 0.)), rack=(.47, -.22, 1.18, 1.4895))}


class Old(Period):
    D = OLD
    AXLES = (-1.3101, 1.1107)
    TYRE = (.28885, 0.1646, 0.1765)
    track = 0.7909
    real = staticmethod(longer(*AXLES, .0055, .0055))


class New(Period):
    D = NEW
    AXLES = (-1.3139, 1.1119)
    TYRE = (0.2888, 0.1648, 0.1765)
    track = 0.792
    real = staticmethod(longer(*AXLES, .030, .030))


class Estate(Period):
    D = ESTATE
    AXLES = (-1.3086, 1.1184)
    TYRE = (0.287, 0.1648, 0.1754)
    track = 0.792
    real = staticmethod(longer(*AXLES, .020, .020))

    def trims(self):
        """And a rack on the roof: two rails, five bars, six feet."""
        super().trims()
        b, (x, a, e, top) = self.bag, self.D['rack']; r = .0095; z = top - r
        for s in (1, -1):
            b.tube('trim', [(s * x, a, z), (s * x, (a + e) / 2, z), (s * x, e, z)], r, 10)
            for y in (a + .10, (a + e) / 2, e - .10):
                q = self.low.at(*self.low.seen(np.array([[x + .055, y]]), 't').T)[0]; b.tube('trim', [q * [s, 1, 1] - [0, 0, .004], q * [s, 1, 1] + [0, 0, .020], (s * x, y, z)], .008, 8)
        for y in np.linspace(a, e, 5): b.tube('trim', [(-x, y, z), (0, y, z), (x, y, z)], r * .8, 8)


def numbers(kind, base=1.30, roof=roof, **more):
    return dict(size=(4.00, 1.61, 1.4395), axles=kind.AXLES, tyre=kind.TYRE, arch=ARCH, step=.055, track=kind.track, rims='steel_cap', paint='faded', roofline=roof, cabin_rows=(-8, -4), floor=.22,
                surface=partial(first.surface, kind.AXLES, kind.TYRE, kind.real, roof, **more),
                glass=dict(z=(.957, 1.318), cabin=dict(rows=(-.04, .68), dash=-.64, back=1.00, wheel=(.33, -.37))), house=dict(belt=.745, base=base))


Y = lambda k, pts: [(float(k.real(y)), z) for y, z in pts]
BULGE = fold(Y(New, [(-1.90, .278), (-1.5, .258), (-1.0, .225), (-.9, .22)]), .0095, .030, .25, tuple(float(New.real(y)) for y in (-1.88, -1.78, -1.18, -.99)), on='top', r=.0040)
MODELS = {'SovietEstate': (Estate, partial(numbers, Estate, base=1.80, nbow=(0, .005, .016, .038, .100), rear=long_house, roof=long_roof, more=(BULGE,))),
          'SovietSaloonOld': (Old, partial(numbers, Old, nbow=(0, .005, .017, .042, .108))), 'SovietSaloon': (New, partial(numbers, New, nbow=(0, .005, .016, .038, .100), more=(BULGE,)))}
