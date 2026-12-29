"""The boxy cars of Soviet days: a four-door saloon in two ages, its estate, and the small off-roader."""
import numpy as np
from models import Modern, shape, doors, fittings, lens, deep, A

BOX = dict(plan=dict(cf=.15, bf=.03, nf=4.6, cr=.14, br=.025, nr=4.6), nose=[.09, .05, .03, .012, .004, 0, .002, .008, .026], tail=[.09, .05, .025, .008, 0, .002, .008, .014, .030],
           tuck=[.10, .05, .03, .014, .006, .002, .0, .008, .026], flank=(.012, .008), bonnet=(.016, .012), screen=(.07, .07), rear=(.08, .05), roof_in=(.045, .12), edge=(.012, .03), barrel=.014)


def old_fit(plate, more, zf=.36, zr=.66, **k):
    def finish(c):
        c.drip('chrome'); more(c)
        if c.name in ('SovietSaloon','SovietSaloonOld'):
            p,n=c.on('r',0,.787)
            c.bag.box('chrome',p+n*.005,(.064,.025,.026),.01)
            c.bag.box('gap',p+n*.019,(.004,.003,.011),.001)
        # Air slots in the scuttle.
        for x in (-.30, .30):
            q = c.above([(abs(x), c.ya + .435)])
            P, N = c.low.at(*q.T)[0], c.low.normal(*q.T)[0]
            c.bag.box('gap', P * [np.sign(x), 1, 1] + N * [np.sign(x), 1, 1] * .001, (.24, .028, .004), .0015)
    k.setdefault('handles', [(.10, .795), (.80, .795)])
    return fittings(plate, zf, zr, handle='flap', handle_tile='chrome', belt='chrome', extra=(finish,), rear_tilt=0., front_tilt=0., **k)


def base(estate=False, **more):
    top = [(-1.95, .845), (-1.5, .885), (-.85, .922), (-.4, .905), (0, .900), (1.0, .905), (1.5, .908), (1.95, .895)]
    if estate: roof = [(-.45, 1.35), (-.1, 1.41), (.4, 1.43), (1.2, 1.425), (1.75, 1.385)]
    else: roof = [(-.45, 1.35), (-.1, 1.415), (.35, 1.435), (.75, 1.405), (1.05, 1.33)]
    k = shape((3.92, 1.61, 1.44), (-1.32, 1.104), -.83, -.33, 1.70 if estate else .80, 1.84 if estate else 1.21, .672, .575, top, roof, sill=.215, under=(.25, .27), **BOX)
    side = [[(-.605, 0), (-.375, .92), (-.345, .92), (-.345, 0)], [(-.30, 0), (-.30, 1), (.165, 1), (.165, 0)], [(.265, 0), (.265, 1), (.60, 1), (.60, 0)]]
    if estate: side[-1] = [(.265, 0), (.265, 1), (.76, 1), (.80, 0)]; side += [[(.90, 0), (.86, 1), (1.50, 1), (1.62, 0)]]
    else: side += [[(.64, 0), (.64, 1), (.705, 1), (.865, 0)]]
    k.update(tyre=(.288, .165, .176), rims='steel_cap', arch=.325, paint='faded', flare=.012, flare_wide=.018, floor=.22, roof_edge=(.70, .69, .70), roof_joint='fine', brow=.75, cowl=.985, cowl_tile='paint',
             creases=[([(-1.90, .765), (0, .755), (1.90, .765)], .011, .035, .022), ([(-.95, .42), (0, .41), (.75, .42)], .006, .03, .03)],
             glass=dict(z=(.957, 1.318), side=side, round=.022, mask=.010, mask_round=.03, frame=.040, post=.215, split=.215, post_tile='paint',
                        outline=[(-.625, 0), (-.375, 1), (1.50, 1), (1.62, 0)] if estate else [(-.625, 0), (-.375, 1), (.705, 1), (.865, 0)], open=[(-.62, -.36, 1.45 if estate else .70, 1.55 if estate else .84)],
                        front=(.64, .53, .07, .63, .05), rear=(.61, .52, .14, .63, .05), cabin=dict(rows=(-.02, .72), dash=-.55, back=1.70 if estate else 1.05, tail=.2 if estate else .7, wheel=(.33, -.38), seat=(70, 58, 46)), dust=1.7),
             doors=doors(-.665, .22, .93, .262, .325, 1.104))
    k.update(more)
    return k


