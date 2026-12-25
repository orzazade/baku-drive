"""What stands on Baku's big roads: tall steel lamps, the crash rail, the concrete walls between the directions.
Metres, front = -Y (towards the road it belongs to), up = +Z, zero on the ground. One mesh for each piece, all at the origin."""
from math import cos, sin, pi, tau
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parent
STEEL, DARK, IRON, STONE, GOLD = '8f9494', '6d7373', '26292b', 'aaa598', '8a7440'
WARM, PAVE, EARTH = 'fff4d5', 'b3aea1', '6b7040'
GROOVE = .004


def linear(c):
    return tuple(v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(c))


def pictures():
    """Two small grey pictures that repeat every 2 m: rough concrete, and small paving stones. Colour comes from the shape itself."""
    n, dice = 256, np.random.default_rng(7)
    def noise(step):
        a = dice.random((n // step, n // step))
        t = np.arange(n) / step
        i, f = t.astype(int), t % 1
        f = f * f * (3 - 2 * f)
        j = (i + 1) % (n // step)
        rows = a[i] * (1 - f)[:, None] + a[j] * f[:, None]
        return rows[:, i] * (1 - f) + rows[:, j] * f
    grain = .80 + .10 * noise(64) + .07 * noise(16) + .06 * dice.random((n, n))
    y, x = np.mgrid[0:n, 0:n]
    row = y // 16
    along = (x + 16 * (row % 2)) % 32
    seam = (y % 16 < 1.5) | (along < 1.5)
    tone = dice.random((n // 16, n // 32))[row, ((x + 16 * (row % 2)) % n) // 32]
    out = {}
    for name, v in {'Grain': grain, 'Stones': np.where(seam, .52, .80 + .16 * tone) + .05 * dice.random((n, n))}.items():
        im = bpy.data.images.new(name, n, n)
        im.pixels.foreach_set(np.dstack([v.clip(0, 1)] * 3 + [np.ones((n, n))]).astype('f4').ravel())
        im.pack()
        out[name] = im
    return out


LOOKS = {'Steel': (.46, .55), 'Paint': (.42, 0), 'Concrete': (.88, 0), 'Paving': (.86, 0), 'Earth': (.95, 0), 'GlowLamp': (.3, 0)}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value, bs.inputs['Metallic'].default_value = LOOKS[name]
    if name == 'GlowLamp':
        for k in ('Base Color', 'Emission Color'):
            bs.inputs[k].default_value = (*linear('ffe3af'), 1)
        bs.inputs['Emission Strength'].default_value = .5
    elif name in ('Concrete', 'Paving', 'Earth'):
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = images['Stones' if name == 'Paving' else 'Grain']
        nt.links.new(tex.outputs[0], bs.inputs['Base Color'])
    return mat


def ring(n, r, x=0, y=0, squash=1):
    return [(x + r * cos(tau * i / n), y + r * squash * sin(tau * i / n)) for i in range(n)]


class Piece:
    def __init__(self, name):
        self.name, self.v, self.f, self.m, self.c, self.uv, self.lamps = name, [], [], [], [], [], []

    def face(self, pts, colour, mat):
        pts = [Vector(p) for p in pts]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        flat = abs(n.z) > max(abs(n.x), abs(n.y))
        side = abs(n.x) > abs(n.y)
        self.f.append(range(len(self.v), len(self.v) + len(pts)))
        self.v += pts
        self.m.append(mat)
        for p in pts:
            self.uv.append((p.x / 2, p.y / 2) if flat else ((p.y if side else p.x) / 2, p.z / 2))
            # Dust and splashes from the road darken the lowest half metre.
            dirt = 0 if mat == 'GlowLamp' else .34 * max(0, 1 - max(0, p.z) / .5)
            self.c.append((*[k * (1 - dirt) + d * dirt for k, d in zip(linear(colour), (.05, .042, .032))], 1))

    def skin(self, rings, colour, mat, caps=True):
        """Closed skin over rings of points that run against the clock, seen from the last ring back to the first."""
        if caps:
            self.face(rings[0][::-1], colour, mat)
            self.face(rings[-1], colour, mat)
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a)):
                self.face([a[i - 1], a[i], b[i], b[i - 1]], colour, mat)

    def post(self, colour, profile, n=8, mat='Steel', x=0, y=0):
        self.skin([[(*p, z) for p in ring(n, r, x, y)] for z, r in profile], colour, mat)

    def box(self, colour, lo, hi, mat='Steel'):
        (a, b, c), (d, e, f) = lo, hi
        self.skin([[(a, b, z), (d, b, z), (d, e, z), (a, e, z)] for z in (c, f)], colour, mat)

    def pipe(self, colour, path, r, n=6, mat='Steel'):
        """A pipe along points in one upright plane. `r`: one size, or one for each point."""
        path = [Vector(p) for p in path]
        r = r if isinstance(r, list) else [r] * len(path)
        way = (path[-1] - path[0])
        side = Vector((way.y, -way.x, 0)).normalized() if way.xy.length > 1e-6 else Vector((1, 0, 0))
        rings = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            up = side.cross(t)
            rings.append([p + r[i] * (side * cos(tau * k / n) - up * sin(tau * k / n)) for k in range(n)])
        self.skin(rings, colour, mat)

    def along(self, colour, shape, x0, x1, mat):
        """A cut (y, z), against the clock when seen from +X, pulled along X."""
        self.skin([[(x, *p) for p in shape] for x in (x0, x1)], colour, mat)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v, [], [tuple(f) for f in self.f])
        slots = list(dict.fromkeys(self.m))
        for s in slots:
            mesh.materials.append(material(s))
        mesh.polygons.foreach_set('material_index', [slots.index(s) for s in self.m])
        mesh.uv_layers.new().data.foreach_set('uv', [k for p in self.uv for k in p])
        col = mesh.color_attributes.new(name='Finish', type='FLOAT_COLOR', domain='CORNER')
        col.data.foreach_set('color', [k for p in self.c for k in p])
        mesh.color_attributes.active_color = col
        assert not mesh.validate(), self.name
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(self.name, mesh))
        lo, hi = ([round(f(p[k] for p in self.v), 3) for k in range(3)] for f in (min, max))
        return {'bounds': [lo, hi], 'triangles': sum(len(f) - 2 for f in self.f), 'lamps': [[round(k, 3) for k in p] for p in self.lamps]}


# --- Lamps. Heights and arms measured on photos against lorries (4 m) and vans beside them: 10 to 12 m, we take 11.
HIGH = 11.0


def mast(m, high=HIGH):
    m.box(DARK, (-.2, -.2, -.3), (.2, .2, .03))
    m.post(STEEL, [(.03, .115), (1.5, .108), (high * .6, .075), (high, .042)])
    m.box(DARK, (-.055, -.118, .55), (.055, -.10, .95))


def head(m, s, y, z, long=.72, tip=.06):
    """A flat street light: `s` is the way it looks along Y, `y` where it begins."""
    a, b = y, y + s * long
    shape = lambda at, w, lo, hi: [(-w, at, lo), (w, at, lo), (w, at, hi), (-w, at, hi)]
    rings = [shape(a, .05, z - .05, z + .05), shape(a + s * .2, .15, z - .05, z + .09), shape(b - s * .12, .15, z - .03 + tip, z + .09 + tip), shape(b, .08, z + .01 + tip, z + .06 + tip)]
    m.skin(rings if s < 0 else [r[::-1] for r in rings], STEEL, 'Steel')
    # The lens lies in the belly, so it is only seen from below.
    lens = [(-.11, a + s * .26, z - .052), (-.11, b - s * .16, z - .038 + tip), (.11, b - s * .16, z - .038 + tip), (.11, a + s * .26, z - .052)]
    m.face(lens if s < 0 else lens[::-1], WARM, 'GlowLamp')
    m.lamps.append([0, a + s * long / 2, z - .1])


def road_lamp(name, arms, reach):
    m = Piece(name)
    mast(m)
    for s in arms:
        m.pipe(STEEL, [(0, 0, HIGH - .06), (0, s * reach * .3, HIGH + .10), (0, s * reach, HIGH + .16)], [.04, .036, .03])
        head(m, s, s * (reach - .04), HIGH + .16)
    return m


def disc_lamp():
    """The shore road, Ziya Bunyadov Avenue, the airport end of Heydar Aliyev Avenue: two flat ovals close to the pole."""
    m = Piece('LampRoadTwo')
    mast(m)
    for s in (-1, 1):
        m.pipe(STEEL, [(0, 0, HIGH - .08), (0, s * .32, HIGH + .02)], .03)
        c, z = s * .66, HIGH + .06
        oval = lambda r, up: [(x, y, up + (y - c) * s * .10) for x, y in ring(12, r * .62, 0, 0) for y in [c + y / .62]]
        m.skin([oval(.30, z - .05), oval(.40, z - .015), oval(.36, z + .05), oval(.15, z + .09)], DARK, 'Steel')
        m.face([(x, y, z - .052 + (y - c) * s * .10) for x, y, _ in oval(.26, 0)][::-1], WARM, 'GlowLamp')
        m.lamps.append([0, c, z - .1])
    return m


def four_bells():
    """Moscow Avenue: a dark pole with four hanging bells, scrolls between them and a crescent on top."""
    m = Piece('LampRoadFour')
    h = 9.6
    m.box('7d786e', (-.4, -.4, -.3), (.4, .4, .1), 'Concrete')
    m.post(IRON, [(.1, .30), (.3, .30), (.42, .20), (1.35, .15), (1.42, .19), (1.52, .19), (1.6, .11), (h - 1.5, .065), (h - 1.45, .10), (h - 1.36, .10), (h - 1.3, .05), (h, .04)], 8, 'Paint')
    for z, r in ((1.44, .195), (2.4, .115), (h - 1.44, .105)):
        m.post(GOLD, [(z, r), (z + .05, r)], 8, 'Paint')
    for k in range(4):
        a = k * pi / 2
        at = lambda d, z: (sin(a) * d, -cos(a) * d, z)
        m.pipe(IRON, [at(.03, h - .62), at(.55, h - .50), at(1.05, h - .56)], .024, 5, 'Paint')
        curl = [at(.36 + .23 * cos(t), h - .80 + .23 * sin(t)) for t in [i * tau / 8 - pi for i in range(8)]]
        m.pipe(IRON, curl, .016, 4, 'Paint')
        x, y, _ = at(1.05, 0)
        m.post(IRON, [(h - 1.02, .235), (h - .97, .23), (h - .85, .12), (h - .72, .05), (h - .50, .03)], 8, 'Paint', x, y)
        m.post(WARM, [(h - 1.22, .06), (h - 1.14, .17), (h - 1.021, .20)], 8, 'GlowLamp', x, y)
        m.lamps.append([round(x, 3), round(y, 3), h - 1.15])
    m.post(GOLD, [(h, .03), (h + .06, .075), (h + .13, .03), (h + .22, .02)], 6, 'Paint')
    m.pipe(GOLD, [(.13 * sin(t), 0, h + .36 - .13 * cos(t)) for t in [-2.5 + i * .83 for i in range(7)]], [.006, .016, .024, .028, .024, .016, .006], 4, 'Paint')
    return m


# --- The steel crash rail: a beam bent like a W on posts every 2 m, 0.75 m high.
W = [(.445, .02), (.485, .083), (.53, .083), (.585, 0), (.615, 0), (.67, .083), (.715, .083), (.755, .02)]


def beam(m, spots):
    """The W along spots (x, how far it stepped back, how far it sank)."""
    rings = []
    for x, back, down in spots:
        front = [(x, -.2 - d + back, z - down) for z, d in W]
        rings.append(front + [(x, y + .006, z) for _, y, z in front[::-1]])
    m.skin([r[::-1] for r in rings], STEEL, 'Steel')


def rail_post(m, x, back=0):
    m.box(DARK, (x - .03, -.06 + back, -.5), (x + .03, .06 + back, .70))
    m.box(DARK, (x - .055, -.194 + back, .50), (x + .055, -.06 + back, .70))


def rail():
    m = Piece('CrashRail')
    beam(m, [(-2, 0, 0), (2, 0, 0)])
    for x in (-1, 1):
        rail_post(m, x)
    return m


def rail_end(name, s):
    """Joins the rail at x = 0 and turns away from the road over 2 m."""
    m = Piece(name)
    spots = [(0, 0, 0), (s * .8, .05, 0), (s * 1.5, .17, .05), (s * 2, .33, .16)]
    beam(m, spots if s > 0 else spots[::-1])
    rail_post(m, s * .9, .06)
    return m


# --- Concrete. One wall with two faces, and the wall that holds up a filled strip between the directions.
NEW_JERSEY = [(-.30, -.3), (.30, -.3), (.30, .08), (.175, .33), (.10, .90), (-.10, .90), (-.175, .33), (-.30, .08)]


def wall():
    m = Piece('CrashWall')
    m.along(STONE, NEW_JERSEY, -2 + GROOVE, 2 - GROOVE, 'Concrete')
    return m


def wall_end():
    """The wall slopes down to the ground over 2 m. Joins at x = 0; turned half round it ends the other side too."""
    m = Piece('CrashWallEnd')
    low = [(y, z if z < .1 else .08 + (z - .08) * .12) for y, z in NEW_JERSEY]
    m.skin([[(GROOVE, *p) for p in NEW_JERSEY], [(2, *p) for p in low]], STONE, 'Concrete')
    return m


TOP = .60


def strip_wall():
    m = Piece('MedianWall')
    m.along(STONE, [(-.35, -.3), (0, -.3), (0, TOP), (-.15, TOP), (-.20, .28), (-.35, .06)], -2 + GROOVE, 2 - GROOVE, 'Concrete')
    return m


def strip_top(name, colour, mat):
    """Half of the filled strip: from the back of its wall 2 m to the middle. The map maker stretches it to the real width."""
    m = Piece(name)
    a, b, z = -.3, TOP - .015, [(-2, 0), (2, 0), (2, 2), (-2, 2)]
    m.skin([[(*p, h) for p in z] for h in (a, b)], STONE, 'Concrete', False)
    m.face([(*p, a) for p in z[::-1]], STONE, 'Concrete')
    m.face([(*p, b) for p in z], colour, mat)
    return m


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images = pictures()
    pieces = [road_lamp('LampRoadOne', [-1], 1.35), disc_lamp(), road_lamp('LampRoadTee', [-1, 1], 1.5), four_bells(), rail(), rail_end('CrashRailEndA', 1), rail_end('CrashRailEndB', -1),
              wall(), wall_end(), strip_wall(), strip_top('MedianPaved', PAVE, 'Paving'), strip_top('MedianGreen', EARTH, 'Earth')]
    data = {p.name: p.finish() for p in pieces}
    bpy.ops.export_scene.gltf(filepath=str(root / 'BigRoads.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_image_format='AUTO', export_yup=True)
    (root / 'bigroads.json').write_text(json.dumps(data, indent=1) + '\n')
    for k, v in data.items():
        print('PIECE', k, v['triangles'], v['bounds'])
