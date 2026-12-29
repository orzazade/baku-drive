"""WingHyper: the engine behind the seats and a wing over the tail. A small dark canopy far in front, an air scoop on the roof that runs out into a fin,
a long open deck, tall channels behind the doors, lamps that stand upright at the corners, and a tail that is one black net."""
import numpy as np
import fastsaloon
from cage import Cage, flares, fold, swage
from saloon import pockets
from stretch import Stretch
from coupe import Coupe

AXLES = (-1.1741, 1.4954)
TYRE = (.3296, .2448, .2581)
ARCH = .362
S = Stretch([(0, 0), (.30, .285), (.64, .535), (.82, .775), (.91, .938), (.99, 1.020)],
            [(-2.392, -2.372), (-1.4748, -1.1666), (-1.06, -.930), (-.26, -.270), (.385, .250), (1.0, .870), (1.3808, 1.5016), (1.81, 1.930), (2.396, 2.330)],
            [(.15, .100), (.30, .245), (.47, .410), (.57, .495), (.66, .575), (.728, .632), (.80, .695), (.85, .735), (.906, .770), (.954, .797), (.99, .817), (1.018, .835), (1.10, .900), (1.25, 1.035), (1.345, 1.122), (1.425, 1.195)])


def drop_roof(x, y):
    """In the sizes of the fast saloon: a canopy like a drop, highest over the driver, gone behind the engine."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 1.425 - .044 * np.maximum(0, -(y - .10) / .44) ** 2.2 - .115 * np.maximum(0, (y - .04) / .60) ** 2 - .125 * x * x - .100 * x ** 4


roof = S.roof(drop_roof)
L = S.lines
at = lambda *p: [(float(S.y(y)), float(S.z(z))) for y, z in p]
ease = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1))
HANDLES = [(.130, .690)]


def net():
    P = S.net(fastsaloon.net(drop_roof, [-.160, -.130, -.080, -.02, .06, .16, .27, .38, .47, .525, .553],
                             [(1.560, 1.080), (1.200, 1.152, .925), (.860, 1.248, .860), (.700, 1.288, .820)], .660, .5))
    y, z = P[..., 1].copy(), P[..., 2].copy()
    P[..., 2] -= .120 * ease((-1.25 - y) / 1.0) * np.clip((z - .34) / .34, 0, 1)
    P[..., 2] -= .020 * ease((y - 1.60) / .70) * np.clip((z - .45) / .35, 0, 1)
    return P


def surface():
    n = net()
    return Cage(n, roof, len(n) - 3, [
        flares([(y, TYRE[0]) for y in AXLES], ARCH, .055, lip=.016, soft=.220, step=.16), pockets(HANDLES, .080, .030, .018, .50),
        fold([(-1.30, .668), (-.9, .706), (0, .756), (.70, .790), (1.40, .820), (2.05, .815)], .018, .030, .130, (-1.26, -.95, 1.90, 2.12), r=.003, more=(-.16, -.19, -.22, -.25)),
        swage([(-.85, .305), (0, .345), (.70, .415)], .024, .150, (-.80, -.36, .02, .62), edge=.013, out=.04, more=(-.035, -.065, -.095, .17, .20, .23, .26, .30))])


OUT = ('lamp', 'eyes', 'day', 'tail', 'tail_spot', 'tail_rooms', 'grille_posts', 'slits', 'rear_door', 'lip_tail', 'bonnet_lip', 'ditch', 'roof_at')
D = S.drawing({**{k: v for k, v in fastsaloon.D.items() if k not in OUT}, 'roof_at': (.15, .45),
               'ditch': (((.557, -.253, 1.350), (.440, .715, 1.262)), .560, .20, (.010, .453), (.090, .515))},          # the roof is black between two seams
    # Lamps that stand upright and lean back over the wing, two lenses one above the other.
    lamp=([('f', .618, .520), ('f', .640, .455), ('f', .690, .422), ('f', .752, .430), ('f', .800, .464), ('s', -1.800, .512), ('s', -1.715, .575), ('s', -1.622, .640), ('s', -1.720, .637), ('f', .705, .608), ('f', .655, .576)],
          [.012, .012, .010, .010, .010, 0, 0, .006, 0, 0, .012], [(4, 7), (7, 10)]),
    eyes=dict(bowls=[], balls=[(.690, .474, .022), (.712, .540, .022)]),
    day=[('f', .641, .474), ('f', .692, .4375), ('f', .750, .4445), ('f', .795, .476), ('s', -1.800, .5250), ('s', -1.725, .5820), ('s', -1.668, .6230)],
    grille=([('f', 0, .150), ('f', .400, .153), ('f', .486, .180), ('f', .440, .292), ('f', 0, .306)], [0, .018, .020, .018, 0], ()), grille_bars=((.190, .226, .262), .0040), slat_tile='piano', frame_tile='piano',
    mouth=([('f', 0, .122), ('f', .34, .124), ('f', .40, .129), ('f', .37, .138), ('f', 0, .139)], [0, .003, .003, .003, 0], ()), mouth_bars=((.1305,), .0020),
    fog=([('f', .570, .166), ('f', .760, .180), ('f', .835, .232), ('f', .846, .345), ('f', .800, .366), ('f', .600, .318)], [.018, .030, .030, .018, .028, .030], ()), fog_deep=.090, fog_floor='gap',
    vanes=([('f', .590, .212), ('f', .72, .224), ('f', .826, .262)], [('f', .604, .264), ('f', .72, .280), ('f', .836, .312)],
           [('r', .400, .372), ('r', .55, .374), ('r', .675, .380)], [('r', .400, .420), ('r', .55, .421), ('r', .660, .425)],
           [('r', .200, .606), ('r', .42, .603), ('r', .656, .597)], [('r', .200, .644), ('r', .42, .640), ('r', .652, .632)]),
    slits=(([('s', .440, .470), ('s', .940, .440), ('s', 1.070, .600), ('s', .960, .700), ('s', .600, .694)], [.016, .030, .030, .030, .060]),), gills=(([('s', .740, .212), ('s', .990, .222), ('s', 1.010, .316), ('s', .850, .308)], [.012, .012, .012, .020]),),
    bonnet=([('f', 0, .470), ('f', .28, .474), ('f', .400, .492), ('t', .484, -1.860), ('t', .548, -1.600), ('t', .605, -1.320), ('t', .648, -1.080), ('t', .676, -.956), ('t', .640, -.914), ('t', .43, -.950), ('t', 0, -.982)],
            [0, 0, .05, 0, 0, 0, 0, .025, .03, 0, 0], [(3, 7), (8, 10)]), bonnet_at=(-1.35, -1.15),
    lip=([('f', 0, .112), ('f', .50, .115), ('f', .70, .130), ('s', -1.780, .146)], .152),
    wing=([('s', -1.728, .566), ('s', -1.690, .515), ('s', -1.640, .470)], .440),
    front_door=(L([('s', .395, .262), ('s', -.765, .254), ('s', -.800, .54), ('s', -.812, .72), ('s', -.818, .85), ('s', -.818, .946), ('s', -.757, 1.0145), ('s', -.420, 1.1830), ('s', -.165, 1.3050), ('s', -.05, 1.3420), ('s', .10, 1.3530),
                   ('s', .26, 1.3410), ('s', .365, 1.3080), ('s', .445, 1.2300), ('s', .500, 1.1100), ('s', .518, 1.0000), ('s', .505, .850), ('s', .470, .660), ('s', .430, .480)]),
                [0, .05, 0, 0, 0, .05] + [0] * 13, [(1, 5), (5, 11), (11, 18)]),
    frame=(L([('s', -.685, .985), ('s', -.590, 1.0475), ('s', -.385, 1.1605), ('s', -.125, 1.2770), ('s', .03, 1.3120), ('s', .20, 1.3030), ('s', .36, 1.2600), ('s', .50, 1.2000), ('s', .62, 1.1300), ('s', .725, 1.0600), ('s', .62, 1.0260), ('s', .45, 1.0120), ('s', .10, .9995)]),
           [.012] + [0] * 8 + [.014, 0, 0, 0], [(0, 9), (9, 12)]),
    panes=[(L([('s', -.485, 1.0085), ('s', -.378, 1.1385), ('s', -.120, 1.2560), ('s', .03, 1.2910), ('s', .18, 1.2830), ('s', .30, 1.2540), ('s', .385, 1.2230), ('s', .478, 1.0305)]), [.012, 0, 0, 0, 0, 0, .010, .010], [(0, 6)]),
           (L([('s', .577, 1.0350), ('s', .522, 1.1660), ('s', .60, 1.1190), ('s', .675, 1.0640), ('s', .62, 1.0480)]), [.008, .010, 0, .008, 0], [(1, 3)])],
    posts=at((.450, 1.14), (.508, 1.14)),
    belts=(L([('s', -.680, .9870), ('s', -.2, .9925), ('s', .15, 1.0005), ('s', .505, 1.0130)]), L([('s', .530, 1.0140), ('s', .62, 1.0190), ('s', .700, 1.0480)])),
    rear_screen=(L([('r', 0, 1.0880), ('r', .40, 1.0820), ('r', .600, 1.0680), ('r', .560, 1.1150), ('r', .500, 1.1950), ('r', .462, 1.2320), ('r', .36, 1.2520), ('r', 0, 1.2600)]), [0, 0, .04, 0, 0, .04, 0, 0]),
    rear_in=(L([('r', 0, 1.1080), ('r', .40, 1.1020), ('r', .548, 1.0930), ('r', .520, 1.1270), ('r', .464, 1.1930), ('r', .434, 1.2140), ('r', .36, 1.2290), ('r', 0, 1.2370)]), [0, 0, .04, 0, 0, .04, 0, 0]),
    shelf=(.930, -.66, .42, .40), clear=(.990, .970), prints=(float(S.z(1.033)), float(S.y(-1.110)), float(S.z(1.098))),
    lid=([('t', 0, 1.735), ('t', .42, 1.725), ('t', .630, 1.700), ('t', .690, 1.900), ('t', .655, 2.070), ('t', .50, 2.135), ('t', 0, 2.170)], [0, 0, .05, 0, .05, 0, 0]), lid_at=(2.08, 2.13),
    decks=(([('t', 0, 1.800), ('t', .490, 1.790), ('t', .535, 1.830), ('t', .505, 2.000), ('t', .450, 2.025), ('t', 0, 2.045)], [0, .03, .03, .03, .03, 0]),),
    louvres=[[('t', 0, y), ('t', .25, y - .001), ('t', x, y - .003)] for y, x in ((1.850, .522), (1.900, .514), (1.950, .504), (2.000, .480))],
    # Tail lamps stand upright at the corners; between them all is black: a net on top with the pipes in it, plate, outlets, fins.
    tail=([('r', .742, .738), ('r', .734, .640), ('r', .750, .540), ('r', .800, .492), ('s', 2.085, .488), ('s', 2.060, .560), ('s', 2.046, .660), ('s', 2.050, .742), ('r', .800, .748)],
          [.010, 0, 0, .008, .010, 0, 0, .010, 0], [(0, 3), (4, 7)]),
    tail_rooms=dict(side=([[('r', .7560, .7180), ('r', .7490, .640), ('r', .7640, .556), ('r', .8020, .516)], [('r', .7750, .7180), ('r', .7690, .642), ('r', .7800, .572), ('r', .8080, .542)]], [([('r', .792, .660), ('r', .826, .660), ('r', .830, .606), ('r', .797, .602)], 'amberbowl', 'amberdark')])),
    hip=([('s', 2.062, .528), ('s', 1.98, .518), ('s', 1.90, .505)], .490),
    bay=([('r', 0, .402), ('r', .290, .404), ('r', .322, .436), ('r', .302, .538), ('r', 0, .542)], [0, .02, .02, .02, 0]), bay_tile='clad',
    panel=('r', .36, .52), foot=(('r', .2, .160), ('r', .735, .215)), valance=([('r', 0, .172), ('r', .62, .174), ('r', .780, .194), ('r', .772, .400), ('r', .728, .480), ('r', .706, .580), ('r', .702, .690), ('r', 0, .702)], [0, 0, .03, .05, .04, .03, .02, 0]),
    outlets=(([('r', .190, .570), ('r', .650, .562), ('r', .668, .578), ('r', .664, .660), ('r', .642, .674), ('r', .190, .682)], [.012] * 6),
             ([('r', .398, .326), ('r', .680, .340), ('r', .704, .360), ('r', .664, .456), ('r', .636, .470), ('r', .398, .466)], [.016, .012, .012, .012, .012, .016])),
    reflex=([('r', .500, .515), ('r', .620, .513), ('r', .616, .531), ('r', .500, .533)], .005),
    fins=((0, .200, .230, .20), (.170, .200, .230, .20), (.340, .200, .230, .20), (.510, .200, .230, .20)), pipes=((.086, .628, .058),),
    flap=[('s', 1.800, .640), ('s', 1.808, .738), ('s', 1.915, .742), ('s', 1.915, .648)],
    splitter=[('f', 0, .096), ('f', .45, .098), ('f', .68, .110), ('s', -1.800, .124), ('s', -1.610, .138)],
    sill_line=[('s', -.66, .158), ('s', 0, .154), ('s', .88, .162)], skirt=[('s', -.780, .116), ('s', -.30, .116), ('s', .40, .120), ('s', 1.110, .130)],
    plate=('10-QH-805', .384, .470), bar=(.560, .28), handles=HANDLES, mirror=(1.035, -.550, .866), fin=(.30, .022), belt_ends=((.06, 0), (0, .08)))
UP = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)                          # an upright plate: its picture is drawn in (y, z)


class WingHyper(Coupe):
    D = D

    def skin_z(self, x, y):
        """Height of the metal over a place of the ground plan."""
        q = np.stack(np.broadcast_arrays(np.maximum(np.abs(np.asarray(x, float)), 1e-4), np.asarray(y, float)), -1)
        return self.low.at(*self.above(q.reshape(-1, 2)).T)[:, 2].reshape(q.shape[:-1])

    def furniture(self):
        super().furniture()
        self.scoop(); self.back_fin(); self.aerofoil()

    def scoop(self, y0=.020, y1=1.020):
        """The air scoop on the roof: a mouth with a rolled lip that leans back, and a back that sinks into the glass behind it."""
        u = np.linspace(-1, 1, 25); arch = np.clip(1 - np.abs(u) ** 3.4, 0, 1) ** .62
        def row(y, k, shift=0.):
            t = np.clip((y - y0) / (y1 - y0), 0, 1); w = (.165 - .135 * t ** 1.25) * k; h = .088 * (1 - .96 * t ** 2.6) * (1 - (1 - k) * 1.5)
            Y = y + shift + .060 * arch; return np.stack([w * u, Y, self.skin_z(w * u, Y) - .006 + (h + .006) * arch], -1)
        b = self.bag; b.put()
        shell = [row(y0, .86, .100), row(y0, .86, .012), row(y0, .885, .003), row(y0, .93, -.002), row(y0, .975, .003), row(y0, 1, .012)] + [row(y, 1) for y in np.linspace(y0 + .04, y1, 26)]
        b.grid('piano', np.stack(shell), flip=True)
        m = row(y0, .87, .075); foot = m.copy(); foot[:, 2] = self.skin_z(m[:, 0], m[:, 1]) - .004
        b.grid('gap', np.stack([foot, m]), flip=True)
        e = row(y1, 1); foot = e.copy(); foot[:, 2] = self.skin_z(e[:, 0], e[:, 1]) - .004
        b.grid('piano', np.stack([e, foot]), flip=True)

    def back_fin(self):
        """A thin fin on the middle line, from the scoop to the end of the deck."""
        y = np.linspace(.90, 2.075, 24); low = self.skin_z(0 * y, y) - .012; top = np.interp(y, [.90, 1.30, 1.80, 2.02, 2.075], [1.035, 1.006, .972, .955, .925])
        self.bag.put((-.007, 0, 0), UP).slab('piano', np.concatenate([np.c_[y, low], np.c_[y, top][::-1]]), .014, r=.003, back=True); self.bag.put()

    def aerofoil(self):
        """The wing: two planes one behind the other between end plates, carried from above by two bent arms."""
        b = self.bag; b.put()
        a = np.linspace(0, 1, 15); body = lambda t: 5 * t * (.2969 * np.sqrt(a) - .1260 * a - .3516 * a ** 2 + .2843 * a ** 3 - .1036 * a ** 4)
        def plane(chord, thick, bend, tilt):
            """(backwards, up) round the section, hollow side up."""
            c = -4 * bend * a * (1 - a); h = body(thick); p = np.concatenate([np.c_[a, c + h][::-1], np.c_[a, c - h][1:-1]]) * chord
            s, k = np.sin(tilt), np.cos(tilt); return p @ np.array([[k, s], [-s, k]])
        x = np.linspace(-.925, .925, 41); lift = .030 * np.clip((np.abs(x) - .45) / .45, 0, 1) ** 2
        for y, z, prof in ((2.013, 1.168, plane(.250, .13, .050, .10)), (2.253, 1.204, plane(.095, .12, .060, .42))):
            for side in (0,): b.sweep('piano', np.stack([x, np.full(41, y), z + lift], -1), [(-p, q) for p, q in prof], np.tile([0, 0, 1.], (41, 1)), closed=False)
        n0 = len(b.items)
        b.put((.922, 0, 0), UP).slab('piano', self.soft([(1.978, 1.128), (2.350, 1.138), (2.373, 1.272), (2.275, 1.286), (2.003, 1.232)], .022), .011, r=.003, back=True)
        arm = [(1.895, self.arm_foot(1.895)), (2.040, self.arm_foot(2.040)), (1.985, .960), (1.960, 1.090), (1.975, 1.183), (2.025, 1.214), (2.105, 1.208), (2.180, 1.194), (2.185, 1.214), (2.115, 1.244), (2.015, 1.254), (1.940, 1.223), (1.900, 1.125), (1.900, .980)]
        b.put((.430, 0, 0), UP).slab('satin', self.soft(arm, .020), .016, r=.004, back=True); b.put()
        b.mirror(n0)

    def arm_foot(self, y): return float(self.skin_z(.43, y)) - .012

    @staticmethod
    def soft(p, r):
        from shapes import rounded
        return rounded(np.array(p, float), r)


def numbers():
    return dict(size=(4.68, 2.00, 1.195), axles=AXLES, tyre=TYRE, arch=ARCH, step=.056, track=1.0136, track_rear=1.00705, rear_width=.3148, rims='blade10', fold=.0006, surface=surface, roofline=roof, cabin_rows=(-8, -4),
                floor=.115, glass=dict(z=(.822, 1.080), cabin=dict(rows=(-.12,), dash=-.66, back=.50, wheel=(.36, -.45))), house=dict(belt=.74, base=.62))


MODELS = {'WingHyper': (WingHyper, numbers)}