FRONT = [('t', 0, -1.93), ('t', .5, -1.925), ('t', .655, -1.90), ('t', .685, -1.80), ('t', .69, -1.3), ('t', .69, -.9), ('b', -.72, .985)]
LID = ('gap', [('r', 0, .56), ('r', .60, .56), ('r', .625, .60), ('r', .625, .86), ('t', .63, 1.90), ('t', .64, 1.6), ('t', .645, 1.24), ('b', 1.12, 1)], None, dict(closed=False, round=.03))


def saloon():
    """The last shape: oblong lamps, an upright chromed grille."""
    k = base()
    def more(c):
        c.bumper(.46, .095, .06, 'chrome', True, .28, 'rubber', ends='trim', posts=.36)
        c.bumper(.46, .095, .06, 'chrome', False, .30, 'rubber', ends='trim', posts=.36)
        c.uprights(.615, .80, np.linspace(-.31, .31, 17), 'chrome', .008, .014, .0)
        c.flaps()
        c.strip([('s', -.95, .575), ('s', 0, .57), ('s', .74, .575)], 'trim', .030, .012)
    k.update(bonnet=FRONT, papers=[(-.40, .985, .09, .05, (214, 214, 206))],
             cuts=[('lamp', [('f', .395, .625), ('f', .66, .625), ('f', .66, .765), ('f', .395, .765)], dict(tile='ribbed', sink=.010, uv='fit'), dict(round=.012)),
                   ('fine', [('f', .69, .63), ('s', -1.87, .63), ('s', -1.87, .755), ('f', .69, .755)], lens('amber'), dict(round=.010)),
                   ('lamp', [('f', 0, .605), ('f', .345, .605), ('f', .345, .815), ('f', 0, .815)], deep('grid', .022), dict(closed=False, round=.010)),
                   ('lamp', [('r', .40, .60), ('r', .735, .60), ('r', .735, .78), ('r', .40, .78)], lens('tailold'), dict(round=.012)), LID],
             areas=[(('t', 0, 1.6), dict(tile='roof', uv='roof'))],
             fit=[old_fit('10-WS-107', more, mirror=(-.50, .975, dict(tile='trim', size=(.075, .035, .055), foot=.05)), pipes=[(-.42, .25, .020)], zf=.46, yf=.118, zr=.68,
                          chrome=[([('f', 0, .822), ('f', .355, .822)], 'chrome', .016, .010), ([('f', 0, .598), ('f', .355, .598)], 'chrome', .014, .010), ([('f', .352, .60), ('f', .352, .82)], 'chrome', .014, .010),
                                  ([('f', .385, .775), ('f', .67, .775)], 'chrome', .008, .005), ([('f', .385, .615), ('f', .67, .615)], 'chrome', .008, .005)])])
    return k


