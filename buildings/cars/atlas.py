"""The one pair of maps of all vehicles: colour, and occlusion + roughness + metal. All of it is computed here."""
import numpy as np
import zlib, struct

SIZE = 4096
PAD = 5
tiles = {}          # name -> (w, h, painter)


def reserve(name, w, h, painter):
    tiles.setdefault(name, (w, h, painter))
    return name


def known(name):
    if name not in tiles: reserve(name, *BASIC[name])
    return name


def layout(sizes, before=None):
    """Rows of tiles, the tallest first: name -> (x, y, w, h). before: a layout that stays as it is, the new rows go below it."""
    out = dict(before or {})
    x, y, row = 0, max((r[1] + r[3] for r in out.values()), default=0), 0
    for name, (w, h) in sorted(sizes.items(), key=lambda k: (-k[1][1], -k[1][0], k[0])):
        if name in out: continue
        if x + w > SIZE: x, y, row = 0, y + row, 0
        assert y + h <= SIZE, 'no room left on the sheet'
        out[name] = (x, y, w, h)
        x += w; row = max(row, h)
    return out


def place(rect, t):
    """Places inside a tile (0..1, v up) to places on the sheet; rect: one row (x, y, w, h) for each point."""
    x, y, w, h = rect.T
    return np.stack([(x + PAD + t[:, 0] * (w - 2 * PAD)) / SIZE, (y + PAD + (1 - t[:, 1]) * (h - 2 * PAD)) / SIZE], -1)


def noise(rng, u, v, a, b):
    """Smooth noise, a by b lumps."""
    t = rng.normal(size=(b + 2, a + 2))
    x, y = np.clip(u, 0, .99999) * a, np.clip(v, 0, .99999) * b
    i, j = x.astype(int), y.astype(int)
    s, r = x - i, y - j
    s, r = s * s * (3 - 2 * s), r * r * (3 - 2 * r)
    return (1 - r) * ((1 - s) * t[j, i] + s * t[j, i + 1]) + r * ((1 - s) * t[j + 1, i] + s * t[j + 1, i + 1])


def flat(rgb, rough, metal=0, grain=1.2, ao=255):
    def f(rng, u, v):
        n = rng.normal(size=u.shape) * grain + noise(rng, u, v, 7, 5) * grain * 1.2
        return np.array(rgb, float) + n[..., None], ao, rough + n * 1.5, metal
    return f


def coat(age):
    """Paint, to be multiplied by the game: nearly white, so the colour stays. u: nose to tail, v: height over 1.3 m."""
    def f(rng, u, v):
        c = np.full((*u.shape, 3), 252.)
        rough = np.full(u.shape, 49. if age < 1 else 76.)
        many = sum(noise(rng, u, v, 60 * 2 ** k, 14 * 2 ** k) / 1.7 ** k for k in range(4)) / 1.7
        low = noise(rng, u, v, 9, 2)
        road = np.exp(-v * 8.5) * np.clip(.80 + .22 * low + .20 * many, .05, 2)
        # Spray thrown up behind the two wheels.
        for m in (.335, .76):
            d = (u - m)
            road += .45 * np.exp(-(d / np.where(d > 0, .055, .018)) ** 2 - (v / .3) ** 2) * np.clip(.9 + .30 * many, .1, 2)
        road = np.clip(road * (.80 + .2 * age), 0, 1)
        c -= road[..., None] * [66, 80, 102]
        rough += road * 125
        film = np.clip(.5 + .35 * noise(rng, u, v, 9, 4) + .2 * noise(rng, u, v, 46, 17), 0, 1.4)
        c -= film[..., None] * [3.5, 4.5, 7]
        rough += film * 9
        spots = np.maximum(0, noise(rng, u, v, 420, 170) - 1.75)
        c -= spots[..., None] * np.array([17, 20, 25]) * np.clip(1.3 - v, .3, 1)[..., None]
        rough += spots * 40
        ends = np.clip(np.minimum(u, 1 - u) / .05 - 1, 0, 1)              # nose and tail squeeze the picture: no streaks there
        streak = np.maximum(0, noise(rng, u, v, 330, 3) - 1.25) * np.clip(v * 2, 0, 1) * ends
        c -= streak[..., None] * [5, 6, 8]
        if age >= 1:
            chalk = np.clip(.5 + .6 * noise(rng, u, v, 14, 6) + .3 * noise(rng, u, v, 60, 25), 0, 1.6)
            c -= chalk[..., None] * [9, 11, 15]; rough += chalk * 26
            rust = np.clip(noise(rng, u, v, 95, 26) + .5 * noise(rng, u, v, 300, 90) - 1.05 - 2.6 * v, 0, .5) * 2
            c = c * (1 - rust[..., None]) + rust[..., None] * np.array([124, 72, 42.]); rough = rough * (1 - rust) + rust * 225
        if age < 1:
            # Metal flakes: each point of the sheet shines a little differently.
            flake = rng.normal(size=u.shape)
            c -= np.clip(flake, 0, 3)[..., None] * 1.4; rough += flake * 2.5
        return c, 255, rough, (112 if age >= 1 else 96) * (1 - road) * (.23 if age >= 1 else 1)
    return f


