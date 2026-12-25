"""What fills the yards of Baku: tin garages, washing lines, a playground, the domino table, garden fence, gas pipe, transformer house.
Metres, front = -Y, up = +Z, zero on the ground. One mesh for each piece, all at the origin. The pictures are painted here too, from numbers only."""
from math import cos, sin, pi, tau, radians
from pathlib import Path
import json, random
import bpy
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parent
N, PX, EDGE = 2048, .005, 8
dice, luck = np.random.default_rng(11), random.Random(4)
YELLOW, BLUE, RED, GREEN, WHITE = 'c2a052', '5a7f9b', 'a3554a', '64866d', 'd0ccc0'
GAS, IRON, STEEL, RUBBER, PLAIN = 'cba545', '3a3c3d', '8b8f8e', '2b2b2b', 'ffffff'
STONE = 'f0eadc'


def srgb(c): return np.array([v / 255 for v in bytes.fromhex(c)])
def linear(c): return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb(c))
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# --- Pictures. A field of noise that repeats, and patches that look into it.
def noise(n, cells):
    a, t = dice.random((cells, cells)), np.arange(n) * cells / n
    i, f = t.astype(int), t % 1
    f, j = f * f * (3 - 2 * f), (i + 1) % cells
    rows = a[i] * (1 - f)[:, None] + a[j] * f[:, None]
    return rows[:, i] * (1 - f) + rows[:, j] * f


def cloud(n, first, octaves=5):
    out = sum(noise(n, first * 2 ** k) * .5 ** k for k in range(octaves))
    return (out - out.min()) / (out.max() - out.min())


class Sheet:
    """One picture with named patches. Row 0 is the lowest one, so a patch stands like the thing itself."""
    def __init__(self, name):
        self.name, self.rgb, self.high, self.at = name, np.full((N, N, 3), .5), np.zeros((N, N)), {}

    def patch(self, name, x, y, wide, tall, paint, px=PX):
        w, h = round(wide / px), round(tall / px)
        assert x >= EDGE and y >= EDGE and x + w + EDGE <= N and y + h + EDGE <= N, (name, x + w, y + h)
        for other, (a, b, c, d, *_) in self.at.items(): assert x >= a + c + 8 or a >= x + w + 8 or y >= b + d + 8 or b >= y + h + 8, (name, other)
        self.at[name] = (x, y, w, h, wide, tall)
        Y, X = (np.mgrid[0:h, 0:w] + .5) * px
        rgb, high = paint(X, Y, lambda f, dx=0, dy=0: np.roll(f, (dy - y * 3, dx - x), (0, 1))[:h, :w])
        self.rgb[y - EDGE:y + h + EDGE, x - EDGE:x + w + EDGE] = np.pad(rgb, ((EDGE, EDGE), (EDGE, EDGE), (0, 0)), 'edge')
        self.high[y - EDGE:y + h + EDGE, x - EDGE:x + w + EDGE] = np.pad(np.broadcast_to(high, (h, w)), EDGE, 'edge')

    def uv(self, name, a, b):
        x, y, w, h, wide, tall = self.at[name]
        return (x + min(max(a / wide, 0), 1) * w) / N, (y + min(max(b / tall, 0), 1) * h) / N


def image(name, rgb, data=False):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, w, h)
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.dstack([rgb.clip(0, 1), np.ones((h, w))]).astype('f4').ravel())
    im.pack()
    return im