def saloon_old():
    """The earlier one: four round lamps on black, a fine grille, much chrome."""
    k = base(paint='faded')
    def more(c):
        c.slats(0,.626,.767,.336,6,'satin',.014,.006)
        c.bumper(.455, .085, .055, 'chrome', True, .28, None, posts=.40)
        c.bumper(.455, .085, .055, 'chrome', False, .30, None, posts=.40)
        c.strip([('s', -1.70, .765), ('s', 0, .755), ('s', 1.80, .765)], 'chrome', .012, .008)
        c.strip([('s', -.95, .285), ('s', 0, .283), ('s', .74, .285)], 'chrome', .022, .008)
        c.flaps()
        n0 = len(c.bag.items)
        P, N = c.on('s', -1.70, .70)
        c.bag.box('amber', P + N * .008, (.022, .085, .035), .006)
        for x in (.44, .60):
            P, N = c.on('f', x, .695)
            c.bowl(P + [0, -.017, 0], .073, A([0, -1, 0.]), lens='ribbed', n=32)
        c.bag.mirror(n0)
    k.update(bonnet=FRONT, rims='steel_cap', papers=[(.42, .985, .09, .05, (214, 214, 206))],
             cuts=[('lamp', [('f', .355, .605), ('f', .69, .605), ('f', .69, .785), ('f', .355, .785)], dict(tile='trim', sink=.059, uv='fit'), dict(round=.012)),
                   ('lamp', [('f', 0, .605), ('f', .345, .605), ('f', .345, .785), ('f', 0, .785)], deep('grid', .018), dict(closed=False, round=.006)),
                   ('fine', [('f', .52, .53), ('f', .67, .53), ('f', .67, .575), ('f', .52, .575)], lens('amber'), dict(round=.008)),
                   ('lamp', [('r', .53, .60), ('r', .73, .60), ('r', .73, .79), ('r', .53, .79)], lens('tailold'), dict(round=.012)),
                   ('gap', [('r', 0, .55), ('r', .48, .55), ('r', .50, .60), ('r', .50, .86), ('t', .60, 1.89), ('t', .64, 1.6), ('t', .645, 1.24), ('b', 1.12, 1)], None, dict(closed=False, round=.03))],
             areas=[(('t', 0, 1.6), dict(tile='roof', uv='roof'))],
             fit=[old_fit('10-WK-046', more, mirror=(-.50, .975, dict(tile='chrome', size=(.065, .030, .048), foot=.06)), pipes=[(-.42, .25, .020)], zf=.455, yf=.112, zr=.68,
                          chrome=[([('f', 0, .795), ('f', .70, .795)], 'chrome', .014, .008), ([('f', 0, .595), ('f', .70, .595)], 'chrome', .012, .008), ([('f', .35, .60), ('f', .35, .79)], 'chrome', .012, .008)])])
    return k


def estate():
    k = base(True)
    def more(c):
        c.bumper(.46, .095, .06, 'trim', True, .28, None, posts=None)
        c.bumper(.46, .095, .06, 'trim', False, .30, None, posts=None)
        c.flaps()
        c.slats(0,.628,.767,.359,5,'trim',.015,.012)
        c.rails(-.05, 1.55, .46, .055, 'steel', .011)
        for y in (.15, .70, 1.25):
            c.bag.tube('steel', [(-.47, y, 1.485), (.47, y, 1.485)], .009, 8, (0, 1, 0))
    k.update(dents=[(1, .62, .60, .017, .17, .09), (-1, -1.62, .62, .014, .11, .08)], bonnet=FRONT, rims='steel_black', papers=[(-.40, .985, .09, .05, (214, 214, 206))],
             cuts=[('lamp', [('f', .40, .62), ('f', .66, .62), ('f', .66, .775), ('f', .40, .775)], dict(tile='ribbed', sink=.010, uv='fit'), dict(round=.012)),
                   ('fine', [('f', .675, .62), ('s', -1.87, .62), ('s', -1.87, .775), ('f', .675, .775)], lens('amber'), dict(round=.010)),
                   ('lamp', [('f', 0, .61), ('f', .37, .61), ('f', .37, .785), ('f', 0, .785)], deep('slotted', .020), dict(closed=False, round=.010)),
                   ('lamp', [('r', .60, .58), ('r', .735, .58), ('r', .735, .86), ('r', .60, .86)], lens('tailold'), dict(round=.012)),
                   ('gap', [('r', 0, .53), ('r', .56, .53), ('r', .575, .58), ('r', .575, .88), ('b', 1.80, 1)], None, dict(closed=False, round=.03))],
             fit=[old_fit('10-EW-204', more, mirror=(-.50, .975, dict(tile='trim', size=(.075, .035, .055), foot=.05)), pipes=[(-.42, .25, .020)], zf=.46, yf=.118, zr=.64)])
    return k