def upper(rng, u, v):
    """Bonnet, roof, boot: fine dust and dried drops."""
    c = np.full((*u.shape, 3), 252.)
    dust = np.clip(.5 + .4 * noise(rng, u, v, 9, 9) + .25 * noise(rng, u, v, 40, 40), 0, 1.5)
    drops = np.maximum(0, noise(rng, u, v, 330, 330) - 1.6)
    c -= dust[..., None] * [6, 8, 11] + drops[..., None] * np.array([11, 13, 16])
    flake = rng.normal(size=u.shape)
    return c - np.clip(flake, 0, 3)[..., None] * 1.4, 255, 49 + dust * 17 + drops * 42 + flake * 2.5, 96


def lens(rgb, metal=40, rough=26, ribs=(0, 0), leds=0, panel=False):
    """Lamp plastic: a darker rim, a bright middle and the ribs or light points behind it."""
    def f(rng, u, v):
        e = np.minimum(np.minimum(u, 1 - u) * 2.2, np.minimum(v, 1 - v))
        k = .56 + .44 * np.clip(e * 7, 0, 1)
        k = k * (1 + .13 * np.sin(v * 5 - .8))
        if ribs[0]: k *= 1 + .15 * np.cos(u * ribs[0] * 6.283)
        if ribs[1]: k *= 1 + .15 * np.cos(v * ribs[1] * 6.283)
        c = np.array(rgb, float) * k[..., None]
        if leds:
            a = np.abs(v - .5) < .17
            b = np.clip(np.cos((u * leds % 1 - .5) * 3.1), 0, 1) ** 2
            c += (a * b)[..., None] * np.array([90, 38, 30])
        if panel:
            # Chambers of a tail lamp: white for reversing and amber for turning below, a bright line round the red.
            low = v < .40
            c = np.where((low & (u < .46))[..., None], np.array([196, 196, 194.]) * (k * (1 + .12 * np.cos(u * 60)))[..., None], c)
            c = np.where((low & (u > .54))[..., None], np.array([205, 92, 14.]) * (k * (1 + .12 * np.cos(u * 60)))[..., None], c)
            wall = (np.abs(v - .40) < .022) | (np.abs(u - .50) < .012) & low
            c = np.where(wall[..., None], [70, 8, 10.], c)
            ring = np.abs(np.hypot((u - .5) * 2.1, (v - .70) * 3.2) - .62) < .06
            c = np.where((ring & ~low)[..., None], c * 1.45 + 14, c)
        return c, 255, rough, metal
    return f


def oldtail(rng, u, v):
    """Tail lamp of an old car: amber, red and white fields side by side under one ribbed glass."""
    c = np.where((u < .30)[..., None], [214, 98, 16.], np.where(((u > .62) & (v < .5))[..., None], [200, 200, 196.], [164, 12, 16.]))
    k = (1 + .16 * np.cos(v * 100)) * (.75 + .25 * np.clip(np.minimum(np.minimum(u, 1 - u) * 2, np.minimum(v, 1 - v)) * 9, 0, 1))
    wall = (np.abs(u - .30) < .012) | (np.abs(u - .62) < .012) | ((np.abs(v - .5) < .02) & (u > .62))
    return np.where(wall[..., None], 40, c * k[..., None]), 255, 38, 20


def ledtail(rng, u, v):
    """Tail lamp of the last years: dark red, a bright line running round, small clear fields."""
    e = np.minimum(np.minimum(u, 1 - u) * 2.2, np.minimum(v, 1 - v))
    c = np.array([92, 6, 10.]) * (.8 + .3 * np.cos(v * 40))[..., None]
    line = (np.abs(e - .20) < .045) & (u > .16)
    c = np.where(line[..., None], [226, 40, 34.], c)
    low = (e > .30) & (v < .46)
    c = np.where((low & (u < .5))[..., None], [176, 172, 170.], c)
    c = np.where((low & (u > .53))[..., None], [190, 86, 20.], c)
    c = np.where((e < .05)[..., None], [40, 6, 8.], c)
    return c, 255, 22, 40


