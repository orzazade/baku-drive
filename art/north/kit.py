"""What the models of the north share: `stone.py` from art/places, a bigger `save`, walls with real holes, letters."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))                    # our own sites.py, before the one beside stone.py
import sites
sites.centre = lambda p: tuple((min(q) + max(q))/2 for q in zip(*p))    # stone.py asks for it
sys.path.insert(1, str(here.parent/'places'))
import stone as workshop
from stone import *
from math import *
workshop.root = here

LIMIT = {'BahramovStadium': 150000}
STONE, PAINT, PANE, STEEL = range(4)             # the four materials
def steel(k): return (k, STEEL)

class North(Workshop):
    def save(self, name, mats):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces); mesh.update()
        assert not mesh.validate(), name
        used, uv, colors = [], [], []
        groups = [k[1] if isinstance(k, tuple) else 2 if k in (glass, sky) else 0 if k in (stone, sand, brick, ash) else 1 for k in self.colors]
        slots = sorted(set(groups))
        for g in slots: mesh.materials.append(mats[g])
        for poly, key, group, face in zip(mesh.polygons, self.colors, groups, self.faces):
            poly.material_index = slots.index(group)
            c = [int((key[0] if isinstance(key, tuple) else key)[i:i + 2], 16)/255 for i in (0, 2, 4)]
            c = [v/12.92 if v < .04045 else ((v + .055)/1.055)**2.4 for v in c]
            a, b, h = poly.normal; d = hypot(a, b); p = [self.verts[i] for i in face]
            q = [((x*-b + y*a)/d, z) if d > .35 else (x, y) for x, y, z in p]
            if group == PANE:
                l, r, lo, hi = min(u for u, v in q), max(u for u, v in q), min(v for u, v in q), max(v for u, v in q)
                uv += [((u - l)/max(.001, r - l), (v - lo)/max(.001, hi - lo)) for u, v in q]
            else: uv += [(u/5, v/5) for u, v in q]
            for (u, v), (x, y, z) in zip(q, p):
                g = max(0, 1 - z/2.2)*(.17 + .04*cos(u*3) + .03*sin(u*13)) if group < 2 and d > .7 else 0
                colors += [(1 - g)*c[0], (1 - g)*c[1], (1 - g)*c[2], 1.]
        mesh.uv_layers.new(name='Stone').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
        attr = mesh.color_attributes.new(name='Patina', type='FLOAT_COLOR', domain='POINT')
        attr.data.foreach_set('color', np.asarray(colors, np.float32)); mesh.color_attributes.active_color = attr
        obj = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj; obj.select_set(True)
        mesh.calc_loop_triangles(); n = len(mesh.loop_triangles)
        print('BUILT', name, n, tuple(round(v, 2) for v in obj.dimensions), len(slots), 'materials', flush=True)
        assert n <= LIMIT.get(name, 90000) and len(slots) <= 4
        path = here/'target'/(name + '.glb'); path.parent.mkdir(exist_ok=True)
        assert bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_vertex_color='ACTIVE',
                                         export_image_format='JPEG', export_jpeg_quality=89) == {'FINISHED'}
        path.replace(here/path.name); bpy.data.objects.remove(obj, do_unlink=True)

workshop.m = m = North()                         # everything in stone.py draws into this one

def picture(mat, name, px):
    n = px.shape[0]; full = np.ones((n, n, 4), np.float32); full[:, :, :3] = np.clip(px, 0, 1)[:, :, None]**2.2
    image = bpy.data.images.new(name, n, n, alpha=False); image.pixels.foreach_set(full.ravel())
    image.filepath_raw = str(here/'target'/(name + '.jpg')); image.file_format = 'JPEG'; image.save(); image.pack()
    [q for q in mat.node_tree.nodes if q.type == 'TEX_IMAGE'][0].image = image

def materials():
    """Stone blocks and glass from stone.py; calm paint and thin sheet metal of our own, without long waves that show on wide walls."""
    (here/'target').mkdir(exist_ok=True); mats = finishes(); n = 1024; rng = np.random.default_rng(5); a = np.zeros((n, n))
    for c, s in ((512, 5.), (256, 4.), (64, 2.)): a += np.repeat(np.repeat(rng.normal(size=(c, c)), n//c, 0), n//c, 1)*s
    a = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1))/9
    picture(mats[PAINT], 'NorthPaint', (243 + a)/255)
    v, u = np.mgrid[:n, :n]/n
    seam = np.minimum(np.abs(u*4 - np.round(u*4))/4, np.abs(v*4 - np.round(v*4))/4)
    picture(mats[STEEL], 'NorthSteel', (240 + a*.7 + rng.normal(0, 5, (4, 4))[(v*4).astype(int), (u*4).astype(int)] - 46*(seam < .0035))/255)
    mats[STEEL].name = 'NorthSteel'; b = mats[STEEL].node_tree.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = .35; b.inputs['Roughness'].default_value = .42
    return mats

@contextmanager
def lifted(d):
    """Everything drawn inside stands `d` higher: two sides that meet in a corner then share no plane."""
    n = len(m.verts); yield
    for i in range(n, len(m.verts)): x, y, z = m.verts[i]; m.verts[i] = (x, y, z + d if z > .01 else z)

@contextmanager
def mirrored():
    """Everything drawn inside changes its left and right."""
    n = len(m.faces); yield
    for f in m.faces[n:]:
        p = [m.verts[i] for i in f][::-1]
        for i, (x, y, z) in zip(f, p): m.verts[i] = (-x, y, z)

def quad(k, x0, x1, z0, z1, y=0.):
    m.face(k, (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))
def flat(k, x0, x1, y0, y1, z):
    m.face(k, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
def both(k, *p, under=None):
    """A thin sheet: two faces 3 cm apart, so nothing lies in one plane."""
    n = (Vector(p[1]) - Vector(p[0])).cross(Vector(p[2]) - Vector(p[0])).normalized()*.03
    for i in range(1, len(p) - 1):                                 # the same cut on both sides, or they pass through each other
        t = p[0], p[i], p[i + 1]; m.face(k, *t); m.face(under or k, *[tuple(Vector(q) - n) for q in t[::-1]])
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def hole(k, x0, x1, z0, z1, a, b, c, d, deep, side=None, back=None, y=0., floor=None):
    """A piece of wall x0..x1, z0..z1 with an opening a..b, c..d that goes `deep` in."""
    side = side or k; i = y + deep
    for p in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c), (a, b, d, z1)):
        if p[1] - p[0] > .004 and p[3] - p[2] > .004: quad(k, *p, y)
    m.face(side, (a, y, c), (a, i, c), (a, i, d), (a, y, d)); m.face(side, (b, i, c), (b, y, c), (b, y, d), (b, i, d))
    m.face(floor or side, (a, y, c), (b, y, c), (b, i, c), (a, i, c)); m.face(side, (a, i, d), (b, i, d), (b, y, d), (a, y, d))
    if back: quad(back, a, b, c, d, i)

def glazed(x0, x1, z0, z1, y, bars=1, split=None, k=glass, trim='2b2d31', e=.05):
    quad(trim, x0, x1, z0, z1, y); w = (x1 - x0)/(bars + 1)
    cuts = [z0] + [z0 + (z1 - z0)*s for s in (split if isinstance(split, (list, tuple)) else [split] if split else [])] + [z1]
    for i in range(bars + 1):
        for p, q in zip(cuts, cuts[1:]): quad(k, x0 + i*w + e, x0 + (i + 1)*w - e, p + e, q - e, y - .025)

def beam(k, a, b, r=.08, n=4):
    if dist(a, b) > .01: m.tube(k, a, b, r, n)

def bar(k, a, b, w, h):
    """A straight member of box shape between two points, `w` wide and `h` high, closed."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1)))
    s = (s if s.length > .01 else Vector((1, 0, 0))).normalized(); u = s.cross(d)
    p = [[c + s*i*w/2 + u*j*h/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c in (a, b)]
    for i in range(4): m.face(k, *[tuple(q) for q in (p[0][i], p[1][i], p[1][(i + 1) % 4], p[0][(i + 1) % 4])])
    m.face(k, *[tuple(q) for q in p[0]]); m.face(k, *[tuple(q) for q in p[1][::-1]])

def prism(k, p, z0, z1, roof=None, floor=None):
    """Walls round a polygon, a lid if `roof`, an underside if `floor`."""
    p = p if winding(p) > 0 else p[::-1]
    for a, b in zip(p, p[1:] + p[:1]): m.face(k, (*a, z0), (*b, z0), (*b, z1), (*a, z1))
    if roof: lid(roof, p, z1)
    if floor: lid(floor, p, z0, True)

def lid(k, p, z, down=False):
    p = p if winding(p) > 0 else p[::-1]; v = [Vector((x, y, z)) for x, y in p]
    for t in tessellate_polygon([v]):
        a, b, c = (v[i] for i in t)
        if (b - a).cross(c - a).z < 0: b, c = c, b
        if (b - a).cross(c - a).length > 1e-6: m.face(k, *[tuple(q) for q in ((a, c, b) if down else (a, b, c))])

def ringed(k, p, q, z, zq=None):
    """Flat band between two rings of the same number of points, `q` outside."""
    zq = z if zq is None else zq
    for i in range(len(p)): m.face(k, (*q[i - 1], zq), (*q[i], zq), (*p[i], z), (*p[i - 1], z))

def letters(k, text, x, y, z, size, deep=.08, width=None):
    """Raised letters on a front, centred on x, their foot at z."""
    c = bpy.data.curves.new('letters', 'FONT'); c.body = text; c.align_x = 'CENTER'; c.size = size; c.resolution_u = 2; c.extrude = deep/2; c.fill_mode = 'FRONT'
    o = bpy.data.objects.new('letters', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); xs = [v.co.x for v in me.vertices]
    s = width/(max(xs) - min(xs)) if width else 1.; mid = (max(xs) + min(xs))/2
    for f in me.polygons:
        p = [me.vertices[i].co for i in f.vertices]
        if f.area > 1e-6: m.face(k, *[(x + (v.x - mid)*s, y - deep/2 - v.z, z + v.y) for v in p])
    bpy.data.objects.remove(o); bpy.data.curves.remove(c)
