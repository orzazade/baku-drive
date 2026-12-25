"""The track: rails, sleepers, slabs, ropes, and the walk beside it. y runs along it, uphill is -y; 0 is the top of the rails."""
import numpy as np
import mason as m, cladding as cl
from shell import dice, STEEL, SILVER
GAUGE, SLOPE = 1.20, np.tan(np.radians(10.5))                                  # metres between the rails; the climb the car and the walk are made for
WOOD, SLAB, RUST, BRIGHT = np.array([.062, .045, .034]), np.array([.44, .42, .36]), np.array([.10, .075, .060]), np.array([.34, .34, .33])
bx = lambda x0, x1, y0, y1, z0, z1, tone, mat='HeroPaint', bevel=.0: cl.box(x0, x1, y0, y1, z0, z1, np.asarray(tone, float), mat, bevel)


def rail(x, y0, y1, shift=lambda y: 0.):
    """One rail: foot, web and head as one closed profile."""
    P = [(-.070, -.155), (.070, -.155), (.070, -.142), (.012, -.125), (.012, -.045), (.036, -.036), (.036, -.006), (.028, 0.), (-.028, 0.), (-.036, -.006), (-.036, -.036), (-.012, -.045), (-.012, -.125), (-.070, -.142)]
    cl.body(P, lambda a, b, t: (x + a, t, b + shift(t)), y0, y1, RUST, 'HeroPaint'); bx(x - .026, x + .026, y0 + .002, y1 - .002, -.004, .0015, BRIGHT, 'HeroSteel') if shift(1.) == 0 else cl.beam((x, y0 + .002, shift(y0) - .001), (x, y1 - .002, shift(y1) - .001), .052, .006, BRIGHT, 'HeroSteel')


def track(long=6., foot=-1.5, ropes=(-.11, .13)):
    """A piece to lay one after the other. foot: how deep its bed goes; ropes: where they run."""
    h = long/2; bx(-1.39, 1.39, -h, h, foot, -.205, SLAB*[.26, .22, .19], 'HeroStone'); n = round(long/.6)
    for i in range(n):
        y = -h + .3 + .6*i; t = WOOD*dice.uniform(.75, 1.3); w = dice.uniform(-.02, .02); bx(-.80 + w, .80 + w, y - .12, y + .12, -.31, -.158, t*2.3, 'HeroPaint', .008)
        for s in (-1, 1):
            bx(s*1.115 - .265, s*1.115 + .265, y - .215, y + .215, -.31, -.135 + dice.uniform(-.006, .006), SLAB*dice.uniform(.82, 1.12), 'HeroPaint', .012)
            for q in (-.095, .095): x = s*GAUGE/2 + q; bx(x - .035, x + .035, y - .05, y + .05, -.160, -.118, RUST*.9, 'HeroPaint'); m.tube([(x, -y, -.12), (x, -y, -.095)], .016, 6, 'HeroPaint', RUST*.7)
    for s in (-1, 1): rail(s*GAUGE/2, -h, h)
    for x in ropes: m.tube([(x, -h, -.045), (x, h, -.045)], .015, 8, 'HeroPaint', np.array([.05, .05, .05]))
    for x in ropes:              # the wheels that carry the ropes
        m.tube([(x - .045, 0, -.165), (x + .045, 0, -.165)], .105, 16, 'HeroSteel', STEEL*.8); m.tube([(x - .07, 0, -.165), (x + .07, 0, -.165)], .025, 8, 'HeroSteel', STEEL*.6)
    a, b = min(ropes) - .14, max(ropes) + .14; bx(a, b, .13, .19, -.31, -.13, STEEL*.6, 'HeroSteel'); bx(a, b, -.19, -.13, -.31, -.13, STEEL*.6, 'HeroSteel')


def walk(long=6., foot=-1.5, climb=SLOPE):
    """The steps beside the track with their rail; the rail stands at the +x side; turn the piece round (and it climbs the other way) for the other side of the track, or mirror it. climb: the slope at which treads lie level and posts stand upright."""
    h = long/2; n = round(long/.375); bx(-.55, .62, -h, h, foot, -.12, SLAB*.6, 'HeroStone')
    for i in range(n):
        y = -h + .1875 + .375*i; c = SLAB*np.array([1., .93, .80])*dice.uniform(.80, 1.1); P = [(y - .186, -.13), (y + .186, -.13), (y + .186, -.034*climb/SLOPE), (y - .186, .034*climb/SLOPE)]; cl.body(P, lambda a, b, t: (t, a, b), -.545, .42, c, 'HeroStone')
    bx(.44, .615, -h, h, -.13, .10, SLAB*1.05, 'HeroStone', .0)
    up = lambda y, z: (.53, y - z*climb, z)
    for y in (-h + .75, -h + 2.25, -h + 3.75, -h + 5.25): cl.beam(up(y, .06), up(y, .82), .05, .05, SILVER*.8, 'HeroSteel', (1, 0, 0)); a, b = np.array(up(y, .80)), np.array(up(y, 1.02)) - [.10, 0, 0]; cl.beam(a, b, .044, .044, SILVER*.8, 'HeroSteel', (1, 0, 0))
    for z, x in ((.24, .53), (.40, .53), (.56, .53), (.72, .53), (1.03, .43)): m.tube([(x, -(y - z*climb), z) for y in (-h, h)], .018 if z < 1 else .024, 8, 'HeroSteel', SILVER*.9)