def busdoor(rng, u, v):
    """Door leaf of the bus: glass from the step to the lintel, a yellow pole and the far windows behind it."""
    c = np.zeros((*u.shape, 3)) + [26, 28, 30.]
    far = (v > .44) & (v < .86)
    c[far] = np.array([92, 99, 106.]); c[far & (np.abs(u - .72) < .05)] = 30
    c[(v > .30) & (v < .60) & (np.abs(u - .30) < .17)] = [42, 48, 70]
    c[np.abs(u - .55) < .028] = [176, 138, 30]
    c[(v < .06)] = 58
    c += (noise(rng, u, v, 6, 9) * 4)[..., None]
    edge = np.minimum(np.minimum(u, 1 - u) * .5, np.minimum(v, 1 - v) * 1.6) < .022
    c[edge] = 20
    return c, 255, np.where(edge, 90, 14), 24


def grid(rng, u, v):
    a, b = (u * 26) % 1, (v * 9) % 1
    bar = (a < .22) | (b < .26)
    return np.where(bar[..., None], [150, 152, 154.], [10, 10, 11.]), np.where(bar, 255, 90), np.where(bar, 60, 220), np.where(bar, 220, 0)


def housing(rng, u, v):
    """Silvered inside of a lamp with its steps."""
    k = .78 + .12 * np.cos(v * 65) * np.cos(u * 28)
    return np.array([86, 90, 96.]) * k[..., None], 200, 46, 215


def housingdark(rng, u, v):
    k = .8 + .15 * np.cos(v * 67) * np.cos(u * 37)
    return np.array([44, 45, 48.]) * k[..., None], 190, 60, 70


def honeycomb(rng, u, v):
    a, b = u * 34, v * 12
    row = np.floor(b)
    p, q = (a + .5 * (row % 2)) % 1 - .5, b % 1 - .5
    hole = (np.abs(p) + np.abs(q) * .55 < .40)
    c = np.where(hole, 8., 34.)
    return np.repeat(c[..., None], 3, -1), np.where(hole, 70, 220), np.where(hole, 230, 110), 0


def mesh(rng, u, v):
    """Black plastic mesh behind a grille, 1.24 m wide and 0.66 m high: holes of two centimetres."""
    a, b = u * 62, v * 44
    row = np.floor(b)
    p, q = (a + .5 * (row % 2)) % 1 - .5, b % 1 - .5
    hole = np.abs(p) + np.abs(q) * .55 < .40
    return np.repeat(np.where(hole, 5., 30.)[..., None], 3, -1), np.where(hole, 60, 220), np.where(hole, 235, 96), 0


def slotted(rng, u, v):
    k = (v * 9) % 1
    c = np.where(k < .45, 8., 30 + 14 * k)
    return np.repeat(c[..., None], 3, -1), np.where(k < .45, 80, 230), 120, 0


def tyre_wall(rng, u, v):
    """u round the wheel, v from the bead to the shoulder. Two rings and, twice, the name of a wind of Baku that no maker uses."""
    c = 28 + noise(rng, u, v, 40, 5) * 1.6 + rng.normal(size=u.shape) * 1.2
    dust = np.clip((v - .35) * 1.3, 0, 1) * np.clip(.6 + .35 * noise(rng, u, v, 24, 3), 0, 1.3)
    ring = sum(np.exp(-((v - m) / .012) ** 2) for m in (.17, .80, .86)) + .6 * (np.cos(u * 6.283 * 90) > .2) * (np.abs(v - .93) < .035)
    marks = np.zeros_like(c)
    for text, at, wide in (('XEZRI', .02, .22), ('TUBELESS RADIAL', .31, .15), ('XEZRI', .52, .22), ('225 55 R18', .84, .11)):
        n = len(text); m = np.abs(u - at - wide / 2) < wide / 2
        if not m.any(): continue
        big = wide / n / 1.5; high = min(.34, big * 9.6)
        i = np.nonzero(m.any(0))[0]; j = slice(i[0], i[-1] + 1)
        marks[:, j] = np.maximum(marks[:, j], write((u[:, j] - at) / big, (v[:, j] - .48 + high / 2) / high * 1.9, text, .1, 0, 1., 1.9, .26 if n < 8 else .30, .42))
    c = c + ring * 5 + marks * 17
    return c[..., None] + dust[..., None] * [26, 23, 19], 255, 163 - marks * 46, 0


