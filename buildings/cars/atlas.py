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
        rough = np.full(u.shape, 27. if age < 1 else 92.)
        road = np.exp(-v * 7.5) * np.clip(1 + .5 * noise(rng, u, v, 24, 5) + .25 * noise(rng, u, v, 120, 24), .1, 2)
        # Spray thrown up behind the two wheels.
        for m in (.335, .76):
            d = (u - m)
            road += .62 * np.exp(-(d / np.where(d > 0, .055, .018)) ** 2 - (v / .3) ** 2) * np.clip(1 + .5 * noise(rng, u, v, 70, 16), .2, 2)
        road = np.clip(road * (.80 + .2 * age), 0, 1)
        c -= road[..., None] * [66, 80, 102]
        rough += road * 125
        film = np.clip(.5 + .35 * noise(rng, u, v, 9, 4) + .2 * noise(rng, u, v, 46, 17), 0, 1.4)
        c -= film[..., None] * [3.5, 4.5, 7]
        rough += film * 9
        spots = np.maximum(0, noise(rng, u, v, 420, 170) - 1.75)
        c -= spots[..., None] * np.array([26, 30, 36]) * np.clip(1.3 - v, .3, 1)[..., None]
        rough += spots * 40
        streak = np.maximum(0, noise(rng, u, v, 330, 3) - 1.25) * np.clip(v * 2, 0, 1)
        c -= streak[..., None] * [5, 6, 8]
        if age >= 1:
            chalk = np.clip(.5 + .6 * noise(rng, u, v, 14, 6) + .3 * noise(rng, u, v, 60, 25), 0, 1.6)
            c -= chalk[..., None] * [9, 11, 15]; rough += chalk * 26
            rust = np.clip(noise(rng, u, v, 95, 26) + .5 * noise(rng, u, v, 300, 90) - 1.05 - 2.6 * v, 0, .5) * 2
            c = c * (1 - rust[..., None]) + rust[..., None] * np.array([124, 72, 42.]); rough = rough * (1 - rust) + rust * 225
        return c, 255, rough, 52 * (1 - road) * (.45 if age >= 1 else 1)
    return f


def upper(rng, u, v):
    """Bonnet, roof, boot: fine dust and dried drops."""
    c = np.full((*u.shape, 3), 252.)
    dust = np.clip(.5 + .4 * noise(rng, u, v, 9, 9) + .25 * noise(rng, u, v, 40, 40), 0, 1.5)
    drops = np.maximum(0, noise(rng, u, v, 330, 330) - 1.6)
    c -= dust[..., None] * [6, 8, 11] + drops[..., None] * np.array([11, 13, 16])
    return c, 255, 27 + dust * 17 + drops * 42, 52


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
    k = .78 + .22 * np.cos(v * 34) + .10 * np.cos(u * 23)
    return np.array([150, 154, 160.]) * k[..., None], 200, 46, 215


def housingdark(rng, u, v):
    k = 1 + .3 * np.cos(v * 34)
    return np.array([44, 45, 48.]) * k[..., None], 190, 60, 70


def honeycomb(rng, u, v):
    a, b = u * 34, v * 12
    row = np.floor(b)
    p, q = (a + .5 * (row % 2)) % 1 - .5, b % 1 - .5
    hole = (np.abs(p) + np.abs(q) * .55 < .40)
    c = np.where(hole, 8., 34.)
    return np.repeat(c[..., None], 3, -1), np.where(hole, 70, 220), np.where(hole, 230, 110), 0


def slotted(rng, u, v):
    k = (v * 9) % 1
    c = np.where(k < .45, 8., 30 + 14 * k)
    return np.repeat(c[..., None], 3, -1), np.where(k < .45, 80, 230), 120, 0


def tyre_wall(rng, u, v):
    """u round the wheel, v from the bead to the shoulder. Raised signs that spell nothing."""
    c = 33 + noise(rng, u, v, 40, 5) * 1.6 + rng.normal(size=u.shape) * 1.2
    dust = np.clip((v - .35) * 1.3, 0, 1) * np.clip(.6 + .35 * noise(rng, u, v, 24, 3), 0, 1.3)
    rib = np.cos(v * 95) * (np.abs(v - .82) < .1)
    marks = np.zeros_like(c)
    for k, m in ((.07, .17), (.57, .67)):
        w = (u > k) & (u < m) & (np.abs(v - .52) < .13)
        a = (u - k) / (m - k) * 9
        marks += w * ((a % 1 < .23) | ((np.abs((v - .52) / .13) > .72) & (a % 1 < .75)) | ((np.floor(a) % 3 == 1) & (np.abs(v - .52) < .025) & (a % 1 < .7)))
    c = c + rib * 4 + marks * 13
    return c[..., None] + dust[..., None] * [34, 30, 24], 255, 205 - marks * 22, 0