def offroader():
    """Short two-door off-roader: upright, round lamps, small turn lamps above them, wheels at the corners."""
    top = [(-1.80, .965), (-1.4, .995), (-.80, 1.03), (-.4, 1.02), (0, 1.015), (1.0, 1.02), (1.5, 1.02), (1.80, 1.01)]
    k = shape((3.60, 1.66, 1.64), (-1.15, 1.05), -.80, -.38, 1.42, 1.72, .705, .60, top, [(-.5, 1.53), (-.1, 1.60), (.4, 1.615), (1.0, 1.60), (1.5, 1.54)], sill=.36, under=(.40, .42), **BOX)
    def more(c):
        for f in (True, False): c.bumper(.555, .10, .055, 'trim', f, .22, None, out=.05)
        n0 = len(c.bag.items)
        P, N = c.on('f', .565, .775)
        c.bowl(P + [0, -.019, 0], .090, A([0, -1, 0.]), lens='ribbed', n=36)
        P, N = c.on('f', .565, .915)
        c.bag.box('trim', P + N * .008, (.156, .029, .067), .011)
        c.bag.box('amber', P + N * .018, (.13, .03, .042), .008)
        c.bag.mirror(n0)
        c.flaps()
        c.slats(0,.702,.837,.418,5,'trim',.016,.012)
        c.strip([('s', -.70, .60), ('s', 0, .595), ('s', .62, .60)], 'trim', .032, .012)
    k.update(tyre=(.342, .180, .205), rims='steel_black', arch=.385, paint='faded', flare=.030, flare_wide=.030, floor=.34, roof_edge=(.70, .69, .70), roof_joint='fine', brow=.75, cowl=.985, cowl_tile='paint',
             creases=[([(-1.75, .87), (0, .865), (1.75, .87)], .011, .035, .022)],
             glass=dict(z=(1.075, 1.49), side=[[(-.60, 0), (-.40, .92), (-.36, .92), (-.36, 0)], [(-.315, 0), (-.315, 1), (.33, 1), (.36, 0)], [(.50, 0), (.47, 1), (1.18, 1), (1.36, .0)]],
                        round=.03, mask=.010, mask_round=.03, frame=.040, post=.42, split=.43, post_tile='paint', outline=[(-.62, 0), (-.40, 1), (1.18, 1), (1.36, 0)], open=[(-.60, -.38, 1.15, 1.32)],
                        front=(.64, .53, .07, .63, .05), rear=(.642, .552, .102, .658, .044), cabin=dict(rows=(.02, .80), dash=-.50, back=1.5, tail=.3, wheel=(.33, -.36), seat=(66, 60, 52)), dust=1.7),
             papers=[(-.40, 1.10, .09, .05, (214, 214, 206))],
             bonnet=[('t', 0, -1.79), ('t', .5, -1.785), ('t', .66, -1.76), ('t', .72, -1.62), ('t', .735, -1.2), ('t', .73, -.9), ('b', -.70, .985)],
             doors=doors(-.655, .435, .435, .40, .385, 1.05)[:2] + [[('s', -.61, .40), ('s', 0, .398), ('s', .455, .40)]],
             cuts=[('lamp', [('f', 0, .685), ('f', .399, .685), ('f', .399, .855), ('f', 0, .855)], deep('slotted', .022), dict(closed=False, round=.012)),
                   ('lamp', [('f', .404, .671), ('f', .696, .671), ('f', .696, .878), ('f', .404, .878)], deep('trim', .059), dict(round=.016)),
                   ('lamp', [('r', .548, .64), ('r', .75, .64), ('r', .75, .881), ('r', .548, .881)], lens('tailold'), dict(round=.012)),
                   ('gap', [('r', 0, .62), ('r', .51, .62), ('r', .53, .66), ('r', .53, .97), ('b', 1.66, 1)], None, dict(closed=False, round=.03))],
             fit=[old_fit('10-WN-121', more, handles=[(.28, .90)], mirror=(-.50, 1.095, dict(tile='trim', size=(.075, .035, .060), foot=.05)), pipes=[(-.45, .36, .020)], zf=.555, yf=.118, zr=.74)])
    return k


MODELS = {'SovietSaloon': (Modern, saloon), 'SovietSaloonOld': (Modern, saloon_old), 'SovietEstate': (Modern, estate), 'SovietOffroader': (Modern, offroader)}