def tread(rng, u, v):
    """v over the width, u along: slanted cuts between the grooves."""
    k = (u * 44 + .9 * np.abs(v - .5)) % 1
    cut = k < .17
    c = np.where(cut, 13., 40 + 5 * noise(rng, u, v, 40, 4))
    return c[..., None] + np.array([5, 4, 2]) * (~cut)[..., None], np.where(cut, 110, 255), 222, 0


def alloy(base, rough, metal, dirt):
    """Rim: v is the radius, u the way round. Brake dust gathers in the middle and in the corners."""
    def f(rng, u, v):
        d = np.clip(.62 + .16 * noise(rng, u, v, 12, 3) + .05 * noise(rng, u, v, 160, 30), 0, 1.2) * dirt * (.25 + .75 * np.exp(-((v - .40) / .30) ** 2))
        d = np.clip(d, 0, 1)[..., None]
        c = np.array(base, float) * (1 - d) + d * np.array([74, 62, 50.])
        return c + rng.normal(size=u.shape)[..., None], 255, rough + d[..., 0] * 110, metal * (1 - .8 * d[..., 0])
    return f


def mirror_glass(rng, u, v):
    s = np.clip((v - .42) * 9, 0, 1)[..., None]
    c = np.array([88, 86, 82.]) * (1 - s) + np.array([168, 188, 205.]) * s
    return c, 255, 14, 200


def paper(rng, u, v):
    c = np.full((*u.shape, 3), 226.)
    line = ((v * 13) % 1 < .42) & (u > .12) & (u < .5 + .38 * np.sin(np.floor(v * 13) * 2.1) ** 2) & (v < .82) & (v > .12)
    c[line] = 128
    c[(v > .85) & (u > .1) & (u < .62) & (v < .94)] = [70, 96, 150]
    return c, 255, 120, 0


def canvas(rng, u, v):
    c = 214 + noise(rng, u, v, 9, 5) * 5 + noise(rng, u, v, 90, 3) * 4 * (v > .5) - np.exp(-v * 9) * 46
    return c[..., None] + np.array([2, 0, -7]) - (np.exp(-v * 9))[..., None] * [0, 8, 20], 255, 128, 0


def planks(rng, u, v):
    """Four old boards one above the other, bare and grey from the weather: long grain, knots, cracks, rust round the nails."""
    n, y = np.minimum((v * 4).astype(int), 3), (v * 4) % 1
    warp = noise(rng, u, v, 9, 8) * .05
    grain = noise(rng, u, np.clip(v + warp * .10, 0, 1), 7, 150) * 9 + noise(rng, u, np.clip(v + warp * .16, 0, 1), 26, 250) * 7
    c = np.array([124, 131, 117, 128])[n] + grain + noise(rng, u, v, 5, 8) * 6
    warm = np.array([.9, 1.1, .75, 1.25])[n] + noise(rng, u, v, 6, 8) * .22
    for k in range(4):
        for a in rng.uniform(.04, .96, 3):                                       # knots
            d = np.hypot((u - a) * 26, (y - rng.uniform(.25, .75)) * 1.0) / rng.uniform(.10, .17)
            c = c - (n == k) * (np.exp(-d ** 2) * 46 + np.exp(-(d - 1.5) ** 2 * 5) * 12)
        for end in (0, 1):                                                       # cracks from both ends
            y0, l = rng.uniform(.2, .8), rng.uniform(.03, .09)
            c = c - (n == k) * 58 * (np.abs(y - y0 - warp * .5) < .022 * np.clip(1 - np.abs(u - end) / l, 0, 1))
    edge = np.minimum(y, 1 - y)
    c = c - np.exp(-edge * 26) * 40
    rust = sum(np.exp(-(((u - a) * 44) ** 2 + ((y - .42) * 1.6) ** 2) * 9) for a in np.linspace(.05, .95, 5))
    c = c - rust * 16
    return np.stack([c + 7 * warm + rust * 9, c - 3 * warm - rust * 3, c - 21 * warm - rust * 8], -1), 255 - np.exp(-edge * 30) * 90, 214 + grain * .8, 0


def slats(rng, u, v):
    k = (u * 16) % 1
    c = 208 + 9 * np.cos(k * 6.28) - 52 * (k < .06) + noise(rng, u, v, 30, 6) * 4 - np.exp(-v * 7) * 50
    return c[..., None] + np.array([1, 0, -5]), np.where(k < .06, 120, 255), 112, 20