def tread(rng, u, v):
    """v over the width, u along: slanted cuts between the grooves."""
    k = (u * 44 + .9 * np.abs(v - .5)) % 1
    cut = k < .17
    c = np.where(cut, 13., 40 + 5 * noise(rng, u, v, 40, 4))
    return c[..., None] + np.array([5, 4, 2]) * (~cut)[..., None], np.where(cut, 110, 255), 222, 0


def alloy(base, rough, metal, dirt):
    """Rim: v is the radius, u the way round. Brake dust gathers in the middle and in the corners."""
    def f(rng, u, v):
        d = np.clip(.55 + .35 * noise(rng, u, v, 30, 6) + .2 * noise(rng, u, v, 160, 30), 0, 1.2) * dirt * (.4 + .6 * np.exp(-((v - .55) / .35) ** 2))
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


def slats(rng, u, v):
    k = (u * 16) % 1
    c = 208 + 9 * np.cos(k * 6.28) - 52 * (k < .06) + noise(rng, u, v, 30, 6) * 4 - np.exp(-v * 7) * 50
    return c[..., None] + np.array([1, 0, -5]), np.where(k < .06, 120, 255), 112, 20


def checker(rng, u, v):
    k = (np.floor(u * 24) + np.floor(v * 2)) % 2
    return np.where(k[..., None] > .5, [232, 230, 222.], [22, 22, 24.]), 255, 70, 0