def bumps(high):
    dy, dx = np.gradient(high, PX)
    n = np.dstack([-dx, -dy, np.ones_like(high)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def near(x, at, w): return np.exp(-((x - at) / w) ** 2)


def garage_front(paint, fade, rust, grid):
    def f(X, Y, look):
        big, fine, run = look(BIG), look(FINE, 300), look(RUNS)
        c = mix(np.ones(X.shape + (3,)) * srgb(paint), srgb(fade), .75 * step(.35, .8, big) * step(0, 1.6, Y))
        c *= (.92 + .16 * look(BIG, 700) + .05 * (look(GRIT) - .5))[..., None]
        c[(X > 1.65) & (X < 3.2)] *= .94
        # Rust eats up from the ground, sits along welds and runs down from hinges and the lock.
        weld = near(Y, 1.24, .02) + near(X, .10, .02) + near(X, 3.20, .02) + near(X, 1.65, .05) + near(Y, 2.16, .03)
        foot = 1 - step(.02, .55, Y)
        runs = near(X, 1.65, .16) * step(.2, 1.1, Y) * (Y < 1.2) + sum(near(X, x, .07) * step(z - .8, z, Y) * (Y < z) for x in (.13, 3.17) for z in (.45, 1.15, 1.9))
        m = step(.59, .70, .55 * fine + .28 * big + .10 * run * step(.8, 2.2, Y) + .30 * foot + .13 * np.minimum(weld, 1) + .17 * runs * run + rust)
        c = mix(c, srgb('6e4128') * (.7 + .6 * look(FINE, 40, 90))[..., None], m)
        c = mix(c, srgb('5c3a26'), .30 * runs * run)
        c = mix(c, srgb('8f8572'), .55 * (1 - step(0, .32, Y + .18 * (big - .5))))
        c *= (1 - .20 * step(.45, .9, run) * step(.1, 1.9, Y) + .12 * step(.55, .1, run) * step(2.2, .6, Y))[..., None]
        gap = np.minimum(1, near(X, 1.65, .008) + near(X, .095, .007) + near(X, 3.205, .007) + near(Y, .055, .008) + near(Y, 2.155, .008))
        c *= (1 - .75 * gap - .16 * near(Y, 2.12, .06))[..., None]
        high = .004 * (big - .5) + .0025 * look(FINE) - .003 * near(Y, 1.24, .008) - .0015 * m
        if grid:
            for x in (.30, 3.0):
                hole = (abs(X - x) < .11) & (Y > 1.45) & (Y < 2.0)
                bars = (abs((X - x + (Y % .11)) % .11 - .055) < .009) | (abs((X - x - (Y % .11)) % .11 - .055) < .009)
                c[hole & ~bars] = srgb('17130f')
        return c, high
    return f


def garage_side(paint, fade, rust):
    def f(X, Y, look):
        big, fine, run = look(BIG, 900), look(FINE, 77), look(RUNS, 512)
        c = mix(np.ones(X.shape + (3,)) * srgb(paint), srgb(fade), .8 * step(.3, .8, big))
        plate = (X // 1.2).astype(int)
        c *= (.92 + .12 * np.array([.2, .9, .4, 1, .1, .6])[plate % 6] + .05 * (look(GRIT) - .5))[..., None]
        weld = near(X % 1.2, .0, .02) + near(X % 1.2, 1.2, .02) + near(Y, 1.24, .015)
        foot, top = 1 - step(.02, .7, Y), step(1.1, 2.3, Y)
        m = step(.60, .73, .55 * fine + .30 * big + .30 * foot + .12 * np.minimum(weld, 1) + .20 * top * run + rust)
        c = mix(c, srgb('6b3f28') * (.7 + .6 * look(FINE, 500, 50))[..., None], m)
        c = mix(c, srgb('564134'), .45 * step(.6, 2.3, Y) * step(.45, .85, run))
        c = mix(c, srgb('8f8572'), .6 * (1 - step(0, .38, Y + .2 * (big - .5))))
        c *= (1 - .3 * np.minimum(1, near(X % 1.2, 0, .006) + near(X % 1.2, 1.2, .006) + near(Y, 1.24, .006)))[..., None]
        return c, .006 * (big - .5) + .003 * fine + .003 * np.minimum(1, weld) - .0015 * m
    return f


def garage_roof(paint, rust):
    def f(X, Y, look):
        big, fine = look(BIG, 333), look(FINE, 600)
        c = np.ones(X.shape + (3,)) * srgb(paint) * (.82 + .3 * big + .06 * (look(GRIT) - .5))[..., None]
        c = mix(c, srgb('70452d'), step(.55, .72, .6 * fine + .4 * big + rust))
        c = mix(c, srgb('8d8473'), .6 * step(.5, .85, look(BIG, 50, 400)))
        return c, .003 * big
    return f


def stones(X, Y, look):
    """Sawn yellow stone, rows of 0.19 m, open joints. Damp and dust below."""
    big, fine = look(BIG), look(FINE)
    row = (Y // .19).astype(int); along = X + .195 * (row % 2); n = (along // .39).astype(int)
    tone = dice.random((20, 14))[row % 20, n % 14]
    d = np.minimum(np.minimum(along % .39, .39 - along % .39), np.minimum(Y % .19, .19 - Y % .19)) + .004 * (fine - .5)
    seam = 1 - step(.003, .009, d)
    c = mix(np.ones(X.shape + (3,)) * srgb('b59f74'), srgb('c9b68e'), tone) * (.86 + .2 * fine + .07 * (look(GRIT) - .5))[..., None]
    c = mix(c, srgb('8d8068'), .75 * seam)
    c = mix(c, srgb('6f6350'), .75 * (1 - step(.15, 1.1, Y + .9 * (big - .5))) + .45 * step(1.6, 2.75, Y) * look(RUNS) ** 1.5)
    return c, .004 * (1 - seam) + .002 * fine


def house_door(X, Y, look):
    big, fine, run = look(BIG), look(FINE), look(RUNS)
    c = np.ones(X.shape + (3,)) * srgb('8f9890') * (.88 + .2 * big + .05 * (look(GRIT) - .5))[..., None]
    slats = ((abs(X - .38) < .24) | (abs(X - 1.12) < .24)) & (((Y > .22) & (Y < .62)) | ((Y > 1.72) & (Y < 1.98)))
    wave = (Y % .05) / .05
    c = np.where(slats[..., None], c * (.42 + .6 * wave)[..., None], c)
    m = step(.62, .74, .55 * fine + .2 * big + .32 * (1 - step(0, .4, Y)) + .12 * near(X, .75, .03) + .1 * run)
    c = mix(c, srgb('6e4128'), m)
    c *= (1 - .8 * near(X, .75, .006))[..., None]
    c = mix(c, srgb('8f8572'), .5 * (1 - step(0, .25, Y)))
    return c, np.where(slats, .006 * wave, 0) - .001 * m


def sign(X, Y, look):
    """Black flash in a yellow triangle. No words."""
    S = .30
    def edge(a, b): return ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / np.hypot(b[0] - a[0], b[1] - a[1])
    tri = np.minimum(np.minimum(edge((.02, .04), (.28, .04)), edge((.28, .04), (.15, .27))), edge((.15, .27), (.02, .04)))
    c = np.ones(X.shape + (3,)) * srgb('cfcabb')
    c[tri > 0] = srgb('201f1d'); c[tri > .013] = srgb('d8a91f')
    way = [(.158, .205), (.135, .140), (.160, .140), (.142, .072)]
    d = np.full(X.shape, 9.)
    for a, b in zip(way, way[1:]):
        a, b = np.array(a), np.array(b); t = np.clip(((X - a[0]) * (b - a)[0] + (Y - a[1]) * (b - a)[1]) / ((b - a) ** 2).sum(), 0, 1)
        d = np.minimum(d, np.hypot(X - a[0] - t * (b - a)[0], Y - a[1] - t * (b - a)[1]))
    c[d < .0085] = srgb('201f1d')
    return c * (.85 + .2 * look(BIG))[..., None], np.zeros(X.shape)


def tin(X, Y, look):
    """Folded tin, seams up the slope every 0.45 m. Grey: the colour comes from the shape."""
    seam = np.minimum(X % .45, .45 - X % .45)
    v = .86 + .14 * look(BIG) + .04 * (look(GRIT) - .5) - .35 * near(seam, .012, .008) - .12 * look(RUNS) * step(0, 1, 2.4 - Y)
    c = mix(np.repeat(v[..., None], 3, 2), srgb('7a5a45'), .8 * step(.62, .74, .7 * look(FINE) + .3 * look(BIG, 90)))
    return c, .014 * (seam < .011)


def boards(painted):
    def f(X, Y, look):
        k = (Y // .1).astype(int)
        grain = np.roll(LONG, (0, 0), (0, 1))[(Y / PX).astype(int) % N, ((X / PX).astype(int) // 6 + k * 37) % N]
        base = mix(np.ones(X.shape + (3,)) * srgb('9d8d76'), srgb('6d5b47'), step(.3, .8, grain))
        if painted:
            left = step(.36, .46, .6 * look(FINE) + .4 * grain)
            base = mix(base * .9, np.ones(X.shape + (3,)) * .93 * (.9 + .12 * look(BIG))[..., None], left)
        return base * (.95 + .08 * look(GRIT))[..., None], .003 * grain
    return f


def concrete(X, Y, look): return np.ones(X.shape + (3,)) * srgb('a9a59b') * (.72 + .3 * look(FINE) + .1 * look(GRIT))[..., None], .003 * look(FINE)
def sand(X, Y, look): return np.ones(X.shape + (3,)) * srgb('b9a27a') * (.72 + .25 * look(FINE) + .16 * look(GRIT))[..., None], .012 * look(FINE)


def cloth(kind):
    def f(X, Y, look):
        c = np.ones(X.shape + (3,)) * srgb('e9e6de')
        if kind == 'flowers':
            for k in range(3):
                gx, gy = X + .053 * k + .02 * np.sin(Y * 9), Y + .031 * k
                cx, cy = (gx // .13), (gy // .13)
                r = np.hypot(gx % .13 - .065, gy % .13 - .065); a = np.arctan2(gy % .13 - .065, gx % .13 - .065)
                pick = (cx * 7 + cy * 5) % 3 == k
                c[pick & (r < .027 + .005 * np.cos(5 * a))] = srgb(('c08a94', '93a2c0', 'cbaa84')[k]); c[pick & (r < .009)] = srgb('dcc67e')
                c[pick & (r > .038) & (r < .047) & (np.cos(3 * a) > .5)] = srgb('9fae93')
        if kind == 'stripes': c[(X % .16) < .07] = srgb('6d8fb0'); c[abs(X % .16 - .115) < .008] = srgb('a65a5a')
        if kind == 'checks': c = c * (1 - .17 * ((X % .06) < .03) - .17 * ((Y % .06) < .03))[..., None]
        fold = look(LINES)
        return c * (.84 + .16 * fold + .03 * look(GRIT))[..., None], .012 * fold
    return f


LOOKS = {'YardGarage': (.72, 0), 'YardThings': (.86, 0), 'YardPaint': (.55, 0)}


def pictures():
    global BIG, FINE, GRIT, RUNS, LONG, LINES
    BIG, FINE, GRIT = cloud(N, 5, 5), cloud(N, 26, 5), dice.random((N, N))
    RUNS = noise(N, 128)[:1] * np.ones((N, 1)) * (.6 + .4 * noise(N, 8)); LINES = .5 * noise(N, 40)[:1] + .5 * noise(N, 16)
    LONG = cloud(N, 120, 3)
    g, t = Sheet('YardGarage'), Sheet('YardThings')
    looks = [('A', '74412f', '8d6552', .07, True, '5d5148', .10), ('B', '6c7f69', '98a08c', .01, False, '6f7a6c', .02), ('C', '74838b', '9ea7a8', 0, False, '58595a', -.05)]
    for i, (k, paint, fade, rust, grid, roof, eaten) in enumerate(looks):
        g.patch('front' + k, 8 + 680 * i, 8, 3.3, 2.4, garage_front(paint, fade, rust, grid))
        g.patch('side' + k, 8, 512 + 500 * i, 6.0, 2.4, garage_side(paint, fade, rust))
        g.patch('roof' + k, 1232, 512 + 350 * i, 6.3, 3.3, garage_roof(roof, eaten), .01)
    t.patch('stones', 8, 8, 4.0, 3.0, stones)
    t.patch('door', 832, 8, 1.5, 2.1, house_door)
    t.patch('sign', 1156, 8, .30, .30, sign, .0025)
    t.patch('concrete', 1156, 152, 1.0, 1.0, concrete)
    t.patch('sand', 1380, 8, 2.0, 2.0, sand)
    t.patch('tin', 8, 632, 4.5, 2.4, tin, .0075)
    t.patch('wood', 632, 632, 2.6, .8, boards(False))
    t.patch('painted', 632, 816, 2.6, .8, boards(True))
    for i, k in enumerate(('white', 'flowers', 'stripes', 'checks')): t.patch(k, 8 + 330 * i, 1000, 1.55, 1.6, cloth(k))
    n = 512
    chip = step(.66, .73, .62 * cloud(n, 22, 4) + .38 * cloud(n, 3, 3)); pale = cloud(n, 3, 4)[..., None]
    worn = mix((.78 + .22 * cloud(n, 5, 5))[..., None] * (1 - .06 * pale) * np.array([1, 1, 1]), np.array([.52, .36, .27]), chip)
    out = {'YardPaint': (image('YardPaintColor', worn), None)}
    for s in (g, t): out[s.name] = (image(s.name + 'Color', s.rgb), image(s.name + 'Normal', bumps(s.high), True))
    return out, g, t


def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    mat = bpy.data.materials.new(name); mat.use_nodes = mat.use_backface_culling = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value, bs.inputs['Metallic'].default_value = LOOKS[name]
    colour, normal = images[name]
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = colour
    nt.links.new(tex.outputs[0], bs.inputs['Base Color'])
    if normal:
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = normal; bend = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(tex.outputs[0], bend.inputs['Color']); nt.links.new(bend.outputs[0], bs.inputs['Normal'])
    return mat


# --- Shapes.
class Piece:
    """`skin` of a face: None = worn paint that repeats, a patch name = a place of its own in that patch, or a function from a point to (patch, a, b)."""
    def __init__(self, name): self.name, self.v, self.f, self.m, self.c, self.uv, self.soft, self.at = name, [], [], [], [], [], [], {}

    def face(self, pts, colour=PLAIN, skin=None, soft=False, uv=None, dust=.34):
        pts = [Vector(p) for p in pts]
        n = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
        k = max(range(3), key=lambda i: abs(n[i])); u, v = [(1, 2), (0, 2), (0, 1)][k]
        mat = 'YardPaint'
        if callable(skin):
            spots = [skin(p) for p in pts]; sheet = garages if spots[0][0] in garages.at else things
            mat, uv, dust = sheet.name, [sheet.uv(*s) for s in spots], 0
        elif skin:
            sheet = garages if skin in garages.at else things
            wide, tall = sheet.at[skin][4:]
            lo, hi = [min(p[i] for p in pts) for i in (u, v)], [max(p[i] for p in pts) for i in (u, v)]
            turn = hi[1] - lo[1] > hi[0] - lo[0]
            a, b = (hi[1] - lo[1], hi[0] - lo[0]) if turn else (hi[0] - lo[0], hi[1] - lo[1])
            size = min(1, wide / max(a, 1e-6), tall / max(b, 1e-6)); oa, ob = luck.random() * (wide - a * size), luck.random() * (tall - b * size)
            flat = [((p[v] - lo[1], p[u] - lo[0]) if turn else (p[u] - lo[0], p[v] - lo[1])) for p in pts]
            mat, uv = sheet.name, [sheet.uv(skin, oa + a * size, ob + b * size) for a, b in flat]
        elif uv is None: uv = [(p[u], p[v]) for p in pts]
        ids = []
        for p in pts:
            key = tuple(round(k, 5) for k in p)
            if key not in self.at: self.at[key] = len(self.v); self.v.append(p)
            ids.append(self.at[key])
        self.f.append(ids); self.m.append(mat); self.uv += uv; self.soft.append(soft)
        if skin: dust *= .6
        for p in pts:
            d = dust * max(0, 1 - max(0, p.z) / .5)
            self.c.append((*[k * (1 - d) + e * d for k, e in zip(linear(colour), (.16, .13, .09))], 1))

    def skin(self, rings, colour=PLAIN, skin=None, caps=True, soft=False, uvs=None):
        """Closed skin over rings of points that run against the clock, seen from the last ring back to the first."""
        self.at = {}; each = colour if isinstance(colour, list) else [colour] * len(rings[0])
        if caps: self.face(rings[0][::-1], each[0], skin); self.face(rings[-1], each[0], skin)
        for j, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(len(a)):
                q = uvs and [uvs(j, i), uvs(j, i + 1), uvs(j + 1, i + 1), uvs(j + 1, i)]
                self.face([a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]], each[i], skin, soft, q)

    def box(self, lo, hi, colour=PLAIN, skin=None):
        (a, b, c), (d, e, f) = lo, hi
        self.skin([[(a, b, z), (d, b, z), (d, e, z), (a, e, z)] for z in (c, f)], colour, skin)

    def pipe(self, colour, path, r, n=6):
        """A round pipe along any points; `r`: one size, or one for each point."""
        path = [Vector(p) for p in path]; r = r if isinstance(r, list) else [r] * len(path)
        ways = [(b - a).normalized() for a, b in zip(path, path[1:])]
        side = max((ways[0].cross(w) for w in ways + [Vector((0, 0, 1)), Vector((1, 0, 0))]), key=lambda v: v.length if v.length > .3 else 0).normalized(); rings, run, start = [], [0], luck.random()
        for a, b in zip(path, path[1:]): run.append(run[-1] + (b - a).length)
        for i, p in enumerate(path):
            t = (ways[max(i - 1, 0)] + ways[min(i, len(ways) - 1)]).normalized(); side = (side - t * side.dot(t)).normalized(); up = t.cross(side)
            rings.append([p + r[i] * (side * cos(tau * k / n) + up * sin(tau * k / n)) for k in range(n)])
        self.skin(rings, colour, soft=True, uvs=lambda j, i: (start + i / n * .25, start + run[j]))

    def pull(self, shape, y0, y1, colour=PLAIN, skin=None):
        """A cut (x, z), against the clock when seen from the front, pulled along Y."""
        self.skin([[(x, y, z) for x, z in shape] for y in (y1, y0)], colour, skin)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name); mesh.from_pydata(self.v, [], self.f)
        slots = list(dict.fromkeys(self.m))
        for s in slots: mesh.materials.append(material(s))
        mesh.polygons.foreach_set('material_index', [slots.index(s) for s in self.m]); mesh.polygons.foreach_set('use_smooth', self.soft)
        mesh.uv_layers.new().data.foreach_set('uv', [k for p in self.uv for k in p])
        col = mesh.color_attributes.new(name='Finish', type='FLOAT_COLOR', domain='CORNER'); col.data.foreach_set('color', [k for p in self.c for k in p])
        mesh.color_attributes.active_color = col
        mesh.set_sharp_from_angle(angle=radians(75))
        assert not mesh.validate(), self.name
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(self.name, mesh))
        lo, hi = ([round(f(p[k] for p in self.v), 3) for k in range(3)] for f in (min, max))
        return {'bounds': [lo, hi], 'triangles': sum(len(f) - 2 for f in self.f)}


# --- Garages: 3.30 m wide over the frame, so a row at 3.3 m closes.
def garage(k):
    m = Piece('YardGarage' + k)
    front = lambda p: ('front' + k, p.x + 1.65, p.z)
    def wall(p): return ('side' + k, p.y + 3, p.z)
    def back(p): return ('side' + k, p.x + 2.8, p.z)
    def roof(p): return ('roof' + k, p.y + 3.13, p.x + 1.65)
    rear, mid = {'A': (2.12, 0), 'B': (2.24, .20), 'C': (2.24, 0)}[k]
    x, a, b, top = 1.62, -2.95, 2.98, 2.24
    m.at = {}
    lo = [(-x, a, -.3), (0, a, -.3), (x, a, -.3), (x, b, -.3), (0, b, -.3), (-x, b, -.3)]
    hi = [(-x, a, top), (0, a, top + mid), (x, a, top), (x, b, rear), (0, b, rear + mid), (-x, b, rear)]
    for i, how in enumerate((front, front, wall, back, back, wall)): j = (i + 1) % 6; m.face([lo[i], lo[j], hi[j], hi[i]], skin=how)
    m.face(lo[::-1], skin=wall)
    for q in ([0, 1, 4, 5], [1, 2, 3, 4]): m.face([hi[i] for i in q], skin=roof)
    # Frame of angle iron, two leaves, stiffeners, hinges, lock.
    for s in (-1, 1): m.box((min(s * 1.65, s * 1.555), -3, -.3), (max(s * 1.65, s * 1.555), -2.93, top), skin=front)
    m.box((-1.555, -3, 2.155), (1.555, -2.93, top), skin=front); m.box((-1.555, -2.99, -.3), (1.555, -2.93, .05), skin=front)
    for s in (-1, 1):
        l, r = sorted((s * .006, s * 1.548)); m.box((l, -2.975, .058), (r, -2.94, 2.148), skin=front)
        f, g = -2.992, -2.97
        bar = lambda p, q: m.box((min(p[0], q[0]), f, min(p[1], q[1])), (max(p[0], q[0]), g, max(p[1], q[1])), skin=front)
        if k in 'AC':
            for z in (.07, 2.095): bar((l + .012, z), (r - .012, z + .045))
            for u in (l + .012, r - .057): bar((u, .115), (u + .045, 2.095))
        if k == 'A':
            p, q = Vector((s * .10, 0, .13)), Vector((s * 1.46, 0, 1.40)); w = Vector((0, 0, .05))
            ring = lambda y: [(p.x, y, p.z), (q.x, y, q.z), (q.x, y, q.z + .05), (p.x, y, p.z + .05)][::s]
            m.skin([ring(g), ring(f)], skin=front)
            bar((l + .057, 1.42), (r - .057, 1.46))
        if k == 'B':
            for z in (.30, 1.05, 1.80): bar((l + .05, z), (r - .05, z + .05))
        if k == 'C': bar((l + .057, 1.10), (r - .057, 1.145))
        for z in (.40, 1.10, 1.85): m.pipe('6a6862', [(s * 1.552, -3.008, z - .07), (s * 1.552, -3.008, z + .07)], .016)
    m.box((-.03, -2.998, .08), (.03, -2.976, 2.13), skin=front)
    m.box((-.16, -3.012, 1.07), (.16, -2.99, 1.12), STEEL); m.box((-.032, -3.045, .955), (.032, -3.015, 1.03), '9a8a4c')
    m.pipe(STEEL, [(-.02, -3.03, 1.03), (-.02, -3.03, 1.075), (.02, -3.03, 1.075), (.02, -3.03, 1.03)], .005, 4)
    for s in (-1, 1):
        for y in (-1.75, -.55, .65, 1.85):
            z = top + (rear - top) * (y - a) / (b - a) - .02
            m.box((min(s * 1.615, s * 1.645), y - .02, -.3), (max(s * 1.615, s * 1.645), y + .02, z), skin=wall)
    # Roofs: a sheet that falls to the back, a low ridge, a flat lid with things on it.
    f, e, t = -3.13, 3.05, .045
    if mid:
        m.pull([(-1.65, top - .005), (0, top + mid - .005), (1.65, top - .005), (1.65, top + t), (0, top + mid + t), (-1.65, top + t)], f, e, skin=roof)
        m.box((-.06, f - .005, top + mid + t - .02), (.06, e + .005, top + mid + t + .015), skin=roof)
    else:
        fall = lambda y: top + (rear - top) * (y - a) / (b - a)
        m.skin([[(-1.65, f, fall(f) + d), (1.65, f, fall(f) + d), (1.65, e, fall(e) + d), (-1.65, e, fall(e) + d)] for d in (-.004, t)], skin=roof)
        if k == 'A':
            for u in (-1.63, -.55, .55, 1.63): m.skin([[(u - .02, f, fall(f) + d), (u + .02, f, fall(f) + d), (u + .02, e, fall(e) + d), (u - .02, e, fall(e) + d)] for d in (t - .01, t + .03)], skin=roof)
        else:
            z = lambda y: fall(y) + t
            for u, y, c in ((-1.0, -2.6, STONE), (.9, -2.7, 'a4533c'), (.2, 1.4, STONE)): m.box((u - .12, y - .09, z(y) - .01), (u + .12, y + .09, z(y) + .10), c, 'concrete')
            for u, w in ((-.8, .16), (-.55, .13)): m.box((u, -1.6, z(-1.6) - .012), (u + w, 1.0, z(-1.6) + .025), PLAIN, 'wood')
            m.pipe('75706a', [(1.25, 2.3, 2.2), (1.25, 2.3, 2.72)], .055, 8); m.pipe('75706a', [(1.25, 2.3, 2.76), (1.25, 2.3, 2.82)], [.11, .02], 8)
    return m


# --- Washing line. Four lines along X between two T-posts.
LINES_Y = (-.54, -.18, .18, .54)
def hang(x, y): return 1.94 - .13 * (1 - (x / 2.5) ** 2) - .01 * (y > 0)


def cloth_on(m, x, y, wide, drop, skin='white', colour=PLAIN, nx=4, nz=4, start=0, lean=0, thick=.03, taper=0, droop=0):
    """One piece of washing: two skins that part a little below the line, moved by the wind."""
    turn, amp, wind = luck.random() * 6, .05 * min(1, wide), .05 + .05 * luck.random()
    def at(i, j, s):
        u = i / nx - .5; d = start + drop * j / nz + abs(droop) * (.5 + (u if droop > 0 else -u)) * (1 - j / nz)
        px = x + u * wide * (1 - taper * j / nz) + lean * (d - start)
        return (px, y + s * (.004 + thick * min(1, d / .4) * (.5 if j < nz else .25)) + wind * d * d + amp * min(1, d * 1.5) * sin(turn + px * 9 + d * 2), hang(px, y) + (.012 if d == 0 else 0) - d)
    patch = things.at[skin][4:]; ou, ov = luck.random() * max(0, patch[0] - wide), luck.random() * max(0, patch[1] - drop)
    m.at = {}
    def put(spots):
        ids = [at(*s) for s in spots]; m.face(ids, colour, lambda p, it=iter([(skin, ou + s[0] / nx * min(wide, patch[0]), ov + (1 - s[1] / nz) * min(drop, patch[1])) for s in spots]): next(it), True)
    for i in range(nx):
        for j in range(nz):
            put([(i, j + 1, -1), (i + 1, j + 1, -1), (i + 1, j, -1), (i, j, -1)]); put([(i, j, 1), (i + 1, j, 1), (i + 1, j + 1, 1), (i, j + 1, 1)])
        put([(i, 0, -1), (i + 1, 0, -1), (i + 1, 0, 1), (i, 0, 1)]); put([(i, nz, 1), (i + 1, nz, 1), (i + 1, nz, -1), (i, nz, -1)])
    for j in range(nz):
        put([(0, j, -1), (0, j, 1), (0, j + 1, 1), (0, j + 1, -1)]); put([(nx, j, 1), (nx, j, -1), (nx, j + 1, -1), (nx, j + 1, 1)])
    if not start:
        for s in (-1, 1):
            px = x + s * (wide / 2 - .03); z = hang(px, y); m.box((px - .006, y - .012, z - .035), (px + .006, y + .012, z + .04), 'b99a6a')


def shirt(m, x, y, colour, skin='white', long=True):
    """Hangs by its hem, sleeves down."""
    cloth_on(m, x, y, .50, .66, skin, colour, 3, 3)
    for s in (-1, 1): cloth_on(m, x + s * .265, y, .17, .56 if long else .22, skin, colour, 1, 2, .42, s * (.10 if long else .30), .028, .3, s * .13)


def trousers(m, x, y, colour):
    cloth_on(m, x, y, .42, .27, 'white', colour, 2, 2)
    for s in (-1, 1): cloth_on(m, x + s * .108, y, .20, .78, 'white', colour, 2, 3, .25, s * .02, .035, .2)


def washing(full):
    m = Piece('YardLine' if full else 'YardLineEmpty')
    for s in (-1, 1):
        m.pipe('6f8290', [(s * 2.5, 0, -.3), (s * 2.5, 0, 1.96)], .036, 8)
        m.box((s * 2.5 - .025, -.66, 1.93), (s * 2.5 + .025, .66, 1.98), '6f8290')
        for t in (-1, 1): m.pipe('6f8290', [(s * 2.5, 0, 1.62), (s * 2.5, t * .34, 1.94)], .013, 5)
    for y in LINES_Y: m.pipe('b8b8b0', [(x, y, hang(x, y) if abs(x) < 2.5 else 1.94) for x in (-2.5, -1.6, -.8, 0, .8, 1.6, 2.5)], .004, 3)
    if full:
        a, b, c, d = LINES_Y
        shirt(m, -1.95, a, '9db1c6'); trousers(m, -1.28, a, '46536b'); shirt(m, -.60, a, 'dad6cc'); cloth_on(m, .22, a, .60, .82, 'stripes', nx=3, nz=3); shirt(m, .98, a, '9a5048', long=False); trousers(m, 1.62, a, '57514a')
        cloth_on(m, -1.30, b, 1.45, 1.28, 'flowers', nx=8); cloth_on(m, .55, b, 1.45, 1.20, 'white', nx=8); cloth_on(m, 1.75, b, .50, .72, 'white', 'd9bdb5', 3, 3)
        cloth_on(m, -1.35, c, 1.45, 1.15, 'white', 'dde2e8', nx=7, nz=4); cloth_on(m, .75, c, 1.30, 1.05, 'checks', 'c3cfd6', nx=6, nz=4)
        shirt(m, -1.80, d, 'cbb98a', 'checks'); cloth_on(m, -1.0, d, .55, .80, 'flowers', nx=3, nz=3); shirt(m, -.20, d, '6d8274', long=False); trousers(m, .55, d, '3f4854'); shirt(m, 1.40, d, 'd6d2c8')
    return m


# --- Playground.
def swing():
    m = Piece('YardSwing')
    for s in (-1, 1):
        for t in (-1, 1): m.pipe(YELLOW, [(s * 1.62, t * .78, -.3), (s * 1.45, t * .04, 2.2)], .03, 8)
        m.pipe(YELLOW, [(s * 1.562, -.53, .55), (s * 1.562, .53, .55)], .02)
    m.pipe(BLUE, [(-1.55, 0, 2.2), (1.55, 0, 2.2)], .034, 8)
    for x, lean in ((-.68, .06), (.68, -.10)):
        y = lambda z: lean * (2.2 - z)
        for s in (-1, 1):
            u = x + s * .24
            m.pipe(BLUE, [(u, y(2.18), 2.18), (u, y(.47), .47)], .010, 5); m.pipe(IRON, [(u - .02, 0, 2.2), (u + .02, 0, 2.2)], .046, 8)
            m.pipe(BLUE, [(u, y(.47) - .15, .47), (u, y(.47) + .15, .47)], .012, 5)
        m.pipe(BLUE, [(x - .24, y(.80) + .02, .80), (x + .24, y(.80) + .02, .80)], .010, 5)
        for k, c in enumerate((RED, YELLOW, RED)): m.box((x - .27, y(.47) - .15 + k * .102, .482), (x + .27, y(.47) - .055 + k * .102, .507), c, 'painted')
    return m


def slide():
    """You climb behind and come down to the front."""
    m = Piece('YardSlide')
    way = [(-1.88, .30), (-1.62, .30), (-1.36, .40), (.42, 1.52), (.62, 1.58), (.86, 1.58)]
    cut = [(-.25, .16), (-.25, 0), (.25, 0), (.25, .16), (.235, .16), (.235, .015), (-.235, .015), (-.235, .16)]
    m.skin([[(x, y, z + h) for x, h in cut] for y, z in way[::-1]], 'a9adab')
    m.box((-.29, .84, 1.54), (.29, 1.32, 1.575), GREEN)
    for s in (-1, 1):
        x = s * .30
        m.pipe(GREEN, [(x, 1.90, -.3), (x, 1.32, 1.56), (x, 1.24, 2.02), (x, .98, 2.24), (x, .72, 2.14), (x, .50, 1.66)], .022, 6)
        m.pipe(GREEN, [(x, .86, 1.55), (x, .62, -.3)], .024, 6)
        m.pipe(RED, [(s * .262, y, z + .165) for y, z in way[:-1]], .014, 5)
        m.pipe(GREEN, [(s * .22, -1.45, .36), (s * .22, -1.45, -.3)], .02, 6)
        m.pipe(GREEN, [(x, .72, .50), (x, 1.62, .50)], .014, 5)
    for k in range(5):
        z = .26 + k * .27; y = 1.90 - (z + .3) * .58 / 1.86
        m.box((-.30, y - .05, z - .012), (.30, y + .05, z + .012), YELLOW)
    m.pipe(GREEN, [(-.30, 1.24, 2.02), (.30, 1.24, 2.02)], .014, 5)
    return m


def climber():
    """The rainbow ladder: two bows with rungs between them."""
    m = Piece('YardClimber')
    bow = lambda t, y: (1.35 * cos(t), y, -.02 + 1.92 * sin(t))
    turns = [pi * i / 14 for i in range(15)]
    for y in (-.42, .42): m.pipe(BLUE, [(1.35, y, -.3)] + [bow(t, y) for t in turns] + [(-1.35, y, -.3)], .026, 7)
    for i in range(1, 14): m.pipe((RED, YELLOW, GREEN, WHITE)[i % 4], [bow(turns[i], -.42), bow(turns[i], .42)], .017, 6)
    return m


def sandbox():
    m = Piece('YardSand')
    for i, c in enumerate((RED, BLUE, YELLOW, GREEN)):
        a = i * pi / 2; go = lambda x, y, z: (round(x * cos(a) - y * sin(a), 5), round(x * sin(a) + y * cos(a), 5), z)
        m.skin([[go(x, y, z) for x, y in ((-1.0, -1.0), (.96, -1.0), (.96, -.96), (-1.0, -.96))] for z in (-.3, .26)], c, 'painted')
        m.skin([[go(x, y, z) for x, y in ((-1.02, -1.02), (-.52, -1.02), (-1.02, -.52))] for z in (.262, .29)], (YELLOW, WHITE)[i % 2], 'painted')
    n, m.at = 8, {}
    hill = lambda i, j: (-.958 + 1.916 * i / n, -.958 + 1.916 * j / n, .11 + .10 * np.exp(-((i - 5) ** 2 + (j - 3) ** 2) / 5) + .035 * sin(i * 2.1 + j) * cos(j * 1.7))
    look = lambda p: ('sand', p.x + 1, p.y + 1)
    for i in range(n):
        for j in range(n): m.face([hill(i, j), hill(i + 1, j), hill(i + 1, j + 1), hill(i, j + 1)], PLAIN, look, True)
    rim = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(i, n) for i in range(n, 0, -1)] + [(0, j) for j in range(n, 0, -1)]
    low = [(*hill(*r)[:2], 0) for r in rim]
    for k in range(len(rim)): q = (k + 1) % len(rim); m.face([low[k], low[q], hill(*rim[q]), hill(*rim[k])], PLAIN, look)
    m.face(low[::-1], PLAIN, look)
    return m


# --- Where people sit.
def gazebo():
    m = Piece('YardGazebo')
    for x in (-1.08, 1.08):
        for y in (-1.08, 1.08): m.pipe(GREEN, [(x, y, -.3), (x, y, 2.10)], .036, 8)
        m.pipe(GREEN, [(x, -1.08, 2.06), (x, 1.08, 2.06)], .024, 6)
    for y in (-1.08, 1.08): m.pipe(GREEN, [(-1.08, y, 2.03), (1.08, y, 2.03)], .024, 6)
    # Tin tent: four slopes above, four below, one edge.
    e = [(-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3)]; m.at = {}
    for i in range(4):
        a, b = e[i], e[(i + 1) % 4]; g = lambda p: ('tin', (p.x if i % 2 == 0 else p.y) + 2.2, (1.3 - abs(p.y if i % 2 == 0 else p.x)) * .9 + .2)
        m.face([(*a, 2.09), (*b, 2.09), (0, 0, 2.6)], '7f5247', g); m.face([(*b, 2.05), (*a, 2.05), (0, 0, 2.55)], '6b625a', g); m.face([(*a, 2.05), (*b, 2.05), (*b, 2.09), (*a, 2.09)], '7f5247', g)
        m.pipe(IRON, [(a[0] * .83, a[1] * .83, 2.10), (a[0] * .04, a[1] * .04, 2.50)], .016, 4)
    # Table and two benches run along X. Half a game lies on the table.
    for k in range(5): m.box((-.75, -.40 + k * .162, .735), (.75, -.246 + k * .162, .77), ('9fb0a4', '93a79c')[k % 2], 'painted')
    for s in (-1, 1):
        m.box((s * .55 - .03, -.34, .69), (s * .55 + .03, .34, .735), PLAIN, 'wood')
        for t in (-1, 1): m.pipe(IRON, [(s * .55, t * .28, -.3), (s * .55, t * .28, .70)], .022, 6)
        for k in (0, 1): m.box((-.85, min(s * (.66 + .15 * k), s * (.80 + .15 * k)), .43), (.85, max(s * (.66 + .15 * k), s * (.80 + .15 * k)), .465), ('8f6f4e', '9b7a56')[k], 'painted')
        for x in (-.62, .62): m.pipe(IRON, [(x, s * .80, -.3), (x, s * .80, .43)], .022, 6); m.box((x - .025, min(s * .68, s * .93), .40), (x + .025, max(s * .68, s * .93), .43), IRON)
    spots = [(-.30, 0, 0), (-.245, 0, 0), (-.19, 0, 0), (-.135, 0, 0), (-.095, .015, 1), (-.095, .07, 1), (-.04, .085, 0), (.02, .085, 0), (.30, -.24, 0), (.33, -.20, 0), (-.25, .26, 0), (-.18, .28, 1), (.10, -.05, 1)]
    for x, y, t in spots: w, d = ((.0125, .025) if t else (.025, .0125)); m.box((x - w, y - d, .770), (x + w, y + d, .778), 'e4dfd0')
    for x, y in ((.52, .12), (-.55, -.18)): m.pipe('8a4a22', [(x, y, .77), (x, y, .85)], [.022, .03], 8)
    return m


def bench():
    m = Piece('YardBench')
    for s in (-1, 1): m.skin([[(s * .62 - w, -d, z), (s * .62 + w, -d, z), (s * .62 + w, d, z), (s * .62 - w, d, z)] for z, w, d in ((-.3, .09, .21), (.06, .09, .21), (.40, .065, .18))], STONE, 'concrete')
    for k, c in enumerate(('5f8a80', '5a857d', '668f83')): m.box((-.9 + .012 * (k == 1), -.205 + k * .14, .40), (.9 - .015 * (k == 2), -.075 + k * .14, .445), c, 'painted')
    return m


def beater():
    m = Piece('YardBeater'); c = '7d8a8c'
    bend = [(1.15 - .22 * (1 - cos(t)), 0, 1.63 + .22 * sin(t)) for t in (0, pi / 6, pi / 3, pi / 2)]
    m.pipe(c, [(1.15, 0, -.3)] + bend + [(-x, y, z) for x, y, z in bend[::-1]] + [(-1.15, 0, -.3)], .03, 8)
    for z in (.70, 1.28): m.pipe(c, [(-1.15, 0, z), (1.15, 0, z)], .022, 8)
    for s in (-1, 1): m.skin([[(s * 1.15 + x * w, y * w, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w in ((-.3, .16), (.03, .14))], STONE, 'concrete')
    return m


def fence():
    m = Piece('YardFenceLow'); c = '5b8264'
    for s in (-1, 1): m.pipe(c, [(s * .965, 0, -.3), (s * .965, 0, .60)], .021, 8)
    for z in (.13, .545): m.pipe(c, [(-1, 0, z), (1, 0, z)], .016, 6)
    for k in range(9): x = -.8 + k * .2; m.box((x - .015, -.005, .13), (x + .015, .005, .545 if k % 2 else .60), c if k % 2 else 'c9c3ae')
    return m


def tyre():
    m = Piece('YardTyre')
    cut = [(-.075, .195), (-.10, .250), (-.092, .300), (-.078, .315), (-.034, .320), (-.028, .308), (-.022, .320), (.022, .320), (.028, .308), (.034, .320), (.078, .315), (.092, .300), (.10, .250), (.075, .195)]
    turns = [radians(-22 + i * 224 / 18) for i in range(19)]
    m.skin([[(r * cos(t), y, r * sin(t) - .01) for y, r in cut] for t in turns], [RUBBER if i in (4, 5, 7, 8, 13) else '6f97a0' for i in range(14)], soft=True, uvs=lambda j, i: (i * .05, j * .066))
    return m


# --- The yellow gas pipe, 90 mm, on thin posts.
HIGH = 2.40
def prop(m, x, top=HIGH):
    m.pipe(GAS, [(x, 0, -.3), (x, 0, top - .04)], .03, 8); m.pipe('dcd9cf', [(x, 0, 1.42), (x, 0, 1.58)], .0315, 8)


def gas_run():
    m = Piece('GasPipeRun')
    m.pipe(GAS, [(-2, 0, HIGH), (2, 0, HIGH)], .045, 10); prop(m, 0)
    m.box((-.06, -.05, HIGH - .058), (.06, .05, HIGH - .035), GAS); m.pipe('8e7230', [(-.012, 0, HIGH), (.012, 0, HIGH)], .05, 10)
    for x in (1.30,): m.pipe('a98630', [(x - .01, 0, HIGH), (x + .01, 0, HIGH)], .052, 10)
    return m


def gas_gate():
    m = Piece('GasPipeGate'); top, x, r = 4.20, 2.15, .13
    quarter = [i * pi / 8 for i in range(5)]
    left = [(-2.5, 0, HIGH)] + [(-x - r + r * sin(t), 0, HIGH + r - r * cos(t)) for t in quarter] + [(-x + r - r * cos(t), 0, top - r + r * sin(t)) for t in quarter]
    m.pipe(GAS, left + [(-a, b, c) for a, b, c in left[::-1]], .045, 10)
    for s in (-1, 1):
        prop(m, s * (x + .02), HIGH + .06)
        m.pipe('a98630', [(s * x, 0, HIGH + .55), (s * x, 0, HIGH + .57)], .052, 10)
    m.pipe('a98630', [(.6, 0, top), (.62, 0, top)], .052, 10)
    return m


# --- Transformer house, 3 x 4 m, and the boards beside it.
def transformer():
    m = Piece('YardTransformer'); x, y, h = 1.42, 1.92, 2.70
    def wall(p, side): return ('stones', (p.y + 2) if side else (p.x + 1.7), p.z)
    ring = lambda z: [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    m.at = {}; a, b = ring(0), ring(h)
    for i in range(4): j = (i + 1) % 4; m.face([a[i], a[j], b[j], b[i]], PLAIN, lambda p, s=i % 2: wall(p, s))
    m.face(a[::-1], PLAIN, 'concrete'); m.face(b, PLAIN, 'concrete')
    m.box((-1.5, -2.0, -.3), (1.5, 2.0, .20), 'e6dfd0', 'concrete')
    # Tin roof with four slopes, painted red like the ones in the photos.
    e, r, lo, up = (1.60, 2.10), (0, .55), h - .02, 3.20
    m.at = {}; c = [(-e[0], -e[1]), (e[0], -e[1]), (e[0], e[1]), (-e[0], e[1])]; p, q = (0, -r[1], up), (0, r[1], up); red = '9c4a42'
    low, eave = [(*k, lo) for k in c], [(*k, lo + .07) for k in c]
    m.face(low[::-1], '8b8374', 'concrete')
    for i in range(4): j = (i + 1) % 4; m.face([low[i], low[j], eave[j], eave[i]], red)
    for pts, side in (([eave[0], eave[1], p], 0), ([eave[1], eave[2], q, p], 1), ([eave[2], eave[3], q], 0), ([eave[3], eave[0], p, q], 1)):
        m.face(pts, red, lambda k, s=side: ('tin', (k.y if s else k.x) + 2.25, (e[0] - abs(k.x)) if s else (e[1] - abs(k.y))))
    # Double door with the warning sign, a small grate above it, a side door, vents.
    d = lambda k: ('door', k.x + .75, k.z - .22)
    for s in (-1, 1): m.box((min(s * .75, s * .81), -1.97, .20), (max(s * .75, s * .81), -1.90, 2.36), '7b827b')
    m.box((-.75, -1.97, 2.30), (.75, -1.90, 2.36), '7b827b'); m.box((-.75, -1.945, .22), (.75, -1.90, 2.30), PLAIN, d)
    m.box((-.03, -1.96, .24), (.03, -1.94, 2.28), PLAIN, d); m.box((-.12, -1.972, 1.18), (.12, -1.955, 1.22), STEEL); m.box((-.03, -2.0, 1.08), (.03, -1.973, 1.15), '9a8a4c')
    for s in (-1, 1):
        for z in (.55, 1.25, 1.95): m.pipe('6a6862', [(s * .75, -1.965, z - .06), (s * .75, -1.965, z + .06)], .014)
        k = s * .38; m.box((k - .15, -1.953, 1.30), (k + .15, -1.944, 1.60), PLAIN, lambda p, k=k: ('sign', p.x - k + .15, p.z - 1.30))
    m.box((-.95, -2.35, -.3), (.95, -2.0, .10), 'e6dfd0', 'concrete')
    for s in (-1, 1):
        for u in (-1.1, 1.1):
            l, r2 = sorted((s * 1.415, s * 1.45)); m.box((l, u - .36, 2.05), (r2, u + .36, 2.45), '6d716c')
            for z in (2.10, 2.19, 2.28, 2.37): a1, a2 = sorted((s * 1.445, s * 1.475)); m.box((a1, u - .32, z), (a2, u + .32, z + .035), '8f938c')
    m.box((1.41, -.45, .20), (1.46, .45, 2.15), '7f8881'); m.box((1.455, -.40, .24), (1.475, .40, 2.10), PLAIN, lambda p: ('door', .01 + (p.y + .40) * .9, p.z - .22))
    m.box((1.47, -.15, 1.35), (1.48, .15, 1.65), PLAIN, lambda p: ('sign', p.y + .15, p.z - 1.35))
    m.pipe(STEEL, [(-1.2, -1.96, .2), (-1.2, -1.96, 2.62)], .025, 6)
    return m


def boards_pile():
    """Building boards laid by to dry, as they lie in the yards for years."""
    m = Piece('YardWoodpile')
    for u in (-1.1, 0, 1.1): m.box((u - .06, -.55, -.3), (u + .06, .55, .10), PLAIN, 'wood')
    z = .10
    for row in range(8):
        for k in range(4):
            if row == 7 and k > 1: continue
            a, b = luck.uniform(-.07, .07), luck.uniform(-.02, .02); y = -.56 + k * .285 + b
            m.box((-1.45 + a, y, z), (1.45 + a, y + .262, z + .045), ('ffffff', 'e6ddd0', 'd2c6b6')[luck.randrange(3)], 'wood')
        z += .048
        if row in (2, 5):
            for u in (-1.0, 1.0): m.box((u - .03, -.56, z), (u + .03, .56, z + .035), 'd2c6b6', 'wood')
            z += .036
    return m


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images, garages, things = pictures()
    pieces = [garage('A'), garage('B'), garage('C'), washing(True), washing(False), swing(), slide(), climber(), sandbox(), gazebo(), bench(), beater(), fence(), tyre(), gas_run(), gas_gate(), transformer(), boards_pile()]
    data = {p.name: p.finish() for p in pieces}
    bpy.ops.export_scene.gltf(filepath=str(root / 'Yards.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_image_format='AUTO', export_yup=True)
    (root / 'yards.json').write_text(json.dumps(data, indent=1) + '\n')
    for k, v in data.items(): print('PIECE', k, v['triangles'], v['bounds'])