def checker(rng, u, v):
    k = (np.floor(u * 24) + np.floor(v * 2)) % 2
    return np.where(k[..., None] > .5, [232, 230, 222.], [22, 22, 24.]), 255, 70, 0


# How see-through a tile is, of 255. The game draws window glass where this is under 77 (0.3), solid parts where it is over 229 (0.9), and
# dots for all between: so nothing lies between. Lamps are solid; 'lens' and 'clear' are thin covers that older cars still have.
OPACITY = {'windscreen': 64, 'screen': 62, 'doorglass': 74, 'sideglass': 72, 'oldglass': 72, 'smoke': 76, 'lens': 48, 'clear': 48, 'fluted': 70}
BASIC = {
    # Tinted panes: a dark mirror that lets part of the light through, so the sky shows in it and the cabin behind it.
    'windscreen': (64, 64, flat((128, 139, 140), 8, 250, .4)), 'doorglass': (64, 64, flat((104, 116, 119), 8, 250, .4)), 'oldglass': (64, 64, flat((128, 139, 140), 8, 250, .4)),
    'redbowl': (64, 64, flat((178, 13, 17), 66, 170)), 'amberbowl': (64, 64, flat((232, 122, 26), 66, 150)), 'redtube': (64, 32, flat((238, 58, 50), 50, 0, .5)),
    'lampsilver': (64, 64, flat((172, 175, 180), 74, 214)),
    'lens': (64, 64, flat((96, 102, 106), 10)), 'redlens': (128, 128, lens((150, 5, 9), 20, 14)), 'clearrib': (128, 64, lens((190, 194, 196), 60, 14, ribs=(11, 0))), 'amberlens': (128, 64, lens((214, 96, 12), 20, 16, ribs=(9, 0))),
    'screen': (64, 64, flat((65, 87, 96), 14)),
    'sideglass': (64, 64, flat((38, 59, 65), 18)),
    'smoke': (64, 64, flat((24, 35, 42), 20)),
    'clear': (64, 64, flat((176, 199, 210), 12)),
    'fluted': (128, 128, lens((198, 209, 212), 45, 12, ribs=(19, 0))),
    'optic': (64,64,flat((40,59,79),12,180)),
    'leather': (128, 128, flat((54, 49, 46), 160, 0, 4)),
    'saddle': (128, 128, flat((106, 65, 44), 162, 0, 6)),
    'cloth': (128, 128, flat((93, 99, 105), 199, 0, 9)),
    'bolster': (128, 128, flat((31, 32, 35), 156, 0, 4)),
    'caliper': (64, 64, flat((184, 31, 21), 72, 80)),
    'lcd': (64, 64, flat((60, 118, 142), 40)),

    'paint': (2048, 640, coat(0)), 'faded': (1536, 512, coat(1)), 'roof': (640, 640, upper),
    'trim': (128, 128, flat((37, 37, 39), 132)), 'clad': (128, 128, flat((47, 48, 50), 166)), 'rubber': (64, 64, flat((20, 20, 21), 170)),
    'gap': (64, 64, flat((9, 9, 10), 215, ao=90)), 'under': (64, 64, flat((23, 22, 21), 225, ao=130)),
    'piano': (64, 64, flat((16, 16, 18), 26, 0, .4)), 'chrome': (64, 64, flat((222, 224, 226), 30, 245, .8)),
    'satin': (64, 64, flat((168, 171, 174), 92, 200)), 'steel': (64, 64, flat((96, 96, 97), 120, 150)),
    'reflector': (64, 64, flat((236, 238, 241), 20, 250, .5)), 'bulb': (64, 64, flat((246, 246, 240), 40, 0, .5)),
    'housing': (64, 64, housing), 'housingdark': (64, 64, housingdark), 'eye': (64, 64, flat((58, 68, 84), 8, 120, .5)),
    'red': (128, 64, lens((168, 10, 14))), 'redribs': (128, 64, lens((158, 12, 14), ribs=(16, 0))), 'redled': (256, 32, lens((150, 6, 12), leds=26)),
    'tail': (256, 128, lens((166, 10, 14), panel=True)),
    'tailold': (256, 128, oldtail), 'ledtail': (256, 128, ledtail), 'busdoor': (192, 448, busdoor), 'grid': (256, 128, grid),
    'amber': (128, 64, lens((226, 112, 18), ribs=(13, 0))), 'white': (128, 64, lens((136, 143, 150), 190, 16, ribs=(5, 0))),
    'ribbed': (128, 128, lens((205, 211, 214), 130, 30, ribs=(15, 3))), 'drl': (64, 32, flat((244, 247, 250), 40, 0, .5)),
    'honeycomb': (512, 192, honeycomb), 'slotted': (128, 192, slotted), 'tyre': (2048, 128, tyre_wall), 'tread': (1024, 64, tread),
    'alloy': (512, 96, alloy((195, 199, 203), 55, 226, .29)), 'alloydark': (512, 96, alloy((62, 65, 69), 60, 190, .26)),
    'steelrim': (512, 96, alloy((176, 178, 181), 103, 153, .56)), 'blackrim': (256, 64, alloy((38, 38, 40), 150, 20, .5)), 'barrel': (256, 48, alloy((92, 93, 95), 120, 120, .95)),
    'disc': (64, 64, flat((120, 118, 114), 110, 190)), 'mirror': (64, 64, mirror_glass), 'paper': (64, 96, paper),
    'canvas': (384, 256, canvas), 'slats': (512, 192, slats), 'checker': (192, 16, checker), 'yellow': (64, 64, flat((236, 178, 20), 96)),
    'wood': (64, 64, flat((122, 96, 68), 205, 0, 5)), 'glassrim': (64, 64, flat((14, 15, 17), 60, 0, .4)),
    # Faces of lamps: they mirror the sky as a cover would.
    'lampblack': (64, 64, flat((15, 16, 19), 13, 0, .3)), 'redglass': (64, 64, flat((108, 4, 9), 13, 0, .3)),
    'amberdark': (128, 64, lens((158, 58, 8), 0, 14, ribs=(7, 0))), 'clearsmoke': (128, 64, lens((112, 117, 120), 30, 14, ribs=(7, 0))),
    'mesh': (992, 352, mesh), 'bezel': (64, 64, flat((126, 129, 132), 84, 150, .5)), 'glassball': (64, 64, flat((58, 62, 66), 9, 150, .4)), 'dayoff': (64, 32, flat((196, 200, 203), 46, 0, .4)),
    'planks': (1024, 256, planks), 'slate': (64, 64, flat((86, 89, 93), 74, 190, .8)), 'clearroom': (64, 64, flat((196, 199, 202), 52, 215)),
    'bluesign': (64, 64, flat((24, 66, 150), 90)), 'whitepart': (64, 64, flat((232, 232, 228), 84)),
}