BASIC = {
    'paint': (2048, 640, coat(0)), 'faded': (1536, 512, coat(1)), 'roof': (640, 640, upper),
    'trim': (128, 128, flat((37, 37, 39), 132)), 'clad': (128, 128, flat((60, 61, 63), 158)), 'rubber': (64, 64, flat((20, 20, 21), 170)),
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
    'honeycomb': (512, 192, honeycomb), 'slotted': (128, 192, slotted), 'tyre': (1024, 96, tyre_wall), 'tread': (1024, 64, tread),
    'alloy': (512, 96, alloy((186, 189, 192), 76, 205, .55)), 'alloydark': (512, 96, alloy((78, 80, 84), 84, 170, .4)),
    'steelrim': (512, 96, alloy((150, 152, 153), 128, 90, .75)), 'blackrim': (256, 64, alloy((38, 38, 40), 150, 20, .5)), 'barrel': (256, 48, alloy((92, 93, 95), 120, 120, .95)),
    'disc': (64, 64, flat((120, 118, 114), 110, 190)), 'mirror': (64, 64, mirror_glass), 'paper': (64, 96, paper),
    'canvas': (384, 256, canvas), 'slats': (512, 192, slats), 'checker': (192, 16, checker), 'yellow': (64, 64, flat((236, 178, 20), 96)),
    'wood': (64, 64, flat((122, 96, 68), 205, 0, 5)), 'glassrim': (64, 64, flat((14, 15, 17), 60, 0, .4)),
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


# --- windows: the cabin behind them -------------------------------------------------------------------------------
class Cabin:
    """What one sees through a pane, worked out by looking from the driver's eye through every point of it."""
    def __init__(self, rows=(-.1, .85), belt=.95, roof=1.42, half=.72, dash=-.75, back=1.35, seat=(62, 60, 58), open_side=None,
                 wheel=(.36, -.52), fill=0, tail=.75):
        self.rows, self.belt, self.roof, self.half, self.dash, self.back = rows, belt, roof, half, dash, back
        self.seat, self.open, self.wheel, self.fill, self.tail = np.array(seat, float), open_side, wheel, fill, tail

    def parts(self):
        out = []
        b, w = self.belt, self.half
        for i, y in enumerate(self.rows):
            xs = (-.36, .36) if i == 0 else (-.40, 0, .40)
            hw = .235 if i == 0 else .215
            for x in xs:
                x = x * w / .72
                out.append(('box', (x, y + .06, b - .22), (hw, .06, .33), .22, .07, 1))        # back rest, leaning
                out.append(('box', (x, y + .155, b + .20), (.125, .045, .085), .2, .045, 1.1))  # head rest
                out.append(('box', (x, y - .22, b - .50), (hw, .26, .08), 0, .07, 1))
        out.append(('box', (0, self.dash, b - .20), (w - .02, .20, .19), -.12, .07, .45))
        out.append(('ring', (self.wheel[0], self.wheel[1], b - .075), .185, .017, .42, .28))
        out.append(('box', (self.wheel[0], self.wheel[1] - .02, b - .10), (.06, .03, .045), .42, .03, .3))
        out.append(('box', (0, self.dash + .24, self.roof - .15), (.115, .018, .035), .1, .015, .3))
        return out

    @staticmethod
    def dist(p, k):
        if k[0] == 'box':
            _, c, h, t, r, _ = k
            q = p - c
            y, z = q[:, 1] * np.cos(t) - q[:, 2] * np.sin(t), q[:, 1] * np.sin(t) + q[:, 2] * np.cos(t)
            a = np.stack([np.abs(q[:, 0]) - h[0] + r, np.abs(y) - h[1] + r, np.abs(z) - h[2] + r], -1)
            return np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - r
        _, c, R, r, t, _ = k
        q = p - c
        # The ring stands across the car and leans forward.
        n = q[:, 1] * np.cos(t) + q[:, 2] * np.sin(t)
        a = np.hypot(q[:, 0], -q[:, 1] * np.sin(t) + q[:, 2] * np.cos(t))
        ring = np.hypot(a - R, n) - r
        spoke = np.maximum(np.maximum(np.abs(n) - .012, np.minimum(np.abs(q[:, 2] + .01) - .022, np.abs(q[:, 0]) - .02)), a - R)
        return np.minimum(ring, spoke)

    def look(self, P, eye, tint=1.):
        """Colour (0..255) at points P of a pane seen from eye."""
        shape = P.shape[:-1]
        P = P.reshape(-1, 3)
        D = P - eye
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        parts = self.parts()
        w, b, top = self.half, self.belt, self.roof
        # Walls of the cabin: how far until the ray leaves it.
        lean = .30
        planes = [((1, 0, lean), w + .02 + lean * b), ((-1, 0, lean), w + .02 + lean * b), ((0, 0, 1), top - .01), ((0, 0, -1), -.25),
                  ((0, 1, self.tail), self.back + self.tail * b), ((0, -1, 1.2), -self.dash + .34 + 1.2 * b)]
        far, which = np.full(len(P), 99.), np.zeros(len(P), int)
        for i, (n, d) in enumerate(planes):
            n = np.array(n)
            q = D @ n
            t = np.where(q > 1e-6, (d - P @ n) / np.where(q > 1e-6, q, 1), 99.)
            t = np.where(t < .02, 99., t)
            which = np.where(t < far, i, which); far = np.minimum(far, t)
        t, hit = np.full(len(P), .012), np.full(len(P), -1)
        live = np.arange(len(P))
        for _ in range(44):
            q = P[live] + D[live] * t[live, None]
            ds = np.stack([self.dist(q, k) for k in parts], -1)
            m = ds.min(1)
            h = m < .004
            hit[live[h]] = ds[h].argmin(1)
            t[live] += np.maximum(m, .003)
            live = live[~h & (t[live] < far[live])]
            if not len(live): break
        E = P + D * np.minimum(t, far)[:, None]
        col = np.zeros((len(P), 3))
        # Through the far panes one sees the street in daylight.
        x, y, z = E.T
        side = which < 2
        low, high = b + .035, top - .085
        gate = np.zeros(len(P), bool)
        if self.open:
            for y0, y1, y2, y3 in self.open:     # foot front, head front, head rear, foot rear
                k = np.clip((z - low) / (high - low), 0, 1)
                gate |= side & (z > low) & (z < high) & (y > y0 + (y1 - y0) * k) & (y < y3 + (y2 - y3) * k)
        gate |= (which == 5) & (z > b + .02) & (z < top - .06) & (np.abs(x) < w - .1)
        gate |= (which == 4) & (z > b + .05) & (z < top - .06) & (np.abs(x) < w - .16) & (self.fill == 0)
        k = np.clip((z - b) / (top - b) + 2.2 * D[:, 2], 0, 1)[:, None]
        street = np.array([84, 82, 78.]) * (1 - k) + np.array([128, 140, 152.]) * k
        n = np.sin(y * 9.1 + x * 5) * np.sin(z * 7 + y * 3.3)
        street = street * (1 + .10 * n[:, None])
        wall = np.where((which == 2)[:, None], [104, 102, 98.], [48, 47, 46.])
        wall = wall * (.7 + .3 * np.clip((z - b + .3) / .7, 0, 1))[:, None]
        col = np.where(gate[:, None], street, wall)
        j = np.nonzero(hit >= 0)[0]
        if len(j):
            q = E[j]
            g = np.zeros_like(q)
            d0 = np.stack([self.dist(q, k) for k in parts], -1).min(1)
            for i in range(3):
                e = np.zeros(3); e[i] = .006
                g[:, i] = np.stack([self.dist(q + e, k) for k in parts], -1).min(1) - d0
            g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
            lit = .34 + .40 * np.clip(g[:, 2], 0, 1) + .38 * np.abs(g[:, 0]) + .20 * np.clip(-g[:, 1], 0, 1)
            lit *= .45 + .55 * np.clip((q[:, 2] - b + .45) / .6, 0, 1)
            shade = np.array([k[-1] for k in parts])[hit[j]]
            col[j] = self.seat * (shade * lit * 1.75)[:, None]
        # The pane itself: a little grey-green film over all.
        col = col * np.array([.60, .635, .62]) * tint + np.array([7, 9, 9.])
        return np.clip(col, 0, 255).reshape(*shape, 3)


def pane(cabin, box, axis, eye, depth, tint=1., dust=1., papers=(), band=False):
    """Painter for a window. box: (a0, a1, z0, z1) of the drawing; axis 1: seen from the side, 0: from the front or back.
    depth(a, z) gives the third coordinate."""
    a0, a1, z0, z1 = box

    def f(rng, u, v):
        a, z = a0 + (a1 - a0) * u, z0 + (z1 - z0) * v
        coarse = len(cabin.parts()) > 40
        if coarse: a, z = a[::2, ::2], z[::2, ::2]
        d = depth(a, z)
        P = np.stack([a, d, z] if axis == 0 else [d, a, z], -1)
        c = cabin.look(P, np.asarray(eye, float), tint)
        if coarse:
            # Worked out at half size and drawn out softly.
            for ax in (0, 1):
                n = u.shape[ax]; t = np.clip((np.arange(n) - .5) / 2, 0, c.shape[ax] - 1); i = t.astype(int); j = np.minimum(i + 1, c.shape[ax] - 1)
                f = (t - i).reshape([-1, 1, 1] if ax == 0 else [1, -1, 1]); c = np.take(c, i, ax) * (1 - f) + np.take(c, j, ax) * f
            a, z = a0 + (a1 - a0) * u, z0 + (z1 - z0) * v
        for (pa, pz, pw, ph, rgb) in papers:
            m = (np.abs(a - pa) < pw / 2) & (np.abs(z - pz) < ph / 2)
            ln = ((z - pz) / ph * 9 % 1 < .4) & (np.abs(a - pa) < pw * .36) & (np.abs(z - pz) < ph * .38)
            c[m] = np.array(rgb, float); c[m & ln] = np.array(rgb, float) * .62
        if band:
            k = np.clip((v - .86) / .1, 0, 1)[..., None]
            c = c * (1 - .72 * k)
        film = np.clip(.5 + .4 * noise(rng, u, v, 14, 6) + .25 * noise(rng, u, v, 70, 30), 0, 1.5) * dust
        film = film + dust * 1.0 * np.exp(-v * 11)
        c = c + film[..., None] * [6.5, 6, 5]
        return c, 255, 9 + film * 13, 26
    return f


# --- the sheets ---------------------------------------------------------------------------------------------------
def png(a):
    h, w = a.shape[:2]
    def chunk(k, d): return struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    # Rows as differences to the row above: smooth pictures pack much smaller.
    up = np.vstack([a[:1], a[1:] - a[:-1]])
    rows = np.empty((h, 1 + w * 3), np.uint8)
    rows[:, 0] = 2; rows[0, 0] = 0
    rows[:, 1:] = up.reshape(h, -1)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>II', w, h) + bytes([8, 2, 0, 0, 0]))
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
    base = np.full((SIZE, SIZE, 3), 128, np.uint8)
    orm = np.zeros_like(base); orm[...] = [255, 160, 0]
    for name, (x, y, w, h) in places.items():
        a, b = ready[name] if name in ready else paint(name)
        base[y:y + h, x:x + w], orm[y:y + h, x:x + w] = a, b
    return base, orm
