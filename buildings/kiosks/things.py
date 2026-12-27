"""What stands beside the kiosks and is not in street-life: a rack of crisps, balloons and toys on a pole, packs of water. (Fridge, ice chest, tea table, planters: street-life.) Each brings its hit box in pieces.json."""
from parts import *


def thing(name, what, hit, seed, limit=2500):
    p = Kiosk(name, what, limit=limit, seed=seed); p.glass = []; art.layout('press'); p.about = dict(hit=dict(middle=hit[0], size=hit[1]), night=False); return p


def snack_rack():
    p = thing('SnackRack', 'Red wire rack with bags of crisps, front to -Y', ((0, 0, .8), (.46, .40, 1.6)), 21); r = p.r; M = 'KioskMetal'; c = 'b5201c'; w = .21
    for x in (-w, w): p.rod(M, [(x, -.17, -.03), (x, -.17, .02), (x, .15, .06), (x, .15, 1.40)], .009, 5, c); p.rod(M, [(x, .15, .05), (x, .19, -.03)], .009, 5, c)
    for x in (-.07, .07): p.rod(M, [(x, .15, .05), (x, .15, 1.40)], .005, 4, c)
    p.box('KioskPrint', (-w, .135, 1.38), (w, .155, 1.66), 'c4201c', faces={'y': (art.spot('snack'), None, 'ffffff'), 'Y': (art.spot('snack'), None, 'ffffff')})
    for j in range(5):
        z = .16 + j*.245; y0 = -.13 + j*.012
        for y, h in ((y0, z), (y0, z + .07), (.15, z)): p.rod(M, [(-w, y, h), (w, y, h)], .005, 4, c)
        for x in np.linspace(-w, w, 6): p.rod(M, [(x, y0, z + .07), (x, y0, z), (x, .15, z)], .004, 4, c)
        k = int(r.integers(10))
        for y in (y0 + .055, y0 + .13):
            for i in range(3): p.bag('KioskGoods', -.137 + i*.137 + r.uniform(-.008, .008), y, z + .008, .132, .20 + r.uniform(-.01, .015), art.cell('bags', (k + j + i//2) % 10), .06, r.uniform(-7, 7), r.uniform(2, 9))
    return p


def balloons():
    p = thing('BalloonStand', 'Balloons, windmills and balls in a net on two poles with red feet', ((0, 0, .9), (.6, .5, 1.8)), 22); r = p.r; M = 'KioskMetal'; pink = ('e36a9c', 'ee9cc0', 'd9447f', 'f0b6cf')
    for x, h in ((-.17, 1.95), (.17, 1.75)): p.lathe(M, [(0, -.03), (.17, -.03), (.17, .015), (.03, .03), (0, .03)], 10, 'c0221c') if x < 0 else p.lathe(M, [(0, -.03), (.03, -.03), (.03, .03), (0, .03)], 6, 'c0221c'); p.rod(M, [(x, 0, .01), (x, 0, h)], .011, 6, 'd9702a')
    p.box(M, (-.17, -.012, .008), (.17, .012, .024), 'c0221c')
    for i in range(9): z = .62 + i*.115; q = -1 if i % 2 else 1; p.ballon(-.17 + q*.07 + r.uniform(-.02, .02), r.uniform(-.09, -.02), z, .075, pink[i % 4], squash=1.25)
    for i, (x, z, R, c) in enumerate(((-.36, 1.80, .15, 'ef7fb0'), (-.10, 2.02, .16, 'e24a86'), (-.28, 2.12, .12, '3f7fd0'), (.12, 1.86, .13, 'f0c23a'))): p.ballon(x, .03, z, R, c, n=10, m=6, squash=1.1); p.rod('KioskGoods', [(-.17, 0, 1.50), ((x - .17)/2, .02, (z + 1.5)/2), (x, .03, z - R)], .003, 3, 'f4f4f0')
    for i in range(8): a = i*2.4; z = .45 + i*.10; p.ballon(.19 + .075*cos(a), .075*sin(a), z, .068, ('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e6e0d0')[i % 5])
    for z, k in ((1.42, 0), (1.62, 1)):      # windmills
        for i in range(6): a = i*tau/6 + k*.4; p.leaf('KioskGoods', (.17, -.03, z), (.17 + .11*cos(a), -.04, z + .11*sin(a)), .06, .012, ('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e887ac', 'f4f4f0')[i])
        p.ballon(.17, -.045, z, .014, 'f0b91e', n=5, m=3)
    return p


def water():
    p = thing('WaterStack', 'Packs of six bottles of water in film, two on two and one behind', ((0, 0, .32), (.62, .52, .64)), 23); r = p.r
    for x, y, z in ((-.15, -.10, 0), (.15, -.11, 0), (-.14, -.10, .335), (.16, .13, 0), (-.15, .13, 0)):
        with p.at(z=r.uniform(-4, 4), at=(x, y, z)):
            for i in range(3):
                for j in range(2): p.bottle('KioskGoods', (i - 1)*.092, (j - .5)*.092, -.03 if z == 0 else 0, .045, .33 + (.03 if z == 0 else 0), art.cell('drinks', 6), 8)
            p.box('KioskGoods', (-.142, -.096, .07 if z else .065), (.142, .096, .19), 'a9d3e6')
    return p


def make(): return [snack_rack(), balloons(), water()]


HULL = None