# --- number plates -------------------------------------------------------------------------------------------------
def _arc(cx, cy, rx, ry, a, b, n=14):
    t = np.radians(np.linspace(a, b, n))
    return [(cx + rx * np.cos(q), cy + ry * np.sin(q)) for q in t]


# Strokes in a box 1 wide and 2 high.
GLYPH = {
    '0': [_arc(.5, 1.5, .5, .5, 0, 180) + _arc(.5, .5, .5, .5, 180, 360) + [(1, 1.5)]],
    '1': [[(.12, 1.52), (.62, 2), (.62, 0)]],
    '2': [_arc(.5, 1.5, .5, .5, 172, -28) + [(0, 0), (1, 0)]],
    '3': [_arc(.5, 1.53, .46, .47, 165, -90) , _arc(.5, .53, .5, .53, 90, -165)],
    '4': [[(.72, 0), (.72, 1.0)], [(.55, 2), (0, .5), (1, .5)]],
    '5': [[(.92, 2), (.14, 2), (.06, 1.08)] + _arc(.5, .62, .5, .62, 118, -160)],
    '6': [_arc(.5, .6, .5, .6, 0, 360, 24), [(.02, .72), (.62, 2)]],
    '7': [[(0, 2), (1, 2), (.36, 0)]],
    '8': [_arc(.5, 1.52, .44, .48, 0, 360, 24), _arc(.5, .53, .5, .53, 0, 360, 24)],
    '9': [_arc(.5, 1.4, .5, .6, 0, 360, 24), [(.98, 1.28), (.38, 0)]],
    'A': [[(0, 0), (.5, 2), (1, 0)], [(.16, .6), (.84, .6)]],
    'B': [[(0, 0), (0, 2), (.5, 2)] + _arc(.5, 1.52, .42, .48, 90, -90) + [(0, 1.04)], [(.5, 1.04)] + _arc(.5, .52, .5, .52, 90, -90) + [(0, 0)]],
    'C': [_arc(.5, 1.5, .5, .5, 10, 180) + _arc(.5, .5, .5, .5, 180, 350)],
    'D': [[(0, 0), (0, 2), (.4, 2)] + _arc(.4, 1.4, .6, .6, 90, 0) + _arc(.4, .6, .6, .6, 0, -90) + [(0, 0)]],
    'G': [_arc(.5, 1.5, .5, .5, 10, 180) + _arc(.5, .5, .5, .5, 180, 360) + [(1, .95), (.55, .95)]],
    'E': [[(.95, 2), (0, 2), (0, 0), (.95, 0)], [(0, 1.04), (.8, 1.04)]],
    'F': [[(.95, 2), (0, 2), (0, 0)], [(0, 1.02), (.8, 1.02)]],
    'H': [[(0, 0), (0, 2)], [(1, 0), (1, 2)], [(0, 1.03), (1, 1.03)]],
    'K': [[(0, 0), (0, 2)], [(1, 2), (0, .85)], [(.36, 1.25), (1, 0)]],
    'L': [[(0, 2), (0, 0), (.92, 0)]],
    'M': [[(0, 0), (0, 2), (.55, .8), (1.1, 2), (1.1, 0)]],
    'N': [[(0, 0), (0, 2), (1, 0), (1, 2)]],
    'P': [[(0, 0), (0, 2), (.5, 2)] + _arc(.5, 1.47, .5, .53, 90, -90) + [(0, .94)]],
    'R': [[(0, 0), (0, 2), (.5, 2)] + _arc(.5, 1.47, .5, .53, 90, -90) + [(0, .94)], [(.48, .94), (1, 0)]],
    'S': [_arc(.5, 1.52, .47, .48, 20, 270) + _arc(.5, .52, .5, .52, 90, -160)],
    'T': [[(0, 2), (1, 2)], [(.5, 2), (.5, 0)]],
    'U': [[(0, 2), (0, .5)] + _arc(.5, .5, .5, .5, 180, 360) + [(1, 2)]],
    'V': [[(0, 2), (.5, 0), (1, 2)]],
    'W': [[(0, 2), (.24, 0), (.48, 1.3), (.72, 0), (.96, 2)]],
    'X': [[(0, 0), (1, 2)], [(0, 2), (1, 0)]],
    'Y': [[(0, 2), (.5, 1), (1, 2)], [(.5, 1), (.5, 0)]],
    'Z': [[(0, 2), (1, 2), (0, 0), (1, 0)]],
    '-': [[(.1, 1), (.75, 1)]], ' ': [],
}


