"""Small pieces of the yards. build.py makes them with the houses."""
from build import *

hedge, soil, beam, dark_wood = '55703a', '5c4a38', 'e3cf98', '7a4c30'

def bush(x, y, z, r, h, k=hedge):
    """A clipped, slightly uneven ball of leaves."""
    rng = np.random.default_rng(int(97*(x + 11) + 31*(y + 7))); n = 10; tones = (hedge, '4b6633', '61803f')
    prof = [(0, .62), (.18, .92), (.42, 1.02), (.68, .9), (.88, .58), (1, .12)]
    jit = 1 + rng.uniform(-.11, .11, (len(prof), n))
    ring_ = [[(x + r*q*jit[i][j]*cos(tau*j/n), y + r*q*jit[i][j]*sin(tau*j/n), z + h*t) for j in range(n)] for i, (t, q) in enumerate(prof)]
    for i, (p, q) in enumerate(zip(ring_, ring_[1:])):
        for j in range(n):
            a, b, c, d = p[j - 1], p[j], q[j], q[j - 1]; t = tones[int(rng.integers(3))]
            m.face(t, a, b, c); m.face(t, a, c, d)
    for j in range(n): m.face(hedge, ring_[-1][j - 1], ring_[-1][j], (x, y, z + h*1.02))

def planter():
    """6 m of stone wall with a hedge in it, 0.8 m high."""
    for y in (-.5, .5): box((base, 0), 0, y, 0, 6, .2, .8)
    for x in (-2.9, 2.9): box((base, 0), x, 0, 0, .2, .8, .8)
    flat(soil, -2.8, 2.8, -.4, .4, .7)
    for i in range(7): bush(-2.4 + .8*i, .04*(-1)**i, .68, .44, .75 + .12*(i % 3))

def round_planter():
    lathe((base, 0), 0, 0, [(0, 2.0), (.55, 2.0), (.55, 1.75), (.45, 1.75)], 20)
    for a in range(5): bush(.95*cos(a*1.256), .95*sin(a*1.256), .4, .42, .6)

def gazebo():
    """Eight posts with crossed laths under a flat eight-sided roof, benches inside."""
    R = 3.0
    at = lambda r, i: (r*cos(tau*(i + .5)/8), r*sin(tau*(i + .5)/8))
    lathe('f0e8d2', 0, 0, [(2.95, 0.01), (2.95, 3.35), (3.35, 3.4), (3.4, 3.25), (3.75, .15)], 8)
    for i in range(8):
        a, b = at(R, i), at(R, i + 1)
        rod(beam, (*a, 0), (*a, 2.95), .065, 6)
        for z in (2.2, 2.85): rod(beam, (*a, z), (*b, z), .04, 5)
        n = 3
        for j in range(n):
            p = [a[q] + (b[q] - a[q])*j/n for q in (0, 1)]; r = [a[q] + (b[q] - a[q])*(j + 1)/n for q in (0, 1)]
            rod(beam, (*p, 2.2), (*r, 2.85), .025, 4); rod(beam, (*p, 2.85), (*r, 2.2), .025, 4)
        if i not in (1, 5):
            with edge(a, b):
                box(dark_wood, 0, .4, .42, 2.0, .45, .06); box(dark_wood, 0, .12, .62, 2.0, .05, .4)
                for x in (-.9, .9): box(beam, x, .4, 0, .06, .4, .42, 't')