GLYPH['O'] = GLYPH['0']
GLYPH['Q'] = GLYPH['0'] + [[(.6, .5), (1.05, -.05)]]
GLYPH['I'] = [[(.3, 0), (.3, 2)]]


def write(px, py, text, x, y, wide, high, thick, gap):
    """How much ink lies at (px, py), in the units of the plate; x is the left edge."""
    ink = np.zeros(px.shape)
    soft = px[0, -9] - px[0, -10]
    for ch in text:
        w = wide * (.62 if ch in '-1' else 1.0)
        for st in GLYPH[ch]:
            p = np.array(st, float) * [wide, high / 2] + [x, y]
            for a, b in zip(p, p[1:]):
                if max(px.min() - max(a[0], b[0]), min(a[0], b[0]) - px.max()) > thick: continue
                d = b - a
                t = np.clip(((px - a[0]) * d[0] + (py - a[1]) * d[1]) / max(d @ d, 1e-12), 0, 1)
                r = np.hypot(px - a[0] - t * d[0], py - a[1] - t * d[1])
                ink = np.maximum(ink, np.clip((thick / 2 - r) / soft + .5, 0, 1))
        x += w + gap
    return ink


def plate(text):
    """Azerbaijan since 2011, 520 x 112 mm: flag over the framed AZ on the left, then region, letters and digits.
    10 is Baku. Real plates have no I, Q or W, so one of our two letters is Q or W and no plate belongs to anybody."""
    a, b, c = text.split('-')

    def f(rng, u, v):
        x, y = u * 520, v * 112
        col = np.full((*u.shape, 3), 233.)
        edge = np.minimum(np.minimum(x, 520 - x), np.minimum(y, 112 - y))
        col[(edge > 2.2) & (edge < 5)] = 26
        fl = (x > 21) & (x < 65) & (y > 72) & (y < 94)
        band = np.clip(((y - 72) / 22 * 3).astype(int), 0, 2)
        col[fl] = np.array([[32, 128, 74], [206, 32, 46], [0, 116, 190.]])[band[fl]]
        moon = (np.hypot(x - 41, y - 83) < 3.2) & (np.hypot(x - 42.2, y - 83) > 2.5) | (np.hypot(x - 46.5, y - 83) < 1.3)
        col[moon] = 240
        bx, by = np.abs(x - 44) - 24, np.abs(y - 42) - 17
        d = np.hypot(np.maximum(bx, 0), np.maximum(by, 0)) + np.minimum(np.maximum(bx, by), 0) - 5
        col[np.abs(d) < 1.1] = 176
        az = write(x, y, 'AZ', 24, 30, 15, 24, 3.4, 9)
        col = col * (1 - az[..., None]) + az[..., None] * 26
        ink = write(x, y, a, 95, 23, 34, 66, 10.5, 18)
        ink = np.maximum(ink, write(x, y, '-', 195, 23, 18, 66, 9, 0))
        ink = np.maximum(ink, write(x, y, b, 224, 23, 34, 66, 10.5, 17))
        ink = np.maximum(ink, write(x, y, '-', 322, 23, 18, 66, 9, 0))
        ink = np.maximum(ink, write(x, y, c, 351, 23, 34, 66, 10.5, 18))
        col = col * (1 - ink[..., None]) + ink[..., None] * 20
        dirt = np.clip(.3 + .3 * noise(rng, u, v, 9, 3) + .5 * np.exp(-v * 5), 0, 1)
        col -= dirt[..., None] * [20, 24, 32] * (col.mean(-1) > 60)[..., None]
        return col, 255, 90 + dirt * 60, 8
    return f


def words(text, ink, ground, high=.62, dots=0, glow=0):
    """A sign: letters across the whole tile, or points of light."""
    def f(rng, u, v):
        W = len(text) * 1.45
        x, y = u * W, v
        k = write(x, y, text, .30, .5 - high / 2, .80, high, .15, .62)
        if dots:
            a, b = (u * dots) % 1 - .5, (v * dots * u.shape[0] / u.shape[1]) % 1 - .5
            k = k * (np.hypot(a, b) < .42)
        c = np.array(ground, float) * (1 - k[..., None]) + np.array(ink, float) * k[..., None]
        return c, 255, 80, 0
    return f


BASIC.update({'taxi': (192, 48, words('TAXI', (20, 20, 22), (236, 178, 20))), 'cabsign': (192, 48, words('TAXI', (30, 22, 10), (240, 150, 30))),
              'route': (512, 72, words('00 BAKI', (255, 170, 40), (14, 14, 15), .66, 110))})


# --- the sheets ---------------------------------------------------------------------------------------------------
def png(a):
    h, w, channels = a.shape
    def chunk(k, d): return struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    # Rows as differences to the row above: smooth pictures pack much smaller.
    up = np.vstack([a[:1], a[1:] - a[:-1]])
    rows = np.empty((h, 1 + w * channels), np.uint8)
    rows[:, 0] = 2; rows[0, 0] = 0
    rows[:, 1:] = up.reshape(h, -1)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>II', w, h) + bytes([8, 6 if channels == 4 else 2, 0, 0, 0]))
            + chunk(b'IDAT', zlib.compress(rows.tobytes(), 6)) + chunk(b'IEND', b''))


def paint(name):
    """One tile: colour and occlusion-roughness-metal."""
    w, h, painter = tiles[name]
    rng = np.random.default_rng(zlib.crc32(name.encode()))
    j, i = np.mgrid[0:h, 0:w]
    u = np.clip((i + .5 - PAD) / (w - 2 * PAD), 0, 1); v = np.clip(1 - (j + .5 - PAD) / (h - 2 * PAD), 0, 1)
    c, *orm = painter(rng, u, v)
    f = lambda q: np.clip(np.round(q), 0, 255).astype(np.uint8)
    return f(np.broadcast_to(c, (h, w, 3))), np.stack([f(np.broadcast_to(q, (h, w))) for q in orm], -1)


def sheets(places, ready):
    """The two whole sheets; ready: tiles painted already."""
    base = np.full((SIZE, SIZE, 4), 128, np.uint8)
    base[:, :, 3] = 255
    orm = np.empty((SIZE, SIZE, 3), np.uint8); orm[...] = [255, 160, 0]
    for name, (x, y, w, h) in places.items():
        a, b = ready[name] if name in ready else paint(name)
        base[y:y + h, x:x + w, 3] = OPACITY.get(name, 255)
        base[y:y + h, x:x + w, :3], orm[y:y + h, x:x + w] = a, b
    return base, orm