def slide():
    """The little play house with a slide and a ladder."""
    for x in (-.6, .6):
        for y in (-.6, .6): rod('e5b52b', (x, y, 0), (x, y, 2.9), .05, 6)
    box('2f6fb8', 0, 0, 1.25, 1.3, 1.3, .08)
    for y in (-.62, .62): box('2f6fb8', 0, y, 1.33, 1.2, .05, .7)
    m.face('d9472f', (-.8, -.8, 2.8), (.8, -.8, 2.8), (0, 0, 3.5)); m.face('d9472f', (.8, -.8, 2.8), (.8, .8, 2.8), (0, 0, 3.5))
    m.face('d9472f', (.8, .8, 2.8), (-.8, .8, 2.8), (0, 0, 3.5)); m.face('d9472f', (-.8, .8, 2.8), (-.8, -.8, 2.8), (0, 0, 3.5))
    m.face('a33322', (-.8, .8, 2.8), (.8, .8, 2.8), (.8, -.8, 2.8), (-.8, -.8, 2.8))
    for a, b in (((.65, 1.3), (2.7, .35)), ((2.7, .35), (3.3, .3))):
        (x, z), (u, w) = a, b
        m.face('3fae49', (x, -.3, z), (u, -.3, w), (u, .3, w), (x, .3, z)); m.face('2f8a39', (x, .3, z - .04), (u, .3, w - .04), (u, -.3, w - .04), (x, -.3, z - .04))
        m.face('2f8a39', (x, -.3, z - .04), (u, -.3, w - .04), (u, -.3, w), (x, -.3, z)); m.face('2f8a39', (u, .3, w - .04), (x, .3, z - .04), (x, .3, z), (u, .3, w))
        for y in (-.32, .32): rod('3fae49', (x, y, z + .12), (u, y, w + .12), .06, 5)
    for y in (-.3, .3): rod('e5b52b', (-1.5, y, 0), (-.62, y, 1.3), .035, 5)
    for i in range(5): rod('e5b52b', (-1.5 + .17*i, -.3, .22*(i + .6)), (-1.5 + .17*i, .3, .22*(i + .6)), .025, 4)

def playground():
    """A dark rubber mat, 1.5 cm thick, with the play house and four animals on springs."""
    box('35363a', 0, 0, 0, 15, 10, .015)
    with frame(-3.6, .5, .5): slide()
    for x, y, k in ((2, -2.6, 'e5b52b'), (4.6, -1.2, '3b6fc0'), (3, 1.8, '4aa04a'), (5.4, 2.8, 'e07a2a')):
        rod('6a6a6e', (x, y, 0), (x, y, .4), .09, 6); box(k, x, y, .4, .85, .22, .3); box(k, x + .35, y, .7, .2, .16, .35); rod(rail, (x + .15, y - .25, .8), (x + .15, y + .25, .8), .025, 5)

def bays():
    """White lines of six parking places, 15 x 5 m, 6 mm thick."""
    for i in range(7): box('f2f2ee', -7.5 + 2.5*i, 0, 0, .1, 5, .006)
    box('f2f2ee', 0, 2.5, 0, 15.1, .1, .006)

def bench():
    for i in range(3): box(dark_wood, 0, -.16 + .16*i, .43, 1.8, .13, .04)
    for i in range(2): box(dark_wood, 0, .27, .58 + .17*i, 1.8, .04, .13)
    for x in (-.7, .7): box(rail, x, 0, 0, .06, .42, .43); box(rail, x, .24, .43, .05, .05, .45)

def lamp():
    """The black post of the yards, two short arms at the top."""
    rod(rail, (0, 0, 0), (0, 0, 4.6), .055, 8); lathe(rail, 0, 0, [(0, .13), (.12, .13), (.16, .07)], 8)
    for s in (-1, 1):
        rod(rail, (0, 0, 4.55), (s*.75, 0, 5.05), .03, 6)
        box(rail, s*.82, 0, 5.0, .42, .16, .07); box('fff3d0', s*.82, 0, 4.985, .34, .12, .014)

def ramp_roof():
    """The pale low roof over the way down to the cars, beside the second pair."""
    for x in (-8.3, 8.3): box((base, 0), x, 0, 0, .3, 14.2, 2.7, 't')
    box((base, 0), 0, -7, 0, 16.3, .3, 2.7, 't')
    for x in (-2.8, 2.8): box((base, 0), x, 6.9, 0, .4, .4, 2.7, 't')
    box('f1e9cf', 0, 0, 2.7, 17.2, 14.8, .3)

MODELS = {'WestTownPlanter': planter, 'WestTownRoundPlanter': round_planter, 'WestTownGazebo': gazebo, 'WestTownPlayground': playground, 'WestTownSlide': slide,
          'WestTownBays': bays, 'WestTownBench': bench, 'WestTownLamp': lamp, 'WestTownRampRoof': ramp_roof}
